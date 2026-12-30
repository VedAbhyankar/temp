"""Build the exhaustive, live-verified, physics-consistent + phase/video-graded `.scene` training corpus.

Executes Milestone 6 strictly BEFORE Track B model training begins:
  1. Expands `worlds/library/` with ~160 verified parametric worlds covering every Milestone 2/3
     solver class (2D/3D Maxwell FDTD + Drude, 1D/2D/3D GPE/TDSE, Lindblad open quantum,
     2D continuum elasticity, 1D MHD, 1D1V Vlasov-Poisson, 2D/3D vibro-acoustics with obstacles,
     nonlinearity & virtual microphones, two-way/one-way `couple`, all 4 Discrete <-> Continuous
     `bridge` types, and pre-run + mid-run assumption bends `bend A<t>.<n> ... [at <time>]`).
  2. Live-verifies every seed and parametric mutation through the full compiler + runtime +
     phase-diagram consistency oracle (`lex -> parse -> link -> check -> lower -> run -> phase`).
     Bent and alternate-universe worlds whose physics departs from textbook laws ARE
     accepted whenever they are internally consistent (finite, valid units/bends, non-degenerate
     phase portrait / visual evolution).
  3. Enforces ~70% General Compositional / ~30% Granular Tiers, Datasets & Bends balance.
  4. Generates:
     - Multi-style SFT pairs (formal spec, lab brief, beginner, research frontier);
     - Underspecified natural-language prompts paired with explicit **Assumed-Defaults Manifests**;
     - Intermediate compiler-stage scaffolding pairs (stage plan + verified `.scene`);
     - 12+ realistic fault-injection classes paired with exact compiler diagnostics -> verified fix;
     - Leakage-free group splits (`train`, `valid`, and a 120-task stratified held-out benchmark
       `benchmark_120.jsonl`) plus `CORPUS_REPORT.json` with SHA-256 checksums.

Usage:
    python3 tools/language/build_master_corpus.py --out artifacts/training_corpus --workers 6
"""

from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
import hashlib
import json
from pathlib import Path
import random
import re
import signal
import sys
import time
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from simulation.api import exec_bundle, sdk
from simulation.language import pipeline as lang_pipeline
from simulation.language.analysis import run as lang_run
from simulation.language.frontend import errors as lang_errors
from tools.language.export_training_data import (
    WORLDS_DIR,
    _extract_explainer_question,
    _extract_metadata,
    build_system_prompt,
)

LIB_DIR = WORLDS_DIR / "library"

_LET_NUM_RE = re.compile(
    r"^(\s*let\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*=\s*)([-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?)(\s+[^\n#]+)?$",
    re.M,
)
_STOP_AT_RE = re.compile(r"^(\s*stop\s+at\s+)([-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?)(\s+s)\s*$", re.M)
_STEP_RE = re.compile(r"^(\s*step\s+)([-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?)(\s+s)\s*$", re.M)
_TIER_RE = re.compile(r"^(\s*tier\s+)([0-9a-z]+)\s*$", re.M)
_MASS_RE = re.compile(r"^(\s*mass\s+)([-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?)\s+kg\s*$", re.M)
_AXES_RE = re.compile(r"^(\s*axes\s+)(\d+)\s*$", re.M)


def generate_m2_library_worlds() -> int:
    """Write ~140 diverse Milestone 2/3 worlds into `worlds/library/` (idempotent)."""
    LIB_DIR.mkdir(parents=True, exist_ok=True)
    catalog: dict[str, str] = {}

    # 1. Maxwell FDTD 2D & 3D + Drude dispersion (16)
    for idx, (nx, nz, er, wp, gd, bc) in enumerate([
        (16, 1, 1.0, 0.0, 0.0, "periodic"),
        (16, 1, 2.25, 0.0, 0.0, "absorbing"),
        (18, 1, 4.0, 0.0, 0.0, "pec"),
        (16, 1, 1.5, 1.5, 0.2, "periodic"),
        (16, 1, 2.0, 2.5, 0.4, "absorbing"),
        (18, 1, 1.0, 3.0, 0.1, "pec"),
        (8, 8, 1.0, 0.0, 0.0, "periodic"),
        (8, 8, 2.25, 1.0, 0.2, "periodic"),
        (8, 8, 1.5, 2.0, 0.5, "absorbing"),
        (8, 8, 3.0, 0.0, 0.0, "pec"),
        (14, 1, 1.2, 0.8, 0.15, "periodic"),
        (14, 1, 3.5, 1.8, 0.35, "absorbing"),
        (16, 1, 1.8, 0.5, 0.05, "periodic"),
        (16, 1, 2.8, 2.2, 0.6, "pec"),
        (8, 8, 1.4, 1.4, 0.25, "periodic"),
        (8, 8, 2.5, 0.6, 0.1, "absorbing"),
    ], 1):
        axes = 3 if nz > 1 else 2
        dt = 0.03 if nz > 1 else 0.02
        stop = 0.24 if nz > 1 else 0.24
        catalog[f"LIB_MAXWELL_{axes}D_{bc.upper()}_{idx:02d}.scene"] = f'''scene "Maxwell {axes}D FDTD ({bc}, eps_r={er}, omega_p={wp})"
  description "Yee staggered-grid {axes}D electromagnetic wave with eps_r={er}, Drude plasma frequency {wp}, damping {gd}, and {bc} boundaries."
  no_evidence "general {axes}D Maxwell FDTD dispersive wave benchmark"

tier 10
axes {axes}
step {dt} s
stop at {stop} s

maxwell_fdtd FieldEM
  nx {nx}
  ny {nx}
  nz {nz}
  length 1.0
  eps_r {er}
  omega_p {wp}
  gamma_d {gd}
  boundary {bc}
  amplitude 1.0

ask em_energy = FieldEM.energy
ask wave_speed = FieldEM.max_speed
'''

    # 2. Gross-Pitaevskii 1D/2D & 3D TDSE quantum condensates (16)
    for idx, (nx, ny, nz, g_val, trap, mom) in enumerate([
        (40, 1, 1, 0.0, 0.5, 0.5),
        (48, 1, 1, 1.0, 0.5, 0.3),
        (48, 1, 1, -1.0, 0.2, 0.4),
        (48, 1, 1, 2.5, 1.0, 0.0),
        (40, 1, 1, -2.0, 0.0, 0.8),
        (40, 1, 1, 0.5, 1.5, -0.5),
        (12, 12, 1, 0.5, 0.5, 0.3),
        (12, 12, 1, 1.5, 1.0, 0.0),
        (12, 12, 1, -0.8, 0.4, 0.4),
        (14, 14, 1, 0.0, 0.8, 0.5),
        (8, 8, 8, 0.0, 0.5, 0.2),
        (8, 8, 8, 0.0, 1.0, 0.0),
        (44, 1, 1, 3.0, 0.3, 0.2),
        (44, 1, 1, -1.5, 0.6, -0.3),
        (12, 12, 1, 2.0, 0.2, 0.2),
        (8, 8, 8, 0.0, 0.25, 0.4),
    ], 1):
        axes = 3 if nz > 1 else (2 if ny > 1 else 1)
        dt = 0.04 if nz > 1 else 0.025
        stop = 0.2 if nz > 1 else 0.3
        extra_ask = "\nask centroid = Psi.position" if axes == 1 else ""
        catalog[f"LIB_GPE_{axes}D_{idx:02d}.scene"] = f'''scene "{axes}D Quantum / Gross-Pitaevskii Wavepacket (g={g_val}, trap={trap})"
  description "Unitary Crank-Nicolson / split-step {axes}D quantum evolution with interaction g={g_val}, harmonic trap {trap}, and initial momentum {mom}."
  no_evidence "general {axes}D TDSE / Gross-Pitaevskii benchmark"

tier 10
axes {axes}
step {dt} s
stop at {stop} s

gpe_field Psi
  nx {nx}
  ny {ny}
  nz {nz}
  length 8.0
  g {g_val}
  trap {trap}
  momentum {mom}

ask q_norm = Psi.norm{extra_ask}
'''

    # 3. Lindblad open quantum qubits (16)
    for idx, (om, drv, gr, gd) in enumerate([
        (1.0, 0.0, 0.1, 0.0), (2.0, 0.5, 0.2, 0.1), (3.0, 1.0, 0.05, 0.2), (1.5, 0.2, 0.4, 0.1),
        (2.5, 0.8, 0.15, 0.3), (0.8, 1.2, 0.1, 0.05), (4.0, 0.0, 0.3, 0.4), (1.2, 0.4, 0.0, 0.5),
        (2.0, 1.5, 0.25, 0.15), (3.5, 0.3, 0.12, 0.08), (1.8, 0.9, 0.35, 0.2), (2.2, 0.0, 0.5, 0.0),
        (0.5, 0.5, 0.08, 0.12), (2.8, 0.7, 0.18, 0.25), (1.4, 1.1, 0.22, 0.18), (3.2, 0.6, 0.09, 0.35),
    ], 1):
        catalog[f"LIB_LINDBLAD_QUBIT_{idx:02d}.scene"] = f'''scene "Open Quantum Qubit Lindblad Dynamics (omega={om}, T1_rate={gr}, dephase={gd})"
  description "GKSL Lindblad master equation for a driven qubit with frequency {om}, drive {drv}, relaxation {gr}, and pure dephasing {gd}."
  no_evidence "open quantum system GKSL decoherence benchmark"

tier 10
axes 2
step 0.05 s
stop at 1.5 s

lindblad_system Qubit
  omega {om}
  drive {drv}
  gamma_relax {gr}
  gamma_dephase {gd}

ask purity_end = Qubit.purity
ask entropy_end = Qubit.entropy
ask sz_end = Qubit.bloch_z
ask energy_end = Qubit.energy
'''

    # 4. Continuum 2D Elastodynamics (14)
    for idx, (mat, rho, lam, mu, sr, bc) in enumerate([
        ("Granite", 2700.0, 5.0e10, 2.6e10, 0.3, "periodic"),
        ("Steel", 7850.0, 1.15e11, 7.9e10, 0.4, "free"),
        ("Aluminum", 2700.0, 5.8e10, 2.6e10, 0.25, "absorbing"),
        ("Sandstone", 2300.0, 1.4e10, 1.0e10, 0.5, "fixed"),
        ("Rubber", 1100.0, 1.5e9, 5.0e7, 0.2, "periodic"),
        ("Basalt", 2900.0, 4.5e10, 3.0e10, 0.35, "absorbing"),
        ("Copper", 8960.0, 1.05e11, 4.8e10, 0.15, "free"),
        ("Glass", 2500.0, 2.4e10, 2.8e10, 0.45, "periodic"),
        ("Ice", 917.0, 6.2e9, 3.5e9, 0.3, "free"),
        ("SoftGel", 1050.0, 2.0e7, 5.0e6, 0.25, "periodic"),
        ("Crust", 2800.0, 3.8e10, 2.9e10, 0.4, "absorbing"),
        ("Titanium", 4500.0, 7.8e10, 4.4e10, 0.2, "fixed"),
        ("Limestone", 2550.0, 2.8e10, 1.9e10, 0.35, "periodic"),
        ("Polymer", 1200.0, 3.2e9, 1.1e9, 0.5, "absorbing"),
    ], 1):
        c_p = ((lam + 2.0 * mu) / rho) ** 0.5
        dx = 1.0 / 16.0
        dt = float(f"{0.35 * dx / (1.414 * c_p):.2e}")
        stop = float(f"{16.0 * dt:.2e}")
        catalog[f"LIB_ELASTIC_{mat.upper()}_{idx:02d}.scene"] = f'''scene "2D Navier-Cauchy Elastodynamics in {mat} ({bc} boundary)"
  description "Isotropic continuum elastic P- and S-wave propagation in {mat} (rho={rho}, lam={lam}, mu={mu}) with {bc} boundaries."
  no_evidence "continuum elastodynamics benchmark for {mat}"

tier 10
axes 2
step {dt} s
stop at {stop} s

elastic_solid Slab
  nx 16
  ny 16
  length 1.0
  density {rho}
  lame_lambda {lam}
  lame_mu {mu}
  boundary {bc}
  shear_ratio {sr}

ask c_p = Slab.p_speed
ask c_s = Slab.s_speed
ask elastic_energy = Slab.energy
'''

    # 5. Plasma MHD & Vlasov-Poisson (16)
    for idx, (mode, bx, eta, cells) in enumerate([
        ("alfven", 0.5, 0.0, 40), ("alfven", 0.75, 0.001, 48), ("alfven", 1.2, 0.0, 48),
        ("alfven", 1.5, 0.002, 40), ("brio_wu", 0.75, 0.0, 48), ("brio_wu", 0.5, 0.001, 48),
        ("brio_wu", 1.0, 0.0, 40), ("alfven", 0.9, 0.0005, 56),
    ], 1):
        dt = 0.0025 if mode == "brio_wu" else 0.004
        stop = 0.08 if mode == "brio_wu" else 0.16
        catalog[f"LIB_PLASMA_MHD_{mode.upper()}_{idx:02d}.scene"] = f'''scene "1D Magnetohydrodynamics {mode} (Bx={bx}, eta={eta})"
  description "Conservative 1D ideal/resistive MHD Rusanov simulation in {mode} configuration with Bx={bx} and resistivity eta={eta}."
  no_evidence "1D plasma MHD finite-volume benchmark"

tier 10
axes 1
step {dt} s
stop at {stop} s

plasma_mhd Plasma
  cells {cells}
  length 1.0
  mode {mode}
  bx {bx}
  eta {eta}

ask tot_energy = Plasma.energy
ask mag_energy = Plasma.magnetic_energy
'''

    for idx, (mode, nx, nv, length) in enumerate([
        ("landau", 16, 16, 12.56637), ("landau", 20, 20, 12.56637), ("landau", 24, 20, 6.28318),
        ("landau", 18, 18, 18.84955), ("two_stream", 16, 16, 12.56637), ("two_stream", 20, 20, 12.56637),
        ("two_stream", 24, 20, 9.42477), ("two_stream", 18, 18, 15.70796),
    ], 1):
        catalog[f"LIB_VLASOV_{mode.upper()}_{idx:02d}.scene"] = f'''scene "1D1V Vlasov-Poisson Kinetic Plasma ({mode}, {nx}x{nv})"
  description "Semi-Lagrangian Cheng-Knorr Vlasov-Poisson kinetic plasma simulation in {mode} regime on a {nx}x{nv} phase-space grid."
  no_evidence "collisionless kinetic plasma benchmark"

tier 10
axes 2
step 0.1 s
stop at 1.4 s

vlasov_plasma Kinetic
  nx {nx}
  nv {nv}
  length {length}
  mode {mode}

ask elec_energy = Kinetic.electric_energy
ask kin_energy = Kinetic.kinetic_energy
'''

    # 6. 2D/3D Vibro-Acoustics + Obstacles + Nonlinearity + Microphones + Two-Way/One-Way Couplings (24)
    for idx, (bc, c_snd, beta, ob_s, mx, my) in enumerate([
        ("rigid", 343.0, 0.0, 0.0, 0.7, 0.5),
        ("absorbing", 343.0, 0.0, 0.18, 0.75, 0.5),
        ("rigid", 343.0, 1.2, 0.15, 0.65, 0.4),
        ("open", 343.0, 0.0, 0.0, 0.6, 0.6),
        ("periodic", 343.0, 0.8, 0.0, 0.7, 0.5),
        ("rigid", 1480.0, 0.0, 0.2, 0.72, 0.5),
        ("absorbing", 1480.0, 1.5, 0.14, 0.68, 0.55),
        ("rigid", 260.0, 0.5, 0.12, 0.62, 0.48),
        ("absorbing", 343.0, 0.0, 0.22, 0.8, 0.5),
        ("rigid", 420.0, 1.0, 0.0, 0.66, 0.52),
        ("open", 343.0, 0.6, 0.16, 0.74, 0.45),
        ("periodic", 500.0, 0.0, 0.0, 0.7, 0.5),
    ], 1):
        dt = float(f"{0.35 * (1.0 / 20.0) / (1.414 * c_snd):.2e}")
        stop = float(f"{25.0 * dt:.2e}")
        ob_lines = f"  obstacle_x 0.35\n  obstacle_y 0.5\n  obstacle_size {ob_s}\n" if ob_s > 0.0 else ""
        catalog[f"LIB_ACOUSTIC_2D_MIC_{bc.upper()}_{idx:02d}.scene"] = f'''scene "2D Acoustic Cavity with Virtual Microphone ({bc}, c={c_snd} m/s, beta={beta})"
  description "2D FDTD acoustic cavity (c={c_snd} m/s, {bc} BC, nonlinearity={beta}) with calibrated virtual microphone probe for WAV export."
  no_evidence "2D vibro-acoustic microphone probe benchmark"

tier 10
axes 2
step {dt} s
stop at {stop} s

acoustic_box Room
  nx 20
  ny 20
  sound_speed {c_snd}
  length 1.0
  amplitude 1.5
  boundary {bc}
  nonlinearity_beta {beta}
{ob_lines}
microphone MicA
  target Room
  x {mx}
  y {my}
  sample_rate 44100

ask room_energy = Room.energy
ask mic_peak = MicA.peak_pressure
ask mic_rms = MicA.rms_pressure
'''

    for idx, (bc, c_snd, beta) in enumerate([
        ("rigid", 343.0, 0.0), ("absorbing", 343.0, 0.0), ("rigid", 343.0, 1.0),
        ("open", 343.0, 0.0), ("periodic", 343.0, 0.5), ("rigid", 1480.0, 0.0),
    ], 1):
        dt = float(f"{0.32 * (1.0 / 8.0) / (1.732 * c_snd):.2e}")
        stop = float(f"{16.0 * dt:.2e}")
        catalog[f"LIB_ACOUSTIC_3D_MIC_{idx:02d}.scene"] = f'''scene "3D Acoustic Hall with Virtual Microphone ({bc}, c={c_snd} m/s)"
  description "3D staggered-grid FDTD acoustic pressure wave in a {bc} hall (c={c_snd} m/s, beta={beta}) recorded by a 3D virtual microphone."
  no_evidence "3D acoustic hall microphone benchmark"

tier 10
axes 3
step {dt} s
stop at {stop} s

acoustic_3d Hall
  nx 8
  ny 8
  nz 8
  sound_speed {c_snd}
  length 1.0
  amplitude 2.0
  boundary {bc}
  nonlinearity_beta {beta}

microphone Mic3D
  target Hall
  x 0.65
  y 0.5
  z 0.5
  sample_rate 44100

ask hall_energy = Hall.energy
ask mic_peak = Mic3D.peak_pressure
'''

    for idx, (cmode, strength) in enumerate([
        ("two_way", 0.05), ("two_way", 0.12), ("two_way", 0.2),
        ("one_way", 0.05), ("one_way", 0.12), ("one_way", 0.2),
    ], 1):
        catalog[f"LIB_COUPLE_VIBRO_{cmode.upper()}_{idx:02d}.scene"] = f'''scene "Coupled Elastic-Acoustic Cavity ({cmode}, strength={strength})"
  description "Multi-physics elastic plate coupled to 2D acoustic cavity in {cmode} mode with virtual microphone and explicit model error audit."
  no_evidence "multi-physics {cmode} vibro-acoustic coupling benchmark"

tier 10
axes 2
step 5.0e-5 s
stop at 1.2e-3 s

elastic_solid Plate
  nx 16
  ny 16
  length 1.0
  density 2700.0
  lame_lambda 4.0e7
  lame_mu 2.0e7
  boundary periodic
  shear_ratio 0.2

acoustic_box Air
  nx 20
  ny 20
  sound_speed 343.0
  length 1.0
  amplitude 1.2
  boundary rigid

couple PlateAir
  source Plate
  target Air
  mode {cmode}
  strength {strength}

microphone MicOut
  target Air
  x 0.72
  y 0.5
  sample_rate 44100

ask air_energy = Air.energy
ask mic_rms = MicOut.rms_pressure
ask coupling_err = PlateAir.model_error
'''

    # 7. Discrete <-> Continuous Bridges (16)
    for idx, (n_disc, mode) in enumerate([(12, 2), (16, 3), (24, 4), (32, 6), (20, 5), (28, 3)], 1):
        catalog[f"LIB_BRIDGE_SPRING_WAVE_{idx:02d}.scene"] = f'''scene "Discrete {n_disc}-Mass Chain vs Wave PDE Bridge (mode {mode})"
  description "Co-evolves a {n_disc}-mass harmonic spring lattice alongside its continuum wave PDE limit, measuring L2 and Brillouin dispersion discrepancy."
  no_evidence "discrete-to-continuous phonon dispersion bridge"

tier 10
axes 1
step 0.001 s
stop at 0.04 s

bridge LatticeWave
  kind spring_wave
  n_discrete {n_disc}
  length 1.0
  mode {mode}

ask disc_l2 = LatticeWave.discrepancy
ask disp_err = LatticeWave.dispersion_error
ask chain_energy = LatticeWave.energy
'''

    for idx, n_p in enumerate([24, 36, 48, 64], 1):
        catalog[f"LIB_BRIDGE_GAS_FLUID_{idx:02d}.scene"] = f'''scene "Discrete {n_p}-Particle Gas vs 2D Navier-Stokes Bridge"
  description "Coarse-grains a {n_p}-particle 2D molecular gas beside continuum Navier-Stokes vorticity and computes the Knudsen number."
  no_evidence "discrete-to-continuous gas/fluid bridge"

tier 10
axes 2
step 0.01 s
stop at 0.1 s

bridge MolFluid
  kind gas_fluid
  n_discrete {n_p}
  length 1.0

ask vel_err = MolFluid.discrepancy
ask knudsen = MolFluid.knudsen
'''

    for idx, sz in enumerate([6, 8, 10], 1):
        catalog[f"LIB_BRIDGE_LATTICE_FIELD_{idx:02d}.scene"] = f'''scene "Discrete {sz}x{sz} Ising Lattice vs Onsager Continuum Bridge"
  description "Metropolis Monte Carlo on a {sz}x{sz} spin lattice compared directly against Onsager's thermodynamic continuum limit."
  no_evidence "discrete-to-continuous statistical field bridge"

tier 10
axes 2
step 0.05 s
stop at 0.4 s

bridge SpinField
  kind lattice_field
  n_discrete {sz}
  length 1.0

ask mag_disc = SpinField.discrepancy
'''

    for idx, cmode in enumerate(["two_way", "one_way", "two_way"], 1):
        catalog[f"LIB_BRIDGE_CHARGE_PIC_{idx:02d}.scene"] = f'''scene "Discrete Charge to Maxwell FDTD PIC Bridge ({cmode})"
  description "Moving point charge coupled to 2D Yee Maxwell FDTD in {cmode} mode, auditing current back-reaction model error."
  no_evidence "discrete charge to continuum Maxwell PIC bridge"

tier 10
axes 2
step 0.02 s
stop at 0.24 s

bridge PicEM
  kind charge_pic
  n_discrete 16
  length 2.0
  coupling_mode {cmode}

ask pic_energy = PicEM.energy
ask pic_err = PicEM.model_error
'''

    # 8. Pre-Run & Mid-Run Assumption Bends (Alternate-Physics Consistent Worlds) (16)
    for idx, (power, bend_t, r0, v0) in enumerate([
        (3, 0.8, 10.0, 0.82), (3, 1.2, 10.0, 0.85), (4, 0.9, 10.0, 0.82), (4, 1.4, 10.0, 0.86),
        (3, 1.0, 12.0, 0.76), (4, 1.1, 12.0, 0.78), (3, 1.5, 8.0, 0.92), (4, 0.7, 9.0, 0.88),
    ], 1):
        catalog[f"LIB_BEND_MIDRUN_GRAV_N{power}_{idx:02d}.scene"] = f'''scene "Mid-Run Gravity Exponent Bend to 1/r^{power} at t={bend_t} s"
  description "Orbital probe starting under inverse-square gravity (r0={r0} m, v0={v0} m/s) and switching mid-run at t={bend_t} s to 1/r^{power} (A5.3)."
  no_evidence "alternate-universe mid-run assumption bend (consistent bent dynamics)"

tier 5
axes 2
planet none
gravitation on
step 0.01 s
stop at 2.5 s

body Star
  mass 1.0e11 kg
  place (0 m, 0 m)
  velocity (0 m/s, 0 m/s)

body Probe
  mass 1.0 kg
  place ({r0} m, 0 m)
  velocity (0 m/s, {v0} m/s)

bend A5.3 {power} at {bend_t} s

ask final_x = Probe.x at 2.5 s
ask final_y = Probe.y at 2.5 s
'''

    for idx, (power, r0, v0) in enumerate([
        (3, 10.0, 0.82), (3, 12.0, 0.75), (3, 8.0, 0.95), (3, 11.0, 0.80),
        (4, 10.0, 0.84), (4, 12.0, 0.77), (4, 9.0, 0.89), (4, 11.0, 0.82),
    ], 1):
        catalog[f"LIB_BEND_GRAV_EXP_N{power}_{idx:02d}.scene"] = f'''scene "Bent Universe Gravity Law 1/r^{power} Orbit (r0={r0} m)"
  description "Probe orbiting a 1e11 kg star in an alternate universe with 1/r^{power} gravity (A5.3={power}), testing Bertrand's theorem."
  no_evidence "bent-universe Bertrand theorem experiment (A5.3={power})"

tier 5
axes 2
planet none
gravitation on
step 0.01 s
stop at 2.5 s

bend A5.3 {power}

body Star
  mass 1.0e11 kg
  place (0 m, 0 m)
  velocity (0 m/s, 0 m/s)

body Probe
  mass 1.0 kg
  place ({r0} m, 0 m)
  velocity (0 m/s, {v0} m/s)

ask final_x = Probe.x at 2.5 s
ask final_y = Probe.y at 2.5 s
'''

    # 9. Multi-Element Complex Compositional Worlds (CSG Silencers, Photonic Cavities, Perforated FEM, 3-Body Chaos) (24)
    for idx, (b_y1, b_y2, damp, c_snd) in enumerate([
        (0.58, 0.42, 12.0, 343.0), (0.64, 0.36, 20.0, 343.0), (0.55, 0.45, 8.0, 343.0),
        (0.68, 0.32, 35.0, 343.0), (0.60, 0.40, 18.0, 330.0), (0.62, 0.38, 28.0, 355.0),
    ], 1):
        catalog[f"LIB_MULTIELEM_SILENCER_{idx:02d}.scene"] = f'''scene "Multi-Baffle Acoustic Silencer Duct #{idx} (damp={damp})"
  description "2D staggered-baffle inline acoustic silencer carved with CSG/SDF union obstacles and dual upstream/downstream virtual microphones measuring insertion loss."
  no_evidence "multi-element CSG acoustic silencer engineering benchmark"

tier 10
axes 2
step 1.5e-5 s
stop at 0.0045 s

acoustic_box Duct
  nx 32
  ny 32
  sound_speed {c_snd}
  length 1.0
  amplitude 2.0
  boundary rigid
  damping {damp}
  obstacle_sdf "baffle 0.38 0.0 0.38 {b_y1} 0.05; baffle 0.62 {b_y2} 0.62 1.0 0.05"

microphone MicUpstream
  target Duct
  x 0.18
  y 0.50
  sample_rate 44100

microphone MicDownstream
  target Duct
  x 0.84
  y 0.50
  sample_rate 44100

ask duct_energy = Duct.energy
ask up_rms = MicUpstream.rms_pressure
ask down_rms = MicDownstream.rms_pressure
'''

    for idx, (er, wp, gd, rad) in enumerate([
        (2.25, 1.8, 0.12, 0.07), (3.0, 2.2, 0.20, 0.06), (1.8, 1.2, 0.08, 0.08),
        (4.0, 1.5, 0.15, 0.065), (2.5, 2.8, 0.30, 0.07), (1.5, 0.9, 0.05, 0.075),
    ], 1):
        catalog[f"LIB_MULTIELEM_PHOTONIC_{idx:02d}.scene"] = f'''scene "2D Maxwell-Drude Photonic Crystal Resonator #{idx} (eps_r={er})"
  description "2D Yee FDTD electromagnetic wave with Drude plasma dispersion resonating inside a 4-pillar photonic crystal waveguide carved by CSG/SDF union obstacles."
  no_evidence "multi-element dispersive photonic crystal cavity benchmark"

tier 10
axes 2
step 0.01 s
stop at 0.45 s

maxwell_fdtd Photonic
  nx 28
  ny 28
  nz 1
  length 1.0
  eps_r {er}
  omega_p {wp}
  gamma_d {gd}
  boundary absorbing
  amplitude 1.5
  obstacle_sdf "circle 0.35 0.32 {rad}; circle 0.35 0.68 {rad}; circle 0.65 0.32 {rad}; circle 0.65 0.68 {rad}; baffle 0.18 0.16 0.82 0.16 0.04; baffle 0.18 0.84 0.82 0.84 0.04"

ask em_energy = Photonic.energy
ask wave_speed = Photonic.max_speed
'''

    for idx, (mode, diff, hole_spec) in enumerate([
        ("poisson", 1.0, "circle 0.50 0.50 0.16"),
        ("poisson", 2.5, "circle 0.35 0.50 0.12; circle 0.65 0.50 0.12"),
        ("poisson", 0.5, "box 0.40 0.40 0.60 0.60"),
        ("heat", 0.02, "circle 0.50 0.50 0.15"),
        ("heat", 0.04, "box 0.42 0.42 0.58 0.58"),
        ("heat", 0.015, "circle 0.36 0.50 0.10; circle 0.64 0.50 0.10"),
    ], 1):
        stop_t = "0.8 s" if mode == "heat" else "0.02 s"
        dt_s = "0.04 s" if mode == "heat" else "0.01 s"
        catalog[f"LIB_MULTIELEM_FEM_{mode.upper()}_{idx:02d}.scene"] = f'''scene "Perforated Plate P1 FEM {mode.title()} #{idx}"
  description "Unstructured Bowyer-Watson Delaunay P1 Galerkin finite-element {mode} solve on a perforated square plate with internal SDF cutouts."
  no_evidence "multi-element perforated plate FEM benchmark"

tier 10
axes 2
step {dt_s}
stop at {stop_t}

fem_domain Plate
  mode {mode}
  resolution 14
  length 1.0
  diffusivity {diff}
  obstacle_sdf "{hole_spec}"

ask plate_peak = Plate.peak
ask plate_energy = Plate.energy
'''

    for idx, (m1, m2, m3, vy1, vy2, vy3) in enumerate([
        (3.0, 2.0, 1.5, 0.85, -0.65, -0.55), (4.0, 2.5, 1.2, 0.95, -0.70, -0.45),
        (2.5, 2.5, 2.0, 0.72, -0.60, -0.50), (3.5, 1.8, 1.4, 0.88, -0.82, -0.35),
        (5.0, 2.2, 1.1, 1.05, -0.75, -0.48), (2.8, 2.1, 1.6, 0.80, -0.58, -0.62),
    ], 1):
        catalog[f"LIB_MULTIELEM_3BODY_{idx:02d}.scene"] = f'''scene "Three-Body Softened Gravitational Scattering #{idx}"
  description "Non-integrable planar three-body mutual softened gravitational system (m={m1}, {m2}, {m3} kg) evolved with 4th-order symplectic Yoshida integration."
  no_evidence "non-integrable three-body chaotic scattering benchmark"

tier 10

let G_eff = 1.0 m^3/(kg s^2)
let eps2 = 0.08 m^2
let m1 = {m1} kg
let m2 = {m2} kg
let m3 = {m3} kg

axes 2
step 0.005 s
theory newtonian
  integrator yoshida4

body Alpha
  mass m1
  place (-1.4 m, 0.25 m)
  velocity (0.30 m/s, {vy1} m/s)

body Beta
  mass m2
  place (1.1 m, -0.55 m)
  velocity (-0.38 m/s, {vy2} m/s)

body Gamma
  mass m3
  place (0.25 m, 1.30 m)
  velocity (0.16 m/s, {vy3} m/s)

potential grav_ab = -G_eff * m1 * m2 / sqrt(distance(Alpha, Beta)^2 + eps2)
potential grav_bc = -G_eff * m2 * m3 / sqrt(distance(Beta, Gamma)^2 + eps2)
potential grav_ca = -G_eff * m3 * m1 / sqrt(distance(Gamma, Alpha)^2 + eps2)

stop at 2.4 s

ask alpha_speed = sqrt(Alpha.v.x^2 + Alpha.v.y^2)
ask beta_speed = sqrt(Beta.v.x^2 + Beta.v.y^2)
ask gamma_speed = sqrt(Gamma.v.x^2 + Gamma.v.y^2)
'''

    written = 0
    for fname, src in catalog.items():
        target = LIB_DIR / fname
        target.write_text(src, encoding="utf-8")
        written += 1
    return written


class _SceneTimeout(Exception):
    pass


def _alarm_handler(_signum: int, _frame: Any) -> None:
    raise _SceneTimeout("scene execution timed out")


def _verify_live_consistent(
    source: str, file: str, folder: Path | None = None, *, timeout_s: int = 0
) -> tuple[bool, dict[str, Any]]:
    """Strict live consistency + phase-diagram quality oracle (single run; optional timeout)."""
    old_handler = None
    if timeout_s and timeout_s > 0:
        old_handler = signal.signal(signal.SIGALRM, _alarm_handler)
        signal.alarm(timeout_s)
    try:
        ch = lang_pipeline.check(source, file=file, folder=folder)
        if ch.errors or ch.form is None:
            return False, {"stage": "check", "error": lang_errors.format_report(ch.errors, ch.sources or {})[:300]}
        ph = exec_bundle.phase_svg(source, file=file, folder=folder)
        if not ph["ok"] or ph["panels"] < 1:
            return False, {"stage": ph.get("stage", "phase"), "error": f"panels={ph.get('panels')} {str(ph.get('error', ''))[:120]}"}
        return True, {
            "stage": "run",
            "panels": int(ph["panels"]),
            "calls": len(getattr(ch.form, "calls", ())),
            "answers": len(getattr(ch.form, "questions", ())),
            "watches": len(getattr(ch.form, "watches", ())),
            "axes": int(ch.form.axes),
            "tier": str(ch.form.tier.stated or ch.form.tier.needed),
        }
    except _SceneTimeout:
        return False, {"stage": "timeout", "error": f"exceeded {timeout_s}s"}
    except Exception as exc:  # noqa: BLE001
        return False, {"stage": "exception", "error": f"{type(exc).__name__}: {exc}"[:200]}
    finally:
        if old_handler is not None:
            signal.alarm(0)
            signal.signal(signal.SIGALRM, old_handler)


def _is_general_compositional(meta: dict[str, Any], source: str) -> bool:
    """Classify world into General Compositional (~70% target) vs Granular/Tier/Bend (~30% target)."""
    if meta["category"] in ("tier0", "tier1", "tier2", "tier3", "tier4", "tier5", "tier6", "tier7", "showcase"):
        return False
    if meta["datasets"] or re.search(r"^\s*bend\s+", source, re.M):
        return False
    return True


def _extract_assumed_defaults(source: str, meta: dict[str, Any]) -> dict[str, Any]:
    """Extract key physical/numerical defaults embedded in `source` for underspecified-prompt training."""
    defaults: dict[str, Any] = {
        "tier": meta["tier"] or "10",
        "axes": meta["axes"] or 2,
    }
    m_step = _STEP_RE.search(source)
    if m_step:
        defaults["step"] = f"{m_step.group(2)}{m_step.group(3)}"
    m_stop = _STOP_AT_RE.search(source)
    if m_stop:
        defaults["stop"] = f"{m_stop.group(2)}{m_stop.group(3)}"
    m_mass = _MASS_RE.search(source)
    if m_mass:
        defaults["mass"] = f"{m_mass.group(2)} kg"
    for m in _LET_NUM_RE.finditer(source):
        if len(defaults) >= 7:
            break
        defaults[m.group(2)] = f"{m.group(3)}{(m.group(4) or '').strip()}".strip()
    if "microphone " in source:
        defaults["audio_wav"] = "44100 Hz PCM microphone probe"
    if "bend " in source:
        defaults["universe_mode"] = "bent assumption"
    return defaults


def _inject_faults(source: str) -> list[tuple[str, str]]:
    """Generate diverse realistic broken `.scene` programs across 12 fault classes."""
    faults: list[tuple[str, str]] = []
    # 1. Missing unit on mass
    m = _MASS_RE.search(source)
    if m:
        faults.append(("drop_unit", source[: m.start()] + f"{m.group(1)}{m.group(2)}" + source[m.end() :]))
    # 2. Wrong tier too low
    m = _TIER_RE.search(source)
    if m and m.group(2) != "0":
        faults.append(("wrong_tier", source[: m.start()] + f"{m.group(1)}0" + source[m.end() :]))
    # 3. Wrong keyword `particle` (not `body`)
    if "\nbody " in source:
        faults.append(("bad_keyword_particle", source.replace("\nbody ", "\nparticle ", 1)))
    # 4. Missing stop statement
    m = _STOP_AT_RE.search(source)
    if m:
        faults.append(("missing_stop", source[: m.start()] + source[m.end() :]))
    # 5. Missing unit on stop time
    if m:
        faults.append(("stop_missing_unit", source[: m.start()] + f"{m.group(1)}{m.group(2)}\n" + source[m.end() :]))
    # 6. Missing unit on step
    ms = _STEP_RE.search(source)
    if ms:
        faults.append(("step_missing_unit", source[: ms.start()] + f"{ms.group(1)}{ms.group(2)}\n" + source[ms.end() :]))
    # 7. Invalid assumption bend ID
    if "bend " in source:
        faults.append(("invalid_bend_id", re.sub(r"bend\s+A[0-9a-z\.]+", "bend A99.99", source, count=1)))
    # 8. Unbalanced parenthesis in expression
    if "(" in source and ")" in source:
        idx = source.find(")")
        faults.append(("unbalanced_paren", source[:idx] + source[idx + 1 :]))
    # 9. Wrong axes count mismatch
    ma = _AXES_RE.search(source)
    if ma and "(0 m, 0 m)" in source:
        wrong_ax = "3" if ma.group(2) == "2" else "2"
        faults.append(("axes_mismatch", source[: ma.start()] + f"{ma.group(1)}{wrong_ax}\n" + source[ma.end() :]))
    # 10. Unknown reading member on ask
    if "\nask " in source and "." in source.split("\nask ", 1)[1]:
        head, tail = source.split("\nask ", 1)
        tail_bad = re.sub(r"\.[a-zA-Z_][a-zA-Z0-9_]*", ".nonexistent_qty", tail, count=1)
        if tail_bad != tail:
            faults.append(("unknown_reading", head + "\nask " + tail_bad))
    # 11. Bad couple mode word
    if "mode two_way" in source:
        faults.append(("bad_couple_mode", source.replace("mode two_way", "mode bidirectional", 1)))
    # 12. Undeclared anchor reference
    if "anchor " in source:
        faults.append(("missing_anchor", re.sub(r"^anchor\s+\S+\n(?:\s+\S.*\n)*", "", source, count=1, flags=re.M)))
    return faults


def _mutate_and_verify(
    source: str,
    file: str,
    folder: Path,
    rng: random.Random,
    max_muts: int = 2,
    timeout_s: int = 0,
) -> list[tuple[str, str]]:
    """Produce live-executed, phase-consistent parameter mutations."""
    out: list[tuple[str, str]] = []
    let_matches = list(_LET_NUM_RE.finditer(source))
    stop_m = _STOP_AT_RE.search(source)
    scales = (0.8, 1.2, 1.5)
    mut_timeout = min(timeout_s, 6) if timeout_s > 0 else 8
    attempts = 0
    while len(out) < max_muts and attempts < max_muts * 3:
        attempts += 1
        cand = source
        note = ""
        if let_matches:
            m = rng.choice(let_matches)
            name = m.group(2)
            val = float(m.group(3))
            if val != 0.0 and name not in ("light", "hbar", "h_planck", "big_g", "k_b", "e_charge", "alpha", "alpha0"):
                nv = val * rng.choice(scales)
                unit = m.group(4) or ""
                cand = cand[: m.start()] + f"{m.group(1)}{nv:.5g}{unit}" + cand[m.end() :]
                note = f"Set `{name}` to {nv:.5g}{(unit or '').strip()}."
        elif stop_m:
            val = float(stop_m.group(2))
            if val > 0.0:
                nv = val * rng.choice((0.75, 1.25))
                cand = cand[: stop_m.start()] + f"{stop_m.group(1)}{nv:.5g}{stop_m.group(3)}" + cand[stop_m.end() :]
                note = f"Integrate until {nv:.5g} s."
        if not note or cand == source:
            continue
        ok, _ = _verify_live_consistent(cand, file, folder, timeout_s=mut_timeout)
        if ok:
            out.append((cand, note))
    return out


_QM_PHYSICS_TERMS = (
    "quantum", "energy", "momentum", "frequency", "spectrum", "spectral", "spin",
    "electron", "orbit", "wave", "matrix", "field", "radiation", "helium", "hydrogen",
    "harmonic", "anharmonic", "dispersion", "commut", "phase", "zeeman", "stark",
    "planck", "einstein", "bohr", "heisenberg", "dirac", "sommerfeld", "photon",
    "probability", "interference", "amplitude", "oscillator", "magnetic", "electric",
    "relativistic", "angular", "action", "wavelength", "absorption", "emission",
)


def _strip_sponsor_text(text: str) -> str:
    sponsor_pat = re.compile(
        r"(?:Secure your privacy|Take back your personal data|To try everything Brilliant|"
        r"Buy AI-powered UPDF|\[Members only\]|Become a member|Support the channel|"
        r"Get the free notes|\[Relevant videos\]|\[Related videos\]|\[Affiliate links|"
        r"\[References\]|\[Credits\]|\[Erratum\]).*?(?=(?:Presentation of|Detailed presentation|"
        r"Story of|How does|In this |Before Heisenberg|Development of|Details of|I share |"
        r"Addendum |This episode |In 1915|In 1921|In 1862|In 1924|In 1925|$))",
        re.S | re.I,
    )
    url_pat = re.compile(r"https?://\S+")
    out = sponsor_pat.sub("", text)
    out = url_pat.sub("", out)
    out = re.sub(r"\s+", " ", out).strip()
    return out


def _load_qm_lecture_contexts() -> dict[str, dict[str, Any]]:
    """Map QM episode numbers ('01'..'38') to clean summaries and top physics-rich lecture excerpts."""
    dossier_dir = ROOT / "artifacts" / "qm_dossiers"
    if not dossier_dir.is_dir():
        return {}
    out: dict[str, dict[str, Any]] = {}
    for ep_p in sorted(dossier_dir.glob("ep*.json")):
        try:
            obj = json.loads(ep_p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        ep_num = f"{int(obj.get('episode', 0)):02d}"
        title = str(obj.get("title", "")).strip()
        summary = _strip_sponsor_text(str(obj.get("summary", "")))
        scored_paras: list[tuple[int, str]] = []
        for p in obj.get("paragraphs", []):
            txt = _strip_sponsor_text(str(p.get("text", "")))
            if len(txt) < 160:
                continue
            low = txt.lower()
            if any(bad in low for bad in ("sponsor", "coupon", "subscribe", "affiliate", "brilliant.org", "surfshark", "incogni", "updf")):
                continue
            score = sum(low.count(term) for term in _QM_PHYSICS_TERMS)
            if score >= 3:
                scored_paras.append((score, txt[:420].rsplit(" ", 1)[0]))
        scored_paras.sort(key=lambda item: item[0], reverse=True)
        excerpts = [t for _, t in scored_paras[:3]]
        if summary:
            excerpts.insert(0, summary[:380])
        out[ep_num] = {"title": title, "excerpts": excerpts}
    return out


_QM_CONTEXT_CACHE: dict[str, dict[str, Any]] | None = None


def _qm_context_for(rel_str: str) -> dict[str, Any] | None:
    global _QM_CONTEXT_CACHE
    if _QM_CONTEXT_CACHE is None:
        _QM_CONTEXT_CACHE = _load_qm_lecture_contexts()
    m = re.search(r"QM_(\d{2})_", Path(rel_str).name)
    if not m:
        return None
    return _QM_CONTEXT_CACHE.get(m.group(1))


_INCLUDE_LINE_RE = re.compile(r"^\s*include\s+([A-Za-z0-9_./-]+)(?:\s+with\s+(.+))?\s*$")
_PARAM_LINE_RE = re.compile(r"^(\s*)param\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.+?)(?:\s+between\s+.*)?$")


def _inline_includes(source: str, folder: Path | None, _depth: int = 0) -> str:
    """Recursively expand `include <name> [with k = v, ...]` into standalone self-contained `.scene` source."""
    if _depth > 6:
        return source
    search_dirs = [WORLDS_DIR / "parts", WORLDS_DIR / "parts" / "ideal"]
    if folder is not None:
        search_dirs.insert(0, folder)
    out_lines: list[str] = []
    for raw_ln in source.splitlines():
        m = _INCLUDE_LINE_RE.match(raw_ln)
        if not m:
            out_lines.append(raw_ln)
            continue
        name = m.group(1).strip()
        if name.endswith(".scene"):
            name = name[:-6]
        bindings: dict[str, str] = {}
        if m.group(2):
            for pair in m.group(2).split(","):
                if "=" in pair:
                    k_b, v_b = pair.split("=", 1)
                    bindings[k_b.strip()] = v_b.strip()
        found: Path | None = None
        for d in search_dirs:
            cand = d / f"{name}.scene"
            if cand.is_file():
                found = cand
                break
        if found is None:
            out_lines.append(raw_ln)
            continue
        part_src = _inline_includes(found.read_text(encoding="utf-8"), found.parent, _depth + 1)
        part_lines: list[str] = []
        for p_ln in part_src.splitlines():
            st = p_ln.strip()
            if st.startswith('scene "') or st.startswith("part "):
                continue
            mp = _PARAM_LINE_RE.match(p_ln)
            if mp:
                indent, pname, pdefault = mp.group(1), mp.group(2), mp.group(3).strip()
                pval = bindings.get(pname, pdefault)
                part_lines.append(f"{indent}let {pname} = {pval}")
            else:
                part_lines.append(p_ln)
        out_lines.extend(part_lines)
    return "\n".join(out_lines) + "\n"


def _process_one_seed(rel_str: str, sys_prompt: str, max_muts: int, seed_num: int, timeout_s: int = 0) -> dict[str, Any]:
    path = ROOT / rel_str
    raw_source = path.read_text(encoding="utf-8")
    source = _inline_includes(raw_source, path.parent)
    if re.search(r"^\s*include\s+", source, re.M):
        return {"ok": False, "path": rel_str, "info": "unresolved_include", "elapsed_s": 0.0}
    meta = _extract_metadata(path, source)
    t_seed0 = time.perf_counter()
    ok, info = _verify_live_consistent(source, rel_str, None, timeout_s=timeout_s)
    seed_elapsed = time.perf_counter() - t_seed0
    if not ok:
        return {"ok": False, "path": rel_str, "info": info, "elapsed_s": round(seed_elapsed, 2)}

    rng = random.Random(seed_num)
    question = _extract_explainer_question(meta["stem"])
    is_gen = _is_general_compositional(meta, source)
    title = meta["title"]
    desc = meta["description"] or question or title
    constructs_str = ", ".join(meta["constructs"][:8]) or "body, potential"
    ds_note = f" Include `evidence` against dataset {', '.join(meta['datasets'])}." if meta["datasets"] else ""

    sft_rows: list[dict[str, Any]] = []
    repair_rows: list[dict[str, Any]] = []

    # 0. Pedagogical QM lecture-to-.scene & derivation-to-.scene pairs (worlds/qm_series/)
    qm_ctx = _qm_context_for(rel_str)
    if qm_ctx:
        excerpts = qm_ctx.get("excerpts") or []
        chosen = rng.choice(excerpts) if excerpts else ""
        lec_title = qm_ctx.get("title", title)
        if chosen:
            p_lec = (
                f"From the Quantum Mechanics lecture '{lec_title}': \"{chosen}...\" "
                f"Model this physical scenario ({title}) as a complete runnable `.scene` program using explicit SI units."
            )
        else:
            p_lec = f"From the Quantum Mechanics lecture '{lec_title}': model {title} in `.scene` with explicit SI units."
        sft_rows.append({
            "kind": "sft_lecture_qm",
            "general": True,
            "seed": rel_str,
            "category": meta["category"],
            "messages": [
                {"role": "system", "content": sys_prompt},
                {"role": "user", "content": p_lec},
                {"role": "assistant", "content": f"```scene\n{source.strip()}\n```"},
            ],
        })
        p_deriv = (
            f"Verify the physical mechanism behind '{title}' using a general `.scene` solver "
            f"(no ad-hoc closed-form calculator). {desc} Report key observables with `ask`."
        )
        sft_rows.append({
            "kind": "sft_derivation_qm",
            "general": is_gen,
            "seed": rel_str,
            "category": meta["category"],
            "messages": [
                {"role": "system", "content": sys_prompt},
                {"role": "user", "content": p_deriv},
                {"role": "assistant", "content": f"```scene\n{source.strip()}\n```"},
            ],
        })

    # 0b. Explicit counterfactual assumption-bend pair (consistent alternate-universe physics)
    bend_matches = re.findall(r"^\s*(bend\s+A[0-9a-z\.]+\s+[^\n#]+)", source, re.M)
    if bend_matches:
        bend_str = "; ".join(b.strip() for b in bend_matches[:3])
        p_cf = (
            f"Construct an internally consistent alternate-universe `.scene` experiment for '{title}' "
            f"applying the assumption bend `{bend_str}`. Keep all units consistent, trajectories finite, "
            f"and phase evolution non-degenerate."
        )
        sft_rows.append({
            "kind": "sft_counterfactual",
            "general": False,
            "seed": rel_str,
            "category": meta["category"],
            "messages": [
                {"role": "system", "content": sys_prompt},
                {"role": "user", "content": p_cf},
                {"role": "assistant", "content": f"```scene\n{source.strip()}\n```"},
            ],
        })

    # 1. Formal specification prompt
    p_formal = (
        f"Write a verified `.scene` physics program for: {title}. {desc} "
        f"Use tier {info['tier']}, {info['axes']} spatial axes, explicit SI units, and {constructs_str}.{ds_note}"
    ).strip()
    sft_rows.append({
        "kind": "sft_formal",
        "general": is_gen,
        "seed": rel_str,
        "category": meta["category"],
        "messages": [
            {"role": "system", "content": sys_prompt},
            {"role": "user", "content": p_formal},
            {"role": "assistant", "content": f"```scene\n{source.strip()}\n```"},
        ],
    })

    # 2. Underspecified casual prompt -> Assumed-Defaults Manifest + runnable .scene
    defaults_manifest = _extract_assumed_defaults(source, meta)
    p_casual = f"Simulate {title.lower()} in `.scene`. Choose sensible physical and numerical defaults and list them explicitly."
    sft_rows.append({
        "kind": "sft_assumed_defaults",
        "general": is_gen,
        "seed": rel_str,
        "category": meta["category"],
        "messages": [
            {"role": "system", "content": sys_prompt},
            {"role": "user", "content": p_casual},
            {
                "role": "assistant",
                "content": (
                    f"Assumed Defaults:\n```json\n{json.dumps(defaults_manifest, indent=2)}\n```\n\n"
                    f"```scene\n{source.strip()}\n```"
                ),
            },
        ],
    })

    # 3. Intermediate compiler-stage scaffolding pair (helps model internalize check/lower/phase)
    stage_summary = (
        f"Compiler Plan: tier={info['tier']}, axes={info['axes']}, "
        f"lowered_calls={info['calls']}, answers={info['answers']}, watches={info['watches']}, "
        f"phase_panels={info['panels']}."
    )
    p_stage = (
        f"Plan the compiler stages (tier, axes, laws, stability, observables) and write the runnable `.scene` "
        f"program for '{title}': {desc[:280]}"
    )
    sft_rows.append({
        "kind": "sft_stage_scaffold",
        "general": is_gen,
        "seed": rel_str,
        "category": meta["category"],
        "messages": [
            {"role": "system", "content": sys_prompt},
            {"role": "user", "content": p_stage},
            {"role": "assistant", "content": f"{stage_summary}\n\n```scene\n{source.strip()}\n```"},
        ],
    })

    # 4. Live-verified parametric mutations (skip mutation expansion only on slow >3s seeds)
    eff_muts = max_muts if seed_elapsed < 3.0 else 0
    for m_src, m_note in _mutate_and_verify(source, rel_str, path.parent, rng, max_muts=eff_muts, timeout_s=timeout_s):
        p_mut = f"Write a runnable `.scene` program for '{title}' (tier {info['tier']}, {info['axes']}D). {m_note}{ds_note}"
        sft_rows.append({
            "kind": "sft_mutated",
            "general": is_gen,
            "seed": rel_str,
            "category": meta["category"],
            "messages": [
                {"role": "system", "content": sys_prompt},
                {"role": "user", "content": p_mut},
                {"role": "assistant", "content": f"```scene\n{m_src.strip()}\n```"},
            ],
        })

    # 5. Multi-turn compiler self-repair from real injected faults & exact diagnostics
    faults = _inject_faults(source)
    rng.shuffle(faults)
    for fkind, broken in faults[:4]:
        ch_b = lang_pipeline.check(broken, file=rel_str, folder=path.parent)
        if not ch_b.errors:
            continue
        diag = lang_errors.format_report(ch_b.errors, ch_b.sources or {rel_str: tuple(broken.splitlines())})[:650]
        repair_rows.append({
            "kind": f"repair_{fkind}",
            "general": is_gen,
            "seed": rel_str,
            "category": meta["category"],
            "messages": [
                {"role": "system", "content": sys_prompt},
                {
                    "role": "user",
                    "content": (
                        f"Fix this broken `.scene` program for '{title}'.\n\n"
                        f"Broken program:\n```scene\n{broken.strip()}\n```\n\n"
                        f"Compiler diagnostics:\n```\n{diag.strip()}\n```\n\n"
                        "Return ONLY the corrected complete `.scene` program."
                    ),
                },
                {"role": "assistant", "content": f"```scene\n{source.strip()}\n```"},
            ],
        })

    rlvr_row = {
        "id": meta["stem"],
        "seed": rel_str,
        "category": meta["category"],
        "general": is_gen,
        "prompt": p_formal,
        "casual_prompt": p_casual,
        "expected_defaults": defaults_manifest,
        "verifier_args": {
            "expected_keywords": list(meta["constructs"][:5]),
            "expected_dataset": meta["datasets"][0] if meta["datasets"] else None,
            "require_run": True,
        },
        "reference_scene": source.strip(),
    }
    return {
        "ok": True,
        "path": rel_str,
        "general": is_gen,
        "category": meta["category"],
        "sft": sft_rows,
        "repair": repair_rows,
        "rlvr": rlvr_row,
    }


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build & freeze the master live-verified .scene training corpus.")
    parser.add_argument("--out", type=Path, default=ROOT / "artifacts" / "training_corpus")
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--mutations", type=int, default=2)
    parser.add_argument("--timeout", type=int, default=0, help="Optional per-seed timeout in seconds (0 = unlimited).")
    parser.add_argument("--skip-generate", action="store_true")
    args = parser.parse_args(argv)

    t0 = time.perf_counter()
    if not args.skip_generate:
        n_gen = generate_m2_library_worlds()
        print(f"Generated/refreshed {n_gen} Milestone 2/3 library worlds in {LIB_DIR}", flush=True)

    seeds: list[str] = []
    for p in sorted(WORLDS_DIR.rglob("*.scene")):
        rel = p.relative_to(WORLDS_DIR)
        if rel.parts and rel.parts[0] == "parts":
            continue
        txt = p.read_text(encoding="utf-8")
        if re.search(r'^\s*scene\s+"', txt, re.M):
            seeds.append(str(p.relative_to(ROOT)))

    sys_prompt = build_system_prompt()
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "grammar_system_prompt.txt").write_text(sys_prompt + "\n", encoding="utf-8")

    print(f"Live-verifying & augmenting {len(seeds)} standalone .scene seeds with {args.workers} workers ...", flush=True)
    accepted: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []

    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futs = {
            pool.submit(_process_one_seed, s, sys_prompt, args.mutations, 1000 + i, args.timeout): s
            for i, s in enumerate(seeds)
        }
        for i, fut in enumerate(as_completed(futs), 1):
            res = fut.result()
            if res["ok"]:
                accepted.append(res)
            else:
                rejected.append(res)
            if i % 25 == 0 or i == len(seeds):
                print(
                    f"  progress: {i}/{len(seeds)} accepted={len(accepted)} rejected={len(rejected)} ({time.perf_counter()-t0:.1f}s)",
                    flush=True,
                )

    accepted.sort(key=lambda r: r["path"])

    # Leakage-free group split by seed path hash: reserve 120 stratified benchmark seeds
    # (balanced across categories), rest for train/valid.
    by_cat: dict[str, list[dict[str, Any]]] = {}
    for rec in accepted:
        by_cat.setdefault(rec["category"], []).append(rec)

    bench_seeds: set[str] = set()
    # Stratified round-robin selection of 120 benchmark seeds (preferring non-trivial worlds)
    cat_keys = sorted(by_cat.keys())
    cursors = {c: 0 for c in cat_keys}
    for c in cat_keys:
        rng_c = random.Random(42 + len(c))
        rng_c.shuffle(by_cat[c])
    while len(bench_seeds) < min(120, max(12, len(accepted) // 6)):
        progressed = False
        for c in cat_keys:
            items = by_cat[c]
            if cursors[c] < len(items):
                bench_seeds.add(items[cursors[c]]["path"])
                cursors[c] += 1
                progressed = True
                if len(bench_seeds) >= 120:
                    break
        if not progressed:
            break

    sft_gen_train: list[dict[str, Any]] = []
    sft_gran_train: list[dict[str, Any]] = []
    sft_val: list[dict[str, Any]] = []
    repair_train: list[dict[str, Any]] = []
    rlvr_train: list[dict[str, Any]] = []
    bench_120: list[dict[str, Any]] = []

    for rec in accepted:
        if rec["path"] in bench_seeds:
            bench_120.append(rec["rlvr"])
            sft_val.extend(rec["sft"][:2])
            continue
        if rec["general"]:
            sft_gen_train.extend(rec["sft"])
        else:
            sft_gran_train.extend(rec["sft"])
        repair_train.extend(rec["repair"])
        rlvr_train.append(rec["rlvr"])

    # Enforce ~70% General Compositional / ~30% Granular Tiers+Bends+Datasets ratio by controlled padding
    rng = random.Random(20261230)
    if sft_gen_train and sft_gran_train:
        target_gen = int(round((7.0 / 3.0) * len(sft_gran_train)))
        if len(sft_gen_train) < target_gen:
            pad_needed = target_gen - len(sft_gen_train)
            sft_gen_train.extend(rng.choices(sft_gen_train, k=pad_needed))
        else:
            target_gran = int(round((3.0 / 7.0) * len(sft_gen_train)))
            if len(sft_gran_train) < target_gran:
                pad_needed = target_gran - len(sft_gran_train)
                sft_gran_train.extend(rng.choices(sft_gran_train, k=pad_needed))

    sft_train = sft_gen_train + sft_gran_train
    rng.shuffle(sft_train)
    rng.shuffle(repair_train)
    rng.shuffle(sft_val)

    files = {
        "sft_augmented_train.jsonl": sft_train,
        "sft_augmented_val.jsonl": sft_val,
        "self_repair_train.jsonl": repair_train,
        "rlvr_tasks.jsonl": rlvr_train,
        "benchmark_120.jsonl": bench_120,
    }
    checksums: dict[str, str] = {}
    for fname, rows in files.items():
        p = args.out / fname
        p.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
        checksums[fname] = _sha256_file(p)

    # Also build MLX chat directory right away (`train.jsonl`, `valid.jsonl`, `test.jsonl`)
    mlx_dir = args.out / "mlx_data"
    mlx_dir.mkdir(parents=True, exist_ok=True)
    mlx_train = [{"messages": r["messages"]} for r in (sft_train + repair_train)]
    rng.shuffle(mlx_train)
    mlx_valid = [{"messages": r["messages"]} for r in sft_val[: max(1, len(sft_val) // 2)]]
    mlx_test = [{"messages": r["messages"]} for r in sft_val[max(1, len(sft_val) // 2) :]] or mlx_valid
    for fname, rows in (("train.jsonl", mlx_train), ("valid.jsonl", mlx_valid), ("test.jsonl", mlx_test)):
        (mlx_dir / fname).write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")

    gen_ratio = len(sft_gen_train) / max(1, len(sft_train))
    report = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "elapsed_s": round(time.perf_counter() - t0, 2),
        "seeds_discovered": len(seeds),
        "seeds_live_consistent": len(accepted),
        "seeds_rejected": len(rejected),
        "general_ratio_sft": round(gen_ratio, 4),
        "granular_ratio_sft": round(1.0 - gen_ratio, 4),
        "counts": {
            "sft_train": len(sft_train),
            "sft_val": len(sft_val),
            "self_repair_train": len(repair_train),
            "rlvr_train": len(rlvr_train),
            "benchmark_120": len(bench_120),
            "mlx_train_total": len(mlx_train),
        },
        "sft_kinds": dict(Counter(r["kind"] for r in sft_train)),
        "repair_kinds": dict(Counter(r["kind"] for r in repair_train)),
        "categories_accepted": dict(Counter(r["category"] for r in accepted)),
        "checksums_sha256": checksums,
        "rejected_sample": rejected[:20],
    }
    (args.out / "CORPUS_REPORT.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("\n=== MASTER CORPUS FROZEN ===")
    print(json.dumps({k: v for k, v in report.items() if k != "rejected_sample"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
