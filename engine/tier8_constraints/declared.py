"""The ranges a Tier 8 solve's result carries: estimated (A8.8).

The solve runs on nominal values. Its velocities are widened by the ranges they had before,
carried through the solve's derivative along its own run; by each row's residual, closed
by the Newton step to the exact solution of the rows that act; by each row's spread over
the geometries the ranges allow; by a sticking point that broke loose within the step
(A8.2) and a coefficient's own range; and, where a contact began within the step, by
Tier 7's lag (A7.10). A body's place is widened by the step's error, half its whole change
of velocity times the step, beyond what the step declared (A8.8). Derivation:
docs/tier_notes/tier8.md, "The ranges a solve carries".
"""

import math

from engine.tier0_kinematics_scalar.quantity import Quantity
from engine.tier1_vectors.vector import Vector
from engine.tier6_rotation.body import perpendicular
from engine.tier6_rotation.units import RADIAN_PER_SECOND
from engine.tier7_collision import declared as tier7
from engine.tier7_collision.impulse import inverse_effective_mass as point_inverse_mass
from engine.tier7_collision.impulse import lever_arm
from engine.tier7_collision.rounding import bound, mul_up, spread, sum_up, up
from engine.tier8_constraints.friction import STICKS
from engine.tier8_constraints.rows import FRICTION, JOINT, NORMAL, ROPE, arm, coefficients
from engine.tier8_constraints.rows import inverse_effective_mass, kicks

ROUNDING = 2.0**-53
ESTIMATED = "a constraint solved by passes, its ranges estimated"
STICK_SLIP = "a sticking point broke loose within the step"


def estimated(bodies, rows, units, pattern, entries, state, rates, dt, lagged):
    """The widths to declare on each velocity and the size its change can reach, and the
    reasons, in words (A8.8)."""
    size = len(entries)
    radii = [r for _, _, _, r in entries]
    lag = tier7._lag(rates, entries, dt) if lagged else [0.0] * size
    needed = [j for j in range(size) if radii[j] > 0.0 or lag[j] > 0.0]
    columns = derivative(rows, units, pattern, entries, needed)
    growth = 1.0 + 16.0 * (len(pattern) + 1) * size * ROUNDING  # the floats' own rounding
    carried = [up(growth * sum(abs(columns[j][i]) * radii[j] for j in needed)) for i in range(size)]
    behind = [
        up(growth * sum(abs(columns[j][i] - (1.0 if i == j else 0.0)) * lag[j] for j in needed))
        for i in range(size)
    ]  # A7.10: the solve's change over the lag, where a contact began within the step
    residual = unfinished(rows, entries)
    extra = [[] for _ in range(size)]
    reasons = [ESTIMATED]
    for row in rows:
        kick = kicks(row, entries)
        for i, part in enumerate(_spread(row, bodies, entries, rates, dt, lagged)):
            extra[i].append(part)
        for i, part in enumerate(_coefficient(row, kick)):
            extra[i].append(part)
        broke = _broke_loose(row, kick)
        if broke is not None:
            reasons += [] if STICK_SLIP in reasons else [STICK_SLIP]
            for i, part in enumerate(broke):
                extra[i].append(part)
    widths = [sum_up([carried[i], behind[i], residual[i]] + extra[i]) for i in range(size)]
    changes = tier7._changes(state, bodies, entries)
    reach = [sum_up([bound(changes[i]), widths[i]]) for i in range(size)]
    return widths, reach, reasons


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
        r_a = (normal.position - bodies[i].x).widened_by(Vector(shift_a, shift_a))
        r_b = (normal.position - bodies[j].x).widened_by(Vector(shift_b, shift_b))
    else:
        n = normal.manifold.normal
        r_a, r_b = normal.position - bodies[i].x, normal.position - bodies[j].x
    if row.kind == NORMAL:
        rn_a, rn_b = lever_arm(bodies[i], r_a, n), lever_arm(bodies[j], r_b, n)
        return n, rn_a, rn_b, point_inverse_mass(bodies[i], bodies[j], rn_a, rn_b)
    t = -perpendicular(n)
    return t, arm(r_a, t), arm(r_b, t), point_inverse_mass(bodies[i], bodies[j], arm(r_a, t),
                                                           arm(r_b, t))  # fmt: skip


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
        for body, sign, rn_w, rn in ((row.b, 1.0, rn_b, row.rn_b), (row.a, -1.0, rn_a, row.rn_a)):
            if body == k:
                along = rn_w if axis == 2 else d[axis]
                nominal_along = rn if axis == 2 else row.normal[axis]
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
    |a| dt^2 / 2 on each axis.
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
            stated = 0.5 * abs(body.a[axis]).lower * dt.lower * dt.lower
            places.append(Quantity(_beyond(mul_up(0.5, change, step), stated), v.dimension * dt.dimension))
        change = bound(omega_after - omega0)
        stated = 0.5 * abs(body.alpha).lower * dt.lower * dt.lower
        turn = Quantity(_beyond(mul_up(0.5, change, step), stated), (omega * dt).dimension)
        found.widening[k] = (Vector(*places), turn)


def _beyond(needed, stated):
    """needed less stated, never below zero, rounded up."""
    return up(max(needed - stated, 0.0)) if needed > stated else 0.0


__all__ = ["estimated", "record", "math"]
