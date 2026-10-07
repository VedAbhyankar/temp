"""A light clock: a flash bouncing between two mirrors held a distance L apart across the
clock's motion, ticking once each round trip.

At rest it ticks every 2L/c (A13.1). Moving at v, the mirrors stay L apart: a boost changes
only the part of a displacement along its velocity (lorentz.Boost: x' = x + ((w · x)/(γ + 1)) w
- (ct) w, and w · x = 0 across the motion), so the length across is the same in every frame
moving along v. The flash leaves the first mirror and must meet the second, which has moved
on by v t/2 when the flash arrives at t/2. The flash runs at c in this frame as in every one
(A13.1), along the hypotenuse of the triangle with legs L across and v t/2 along:

    (c t/2)^2 = L^2 + (v t/2)^2,  so  t = 2L/√(c^2 - v^2) = γ 2L/c.

The moving clock ticks γ times slower than the clock at rest: time dilation, read from light's
speed alone. On its way out the flash moves at v + (2/t) L n, n the unit vector across, of
speed √(v^2 + (2L/t)^2) = √(v^2 + c^2 - v^2) = c.

Derivation: docs/tier_notes/tier13b.md, "Time runs slow on a moving clock".
"""

import math

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    IndeterminateError,
    require,
)
from engine.tier1_vectors.vector import Vector
from engine.tier13b_relativity import lorentz
from engine.tier13b_relativity.spacetime import C, event


def _vector(value, dimension, role):
    if not isinstance(value, Vector) or value.dimension != dimension:
        raise TypeError(f"{role} is a vector of {dimension}, not {value!r}")
    return value


class LightClock:
    """Two mirrors, the first at `place` at t = 0 and the second at place + across, both
    moving at `velocity`; a flash leaves the first at t = 0 (A13.1, A13.28).

    tick: one round trip, γ 2L/c; mirrors(t), flash(t), flash_velocity(t): the clock at t;
    ticks(t): the round trips completed by t; tick_event(k): the k-th return, as an event."""

    __slots__ = ("place", "across", "velocity", "c", "length", "gamma", "tick")

    def __init__(self, place, across, velocity, c=C):
        self.place = _vector(place, METRE, "a mirror's place")
        self.across = _vector(across, METRE, "the displacement between the mirrors")
        self.velocity = _vector(velocity, METRE_PER_SECOND, "a light clock's velocity")
        if len({len(place), len(across), len(velocity)}) != 1:
            raise ValueError("a light clock's place, mirrors and velocity share their axes")
        self.length = across.magnitude()
        if self.length.lower <= 0.0:  # A13.28: two mirrors surely apart
            raise ValueError(f"a light clock's mirrors are surely apart, not {self.length}")
        lean = velocity.dot(across)
        if not lean.lower <= 0.0 <= lean.upper:  # A13.28: the mirrors lie across the motion
            raise ValueError(
                "a light clock's mirrors lie across its motion, so a boost along it leaves "
                f"their distance unchanged; v · L = {lean} (A13.28)"
            )
        self.c = c
        self.gamma = lorentz.gamma_of_speed(velocity.magnitude(), c)  # A13.4: below c
        self.tick = self.gamma * (2.0 * self.length) / c

    def mirrors(self, t):
        """The two mirrors' places at t."""
        require(t, SECOND, "a moment")
        first = self.place + t * self.velocity
        return first, first + self.across

    def _leg(self, t):
        """(k, share): the flash is on its k-th crossing, `share` of the way along it. The
        place is continuous where two crossings meet, so a k chosen from t's nominal value
        gives a proven range on either side of a turn."""
        require(t, SECOND, "a moment")
        half = 0.5 * self.tick
        k = max(0, math.floor(t.value / half.value))
        return k, (t - k * half) / half

    def flash(self, t):
        """The flash's place at t: out across on even crossings, back on odd ones."""
        k, share = self._leg(t)
        offset = share * self.across if k % 2 == 0 else (1.0 - share) * self.across
        return self.place + t * self.velocity + offset

    def flash_velocity(self, t):
        """v + (2/tick) L n on the way out, v - (2/tick) L n on the way back: speed c."""
        k, _ = self._leg(t)
        sign = 1.0 if k % 2 == 0 else -1.0
        return self.velocity + (sign * 2.0 / self.tick) * self.across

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
