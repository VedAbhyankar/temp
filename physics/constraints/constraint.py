"""The constraint, named: a condition on the bodies' velocities kept by impulses along its rows.

Tier 7's contact was one; Tier 8 adds friction, joints and a memory. The solve groups the
constraints into islands of bodies they join, removes what the step already applied of the
last step's constraint forces, starts each persistent row from its impulse of the step
before (warm starting), and makes passes of sequential impulses, each row's total clamped
as its kind demands. The solve runs on nominal values; declared.py gives the ranges.
Derivation: docs/notes/tier_notes/tier8.md, "The solve, with a memory".
"""

TIER = (8, "")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, METRE, decimal
from mathematics.core.units_momentum import NEWTON_SECOND
from mathematics.core.units_rotation import ANGULAR_MOMENTUM
from physics.collision import declared as tier7_declared
from physics.collision.impulse import inverse_inertia, inverse_mass
from mathematics.core.rounding import nominal
from physics.collision.solver import BEGUN_BEFORE, CLOSING, ITERATIONS, SEVERAL
from physics.collision.solver import Resolution, _closing_undecided, _record_velocities
from physics.collision.solver import _totals
from physics.collision.static import StaticBody
from physics.constraints import declared
from physics.constraints.friction import SLIDES, STICKS
from physics.constraints.rows import FRICTION, JOINT, NORMAL, ROPE, along, apply, rate

CORRECTIONS = ("none", "projection", "baumgarte")
LOOSE = 1e-6  # m/s: a point still sliding this fast at its ceiling after the passes slides (A8.2)
FRACTION = decimal("0.2", DIMENSIONLESS)  # Baumgarte's fraction, box2d-lite's biasFactor (A8.7)
SLOP = decimal("0.00001", METRE)  # the overlap a contact keeps, so that it persists (A8.7)


class Constraint:
    """The base of every constraint: the bodies it joins, its rows, its memory (A8.4).

    carried: key -> the impulses its rows held at the end of the step before (A8.6)
    units: after prepare(), what one update of a pass acts on: a row or a block of rows
    """

    def __init__(self):
        self.carried, self.units = {}, []

    def joins(self):
        """The indices of the bodies it joins; None for a fixed point."""
        raise NotImplementedError

    def prepare(self, bodies, state, start, settings, dt):
        """Its units on the bodies' nominal geometry, each with its target (A8.4)."""
        raise NotImplementedError

    def impulses(self):
        """key -> what its rows hold after the solve, for the next step's warm start (A8.6)."""
        raise NotImplementedError

    def warm(self):
        """[(row, impulse)]: the rows its memory starts from, and their impulses (A8.6)."""
        return []

    def rows(self):
        """Its rows, a block's included, in the order solved."""
        found = []
        for unit in self.units:
            found += list(getattr(unit, "rows", (unit,)))
        return found

    def force(self, dt):
        """Each row's force, its impulse over the step (A8.10)."""
        return [(row, row.impulse / dt) for row in self.rows()]


class Settings:
    """How a scene's constraints are solved (A8.6, A8.7).

    iterations: passes a step; memory: warm starting and persistence; correction: "none",
    "projection" or "baumgarte"; fraction: Baumgarte's beta; slop: the overlap a contact
    keeps, in metres.
    """

    __slots__ = ("iterations", "memory", "correction", "fraction", "slop")

    def __init__(self, iterations=ITERATIONS, memory=False, correction="none", fraction=None,
                 slop=None):  # fmt: skip
        if not isinstance(iterations, int) or isinstance(iterations, bool) or iterations < 1:
            raise ValueError("the solver makes a whole number of passes, at least one (A7.7)")
        if correction not in CORRECTIONS:  # A8.7
            raise ValueError(f"a position correction is one of {CORRECTIONS}, not {correction!r}")
        self.iterations, self.memory, self.correction = iterations, bool(memory), correction
        self.fraction = FRACTION if fraction is None else fraction
        self.slop = SLOP if slop is None else slop


class Solution(Resolution):
    """What a solve did: Tier 7's Resolution, and what the next step needs.

    impulses: body index -> (linear impulse, angular impulse) its constraints gave it, for
    the force the next step applies (A8.10); carried: per constraint, key -> impulses;
    rows: every row, in the order solved.
    """

    def __init__(self):
        super().__init__()
        self.impulses, self.rows = {}, []
        self.undone = {}  # body index -> (dv_x, dv_y, domega): what the passes left undone (A8.8)
        self.turned = []  # each a {(body index, axis): part}: a turned part of the errors (A8.8)
        self.floor = {}  # (body index, axis) -> the width declared, which the parts lie within


def solve(bodies, constraints, dt, rates, start, applied=None, settings=None, turned=None):
    """Solve every island of constraints by sequential impulses, returning a Solution (A8.4).

    rates: (a, alpha) through the step for each body, for a fresh contact's lag (A7.10)
    start: body index -> (v, omega) when the step began, for sticking or sliding (A8.2)
    applied: body index -> (linear, angular) impulse the step already applied, the last
    step's constraint forces times dt (A8.6); removed before the warm start
    turned: (parts, floor), the last solve's Solution.turned and Solution.floor, where no
    edit has set a velocity since (A8.8)
    """
    settings = settings or Settings()
    applied = applied or {}
    found = Solution()
    for island in islands(bodies, constraints):
        _solve_island(
            found, bodies, [constraints[k] for k in island], dt, rates, start, applied, settings,
            turned,
        )  # fmt: skip
    return found


def islands(bodies, constraints):
    """The constraints grouped by the moving bodies they join (A7.8, A8.4).

    A static body or a fixed point joins nothing, since no impulse moves it.
    """
    parent = list(range(len(bodies)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def moving(constraint):
        return [k for k in constraint.joins() if k is not None and not static(bodies[k])]

    for constraint in constraints:
        joined = moving(constraint)
        for k in joined[1:]:
            parent[root(k)] = root(joined[0])
    groups = {}
    for index, constraint in enumerate(constraints):
        joined = moving(constraint)
        if joined:
            groups.setdefault(root(joined[0]), []).append(index)
    return list(groups.values())


def static(body):
    """Whether `body` is a `StaticBody` whose velocity remains zero under constraint impulses (A7.8)."""
    return isinstance(body, StaticBody)


def _solve_island(found, bodies, constraints, dt, rates, start, applied, settings, turned=None):
    """One island: its rows, the warm start, the passes, the declared ranges, the record."""
    moving = sorted(
        {k for c in constraints for k in c.joins() if k is not None and not static(bodies[k])}
    )
    state = {
        k: [bodies[k].v.nominal(), nominal(bodies[k].omega), inverse_mass(bodies[k]),
            inverse_inertia(bodies[k])]
        for k in moving
    }  # fmt: skip
    _remove_applied(state, applied, moving)
    begun = {k: [start[k][0], start[k][1]] for k in moving if k in start}
    units = []
    for constraint in constraints:
        units += constraint.prepare(bodies, state, begun, settings, dt)
    rows = [row for unit in units for row in getattr(unit, "rows", (unit,))]
    undecided = _undecided(bodies, constraints)
    before = _totals(bodies, moving, state)
    if settings.memory:
        for constraint in constraints:
            for row, impulse in constraint.warm():  # A8.6: the step before's impulse first
                row.impulse = nominal(impulse)  # the solve runs on nominal values (A8.8)
                apply(state, row, row.impulse)
    pattern, passes = _passes(units, state, settings.iterations)
    if _broke_loose(rows, state):  # A8.2: what static friction cannot hold slides, all the step
        more, after = _passes(units, state, settings.iterations)
        pattern, passes = pattern + more, passes + after
    for row in rows:
        _finish(state, row)
    limit = all(r.kind == NORMAL and not r.persistent and r.bias is None for r in rows)
    record = {"bodies": moving, "undecided": undecided, "before": before, "passes": passes}
    if limit:  # Tier 7's contact, the limit of no memory and no friction: its own ranges
        _tier7_ranges(found, bodies, constraints, rows, pattern, moving, state, rates, dt, record)
    else:
        _tier8_ranges(found, bodies, rows, units, pattern, moving, state, rates, start, dt, record,
                      turned, applied)  # fmt: skip
    record["after"] = _totals(bodies, moving, state)
    record["static"] = any(static(bodies[k]) for c in constraints for k in c.joins()
                           if k is not None)  # fmt: skip
    record["fixed"] = any(k is None for c in constraints for k in c.joins())
    record["points"] = sum(1 for r in rows if r.kind == NORMAL)
    record["constraints"] = constraints
    record["manifolds"] = [(c.a, c.b) for c in constraints if hasattr(c, "manifold")]
    found.rows += rows
    found.points += [r for r in rows if r.kind == NORMAL]
    found.islands.append(record)
    _impulses(found, rows, moving)


def _remove_applied(state, applied, moving):
    """Take out what the step applied of the last step's constraint forces, so that the warm
    start puts it back along this step's rows (A8.6)."""
    for k in moving:
        if k in applied:
            linear, angular = applied[k]
            v, omega, im, ii = state[k]
            state[k][0] = v - im * linear.nominal()
            state[k][1] = omega - nominal(angular) * ii


def _undecided(bodies, constraints):
    """What the ranges leave open, in words, in Tier 7's order: each manifold's, then whether
    each of its points closes (A7.6)."""
    found = []
    for constraint in constraints:
        manifold = getattr(constraint, "manifold", None)
        if manifold is None:
            continue
        found += [reason for reason in manifold.undecided if reason not in found]
        for row in constraint.rows():
            if row.kind == NORMAL and CLOSING not in found and _closing_undecided(bodies, row):
                found.append(CLOSING)  # A7.6
    return found


def _passes(units, state, iterations):
    """The passes over the units, each bringing a row's rate to its target, its total clamped
    as its kind demands (A7.6, A8.1, A8.4). Returns each update's unit and how it was
    clamped, for the declared error's replay, and the largest residual after each pass."""
    pattern, after_pass = [], []
    for _ in range(iterations):
        for k, unit in enumerate(units):
            pattern.append((k, _update(unit, state)))
        after_pass.append(_largest_residual(units, state))
    return pattern, after_pass


def _update(unit, state):
    """One update of one unit; returns its clamp: None, "zero", "+" or "-"."""
    if hasattr(unit, "rows"):  # a block of rows, solved together (A8.14)
        unit.update(state)
        return None
    row = unit
    change = nominal((row.target - rate(state, row)) / row.k)  # nominal values alone (A8.8)
    total = row.impulse + change
    clamp = None
    if row.kind in (NORMAL, ROPE):
        if total.value < 0.0:  # A7.6: the total impulse never pulls; a rope never pushes
            change, row.impulse, clamp = -row.impulse, 0.0 * NEWTON_SECOND, "zero"
        else:
            row.impulse = total
    elif row.kind == FRICTION and row.mu.value < 0.0:  # A8.3 bent: friction that pushes
        clamp = "+" if row.start.value < 0.0 else "-"  # along the sliding, |mu_k| P_n
        new = (1.0 if clamp == "+" else -1.0) * row.mu.value * row.partner.impulse
        change, row.impulse = new - row.impulse, new
    elif row.kind == FRICTION:
        bound = row.mu.value * row.partner.impulse  # A8.1: |P_t| <= mu P_n
        if total.value > bound.value:
            clamp, new = "+", bound
        elif total.value < -bound.value:
            clamp, new = "-", -bound
        else:
            new = total
        change, row.impulse = new - row.impulse, new
    else:
        row.impulse = total
    apply(state, row, change)
    return clamp


def _broke_loose(rows, state):
    """Each sticking point whose friction ends the passes at its ceiling, mu_s times its push,
    slides instead: static friction cannot hold it, so it slides from the step's start, and
    kinetic friction acts (A8.2). Returns whether any did."""
    loose = False
    for row in rows:
        if row.kind != FRICTION or row.state != STICKS or row.partner.impulse.value <= 0.0:
            continue
        ceiling = row.mu.value * row.partner.impulse.value
        moving = abs(rate(state, row).value) > LOOSE  # friction could not stop it
        if moving and abs(row.impulse.value) >= ceiling * (1.0 - 1e-12):  # A8.2: at its ceiling
            row.state, row.mu = SLIDES, row.friction.coefficient(SLIDES)
            loose = True
    return loose


def _largest_residual(units, state):
    """The largest |rate - target| among the rows a pass acts on, in m/s, nominal."""
    largest = 0.0
    for unit in units:
        for row in getattr(unit, "rows", (unit,)):
            gap = rate(state, row).value - row.target.value
            if row.kind in (NORMAL, ROPE) and row.impulse.value <= 0.0:
                gap = min(gap, 0.0)  # a point left separating needs nothing
            if row.kind == FRICTION and abs(row.impulse.value) >= row.mu.value * abs(
                row.partner.impulse.value
            ):
                continue  # a saturated friction row is at its bound
            largest = max(largest, abs(gap))
    return largest


def _finish(state, row):
    """The rate after the solve, and what it still lacks of its target (A7.7)."""
    row.after = rate(state, row)
    gap = row.after - row.target
    if row.kind in (NORMAL, ROPE):
        row.residual = gap if row.impulse.value > 0.0 else _below(gap)
    else:
        row.residual = gap


def _below(gap):
    return gap if gap.value < 0.0 else 0.0 * gap.dimension


def _tier7_ranges(found, bodies, constraints, rows, pattern, moving, state, rates, dt, record):
    """Tier 7's declared ranges for its limit: points with no memory and no friction (A7.9)."""
    fresh = all(getattr(c, "fresh", False) for c in constraints)
    reasons = ([SEVERAL] if len(rows) > 1 else []) + ([] if fresh else [BEGUN_BEFORE])
    reasons += record["undecided"]
    proven = not reasons
    dofs = tier7_declared.dofs(bodies, moving)
    flat = [(k, clamp == "zero") for k, clamp in pattern]
    if proven:
        widths, reach = tier7_declared.proven(rows[0], dofs, bodies, state, rates, dt)
    else:
        widths, reach = tier7_declared.estimated(rows, flat, dofs, bodies, state, rates, dt)
    _record_velocities(found, bodies, moving, dofs, state, widths, reach, dt)
    record["proven"], record["reasons"] = proven, reasons


def _tier8_ranges(found, bodies, rows, units, pattern, moving, state, rates, start, dt, record,
                  turned=None, applied=None):  # fmt: skip
    """Tier 8's declared ranges: estimated (A8.8)."""
    dofs = _without_applied(tier7_declared.dofs(bodies, moving), applied or {}, dt)
    lagged = any(r.kind == NORMAL and not r.persistent for r in rows)
    keys = [(k, axis) for k, axis, _, _ in dofs]
    mine = _turned_here(turned, keys)
    widths, reach, parts, reasons = declared.estimated(
        bodies, rows, units, pattern, dofs, state, rates, dt, lagged, mine, start
    )
    found.turned += [dict(zip(keys, part)) for part in parts]
    found.floor.update(zip(keys, widths))
    if lagged:  # A7.10: a fresh contact began within the step
        _record_velocities(found, bodies, moving, dofs, state, widths, reach, dt)
    else:  # A8.8: every row began before the step
        declared.record(found, bodies, moving, dofs, state, widths, start, dt)
    record["proven"], record["reasons"] = False, reasons + record["undecided"]
    undone = declared.unfinished(rows, dofs)  # A8.10: the force carried is known to this
    for k in moving:
        at = [i for i, d in enumerate(dofs) if d[0] == k]
        found.undone[k] = tuple(undone[i] for i in at)


def _without_applied(dofs, applied, dt):
    """Each velocity's range less what the last step's constraint force added to it (A8.8,
    A8.10). The solve takes that force's value out of the velocity exactly (_remove_applied),
    so its range has no part in the error of what is left: the velocity after the last solve
    and the step's other forces. The force's range covers the error the next validation sees,
    and is taken out here alone. The integrator added at least |F|'s range times dt over m;
    the part taken out is the impulse's range less what dt's own range gave it, rounded down."""
    found = []
    for k, axis, inverse, r in dofs:
        if k in applied:
            linear, angular = applied[k]
            part = linear[axis] if axis < 2 else angular
            share = abs(dt.radius / dt.value) * 2.0 + 2.0**-40  # dt's range, and rounding
            taken = (part.radius - abs(part.value) * share) * inverse.lower * (1.0 - 2.0**-40)
            if taken > 0.0:
                r = max(r - taken, 0.0)
        found.append((k, axis, inverse, r))
    return found


def _turned_here(turned, keys):
    """The last solve's turned parts that touch this island, over its entries, and the widths
    that solve declared on them (A8.8); None where there are none."""
    if not turned:
        return None
    parts, floor = turned
    here = set(keys)
    mine = [[part.get(key, 0.0) for key in keys] for part in parts if here & set(part)]
    if not mine:
        return None
    return mine, [floor.get(key, 0.0) for key in keys]


def _impulses(found, rows, moving):
    """Each moving body's linear and angular impulse from the island's rows (A8.10)."""
    for k in moving:
        linear, angular = None, None
        for row in rows:
            for body, sign, rn, side in ((row.b, 1.0, row.rn_b, "b"), (row.a, -1.0, row.rn_a, "a")):
                if body != k:
                    continue
                part = (sign * row.impulse) * along(row, side)  # A8.4 as bent: each body's own
                turn = sign * rn * row.impulse
                linear = part if linear is None else linear + part
                angular = turn if angular is None else angular + turn
        if linear is not None:
            found.impulses[k] = (linear, angular)


__all__ = [
    "ANGULAR_MOMENTUM", "CORRECTIONS", "Constraint", "JOINT", "Settings", "Solution", "islands",
    "solve",
]  # fmt: skip
