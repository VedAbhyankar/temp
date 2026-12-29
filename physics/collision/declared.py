"""The ranges a contact's result carries: what the solve leaves out (A7.9, A7.10).

The solve runs on nominal values. Its result is widened by the ranges the velocities
had before, carried through the solve; by the lag, since the contact began up to a step
before it was found; by an uncertain restitution; and, with several points, by what the
passes leave undone. Proven for one fresh point, estimated otherwise. Derivation:
docs/notes/tier_notes/tier7.md, "The ranges a contact carries".

The symbols of the formulas below, for an island of moving bodies:

- w: the island's velocities in one list, v_x, v_y and omega of each body (see dofs);
- c: the row with which a point's closing speed is u = c . w (see row);
- K: the inverse effective mass at the point, d = M^-1 c^T / K;
- S = I - (1 + e) d c^T: the map from the velocities before a single point's solve to those
  after it, the derivative of the solve at a point that pushes.

The bounds are floats rounded upward (rounding.py), so each stays at or above the exact
value it stands for.
"""

TIER = (7, "")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, METRE, Quantity
from mathematics.geometry.vector import Vector
from physics.collision.impulse import impulse, inverse_effective_mass, lever_arm, push
from physics.collision.impulse import inverse_inertia, inverse_mass
from mathematics.core.rounding import bound, mul_up, nominal, spread, sum_up, up

ROUNDING = 2.0**-53  # a float's relative rounding


def dofs(bodies, moving):
    """The island's velocities in one list, v_x, v_y and omega of each moving body (A7.9).

    Each entry: (body index, axis, its inverse mass or inverse inertia, its range before).
    """
    found = []
    for k in moving:
        im, ii = inverse_mass(bodies[k]), inverse_inertia(bodies[k])
        v, omega = bodies[k].v, bodies[k].omega
        found += [(k, 0, im, v[0].radius), (k, 1, im, v[1].radius), (k, 2, ii, omega.radius)]
    return found


def proven(point, entries, bodies, state, rates, dt):
    """(widths, reaches) for one fresh point, a proven bound (A7.9, A7.10).

    For each velocity: the width to declare, and the size its true change can reach. A width
    is the sum of four parts:

    - carried: the range the velocity had before, passed through S, at least that range;
    - lagged: the change of the state over the lag, the contact having begun up to a step ago;
    - geometric: the spread of the impulse over the geometries the step allows;
    - uncertain restitution: the push times d times e's radius.
    """
    n, rn_a, rn_b, k = geometry(point, bodies, rates, dt)
    c = row(point, entries, n, rn_a, rn_b)
    q = row(point, entries, n, rn_a, rn_b, point.reaction)  # A4.3: the kick, a's share λ times
    d = [im * qi / k for qi, (_, _, im, _) in zip(q, entries)]
    stretch = 1.0 + point.e
    radii = [r for _, _, _, r in entries]
    lag = _lag(rates, entries, dt)
    w_nominal = _nominal_velocities(bodies, entries)
    changes = _changes(state, bodies, entries)
    effect_g, _ = _point_effect(point, entries, c, k, w_nominal, kick=q)
    w_ranged = [w.widened_by(Quantity(r, w.dimension)) for w, r in zip(w_nominal, radii)]
    effect_b, push_b = _point_effect(point, entries, c, k, w_ranged, lag, kick=q)
    widths, reach = [], []
    for i in range(len(entries)):
        through = sum_up(
            mul_up(bound(_entry(stretch * d[i] * c[j], i == j)), radii[j])
            for j in range(len(entries))
        )  # S on the ranges before, over every geometry the step allows
        carried = max(radii[i], through)
        lagged = mul_up(
            bound(stretch),
            bound(d[i]),
            sum_up(mul_up(bound(c[j]), lag[j]) for j in range(len(entries))),
        )  # the change of the state over the lag
        geometric = spread(effect_g[i], changes[i])  # the geometry over the lag
        uncertain_e = mul_up(bound(push_b), bound(d[i]), point.e.radius)
        widths.append(sum_up([carried, lagged, geometric, uncertain_e]))
        reach.append(bound(effect_b[i]))
    return widths, reach


def estimated(points, pattern, entries, bodies, state, rates, dt):
    """(widths, reaches), estimated, for several points or one left open (A7.9, A7.10).

    The ranges before and the lag go through the solve's derivative along its run. Each
    point adds the spread of its impulse over the geometries the step allows, an
    uncertain restitution, and its residual.
    """
    size = len(entries)
    radii = [r for _, _, _, r in entries]
    columns = derivative(points, pattern, entries)
    lag = _lag(rates, entries, dt)
    growth = 1.0 + 16.0 * (len(pattern) + 1) * size * ROUNDING  # the floats' own rounding
    carried = [
        up(growth * sum(abs(columns[j][i]) * radii[j] for j in range(size))) for i in range(size)
    ]
    lagged = [
        up(
            growth
            * sum(abs(columns[j][i] - (1.0 if i == j else 0.0)) * lag[j] for j in range(size))
        )
        for i in range(size)
    ]  # the solve's change over the lag, S - I on the change of state
    w_nominal = _nominal_velocities(bodies, entries)
    changes = _changes(state, bodies, entries)
    extra = _point_spreads(points, entries, bodies, w_nominal, rates, dt)
    residual = unfinished(points, entries)
    widths = [sum_up([carried[i], lagged[i], residual[i]] + extra[i]) for i in range(size)]
    # The place's widening. Within the step the true velocity is v_b (range r) until the contact's
    # moment and v_a after, so the place deviates by at most r tau + |v_a - nominal| (dt - tau)
    # <= r dt + max(0, w - r) dt, where w is the width above, the range of v_a. The integrator
    # already widened the place by r dt, so only max(0, w - r) dt is added here, besides the
    # change the solve made, |dv| dt, the impulse coming up to a step sooner. Each term enters
    # once: r dt was counted a second time before, and the lag g dt once, inside w.
    reach = [sum_up([bound(changes[i]), up(max(0.0, widths[i] - radii[i]))]) for i in range(size)]
    return widths, reach


def _point_spreads(points, entries, bodies, w_nominal, rates, dt):
    """For each velocity, each point's share of the estimate (A7.9, A7.10).

    - the spread of its impulse over the geometries the step allows;
    - an uncertain restitution's.
    """
    extra = [[] for _ in entries]
    for point in points:
        n, rn_a, rn_b, k = geometry(point, bodies, rates, dt)
        c = row(point, entries, n, rn_a, rn_b)
        q = row(point, entries, n, rn_a, rn_b, point.reaction)  # A4.3: the kick
        d = [im * qi / k for qi, (_, _, im, _) in zip(q, entries)]
        nominal_row = row(point, entries, point.normal, point.rn_a, point.rn_b)
        nominal_kick = _kick_row(point, entries)
        u_wide = _closing_on(c, w_nominal)
        alone_wide = impulse(u_wide, k, point.e, point.within)
        alone = impulse(_closing_on(nominal_row, w_nominal), point.k, point.e, point.within)
        total_wide = point.impulse + (alone_wide - alone)
        for i in range(len(entries)):
            im = entries[i][2]
            extra[i].append(spread(total_wide * im * q[i], point.impulse * im * nominal_kick[i]))
            extra[i].append(mul_up(bound(push(u_wide)), bound(d[i]), point.e.radius))
    return extra


def derivative(points, pattern, entries):
    """S, the derivative of the solve along its own run (A7.9).

    Column j is every velocity's change for a unit change of velocity j before the solve. The
    passes are replayed in the order they ran, each clamp where it fell, so S is the slope of
    the very map the solve made. For one point that pushes it is I - (1 + e) d c^T.
    """
    size = len(entries)
    rows = [[c.value for c in row(p, entries, p.normal, p.rn_a, p.rn_b)] for p in points]
    kicks = [
        [c.value * im.value for c, (_, _, im, _) in zip(_kick_row(p, entries), entries)]
        for p in points
    ]  # A4.3: a's share λ times
    columns = []
    for j in range(size):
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
        columns.append(dw)
    return columns


def unfinished(points, entries):
    """What the passes leave undone, as a change of each velocity, estimated (A7.7, A7.9).

    The Newton step to the exact solution of the points that push: A dz = -r, with
    A = J M^-1 J^T and r the residuals, applied as M^-1 J^T dz. Where A has no inverse,
    each point's residual is closed as though alone.
    """
    size = len(entries)
    rows = [[c.value for c in row(p, entries, p.normal, p.rn_a, p.rn_b)] for p in points]
    kicks = [
        [c.value * im.value for c, (_, _, im, _) in zip(_kick_row(p, entries), entries)]
        for p in points
    ]  # A4.3: a's share λ times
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
    growth = 1.0 + 64.0 * (len(active) + 1) ** 3 * ROUNDING  # the floats' own rounding
    return [up(value * growth) for value in found]


def geometry(point, bodies, rates, dt):
    """The point's normal, lever arms and K over every geometry the step allows (A7.10).

    The manifold's own ranges, widened by how far the normal can turn and each offset
    move in a step.
    """
    turn, (shift_a, shift_b) = drift(point, bodies, rates, dt)
    manifold, i, j = point.manifold, point.a, point.b
    n = manifold.normal.widened_by(Vector(turn, turn))
    position = point.position
    r_a = (position - bodies[i].x).widened_by(Vector(shift_a, shift_a))
    r_b = (position - bodies[j].x).widened_by(Vector(shift_b, shift_b))
    line = point.line  # A7.5: the pushes' lines, as the universe has them
    rn_a = lever_arm(bodies[i], r_a, n, line)
    rn_b = lever_arm(bodies[j], r_b, n, line if line is None else -line)
    k = inverse_effective_mass(bodies[i], bodies[j], rn_a, rn_b, point.reaction)  # A4.3
    return n, rn_a, rn_b, k


def row(point, entries, n, rn_a, rn_b, reaction=1.0):
    """c, with the closing speed u = c . w over the island's velocities w (A7.9).

    +-n_x and +-n_y for a body's velocity, +-(r x n) for its spin; + for b and - for a.
    With reaction λ, a's entries are λ times: the row whose M^-1 times is the kick a unit
    impulse gives the island where the universe bends A4.3; λ = 1, c itself.
    """
    found = []
    for k, axis, _, _ in entries:
        entry = 0.0 * (METRE if axis == 2 else DIMENSIONLESS)
        for body, sign, rn in ((point.b, 1.0, rn_b), (point.a, -reaction, rn_a)):  # A4.3
            if body == k:
                entry = sign * (rn if axis == 2 else n[axis])
        found.append(entry)
    return found


def _kick_row(point, entries):
    """The row whose M^-1 times is the kick of a unit impulse at the point (A4.3)."""
    return row(point, entries, point.normal, point.rn_a, point.rn_b, point.reaction)


def reaction_spread(points, entries, reaction):
    """For each velocity, the width an uncertain reaction λ adds; zero where λ is exact (A4.3).

        j' = j K / (K_b + λ' K_a),   b's share j',   a's share λ' j'

    K_a = 1/m_a + (r_a x n)^2 / I_a, K_b the same for b. b's share falls as λ' grows and a's
    rises, so each reaches farthest at λ's ends (docs/notes/tier_notes/tier4.md, Re-openings, 2).
    A point with a static body keeps λ = 1 (k_a None) and adds none.
    """
    found = [0.0] * len(entries)
    if reaction.radius == 0.0:
        return found
    for point in points:
        if point.k_a is None:  # A4.3: a static body's pair keeps λ = 1
            continue
        j, k, k_a = point.impulse.value, point.k.value, point.k_a.value
        k_b = k - point.reaction * k_a
        ends = [j * k / (k_b + end * k_a) for end in (reaction.lower, reaction.upper)]
        width_b = max(abs(end - j) for end in ends)
        width_a = max(abs(end * j_end - point.reaction * j)
                      for end, j_end in zip((reaction.lower, reaction.upper), ends))  # fmt: skip
        for i, (body, axis, im, _) in enumerate(entries):
            for which, width, arm in (
                (point.a, width_a, point.rn_a),
                (point.b, width_b, point.rn_b),
            ):
                if body == which:
                    lever = arm if axis == 2 else point.normal[axis]
                    part = mul_up(up(width), bound(im), bound(lever), 1.0 + 8.0 * 2.0**-52)
                    found[i] = sum_up([found[i], part])
    return found


def drift(point, bodies, rates, dt):
    """How far, over one step, the normal can turn and each offset move (A7.10).

    Returns (turn, (shift_a, shift_b)), exact quantities. A move along n changes neither
    r x n nor the closing speed, so the point's slide along n is left out.
    """
    i, j = point.a, point.b
    manifold, contact_point = point.manifold, point.manifold.points[point.index]
    step = dt.upper
    turning, moving = [], []
    for k in (i, j):
        body = bodies[k]
        a, alpha = rates[k]
        turning.append(bound(body.omega) * step + 0.5 * bound(alpha) * step * step)
        moving.append(body.v.magnitude().upper * step + 0.5 * a.magnitude().upper * step * step)
    offsets = [(contact_point.position - bodies[k].x).magnitude().upper for k in (i, j)]
    turn = _turn(manifold, bodies, i, j, turning, moving, offsets)
    shifts = _shifts(contact_point, [bodies[i], bodies[j]], turn, turning, moving, offsets)
    if contact_point.clipped:  # a clipped point slides along its edge
        slide = moving[0] + moving[1] + turning[0] * offsets[0] + turning[1] * offsets[1]
        shifts = [s + slide for s in shifts]
    growth = 1.0 + 2.0**-48  # the floats' own rounding, a few operations each
    return Quantity(up(turn * growth), DIMENSIONLESS), tuple(
        Quantity(up(s * growth), METRE) for s in shifts
    )


def _shifts(contact_point, pair, turn, turning, moving, offsets):
    """How far each body's offset to the point can move in a step, before any slide (A7.10)."""
    own = []
    for side, body in enumerate(pair):
        shape = body.shape
        if hasattr(shape, "radius"):  # a disc's surface point turns with the normal
            own.append(shape.radius.upper * turn)
        else:  # a corner turns with its body
            own.append(turning[side] * offsets[side])
    owner = contact_point.owner
    if owner is None:  # two discs: each point is its disc's, along the line of centres
        return own
    shifts = [0.0, 0.0]
    shifts[owner] = own[owner]
    shifts[1 - owner] = own[owner] + moving[0] + moving[1]
    return shifts


def _turn(manifold, bodies, i, j, turning, moving, offsets):
    """How far the normal can turn in a step: a face's with its body; the line between two
    centres, or from a corner to a disc's centre, by twice its ends' motion over its length."""
    kind = manifold.normal_from[0]
    if kind == "face":
        return turning[manifold.normal_from[1]]
    ends = moving[0] + moving[1]
    if kind == "corner":
        corner = manifold.normal_from[1]
        ends += turning[corner] * offsets[corner]
    return 2.0 * ends / line_length(manifold, bodies, i, j)


def line_length(manifold, bodies, i, j):
    """The least length of the line the normal runs along (A7.10).

    Between two discs' centres, r_a + r_b + the separation; from a corner to a disc's
    centre, the disc's radius + the separation.
    """
    radii = [bodies[k].shape.radius.lower if hasattr(bodies[k].shape, "radius") else 0.0
             for k in (i, j)]  # fmt: skip
    length = sum(radii) + manifold.separation.lower
    if length <= 0.0:  # A7.10
        raise ValueError("the line of the normal has no length to turn about (A7.10)")
    return length


def _lag(rates, entries, dt):
    """Each velocity's change over one step: |a| dt or |alpha| dt, at the top of its range."""
    found = []
    for k, axis, _, _ in entries:
        a, alpha = rates[k]
        found.append(bound(alpha if axis == 2 else a[axis]) * dt.upper)
    return found


def _changes(state, bodies, entries):
    """The solve's change of each velocity of the island, on its own run."""
    found = []
    for k, axis, _, _ in entries:
        v, omega = state[k][0], state[k][1]
        before = nominal(bodies[k].omega) if axis == 2 else nominal(bodies[k].v[axis])
        found.append((omega if axis == 2 else v[axis]) - before)
    return found


def _nominal_velocities(bodies, entries):
    """The bodies' velocities before the solve, as plain values, in the order of `entries`."""
    return [
        nominal(bodies[k].omega) if axis == 2 else nominal(bodies[k].v[axis])
        for k, axis, _, _ in entries
    ]


def _point_effect(point, entries, c, k, w, lag=None, kick=None):
    """The change one impulse at the point gives each velocity, and its push max(-u, 0).

        (1 + e) max(-u, 0) M^-1 q^T / K,  u = c . w

    q, the kick's row, is c in our universe and c with a's entries λ times where A4.3 is
    bent. lag: if given, each velocity is first widened by its change over the lag.
    """
    kick = c if kick is None else kick
    u = None
    for j, (cj, value) in enumerate(zip(c, w)):
        if lag is not None:
            value = value.widened_by(Quantity(lag[j], value.dimension))
        term = cj * value
        u = term if u is None else u + term
    pushed = push(u)
    stretch = 1.0 + point.e
    return [stretch * pushed * im * qj / k for qj, (_, _, im, _) in zip(kick, entries)], pushed


def _entry(product, diagonal):
    """An entry of S = I - (1 + e) d c^T, from (1 + e) d_i c_j."""
    return 1.0 - product if diagonal else -product


def _closing_on(c, w):
    """The closing speed c . w."""
    u = None
    for cj, value in zip(c, w):
        term = cj * value
        u = term if u is None else u + term
    return u


def _solve(matrix, right):
    """x with matrix x = right, by Gaussian elimination with partial pivoting, in floats.

    None where a pivot falls below 1e-12 of the largest entry: the matrix has no inverse that
    floats can find.
    """
    n = len(right)
    if n == 0:
        return []
    rows = [list(r) + [value] for r, value in zip(matrix, right)]
    largest = max(abs(a) for r in matrix for a in r) or 1.0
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
