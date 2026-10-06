"""Particle1D: a point on one straight line, described by kinematics alone.

Derivation: docs/tier_notes/tier0.md, "Forward Euler and its declared error".
"""

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    require,
)


class Particle1D:
    """A point moving along one straight line (A0.13).

    x: position, in m
    v: velocity, in m/s, positive toward +x
    a: acceleration, in m/s^2, held through each step

    Each is a Quantity, its dimension checked when it is set. The particle holds
    nothing else. It has no size and no second axis (A0.13). It has no mass, so two
    bodies dropped together fall together (A0.14). It has no clock, since time
    belongs to whoever steps it (A0.1).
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
        """Advance by dt with forward Euler, declaring the error it leaves out (A0.15, A0.16).

            x += v*dt, its range widened by 0.5*|a|*dt**2, with a held through the step
            v += a*dt

        The step reads x, v, a and dt alone, with nothing random (A0.3, A0.4).
        dt comes from the one clock and must be surely positive (A0.1, A0.17).
        """
        require(dt, SECOND, "a time step dt")
        if dt.lower <= 0.0:  # A0.17
            raise ValueError(f"time only steps forward: dt must be surely positive, not {dt!r}")
        truncation = 0.5 * abs(self._a) * dt * dt  # A0.16: Euler's error this step, a held (A0.15)
        self._x = (self._x + self._v * dt).widened_by(truncation)
        self._v = self._v + self._a * dt
