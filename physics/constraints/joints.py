"""Joints: a distance joint, a rope, and a revolute joint, each a constraint on velocities.

A distance joint keeps two anchors a length apart, C = |p_b - p_a| - L, one row along the
line between them. A rope keeps them at most that far apart: it pulls and cannot push. A
revolute joint pins two anchors together, C = p_b - p_a, two rows solved as one block by
Cramer's rule. Either may hold a body to a fixed point. An ideal joint does no work: its
impulse lies along J^T, and its power is its impulse times its residual (A8.5).
Derivation: docs/notes/tier_notes/tier8.md, "Joints".
"""

TIER = (8, "")  # the tier that introduced this module

import math

from mathematics.core.quantity import DIMENSIONLESS, METRE, IndeterminateError
from mathematics.core.quantity import Quantity, require
from mathematics.geometry.vector import Vector, Vector2
from mathematics.core.units_momentum import NEWTON_SECOND
from physics.rotation.body import turned
from physics.collision.impulse import inverse_inertia, inverse_mass, square
from physics.collision.narrow import length
from mathematics.core.rounding import mul_up, nominal, sum_up, up
from physics.constraints.constraint import Constraint
from physics.constraints.rows import JOINT, ROPE, Row, apply, arm, coupling, rate
from physics.constraints.rows import inverse_effective_mass

ROUNDING = 2.0**-53
ALONG_X = Vector2(Quantity(1.0, DIMENSIONLESS), Quantity(0.0, DIMENSIONLESS))
ALONG_Y = Vector2(Quantity(0.0, DIMENSIONLESS), Quantity(1.0, DIMENSIONLESS))


class Anchor:
    """A point held by a joint: on a body, at `local` in its own frame; or fixed, at `place`."""

    __slots__ = ("body", "local", "place")

    def __init__(self, body=None, local=None, place=None):
        if (body is None) == (place is None):
            raise ValueError("an anchor is on a body or at a fixed place, one of the two")
        self.body, self.local, self.place = body, local, place
        require((local if body is not None else place)[0], METRE, "an anchor's place")

    def offset(self, bodies, ranged=False):
        """r, the anchor's offset from its body's centre in the scene's directions; None for a
        fixed point. Nominal, or with the body's ranges."""
        if self.body is None:
            return None
        theta = bodies[self.body].orientation
        return turned(self.local, theta if ranged else nominal(theta))

    def point(self, bodies, ranged=False, moved=None):
        """Where the anchor is now; `moved`: body index -> (dx, dtheta) a correction made."""
        if self.body is None:
            return self.place if ranged else self.place.nominal()
        body = bodies[self.body]
        x, theta = (
            (body.x, body.orientation) if ranged else (body.x.nominal(), nominal(body.orientation))
        )
        if moved and self.body in moved:
            dx, dtheta = moved[self.body]
            x, theta = x + dx, theta + dtheta
        return x + turned(self.local, theta)


class DistanceJoint(Constraint):
    """Two anchors kept `length` apart, C = |p_b - p_a| - L (A8.4, A8.5).

    first, second: Anchors; key: what names it from step to step.
    """

    kind = JOINT

    def __init__(self, first, second, length, key=None):
        super().__init__()
        require(length, METRE, "a joint's length")
        if length.lower < 0.0:
            raise ValueError(f"a joint's length is at least zero, not {length!r}")
        self.first, self.second, self.length, self.key = first, second, length, key

    def joins(self):
        return (self.first.body, self.second.body)

    def prepare(self, bodies, state, start, settings, dt):
        """Its one row along the line between the anchors (A8.4)."""
        row = Row(self.kind, self.first.body, self.second.body)
        row.key, row.persistent = (self.key, 0), True  # A8.6: a joint began before the step
        p_a, p_b = self.first.point(bodies), self.second.point(bodies)
        gap = p_b - p_a
        distance = length(gap)
        if distance.lower <= 0.0:  # A0.11: anchors that may coincide have no line between them
            raise IndeterminateError(
                "a distance joint's anchors may coincide: no line between them to pull along"
            )
        row.normal = ((1.0 / distance) * gap).nominal()
        row.place = p_a
        row.r_a, row.r_b = self.first.offset(bodies), self.second.offset(bodies)
        row.rn_a = None if row.r_a is None else arm(row.r_a, row.normal)
        row.rn_b = None if row.r_b is None else arm(row.r_b, row.normal)
        row.k = inverse_effective_mass(bodies, row)
        row.u0 = rate(state, row)
        row.target = 0.0 * row.u0.dimension
        if settings.correction == "baumgarte":  # A8.7: -beta C / dt
            row.bias = -settings.fraction * (distance - self.length) / dt
            row.target = row.target + row.bias
        row.wide = self._wide(bodies)
        ranged = self.second.point(bodies, True) - self.first.point(bodies, True)
        row.span = length(ranged)  # A8.8: the line's length over the ranges, for its turn
        self.units = [row]
        return self.units

    def _wide(self, bodies):
        """The row over every geometry the bodies' ranges allow (A8.8)."""
        gap = self.second.point(bodies, True) - self.first.point(bodies, True)
        d = direction_range(gap)
        r_a, r_b = self.first.offset(bodies, True), self.second.offset(bodies, True)
        probe = Row(self.kind, self.first.body, self.second.body)
        probe.normal = d
        probe.rn_a = None if r_a is None else arm(r_a, d)
        probe.rn_b = None if r_b is None else arm(r_b, d)
        return d, probe.rn_a, probe.rn_b, inverse_effective_mass(bodies, probe)

    def warm(self):
        impulse = self.carried.get((self.key, 0))
        return [] if impulse is None else [(self.units[0], impulse)]

    def impulses(self):
        return {(self.key, 0): self.units[0].impulse}

    def violation(self, bodies, moved=None):
        """C = |p_b - p_a| - L, nominal: how far the joint is from its length (A8.7)."""
        gap = self.second.point(bodies, moved=moved) - self.first.point(bodies, moved=moved)
        return length(gap) - self.length

    def power(self):
        """The joint's power, its impulse times its residual over the step, and its bound (A8.5).

        An ideal joint's impulse lies along J^T and does no work in a motion that keeps it:
        P (J v) = P r, with r the residual.
        """
        row = self.units[0]
        return row.impulse * row.residual


class RopeJoint(DistanceJoint):
    """A rope: its anchors at most `length` apart; it pulls and cannot push (A8.13)."""

    kind = ROPE

    def prepare(self, bodies, state, start, settings, dt):
        """A distance joint's row, turned so that a pull is an impulse above zero; none while
        the rope is slack, shorter than its length (A8.13)."""
        if self.violation(bodies).upper < 0.0:  # A8.13: a slack rope holds nothing
            self.units = []
            return self.units
        units = super().prepare(bodies, state, start, settings, dt)
        row = units[0]
        row.normal = -row.normal  # along p_a - p_b: a pull draws b toward a
        row.rn_a = None if row.r_a is None else arm(row.r_a, row.normal)
        row.rn_b = None if row.r_b is None else arm(row.r_b, row.normal)
        row.u0 = rate(state, row)
        if row.bias is not None:
            row.bias = -row.bias
        row.target = row.bias if row.bias is not None else 0.0 * row.u0.dimension
        d, rn_a, rn_b, k = row.wide
        row.wide = (-d, None if rn_a is None else -rn_a, None if rn_b is None else -rn_b, k)
        return units

    def warm(self):
        return super().warm() if self.units else []

    def impulses(self):
        return super().impulses() if self.units else {}


class PulleyJoint(Constraint):
    """A string over a fixed wheel, its ends on two bodies, held taut (A8.26).

    The wheel's centre is `axle`, its radius `radius`; the string leaves it at the tangent
    points t_1 = axle - R x and t_2 = axle + R x, so that bodies hang straight below them. The
    string's length is fixed: C = |p_1 - t_1| + |p_2 - t_2| - L, with the arc on the wheel
    absorbed in L (constant while the wheel is still). Its rate is n_1 . v_1 + n_2 . v_2, the
    unit vectors n_i = (p_i - t_i)/|p_i - t_i| along each free leg, one row with a direction
    for each body: body a's is -n_1 with the sign -1 of a, body b's is n_2 (rows.py, the
    directions per body). An ideal wheel (I = 0) adds no inertia; a massive one takes two rows
    (docs/notes/tier_notes/tier8.md, "The pulley").
    first, second: Anchors on the two bodies; axle: the wheel's centre, a fixed place.
    """

    kind = JOINT

    def __init__(self, first, second, axle, radius, length, key=None, wheel=None):
        super().__init__()
        require(length, METRE, "a pulley's string length")
        require(radius, METRE, "a pulley's radius")
        if length.lower < 0.0:
            raise ValueError(f"a string's length is at least zero, not {length!r}")
        if radius.lower <= 0.0:
            raise ValueError(f"a pulley's radius is above zero, not {radius!r}")
        self.first, self.second, self.axle, self.radius = first, second, axle, radius
        self.length, self.key = length, key
        self.wheel = wheel  # the wheel's body index: a massive wheel, two rows; None: ideal
        self.across = radius * ALONG_X  # R x: from the centre to the right tangent point
        self.tangent_1 = axle - self.across  # t_1: the free leg's end, left
        self.tangent_2 = axle + self.across  # t_2: the free leg's end, right

    def joins(self):
        if self.wheel is None:
            return (self.first.body, self.second.body)
        return (self.first.body, self.second.body, self.wheel)

    def _legs(self, bodies, ranged=False, moved=None):
        """The two free legs, from each tangent point to its body, as Vectors."""
        p_1 = self.first.point(bodies, ranged, moved)
        p_2 = self.second.point(bodies, ranged, moved)
        return p_1 - self.tangent_1, p_2 - self.tangent_2

    def prepare(self, bodies, state, start, settings, dt):
        """Its one row, with a direction for each body, and its ranges (A8.26); a massive
        wheel's two rows instead (A8.27)."""
        if self.wheel is not None:
            return self._prepare_wheel(bodies, state, settings, dt)
        leg_1, leg_2 = self._legs(bodies)
        d_1, d_2 = length(leg_1), length(leg_2)
        if d_1.lower <= 0.0 or d_2.lower <= 0.0:  # A0.11: an end on a tangent point has no leg
            raise IndeterminateError("a pulley's end may lie on its tangent: no leg to pull along")
        u_1 = ((1.0 / d_1) * leg_1).nominal()
        u_2 = ((1.0 / d_2) * leg_2).nominal()
        row = Row(self.kind, self.first.body, self.second.body)
        row.key, row.persistent = (self.key, 0), True  # A8.6: a joint began before the step
        row.normal = u_2  # A8.28: the string has no mass, its row's K is the bodies' alone
        row.dir_a, row.dir_b = -u_1, u_2  # body a's sign -1 makes its term u_1 . v_1
        row.place = self.first.point(bodies)
        row.r_a, row.r_b = self.first.offset(bodies), self.second.offset(bodies)
        row.rn_a = None if row.r_a is None else arm(row.r_a, row.dir_a)
        row.rn_b = None if row.r_b is None else arm(row.r_b, row.dir_b)
        row.k = inverse_effective_mass(bodies, row)
        row.u0 = rate(state, row)
        row.target = 0.0 * row.u0.dimension
        if settings.correction == "baumgarte":  # A8.7: -beta C / dt
            row.bias = -settings.fraction * self.violation(bodies) / dt
            row.target = row.target + row.bias
        row.wide = self._wide(bodies)
        row.span = None
        self.units = [row]
        return self.units

    def _prepare_wheel(self, bodies, state, settings, dt):
        """A massive wheel's two rows, one per leg, solved as a block (A8.27).

        With ω counterclockwise and each free leg's n_i, no slip gives n_1 . v_1 - R ω = 0 (the
        left leg runs down with the rim at its tangent) and n_2 . v_2 + R ω = 0 (the right leg
        runs up). Row 1 pushes the wheel with the lever -R, row 2 with -R from the other side;
        their shared wheel makes K_12 = -R^2 / I. Derivation: docs/notes/tier_notes/tier8.md,
        "The pulley with a mass".
        """
        leg_1, leg_2 = self._legs(bodies)
        n_1 = ((1.0 / leg_1.magnitude()) * leg_1).nominal()
        n_2 = ((1.0 / leg_2.magnitude()) * leg_2).nominal()
        minus_r = (-1.0) * self.radius
        r_1, r_2 = self.first.offset(bodies), self.second.offset(bodies)
        row_1 = Row(self.kind, self.first.body, self.wheel)
        row_1.key, row_1.persistent = (self.key, 0), True
        row_1.normal, row_1.dir_a, row_1.dir_b = n_1, (-1.0) * n_1, ZERO
        row_1.rn_a = None if r_1 is None else arm(r_1, row_1.dir_a)
        row_1.rn_b = minus_r
        row_2 = Row(self.kind, self.wheel, self.second.body)
        row_2.key, row_2.persistent = (self.key, 1), True
        row_2.normal, row_2.dir_a, row_2.dir_b = n_2, ZERO, n_2
        row_2.rn_a = minus_r
        row_2.rn_b = None if r_2 is None else arm(r_2, row_2.dir_b)
        rim_1 = (-1.0) * self.across  # t_1 - centre, on the wheel
        rim_2 = self.across  # t_2 - centre
        row_1.r_a, row_1.r_b = r_1, rim_1
        row_2.r_a, row_2.r_b = rim_2, r_2
        rows = [row_1, row_2]  # A8.27: no slip, n_1 . v_1 - R w = 0 and n_2 . v_2 + R w = 0
        for row in rows:
            row.place = self.first.point(bodies)
            row.k = self._wheel_k(bodies, row)
            row.u0 = rate(state, row)
            row.target = 0.0 * row.u0.dimension
            if settings.correction == "baumgarte":  # A8.7: each row takes half the string's -beta C / dt
                row.bias = -settings.fraction * self.violation(bodies) / (2.0 * dt)
                row.target = row.target + row.bias
        row_1.wide = self._wide_wheel(bodies, 0)
        row_2.wide = self._wide_wheel(bodies, 1)
        self.units = [Block(rows, block_inverse(bodies, rows))]
        return self.units

    def _wheel_k(self, bodies, row):
        """K for a row with the wheel: each body's translation enters by |dir|^2 / m, the wheel's
        by none (its centre is pinned), each body's turn by rn^2 / I (A8.27)."""
        total = None
        for k, rn in ((row.a, row.rn_a), (row.b, row.rn_b)):
            if k is None:
                continue
            body = bodies[k]
            part = inverse_inertia(body) * square(rn)  # A8.29: the axle adds no friction torque
            if k != self.wheel:
                part = inverse_mass(body) + part
            total = part if total is None else total + part
        return total

    def _wide_wheel(self, bodies, index):
        """One row of the wheel's pair over every geometry the ranges allow (A8.8, A8.27)."""
        leg_1, leg_2 = self._legs(bodies, ranged=True)
        r_1, r_2 = self.first.offset(bodies, True), self.second.offset(bodies, True)
        minus_r = (-1.0) * self.radius
        if index == 0:
            d_a = (-1.0) * direction_range(leg_1)
            probe = Row(self.kind, self.first.body, self.wheel)
            probe.dir_a, probe.dir_b = d_a, ZERO
            probe.rn_a = None if r_1 is None else arm(r_1, d_a)
            probe.rn_b = minus_r
            pair = (d_a, ZERO)
        else:
            d_b = direction_range(leg_2)
            probe = Row(self.kind, self.wheel, self.second.body)
            probe.dir_a, probe.dir_b = ZERO, d_b
            probe.rn_a = minus_r
            probe.rn_b = None if r_2 is None else arm(r_2, d_b)
            pair = (ZERO, d_b)
        return pair, probe.rn_a, probe.rn_b, self._wheel_k(bodies, probe)

    def _wide(self, bodies):
        """(directions, lever arms, K) over every geometry the ranges allow (A8.8). The
        directions are a pair, each body's own; the two bodies' K is the sum of its terms."""
        leg_1, leg_2 = self._legs(bodies, ranged=True)
        d_1, d_2 = direction_range(leg_1), direction_range(leg_2)
        d_a, d_b = (-1.0) * d_1, d_2
        r_a, r_b = self.first.offset(bodies, True), self.second.offset(bodies, True)
        probe = Row(self.kind, self.first.body, self.second.body)
        probe.dir_a, probe.dir_b = d_a, d_b
        probe.rn_a = None if r_a is None else arm(r_a, d_a)
        probe.rn_b = None if r_b is None else arm(r_b, d_b)
        return (d_a, d_b), probe.rn_a, probe.rn_b, inverse_effective_mass(bodies, probe)

    def impulses(self):
        if self.wheel is not None:
            return {row.key: row.impulse for row in self.units[0].rows}
        return {(self.key, 0): self.units[0].impulse}

    def warm(self):
        if self.wheel is not None:
            found = []
            for row in self.units[0].rows:
                impulse = self.carried.get(row.key)
                if impulse is not None:
                    found.append((row, impulse))
            return found
        impulse = self.carried.get((self.key, 0))
        return [] if impulse is None else [(self.units[0], impulse)]

    def violation(self, bodies, moved=None):
        """C = |p_1 - t_1| + |p_2 - t_2| - L, nominal: how far the string is from its length."""
        leg_1, leg_2 = self._legs(bodies, moved=moved)
        return length(leg_1) + length(leg_2) - self.length  # A8.26: the string's length, held

    def power(self):
        """Its power over the step, its impulse times its residual, per row (A8.5)."""
        if self.wheel is not None:
            first, second = self.units[0].rows
            return first.impulse * first.residual + second.impulse * second.residual
        row = self.units[0]
        return row.impulse * row.residual


class Block:
    """Two rows solved together: a revolute joint's, along the scene's x and y (A8.14).

    rows: the two rows; inverse: K^-1 as quantities, by Cramer's rule.
    """

    def __init__(self, rows, inverse):
        self.rows, self.inverse = rows, inverse

    def update(self, state):
        """Bring both rates to their targets at once: dP = K^-1 (target - u) (A8.14)."""
        first, second = self.rows
        gap = (first.target - rate(state, first), second.target - rate(state, second))
        (k11, k12), (k21, k22) = self.inverse
        changes = (nominal(k11 * gap[0] + k12 * gap[1]), nominal(k21 * gap[0] + k22 * gap[1]))
        for row, change in zip(self.rows, changes):
            row.impulse = row.impulse + change
            apply(state, row, change)

    def replay(self, du):
        """The changes for rate changes du, in floats, for the solve's derivative (A8.8)."""
        (k11, k12), (k21, k22) = self.inverse
        return (-(k11.value * du[0] + k12.value * du[1]), -(k21.value * du[0] + k22.value * du[1]))


class RevoluteJoint(Constraint):
    """Two anchors pinned together, C = p_b - p_a = 0: a hinge, or a pin to a fixed point
    (A8.4, A8.14)."""

    def __init__(self, first, second, key=None):
        super().__init__()
        self.first, self.second, self.key = first, second, key

    def joins(self):
        return (self.first.body, self.second.body)

    def prepare(self, bodies, state, start, settings, dt):
        """Its two rows as one block, K inverted by Cramer's rule (A8.14)."""
        r_a, r_b = self.first.offset(bodies), self.second.offset(bodies)
        place = self.first.point(bodies)
        rows = []
        for axis, along in enumerate((ALONG_X, ALONG_Y)):
            row = Row(JOINT, self.first.body, self.second.body)
            row.key, row.persistent, row.place = (self.key, axis), True, place
            row.normal, row.r_a, row.r_b = along, r_a, r_b
            row.rn_a = None if r_a is None else arm(r_a, along)
            row.rn_b = None if r_b is None else arm(r_b, along)
            row.k = inverse_effective_mass(bodies, row)
            row.u0 = rate(state, row)
            row.target = 0.0 * row.u0.dimension
            rows.append(row)
        if settings.correction == "baumgarte":  # A8.7: -beta C / dt on each axis
            gap = self.violation(bodies)
            for row, part in zip(rows, gap):
                row.bias = -settings.fraction * part / dt
                row.target = row.target + row.bias
        inverse = block_inverse(bodies, rows)
        wide = self._wide(bodies)
        for row, found in zip(rows, wide):
            row.wide = found
        self.units = [Block(rows, inverse)]
        return self.units

    def _wide(self, bodies):
        """Each row over every lever arm the bodies' ranges allow (A8.8)."""
        r_a, r_b = self.first.offset(bodies, True), self.second.offset(bodies, True)
        found = []
        for along in (ALONG_X, ALONG_Y):
            probe = Row(JOINT, self.first.body, self.second.body)
            probe.normal = along
            probe.rn_a = None if r_a is None else arm(r_a, along)
            probe.rn_b = None if r_b is None else arm(r_b, along)
            found.append((along, probe.rn_a, probe.rn_b, inverse_effective_mass(bodies, probe)))
        return found

    def warm(self):
        found = []
        for row in self.units[0].rows:
            impulse = self.carried.get(row.key)
            if impulse is not None:
                found.append((row, impulse))
        return found

    def impulses(self):
        return {row.key: row.impulse for row in self.units[0].rows}

    def violation(self, bodies, moved=None):
        """C = p_b - p_a, nominal: how far apart the pinned anchors have drifted (A8.7)."""
        return self.second.point(bodies, moved=moved) - self.first.point(bodies, moved=moved)

    def power(self):
        """Its power over the step, the sum over its rows of impulse times residual (A8.5)."""
        first, second = self.units[0].rows
        return first.impulse * first.residual + second.impulse * second.residual


def direction_range(gap):
    """d = g / |g| over every gap g its components' ranges allow, bounded by the turn of the
    line alone (A8.8). Derivation: docs/notes/tier_notes/tier8.md, "Why the joints' ranges grew".

    With g0 the nominal gap, d0 = g0 / |g0| and t0 at a right angle to it, a gap g = g0 + D
    has g . d0 >= |g0| - R and |g . t0| = |D . t0| <= T, where R = sum |d0_i| r_i and
    T = sum |t0_i| r_i over the components' reaches r_i. So the line turns by an angle a with
    sin a <= tan a <= s = T / (|g0| - R), and |d_i - d0_i| <= (1 - cos a) |d0_i| + sin a |t0_i|
    <= s^2 |d0_i| + s |t0_i|. A reach along the line, R, enters only through |g0| - R: the
    interval quotient g / |g| counted it again in each component, and a place's range along
    the joint, which the joint keeps, widened the direction as much as one across it.
    """
    centre = [c.value for c in gap]
    size = math.hypot(*centre)
    reach = [up(max(c.upper - v, v - c.lower, 0.0)) for c, v in zip(gap, centre)]
    if size == 0.0 or len(centre) != 2:
        return (1.0 / length(gap)) * gap
    d0 = [v / size for v in centre]
    t0 = [-d0[1], d0[0]]
    along = sum_up([mul_up(abs(a), r) for a, r in zip(d0, reach)])
    across = sum_up([mul_up(abs(a), r) for a, r in zip(t0, reach)])
    room = (size - along) * (1.0 - 2.0**-50)  # |g0| - R, rounded down
    if room <= 0.0:  # A0.11: anchors that may coincide have no line between them
        raise IndeterminateError(
            "a distance joint's anchors may coincide: no line between them to pull along"
        )
    s = up(up(across / room) * (1.0 + 2.0**-50))
    if s >= 1.0:  # the line may turn past a right angle: the quotient's own range
        return (1.0 / length(gap)) * gap
    radius = [sum_up([mul_up(s, s, abs(a)), mul_up(s, abs(b))]) for a, b in zip(d0, t0)]
    radius = [sum_up([r, 4.0 * ROUNDING]) for r in radius]  # d0's own rounding, |d0_i| <= 1
    return Vector(*(Quantity(a, DIMENSIONLESS, r) for a, r in zip(d0, radius)))


ZERO = Vector2(Quantity(0.0, DIMENSIONLESS), Quantity(0.0, DIMENSIONLESS))


def block_inverse(bodies, rows):
    """K^-1 for two rows, by Cramer's rule, with ranges (A8.14).

    Each term of K, (1/m) 1 + (1/I) [r_y^2, -r_x r_y; -r_x r_y, r_x^2], is positive
    semidefinite, so det K >= (1/m_a + 1/m_b)^2 > 0 where a body moves.
    """
    first, second = rows
    k11, k22 = first.k, second.k
    k12 = coupling(bodies, first, second)
    det = k11 * k22 - k12 * k12
    if det.lower <= 0.0:  # A8.14: a moving pair's block is never singular
        raise IndeterminateError(
            f"a revolute joint's block has a determinant {det!r} that may be zero (A8.14)"
        )
    return ((k22 / det, -k12 / det), (-k12 / det, k11 / det))


__all__ = [
    "ALONG_X", "ALONG_Y", "Anchor", "Block", "DistanceJoint", "NEWTON_SECOND", "PulleyJoint",
    "RevoluteJoint", "RopeJoint", "Vector", "block_inverse",
]  # fmt: skip
