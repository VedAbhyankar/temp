"""The ranges a Tier 8 solve's result carries: estimated (A8.8).

The solve runs on nominal values. Its velocities are widened by the ranges they had before,
carried through the solve's derivative along its own run; by each row's residual, closed
by the Newton step to the exact solution of the rows that act; by each row's spread over
the geometries the ranges allow; by a sticking point that broke loose within the step
(A8.2) and a coefficient's own range; and, where a contact began within the step, by
Tier 7's lag (A7.10). A body's place is widened by the step's error, half its whole change
of velocity times the step, beyond what the step declared (A8.8). Derivation:
docs/notes/tier_notes/tier8.md, "The ranges a solve carries".
"""

TIER = (8, "")  # the tier that introduced this module

import math

from mathematics.core.quantity import Quantity
from mathematics.geometry.vector import Vector
from physics.rotation.body import perpendicular
from physics.rotation.shapes import Disc
from mathematics.core.units_rotation import RADIAN_PER_SECOND
from physics.collision import declared as tier7
from physics.collision.impulse import inverse_effective_mass as point_inverse_mass
from physics.collision.impulse import lever_arm
from mathematics.core.rounding import bound, mul_up, spread, sum_up, up
from physics.constraints import within as within_step
from physics.constraints.friction import STICKS
from physics.constraints.rows import FRICTION, JOINT, NORMAL, ROPE, arm, coefficients
from physics.constraints.rows import along as direction_of
from physics.constraints.rows import inverse_effective_mass, kicks

ROUNDING = 2.0**-53
ESTIMATED = "a constraint solved by passes, its ranges estimated"
STICK_SLIP = "a sticking point broke loose within the step"


def estimated(bodies, rows, units, pattern, entries, state, rates, dt, lagged, turned=None,
              start=None):  # fmt: skip
    """The widths to declare on each velocity and the size its change can reach, the turned
    parts it leaves for the next step, and the reasons, in words (A8.8).

    start: body index -> (v, omega) when the step began, for each row's turn within the step.

    turned: (parts, floor) from the last solve (A8.8): each part a list over the entries, a
    piece of each velocity's error that is that vector times one number in [-1, 1], carried
    through the solve as the vector and not component by component; floor, the widths that
    solve declared, which each range must still hold. Derivation: docs/notes/tier_notes/tier8.md,
    "Why the joints' ranges grew".
    """
    size = len(entries)
    radii = [r for _, _, _, r in entries]
    turned = _within(turned, radii)
    rest = _rest(radii, turned)
    lag = tier7._lag(rates, entries, dt) if lagged else [0.0] * size
    needed = [j for j in range(size) if radii[j] > 0.0 or lag[j] > 0.0]
    columns = derivative(rows, units, pattern, entries, needed)
    growth = 1.0 + 16.0 * (len(pattern) + 1) * size * ROUNDING  # the floats' own rounding
    carried = [
        up(growth * (sum(abs(columns[j][i]) * rest[j] for j in needed)
                     + sum(abs(sum(columns[j][i] * part[j] for j in needed)) for part in turned)))
        for i in range(size)
    ]  # fmt: skip
    behind = [
        up(growth * sum(abs(columns[j][i] - (1.0 if i == j else 0.0)) * lag[j] for j in needed))
        for i in range(size)
    ]  # A7.10: the solve's change over the lag, where a contact began within the step
    residual = unfinished(rows, entries)
    extra = [[] for _ in range(size)]
    reasons = [ESTIMATED]
    for row in rows:
        kick = kicks(row, entries)
        for i, part in enumerate(_coefficient(row, kick)):
            extra[i].append(part)
        broke = _broke_loose(row, kick)
        if broke is not None:
            reasons += [] if STICK_SLIP in reasons else [STICK_SLIP]
            for i, part in enumerate(broke):
                extra[i].append(part)
    others = [[carried[i], behind[i], residual[i]] + extra[i] for i in range(size)]
    reach_geometric, parts = _with_turn(rows, bodies, entries, state, rates, dt, lagged, start,
                                        others)  # fmt: skip
    widths = [sum_up(others[i] + [reach_geometric[i]]) for i in range(size)]
    changes = tier7._changes(state, bodies, entries)
    reach = [sum_up([bound(changes[i]), widths[i]]) for i in range(size)]
    return widths, reach, (parts if not lagged else []), reasons


def _with_turn(rows, bodies, entries, state, rates, dt, lagged, start, others):
    """geometric's reach and turned parts, with each row's turn within the step (A8.8).

    The turn needs each velocity's whole change, which its own part widens. A width `own`
    is assumed for that part, and the part found is taken when it lies within it.
    """
    size = len(entries)
    found = geometric(rows, bodies, entries, state, rates, dt, lagged)
    if start is None or any(k not in start for k, _, _, _ in entries):
        return found  # a solve called alone, with no step around it
    plain = found[0]
    own = [0.0] * size
    for _ in range(8):
        assumed = [sum_up(others[i] + [plain[i], own[i]]) for i in range(size)]
        moving = within_step.motions(entries, state, start, assumed)
        turns = {id(row): within_step.turned_coefficients(row, bodies, moving, dt.upper)
                 for row in rows}  # fmt: skip
        found = geometric(rows, bodies, entries, state, rates, dt, lagged, turns)
        if all(f <= p + o for f, p, o in zip(found[0], plain, own)):  # A8.8: within the width
            return found
        own = [2.0 * max(f - p, 0.0) for f, p in zip(found[0], plain)]
    raise ValueError("a row's turn within the step did not settle (A8.8)")


def _within(turned, radii):
    """The turned parts the ranges still hold (A8.8). Between two solves a velocity's error is
    carried unchanged and its range only widens, so each range is at least the width the last
    solve declared. A range narrower than that has been set by an edit or another law since,
    and the parts are not used."""
    if not turned:
        return []
    parts, floor = turned
    if len(floor) != len(radii) or any(r < f for r, f in zip(radii, floor)):
        return []
    return parts


def _rest(radii, turned):
    """Each range less the turned parts' sizes on it, rounded up: what is carried component by
    component (A8.8)."""
    return [up(max(r - sum(abs(part[i]) for part in turned), 0.0)) if turned else r
            for i, r in enumerate(radii)]  # fmt: skip


def derivative(rows, units, pattern, entries, needed):
    """S, the solve's derivative along its run: column j is every velocity's change for a unit
    change of velocity j before the solve, the passes replayed with each clamp as it fell
    (A8.8). The warm start and the impulses removed are constant, and add nothing."""
    size = len(entries)
    c = {id(row): coefficients(row, entries) for row in rows}
    kick = {id(row): kicks(row, entries) for row in rows}
    columns = {}
    for j in needed:
        dw = [0.0] * size
        dw[j] = 1.0
        dp = {id(row): 0.0 for row in rows}
        for u, clamp in pattern:
            unit = units[u]
            if hasattr(unit, "rows"):
                changes = unit.replay([_dot(c[id(r)], dw) for r in unit.rows])
                for row, change in zip(unit.rows, changes):
                    dp[id(row)] += change
                    _kick(dw, kick[id(row)], change)
                continue
            row = unit
            du = _dot(c[id(row)], dw)
            if clamp == "zero":
                change, dp[id(row)] = -dp[id(row)], 0.0
            elif clamp in ("+", "-"):
                new = (1.0 if clamp == "+" else -1.0) * row.mu.value * dp[id(row.partner)]
                change, dp[id(row)] = new - dp[id(row)], new
            else:
                change = (_target_slope(row, j, c[id(row)]) - du) / row.k.value
                dp[id(row)] += change
            _kick(dw, kick[id(row)], change)
        columns[j] = dw
    return columns


def _target_slope(row, j, c):
    """d(target)/dw_j: -e c_j for a fresh approaching contact, whose target is -e u0."""
    if row.kind == NORMAL and not row.persistent and row.u0.value < 0.0:
        return -row.e.value * c[j]
    return 0.0


def _dot(c, w):
    return sum(a * b for a, b in zip(c, w))


def _kick(dw, kick, change):
    for i, value in enumerate(kick):
        dw[i] += value * change


def unfinished(rows, entries):
    """What the passes leave undone, as a change of each velocity, estimated (A7.7, A8.8).

    The Newton step to the exact solution of the rows that act, A dz = -r, A = J M^-1 J~^T,
    where a friction row at its bound moves with its normal row's impulse, +-mu; applied as
    M^-1 J~^T dz. Where A has no inverse, each row's residual is closed as though alone.
    """
    size = len(entries)
    active = [row for row in rows if _acts(row)]
    effective = {}
    for row in active:
        kick = kicks(row, entries)
        for friction in rows:
            if friction.kind == FRICTION and friction.partner is row and not _acts(friction):
                sign = 1.0 if friction.impulse.value > 0.0 else -1.0
                fk = kicks(friction, entries)
                kick = [a + sign * friction.mu.value * b for a, b in zip(kick, fk)]
        effective[id(row)] = kick
    c = {id(row): coefficients(row, entries) for row in active}
    residuals = [row.after.value - row.target.value for row in active]
    matrix = [[_dot(c[id(p)], effective[id(q)]) for q in active] for p in active]
    solved = tier7._solve(matrix, [-r for r in residuals])
    if solved is None:  # rows that repeat one another: the least change that closes them
        solved = tier7._solve(_regularised(matrix), [-r for r in residuals])
    if solved is None:  # each row alone
        found = [0.0] * size
        for row, r in zip(active, residuals):
            for i in range(size):
                found[i] += abs(effective[id(row)][i] * r / row.k.value)
    else:
        found = [
            abs(sum(effective[id(row)][i] * dz for row, dz in zip(active, solved)))
            for i in range(size)
        ]
    growth = 1.0 + 64.0 * (len(active) + 1) ** 3 * ROUNDING  # the floats' own rounding
    return [up(value * growth) for value in found]


def _system(rows, entries):
    """The rows that act, each one's kick M^-1 c~^T (a friction row at its bound moving with its
    normal row, +-mu), its coefficients c, and A = [c_p . kick_q] (A8.8)."""
    active = [row for row in rows if _acts(row)]
    effective = {}
    for row in active:
        kick = kicks(row, entries)
        for friction in rows:
            if friction.kind == FRICTION and friction.partner is row and not _acts(friction):
                sign = 1.0 if friction.impulse.value > 0.0 else -1.0
                fk = kicks(friction, entries)
                kick = [a + sign * friction.mu.value * b for a, b in zip(kick, fk)]
        effective[id(row)] = kick
    c = {id(row): coefficients(row, entries) for row in active}
    matrix = [[_dot(c[id(p)], effective[id(q)]) for q in active] for p in active]
    return active, effective, c, matrix


def geometric(rows, bodies, entries, state, rates, dt, lagged, turns=None):
    """How far the velocities after the solve can reach over the geometries the ranges allow
    (A8.8), to first order in the geometry's spread.

    The exact solve of the rows that act gives w' = w + M^-1 J^T A^-1 (t - J w). A change dJ
    of the rows moves it by dw' = (I - P) M^-1 dJ^T z - M^-1 J^T A^-1 dJ w', where z holds the
    rows' impulses and P = M^-1 J^T A^-1 J projects onto the directions the rows keep. The
    first term is each row's impulse along its ranged direction, less what the rows that act
    take back: a box resting flat on a floor rests at any tilt its range allows, and only the
    part no row holds (a sideways push where nothing grips) remains. The second is each row's
    rate over its ranged direction at the velocities after. Where A has no inverse, each
    row's spread is declared whole, as though no other row took any of it back.

    turns: id(row) -> (mean, end), the row's turn within the step (within.py): the impulse
    acts over the mean turn, and the rate is kept at the step's end (A8.8).
    """
    size = len(entries)
    pushes = [0.0] * size  # sum over rows of |M^-1 dJ^T z|, each velocity's reach
    rates_wide = []  # (row, |dJ w'|): each row's rate over its ranged direction
    after = [abs(state[k][0][axis].value) if axis < 2 else abs(state[k][1].value)
             for k, axis, _, _ in entries]  # fmt: skip
    after = [a + r for a, (_, _, _, r) in zip(after, entries)]
    for row in rows:
        d, rn_a, rn_b, _ = wide(row, bodies, rates, dt, lagged)
        mean, end = (turns or {}).get(id(row), ({}, {}))
        rate_reach = 0.0
        for index, (k, axis, im, _) in enumerate(entries):
            rate_reach += end.get((k, axis), 0.0) * after[index]  # A8.8: the row at the end
            for body, sign, rn_w, rn, side in ((row.b, 1.0, rn_b, row.rn_b, "b"),
                                               (row.a, -1.0, rn_a, row.rn_a, "a")):  # fmt: skip
                if body != k:
                    continue
                along = rn_w if axis == 2 else _ranged_along(d, side, axis)
                nominal_along = rn if axis == 2 else direction_of(row, side)[axis]
                reach = spread(along, nominal_along)  # |dc| on this velocity
                rate_reach += reach * after[index]
                if row.impulse.value != 0.0:
                    pushes[index] += mul_up(abs(row.impulse.value), im.value, reach)
        rates_wide.append((row, up(rate_reach)))
        if mean:  # A8.8: the impulse, and its change by the rate's reach, over its mean turn
            impulse = sum_up([abs(row.impulse.value), up(rate_reach / row.k.lower)])
            for index, (k, axis, im, _) in enumerate(entries):
                pushes[index] += mul_up(impulse, im.value, mean.get((k, axis), 0.0))
    active, effective, c, matrix = _system(rows, entries)
    if not active:
        return [up(p) for p in pushes], []
    columns = _solve_many(matrix, [[c[id(row)][j] for row in active] for j in range(size)])
    if columns is None:  # rows that repeat one another (two points and their friction)
        matrix = _regularised(matrix)
        columns = _solve_many(matrix, [[c[id(row)][j] for row in active] for j in range(size)])
    if columns is None:  # A singular: no row takes any of it back
        return [up(p) for p in pushes], []
    found = []
    for i in range(size):
        total = 0.0
        for j in range(size):  # |(I - P)_ij|, P_ij = sum_p kick_p[i] (A^-1 c_.j)_p
            p_ij = sum(effective[id(row)][i] * x for row, x in zip(active, columns[j]))
            total += abs((1.0 if i == j else 0.0) - p_ij) * pushes[j]
        found.append(total)
    reach = {id(row): r for row, r in rates_wide}
    units = _solve_many(matrix, [[1.0 if q is p else 0.0 for q in active] for p in active])
    turned = []  # each joint's or held contact's row: M^-1 J^T A^-1 e_p times its reach (A8.8)
    if units is not None:  # |M^-1 J^T A^-1| times each acting row's reach
        for p, column in zip(active, units):
            if reach[id(p)] == 0.0:
                continue
            shares = [sum(effective[id(row)][i] * x for row, x in zip(active, column))
                      for i in range(size)]  # fmt: skip
            for i in range(size):
                found[i] += abs(shares[i]) * reach[id(p)]
            if p.kind in (JOINT, ROPE) or p.persistent:  # A8.8, A8.23: a held contact's too
                turned.append([share * reach[id(p)] for share in shares])
    growth = 1.0 + 64.0 * (len(active) + size + 1) ** 3 * ROUNDING  # the floats' own rounding
    turned = [[value * (1.0 + 2.0**-45) for value in part] for part in turned]  # within found
    return [up(value * growth) for value in found], turned


def _regularised(matrix):
    """A + delta I, delta a 1e-9 share of A's largest diagonal entry: where rows repeat one
    another A has no inverse, but the change of velocity M^-1 J^T z its solutions give is
    one, the limit delta -> 0 of this one's, to a share of order delta (A8.8)."""
    delta = 1e-9 * max((abs(matrix[i][i]) for i in range(len(matrix))), default=1.0)
    return [[a + (delta if i == j else 0.0) for j, a in enumerate(r)] for i, r in enumerate(matrix)]


def _solve_many(matrix, rights):
    """x for each right side, matrix x = right, by one Gaussian elimination with partial
    pivoting, in floats; None where a pivot falls below 1e-12 of the largest entry."""
    n = len(matrix)
    rows = [list(r) + [right[i] for right in rights] for i, r in enumerate(matrix)]
    largest = max((abs(a) for r in matrix for a in r), default=1.0) or 1.0
    width = n + len(rights)
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(rows[r][col]))
        if abs(rows[pivot][col]) < 1e-12 * largest:
            return None
        rows[col], rows[pivot] = rows[pivot], rows[col]
        for r in range(col + 1, n):
            factor = rows[r][col] / rows[col][col]
            if factor != 0.0:
                for k in range(col, width):
                    rows[r][k] -= factor * rows[col][k]
    found = []
    for m in range(len(rights)):
        x = [0.0] * n
        for r in range(n - 1, -1, -1):
            x[r] = (rows[r][n + m] - sum(rows[r][k] * x[k] for k in range(r + 1, n))) / rows[r][r]
        found.append(x)
    return found


def _ranged_along(d, side, axis):
    """d[axis] of a row's direction over its ranges, for the body on `side`: a pair of the
    bodies' own (a pulley's) or the shared direction (A8.8)."""
    if isinstance(d, tuple):
        d = d[0] if side == "a" else d[1]
    return d[axis]


def _acts(row):
    """Whether a row is free of its clamp after the solve: a pushing contact, a pulling rope,
    a friction row inside its bound, a joint."""
    if row.kind in (NORMAL, ROPE):
        return row.impulse.value > 0.0 or row.residual.value < 0.0
    if row.kind == FRICTION:
        return abs(row.impulse.value) < row.mu.value * abs(row.partner.impulse.value)
    return True


def wide(row, bodies, rates, dt, lagged):
    """The row's direction, lever arms and K over every geometry its bodies' ranges allow; for
    a contact that began within the step, over the states the step passes through (A7.10)."""
    if row.kind == JOINT or row.kind == ROPE:
        return row.wide
    normal = row.partner if row.kind == FRICTION else row
    i, j = row.a, row.b
    if lagged and not normal.persistent and row.kind == NORMAL:
        return tier7.geometry(row, bodies, rates, dt)
    if lagged and not normal.persistent:
        n, _, _, _ = tier7.geometry(normal, bodies, rates, dt)
        turn, (shift_a, shift_b) = tier7.drift(normal, bodies, rates, dt)
        r_a = _rim(bodies[i], n, 1.0, normal.r_a,
                   (normal.position - bodies[i].x).widened_by(Vector(shift_a, shift_a)))  # A8.23
        r_b = _rim(bodies[j], n, -1.0, normal.r_b,
                   (normal.position - bodies[j].x).widened_by(Vector(shift_b, shift_b)))  # A8.23
    else:
        n = normal.manifold.normal
        r_a = _rim(bodies[i], n, 1.0, normal.r_a, normal.position - bodies[i].x)  # A8.23
        r_b = _rim(bodies[j], n, -1.0, normal.r_b, normal.position - bodies[j].x)  # A8.23
    if row.kind == NORMAL:
        rn_a, rn_b = lever_arm(bodies[i], r_a, n), lever_arm(bodies[j], r_b, n)
        return n, rn_a, rn_b, point_inverse_mass(bodies[i], bodies[j], rn_a, rn_b)
    t = -perpendicular(n)
    return t, arm(r_a, t), arm(r_b, t), point_inverse_mass(bodies[i], bodies[j], arm(r_a, t),
                                                           arm(r_b, t))  # fmt: skip


def _rim(body, n, side, used, offset):
    """The offset from a body's centre to its contact point, over every geometry its ranges
    allow (A8.23).

    A round body touches at its rim, on the normal through its centre (A7.5): from body a the
    point lies at +R n, from body b at -R n, whatever the centre's place. The offset is that
    one Vector relation, side R n, its range R's and the normal's alone. The point the row
    used nominally, the midpoint of the overlap, lies off the rim by half the depth along n;
    the range is widened by that gap, so that it holds the row's own arm. Any other shape's
    offset is the point less the centre, `offset`, each with its own range."""
    if not isinstance(getattr(body, "shape", None), Disc):
        return offset
    rim = (side * body.shape.radius) * n  # A8.23: the rim on the normal, a Vector relation
    gap = Vector(*(Quantity(up(abs(u.value - c.value) * (1.0 + 2.0**-50)), c.dimension)
                   for u, c in zip(used, rim)))  # fmt: skip
    return rim.widened_by(gap)


def _spread(row, bodies, entries, rates, dt, lagged):
    """How far the row's effect on each velocity can reach from its nominal one, over the
    geometries the ranges allow: its impulse scales as 1/K, along its ranged row (A8.8)."""
    if row.impulse.value == 0.0:
        return [0.0] * len(entries)
    d, rn_a, rn_b, k_wide = wide(row, bodies, rates, dt, lagged)
    impulse = row.impulse * (row.k / k_wide)
    found = []
    for k, axis, im, _ in entries:
        nominal_part = 0.0 * (row.impulse * im).dimension
        wide_part = None
        for body, sign, rn_w, rn, side in ((row.b, 1.0, rn_b, row.rn_b, "b"),
                                           (row.a, -1.0, rn_a, row.rn_a, "a")):
            if body == k:
                along = rn_w if axis == 2 else _ranged_along(d, side, axis)
                nominal_along = rn if axis == 2 else direction_of(row, side)[axis]
                wide_part = sign * impulse * im * along
                nominal_part = sign * row.impulse * im * nominal_along
        found.append(0.0 if wide_part is None else spread(wide_part, nominal_part))
    return found


def _coefficient(row, kick):
    """A friction row at its bound moves with its coefficient's range, |dmu| P_n, and a fresh
    contact with its restitution's, |de| |u0| / K (A8.1, A7.6)."""
    size = len(kick)
    if row.kind == FRICTION and not _acts(row) and row.mu.radius > 0.0:
        part = mul_up(row.mu.radius * 1.0000001, bound(row.partner.impulse))
        return [mul_up(part, abs(value)) for value in kick]
    if row.kind == NORMAL and not row.persistent and row.e.radius > 0.0:
        part = mul_up(row.e.radius, bound(row.u0), 1.0 / row.k.lower)
        return [mul_up(part, abs(value)) for value in kick]
    return [0.0] * size


def _broke_loose(row, kick):
    """A8.2: a point taken as sticking whose friction reached mu_s P_n slides for part of the
    step; the step's error is at most (mu_s - mu_k) P_n along the row."""
    if row.kind != FRICTION or row.state != STICKS or _acts(row):
        return None
    gap = row.friction.static.upper - row.friction.kinetic.lower
    part = mul_up(max(gap, 0.0), bound(row.partner.impulse))
    return [mul_up(part, abs(value)) for value in kick]


def record(found, bodies, moving, entries, state, widths, start, dt):
    """Each moving body's velocity and spin after, widened by the widths, and the widening of
    its place and angle where every row began before the step (A8.8).

    The constraint's force acts through the step, so the step's error is half its whole change
    of velocity times the step, |v_after - v_start| dt / 2, less what the step declared,
    |a| dt^2 / 2 on each axis. Euler's step widened the place by that bound's upper end
    (Quantity.widened_by), (|a| + a_r) dt^2 / 2, at least zero. Its lower end, |a| - a_r,
    falls below zero where a's range holds zero, and subtracting it would add to the widening.
    """
    for k in moving:
        at = [index for index, d in enumerate(entries) if d[0] == k]
        v, omega = state[k][0], state[k][1]
        speed = v.dimension
        v_after = v.widened_by(Vector(*(Quantity(widths[i], speed) for i in at[:2])))
        omega_after = omega.widened_by(Quantity(widths[at[2]], RADIAN_PER_SECOND))
        found.velocities[k] = (v_after, omega_after)
        body = bodies[k]
        v0, omega0 = start[k]
        step = dt.upper
        places = []
        for axis in range(2):
            change = bound(v_after[axis] - v0[axis])
            stated = _declared(body.a[axis], dt)  # A8.8: what Euler's step widened it by
            places.append(
                Quantity(_beyond(mul_up(0.5, change, step), stated), v.dimension * dt.dimension)
            )
        change = bound(omega_after - omega0)
        stated = _declared(body.alpha, dt)  # A8.8: what Euler's turn widened it by
        turn = Quantity(_beyond(mul_up(0.5, change, step), stated), (omega * dt).dimension)
        found.widening[k] = (Vector(*places), turn)


def _declared(a, dt):
    """What Euler's step added to a range, 1/2 |a| dt^2 at its upper end (A1.7), rounded down."""
    return 0.5 * bound(a) * dt.lower * dt.lower * (1.0 - 2.0**-50)


def _beyond(needed, stated):
    """needed less stated, at least zero, rounded up."""
    return up(max(needed - stated, 0.0)) if needed > stated else 0.0


__all__ = ["estimated", "record", "math"]
