"""Generate 220 distinct, cross-domain, cross-assumption `.scene` worlds into `worlds/library/`.

Covers 12 scientific families ranging from introductory kinematics and FBDs through nonlinear chaos,
Hamiltonian mechanics, astrophysics, special/general relativity, universe bends, continuum field PDEs,
2D Navier-Stokes fluids, 2D FDTD acoustics, 1+1D Dirac spinors, atomic Hartree-Fock eigensolvers,
QED/QCD RG flow, non-Abelian U(1)/Z(N)/SU(2)/SU(3) lattice gauge theory, and 3+1 BSSN punctures.

Every generated world is verified with `simulation.language.pipeline.check` before being kept.
"""

from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from simulation.language import pipeline as lang_pipeline

OUT_DIR = ROOT / "worlds" / "library"


def _build_catalog() -> dict[str, str]:
    scenes: dict[str, str] = {}

    # 1. Basic kinematics & projectiles across planets/gravity and launch angles (18)
    for planet, g_desc, grav_line in (
        ("earth", "Earth", "planet earth"),
        ("moon", "Moon", "planet moon"),
        ("jupiter", "Jupiter (g = 24.79 m/s^2)", "gravity (0, -24.79) m/s^2"),
    ):
        for ang, v0 in ((25, 18), (45, 22), (65, 20)):
            key = f"LIB_KIN_PROJECTILE_{planet.upper()}_{ang}DEG.scene"
            tier_num = 3 if planet == "jupiter" else 1
            scenes[key] = f'''scene "Projectile launch at {ang} deg on {g_desc}"
  description "A 1 kg projectile launched at {v0} m/s and {ang} degrees under {g_desc} gravity, resting when it returns to y = 0 m."
  no_evidence "idealized vacuum projectile benchmark on {g_desc}"

tier {tier_num}

axes 2
step 0.005 s
{grav_line}

body Ball
  mass 1 kg
  place (0, 0) m
  velocity polar({v0} m/s, {ang} deg)

watch land: Ball.y reaches 0 m
stop when land

ask range_x = Ball.x at land
ask flight_time = land.time
'''
    for h0, m0 in ((5, 1), (12, 2), (25, 5), (40, 0.5), (60, 10), (80, 3), (15, 4), (30, 1.5), (50, 2.5)):
        key = f"LIB_KIN_FREEFALL_H{h0}_M{str(m0).replace('.', 'p')}.scene"
        scenes[key] = f'''scene "Vertical free fall from {h0} m with {m0} kg mass"
  description "A {m0} kg body dropped from rest at height {h0} m under Earth gravity, demonstrating mass-independent fall time."
  no_evidence "idealized vertical free-fall benchmark"

tier 1

axes 2
step 0.005 s
planet earth

body Drop
  mass {m0} kg
  place (0 m, {h0} m)
  velocity (0 m/s, 0 m/s)

watch hit: Drop.y reaches 0 m
stop when hit

ask impact_vy = Drop.v.y at hit
ask fall_time = hit.time
'''

    # 2. Engineering FBDs: inclines, friction, Atwood, springs, damped shock absorbers (22)
    for ang, mu in ((20, 0.1), (30, 0.15), (35, 0.2), (45, 0.25), (25, 0.05), (40, 0.3)):
        key = f"LIB_FBD_INCLINE_{ang}DEG_MU{int(mu*100):02d}.scene"
        scenes[key] = f'''scene "Block sliding down a {ang} deg rough incline (mu = {mu})"
  description "A 2 kg block sliding down a {ang} degree incline with kinetic friction coefficient mu = {mu}, solved via constrained coordinate plus Rayleigh friction dissipation."
  no_evidence "textbook rough-incline free-body diagram benchmark"

tier 10

let mass_b = 2 kg
let theta = {ang} deg
let mu_k = {mu}
let g_val = surface_pull(earth)

axes 2
step 0.005 s
planet earth
theory newtonian

coordinate s_ramp
  start 0 m
  rate 0.1 m/s

body Block
  mass mass_b
  place = (s_ramp * cos(theta), -s_ramp * sin(theta))

dissipation friction = mu_k * mass_b * g_val * cos(theta) * norm(Block.v)

stop at 1.5 s

ask final_x = Block.x
ask final_vx = Block.v.x
'''
    for m1, m2 in ((3, 2), (5, 2), (4, 1), (6, 4), (7, 3), (2.5, 1.5), (8, 5), (10, 6)):
        key = f"LIB_FBD_ATWOOD_{str(m1).replace('.', 'p')}_{str(m2).replace('.', 'p')}.scene"
        scenes[key] = f'''scene "Atwood machine with {m1} kg and {m2} kg masses"
  description "Two masses ({m1} kg and {m2} kg) linked by an inextensible massless cord over a frictionless pulley, derived directly from the Lagrangian."
  no_evidence "idealized Atwood machine Lagrangian benchmark"

tier 10

let m_a = {m1} kg
let m_b = {m2} kg

axes 2
step 0.005 s
planet earth
theory newtonian

coordinate y_drop
  start 0 m
  rate 0 m/s

body Heavy
  mass m_a
  place = (-0.5 m, -1 m - y_drop)
body Light
  mass m_b
  place = (0.5 m, -1 m + y_drop)

stop at 1.2 s

ask heavy_y = Heavy.y
ask exact_accel = (m_a - m_b) / (m_a + m_b) * surface_pull(earth)
'''
    for k_val, c_val, tag in (
        (100, 2, "UNDERDAMPED"),
        (100, 20, "CRITICAL"),
        (100, 45, "OVERDAMPED"),
        (250, 5, "STIFF_UNDER"),
        (40, 12.649, "SOFT_CRIT"),
        (500, 80, "HEAVY_DAMP"),
        (64, 4, "LIGHT_DAMP"),
        (144, 24, "EXACT_CRIT"),
    ):
        key = f"LIB_ENG_DAMPED_OSC_{tag}.scene"
        scenes[key] = f'''scene "Damped spring-mass system ({tag.lower()}, k = {k_val} N/m, c = {c_val} N s/m)"
  description "A 1 kg mass on a {k_val} N/m spring with linear Rayleigh dashpot c = {c_val} N s/m released from 0.25 m."
  no_evidence "linear damped mechanical oscillator benchmark"

tier 10

let mass_0 = 1 kg
let k_sp = {k_val} N/m
let c_dp = {c_val} N s/m

axes 2
step 0.002 s
theory newtonian

coordinate qx
  start 0.25 m
  rate 0 m/s

body Mass
  mass mass_0
  place = (qx, 0 m)

potential spring = 1 / 2 * k_sp * qx^2
dissipation dashpot = 1 / 2 * c_dp * Mass.v.x^2

stop at 1.5 s

ask final_x = Mass.x
ask final_vx = Mass.v.x
'''

    # 3. Nonlinear oscillators, Morse molecules, coupled chains, Lissajous (24)
    for wx, wy in ((2, 1), (3, 2), (4, 3), (5, 4), (5, 3), (3, 1)):
        key = f"LIB_OSC_LISSAJOUS_{wx}_{wy}.scene"
        scenes[key] = f'''scene "Anisotropic {wx}:{wy} Lissajous harmonic oscillator"
  description "A 1 kg particle in an anisotropic 2D harmonic well with angular frequencies {wx} rad/s and {wy} rad/s."
  no_evidence "separable 2D harmonic oscillator Lissajous benchmark"

tier 10

let kx = {wx * wx} N/m
let ky = {wy * wy} N/m

axes 2
step 0.005 s
theory newtonian
  integrator yoshida4

body Probe
  mass 1 kg
  place (1 m, 0 m)
  velocity (0 m/s, {wy} m/s)

potential well = 1 / 2 * kx * Probe.x^2 + 1 / 2 * ky * Probe.y^2

stop at 4 s

ask final_x = Probe.x
ask final_y = Probe.y
'''
    for beta_q in (0.5, 2.0, 5.0, 10.0):
        key = f"LIB_OSC_QUARTIC_DUFFING_B{str(beta_q).replace('.', 'p')}.scene"
        scenes[key] = f'''scene "Anharmonic quartic Duffing oscillator (beta = {beta_q} N/m^3)"
  description "A 1 kg mass in U(x) = 1/2 k x^2 + (beta/4) x^4 formulated as a dimensional Hamiltonian H(q, p) under Yoshida-4."
  no_evidence "conservative quartic anharmonic oscillator benchmark"

tier 10

let mass_p = 1 kg
let k_lin = 4 N/m
let beta_4 = {beta_q} N/m^3

axes 2
step 0.005 s
theory newtonian
  integrator yoshida4

coordinate qx
  start 1.2 m
  rate 0 m/s

body Particle
  mass mass_p
  place = (qx, 0 m)

hamiltonian kinetic = p(qx)^2 / (2 * mass_p)
potential duffing = 1 / 2 * k_lin * qx^2 + 1 / 4 * beta_4 * qx^4

stop at 5 s

ask final_x = Particle.x
ask final_vx = Particle.v.x
'''
    for d_well, a_m in ((5.0, 1.0), (8.0, 1.5), (12.0, 2.0), (4.0, 0.8)):
        key = f"LIB_OSC_MORSE_D{int(d_well)}_A{str(a_m).replace('.', 'p')}.scene"
        scenes[key] = f'''scene "Diatomic Morse potential bond vibration (D = {d_well} J, a = {a_m} 1/m)"
  description "Anharmonic molecular bond vibration governed by the Morse potential U(r) = D (1 - exp(-a (r - r0)))^2."
  no_evidence "classical Morse diatomic oscillator benchmark"

tier 10

let mass_r = 1 kg
let D_e = {d_well} J
let alpha_m = {a_m} 1/m
let r0 = 1 m

axes 2
step 0.005 s
theory newtonian
  integrator yoshida4

coordinate r_bond
  start 1.35 m
  rate 0 m/s

body Atom
  mass mass_r
  place = (r_bond, 0 m)

potential morse = D_e * (1 - exp(-alpha_m * (r_bond - r0)))^2

stop at 4 s

ask bond_r = Atom.x
ask bond_v = Atom.v.x
'''
    for k_cpl in (0.5, 1.5, 3.0, 6.0):
        key = f"LIB_OSC_COUPLED_PAIR_K{str(k_cpl).replace('.', 'p')}.scene"
        scenes[key] = f'''scene "Coupled twin harmonic oscillators (k_coupling = {k_cpl} N/m)"
  description "Two 1 kg masses between fixed walls joined by a coupling spring k_c = {k_cpl} N/m exhibiting normal-mode energy beating."
  no_evidence "coupled two-body normal-mode benchmark"

tier 10

let k_wall = 12 N/m
let k_c = {k_cpl} N/m

axes 2
step 0.005 s
theory newtonian
  integrator yoshida4

coordinate u1
  start 0.4 m
  rate 0 m/s
coordinate u2
  start 0 m
  rate 0 m/s

body Left
  mass 1 kg
  place = (-1 m + u1, 0 m)
body Right
  mass 1 kg
  place = (1 m + u2, 0 m)

potential springs = 1 / 2 * k_wall * (u1^2 + u2^2) + 1 / 2 * k_c * (u2 - u1)^2

stop at 6 s

ask left_x = Left.x
ask right_x = Right.x
'''
    for amp_d, w_d in ((2.0, 2.5), (3.0, 3.0), (1.5, 4.0), (4.0, 1.5), (2.5, 3.5), (1.0, 2.0)):
        key = f"LIB_OSC_DRIVEN_F{str(amp_d).replace('.', 'p')}_W{str(w_d).replace('.', 'p')}.scene"
        scenes[key] = f'''scene "Harmonically driven damped oscillator (F0 = {amp_d} N, omega = {w_d} rad/s)"
  description "A 1 kg damped oscillator (omega_0 = 3 rad/s) driven by F0 sin(omega t) demonstrating forced resonance response."
  no_evidence "forced damped oscillator resonance benchmark"

tier 10

let F0 = {amp_d} N
let wd = {w_d} rad/s

axes 2
step 0.005 s
theory newtonian

coordinate qx
  start 0 m
  rate 0 m/s

body Mass
  mass 1 kg
  place = (qx, 0 m)

potential spring_drive = 1 / 2 * 9 N/m * qx^2 - F0 * sin(wd * t) * qx
dissipation damp = 1 / 2 * 0.6 N s/m * Mass.v.x^2

stop at 5 s

ask final_x = Mass.x
ask final_vx = Mass.v.x
'''

    # 4. Analytical mechanics: pendula, cart-pole, spinning hoops, Hamiltonians (20)
    for length, th0 in ((0.5, 0.3), (1.0, 0.8), (1.0, 2.2), (1.5, 1.2), (2.0, 0.5), (0.8, 2.6)):
        key = f"LIB_MECH_PENDULUM_L{str(length).replace('.', 'p')}_TH{str(th0).replace('.', 'p')}.scene"
        scenes[key] = f'''scene "Hamiltonian rigid pendulum (L = {length} m, theta0 = {th0} rad)"
  description "Rigid pendulum of length {length} m released from {th0} rad, formulated directly via H(theta, p_theta)."
  no_evidence "nonlinear Hamiltonian pendulum benchmark"

tier 10

let L_rod = {length} m
let m_bob = 1 kg

axes 2
step 0.004 s
planet earth
theory newtonian
  integrator yoshida4

coordinate theta
  start {th0} rad
  rate 0 rad/s

body Bob
  mass m_bob
  place = (L_rod * sin(theta), -L_rod * cos(theta))

hamiltonian kinetic = p(theta)^2 / (2 * m_bob * L_rod^2)

stop at 4 s

ask bob_x = Bob.x
ask bob_y = Bob.y
'''
    for mc, mb, phi0 in ((2, 1, 0.6), (4, 1, 1.0), (5, 2, 1.3), (3, 1.5, 0.8)):
        key = f"LIB_MECH_CARTPOLE_MC{mc}_MB{str(mb).replace('.', 'p')}.scene"
        scenes[key] = f'''scene "Cart-pole benchmark (M_cart = {mc} kg, m_bob = {mb} kg, phi0 = {phi0} rad)"
  description "Unactuated cart-pole conserving horizontal momentum under non-separable Lagrangian dynamics (RK4)."
  no_evidence "2-DOF cart-pole Lagrangian benchmark"

tier 10

let m_cart = {mc} kg
let m_bob = {mb} kg
let L_arm = 0.8 m

axes 2
step 0.005 s
planet earth
theory newtonian
  integrator rk4

coordinate xc
  start 0 m
  rate 0 m/s
coordinate phi
  start {phi0} rad
  rate 0 rad/s

body Cart
  mass m_cart
  place = (xc, 0 m)
body Bob
  mass m_bob
  place = (xc + L_arm * sin(phi), -L_arm * cos(phi))

stop at 2.5 s

ask cart_x = Cart.x
ask px_tot = m_cart * Cart.v.x + m_bob * Bob.v.x
'''
    for omega_h in (4, 7, 10, 14):
        key = f"LIB_MECH_SPINNING_HOOP_W{omega_h}.scene"
        scenes[key] = f'''scene "Bead on a vertical hoop spinning at {omega_h} rad/s"
  description "A 0.1 kg bead on a 0.25 m hoop spinning about its vertical axis at {omega_h} rad/s (critical bifurcation rate 6.26 rad/s)."
  no_evidence "rotating hoop bifurcation benchmark"

tier 10

let radius = 0.25 m
let omega = {omega_h} rad/s

axes 3
step 0.004 s
planet earth
theory newtonian
  integrator rk4

coordinate theta
  start 0.3 rad
  rate 0 rad/s

body Bead
  mass 0.1 kg
  place = (radius * sin(theta) * cos(omega * t), -radius * cos(theta), radius * sin(theta) * sin(omega * t))

stop at 2.5 s

ask bead_y = Bead.y
'''
    for vx0, vy0, tag in ((0.2, 0.1, "REGULAR"), (0.35, 0.15, "MIXED"), (0.42, 0.05, "CHAOTIC"), (0.15, 0.38, "HIGH_E"), (0.28, -0.22, "SYM"), (0.30, 0.25, "ERGODIC")):
        key = f"LIB_MECH_HENON_HEILES_{tag}.scene"
        scenes[key] = f'''scene "Henon-Heiles Hamiltonian system ({tag.lower()} initial energy)"
  description "2D nonlinear galactic Hamiltonian H = (px^2 + py^2)/(2m) + 1/2 k(x^2 + y^2) + lam(x^2 y - y^3/3) integrated with Yoshida-4."
  no_evidence "Henon-Heiles chaos energy survey"

tier 10

let mass_s = 1 kg
let k_st = 1 N/m
let lam = 1 N/m^2

axes 2
step 0.01 s
theory newtonian
  integrator yoshida4

coordinate qx
  start 0.08 m
  rate {vx0} m/s
coordinate qy
  start -0.12 m
  rate {vy0} m/s

body Star
  mass mass_s
  place = (qx, qy)

hamiltonian kinetic = (p(qx)^2 + p(qy)^2) / (2 * mass_s)
potential galactic = 1 / 2 * k_st * (qx^2 + qy^2) + lam * (qx^2 * qy - qy^3 / 3)

stop at 8 s

ask final_x = Star.x
ask final_y = Star.y
'''

    # 5. Central forces, orbits, scattering, binary stars (18)
    for v_launch, tag in ((1.0, "CIRCULAR"), (1.15, "ELLIPSE_MODERATE"), (1.28, "ELLIPSE_ECCENTRIC"), (1.45, "HYPERBOLA")):
        key = f"LIB_ASTRO_KEPLER_{tag}.scene"
        scenes[key] = f'''scene "Central-force Kepler trajectory ({tag.lower()}, v0 = {v_launch} m/s)"
  description "Unit mass orbiting a central anchor under U(r) = -1/r in general-action Yoshida-4."
  no_evidence "general-action Kepler orbit family"

tier 10

axes 2
step 0.005 s
theory newtonian
  integrator yoshida4

anchor Star
  place (0 m, 0 m)

body Planet
  mass 1 kg
  place (1 m, 0 m)
  velocity (0 m/s, {v_launch} m/s)

potential grav = -1 N m^2 / distance(Planet, Star)

stop at 6 s

ask final_r = sqrt(Planet.x^2 + Planet.y^2)
'''
    for b_imp in (0.3, 0.6, 1.0, 1.6, 2.4):
        key = f"LIB_ASTRO_RUTHERFORD_B{str(b_imp).replace('.', 'p')}.scene"
        scenes[key] = f'''scene "Rutherford hyperbolic Coulomb scattering (impact parameter b = {b_imp} m)"
  description "Repulsive 1/r Coulomb deflection of a 1 kg alpha probe at impact parameter {b_imp} m."
  no_evidence "classical Rutherford scattering angle check"

tier 10

axes 2
step 0.005 s
theory newtonian
  integrator yoshida4

anchor Nucleus
  place (0 m, 0 m)

body Alpha
  mass 1 kg
  place (-4 m, {b_imp} m)
  velocity (2.5 m/s, 0 m/s)

potential coulomb = 2.0 N m^2 / distance(Alpha, Nucleus)

stop at 3 s

ask exit_vx = Alpha.v.x
ask exit_vy = Alpha.v.y
'''
    for lam_y in (0.2, 0.5, 1.0):
        key = f"LIB_ASTRO_YUKAWA_L{str(lam_y).replace('.', 'p')}.scene"
        scenes[key] = f'''scene "Screened Yukawa central-force precession (screening = {lam_y} 1/m)"
  description "Orbit in an exponentially screened Yukawa potential U(r) = -k exp(-lam r) / r demonstrating non-Keplerian apsidal precession."
  no_evidence "Yukawa screened central-force precession benchmark"

tier 10

let lam_s = {lam_y} 1/m

axes 2
step 0.005 s
theory newtonian
  integrator yoshida4

anchor Core
  place (0 m, 0 m)

body Probe
  mass 1 kg
  place (1 m, 0 m)
  velocity (0 m/s, 0.85 m/s)

potential yukawa = -1.5 N m^2 * exp(-lam_s * distance(Probe, Core)) / distance(Probe, Core)

stop at 6 s

ask final_x = Probe.x
ask final_y = Probe.y
'''
    for m_ratio in (1, 2, 3, 5, 10, 20):
        v_p = round(0.8 / (1 + m_ratio), 4)
        v_c = round(-0.8 * m_ratio / (1 + m_ratio), 4)
        key = f"LIB_ASTRO_BINARY_RATIO_{m_ratio}TO1.scene"
        scenes[key] = f'''scene "Mutual two-body binary orbit ({m_ratio}:1 mass ratio)"
  description "Two gravitating bodies with {m_ratio}:1 mass ratio orbiting their stationary barycentre under Yoshida-4."
  no_evidence "two-body barycentric gravitational orbit benchmark"

tier 10

let G_eff = 1 m^3/(kg s^2)
let m1 = {m_ratio} kg
let m2 = 1 kg

axes 2
step 0.005 s
theory newtonian
  integrator yoshida4

body Primary
  mass m1
  place (-0.5 m, 0 m)
  velocity (0 m/s, {v_p} m/s)
body Companion
  mass m2
  place ({0.5 * m_ratio} m, 0 m)
  velocity (0 m/s, {v_c} m/s)

potential grav = -G_eff * m1 * m2 / distance(Primary, Companion)

stop at 5 s

ask sep = sqrt((Companion.x - Primary.x)^2 + (Companion.y - Primary.y)^2)
'''

    # 6. Relativity, adaptive handovers, and universe bends (18)
    for c_slow in (20, 40, 80, 150, 300):
        key = f"LIB_REL_SLOW_LIGHT_C{c_slow}.scene"
        scenes[key] = f'''scene "Special-relativistic boost in a bent c = {c_slow} m/s universe"
  description "Bending c down to {c_slow} m/s (bend A13.25) shows macroscopic Lorentz momentum saturation under a constant 15 N push."
  no_evidence "counterfactual slow-light special relativity benchmark"

tier 13b

bend A13.25 {c_slow} m/s

axes 2
step 0.01 s
theory special

body Ship
  mass 1 kg
  place (0 m, 0 m)
  velocity (0 m/s, 0 m/s)

potential thrust = dot((-15 N, 0 N), Ship)

stop at 6 s

ask final_speed = sqrt(Ship.v.x^2 + Ship.v.y^2)
ask exact_speed = (15 N * 6 s / 1 kg) / sqrt(1 + (15 * 6 / {c_slow})^2)
'''
    for prec in (0.05, 0.02, 0.005, 0.001):
        key = f"LIB_REL_ADAPTIVE_P{str(prec).replace('.', 'p')}.scene"
        scenes[key] = f'''scene "Adaptive Newtonian-to-SR handover at precision {prec}"
  description "Constant-thrust relativistic probe under theory adaptive with precision threshold {prec}."
  no_evidence "adaptive theory-tree handover benchmark"

tier 10

axes 2
step 0.005 s
theory adaptive
  precision {prec}

body Probe
  mass 500 kg
  place (0 m, 0 m)
  velocity (0 m/s, 0 m/s)

potential thrust = dot((-6e10 N, 0 N), Probe)

stop at 2 s

ask final_speed = sqrt(Probe.v.x^2 + Probe.v.y^2)
'''
    for k_rep in (1, 2, 4, 9):
        key = f"LIB_BEND_INVERTED_WELL_K{k_rep}.scene"
        scenes[key] = f'''scene "Counterfactual inverted harmonic potential (k = -{k_rep} N/m)"
  description "Flipping the harmonic potential sign produces hyperbolic runaway x(t) = x0 cosh(sqrt(k/m) t)."
  no_evidence "counterfactual unstable potential benchmark"

tier 10

let k_r = {k_rep} N/m

axes 2
step 0.005 s
theory newtonian

coordinate qx
  start 0.05 m
  rate 0 m/s

body Probe
  mass 1 kg
  place = (qx, 0 m)

potential repeller = -1 / 2 * k_r * qx^2

stop at 1 s

ask final_x = Probe.x
'''
    for metric_kind in ("manhattan", "chebyshev"):
        for vy_m in (1.1, 1.35):
            key = f"LIB_BEND_METRIC_{metric_kind.upper()}_V{str(vy_m).replace('.', 'p')}.scene"
            scenes[key] = f'''scene "Central-force orbit in a bent {metric_kind} metric (v0 = {vy_m} m/s)"
  description "Bending the spatial metric (A1.3 -> {metric_kind}) breaks rotational symmetry of Newtonian orbits."
  no_evidence "alternate-geometry central-force benchmark"

tier 5

bend A1.3 {metric_kind}

axes 2
step 0.02 s
integrator velocity_verlet
metric {metric_kind}
gravitation on

body Star
  mass 1e11 kg
  place (0 m, 0 m)
  velocity (0 m/s, 0 m/s)
body Orbiter
  mass 1 kg
  place (4 m, 0 m)
  velocity (0 m/s, {vy_m} m/s)

stop at 5 s

ask final_x = Orbiter.x
ask final_y = Orbiter.y
'''
    scenes["LIB_BEND_TIME_BACKWARD.scene"] = '''scene "Time-reversed uniform motion (bend A0.17 backward)"
  description "Bending the arrow of time backward steps uniform 1D motion negatively from t = 0 s to t = -2 s."
  no_evidence "counterfactual time-direction benchmark"

tier 0

bend A0.17 backward

axes 1
step -0.05 s

body Stone
  place (10 m)
  velocity (3 m/s)

stop at -2 s

ask final_x = Stone.x
'''

    # 7. Nonlinear Dynamical Systems & Chaos ODEs (22)
    for rho_l in (14, 24, 28, 35):
        key = f"LIB_ODE_LORENZ_RHO{rho_l}.scene"
        scenes[key] = f'''scene "Lorenz convection ODE at Rayleigh parameter rho = {rho_l}"
  description "Three-variable Lorenz atmospheric convection system with sigma = 10, beta = 8/3, rho = {rho_l}."
  no_evidence "Lorenz system bifurcation survey"

tier 19

let sigma = 10
let rho = {rho_l}
let beta = 8 / 3

variable tau
  start 0
  end 10
variable x
  start 1
variable y
  start 1
variable z
  start 1

equation dx x.tau = sigma * (y - x)
equation dy y.tau = x * (rho - z) - y
equation dz z.tau = x * y - beta * z

stop at 1 s

ask x_end = x.value
ask z_end = z.value
'''
    for c_ross in (3.5, 4.5, 5.7):
        key = f"LIB_ODE_ROSSLER_C{str(c_ross).replace('.', 'p')}.scene"
        scenes[key] = f'''scene "Rossler spiral chaotic attractor (c = {c_ross})"
  description "Three-variable Rossler continuous chaotic ODE system (a = 0.2, b = 0.2, c = {c_ross})."
  no_evidence "Otto Rossler (1976) chaotic attractor benchmark"

tier 19

let a_r = 0.2
let b_r = 0.2
let c_r = {c_ross}

variable tau
  start 0
  end 18
variable x
  start 1
variable y
  start 0
variable z
  start 0

equation dx x.tau = -y - z
equation dy y.tau = x + a_r * y
equation dz z.tau = b_r + z * (x - c_r)

stop at 1 s

ask x_end = x.value
ask y_end = y.value
ask z_end = z.value
'''
    for mu_v in (0.5, 1.5, 3.0, 5.0):
        key = f"LIB_ODE_VANDERPOL_MU{str(mu_v).replace('.', 'p')}.scene"
        scenes[key] = f'''scene "Van der Pol relaxation oscillator (mu = {mu_v})"
  description "Self-sustained Van der Pol limit cycle at nonlinearity parameter mu = {mu_v}."
  no_evidence "Van der Pol limit cycle parameter sweep"

tier 19

let mu = {mu_v}

variable tau
  start 0
  end 12
variable x
  start 0.3
variable v
  start 0

equation dx x.tau = v
equation dv v.tau = mu * (1 - x^2) * v - x

stop at 1 s

ask x_end = x.value
ask v_end = v.value
'''
    for r0_sir in (1.5, 2.5, 4.0):
        beta_s = round(0.2 * r0_sir, 3)
        key = f"LIB_ODE_SIR_R0_{str(r0_sir).replace('.', 'p')}.scene"
        scenes[key] = f'''scene "Kermack-McKendrick SIR epidemic model (R0 = {r0_sir})"
  description "Normalized SIR epidemic curve with gamma = 0.2 and beta = {beta_s} (R0 = {r0_sir})."
  no_evidence "SIR compartmental epidemiology benchmark"

tier 19

let beta = {beta_s}
let gamma = 0.2

variable day
  start 0
  end 35
variable S
  start 0.99
variable I
  start 0.01
variable R
  start 0

equation dS S.day = -beta * S * I
equation dI I.day = beta * S * I - gamma * I
equation dR R.day = gamma * I

stop at 1 s

ask final_S = S.value
ask final_R = R.value
'''
    for b_brus in (1.5, 2.5, 3.2):
        key = f"LIB_ODE_BRUSSELATOR_B{str(b_brus).replace('.', 'p')}.scene"
        scenes[key] = f'''scene "Brusselator autocatalytic chemical oscillator (B = {b_brus})"
  description "Prigogine-Lefever Brusselator chemical kinetics (A = 1, B = {b_brus}; Hopf bifurcation at B = 2)."
  no_evidence "Brusselator nonlinear chemical oscillation benchmark"

tier 19

let A_c = 1
let B_c = {b_brus}

variable tau
  start 0
  end 15
variable X
  start 1.2
variable Y
  start 1.2

equation dX X.tau = A_c - (B_c + 1) * X + X^2 * Y
equation dY Y.tau = B_c * X - X^2 * Y

stop at 1 s

ask X_end = X.value
ask Y_end = Y.value
'''
    for i_ext in (0.3, 0.5, 0.8):
        key = f"LIB_ODE_FITZHUGH_NAGUMO_I{str(i_ext).replace('.', 'p')}.scene"
        scenes[key] = f'''scene "FitzHugh-Nagumo excitable neuron spike train (I_ext = {i_ext})"
  description "Two-variable excitable membrane potential model driven by external current I = {i_ext}."
  no_evidence "FitzHugh-Nagumo neurodynamics benchmark"

tier 19

let I_ext = {i_ext}
let a_n = 0.7
let b_n = 0.8
let tau_n = 12.5

variable t_ms
  start 0
  end 60
variable v
  start -1
variable w
  start -0.5

equation dv v.t_ms = v - v^3 / 3 - w + I_ext
equation dw w.t_ms = (v + a_n - b_n * w) / tau_n

stop at 1 s

ask v_end = v.value
ask w_end = w.value
'''
    for ve_rk in (2200, 3200):
        key = f"LIB_ODE_ROCKET_VE{ve_rk}.scene"
        scenes[key] = f'''scene "Vertical Tsiolkovsky rocket ascent (v_e = {ve_rk} m/s)"
  description "Single-stage rocket launch verifying exact Tsiolkovsky delta-v minus gravity loss."
  no_evidence "variable-mass vertical rocket ODE benchmark"

tier 19

let m0 = 2000 kg
let mdot = 20 kg/s
let ve = {ve_rk} m/s
let g0 = 9.80665 m/s^2

variable t_b
  start 0 s
  end 70 s
variable alt
  start 0 m
variable vel
  start 0 m/s

equation dalt alt.t_b = vel
equation dvel vel.t_b = ve * mdot / (m0 - mdot * t_b) - g0

stop at 1 s

ask burnout_v = vel.value
ask exact_v = ve * log(m0 / (m0 - mdot * 70 s)) - g0 * 70 s
'''

    # 8. Astrophysics & cosmology ODEs (14)
    for n_poly, n_tag in ((0, "N0"), (1, "N1"), (1.5, "N1p5"), (2, "N2"), (3, "N3")):
        key = f"LIB_ASTRO_LANE_EMDEN_{n_tag}.scene"
        scenes[key] = f'''scene "Lane-Emden stellar polytrope n = {n_poly}"
  description "Hydrostatic stellar structure ODE theta'' + (2/xi) theta' + theta^{n_poly} = 0 integrated to the stellar surface theta = 0."
  no_evidence "Lane-Emden stellar polytrope family benchmark"

tier 19

let xi0 = 1e-4

variable xi
  start xi0
  until theta
variable theta
  start 1 - xi0^2 / 6
variable slope
  start -xi0 / 3

equation dtheta theta.xi = slope
equation dslope slope.xi = -theta^{n_poly} - 2 * slope / xi

stop at 1 s

ask surface_xi1 = xi.value
ask concentration = -xi.value / (3 * slope.value)
'''
    for om_m, om_l, tag in ((1.0, 0.0, "EDS_MATTER"), (0.315, 0.685, "PLANCK_LCDM"), (0.1, 0.9, "DARK_ENERGY"), (0.5, 0.5, "BALANCED")):
        key = f"LIB_COSMO_FRIEDMANN_{tag}.scene"
        scenes[key] = f'''scene "Flat Friedmann cosmology ({tag.lower()}: Omega_m = {om_m}, Omega_L = {om_l})"
  description "Integrates flat Friedmann expansion da/dtau = a sqrt(Omega_m a^-3 + Omega_L) in Hubble time units."
  no_evidence "flat FRW cosmology expansion benchmark"

tier 19

let om_m = {om_m}
let om_L = {om_l}

variable tau
  start 0.002
  end 0.65
variable a_scale
  start 0.02

equation friedmann a_scale.tau = a_scale * sqrt(om_m / a_scale^3 + om_L)

stop at 1 s

ask scale_factor = a_scale.value
'''
    for l1, l2, tag in ((0.5, 0.1, "FAST_PARENT"), (0.1, 0.5, "SECULAR"), (0.3, 0.3, "EQUAL_RATES"), (0.8, 0.2, "TRANSIENT"), (0.2, 0.05, "LONG_DAUGHTER")):
        key = f"LIB_NUC_BATEMAN_{tag}.scene"
        scenes[key] = f'''scene "Bateman two-step radioactive decay chain ({tag.lower()})"
  description "Coupled parent-daughter-stable decay ODEs with decay constants {l1} and {l2}, conserving total nuclei N1 + N2 + N3 = 1."
  no_evidence "Bateman radioactive decay chain benchmark"

tier 19

let lam1 = {l1}
let lam2 = {l2}

variable tau
  start 0
  end 8
variable N1
  start 1
variable N2
  start 0
variable N3
  start 0

equation dN1 N1.tau = -lam1 * N1
equation dN2 N2.tau = lam1 * N1 - lam2 * N2
equation dN3 N3.tau = lam2 * N2

stop at 1 s

ask parent = N1.value
ask daughter = N2.value
ask total = N1.value + N2.value + N3.value
'''

    # 9. Continuum field PDEs & wave mechanics (14)
    for mu_kg in (2, 4, 8, 12):
        key = f"LIB_FIELD_KG_MASS_{mu_kg}.scene"
        scenes[key] = f'''scene "1+1D relativistic Klein-Gordon field (mass gap mu = {mu_kg} 1/m)"
  description "Massive scalar field density L = 1/2 (phi_t^2/c^2 - phi_x^2 - mu^2 phi^2) on a periodic 1 m ring."
  no_evidence "1+1D Klein-Gordon dispersion benchmark"

tier 16a

let light = 299792458 m/s
let mu = {mu_kg} 1/m
let kappa = 1 J/m
let k1 = 2 * pi / (1 m)

axes 1
step 2e-12 s

grid line
  domain from 0 m to 1 m
  cells 48
  boundary periodic
  section 1 m^2
field phi on line
  start cos(k1 * x)
density kg = 1 / 2 * kappa * (phi.t^2 / light^2 - phi.x^2 - mu^2 * phi^2)

stop at 1.2e-8 s

ask phi.spectrum
ask omega_exact = light * sqrt(k1^2 + mu^2)
'''
    for tens in (50, 100, 200, 400):
        key = f"LIB_FIELD_STRING_T{tens}.scene"
        scenes[key] = f'''scene "Fixed-end 1D elastic string wave (tension = {tens} N)"
  description "Dirichlet elastic string wave equation L = 1/2 (rho u_t^2 - T u_x^2) verifying fundamental frequency."
  no_evidence "1D fixed-end wave equation benchmark"

tier 10

let rho = 0.01 kg/m
let tension = {tens} N
let length = 1 m

axes 1
step 0.0001 s

grid wire
  domain from 0 m to 1 m
  cells 48
  boundary fixed
  section 1 m^2
field u on wire
  start 0.015 m * sin(pi * x / length)
density wave = (1 / 2 * rho * u.t^2 - 1 / 2 * tension * u.x^2) / (1 m^2)

stop at 0.05 s

ask u.spectrum
ask omega_1 = pi / length * sqrt(tension / rho)
'''
    for lam_p4 in (2, 4, 6):
        key = f"LIB_FIELD_PHI4_LAM{lam_p4}.scene"
        scenes[key] = f'''scene "Nonlinear 1+1D phi^4 scalar field (lambda = {lam_p4} 1/m^2)"
  description "Spontaneously broken phi^4 scalar field oscillating around the phi = 1 vacuum."
  no_evidence "1+1D nonlinear phi^4 vacuum oscillation benchmark"

tier 16a

let c_eff = 1 m/s
let lam = {lam_p4} 1/m^2
let kappa = 1 J/m
let k1 = 2 * pi / (8 m)

axes 1
step 0.005 s

grid ring
  domain from -4 m to 4 m
  cells 48
  boundary periodic
  section 1 m^2
field phi on ring
  start 1 + 0.3 * cos(k1 * x)
density phi4 = kappa * (1 / 2 * (phi.t^2 / c_eff^2 - phi.x^2) - lam / 4 * (phi^2 - 1)^2)

stop at 10 s

ask phi.spectrum
'''
    for m2_sg in (2, 4, 9):
        key = f"LIB_FIELD_SINE_GORDON_M{m2_sg}.scene"
        scenes[key] = f'''scene "Nonlinear 1+1D sine-Gordon scalar field (m^2 = {m2_sg} 1/m^2)"
  description "Relativistic sine-Gordon density L = 1/2(phi_t^2 - phi_x^2) - m^2(1 - cos(phi)) evolving a breather pulse."
  no_evidence "1+1D sine-Gordon nonlinear field benchmark"

tier 16a

let c_eff = 1 m/s
let m2 = {m2_sg} 1/m^2
let kappa = 1 J/m

axes 1
step 0.005 s

grid ring
  domain from -6 m to 6 m
  cells 64
  boundary periodic
  section 1 m^2
field phi on ring
  start 1.8 * exp(-x^2 / (2 m^2))
density sg = kappa * (1 / 2 * (phi.t^2 / c_eff^2 - phi.x^2) - m2 * (1 - cos(phi)))

stop at 5 s

ask phi.spectrum
'''

    # 10. Fluids (Navier-Stokes) & 2D Acoustics (16)
    for nu_f, lid_v, dt_f, tag in (
        (0.05, 1.0, 0.008, "RE20_CAVITY"),
        (0.02, 1.0, 0.01, "RE50_CAVITY"),
        (0.01, 1.0, 0.01, "RE100_CAVITY"),
        (0.02, 2.0, 0.008, "FAST_LID"),
        (0.05, 0.0, 0.008, "TAYLOR_GREEN_NU05"),
        (0.01, 0.0, 0.01, "TAYLOR_GREEN_NU01"),
        (0.10, 1.5, 0.004, "STOKES_CAVITY"),
        (0.03, 0.5, 0.01, "SLOW_CAVITY"),
    ):
        key = f"LIB_FLUID_NS2D_{tag}.scene"
        scenes[key] = f'''scene "2D incompressible Navier-Stokes flow ({tag.lower()}, nu = {nu_f})"
  description "Chorin projection MAC-grid Navier-Stokes solver verifying divergence-free flow and kinetic/enstrophy evolution."
  no_evidence "2D incompressible Navier-Stokes benchmark"

tier 10

axes 2
step {dt_f} s

fluid_box Flow
  nx 14
  ny 14
  viscosity {nu_f}
  lid_speed {lid_v}
  length 1.0

stop at 0.12 s

ask ke = Flow.energy
ask enst = Flow.enstrophy
ask div_max = Flow.divergence
'''
    for cs_a, medium in ((343.0, "AIR"), (1480.0, "WATER"), (972.0, "HELIUM"), (267.0, "CO2"), (5100.0, "STEEL"), (1270.0, "HYDROGEN"), (331.0, "COLD_AIR"), (400.0, "HOT_AIR")):
        dt_a = f"{min(2e-5, 0.2 / (cs_a * 20)):.2e}"
        t_end_a = f"{min(2e-5, 0.2 / (cs_a * 20)) * 20:.2e}"
        key = f"LIB_ACOUSTIC_2D_{medium}.scene"
        scenes[key] = f'''scene "2D FDTD acoustic cavity pulse in {medium.lower()} (c_s = {cs_a} m/s)"
  description "2D linear acoustic wave equation in a 1 m reflective cavity at sound speed {cs_a} m/s."
  no_evidence "2D acoustic cavity benchmark"

tier 10

axes 2
step {dt_a} s

acoustic_box Cavity
  nx 16
  ny 16
  sound_speed {cs_a}
  length 1.0
  amplitude 1.0

stop at {t_end_a} s

ask p_probe = Cavity.pressure
ask energy_ac = Cavity.energy
'''

    # 11. Dirac spinors, atomic/Sturm-Liouville eigensolvers, QFT RG & Casimir (20)
    for m_d, v_step, tag in ((1.0, 0.0, "FREE"), (1.0, 1.5, "SUBCRITICAL"), (1.0, 2.5, "KLEIN_STEP"), (0.5, 2.0, "LIGHT_KLEIN"), (2.0, 0.0, "HEAVY_FREE"), (0.0, 0.0, "MASSLESS_WEYL")):
        key = f"LIB_DIRAC_1D_{tag}.scene"
        scenes[key] = f'''scene "1+1D relativistic Dirac spinor wavepacket ({tag.lower()})"
  description "Two-component Dirac spinor evolution (m = {m_d}, step = {v_step}) conserving unitary probability norm."
  no_evidence "1+1D Dirac equation benchmark"

tier 10

axes 1
step 0.02 s

dirac_field Spinor
  cells 64
  length 10.0
  mass {m_d}
  step_height {v_step}

stop at 0.3 s

ask norm_val = Spinor.norm
ask mean_x = Spinor.position
'''
    for kind_e, z_e, tag in (
        ("harmonic", 1.0, "HARMONIC"),
        ("anharmonic", 1.0, "ANHARMONIC"),
        ("radial_coulomb", 1.0, "HYDROGEN_Z1"),
        ("radial_coulomb", 2.0, "HELIUM_ION_Z2"),
        ("radial_coulomb", 3.0, "LITHIUM_2PLUS_Z3"),
        ("helium_hf", 2.0, "HELIUM_HF_Z2"),
        ("helium_hf", 3.0, "LITHIUM_ION_HF_Z3"),
        ("helium_hf", 4.0, "BERYLLIUM_2PLUS_HF_Z4"),
    ):
        key = f"LIB_EIGEN_{tag}.scene"
        scenes[key] = f'''scene "Quantum bound-state eigensolver ({tag.lower()})"
  description "Direct Sturm-Liouville / Hartree-Fock bound-state solver ({kind_e}, Z = {z_e})."
  no_evidence "quantum eigenvalue benchmark"

tier 10

axes 1
step 1 s

eigen_well Atom
  kind {kind_e}
  cells 140
  levels 3
  charge {z_e}

stop at 1 s

ask e0 = Atom.ground
ask e1 = Atom.first
ask e2 = Atom.second
'''
    for th_rg, a0_rg, s0, s1, nf, tag in (
        ("qcd", 0.118, 91.1876, 500.0, 5, "QCD_500GEV"),
        ("qcd", 0.118, 91.1876, 2000.0, 6, "QCD_2TEV_NF6"),
        ("qcd", 0.118, 91.1876, 10000.0, 6, "QCD_10TEV"),
        ("qed", 0.00729735, 0.000511, 91.1876, 1, "QED_ME_TO_MZ"),
        ("casimir", 1.0, 1.0, 1.0, 1, "CASIMIR_L1"),
        ("casimir", 1.0, 2.0, 2.0, 1, "CASIMIR_L2"),
    ):
        key = f"LIB_QFT_{tag}.scene"
        scenes[key] = f'''scene "QFT renormalization group / vacuum energy ({tag.lower()})"
  description "Computes {th_rg.upper()} running coupling or Casimir vacuum energy directly from pure-Python QFT RG routines."
  no_evidence "QFT perturbative RG / Casimir benchmark"

tier 10

axes 1
step 1 s

rg_flow Flow
  theory {th_rg}
  coupling {a0_rg}
  from_scale {s0}
  to_scale {s1}
  flavors {nf}

stop at 1 s

ask val = Flow.coupling
ask rate = Flow.beta
'''

    # 12. Lattice gauge theory (U1/Z2/Z3/Z4/SU2/SU3), Euclidean path integrals & 3+1 BSSN (14)
    for grp, beta_g, side in (
        ("u1", 1.0, 6),
        ("u1", 2.5, 6),
        ("z2", 0.8, 6),
        ("z2", 1.5, 6),
        ("z3", 1.2, 6),
        ("z4", 1.4, 6),
        ("su2", 2.0, 6),
        ("su2", 4.0, 6),
        ("su3", 4.5, 5),
        ("su3", 6.5, 5),
    ):
        key = f"LIB_GAUGE_{grp.upper()}_B{str(beta_g).replace('.', 'p')}.scene"
        scenes[key] = f'''scene "2D {grp.upper()} lattice gauge theory Wilson plaquette (beta = {beta_g})"
  description "2D pure {grp.upper()} lattice gauge theory at coupling beta = {beta_g} on a {side}x{side} periodic lattice."
  no_evidence "2D lattice gauge theory Wilson plaquette sweep"

tier 17c

let beta = {beta_g}

axes 2
step 1 s

grid lattice
  domain from (0 m, 0 m) to ({side} m, {side} m)
  cells {side}
  boundary periodic
  section 1 m
gauge U on lattice
  group {grp}
euclidean wilson = beta * (1 - U.plaquette) / (1 m^3)
  sweeps 250
  thermalise 50
  seed 5

stop at 1 s

ask U.plaquette
'''
    for mass_bh, tag in ((0.8, "M0p8"), (1.0, "M1p0"), (1.4, "M1p4"), (2.0, "M2p0")):
        key = f"LIB_BSSN_PUNCTURE_{tag}.scene"
        scenes[key] = f'''scene "3+1 BSSN black-hole puncture spacetime (M = {mass_bh})"
  description "3+1 BSSN moving-puncture evolution for a black hole of mass {mass_bh} monitoring lapse and Hamiltonian L2 norm."
  no_evidence "3+1 BSSN puncture spacetime benchmark"

tier 10

axes 3
step 0.1 s

bssn_spacetime Hole
  mass {mass_bh}
  extent {max(3.0, 3.0 * mass_bh)}
  resolution {round(mass_bh / 6.0, 4)}

stop at 0.2 s

ask lapse = Hole.lapse_min
ask ham = Hole.hamiltonian_l2
'''

    return scenes


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    catalog = _build_catalog()
    kept = 0
    failed = []
    for name, src in sorted(catalog.items()):
        p = OUT_DIR / name
        chk = lang_pipeline.check(src, file=str(p), folder=OUT_DIR)
        if chk.errors or chk.form is None:
            failed.append((name, chk.errors or chk.lowering))
            continue
        p.write_text(src.lstrip(), encoding="utf-8")
        kept += 1
    print(f"Generated and compile-verified {kept}/{len(catalog)} worlds in {OUT_DIR} (failed={len(failed)})")
    for name, err in failed[:10]:
        print("  FAIL:", name, err)
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
