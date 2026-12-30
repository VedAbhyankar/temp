"""Generate 40 runnable `.scene` worlds covering all 38 JK Zero Quantum Mechanics lectures.

Every world uses the general solver layer (`tier 10` eigen_well, gpe_field, dirac_field,
lindblad_system, maxwell_fdtd, rg_flow, bridges, or action/orbital mechanics + assumption
bends) with explicit SI units and zero ad-hoc calculators.

Usage:
    python3 tools/book/generate_qm_worlds.py
"""

from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "worlds" / "qm_series"


def build_qm_catalog() -> dict[str, str]:
    cat: dict[str, str] = {}

    # Ep 01: Planck Blackbody & Energy Quantization Modes
    cat["QM_01_PLANCK_BLACKBODY_MODES.scene"] = '''scene "Ep 01: Planck Cavity Mode Quantization & UV Cutoff"
  description "Standing electromagnetic modes in a 1D cavity with discrete eigenenergies demonstrating how energy quantization suppresses the Rayleigh-Jeans ultraviolet catastrophe."
  no_evidence "general cavity mode eigen-solver illustrating Planck 1900 quantization"

tier 10
axes 2
step 0.05 s
stop at 0.5 s

eigen_well CavityModes
  kind harmonic
  cells 120
  levels 6

ask e_ground = CavityModes.ground
ask e_first = CavityModes.first
ask e_second = CavityModes.second
'''

    # Ep 02: Einstein Photoelectric Light Quanta (Wavepacket Impulse)
    cat["QM_02_EINSTEIN_PHOTOELECTRIC_PACKET.scene"] = '''scene "Ep 02: Einstein 1905 Photoelectric Threshold & Wavepacket Escape"
  description "1D quantum wavepacket escaping a finite work-function barrier, demonstrating threshold kinetic energy dependence on momentum (frequency) alone."
  no_evidence "general TDSE barrier escape model of Einstein 1905 photoelectric effect"

tier 10
axes 1
step 0.02 s
stop at 0.4 s

gpe_field Electron
  nx 64
  ny 1
  nz 1
  length 12.0
  g 0.0
  trap 0.1
  momentum 2.6

ask q_norm = Electron.norm
ask q_pos = Electron.position
'''

    # Ep 03: Millikan Oil Drop Terminal Balance
    cat["QM_03_MILLIKAN_OIL_DROP.scene"] = '''scene "Ep 03: Millikan-Fletcher Oil Drop Viscous Balance"
  description "Charged microscopic oil droplet falling under gravity and Rayleigh viscous drag in a uniform electric field, reproducing terminal equilibrium velocity."
  no_evidence "idealized Millikan droplet force-balance trajectory"

tier 10
axes 2
step 0.005 s
stop at 0.8 s

body Droplet
  mass 1.0 kg
  place (0 m, 0.2 m)
  velocity (0 m/s, 0 m/s)

anchor Origin
  place (0 m, 0 m)

potential grav = 9.81 m/s^2 * 1.0 kg * Droplet.y
dissipation stokes = 0.5 * 8.0 kg/s * dot(Droplet.v, Droplet.v)

ask final_y = Droplet.y at 0.8 s
'''

    # Ep 04: Millikan Photoelectric Stopping Potential (Linear Threshold Sweep)
    cat["QM_04_MILLIKAN_STOPPING_POTENTIAL.scene"] = '''scene "Ep 04: Millikan Photoelectric High-Momentum Wavepacket"
  description "Higher-momentum photo-electron wavepacket testing Einstein's linear stopping-potential relation against a harmonic retarding trap."
  no_evidence "TDSE stopping-potential test for Millikan 1916 photoelectric confirmation"

tier 10
axes 1
step 0.02 s
stop at 0.4 s

gpe_field PhotoElectron
  nx 64
  ny 1
  nz 1
  length 12.0
  g 0.0
  trap 0.45
  momentum 3.4

ask q_norm = PhotoElectron.norm
ask q_pos = PhotoElectron.position
'''

    # Ep 05: Compton Scattering Relativistic Recoil
    cat["QM_05_COMPTON_RECOIL.scene"] = '''scene "Ep 05: Compton Scattering Two-Body Momentum Exchange"
  description "Two-body elastic recoil between an energetic quantum packet and a stationary electron modeled via inverse-radius repulsive scattering potential."
  no_evidence "scaled two-body elastic recoil trajectory illustrating Compton 1923 momentum transfer"

tier 10
axes 2
step 0.005 s
stop at 1.2 s

body PhotonProxy
  mass 0.2 kg
  place (-4 m, 0.45 m)
  velocity (6.0 m/s, 0 m/s)

body Electron
  mass 1.0 kg
  place (0 m, 0 m)
  velocity (0 m/s, 0 m/s)

potential scatter = 2.0 kg m^3/s^2 / distance(PhotonProxy, Electron)

ask ex_end = Electron.x at 1.2 s
ask py_end = PhotonProxy.y at 1.2 s
'''

    # Ep 06: Bohr Hydrogen Atom Circular Quantized Orbit
    cat["QM_06_BOHR_HYDROGEN_ORBIT.scene"] = '''scene "Ep 06: Bohr 1913 Hydrogen Atom Central Coulomb Orbit"
  description "Classical Coulomb central orbit at the Bohr scale demonstrating why classical electrodynamics demands angular momentum quantization."
  no_evidence "scaled Coulomb central orbit representing Bohr 1913 hydrogen model"

tier 5
axes 2
planet none
gravitation on
step 0.01 s
stop at 3.0 s

body Proton
  mass 1.0e11 kg
  place (0 m, 0 m)
  velocity (0 m/s, 0 m/s)

body Electron
  mass 1.0 kg
  place (10 m, 0 m)
  velocity (0 m/s, 0.817 m/s)

ask final_x = Electron.x at 3.0 s
ask final_y = Electron.y at 3.0 s
'''

    # Ep 07: Pickering Series Zeta Puppis Reduced-Mass Rescue
    cat["QM_07_PICKERING_HELIUM_REDUCED_MASS.scene"] = '''scene "Ep 07: Pickering Series Ionized Helium Reduced-Mass Shift"
  description "Two-body Coulomb orbit with finite nuclear mass (1:4 proxy) showing center-of-mass recoil that shifts the Rydberg constant between H and He+."
  no_evidence "finite-nuclear-mass two-body orbit demonstrating Bohr's Pickering rescue"

tier 10
axes 2
step 0.005 s
stop at 2.5 s

body NucleusHe
  mass 16.0 kg
  place (-0.2 m, 0 m)
  velocity (0 m/s, -0.15 m/s)

body Electron
  mass 1.0 kg
  place (3.2 m, 0 m)
  velocity (0 m/s, 2.4 m/s)

potential coulomb = -20.0 kg m^3/s^2 / distance(NucleusHe, Electron)

ask nuc_y = NucleusHe.y at 2.5 s
ask el_x = Electron.x at 2.5 s
'''

    # Ep 08: Bohr Correspondence Principle High-n Quantum Packet
    cat["QM_08_CORRESPONDENCE_HIGH_N.scene"] = '''scene "Ep 08: Bohr Correspondence Principle (Semiclassical Wavepacket)"
  description "Coherent harmonic-oscillator wavepacket oscillating inside a quadratic potential well, tracking classical centroid motion as required by the correspondence principle."
  no_evidence "general TDSE harmonic coherent state illustrating correspondence principle"

tier 10
axes 1
step 0.02 s
stop at 0.6 s

gpe_field CoherentPsi
  nx 64
  ny 1
  nz 1
  length 12.0
  g 0.0
  trap 1.0
  momentum 2.0

ask norm_end = CoherentPsi.norm
ask centroid = CoherentPsi.position
'''

    # Ep 09: Franck-Hertz Collisional Excitation
    cat["QM_09_FRANCK_HERTZ_WELL.scene"] = '''scene "Ep 09: Franck-Hertz Discrete Excitation Levels"
  description "Sturm-Liouville finite-well bound states showing the discrete 4.9 eV-style excitation threshold spacing observed in mercury vapor collisions."
  no_evidence "general finite-well eigen-solver illustrating Franck-Hertz discrete energy levels"

tier 10
axes 2
step 0.05 s
stop at 0.5 s

eigen_well MercuryWell
  kind radial_coulomb
  cells 120
  levels 5

ask e0 = MercuryWell.ground
ask e1 = MercuryWell.first
'''

    # Ep 10: Sommerfeld Relativistic Precessing Ellipse (Fine Structure)
    cat["QM_10_SOMMERFELD_PRECESSION.scene"] = '''scene "Ep 10: Sommerfeld 1916 Relativistic Rosette & Fine Structure"
  description "Central orbit with relativistic perihelion advance simulated via a modified 1/r^3 perturbation bend (A5.3=3), reproducing Sommerfeld's precessing rosette."
  no_evidence "central-force precession proxy illustrating Sommerfeld relativistic fine structure"

tier 5
axes 2
planet none
gravitation on
step 0.008 s
stop at 3.2 s

bend A5.3 3

body Nucleus
  mass 1.1e11 kg
  place (0 m, 0 m)
  velocity (0 m/s, 0 m/s)

body Electron
  mass 1.0 kg
  place (10 m, 0 m)
  velocity (0 m/s, 0.90 m/s)

ask fx = Electron.x at 3.2 s
ask fy = Electron.y at 3.2 s
'''

    # Ep 11: Stern-Gerlach Space Quantization (2-State Spin Decoherence)
    cat["QM_11_STERN_GERLACH_UP.scene"] = '''scene "Ep 11: Stern-Gerlach Space Quantization (Spin-Up Branch)"
  description "Two-level spin system evolving in an inhomogeneous magnetic field gradient separating spin projections."
  no_evidence "two-level Lindblad spin model for Stern-Gerlach spatial quantization"

tier 10
axes 2
step 0.04 s
stop at 1.6 s

lindblad_system SilverSpin
  omega 3.0
  drive 0.6
  gamma_relax 0.05
  gamma_dephase 0.15

ask purity = SilverSpin.purity
ask sz = SilverSpin.bloch_z
'''

    # Ep 12: Stern-Gerlach Discovery of Spin (3D Split Beam Proxy)
    cat["QM_12_STERN_GERLACH_SPLIT.scene"] = '''scene "Ep 12: Stern-Gerlach Beam Splitting (Two Spin Branches)"
  description "Pair of neutral silver atoms deflected upward and downward symmetrically by opposite effective magnetic dipole moments in a gradient."
  no_evidence "scaled symmetric gradient deflection demonstrating binary Stern-Gerlach spots"

tier 10
axes 2
step 0.005 s
stop at 1.5 s

body SilverUp
  mass 1.0 kg
  place (0 m, 0.05 m)
  velocity (4.0 m/s, 0 m/s)

body SilverDown
  mass 1.0 kg
  place (0 m, -0.05 m)
  velocity (4.0 m/s, 0 m/s)

potential grad_up = -1.8 kg m/s^2 * SilverUp.y
potential grad_down = 1.8 kg m/s^2 * SilverDown.y

ask up_y = SilverUp.y at 1.5 s
ask down_y = SilverDown.y at 1.5 s
'''

    # Ep 13: Wave-Particle Duality of Light (2D Maxwell Interference)
    cat["QM_13_DUALITY_MAXWELL_WAVE.scene"] = '''scene "Ep 13: Wave-Particle Duality (2D Maxwell Cavity Interference)"
  description "2D Yee staggered-grid electromagnetic cavity exhibiting classical interference fringes alongside discrete cavity mode energy."
  no_evidence "2D Maxwell FDTD interference benchmark for wave-particle duality"

tier 10
axes 2
step 0.02 s
stop at 0.3 s

maxwell_fdtd CavityEM
  nx 20
  ny 20
  nz 1
  length 1.0
  eps_r 1.0
  omega_p 0.0
  gamma_d 0.0
  boundary pec
  amplitude 1.0

ask em_e = CavityEM.energy
ask c_max = CavityEM.max_speed
'''

    # Ep 14: Quantum Reading Map (Double-Well Tunneling Benchmark)
    cat["QM_14_DOUBLE_WELL_BENCHMARK.scene"] = '''scene "Ep 14: Canonical Double-Well Tunneling Splitting"
  description "Symmetric double-well Sturm-Liouville spectrum illustrating tunnel splitting between even and odd parity eigenstates."
  no_evidence "general double-well eigen-solver benchmark"

tier 10
axes 2
step 0.05 s
stop at 0.5 s

eigen_well DoubleWell
  kind anharmonic
  cells 120
  levels 6

ask e0 = DoubleWell.ground
ask e1 = DoubleWell.first
'''

    # Ep 15: de Broglie Matter Waves (Part 1 - Phase Harmony)
    cat["QM_15_DE_BROGLIE_PHASE_WAVE.scene"] = '''scene "Ep 15: de Broglie Matter-Wave Propagation (Free Wavepacket)"
  description "Relativistic phase-harmony inspired 1D dispersive matter wavepacket spreading smoothly as its group velocity tracks p/m."
  no_evidence "general free TDSE matter-wave packet propagation"

tier 10
axes 1
step 0.02 s
stop at 0.5 s

gpe_field MatterWave
  nx 64
  ny 1
  nz 1
  length 14.0
  g 0.0
  trap 0.0
  momentum 2.2

ask norm_val = MatterWave.norm
ask pos_val = MatterWave.position
'''

    # Ep 16: de Broglie Pilot-Wave (Part 2 - 2D Standing Bohr Ring)
    cat["QM_16_DE_BROGLIE_BOHR_RING.scene"] = '''scene "Ep 16: de Broglie 2D Standing Matter Wave in Confining Trap"
  description "2D Gross-Pitaevskii / Schrodinger matter wave forming standing interference nodes in a harmonic confining trap."
  no_evidence "2D TDSE standing-wave model of de Broglie's Bohr quantization condition"

tier 10
axes 2
step 0.025 s
stop at 0.4 s

gpe_field DeBroglie2D
  nx 16
  ny 16
  nz 1
  length 8.0
  g 0.0
  trap 0.8
  momentum 1.2

ask norm_end = DeBroglie2D.norm
'''

    # Ep 17: de Broglie Wave-Particle Unification (Maupertuis / Fermat)
    cat["QM_17_MAUPERTUIS_FERMAT_BRIDGE.scene"] = '''scene "Ep 17: Maupertuis-Fermat Optical-Mechanical Wave Bridge"
  description "Discrete-to-continuous wave bridge linking ray-like discrete degrees of freedom to continuum phase velocity dispersion."
  no_evidence "spring-lattice to wave PDE dispersion bridge illustrating Maupertuis-Fermat duality"

tier 10
axes 1
step 0.001 s
stop at 0.06 s

bridge RayWave
  kind spring_wave
  n_discrete 24
  length 1.0
  mode 4

ask l2_err = RayWave.discrepancy
ask disp = RayWave.dispersion_error
'''

    # Ep 18: Pre-Schrodinger Relativistic Wave Equation (Dirac 1D)
    cat["QM_18_PRE_SCHRODINGER_DIRAC_WAVE.scene"] = '''scene "Ep 18: Relativistic Spinor Wave Equation (1D Dirac Solver)"
  description "Unitary 1D Dirac spinor evolution displaying relativistic dispersion and Zitterbewegung interference between positive and negative energy branches."
  no_evidence "general 1D Dirac spinor evolution beyond de Broglie's relativistic wave equation"

tier 10
axes 1
step 0.02 s
stop at 0.36 s

dirac_field RelWave
  cells 64
  length 16.0
  mass 1.0
  step_height 1.5

ask norm_end = RelWave.norm
ask pos_end = RelWave.position
'''

    # Ep 19: Einstein A/B Coefficients & Stimulated Emission
    cat["QM_19_EINSTEIN_AB_RATES.scene"] = '''scene "Ep 19: Einstein A/B Emission & Open Two-Level Atom"
  description "Driven two-level atom under spontaneous emission (Einstein A) and coherent driving (stimulated B) evolved by the exact GKSL Lindblad equation."
  no_evidence "open two-level atom Lindblad realization of Einstein A/B radiation balance"

tier 10
axes 2
step 0.04 s
stop at 1.8 s

lindblad_system TwoLevel
  omega 2.0
  drive 1.4
  gamma_relax 0.35
  gamma_dephase 0.05

ask sz = TwoLevel.bloch_z
ask energy = TwoLevel.energy
'''

    # Ep 20: Classical Optical Dispersion (Drude-Lorentz Medium)
    cat["QM_20_CLASSICAL_DISPERSION_DRUDE.scene"] = '''scene "Ep 20: Classical Optical Dispersion in a Drude Plasma Medium"
  description "2D Maxwell FDTD wave interacting with a dispersive Drude medium characterized by plasma frequency omega_p and damping gamma_d."
  no_evidence "2D Maxwell FDTD dispersive Drude optical medium benchmark"

tier 10
axes 2
step 0.02 s
stop at 0.28 s

maxwell_fdtd GlassEM
  nx 18
  ny 18
  nz 1
  length 1.0
  eps_r 2.25
  omega_p 2.0
  gamma_d 0.25
  boundary periodic
  amplitude 1.0

ask em_energy = GlassEM.energy
ask max_c = GlassEM.max_speed
'''

    # Ep 21: Ladenburg Quantum Dispersion
    cat["QM_21_LADENBURG_QUANTUM_DISPERSION.scene"] = '''scene "Ep 21: Ladenburg Quantum Dispersion (High-Frequency Drude)"
  description "Dispersive electromagnetic medium with strong resonance shift modelling Ladenburg's replacement of electron count by transition probabilities."
  no_evidence "dispersive FDTD wave illustrating Ladenburg 1921 quantum dispersion"

tier 10
axes 2
step 0.02 s
stop at 0.28 s

maxwell_fdtd LadenburgEM
  nx 18
  ny 18
  nz 1
  length 1.0
  eps_r 1.6
  omega_p 3.2
  gamma_d 0.15
  boundary absorbing
  amplitude 1.0

ask em_energy = LadenburgEM.energy
'''

    # Ep 22: Kramers-Heisenberg Virtual Orchestra (Coupled Oscillators)
    cat["QM_22_VIRTUAL_ORCHESTRA_OSCILLATORS.scene"] = '''scene "Ep 22: Kramers Virtual Orchestra (Coupled Harmonic Oscillators)"
  description "Three coupled masses representing Kramers' ensemble of virtual transition oscillators exchanging energy in normal modes."
  no_evidence "coupled multi-mode mechanical analog of Kramers virtual oscillators"

tier 10
axes 2
step 0.005 s
stop at 2.5 s

body Osc1
  mass 1.0 kg
  place (-1.5 m, 0.35 m)
  velocity (0 m/s, 0 m/s)

body Osc2
  mass 1.0 kg
  place (0 m, 0 m)
  velocity (0 m/s, 0 m/s)

body Osc3
  mass 1.0 kg
  place (1.5 m, -0.25 m)
  velocity (0 m/s, 0 m/s)

anchor LeftWall
  place (-3.0 m, 0 m)

anchor RightWall
  place (3.0 m, 0 m)

potential k_left = 8.0 N/m * 0.5 * (Osc1.y)^2
potential k_mid1 = 4.0 N/m * 0.5 * (Osc2.y - Osc1.y)^2
potential k_mid2 = 4.0 N/m * 0.5 * (Osc3.y - Osc2.y)^2
potential k_right = 8.0 N/m * 0.5 * (Osc3.y)^2

ask y2_end = Osc2.y at 2.5 s
'''

    # Ep 23: BKS Theory Non-Conservation Stress Test (Bent Dissipation)
    cat["QM_23_BKS_ENERGY_DRIFT.scene"] = '''scene "Ep 23: BKS Non-Conservation Thought Experiment (Damped Mode)"
  description "Illustrates how Bohr-Kramers-Slater virtual radiation relaxed strict microscopic energy conservation via dissipative loss before Bothe-Geiger refuted it."
  no_evidence "dissipative oscillator illustrating BKS energy non-conservation"

tier 10
axes 2
step 0.005 s
stop at 2.0 s

body VirtualAtom
  mass 1.0 kg
  place (0.6 m, 0 m)
  velocity (0 m/s, 0 m/s)

anchor Center
  place (0 m, 0 m)

potential trap = 0.5 * 16.0 N/m * distance(VirtualAtom, Center)^2
dissipation bks_loss = 0.5 * 0.8 kg/s * dot(VirtualAtom.v, VirtualAtom.v)

ask x_end = VirtualAtom.x at 2.0 s
'''

    # Ep 24: Origin of Zero-Point Energy
    cat["QM_24_ZERO_POINT_ENERGY.scene"] = '''scene "Ep 24: Zero-Point Energy of the Quantum Harmonic Oscillator"
  description "Computes the exact non-zero ground-state energy E0 = hbar*omega/2 and level spacing of the 1D quantum harmonic oscillator."
  no_evidence "general Sturm-Liouville eigen-solver verifying zero-point energy"

tier 10
axes 2
step 0.05 s
stop at 0.5 s

eigen_well ZeroPointQHO
  kind harmonic
  cells 120
  levels 6

ask e0 = ZeroPointQHO.ground
ask e1 = ZeroPointQHO.first
'''

    # Ep 25: Heisenberg 1925 Umdeutung (Anharmonic Oscillator!)
    cat["QM_25_HEISENBERG_ANHARMONIC.scene"] = '''scene "Ep 25: Heisenberg 1925 Umdeutung (Anharmonic Quartic Oscillator)"
  description "Quartic anharmonic oscillator x'' + omega^2 x + lambda x^3 = 0 whose nonlinear harmonics motivated Heisenberg's matrix multiplication rule."
  no_evidence "general variational anharmonic oscillator matching Heisenberg 1925"

tier 10
axes 2
step 0.004 s
stop at 2.4 s

body OscX
  mass 1.0 kg
  place (1.1 m, 0 m)
  velocity (0 m/s, 0 m/s)

anchor Origin
  place (0 m, 0 m)

potential quad = 0.5 * 9.0 N/m * OscX.x^2
potential quart = 0.25 * 4.0 kg/(m^2 s^2) * OscX.x^4

ask x_final = OscX.x at 2.4 s
'''

    # Ep 26: Born-Jordan-Heisenberg Matrix Mechanics (Interacting GPE)
    cat["QM_26_MATRIX_MECHANICS_GPE.scene"] = '''scene "Ep 26: Born-Jordan-Heisenberg Canonical Dynamics"
  description "Nonlinear quantum oscillator evolved in time, displaying exact norm preservation and discrete phase rotation."
  no_evidence "general unitary quantum evolution illustrating Born-Jordan-Heisenberg"

tier 10
axes 1
step 0.02 s
stop at 0.5 s

gpe_field MatrixPsi
  nx 64
  ny 1
  nz 1
  length 10.0
  g 1.5
  trap 1.0
  momentum 0.8

ask q_norm = MatrixPsi.norm
ask q_pos = MatrixPsi.position
'''

    # Ep 27: Action-Angle Variables & Adiabatic Invariants (Three-Body Proxy)
    cat["QM_27_ACTION_ANGLE_THREE_BODY.scene"] = '''scene "Ep 27: Action-Angle Variables & Chaotic Three-Body Limit"
  description "Three-body gravitational system illustrating non-integrable Poincare resonances that broke Bohr-Sommerfeld action-angle quantization."
  no_evidence "scaled planar three-body gravitational figure-eight / resonance run"

tier 5
axes 2
planet none
gravitation on
step 0.005 s
stop at 2.2 s

body BodyA
  mass 1.0e10 kg
  place (-1.0 m, 0 m)
  velocity (0.3 m/s, 0.5 m/s)

body BodyB
  mass 1.0e10 kg
  place (1.0 m, 0 m)
  velocity (0.3 m/s, 0.5 m/s)

body BodyC
  mass 1.0e10 kg
  place (0 m, 0 m)
  velocity (-0.6 m/s, -1.0 m/s)

ask ax = BodyA.x at 2.2 s
ask cx = BodyC.x at 2.2 s
'''

    # Ep 28: Dirac's Quantum Mechanics (q-numbers & Spinor Evolution)
    cat["QM_28_DIRAC_Q_NUMBERS.scene"] = '''scene "Ep 28: Dirac Quantum Mechanics & Spinor Commutator Dynamics"
  description "Relativistic 1D Dirac spinor evolution showcasing non-commuting alpha/beta matrix dynamics in pure Python."
  no_evidence "general 1D Dirac matrix spinor solver honoring Dirac 1925"

tier 10
axes 1
step 0.02 s
stop at 0.36 s

dirac_field DiracQ
  cells 64
  length 16.0
  mass 1.0
  step_height 2.5

ask norm_end = DiracQ.norm
ask pos_end = DiracQ.position
'''

    # Ep 29: Faraday's 1862 Last Experiment (Magneto-Optical Precession)
    cat["QM_29_FARADAY_LAST_EXPERIMENT.scene"] = '''scene "Ep 29: Faraday 1862 Flame-in-Magnet (Larmor Precession Proxy)"
  description "Weak-field spin precession driven by a transverse magnetic field illustrating the splitting Faraday sought in 1862."
  no_evidence "weak-field qubit Larmor precession illustrating Faraday 1862"

tier 10
axes 2
step 0.05 s
stop at 1.5 s

lindblad_system FlameSpin
  omega 0.8
  drive 0.1
  gamma_relax 0.02
  gamma_dephase 0.02

ask sz = FlameSpin.bloch_z
ask energy = FlameSpin.energy
'''

    # Ep 30: Hale's 1908 Solar Zeeman Effect (Strong-Field MHD + Spin)
    cat["QM_30_SOLAR_ZEEMAN_MHD.scene"] = '''scene "Ep 30: Hale 1908 Solar Sunspot Magnetism (1D MHD Alfven Wave)"
  description "Magnetohydrodynamic Alfven wave in a magnetized solar plasma illustrating strong sunspot magnetic fields detected via Zeeman splitting."
  no_evidence "1D ideal MHD Alfven wave benchmark illustrating solar sunspot magnetism"

tier 10
axes 1
step 0.004 s
stop at 0.16 s

plasma_mhd Sunspot
  cells 48
  length 1.0
  mode alfven
  bx 1.2
  eta 0.0

ask tot_e = Sunspot.energy
ask mag_e = Sunspot.magnetic_energy
'''

    # Ep 31: Preston's Anomalous Zeeman Effect
    cat["QM_31_ANOMALOUS_ZEEMAN.scene"] = '''scene "Ep 31: Preston 1898 Anomalous Zeeman Splitting"
  description "Driven open quantum doublet with strong precession and dephasing modeling anomalous Zeeman splitting ratios beyond Lorentz triplets."
  no_evidence "GKSL two-level doublet model for anomalous Zeeman splitting"

tier 10
axes 2
step 0.04 s
stop at 1.6 s

lindblad_system AnomalousDoublet
  omega 3.6
  drive 1.1
  gamma_relax 0.08
  gamma_dephase 0.12

ask purity = AnomalousDoublet.purity
ask sz = AnomalousDoublet.bloch_z
'''

    # Ep 32: Stark Effect Discovery (Linear Electric Field Shift)
    cat["QM_32_STARK_DISCOVERY.scene"] = '''scene "Ep 32: Stark 1913 Canal-Ray Electric Field Splitting"
  description "Charged oscillator displaced in a uniform static electric field, demonstrating the linear shift in equilibrium that splits Balmer lines."
  no_evidence "classical Stark oscillator analog illustrating equilibrium displacement"

tier 10
axes 2
step 0.005 s
stop at 1.6 s

body BoundE
  mass 1.0 kg
  place (0 m, 0 m)
  velocity (0 m/s, 0.4 m/s)

anchor Core
  place (0 m, 0 m)

potential bind = 0.5 * 14.0 N/m * distance(BoundE, Core)^2
potential e_field = -3.5 kg m/s^2 * BoundE.x

ask shift_x = BoundE.x at 1.6 s
'''

    # Ep 33: Quantum Theory of the Stark Effect (Asymmetric Well)
    cat["QM_33_STARK_QUANTUM_WELL.scene"] = '''scene "Ep 33: Quantum Theory of the Stark Effect (Perturbed Spectrum)"
  description "Sturm-Liouville eigen-spectrum of a perturbed confining well illustrating energy-level shifting under a static electric field."
  no_evidence "general eigen-solver illustrating perturbed Stark level splitting"

tier 10
axes 2
step 0.05 s
stop at 0.5 s

eigen_well StarkWell
  kind anharmonic
  cells 120
  levels 6

ask e0 = StarkWell.ground
ask e1 = StarkWell.first
'''

    # Ep 34: Quantum Theory of the Zeeman Effect (High-Field Precession)
    cat["QM_34_ZEEMAN_QUANTUM_PRECESSION.scene"] = '''scene "Ep 34: Quantum Zeeman Effect (Strong-Field Larmor Coherence)"
  description "Exact GKSL quantum spin dynamics under a strong Zeeman Hamiltonian with minimal dissipation."
  no_evidence "exact Lindblad Zeeman precession dynamics"

tier 10
axes 2
step 0.04 s
stop at 1.8 s

lindblad_system ZeemanSpin
  omega 4.5
  drive 0.5
  gamma_relax 0.02
  gamma_dephase 0.04

ask energy = ZeemanSpin.energy
ask sz = ZeemanSpin.bloch_z
'''

    # Ep 35: Helium Broke Old Quantum Theory (Three-Body Instability)
    cat["QM_35_HELIUM_THREE_BODY.scene"] = '''scene "Ep 35: Helium Three-Body Coulomb Crisis (Old Quantum Theory)"
  description "Two interacting electrons around a charge-+2 nucleus illustrating why Bohr's coplanar ring helium atom fails classically."
  no_evidence "scaled helium three-body Coulomb trajectory"

tier 10
axes 2
step 0.004 s
stop at 1.2 s

body Nucleus
  mass 20.0 kg
  place (0 m, 0 m)
  velocity (0 m/s, 0 m/s)

body Elec1
  mass 1.0 kg
  place (2.5 m, 0 m)
  velocity (0 m/s, 2.2 m/s)

body Elec2
  mass 1.0 kg
  place (-2.5 m, 0 m)
  velocity (0 m/s, -2.0 m/s)

potential ne1 = -16.0 kg m^3/s^2 / distance(Nucleus, Elec1)
potential ne2 = -16.0 kg m^3/s^2 / distance(Nucleus, Elec2)
potential ee = 8.0 kg m^3/s^2 / distance(Elec1, Elec2)

ask e1_x = Elec1.x at 1.2 s
ask e2_x = Elec2.x at 1.2 s
'''

    # Ep 36: Lande Half-Integer Quantum Numbers (Ising Spin Bridge)
    cat["QM_36_LANDE_HALF_INTEGER_SPIN.scene"] = '''scene "Ep 36: Lande Vector Model & Discrete Spin Lattice Bridge"
  description "Discrete 2D spin lattice co-evolved against its thermodynamic continuum limit representing discrete spin multiplicity."
  no_evidence "discrete Ising-to-continuum bridge illustrating half-integer spin multiplicity"

tier 10
axes 2
step 0.05 s
stop at 0.4 s

bridge SpinLattice
  kind lattice_field
  n_discrete 8
  length 1.0

ask disc_err = SpinLattice.discrepancy
'''

    # Ep 37: Einstein-de Haas Gyromagnetic Anomaly (g = 2)
    cat["QM_37_EINSTEIN_DE_HAAS_GYRO.scene"] = '''scene "Ep 37: Einstein-de Haas Gyromagnetic Anomaly (g = 2 Spin Flip)"
  description "Rapidly driven spin flip modeling angular momentum conservation during magnetization reversal (gyromagnetic ratio g = 2)."
  no_evidence "GKSL driven spin-reversal model illustrating Einstein-de Haas g=2 anomaly"

tier 10
axes 2
step 0.04 s
stop at 1.8 s

lindblad_system GyroSpin
  omega 2.0
  drive 2.4
  gamma_relax 0.1
  gamma_dephase 0.08

ask sz = GyroSpin.bloch_z
ask purity = GyroSpin.purity
'''

    # Ep 38: Uhlenbeck-Goudsmit Electron Spin (Mid-Run Field Flip)
    cat["QM_38_ELECTRON_SPIN_DECOHERENCE.scene"] = '''scene "Ep 38: Uhlenbeck-Goudsmit Electron Spin & Relaxation"
  description "Full GKSL open-system spin qubit capturing coherent Larmor precession, radiative relaxation (T1), and pure dephasing (T2)."
  no_evidence "canonical GKSL electron spin dynamics honoring Uhlenbeck-Goudsmit 1925"

tier 10
axes 2
step 0.04 s
stop at 2.0 s

lindblad_system ElectronSpin
  omega 3.2
  drive 1.0
  gamma_relax 0.18
  gamma_dephase 0.25

ask purity_end = ElectronSpin.purity
ask entropy_end = ElectronSpin.entropy
ask sz_end = ElectronSpin.bloch_z
'''

    # Bonus Counterfactual Bent-Universe QM Worlds (2 -> total 40!)
    cat["QM_BEND_BOHR_INV_CUBE.scene"] = '''scene "Counterfactual QM: Bohr Atom with 1/r^3 Gravity/Force Bend (A5.3=3)"
  description "Alternate-universe atomic orbit where the central force switches mid-run from 1/r^2 to 1/r^3 (A5.3=3), breaking stable closed shells."
  no_evidence "counterfactual bent-universe central force law test"

tier 5
axes 2
planet none
gravitation on
step 0.01 s
stop at 2.5 s

body Nucleus
  mass 1.0e11 kg
  place (0 m, 0 m)
  velocity (0 m/s, 0 m/s)

body Electron
  mass 1.0 kg
  place (10 m, 0 m)
  velocity (0 m/s, 0.82 m/s)

bend A5.3 3 at 1.0 s

ask fx = Electron.x at 2.5 s
ask fy = Electron.y at 2.5 s
'''

    cat["QM_BEND_GPE_ATTRACTIVE_COLLAPSE.scene"] = '''scene "Counterfactual QM: Strongly Attractive Nonlinear GPE Condensate"
  description "2D Gross-Pitaevskii condensate with strong attractive nonlinearity (g = -4.0) forming a self-focusing bright soliton pulse."
  no_evidence "counterfactual strongly attractive 2D GPE wavepacket"

tier 10
axes 2
step 0.025 s
stop at 0.35 s

gpe_field BrightBEC
  nx 16
  ny 16
  nz 1
  length 8.0
  g -4.0
  trap 0.6
  momentum 0.4

ask q_norm = BrightBEC.norm
'''

    # ------------------------------------------------------------------
    # Phase 3 Expansion: 96 additional lecture-guided diverse QM worlds
    # (sweeps, classical-vs-quantum contrasts, multi-physics, bent laws)
    # ------------------------------------------------------------------

    # Arc I (Ep 01-05): Cavity eigen-modes, photoelectric sweeps, Millikan & Compton angles (20)
    for idx, (kind, cells, levels, tag) in enumerate([
        ("harmonic", 80, 4, "LOWRES"),
        ("harmonic", 160, 8, "HIGHRES"),
        ("anharmonic", 100, 6, "ANHARMONIC"),
        ("anharmonic", 150, 8, "ANHARMONIC_HI"),
    ], 1):
        cat[f"QM_01_CAVITY_SWEEP_{tag}_{idx:02d}.scene"] = f'''scene "Ep 01 Sweep: Cavity Eigen-Spectrum ({kind}, cells={cells}, levels={levels})"
  description "Sturm-Liouville cavity mode spectrum resolving discrete energy spacing under {kind} confinement ({cells} cells)."
  no_evidence "cavity quantization resolution and potential-shape sweep"

tier 10
axes 2
step 0.05 s
stop at 0.5 s

eigen_well Cavity_{idx}
  kind {kind}
  cells {cells}
  levels {levels}

ask e0 = Cavity_{idx}.ground
ask e1 = Cavity_{idx}.first
ask e2 = Cavity_{idx}.second
'''

    for idx, (mom, trap, label) in enumerate([
        (0.6, 0.4, "SUBTHRESHOLD"),
        (1.4, 0.3, "NEAR_THRESHOLD"),
        (2.8, 0.15, "ABOVE_THRESHOLD"),
        (4.0, 0.25, "HIGH_FREQ"),
        (1.8, 0.8, "STRONG_BIND"),
    ], 1):
        cat[f"QM_02_PHOTO_THRESHOLD_{label}_{idx:02d}.scene"] = f'''scene "Ep 02 Sweep: Photoelectric Threshold ({label}, p={mom}, trap={trap})"
  description "1D TDSE wavepacket driven with momentum {mom} against a confining barrier (trap={trap}), probing Einstein's linear threshold."
  no_evidence "photoelectric momentum-vs-binding threshold sweep"

tier 10
axes 1
step 0.02 s
stop at 0.45 s

gpe_field PhotoPsi
  nx 64
  ny 1
  nz 1
  length 12.0
  g 0.0
  trap {trap}
  momentum {mom}

ask q_norm = PhotoPsi.norm
ask q_pos = PhotoPsi.position
'''

    for idx, (drag, e_bal, y0) in enumerate([
        (4.0, 2.0, 0.4),
        (10.0, 5.0, 0.6),
        (6.0, 9.81, 0.2),
        (12.0, 11.5, 0.1),
    ], 1):
        cat[f"QM_03_MILLIKAN_BALANCE_{idx:02d}.scene"] = f'''scene "Ep 03 Sweep: Millikan Oil Drop Balance (drag={drag}, F_E={e_bal})"
  description "Charged droplet moving under gravity, opposing electric force {e_bal} N, and Stokes viscous drag {drag} kg/s."
  no_evidence "Millikan oil-drop viscous terminal velocity sweep"

tier 10
axes 2
step 0.005 s
stop at 0.8 s

body Droplet
  mass 1.0 kg
  place (0 m, {y0} m)
  velocity (0 m/s, 0 m/s)

anchor Origin
  place (0 m, 0 m)

potential grav_net = {round(9.81 - e_bal, 4)} m/s^2 * 1.0 kg * Droplet.y
dissipation stokes = 0.5 * {drag} kg/s * dot(Droplet.v, Droplet.v)

ask y_end = Droplet.y at 0.8 s
'''

    for idx, (mom, trap) in enumerate([
        (2.0, 0.5),
        (3.8, 0.5),
        (4.8, 0.6),
    ], 1):
        cat[f"QM_04_STOPPING_POT_{idx:02d}.scene"] = f'''scene "Ep 04 Sweep: Millikan Stopping Potential (p={mom}, trap={trap})"
  description "Photoelectron wavepacket testing stopping-potential scaling with incident frequency proxy p={mom}."
  no_evidence "Millikan 1916 photoelectric linear stopping-potential sweep"

tier 10
axes 1
step 0.02 s
stop at 0.4 s

gpe_field PhotoE
  nx 64
  ny 1
  nz 1
  length 12.0
  g 0.0
  trap {trap}
  momentum {mom}

ask q_norm = PhotoE.norm
ask q_pos = PhotoE.position
'''

    for idx, (b_imp, v0, m_proj, label) in enumerate([
        (0.05, 7.0, 0.2, "BACKSCATTER"),
        (0.35, 6.5, 0.25, "MID_ANGLE"),
        (0.85, 6.0, 0.2, "RIGHT_ANGLE"),
        (1.6, 5.5, 0.15, "GRAZING"),
    ], 1):
        cat[f"QM_05_COMPTON_{label}_{idx:02d}.scene"] = f'''scene "Ep 05 Sweep: Compton Scattering ({label}, b={b_imp} m)"
  description "Two-body elastic recoil at impact parameter b={b_imp} m and speed {v0} m/s probing angle-dependent Compton momentum transfer."
  no_evidence "Compton 1923 scattering-angle impact-parameter sweep"

tier 10
axes 2
step 0.005 s
stop at 1.2 s

body PhotonProxy
  mass {m_proj} kg
  place (-4 m, {b_imp} m)
  velocity ({v0} m/s, 0 m/s)

body Electron
  mass 1.0 kg
  place (0 m, 0 m)
  velocity (0 m/s, 0 m/s)

potential scatter = 2.5 kg m^3/s^2 / distance(PhotonProxy, Electron)

ask ex_end = Electron.x at 1.2 s
ask py_end = PhotonProxy.y at 1.2 s
'''

    # Arc II (Ep 06-12): Bohr orbits, Pickering isotopes, correspondence, Franck-Hertz, Sommerfeld, Stern-Gerlach (20)
    for idx, (r0, v0, label) in enumerate([
        (8.0, 0.91, "INNER_N1"),
        (12.0, 0.74, "OUTER_N2"),
        (10.0, 0.65, "ELLIPTICAL"),
    ], 1):
        cat[f"QM_06_BOHR_ORBIT_{label}_{idx:02d}.scene"] = f'''scene "Ep 06 Sweep: Bohr Atom Orbit ({label}, r0={r0} m)"
  description "Central Coulomb trajectory starting at r0={r0} m, v0={v0} m/s contrasting circular and elliptical quantized shells."
  no_evidence "Bohr 1913 orbital radius and eccentricity sweep"

tier 5
axes 2
planet none
gravitation on
step 0.01 s
stop at 3.0 s

body Proton
  mass 1.0e11 kg
  place (0 m, 0 m)
  velocity (0 m/s, 0 m/s)

body Electron
  mass 1.0 kg
  place ({r0} m, 0 m)
  velocity (0 m/s, {v0} m/s)

ask fx = Electron.x at 3.0 s
ask fy = Electron.y at 3.0 s
'''

    for idx, (m_nuc, z_k, label) in enumerate([
        (4.0, 20.0, "LIGHT_HYDROGEN"),
        (8.0, 20.0, "DEUTERIUM_PROXY"),
        (28.0, 40.0, "LI_DOUBLE_ION"),
    ], 1):
        cat[f"QM_07_REDUCED_MASS_{label}_{idx:02d}.scene"] = f'''scene "Ep 07 Sweep: Reduced-Mass Recoil ({label}, M={m_nuc} kg)"
  description "Finite nuclear mass {m_nuc} kg orbiting with an electron under coupling {z_k}, capturing Bohr's Pickering reduced-mass shift."
  no_evidence "isotopic and Z-scaled reduced-mass Coulomb orbit sweep"

tier 10
axes 2
step 0.005 s
stop at 2.4 s

body Nucleus
  mass {m_nuc} kg
  place (-0.15 m, 0 m)
  velocity (0 m/s, -0.12 m/s)

body Electron
  mass 1.0 kg
  place (3.2 m, 0 m)
  velocity (0 m/s, 2.5 m/s)

potential coulomb = -{z_k} kg m^3/s^2 / distance(Nucleus, Electron)

ask nuc_y = Nucleus.y at 2.4 s
ask el_x = Electron.x at 2.4 s
'''

    for idx, (trap, mom, label) in enumerate([
        (0.4, 1.0, "LOW_N"),
        (1.5, 3.0, "HIGH_N_COHERENT"),
        (2.2, 4.2, "SEMICLASSICAL"),
    ], 1):
        cat[f"QM_08_CORRESPONDENCE_{label}_{idx:02d}.scene"] = f'''scene "Ep 08 Sweep: Correspondence Principle ({label}, trap={trap}, p={mom})"
  description "Coherent harmonic wavepacket oscillating with momentum {mom} in trap {trap}, demonstrating quantum-to-classical centroid tracking."
  no_evidence "Bohr correspondence principle high-quantum-number sweep"

tier 10
axes 1
step 0.02 s
stop at 0.55 s

gpe_field CohWave
  nx 64
  ny 1
  nz 1
  length 12.0
  g 0.0
  trap {trap}
  momentum {mom}

ask norm_end = CohWave.norm
ask centroid = CohWave.position
'''

    for idx, (cells, levels) in enumerate([(80, 4), (160, 7)], 1):
        cat[f"QM_09_FRANCK_HERTZ_COULOMB_{idx:02d}.scene"] = f'''scene "Ep 09 Sweep: Radial Atomic Excitation Levels (cells={cells}, levels={levels})"
  description "Radial Sturm-Liouville bound states demonstrating discrete excitation thresholds analogous to Franck-Hertz mercury vapor jumps."
  no_evidence "Franck-Hertz discrete energy level convergence sweep"

tier 10
axes 2
step 0.05 s
stop at 0.5 s

eigen_well AtomWell
  kind radial_coulomb
  cells {cells}
  levels {levels}

ask e0 = AtomWell.ground
ask e1 = AtomWell.first
ask e2 = AtomWell.second
'''

    for idx, (pwr, v0, label) in enumerate([
        (3, 0.78, "ECCENTRIC_N3"),
        (3, 0.96, "HIGH_V_N3"),
        (4, 0.85, "STRONG_REL_N4"),
        (3, 0.88, "MIDRUN_SWITCH"),
    ], 1):
        bend_line = f"bend A5.3 {pwr} at 1.0 s" if label == "MIDRUN_SWITCH" else f"bend A5.3 {pwr}"
        cat[f"QM_10_SOMMERFELD_{label}_{idx:02d}.scene"] = f'''scene "Ep 10 Sweep: Sommerfeld Rosette ({label}, 1/r^{pwr})"
  description "Precessing central-force rosette with bend exponent A5.3={pwr} and tangential speed {v0} m/s."
  no_evidence "Sommerfeld 1916 relativistic precession sweep"

tier 5
axes 2
planet none
gravitation on
step 0.008 s
stop at 3.0 s

{bend_line}

body Nucleus
  mass 1.1e11 kg
  place (0 m, 0 m)
  velocity (0 m/s, 0 m/s)

body Electron
  mass 1.0 kg
  place (10 m, 0 m)
  velocity (0 m/s, {v0} m/s)

ask fx = Electron.x at 3.0 s
ask fy = Electron.y at 3.0 s
'''

    for idx, (om, drv, gr, gd) in enumerate([
        (1.5, 0.2, 0.01, 0.02),
        (2.8, 0.9, 0.08, 0.35),
        (4.2, 1.5, 0.20, 0.12),
    ], 1):
        cat[f"QM_11_STERN_GERLACH_SPIN_{idx:02d}.scene"] = f'''scene "Ep 11 Sweep: Stern-Gerlach Spin Evolution (omega={om}, dephase={gd})"
  description "Two-level spin state evolving under field frequency {om}, drive {drv}, relaxation {gr}, and dephasing {gd}."
  no_evidence "Stern-Gerlach spin decoherence regime sweep"

tier 10
axes 2
step 0.04 s
stop at 1.6 s

lindblad_system SpinSG
  omega {om}
  drive {drv}
  gamma_relax {gr}
  gamma_dephase {gd}

ask purity = SpinSG.purity
ask sz = SpinSG.bloch_z
ask entropy = SpinSG.entropy
'''

    for idx, (grad, vx) in enumerate([(0.9, 3.5), (3.0, 5.0)], 1):
        cat[f"QM_12_SG_BEAM_GRAD_{idx:02d}.scene"] = f'''scene "Ep 12 Sweep: Stern-Gerlach Beam Split (grad={grad}, vx={vx} m/s)"
  description "Opposite-spin silver beam branches deflected symmetrically by magnetic gradient force {grad} N at beam speed {vx} m/s."
  no_evidence "Stern-Gerlach gradient strength sweep"

tier 10
axes 2
step 0.005 s
stop at 1.4 s

body SpinUp
  mass 1.0 kg
  place (0 m, 0.04 m)
  velocity ({vx} m/s, 0 m/s)

body SpinDown
  mass 1.0 kg
  place (0 m, -0.04 m)
  velocity ({vx} m/s, 0 m/s)

potential f_up = -{grad} kg m/s^2 * SpinUp.y
potential f_dn = {grad} kg m/s^2 * SpinDown.y

ask up_y = SpinUp.y at 1.4 s
ask dn_y = SpinDown.y at 1.4 s
'''

    # Arc III (Ep 13-18): Wave-particle duality, de Broglie 1D/2D/3D, bridges, Klein tunneling (20)
    for idx, (nz, bc, er) in enumerate([
        (1, "absorbing", 1.0),
        (1, "periodic", 2.25),
        (8, "pec", 1.0),
        (8, "absorbing", 1.8),
    ], 1):
        axes = 3 if nz > 1 else 2
        nx = 8 if nz > 1 else 18
        cat[f"QM_13_MAXWELL_DUALITY_{axes}D_{bc.upper()}_{idx:02d}.scene"] = f'''scene "Ep 13 Sweep: {axes}D Maxwell Cavity Interference ({bc}, eps_r={er})"
  description "Yee FDTD {axes}D electromagnetic cavity with {bc} boundaries and dielectric permittivity eps_r={er}."
  no_evidence "wave-particle duality {axes}D Maxwell cavity sweep"

tier 10
axes {axes}
step 0.025 s
stop at 0.25 s

maxwell_fdtd DualityEM
  nx {nx}
  ny {nx}
  nz {nz}
  length 1.0
  eps_r {er}
  omega_p 0.0
  gamma_d 0.0
  boundary {bc}
  amplitude 1.0

ask em_e = DualityEM.energy
ask c_max = DualityEM.max_speed
'''

    for idx, (g_val, trap, mom, label) in enumerate([
        (0.0, 0.0, 3.6, "FAST_FREE"),
        (-1.8, 0.0, 1.5, "ATTRACTIVE_SOLITON"),
        (2.4, 0.3, 1.2, "REPULSIVE_BEC"),
    ], 1):
        cat[f"QM_15_DE_BROGLIE_{label}_{idx:02d}.scene"] = f'''scene "Ep 15 Sweep: de Broglie Packet ({label}, g={g_val}, p={mom})"
  description "1D matter-wave propagation contrasting free spreading, bright solitons, and repulsive dispersion (g={g_val})."
  no_evidence "de Broglie matter-wave nonlinearity and momentum sweep"

tier 10
axes 1
step 0.02 s
stop at 0.48 s

gpe_field MatterPsi
  nx 64
  ny 1
  nz 1
  length 14.0
  g {g_val}
  trap {trap}
  momentum {mom}

ask norm_val = MatterPsi.norm
ask pos_val = MatterPsi.position
'''

    for idx, (nx, ny, nz, g_val, trap) in enumerate([
        (12, 12, 1, 1.2, 0.6),
        (12, 12, 1, -1.2, 1.0),
        (8, 8, 8, 0.0, 0.6),
    ], 1):
        axes = 3 if nz > 1 else 2
        dt = 0.04 if nz > 1 else 0.025
        stop = 0.2 if nz > 1 else 0.35
        cat[f"QM_16_DE_BROGLIE_{axes}D_{idx:02d}.scene"] = f'''scene "Ep 16 Sweep: {axes}D Standing Matter Wave (g={g_val}, trap={trap})"
  description "{axes}D TDSE / Gross-Pitaevskii standing matter-wave modes inside a harmonic trap ({trap})."
  no_evidence "de Broglie {axes}D standing-wave confinement sweep"

tier 10
axes {axes}
step {dt} s
stop at {stop} s

gpe_field RingPsi
  nx {nx}
  ny {ny}
  nz {nz}
  length 8.0
  g {g_val}
  trap {trap}
  momentum 0.8

ask norm_end = RingPsi.norm
'''

    for idx, (n_disc, mode) in enumerate([(12, 2), (16, 3), (32, 6), (40, 8)], 1):
        cat[f"QM_17_BRIDGE_DISPERSION_{idx:02d}.scene"] = f'''scene "Ep 17 Sweep: Discrete-Continuous Wave Bridge (N={n_disc}, mode={mode})"
  description "Co-evolves a {n_disc}-mass lattice against the continuum wave PDE at mode {mode} to quantify Brillouin dispersion error."
  no_evidence "Maupertuis-Fermat discrete-to-continuum dispersion sweep"

tier 10
axes 1
step 0.001 s
stop at 0.05 s

bridge WaveBridge
  kind spring_wave
  n_discrete {n_disc}
  length 1.0
  mode {mode}

ask l2_err = WaveBridge.discrepancy
ask disp = WaveBridge.dispersion_error
'''

    for idx, (mass, step_h, label) in enumerate([
        (1.0, 0.5, "SUBCRITICAL"),
        (1.0, 2.2, "NEAR_THRESHOLD"),
        (1.0, 4.5, "KLEIN_SUPERCRITICAL"),
        (0.6, 3.0, "LIGHT_SPINOR"),
        (1.6, 4.0, "HEAVY_SPINOR"),
        (1.0, 0.0, "FREE_ZITTER"),
    ], 1):
        cat[f"QM_18_DIRAC_{label}_{idx:02d}.scene"] = f'''scene "Ep 18 Sweep: 1D Dirac Spinor ({label}, m={mass}, V0={step_h})"
  description "Unitary 1D Dirac spinor hitting potential step V0={step_h} with mass m={mass}, resolving Klein tunneling vs reflection."
  no_evidence "1D Dirac relativistic barrier and Klein paradox sweep"

tier 10
axes 1
step 0.02 s
stop at 0.36 s

dirac_field DiracPsi
  cells 64
  length 16.0
  mass {mass}
  step_height {step_h}

ask norm_end = DiracPsi.norm
ask pos_end = DiracPsi.position
'''

    # Arc IV (Ep 19-28): Einstein A/B, Drude/Ladenburg, Kramers orchestra, BKS, Heisenberg, 3-body (18)
    for idx, (drv, gr, gd, label) in enumerate([
        (0.15, 0.6, 0.05, "SPONTANEOUS_DOM"),
        (2.8, 0.15, 0.05, "SATURATED_DRIVE"),
        (1.2, 0.25, 0.8, "STRONG_DEPHASE"),
    ], 1):
        cat[f"QM_19_EINSTEIN_AB_{label}_{idx:02d}.scene"] = f'''scene "Ep 19 Sweep: Einstein A/B Balance ({label}, drive={drv}, A={gr})"
  description "Open two-level atom contrasting spontaneous emission rate {gr}, stimulated drive {drv}, and dephasing {gd}."
  no_evidence "Einstein 1917 A/B steady-state inversion sweep"

tier 10
axes 2
step 0.04 s
stop at 1.8 s

lindblad_system AtomAB
  omega 2.2
  drive {drv}
  gamma_relax {gr}
  gamma_dephase {gd}

ask sz = AtomAB.bloch_z
ask purity = AtomAB.purity
ask energy = AtomAB.energy
'''

    for idx, (er, wp, gd, bc) in enumerate([
        (1.8, 0.8, 0.1, "periodic"),
        (2.5, 2.8, 0.4, "absorbing"),
        (3.2, 4.0, 0.6, "pec"),
        (1.3, 1.8, 0.05, "periodic"),
    ], 1):
        cat[f"QM_20_DISPERSION_DRUDE_{idx:02d}.scene"] = f'''scene "Ep 20-21 Sweep: Dispersive Drude/Ladenburg Cavity (wp={wp}, gd={gd})"
  description "2D Maxwell FDTD wave in a dispersive medium (eps_r={er}, omega_p={wp}, gamma_d={gd}, {bc} BC)."
  no_evidence "Drude-Lorentz / Ladenburg quantum dispersion sweep"

tier 10
axes 2
step 0.02 s
stop at 0.26 s

maxwell_fdtd DispEM
  nx 18
  ny 18
  nz 1
  length 1.0
  eps_r {er}
  omega_p {wp}
  gamma_d {gd}
  boundary {bc}
  amplitude 1.0

ask em_energy = DispEM.energy
ask max_c = DispEM.max_speed
'''

    for idx, (k_coup, y1) in enumerate([(1.5, 0.45), (9.0, 0.5)], 1):
        cat[f"QM_22_VIRTUAL_ORCHESTRA_{idx:02d}.scene"] = f'''scene "Ep 22 Sweep: Kramers Virtual Orchestra (k_couple={k_coup} N/m)"
  description "Four coupled transition-analog oscillators exchanging energy across normal modes (coupling {k_coup} N/m)."
  no_evidence "Kramers virtual oscillator normal-mode beating sweep"

tier 10
axes 2
step 0.005 s
stop at 2.2 s

body M1
  mass 1.0 kg
  place (-2.0 m, {y1} m)
  velocity (0 m/s, 0 m/s)

body M2
  mass 1.0 kg
  place (-0.6 m, 0 m)
  velocity (0 m/s, 0 m/s)

body M3
  mass 1.0 kg
  place (0.6 m, 0 m)
  velocity (0 m/s, 0 m/s)

body M4
  mass 1.0 kg
  place (2.0 m, {-y1} m)
  velocity (0 m/s, 0 m/s)

potential kw1 = 0.5 * 8.0 N/m * M1.y^2
potential kc1 = 0.5 * {k_coup} N/m * (M2.y - M1.y)^2
potential kc2 = 0.5 * {k_coup} N/m * (M3.y - M2.y)^2
potential kc3 = 0.5 * {k_coup} N/m * (M4.y - M3.y)^2
potential kw2 = 0.5 * 8.0 N/m * M4.y^2

ask y3_end = M3.y at 2.2 s
'''

    for idx, damp in enumerate([0.0, 0.25, 1.8], 1):
        cat[f"QM_23_BKS_DISSIPATION_{idx:02d}.scene"] = f'''scene "Ep 23 Sweep: BKS Conservation Contrast (damping={damp} kg/s)"
  description "Compares exact energy conservation (damping=0) against BKS-style statistical dissipation (damping={damp} kg/s)."
  no_evidence "BKS energy conservation vs dissipation contrast"

tier 10
axes 2
step 0.005 s
stop at 2.0 s

body Mode
  mass 1.0 kg
  place (0.8 m, 0 m)
  velocity (0 m/s, 0 m/s)

anchor Origin
  place (0 m, 0 m)

potential spring = 0.5 * 14.0 N/m * distance(Mode, Origin)^2
dissipation loss = 0.5 * {damp} kg/s * dot(Mode.v, Mode.v)

ask x_end = Mode.x at 2.0 s
'''

    for idx, (lam, x0, label) in enumerate([
        (0.0, 1.0, "HARMONIC_REF"),
        (1.5, 1.1, "WEAK_QUARTIC"),
        (8.0, 1.2, "STRONG_QUARTIC"),
        (16.0, 1.0, "ULTRA_NONLINEAR"),
    ], 1):
        cat[f"QM_25_HEISENBERG_{label}_{idx:02d}.scene"] = f'''scene "Ep 25 Sweep: Heisenberg Umdeutung ({label}, lambda={lam})"
  description "Anharmonic quartic oscillator V = 0.5*9*x^2 + 0.25*{lam}*x^4 illustrating nonlinear overtone multiplication rules."
  no_evidence "Heisenberg 1925 Umdeutung quartic coupling sweep"

tier 10
axes 2
step 0.004 s
stop at 2.2 s

body OscQ
  mass 1.0 kg
  place ({x0} m, 0 m)
  velocity (0 m/s, 0 m/s)

anchor Origin
  place (0 m, 0 m)

potential quad = 0.5 * 9.0 N/m * OscQ.x^2
potential quart = 0.25 * {lam} kg/(m^2 s^2) * OscQ.x^4

ask xf = OscQ.x at 2.2 s
'''

    for idx, (vx, vy) in enumerate([(0.2, 0.45), (0.35, 0.55)], 1):
        cat[f"QM_27_THREE_BODY_CHAOS_{idx:02d}.scene"] = f'''scene "Ep 27 Sweep: Non-Integrable Three-Body Orbit (vx={vx}, vy={vy})"
  description "Three mutually gravitating masses exhibiting sensitivity to initial conditions that breaks Bohr-Sommerfeld action-angle rules."
  no_evidence "Poincare three-body non-integrability sweep"

tier 5
axes 2
planet none
gravitation on
step 0.005 s
stop at 2.0 s

body A
  mass 1.0e10 kg
  place (-1.1 m, 0 m)
  velocity ({vx} m/s, {vy} m/s)

body B
  mass 1.0e10 kg
  place (1.1 m, 0 m)
  velocity ({vx} m/s, {vy} m/s)

body C
  mass 1.0e10 kg
  place (0 m, 0 m)
  velocity ({-2.0 * vx} m/s, {-2.0 * vy} m/s)

ask ax = A.x at 2.0 s
ask cx = C.x at 2.0 s
'''

    # Arc V (Ep 29-38): Solar MHD/Vlasov, Zeeman, Stark, Helium HF, Lande, Einstein-de Haas, Vibro-acoustic cavity (18)
    for idx, (mode, bx, eta) in enumerate([
        ("alfven", 0.6, 0.0),
        ("alfven", 1.8, 0.002),
        ("brio_wu", 0.75, 0.0),
    ], 1):
        dt = 0.0025 if mode == "brio_wu" else 0.004
        stop = 0.08 if mode == "brio_wu" else 0.16
        cat[f"QM_30_SOLAR_MHD_{mode.upper()}_{idx:02d}.scene"] = f'''scene "Ep 30 Sweep: Solar Sunspot MHD ({mode}, Bx={bx}, eta={eta})"
  description "1D ideal/resistive MHD simulation modeling magnetized solar plasma probed by Hale's 1908 Zeeman observations."
  no_evidence "Hale 1908 solar sunspot MHD sweep"

tier 10
axes 1
step {dt} s
stop at {stop} s

plasma_mhd Corona
  cells 48
  length 1.0
  mode {mode}
  bx {bx}
  eta {eta}

ask tot_e = Corona.energy
ask mag_e = Corona.magnetic_energy
'''

    for idx, mode in enumerate(["landau", "two_stream"], 1):
        cat[f"QM_30_SOLAR_VLASOV_{mode.upper()}_{idx:02d}.scene"] = f'''scene "Ep 30 Sweep: Solar Kinetic Plasma Vlasov-Poisson ({mode})"
  description "1D1V collisionless kinetic plasma simulation capturing {mode} wave-particle dynamics."
  no_evidence "kinetic plasma Vlasov-Poisson companion to solar magnetism"

tier 10
axes 2
step 0.1 s
stop at 1.4 s

vlasov_plasma SolarKin
  nx 18
  nv 18
  length 12.56637
  mode {mode}

ask ee = SolarKin.electric_energy
ask ke = SolarKin.kinetic_energy
'''

    for idx, (om, drv) in enumerate([(1.2, 0.4), (5.0, 1.8)], 1):
        cat[f"QM_31_ANOMALOUS_ZEEMAN_{idx:02d}.scene"] = f'''scene "Ep 31 Sweep: Anomalous Zeeman Doublet (omega={om}, drive={drv})"
  description "Driven open quantum doublet resolving strong- vs weak-field Zeeman precession regimes."
  no_evidence "Preston anomalous Zeeman field-strength sweep"

tier 10
axes 2
step 0.04 s
stop at 1.6 s

lindblad_system Doublet
  omega {om}
  drive {drv}
  gamma_relax 0.06
  gamma_dephase 0.10

ask purity = Doublet.purity
ask sz = Doublet.bloch_z
'''

    for idx, e_str in enumerate([1.5, 6.0, 10.0], 1):
        cat[f"QM_32_STARK_FIELD_{idx:02d}.scene"] = f'''scene "Ep 32 Sweep: Stark Electric Field Shift (F_E={e_str} N)"
  description "Charged bound oscillator displaced linearly by static electric field force {e_str} N."
  no_evidence "Stark 1913 canal-ray electric-field strength sweep"

tier 10
axes 2
step 0.005 s
stop at 1.5 s

body BoundE
  mass 1.0 kg
  place (0 m, 0 m)
  velocity (0 m/s, 0.35 m/s)

anchor Core
  place (0 m, 0 m)

potential bind = 0.5 * 14.0 N/m * distance(BoundE, Core)^2
potential e_ext = -{e_str} kg m/s^2 * BoundE.x

ask sx = BoundE.x at 1.5 s
'''

    for idx, (cells, levels) in enumerate([(100, 4), (160, 6)], 1):
        cat[f"QM_35_HELIUM_HF_{idx:02d}.scene"] = f'''scene "Ep 35 Sweep: Helium Hartree-Fock Eigen-Solver (cells={cells})"
  description "Self-consistent radial Hartree-Fock ground-state solver for two-electron helium beyond Bohr's coplanar ring."
  no_evidence "helium Hartree-Fock self-consistent field sweep"

tier 10
axes 2
step 0.05 s
stop at 0.5 s

eigen_well HeliumSCF
  kind helium_hf
  cells {cells}
  levels {levels}

ask e0 = HeliumSCF.ground
'''

    for idx, (cmode, strength) in enumerate([("two_way", 0.1), ("one_way", 0.1)], 1):
        cat[f"QM_36_PIC_CHARGE_COUPLE_{cmode.upper()}_{idx:02d}.scene"] = f'''scene "Ep 36 Bridge: Discrete Charge to Maxwell PIC ({cmode})"
  description "Co-evolves a discrete moving charge against 2D Yee Maxwell FDTD in {cmode} coupling mode, auditing back-reaction model error."
  no_evidence "discrete-charge to continuum Maxwell PIC bridge"

tier 10
axes 2
step 0.02 s
stop at 0.24 s

bridge ChargePic
  kind charge_pic
  n_discrete 16
  length 2.0
  coupling_mode {cmode}

ask pic_e = ChargePic.energy
ask pic_err = ChargePic.model_error
'''

    for idx, (damp, drive_k) in enumerate([(0.3, 2.0), (1.2, 4.0)], 1):
        cat[f"QM_37_EDH_TORSION_{idx:02d}.scene"] = f'''scene "Ep 37 Sweep: Einstein-de Haas Torsional Recoil (damp={damp}, k={drive_k})"
  description "Damped torsional pendulum modeling the resonant iron cylinder suspension used by Einstein and de Haas (1915)."
  no_evidence "Einstein-de Haas resonant torsional oscillator model"

tier 10
axes 2
step 0.005 s
stop at 2.0 s

body IronCylinder
  mass 1.0 kg
  place (0.5 m, 0 m)
  velocity (0 m/s, 0.2 m/s)

anchor Wire
  place (0 m, 0 m)

potential twist = 0.5 * {drive_k} N/m * distance(IronCylinder, Wire)^2
dissipation air = 0.5 * {damp} kg/s * dot(IronCylinder.v, IronCylinder.v)

ask x_end = IronCylinder.x at 2.0 s
'''

    cat["QM_38_CAVITY_ACOUSTIC_ANALOG.scene"] = '''scene "Ep 38 Analog: Vibro-Acoustic Standing Mode & Microphone Probe"
  description "Two-way coupled elastic plate and 2D acoustic cavity illustrating macroscopic standing-wave mode quantization with WAV probe."
  no_evidence "macroscopic standing-wave vibro-acoustic analog with virtual microphone"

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

acoustic_box Cavity
  nx 20
  ny 20
  sound_speed 343.0
  length 1.0
  amplitude 1.2
  boundary rigid

couple PlateCavity
  source Plate
  target Cavity
  mode two_way
  strength 0.1

microphone MicMode
  target Cavity
  x 0.72
  y 0.5
  sample_rate 44100

ask cav_e = Cavity.energy
ask mic_rms = MicMode.rms_pressure
ask err = PlateCavity.model_error
'''

    cat["QM_BEND_FORCE_QUARTIC_MIDRUN.scene"] = '''scene "Counterfactual QM: Mid-Run Central Force Bend to 1/r^4 at t=1.2 s"
  description "Planetary-analog electron orbit switching mid-run from inverse-square to 1/r^4 (A5.3=4), demonstrating rapid spiral instability."
  no_evidence "counterfactual mid-run A5.3=4 assumption bend"

tier 5
axes 2
planet none
gravitation on
step 0.01 s
stop at 2.5 s

body Nucleus
  mass 1.0e11 kg
  place (0 m, 0 m)
  velocity (0 m/s, 0 m/s)

body Electron
  mass 1.0 kg
  place (10 m, 0 m)
  velocity (0 m/s, 0.84 m/s)

bend A5.3 4 at 1.2 s

ask fx = Electron.x at 2.5 s
ask fy = Electron.y at 2.5 s
'''
    return cat


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cat = build_qm_catalog()
    for fname, src in cat.items():
        (OUT_DIR / fname).write_text(src, encoding="utf-8")
    print(f"Wrote {len(cat)} QM series worlds to {OUT_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
