"""Sequential impulses: what touching bodies do to each other (A7.5 to A7.11).

The points of every island of bodies in contact are solved one after another, ten
passes a step, each point's total impulse kept at zero or above. The solve runs on
nominal values; declared.py then gives the ranges the result carries. Derivation:
docs/tier_notes/tier7.md, "Several points at once".

An island is a set of moving bodies joined by contacts. One impulse at a point changes the
closing speed at every other point of the island, so the points are solved in turn and
repeated until the changes are small. The order of a solve is `resolve` (the entry point),
then `islands`, `_solve_island` and the helpers it calls: `_points`, `_passes`, `_settle`.
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    SECOND,
    Quantity,
    require,
)
from engine.tier1_vectors.vector import Vector
from engine.tier3_energy import energy
from engine.tier4_momentum import momentum
from engine.tier4_momentum.collisions import PAIR, checked_reaction
from engine.tier4_momentum.units import NEWTON_SECOND
from engine.tier6_rotation.units import RADIAN_PER_SECOND
from engine.tier7_collision import declared
from engine.tier7_collision.impulse import (
    ONE_LINE,
    OURS,
    checked_restitution,
    impulse,
    inverse_effective_mass,
    inverse_inertia,
    inverse_mass,
    lever_arm,
    square,
)
from engine.tier7_collision.narrow import TOUCHING
from engine.tier7_collision.restitution import restitution_at
from engine.tier7_collision.rounding import mul_up, nominal, sum_up
from engine.tier7_collision.static import StaticBody

ITERATIONS = 10  # passes over the points a step, as in box2d-lite's sample (A7.7)
# Why an island's ranges are an estimate (A7.9, A7.10). Each reason is named in its record.
CLOSING = "whether a point closes"
SEVERAL = "several points, solved one after another"
BEGUN_BEFORE = "the pair may have touched at the step before"


class Point:
    """One contact point as the solver holds it.

    a, b: the bodies' indices. manifold, index: the point's place. e: the restitution.
    within: the range e may take (A7.6). line: the offset s of a's push's line, b's at -s,
    or None where both act on one line (A7.5).
    reaction: λ, the impulse body a takes as a multiple of b's, a plain number: 1 in our
    universe, and 1 at a static body, which takes no impulse (A4.3). k_a: a's own part of k,
    1/m_a + (r_a x n)^2 / I_a, between two moving bodies; None where one is static.
    normal, r_a, r_b, rn_a, rn_b, k: the nominal geometry.
    u0, target: the closing speed before, and its target.
    impulse: the total impulse. after: the closing speed after.
    residual: what the closing speed still lacks.
    """

    __slots__ = (
        "a", "b", "manifold", "index", "e", "within", "line", "reaction", "k_a", "normal", "r_a", "r_b",
        "rn_a", "rn_b", "k",
        "u0", "target", "impulse", "after", "residual",
    )  # fmt: skip

    @property
    def position(self):
        """The point's place, from its manifold."""
        return self.manifold.points[self.index].position

    @property
    def depth(self):
        """How far the outlines overlap at the point, from its manifold."""
        return self.manifold.points[self.index].depth


class Resolution:
    """What a solve did, held until it is applied.

    velocities: body index -> (v, omega) after, ranges declared.
    widening: body index -> (lengths, angle) its place and angle widen by.
    points: in the order solved.
    islands: one dict per island: its bodies, whether proven and why not, and its totals
    before and after on the solver's run.
    """

    def __init__(self):
        """An empty resolution, filled by the solve of each island."""
        self.velocities = {}
        self.widening = {}
        self.points = []
        self.islands = []

    def apply(self, bodies):
        """Set each body's velocity and spin, and widen its place and angle (A7.9, A7.10).

        No place moves: a penetration is left as it is (A7.11).
        """
        for i, (v, omega) in self.velocities.items():
            body = bodies[i]
            body.v, body.omega = v, omega
            dx, dtheta = self.widening[i]
            body.x = body.x.widened_by(dx)  # A7.11: the place keeps its value
            body.orientation = body.orientation.widened_by(dtheta)


def resolve(bodies, manifolds, dt, rates, fresh, iterations=ITERATIONS, within=OURS, bent="",
            line=ONE_LINE, reaction=PAIR):  # fmt: skip
    """Solve every contact by sequential impulses, returning a Resolution (A7.5 to A7.10).

    bodies: the rigid and static bodies, by index
    manifolds: (i, j, Manifold, e) for each touching pair, e its restitution
    rates: (a, alpha) for each body through the step just taken, for the lag
    fresh: for each manifold, whether its pair was surely apart at the step before
    within, bent: the range e may take, and the words naming a universe's bend of it (A7.6)
    line: the offset s of the pushes' lines in a universe that bends A7.5, or None (A7.5)
    reaction: λ, the impulse body a takes as a multiple of b's between two moving bodies; 1,
    the pair, in our universe (A4.3)
    """
    require(dt, SECOND, "a time step dt")
    reaction = checked_reaction(reaction)  # A4.3: λ within 0 and 2, as the universe has it
    if not isinstance(iterations, int) or isinstance(iterations, bool) or iterations < 1:  # A7.7
        raise ValueError("the solver makes a whole number of passes, at least one (A7.7)")
    found = Resolution()
    for island in islands(bodies, manifolds):
        _solve_island(
            found, bodies, [manifolds[k] for k in island], [fresh[k] for k in island], dt, rates,
            iterations, (within, bent, line), reaction,
        )  # fmt: skip
    return found


def islands(bodies, manifolds):
    """The manifolds grouped by the moving bodies they join (A7.8).

    A static body joins nothing, since no impulse moves it.
    """
    parent = list(range(len(bodies)))  # union-find: each body points toward its island's root

    def root(i):
        """The root body of body i's island, shortening the path as it goes."""
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i, j, _, _ in manifolds:
        if not isinstance(bodies[i], StaticBody) and not isinstance(bodies[j], StaticBody):  # A7.8
            parent[root(i)] = root(j)
    groups = {}
    for k, (i, j, _, _) in enumerate(manifolds):
        moving = i if not isinstance(bodies[i], StaticBody) else j
        groups.setdefault(root(moving), []).append(k)
    return list(groups.values())


def _solve_island(found, bodies, manifolds, fresh, dt, rates, iterations, rule, reaction=PAIR):
    """Solve one island and add its velocities and its record to `found` (A7.7).

    Its steps: the points, the passes, the settled residuals, then the declared ranges. The
    ranges are proven for one point whose pair surely began apart, and estimated otherwise.
    rule: (within, bent, line), the range e may take and the words naming its bend (A7.6), and
    the pushes' lines (A7.5)
    reaction: λ, as the universe has it (A4.3)
    """
    moving = sorted(
        {k for i, j, _, _ in manifolds for k in (i, j) if not isinstance(bodies[k], StaticBody)}
    )
    state = _island_state(bodies, moving)
    points, undecided = _points(bodies, manifolds, state, *rule, reaction=reaction)
    before = _totals(bodies, moving, state)
    pattern = _passes(points, state, iterations)
    _settle(points, state)
    reasons = ([SEVERAL] if len(points) > 1 else []) + ([] if all(fresh) else [BEGUN_BEFORE])
    reasons += undecided
    proven = not reasons
    dofs = declared.dofs(bodies, moving)
    if proven:
        widths, reach = declared.proven(points[0], dofs, bodies, state, rates, dt)
    else:
        widths, reach = declared.estimated(points, pattern, dofs, bodies, state, rates, dt)
    for i, spread in enumerate(declared.reaction_spread(points, dofs, reaction)):  # A4.3
        widths[i], reach[i] = sum_up([widths[i], spread]), sum_up([reach[i], spread])
    _record_velocities(found, bodies, moving, dofs, state, widths, reach, dt)
    found.points += points
    found.islands.append(
        {
            "bodies": moving,
            "manifolds": [(i, j) for i, j, _, _ in manifolds],
            "proven": proven,
            "reasons": reasons,
            "undecided": undecided,
            "before": before,
            "after": _totals(bodies, moving, state),
            "static": any(isinstance(bodies[k], StaticBody) for i, j, _, _ in manifolds
                          for k in (i, j)),
            "points": len(points),
        }  # fmt: skip
    )


def _island_state(bodies, moving):
    """body index -> [v, omega, 1/m, 1/I], the nominal values the solve works on."""
    return {
        k: [bodies[k].v.nominal(), nominal(bodies[k].omega), inverse_mass(bodies[k]),
            inverse_inertia(bodies[k])]
        for k in moving
    }  # fmt: skip


def _settle(points, state):
    """Each point's closing speed after the passes, and its residual against the target."""
    for point in points:
        point.after = closing_speed(state, point)
        gap = point.after - point.target
        point.residual = gap if point.impulse.value > 0.0 else _below(gap)


def _points(bodies, manifolds, state, within=OURS, bent="", line=ONE_LINE, reaction=PAIR):
    """Every point of the island on the nominal geometry, as a list, with the open questions.

    Each point holds its closing speed before, u0, and its target, -e u0 where it approaches
    and zero where it separates (A7.6). The questions are what the ranges leave undecided.
    Between two moving bodies body a takes λ times b's impulse, the universe's reaction (A4.3).
    """
    points, undecided = [], []
    for i, j, manifold, e in manifolds:
        checked_restitution(e, within, bent)  # A7.6, within the universe's range
        undecided += [reason for reason in manifold.undecided if reason not in undecided]
        n = manifold.normal.nominal()
        for index, contact_point in enumerate(manifold.points):
            point = Point()
            point.a, point.b, point.manifold, point.index = i, j, manifold, index
            point.within, point.line = within, line
            static = isinstance(bodies[i], StaticBody) or isinstance(bodies[j], StaticBody)
            point.reaction = 1.0 if static else nominal(reaction).value  # A4.3, as bent
            p = contact_point.position.nominal()
            point.normal = n
            point.r_a, point.r_b = p - bodies[i].x.nominal(), p - bodies[j].x.nominal()
            point.rn_a = lever_arm(bodies[i], point.r_a, n, line)  # A7.5, as the universe has it
            point.rn_b = lever_arm(bodies[j], point.r_b, n, opposite(line))
            point.k = inverse_effective_mass(
                bodies[i], bodies[j], point.rn_a, point.rn_b, point.reaction
            )  # A4.3: a's share λ times
            point.k_a = (
                None
                if static
                else (inverse_mass(bodies[i]) + inverse_inertia(bodies[i]) * square(point.rn_a))
            )  # A4.3: a's part, for λ's range
            point.u0 = closing_speed(state, point)
            point.e = restitution_at(e, point.u0)  # A7.23: e read at this impact's normal speed
            approaching = point.u0.value < 0.0  # A7.6: a separating point gets no impulse
            target = -nominal(point.e) * point.u0 if approaching else 0.0 * point.u0.dimension
            point.target = target
            point.impulse = 0.0 * NEWTON_SECOND
            points.append(point)
            if CLOSING not in undecided and _closing_undecided(bodies, point):  # A7.6
                undecided.append(CLOSING)
    return points, undecided


def opposite(line):
    """b's push's line: the offset -s, so that the two lines lie apart by 2 s (A7.5)."""
    return line if line is ONE_LINE else -line


def _passes(points, state, iterations):
    """The passes over the points of an island (A7.6, A7.7).

    Each update brings one point's closing speed to its target by the change
    (target - u) / K in its impulse. The point's total impulse is kept at zero or above, so a
    contact never pulls. Returns each update's point and whether its total was clamped at
    zero, for the declared error's replay.
    """
    pattern = []
    for _ in range(iterations):
        for k, point in enumerate(points):
            change = (point.target - closing_speed(state, point)) / point.k
            total = point.impulse + change
            clamped = total.value < 0.0  # A7.6: the total impulse never pulls
            if clamped:
                change, point.impulse = -point.impulse, 0.0 * NEWTON_SECOND
            else:
                point.impulse = total
            pattern.append((k, clamped))
            apply_impulse(state, point, change)
    return pattern


def _record_velocities(found, bodies, moving, dofs, state, widths, reach, dt):
    """Each moving body's velocity and spin after, widened by the declared widths (A7.10).

    The widening of its place and angle is the reach times dt, rounded up.
    """
    for k in moving:
        v, omega = state[k][0], state[k][1]
        at = [index for index, d in enumerate(dofs) if d[0] == k]
        speed = v.dimension
        found.velocities[k] = (
            v.widened_by(Vector(*(Quantity(widths[i], speed) for i in at[:2]))),
            omega.widened_by(Quantity(widths[at[2]], RADIAN_PER_SECOND)),
        )
        found.widening[k] = (
            Vector(*(Quantity(mul_up(reach[i], dt.upper), METRE) for i in at[:2])),
            Quantity(mul_up(reach[at[2]], dt.upper), DIMENSIONLESS),
        )  # A7.10: the motion the change would have made, had it come up to a step sooner


def _closing_undecided(bodies, point):
    """Whether the point's closing speed, on the bodies' ranges, may lie either side of zero.

    Then whether the point closes at all is open, and the island's result is estimated (A7.6).
    """
    total = None
    for k, sign, rn in ((point.b, 1.0, point.rn_b), (point.a, -1.0, point.rn_a)):
        if isinstance(bodies[k], StaticBody):
            continue
        part = sign * (point.normal.dot(bodies[k].v) + rn * bodies[k].omega)
        total = part if total is None else total + part
    return total.lower <= 0.0 <= total.upper  # A7.6


def _below(gap):
    """min(gap, 0): how far a point with no impulse is left approaching."""
    return gap if gap.value < 0.0 else 0.0 * gap.dimension


def closing_speed(state, point):
    """The closing speed at the point; a static body adds nothing.

        u = n . v_b + (r_b x n) omega_b - n . v_a - (r_a x n) omega_a

    (A7.5)
    """
    total = None
    for k, sign, rn in ((point.b, 1.0, point.rn_b), (point.a, -1.0, point.rn_a)):
        if k not in state:
            continue
        v, omega = state[k][0], state[k][1]
        part = sign * (point.normal.dot(v) + rn * omega)
        total = part if total is None else total + part
    return total


def apply_impulse(state, point, change):
    """Apply an impulse `change` along n at the point to each body's velocity and spin.

        v += +-change n / m,   omega += +-change (r x n) / I

    The sign is + on body b and -λ on body a (A7.5, A2.18); λ is 1 in our universe (A4.3).
    A static body is not in `state`.
    """
    reaction = point.reaction
    for k, sign, rn in ((point.b, 1.0, point.rn_b), (point.a, -reaction, point.rn_a)):  # A4.3
        if k in state:
            v, omega, im, ii = state[k]
            state[k][0] = v + (sign * change * im) * point.normal
            state[k][1] = omega + sign * rn * change * ii


def _totals(bodies, moving, state):
    """The momentum, the angular momentum about the origin and the kinetic energy of an island.

    Of its moving bodies, on nominal places and the solver's velocities. The record shows them
    before and after, so that a viewer can see what a contact kept and what it took.
    """
    p = l_total = k_total = None
    for k in moving:
        body, (v, omega, _, _) = bodies[k], state[k]
        pk = momentum.of(body.mass, v)
        lk = body.x.nominal().cross(pk) + body.inertia * omega
        kk = energy.kinetic(body.mass, v) + 0.5 * body.inertia * omega * omega
        p = pk if p is None else p + pk
        l_total = lk if l_total is None else l_total + lk
        k_total = kk if k_total is None else k_total + kk
    return {"momentum": p, "angular momentum": l_total, "kinetic energy": k_total}


__all__ = ["ITERATIONS", "TOUCHING", "Resolution", "resolve", "impulse", "checked_restitution"]
