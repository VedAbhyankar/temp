"""Build the zero-server WebAssembly browser IDE (`web/wasm/`) from the pure-Python wheel and curated worlds.

Copies the built pure-Python `physics_engine-*.whl` into `web/wasm/dist/` (if present in `dist/`) and
generates `web/wasm/examples.json` containing 32 curated `.scene` programs across frontier physics,
engineering FBDs, Hamiltonian/Lagrangian mechanics, PDEs, lattice gauge theory, and universe bends.
"""

from __future__ import annotations

import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
WASM_DIR = ROOT / "web" / "wasm"

CURATED_EXAMPLES = [
    ("Flagship: Concert Hall Acoustics + Mic", "worlds/films/CONCERT_HALL_ACOUSTIC_BAFFLES.scene"),
    ("Flagship: Navier-Stokes Vortex Cavity", "worlds/films/NAVIER_STOKES_VORTEX_CAVITY.scene"),
    ("Flagship: Skyscraper Tuned Mass Damper", "worlds/films/SKYSCRAPER_EARTHQUAKE_DAMPED.scene"),
    ("Flagship: Superfluid BEC & Open Qubit", "worlds/films/SUPERFLUID_VORTEX_AND_QUBIT_ECHO.scene"),
    ("Flagship: Discrete Lattice vs Wave PDE", "worlds/films/DISCRETE_CONTINUUM_DISPERSION_LAB.scene"),
    ("Flagship: Seismic Granite P & S Waves", "worlds/films/SEISMIC_GRANITE_PS_WAVES.scene"),
    ("Flagship: 3D Drude Maxwell Waveguide", "worlds/films/PHOTONIC_DRUDE_WAVEGUIDE_3D.scene"),
    ("Flagship: 3D Orbital Slingshot", "worlds/films/ORBITAL_SLINGSHOT_AND_1PN_BEND.scene"),
    ("Frontier: Vibro-Acoustic Threshold Event", "worlds/general/EMERGENT_COUPLED_VIBRO_ACOUSTIC_EVENT.scene"),
    ("Frontier: Six-Body Bent Swarm Escape", "worlds/general/EMERGENT_BENT_SWARM_ESCAPE.scene"),
    ("Frontier: Two-Field Three-Body Nonlinear Chaos", "worlds/general/EMERGENT_TWO_FIELD_THREE_BODY_CHAOS.scene"),
    ("Frontier: Gray-Scott Turing Morphogenesis 2D", "worlds/general/EMERGENT_GRAY_SCOTT_TURING_2D.scene"),
    ("Frontier: Phi-4 Kink-Antikink & Probe Bodies", "worlds/general/EMERGENT_NONLINEAR_KINK_BREATHER_SCATTERING.scene"),
    ("Frontier: Vibro-Elastic Acoustic Cavity + Mics", "worlds/general/EMERGENT_VIBRO_ELASTIC_ACOUSTIC_CAVITY.scene"),
    ("Frontier: Maxwell-Drude Photonic Resonator 2D", "worlds/general/EMERGENT_MAXWELL_DRUDE_PHOTONIC_RESONATOR.scene"),
    ("Frontier: Three-Body Gravitational Choreography", "worlds/general/EMERGENT_THREE_BODY_GRAVITATIONAL_CHOREOGRAPHY.scene"),
    ("Frontier: Henon-Heiles Hamiltonian Chaos", "worlds/general/FRONTIER_HENON_HEILES_CHAOS.scene"),
    ("Frontier: Kapitza Inverted Pendulum", "worlds/general/FRONTIER_KAPITZA_INVERTED_PENDULUM.scene"),
    ("Frontier: Lorenz 1963 Strange Attractor", "worlds/general/FRONTIER_LORENZ_ATTRACTOR.scene"),
    ("Frontier: Van der Pol Limit Cycle", "worlds/general/FRONTIER_VAN_DER_POL_OSCILLATOR.scene"),
    ("Frontier: Driven Double-Well Duffing", "worlds/general/FRONTIER_DRIVEN_DUFFING_CHAOS.scene"),
    ("Frontier: Spinning Hoop Bifurcation", "worlds/general/FRONTIER_SPINNING_HOOP_BIFURCATION.scene"),
    ("Frontier: FPUT 4-Mass Nonlinear Chain", "worlds/general/FRONTIER_FPUT_NONLINEAR_CHAIN.scene"),
    ("Frontier: Coupled Pendula Beats", "worlds/general/FRONTIER_COUPLED_PENDULA_BEATS.scene"),
    ("Engineering: Skyscraper Tuned Mass Damper", "worlds/general/FRONTIER_TUNED_MASS_DAMPER.scene"),
    ("Engineering: Cart-Pole Momentum", "worlds/general/FRONTIER_CART_POLE_SWING.scene"),
    ("Engineering: Rolling Cylinder vs Sliding Block", "worlds/general/FRONTIER_ROLLING_VS_SLIDING_RACE.scene"),
    ("Engineering: Compound Movable Pulley", "worlds/general/FRONTIER_COMPOUND_MOVABLE_PULLEY.scene"),
    ("Engineering: Critical Shock Absorber", "worlds/general/FRONTIER_SHOCK_ABSORBER_CRITICAL.scene"),
    ("Engineering: Tsiolkovsky Rocket ODE", "worlds/general/FRONTIER_TSIOLKOVSKY_ROCKET_ODE.scene"),
    ("Engineering: Coupled LC Transformer", "worlds/general/FRONTIER_COUPLED_RLC_TRANSFORMER.scene"),
    ("Engineering: Triatomic CO2 Normal Modes", "worlds/general/FRONTIER_TRIATOMIC_CO2_MODES.scene"),
    ("Astro/Relativity: Adaptive SR Handover", "worlds/general/FRONTIER_ADAPTIVE_ACCELERATOR.scene"),
    ("Astro/Relativity: Lagrange L4 Trojan", "worlds/general/FRONTIER_LAGRANGE_L4_TROJAN.scene"),
    ("Astro/Relativity: Flat Lambda-CDM Friedmann", "worlds/general/FRONTIER_FRIEDMANN_LCDM_COSMOLOGY.scene"),
    ("Astro/Relativity: Lane-Emden n=1 Polytrope", "worlds/general/FRONTIER_LANE_EMDEN_N1_POLYTROPE.scene"),
    ("Astro/Relativity: Gravitational Slingshot", "worlds/general/FRONTIER_GRAVITATIONAL_SLINGSHOT_2D.scene"),
    ("Waves/Quantum: Relativistic Sine-Gordon", "worlds/general/FRONTIER_SINE_GORDON_BREATHER.scene"),
    ("Waves/Quantum: Nonlinear Phi^4 Field", "worlds/general/FRONTIER_PHI4_KINK_FIELD.scene"),
    ("Waves/Quantum: Fixed-End String Harmonics", "worlds/general/FRONTIER_WAVE_STANDING_HARMONICS.scene"),
    ("Waves/Quantum: Schrodinger Double Well", "worlds/general/FRONTIER_SCHRODINGER_DOUBLE_WELL.scene"),
    ("Lattice/Gauge: 2D SU(3) Yang-Mills Plaquette", "worlds/general/FRONTIER_SU3_LATTICE_PLAQUETTE.scene"),
    ("Lattice/Gauge: 2D SU(2) Wilson Plaquette", "worlds/general/FRONTIER_SU2_LATTICE_PLAQUETTE.scene"),
    ("Lattice/Gauge: 2D Z(2) Wegner Gauge", "worlds/general/FRONTIER_Z2_ISING_GAUGE_PLAQUETTE.scene"),
    ("Fluids: 2D Navier-Stokes Lid Cavity", "worlds/general/FRONTIER_NAVIER_STOKES_CAVITY.scene"),
    ("Acoustics: 2D FDTD Cavity Wave", "worlds/general/FRONTIER_ACOUSTIC_CAVITY_2D.scene"),
    ("Relativistic QM: 1+1D Dirac Klein Step", "worlds/general/FRONTIER_DIRAC_KLEIN_STEP.scene"),
    ("Atomic: Helium Hartree-Fock SCF", "worlds/general/FRONTIER_HELIUM_HARTREE_FOCK.scene"),
    ("QFT: Two-Loop QCD RG Running", "worlds/general/FRONTIER_QCD_RG_RUNNING.scene"),
    ("NumRel: 3+1 BSSN Black-Hole Puncture", "worlds/general/FRONTIER_BSSN_BLACK_HOLE_PUNCTURE.scene"),
    ("Ecosystems: Lotka-Volterra Cycle", "worlds/general/FRONTIER_LOTKA_VOLTERRA_ECOSYSTEM.scene"),
    ("Ecosystems: SIR Epidemic Curve", "worlds/general/FRONTIER_SIR_EPIDEMIC_CURVE.scene"),
    ("Bent Physics: Slow Light c = 50 m/s", "worlds/general/FRONTIER_BEND_SLOW_LIGHT_RELATIVITY.scene"),
    ("Bent Physics: Inverted Potential Repeller", "worlds/general/FRONTIER_BEND_UPSIDE_DOWN_ACTION.scene"),
    ("Textbook FBD: Block on Rough Incline", "worlds/general/FBD_BLOCK_ROUGH_INCLINE.scene"),
    ("Textbook: Double Pendulum Chaos", "worlds/general/PROB_DOUBLE_PENDULUM_CHAOS.scene"),
    ("Textbook: Polar Hamiltonian Kepler", "worlds/general/PROB_HAMILTONIAN_KEPLER_POLAR.scene"),
    ("EM 3D: Yee Maxwell FDTD Drude Media", "worlds/general/FRONTIER_MAXWELL_3D_DRUDE.scene"),
    ("BEC: Gross-Pitaevskii Soliton", "worlds/general/FRONTIER_GPE_SOLITON_BEC.scene"),
    ("Open QM: Lindblad Qubit Decoherence", "worlds/general/FRONTIER_LINDBLAD_QUBIT_DECOHERENCE.scene"),
    ("Elasticity: 2D Seismic P and S Waves", "worlds/general/FRONTIER_ELASTIC_SEISMIC_PS.scene"),
    ("Plasma: 1D MHD Alfven Wave", "worlds/general/FRONTIER_PLASMA_MHD_ALFVEN.scene"),
    ("Plasma: 1D1V Vlasov Landau Damping", "worlds/general/FRONTIER_VLASOV_LANDAU_DAMPING.scene"),
    ("Acoustics 3D: Virtual Microphone Hall", "worlds/general/FRONTIER_ACOUSTIC_3D_MICROPHONE.scene"),
    ("Multi-Physics: Two-Way Vibro-Acoustics", "worlds/general/FRONTIER_VIBRO_ACOUSTIC_TWO_WAY.scene"),
    ("Bridge: Discrete Spring Lattice vs Wave PDE", "worlds/general/FRONTIER_BRIDGE_SPRING_WAVE.scene"),
    ("Bridge: Molecular Gas vs Navier-Stokes", "worlds/general/FRONTIER_BRIDGE_GAS_FLUID.scene"),
    ("Bridge: Discrete Charge vs Maxwell PIC", "worlds/general/FRONTIER_BRIDGE_CHARGE_PIC.scene"),
    ("Mid-Run Bend: Gravity 1/r^2 -> 1/r^3", "worlds/general/FRONTIER_MIDRUN_GRAVITY_BEND.scene"),
]


def main() -> int:
    WASM_DIR.mkdir(parents=True, exist_ok=True)
    examples = []
    for label, rel in CURATED_EXAMPLES:
        p = ROOT / rel
        if p.is_file():
            examples.append({"label": label, "path": rel, "source": p.read_text(encoding="utf-8")})
    (WASM_DIR / "examples.json").write_text(json.dumps(examples, indent=2, ensure_ascii=False), encoding="utf-8")

    dist_dir = ROOT / "dist"
    wheels = sorted(dist_dir.glob("physics_engine-*.whl")) if dist_dir.is_dir() else []
    wheel_name = None
    if wheels:
        latest = wheels[-1]
        out_dist = WASM_DIR / "dist"
        out_dist.mkdir(parents=True, exist_ok=True)
        shutil.copy2(latest, out_dist / latest.name)
        wheel_name = latest.name
        (WASM_DIR / "manifest.json").write_text(
            json.dumps({"wheel": f"dist/{wheel_name}", "examples": len(examples)}, indent=2),
            encoding="utf-8",
        )
    print(f"Wrote {len(examples)} curated WASM examples to {WASM_DIR / 'examples.json'} (wheel={wheel_name})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
