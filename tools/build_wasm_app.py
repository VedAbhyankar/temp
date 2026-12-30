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
    ("Flagship: Concert Hall Acoustics + Mic", "worlds/flagships/CONCERT_HALL_ACOUSTIC_BAFFLES.scene"),
    ("Flagship: Navier-Stokes Vortex Cavity", "worlds/flagships/NAVIER_STOKES_VORTEX_CAVITY.scene"),
    ("Flagship: Skyscraper Tuned Mass Damper", "worlds/flagships/SKYSCRAPER_EARTHQUAKE_DAMPED.scene"),
    ("Flagship: Superfluid BEC & Open Qubit", "worlds/flagships/SUPERFLUID_VORTEX_AND_QUBIT_ECHO.scene"),
    ("Flagship: Discrete Lattice vs Wave PDE", "worlds/flagships/DISCRETE_CONTINUUM_DISPERSION_LAB.scene"),
    ("Flagship: Seismic Granite P & S Waves", "worlds/flagships/SEISMIC_GRANITE_PS_WAVES.scene"),
    ("Flagship: 3D Drude Maxwell Waveguide", "worlds/flagships/PHOTONIC_DRUDE_WAVEGUIDE_3D.scene"),
    ("Flagship: 3D Orbital Slingshot", "worlds/flagships/ORBITAL_SLINGSHOT_AND_1PN_BEND.scene"),
    ("Frontier: Two-Field Three-Body Nonlinear Chaos", "worlds/frontier/EMERGENT_TWO_FIELD_THREE_BODY_CHAOS.scene"),
    ("Frontier: Gray-Scott Turing Morphogenesis 2D", "worlds/frontier/EMERGENT_GRAY_SCOTT_TURING_2D.scene"),
    ("Frontier: Phi-4 Kink-Antikink & Probe Bodies", "worlds/frontier/EMERGENT_NONLINEAR_KINK_BREATHER_SCATTERING.scene"),
    ("Frontier: Vibro-Elastic Acoustic Cavity + Mics", "worlds/frontier/EMERGENT_VIBRO_ELASTIC_ACOUSTIC_CAVITY.scene"),
    ("Frontier: Maxwell-Drude Photonic Resonator 2D", "worlds/frontier/EMERGENT_MAXWELL_DRUDE_PHOTONIC_RESONATOR.scene"),
    ("Frontier: Three-Body Gravitational Choreography", "worlds/frontier/EMERGENT_THREE_BODY_GRAVITATIONAL_CHOREOGRAPHY.scene"),
    ("Frontier: Henon-Heiles Hamiltonian Chaos", "worlds/frontier/FRONTIER_HENON_HEILES_CHAOS.scene"),
    ("Frontier: Kapitza Inverted Pendulum", "worlds/frontier/FRONTIER_KAPITZA_INVERTED_PENDULUM.scene"),
    ("Frontier: Lorenz 1963 Strange Attractor", "worlds/frontier/FRONTIER_LORENZ_ATTRACTOR.scene"),
    ("Frontier: Van der Pol Limit Cycle", "worlds/frontier/FRONTIER_VAN_DER_POL_OSCILLATOR.scene"),
    ("Frontier: Driven Double-Well Duffing", "worlds/frontier/FRONTIER_DRIVEN_DUFFING_CHAOS.scene"),
    ("Frontier: Spinning Hoop Bifurcation", "worlds/frontier/FRONTIER_SPINNING_HOOP_BIFURCATION.scene"),
    ("Frontier: FPUT 4-Mass Nonlinear Chain", "worlds/frontier/FRONTIER_FPUT_NONLINEAR_CHAIN.scene"),
    ("Frontier: Coupled Pendula Beats", "worlds/frontier/FRONTIER_COUPLED_PENDULA_BEATS.scene"),
    ("Engineering: Skyscraper Tuned Mass Damper", "worlds/frontier/FRONTIER_TUNED_MASS_DAMPER.scene"),
    ("Engineering: Cart-Pole Momentum", "worlds/frontier/FRONTIER_CART_POLE_SWING.scene"),
    ("Engineering: Rolling Cylinder vs Sliding Block", "worlds/frontier/FRONTIER_ROLLING_VS_SLIDING_RACE.scene"),
    ("Engineering: Compound Movable Pulley", "worlds/frontier/FRONTIER_COMPOUND_MOVABLE_PULLEY.scene"),
    ("Engineering: Critical Shock Absorber", "worlds/frontier/FRONTIER_SHOCK_ABSORBER_CRITICAL.scene"),
    ("Engineering: Tsiolkovsky Rocket ODE", "worlds/frontier/FRONTIER_TSIOLKOVSKY_ROCKET_ODE.scene"),
    ("Engineering: Coupled LC Transformer", "worlds/frontier/FRONTIER_COUPLED_RLC_TRANSFORMER.scene"),
    ("Engineering: Triatomic CO2 Normal Modes", "worlds/frontier/FRONTIER_TRIATOMIC_CO2_MODES.scene"),
    ("Astro/Relativity: Adaptive SR Handover", "worlds/frontier/FRONTIER_ADAPTIVE_ACCELERATOR.scene"),
    ("Astro/Relativity: Lagrange L4 Trojan", "worlds/frontier/FRONTIER_LAGRANGE_L4_TROJAN.scene"),
    ("Astro/Relativity: Flat Lambda-CDM Friedmann", "worlds/frontier/FRONTIER_FRIEDMANN_LCDM_COSMOLOGY.scene"),
    ("Astro/Relativity: Lane-Emden n=1 Polytrope", "worlds/frontier/FRONTIER_LANE_EMDEN_N1_POLYTROPE.scene"),
    ("Astro/Relativity: Gravitational Slingshot", "worlds/frontier/FRONTIER_GRAVITATIONAL_SLINGSHOT_2D.scene"),
    ("Waves/Quantum: Relativistic Sine-Gordon", "worlds/frontier/FRONTIER_SINE_GORDON_BREATHER.scene"),
    ("Waves/Quantum: Nonlinear Phi^4 Field", "worlds/frontier/FRONTIER_PHI4_KINK_FIELD.scene"),
    ("Waves/Quantum: Fixed-End String Harmonics", "worlds/frontier/FRONTIER_WAVE_STANDING_HARMONICS.scene"),
    ("Waves/Quantum: Schrodinger Double Well", "worlds/frontier/FRONTIER_SCHRODINGER_DOUBLE_WELL.scene"),
    ("Lattice/Gauge: 2D SU(3) Yang-Mills Plaquette", "worlds/frontier/FRONTIER_SU3_LATTICE_PLAQUETTE.scene"),
    ("Lattice/Gauge: 2D SU(2) Wilson Plaquette", "worlds/frontier/FRONTIER_SU2_LATTICE_PLAQUETTE.scene"),
    ("Lattice/Gauge: 2D Z(2) Wegner Gauge", "worlds/frontier/FRONTIER_Z2_ISING_GAUGE_PLAQUETTE.scene"),
    ("Fluids: 2D Navier-Stokes Lid Cavity", "worlds/frontier/FRONTIER_NAVIER_STOKES_CAVITY.scene"),
    ("Acoustics: 2D FDTD Cavity Wave", "worlds/frontier/FRONTIER_ACOUSTIC_CAVITY_2D.scene"),
    ("Relativistic QM: 1+1D Dirac Klein Step", "worlds/frontier/FRONTIER_DIRAC_KLEIN_STEP.scene"),
    ("Atomic: Helium Hartree-Fock SCF", "worlds/frontier/FRONTIER_HELIUM_HARTREE_FOCK.scene"),
    ("QFT: Two-Loop QCD RG Running", "worlds/frontier/FRONTIER_QCD_RG_RUNNING.scene"),
    ("NumRel: 3+1 BSSN Black-Hole Puncture", "worlds/frontier/FRONTIER_BSSN_BLACK_HOLE_PUNCTURE.scene"),
    ("Ecosystems: Lotka-Volterra Cycle", "worlds/frontier/FRONTIER_LOTKA_VOLTERRA_ECOSYSTEM.scene"),
    ("Ecosystems: SIR Epidemic Curve", "worlds/frontier/FRONTIER_SIR_EPIDEMIC_CURVE.scene"),
    ("Bent Physics: Slow Light c = 50 m/s", "worlds/frontier/FRONTIER_BEND_SLOW_LIGHT_RELATIVITY.scene"),
    ("Bent Physics: Inverted Potential Repeller", "worlds/frontier/FRONTIER_BEND_UPSIDE_DOWN_ACTION.scene"),
    ("Textbook FBD: Block on Rough Incline", "worlds/problems/FBD_BLOCK_ROUGH_INCLINE.scene"),
    ("Textbook: Double Pendulum Chaos", "worlds/problems/PROB_DOUBLE_PENDULUM_CHAOS.scene"),
    ("Textbook: Polar Hamiltonian Kepler", "worlds/problems/PROB_HAMILTONIAN_KEPLER_POLAR.scene"),
    ("EM 3D: Yee Maxwell FDTD Drude Media", "worlds/frontier/FRONTIER_MAXWELL_3D_DRUDE.scene"),
    ("BEC: Gross-Pitaevskii Soliton", "worlds/frontier/FRONTIER_GPE_SOLITON_BEC.scene"),
    ("Open QM: Lindblad Qubit Decoherence", "worlds/frontier/FRONTIER_LINDBLAD_QUBIT_DECOHERENCE.scene"),
    ("Elasticity: 2D Seismic P and S Waves", "worlds/frontier/FRONTIER_ELASTIC_SEISMIC_PS.scene"),
    ("Plasma: 1D MHD Alfven Wave", "worlds/frontier/FRONTIER_PLASMA_MHD_ALFVEN.scene"),
    ("Plasma: 1D1V Vlasov Landau Damping", "worlds/frontier/FRONTIER_VLASOV_LANDAU_DAMPING.scene"),
    ("Acoustics 3D: Virtual Microphone Hall", "worlds/frontier/FRONTIER_ACOUSTIC_3D_MICROPHONE.scene"),
    ("Multi-Physics: Two-Way Vibro-Acoustics", "worlds/frontier/FRONTIER_VIBRO_ACOUSTIC_TWO_WAY.scene"),
    ("Bridge: Discrete Spring Lattice vs Wave PDE", "worlds/frontier/FRONTIER_BRIDGE_SPRING_WAVE.scene"),
    ("Bridge: Molecular Gas vs Navier-Stokes", "worlds/frontier/FRONTIER_BRIDGE_GAS_FLUID.scene"),
    ("Bridge: Discrete Charge vs Maxwell PIC", "worlds/frontier/FRONTIER_BRIDGE_CHARGE_PIC.scene"),
    ("Mid-Run Bend: Gravity 1/r^2 -> 1/r^3", "worlds/frontier/FRONTIER_MIDRUN_GRAVITY_BEND.scene"),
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
