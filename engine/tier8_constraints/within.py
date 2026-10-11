"""A row's turn within the step: how far its direction and lever arms move while it acts (A8.8).

The solve applies each row's impulse along the row at the drifted places, and keeps its rate
there. The true force acts along the row as it turns through the step, and the true velocity
after keeps the row at the step's true end. Each bound here is a change of the row's
coefficients, |dc|, on each velocity: its mean over the step, which the impulse multiplies,
and its value at the step's end, which the velocity after multiplies. Derivation:
docs/tier_notes/tier8.md, "The impulse's turn within the step".
"""

from engine.tier0_kinematics_scalar.portable import compensated_sum
from engine.tier0_kinematics_scalar.quantity import IndeterminateError, Quantity
from engine.tier1_vectors.vector import Vector
from engine.tier7_collision import declared as tier7
from engine.tier7_collision.rounding import bound, up
from engine.tier8_constraints.rows import FRICTION, JOINT, ROPE

GROWTH = 1.0 + 2.0**-44  # the floats' own rounding, a few dozen operations each


class Motion:
    """A body's motion within the step, as bounds: speed, its change, spin, its change.

    speed: |v| at the step's start, its range's far end; change: |v(s) - v_start| at most,
    the whole step's change with both ends' ranges, the force taken as steady through the
    step (A8.8); spin, turn: the same for the spin.
    """

    __slots__ = ("speed", "change", "spin", "turn")

    def __init__(self, speed=0.0, change=0.0, spin=0.0, turn=0.0):
        self.speed, self.change, self.spin, self.turn = speed, change, spin, turn

    def mean_shift(self, offset, dt):
        """(1/dt) int |p(s) - p+| ds for a point at `offset` from the centre, p+ the drifted
        place: (|v| + |dv|) dt / 2 + |r| (|omega| + |domega|) dt / 2."""
        return 0.5 * dt * ((self.speed + self.change) + offset * (self.spin + self.turn))

    def largest_shift(self, offset, dt):
        """max |p(s) - p+| over the step: max(|v|, |dv|) dt + |r| max(|omega|, |domega|) dt."""
        return dt * (max(self.speed, self.change) + offset * max(self.spin, self.turn))

    def end_shift(self, offset, dt):
        """|p_end - p+|: the step's own error of the place, |dv| dt / 2 + |r| |domega| dt / 2."""
        return 0.5 * dt * (self.change + offset * self.turn)


def motions(entries, state, start, widths):
    """{body index: Motion} for each moving body of the island (A8.8).

    widths: each velocity's width after the solve, which the true change can reach.
    """
    found = {}
    for k in {k for k, _, _, _ in entries}:
        at = [i for i, entry in enumerate(entries) if entry[0] == k]
        v0, omega0 = start[k]
        speed, spin = v0.dimension, omega0.dimension
        v_after = state[k][0].widened_by(Vector(*(Quantity(widths[i], speed) for i in at[:2])))
        omega_after = state[k][1].widened_by(Quantity(widths[at[2]], spin))
        found[k] = Motion(
            v0.magnitude().upper, (v_after - v0).magnitude().upper,
            bound(omega0), bound(omega_after - omega0),
        )  # fmt: skip
    return found


def turned_coefficients(row, bodies, moving, dt):
    """(mean, end): each {(body index, axis): |dc|}, the row's coefficients' change on each
    velocity, its mean over the step and at the step's end (A8.8).

    A linear coefficient changes by the direction's turn |dd|, an angular one, r x d, by
    |dr| + |r| |dd|. A row of a fresh contact is left to Tier 7's drift (A7.10).
    """
    ends = _ends(row, bodies)
    if not ends:
        return {}, {}
    still = Motion()
    found = []
    for which in ("mean", "end"):
        direction, shifts = _turns(row, bodies, ends, moving, still, dt, which)
        part = {}
        for (k, offset), shift in zip(ends, shifts):
            if k is None or k not in moving:
                continue
            part[(k, 0)] = part[(k, 1)] = up(direction * GROWTH)
            part[(k, 2)] = up((shift + offset * direction) * GROWTH)
        found.append(part)
    return found[0], found[1]


def _ends(row, bodies):
    """[(body index, |r|)] at the row's two ends, a then b; a fixed point's |r| is 0."""
    if row.kind in (JOINT, ROPE):
        return [(k, 0.0 if r is None else r.magnitude().upper)
                for k, r in ((row.a, row.r_a), (row.b, row.r_b))]  # fmt: skip
    normal = row.partner if row.kind == FRICTION else row
    if not normal.persistent:
        return []  # A7.10: a fresh contact's geometry is widened by the step's drift
    return [(k, (normal.position - bodies[k].x).magnitude().upper) for k in (row.a, row.b)]


def _turns(row, bodies, ends, moving, still, dt, which):
    """(|dd|, [|dr| at each end]) for one kind of bound: the mean over the step or the end."""
    motion = [moving.get(k, still) if k is not None else still for k, _ in ends]
    if which == "mean":
        shifts = [m.mean_shift(offset, dt) for m, (_, offset) in zip(motion, ends)]
        arms = [0.5 * dt * offset * (m.spin + m.turn) for m, (_, offset) in zip(motion, ends)]
        reach = [m.largest_shift(offset, dt) for m, (_, offset) in zip(motion, ends)]
    else:
        shifts = [m.end_shift(offset, dt) for m, (_, offset) in zip(motion, ends)]
        arms = [0.5 * dt * offset * m.turn for m, (_, offset) in zip(motion, ends)]
        reach = shifts
    if row.kind in (JOINT, ROPE):
        if row.span is None:  # a pin's rows lie along the scene's axes and do not turn
            return 0.0, arms
        return _line_turn(row.span.lower, compensated_sum(shifts), compensated_sum(reach)), arms
    return _contact_turns(row, bodies, ends, motion, dt, which)


def _line_turn(span, shift, reach):
    """|dd| for a line of least length `span` whose ends move by `shift` in all, at most
    `reach` at any moment: 2 shift / (2 span - reach), by Dunkl and Williams (A8.8)."""
    room = 2.0 * span - reach
    if room <= 0.0:  # A0.11: the joint's anchors may meet within the step
        raise IndeterminateError("a joint's anchors may meet within the step (A8.8)")
    return 2.0 * shift / room


def _contact_turns(row, bodies, ends, motion, dt, which):
    """|dd| and |dr| for a contact's row: a face's normal turns with its body, a line's by
    its ends' motion; the point moves as Tier 7's drift has it (A7.10, A8.8)."""
    normal = row.partner if row.kind == FRICTION else row
    manifold = normal.manifold
    point = manifold.points[normal.index]
    half = 0.5 * dt
    if which == "mean":
        moving = [half * (m.speed + m.change) for m in motion]
        turning = [half * (m.spin + m.turn) for m in motion]
    else:
        moving = [half * m.change for m in motion]
        turning = [half * m.turn for m in motion]
    offsets = [offset for _, offset in ends]
    i, j = row.a, row.b
    if manifold.normal_from[0] != "face":
        reach = compensated_sum(dt * (max(m.speed, m.change) + o * max(m.spin, m.turn))
                    for m, o in zip(motion, offsets))  # fmt: skip
        if reach >= tier7.line_length(manifold, bodies, i, j):  # A8.8: Dunkl-Williams' room
            raise IndeterminateError("a contact's normal may turn past its line within the step")
    turn = tier7._turn(manifold, bodies, i, j, turning, moving, offsets)
    shifts = tier7._shifts(point, [bodies[i], bodies[j]], turn, turning, moving, offsets)
    if point.clipped:  # a clipped point slides along its edge (A7.10)
        slide = compensated_sum(moving) + compensated_sum(t * o for t, o in zip(turning, offsets))
        shifts = [s + slide for s in shifts]
    return turn, shifts


__all__ = ["Motion", "motions", "turned_coefficients"]
