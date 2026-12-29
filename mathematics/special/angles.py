"""Angles, and the directions they give vectors.

Angles are plain numbers, in radians (A1.9). sin() and cos() are summed from their
series with proven ranges (A1.8), for angles within 8 rad; sin over an interval is taken on its monotone pieces; reduced() brings any angle
there by whole turns first. polar() and spherical() build a velocity from a speed and
its angles, y up (A1.10).

Derivation: docs/notes/tier_notes/tier1.md, "Angles, sines and cosines with proven ranges".
"""

TIER = (1, "")  # the tier that introduced this module

import math

from mathematics.core.quantity import (
    DIMENSIONLESS,
    _OUTWARD,
    Quantity,
    _corner_high,
    _corner_low,
    _make_from_ends,
    _out,
    _two_product,
    require,
)
from mathematics.geometry.vector import Vector2, Vector3

PI = Quantity(math.pi, DIMENSIONLESS, 0.5 * math.ulp(math.pi))  # math.pi's range holds π
LARGEST_ANGLE = 8.0  # rad: the series is summed unreduced, its rounding growing as e^|x|
NEGLIGIBLE_TERM = 1e-20  # the series stops at the first term below this


def pi():
    """π: math.pi with half an ulp, a range that holds π (the language's constant `pi`)."""
    return PI


def degrees(angle):
    """An angle given in degrees, as radians (A1.9)."""
    require(angle, DIMENSIONLESS, "an angle in degrees")
    return angle * PI / 180.0


def reduced(angle):
    """The angle brought into (-π, π] by whole turns, so that its sine and cosine can be summed.

        θ - 2π k, with k the nearest whole number of turns

    2π's own range is counted k times (A1.9).
    """
    require(angle, DIMENSIONLESS, "an angle")
    turns = round(angle.value / (2.0 * PI.value))  # A1.9: whole turns, 2π's range k times
    return angle - PI * (2.0 * turns) if turns else angle


def sin(angle):
    """The sine of an angle in radians, its range holding the exact range of sin over the angle's interval (A1.8).

    Proof. Let [L, U] be the angle's interval, with L and U floats and the exact angle inside. sin increases on each
    piece [-π/2 + 2kπ, π/2 + 2kπ] and decreases on each [π/2 + 2kπ, 3π/2 + 2kπ] (its derivative cos is positive on
    the first and negative on the second). Its interior extrema are therefore the maxima π/2 + 2kπ, where sin is 1,
    and the minima -π/2 + 2kπ, where it is -1; and on an interval a function with no interior maximum takes its
    largest value at an end. So:
    (a) with no maximum in [L, U], the largest value of sin on [L, U] is max(sin L, sin U); with one, it is 1;
    (b) with no minimum in [L, U], the least value is min(sin L, sin U); with one, it is -1.
    Each end's sine is enclosed by _series, the first term left out bounding the rest (A1.8): the largest of the ends'
    upper bounds encloses max(sin L, sin U) from above, and the least of their lower bounds encloses min(sin L, sin U)
    from below. A maximum or minimum may lie in [L, U] when its enclosure, PI's range times 2k + 1/2 or 2k - 1/2,
    meets [L, U]; then the bound is ±1 exactly, and |sin| <= 1 holds for every angle. The test is conservative: it
    may give ±1 where the exact extremum lies just outside [L, U], and the bound then still encloses the range. Both
    bounds are clamped to [-1, 1]. The radius rule of A1.8 (the centre's sine widened by the radius, since
    |sin a - sin b| <= |a - b|) gives a second enclosure, and the range returned is the intersection of the two,
    which holds the exact range since each does, and is never wider than either: the ends' separate roundings
    cannot loosen a bound past the radius rule's. The nominal value is sin of the angle's value, clamped into the range, which
    changes only its rounding. An angle beyond LARGEST_ANGLE is refused (A1.9).
    """
    require(angle, DIMENSIONLESS, "an angle")
    if max(abs(angle.lower), abs(angle.upper)) > LARGEST_ANGLE:  # A1.9
        raise ValueError(f"angle {angle} is beyond ±{LARGEST_ANGLE} rad: reduce it first")
    low_end = _series(Quantity(angle.lower), first_power=1)  # A1.8: each end's sine, enclosed by the series
    high_end = _series(Quantity(angle.upper), first_power=1)
    lower = min(low_end.lower, high_end.lower)
    upper = max(low_end.upper, high_end.upper)
    if _may_lie_in(angle, 0.5):  # the maxima π (2k + 1/2) = π/2 + 2kπ, where sin is 1
        upper = 1.0
    if _may_lie_in(angle, -0.5):  # the minima π (2k - 1/2) = -π/2 + 2kπ, where sin is -1
        lower = -1.0
    lower, upper = max(lower, -1.0), min(upper, 1.0)  # |sin| <= 1 for every angle
    widened = _series(angle, first_power=1)  # A1.8: the centre's sine widened by the radius, also an enclosure
    lower, upper = max(lower, widened.lower), min(upper, widened.upper)  # two enclosures meet: never looser than either
    nominal = min(max(_series(Quantity(angle.value), first_power=1).value, lower), upper)
    return Quantity.from_ends(nominal, lower, upper)


def _may_lie_in(angle, offset):
    """True when a point π (2k + offset), for some whole k within reach of LARGEST_ANGLE, may lie in the angle's
    interval: its enclosure, PI's range times 2k + offset, meets [lower, upper] (A1.8)."""
    for lower, upper in _points(offset, _OUTWARD[0]):
        if lower <= angle.upper and upper >= angle.lower:
            return True
    return False


_POINTS = {}


def _points(offset, outward):
    """The ends of the enclosures PI * (2k + offset) for k in -2 .. 2, made once for each state of outward rounding."""
    key = (offset, outward)
    if key not in _POINTS:
        _POINTS[key] = [(point.lower, point.upper) for point in (PI * (2 * k + offset) for k in range(-2, 3))]
    return _POINTS[key]


def cos(angle):
    """The cosine of an angle in radians, its range holding the exact value (A1.8)."""
    return _series(angle, first_power=0)


def _series(angle, first_power):
    """sin (first_power 1) or cos (first_power 0) by its Taylor series about 0 (A1.8).

    The range is widened by the first term left out and by the angle's own radius.
    """
    require(angle, DIMENSIONLESS, "an angle")
    if abs(angle.value) + angle.radius > LARGEST_ANGLE:  # A1.9
        raise ValueError(f"angle {angle} is beyond ±{LARGEST_ANGLE} rad: reduce it first")
    key = (angle.value, angle.radius, first_power, _OUTWARD[0])
    found = _SERIES.get(key)
    if found is None:
        total, term = _sum_of(angle.value, first_power)
        # term is now the first one left out: its size bounds everything left out.
        found = total.widened_by(abs(term) + Quantity(angle.radius))
        if len(_SERIES) >= _SERIES_LIMIT:
            _SERIES.clear()
        _SERIES[key] = found
    return found


_SERIES = {}  # (value, radius, first_power, outward rounding) -> the range _series made: a Quantity never changes
_SERIES_LIMIT = 20000


def _sum_of(x, first_power):
    """_summed, kept by its arguments: the sine of a range and the sine of its ends share their sums, and a Quantity
    never changes."""
    key = (x, first_power, _OUTWARD[0])
    found = _SUMS.get(key)
    if found is None:
        found = _summed(x, first_power)
        if len(_SUMS) >= _SERIES_LIMIT:
            _SUMS.clear()
        _SUMS[key] = found
    return found


_SUMS = {}


def _summed(x, first_power):
    """The series' partial sum and the first term left out, for the point x (a number), as two Quantities.

    This is the loop

        term = -term * X * X / float((power + 1) * (power + 2));  total = total + term

    over the Quantity X = Quantity(x), with each Quantity operation written out on the float ends, by the same
    corner rules and the same outward rounding as Quantity.__mul__, __truediv__ and __add__ (X is a point, so its
    two ends are equal and a corner is taken once). Every end, every nominal value and every stored zero is the
    one the Quantity operations give, bit for bit; only the building of a Quantity for each partial result is left
    out. The terms are below 8^n / n! (the angle is within 8 rad), so no end can pass binary64 (A0.2)."""
    x = x + 0.0  # a Quantity stores +0.0 for a zero (A0.20)
    term_v, term_l, term_u = (x, x, x) if first_power == 1 else (1.0, 1.0, 1.0)
    total_v, total_l, total_u = term_v, term_l, term_u
    power = first_power
    while True:
        divisor = float((power + 1) * (power + 2))
        # -term
        value, lower, upper = -term_v + 0.0, -term_u + 0.0, -term_l + 0.0
        # * X, twice (A0.8: the corners of the box, each rounded outward by its exact error)
        for _ in range(2):
            low = high = None
            for a in (lower, upper):
                p, e = _two_product(a, x)
                corner_low, corner_high = _corner_low(p, e), _corner_high(p, e)
                low = corner_low if low is None else min(low, corner_low)
                high = corner_high if high is None else max(high, corner_high)
            value, lower, upper = (value * x) + 0.0, low + 0.0, high + 0.0
        # / divisor
        low = high = None
        for a in (lower, upper):
            q = a / divisor
            p, e = _two_product(q, divisor)
            exact = e is not None and p == a and e == 0.0
            corner_low = q if exact else _out(q, -math.inf)
            corner_high = q if exact else _out(q, math.inf)
            low = corner_low if low is None else min(low, corner_low)
            high = corner_high if high is None else max(high, corner_high)
        term_v, term_l, term_u = (value / divisor) + 0.0, low + 0.0, high + 0.0
        power += 2
        # |term|'s upper end
        if term_l <= 0.0 <= term_u:
            size = max(abs(term_l), abs(term_u))
        elif term_l >= 0.0:
            size = abs(term_u)
        else:
            size = abs(term_l)
        if size < NEGLIGIBLE_TERM:
            break
        # total + term
        a, b = total_l, term_l
        lower = a + b
        t = lower - a
        if (a - (lower - t)) + (b - t) < 0.0:
            lower = _out(lower, -math.inf)
        a, b = total_u, term_u
        upper = a + b
        t = upper - a
        if (a - (upper - t)) + (b - t) > 0.0:
            upper = _out(upper, math.inf)
        total_v, total_l, total_u = (total_v + term_v) + 0.0, lower + 0.0, upper + 0.0
    return (
        _make_from_ends(total_v, DIMENSIONLESS, total_l, total_u),
        _make_from_ends(term_v, DIMENSIONLESS, term_l, term_u),
    )


def polar(length, angle):
    """A two-axis vector of `length` at `angle` above the x axis, y up.

    length * (cos angle, sin angle)
    """
    return length * Vector2(cos(angle), sin(angle))


def spherical(length, elevation, azimuth):
    """A three-axis vector of `length`, `elevation` up from the level, `azimuth` from x to z.

        length * (cos e cos az, sin e, cos e sin az)

    y is up, and the azimuth turns from the x axis toward the z axis (A1.10).
    """
    level = cos(elevation)  # the unit direction's reach along the level ground
    return length * Vector3(level * cos(azimuth), sin(elevation), level * sin(azimuth))
