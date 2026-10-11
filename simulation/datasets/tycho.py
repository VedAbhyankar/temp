"""Tycho's oppositions of Mars as Kepler tabled them in the Astronomia nova (1609): the data
Tier 5's Mars preset sets beside the ellipse, the circle with an equant and the eccentric
circle (docs/plans/scenarios.md).

Kepler's table closes chapter 15, p. 90 of the 1609 printing: twelve "loca eccentrica" of
Mars, its places seen from the Sun at the moments of opposition, 1580 to 1604, freed of the
"inaequalitas secunda", the Earth's own motion. The dates are "Stylo veteri", the Julian
calendar; the hours and minutes are counted from noon, at Uraniborg; the longitudes are in
signs, degrees, minutes and seconds of the zodiac, from the equinox of their date. Read on
2026-10-07 from the page image of the Internet Archive's scan, leaf n131.

Kepler prints no uncertainty beside the table. Each sigma is estimated from the twelve places'
scatter about the ellipse of JPL's mean elements (Table 2a, 3000 BC to 3000 AD), carried to
the equinox of each date by the general precession, no parameter fitted: it measures Tycho's
errors, Kepler's reductions and the mean elements' own, and cannot test the ellipse, only the
circles beside it (A0.40, DATA.md rule 3). The pattern of those residuals, a sine in the Earth's
anomaly, is Tycho's solar theory carried into the places; `solar_error` estimates it and
`shape_test` sets the ellipse against the equant by the residuals' pattern
(simulation/presets/explainers/MARS_ELLIPSE_AND_EQUANT.md). Conventions: docs/DATA.md.
"""

import math

from engine.tier0_kinematics_scalar.portable import compensated_sum
from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Quantity, decimal
from simulation.data import Dataset, Measurement, Source

ASTRONOMIA_NOVA = Source(
    "J. Kepler, Astronomia nova aitiologetos, seu physica coelestis, tradita commentariis de "
    "motibus stellae Martis (Heidelberg, 1609), chapter 15",
    where="p. 90, the table after 'Exponam itaque loca omnia in sequenti tabella': twelve "
    "oppositions, 'Stylo veteri', hours and minutes, longitude in signs, degrees, minutes and "
    "seconds, latitude, mean longitude. Read from the page image of the Internet Archive's "
    "scan, leaf n131",
    url="https://archive.org/details/astronomianovaai00kepl/page/n131",
)

SIGNS = ("Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio",
         "Sagittarius", "Capricorn", "Aquarius", "Pisces")  # fmt: skip
# As printed: (year, month, day of the Julian calendar, hours, minutes after noon, sign,
# degrees, minutes, seconds).
OPPOSITIONS = (
    ("1580", "11", "18", "1", "31", "Gemini", "6", "28", "35"),
    ("1582", "12", "28", "3", "58", "Cancer", "16", "55", "30"),
    ("1585", "1", "30", "19", "14", "Leo", "21", "36", "10"),
    ("1587", "3", "6", "7", "23", "Virgo", "25", "43", "0"),
    ("1589", "4", "14", "6", "23", "Scorpio", "4", "23", "0"),
    ("1591", "6", "8", "7", "43", "Sagittarius", "26", "43", "0"),
    ("1593", "8", "25", "17", "27", "Pisces", "12", "16", "0"),
    ("1595", "10", "31", "0", "39", "Taurus", "17", "31", "40"),
    ("1597", "12", "13", "15", "54", "Cancer", "2", "28", "0"),
    ("1600", "1", "18", "14", "2", "Leo", "8", "38", "0"),
    ("1602", "2", "20", "14", "13", "Virgo", "12", "27", "0"),
    ("1604", "3", "28", "16", "23", "Libra", "18", "37", "10"),
)
NUMERALS = ("I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII")
URANIBORG_EAST = decimal("12.7", DIMENSIONLESS)  # degrees east of Greenwich, 12 deg 42'
DEGREE = math.pi / 180.0

# JPL's mean elements of Mars, Table 2a (3000 BC to 3000 AD), as printed (files/
# jpl_approx_pos.txt): a (au), e, I, L, longitude of perihelion, of the node (deg); each with
# its rate per Julian century.
MARS_2A = (
    ("1.52371243", "0.09336511", "1.85181869", "-4.56813164", "-23.91744784", "49.71320984"),
    ("0.00000097", "0.00009149", "-0.00724757", "19140.29934243", "0.45223625", "-0.26852431"),
)
PRECESSION = 5028.83  # arcsec per Julian century, general precession in longitude (JPL)
# A model place's range (radians): JPL's stated maximum error in Mars's heliocentric longitude
# over 3000 BC to 3000 AD, 100 arcsec, and the precession's second-order term and the ecliptic's
# own motion over four centuries, bounded at 20 arcsec: an estimate, labelled so.
MODEL_RADIUS = 120.0 / 3600.0 * DEGREE


def julian_day(year, month, day):
    """The Julian day number at Greenwich noon of a date of the Julian calendar."""
    y, m = (year - 1, month + 12) if month <= 2 else (year, month)
    return math.floor(365.25 * (y + 4716)) + math.floor(30.6001 * (m + 1)) + day - 1524


def moment(row):
    """The opposition's moment in Julian centuries from J2000: the Julian day of the date,
    plus the hours after noon at Uraniborg, less Uraniborg's longitude, 50.8 minutes."""
    year, month, day, hours, minutes = (int(t) for t in row[:5])
    jd = julian_day(year, month, day) + (hours + minutes / 60.0) / 24.0
    jd -= URANIBORG_EAST.value / 360.0
    return (jd - 2451545.0) / 36525.0


def longitude(row):
    """The printed place as an angle from the equinox, in radians, worked in decimals."""
    sign = decimal(str(30 * SIGNS.index(row[5])), DIMENSIONLESS)
    deg, mins, secs = (decimal(t, DIMENSIONLESS) for t in row[6:9])
    sixty = decimal("60", DIMENSIONLESS)
    degrees = sign + deg + mins / sixty + secs / (sixty * sixty)
    return degrees * Quantity(DEGREE, DIMENSIONLESS, radius=1e-18)


def _elements(t):
    return [float(v) + float(r) * t for v, r in zip(*MARS_2A)]


def _anomalies(t):
    """e, the mean anomaly and the true anomaly of the ellipse at t (radians), and the
    longitude of perihelion in the ecliptic (radians), with the 3D projection's angles."""
    a, e, inc, mean_longitude, perihelion, node = _elements(t)
    mean = math.radians(mean_longitude - perihelion)
    eccentric = mean
    for _ in range(60):  # Newton's method on Kepler's equation, E - e sin E = M
        eccentric -= (eccentric - e * math.sin(eccentric) - mean) / (1 - e * math.cos(eccentric))
    true = 2.0 * math.atan2(math.sqrt(1 + e) * math.sin(eccentric / 2),
                            math.sqrt(1 - e) * math.cos(eccentric / 2))  # fmt: skip
    return e, mean, true, math.radians(perihelion - node), math.radians(node), math.radians(inc)


def _ecliptic(anomaly, argument, node, inc):
    """The heliocentric ecliptic longitude of a point at `anomaly` from perihelion in the
    orbit's plane (J2000 frame)."""
    u = anomaly + argument
    x = math.cos(u) * math.cos(node) - math.sin(u) * math.sin(node) * math.cos(inc)
    y = math.cos(u) * math.sin(node) + math.sin(u) * math.cos(node) * math.cos(inc)
    return math.atan2(y, x)


def _equant_anomaly(e, mean):
    """The angle from perihelion, seen from the Sun, of a planet on a circle of radius a about
    a centre a e from the Sun, moving uniformly about the equant 2 a e from the Sun, the
    eccentricity bisected (Ptolemy's equant, which Kepler tested): along the line from the
    equant at angle M, rho = a (e cos M + sqrt(1 - e^2 sin^2 M))."""
    rho = e * math.cos(mean) + math.sqrt(1.0 - (e * math.sin(mean)) ** 2)
    return math.atan2(rho * math.sin(mean), -2.0 * e + rho * math.cos(mean))


def _eccentric_anomaly_uniform(e, mean):
    """The angle from perihelion, seen from the Sun, of a planet moving uniformly about the
    centre of its circle, a e from the Sun (Hipparchus's eccentric, without an equant)."""
    return math.atan2(math.sin(mean), math.cos(mean) - e)


def model_place(t, model):
    """A model's heliocentric longitude of Mars at t, radians from the equinox of date.
    model: "ellipse", "equant" or "eccentric"."""
    e, mean, true, argument, node, inc = _anomalies(t)
    anomaly = {
        "ellipse": true,
        "equant": _equant_anomaly(e, mean),
        "eccentric": _eccentric_anomaly_uniform(e, mean),
    }[model]
    return _ecliptic(anomaly, argument, node, inc) + math.radians(PRECESSION * t / 3600.0)


def near(place, reference):
    """The angle equal to `place` modulo a turn that lies within half a turn of `reference`."""
    return reference + math.remainder(place - reference, 2.0 * math.pi)


def predicted(row, model):
    """The model's place at the row's moment, beside the printed place, as a quantity whose
    range is MODEL_RADIUS: JPL's stated maximum and the precession's bound, an estimate. The
    floats' own rounding, below 1e-12 rad, lies far inside it."""
    printed = longitude(row).value
    place = near(model_place(moment(row), model), printed)
    return Quantity(place, DIMENSIONLESS, radius=MODEL_RADIUS)


def _rows():
    """The twelve places, each sigma the residuals' root mean square about the ellipse, n of
    12 and no parameter fitted (A0.40, DATA.md rule 3). The residuals of an angle are
    differences, so sigma is the same angle for every row."""
    places = [longitude(row) for row in OPPOSITIONS]
    ellipse = [predicted(row, "ellipse") for row in OPPOSITIONS]
    residuals = [p.value - m.value for p, m in zip(places, ellipse)]
    spread = math.sqrt(compensated_sum(r * r for r in residuals) / len(residuals))
    sigma = Quantity(spread, DIMENSIONLESS)
    basis = "scatter about the ellipse of JPL's mean elements, carried to the equinox of date"
    return [
        Measurement(
            f"Tycho's opposition {n}, {row[0]}",
            place,
            sigma,
            ASTRONOMIA_NOVA,
            note="Mars's place seen from the Sun, radians from the equinox of date",
            basis=basis,
        )
        for n, row, place in zip(NUMERALS, OPPOSITIONS, places)
    ]


TYCHO_MARS = Dataset(
    "TYCHO_MARS",
    "Tycho's twelve oppositions of Mars, 1580 to 1604, as Kepler tabled them in 1609",
    ASTRONOMIA_NOVA,
    _rows(),
    note="Longitudes in radians from the equinox of date; one sigma for all twelve, the root "
    "mean square of their residuals about the ellipse.",
)


# Tycho's solar theory, the apparent Sun Kepler reduced the oppositions to (chapter 15): an
# eccentric circle, the Sun uniform about its centre, eccentricity 3584 parts of 100 000
# (Astronomia nova, chapter 5, Donahue's translation p. 147; chapter 23 finds the Earth's own
# eccentricity near half of it).
TYCHO_SUN_ECCENTRICITY = 0.03584
# JPL's Table 2a, the Earth-Moon barycentre, as printed (files/jpl_approx_pos.txt).
EARTH_2A = (
    ("1.00000018", "0.01673163", "-0.00054346", "100.46691572", "102.93005885", "-5.11260389"),
    ("-0.00000003", "-0.00003661", "-0.01337178", "35999.37306329", "0.31795260", "-0.24123856"),
)


def _kepler(e, mean):
    """The true anomaly and r / a on an ellipse of eccentricity e at mean anomaly `mean`."""
    eccentric = mean
    for _ in range(60):  # Newton's method on Kepler's equation, E - e sin E = M
        eccentric -= (eccentric - e * math.sin(eccentric) - mean) / (1 - e * math.cos(eccentric))
    true = 2.0 * math.atan2(math.sqrt(1 + e) * math.sin(eccentric / 2),
                            math.sqrt(1 - e) * math.cos(eccentric / 2))  # fmt: skip
    return true, 1.0 - e * math.cos(eccentric)


def solar_error(row):
    """The error Tycho's solar theory puts into the row's place, radians, estimated.

        error = (nu_Tycho - nu_Earth) R / r

    nu_Tycho = atan2(sin M, cos M - e_Tycho), an eccentric circle; nu_Earth, the ellipse of
    JPL's Earth at the same mean anomaly M. A Sun off by d makes the opposition's moment off,
    and the place read then off by d R / r: R the Earth's, r Mars's distance from the Sun.
    Tycho's own apogee and mean Sun are left out: an estimate.
    """
    t = moment(row)
    a, e, _, mean_longitude, perihelion, _ = [float(v) + float(r) * t for v, r in zip(*EARTH_2A)]
    mean = math.radians(mean_longitude - perihelion)
    true, earth_r = _kepler(e, mean)
    tycho = math.atan2(math.sin(mean), math.cos(mean) - TYCHO_SUN_ECCENTRICITY)
    mars_a, mars_e = _elements(t)[:2]
    mars_true = _anomalies(t)[2]
    mars_r = mars_a * (1 - mars_e**2) / (1 + mars_e * math.cos(mars_true))
    return math.remainder(tycho - true, 2.0 * math.pi) * a * earth_r / mars_r


def residuals(model, corrected=False):
    """Each printed place less the model's, radians; `corrected` takes the solar error out."""
    return [
        longitude(row).value - predicted(row, model).value - (solar_error(row) if corrected else 0.0)
        for row in OPPOSITIONS
    ]


def _t_two_sided(t, dof):
    """P(|T| > t) for Student's t with `dof` degrees of freedom, by Simpson's rule: below 1
    from the middle, 1 - 2 * integral over [0, t]; above, the tail, x = t / s for s in (0, 1],
    so a small p keeps its digits."""
    norm = math.exp(math.lgamma((dof + 1) / 2) - math.lgamma(dof / 2)) / math.sqrt(dof * math.pi)
    t, n = abs(t), 4000

    def density(x):
        return (1 + x * x / dof) ** (-(dof + 1) / 2)

    def tail(s):
        return 0.0 if s == 0.0 else density(t / s) * t / (s * s)

    weights = [1 if k in (0, n) else 4 if k % 2 else 2 for k in range(n + 1)]
    if t < 1.0:
        middle = compensated_sum(w * density(t * k / n) for w, k in zip(weights, range(n + 1))) * t / (3 * n)
        return 1.0 - 2.0 * norm * middle
    return 2.0 * norm * compensated_sum(w * tail(k / n) for w, k in zip(weights, range(n + 1))) / (3 * n)


def _f_upper(f, d1, d2):
    """P(F > f) for Snedecor's F(d1, d2), d1 and d2 even: a finite binomial sum.

        P = I_x(d2/2, d1/2), x = d2 / (d2 + d1 f), I the regularized incomplete beta
    """
    x, a, b = d2 / (d2 + d1 * f), d2 // 2, d1 // 2
    n = a + b - 1
    return compensated_sum(math.comb(n, j) * x**j * (1 - x) ** (n - j) for j in range(a, n + 1))


def shape_test(corrected=False):
    """The ellipse against the equant, judged by the twelve residuals' pattern (DATA.md rule 3).

    The places are fitted as r = lambda d + noise, d the equant's place less the ellipse's:
    lambda 0 is the ellipse, 1 the equant. sigma comes from the 11 degrees of freedom left, so
    each t is Student's. F is the ratio of the two sums of squares, read against F(12, 12).
    """
    r = residuals("ellipse", corrected)
    d = [q.value - p.value for q, p in zip(
        (predicted(row, "equant") for row in OPPOSITIONS),
        (predicted(row, "ellipse") for row in OPPOSITIONS))]  # fmt: skip
    dd = compensated_sum(x * x for x in d)
    scale = compensated_sum(x * y for x, y in zip(r, d)) / dd
    dof = len(r) - 1
    sigma = math.sqrt(compensated_sum((x - scale * y) ** 2 for x, y in zip(r, d)) / dof)
    error = sigma / math.sqrt(dd)
    equant = compensated_sum((x - y) ** 2 for x, y in zip(r, d))
    ratio = equant / compensated_sum(x * x for x in r)
    return {
        "rms ellipse": math.sqrt(compensated_sum(x * x for x in r) / len(r)),
        "rms equant": math.sqrt(equant / len(r)),
        "lambda": scale,
        "lambda error": error,
        "sigma": sigma,
        "t ellipse": scale / error,
        "p ellipse": _t_two_sided(scale / error, dof),
        "t equant": (1.0 - scale) / error,
        "p equant": _t_two_sided((1.0 - scale) / error, dof),
        "F": ratio,
        "p F": _f_upper(ratio, len(r), len(r)),
    }
