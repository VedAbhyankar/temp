"""Particle1D: a point on one straight line, described by kinematics alone.

Derivation: docs/notes/tier_notes/tier0.md, "Forward Euler and its declared error".
"""

TIER = (0, "")  # the tier that introduced this module

from mathematics.enforcement import INPUT, decide, enforce
from mathematics.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    Quantity,
    require,
)


class Particle1D:
    """A point moving along one straight line (A0.13).

    x: position, in m
    v: velocity, in m/s, positive toward +x
    a: acceleration, in m/s^2, held through each step

    Each is a Quantity whose dimension is checked when it is set. The particle holds
    nothing else: no size or second axis (A0.13), no mass (A0.14), no clock (A0.1).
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
        """Advance by dt with forward Euler, declaring the error it leaves out (A0.16).

            x += v*dt, its range widened by 0.5*|a|*dt**2
            v += a*dt

        a is held through the step (A0.15). The step reads x, v, a and dt alone (A0.3, A0.4).
        dt comes from the one clock and must be surely positive (A0.1, A0.17).
        """
        require(dt, SECOND, "a time step dt")  # A0.2: the step is the one discreteness; its error is declared
        enforce("A0.17", decide(dt, ">", Quantity(0.0, SECOND)),  # A0.17: dt surely positive
                f"time only steps forward: dt must be surely positive, not {dt!r}", ValueError, lift=INPUT)  # fmt: skip
        truncation = 0.5 * abs(self._a) * dt * dt  # A0.16: Euler's error this step, a held (A0.15)
        self._x = (self._x + self._v * dt).widened_by(truncation)
        self._v = self._v + self._a * dt
