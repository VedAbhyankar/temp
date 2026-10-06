"""Sequential impulses: what touching bodies do to each other (A7.5 to A7.11).

The impulse at one point. At a contact point p, with the unit normal n pointing
from body a to body b, each body's material at p moves at v + omega r_perp, where
r = p - x is the point's offset from the body's centre and r_perp = (-r_y, r_x)
is r turned a quarter turn. The closing speed is the part of the difference of
the two along n,

    u = n . (v_b + omega_b r_b_perp - v_a - omega_a r_a_perp)
      = n . v_b + (r_b x n) omega_b - n . v_a - (r_a x n) omega_a,

below zero while the points approach (n . r_perp = r x n). An impulse j n on b
and -j n on a, at p, changes v_b by j n / m_b and omega_b by j (r_b x n) / I_b,
and v_a and omega_a by the opposite amounts with a's mass and moment of inertia
(A7.5). Each change moves u, and together they move it by j K, with

    K = 1/m_a + 1/m_b + (r_a x n)^2 / I_a + (r_b x n)^2 / I_b.

Restitution asks that the closing speed after be -e times the one before, u' =
-e u (A7.6), so j K = -(1 + e) u:

    j = -(1 + e) u / (1/m_a + 1/m_b + (r_a x n)^2 / I_a + (r_b x n)^2 / I_b).

A static body has 1/m = 1/I = 0 and drops out of K (A7.8). A contact only
pushes, so j is never below zero, and a point already separating gets nothing.

Several points. A box flat on a floor touches at two points, a stack at six, and
each point's impulse changes the closing speed at the others. The solver takes
the points one after another, each time applying the impulse that brings that
point's closing speed to its target, -e times its closing speed before the
solve, keeping each point's total impulse P at zero or above (box2d-lite's
accumulated impulse): dj = (b - u) / K, P <- max(P + dj, 0), and only the change
of P is applied. Ten passes over the points a step (box2d-lite's count), with no
memory from the step before (A7.7). What each point's closing speed still lacks
of its target after the passes is its residual, measured.

The ranges. The solver works on the bodies' nominal velocities and the
contact's nominal geometry, every rounding counted, as an integrator's own run
(A7.9). It then declares what it leaves out (A7.9, A7.10), in the island's
velocities w (each moving body's v_x, v_y and omega), whose closing speed at a
point is u = c . w:

- the ranges the velocities had before the contact, carried through the solve;
- the lag: the contact was found at the end of the step, and began on the run
  up to a step earlier, in a state that differs from the state at the end by the
  motion of one step: each velocity by |a| dt, each spin by |alpha| dt, the
  normal by how far it can turn, each offset by how far the point can move;
- an uncertain e;
- with several points, each point's residual.

For one point whose pair was surely apart at the end of the step before, whose
touching, closing and faces the ranges decide, the bound is proven. The solve is
then the map f(w) = w + (h(u) - u) d, with d = M^-1 c^T / K (so c . d = 1) and
h(u) = u for a separating point, -e u for an approaching one. h is piecewise
linear with slopes 1 and -e, so f(w) - f(w0) = delta - lambda (c . delta) d with
delta = w - w0 and lambda between 0 and 1 + e, and each component is largest at
an end of that interval: |delta_i|, or |(S delta)_i| with S = I - (1 + e) d c^T.
The true velocity after differs from the run's by three parts: S (or the
identity) on the ranges before, worked over every geometry the step allows;
(1 + e) |d_i| sum_j |c_j| |a_j| dt, the change of the state over the lag; and the
spread of the impulse's effect over the geometries the step allows. Each place
and angle is widened by the size of the change of velocity times the step: the
motion the contact's change would have made, had it come up to a step sooner.
Otherwise the bound is estimated: S is found by replaying the passes on a unit
change of each velocity, the derivative of the solve along its own run, each
point's lag is worked as though it were alone, and each point's residual adds
the change of velocity it would take to close it.

The penetration is left as it is: the impulses change velocities only (A7.11).
"""

import math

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
from engine.tier4_momentum.units import NEWTON_SECOND
from engine.tier6_rotation.shapes import Disc
from engine.tier6_rotation.units import RADIAN_PER_SECOND
from engine.tier7_collision.narrow import TOUCHING
from engine.tier7_collision.static import StaticBody

ITERATIONS = 10  # passes over the points a step, as in box2d-lite's sample (A7.7)
CLOSING = "whether a point closes"
SEVERAL = "several points, solved one after another"
BEGUN_BEFORE = "the pair may have touched at the step before"


def inverse_mass(body):
    """1/m, or zero for a static body (A7.8)."""
    return body.inverse_mass if isinstance(body, StaticBody) else 1.0 / body.mass


def inverse_inertia(body):
    """1/I, or zero for a static body (A7.8)."""
    return body.inverse_inertia if isinstance(body, StaticBody) else 1.0 / body.inertia


def checked_restitution(e):
    """A coefficient of restitution: a plain number from 0, sticking, to 1,
    elastic, surely within [0, 1] (A7.6)."""
    require(e, DIMENSIONLESS, "a coefficient of restitution")
    if e.lower < 0.0 or e.upper > 1.0:  # A7.6
        raise ValueError(f"a coefficient of restitution lies within 0 to 1, not {e!r} (A7.6)")
    return e


def impulse(closing, k, e):
    """The impulse at one point, j = (1 + e) max(-u, 0) / K: what turns the closing
    speed u into -e u, or nothing where the point separates (A7.5, A7.6)."""
    checked_restitution(e)
    return (1.0 + e) * _push(closing) / k


def _nominal(q):
    return Quantity(q.value, q.dimension)


def _bound(q):
    """The size a quantity can reach, |q| at the top of its range, as a float."""
    return max(abs(q.lower), abs(q.upper))


def _up(value):
    """A float at or above the exact value a float result of one rounding stands for."""
    return math.nextafter(value, math.inf) if value else 0.0


def _mul_up(*factors):
    """The product of nonnegative floats, rounded up at each multiplication."""
    product = 1.0
    for factor in factors:
        product = _up(product * factor)
    return product


def _sum_up(values):
    """The sum of nonnegative floats, correctly rounded and then raised a step: at or
    above the exact sum."""
    return _up(math.fsum(values))


def _push(u):
    """max(-u, 0): how fast a point closes, or zero where it separates; for a range
    straddling zero, a range from zero to its greatest closing speed (A7.6)."""
    if u.upper <= 0.0:
        return -u
    if u.lower >= 0.0:
        return 0.0 * u.dimension
    top = -u.lower
    return Quantity(0.5 * top, u.dimension, _up(0.5 * top))


def _square(q):
    """q^2, its range never below zero: from the square of the end nearer zero (zero
    where the range holds it) to the square of the farther end."""
    if q.radius == 0.0:
        return q * q
    low, high = q.lower, q.upper
    near = 0.0 if low <= 0.0 <= high else min(abs(low), abs(high))
    far = max(abs(low), abs(high))
    middle = 0.5 * near * near + 0.5 * far * far
    return Quantity(middle, q.dimension * q.dimension, _up(_up(far * far) - middle))


class Point:
    """One contact point as the solver holds it: the bodies a and b (indices), the
    manifold and the point's place in it, the restitution e; on the nominal
    geometry the normal n, the offsets r_a and r_b, r x n for each and K; the
    closing speed before the solve u0, its target, the total impulse P, the closing
    speed after and the residual."""

    __slots__ = (
        "a", "b", "manifold", "index", "e", "normal", "r_a", "r_b", "rn_a", "rn_b", "k",
        "u0", "target", "impulse", "after", "residual",
    )  # fmt: skip

    @property
    def position(self):
        return self.manifold.points[self.index].position

    @property
    def depth(self):
        return self.manifold.points[self.index].depth


class Resolution:
    """What a solve did: for each body that took an impulse, its velocity and spin
    after, with the declared ranges, and how far its place and angle are widened;
    the points, in the order solved; and for each island of bodies in contact,
    whether its ranges are proven or estimated and why, what the ranges left
    undecided, and the momentum, angular momentum and kinetic energy of its moving
    bodies before and after, on the solver's own run."""

    def __init__(self):
        self.velocities = {}  # body index -> (v, omega) after, ranges declared
        self.widening = {}  # body index -> (a vector of lengths, an angle)
        self.points = []  # Point, in the order solved
        self.islands = []  # dicts: bodies, manifolds, proven, reasons, undecided, totals

    def apply(self, bodies):
        """Set each body's velocity and spin, and widen its place and angle (A7.9, A7.10).
        Nothing moves a body's place: a penetration is left as it is (A7.11)."""
        for i, (v, omega) in self.velocities.items():
            body = bodies[i]
            body.v, body.omega = v, omega
            dx, dtheta = self.widening[i]
            body.x = body.x.widened_by(dx)
            body.orientation = body.orientation.widened_by(dtheta)


def resolve(bodies, manifolds, dt, rates, fresh, iterations=ITERATIONS):
    """Solve every contact by sequential impulses (A7.5 to A7.10). `bodies`: the
    rigid and static bodies, by index; `manifolds`: (i, j, Manifold, e) for each
    pair touching, e the pair's restitution; `rates`: for each body, (a, alpha),
    its acceleration and angular acceleration through the step just taken, for the
    lag; `fresh`: for each manifold, whether its pair was surely apart at the end
    of the step before; `dt` the step. Returns a Resolution; nothing is changed
    until it is applied."""
    require(dt, SECOND, "a time step dt")
    if not isinstance(iterations, int) or isinstance(iterations, bool) or iterations < 1:  # A7.7
        raise ValueError("the solver makes a whole number of passes, at least one (A7.7)")
    found = Resolution()
    for island in _islands(bodies, manifolds):
        _solve_island(
            found, bodies, [manifolds[k] for k in island], [fresh[k] for k in island], dt, rates,
            iterations,
        )  # fmt: skip
    return found


def _islands(bodies, manifolds):
    """The manifolds grouped by the moving bodies they join: a static body joins
    nothing, since no impulse moves it (A7.8)."""
    parent = list(range(len(bodies)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i, j, _, _ in manifolds:
        if not isinstance(bodies[i], StaticBody) and not isinstance(bodies[j], StaticBody):
            parent[root(i)] = root(j)
    groups = {}
    for k, (i, j, _, _) in enumerate(manifolds):
        moving = i if not isinstance(bodies[i], StaticBody) else j
        groups.setdefault(root(moving), []).append(k)
    return list(groups.values())


def _solve_island(found, bodies, manifolds, fresh, dt, rates, iterations):
    moving = sorted(
        {k for i, j, _, _ in manifolds for k in (i, j) if not isinstance(bodies[k], StaticBody)}
    )
    state = {
        k: [bodies[k].v.nominal(), _nominal(bodies[k].omega), inverse_mass(bodies[k]),
            inverse_inertia(bodies[k])]
        for k in moving
    }  # fmt: skip
    points, undecided = [], []
    for i, j, manifold, e in manifolds:
        checked_restitution(e)  # A7.6
        undecided += [reason for reason in manifold.undecided if reason not in undecided]
        n = manifold.normal.nominal()
        for index, contact_point in enumerate(manifold.points):
            point = Point()
            point.a, point.b, point.manifold, point.index, point.e = i, j, manifold, index, e
            p = contact_point.position.nominal()
            point.normal = n
            point.r_a, point.r_b = p - bodies[i].x.nominal(), p - bodies[j].x.nominal()
            point.rn_a = _lever(bodies[i], point.r_a, n)
            point.rn_b = _lever(bodies[j], point.r_b, n)
            point.k = _effective(bodies, i, j, point.rn_a, point.rn_b)
            point.u0 = _closing(state, point)
            approaching = point.u0.value < 0.0  # A7.6: a separating point gets no impulse
            point.target = -_nominal(e) * point.u0 if approaching else 0.0 * point.u0.dimension
            point.impulse = 0.0 * NEWTON_SECOND
            points.append(point)
            if CLOSING not in undecided and _closing_undecided(bodies, point):  # A7.6
                undecided.append(CLOSING)
    before = _totals(bodies, moving, state)
    pattern = []  # A7.7: each update's point and whether its total was clamped at zero
    for _ in range(iterations):
        for k, point in enumerate(points):
            change = (point.target - _closing(state, point)) / point.k
            total = point.impulse + change
            clamped = total.value < 0.0  # A7.6: the total impulse never pulls
            if clamped:
                change, point.impulse = -point.impulse, 0.0 * NEWTON_SECOND
            else:
                point.impulse = total
            pattern.append((k, clamped))
            _kick(state, point, change)
    for point in points:
        point.after = _closing(state, point)
        gap = point.after - point.target
        point.residual = gap if point.impulse.value > 0.0 else _below(gap)
    after = _totals(bodies, moving, state)
    reasons = []
    if len(points) > 1:
        reasons.append(SEVERAL)
    if not all(fresh):
        reasons.append(BEGUN_BEFORE)
    reasons += undecided
    proven = not reasons
    dofs = _dofs(bodies, moving)
    if proven:
        widths, reach = _proven(points[0], dofs, bodies, state, rates, dt)
    else:
        widths, reach = _estimated(points, pattern, dofs, bodies, state, rates, dt)
    for k in moving:
        body = bodies[k]
        v, omega = state[k][0], state[k][1]
        at = [index for index, d in enumerate(dofs) if d[0] == k]
        speed = v.dimension
        found.velocities[k] = (
            v.widened_by(Vector(*(Quantity(widths[i], speed) for i in at[:2]))),
            omega.widened_by(Quantity(widths[at[2]], RADIAN_PER_SECOND)),
        )
        found.widening[k] = (
            Vector(*(Quantity(_mul_up(reach[i], dt.upper), METRE) for i in at[:2])),
            Quantity(_mul_up(reach[at[2]], dt.upper), DIMENSIONLESS),
        )  # A7.10: the motion the change would have made, had it come up to a step sooner
    found.points += points
    found.islands.append(
        {
            "bodies": moving,
            "manifolds": [(i, j) for i, j, _, _ in manifolds],
            "proven": proven,
            "reasons": reasons,
            "undecided": undecided,
            "before": before,
            "after": after,
            "static": any(isinstance(bodies[k], StaticBody) for i, j, _, _ in manifolds
                          for k in (i, j)),
            "points": len(points),
        }  # fmt: skip
    )


def _closing_undecided(bodies, point):
    """A7.6: whether the point's closing speed, on the bodies' velocity ranges, may lie
    on either side of zero."""
    total = None
    for k, sign, rn in ((point.b, 1.0, point.rn_b), (point.a, -1.0, point.rn_a)):
        if isinstance(bodies[k], StaticBody):
            continue
        part = sign * (point.normal.dot(bodies[k].v) + rn * bodies[k].omega)
        total = part if total is None else total + part
    return total.lower <= 0.0 <= total.upper


def _lever(body, offset, normal):
    """r x n, the lever arm of an impulse along n at the offset r. A disc's offset to a
    contact point lies along the normal, through its centre, for every geometry two
    outlines can have (the point is c +- (r + s / 2) n), so its lever arm is exactly zero
    and a push between two discs passes through both centres (A7.5)."""
    if isinstance(body.shape, Disc):
        return 0.0 * METRE
    return offset.cross(normal)


def _below(gap):
    """min(gap, 0): how far a point with no impulse is left approaching."""
    return gap if gap.value < 0.0 else 0.0 * gap.dimension


def _effective(bodies, i, j, rn_a, rn_b):
    """K = 1/m_a + 1/m_b + (r_a x n)^2 / I_a + (r_b x n)^2 / I_b (A7.5)."""
    a, b = bodies[i], bodies[j]
    return (
        inverse_mass(a) + inverse_mass(b)
        + inverse_inertia(a) * _square(rn_a) + inverse_inertia(b) * _square(rn_b)
    )  # fmt: skip


def _closing(state, point):
    """u = n . v_b + (r_b x n) omega_b - n . v_a - (r_a x n) omega_a (A7.5); a static
    body's terms are zero."""
    total = None
    for k, sign, rn in ((point.b, 1.0, point.rn_b), (point.a, -1.0, point.rn_a)):
        if k not in state:
            continue
        v, omega = state[k][0], state[k][1]
        part = sign * (point.normal.dot(v) + rn * omega)
        total = part if total is None else total + part
    return total


def _kick(state, point, change):
    """An impulse `change` along n at the point: + on b, - on a, to the linear and
    the angular velocity of each (A7.5)."""
    for k, sign, rn in ((point.b, 1.0, point.rn_b), (point.a, -1.0, point.rn_a)):
        if k in state:
            v, omega, im, ii = state[k]
            state[k][0] = v + (sign * change * im) * point.normal
            state[k][1] = omega + sign * rn * change * ii


def _totals(bodies, moving, state):
    """The momentum, the angular momentum about the origin (each body's x cross m v
    and I omega) and the kinetic energy (1/2 m v.v and 1/2 I omega^2) of an island's
    moving bodies, on the nominal places and the solver's velocities."""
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


# --- the declared error (A7.9, A7.10) ------------------------------------------------------


def _dofs(bodies, moving):
    """The island's velocities in one list: v_x, v_y, omega for each moving body,
    each with its inverse mass or inverse moment of inertia, its range before the
    contact, and its rate of change through the step's lag (A7.9)."""
    found = []
    for k in moving:
        im, ii = inverse_mass(bodies[k]), inverse_inertia(bodies[k])
        v, omega = bodies[k].v, bodies[k].omega
        found += [(k, 0, im, v[0].radius), (k, 1, im, v[1].radius), (k, 2, ii, omega.radius)]
    return found


def _rate(rates, k, axis):
    """|a_axis| or |alpha| for body k at the top of its range: how fast that velocity
    changes through the step."""
    a, alpha = rates[k]
    return _bound(alpha if axis == 2 else a[axis])


def _geometry(point, bodies, rates, dt):
    """The point's normal and offsets over every geometry the step allows (A7.10):
    the manifold's own, its ranges counted, widened by how far the normal can turn
    and each offset move in a step; and from them the row c of u = c . w, K, and
    d = M^-1 c^T / K, as quantities whose ranges hold every such geometry."""
    turn, (shift_a, shift_b) = _drift(point, bodies, rates, dt)
    manifold, i, j = point.manifold, point.a, point.b
    n = manifold.normal.widened_by(Vector(turn, turn))
    position = point.position
    r_a = (position - bodies[i].x).widened_by(Vector(shift_a, shift_a))
    r_b = (position - bodies[j].x).widened_by(Vector(shift_b, shift_b))
    rn_a, rn_b = _lever(bodies[i], r_a, n), _lever(bodies[j], r_b, n)
    k = _effective(bodies, i, j, rn_a, rn_b)
    return n, rn_a, rn_b, k


def _row(point, dofs, n, rn_a, rn_b):
    """c: the closing speed u = c . w, one entry per velocity of the island: +-n_x and
    +-n_y for a body's velocity, +-(r x n) for its spin, + for body b and - for a (A7.9)."""
    row = []
    for k, axis, _, _ in dofs:
        entry = 0.0 * (METRE if axis == 2 else DIMENSIONLESS)
        for body, sign, rn in ((point.b, 1.0, rn_b), (point.a, -1.0, rn_a)):
            if body == k:
                entry = sign * (rn if axis == 2 else n[axis])
        row.append(entry)
    return row


def _changes(state, bodies, dofs):
    """The solve's change of each velocity of the island, on its own run."""
    found = []
    for k, axis, _, _ in dofs:
        v, omega = state[k][0], state[k][1]
        before = _nominal(bodies[k].omega) if axis == 2 else _nominal(bodies[k].v[axis])
        found.append((omega if axis == 2 else v[axis]) - before)
    return found


def _point_effect(point, dofs, row, k, w, rates_dt=None):
    """The velocity change one impulse at the point gives each velocity of the island,
    (1 + e) max(-u, 0) M^-1 c^T / K, with u = c . w; `rates_dt`, if given, widens each
    velocity by its change over the lag first. Returns the list of quantities and the
    impulse's push max(-u, 0)."""
    u = None
    for j, (c, value) in enumerate(zip(row, w)):
        if rates_dt is not None:
            value = value.widened_by(Quantity(rates_dt[j], value.dimension))
        term = c * value
        u = term if u is None else u + term
    push = _push(u)
    stretch = 1.0 + point.e
    return [stretch * push * im * c / k for c, (_, _, im, _) in zip(row, dofs)], push


def _nominal_w(bodies, dofs):
    return [
        _nominal(bodies[k].omega) if axis == 2 else _nominal(bodies[k].v[axis])
        for k, axis, _, _ in dofs
    ]


def _proven(point, dofs, bodies, state, rates, dt):
    """One point, proven (A7.9, A7.10): for each velocity of the island, the width to
    declare and the size the true change of velocity can reach."""
    n, rn_a, rn_b, k = _geometry(point, bodies, rates, dt)
    c = _row(point, dofs, n, rn_a, rn_b)
    d = [im * ci / k for ci, (_, _, im, _) in zip(c, dofs)]
    stretch = 1.0 + point.e
    radii = [r for _, _, _, r in dofs]
    lag = [_rate(rates, kk, axis) * dt.upper for kk, axis, _, _ in dofs]
    w_nominal = _nominal_w(bodies, dofs)
    changes = _changes(state, bodies, dofs)
    effect_g, push_g = _point_effect(point, dofs, c, k, w_nominal)
    w_ranged = [w.widened_by(Quantity(r, w.dimension)) for w, r in zip(w_nominal, radii)]
    effect_b, push_b = _point_effect(point, dofs, c, k, w_ranged, lag)
    widths, reach = [], []
    for i in range(len(dofs)):
        through = _sum_up(
            _mul_up(_bound(_entry(stretch * d[i] * c[j], i == j)), radii[j])
            for j in range(len(dofs))
        )  # S on the ranges before, over every geometry the step allows
        carried = max(radii[i], through)
        drift = _mul_up(
            _bound(stretch),
            _bound(d[i]),
            _sum_up(_mul_up(_bound(c[j]), lag[j]) for j in range(len(dofs))),
        )  # the change of the state over the lag
        spread = _spread(effect_g[i], changes[i])  # the geometry over the lag
        uncertain_e = _mul_up(_bound(push_b), _bound(d[i]), point.e.radius)
        widths.append(_sum_up([carried, drift, spread, uncertain_e]))
        reach.append(_bound(effect_b[i]))
    return widths, reach


def _entry(product, diagonal):
    """An entry of S = I - (1 + e) d c^T, from (1 + e) d_i c_j."""
    return 1.0 - product if diagonal else -product


def _spread(q, centre):
    """How far a quantity's range reaches from `centre`'s nominal value, as a float:
    max(|upper - c|, |c - lower|), rounded up."""
    c = centre.value
    return _up(max(q.upper - c, c - q.lower, 0.0))


def _estimated(points, pattern, dofs, bodies, state, rates, dt):
    """Several points, or one the ranges or the step before leave open (A7.9, A7.10),
    estimated: the ranges before carried by the solve's derivative along its run; each
    point's lag as though it were alone, its impulse moved by its change over the
    geometries the step allows and turned with them, against its own total along its
    nominal direction; and each point's residual."""
    size = len(dofs)
    radii = [r for _, _, _, r in dofs]
    carried = _replayed(points, pattern, dofs, radii)
    lag = [_rate(rates, kk, axis) * dt.upper for kk, axis, _, _ in dofs]
    w_nominal = _nominal_w(bodies, dofs)
    changes = _changes(state, bodies, dofs)
    extra = [[] for _ in range(size)]
    for point in points:
        n, rn_a, rn_b, k = _geometry(point, bodies, rates, dt)
        c = _row(point, dofs, n, rn_a, rn_b)
        d = [im * ci / k for ci, (_, _, im, _) in zip(c, dofs)]
        stretch = 1.0 + point.e
        nominal_row = _row(point, dofs, point.normal, point.rn_a, point.rn_b)
        u_wide = _closing_on(c, w_nominal)
        alone_wide = impulse(u_wide, k, point.e)
        alone = impulse(_closing_on(nominal_row, w_nominal), point.k, point.e)
        total_wide = point.impulse + (alone_wide - alone)
        drift = _sum_up(_mul_up(_bound(c[j]), lag[j]) for j in range(size))
        for i in range(size):
            im = dofs[i][2]
            wide = total_wide * im * c[i]
            extra[i].append(_spread(wide, point.impulse * im * nominal_row[i]))
            extra[i].append(_mul_up(_bound(stretch), _bound(d[i]), drift))
            extra[i].append(_mul_up(_bound(_push(u_wide)), _bound(d[i]), point.e.radius))
    residual = _unfinished(points, dofs)
    widths = [_sum_up([carried[i], residual[i]] + extra[i]) for i in range(size)]
    reach = [_sum_up([_bound(changes[i]), widths[i]]) for i in range(size)]
    return widths, reach


def _unfinished(points, dofs):
    """What the passes leave undone, as a change of each velocity: the Newton step to the
    exact solution of the points that push (and of any left approaching faster than
    its target), A dz = -r, with A = J M^-1 J^T the points' coupling and r their
    residuals, applied as M^-1 J^T dz. Exact where those points are the ones that push
    in the solution; an estimate (A7.7, A7.9). Where A has no inverse, each point's
    residual is closed as though it were alone."""
    size = len(dofs)
    rows = [[c.value for c in _row(p, dofs, p.normal, p.rn_a, p.rn_b)] for p in points]
    kicks = [[c * im.value for c, (_, _, im, _) in zip(row, dofs)] for row in rows]
    active = [m for m, p in enumerate(points) if p.impulse.value > 0.0 or p.residual.value < 0.0]
    residuals = [points[m].after.value - points[m].target.value for m in active]
    matrix = [[sum(a * b for a, b in zip(rows[p], kicks[q])) for q in active] for p in active]
    solved = _solve(matrix, [-r for r in residuals])
    if solved is None:  # each point alone
        found = [0.0] * size
        for m, r in zip(active, residuals):
            for i in range(size):
                found[i] += abs(kicks[m][i] * r / points[m].k.value)
    else:
        found = [abs(sum(kicks[m][i] * dz for m, dz in zip(active, solved))) for i in range(size)]
    growth = 1.0 + 64.0 * (len(active) + 1) ** 3 * 2.0**-53  # the floats' own rounding
    return [_up(value * growth) for value in found]


def _solve(matrix, right):
    """x with matrix x = right, by Gaussian elimination with partial pivoting, in floats;
    None where a pivot falls below 1e-12 of the largest entry: no inverse to speak of."""
    n = len(right)
    if n == 0:
        return []
    rows = [list(row) + [value] for row, value in zip(matrix, right)]
    largest = max(abs(a) for row in matrix for a in row) or 1.0
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(rows[r][col]))
        if abs(rows[pivot][col]) < 1e-12 * largest:
            return None
        rows[col], rows[pivot] = rows[pivot], rows[col]
        for r in range(col + 1, n):
            factor = rows[r][col] / rows[col][col]
            for c in range(col, n + 1):
                rows[r][c] -= factor * rows[col][c]
    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        x[r] = (rows[r][n] - sum(rows[r][c] * x[c] for c in range(r + 1, n))) / rows[r][r]
    return x


def _closing_on(row, w):
    """The closing speed c . w of a row c for the velocities w."""
    u = None
    for c, value in zip(row, w):
        term = c * value
        u = term if u is None else u + term
    return u


def _replayed(points, pattern, dofs, radii):
    """The ranges before carried through the passes: |S| r, with S found column by
    column by replaying the passes, each point's clamps as they fell, on a unit change
    of one velocity: the derivative of the solve along its own run. An estimate (A7.9)."""
    size = len(dofs)
    rows = [[c.value for c in _row(p, dofs, p.normal, p.rn_a, p.rn_b)] for p in points]
    kicks = [[c * im.value for c, (_, _, im, _) in zip(row, dofs)] for row in rows]
    carried = [0.0] * size
    for j in range(size):
        if radii[j] == 0.0:
            continue
        dw = [0.0] * size
        dw[j] = 1.0
        du0 = [rows[p][j] for p in range(len(points))]
        dp = [0.0] * len(points)
        for p, clamped in pattern:
            point = points[p]
            du = sum(c * w for c, w in zip(rows[p], dw))
            dtarget = -point.e.value * du0[p] if point.u0.value < 0.0 else 0.0
            if clamped:
                change, dp[p] = -dp[p], 0.0
            else:
                change = (dtarget - du) / point.k.value
                dp[p] += change
            for i in range(size):
                dw[i] += kicks[p][i] * change
        for i in range(size):
            carried[i] += abs(dw[i]) * radii[j]
    growth = 1.0 + 16.0 * (len(pattern) + 1) * size * 2.0**-53  # the floats' own rounding
    return [_up(value * growth) for value in carried]


def _drift(point, bodies, rates, dt):
    """How far, over one step, the normal can turn and each offset can move across it
    (A7.10): (turn, (shift_a, shift_b)) as exact quantities. Each body's angle changes
    by at most |omega| dt + 1/2 |alpha| dt^2 and its centre moves by at most |v| dt +
    1/2 |a| dt^2. A face's normal turns with its body; the line between two centres,
    or from a corner to a disc's centre, turns by at most twice the motion of its ends
    over its length. A point that is a body's own, its corner, moves about that body's
    centre with the body's turning; a disc's surface point moves with the normal, by
    the radius times its turning. The other body's offset to the point changes by that
    and by the motion of both centres. A move along n changes neither r x n nor the
    closing speed, so the point's sliding along n as the bodies close is left out. A
    clipped point slides along its edge as the bodies move, by at most their relative
    motion."""
    i, j = point.a, point.b
    manifold, contact_point = point.manifold, point.manifold.points[point.index]
    step = dt.upper
    turning, moving = [], []
    for k in (i, j):
        body = bodies[k]
        a, alpha = rates[k]
        turning.append(_bound(body.omega) * step + 0.5 * _bound(alpha) * step * step)
        moving.append(body.v.magnitude().upper * step + 0.5 * a.magnitude().upper * step * step)
    offsets = [(contact_point.position - bodies[k].x).magnitude().upper for k in (i, j)]
    kind = manifold.normal_from[0]
    if kind == "face":
        turn = turning[manifold.normal_from[1]]
    else:
        ends = moving[0] + moving[1]
        if kind == "corner":
            corner = manifold.normal_from[1]
            ends += turning[corner] * offsets[corner]
        turn = 2.0 * ends / _line_length(manifold, bodies, i, j)
    own = []
    for side, k in enumerate((i, j)):
        shape = bodies[k].shape
        if hasattr(shape, "radius"):  # a disc's surface point turns with the normal
            own.append(shape.radius.upper * turn)
        else:  # a corner turns with its body
            own.append(turning[side] * offsets[side])
    owner = contact_point.owner
    if owner is None:  # two discs: each point is its disc's, along the line of centres
        shifts = own
    else:
        shifts = [0.0, 0.0]
        shifts[owner] = own[owner]
        shifts[1 - owner] = own[owner] + moving[0] + moving[1]
    if contact_point.clipped:
        slide = moving[0] + moving[1] + turning[0] * offsets[0] + turning[1] * offsets[1]
        shifts = [s + slide for s in shifts]
    growth = 1.0 + 2.0**-48  # the floats' own rounding, a few operations each
    return Quantity(_up(turn * growth), DIMENSIONLESS), tuple(
        Quantity(_up(s * growth), METRE) for s in shifts
    )


def _line_length(manifold, bodies, i, j):
    """The least length the line the normal runs along can have: between two discs'
    centres, r_a + r_b + the separation; from a corner to a disc's centre, the disc's
    radius + the separation."""
    radii = [bodies[k].shape.radius.lower if hasattr(bodies[k].shape, "radius") else 0.0
             for k in (i, j)]  # fmt: skip
    length = sum(radii) + manifold.separation.lower
    if length <= 0.0:  # A7.10
        raise ValueError("the line of the normal has no length to turn about (A7.10)")
    return length


__all__ = ["ITERATIONS", "TOUCHING", "Resolution", "resolve", "impulse", "checked_restitution"]
