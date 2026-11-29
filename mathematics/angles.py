"""Angles, and the directions they give vectors.

Angles are plain numbers, in radians (A1.9). sin() and cos() are summed from their
series with proven ranges (A1.8), for angles within 8 rad; sin over an interval is taken on its monotone pieces; reduced() brings any angle
there by whole turns first. polar() and spherical() build a velocity from a speed and
its angles, y up (A1.10).

Derivation: docs/notes/tier_notes/tier1.md, "Angles, sines and cosines with proven ranges".
"""

TIER = (1, "")  # the tier that introduced this module

import math

from mathematics.quantity import DIMENSIONLESS, Quantity, require
from mathematics.vector import Vector2, Vector3

PI = Quantity(math.pi, DIMENSIONLESS, 0.5 * math.ulp(math.pi))  # math.pi's range holds π
LARGEST_ANGLE = 8.0  # rad: the series is summed unreduced, its rounding growing as e^|x|
NEGLIGIBLE_TERM = 1e-20  # the series stops at the first term below this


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
    for k in range(-2, 3):
        point = PI * (2 * k + offset)
        if point.lower <= angle.upper and point.upper >= angle.lower:
            return True
    return False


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
    x = Quantity(angle.value)
    term = x if first_power == 1 else Quantity(1.0)
    total, power = term, first_power
    while True:
        term = -term * x * x / float((power + 1) * (power + 2))
        power += 2
        if abs(term).upper < NEGLIGIBLE_TERM:
            break
        total = total + term
    # term is now the first one left out: its size bounds everything left out.
    return total.widened_by(abs(term) + Quantity(angle.radius))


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
