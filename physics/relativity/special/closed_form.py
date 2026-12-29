"""The exact motion of a body under a constant force, and its limit, steady motion.

A constant force F on a body of rest mass m gives it a constant proper acceleration α = F/m,
and its proper velocity grows in a straight line, u(t) = u0 + α t. Its place and its proper
time then follow in closed form, a hyperbola along α and a catenary across it. The forms
below are arranged so that no two nearly equal numbers are subtracted (A13.5).

Derivation: docs/notes/tier_notes/tier13b.md, "A constant force".
"""

TIER = (13, "b")  # the tier that introduced this module

from mathematics.core.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    IndeterminateError,
    require,
    sqrt,
)
from mathematics.geometry.vector import Vector
from mathematics.special import hyperbolic as functions
from mathematics.geometry.spacetime import C


def _checked(vector, dimension, role):
    if not isinstance(vector, Vector) or vector.dimension != dimension:
        raise TypeError(f"{role} is a vector of {dimension}, not {vector!r}")
    return vector


def _is_zero(vector):
    """Whether every component is exactly zero, its range a point."""
    return all(p.value == 0.0 and p.radius == 0.0 for p in vector.components)


class ConstantForce:
    """A body that starts at x0 with proper velocity u0 and keeps proper acceleration `alpha`.

    With α the size of α, the parts of u0 along and across it, u∥ and u⊥, and W = γ c:

        u(t) = u0 + α t,   W(t) = √(c^2 + u⊥ · u⊥ + u∥(t)^2)
        x(t) = x0 + (c t (u∥ + u∥0)/((W + W0) α)) α + τ(t) u⊥
        τ(t) = (c/α) asinh(D),  D = α t (W0 - u∥0 (u∥ + u∥0)/(W + W0))/(c^2 + u⊥ · u⊥)

    alpha zero gives steady motion, x = x0 + (c t/W0) u0 and τ = c t/W0 (A13.6, A13.10)."""

    __slots__ = ("x0", "u0", "alpha", "c", "_size", "_along0", "_across", "_rest2", "_w0")

    def __init__(self, x0, u0, alpha, c=C):
        self.x0 = _checked(x0, METRE, "a starting place")
        self.u0 = _checked(u0, METRE_PER_SECOND, "a starting proper velocity")
        self.alpha = _checked(alpha, METRE_PER_SECOND_SQUARED, "a proper acceleration")
        self.c = c
        if _is_zero(alpha):
            self._size = None
            self._w0 = sqrt(c * c + u0.dot(u0))
            return
        size = alpha.magnitude()
        if size.lower <= 0.0:  # A0.11: a direction the ranges cannot fix
            raise IndeterminateError(f"a proper acceleration {alpha} whose size may be zero")
        self._size = size
        self._along0 = alpha.dot(u0) / size
        self._across = u0 - (self._along0 / size) * alpha
        self._rest2 = c * c + self._across.dot(self._across)
        self._w0 = sqrt(self._rest2 + self._along0 * self._along0)

    def proper_velocity(self, t):
        """u(t) = u0 + α t."""
        require(t, SECOND, "a time")
        return self.u0 + t * self.alpha

    def velocity(self, t):
        """v(t) = (c/W) u(t), W = γ c."""
        u = self.proper_velocity(t)
        return (self.c / sqrt(self.c * self.c + u.dot(u))) * u

    def proper_time(self, t):
        """τ(t), the time the body's own clock counts from t = 0 (A13.10)."""
        require(t, SECOND, "a time")
        if self._size is None:
            return (self.c / self._w0) * t
        along = self._along0 + self._size * t
        w = sqrt(self._rest2 + along * along)
        d = self._size * t * (self._w0 - self._along0 * (along + self._along0) / (w + self._w0))
        return (self.c / self._size) * functions.asinh(d / self._rest2)

    def position(self, t):
        """x(t)."""
        require(t, SECOND, "a time")
        if self._size is None:
            return self.x0 + ((self.c / self._w0) * t) * self.u0
        along = self._along0 + self._size * t
        w = sqrt(self._rest2 + along * along)
        reach = self.c * t * (along + self._along0) / ((w + self._w0) * self._size)
        return self.x0 + reach * self.alpha + self.proper_time(t) * self._across

    def state(self, t):
        """(x, u, τ) at t."""
        return self.position(t), self.proper_velocity(t), self.proper_time(t)
