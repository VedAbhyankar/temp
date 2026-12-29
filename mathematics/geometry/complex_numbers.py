"""Complex numbers whose real and imaginary parts are quantities with ranges (A11.58).

A steady wave is a phasor, an amplitude and a phase in one complex number: its field at a
moment is the real part of a e^(-i omega t). Fresnel's coefficients past the critical angle,
a film's reflection and a sum of waves at a point are complex. Each part carries its own
range, and every operation counts its rounding through Tier 0's arithmetic.

Derivation: docs/notes/tier_notes/tier11d.md, "Phasors".
"""

TIER = (11, "d")  # the tier that introduced this module

import math

from mathematics.core.quantity import (
    DimensionError,
    IndeterminateError,
    Quantity,
    between,
    sqrt as real_sqrt,
)
from mathematics.core.quantity import agrees as quantities_agree
from mathematics.special import trigonometric as functions


class Complex:
    """re + i im, each part a Quantity of one dimension; it never changes once made (A11.58)."""

    __slots__ = ("re", "im")

    def __init__(self, re, im=None):
        re = _quantity(re)
        im = Quantity(0.0, re.dimension) if im is None else _quantity(im)
        if re.dimension != im.dimension:  # A11.58: one dimension for both parts
            raise DimensionError(f"a complex number's parts share one dimension: {re}, {im}")
        object.__setattr__(self, "re", re)
        object.__setattr__(self, "im", im)

    def __setattr__(self, name, value):
        raise AttributeError("a Complex cannot be changed once made")

    @property
    def dimension(self):
        return self.re.dimension

    def __add__(self, other):
        other = _complex(other)
        return Complex(self.re + other.re, self.im + other.im)

    __radd__ = __add__

    def __sub__(self, other):
        other = _complex(other)
        return Complex(self.re - other.re, self.im - other.im)

    def __rsub__(self, other):
        return _complex(other) - self

    def __neg__(self):
        return Complex(-self.re, -self.im)

    def __mul__(self, other):
        """(a + ib)(c + id) = (ac - bd) + i(ad + bc)"""
        other = _complex(other)
        a, b, c, d = self.re, self.im, other.re, other.im
        return Complex(a * c - b * d, a * d + b * c)

    __rmul__ = __mul__

    def __truediv__(self, other):
        """(a + ib)/(c + id) = ((ac + bd) + i(bc - ad)) / (c^2 + d^2), refused where the
        divisor's range holds zero (A0.11)."""
        other = _complex(other)
        a, b, c, d = self.re, self.im, other.re, other.im
        size = c * c + d * d
        if size.lower <= 0.0:  # A0.11: a divisor that may be zero
            raise IndeterminateError(f"the divisor {other} may be zero within its ranges")
        return Complex((a * c + b * d) / size, (b * c - a * d) / size)

    def __rtruediv__(self, other):
        return _complex(other) / self

    def conjugate(self):
        return Complex(self.re, -self.im)

    def norm(self):
        """|z|^2 = re^2 + im^2: the intensity of a wave whose phasor this is."""
        return _at_least_zero(self.re * self.re + self.im * self.im)

    def magnitude(self):
        """|z|, the root of the norm, its range cut at zero."""
        size = self.norm()
        if size.lower >= 0.0:
            return real_sqrt(size)
        reach = real_sqrt(Quantity(size.upper, size.dimension)).upper
        return Quantity(0.5 * reach, size.dimension.root(), 0.5 * reach)

    def phase(self):
        """The angle of z from the real axis, in (-pi, pi] (A11.67)."""
        return functions.atan2(self.im, self.re)

    def __eq__(self, other):  # A0.9
        raise TypeError("complex numbers with ranges are never compared with ==: use agrees()")

    __ne__ = __eq__
    __hash__ = None

    def __bool__(self):
        raise TypeError("a complex number has no truth value")

    def __repr__(self):
        return f"Complex({self.re!r}, {self.im!r})"

    def __format__(self, spec):
        sign = "-" if self.im.value < 0 else "+"
        im = Quantity(abs(self.im.value), self.im.dimension, self.im.radius)
        return f"({format(self.re, spec)}) {sign} i ({format(im, spec)})"

    def __str__(self):
        return self.__format__("")


def _quantity(value):
    if isinstance(value, Quantity):
        return value
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return Quantity(value)
    raise TypeError(f"a complex number's part is a quantity, not {value!r}")


def _complex(value):
    return value if isinstance(value, Complex) else Complex(_quantity(value))


def _at_least_zero(q):
    """A sum of squares, its range cut at zero where rounding takes it below."""
    if q.lower >= 0.0:
        return q
    return between(Quantity(0.0, q.dimension), Quantity(q.upper, q.dimension))


I = Complex(Quantity(0.0), Quantity(1.0))


def expi(phase):
    """e^(i phase) = cos(phase) + i sin(phase), for a phase of any size (A11.58)."""
    return Complex(functions.cos(phase), functions.sin(phase))


def exp(z):
    """e^z = e^re (cos im + i sin im) (A11.58)."""
    z = _complex(z)
    return expi(z.im) * functions.exp(z.re)


def cos(z):
    """cos(a + ib) = cos a cosh b - i sin a sinh b"""
    z = _complex(z)
    a, b = z.re, z.im
    return Complex(functions.cos(a) * functions.cosh(b), -(functions.sin(a) * functions.sinh(b)))


def sin(z):
    """sin(a + ib) = sin a cosh b + i cos a sinh b"""
    z = _complex(z)
    a, b = z.re, z.im
    return Complex(functions.sin(a) * functions.cosh(b), functions.cos(a) * functions.sinh(b))


def sqrt(z):
    """The principal square root, its real part never negative (A11.58).

        sqrt(a + ib) = sqrt((|z| + a)/2) + i sign(b) sqrt((|z| - a)/2)

    On the negative real axis, b exactly zero, the root is +i sqrt(-a): for the cosine of
    a refracted angle past the critical angle, the root whose wave dies away from the
    surface. Where b's range holds zero but b is not exactly zero and a may be negative, the
    root is undecided, and refused."""
    z = _complex(z)
    a, b = z.re, z.im
    if b.value == 0.0 and b.radius == 0.0:  # a real number: each part from a's own sign
        zero = Quantity(0.0, a.dimension)
        re = _root(between(zero, a)) if a.upper > 0.0 else _root(zero)
        im = _root(between(zero, -a)) if a.lower < 0.0 else _root(zero)
        if a.lower >= 0.0:
            re = real_sqrt(a)
        if a.upper <= 0.0:
            im = real_sqrt(-a)
        return Complex(re, im)
    size = z.magnitude()
    re = _root(_at_least_zero((size + a) * 0.5))
    im = _root(_at_least_zero((size - a) * 0.5))
    if b.lower > 0.0:
        return Complex(re, im)
    if b.upper < 0.0:
        return Complex(re, -im)
    if a.lower > 0.0:  # near the positive real axis the root is continuous: im either sign
        return Complex(re, between(-im, im))
    raise IndeterminateError(  # A11.58: the root jumps across the negative real axis
        f"the square root of {z} is undecided: its range reaches across the negative real axis"
    )


def _root(q):
    if q.lower >= 0.0:
        return real_sqrt(q)
    reach = math.nextafter(math.sqrt(max(q.upper, 0.0)), math.inf)
    return between(Quantity(0.0, q.dimension.root()), Quantity(reach, q.dimension.root()))


def agrees(a, b):
    """Whether two complex numbers' ranges overlap in both parts (A0.9)."""
    a, b = _complex(a), _complex(b)
    return quantities_agree(a.re, b.re) and quantities_agree(a.im, b.im)


ONE = Complex(Quantity(1.0))
ZERO = Complex(Quantity(0.0))
__all__ = ["Complex", "I", "ONE", "ZERO", "agrees", "cos", "exp", "expi", "sin", "sqrt"]
