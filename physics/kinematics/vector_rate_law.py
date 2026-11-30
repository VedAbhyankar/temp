"""A point in a plane or in space whose velocity is given by its place, v = k r (A0.45, A1.14).

Tier 1's form of Tier 0's `RateParticle1D`: each axis takes that particle's own step, so the
motion along any one axis is bit for bit the line's. A line's body on a rate law, carried into
a plane or into space (re-opening of A0.47, Stop 1), moves along x with the other axes at zero.
Proof of the step's bound: tier0.md, "Methods and proofs", `rate_law.py`, step.
"""

TIER = (1, "")  # the tier that introduced this module

from mathematics.quantity import METRE, require
from mathematics.vector import Vector
from physics.kinematics.rate_law import PER_SECOND, RateParticle1D


class RateParticle:
    """r' = k r on each axis: x a vector in m, rate k in 1/s. v = k r and a = k^2 r are read."""

    __slots__ = ("_axes", "_rate")

    def __init__(self, x, rate):
        self._rate = require(rate, PER_SECOND, "a rate k")
        self.x = x

    @property
    def x(self):
        return Vector(*[axis.x for axis in self._axes])

    @x.setter
    def x(self, value):
        require(value.components[0], METRE, "a position x")
        self._axes = tuple(RateParticle1D(c, self._rate) for c in value.components)

    @property
    def rate(self):
        return self._rate

    @property
    def v(self):
        return self._rate * self.x

    @property
    def a(self):
        return self._rate * self._rate * self.x

    def step(self, dt):
        """Advance every axis by dt with the line's forward Euler step, its error declared (A0.45)."""
        for axis in self._axes:
            axis.step(dt)
