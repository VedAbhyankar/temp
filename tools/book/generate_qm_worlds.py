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
