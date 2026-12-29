"""Elementary functions with proven ranges, beyond Tier 1's sines and cosines.

exp is summed from its series after its argument is halved, then squared back. An angle
of any size is reduced to within half a turn before Tier 1's series take it. The inverse
functions asin, acos, atan and atan2 are enclosed through the sines: a function rising on
an interval has its inverse at y between two angles whose proven values bracket y (A11.67).
Bessel's J0 and J1 are summed from their series, each remainder bounded.

Derivation: docs/notes/tier_notes/tier11d.md, "Angles from sines".
"""

TIER = (11, "d")  # the tier that introduced this module

import math

from mathematics.core.quantity import (
    DIMENSIONLESS,
    IndeterminateError,
    Quantity,
    _make,
    _up,
    between,
    require,
    sqrt,
)
from mathematics.special import angles, functions

PI = angles.PI
HALF_PI = PI * 0.5  # an exact halving: its range holds pi/2
TWO_PI = PI * 2.0
NEGLIGIBLE = 1e-20  # a series stops at the first term below this
LARGEST_EXPONENT = 700.0  # e^700 is near binary64's largest number (A0.2)


def _plain(x, role):
    require(x, DIMENSIONLESS, role)
    return x


def _span(low, high):
    """The range from `low` to `high`, two floats, as one quantity."""
    return between(Quantity(low), Quantity(high))


# --- exp, and the functions made from it --------------------------------------------------


def exp(x):
    """e^x, its range holding e^y for every y the argument allows (A11.67).

    e^x = (e^(x / 2^k))^(2^k), the inner series stopped where its tail is below
    twice its first term left out, |x / 2^k| <= 1/2.
    """
    _plain(x, "an exponent")
    if x.upper > LARGEST_EXPONENT:  # A0.2: beyond binary64's range
        raise OverflowError(f"e^{x.value:g} lies beyond binary64's range (A0.2)")
    if x.lower < -LARGEST_EXPONENT:  # A9.5: a large negative exponent is no error (rule 5.7)
        return functions.exp(x)
    halvings = 0
    while abs(x.value) / 2.0**halvings > 0.5:
        halvings += 1
    r = Quantity(x.value / 2.0**halvings)  # exact: a power of two
    total, term, k = Quantity(1.0), Quantity(1.0), 0
    while True:
        k += 1
        term = term * r / float(k)
        if abs(term).upper < NEGLIGIBLE * total.lower:
            break
        total = total + term
    # A11.67: for |r| <= 1/2 every later term is at most half the one before it.
    total = total.widened_by(abs(term) * 2.0)
    for _ in range(halvings):
        total = total * total
    if x.radius:  # e^(x + d) lies within e^x (1 +- (e^r - 1)), and e^r - 1 <= r / (1 - r)
        if x.radius >= 0.5:
            raise IndeterminateError(f"the exponent {x!r} is too wide to bound e^x")
        stretch = _up(x.radius / (1.0 - x.radius))
        total = total.widened_by(Quantity(_up(total.upper * stretch)))
    return total


def sinh(x):
    """(e^x - e^-x) / 2, from exp's range."""
    return (exp(x) - exp(-x)) * 0.5


def cosh(x):
    """(e^x + e^-x) / 2, from exp's range."""
    return (exp(x) + exp(-x)) * 0.5


# --- angles of any size ---------------------------------------------------------------------


def reduced(angle):
    """The angle less a whole number of turns, within about half a turn of zero.

        angle - 2 pi k,  k = round(angle / 2 pi)

    The range of pi enters k times, so the result's range holds the exact remainder."""
    _plain(angle, "an angle")
    turns = round(angle.value / (2.0 * math.pi))
    return angle if turns == 0 else angle - TWO_PI * float(turns)


def sin(angle):
    """sin of an angle of any size: reduced, then Tier 1's series (A1.8)."""
    return angles.sin(reduced(angle))


def cos(angle):
    """cos of an angle of any size: reduced, then Tier 1's series (A1.8)."""
    return angles.cos(reduced(angle))


def tan(angle):
    """sin over cos, refused where cos may be zero (A0.11)."""
    return sin(angle) / cos(angle)


def degrees(radians):
    """An angle in radians, given back in degrees."""
    return _plain(radians, "an angle") * 180.0 / PI


# --- inverse functions, enclosed through the forward ones ----------------------------------


def _bracket(estimate, forward, below, above, low_end, high_end):
    """Two angles [a, b] about `estimate` with forward(a) <= below and forward(b) >= above.

    forward rises on [low_end, high_end]; the bracket is widened until both checks pass,
    or falls back to the interval's ends, which always hold the inverse (A11.67)."""
    margin = 4.0 * math.ulp(estimate) + 2e-15
    low, high = None, None
    for _ in range(80):
        if low is None:
            a = max(estimate - margin, low_end)
            if a == low_end or forward(Quantity(a)).upper <= below:
                low = a
        if high is None:
            b = min(estimate + margin, high_end)
            if b == high_end or forward(Quantity(b)).lower >= above:
                high = b
        if low is not None and high is not None:
            return low, high
        margin *= 4.0
    return low_end if low is None else low, high_end if high is None else high


def asin(y):
    """The angle in [-pi/2, pi/2] whose sine is y, its range proven (A11.67).

    A y wholly above 1 or below -1 is refused; one whose range reaches past either end
    is held at that end, since every sine lies within [-1, 1]. Beyond |y| = 1/2 it is
    taken by the half angle, where the sine is steep:

        asin(y) = pi/2 - 2 asin(sqrt((1 - y) / 2))
    """
    _plain(y, "a sine")
    if y.lower > 1.0 or y.upper < -1.0:  # A11.67: no angle has this sine
        raise ValueError(f"{y} is no sine of any angle: it lies outside [-1, 1]")
    if y.lower > 0.5:
        return HALF_PI - 2.0 * asin(_root_at_least_zero((1.0 - y) * 0.5))
    if y.upper < -0.5:
        return -asin(-y)
    low, high = max(y.lower, -1.0), min(y.upper, 1.0)
    ends = (-HALF_PI.upper, HALF_PI.upper)
    a, _ = _bracket(math.asin(low), sin, low, low, *ends)
    _, b = _bracket(math.asin(high), sin, high, high, *ends)
    return _span(a, b)


def _root_at_least_zero(q):
    """The square root of a quantity that is never negative, its range cut at zero."""
    if q.lower >= 0.0:
        return sqrt(q)
    reach = math.sqrt(max(q.upper, 0.0))
    return _span(0.0, math.nextafter(reach, math.inf))


def acos(y):
    """The angle in [0, pi] whose cosine is y: pi/2 - asin(y) (A11.67)."""
    return HALF_PI - asin(y)


def atan(y):
    """The angle in (-pi/2, pi/2) whose tangent is y, its range proven (A11.67).

    Beyond |y| = 1 it is taken from the reciprocal: atan(y) = pi/2 - atan(1/y) for y > 1."""
    _plain(y, "a tangent")
    if y.lower > 1.0:
        return HALF_PI - atan(1.0 / y)
    if y.upper < -1.0:
        return -HALF_PI - atan(1.0 / y)
    ends = (-HALF_PI.upper, HALF_PI.upper)
    a, _ = _bracket(math.atan(y.lower), _tangent, y.lower, y.lower, *ends)
    _, b = _bracket(math.atan(y.upper), _tangent, y.upper, y.upper, *ends)
    return _span(a, b)


def _tangent(t):
    """tan(t) for the bracket; where cos(t) may be zero, a range no bracket check accepts."""
    c = cos(t)
    if c.lower <= 0.0:
        return _make(0.0, DIMENSIONLESS, 1e300)
    return sin(t) / c


def atan2(y, x):
    """The angle of the point (x, y) from the x axis, in (-pi, pi], its range proven.

    It is refused where the ranges reach both sides of the negative x axis, the cut where
    the angle jumps by a turn, or hold the origin (A11.67)."""
    if x.dimension != y.dimension:
        raise TypeError(f"atan2 takes two lengths of one dimension, not {x} and {y}")
    if x.lower > 0.0:
        return atan(y / x)
    if y.lower > 0.0:
        return HALF_PI - atan(x / y)
    if y.upper < 0.0:
        return -HALF_PI - atan(x / y)
    if x.upper < 0.0 and y.value == 0.0 and y.radius == 0.0:
        return PI + 0.0
    raise IndeterminateError(  # A11.67: the angle jumps by a turn on the negative x axis
        f"the angle of ({x}, {y}) is undecided: its ranges reach across the negative x axis "
        "or hold the origin (A11.67)"
    )


# --- the angle between two vectors ------------------------------------------------------


def angle(u, w):
    """The angle between two vectors, in radians, its range proven (A11.67).

        theta = acos(u . w / (|u| |w|))

    Proof of the enclosure. The exact cosine of the exact vectors lies in [-1, 1] (Cauchy-Schwarz),
    and each operation of the formula is outward rounded (A0.8): the dot product, the two magnitudes,
    their product and the quotient each hold the exact value of their operation. Cutting the cosine's
    range to [-1, 1] keeps the exact cosine inside it, and acos is decreasing, so the cut interval's
    ends map to the result's ends swapped: the lower end of the angle is acos of the cosine's upper
    end, the upper end acos of its lower end, and acos encloses over that range.
    A zero vector, or one whose range reaches zero, has no direction: refused (A0.11).
    """
    length_u, length_w = u.magnitude(), w.magnitude()
    if length_u.lower <= 0.0 or length_w.lower <= 0.0:  # A0.11: no direction where a vector may be zero
        raise ValueError(f"the angle is undefined: a vector may be zero ({u!r}, {w!r}; A0.11)")
    cosine = u.dot(w) / (length_u * length_w)
    low = max(cosine.lower, -1.0)  # A11.67: every cosine lies within [-1, 1]
    high = min(cosine.upper, 1.0)
    value = min(max(cosine.value, low), high)
    return acos(Quantity.from_ends(value, low, high, DIMENSIONLESS))


# --- Bessel's functions, for round apertures and fibres --------------------------------


def bessel_j(order, x):
    """J_order(x) for order 0 or 1, from its series, its remainder bounded (A11.67).

        J_m(x) = sum over k of (-1)^k (x/2)^(2k + m) / (k! (k + m)!)

    Once the terms fall, the series alternates, and the first term left out bounds the rest.
    Arguments up to 25 are taken: beyond, the terms' cancellation outgrows the value."""
    _plain(x, "a Bessel function's argument")
    if order not in (0, 1):
        raise ValueError(f"J_{order} is not needed: J0 and J1 are")
    if abs(x.value) + x.radius > 25.0:
        raise ValueError(f"J_{order}({x.value:g}): the series is summed for |x| <= 25")
    half = Quantity(x.value) * 0.5
    term = Quantity(1.0) if order == 0 else half
    total, k = term, 0
    while True:
        k += 1
        term = -term * half * half / float(k * (k + order))
        falling = k * (k + order) > half.value * half.value
        if falling and abs(term).upper < NEGLIGIBLE:
            break
        total = total + term
    total = total.widened_by(abs(term))
    if x.radius:  # |J_m'| <= 1 for every x and m, so J moves at most as far as x does
        total = total.widened_by(Quantity(x.radius))
    return total


def bessel_zero(order, near):
    """The zero of J_order nearest `near`, a float, as a proven range: bisected while the
    sign of J at the middle is decided, each end's sign decided and opposite (A11.67)."""
    a, b = near - 0.5, near + 0.5
    sign_a, sign_b = _sign(bessel_j(order, Quantity(a))), _sign(bessel_j(order, Quantity(b)))
    if sign_a == 0 or sign_a != -sign_b:  # A11.67: no decided change of sign to bisect
        raise IndeterminateError(f"J_{order} has no decided change of sign near {near}")
    while b - a > 4.0 * math.ulp(b):
        middle = 0.5 * (a + b)
        found = _sign(bessel_j(order, Quantity(middle)))
        if found == 0:
            break
        if found == sign_a:
            a = middle
        else:
            b = middle
    return _span(a, b)


def _sign(q):
    """+1 or -1 where the range decides the sign, 0 where it holds zero."""
    return 1 if q.lower > 0.0 else -1 if q.upper < 0.0 else 0
