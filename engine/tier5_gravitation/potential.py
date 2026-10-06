"""Forces from potentials, derived exactly (A5.4).

A force that comes from a potential energy U(x) is its negative gradient,
F = -grad U. The engine differentiates U forward, in its own interval
arithmetic: each quantity carries, beside its value, its slope with respect to
one coordinate (a dual number), and every operation carries the slope by the
rules of calculus, each rounding counted. So the gradient is the derivative's
exact value within its range, with no step to choose
and no error to guess, as a difference quotient would need.
"""

from engine.tier0_kinematics_scalar import quantity as q
from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, IndeterminateError, Quantity
from engine.tier1_vectors.vector import Vector


class Dual(Quantity):
    """A quantity with its slope along one coordinate: d(value)/dx."""

    __slots__ = ("slope",)

    @staticmethod
    def of(value, slope):
        dual = object.__new__(Dual)
        q._set(dual, value.value, value.dimension, value.radius)
        object.__setattr__(dual, "slope", slope)
        return dual

    def _plain(self):
        return q._make(self.value, self.dimension, self.radius)

    def __add__(self, other):
        if isinstance(other, Dual):
            return Dual.of(self._plain() + other._plain(), self.slope + other.slope)
        return Dual.of(self._plain() + other, self.slope)

    __radd__ = __add__

    def __neg__(self):
        return Dual.of(-self._plain(), -self.slope)

    def __sub__(self, other):
        if other is self:
            zero = self._plain() - self._plain()
            return Dual.of(zero, self.slope - self.slope)
        return self + (-other)

    def __rsub__(self, other):
        return (-self) + other

    def __mul__(self, other):
        if isinstance(other, Dual):
            value = self._plain() * other._plain()
            return Dual.of(value, self.slope * other._plain() + self._plain() * other.slope)
        if isinstance(other, Vector):
            return NotImplemented
        return Dual.of(self._plain() * other, self.slope * other)

    __rmul__ = __mul__

    def __truediv__(self, other):
        if isinstance(other, Dual):
            below = other._plain()
            slope = (self.slope * below - self._plain() * other.slope) / (below * below)
            return Dual.of(self._plain() / below, slope)
        return Dual.of(self._plain() / other, self.slope / other)

    def __rtruediv__(self, other):
        below = self._plain()
        return Dual.of(other / below, -(other * self.slope) / (below * below))

    def __abs__(self):
        if self.lower <= 0.0 <= self.upper:
            raise IndeterminateError(
                f"a size |x| has no slope where x may be zero, and x here is "
                f"{self.value:g} ± {self.radius:.2g} {self.dimension}"
            )
        return self if self.value > 0.0 else -self


def sqrt(x):
    """The square root of a quantity or of a dual number: d sqrt(u) = du / (2 sqrt(u))."""
    if isinstance(x, Dual):
        root = q.sqrt(x._plain())
        return Dual.of(root, x.slope / (2.0 * root))
    return q.sqrt(x)


def force_from(potential_energy, position):
    """F = -grad U at `position`: U, a function of a position vector, is
    differentiated along each axis in turn, exactly, by dual numbers (A5.4)."""
    components = []
    for axis in range(position.axes):
        seeded = Vector(
            *(
                Dual.of(c, Quantity(1.0 if k == axis else 0.0, DIMENSIONLESS))
                for k, c in enumerate(position.components)
            )
        )
        u = potential_energy(seeded)  # the seed's slope, 1, makes dU/dx come out in J/m = N
        slope = u.slope if isinstance(u, Dual) else 0.0 * (u.dimension / position.dimension)
        components.append(-slope)
    return Vector(*components)
