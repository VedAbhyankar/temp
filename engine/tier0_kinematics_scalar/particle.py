"""Particle1D: a point on one straight line, described by kinematics alone."""

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    require,
)


class Particle1D:
    """A point moving along one straight line (A0.13).

    x: position along the line, a quantity in m
    v: velocity along the line, in m/s, positive toward +x
    a: acceleration along the line, in m/s^2, held constant through each step

    Each is a Quantity, checked for its dimension whenever it is set. The
    slots hold these three and nothing more: no size, no second axis (A0.13),
    no mass or anything else that could make two bodies dropped together fall
    apart (A0.14), and no clock: time belongs to whoever steps it (A0.1).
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
        velocity gains a*dt (A0.16). Over a step the acceleration is the one
        held at its start (A0.15), and the exact motion moves the position by
        v*dt + 0.5*a*dt**2: Euler misses the last term, and adds a bound on it,
        0.5*|a|*dt**2, to the position's range and leaves the position uncorrected. The
        velocity's update is the exact motion's own, so it carries rounding
        alone. Over many steps the position's range grows by 0.5*|a|*t*dt, the
        error, proportional to dt, that halving dt halves.

        The step reads the particle's own x, v, a and the dt it is given, and
        nothing else (A0.3): plain arithmetic, nothing random, no hidden state
        (A0.4). The time step comes from outside, so one clock can drive every
        particle (A0.1), and it must be surely positive (A0.17).
        """
        require(dt, SECOND, "a time step dt")
        if dt.lower <= 0.0:  # A0.17
            raise ValueError(f"time only steps forward: dt must be surely positive, not {dt!r}")
        truncation = 0.5 * abs(self._a) * dt * dt  # A0.16: Euler's error this step, a held (A0.15)
        self._x = (self._x + self._v * dt).widened_by(truncation)
        self._v = self._v + self._a * dt
