"""Kepler's third law in the figures: Kepler's own table of the six planets (Harmonices mundi,
1619) and the modern mean elements (JPL), the data the "Newton's world" presets of Tier 5 set
beside the law of each universe (docs/plans/scenarios.md).

Kepler's table was read on 2026-10-07 from the Internet Archive's scan of the 1619 printing,
Book V, chapter 4: the periods on p. 193 (leaf n284), in days and sixtieths of a day ("Diebus,
Diei scrupulis"); the extreme distances on p. 195 (leaf n286), in parts of which the Earth's
mean distance holds 1000, found "per accuratissimas Tychonis Brahei observationes". The
printing labels Mercury's pair "Saturni Aphel. 470, Perihelium 307": a misprint, the last row
of the table, between Venus and the end, and Mercury's by its size. The period of Saturn reads
10759 under a worn digit; its daily mean motion beside it, 2' 0" 27''', is 360 degrees over
10759.2 days to the third, which settles it.

Kepler printed no uncertainty. A sigma for his periods is estimated from the scatter of his
table about his own law, T proportional to a^(3/2), the Earth's row its unit (one parameter
fitted): it cannot test that law, and is set beside the other powers a universe may have
(A0.40, DATA.md rule 3).

The modern periods are 360 degrees over the rate of the mean longitude in Table 1 of JPL's
"Approximate Positions of the Planets" (1800 AD to 2050 AD, mean ecliptic and equinox of J2000,
so sidereal), the semi-major axes from the same table, saved whole in
files/jpl_approx_pos.txt. The table prints no uncertainty on a or on the rate. Their sigma is
estimated from their scatter about Newton's two-body period 2 pi sqrt(a^3 / G(M + m)), with
G M of the Sun and of each planet from DE440 (files/jpl_astro_par.txt), no parameter fitted:
it measures what the planets' pulls on one another do to the mean elements, and cannot test
Newton's two-body law, only the laws beside it. Conventions: docs/guides/data.md.
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    SECOND,
    Dimension,
    decimal,
    sqrt,
)
from engine.tier1_vectors.angles import PI
from simulation.data import Dataset, Source, scatter_estimated

DAY = decimal("86400", SECOND)
SCRUPLES_IN_A_DAY = decimal("60", DIMENSIONLESS)  # Kepler's 'Diei scrupula': sixtieths of a day
DEGREES_IN_A_TURN = decimal("360", DIMENSIONLESS)
JULIAN_CENTURY = decimal("36525", SECOND) * decimal("86400", DIMENSIONLESS)
ASTRONOMICAL_UNIT = decimal("149597870700", METRE)  # exact, IAU 2012 resolution B2
GM = Dimension(3, -2)  # m^3 / s^2
KM3 = decimal("1e9", DIMENSIONLESS)  # km^3 in m^3

KEPLER_1619 = Source(
    "J. Kepler, Harmonices mundi libri V (Linz: J. Planck, 1619), Book V, chapter 4",
    where="p. 193, the table of periods 'ut sequitur in Tabella': Saturnus 10759 d 12, Iupiter "
    "4332 d 37, Mars 686 d 59, Tellus cum Luna 365 d 15, Venus 224 d 42, Mercurius 87 d 58 "
    "(days and sixtieths of a day); p. 195, the extreme distances 'per accuratissimas Tychonis "
    "Brahei observationes': Saturn 10052 and 8968, Jupiter 5451 and 4949, Mars 1665 and 1382, "
    "the Earth 1018 and 982, Venus 729 and 719, Mercury (printed 'Saturni') 470 and 307. Read "
    "from the Internet Archive's scan, leaves n284 and n286",
    url="https://archive.org/details/ioanniskepplerih00kepl/page/n284",
)
JPL_ELEMENTS = Source(
    "E. M. Standish and J. G. Williams, 'Approximate Positions of the Planets', JPL Solar "
    "System Dynamics, Table 1 (1800 AD to 2050 AD, mean ecliptic and equinox of J2000)",
    where="the columns a (au) and the rate of L (deg per Julian century); saved whole in "
    "simulation/datasets/files/jpl_approx_pos.txt, retrieved 2026-10-07",
    url="https://ssd.jpl.nasa.gov/planets/approx_pos.html",
)
DE440 = Source(
    "R. S. Park, W. M. Folkner, J. G. Williams and D. H. Boggs, 'The JPL Planetary and Lunar "
    "Ephemerides DE440 and DE441', Astronomical Journal 161, 105 (2021), as JPL's "
    "'Astrodynamic Parameters' page lists them",
    where="GM of the Sun, 1.32712440041279419e20 m^3/s^2, and of each planet in km^3/s^2; saved in "
    "simulation/datasets/files/jpl_astro_par.txt, retrieved 2026-10-07",
    url="https://ssd.jpl.nasa.gov/astro_par.html",
)

PLANETS = ("Mercury", "Venus", "Earth", "Mars", "Jupiter", "Saturn")

# Kepler, as printed: (days, sixtieths of a day) and (aphelion, perihelion) in parts of which the
# Earth's mean distance is 1000.
KEPLER_PERIODS = {
    "Saturn": ("10759", "12"),
    "Jupiter": ("4332", "37"),
    "Mars": ("686", "59"),
    "Earth": ("365", "15"),
    "Venus": ("224", "42"),
    "Mercury": ("87", "58"),
}
KEPLER_EXTREMES = {
    "Saturn": ("10052", "8968"),
    "Jupiter": ("5451", "4949"),
    "Mars": ("1665", "1382"),
    "Earth": ("1018", "982"),
    "Venus": ("729", "719"),
    "Mercury": ("470", "307"),
}
KEPLER_UNIT = decimal("1000", DIMENSIONLESS)  # the Earth's mean distance, in Kepler's parts

# JPL Table 1, as printed: a (au), e, and the rate of the mean longitude (deg per century).
JPL_TABLE_1 = {
    "Mercury": ("0.38709927", "0.20563593", "149472.67411175"),
    "Venus": ("0.72333566", "0.00677672", "58517.81538729"),
    "Earth": ("1.00000261", "0.01671123", "35999.37244981"),  # the Earth-Moon barycentre
    "Mars": ("1.52371034", "0.09339410", "19140.30268499"),
    "Jupiter": ("5.20288700", "0.04838624", "3034.74612775"),
    "Saturn": ("9.53667594", "0.05386179", "1222.49362201"),
}
# DE440, as printed, km^3/s^2: each planet's system (the Earth with the Moon).
GM_SUN = decimal("1.32712440041279419e20", GM)
GM_PLANET_KM3 = {
    "Mercury": ("22031.868551",),
    "Venus": ("324858.592000",),
    "Earth": ("398600.435507", "4902.800118"),
    "Mars": ("42828.375816",),
    "Jupiter": ("126712764.100000",),
    "Saturn": ("37940584.841800",),
}


def kepler_period(planet):
    """Kepler's period, his days and sixtieths of a day converted to seconds."""
    days, scruples = KEPLER_PERIODS[planet]
    count = decimal(days, DIMENSIONLESS) + decimal(scruples, DIMENSIONLESS) / SCRUPLES_IN_A_DAY
    return count * DAY


def kepler_distance(planet):
    """Kepler's mean distance, half the sum of his extremes, in the Earth's mean distance."""
    far, near = (decimal(text, DIMENSIONLESS) for text in KEPLER_EXTREMES[planet])
    return (far + near) / decimal("2", DIMENSIONLESS) / KEPLER_UNIT


def jpl_axis(planet):
    """The semi-major axis of JPL's Table 1, in au, as a number."""
    return decimal(JPL_TABLE_1[planet][0], DIMENSIONLESS)


def jpl_period(planet):
    """360 degrees over the rate of the mean longitude: the sidereal period, in seconds."""
    rate = decimal(JPL_TABLE_1[planet][2], DIMENSIONLESS)
    return DEGREES_IN_A_TURN / rate * JULIAN_CENTURY


def gm_planet(planet):
    """G M of the planet's system from DE440, in m^3/s^2."""
    total = sum((decimal(t, DIMENSIONLESS) for t in GM_PLANET_KM3[planet]), 0.0 * KM3)
    return total * KM3 * decimal("1", GM)


def newton_period(planet):
    """Newton's two-body period of the planet about the Sun: 2 pi sqrt(a^3 / G(M + m))."""
    a = jpl_axis(planet) * ASTRONOMICAL_UNIT
    return decimal("2", DIMENSIONLESS) * PI * sqrt(a * a * a / (GM_SUN + gm_planet(planet)))


def _sesquialter(ratio):
    return ratio * sqrt(ratio)


def _kepler_rows():
    earth = kepler_period("Earth")
    return scatter_estimated(
        [f"Kepler 1619: {p}'s period" for p in PLANETS],
        [kepler_period(p) for p in PLANETS],
        SECOND,
        "Kepler's law T proportional to a^(3/2), his own distances, the Earth's row its unit",
        [earth * _sesquialter(kepler_distance(p)) for p in PLANETS],
        1,
        KEPLER_1619,
        note="printed in days and sixtieths of a day, converted to seconds here; sigma from the "
        "table's scatter about the sesquialter law",
    )


def _jpl_rows():
    return scatter_estimated(
        [f"JPL: {p}'s sidereal period" for p in PLANETS],
        [jpl_period(p) for p in PLANETS],
        SECOND,
        "Newton's two-body period with DE440's G M of the Sun and of the planet",
        [newton_period(p) for p in PLANETS],
        0,
        JPL_ELEMENTS,
        note="360 degrees over the rate of the mean longitude; sigma from the scatter about "
        "Newton's two-body period, which the planets' pulls on one another make",
    )


THIRD_LAW = Dataset(
    "THIRD_LAW",
    "Kepler's third law: Kepler's 1619 table of the six planets and JPL's mean elements",
    KEPLER_1619,
    _kepler_rows() + _jpl_rows(),
    note="Kepler's periods in days and sixtieths of a day, his distances in parts of the "
    "Earth's mean distance (1000); JPL's periods from the mean longitude's rate. Neither prints "
    "an uncertainty: each sigma is estimated from a scatter about a law (DATA.md rule 3), which "
    "tests the other laws only.",
)
