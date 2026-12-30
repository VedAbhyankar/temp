"""The assumptions of Tiers 0, 1, 2, 4 and 10 placed on the tree of theories, and the fitted laws marked.

Each registry id is one of:
- a limit: an edge of the tree, (LIMIT, (child, parent)), the assumption holding where that edge's small parameters
  are small;
- an idealization: (IDEALIZATION, name), a model simpler than the world within one node, with its own small
  parameter where the tree gives one (a source held still, m/M; a point body, size over distance);
- a principle: (PRINCIPLE, what it is), kept by every node up to the root (least action, the dimension of space,
  positive inertia);
- the engine's method: (METHOD, what it is), arithmetic, units, steps and conventions, no claim about nature;
- a fitted law: (FITTED, what it is), a law read from measurements and not derived from the root (restitution,
  friction, drag); FITTED_LAWS lists the registry's fitted laws of every tier.

The tree's own module only.
"""

from physics.theories.tree import CORE, FIELDS, NEWTONIAN, POST_NEWTONIAN, RIGID

TIER = (19, "")  # it places the registries of Tiers 0, 1, 2, 4 and 10 on the tree

LIMIT, IDEALIZATION, PRINCIPLE, METHOD, FITTED = "limit", "idealization", "principle", "method", "fitted"
_SLOW = (LIMIT, (NEWTONIAN, POST_NEWTONIAN))  # v/c and Phi/c^2 small
_CLASSICAL = (LIMIT, (FIELDS, CORE))  # hbar/S small
_RIGID = (LIMIT, (RIGID, NEWTONIAN))  # v/c_s small

PLACES = {
    # Tier 0
    "A0.1": _SLOW,  # one clock: absolute time, (v/c)^2/2
    "A0.2": (PRINCIPLE, "space and time are continua (every node to the root)"),
    "A0.3": (IDEALIZATION, "a closed system: nothing outside the scene acts"),
    "A0.4": _CLASSICAL,  # determinism is the stationary path's; the sum over paths is not deterministic
    "A0.5": (PRINCIPLE, "dimensional homogeneity"),
    "A0.6": (METHOD, "SI units"),
    "A0.7": (METHOD, "binary64 arithmetic"),
    "A0.8": (METHOD, "outward rounding"),
    "A0.9": (METHOD, "agreement by overlapping ranges"),
    "A0.10": (METHOD, "inputs as decimals"),
    "A0.11": (METHOD, "an undecided comparison refused"),
    "A0.12": (METHOD, "quantities never change"),
    "A0.13": (IDEALIZATION, "a point body: its size over the distance it covers"),
    "A0.14": (IDEALIZATION, "no air: the drag over the weight"),
    "A0.15": (METHOD, "an acceleration constant through a step"),
    "A0.16": (METHOD, "forward Euler with its error declared"),
    "A0.17": (METHOD, "a step forward in time"),
    "A0.18": (METHOD, "the closed form as the reference"),
    "A0.19": (METHOD, "resting is not arriving"),
    "A0.20": (METHOD, "one number is one number"),
    "A0.21": (PRINCIPLE, "motion is continuous"),
    "A0.41": (METHOD, "the ampere a base unit"),
    "A0.42": (METHOD, "the kelvin a base unit"),
    "A0.44": (METHOD, "a fixed-point register"),
    "A0.45": (FITTED, "a velocity given by place, v = k x, taken as given"),
    "A0.48": (METHOD, "a bare number only when exact"),
    "A0.49": (METHOD, "one named check for every refusal"),
    "A0.50": (FITTED, "a landing that stays: a perfectly inelastic impact law"),
    # Tier 1
    "A1.1": _SLOW,  # space flat: its curvature of order Phi/c^2
    "A1.2": (PRINCIPLE, "space has three axes (two or one by a scene's choice)"),
    "A1.3": _SLOW,  # Euclid's metric, flat to order Phi/c^2
    "A1.4": (METHOD, "one dimension per vector"),
    "A1.5": (PRINCIPLE, "the axes are independent (superposition)"),
    "A1.6": (METHOD, "products of vectors when needed"),
    "A1.7": (METHOD, "Euler's error axis by axis"),
    "A1.8": (METHOD, "sines and cosines with proven ranges"),
    "A1.9": (METHOD, "angles in radians"),
    "A1.10": (METHOD, "y is up"),
    "A1.11": (METHOD, "vectors never change"),
    "A1.12": (METHOD, "telemetry only grows"),
    "A1.13": _SLOW,  # Galilean addition of velocities, |u + v||u||v|/c^2
    "A1.14": (METHOD, "a scene states its axes"),
    "A1.20": (IDEALIZATION, "a prescribed path: a fully constrained body"),
    "A1.21": (METHOD, "the tangent needs a moving body"),
    "A1.22": (METHOD, "the normal needs a turning path"),
    "A1.23": (METHOD, "the polar split off the pole"),
    "A1.24": (METHOD, "finite differences declare their truncation"),
    "A1.26": (PRINCIPLE, "lengths are Euclid's norm: space is isotropic"),
    "A1.27": (METHOD, "right-handed frames"),
    "A1.28": (METHOD, "a direction needs a vector away from zero"),
    "A1.29": (METHOD, "a matrix of one dimension"),
    "A1.30": (METHOD, "a determinant of a square matrix"),
    "A1.31": (METHOD, "Cholesky on surely positive pivots"),
    "A1.32": (METHOD, "a polygon of kicks models a circle"),
    # Tier 2
    "A2.1": _SLOW,  # mass conserved: energy's mass E/c^2 dropped
    "A2.2": (PRINCIPLE, "inertia is positive: the kinetic term positive definite"),
    "A2.3": (PRINCIPLE, "the second law, the Euler-Lagrange equation of the Newtonian action"),
    "A2.4": (PRINCIPLE, "forces add (superposition)"),
    "A2.5": (METHOD, "a force acts for one step"),
    "A2.6": (PRINCIPLE, "the first law"),
    "A2.7": (PRINCIPLE, "the equivalence of inertial and gravitational mass, exact in general relativity"),
    "A2.8": (PRINCIPLE, "acceleration from the net force"),
    "A2.9": (IDEALIZATION, "a source held still: m/M"),
    "A2.10": (PRINCIPLE, "an inertial frame"),
    # Tier 10
    "A10.1": (PRINCIPLE, "least action: the motion makes S stationary"),
    "A10.2": (METHOD, "derivatives by nested dual numbers"),
    "A10.3": (PRINCIPLE, "the mass matrix positive definite"),
    "A10.4": _RIGID,  # holonomic constraints: rods and tracks rigid
    "A10.5": (PRINCIPLE, "the Hamiltonian as the Legendre transform"),
    # Tier 4 (decision A6.5)
    "A4.1": _SLOW,  # p = m v: the relativistic momentum's limit, (v/c)^2/2
    "A4.2": (PRINCIPLE, "an impulse is the change of momentum"),
    "A4.3": (PRINCIPLE, "Noether: translation symmetry keeps the total momentum"),
    "A4.4": (IDEALIZATION, "a rigid sphere: a radius says only whether two bodies touch"),
    "A4.5": _RIGID,  # an instant impact: the contact time over the step, the rigid body's v/c_s
    "A4.6": (FITTED, "restitution one, Newton's law of impact; also the limit of a stiff repulsion"),
    "A4.7": (FITTED, "restitution zero, Newton's law of impact: the bodies stick"),
    "A4.13": (IDEALIZATION, "a rocket's mass shed in parcels at the exhaust velocity"),
    "A4.14": (IDEALIZATION, "a stage dropped at one place and one velocity"),
    "A10.6": (PRINCIPLE, "Noether: a symmetry of L keeps a quantity"),
    "A10.7": (METHOD, "a symplectic step checked"),
    "A10.8": (METHOD, "Krawczyk's test for an implicit step"),
    "A10.9": (METHOD, "Stormer-Verlet for a separable H"),
    "A10.10": (METHOD, "truncation by Richardson's rule"),
    "A10.11": (METHOD, "twins and the horizon read from runs"),
    "A10.12": (METHOD, "turning coordinates a choice"),
    "A10.13": (METHOD, "a bracket holding zero is evidence"),
    "A10.14": (METHOD, "a section's crossing within its window"),
    "A10.15": _SLOW,  # interactions at once: retardation enters at first post-Newtonian order
    "A10.16": (PRINCIPLE, "the inverse square of three axes (Gauss's law); other powers another universe"),
    "A10.30": (METHOD, "a field on a grid of equal cells, uniform across a reduced section"),
    "A10.31": (METHOD, "a field's initial value and rate given as expressions of place"),
    "A10.32": (METHOD, "a first-order local density discretized with forward differences"),
    "A10.33": (METHOD, "field-body coupling by quadratic B-spline weights sharing one discrete action"),
    "A10.34": (METHOD, "implicit midpoint step solved by fixed-point sweeps"),
    "A10.35": (METHOD, "leapfrog step inside its linear stability limit"),
    "A10.36": (METHOD, "a spectrum estimated from the windowed Fourier transform of the autocorrelation"),
    "A10.37": (METHOD, "a field equation discretized by second-order central differences"),
    "A10.38": (METHOD, "method-of-lines step inside its von Neumann stability region"),
    "A10.39": (METHOD, "a Euclidean action sampled by seeded single-node Metropolis updates"),
    "A10.40": (METHOD, "an ensemble estimate with Sokal-window autocorrelation error"),
    "A10.41": (METHOD, "rate and algebraic equations stepped by Radau IIA and damped Newton"),
    "A10.42": (METHOD, "an equilibrium system integrated to its end or the first zero of until"),
    "A10.43": (PRINCIPLE, "a stationary least value is a minimum (positive-definite Hessian)"),
    "A10.44": (METHOD, "a lattice gauge field sampled from its plaquette action on a periodic grid"),
    "A10.45": (METHOD, "an integral inside a law by adaptive Gauss-Kronrod quadrature"),
    "A10.46": (METHOD, "a sum over whole numbers by direct summation with geometric tail estimate"),
}

FITTED_LAWS = {
    "A0.45": "v = k x, a rate taken as given",
    "A0.50": "a landing that stays, restitution zero",
    "A4.6": "restitution one, Newton's law of impact",
    "A4.7": "restitution zero, Newton's law of impact",
    "A7.6": "restitution, a coefficient read from the bounce",
    "A7.23": "a restitution falling with the impact speed, fitted",
    "A8.1": "Coulomb's friction at a point",
    "A8.3": "friction's coefficients, measured per pair of surfaces",
    "A8.24": "static friction growing with the time at rest, fitted",
    "A9.27": "air drag as the square of the speed, its coefficient measured",
}
NOT_DERIVED = "not derived from the root"


def place(assumption_id):
    """(kind, target) of a registry id, or None for an id outside the mapped tiers."""
    return PLACES.get(assumption_id)
