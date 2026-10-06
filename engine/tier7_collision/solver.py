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
(A7.9). It then declares what it leaves out:

- the ranges the velocities had before the contact. The solve, its geometry and
  its clamps fixed, maps the velocities before it to those after by a linear map
  S, so a change d of the velocities before becomes S d after: each velocity
  after is widened by sum_j |S_ij| r_j, r the radii before. For one point S has
  a closed form, S = I - (1 + e) d c^T with c the row u = c . w and d =
  M^-1 c^T / K, and the bound is proven, the clamp's kink included; for several
  points S is found by replaying the passes on a unit change of each velocity,
  an estimate (A7.9).
- the lag. The contact was found at the end of the step and began within it, up
  to dt earlier; the impulse at any moment of the step must lie in the range
  declared. So the impulse is worked out again on inputs widened by their change
  over a step: each velocity by |a| dt, each spin by |alpha| dt, the normal by
  how far it can turn, each offset by how far the point can move. Each velocity
  after is widened by the difference this makes; and each place and angle by the
  change of velocity times the step, |dv| dt and |d omega| dt, the motion the
  contact's velocity would have made had it come up to a step earlier (A7.10).
  Proven for one point that is a corner or a disc's surface; for several points
  each point's impulse is widened as though it were alone, an estimate.

The penetration is left as it is: the impulses change velocities only (A7.11).
"""

import math

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    SECOND,
    Quantity,
    _make,
    _up,
    require,
)
from engine.tier1_vectors.vector import Vector
from engine.tier3_energy import energy
from engine.tier4_momentum import momentum
from engine.tier4_momentum.units import NEWTON_SECOND
from engine.tier6_rotation.body import perpendicular
from engine.tier6_rotation.units import RADIAN_PER_SECOND
from engine.tier7_collision.static import StaticBody

ITERATIONS = 10  # passes over the points a step, as in box2d-lite (A7.7)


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


def _nominal(q):
    return Quantity(q.value, q.dimension)


def _radius(q):
    """A quantity's radius, as an exact quantity of its dimension."""
    return Quantity(q.radius, q.dimension)


def _bound(q):
    """The size a quantity can reach, |q| at the top of its range, as an exact quantity."""
    return Quantity(max(abs(q.lower), abs(q.upper)), q.dimension)


def _spread(q, centre):
    """How far a quantity's range reaches from `centre`'s nominal value, as an exact
    quantity: max(|upper - c|, |c - lower|), rounded up."""
    c = centre.value
    return Quantity(_up(max(q.upper - c, c - q.lower, 0.0)), q.dimension)


def _push(u):
    """max(-u, 0): how fast a point closes, or zero where it separates; for a range
    straddling zero, a range from zero to its greatest closing speed."""
    if u.upper <= 0.0:
        return -u
    if u.lower >= 0.0:
        return 0.0 * u.dimension
    top = -u.lower
    return _make(0.5 * top, u.dimension, _up(0.5 * top))


class Point:
    """One contact point as the solver holds it: which bodies (indices a and b),
    the normal n, the offsets r_a and r_b, r x n for each, K, the restitution e,
    the closing speed before the solve u0, its target b, and its total impulse P."""

    __slots__ = (
        "a", "b", "manifold", "index", "normal", "r_a", "r_b", "rn_a", "rn_b", "k", "e", "u0",
        "target", "impulse", "after", "residual",
    )  # fmt: skip


class Resolution:
    """What a solve did: for each body that took an impulse, its velocity and spin
    after, with the declared ranges, and how far its place and angle are widened;
    for each point, its impulse, closing speeds and residual; for each island of
    bodies in contact, whether its ranges are proven or estimated, and what the
    ranges left undecided; and the momentum, angular momentum and kinetic energy
    of each island's moving bodies before and after, on the nominal values."""

    def __init__(self):
        self.velocities = {}  # body index -> (v, omega) after, ranges declared
        self.widening = {}  # body index -> (a vector of lengths, an angle)
        self.changes = {}  # body index -> (dv, d omega), nominal
        self.points = []  # Point, in the order solved
        self.islands = []  # dicts: bodies, manifolds, proven, undecided, totals before/after

    def apply(self, bodies):
        """Set each body's velocity and spin, and widen its place and angle (A7.9, A7.10)."""
        for i, (v, omega) in self.velocities.items():
            body = bodies[i]
            body.v, body.omega = v, omega
            dx, dtheta = self.widening[i]
            body.x = body.x.widened_by(dx)
            body.orientation = body.orientation.widened_by(dtheta)


def resolve(bodies, manifolds, dt, rates, iterations=ITERATIONS):
    """Solve every contact by sequential impulses (A7.5 to A7.10). `bodies`: the
    rigid and static bodies, by index; `manifolds`: (i, j, Manifold, e) for each
    pair touching, e the pair's restitution; `rates`: for each body, (a, alpha),
    its acceleration and angular acceleration through the step just taken, for the
    lag; `dt` the step. Returns a Resolution; nothing is changed until it is applied."""
    require(dt, SECOND, "a time step dt")
    if not isinstance(iterations, int) or iterations < 1:  # A7.7
        raise ValueError("the solver makes a whole number of passes, at least one (A7.7)")
    found = Resolution()
    for island in _islands(bodies, manifolds):
        _solve_island(found, bodies, [manifolds[k] for k in island], dt, rates, iterations)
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


def _solve_island(found, bodies, manifolds, dt, rates, iterations):
    moving = sorted(
        {k for i, j, _, _ in manifolds for k in (i, j) if not isinstance(bodies[k], StaticBody)}
    )
    state = {
        k: [bodies[k].v.nominal(), _nominal(bodies[k].omega), inverse_mass(bodies[k]),
            inverse_inertia(bodies[k])]
        for k in moving
    }  # fmt: skip
    points, undecided = [], []
    for m, (i, j, manifold, e) in enumerate(manifolds):
        checked_restitution(e)
        undecided += [reason for reason in manifold.undecided if reason not in undecided]
        n = manifold.normal.nominal()
        for index, contact_point in enumerate(manifold.points):
            point = Point()
            point.a, point.b, point.manifold, point.index = i, j, manifold, index
            p = contact_point.position.nominal()
            point.normal, point.e = n, e
            point.r_a, point.r_b = p - bodies[i].x.nominal(), p - bodies[j].x.nominal()
            point.rn_a, point.rn_b = point.r_a.cross(n), point.r_b.cross(n)
            point.k = _effective(bodies, i, j, point.rn_a, point.rn_b)
            point.u0 = _closing(state, point)
            approaching = point.u0.value < 0.0  # A7.6: a separating point gets no impulse
            point.target = -e * point.u0 if approaching else 0.0 * point.u0.dimension
            point.impulse = 0.0 * NEWTON_SECOND
            points.append(point)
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
            pattern.append((k, clamped, total))
            _kick(state, point, change)
    for point in points:
        point.after = _closing(state, point)
        gap = point.after - point.target
        point.residual = gap if point.impulse.value > 0.0 else _below(gap)
    after = _totals(bodies, moving, state)
    single = len(points) == 1
    proven = single and not points[0].manifold.points[points[0].index].clipped
    carried, lag = _declared(bodies, moving, state, points, pattern, dt, rates, single, undecided)
    for k in moving:
        body = bodies[k]
        v, omega = state[k][0], state[k][1]
        width_v = Vector(*(carried[k][0][axis] + lag[k][0][axis] for axis in range(v.axes)))
        width_omega = carried[k][1] + lag[k][1]
        dv, domega = v - body.v.nominal(), omega - _nominal(body.omega)
        found.velocities[k] = (v.widened_by(width_v), omega.widened_by(width_omega))
        found.changes[k] = (dv, domega)
        reach_v = Vector(*(_bound(c) + lag[k][0][axis] for axis, c in enumerate(dv)))
        reach_omega = _bound(domega) + lag[k][1]
        found.widening[k] = (reach_v * dt, reach_omega * dt)  # A7.10: up to a step sooner
    found.points += points
    found.islands.append(
        {
            "bodies": moving,
            "manifolds": [(i, j) for i, j, _, _ in manifolds],
            "proven": proven,
            "undecided": undecided,
            "before": before,
            "after": after,
            "fixed": any(isinstance(bodies[k], StaticBody) for i, j, _, _ in manifolds
                         for k in (i, j)),
        }  # fmt: skip
    )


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


def _square(q):
    """q^2, its range never below zero: from the square of the end nearer zero (zero
    where the range holds it) to the square of the farther end."""
    if q.radius == 0.0:
        return q * q
    low, high = q.lower, q.upper
    near = 0.0 if low <= 0.0 <= high else min(abs(low), abs(high))
    far = max(abs(low), abs(high))
    return _make(
        0.5 * near * near + 0.5 * far * far, q.dimension * q.dimension,
        _up(0.5 * far * far - 0.5 * near * near),
    )  # fmt: skip


def _velocity(state, k):
    if k in state:
        return state[k][0], state[k][1]
    return None, None


def _closing(state, point):
    """u = n . v_b + (r_b x n) omega_b - n . v_a - (r_a x n) omega_a (A7.5); a static
    body's terms are zero."""
    total = None
    for k, sign, rn in ((point.b, 1.0, point.rn_b), (point.a, -1.0, point.rn_a)):
        v, omega = _velocity(state, k)
        if v is None:
            continue
        part = (point.normal.dot(v) + rn * omega) * sign
        total = part if total is None else total + part
    return total


def _kick(state, point, change):
    """An impulse `change` along n at the point: + on b, - on a, to the linear and
    the angular velocity of each (A7.5)."""
    for k, sign, rn in ((point.b, 1.0, point.rn_b), (point.a, -1.0, point.rn_a)):
        if k in state:
            v, omega, im, ii = state[k]
            state[k][0] = v + point.normal * (change * im * sign)
            state[k][1] = omega + rn * change * ii * sign


def _totals(bodies, moving, state):
    """The momentum, the angular momentum about the origin (each body's x cross m v
    and I omega) and the kinetic energy (1/2 m v.v and 1/2 I omega^2) of an island's
    moving bodies, on the nominal places and the solver's velocities."""
    p = l_total = k_total = None
    for k in moving:
        body, (v, omega, _, _) = bodies[k], state[k]
        pk = momentum.of(body.mass, v)
        lk = body.x.nominal().cross(pk) + body.inertia * omega
        kk = energy.kinetic(body.mass, v) + body.inertia * omega * omega * 0.5
        p = pk if p is None else p + pk
        l_total = lk if l_total is None else l_total + lk
        k_total = kk if k_total is None else k_total + kk
    return {"momentum": p, "angular momentum": l_total, "kinetic energy": k_total}


# --- the declared error (A7.9, A7.10) ------------------------------------------------------


def _dofs(bodies, moving):
    """The island's velocities in one list: v_x, v_y, omega for each moving body,
    each with its inverse mass or inverse moment of inertia."""
    found = []
    for k in moving:
        im, ii = inverse_mass(bodies[k]), inverse_inertia(bodies[k])
        found += [(k, 0, im), (k, 1, im), (k, 2, ii)]
    return found


def _row(point, dofs):
    """c: the closing speed u = c . w, one entry per velocity of the island: +-n_x and
    +-n_y for a body's velocity, +-(r x n) for its spin, + for body b and - for a (A7.9)."""
    row = []
    for k, axis, _ in dofs:
        entry = None
        for body, sign, rn in ((point.b, 1.0, point.rn_b), (point.a, -1.0, point.rn_a)):
            if body == k:
                entry = (rn if axis == 2 else point.normal[axis]) * sign
        row.append(entry if entry is not None else 0.0 * (METRE if axis == 2 else DIMENSIONLESS))
    return row


def _declared(bodies, moving, state, points, pattern, dt, rates, single, undecided):
    """For each moving body, (the radii carried through the solve, the lag), each a
    pair (a vector of speeds, a spin), as exact quantities (A7.9, A7.10)."""
    dofs = _dofs(bodies, moving)
    radii = []
    for k, axis, _ in dofs:
        body = bodies[k]
        radii.append(_radius(body.omega) if axis == 2 else _radius(body.v[axis]))
    if single:
        carried_values, lag_values = _one_point(points[0], dofs, radii, bodies, rates, dt, state)
    else:
        steps = []  # each velocity's change over a step under the forces and torques in force
        for k, axis, _ in dofs:
            a, alpha = rates[k]
            steps.append((abs(alpha) if axis == 2 else abs(a[axis])).upper * dt.upper)
        carried_values, lag_values = _several(
            points, pattern, dofs, [r.value for r in radii], steps, bodies, rates, dt, state
        )
    carried, lag = {}, {}
    for k in moving:
        for table, values in ((carried, carried_values), (lag, lag_values)):
            vx, vy, w = (values[index] for index, d in enumerate(dofs) if d[0] == k)
            speed = bodies[k].v.dimension
            table[k] = (
                Vector(Quantity(_up(vx), speed), Quantity(_up(vy), speed)),
                Quantity(_up(w), RADIAN_PER_SECOND),
            )
    return carried, lag


def _one_point(point, dofs, radii, bodies, rates, dt, state):
    """One point, proven (A7.9, A7.10). In the closing speed u = c . w the point's map
    is f(w) = w + (h(u) - u) d, with d = M^-1 c^T / K (so c . d = 1) and h(u) = u for a
    separating point, -e u for an approaching one: the solve leaves every velocity
    but the closing speed as it was, and turns the closing speed u into h(u). h is
    piecewise linear with slopes 1 and -e, so between any two closing speeds it
    changes by theta times their difference, theta between -e and 1, and
    f(w) - f(w0) = delta - lambda (c . delta) d with lambda = 1 - theta between 0 and
    1 + e, delta = w - w0. Each component is largest at an end of that interval: at
    lambda = 0, |delta_i|; at lambda = 1 + e, |(S delta)_i| with S = I - (1 + e) d c^T.
    So each velocity's range after is the larger of its own radius and (|S| r)_i, on
    either side of the kink, with every entry worked in the engine's arithmetic. An
    uncertain e moves the nominal impulse by its radius times |u0| |d|. The lag: the
    point's impulse worked out again on the inputs widened by their change over the
    step, against its nominal value."""
    c = _row(point, dofs)
    d = [ci * im / point.k for ci, (_, _, im) in zip(c, dofs)]
    stretch = 1.0 + _nominal(point.e)
    carried = []
    for i in range(len(dofs)):
        through = None
        for j, rj in enumerate(radii):
            product = stretch * d[i] * c[j]
            entry = (abs(1.0 - product) if i == j else abs(product)) * rj
            through = entry if through is None else through + entry
        moved = abs(d[i]) * abs(point.u0) * _radius(point.e)  # an uncertain e
        carried.append(max(radii[i].value, through.upper) + moved.upper)
    lag = _point_lag(point, dofs, bodies, rates, dt, state, widen_velocities=True)
    return carried, lag


def _several(points, pattern, dofs, radii, steps, bodies, rates, dt, state):
    """Several points (A7.9, A7.10), estimated: S found column by column, by replaying
    the passes, each point's clamps as they fell, on a unit change of one velocity:
    the derivative of the solve along its own run. The radii carried are |S| r; the
    lag's velocity part is |I - S| times each velocity's change over the step,
    besides each point's own geometric lag as though it were alone."""
    rows = [[c.value for c in _row(point, dofs)] for point in points]
    kicks = [[c * im.value for c, (_, _, im) in zip(row, dofs)] for row in rows]  # M^-1 c^T
    size = len(dofs)
    columns = []
    for j in range(size):
        dw = [0.0] * size
        dw[j] = 1.0
        du0 = [rows[p][j] for p in range(len(points))]
        dp = [0.0] * len(points)
        for p, clamped, _ in pattern:
            point = points[p]
            du = sum(c * w for c, w in zip(rows[p], dw))
            dtarget = -point.e.value * du0[p] if point.u0.value < 0.0 else 0.0
            unclamped = (dtarget - du) / point.k.value
            if clamped:
                change, dp[p] = -dp[p], 0.0
            else:
                change = unclamped
                dp[p] += unclamped
            for i in range(size):
                dw[i] += kicks[p][i] * change
        columns.append(dw)
    carried = [sum(abs(columns[j][i]) * radii[j] for j in range(size)) for i in range(size)]
    lag = [
        sum(abs((1.0 if i == j else 0.0) - columns[j][i]) * steps[j] for j in range(size))
        for i in range(size)
    ]
    for point in points:
        own = _point_lag(point, dofs, bodies, rates, dt, state, widen_velocities=False)
        lag = [a + b for a, b in zip(lag, own)]
    return _rounded(carried, 8 * len(pattern) * size), _rounded(lag, 8 * len(pattern) * size)


def _rounded(values, operations):
    """Float sums of nonnegative terms, each made larger by the bound on the
    rounding of `operations` roundings, (1 + 2^-53)^n <= 1 + 2 n 2^-53."""
    growth = 1.0 + 2.0 * operations * 2.0**-53
    return [math.nextafter(v * growth, math.inf) if v else 0.0 for v in values]


def _point_lag(point, dofs, bodies, rates, dt, state, widen_velocities):
    """How far the point's impulse could move each velocity of the island over the
    step (A7.10): the impulse j = (1 + e) max(-u, 0) / K, applied as j M^-1 c^T, worked
    out on the geometry widened by its turning and the motion of the point, and,
    for `widen_velocities`, on the velocities widened by |a| dt and |alpha| dt;
    returned as each velocity's spread about the nominal effect."""
    i, j = point.a, point.b
    turn, shift = _drift(point, bodies, rates, dt)
    manifold = point.manifold
    n = manifold.normal.widened_by(Vector(*(turn for _ in range(2))))
    contact_point = manifold.points[point.index].position
    r_a = (contact_point - bodies[i].x).widened_by(Vector(shift[0], shift[0]))
    r_b = (contact_point - bodies[j].x).widened_by(Vector(shift[1], shift[1]))
    rn_a, rn_b = r_a.cross(n), r_b.cross(n)
    k = _effective(bodies, i, j, rn_a, rn_b)
    u = None
    for body, sign, rn in ((j, 1.0, rn_b), (i, -1.0, rn_a)):
        if isinstance(bodies[body], StaticBody):
            continue
        v, omega = bodies[body].v.nominal(), _nominal(bodies[body].omega)
        if widen_velocities:
            a, alpha = rates[body]
            v = v.widened_by(a.axis_sizes() * dt)
            omega = omega.widened_by(abs(alpha) * dt)
        part = (n.dot(v) + rn * omega) * sign
        u = part if u is None else u + part
    wide = (1.0 + point.e) * _push(u) / k
    if widen_velocities:  # one point: its nominal impulse is the solve's own
        nominal_j = point.impulse
    else:  # several: the point's own impulse, as though alone, on the nominal geometry
        nominal_j = (1.0 + point.e) * _push(point.u0) / point.k
        wide = point.impulse + (wide - nominal_j)
        nominal_j = point.impulse
    spread = []
    for k_body, axis, im in dofs:
        effect_wide = effect_nominal = None
        for body, sign, rn_w, rn_n in ((j, 1.0, rn_b, point.rn_b), (i, -1.0, rn_a, point.rn_a)):
            if body != k_body:
                continue
            if axis == 2:
                effect_wide = wide * rn_w * im * sign
                effect_nominal = nominal_j * rn_n * im * sign
            else:
                effect_wide = wide * n[axis] * im * sign
                effect_nominal = nominal_j * point.normal[axis] * im * sign
        spread.append(0.0 if effect_wide is None else _spread(effect_wide, effect_nominal).value)
    return spread


def _drift(point, bodies, rates, dt):
    """How far, over one step, the normal can turn and each offset can move across it
    (A7.10): (turn, (shift_a, shift_b)). Each body's angle changes by at most |omega| dt
    + 1/2 |alpha| dt^2 and its centre moves by at most |v| dt + 1/2 |a| dt^2. A face's
    normal turns with its body; the line between two centres, or from a corner to a
    disc's centre, turns by at most twice the motion of its ends over its length. A
    point that is a body's own, its corner, moves about that body's centre with the
    body's turning; a disc's surface point moves with the normal, by the radius times
    its turning. The other body's offset to the point changes by that and by the
    motion of both centres. A move along n changes neither r x n nor the closing
    speed, so the point's sliding along n as the bodies close is left out. A clipped
    point slides along its edge as the bodies move, by at most their relative motion."""
    i, j = point.a, point.b
    manifold, contact_point = point.manifold, point.manifold.points[point.index]
    turning, moving = [], []
    for k in (i, j):
        body = bodies[k]
        a, alpha = rates[k]
        omega = _bound(body.omega).value
        turning.append(omega * dt.upper + 0.5 * abs(alpha).upper * dt.upper**2)
        speed = body.v.magnitude().upper
        moving.append(speed * dt.upper + 0.5 * a.magnitude().upper * dt.upper**2)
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
    return Quantity(_up(turn), DIMENSIONLESS), tuple(Quantity(_up(s), METRE) for s in shifts)


def _line_length(manifold, bodies, i, j):
    """The least length the line the normal runs along can have: between two discs'
    centres, r_a + r_b + the separation; from a corner to a disc's centre, the disc's
    radius + the separation."""
    radii = [bodies[k].shape.radius.lower if hasattr(bodies[k].shape, "radius") else 0.0
             for k in (i, j)]  # fmt: skip
    length = sum(radii) + manifold.separation.lower
    if length <= 0.0:
        raise ValueError("the line of the normal has no length to turn about (A7.10)")
    return length
