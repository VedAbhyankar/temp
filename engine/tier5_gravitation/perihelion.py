"""Mercury's perihelion advance beyond Newton's law: the first omitted term (A5.3, item 102).

Newton's law turns an orbit's perihelion by no more than the planets' pulls do; the general-relativistic
advance per orbit is

    dphi = 6 pi G M / (c^2 a (1 - e^2))                       (Einstein, 1915)

and per unit time, with the Keplerian period 2 pi sqrt(a^3 / G M),

    omega = 3 (G M)^(3/2) / (c^2 a^(5/2) (1 - e^2)).

Mercury's figure, in arcseconds a Julian century (36525 days), is 42.98 (Einstein, 1915). Its inputs
are Newtonian quantities and c: G M of the Sun (units.SUN_GM), Mercury's mean semi-major axis and
eccentricity, and the speed of light, exact (CODATA 2022, records.CODATA_2022_DEFINED).

Sources: Einstein, A. (1915), "Erklärung der Perihelbewegung des Merkur aus der allgemeinen
Relativitätstheorie", Sitzungsberichte der Königlich Preussischen Akademie der Wissenschaften, 831-839;
Standish, E. M. and Williams, J. G., JPL "Approximate Positions of the Planets", Table 1 (1800 AD to
2050 AD: a = 0.38709927 au, e = 0.20563593; 3000 BC to 3000 AD: a = 0.38709843 au, e = 0.20563661);
IAU 2012 Resolution B2, the astronomical unit 149 597 870 700 m exactly (Prša et al., Astronomical
Journal 152, 41, 2016).
"""

import math

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    Dimension,
    Quantity,
    decimal,
    quoted,
    sqrt,
)
from engine.tier0_kinematics_scalar.records import CODATA_2022_DEFINED
from engine.tier5_gravitation import units

METRE = Dimension(length=1)
SECOND = Dimension(time=1)

SPEED_OF_LIGHT = CODATA_2022_DEFINED["speed of light"]  # exact, m/s (CODATA 2022)
ASTRONOMICAL_UNIT = Quantity(149597870700, METRE)  # exact, IAU 2012 Resolution B2
JULIAN_CENTURY = Quantity(36525 * 86400, SECOND)  # 36525 days, exact
PI = Quantity(math.pi, DIMENSIONLESS, radius=math.ulp(math.pi) / 2)  # binary64 pi, its gap held
ARCSECONDS_PER_RADIAN = Quantity(648000, DIMENSIONLESS) / PI  # exact up to pi's range

# Mercury's mean elements. The two JPL tables differ by 8.4e-7 au in a and by 6.8e-7 in e: each
# table's figure is the nominal value, and the spread between them widens the range (a sourced
# estimate of the elements' own error; the printed digits add their rounding).
MERCURY_SEMI_MAJOR_AXIS = (
    quoted("0.38709927", DIMENSIONLESS).widened_by(decimal("8.4e-7", DIMENSIONLESS))
    * ASTRONOMICAL_UNIT
)
MERCURY_ECCENTRICITY = quoted("0.20563593", DIMENSIONLESS).widened_by(
    decimal("6.8e-7", DIMENSIONLESS)
)


def advance_per_century(gm, a, e, c):
    """The post-Newtonian advance of a perihelion, in arcseconds a Julian century (A5.3).

    gm: the central mass's G M, a quantity of m^3 / s^2; a: the semi-major axis, in m; e: the
    eccentricity, dimensionless; c: the speed of light, in m/s. The advance is the rate
    3 (G M)^(3/2) / (c^2 a^(5/2) (1 - e^2)) times a Julian century, in radians, converted to
    arcseconds. Refused, naming A5.3, where an orbit is not bound: e at or above 1, or below 0,
    where the Keplerian ellipse the term is taken about does not exist."""
    if e.upper >= 1 or e.lower < 0:  # A5.3: the first omitted term is taken about a bound ellipse
        raise ValueError(
            "the post-Newtonian advance (A5.3) is taken about a bound ellipse: the eccentricity "
            f"must lie in [0, 1); here it reaches [{e.lower}, {e.upper}]"
        )
    mean_motion = sqrt(gm / (a * a * a))  # 2 pi / period, 1/s: sqrt(G M / a^3) (A0.11 refuses < 0)
    rate = 3 * gm * mean_motion / (c * c * a * (Quantity(1.0, DIMENSIONLESS) - e * e))
    return rate * JULIAN_CENTURY * ARCSECONDS_PER_RADIAN


def mercury_advance_per_century():
    """Mercury's post-Newtonian advance, 42.98 arcseconds a century (Einstein, 1915), from the
    Sun's G M, Mercury's mean elements and c."""
    return advance_per_century(
        units.SUN_GM, MERCURY_SEMI_MAJOR_AXIS, MERCURY_ECCENTRICITY, SPEED_OF_LIGHT
    )
