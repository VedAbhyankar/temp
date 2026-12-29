"""The Moon's orbit today: its mean distance and sidereal period, and the Earth's surface pull, each
read at its source with its uncertainty, for the Moon's centripetal acceleration beside the surface
pull scaled by the inverse square of the distance.

The sidereal month is worked from the Moon's mean longitude L = F + Omega of the IERS Conventions
(2010), eq. (5.43), whose rate is reckoned from the moving mean equinox of date: the general
precession in longitude p_A, eq. (5.44), taken off, with the correction -0.302 +- 0.003 "/cy that
lunar laser ranging found to the precession constant (Chapront et al. 2002), leaves the rate
reckoned from a fixed direction, the sidereal mean motion n. The sidereal month is 2 pi / n.

The distance is the semimajor axis of the precessing ellipse JPL fitted to its lunar ephemeris
DE405/LE405, as JPL's table of mean elements prints it, 384400 km to the kilometre. The surface pull
is the IERS mean equatorial gravity g_E at the equatorial radius a_E (Table 1.1), which holds the
Earth's spin and figure as well as its attraction; those, the Moon's own mass, the Sun's tide and
the eccentricity are the inverse-square law's omitted terms here, each worked in
`inverse_square_terms` with its size (A0.40, item 72).
"""

from mathematics.special.angles import PI
from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    Quantity,
    decimal,
    sqrt,
)
from simulation.epistemic.data import Dataset, Measurement, Source, measured

IERS_2010_CHAPTER_1 = Source(
    "G. Petit and B. Luzum (eds.), IERS Conventions (2010), IERS Technical Note No. 36, Frankfurt "
    "am Main: Verlag des Bundesamts fur Kartographie und Geodasie (2010), chapter 1, 'General "
    "definitions and numerical standards', the online text updated 2017-11-06, read 2026-12-01",
    where="Table 1.1, 'IERS numerical standards' (p. 3 of the chapter): 'g_E 9.7803278 ms-2, "
    "1 x 10-6 ms-2, [8] Mean equatorial gravity'; 'a_E 6378136.6 m, 0.1 m, [8] Equatorial radius "
    "of the Earth'; 'J2 1.0826359 x 10-3, 1 x 10-10'; 'mu 0.0123000371, 4 x 10-10, [6] "
    "Moon-Earth mass ratio'; a_E, J2 and g_E 'zero tide' values, ref. [8] Groten 2004. Table 1.2, "
    "'Parameters of the Geodetic Reference System GRS80' (p. 4): 'omega 7.292115 x 10-5 rads-1, "
    "Nominal mean Earth's angular velocity', printed with no uncertainty",
    url="https://iers-conventions.obspm.fr/content/chapter1/icc1.pdf",
)
IERS_2010_CHAPTER_5 = Source(
    "G. Petit and B. Luzum (eds.), IERS Conventions (2010), IERS Technical Note No. 36, chapter 5, "
    "'Transformation between the International Terrestrial Reference System and the Geocentric "
    "Celestial Reference System', section 5.7, read 2026-12-01",
    where="eq. (5.43), p. 23, after Simon et al. (1994), t in Julian centuries of TDB: 'F3 = F = "
    "L - Omega = 93.27209062 deg + 1739527262.847800 t ...', 'F5 = Omega = Mean Longitude of the "
    "Ascending Node of the Moon = 125.04455501 deg - 6962890.543100 t ...', 'where L is the Mean "
    "Longitude of the Moon', rates in arcseconds; eq. (5.44), in radians: 'F8 = L_E = 1.753470314 "
    "+ 628.3075849991 x t', 'F14 = p_A = 0.02438175 x t + 0.00000538691 x t2', the general "
    "precession, 'from Kinoshita and Souchay (1990)'",
    url="https://iers-conventions.obspm.fr/content/chapter5/icc5.pdf",
)
CHAPRONT_2002 = Source(
    "J. Chapront, M. Chapront-Touze, G. Francou and P. Shelus, 'Recent contributions to LLR "
    "analysis', 13th International Laser Ranging Workshop, Washington DC, 7-11 October 2002; its "
    "results published in Chapront, Chapront-Touze and Francou, Astron. Astrophys. 387, 700-709 "
    "(2002), unread",
    where="the section on the precession constant: over 1996-2001 'Dp = -0.302 +- 0.003 \"/cy', "
    "the correction to the IAU76 precession constant from LLR, VLBI agreeing within 0.03 mas/year",
    url="https://ilrs.cddis.eosdis.nasa.gov/lw13/docs/papers/llr_chapront_1m.pdf",
)
JPL_MEAN_ELEMENTS = Source(
    "JPL Solar System Dynamics, 'Planetary Satellite Mean Elements', the table of mean orbital "
    "elements, read 2026-12-01",
    where="the Moon's row: Ephemeris 'DE405/LE405', Frame 'ecliptic', Epoch '2000-01-01.5', "
    "'a (km) 384400.', 'e 0.0554', 'P (days) 27.322', Ref. 'n/a'; the page: 'Mean elements, in "
    "this context, are ... the elements of a precessing ellipse' fitted to the integrated "
    "orbit, 'not intended for ephemeris computation'",
    url="https://ssd.jpl.nasa.gov/sats/elem/",
)

ARCSECOND = PI / decimal("648000", DIMENSIONLESS)  # pi / (180 x 3600) rad, exact in the range
JULIAN_CENTURY = decimal("3155760000", SECOND)  # 36525 days of 86400 s, exact by definition
# The rates as eqs. (5.43) and (5.44) print them, per Julian century; least counts 1e-6 "/cy for
# F and Omega, 1e-8 rad/cy for p_A, 1e-10 rad/cy for L_E.
F_RATE = "1739527262.847800"
OMEGA_RATE = "-6962890.543100"
PA_RATE = "0.02438175"
EARTH_LONGITUDE_RATE = "628.3075849991"
LLR_PRECESSION_CORRECTION = ("-0.302", "0.003")  # Chapront et al. 2002, arcseconds per century


def _per_second(text, unit, least_count):
    """A rate per Julian century as printed, in radians per second, widened by half its least
    count (the printed digits' own bound)."""
    rate = decimal(text, DIMENSIONLESS) * unit
    return rate.widened_by(decimal(least_count, DIMENSIONLESS) * unit * 0.5) / JULIAN_CENTURY


def precession_rate():
    """p_A's rate, eq. (5.44), with the LLR correction added at its nominal value; its sigma is
    returned apart, from the correction's stated 0.003 "/cy."""
    printed = _per_second(PA_RATE, Quantity(1.0, DIMENSIONLESS), "1e-8")
    correction = decimal(LLR_PRECESSION_CORRECTION[0], DIMENSIONLESS) * ARCSECOND / JULIAN_CENTURY
    return printed + correction


def sidereal_mean_motion():
    """n = dL/dt - dp/dt, the Moon's mean longitude L = F + Omega reckoned from the fixed equinox,
    in rad/s (eqs. 5.43 and 5.44, the LLR correction to p)."""
    longitude = _per_second(F_RATE, ARCSECOND, "1e-6") + _per_second(OMEGA_RATE, ARCSECOND, "1e-6")
    return longitude - precession_rate()


def earth_sidereal_mean_motion():
    """The Earth's sidereal mean motion about the Sun, dL_E/dt - dp/dt, in rad/s (eq. 5.44)."""
    return _per_second(EARTH_LONGITUDE_RATE, Quantity(1.0, DIMENSIONLESS), "1e-10") - precession_rate()


def _sidereal_month():
    """2 pi / n in seconds; sigma from the LLR correction's 0.003 "/cy, propagated as dT/T = dn/n."""
    n = sidereal_mean_motion()
    period = 2.0 * PI / n
    sigma_n = decimal(LLR_PRECESSION_CORRECTION[1], DIMENSIONLESS) * ARCSECOND / JULIAN_CENTURY
    return Measurement(
        "The Moon's sidereal month, from the IERS mean longitude and the LLR precession",
        period,
        period * sigma_n / n,
        IERS_2010_CHAPTER_5,
        note="2 pi / n, n = d(F + Omega)/dt - dp_A/dt, eqs. (5.43) and (5.44), p_A corrected by "
        "Chapront et al. (2002) -0.302 +- 0.003 \"/cy; in seconds of TDB, which differ from TT's "
        "by periodic terms below 2 ms only; the printed digits' half least counts held in the range",
        basis="stated",
    )


def _mean_distance():
    """JPL's 384400. km: least count one kilometre by the printed point, a maximum of half of it."""
    return measured(
        "The Moon's mean distance, the semimajor axis of JPL's mean ellipse (DE405/LE405)",
        "384400000", "500", METRE, JPL_MEAN_ELEMENTS, kind="maximum",
        note="printed '384400.' km; half a kilometre as the bound of the printed digits, sigma = "
        "500 m / sqrt 3. The mean ellipse is fitted, and other mean distances differ by hundreds "
        "of kilometres: that spread is the eccentricity's model error (inverse_square_terms)",
    )


LUNAR_ORBIT = Dataset(
    "LUNAR_ORBIT",
    "The Moon's orbit today and the Earth's surface pull: the IERS Conventions (2010), lunar laser "
    "ranging's precession and JPL's mean elements",
    IERS_2010_CHAPTER_1,
    [
        _sidereal_month(),
        _mean_distance(),
        measured("The Moon's eccentricity, JPL's mean ellipse", "0.0554", "0.00005", DIMENSIONLESS,
                 JPL_MEAN_ELEMENTS, kind="maximum", note="printed '0.0554'"),
        measured("Mean equatorial gravity g_E, zero tide", "9.7803278", "1e-6",
                 METRE_PER_SECOND_SQUARED, IERS_2010_CHAPTER_1),
        measured("Equatorial radius of the Earth a_E, zero tide", "6378136.6", "0.1", METRE,
                 IERS_2010_CHAPTER_1),
        measured("J2 of the Earth, zero tide", "1.0826359e-3", "1e-10", DIMENSIONLESS,
                 IERS_2010_CHAPTER_1),
        measured("Moon-Earth mass ratio mu", "0.0123000371", "4e-10", DIMENSIONLESS,
                 IERS_2010_CHAPTER_1),
    ],
    note="The sidereal month and the distance are measured; g_E and a_E give the surface pull. The "
    "Earth's spin, 7.292115e-5 rad/s, is GRS80's nominal figure, printed with no uncertainty.",
)

EARTH_SPIN = decimal("7.292115e-5", SECOND**-1)  # Table 1.2, GRS80's nominal figure


def centripetal_from_orbit():
    """4 pi^2 a / T^2, the Moon's acceleration toward the Earth on a circle of the mean distance a
    in the sidereal month T, as a Measurement: sigma = a_c sqrt((sigma_a/a)^2 + (2 sigma_T/T)^2),
    the two errors independent (JCGM 100:2008, 5.1.2)."""
    distance = LUNAR_ORBIT["The Moon's mean distance, the semimajor axis of JPL's mean ellipse (DE405/LE405)"]
    month = LUNAR_ORBIT["The Moon's sidereal month, from the IERS mean longitude and the LLR precession"]
    omega = 2.0 * PI / month.value
    value = omega * omega * distance.value
    share_a = distance.sigma / distance.value
    share_t = 2.0 * month.sigma / month.value
    return Measurement(
        "The Moon's centripetal acceleration, 4 pi^2 a / T^2",
        value,
        value * sqrt(share_a * share_a + share_t * share_t),
        JPL_MEAN_ELEMENTS,
        note="a from JPL's mean elements, T from the IERS mean longitude with the LLR precession",
        basis="stated",
    )


def surface_pull_scaled(distance):
    """g_E (a_E / r)^2: the surface pull carried to the distance r by the inverse square."""
    g = LUNAR_ORBIT["Mean equatorial gravity g_E, zero tide"].value
    radius = LUNAR_ORBIT["Equatorial radius of the Earth a_E, zero tide"].value
    ratio = radius / distance
    return g * ratio * ratio


def inverse_square_terms():
    """The shares the bare g_E (a_E/r)^2 leaves out of the Moon's acceleration, each a first
    omitted term, signed, as fractions of it:

    - the Moon's mass: two bodies about their centre of mass accelerate toward each other at
      G (M + m) / r^2, so the share is mu = m / M;
    - the Earth's spin: g_E is the effective pull at the equator, the attraction less the
      centripetal omega^2 a_E, so the attraction is larger by omega^2 a_E / g_E;
    - the Earth's figure: on the equator the J2 term adds (3/2) J2 to the attraction G M / a_E^2,
      while at the Moon's distance it is (3/2) J2 (a_E/r)^2, below 1e-6, so the share is -(3/2) J2;
    - the Sun's tide: its tidal acceleration along the Earth-Moon line, G M_S r (3 cos^2 theta - 1)
      / D^3, averaged over the synodic angle (cos^2 mean 1/2), is (1/2) G M_S r / D^3 = (1/2) n_E^2 r
      outward (G M_S / D^3 = n_E^2 by the Earth's own orbit); against n^2 r it is -(1/2)(n_E/n)^2;
    - the eccentricity: on an ellipse n^2 a^3 = G M holds for the semimajor axis a, while the
      time mean of r is a (1 + e^2/2); a circle's radius is either, and a_c = n^2 r against
      G M / r^2 shifts as r^3, so the share is (3/2) e^2, its sign undecided.

    Returns (name, share) pairs as quantities."""
    mu = LUNAR_ORBIT["Moon-Earth mass ratio mu"].value
    g = LUNAR_ORBIT["Mean equatorial gravity g_E, zero tide"].value
    radius = LUNAR_ORBIT["Equatorial radius of the Earth a_E, zero tide"].value
    j2 = LUNAR_ORBIT["J2 of the Earth, zero tide"].value
    e = LUNAR_ORBIT["The Moon's eccentricity, JPL's mean ellipse"].value
    ratio = earth_sidereal_mean_motion() / sidereal_mean_motion()
    return [
        ("the Moon's mass, mu", mu),
        ("the Earth's spin, omega^2 a_E / g_E", EARTH_SPIN * EARTH_SPIN * radius / g),
        ("the Earth's figure, -(3/2) J2", -1.5 * j2),
        ("the Sun's tide, -(1/2)(n_E/n)^2", -0.5 * ratio * ratio),
        ("the eccentricity, (3/2) e^2", 1.5 * e * e),
    ]


def quadrature(shares):
    """sqrt(sum s_i^2): independent shares combined as standard uncertainties (JCGM 100:2008)."""
    total = Quantity(0.0, DIMENSIONLESS)
    for share in shares:
        total = total + share * share
    return sqrt(total)



def corrected_pull(distance):
    """g_E (a_E/r)^2 times (1 + s) for each signed share of `inverse_square_terms` but the
    eccentricity, whose sign is undecided: the mass, spin, figure and tide put back."""
    scaled = surface_pull_scaled(distance)
    for name, share in inverse_square_terms():
        if not name.startswith("the eccentricity"):
            scaled = scaled * (1.0 + share)
    return scaled


def corrected_terms():
    """The shares the corrected pull still leaves out: the eccentricity's (3/2) e^2, and the Sun's
    next order, (n_E/n)^3, the first omitted power of the lunar theory's small ratio n_E/n."""
    ratio = earth_sidereal_mean_motion() / sidereal_mean_motion()
    eccentricity = [share for name, share in inverse_square_terms() if name.startswith("the eccentricity")]
    return eccentricity + [ratio * ratio * ratio]
