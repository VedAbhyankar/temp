"""Particle1D: a point on one straight line, described by kinematics alone."""

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    require,
)


class Particle1D:
    """A point moving along one straight line.

    x: position along the line, a quantity in m
    v: velocity along the line, in m/s, positive toward +x
    a: acceleration along the line, in m/s^2, held constant through each step

    Each is a Quantity, checked for its dimension whenever it is set. A
    particle has no size, no mass (mass does not exist at Tier 0) and no clock
    of its own: time belongs to whoever steps it.
    """

    __slots__ = ("_x", "_v", "_a")

    def __init__(self, x, v, a):
        self.x = x
        self.v = v
        self.a = a

    @property
    def x(self):
        return self._x

    @x.setter
    def x(self, value):
        self._x = require(value, METRE, "a position x")

    @property
    def v(self):
        return self._v

    @v.setter
    def v(self, value):
        self._v = require(value, METRE_PER_SECOND, "a velocity v")

    @property
    def a(self):
        return self._a

    @a.setter
    def a(self, value):
        self._a = require(value, METRE_PER_SECOND_SQUARED, "an acceleration a")

    def step(self, dt):
        """Advance dt (a time, surely positive) by forward (explicit) Euler.

        The position moves at the velocity the step begins with, then the
        velocity gains a*dt. Over a step of constant acceleration the exact
        motion moves the position by v*dt + 0.5*a*dt**2: Euler misses the last
        term, and adds a bound on it, 0.5*|a|*dt**2, to the position's range.
        The velocity's update is the exact motion's own, so it carries
        rounding alone. Over many steps the position's range grows by
        0.5*|a|*t*dt: the error, proportional to dt, that halving dt halves.
        """
        require(dt, SECOND, "a time step dt")
        if dt.lower <= 0.0:
            raise ValueError(f"time only steps forward: dt must be surely positive, not {dt!r}")
        truncation = 0.5 * abs(self._a) * dt * dt
        self._x = (self._x + self._v * dt).widened_by(truncation)
        self._v = self._v + self._a * dt
