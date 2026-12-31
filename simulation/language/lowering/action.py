"""The action IR of the scene language (docs/project/plans/action_language.md, milestone A1): a world as mechanics
states it, a configuration space, an action on it and constraints, with every part that is not variational labelled.

A program lowers to one ActionWorld:

- particles: each a place in the scene's axes, its velocity and its mass (None: Tier 0's body with no mass, whose
  Lagrangian is per unit mass, L = 1/2 |v|^2 + a . x);
- anchors: fixed places the terms and constraints may name;
- terms: the potential and kinetic parts of L, each a kind (uniform field, scheduled field, planet field, potential,
  lagrangian) with its data;
- constraints: holonomic ones (a prescribed path fixes a body's place in time, leaving it no degree of freedom; a
  distance to an anchor leaves an angle), each eliminated by generalized coordinates;
- nonvariational: a rate law with no Lagrangian, an impact at a watch, a Rayleigh dissipation function, each labelled;
- apparatus: the calls that set the run up and read it (step, axes, watches, stops, model errors, clocks, bends),
  carried as they stand.

Two lowerings leave the IR. `calls` gives the Scene calls: a term the engine already steps exactly (a uniform field in
closed form, the planet's field by its own law) lowers to the engine's call with the term's data; a body with a mass
steps by its action (`step_by_action`), Tier 2's given forces as potentials uniform in space, -F . x, read from the
Scene over each step (tools/language/language_parity.py --action compares the runs within ranges); a world written with the
action's own rows lowers to one `add_action_system` call, stepped by Tier 10's integrators. `systems` gives the
LagrangianSystem of each independent group of particles (physics.analytical.lagrangian, A10.1), whose Euler-Lagrange
equations, by nested duals, are checked against the Scene's accelerations (`equations_agree`) and read by the
principles report (simulation.language.principles).

Standard library, mathematics/, physics/ and the sibling modules of simulation/language.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field, replace

from mathematics.core.quantity import DIMENSIONLESS, METRE, SECOND, Dimension, Quantity
from mathematics.geometry.vector import Vector, agrees
from mathematics.core import numbers
from physics.analytical.coordinates import Coordinates
from physics.analytical.lagrangian import LagrangianSystem
from physics.analytical.potentials import planet_pull
from physics.gravitation.units import PLANETS
from mathematics.core.quantity import agrees as quantities_agree
from simulation.solvers import action_world
from simulation.solvers.action_ir import ActionWorld, Anchor, Part, Particle, decode, encode
from simulation.language.frontend import errors
from simulation.language.checker import evaluate, signatures
from simulation.language.lowering import form as F
from simulation.language.frontend import syntax as S

AXIS_NAMES = ("x", "y", "z", "w")
# The calls of Tiers 0 and 1 and what each is in the action (section 1 of the plan).
PARTICLE_CALLS = ("add_object", "add_body", "add_rate_object", "add_path", "add_curve")
APPARATUS_CALLS = ("set_step_size", "set_axes", "carry_model_error", "watch_position", "watch_velocity",
                   "watch_meeting", "stop_when", "stop_at_time", "set_clock_register", "bend", "set_integrator",
                   "set_frame", "set_third_law", "set_formulation", "show_phase_patch")
# Tier 12 (decision A11.13): the statistical worlds. A gas of hard discs is billiards: L = sum 1/2 m |v|^2 with each
# contact and each still wall a unilateral constraint, variational, its statistics from the seeded start alone. A
# thermal or speed-keeping wall, a piston, Brownian kicks and the Markov rules of the urns, the spins, the solids and the
# engines draw from the seeded generator: their noise has no L. Brownian grains in the walk's limit (A12.87) have the
# Onsager-Machlup action, S = sum |dx|^2 / (4 D dt) a step and an axis, -log of the path's probability up to its norm.
STATISTICAL_CALLS = {
    "add_gas": ("gas", "a gas of hard discs: L = sum 1/2 m |v|^2, each contact and each still wall a unilateral "
                       "constraint with elastic impacts (billiards, variational); the start drawn from the seed "
                       "(A12.23), so the statistics come from the start alone (molecular chaos, A12.3)"),
    "add_brownian_grains": ("langevin", "Brownian grains: m dv = -zeta v dt + sqrt(2 zeta k T) dW, in the walk's limit "
                                        "dx = sqrt(2 D) dW, D = k T / zeta (A12.85 to A12.87); the noise is "
                                        "non-variational, its source the seeded generator (A12.67); its path has the "
                                        "Onsager-Machlup action S = integral |x_dot|^2 / (4 D) dt"),
    "add_spin_lattice": ("markov", "spins on a lattice flipped by Metropolis's rule (a Markov chain, the seeded "
                                   "generator): no L; the energy E = -J sum s_i s_j - h sum s_i weighs the states"),
    "add_urns": ("markov", "Ehrenfest's urns: a ball moved at random each step (a Markov chain, the seeded generator): "
                           "no L"),
    "add_kac_ring": ("map", "Kac's ring: a reversible map of balls past marked sites, deterministic and discrete: no L "
                            "of a continuous path; its recurrence is the map's"),
    "add_einstein_solids": ("markov", "Einstein solids sharing quanta at random (a Markov chain, the seeded generator): "
                                      "no L"),
    "add_einstein_pairs": ("markov", "pairs of Einstein solids sharing quanta at random (a Markov chain): no L"),
    "add_szilard_engine": ("markov", "Szilard's engine: a measurement, a piston and an erasure, each step drawn from "
                                     "the seeded generator: no L; the erasure's k T ln 2 is Landauer's"),
    "add_heat_engine": ("markov", "a heat engine of a gas between two baths: the baths' walls draw from the seeded "
                                  "generator, the pistons move on given paths: no L"),
    "add_van_der_waals": ("state", "a van der Waals fluid along given legs: an equation of state, no dynamics"),
    "reverse_gas": ("event", "every velocity of the gas turned at a moment: an event outside L (Loschmidt)"),
    "reverse_ring": ("event", "the ring's map run backward from a moment: an event outside the map"),
    "ramp_spin_field": ("markov", "the spins' field ramped between two moments: the Markov chain's weights hold t"),
    # Tier 14c (decision A11.24): a measurement is a draw of Born's rule, |<a|psi>|^2, from the seeded generator: no
    # L. The state is prepared and measured at once, so no Schrodinger evolution comes between.
    "add_spin_beam": ("born", "spins through a Stern-Gerlach magnet: each outcome drawn by Born's rule from the seeded "
                              "generator (A14c.1): no L; the magnet's axis picks the basis"),
    "add_spin_pairs": ("born", "pairs of spins at the CHSH settings: the singlet's joint outcomes by Born's rule, or a "
                               "local model's hidden variables, drawn from the seeded generator (A14c.2): no L"),
    "add_ghz_triples": ("born", "triples of spins in the GHZ state, or a local model's assignments, drawn from the "
                                "seeded generator (A14c.2): no L"),
}
# Tier 13a (decision A11.20): the continuum. An ideal fluid has Hamilton's principle in the labels a of its parcels,
# x(a, t): the density of L is 1/2 rho |x_dot|^2, and incompressibility det(dx/da) = 1 is a holonomic constraint with
# the pressure p its multiplier (Arnold 1966: Euler's flow is a geodesic of the volume-keeping maps). The projection
# step is that constraint. Viscosity is the Rayleigh density (rho nu / 2) |grad u|^2: non-variational. Diffusion is
# first order in t: no L; it is the gradient flow of the free energy (Jordan, Kinderlehrer and Otto 1998).
CONTINUUM_LABELS = {
    "ideal fluid": "an ideal fluid: L = integral 1/2 rho |x_dot(a, t)|^2 da over the parcels' labels a, with "
                   "det(dx/da) = 1 a holonomic constraint and the pressure p its multiplier (Arnold 1966); the "
                   "projection step is that constraint",
    "pressureless fluid": "a fluid with the projection bent off (A13a.2.1): L = integral 1/2 rho |x_dot(a, t)|^2 da "
                          "with no constraint, so each parcel flies free (pressureless Euler)",
    "cavity": "the lid-driven cavity: the viscous stress is the Rayleigh density (rho nu / 2) |grad u|^2, "
              "non-variational; the lid is a wall on a given path, a constraint that holds t (A13a.2.2)",
    "channel": "the channel: the viscous stress is the Rayleigh density (rho nu / 2) |grad u|^2, non-variational; the "
               "drive G is the potential -rho G x (A13a.3.1)",
    "cylinder": "the flow past a cylinder: the viscous stress is the Rayleigh density (rho nu / 2) |grad u|^2, "
                "non-variational; the cylinder is a still wall, a unilateral constraint (A13a.5.1)",
    "diffusion": "c_t + u c_x = D c_xx is first order in t: no L; the gradient flow of the free energy "
                 "F = integral c ln c dx in the Wasserstein metric (Jordan, Kinderlehrer and Otto 1998), its walkers "
                 "the Onsager-Machlup action S = integral |x_dot - u|^2 / (4 D) dt; the mass integral c dx is kept",
}
# Tier 14a (decision A11.22): a particle's wave function is a field with Schrodinger's Lagrangian density. psi and
# i hbar psi* are conjugate, so the action is first order in t; its Euler-Lagrange equation in psi* is Schrodinger's.
# The phase psi -> exp(i a) psi keeps L: its Noether charge is the norm. Crank-Nicolson is the implicit midpoint rule
# of this L, so it keeps the norm and the discrete H, each a quadratic invariant.
SCHRODINGER_LABEL = ("L = integral [i hbar / 2 (psi* psi_t - psi psi*_t) - hbar^2 / (2 m) |psi_x|^2 - V |psi|^2] dx; "
                     "Euler-Lagrange: i hbar psi_t = -hbar^2 / (2 m) psi_xx + V psi; the phase symmetry keeps "
                     "integral |psi|^2 dx (Noether); Crank-Nicolson is the implicit midpoint rule of L;")
GAS_PARTS = {"set_gas_wall": "wall", "set_gas_piston": "piston", "set_gas_hole": "hole", "set_gas_snapshots": "snapshots"}
# Tier 13b (decision A11.11): what reads a relativistic run, outside L
RELATIVITY_APPARATUS = ("watch_proper_time", "add_light_clock", "add_event", "set_lifetime")
# Tier 2: a force given as a vector acts the same at every place, the gradient of U = -F . x (A2.12): a potential
# term, with t where it is scheduled; a pair is -F . (x1 - x2), a potential of the relative place (A2.15).
FORCE_CALLS = ("set_force", "schedule_force", "set_force_pair", "schedule_force_pair")
# Tier 2's bends that leave the body outside L = 1/2 m |v|^2 - U: Aristotle's v = F/k (A2.3), a first-order law;
# a directional inertia (A2.21), T = 1/2 v . M v with a tensor M the body's step does not hold. Their bodies keep the
# engine's step, labelled.
UNSTEPPED_BENDS = ("A2.3", "A2.21")
# Tier 3: a field switched on or off at a moment (A5.15) is its term within a window of t; L holds t there, and the
# switch does the work dH/dt = -dL/dt (A3.10). The fields a switch may name, and the key of each window's params.
SWITCHED_FIELDS = {"planet": "pull", "uniform field": "a", "gravitation": "grav"}
NONVARIATIONAL_CALLS = ("rest_when",)
# Tier 4: an impact is a unilateral constraint |x1 - x2| >= r1 + r2 with an impact law at it (A4.8, A4.9): elastic
# (e = 1, the limit of a stiff repulsion, energy kept) or stick (e = 0, perfectly inelastic). The restitution is a
# fitted law that the root does not derive (physics/theories/mapping.py). A rocket's mass falls as it burns: the
# exhaust takes momentum away, so the rocket alone has no L = T - U of a fixed mass (A4.13); the engine steps it.
IMPACT_LAWS = {"elastic": 1.0, "stick": 0.0}
ROCKET_CALLS = ("add_stage", "set_thrust_turning")
STEP_BY_ACTION = True  # the bodies with a mass step by their action (A10.9); tools/language/language_parity.py turns it off
# for the side it compares against, today's closed forms
ACTION_TIERS = ("0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "11a", "11b", "11c", "11d", "12", "13a", "13b", "14a", "14b", "14c", "14d", "14e", "15a", "15b", "15c", "15d", "16a", "16b", "16c", "17a", "17b", "17c", "17d", "18a", "18c", "18d", "19")  # the tiers whose programs lower through
# the IR (16b: an atom at rest, its levels the evidence, A16b.4) (section 5; Tier 2 in A5, 3 and 4 in A6, 5 to 7 in A7, 8 and 9 in A8, 11a in A9.2, 11b in A10.3)
# Tier 11b (decision A10.3): a ring is a circuit, its charge Q a coordinate with Q_dot = I. A ring and the magnets the
# bodies carry have L = 1/2 L_s Q_dot^2 + Q_dot Phi(x) (the flux of each magnet through the ring), and the ring's
# resistance is the Rayleigh function 1/2 R Q_dot^2. Euler-Lagrange gives Faraday's law, L_s I_dot + R I = -dPhi/dt,
# and the push I dPhi/dx on the magnet. A bar on rails is the limit L_s -> 0 of its circuit: the Rayleigh function
# 1/2 (B l)^2 / R v^2. Lenz's law reversed (A11.21) is the Rayleigh function with the sign -1: it feeds energy in.
# Tier 11c (decision A10.4): the field is a coordinate. In the temporal gauge (phi = 0) the coordinates are the values
# of A on the grid's nodes, and the Maxwell density -1/4 F^2 + J . A summed over the cells is the discrete Lagrangian.
# The Yee step is its Stormer-Verlet step (action_world.MaxwellLine). A field source is a term J . A; a probe reads the
# field; a painted field and its release are initial data. A charge on a given path is a source whose field, by
# Lienard and Wiechert, solves the field's Euler-Lagrange equations along a prescribed path.
FIELD_CALLS = {"add_field_grid": "field", "add_field_source": "current", "paint_field": "field data",
               "release_field": "field data", "add_probe": "probe", "add_driven_charge": "driven charge",
               "set_field_formulation": "formulation", "set_speed_of_light": "speed of light"}
# Tier 11d (decision A10.5): Fermat's principle is an action principle for rays. A ray's action is its optical length,
# S = integral n(x) |dx|, made stationary with its ends held. A table's media are the terms of n(x); a ray is a path of
# that action, its corners where S is stationary along each surface (Snell's law, the law of reflection). The wave
# bench is the sum over paths of exp(i k S): its stationary paths are the rays, and the rest is diffraction.
OPTICS_CALLS = {"add_optical_table": "optical medium", "add_slab": "index", "add_lens": "index", "add_prism": "index",
                "add_drop": "index", "add_coating": "index", "add_hot_road": "index", "add_mirror": "mirror",
                "add_ray": "ray", "add_beam": "ray", "add_fermat_path": "fermat path", "add_wave_bench": "waves",
                "add_slit": "waves", "add_double_slit": "waves", "add_disc": "waves", "add_gap": "waves",
                "add_plates": "waves", "add_film_wedge": "waves", "add_newtons_rings": "waves", "add_charge": "waves",
                "set_optics_what_if": "what if"}
OPTICS_LABELS = {
    "optical medium": "the ambient index n0 of the table: the term n0 |dx| of S = integral n ds",
    "index": "a region of index n: its term of n(x) in S = integral n ds (the hot road's strata: n(y))",
    "mirror": "a mirror: a surface where S is stationary with the ray on one side (the law of reflection)",
    "ray": "a ray: a stationary path of S = integral n ds from its start along its direction (Fermat)",
    "fermat path": "a path of least time, S = |P - A| / v1 + |B - P| / v2, P on the boundary (A11.86)",
    "waves": "the sum over paths of exp(i k S): Huygens and Fresnel; its stationary paths are Fermat's rays",
    "what if": "a what if of optics, bent in the media or the law (A11.78)",
}
INDUCTION_CALLS = ("add_ring", "carry_magnet", "add_bar_on_rails", "add_copper_tube", "drive_ring",
                   "drive_ring_alternating", "add_coil", "ramp_solenoid")
# Tier 11a (decision A9.2): a charge q in given fields has L = 1/2 m |v|^2 - q phi(x) + q A(x) . v (SI units, as the
# engine). Each fixed source is a term of phi or of A; the charges' Coulomb pairs are a pair potential. A charge
# exchange, Stokes's drag, the slow-speed magnetism between charges (the third law fails, A11.13) and a magnetic force
# that does work (A11.6 bent) have no term of L: each is a labelled non-variational part. The engine steps the charged
# bodies by Boris (A11.12); the action gives their equations and the report.
EM_SOURCES = {"add_uniform_electric_field": "uniform E", "add_point_charge": "point charge", "add_shell": "shell",
              "add_uniform_magnetic_field": "uniform B", "add_wire": "wire", "add_loop": "loop", "add_magnet": "magnet",
              "add_monopole": "monopole"}
EM_LABELS = {
    "uniform E": "-q phi, phi = -E . x: U = -q E . x (A11.4)",
    "point charge": "-q phi, phi = k Q / |x - X| (A11.3): a fixed charge, U = k q Q / |x - X|",
    "shell": "-q phi, phi = k Q / max(|x - C|, R) (A11.3): a fixed shell, no field inside",
    "uniform B": "q A . v, A = 1/2 B x r (the symmetric gauge, A11.4)",
    "wire": "q A . v, A = (mu0 I / 4 pi) ln((r2 + l2) / (r1 + l1)) u along the wire (A11.9)",
    "loop": "q A . v, A = 2 (mu0 / 4 pi) I beta [(1 - m/2) K(m) - E(m)] / rho^2 (n x d), K and E by the AGM "
            "(A11.10, decision A10.2)",
    "magnet": "q A . v, A = (mu0 / 4 pi) m x r / r^3, a point dipole (A11.11)",
    "monopole": "q A . v on Wu and Yang's two charts (decision A10.2): B = (mu0 g / 4 pi) r / r^3 has no global A; "
                "z >= 0: A = (mu0 g / 4 pi) (z x d) / (r (r + z)), its Dirac string along -z; z < 0: "
                "A = -(mu0 g / 4 pi) (z x d) / (r (r - z)), its string along +z; the charts differ by a gauge "
                "(A11.18, A11.9 bent)",
}
# Tier 5 (decision A7.1): gravitation between bodies is a sum of pair potentials -G m_i m_j / r over the bodies in its field.
# The bends the IR holds in that term: the power of distance (A5.3), four axes (A1.14, the power d - 1), G that grows
# (A5.2, L holds t), the metric (A1.3). A norm other than Euclid's in the kinetic term (A1.26) and an oblate or a
# turning planet (A5.46, A5.27 turning) are not held yet.
# Tier 8 (decision A8.2): the joints are holonomic constraints between two bodies' points, a rope and a pulley's string
# unilateral ones; the engine solves them by impulses (sequential impulses, A7.7), as Lagrange's multipliers. Friction
# is Coulomb's set-valued law (A8.3, A19.10). The solver's settings are apparatus.
JOINT_CALLS = {"add_distance_joint": "distance joint", "add_revolute_joint": "hinge", "add_rope": "rope",
               "add_pulley": "pulley"}
SOLVER_CALLS = ("set_solver", "set_iterations", "set_warm_starting", "set_position_correction", "set_error_frame",
                "set_rest_age", "set_surface")
# Tier 9 (decision A8.3): a spring and a contact spring are potentials of the places; a dashpot and linear drag are
# Rayleigh functions (non-variational, labelled); a drive is a potential of the place and t; air drag, a heat bath and
# the engine's chains are labelled. ELEMENT_KINDS are the parts whose bodies the engine's spring world steps.
ELEMENT_KINDS = ("spring", "contact spring", "drive", "dashpot", "drag", "air drag", "friction", "joint")
UNHELD_BENDS = {"A1.26": "a speed measured by a norm other than Euclid's: T is not 1/2 m |v|^2, a quadratic form"}


class NotAction(Exception):
    """A program the IR does not hold yet: the reason names the call or the construct (docs/lab/language_cutover.md)."""


# ---- the IR (re-exported from simulation.solvers.action_ir) ------------------------------------------------------------------


# ---- from today's rows -----------------------------------------------------------------------------------------------


def _value(call, name):
    argument = call.args.get(name)
    return None if argument is None else argument.value


def _text(value):
    if isinstance(value, F.Word):
        return value.word
    return value.text if isinstance(value, F.Text) else value


def _ref_name(value):
    return value.name if isinstance(value, F.Reference) else None


def from_form(form: F.Form) -> ActionWorld:
    """The action of a program of Tiers 0 to 3 from its form: every call is a particle, a term, a constraint, a
    non-variational part or apparatus. NotAction names the first call that is none of these."""
    if str(form.tier.needed) not in ACTION_TIERS and str(form.tier.stated) not in ACTION_TIERS:
        raise NotAction(f"tier {form.tier.stated or form.tier.needed}: the IR lowers Tiers 0 to "
                        f"{ACTION_TIERS[-1]} (section 5, A5, A6)")
    particles, terms, constraints, nonvariational, apparatus, bends = [], [], [], [], [], []
    for index, call in enumerate(form.calls):
        method = call.method
        if method in PARTICLE_CALLS:
            particle, made = _particle(call, index)
            particles.append(particle)
            terms.extend(made[0])
            constraints.extend(made[1])
            nonvariational.extend(made[2])
        elif method == "set_planet":
            planet = _text(_value(call, "planet"))
            if planet in (None, "none") or not isinstance(planet, str):
                apparatus.append(Part("setting", method, data={}, origin=index))
            elif getattr(_value(call, "turning"), "on", False):
                raise NotAction("a turning planet: the scene's frame turns with it, a term the IR does not hold yet")
            else:
                centred = getattr(_value(call, "centred"), "on", False)
                label = (f"the pull of {planet}, its centre the origin: U = -G M m / |x| (A5.27)" if centred
                         else f"the pull of {planet}")
                terms.append(Part("planet field", label, data={"planet": F.Text(planet), "centred": centred},
                                  origin=index))
        elif method == "set_gravitation":
            if getattr(_value(call, "on"), "on", True):
                reach = _value(call, "reach")  # decision S3: a bent law's reach (A5.3)
                terms.append(Part("gravitation", "gravitation between the bodies: a pair potential -G m_i m_j / r for "
                                  "each pair in its field (A5.8, A5.12); Newton's pull at once (A5.1)",
                                  data={} if reach is None else {"reach": reach}, origin=index))
            else:
                apparatus.append(Part("setting", method, data={}, origin=index))
        elif method == "set_metric":
            name = _text(_value(call, "name"))
            if name != "euclidean":
                bends.append("A1.3")
            apparatus.append(Part("metric", method, data={"name": name}, origin=index))
        elif method == "set_relativity":  # Tier 13b (decision A11.11)
            if getattr(_value(call, "on"), "on", True):
                light = next((c for c in form.calls if c.method == "set_speed_of_light"), None)
                speed = _value(light, "c") if light is not None else None
                terms.append(Part("relativity", "special relativity: each free particle's action is S = -m c^2 "
                                  "integral d tau, L = -m c^2 sqrt(1 - |v|^2/c^2) (A13.19); d tau^2 = dt^2 - |dx|^2/c^2 "
                                  "is the interval, kept by the Lorentz boosts", data={"c": speed}, origin=index))
            else:
                apparatus.append(Part("setting", method, data={}, origin=index))
        elif method in STATISTICAL_CALLS:  # Tier 12 (decision A11.13)
            kind, label = STATISTICAL_CALLS[method]
            name = _text(_value(call, "name"))
            data = {"name": F.Text(str(name)), "method": F.Text(method)}
            if kind == "gas":
                terms.append(Part("gas", f"{name}: {label}", (), data, index))
            else:
                nonvariational.append(Part(kind if kind != "langevin" else "langevin", f"{name}: {label}", (), data,
                                           index))
        elif method in ("add_field", "add_flow"):  # Tier 13a (decision A11.20): the continuum by its density
            name = _text(_value(call, "name"))
            data = {"name": F.Text(str(name)), "method": F.Text(method)}
            if method == "add_field":
                nonvariational.append(Part("diffusion", f"{name}: {CONTINUUM_LABELS['diffusion']}", (), data, index))
            else:
                kind = _text(_value(call, "kind")) or "taylor_green"
                data["kind"] = F.Text(kind)
                projected = not any(c.method == "bend" and "A13a.2.1" in str(_value(c, "assumption"))
                                    for c in form.calls)
                if kind == "taylor_green":
                    label = "ideal fluid" if projected else "pressureless fluid"
                    terms.append(Part("fluid", f"{name}: {CONTINUUM_LABELS[label]}", (), data, index))
                else:
                    terms.append(Part("fluid", f"{name}: {CONTINUUM_LABELS['ideal fluid']}", (), data, index))
                    nonvariational.append(Part("viscosity", f"{name}: {CONTINUUM_LABELS[kind]}", (), data, index))
        elif method == "add_wave_function":  # Tier 14a (decision A11.22): Schrodinger's field Lagrangian
            name = _text(_value(call, "name"))
            shape = _text(_value(call, "shape")) or "free"
            terms.append(Part("matter wave", f"{name}: {SCHRODINGER_LABEL} V: {shape} (A14a.15)", (),
                              {"name": F.Text(str(name)), "shape": F.Text(str(shape))}, index))
        elif method == "add_wave_plane":  # Tier 14a (A14a.17): Schrodinger's field Lagrangian in two axes
            name = _text(_value(call, "name"))
            terms.append(Part("matter wave plane", f"{name}: {SCHRODINGER_LABEL.replace('|psi_x|^2', '|grad psi|^2')} "
                              "in two axes; walls from rectangles (A14a.17)", (), {"name": F.Text(str(name))}, index))
        elif method in ("add_plane_wall", "start_plane_packet"):  # the plane's V and its initial data (A14a.1, A14a.15)
            apparatus.append(Part("initial data" if method == "start_plane_packet" else "apparatus", method,
                                  data={}, origin=index))
        elif method == "add_atom":  # Tier 16b (A16b.4): a hydrogen-like atom at rest, its levels the evidence
            name = _text(_value(call, "name"))
            terms.append(Part("atom", f"{name}: the electron's Dirac action in V = -Z alpha hbar c / r; its stationary "
                              "states are the levels (A16b.2, A16b.5)", (), {"name": F.Text(str(name))}, index))
        elif method == "add_universe":  # Tier 18a (decision A12.10): the minisuperspace action, a(t) the coordinate
            name = _text(_value(call, "name"))
            terms.append(Part("universe", f"{name}: S = (3 c^2 / 8 pi G) integral (-a a_dot^2 / N - N a^3 rho(a) "
                              "8 pi G / (3 c^2)) dt, the scale factor a the coordinate and the lapse N its multiplier; "
                              "varying N gives Friedmann's first equation (A18.1)", (),
                              {"name": F.Text(str(name))}, index))
        elif method == "add_comoving_galaxy":  # a galaxy the universe carries: x = a(t) chi, a given path (A18.1)
            apparatus.append(Part("apparatus", "a comoving galaxy, x = a(t) chi, carried by the universe (A18.1)",
                                  data={}, origin=index))
        elif method == "set_fine_structure":  # the world's own alpha (A16b.4), read where alpha enters
            apparatus.append(Part("apparatus", "the world's own alpha (A16b.4)", data={}, origin=index))
        elif method == "set_hbar":  # the world's own hbar (A14a.20), read by the planes and the tree's edge
            apparatus.append(Part("apparatus", "the world's own hbar (A14a.20)", data={}, origin=index))
        elif method == "start_packet":  # Tier 14a: a Gaussian packet is the field's initial data (A14a.1)
            apparatus.append(Part("initial data", "a Gaussian packet: the start psi(x, 0) of the field (A14a.1)",
                                  data={}, origin=index))
        elif method in GAS_PARTS:  # Tier 12 (decision A11.13): a wall, a piston, a hole, the snapshots of a gas
            what = GAS_PARTS[method]
            kind = _text(_value(call, "kind")) if what == "wall" else None
            name = _text(_value(call, "name"))
            if what == "wall" and kind in ("thermal", "speed-keeping"):
                nonvariational.append(Part("noisy wall", f"{name}: a {kind} wall re-emits each disc with a speed drawn "
                                           "from the seeded generator (A12.17, A12.31): noise, no L", (),
                                           {"name": F.Text(str(name))}, index))
            elif what == "piston":
                nonvariational.append(Part("moving wall", f"{name}: a piston, a wall on a given path: a constraint that "
                                           "holds t and does work on the gas (A12.94)", (), {"name": F.Text(str(name))},
                                           index))
            else:
                apparatus.append(Part("apparatus", method, origin=index))
        elif method in RELATIVITY_APPARATUS:  # Tier 13b: clocks, events and lifetimes read the run
            apparatus.append(Part("apparatus", method, origin=index))
        elif method == "set_oblateness":
            raise NotAction("an oblate planet: its J2 term (A5.46) is not in the IR yet")
        elif method == "add_rigid_body":  # Tier 6 (decision A7.4): a place and an angle, T = 1/2 m |v|^2 + 1/2 I w^2
            name = _text(_value(call, "name"))
            particles.append(Particle(name, _value(call, "x"), _value(call, "v"), _value(call, "mass"), "", index,
                                      {"rigid": {k: _value(call, k) for k in ("shape", "orientation", "omega")}}))
        elif method == "set_torque":
            body = _ref_name(_value(call, "object_id"))
            torque = _value(call, "torque")
            terms.append(Part("given torque", f"the torque {_text(_value(call, 'name'))!r} on {body}: about a fixed "
                              "axis, the gradient of U = -tau theta, variational (A6.10)", (body,),
                              {"name": _value(call, "name"), "torque": None if isinstance(torque, F.Word) else torque},
                              index))
        elif method == "add_body_in_space":  # Tier 6 (decision A7.5): an orientation in SO(3), T = 1/2 w . I w
            name = _text(_value(call, "name"))
            data = {k: _value(call, k) for k in ("shape", "moments", "omega", "orientation", "orbiters")}
            particles.append(Particle(name, None, None, _value(call, "mass"), "spin", index, {"spin": data}))
            orbiters = isinstance(data["orbiters"], F.Build)
            terms.append(Part("rigid body in space", f"{name}: a rigid body turning about its fixed centre, its "
                              "orientation a rotation, T = 1/2 Omega . I Omega on its principal axes (A6.16)"
                              + ("; its orbiters pull on its spread of mass, a potential of its orientation and of t "
                                 "(the gravity gradient, A6.19)" if orbiters else "; no torque: a free body"),
                              (name,), {"orbiters": orbiters}, index))
        elif method == "set_gravity":
            g = _value(call, "field")
            if g is None or isinstance(g, F.Word):
                apparatus.append(Part("setting", method, data={}, origin=index))
            else:
                terms.append(Part("gravity field", "a uniform field g on every body with a mass: U = -m g . x (A2.14)",
                                  data={"g": g}, origin=index))
        elif method in ("set_field_on", "schedule_field"):
            name = _text(_value(call, "name"))
            if name not in SWITCHED_FIELDS:
                raise NotAction(f"the field {name!r} switched at a moment has no window in the action yet")
            on = getattr(_value(call, "on"), "on", True)
            time = _value(call, "time") if method == "schedule_field" else None
            when = "at the start" if time is None else f"from {time.value:g} s"
            terms.append(Part("field switch", f"the {name} switched {'on' if on else 'off'} {when}: L holds t (A5.15)",
                              data={"name": name, "on": on, "time": time}, origin=index))
        elif method == "schedule_acceleration":
            body = _ref_name(_value(call, "object_id"))
            data = {k: a.value for k, a in call.args.items() if k != "object_id"}
            terms.append(Part("scheduled field", f"a field added to {body}'s from a moment", (body,), data, index))
        elif method in FORCE_CALLS:
            terms.append(_force_part(call, index))
        elif method == "set_collisions":
            kind = _text(_value(call, "kind"))
            if kind in (None, "none"):
                apparatus.append(Part("setting", method, data={}, origin=index))
            elif kind in IMPACT_LAWS:
                nonvariational.append(_impact_law(kind, index))
            elif kind == "contact":  # Tier 7 (decision A7.6): shapes in contact, a unilateral constraint
                nonvariational.append(Part("contact law", "contacts of shapes: the gap g(q) >= 0 between two outlines "
                                           "(the separating axis test, A7.3), a unilateral constraint; at a contact an "
                                           "impulse along the normal changes v and w (A7.5) by Newton's restitution e, "
                                           "a fitted law (A7.6), the pairs solved by sequential impulses (A7.7, a "
                                           "method); no friction: the impulse has no tangential part", (), {}, index))
            else:
                raise NotAction(f"collisions {kind}: no contact law of that name in the action")
        elif method == "add_static_body":  # Tier 7 (decision A7.6): a body held still, of infinite mass (A7.8)
            name = _text(_value(call, "name"))
            particles.append(Particle(name, _value(call, "x"), None, None, "static", index,
                                      {"shape": _value(call, "shape")}))
            constraints.append(Part("held still", f"{name}: a static body, its place and angle fixed (A7.8); a "
                                    "contact with it takes momentum out of the bodies", (name,), {}, index))
        elif method in ("set_restitution", "set_pair_restitution"):
            bodies = tuple(_ref_name(_value(call, k)) for k in ("first_id", "second_id")
                           if _value(call, k) is not None)
            apparatus.append(Part("restitution", method, bodies, {"e": _value(call, "e")}, index))

        elif method == "add_rocket":
            name = _text(_value(call, "name"))
            particles.append(Particle(name, _value(call, "x"), _value(call, "v"), _value(call, "payload"), "rocket",
                                      index))
            nonvariational.append(Part("variable mass", f"{name}, a rocket: its mass falls as it burns and the exhaust "
                                       "takes momentum away (A4.13); no L of a fixed mass holds it, and the engine "
                                       "steps it", (name,), {}, index))
        elif method in ROCKET_CALLS:
            apparatus.append(Part("apparatus", method, origin=index))
        elif method == "unregister":
            body = _ref_name(_value(call, "object_id"))
            name = _text(_value(call, "name"))
            terms.append(Part("out of a field", f"{body} is out of the {name}'s field: no term of it in {body}'s U",
                              (body,), {"name": name}, index))
        elif method in NONVARIATIONAL_CALLS:
            body = _ref_name(_value(call, "object_id"))
            nonvariational.append(Part("impact", f"{body} comes to rest where its watch fires (a perfectly inelastic "
                                       "impact)", (body,), {}, index))
        elif method == "step_by_action":  # the action's own step, made again from the world (calls)
            continue
        elif method == "set_charge":  # Tier 11a (decision A9.2): q enters L through -q phi + q A . v
            body = _ref_name(_value(call, "object_id"))
            terms.append(Part("charge", f"{body} carries q", (body,), {"q": _value(call, "charge")}, index))
        elif method in EM_SOURCES:
            kind = EM_SOURCES[method]
            name = _text(_value(call, "name"))
            data = {k: a.value for k, a in call.args.items() if k != "name"}
            terms.append(Part(kind, f"{name}: {EM_LABELS[kind]}", (), dict(data, name=F.Text(name)), index))
        elif method == "set_electrostatics":
            on = getattr(_value(call, "on"), "on", True)
            apparatus.append(Part("electrostatics", method, data={"on": on}, origin=index))
        elif method == "set_magnetism_between_charges":
            if getattr(_value(call, "on"), "on", True):
                nonvariational.append(Part("lorentz force without potential", "the slow-speed magnetism between "
                                           "moving charges (A11.13): each charge's B acts on the others at once, so "
                                           "the pair forces are not equal and opposite and no L gives them (Darwin's "
                                           "L, of order v^2/c^2, keeps the third law); a generalized force Q = q v x "
                                           "B_slow of Lagrange-d'Alembert (decision A10.2)", (), {"law": "A11.13"},
                                           index))
            else:
                apparatus.append(Part("setting", method, data={}, origin=index))
        elif method == "share_charge":
            bodies = tuple(_ref_name(_value(call, k)) for k in ("first_id", "second_id"))
            nonvariational.append(Part("charge exchange", f"{' and '.join(bodies)} touch and share their charge "
                                       "(A11.89): q changes at a moment, an event outside L", bodies, {}, index))
        elif method == "set_stokes_drag":
            body = _ref_name(_value(call, "object_id"))
            nonvariational.append(Part("stokes drag", f"Stokes's drag on {body}, -6 pi eta a v / (1 + slip) (A11.88): "
                                       "a Rayleigh function R = 3 pi eta a |v|^2 / (1 + slip), non-variational",
                                       (body,), {k: _value(call, k) for k in ("radius", "viscosity", "slip")},
                                       index))
        elif method == "watch_arrival":
            apparatus.append(Part("apparatus", method, origin=index))
        elif method in INDUCTION_CALLS:  # Tier 11b (decision A10.3)
            data = {k: a.value for k, a in call.args.items()}
            name = _text(data.get("name"))
            if method == "add_ring":
                terms.append(Part("ring", f"{name}: a circuit, its charge Q a coordinate: 1/2 L_s Q_dot^2 in T, "
                                  "1/2 R Q_dot^2 its Rayleigh function (A11.22)", (), data, index))
                nonvariational.append(Part("ring resistance", f"{name}: the resistance R of the wire, the Rayleigh "
                                           "function 1/2 R Q_dot^2: Joule's heat R I^2 (A11.22, A11.27)", (), {},
                                           index))
            elif method == "carry_magnet":
                body = _ref_name(data["carried_by"])
                terms.append(Part("carried magnet", f"{name} on {body}: Q_dot Phi(x) for each ring, Phi the flux of "
                                  "the magnet through the ring (A11.19)", (body,), data, index))
            elif method == "add_bar_on_rails":
                body = _ref_name(data["body_id"])
                nonvariational.append(Part("rails drag", f"{name}: the bar {body} on rails, the limit L_s -> 0 of its "
                                           "circuit: R = 1/2 (B l)^2 / R_c v^2, a Rayleigh function (A11.20)",
                                           (body,), data, index))
            elif method == "add_copper_tube":
                nonvariational.append(Part("tube drag", f"{name}: the eddy rings of a tube, -k v, a Rayleigh function "
                                           "1/2 k v^2 (A11.29)", (), data, index))
            else:
                terms.append(Part("circuit part", f"{name}: {method} (Tier 11b), handled outside the action's arithmetic",
                                  (), data, index))
        elif method in OPTICS_CALLS:  # Tier 11d (decision A10.5)
            kind = OPTICS_CALLS[method]
            data = {k: a.value for k, a in call.args.items()}
            name = _text(data.get("name")) if "name" in data else method
            if kind == "what if":
                apparatus.append(Part("setting", method, data={}, origin=index))
            else:
                terms.append(Part(kind, f"{name}: {OPTICS_LABELS[kind]}", (), data, index))
        elif method in FIELD_CALLS:  # Tier 11c (decision A10.4)
            kind = FIELD_CALLS[method]
            data = {k: a.value for k, a in call.args.items()}
            name = _text(data.get("name")) if "name" in data else method
            if kind == "field":
                terms.append(Part("field", f"{name}: the field A on the grid's nodes, coordinates of the action; L = "
                                  "sum ds^d [eps0/2 |A_dot|^2 - 1/(2 mu0) |curl A|^2], the Maxwell density -1/4 F^2 "
                                  "summed over the cells (temporal gauge, phi = 0)", (), data, index))
            elif kind == "current":
                terms.append(Part("current", f"{name}: a given current J on the grid, the term J . A of L",
                                  (), data, index))
            elif kind == "driven charge":
                terms.append(Part("current", f"{name}: a charge on a given path, the current J = q v delta(x - r(t)) "
                                  "of the term J . A; its field by Lienard and Wiechert solves the field's "
                                  "Euler-Lagrange equations along a prescribed path", (), data, index))
            elif kind in ("probe", "field data"):
                apparatus.append(Part("apparatus", method, data={}, origin=index))
            else:
                apparatus.append(Part("setting", method, data={}, origin=index))
        elif method == "set_lenz_sign":
            sign = _value(call, "sign")
            sign = getattr(sign, "args", {}).get("number", sign)
            sign = float(sign.value) if hasattr(sign, "value") else float(sign)
            if sign < 0.0:
                nonvariational.append(Part("lenz reversed", "Lenz's law reversed (A11.21): each resistance enters R "
                                           "with the sign -1, so the Rayleigh function feeds energy in and the "
                                           "current runs away", (), {"sign": sign}, index))
            else:
                apparatus.append(Part("setting", method, data={}, origin=index))
        elif method == "set_induction":
            apparatus.append(Part("setting", method, data={}, origin=index))
        elif method in TIER9_PARTS or method in JOINT_CALLS or method == "set_friction":
            made = _element(call, index)
            (nonvariational if made.kind in NONVARIATIONAL_KINDS else
             constraints if made.kind in CONSTRAINT_KINDS else terms).append(made)
        elif method in ("add_chain", "add_slinky"):
            nonvariational.append(_chain(call, index))
        elif method == "set_velocity":  # decision A11.15: a strike sets one mass's start velocity, initial data of L
            apparatus.append(Part("initial data", "a strike: the start velocity of one mass of a chain (A0.25)",
                                  data={}, origin=index))
        elif method == "set_heat_bath":
            apparatus.append(Part("heat bath", "a closed bath of heat capacity C that the heat of the dashpots, the "
                                  "drag and the meetings warms (A3.13): a subsystem of the motion", (),
                                  {"capacity": _value(call, "capacity")}, index))
        elif method in SOLVER_CALLS:
            apparatus.append(Part("apparatus", method, origin=index))
        elif method in APPARATUS_CALLS:
            apparatus.append(Part("apparatus", method, origin=index))
            if method == "bend":
                bends.append(_text(_value(call, "assumption")) or _text(_value(call, "assumption_id"))
                             or _text(_value(call, "rule")) or "a bend")
                if bends[-1] in UNHELD_BENDS:
                    raise NotAction(f"{bends[-1]} bent: {UNHELD_BENDS[bends[-1]]}")
            if method == "set_third_law" and not getattr(_value(call, "on"), "on", True):
                bends.append("A2.19")  # the third law off: a pair acts on its first body alone
        else:
            raise NotAction(f"the call {method} (from `{call.word}`) has no place in the action yet")
    if "A2.19" in bends:
        terms = [_one_sided(t) if t.kind == "pair force" else t for t in terms]
    if "A11.6" in bends:  # decision A9.2: the magnetic force bent to do work has no potential A
        nonvariational.append(Part("lorentz force without potential", "the magnetic force bent to do work (A11.6): no "
                                   "A gives a force with a part along v, so no L holds it; a generalized force Q = "
                                   "share |q v x B| v / |v| of Lagrange-d'Alembert (decision A10.2)",
                                   tuple(t.bodies[0] for t in terms if t.kind == "charge"), {}))
    charged = [t.bodies[0] for t in terms if t.kind == "charge"]
    stated = [p for p in apparatus if p.kind == "electrostatics"]
    if len(charged) > 1 and (not stated or stated[-1].data["on"]):  # A11.3: on unless the program turns it off
        terms.append(Part("coulomb", "the charges' Coulomb pairs: U = k q_i q_j / |x_i - x_j| for each pair (A11.3); "
                          "the field of each charge at once (A5.1, a limit of the retarded field)", tuple(charged), {}))
    for name in SWITCHED_FIELDS:
        _window(terms, name)  # NotAction where a field is on in more than one window
    for bend in UNSTEPPED_BENDS:
        if bend in bends:
            nonvariational.append(_unstepped(bend, particles))
    forced = [c for c in form.calls if c.method == "set_formulation" and _text(_value(c, "name")) == "gravitation"
              and _text(_value(c, "formulation")) == "force"]
    if forced and "A1.3" in bends and any(t.kind == "gravitation" for t in terms):  # decision A7.2
        nonvariational.append(Part("force without potential", "gravitation given as a force, G m1 m2 / r^2 along the "
                                   "metric's unit direction (A5.12): in a metric other than Euclid's that direction is "
                                   "not -grad of -G m1 m2 / r, so no U gives the force; the engine steps the bodies",
                                   tuple(p.name for p in particles if p.mass is not None), {}))
    theory = _classify_theory(form, terms, nonvariational, bends)
    return ActionWorld(theory, form.axes, tuple(particles), (), tuple(terms), tuple(constraints),
                       tuple(nonvariational), tuple(apparatus), tuple(str(b) for b in bends), form)


_QUANTUM_TERM_KINDS = frozenset(("matter wave", "matter wave plane", "atom"))
_QUANTUM_CALL_METHODS = frozenset((
    "add_atom",
    "add_wave_function",
    "add_wave_plane",
    "add_spin_beam",
    "add_spin_pairs",
    "add_ghz_triples",
    "set_hbar",
    "set_fine_structure",
    "add_eigen",
    "add_lindblad",
    "add_gpe",
    "add_dirac",
    "add_schrodinger",
))
_FIELD_TERM_KINDS = frozenset((
    "field",
    "current",
    "uniform E",
    "point charge",
    "shell",
    "uniform B",
    "wire",
    "loop",
    "magnet",
    "monopole",
    "coulomb",
    "ring",
    "carried magnet",
    "circuit part",
    "optical medium",
    "index",
    "mirror",
    "ray",
    "fermat path",
    "waves",
))
_THERMO_NV_KINDS = frozenset(("langevin", "markov", "map", "state"))


def _classify_theory(form: F.Form, terms, nonvariational, bends) -> str:
    """Classify the physical theory regime of a lowered Form from its terms, calls, tier, and bends."""
    term_kinds = {t.kind for t in terms}
    nv_kinds = {p.kind for p in nonvariational}
    call_methods = {c.method for c in form.calls}
    bend_ids = [str(b) for b in bends]
    tier_str = str(form.tier.stated or form.tier.needed or "")

    has_qft = any(b.startswith("A17") for b in bend_ids) or tier_str.startswith("17")
    has_quantum = (
        bool(term_kinds & _QUANTUM_TERM_KINDS)
        or "born" in nv_kinds
        or bool(call_methods & _QUANTUM_CALL_METHODS)
        or any(b.startswith(("A14", "A16")) for b in bend_ids)
        or tier_str.startswith(("14", "16"))
    )
    has_universe = "universe" in term_kinds or tier_str.startswith("18") or any(
        b.startswith("A18") for b in bend_ids
    )
    has_special = (
        "relativity" in term_kinds
        or tier_str == "13b"
        or any(b.startswith(("A13b", "A13.")) and not b.startswith("A13a.") for b in bend_ids)
    )
    has_post_newtonian = tier_str == "15a" or any(b.startswith("A15a") for b in bend_ids)
    has_gr = has_universe or tier_str.startswith("15") or any(b.startswith("A15") for b in bend_ids)
    has_fields = (
        bool(term_kinds & _FIELD_TERM_KINDS)
        or tier_str.startswith("11")
        or any(b.startswith("A11") for b in bend_ids)
        or ("set_speed_of_light" in call_methods and not has_special)
    )
    has_thermo = (
        "gas" in term_kinds
        or bool(nv_kinds & _THERMO_NV_KINDS)
        or tier_str == "12"
        or any(b.startswith("A12") for b in bend_ids)
    )

    if has_qft or (has_quantum and has_universe):
        return "core"
    if has_quantum:
        return "quantum_mechanics"
    if has_special:
        return "special_relativistic"
    if has_post_newtonian:
        return "post_newtonian"
    if has_gr or has_fields:
        return "classical_fields"
    if has_thermo:
        return "thermodynamics"
    return "galilean" if bend_ids else "newtonian"


TIER9_PARTS = ("add_spring", "add_contact_spring", "add_dashpot", "set_drag", "set_air_drag", "set_driving_force",
               "remove_spring")
NONVARIATIONAL_KINDS = ("dashpot", "drag", "air drag", "friction", "rope", "pulley")
CONSTRAINT_KINDS = ("distance joint", "hinge")


def _ends(call):
    """(bodies, anchor): a two-ended element's bodies and its fixed point (a form value) or None."""
    first = _ref_name(_value(call, "first_id")) or _ref_name(_value(call, "object_id"))
    second = _ref_name(_value(call, "second_id"))
    bodies = (first,) if second is None else (first, second)
    return bodies, _value(call, "anchor")


def _end_text(bodies, anchor):
    there = bodies[1] if len(bodies) > 1 else (_vector_text(anchor) if anchor is not None else "its anchor")
    return f"|{bodies[0]} - {there}|"


def _vector_text(value):
    if isinstance(value, F.Vector):
        return "(" + ", ".join(f"{c.value:g}" for c in value.components) + ") m"
    return str(getattr(value, "value", value))


def _element(call, index):
    """A Tier 8 or Tier 9 element of the engine as a part of the action (decisions A8.2, A8.3)."""
    method = call.method
    name = _text(_value(call, "name"))
    bodies, anchor = _ends(call)
    data = {k: a.value for k, a in call.args.items()}
    if method == "add_spring":
        cubic = _value(call, "cubic")
        text = f"1/2 k (d - l)^2" + (" + 1/4 c (d - l)^4" if isinstance(cubic, F.QuantityValue) else "") + \
            f", d = {_end_text(bodies, anchor)}"
        return Part("spring", f"the spring {name!r}: U = {text}; Hooke's law, a potential (A9.1)", bodies,
                    dict(data, text=text), index)
    if method == "add_contact_spring":
        law = _text(_value(call, "law")) or "hooke"
        text = ("1/2 k s^2" if law == "hooke" else "8/15 E sqrt(R) s^(5/2)") + \
            f" for s = reach - {_end_text(bodies, anchor)} > 0, else 0"
        return Part("contact spring", f"the contact spring {name!r} ({law}): U = {text}; a potential of the places, "
                    "one-sided and smooth to first order at s = 0 (A9.12)", bodies, dict(data, text=text), index)
    if method == "set_driving_force":
        text = f"-F0 cos(Omega t + phi) . {bodies[0]}"
        return Part("drive", f"the drive {name!r} on {bodies[0]}: U = {text}; L holds t, so the drive does work "
                    "(A9.4)", bodies, dict(data, text=text), index)
    if method == "remove_spring":
        return Part("spring removed", f"the spring {name!r} taken away: its term leaves L (A9.17)", (), data, index)
    if method == "add_dashpot":
        fed = isinstance(_value(call, "source"), F.Word)
        text = f"R = 1/2 b (d/dt {_end_text(bodies, anchor)})^2"
        return Part("dashpot", f"the dashpot {name!r}: {text}, a Rayleigh function (Lagrange-d'Alembert, "
                    "non-variational, A9.3)" + ("; b < 0, fed by an outside source, puts energy in" if fed else
                                                "; E falls at 2R"), bodies, dict(data, text=text), index)
    if method == "set_drag":
        text = f"R = 1/2 b |{bodies[0]}.v|^2"
        return Part("drag", f"linear drag on {bodies[0]}: {text}; a medium's force, labelled non-variational "
                    "(A9.3); E falls at 2R", bodies, dict(data, text=text), index)
    if method == "set_air_drag":
        return Part("air drag", f"air drag on {bodies[0]}: F = -1/2 rho C_d A |v| v, a medium's force, labelled "
                    "non-variational (A9.27); E falls at |F| |v|", bodies, data, index)
    if method == "set_friction":
        rest = ("; mu_s rises with the time at rest, mu_s(t) = mu_inf - (mu_inf - mu0) exp(-t/tau), a fitted law "
                "(A8.24)" if isinstance(_value(call, "repose"), F.Build) else "")  # decision A8.5
        return Part("friction", "Coulomb's friction at each contact: a set-valued law, |f_t| <= mu_s N at rest, "
                    "f_t = -mu_k N v_t/|v_t| in a slip; R = mu_k N |v_t|, of degree one (A8.3, A19.10); "
                    "non-variational, a fitted law" + rest, (), data, index)
    kind = JOINT_CALLS[method]
    second = bodies[1] if len(bodies) > 1 else "a fixed point"
    what = {"distance joint": f"|a1 - a2| = l between {bodies[0]} and {second}: holonomic (A8.15)",
            "hinge": f"a1 = a2, {bodies[0]} pinned to {second}: holonomic (A8.15)",
            "rope": f"|a1 - a2| <= L between {bodies[0]} and {second}: unilateral, it pulls and cannot push (A8.13)",
            "pulley": f"|a1 - axle| + |a2 - axle| <= L, {bodies[0]} and {second} over a fixed wheel: unilateral "
                      "(A8.26)"}[kind]
    if kind == "pulley" and isinstance(_value(call, "wheel_mass"), F.QuantityValue):  # decision A8.5, A8.27
        what += ("; the wheel, a disc of mass M pinned at the axle, adds 1/2 I omega^2 to T with I = 1/2 M R^2, and "
                 "the string rolls on it without slip, omega R = the speed of a leg: a holonomic constraint (A8.27)")
    return Part(kind, f"the {kind} {name!r}: {what}; the engine solves it by impulses, as Lagrange's multipliers "
                "(A7.7)", bodies, data, index)


def _chain(call, index):
    name = _text(_value(call, "name"))
    return Part("chain", f"the {call.method[4:]} {name!r}: beads that the engine makes, joined by springs, U = sum "
                "1/2 k (|x_i+1 - x_i| - l)^2 (A9.8); their bodies are the engine's and keep its step", (), {}, index)


def _impact_law(kind, index):
    """Tier 4's impact law at the unilateral constraint of each pair of bodies with a radius (A4.8, A4.9)."""
    e = IMPACT_LAWS[kind]
    what = ("elastic, e = 1: the limit of a stiff repulsion, so T is kept across the impact" if e == 1.0 else
            "perfectly inelastic, e = 0: the bodies stick, and T falls by mu |v_rel|^2 / 2")
    return Part("impact law", f"impacts at |x1 - x2| = r1 + r2, a unilateral constraint, by Newton's restitution, "
                f"{what}; a fitted law that the root does not derive (A4.8); momentum is kept across each impact by "
                "translation symmetry (A4.10)", (), {"kind": kind, "e": e}, index)


def _force_part(call, index):
    """A Tier 2 force as a potential term: a given force on one body, U = -F . x, or a pair, U = -F . (x1 - x2)
    (A2.12, A2.15); scheduled, it holds the moment it begins (A0.26) and L holds t. A force `none` ends the one of its
    name."""
    method = call.method
    pair = method.endswith("_pair")
    if pair:
        bodies = (_ref_name(_value(call, "first_id")), _ref_name(_value(call, "second_id")))
    else:
        bodies = (_ref_name(_value(call, "object_id")),)
    force = _value(call, "force")
    data = {"name": _value(call, "name"), "force": None if isinstance(force, F.Word) else force,
            "time": _value(call, "time") if method.startswith("schedule") else None}
    name = _text(data["name"])
    when = "" if data["time"] is None else f" from {data['time'].value:g} s"
    if data["force"] is None:
        what = f"the force {name!r} ends{when.replace(' from ', ' at ')}"
    elif pair:
        what = f"the pair {name!r}{when}: U = -F . ({bodies[0]} - {bodies[1]}), a potential of the relative place"
    else:
        what = f"the force {name!r} on {bodies[0]}{when}: U = -F . x, uniform in space"
    return Part("pair force" if pair else "given force", what, bodies, data, index)


def _one_sided(part):
    """A pair with the third law off (A2.19): the force on its first body alone, U = -F . x1."""
    label = part.label.replace(f"U = -F . ({part.bodies[0]} - {part.bodies[1]}), a potential of the relative place",
                               f"on {part.bodies[0]} alone (third law off, A2.19): U = -F . x")
    return replace(part, kind="one-sided pair force", label=label)


def _unstepped(bend, particles):
    named = tuple(p.name for p in particles if p.mass is not None)
    if bend == "A2.3":
        return Part("first-order law", "Aristotle's law, v = F/k (A2.3 bent): a first-order law with no Lagrangian of "
                    "the form T - U; the engine's step moves the bodies", named, {})
    return Part("directional inertia", "a directional inertia (A2.21 bent): T = 1/2 v . M v with a tensor M, a "
                "kinetic term the IR does not hold yet; the engine's step moves the bodies", named, {})


def _particle(call, index):
    """A particle from a body's call, with the terms, constraints and non-variational parts the call carries."""
    name = _text(_value(call, "name"))
    method = call.method
    terms, constraints, nonvariational = [], [], []
    if method == "add_object":
        particle = Particle(name, _value(call, "x"), _value(call, "v"), None, "", index)
        terms.append(Part("uniform field", f"the field per unit mass on {name}", (name,), {"a": _value(call, "a")},
                          index))
    elif method == "add_body":
        gm = _value(call, "gm")  # A5.43: a body whose pull is given by its G M
        mass = _value(call, "mass")
        if isinstance(gm, F.QuantityValue) and not isinstance(mass, F.QuantityValue):
            from physics.gravitation.units import G
            m = gm.to_quantity() / G  # A5.43: the inertia's mass, G's range in it, as the Scene takes it
            mass = F.QuantityValue(m.value, m.lower, m.upper, (0, 0, 1, 0, 0))
        particle = Particle(name, _value(call, "x"), _value(call, "v"), mass, "", index,
                            {} if gm is None else {"gm": gm})

    elif method == "add_rate_object":
        particle = Particle(name, _value(call, "x"), None, None, "rate", index)
        nonvariational.append(Part("rate law", f"{name}'s velocity is a rate times its place, v = k x: a first-order "
                                   "law with no Lagrangian", (name,), {"rate": _value(call, "rate")}, index))
    else:  # add_path, add_curve: the place is a function of the time, a holonomic constraint with no freedom left
        still = method == "add_curve"
        particle = Particle(name, None, None, None, "path", index)
        what = "a still guide curve (no rider)" if still else "a prescribed path: x = x(t) fixes every coordinate"
        constraints.append(Part("prescribed path", f"{name}: {what}", (name,), {}, index))
    return particle, (terms, constraints, nonvariational)


# ---- back to the Scene's calls ---------------------------------------------------------------------------------------


def calls(world: ActionWorld) -> tuple:
    """The Scene calls of a world read from a form, each made from the IR's part that owns it, in the form's order: a
    body's place, velocity and mass from its particle, a body's given acceleration from its uniform-field term, the
    planet from its field term, a path from its constraint; apparatus as it stands."""
    form = world.form
    if form is None:
        raise NotAction("a world of the action's own rows lowers by `lower_rows` directly")
    field_of = {t.bodies[0]: t for t in world.terms if t.kind == "uniform field"}
    by_origin = {p.origin: p for p in world.particles}
    out = []
    for index, call in enumerate(form.calls):
        if index in by_origin:
            particle = by_origin[index]
            args = dict(call.args)
            for key, value in (("x", particle.place), ("v", particle.velocity), ("mass", particle.mass)):
                if key == "mass" and "gm" in particle.data:
                    continue  # A5.43: the body is given by its G M; the IR's mass G M / G is the Scene's own
                if key in args and value is not None:
                    args[key] = replace(args[key], value=value)
            if call.method == "add_object":
                args["a"] = replace(args["a"], value=field_of[particle.name].data["a"])
            out.append(replace(call, args=args))
        elif call.method != "step_by_action":  # made again below, from the world
            out.append(call)
    unstepped = any(b in world.bends for b in UNSTEPPED_BENDS) or named_integrator(world) is not None \
        or _centred(world) or relativity_c(world) is not None  # decision A7.1: a centred planet's pull, -G M m / |x|,
    # is the World's (A5.28); decision A11.11: a relativistic body steps by the engine's d(gamma m v)/dt = F
    pulled = in_gravitation(world)  # decision A7.1: the World steps the bodies in gravitation, by the integrator named
    for particle in world.free if STEP_BY_ACTION and not unstepped else ():  # a body with a mass steps by its action's Stormer-Verlet (A10.9); a body with no
        # mass, its acceleration given, keeps the closed form: a zero-degree-of-freedom constraint x(t), exact
        if particle.name in pulled or "rigid" in particle.data:  # decision A7.4: a rigid body keeps the engine
            continue
        if particle.name in held_by_elements(world):  # decision A8.3: the engine's spring world steps it
            continue
        if particle.name in charged_names(world):  # decision A9.2: Boris steps a charge (A11.12)
            continue
        if particle.name in induction_names(world):  # decision A10.3: the engine's induction pushes it
            continue
        if particle.mass is not None and particle.place is not None and particle.velocity is not None \
                and not _negative(particle):  # A2.2 bent: an indefinite kinetic term, the engine steps it (A6.7)
            made = form.calls[particle.origin]
            out.append(F.Call("step_by_action", made.phase, made.word, made.span,
                              {"object_id": F.Argument(F.Reference("body", particle.name))}))
    return tuple(out)


def induction_names(world):
    """The bodies that carry a magnet or slide on rails (decision A10.3): the engine's induction steps them."""
    return tuple(dict.fromkeys(t.bodies[0] for t in list(world.terms) + list(world.nonvariational)
                               if t.kind in ("carried magnet", "rails drag")))


def charged_names(world):
    """The bodies with a charge (decision A9.2), in the order of their charges."""
    return tuple(t.bodies[0] for t in world.terms if t.kind == "charge")


def held_by_elements(world):
    """The bodies a Tier 8 or Tier 9 element names (a spring, a dashpot, a drag, a drive, a joint): the engine steps
    them with the element (decision A8.3)."""
    found = set()
    for part in tuple(world.terms) + tuple(world.constraints) + tuple(world.nonvariational):
        if part.kind in ELEMENT_KINDS or part.kind in JOINT_CALLS.values():
            found.update(b for b in part.bodies if b)
    return found


def _negative(particle):
    """Whether a particle's mass may be below zero (A2.2 bent): its kinetic term is not positive definite."""
    return particle.mass is not None and particle.mass.to_quantity().lower < 0.0


def _unpulled(world, name, field="planet"):
    """Whether a body was taken out of a field (`unregister`, A5.15)."""
    return any(t.kind == "out of a field" and t.bodies == (name,) and t.data["name"] == field for t in world.terms)


def named_integrator(world):
    """The integrator a program names in its own row, or None. A program that names one (EULER_ENERGY_DRIFT: forward
    Euler's drift is its subject) keeps the engine's step for its bodies; the action still gives its equations and
    its report (decision A6.2)."""
    form = world.form
    call = next((c for c in form.calls if c.method == "set_integrator"), None) if form is not None else None
    return None if call is None else _text(_value(call, "method"))


def with_its_integrator(form: F.Form) -> F.Form:
    """A form of the action's rows with its integrator default as the world steps it: the Scene's integrator steps
    bodies, and the world is a system stepped by its own (A10.9: Stormer-Verlet for a separable H, the implicit
    midpoint rule otherwise, RK4 for a Rayleigh function or an indefinite M)."""
    call = next((c for c in form.calls if c.method == "add_action_system"), None)
    if call is None:
        return form
    from simulation.mechanics import lagrangian_systems
    try:
        system = action_world.build(call.args["system"].value.args["text"].text)
    except ValueError:  # a world with no degree of freedom (a fragment) has nothing to step; the run reports this
        return form
    method = getattr(system, "method", None) or lagrangian_systems.default_method(system)
    why = {"stormer-verlet": "H = T(p) + U(q) with M constant", "implicit-midpoint": "M depends on q",
           "rk4": "a Rayleigh force or a negative mass, which a variational step cannot take"}.get(method, "")
    defaults = tuple(
        replace(d, value=F.Word(method), assumption="A10.9", sentence=f"integrator {method.replace('-', '_')}, the world's "
                f"own: {why}") if d.slot == "integrator" else d
        for d in form.defaults)
    return replace(form, defaults=defaults)


def velocity_degree(tree):
    """The degree of a compiled term in the velocities (rule 6.3.3), or None where it is not homogeneous: a velocity
    is of degree 1; a place, a coordinate, t, a momentum and a constant of degree 0."""
    if not isinstance(tree, dict):
        return 0
    if "vel" in tree:
        return 1
    if "op" in tree:
        a, b = velocity_degree(tree["a"]), velocity_degree(tree["b"])
        if a is None or b is None:
            return None
        if tree["op"] in ("+", "-"):
            return a if a == b else None
        if tree["op"] == "*":
            return a + b
        return a - b if b == 0 else None  # "/": a quotient by a velocity is no polynomial
    if "neg" in tree:
        return velocity_degree(tree["neg"])
    if "pow" in tree:
        base = velocity_degree(tree["pow"])
        over = tree.get("d", 1)
        return None if base is None or base * tree["n"] % over else base * tree["n"] // over
    if "part" in tree:
        return velocity_degree(tree["part"])
    if "vec" in tree:
        degrees = {velocity_degree(x) for x in tree["vec"]}
        return degrees.pop() if len(degrees) == 1 else None
    if "call" in tree:
        degrees = [velocity_degree(x) for x in tree["args"]]
        if any(d is None for d in degrees):
            return None
        if tree["call"] in ("dot", "cross"):
            return sum(degrees)
        if tree["call"] in ("norm", "abs") and len(degrees) == 1:
            return degrees[0]
        return 0 if not any(degrees) else None
    return 0


def through(form: F.Form):
    """(form, world): the form whose calls the action makes, and its world; (form, reason) where the IR does not hold
    the program yet, the form unchanged."""
    try:
        world = from_form(form)
    except NotAction as reason:
        return form, str(reason)
    return replace(form, calls=calls(world)), world


# ---- the Lagrangian of each group ------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Group:
    """Particles whose action does not separate, their LagrangianSystem and its start (q, q_dot) in quantities."""

    names: tuple
    system: object
    q: tuple
    q_dot: tuple


def _components(value, axes):
    if value is None:
        return None
    if isinstance(value, F.Vector):
        return tuple(c.to_quantity() for c in value.components)
    return (value.to_quantity(),) if axes == 1 else tuple(value.to_quantity() for _ in range(axes))


def _place_vector(q, offset, axes):
    return numbers.vector(*q[offset:offset + axes]) if axes > 1 else q[offset]


def _window(terms, name):
    """The window of t in which a field switched at moments acts (A5.15): (from, until) as quantities, None at an
    open end; (None, None) where it is never switched; None where it is never on. A field on in more than one window
    has no term of one window yet (NotAction)."""
    switches = [t for t in terms if t.kind == "field switch" and t.data["name"] == name]
    if not switches:
        return None, None
    on = True
    changes = []
    for term in switches:
        if term.data["time"] is None:
            on = term.data["on"]
        else:
            changes.append((term.data["time"].to_quantity(), term.data["on"]))
    changes.sort(key=lambda c: c[0].value)
    start, until, windows = (None if on else False), None, 0
    state = on
    for moment, now in changes:
        if now and not state:
            start = moment
        elif state and not now:
            until = moment
            windows += 1
        state = now
    if state:
        windows += 1
    if windows > 1:
        raise NotAction(f"the {name} is on in {windows} windows of t; the action holds one")
    if windows == 0:
        return None
    return start, until


def _windowed(world, params, name):
    """Puts a switched field's window into a system's params; False where the field is never on."""
    found = _window(world.terms, name)
    if found is None:
        return False
    key = SWITCHED_FIELDS[name]
    if found[0] is not None:
        params[f"{key}_from"] = found[0]
    if found[1] is not None:
        params[f"{key}_until"] = found[1]
    return True


def _planet_terms(world):
    found = [t for t in world.terms if t.kind == "planet field"]
    return PLANETS[found[0].data["planet"].text] if found else None


def _centred(world):
    """Whether the planet's centre is the origin (A5.27, centred): U = -G M m / |x|."""
    return any(t.kind == "planet field" and t.data.get("centred") for t in world.terms)


def bend_value(world, identifier):
    """The value a program bends an assumption to, a form value, or None."""
    for call in world.form.calls if world.form is not None else ():
        if call.method == "bend" and (_text(_value(call, "assumption_id")) or _text(_value(call, "assumption"))) \
                == identifier:
            return _value(call, "value")
    return None


def gravitation_law(world):
    """(power, metric, rate) of Tier 5's gravitation in this world: the power n of the pull 1/r^n (A5.3: 2, or the
    bend's; in d > 3 axes d - 1, Gauss's law, A1.14), the metric's name (A1.3) and G's rate (A5.2, a quantity or
    None)."""
    power = bend_value(world, "A5.3")
    power = power.n if isinstance(power, F.Count) else 2
    if world.axes > 3:
        power = world.axes - 1
    metric = next((p.data["name"] for p in world.apparatus if p.kind == "metric"), "euclidean")
    rate = bend_value(world, "A5.2")
    return power, metric, (rate.to_quantity() if isinstance(rate, F.QuantityValue) else None)


def in_gravitation(world):
    """The free particles with a mass in Tier 5's gravitation, in the world's order: every one not unregistered."""
    if not any(t.kind == "gravitation" for t in world.terms):
        return ()
    return tuple(p.name for p in world.free if p.mass is not None and p.place is not None
                 and not _unpulled(world, p.name, "gravitation"))


def systems(world: ActionWorld) -> tuple:
    """The LagrangianSystem of each group of free particles of a world read from a form. Tier 0 and 1 bodies do not
    interact, so the action separates: each particle is its own group, L_k = 1/2 m |v|^2 - U_k (per unit mass where
    the body has no mass). A rate law and a path have no Lagrangian of this form and are left out (labelled)."""
    if any(b in world.bends for b in UNSTEPPED_BENDS) or any(p.kind == "force without potential"
                                                             for p in world.nonvariational):
        return ()  # A2.3, A2.21 bent, decision A7.2: the bodies follow no L = 1/2 m |v|^2 - U (labelled, non-variational)

    axes = world.axes
    planet = _planet_terms(world)
    groups = []
    joined = _joined(world)
    done = set()
    for names in _element_groups(world):  # Tier 9 (decision A8.3)
        done.update(names)
        group = _element_group(world, names, planet)
        if group is not None:
            groups.append(group)
    if any(t.kind == "ring" for t in world.terms) or any(p.kind == "rails drag" for p in world.nonvariational):
        bodies = induction_names(world)  # Tier 11b (decision A10.3): the circuits and the bodies they push
        done.update(bodies)
        group = _circuit_group(world, bodies)
        if group is not None:
            groups.append(group)
    charged = charged_names(world)
    if charged:  # Tier 11a (decision A9.2): the charges in their fields and their Coulomb pairs, one system
        done.update(charged)
        group = _charged_group(world, charged, planet)
        if group is not None:
            groups.append(group)
    for particle in world.free:
        if particle.name in done:
            continue
        if particle.name in joined:
            group = _forced_group(world, joined[particle.name], planet)
            done.update(joined[particle.name])
            if group is not None:
                groups.append(group)
            continue
        q = _components(particle.place, axes)
        q_dot = _components(particle.velocity, axes)
        if q is None or q_dot is None or _negative(particle):  # A2.2 bent: no positive M (A6.7)
            continue
        if "rigid" in particle.data:  # Tier 6 (decision A7.4)
            group = _rigid_group(world, particle, planet)
            if group is not None:
                groups.append(group)
            continue
        params = {"m": particle.mass.to_quantity() if particle.mass is not None else Quantity(1.0, DIMENSIONLESS),
                  "per_s2": Quantity(1.0, DIMENSIONLESS / (SECOND * SECOND))}
        uniform = next((t for t in world.terms if t.kind == "uniform field" and particle.name in t.bodies), None)
        scheduled = [t for t in world.terms if t.kind == "scheduled field" and particle.name in t.bodies]
        if uniform is not None:
            params["a"] = _vector(uniform.data["a"], axes)
        for k, term in enumerate(scheduled):
            params[f"a{k}"] = _vector(term.data["a"], axes)
            params[f"from{k}"] = term.data["time"].to_quantity()
            if isinstance(term.data.get("until"), F.QuantityValue):
                params[f"until{k}"] = term.data["until"].to_quantity()
        gravity = next((t for t in world.terms if t.kind == "gravity field"), None)
        if gravity is not None and particle.mass is not None and uniform is None and not _unpulled(
                world, particle.name, "uniform field") and _windowed(world, params, "uniform field"):
            params["a"] = _vector(gravity.data["g"], axes)  # A2.14: U = -m g . x
            uniform = gravity
        pulled = planet is not None and particle.mass is not None and not _unpulled(world, particle.name) \
            and _windowed(world, params, "planet")
        if pulled:
            params["gm"], params["radius"] = planet
            if _centred(world):
                params["centred"] = Quantity(1.0, DIMENSIONLESS)
        groups.append(Group((particle.name,), _single(particle.name, axes, params, uniform is not None,
                                                     len(scheduled), pulled), q, q_dot))
    light = relativity_c(world)
    if light is not None:  # Tier 13b (decision A11.11): S = -m c^2 integral d tau for each free particle
        for group in groups:
            action_world.relativistic(group.system, light)
    return tuple(groups)


def relativity_c(world):
    """The speed of light of a relativistic world (Tier 13b, decision A11.11), a quantity, or None for Newton's."""
    term = next((t for t in world.terms if t.kind == "relativity"), None)
    if term is None:
        return None
    given = term.data.get("c")
    return given.to_quantity() if given is not None else Quantity(299792458.0, METRE / SECOND)


FORCE_KINDS = ("given force", "pair force", "one-sided pair force")


def inertia_of(particle):
    """A rigid body's moment of inertia about its centre from its shape and mass (A6.2), as the Scene takes it."""
    from simulation.language.lowering.values import to_engine_value
    rigid = particle.data["rigid"]
    shape = to_engine_value(rigid["shape"], {})
    return shape.inertia(particle.mass.to_quantity())


def _rigid_group(world, particle, planet):
    """Tier 6 (decision A7.4): a rigid body in a plane, q = (x, y, theta), its given forces and torques constant
    (U = -f . x - tau theta); None where one is scheduled (L would hold t: not in the corpus yet)."""
    from mathematics.core.units_dynamics import NEWTON
    name, rigid = particle.name, particle.data["rigid"]
    q = _components(particle.place, 2) + ((rigid["orientation"].to_quantity() if isinstance(
        rigid["orientation"], F.QuantityValue) else Quantity(0.0, DIMENSIONLESS)),)
    w = rigid["omega"].to_quantity() if isinstance(rigid["omega"], F.QuantityValue) else Quantity(0.0, DIMENSIONLESS
                                                                                                / SECOND)
    q_dot = _components(particle.velocity, 2) + (Quantity.from_ends(w.value, w.lower, w.upper,
                                                                    DIMENSIONLESS / SECOND),)
    q = q[:2] + (Quantity.from_ends(q[2].value, q[2].lower, q[2].upper, DIMENSIONLESS),)
    params = {"m": particle.mass.to_quantity(), "I": inertia_of(particle),
              "per_s2": Quantity(1.0, DIMENSIONLESS / (SECOND * SECOND))}
    forces = [t for t in world.terms if t.kind == "given force" and t.bodies[0] == name]
    torques = [t for t in world.terms if t.kind == "given torque" and t.bodies[0] == name]
    if any(t.data["time"] is not None for t in forces):
        return None
    if forces:
        total = Vector.zero(2, NEWTON)
        for t in forces:
            if t.data["force"] is not None:
                total = total + _vector(t.data["force"], 2)
        params["f"] = total
    if torques:
        total = None
        for t in torques:
            if t.data["torque"] is not None:
                tau = t.data["torque"].to_quantity()
                total = tau if total is None else total + tau
        if total is not None:
            params["tau"] = total
    gravity = next((t for t in world.terms if t.kind == "gravity field"), None)
    uniform = gravity is not None and not _unpulled(world, name, "uniform field")
    if uniform:
        params["a"] = _vector(gravity.data["g"], 2)
    pulled = planet is not None and not _unpulled(world, name)
    if pulled:
        params["gm"], params["radius"] = planet
        if _centred(world):
            params["centred"] = Quantity(1.0, DIMENSIONLESS)
    system = action_world.planar_rigid_system(name, params, uniform, pulled, "f" in params, "tau" in params)
    return Group((name,), system, q, q_dot)


def _joined(world):
    """{name: the names of its group}: the particles a Tier 2 force acts on, joined where a pair acts on both (third
    law on), in the order of the world's particles."""
    order = [p.name for p in world.free if "rigid" not in p.data]  # a rigid body is its own group (decision A7.4)
    owner = {}

    pulled = in_gravitation(world)  # Tier 5: every pair in gravitation's field is joined by its potential
    if len(pulled) > 1:
        for name in pulled:
            owner[name] = set(pulled)
    for term in world.terms:
        if term.kind not in FORCE_KINDS:
            continue
        acted = term.bodies if term.kind == "pair force" else term.bodies[:1]
        merged = set(acted)
        for name in acted:
            merged |= owner.get(name, {name})
        for name in merged:
            owner[name] = merged
    return {name: tuple(n for n in order if n in members) for name, members in owner.items() if name in order}


SPRING_KINDS = ("spring", "contact spring", "drive", "dashpot", "drag")


def _element_groups(world):
    """The groups of particles Tier 9's springs, contact springs and dashpots join (each with its own drag and drive),
    in the order of the world's particles; none where a part the system does not hold yet touches them (a chain, a
    joint, air drag, friction, a spring taken away, a rigid body)."""
    order = [p.name for p in world.free if "rigid" not in p.data]
    owner = {}
    for part in world.terms + world.nonvariational:
        if part.kind not in SPRING_KINDS:
            continue
        merged = set(part.bodies)
        for name in part.bodies:
            merged |= owner.get(name, {name})
        for name in merged:
            owner[name] = merged
    groups = []
    for name in order:
        if name in owner and not any(name in g for g in groups):
            groups.append(tuple(n for n in order if n in owner[name]))
    return groups


def _element_group(world, names, planet):
    """Tier 9 (decision A8.3): the particles a group of springs joins, one ActionSystem (action_world.element_system)
    with the springs and contact springs as potentials and the dashpots and the linear drag as a Rayleigh function;
    None where the group holds a part the system does not hold yet."""
    held = [p for p in world.terms + world.nonvariational + world.constraints if set(p.bodies) & set(names)]
    if any(p.kind not in SPRING_KINDS + ("given force", "out of a field") for p in held) or any(
            p.kind in ("spring removed", "chain") for p in world.terms + world.nonvariational):
        return None
    axes = world.axes
    particles = {p.name: p for p in world.free}
    q, q_dot = [], []
    params = {"per_s2": Quantity(1.0, DIMENSIONLESS / (SECOND * SECOND))}
    for k, name in enumerate(names):
        particle = particles[name]
        if particle.mass is None or particle.place is None or particle.velocity is None or _negative(particle):
            return None
        q += list(_components(particle.place, axes))
        q_dot += list(_components(particle.velocity, axes))
        params[f"m{k}"] = particle.mass.to_quantity()
    starts = [_vector(particles[n].place, axes) for n in names]
    elements = []
    for j, part in enumerate(p for p in held if p.kind != "out of a field"):
        index = [names.index(b) for b in part.bodies]
        anchor = part.data.get("anchor")
        if anchor is not None:
            params[f"anchor{j}"] = _vector(anchor, axes)
        for key in ("stiffness", "cubic", "rest_length", "damping", "reach", "modulus", "radius", "amplitude",
                    "angular_frequency", "phase", "force"):
            value = part.data.get(key)
            if isinstance(value, (F.QuantityValue, F.Vector)):
                params[f"{key}{j}"] = _vector(value, axes) if isinstance(value, F.Vector) else value.to_quantity()
        if part.kind == "spring" and f"rest_length{j}" not in params:  # A9.1: the distance between its ends now
            there = starts[index[1]] if len(index) > 1 else params[f"anchor{j}"]
            params[f"rest_length{j}"] = (there - starts[index[0]]).magnitude()
        if part.kind == "given force":
            if part.data.get("time") is not None:
                return None
            if part.data.get("force") is None:
                continue
        law = _text(part.data.get("law")) if part.kind == "contact spring" else None
        elements.append((part.kind, j, tuple(index), law or "hooke"))
    pulled = planet is not None and _windowed(world, params, "planet")
    if pulled:
        params["gm"], params["radius"] = planet
        if _centred(world):
            params["centred"] = Quantity(1.0, DIMENSIONLESS)
    gravity = next((t for t in world.terms if t.kind == "gravity field"), None)
    uniform = gravity is not None and _windowed(world, params, "uniform field")
    if uniform:
        params["a"] = _vector(gravity.data["g"], axes)
    outside = {(field, k) for k, name in enumerate(names) for field in ("planet", "uniform field")
               if _unpulled(world, name, field)}
    system = action_world.element_system(names, axes, params, elements, pulled, uniform, outside)
    return Group(tuple(names), system, tuple(q), tuple(q_dot))


def _forced_group(world, names, planet):
    """The group of particles joined by Tier 2's forces: action_world.forced_system with each force's schedule."""
    axes = world.axes
    particles = {p.name: p for p in world.free}
    q, q_dot = [], []
    params = {"per_s2": Quantity(1.0, DIMENSIONLESS / (SECOND * SECOND))}
    for k, name in enumerate(names):
        particle = particles[name]
        if particle.mass is None or particle.place is None or particle.velocity is None or _negative(particle):
            return None
        q += list(_components(particle.place, axes))
        q_dot += list(_components(particle.velocity, axes))
        params[f"m{k}"] = particle.mass.to_quantity()
    keyed = {}
    for term in world.terms:
        if term.kind not in FORCE_KINDS or term.bodies[0] not in names:
            continue
        key = (term.bodies, _text(term.data["name"]))
        if key not in keyed:
            index = names.index
            signs = [(index(term.bodies[0]), 1)]
            if term.kind == "pair force":
                signs.append((index(term.bodies[1]), -1))
            keyed[key] = (signs, [])
        keyed[key][1].append(term)
    forces = []
    for j, (signs, terms) in enumerate(keyed.values()):
        for e, term in enumerate(terms):
            if term.data["force"] is not None:
                params[f"f{j}_{e}"] = _vector(term.data["force"], axes)
            if term.data["time"] is not None:
                params[f"t{j}_{e}"] = term.data["time"].to_quantity()
        forces.append((signs, len(terms)))
    pulled = planet is not None and _windowed(world, params, "planet")
    if pulled:
        params["gm"], params["radius"] = planet
        if _centred(world):
            params["centred"] = Quantity(1.0, DIMENSIONLESS)
    gravity = next((t for t in world.terms if t.kind == "gravity field"), None)
    uniform = gravity is not None and _windowed(world, params, "uniform field")
    if uniform:
        params["a"] = _vector(gravity.data["g"], axes)  # A2.14
    outside = {(field, k) for k, name in enumerate(names) for field in ("planet", "uniform field")
               if _unpulled(world, name, field)}  # unregister (A5.15)
    gravitation = None
    members = in_gravitation(world)
    if members and _windowed(world, params, "gravitation"):  # Tier 5 (decision A7.1): the pair potentials
        from mathematics.geometry.metric import METRICS
        from physics.gravitation.units import G
        power, metric, rate = gravitation_law(world)
        params["G"], params["reach"] = G, Quantity(1.0, METRE)
        found = next((t for t in world.terms if t.kind == "gravitation"), None)
        if found is not None and found.data.get("reach") is not None:  # decision S3: the bent law's reach (A5.3)
            params["reach"] = found.data["reach"].to_quantity()
        if rate is not None:
            params["grate"] = rate
        for k, name in enumerate(names):
            if "gm" in particles[name].data:
                params[f"gm{k}"] = particles[name].data["gm"].to_quantity()
        gravitation = (tuple(names.index(n) for n in members if n in names), power, METRICS[metric])
    system = action_world.forced_system(names, axes, params, forces, pulled, uniform, gravitation, outside)
    return Group(tuple(names), system, tuple(q), tuple(q_dot))



EM_HELD = ("uniform E", "point charge", "shell", "uniform B", "wire", "magnet", "loop", "monopole")  # the sources
# whose phi or A the action evaluates (decision A9.2; the loop and the monopole in A10.2)


def em_unheld(world):
    """Why the charges' E-L equations are not built, or None: a source or a part the action does not evaluate."""
    if world.axes == 2 and any(t.kind == "wire" for t in world.terms):
        return "a wire in a flat scene"
    return None


def _circuit_group(world, bodies):
    """Tier 11b (decision A10.3): the rings' charges and the bodies with a mass that carry magnets or slide on rails,
    one system; a body with no mass that carries a magnet moves on its given path, x0 + v t + 1/2 a t^2. None where a
    part is not in the action's arithmetic (a coil, a drive, a tube, a ring off a line, other forces on the bodies)."""
    from physics.electromagnetism.induction.ring import Ring
    from physics.electromagnetism.charge.units import COULOMB
    axes = world.axes
    if any(t.kind == "circuit part" for t in world.terms) or any(p.kind == "tube drag" for p in world.nonvariational):
        return None
    rings = [t for t in world.terms if t.kind == "ring"]
    if rings and axes != 1:  # Phi on the axis alone (A11.19); off the axis, the flux needs the loop's field
        return None
    if any(t.data.get(k) is not None for t in rings for k in ("turns", "load", "carried_by", "resistivity",
                                                               "surface")):
        return None
    particles = {p.name: p for p in world.particles}
    held = set(bodies)
    for t in world.terms:  # another force on a pushed body: the group would drop it
        if t.kind not in ("ring", "carried magnet", "uniform field") and set(t.bodies) & held:
            return None
    params = {"per_s2": Quantity(1.0, DIMENSIONLESS / (SECOND * SECOND))}
    sign = next((p.data["sign"] for p in world.nonvariational if p.kind == "lenz reversed"), 1.0)
    params["sign"] = Quantity(sign, DIMENSIONLESS)
    moving, paths, q, q_dot = [], {}, [], []
    for name in bodies:
        particle = particles.get(name)
        if particle is None or particle.place is None or particle.velocity is None or _negative(particle):
            return None
        if particle.mass is None:  # a given path: x0 + v t + 1/2 a t^2 (Tier 0)
            field = next((t for t in world.terms if t.kind == "uniform field" and name in t.bodies), None)
            a = _vector(field.data["a"], axes) if field is not None else 0.0 * _vector(particle.velocity, axes) \
                * params["per_s2"] * SECOND
            paths[name] = (_vector(particle.place, axes), _vector(particle.velocity, axes), a)
            continue
        if any(t.kind == "uniform field" and name in t.bodies for t in world.terms):
            return None
        params[f"m{len(moving)}"] = particle.mass.to_quantity()
        moving.append(name)
        q += list(_components(particle.place, axes))
        q_dot += list(_components(particle.velocity, axes))
    for i, t in enumerate(rings):
        made = Ring(t.data["radius"].to_quantity(), t.data["wire_radius"].to_quantity())
        params[f"L{i}"], params[f"R{i}"] = made.inductance, made.resistance
        params[f"a{i}"], params[f"c{i}"] = t.data["radius"].to_quantity(), t.data["centre"].to_quantity()
        q.append(Quantity(0.0, COULOMB))
        q_dot.append(made.current)
    magnets = []
    for j, t in enumerate(x for x in world.terms if x.kind == "carried magnet"):
        params[f"p{j}"] = t.data["moment"].to_quantity()
        magnets.append((t.bodies[0], j))
    bars = []
    for j, part in enumerate(x for x in world.nonvariational if x.kind == "rails drag"):
        if part.bodies[0] not in moving:
            return None
        b, ell, r = (part.data[k].to_quantity() for k in ("field", "length", "resistance"))
        params[f"k{j}"] = (b * ell) * (b * ell) / r
        axis = part.data.get("axis")
        bars.append((moving.index(part.bodies[0]), j, None if axis is None else _vector(axis, axes)))
    system = action_world.circuit_system(moving, [t.data["name"].text for t in rings], axes, params, magnets, paths,
                                         bars)
    return Group(tuple(moving), system, tuple(q), tuple(q_dot))


def _charged_group(world, names, planet):
    """Tier 11a (decision A9.2): the charged particles, one system of L = sum 1/2 m |v|^2 - q phi + q A . v - the
    Coulomb pairs - U_gravity; None where a part has no term the action evaluates (em_unheld)."""
    if em_unheld(world) is not None:
        return None
    from physics.electromagnetism.charge.units import COULOMB_CONSTANT, MU0_OVER_4PI
    from mathematics.special.angles import PI
    axes = world.axes
    particles = {p.name: p for p in world.particles}
    params = {"per_s2": Quantity(1.0, DIMENSIONLESS / (SECOND * SECOND)), "k": COULOMB_CONSTANT,
              "mu": MU0_OVER_4PI, "r0": Quantity(1.0, METRE)}
    q, q_dot = [], []
    for k, name in enumerate(names):
        particle = particles.get(name)
        if particle is None or particle.mass is None or particle.place is None or particle.velocity is None \
                or _negative(particle):
            return None
        q += list(_components(particle.place, axes))
        q_dot += list(_components(particle.velocity, axes))
        params[f"m{k}"] = particle.mass.to_quantity()
        params[f"q{k}"] = next(t for t in world.terms if t.kind == "charge" and t.bodies == (name,)).data["q"] \
            .to_quantity()
    index = {name: k for k, name in enumerate(names)}
    for part in world.nonvariational:  # A11.89: balls that touch while the world is made share their charge at once;
        if part.kind == "charge exchange":  # the start's charges are the shared ones (decision A10.2)
            i, j = (index[b] for b in part.bodies)
            half = 0.5 * (params[f"q{i}"] + params[f"q{j}"])
            params[f"q{i}"] = params[f"q{j}"] = half
    extras = {"forces": [], "drags": []}
    for j, part in enumerate(world.terms):
        if part.kind == "given force" and part.bodies[0] in index:
            if part.data.get("time") is not None:
                return None
            if part.data.get("force") is not None:
                params[f"f{j}"] = _vector(part.data["force"], axes)
                extras["forces"].append((index[part.bodies[0]], j))
    for j, part in enumerate(world.nonvariational):
        if part.kind == "stokes drag":  # A11.88: zeta = 6 pi eta a / (1 + slip)
            slip = part.data.get("slip")
            slip = slip.to_quantity() if isinstance(slip, F.QuantityValue) else Quantity(0.0, DIMENSIONLESS)
            params[f"zeta{j}"] = 6.0 * PI * part.data["viscosity"].to_quantity() * part.data["radius"].to_quantity() \
                / (1.0 + slip)
            extras["drags"].append((index[part.bodies[0]], j))
        elif part.kind == "lorentz force without potential" and part.data.get("law") == "A11.13":
            extras["between"] = True
    if "A11.6" in world.bends:
        share = bend_value(world, "A11.6")
        extras["along"] = float(share.value) if hasattr(share, "value") else float(share)
    sources = []
    for j, t in enumerate(x for x in world.terms if x.kind in EM_HELD):
        sources.append((t.kind, j))
        for key, value in t.data.items():
            if key == "name":
                continue
            params[f"s{j}_{key}"] = _vector(value, axes) if isinstance(value, F.Vector) else value.to_quantity()
    bent = bend_value(world, "A11.3")
    delta = float(bent.value) if hasattr(bent, "value") else None
    law = (1.0 if "A11.81" not in world.bends else -1.0, delta)
    coulomb = any(t.kind == "coulomb" for t in world.terms)
    pulled = planet is not None and _windowed(world, params, "planet")
    if pulled:
        params["gm"], params["radius"] = planet
    gravity = next((t for t in world.terms if t.kind == "gravity field"), None)
    uniform = gravity is not None
    if uniform:
        params["a"] = _vector(gravity.data["g"], axes)
    system = action_world.charged_system(names, axes, params, sources, coulomb, law, pulled, uniform, extras)
    return Group(tuple(names), system, tuple(q), tuple(q_dot))


def _vector(value, axes):
    parts = _components(value, axes)
    return Vector(*parts) if axes > 1 else parts[0]


def _single(name, axes, params, uniform, scheduled, pulled):
    """One particle's system (simulation/action_world.py, particle_system), the one the Scene steps a body by."""
    return action_world.particle_system(name, axes, params, uniform, scheduled, pulled)


def _dot(a, b):
    return a.dot(b) if hasattr(a, "dot") else a * b


def _middle(x):
    """A value's middle as a float: a dual or jet by its value, a quantity by its middle."""
    while hasattr(x, "value") and not isinstance(x, (float, int)):
        x = x.value
    return float(x)


from simulation.solvers.action_world import _acts


# ---- the equations checked against the Scene ---------------------------------------------------------------------------


def equations_agree(world: ActionWorld, scene, names) -> list:
    """For each group, the Euler-Lagrange accelerations at the start (by nested duals, in the proven arithmetic) beside
    the Scene's acceleration of the body then: [(name, from the action, from the Scene, agree)]."""
    rows = []
    axes = world.axes
    for group in systems(world):
        q, q_dot, t = list(group.q), list(group.q_dot), Quantity(0.0, SECOND)
        if getattr(group.system, "lagged", False):  # decision A10.3: the engine's induction pushes from its first step
            q, q_dot, t = _after_first_step(scene, names, group, axes)  # on (A11.30): compare there
        found = group.system.accelerations(q, q_dot, t)
        if group.system.inertias:  # Tier 6 (decision A7.4): q = (x, y, theta); theta_ddot beside the Scene's alpha
            body = names.get(("body", group.names[0]))
            body_id = getattr(body, "id", body)
            engine = scene.acceleration_now(body_id)
            action = Vector(*found[:2])
            rows.append((group.names[0], action, engine, bool(agrees(action, engine))))
            alpha = scene.turning_of(body_id)["alpha"]
            turned = Quantity.from_ends(found[2].value, found[2].lower, found[2].upper, alpha.dimension)
            rows.append((f"{group.names[0]} (turning)", turned, alpha, bool(quantities_agree(turned, alpha))))
            continue
        for k, name in enumerate(group.names):
            body = names.get(("body", name))
            engine = scene.acceleration_now(getattr(body, "id", body))
            part = found[k * axes:(k + 1) * axes] if len(group.names) > 1 or len(found) > axes else found
            action = Vector(*part) if len(part) > 1 else part[0]
            rows.append((name, action, engine, bool(agrees(action, engine))))
    return rows


def _after_first_step(scene, names, group, axes):
    """The group's state after the Scene's first step, read from the Scene: each body's place and velocity, each ring's
    charge (zero: Q does not enter L) and current (decision A10.3)."""
    scene.step()
    q, q_dot = [], []
    for name in group.names:
        body = names.get(("body", name))
        particle = scene.get_object(getattr(body, "id", body)).particle
        q += list(_scene_components(particle.x))
        q_dot += list(_scene_components(particle.v))
    for coordinate in group.system.coordinates.names[len(q):]:
        record = scene.induction().rings[coordinate[:-2]]
        q.append(0.0 * record.ring.current * SECOND)
        q_dot.append(record.ring.current)
    return q, q_dot, scene.time


def _scene_components(value):
    return tuple(value) if isinstance(value, Vector) else (value,)


# ---- the IR as JSON (the form carries a world of the action's own rows as text) ---------------------------------------


# encode and decode are imported from simulation.solvers.action_ir above.


# ---- the action's own rows -------------------------------------------------------------------------------------------

ACTION_WORDS = ("theory", "particle", "anchor", "coordinate", "constraint", "potential", "lagrangian", "hamiltonian",
                "dissipation", "subsystem", "idealization", "grid", "field", "density", "variable", "equation",
                "euclidean", "gauge")
DENSITY = (-1, -2, 1, 0, 0)  # J/m^3, a Lagrangian density's (annex C)
FIELD_STEPS = ("t", "x", "y", "z")  # a field's rate and its derivatives along the axes, in a density
# rule 6.3.8: the settings a world of laws holds beside its rows; any other construct would be dropped (E452)
ACTION_SETTINGS = ("axes", "step", "start", "planet", "gravity", "gravitation", "speed_of_light", "frame")
INTEGRATORS = {
    "rk4": "rk4",
    "rk45": "rk45",
    "forward_euler": "forward-euler",
    "stormer_verlet": "stormer-verlet",
    "yoshida4": "yoshida4",
    "implicit_midpoint": "implicit-midpoint",
}  # decision A9.1: the `theory` row's integrator, by its word
FUNCTIONS = ("distance", "dot", "norm", "sin", "cos", "sqrt", "exp", "log", "larger", "smaller")
ENERGY = (2, -2, 1, 0, 0)  # J, as a form value's five exponents (length, time, mass, temperature, current)
POWER = (2, -3, 1, 0, 0)  # W, a Rayleigh function's
ACTION = (2, -1, 1, 0, 0)  # J s, the momentum conjugate to a coordinate (a coordinate is of dimension 1)


def _holds(tree, keys):
    """Whether a compiled tree holds a node of one of the keys."""
    if isinstance(tree, dict):
        return any(k in tree for k in keys) or any(_holds(v, keys) for v in tree.values())
    return isinstance(tree, list) and any(_holds(v, keys) for v in tree)


def _construct(statement):
    alt = statement.alternative
    return alt if isinstance(alt, S.Construct) else None


def _turning_frame(node) -> bool:
    """Whether a construct is `frame turning` (decision A9.1): the action's turning axes (distinct from a rider's frame, A2.20)."""
    items = node.phrase.items
    return node.word.text == "frame" and len(items) == 1 and items[0].word is not None \
        and items[0].word.text == "turning"


def _action_row(node) -> bool:
    return node is not None and (node.word.text in ACTION_WORDS or _turning_frame(node))


def has_rows(tree) -> bool:
    """Whether a program states a row of the action's own."""
    return any(_action_row(_construct(s)) for s in tree.body.statements)


class _Rows:
    """The reading of a program's action rows into an ActionWorld, with the errors E440 to E447 at their spans."""

    def __init__(self, tree, file, sources, table, axes, env):
        self.tree, self.file, self.sources, self.table, self.axes = tree, file, sources, table, axes
        self.env = env or {}
        self.errors, self.constants = [], []
        self.particles, self.anchors, self.coordinates = {}, {}, {}
        self.terms, self.constraints, self.nonvariational, self.bends = [], [], [], []
        self.subsystems = {}
        self.theory, self.planet, self.first = "newtonian", None, None
        self.precision, self.integrator, self.frame = None, None, None
        self.light = None  # `speed_of_light`: the world's c where the program sets it
        self.uniform = None  # `gravity g`: a uniform field on every body with a mass (A2.14)
        self.gravitation, self.power = False, None  # decision S1: Tier 5's gravitation over the particles (A5.3)
        self.reach = None  # decision S3: where a bent power's pull equals Newton's, 1 m where not given
        self.momenta = False  # A2: p(q) is allowed while a `hamiltonian` row is compiled
        from simulation.language.frontend import names
        self.lets = names.action_lets(tree)  # A6.8: a let of t and the world's names, compiled where it is named
        self.expanding = set()
        self.bound_names = []  # A10.45: the variables of the integrals around the expression being compiled
        self.grids, self.fields, self.densities = {}, {}, []  # annex C: the density row's grids and fields
        self.on_domain = False  # an expression of the place on a grid (a field's start, a density): x, y, z name it
        self.in_density = False  # a density reads the fields' rates and derivatives
        self.in_equation = False  # an equation reads the fields, their rates and their derivatives of any order
        self.equations = []  # annex C: the equation row's laws, one a field
        self.euclideans = []  # annex C: the euclidean row's actions, sampled
        self._field_dims = {}
        self.gauges, self._gauge_parts = {}, {}  # annex C.6: the gauge fields of a lattice gauge action
        self.variables, self._var_parts = {}, {}  # annex C: the equation row's unknowns (variables) and their parts

    # -- helpers
    def error(self, code, span, message, help_text=None):
        last = span.end_col if span.end_line == span.start_line else span.start_col
        where = errors.Span(self.file, span.start_line, span.start_col, last)
        help_text = help_text or errors.CODES[code]["help"]
        stop = lambda text: text if text.endswith((".", "?", "!")) else text + "."  # noqa: E731 - a sentence ends
        self.errors.append(errors.Error(code, where, stop(message), stop(help_text)))

    def value(self, items):
        """The value of a phrase's one expression (a quantity or a vector), or None after an error the checker
        reports."""
        exprs = [item.expression for item in items if item.expression is not None]
        words = [item.word for item in items if item.word is not None]
        if not exprs and len(words) == 1 and words[0].text in self.env:  # a let's name alone: `mass bob`
            bound = self.env[words[0].text]
            return None if bound.errors else bound.value
        if len(exprs) != 1:
            return None
        outcome = evaluate.expression(exprs[0], file=self.file, sources=self.sources, env=self.env)
        return None if outcome.errors else outcome.value

    @staticmethod
    def form_value(value):
        if isinstance(value, Vector):
            return F.Vector(tuple(_quantity_value(c) for c in value.components))
        return _quantity_value(value)

    def bound(self, node):
        row = self.table.top[node.word.text]
        matched = signatures._match_forms(row, node.phrase.items)
        stated = {} if matched is None else {b.name: b.items for b in matched[1]}
        if node.block is not None:
            for child in node.block.constructs:
                stated[child.word.text] = child.phrase.items
                stated["@" + child.word.text] = child
        return stated

    @staticmethod
    def name(items):
        """The name a phrase gives: a bare word, or a quoted name (S2: `"The ball"` is a name like `Ball`)."""
        for item in items or ():
            if item.word is not None:
                return item.word.text
            if item.expression is not None:
                return _Rows._name_of(item.expression)
        return None

    # -- reading
    def read(self):
        statements = self.tree.body.statements
        for statement in statements:  # the names first, so an expression may name a later row's
            alt = statement.alternative
            if isinstance(alt, S.Bend):
                self.bends.append(alt.assumption.text)
                if alt.assumption.text == "A5.3":  # decision S1: the power of distance in gravitation's law
                    bent = self.value(alt.phrase.items)
                    self.power = None if bent is None else int(round(float(bent.value)))
            node = _construct(statement)
            if node is None:
                continue
            word = node.word.text
            planetary = word == "planet" and node.block is not None and node.block.constructs  # item: not yet held
            if planetary or not (_action_row(node) or word in ACTION_SETTINGS and (word != "frame")):
                self.error("E452", node.word.span, f"{word} has no term in a world of laws, which would leave it "
                           "out of the run" if not planetary else
                           "planet's centred, turning and oblateness have no term in a world of laws", None)
            if word == "gravity":
                g = self.value(node.phrase.items)
                self.uniform = None if g is None else self.form_value(g)
            if word == "planet":
                planet = self.name(node.phrase.items)
                self.planet = planet if planet not in (None, "none") else None
            if word == "gravitation":  # decision S1: the pair potentials over the particles with a mass
                said = [i.word or i.connective for i in node.phrase.items if (i.word or i.connective) is not None]
                self.gravitation = bool(said) and said[0].text == "on"
                reach = self.value(self.bound(node).get("reach", ()))  # decision S3: a bent law's reach (A5.3)
                self.reach = None if reach is None else self.form_value(reach)
            if word == "speed_of_light":  # the world's own c (a what-if), read by the action's relativity
                light = self.value(node.phrase.items)
                self.light = None if light is None else self.form_value(light)
            if _action_row(node) and self.first is None:
                self.first = statement
            if word in ("particle", "anchor", "coordinate", "subsystem", "grid", "field", "variable", "gauge"):
                stated = self.bound(node)
                getattr(self, word + "s")[self.name(stated.get("name"))] = (node, stated)
        for statement in statements:
            node = _construct(statement)
            if _action_row(node):
                getattr(self, "_" + node.word.text)(node, self.bound(node))
        return self

    def _theory(self, node, stated):
        self.theory = self.name(stated.get("theory")) or "newtonian"
        share = self.value(stated.get("precision", ()))
        self.precision = None if share is None else float(share.value)
        self.integrator = INTEGRATORS.get(self.name(stated.get("integrator")))  # decision A9.1
        if self.theory == "adaptive" and self.precision is None:
            self.error("E448", node.phrase.span, "an adaptive world needs its precision, the share of its quantities "
                       "the run resolves", "write `theory adaptive` with a block `precision 1e-3`")

    def _anchor(self, node, stated):
        pass  # read with the particles, in world()

    def _frame(self, node, stated):
        """Decision A9.1: the axes turn at Omega, the block's `rate` or the planet's sidereal rate (A5.30); with a
        `latitude`, they are a planet's ground (east, up, north) in three axes. The places of the rows are places in
        these axes: T = 1/2 m |v + Omega x r|^2 (A10.12), so the Coriolis and centrifugal forces come from L."""
        rate, latitude = self.value(stated.get("rate", ())), self.value(stated.get("latitude", ()))
        if rate is None and self.planet is None:
            self.error("E450", node.phrase.span, "the turning frame has no rate, and the world names no planet",
                       "write `rate` in rad/s in the block, or name the planet whose ground turns")
            return
        if latitude is not None and (self.planet is None or self.axes != 3):
            self.error("E450", node.phrase.span, "a latitude places the axes on a planet's ground in three axes",
                       "name the planet and write `axes 3`, or leave out the latitude for axes that turn in a plane")
            return
        if latitude is None and self.axes != 2:
            self.error("E450", node.phrase.span, f"a turning frame in {self.axes} axes needs a latitude on a "
                       "planet's ground", "write `axes 2` for axes that turn in a plane, or give the latitude")
            return
        data = {"plane": F.Switch(latitude is None)}
        if rate is not None:
            data["rate"] = self.form_value(rate)
        if latitude is not None:
            data["latitude"] = self.form_value(latitude)
        where = (f"{self.planet}'s ground at {float(latitude.value):.7g} rad" if latitude is not None
                 else "plane axes")
        spin = f"{float(rate.value):.7g} rad/s" if rate is not None else "sidereal (A5.30)"
        self.frame = Part("turning frame", f"{where}, Omega {spin}", (), data)

    def _coordinate(self, node, stated):
        """Decision A8.7: a coordinate's unit is its start's (an angle, a length); its rate is in that unit per
        second (E449)."""
        start, rate = self.value(stated.get("start", ())), self.value(stated.get("rate", ()))
        dims = [getattr(v, "dimension", None) for v in (start, rate)]
        if None in dims or isinstance(start, Vector) or isinstance(rate, Vector):
            return
        if dims[1] != dims[0] / SECOND:
            self.error("E449", node.phrase.span, f"the rate of {self.name(stated.get('name'))} is not in its "
                       "start's unit per second", "write the start in the coordinate's unit (rad, m) and the "
                       "rate in that unit per second (rad/s, m/s)")

    def _particle(self, node, stated):
        name = self.name(stated.get("name"))
        has_place, has_by = "place" in stated, "place_by" in stated
        if has_place == has_by:
            self.error("E443", node.word.span, f"the particle {name} needs its place at t = 0 or its place for all t, one of them",
                       "write `place (x, y) m` and `velocity`, or `place = (...)` of the coordinates and t")
        mass = self.value(stated.get("mass", ()))
        if isinstance(mass, Quantity) and mass.upper < 0.0 and "A2.2" not in self.bends:  # A2.2: mass is positive
            self.error("E446", (stated["@mass"] if "@mass" in stated else node.word).span,
                       f"the particle {name} has the mass {mass}: the kinetic term 1/2 m |v|^2 is not positive "
                       "definite, so the energy has no floor and the world is ill-posed (A2.2)")
        weighs = self.value(stated.get("gravitational_mass", ()))
        if isinstance(weighs, Quantity) and isinstance(mass, Quantity) and "A5.48" not in self.bends \
                and (weighs.upper < mass.lower or mass.upper < weighs.lower):  # A5.48: the two masses are one
            self.error("E453", (stated["@gravitational_mass"] if "@gravitational_mass" in stated else node.word).span,
                       f"the particle {name} has the gravitational mass {weighs} and the inertial mass {mass}: in our "
                       "universe they are equal (A5.48)", None)
        if has_by:
            tree = self.compile_items(stated["place_by"], velocities=False, what="a place")
            self.particles[name][1]["#tree"] = tree
            if "mass" not in stated and tree is not None and _holds(tree, ("coord", "place")):
                self.error("E605", node.word.span, f"mass of {name} has no value and no default: its place moves "
                           "with the coordinates, so its mass enters the kinetic energy (rule 6.2.3a)",
                           "write the value of mass")

    def _constraint(self, node, stated):
        name = self.name(stated.get("name"))
        left = self.compile_items(stated.get("left", ()), velocities=False, what="a constraint")
        right = self.compile_items(stated.get("right", ()), velocities=False, what="a constraint")
        if left is None or right is None:
            return
        words = [i.word.text for i in node.phrase.items if i.word is not None]
        side = "at_most" if "at_most" in words else "at_least" if "at_least" in words else "="
        rule = None
        if side == "=" and left.get("call") == "distance" and len(left["args"]) == 2 and "c" in right:
            a, b = (arg.get("place") for arg in left["args"])
            if a in self.particles and b in self.anchors and self.axes == 2:
                rule = (a, b)
            elif b in self.particles and a in self.anchors and self.axes == 2:
                rule = (b, a)
        if rule is None:
            # decision I1: a constraint no rule eliminates is held by a Lagrange multiplier, g(q) = 0 (a joint) or
            # g(q) >= 0 (unilateral: it acts only to push along grad g, and an impact law acts where it closes)
            g = ({"op": "-", "a": right, "b": left} if side == "at_most" else {"op": "-", "a": left, "b": right})
            found_l, found_r = self.dimension_of(left), self.dimension_of(right)
            if found_l is not None and found_r is not None and found_l != found_r:
                self.error("E441", node.phrase.span, f"the constraint {name} sets {_dim_text(found_l)} against "
                           f"{_dim_text(found_r)}", "both sides of a constraint have one dimension")
                return
            bodies = tuple(sorted(self._named(left) | self._named(right)))
            kind = "joint" if side == "=" else "unilateral"
            what = ("g(q) = 0, held by a Lagrange multiplier" if kind == "joint" else
                    "g(q) >= 0, held by a multiplier that only pushes; an inelastic impact where it closes (I1)")
            self.constraints.append(Part(kind, f"{name}: {what}", bodies, {"tree": {"tree": g}, "side": F.Text(side)}))
            return
        particle, anchor = rule
        self.constraints.append(Part("rod", f"{name}: |{particle} - {anchor}| = l, eliminated by the angle "
                                     f"{particle}.theta", (particle,), {"anchor": F.Text(anchor), "length": {"tree": right}}))
        self.check_on_rod(node, particle, anchor, self.constants[right["c"]])

    def check_on_rod(self, node, particle, anchor, length):
        """E444: the start lies on the rod, |r| = l within the ranges, and moves across it, r . v = 0."""
        _p_node, p_stated = self.particles[particle]
        _a_node, a_stated = self.anchors[anchor]
        place, velocity = self.value(p_stated.get("place", ())), self.value(p_stated.get("velocity", ()))
        centre = self.value(a_stated.get("place", ()))
        if not all(isinstance(v, Vector) for v in (place, velocity, centre)):
            return
        r = place - centre
        across = r.dot(velocity)
        if not quantities_agree(r.magnitude(), length.to_quantity()) or not quantities_agree(across, 0.0 * across):
            self.error("E444", node.phrase.span, f"{particle} does not start on the constraint: |r| = "
                       f"{r.magnitude()} against {length.to_quantity()}, r . v = {across}",
                       "start the particle at the rod's length from its anchor, moving across the rod")

    def _potential(self, node, stated):
        self.term(node, stated, "energy", "potential", ENERGY, velocities=False)

    def _lagrangian(self, node, stated):
        """Rule 6.3.3: a term of L by its degree in the velocities: 2 is `kinetic`, any other with a velocity is
        `interaction`; a term of degree 0 is a `potential` (E451)."""
        written = node.word.written or "kinetic"
        held = len(self.constants)
        tree = self.compile_items(stated.get("term", ()), velocities=True, what=f"a {written} term")
        del self.constants[held:]  # the term compiles again below, its constants with it
        if tree is None:
            return
        if tree is not None:
            degree = velocity_degree(tree)
            wanted = "kinetic" if degree == 2 else ("potential" if degree == 0 else "interaction")
            if wanted != written:
                shown = "not homogeneous" if degree is None else f"of degree {degree}"
                self.error("E451", node.phrase.span, f"the term {self.name(stated.get('name'))} is {shown} in the "
                           f"velocities, so it is {'an' if wanted == 'interaction' else 'a'} {wanted} term, not "
                           f"{'an' if written == 'interaction' else 'a'} {written} term (rule 6.3.3)",
                           f"write {wanted} NAME = ...")
                return
        self.term(node, stated, "term", "lagrangian", ENERGY, velocities=True)

    def _hamiltonian(self, node, stated):
        """A2: H(q, p, t) by hand; p(q) is the momentum conjugate to the coordinate q. The rows' H is the kinetic part
        (and any potential it holds); the potential rows and the planet's pull add to it (action_world)."""
        self.momenta = True
        try:
            self.term(node, stated, "energy", "hamiltonian", ENERGY, velocities=False)
        finally:
            self.momenta = False

    def _dissipation(self, node, stated):
        self.term(node, stated, "rate", "dissipation", POWER, velocities=True)
        into = self.name(stated.get("into"))
        if into is None or not self.nonvariational:
            return
        if into not in self.subsystems:
            self.error("E440", stated["@into"].span, f"{into} is no subsystem of this world",
                       "name a `subsystem` row's body")
            return
        last = self.nonvariational[-1]
        self.nonvariational[-1] = replace(last, bodies=(into,), data=dict(last.data, into=F.Text(into)))

    def _subsystem(self, node, stated):
        pass  # read with the particles, in world()

    def _idealization(self, node, stated):
        """Decision I2: an ideal part's edge on the tree. `edge` names the tree's term (physics.theories.tree.IDEAL),
        `small` is the small parameter (dimension one) of the constants and the state, `resolved` names the part that
        resolves the idealization; the run reads `small` at each sample."""
        from physics.theories import tree as theory_tree
        name = self.name(stated.get("name"))
        edge = self.name(stated.get("edge"))
        if edge not in theory_tree.IDEAL:
            self.error("E440", node.phrase.span, f"{edge} is no idealization of the tree",
                       "the edges: " + ", ".join(theory_tree.IDEAL))
            return
        small = self.compile_items(stated.get("small", ()), velocities=True, what="a small parameter")
        if small is None:
            return
        found = self.dimension_of(small)
        if found is not None and any(found):
            self.error("E441", node.phrase.span, f"the small parameter of {name} has the dimension "
                       f"{_dim_text(found)}", "a small parameter is a ratio, of dimension one")
            return
        resolved = self.name(stated.get("resolved"))
        data = {"tree": {"tree": small}, "edge": F.Text(edge)}
        if resolved is not None:
            data["resolved"] = F.Text(resolved)
        self.terms.append(Part("idealization", f"{name}: {theory_tree.IDEAL[edge].omitted}", (), data))

    # -- the density row and its fields (annex C)
    def _grid(self, node, stated):
        """A10.30: the domain, `from LOW to HIGH` (a length on a line, a vector of lengths on a plane or in space),
        its cells and its boundary, and the section that makes the density's integral an action."""
        name = self.name(stated.get("name"))
        items = stated.get("domain", ())
        low = high = None
        exprs = [i.expression for i in items if i.expression is not None]
        joins = [(i.connective.text if i.connective is not None else None) for i in items]
        if len(exprs) == 2 and "from" in joins and "to" in joins:
            low, high = (evaluate.expression(e, file=self.file, sources=self.sources, env=self.env) for e in exprs)
            low = None if low.errors else low.value
            high = None if high.errors else high.value
        lows = list(low.components) if isinstance(low, Vector) else [low]
        highs = list(high.components) if isinstance(high, Vector) else [high]
        if low is None or high is None or len(lows) != len(highs) or len(lows) > self.axes or \
                any(getattr(a, "dimension", None) != METRE or getattr(b, "dimension", None) != METRE
                    for a, b in zip(lows, highs)) or any(float(a.value) >= float(b.value) for a, b in zip(lows, highs)):
            self.error("E441", node.phrase.span, f"the grid {name} needs its domain `from LOW to HIGH`, lengths in m "
                       "with LOW below HIGH, one per axis of the domain (A10.30)",
                       "write `domain from 0 m to 1 m`, or `domain from (0 m, 0 m) to (1 m, 1 m)` on a plane")
            return
        dims = len(lows)
        section = self.value(stated.get("section", ())) if "section" in stated else None
        wanted = {1: METRE * METRE, 2: METRE}.get(dims)
        if dims < 3 and (section is None or getattr(section, "dimension", None) != wanted):
            self.error("E441", node.phrase.span, f"the grid {name} of {dims} axes needs its section in "
                       f"{'m^2' if dims == 1 else 'm'}: the field is uniform across it, and the density's integral "
                       "times it is the action (A10.30)", "write `section 1 m^2` on a line, `section 1 m` on a plane")
            return
        cells = self.value(stated.get("cells", ()))
        data = {"low": F.Vector(tuple(_quantity_value(q) for q in lows)),
                "high": F.Vector(tuple(_quantity_value(q) for q in highs)),
                "cells": F.Count(int(float(cells.value))) if cells is not None else F.Count(0),
                "boundary": F.Text(self.name(stated.get("boundary")) or "periodic")}
        if section is not None:
            data["section"] = _quantity_value(section)
        self.grids[name] = self.grids[name][:2] + (Part("grid", name, (), data), dims)

    def _field(self, node, stated):
        """A10.31: a field component on a grid, its start (and rate) as expressions of the place on the grid."""
        name = self.name(stated.get("name"))
        grid = self.name(stated.get("grid"))
        if grid not in self.grids:
            self.error("E440", node.phrase.span, f"{grid} is no grid of this world", "declare `grid NAME` first")
            return
        start = self.domain_tree(stated.get("start", ()), "a field's start")
        if start is None:
            return
        data = {"grid": F.Text(grid), "start": {"tree": start}}
        unit = self.dimension_of(start)
        if unit is not None:  # the field's unit, for its readings (A10.37)
            data["unit"] = F.Text(",".join(str(int(e)) for e in unit))
        if "rate" in stated:
            rate = self.domain_tree(stated["rate"], "a field's rate")
            if rate is None:
                return
            got = self.dimension_of(rate)
            if unit is not None and got is not None and tuple(got) != (unit[0], unit[1] - 1, *unit[2:]):
                self.error("E449", node.phrase.span, f"the rate of {name} is not in its start's unit per second",
                           "write the rate in the field's unit per second")
                return
            data["rate"] = {"tree": rate}
        self.fields[name] = self.fields[name][:2] + (Part("field", name, (), data),)

    def domain_tree(self, items, what):
        self.on_domain = True
        try:
            return self.compile_items(items, velocities=False, what=what)
        finally:
            self.on_domain = False

    def field_dimension(self, name):
        """A field's dimension: its start's (A10.31)."""
        if name not in self._field_dims:
            self._field_dims[name] = None
            stated = self.fields[name][1]
            held = len(self.constants)
            tree = self.domain_tree(stated.get("start", ()), "a field's start")
            found = None if tree is None else self.dimension_of(tree)
            del self.constants[held:]
            self._field_dims[name] = found
        return self._field_dims[name]

    def _density(self, node, stated):
        """A10.32: a Lagrangian density of the fields, J/m^3, over the place on the grid and t."""
        name = self.name(stated.get("name"))
        self.on_domain = self.in_density = True
        try:
            tree = self.compile_items(stated.get("term", ()), velocities=False, what="a density")
        finally:
            self.on_domain = self.in_density = False
        if tree is None:
            return
        found = self.dimension_of(tree)
        if found is not None and tuple(found) != DENSITY:
            self.error("E441", node.phrase.span, f"the density {name} has the dimension {_dim_text(found)}, not "
                       f"{_dim_text(DENSITY)}", "a Lagrangian density is J/m^3")
            return
        self.densities.append(Part("density", name, (), {"tree": {"tree": tree}}))

    # -- the equation row and its variables (annex C)
    def variable_dimension(self, name):
        """A variable's dimension: its start's (A10.41)."""
        start = self.value(self.variables[name][1].get("start", ()))
        return None if start is None or isinstance(start, Vector) else tuple(_qdim(self.form_value(start)))

    def _variable(self, node, stated):
        """A10.41: an unknown of the equations, its start a value; A10.42: the end of an equilibrium system's
        independent variable, `end` or the first zero of `until`."""
        name = self.name(stated.get("name"))
        start = self.value(stated.get("start", ()))
        if start is None or isinstance(start, Vector):
            self.error("E441", node.phrase.span, f"the variable {name} needs its start, one quantity (A10.41)",
                       "write `start 1` or `start 2.5e5 Pa` in its block")
            return
        data = {"start": self.form_value(start)}
        if "end" in stated:
            end = self.value(stated["end"])
            if end is None or isinstance(end, Vector) or tuple(_qdim(self.form_value(end))) != \
                    tuple(_qdim(data["start"])):
                self.error("E441", node.phrase.span, f"the end of {name} is not in its start's unit (A10.42)",
                           "write the end in the variable's unit")
                return
            data["end"] = self.form_value(end)
        if "until" in stated:
            self.in_equation = True
            try:
                tree = self.compile_items(stated["until"], velocities=False, what="an `until`")
            finally:
                self.in_equation = False
            if tree is None:
                return
            data["until"] = {"tree": tree}
        self._var_parts[name] = Part("variable", name, (), data)

    def _variable_equation(self, node, stated):
        """A10.41: LEFT = RIGHT over the variables, of one dimension (E409): a rate X.t, a slope X.Y of an equilibrium,
        or an algebraic equation; A10.43: `least F`, F made least over its free variables."""
        name = self.name(stated.get("name"))
        self.in_equation = True
        try:
            if "term" in stated:
                tree = self.compile_items(stated["term"], velocities=False, what="a least value")
                if tree is not None:
                    self.equations.append(Part("equation", name, (), {"kind": F.Text("least"), "f": {"tree": tree}}))
                return
            left = self.compile_items(stated.get("left", ()), velocities=False, what="an equation's left side")
            right = self.compile_items(stated.get("right", ()), velocities=False, what="an equation's right side")
        finally:
            self.in_equation = False
        if left is None or right is None:
            return
        a, b = self.dimension_of(left), self.dimension_of(right)
        if a is not None and b is not None and tuple(a) != tuple(b):
            self.error("E409", node.phrase.span, f"the two sides of {name} differ in dimension: {_dim_text(a)} and "
                       f"{_dim_text(b)}", "write both sides in one unit")
            return
        kind = "rate" if "var" in left and left.get("d") is not None else "algebraic"
        data = {"kind": F.Text(kind), "left": {"tree": left}, "right": {"tree": right}}
        self.equations.append(Part("equation", name, (), data))

    def _equation(self, node, stated):
        """A10.37 or A10.41: a law with no action, over the fields of a grid or over the variables."""
        left = [i.expression for i in stated.get("left", ()) if i.expression is not None]
        if "term" in stated or not (len(left) == 1 and self._names_field(left[0])):
            return self._variable_equation(node, stated)
        return self._field_equation(node, stated)

    def _names_field(self, expr):
        """Whether an expression names a field of a grid (the left of a field equation, F.t or F.t.t)."""
        return any(isinstance(p, S.Primary) and p.name is not None and p.name.text in self.fields
                   for p in S.walk(expr))

    def _field_equation(self, node, stated):
        """A10.37: a field equation where no action is written, `equation NAME F.t = RIGHT` (first order in time) or
        `F.t.t = RIGHT` (second order), RIGHT an expression of the fields, their derivatives F.x, F.x.x, F.x.y, ...,
        (in an equation of second order) the rates F.t, the place and t."""
        name = self.name(stated.get("name"))
        left = [i.expression for i in stated.get("left", ()) if i.expression is not None]
        head, order = None, 0
        if len(left) == 1:
            post = left[0]
            while True:  # through the wrappers to the reading F.t
                if isinstance(post, (S.Expr, S.Term)) and not post.rest:
                    post = post.first
                elif isinstance(post, S.Unary) and post.minus is None:
                    post = post.operand
                elif isinstance(post, S.Power) and post.exponent is None:
                    post = post.base
                else:
                    break
            if isinstance(post, S.Postfix) and post.primary.name is not None and post.sample is None:
                steps = [s.text for s in post.reading.steps]
                if post.primary.name.text in self.fields and steps and set(steps) == {"t"} and len(steps) <= 2:
                    head, order = post.primary.name.text, len(steps)
        if head is None:
            self.error("E441", node.phrase.span, f"the equation {name} has on its left the rate of a field, F.t, or "
                       "its second rate, F.t.t (A10.37)", "write `equation heat u.t = D * u.x.x`")
            return
        self.on_domain = self.in_equation = True
        try:
            tree = self.compile_items(stated.get("right", ()), velocities=False, what="an equation")
        finally:
            self.on_domain = self.in_equation = False
        if tree is None:
            return
        d = self.field_dimension(head)
        found = self.dimension_of(tree)
        if d is not None and found is not None:
            wanted = (d[0], d[1] - order, *d[2:])
            if tuple(found) != wanted:
                self.error("E441", node.phrase.span, f"the right side of the equation {name} has the dimension "
                           f"{_dim_text(found)}, and {head}{'.t' * order} has {_dim_text(wanted)}",
                           "the two sides of an equation are in one unit")
                return
        data = {"field": F.Text(head), "order": F.Count(order), "tree": {"tree": tree}}
        self.equations.append(Part("equation", name, (), data))

    def _gauge(self, node, stated):
        """A10.44: a gauge field on the links of a periodic grid, its group (u1, zN or su2); a cold start."""
        name = self.name(stated.get("name"))
        grid = self.name(stated.get("grid"))
        if grid not in self.grids:
            self.error("E440", node.phrase.span, f"{grid} is no grid of this world", "declare `grid NAME` first")
            return
        self._gauge_parts[name] = Part("gauge", name, (), {"grid": F.Text(grid),
                                                         "group": F.Text(self.name(stated.get("group")) or "u1")})

    def _euclidean(self, node, stated):
        """A10.39: a Euclidean action as a density over the grid, in 1/m^3 (S_E in units of hbar, or a classical
        field's energy over k T), of the fields, their derivatives along the axes and the place; the ensemble's
        sweeps, its thermalisation and its seed."""
        name = self.name(stated.get("name"))
        self.on_domain = self.in_density = True
        try:
            tree = self.compile_items(stated.get("term", ()), velocities=False, what="a Euclidean action")
        finally:
            self.on_domain = self.in_density = False
        if tree is None:
            return
        if _reads_rate(tree):
            self.error("E447", node.phrase.span, f"the Euclidean action {name} reads a field's rate: an ensemble has "
                       "no time (A10.39)", "write the action of the fields, their derivatives along the axes and the "
                       "place")
            return
        found = self.dimension_of(tree)
        if found is not None and tuple(found) != (-3, 0, 0, 0, 0):
            self.error("E441", node.phrase.span, f"the Euclidean action {name} has the dimension {_dim_text(found)}, "
                       "not m^-3: its density times the cell's volume is a number, S_E / hbar or E / (k T) (A10.39)",
                       "divide an energy density by k T, or an action density by hbar")
            return
        counts = {}
        for key in ("sweeps", "thermalise", "seed"):
            value = self.value(stated.get(key, ()))
            d = getattr(value, "dimension", None)
            if d is None or any((d.length, d.time, d.mass, d.temperature, d.current)) \
                    or float(value.value) != int(float(value.value)) or float(value.value) < 0:
                self.error("E441", node.phrase.span, f"the Euclidean action {name} needs `{key}`, a whole number "
                           "(A10.39)", "write `sweeps 100000`, `thermalise 5000` and `seed 1` in its block")
                return
            counts[key] = F.Count(int(float(value.value)))
        self.euclideans.append(Part("euclidean", name, (), {"tree": {"tree": tree}, **counts}))

    def _named(self, tree):
        """The particles and anchors an expression tree names."""
        found = set()
        if isinstance(tree, dict):
            if "place" in tree or "vel" in tree:
                found.add(tree.get("place") or tree.get("vel"))
            for v in tree.values():
                found |= self._named(v)
        elif isinstance(tree, list):
            for v in tree:
                found |= self._named(v)
        return found

    def term(self, node, stated, slot, kind, dimension, velocities):
        name = self.name(stated.get("name"))
        tree = self.compile_items(stated.get(slot, ()), velocities=velocities, what=f"a {kind}")
        if tree is None:
            return
        found = self.dimension_of(tree)
        if found is not None and found != dimension:
            unit = "a power, W" if dimension == POWER else "an energy, J"
            self.error("E441", node.phrase.span, f"the {kind} {name} has the dimension {_dim_text(found)}, not "
                       f"{_dim_text(dimension)}", f"a {kind} is {unit}")
            return
        part = Part(kind, name, (), {"tree": {"tree": tree}})
        (self.nonvariational if kind == "dissipation" else self.terms).append(part)

    # -- expressions
    def compile_items(self, items, *, velocities, what):
        exprs = [item.expression for item in items if item.expression is not None]
        words = [item.word for item in items if item.word is not None]
        if len(exprs) == 1 and not words:
            return self.compile(exprs[0], velocities, what)
        if len(words) == 1 and not exprs:  # a lone name, `Bob`
            return self.leaf(words[0], velocities, what)
        if items:
            self.error("E447", items[0].span, f"{what} holds one expression", "write one expression of the places and t")
        return None

    def free(self, node):
        """Whether an expression names a particle, an anchor, a coordinate or the time."""
        if isinstance(node, S.Primary):
            if node.name is not None and node.arguments is None:
                text = node.name.text
                # a name no let, param or planet gives is the world's (or E440 where it is no name of it)
                return text not in self.env and text not in evaluate.PLANET_WORDS
            if node.arguments is not None:
                return any(self.free(a.expression or a.assigned) for a in node.arguments.items)
            return any(self.free(i) for i in node.items)
        if isinstance(node, (S.Expr, S.Term)):
            return self.free(node.first) or any(self.free(t) for _op, t in node.rest)
        if isinstance(node, S.Unary):
            return self.free(node.operand)
        if isinstance(node, S.Power):
            return self.free(node.base)
        if isinstance(node, S.Postfix):
            return self.free(node.primary)
        if isinstance(node, S.Component):
            return self.free(node.low)
        return False

    def constant(self, node, kind):
        loaded = evaluate._loaded()
        ctx = evaluate._Context(self.file, self.sources, dict(self.env), loaded.units, loaded.functions, None)
        outcome = getattr(evaluate, "_" + kind)(node, ctx)
        if outcome.errors or outcome.value is None:
            self.errors.extend(outcome.errors)
            return None
        self.constants.append(self.form_value(outcome.value))
        return {"c": len(self.constants) - 1}

    def compile(self, node, velocities, what):
        kind = {S.Expr: "expr", S.Term: "term", S.Unary: "unary", S.Power: "power", S.Postfix: "postfix",
                S.Primary: "primary"}[type(node)]
        if not self.free(node):
            return self.constant(node, kind)
        if isinstance(node, (S.Expr, S.Term)):
            out = self.compile(node.first, velocities, what)
            for op, rest in node.rest:
                right = self.compile(rest, velocities, what)
                if out is None or right is None:
                    return None
                out = {"op": op.text, "a": out, "b": right}
            return out
        if isinstance(node, S.Unary):
            inner = self.compile(node.operand, velocities, what)
            if inner is None or node.minus is None:
                return inner
            return {"neg": inner}
        if isinstance(node, S.Power):
            base = self.compile(node.base, velocities, what)
            if node.exponent is None or base is None:
                return base
            n, d = node.exponent.ratio()
            return {"pow": base, "n": n} if d == 1 else {"pow": base, "n": n, "d": d}
        if isinstance(node, S.Postfix):
            if node.sample is not None:
                self.error("E447", node.span, f"{what} holds no sample of the run", "write the place directly")
                return None
            if node.reading.steps:
                return self.reading(node, velocities, what)
            return self.compile(node.primary, velocities, what)
        if node.name is not None and node.arguments is None:
            return self.leaf(node.name, velocities, what)
        if node.name is not None and node.name.text == "p" and self.momenta:  # A2: the momentum conjugate to q
            items = node.arguments.items
            name = self._name_of(items[0].expression) if len(items) == 1 else None
            if name not in self.coordinates:
                self.error("E440", node.name.span, f"p({name or '...'}) names no coordinate of this world",
                           "write p(q), q a `coordinate` row's name")
                return None
            return {"mom": name}
        if node.name is not None and node.name.text in self.fields and not (self.in_density or self.in_equation):
            items = node.arguments.items
            body = self._name_of(items[0].expression) if len(items) == 1 else None
            if body not in self.particles:
                self.error("E440", node.name.span, f"{node.name.text}({body or '...'}) names no body of this world",
                           "write FIELD(BODY), the field's value at a body's place")
                return None
            return {"sample": node.name.text, "body": body}
        if node.name is not None and node.name.text == "integral" and self.in_equation:
            return self.integral(node, velocities, what)
        if node.name is not None and node.name.text == "sum" and self.in_equation:
            return self.series(node, velocities, what)
        if node.name is not None:
            fn = node.name.text
            if fn not in FUNCTIONS:
                self.error("E440", node.name.span, f"{fn} is no function of an action's expression",
                           "the functions: " + ", ".join(FUNCTIONS))
                return None
            args = [self.compile(a.expression or a.assigned, velocities, what) for a in node.arguments.items]
            return None if any(a is None for a in args) else {"call": fn, "args": args}
        if node.items:
            parts = [self.compile(i.low if isinstance(i, S.Component) else i, velocities, what) for i in node.items]
            if any(p is None for p in parts):
                return None
            return parts[0] if len(parts) == 1 else {"vec": parts}
        return self.constant(node, "primary")

    @staticmethod
    def _name_of(node):
        """The lone name an expression is, through its wrappers (Expr, Term, Unary, Power, Postfix), or None."""
        while node is not None and not isinstance(node, S.Primary):
            if isinstance(node, (S.Expr, S.Term)) and not node.rest:
                node = node.first
            elif isinstance(node, S.Unary) and node.minus is None:
                node = node.operand
            elif isinstance(node, S.Power) and node.exponent is None:
                node = node.base
            elif isinstance(node, S.Postfix) and not node.reading.steps and node.sample is None:
                node = node.primary
            else:
                return None
        if node is None or node.name is None or node.arguments is not None:
            return None
        return node.name.text

    def integral(self, node, velocities, what):
        """A10.45: `integral(F, x, A, B)`, the integral of F over x from A to B, x a name of its own inside F alone;
        F may hold another integral. The solver integrates it by adaptive Gauss-Kronrod (mathematics/analysis/kronrod.py)."""
        items = node.arguments.items
        over = self._name_of(items[1].expression) if len(items) == 4 and items[1].expression is not None else None
        if over is None or over in self.env or over in self.variables or over in self.bound_names or over == "t":
            self.error("E441", node.name.span, "an integral is integral(F, x, A, B), x a new name: the variable of "
                       "the integrand (A10.45)", "write integral(F, x, A, B), x no name of the program")
            return None
        low = self.compile(items[2].expression, velocities, what)
        high = self.compile(items[3].expression, velocities, what)
        self.bound_names.append(over)
        try:
            body = self.compile(items[0].expression, velocities, what)
        finally:
            self.bound_names.pop()
        if body is None or low is None or high is None:
            return None
        return {"integral": body, "over": over, "low": low, "high": high}

    def series(self, node, velocities, what):
        """A10.46: `sum(F, n, A, B)`, the sum of F over the whole numbers n from A to B, or `sum(F, n, A)`, from A
        on until it converges (mathematics/analysis/series.py). n is a name of its own inside F alone; the limits are whole
        numbers, with no unit, that hold no variable and not the time."""
        items = node.arguments.items
        over = self._name_of(items[1].expression) if len(items) in (3, 4) and items[1].expression is not None else None
        usage = "write sum(F, n, A, B), or sum(F, n, A) to convergence, n no name of the program, A and B whole numbers"
        if over is None or over in self.env or over in self.variables or over in self.bound_names or over == "t":
            self.error("E454", node.name.span, "a sum is sum(F, n, A, B) or sum(F, n, A), n a new name: the index of "
                       "the terms (A10.46)", usage)
            return None
        limits = [self.compile(i.expression, velocities, what) for i in items[2:]]
        if any(x is None for x in limits):
            return None
        for x in limits:
            value = float(self.constants[x["c"]].value) if "c" in x else None
            if _holds(x, ("var", "t", "field", "coord")) or (value is not None and value != round(value)):
                self.error("E454", node.name.span, "a sum's limits are whole numbers that hold no variable and not "
                           "the time (A10.46)", usage)
                return None
        self.bound_names.append(over)
        try:
            body = self.compile(items[0].expression, velocities, what)
        finally:
            self.bound_names.pop()
        if body is None:
            return None
        return {"series": body, "over": over, "low": limits[0], "high": limits[1] if len(limits) == 2 else None}

    def leaf(self, token, velocities, what):
        name = token.text
        if name in self.bound_names:  # A10.45: an integral's variable, inside its integrand
            return {"bound": name}
        if name == "t":
            return {"t": 1}
        if name in self.lets and name not in self.expanding:  # A6.8: the let's term in its place
            self.expanding.add(name)
            try:
                return self.compile(self.lets[name].value, velocities, what)
            finally:
                self.expanding.discard(name)
        if name in self.coordinates:
            return {"coord": name}
        if name in self.fields and (self.in_density or self.in_equation):  # annex C: a field's value
            return {"field": name}
        if name in self.variables and self.in_equation:  # annex C: a variable's value in an equation
            return {"var": name}
        if self.on_domain and name in AXIS_NAMES[:self.axes]:  # the place on the grid (A10.31)
            return {"at": AXIS_NAMES.index(name)}
        if name in self.particles or name in self.anchors:
            return {"place": name}
        bound = self.env.get(name)
        if bound is not None and not bound.errors and bound.value is not None:  # a param or a let's value, alone
            self.constants.append(self.form_value(bound.value))
            return {"c": len(self.constants) - 1}
        self.error("E440", token.span, f"{name} is no particle, anchor or coordinate of this world",
                   "name a particle, an anchor, a coordinate or the time t")
        return None

    def reading(self, node, velocities, what):
        head = node.primary.name
        steps = [s.text for s in node.reading.steps]
        if head is not None and head.text in self.fields and self.in_density:  # annex C: f.t, f.x, f.y, f.z
            if len(steps) != 1 or steps[0] not in FIELD_STEPS[:1 + self.axes]:
                self.error("E447", node.span, f"{head.text} has no member {'.'.join(steps)} in a density",
                           "the members of a field in a density: t, and the axes " + ", ".join(AXIS_NAMES[:self.axes]))
                return None
            return {"field": head.text, "d": steps[0]}
        if head is not None and head.text in self.fields and self.in_equation:  # A10.37: f.t, f.x.x, f.x.y, ...
            if steps == ["t"]:
                return {"field": head.text, "d": "t"}
            if not steps or any(s not in AXIS_NAMES[:self.axes] for s in steps):
                self.error("E447", node.span, f"{head.text} has no member {'.'.join(steps)} in an equation",
                           "the members of a field in an equation: t (its rate, in an equation of second order), and "
                           "any chain of the axes " + ", ".join(AXIS_NAMES[:self.axes]) + ", such as u.x.x")
                return None
            return {"field": head.text, "dd": [steps.count(a) for a in AXIS_NAMES[:3]]}
        if head is not None and head.text in self.gauges and self.in_density:  # A10.44: the plaquette's trace
            if steps != ["plaquette"]:
                self.error("E447", node.span, f"{head.text} has no member {'.'.join(steps)} in a Euclidean action",
                           "a gauge field is read in its action as NAME.plaquette, Re tr U_p / n")
                return None
            return {"plaquette": head.text}
        if head is not None and head.text in self.variables and self.in_equation:  # annex C: X.t, X.Y
            if len(steps) != 1 or (steps[0] != "t" and steps[0] not in self.variables):
                self.error("E447", node.span, f"{head.text} has no member {'.'.join(steps)} in an equation",
                           "write X.t, the rate in time, or X.Y, the slope in another variable Y")
                return None
            return {"var": head.text, "d": steps[0]}
        if head is None or head.text not in self.particles:
            self.error("E447", node.span, f"{what} reads members of particles alone", "write Bob.v or Bob.x")
            return None
        if steps[0] == "v":
            if not velocities:
                self.error("E442", node.span, f"{what} is a function of the places and t alone (A10.15); "
                           f"{head.text}.v is a velocity", "a velocity enters a `lagrangian` term or a `dissipation`")
                return None
            base, rest = {"vel": head.text}, steps[1:]
        else:
            base, rest = {"place": head.text}, steps
        for step in rest:
            if step not in AXIS_NAMES[:self.axes]:
                self.error("E447", node.span, f"{head.text} has no member {step} in an action's expression",
                           "the members: v, and the axes x, y, z")
                return None
            base = {"part": base, "i": AXIS_NAMES.index(step)}
        return base

    def dimension_of(self, tree):
        """The dimension of a tree, by its parts: a place is m, a velocity m/s, a coordinate 1, t s; None where it
        has no one dimension (a sum of two)."""
        bound = {}

        def dims(x):
            if "bound" in x:  # A10.45: an integral's variable, in its limits' unit
                return bound.get(x["bound"])
            if "series" in x:  # A10.46: the term's unit; the index and the limits have none
                none = (0, 0, 0, 0, 0)
                if dims(x["low"]) != none or (x["high"] is not None and dims(x["high"]) != none):
                    return None
                saved = bound.get(x["over"])
                bound[x["over"]] = none
                inner = dims(x["series"])
                bound[x["over"]] = saved
                return inner
            if "integral" in x:  # A10.45: the integrand's unit times the variable's
                low, high = dims(x["low"]), dims(x["high"])
                if low is None or low != high:
                    return None
                saved = bound.get(x["over"])
                bound[x["over"]] = low
                inner = dims(x["integral"])
                bound[x["over"]] = saved
                return None if inner is None else tuple(p + q for p, q in zip(inner, low))
            if "c" in x:
                return tuple(_qdim(self.constants[x["c"]]))
            if "part" in x:
                return dims(_root(x))
            if "place" in x:
                return (1, 0, 0, 0, 0)
            if "vel" in x:
                return (1, -1, 0, 0, 0)
            if "coord" in x:  # decision A8.7: the coordinate's start's unit, an angle's 1 or a length's m
                start = self.coordinates.get(x["coord"], (None, {}))[1].get("start", ())
                value = self.form_value(self.value(start)) if start else None
                return (0, 0, 0, 0, 0) if value is None else tuple(_qdim(value))
            if "mom" in x:
                start = self.coordinates.get(x["mom"], (None, {}))[1].get("start", ())
                value = self.form_value(self.value(start)) if start else None
                qdim = (0, 0, 0, 0, 0) if value is None else tuple(_qdim(value))
                return tuple(a - d for a, d in zip(ACTION, qdim))
            if "at" in x:
                return (1, 0, 0, 0, 0)
            if "plaquette" in x:  # A10.44: a normalized trace, of no unit
                return (0, 0, 0, 0, 0)
            if "var" in x:  # A10.41: the start's unit, over a second (X.t) or over the other variable's (X.Y)
                d = self.variable_dimension(x["var"])
                step = x.get("d")
                if d is None or step is None:
                    return d
                by = (0, 1, 0, 0, 0) if step == "t" else self.variable_dimension(step)
                return None if by is None else tuple(p - q for p, q in zip(d, by))
            if "field" in x or "sample" in x:
                d = self.field_dimension(x.get("field") or x["sample"])
                if d is None:
                    return None
                if "dd" in x:  # A10.37: a spatial derivative of any order
                    return (d[0] - sum(x["dd"]), *d[1:])
                step = x.get("d")
                return tuple(d) if step is None else (d[0], d[1] - 1, *d[2:]) if step == "t" else (d[0] - 1, *d[1:])
            if "t" in x:
                return (0, 1, 0, 0, 0)
            if "neg" in x:
                return dims(x["neg"])
            if "pow" in x:
                d = dims(x["pow"])
                over = x.get("d", 1)
                if d is None or any(e * x["n"] % over for e in d):
                    return None
                return tuple(e * x["n"] // over for e in d)
            if "vec" in x:
                return dims(x["vec"][0])
            if "op" in x:
                a, b = dims(x["a"]), dims(x["b"])
                if a is None or b is None:
                    return None
                if x["op"] in "+-":
                    return a if a == b else None
                sign = 1 if x["op"] == "*" else -1
                return tuple(p + sign * q for p, q in zip(a, b))
            if "call" in x:
                args = [dims(a) for a in x["args"]]
                if None in args:
                    return None
                if x["call"] in ("distance", "norm"):
                    return args[0]
                if x["call"] == "dot":
                    return tuple(p + q for p, q in zip(args[0], args[1]))
                if x["call"] == "sqrt":
                    return tuple(e // 2 for e in args[0])
                if x["call"] in ("larger", "smaller"):  # decision I1: both arguments of one dimension
                    return args[0] if all(a == args[0] for a in args) else None
                return (0, 0, 0, 0, 0)
            return None
        return dims(tree)

    # -- the world
    def world(self) -> ActionWorld:
        particles = []
        for name, (_node, stated) in self.particles.items():
            mass = self.value(stated.get("mass", ()))
            if mass is None and "mass" not in stated and "place_by" in stated:  # rule 6.2.3a: a prescribed place
                mass = Quantity(0.0, Dimension(mass=1))  # with no mass stated: no kinetic term, no pull, no pull on it
            place, velocity = self.value(stated.get("place", ())), self.value(stated.get("velocity", ()))
            ruled = any(c.bodies == (name,) for c in self.constraints)
            held = "by" if "place_by" in stated else ("rule" if ruled else "")
            data = {"tree": {"tree": stated["#tree"]}} if held == "by" else {}
            weighs = self.value(stated.get("gravitational_mass", ()))
            if weighs is not None:  # A5.48: stated apart, by its three numbers (I4)
                data["gravitational_mass"] = F.encode_value(self.form_value(weighs))
            particles.append(Particle(name, None if place is None else self.form_value(place),
                                      None if velocity is None else self.form_value(velocity),
                                      None if mass is None else self.form_value(mass), held, data=data))
        anchors = tuple(Anchor(n, self.form_value(self.value(s.get("place", ()))))
                        for n, (_node, s) in self.anchors.items())
        coordinates = tuple((n, self.form_value(self.value(s.get("start", ()))),
                             self.form_value(self.value(s.get("rate", ()))))
                            for n, (_node, s) in self.coordinates.items())
        terms = list(self.terms)
        terms += [entry[2] for entry in self.grids.values() if len(entry) > 2]
        terms += [entry[2] for entry in self.fields.values() if len(entry) > 2]
        terms += self.densities
        terms += [self._var_parts[n] for n in self.variables if n in self._var_parts]
        terms += self.equations
        terms += self.euclideans
        terms += list(self._gauge_parts.values())
        if self.planet is not None:
            terms.append(Part("planet field", f"the pull of {self.planet}", data={"planet": F.Text(self.planet)}))
        if self.uniform is not None:
            terms.append(Part("gravity field", "a uniform field g on every body with a mass: U = -m g . x (A2.14)",
                              data={"g": self.uniform}))
        if self.frame is not None:
            terms.append(self.frame)
        if self.light is not None:
            terms.append(Part("speed of light", "the speed of light of this world", data={"c": self.light}))
        if self.gravitation:  # decision S1: Tier 5's law over the particles (A5.8); in d > 3 axes the power d - 1
            power = self.axes - 1 if self.axes > 3 else (self.power or 2)  # A1.14 (Gauss's law), A5.3
            law = "-G m_i m_j / r" if power == 2 else f"-G m_i m_j (1 m)^{power - 2} / ((n - 1) r^{power - 1}), n = {power}"
            terms.append(Part("gravitation", f"gravitation between the particles: a pair potential {law} for each pair "
                              "(A5.8, A5.3); Newton's pull at once (A5.1)",
                              tuple(p.name for p in particles if p.mass is not None),
                              {"power": F.Count(power), **({"reach": self.reach} if self.reach is not None else {})}))
        subsystems = []
        for n, (_node, s) in self.subsystems.items():
            data = {"grain": F.Text(self.name(s.get("grain")) or "lumped")}
            for slot in ("capacity", "temperature", "relaxation"):
                if slot in s:
                    data[slot] = self.form_value(self.value(s[slot]))
            subsystems.append(Part("subsystem", n, (), data))
        return ActionWorld(self.theory, self.axes, tuple(particles), anchors, tuple(terms), tuple(self.constraints),
                           tuple(self.nonvariational), (), tuple(self.bends), None, coordinates,
                           tuple(self.constants), self.precision, tuple(subsystems), self.integrator)


def _quantity_value(q):
    d = q.dimension
    return F.QuantityValue(float(q.value), float(q.lower), float(q.upper),
                           (d.length, d.time, d.mass, d.temperature, d.current), 0)


def _root(x):
    while "part" in x:
        x = x["part"]
    return x


def _qdim(value):
    if isinstance(value, F.Vector):
        return value.components[0].dimension
    return value.dimension


def _dim_text(d):
    names = ("m", "s", "kg", "K", "A")
    parts = [f"{n}^{e}" if e != 1 else n for n, e in zip(names, d) if e]
    return " ".join(parts) or "1"


def rows(tree, *, file, sources, table, axes, env=None):
    """(world, errors): the ActionWorld of a program's action rows, or None with the errors E440 to E447."""
    reader = _Rows(tree, file, sources, table, axes, env).read()
    if reader.errors:
        return None, tuple(reader.errors)
    return reader.world(), ()


def rows_call(world, span) -> F.Call:
    """The one Scene call of a world of the action's rows (field_call for a world with a density)."""
    if any(p.kind == "gauge" for p in world.terms):
        return gauge_call(world, span)
    if any(p.kind == "euclidean" for p in world.terms):
        return ensemble_call(world, span)
    if any(p.kind == "equation" and "field" in p.data for p in world.terms):
        return field_equation_call(world, span)
    if any(p.kind == "density" for p in world.terms):
        return field_call(world, span)
    if any(p.kind == "equation" for p in world.terms):
        return equation_call(world, span)
    return _rows_call(world, span)


def field_call(world, span) -> F.Call:
    """The one Scene call of a world with a density (annex C): add_field_system, its fields and bodies built from the
    world's JSON by simulation.solvers.field_world.build."""
    system = F.Build("simulation.solvers.field_world.build", {"text": F.Text(encode(world))})
    return F.Call("add_field_system", 3, "particle", span, {"name": F.Argument(F.Text("world")),
                                                             "system": F.Argument(system)})


def equation_call(world, span) -> F.Call:
    """The one Scene call of a world of equations over variables (A10.41): add_equation_system, built from the
    world's JSON by simulation.solvers.equation_world.build."""
    system = F.Build("simulation.solvers.equation_world.build", {"text": F.Text(encode(world))})
    return F.Call("add_equation_system", 3, "particle", span, {"name": F.Argument(F.Text("world")),
                                                                "system": F.Argument(system)})


def field_equation_call(world, span) -> F.Call:
    """The one Scene call of a world of field equations (A10.37): add_field_system, its fields built from the world's
    JSON by simulation.solvers.field_equation.build."""
    system = F.Build("simulation.solvers.field_equation.build", {"text": F.Text(encode(world))})
    return F.Call("add_field_system", 3, "particle", span, {"name": F.Argument(F.Text("world")),
                                                             "system": F.Argument(system)})


def gauge_call(world, span) -> F.Call:
    """The one Scene call of a world of a lattice gauge action (A10.44): add_field_system, its links built from the
    world's JSON by simulation.solvers.gauge_ensemble.build."""
    system = F.Build("simulation.solvers.gauge_ensemble.build", {"text": F.Text(encode(world))})
    return F.Call("add_field_system", 3, "particle", span, {"name": F.Argument(F.Text("world")),
                                                             "system": F.Argument(system)})


def ensemble_call(world, span) -> F.Call:
    """The one Scene call of a world of a Euclidean action (A10.39): add_field_system, its ensemble built from the
    world's JSON by simulation.solvers.field_ensemble.build."""
    system = F.Build("simulation.solvers.field_ensemble.build", {"text": F.Text(encode(world))})
    return F.Call("add_field_system", 3, "particle", span, {"name": F.Argument(F.Text("world")),
                                                             "system": F.Argument(system)})


def _reads_rate(tree):
    """Whether an expression tree reads a field's rate, F.t."""
    if isinstance(tree, dict):
        if tree.get("d") == "t":
            return True
        return any(_reads_rate(v) for v in tree.values())
    if isinstance(tree, list):
        return any(_reads_rate(v) for v in tree)
    return False


def _rows_call(world, span) -> F.Call:
    """The one Scene call of a world of the action's rows: add_action_system, its system built from the world's JSON
    by simulation.solvers.action_world.build (W1's `build`)."""
    system = F.Build("simulation.solvers.action_world.build", {"text": F.Text(encode(world))})
    return F.Call("add_action_system", 3, "particle", span, {"name": F.Argument(F.Text("world")),
                                                              "system": F.Argument(system)})


def _holds(tree, keys) -> bool:
    """Whether an expression tree of the action's rows holds a leaf of one of the keys (a coordinate, a place)."""
    if isinstance(tree, dict):
        return any(k in tree for k in keys) or any(_holds(v, keys) for v in tree.values())
    if isinstance(tree, list):
        return any(_holds(v, keys) for v in tree)
    return False
