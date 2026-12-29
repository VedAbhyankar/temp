"""Exponentials and logarithms of quantities, each range proven.

exp() and log() take a dimensionless quantity and return a range that holds the exact
value for every value the argument allows. Each is summed from its series after a
reduction by powers of two, with the first term left out bounding the rest, as Tier 1's
sines are (A12.61). From them: powers with any real exponent, the hyperbolic functions,
the logarithm of a whole number of any size, and the complete elliptic integral by the
arithmetic-geometric mean.

Derivation: docs/notes/tier_notes/tier12.md, "Exponentials and logarithms with proven ranges".
"""

TIER = (12, "")  # the tier that introduced this module

import math

from mathematics.core.quantity import (
    DIMENSIONLESS,
    IndeterminateError,
    Quantity,
    between,
    require,
)
from mathematics.geometry.vector import Vector
from mathematics.analysis.calculus import Dual, partial, sqrt

# ln 2 to the nearest binary64 number; the exact value lies 2.3e-17 from it, within this radius.
LN2 = Quantity(0.6931471805599453, DIMENSIONLESS, radius=2.0**-55)
PI = Quantity(math.pi, DIMENSIONLESS, radius=0.5 * math.ulp(math.pi))  # as Tier 1's
LARGEST_EXPONENT = 700.0  # e^700 = 1.0e304, near binary64's largest number
NEGLIGIBLE = 2.0**-64  # a series stops at the first term below this share of its sum
_ONE = Quantity(1.0)


def exp(x):
    """e^x, its range holding e^v for every v within x's range (A12.61).

    x: a dimensionless quantity, or a dual number, whose slope follows d e^u = e^u du.
    Beyond +700 it is refused as an overflow; below -700 the result is the range
    [0, e^-700], which holds every smaller value."""
    require(x, DIMENSIONLESS, "an exponent")
    if isinstance(x, Dual):
        value = exp(x.base)
        return Dual.of(value, x.slope * value, x.tag)
    if x.radius == 0.0:
        return _exp_at(x.value)
    return between(_exp_at(x.lower), _exp_at(x.upper))  # A12.61: e^x rises with x


def log(x):
    """ln x, its range holding ln v for every v within x's range (A12.61).

    A dual number's slope follows d ln u = du/u. An argument that may be zero or negative
    is refused (A0.11)."""
    require(x, DIMENSIONLESS, "a logarithm's argument")
    if isinstance(x, Dual):
        return Dual.of(log(x.base), x.slope / x.base, x.tag)
    if x.upper <= 0.0:
        raise ValueError(f"{x!r} has no real logarithm")
    if x.lower <= 0.0:  # A0.11
        raise IndeterminateError(f"{x!r} may be zero or negative within its error range")
    if x.radius == 0.0:
        return _log_at(x.value)
    return between(_log_at(x.lower), _log_at(x.upper))  # A12.61: ln x rises with x


def power(base, exponent):
    """base^exponent for a positive dimensionless base and any real exponent.

    b^y = e^(y ln b)
    """
    require(exponent, DIMENSIONLESS, "an exponent")
    return exp(exponent * log(base))


def log_of_whole(n):
    """ln n for a whole number n >= 1 of any size, such as a count of arrangements (A12.61).

    The top 53 bits of n are exact in binary64; n lies between them and one more, scaled
    by a power of two."""
    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
        raise ValueError(f"a count of arrangements is a whole number from 1, not {n!r}")
    shift = max(n.bit_length() - 53, 0)
    top = n >> shift  # n = top 2^shift + rest, 0 <= rest < 2^shift
    if shift == 0:
        return _log_at(float(top))
    low, high = _log_at(float(top)), _log_at(float(top + 1))
    return between(low, high) + shift * LN2


def sinh(x):
    """The hyperbolic sine, (e^x - e^-x)/2."""
    up = exp(x)
    return 0.5 * (up - 1.0 / up)


def cosh(x):
    """The hyperbolic cosine, (e^x + e^-x)/2."""
    up = exp(x)
    return 0.5 * (up + 1.0 / up)


def tanh(x):
    """The hyperbolic tangent, (1 - e^-2|x|)/(1 + e^-2|x|) with the sign of x: the
    exponential falls, so no step overflows however large x is."""
    if x.value < 0.0:
        return -tanh(-x)
    down = exp(-2.0 * x)
    return (1.0 - down) / (1.0 + down)


def acosh(x):
    """The inverse hyperbolic cosine for x >= 1, ln(x + sqrt(x^2 - 1))."""
    return log(x + sqrt(x * x - 1.0))


def atanh(x):
    """The inverse hyperbolic tangent for |x| < 1, ln((1 + x)/(1 - x))/2."""
    return 0.5 * log((1.0 + x) / (1.0 - x))


def mean_of_means(a, b):
    """The arithmetic-geometric mean of two positive quantities, its range proven (A12.61).

    Each step takes a, b to (a + b)/2 and sqrt(a b); the exact mean lies between every
    step's pair, so the range from the lower one's foot to the upper one's top holds it."""
    best = between(a, b)
    for _ in range(64):
        a, b = 0.5 * (a + b), sqrt(a * b)
        found = between(a, b)  # A12.61: the mean lies within [b, a] at every step
        if found.radius >= 0.5 * best.radius:  # the rounding now outgrows the convergence
            return found if found.radius < best.radius else best
        best = found
    return best


def elliptic_k(modulus):
    """The complete elliptic integral of the first kind, K(k) = pi/(2 M(1, sqrt(1 - k^2))).

    modulus: k, dimensionless, 0 <= k < 1; M the arithmetic-geometric mean (Gauss)."""
    require(modulus, DIMENSIONLESS, "an elliptic modulus")
    return PI / (2.0 * mean_of_means(_ONE, sqrt(1.0 - modulus * modulus)))


def derivative(f, x):
    """df/dx at x of a function of one quantity, exact within its range (A5.18): f is
    evaluated once at x seeded as a dual number. Nested, it gives second derivatives."""
    return partial(lambda place: f(place[0]), Vector(x), 0)


def _exp_at(a):
    """e^a at a binary64 number a, as a proven range (A12.61).

    a = k ln 2 + t with |t| <= 0.35, e^a = 2^k e^t, and e^t from its series."""
    if a > LARGEST_EXPONENT:  # A0.2: the result would leave binary64's range
        raise OverflowError(f"e^{a} is beyond binary64's largest number")
    if a < -LARGEST_EXPONENT:  # A12.61: below e^-700, the range [0, e^-700] holds it
        floor = _exp_at(-LARGEST_EXPONENT).upper
        return Quantity(0.5 * floor, DIMENSIONLESS, radius=0.5 * floor)
    k = round(a / LN2.value)
    t = Quantity(a) - k * LN2
    total, term, n = _ONE, _ONE, 0
    while True:
        n += 1
        term = term * t / float(n)
        if abs(term).upper < NEGLIGIBLE:
            break
        total = total + term
    # A12.61: |t| < 1 and n >= 1, so the terms left out sum to at most twice the first.
    total = total.widened_by(2.0 * abs(term))
    return total * 2.0 ** (k // 2) * 2.0 ** (k - k // 2)  # each power of two exact


def _log_at(a):
    """ln a at a positive binary64 number a, as a proven range (A12.61).

    a = m 2^e with m in [0.707, 1.414), ln a = e ln 2 + 2 atanh(s), s = (m - 1)/(m + 1)."""
    m, e = math.frexp(a)
    if m < 0.7071067811865476:
        m, e = 2.0 * m, e - 1
    s = (Quantity(m) - 1.0) / (Quantity(m) + 1.0)  # |s| < 0.172
    square = s * s
    total, odd_power, k = s, s, 0
    while True:
        k += 1
        odd_power = odd_power * square
        term = odd_power / float(2 * k + 1)
        if abs(term).upper < NEGLIGIBLE:
            break
        total = total + term
    # A12.61: each term left out is below s^2 = 0.03 of the one before, so they sum to
    # under twice the first.
    return 2.0 * total.widened_by(2.0 * abs(term)) + e * LN2
