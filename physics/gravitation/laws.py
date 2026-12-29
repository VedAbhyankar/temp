"""Bodies whose forces depend on where they all are, stepped together (A5.5, A5.6).

A World holds bodies and a Law that gives every acceleration from all their places at
once. It steps them by explicit Euler, symplectic Euler or velocity Verlet, and declares
each step's error in the ranges:

- the truncation, proven under a uniform field and estimated elsewhere from runs at half and
  a quarter of the step, Richardson's table to its second column;
- whether that estimate can still be trusted, read two ways, and the World flags it from the
  first step either fails (estimate_left): the step's turn h kappa, the step against the time
  over which the motion's expansion in powers of h converges (A5.32); and a run at an eighth
  of the step, which takes the table to its third column, whose remainder may not pass half
  the margin meant to cover it, on a place or a velocity (A5.6);
- how far the true inputs' run can be from the nominal run (sensitivity.py, A5.23 to A5.25).

Energy is read after the steps, and no step uses it.

Derivation: docs/notes/tier_notes/tier5.md, "Three integrators", "What each step leaves out",
"When the estimate fails", "The step's turn" and "The World's error, derived".
"""

TIER = (5, "")  # the tier that introduced this module

import math

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    require,
)
from mathematics.geometry.vector import Vector
from physics.dynamics.closed_form import POSITIVE, checked_signs, checked_vector
from physics.energy import energy
from physics.gravitation import gravity
from mathematics.analysis import sensitivity, slopes
from physics.gravitation.units import G

# name: order p, the power of dt in which the error at a fixed time shrinks (halving dt cuts
# it 2^p times; one step's own error goes as dt^(p + 1))
METHODS = {"explicit euler": 1, "symplectic euler": 1, "velocity verlet": 2}

# The first two powers of h in each integrator's global error, x_h - x = C h^p + D h^q + ...
# (Hairer, Norsett and Wanner, Solving ODEs I, II.8): q = p + 1 for either Euler; velocity
# Verlet is symmetric, its expansion in even powers alone, so q = p + 2.
EXPANSION = {"explicit euler": (1, 2), "symplectic euler": (1, 2), "velocity verlet": (2, 4)}

# The third power, r in x_h - x = C h^p + D h^q + E h^r + ...: p + 2 for either Euler, p + 4
# for Verlet's even expansion. It takes the table to its third column (A5.6).
THIRD = {"explicit euler": 3, "symplectic euler": 3, "velocity verlet": 6}

# A5.6: the share of the margin |T1(h) - T2| that the remainder the third column estimates,
# |T2 - T3|, may reach before the World's estimate is no longer trusted. Near the escapes the
# third column reads the remainder short by a factor of 1.81 to 2.07 (docs/notes/tier_notes/tier5.md,
# "When the estimate fails"); a half covers a factor of 2, and the widest sits a little past it.
REMAINDER_SHARE = 0.5

# A5.32: the largest turn h kappa a step may take, the step allowed only while h kappa is
# strictly under it. tools/figures_cli/turn_radius.py proves kappa rho >= 0.7591 by interval arithmetic,
# outward rounded, over every ellipse and place it serves (rho the time to the nearest
# collision in complex time); half of it is 0.37955, and 0.379 sits 0.00055 under it, so a step
# with h kappa < 0.379 has h < rho / 2 strictly, a margin of 1.4e-3 of the step, far above the
# rounding of h kappa (docs/notes/tier_notes/tier5.md, "The step's turn").
TURN_LIMIT = 0.379

# A5.32: the corner of near-radial orbits near their collision that the proof leaves out
# (e > 1 - 1e-8, E < 0.001) lies inside the corner the World flags, with margins of 1e-8 in e
# and 0.001 in E, far above the rounding of either; a parabola (1/a = 0) is flagged too. Every
# hyperbola, e >= 1 at every place, is proven (tools/figures_cli/turn_radius.py, prove_hyperbolas).
# A flagged orbit runs on, its ranges declared untrusted from that step (World.left_by).
UNPROVEN_ECCENTRICITY = 1.0 - 2e-8
UNPROVEN_ANOMALY = 0.002

# A5.6: a third column under 2^-40 of a place's or velocity's length is the runs' rounding alone
# (the share below which a range rides in the rounding, A5.23).
ROUNDING_SHARE = 2.0**-40


class Law:
    """What pulls the bodies: their accelerations and potential energy from their positions.

    uniform: the accelerations do not depend on the positions.
    accelerations(masses, positions, given): given, {id(number): stand-in}, replaces the
    parameters it names, such as a dual a World seeds (A5.23).
    parameters(): the measured numbers the accelerations are made of, each a candidate
    seed; a number left out is carried in each step's radius (A5.25).
    """

    def __init__(self, accelerations, potential_energy, uniform, parameters=None):
        """The functions and the flag the class describes, held as attributes."""
        self.accelerations, self.potential_energy, self.uniform = (
            accelerations,
            potential_energy,
            uniform,
        )
        self.parameters = parameters or list


def uniform_field(field, signs=POSITIVE):
    """The Law of a uniform acceleration field `field`: every body's acceleration g (A5.21).

    U = -m g . x,   zero at the origin
    signs: the signs a mass may take, as the universe has A2.2.
    """
    signs = checked_signs(signs)  # A2.2, as the universe has it

    def accelerations(masses, positions, given=None):
        g = stand_in(field, given)
        return [g for _ in positions]

    def potential_energy(masses, positions):
        origin = Vector.zero(field.axes, METRE)
        return _sum(
            energy.potential(m, field, x, origin, signs) for m, x in zip(masses, positions)
        )  # A2.2, as the universe has it

    return Law(accelerations, potential_energy, uniform=True,
               parameters=lambda: list(field.components))  # fmt: skip


def fixed_masses(sources, signs=POSITIVE):
    """The Law of fixed masses that pull the bodies and are pulled by none: [(mass, position)].

    a = sum over the sources of -G M d / |d|^3, d = x - the source's place (A5.3). The bodies
    pull no one, so the sources feel no reaction.
    signs: the signs a mass may take, as the universe has A2.2.
    """
    signs = checked_signs(signs)  # A2.2, as the universe has it

    def accelerations(masses, positions, given=None):
        constant = stand_in(G, given)
        pulling = [(stand_in(m, given), stand_in(at, given)) for m, at in sources]
        return [
            _sum(gravity.acceleration(m, at, x, constant, signs) for m, at in pulling)
            for x in positions
        ]  # A2.2, as the universe has it

    def potential_energy(masses, positions):
        return _sum(
            gravity.potential_energy(m, x, big, at, signs)
            for m, x in zip(masses, positions)
            for big, at in sources
        )  # A2.2, as the universe has it

    def parameters():
        return [G] + [m for m, _ in sources] + [c for _, at in sources for c in at]

    return Law(accelerations, potential_energy, uniform=False, parameters=parameters)


def mutual_gravitation(signs=POSITIVE):
    """The Law of bodies that pull one another, each pair equal and opposite (A5.3).

    The acceleration of body i is the sum over the others of -G m_j d / |d|^3, d = x_i - x_j,
    each taken from where the others are at that moment (A5.1). The potential energy sums -G m_i m_j / r over
    every pair once.
    signs: the signs a mass may take, as the universe has A2.2.
    """
    signs = checked_signs(signs)  # A2.2, as the universe has it

    def accelerations(masses, positions, given=None):
        constant = stand_in(G, given)
        return [
            _sum(
                gravity.acceleration(masses[j], positions[j], x, constant, signs)
                for j in range(len(positions))
                if j != i
            )
            for i, x in enumerate(positions)
        ]  # A2.2, as the universe has it

    def potential_energy(masses, positions):
        n = len(positions)
        return _sum(
            gravity.potential_energy(masses[i], positions[i], masses[j], positions[j], signs)
            for i in range(n)
            for j in range(i + 1, n)
        )  # A2.2, as the universe has it

    return Law(accelerations, potential_energy, uniform=False, parameters=lambda: [G])


def _signs(body):
    """The signs its mass may take, as its universe has A2.2; "positive" for a body without."""
    return getattr(body, "signs", POSITIVE)  # A2.2, as the body's universe has it


def stand_in(value, given):
    """`value`, a quantity or a vector, with each number `given` names replaced (A5.23).

    given: {id(number): stand-in}.
    """
    if not given:
        return value
    if isinstance(value, Vector):
        if not any(id(c) in given for c in value.components):
            return value
        return Vector(*(given.get(id(c), c) for c in value.components))
    return given.get(id(value), value)


def _slopes_and_pulls(law, masses, places, given=None):
    """The slope matrix J of the law at `places` (the bodies at rest) and the accelerations
    there: the two readings pull_rate and unproven_orbit take at a step's start, computed once
    for both (A5.32)."""
    nd = len(places) * places[0].axes
    slope = slopes.slopes(law, masses, places, [0.0] * nd, given=given).A
    weights = [stand_in(m, given) for m in masses]
    return slope, law.accelerations(weights, places, given)


def _block(slope, d, i, j):
    """J_ij, the slopes of body i's acceleration along body j's coordinates, as rows."""
    return [[slope[i * d + r][j * d + c] for c in range(d)] for r in range(d)]


def _times(block, u):
    """The block times the column u."""
    return [sum(row[c] * u[c] for c in range(len(u))) for row in block]


def pair_pull(block, d):
    """a_ij, the pull of body j alone on body i, from J_ij = da_i/dx_j and d = x_i - x_j (A5.32).

    For a central pull of size k / r^p along d, J_ij has d as an eigenvector with eigenvalue
    lambda_par = -p lambda_perp and every direction across d with lambda_perp = k / r^(p + 1),
    so a_ij = -lambda_perp d, with lambda_perp = (trace J_ij - lambda_par) / (axes - 1). In one
    axis the inverse square's Euler relation, J_ij d = 2 a_ij, gives it (A5.3).
    Derivation: docs/notes/tier_notes/tier5.md, "The step's turn".
    """
    axes, dd = len(d), sum(c * c for c in d)
    if dd == 0.0:
        return [0.0] * axes
    along = _times(block, d)
    if axes == 1:
        return [0.5 * along[0]]  # A5.3: the inverse square's degree, -2
    parallel = sum(p * c for p, c in zip(along, d)) / dd
    across = (sum(block[k][k] for k in range(axes)) - parallel) / (axes - 1)
    return [-across * c for c in d]


def pull_rate(law, masses, places, velocities, given=None, known=None):
    """kappa, in 1/s: how fast the pull changes on bodies at `places` moving at `velocities`.

        kappa = max( sqrt(|J|_F / 2),
                     the largest over the bodies of |(J v)_i| / (the sum of the sizes of a_i's parts),
                     the largest over the pairs of |J_ij (v_i - v_j)| / |a_ij| )

    J = da/dx, every acceleration's slope along every coordinate, and |J|_F its Frobenius norm.
    a_ij is the pull of body j alone on body i (pair_pull) and a_i's parts are these and the
    rest, the pull of what is not a body of the World. Under one point mass M at distance r the
    first is at least sqrt(G M / r^3) and the second at least |v| / r; for a pair pulling by the
    inverse square the third is sqrt(u^2 + 3 u_r^2) / r of the pair's relative motion, the
    crossing rate of the two-body orbit the proof covers. Pulls that cancel on a body (the
    Earth between two probes) leave its own term finite (A5.32).
    Derivation: docs/notes/tier_notes/tier5.md, "The step's turn" (A5.32).
    known: _slopes_and_pulls at these places, when the caller has it already.
    """
    d, n = places[0].axes, len(places)
    slope, accelerations = _slopes_and_pulls(law, masses, places, given) if known is None else known
    pulls = [[c.value for c in a] for a in accelerations]
    xs = [[c.value for c in x] for x in places]
    speeds = [[c.value for c in w] for w in velocities]
    flat = [c for w in speeds for c in w]
    frequency = math.sqrt(math.sqrt(sum(s * s for row in slope for s in row)) / 2.0)
    crossing = 0.0
    for i in range(n):
        turning = math.hypot(*_times([slope[i * d + r] for r in range(d)], flat))
        rest, parts = list(pulls[i]), 0.0
        for j in range(n):
            block = _block(slope, d, i, j)
            if j == i or not any(any(row) for row in block):
                continue  # body j does not pull body i
            between = [p - q for p, q in zip(xs[i], xs[j])]
            pair = pair_pull(block, between)
            size = math.hypot(*pair)
            rest = [p - q for p, q in zip(rest, pair)]
            parts += size
            relative = [p - q for p, q in zip(speeds[i], speeds[j])]
            change = math.hypot(*_times(block, relative))
            if change > 0.0:  # A5.32: the pair's own crossing rate, its two-body orbit's
                crossing = max(crossing, change / size if size > 0.0 else math.inf)
        parts += math.hypot(*rest)
        if turning > 0.0:  # a pull that does not change along the path sets no rate
            crossing = max(crossing, turning / parts if parts > 0.0 else math.inf)
    return max(frequency, crossing)


def unproven_orbit(law, masses, places, velocities, given=None, known=None):
    """The first body whose orbit lies outside those the turn's bound is proven on, as text,
    or None (A5.32).

    The bound is proven for one body about one point mass held still. A body whose pull does
    not change with any other body's place (its slopes on the others are zero) is read as such:
    from its pull a and the slopes' block J_ii = (G M / r^3)(3 r_hat r_hat - I), whose
    Frobenius norm is sqrt(d + 3) G M / r^3 in d axes, the distance r = sqrt(d + 3) |a| / |J_ii|_F,
    G M = |a| r^2 and the place r_hat r, r_hat = -a / |a|. With 1 / a = 2 / r - v^2 / (G M)
    (vis-viva), e^2 = 1 - (|x|^2 |v|^2 - (x . v)^2) / (G M a) and cos E = (1 - r / a) / e, a
    near-radial ellipse near its collision (e > UNPROVEN_ECCENTRICITY, E < UNPROVEN_ANOMALY) and
    a parabola (1 / a = 0) are named, and the World flags them; the run goes on. A hyperbola
    (1 / a < 0), radial ones included, is proven at every place (tools/figures_cli/turn_radius.py,
    prove_hyperbolas). A body pulled by other bodies of the World is read by the
    assumption alone: the nearest mass sets the radius.
    Derivation: docs/notes/tier_notes/tier5.md, "The step's turn".
    known: _slopes_and_pulls at these places, when the caller has it already.
    """
    d, nd = places[0].axes, len(places) * places[0].axes
    slope, accelerations = _slopes_and_pulls(law, masses, places, given) if known is None else known
    pulls = [[c.value for c in a] for a in accelerations]
    for i in range(len(places)):
        own = range(i * d, (i + 1) * d)
        if any(slope[r][c] != 0.0 for r in own for c in range(nd) if c not in own):
            continue  # pulled by other bodies: the assumption's (nearest mass) case
        block = math.sqrt(sum(slope[r][c] ** 2 for r in own for c in own))
        pull = math.hypot(*pulls[i])
        if block == 0.0 or pull == 0.0:
            continue  # no pull that changes with place: nothing turns
        r = math.sqrt(d + 3.0) * pull / block
        gm = pull * r * r
        x = [-r * p / pull for p in pulls[i]]
        v = [c.value for c in velocities[i]]
        vv, xv = sum(c * c for c in v), sum(p * c for p, c in zip(x, v))
        inverse_a = 2.0 / r - vv / gm
        if inverse_a == 0.0:  # A5.32: a parabola, between the proof's ellipses and hyperbolas
            return f"body {i}: a parabola (1/a = 0), outside the proof"
        if inverse_a < 0.0:  # A5.32: a hyperbola, e >= 1, proven at every place
            continue
        e = math.sqrt(max(0.0, 1.0 - (r * r * vv - xv * xv) * inverse_a / gm))
        if e > UNPROVEN_ECCENTRICITY and (1.0 - r * inverse_a) / e > math.cos(UNPROVEN_ANOMALY):
            return f"body {i}: e = {e:.10g} within {UNPROVEN_ANOMALY} rad of its collision"  # A5.32
    return None




def _sum(terms):
    """The sum of `terms`, begun from the first so that no bare zero joins a quantity."""
    total = None
    for term in terms:
        total = term if total is None else total + term
    return total


__all__ = [
    "EXPANSION",
    "METHODS",
    "REMAINDER_SHARE",
    "THIRD",
    "TURN_LIMIT",
    "Law",
    "checked_vector",
    "pull_rate",
    "pair_pull",
]
