"""A light clock: a flash bouncing between two mirrors that move together, ticking once each
round trip; the mirrors may lie across the clock's motion, along it, or at any angle.

At rest it ticks every 2L/c (A13.1). Moving at v, with d the displacement from the first mirror
to the second in this frame, the flash leaves the first mirror at t = 0 and meets the second
after t1, when the second has moved on by v t1. The flash runs at c in this frame as in every
one (A13.1), so |d + v t1| = c t1:

    (c^2 - v^2) t1^2 - 2 (d · v) t1 - d · d = 0,   t1 = ((d · v) + √Δ)/(c^2 - v^2),

with Δ = (d · v)^2 + (c^2 - v^2)(d · d), the positive root. The way back, from the second mirror
to the first, has |-d + v t2| = c t2, so t2 = (-(d · v) + √Δ)/(c^2 - v^2), and one round trip is

    tick = t1 + t2 = 2√Δ/(c^2 - v^2).

Across the motion, d · v = 0 and |d| = L: tick = 2L/√(c^2 - v^2) = γ 2L/c, the diagonal of the
light clock's triangle. Along it, a mirror pair of rest length L lies L/γ apart in this frame
(length contraction, A13.4): √Δ = c L/γ and tick = 2 c (L/γ) γ^2/c^2 = γ 2L/c again. Any
orientation ticks every γ 2L0/c, L0 the mirrors' distance in their own frame,

    L0 = |d + (γ - 1)(d · n) n|,  n = v/|v|,

since the start and the return are two events on the first mirror's world line, a time γ 2L0/c
apart in a frame where it moves (A13.10). This is Michelson and Morley's interferometer: two arms
of equal rest length, one across and one along, return their flashes together.

Derivation: docs/notes/tier_notes/tier13b.md, "Time runs slow on a moving clock" and "Michelson and
Morley".
"""

TIER = (13, "b")  # the tier that introduced this module

import math

from mathematics.core.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    IndeterminateError,
    require,
    sqrt,
)
from mathematics.geometry.vector import Vector
from physics.relativity.special import lorentz
from mathematics.geometry.spacetime import C, event


def _vector(value, dimension, role):
    if not isinstance(value, Vector) or value.dimension != dimension:
        raise TypeError(f"{role} is a vector of {dimension}, not {value!r}")
    return value


class LightClock:
    """Two mirrors, the first at `place` at t = 0 and the second at place + across, both
    moving at `velocity`; a flash leaves the first at t = 0 (A13.1, A13.28).

    out, back: the flash's two crossings, t1 and t2; tick: one round trip, t1 + t2 = γ 2L0/c;
    proper_length: L0, the mirrors' distance in their own frame; mirrors(t), flash(t),
    flash_velocity(t): the clock at t; ticks(t): the round trips completed by t; tick_event(k):
    the k-th return, as an event."""

    __slots__ = ("place", "across", "velocity", "c", "length", "gamma", "out", "back", "tick",
                 "proper_length")  # fmt: skip

    def __init__(self, place, across, velocity, c=C):
        self.place = _vector(place, METRE, "a mirror's place")
        self.across = _vector(across, METRE, "the displacement between the mirrors")
        self.velocity = _vector(velocity, METRE_PER_SECOND, "a light clock's velocity")
        if len({len(place), len(across), len(velocity)}) != 1:
            raise ValueError("a light clock's place, mirrors and velocity share their axes")
        self.length = across.magnitude()
        if self.length.lower <= 0.0:  # A13.28: two mirrors surely apart
            raise ValueError(f"a light clock's mirrors are surely apart, not {self.length}")
        self.c = c
        self.gamma = lorentz.gamma_of_speed(velocity.magnitude(), c)  # A13.4: below c
        lean = velocity.dot(across)  # d · v
        room = c * c - velocity.dot(velocity)  # c^2 - v^2, above zero by A13.4
        root = sqrt(lean * lean + room * across.dot(across))  # √Δ
        self.out = (lean + root) / room  # A13.28: the flash meets the moving second mirror
        self.back = (root - lean) / room
        self.tick = self.out + self.back
        self.proper_length = self._proper_length()

    def _proper_length(self):
        """L0 = |d + (γ - 1)(d · n) n|: the boost to the mirrors' frame stretches the part of d
        along n by γ and leaves the part across unchanged (A13.4)."""
        speed = self.velocity.magnitude()
        if speed.upper == 0.0:
            return self.length
        if speed.lower <= 0.0:  # A13.28: the direction of a speed whose range holds zero is unknown
            raise IndeterminateError(f"a speed of {speed} has no sure direction")
        n = (1.0 / speed) * self.velocity
        return (self.across + ((self.gamma - 1.0) * n.dot(self.across)) * n).magnitude()

    def mirrors(self, t):
        """The two mirrors' places at t."""
        require(t, SECOND, "a moment")
        first = self.place + t * self.velocity
        return first, first + self.across

    def _leg(self, t):
        """(n, outward, share): the flash is in its n-th round trip, on its way out or back,
        `share` of the way along that crossing. The place is continuous where two crossings
        meet, so a leg chosen from t's nominal value gives a proven range on either side."""
        require(t, SECOND, "a moment")
        n = max(0, math.floor(t.value / self.tick.value))
        into = t - n * self.tick
        if into.value < self.out.value:
            return n, True, into / self.out
        return n, False, (into - self.out) / self.back

    def flash(self, t):
        """The flash's place at t: from the first mirror to where the second will be on the
        way out, from the second to where the first will be on the way back."""
        n, outward, share = self._leg(t)
        start = self.place + (n * self.tick) * self.velocity
        if outward:
            return start + share * (self.across + self.out * self.velocity)
        turn = start + self.out * self.velocity + self.across
        return turn + share * (self.back * self.velocity - self.across)

    def flash_velocity(self, t):
        """(d + v t1)/t1 on the way out, (v t2 - d)/t2 on the way back: speed c."""
        _, outward, _ = self._leg(t)
        if outward:
            return self.velocity + (1.0 / self.out) * self.across
        return self.velocity - (1.0 / self.back) * self.across

    def ticks(self, t):
        """The round trips completed by t; IndeterminateError where t's range or the tick's
        leaves the count undecided."""
        require(t, SECOND, "a moment")
        low = math.floor(t.lower / self.tick.upper)
        high = math.floor(t.upper / self.tick.lower)
        if low != high:
            raise IndeterminateError(f"at {t} the clock has ticked {low} or {high} times")
        return max(0, low)

    def tick_event(self, k):
        """The flash's k-th return to the first mirror, the event (c k tick, place)."""
        t = k * self.tick
        return event(t, self.place + t * self.velocity, self.c)

    def __repr__(self):
        return f"LightClock(L={self.length}, v={self.velocity}, tick={self.tick})"
