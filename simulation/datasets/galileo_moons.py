"""Galileo's moons of Jupiter, 1610 to 1612: the nights of the Sidereus nuncius, the periods of
the Discorso, and the system as JPL knows it today.

The Sidereus nuncius (Venice, March 1610) records Jupiter night by night from 7 January to
2 March 1610, each night a row of dots on a line through the planet, the time in hours after
sunset (Galileo's reckoning, Carlos's note 14), and from 12 January the distances in minutes of
arc, measured with the plates of graded apertures on the objective: "within an error of one or
two minutes". That sentence is the instrument's resolution as Galileo states it (DATA.md rule
1): read as a maximum of 2', sigma = 2' / sqrt 3 = 1.15'. Which moon each dot is, Galileo could
not say; it is read here from JPL's Horizons for the same moments (files/horizons/README.md),
and the identification is the ephemeris's.

The Discorso intorno alle cose che stanno in su l'acqua (Florence, 1612) gives the four periods
he found in Rome in April 1611, each with its hourly motion: the first "in giorni naturali 1 e
ore 18 e quasi meza", the second "giorni 3, or. 13 e un terzo incirca", the third "giorni 7,
ore 4 prossimamente", the fourth "giorni 16, or. 18 prossimamente". "In circa" and
"prossimamente", to the half, the third and the whole hour, are his own statement of each
figure's grain (rule 1), read as a maximum of half the grain. A period found by counting turns
between two like configurations B apart carries the error of timing each, sigma_t = sigma_x /
(dx/dt) at its fastest, dx/dt = 2 pi A / T for a moon of greatest elongation A; over N = B / T
turns the period's sigma is sqrt 2 sigma_t / N = sqrt 2 sigma_x T^2 / (2 pi A B). B runs from
7 January 1610 to April 1611, taken as 449 days (to 1 April), and A is the moon's distance seen
from Jupiter's mean distance, 5.20336 au: both estimates, the baseline being nowhere printed.
The two terms join in quadrature.

The configurations repeat as seen from the Earth, and over the months they are averaged across,
the line of sight turns with Jupiter round the Sun once in Jupiter's year: the period between
like configurations is the synodic one, 1/T_syn = 1/T_sid - 1/T_Jupiter. The Earth's line
of sight turns besides by the change in Jupiter's parallax between the count's ends, about
-6.2 and -10.9 degrees on 7 January 1610 and 1 April 1611 (JPL's approximate Keplerian
elements; an estimate): the periods seen from the Earth are shorter than the synodic by
(4.7/360) T^2 / B, 0.1 to 11.7 min (Callisto), a term left out of the comparison.

Today's figures: NASA's Jovian Satellite Fact Sheet's sidereal periods (as `moons.py` holds
them; JPL's mean-element table prints for Io and Europa the period of the mean anomaly, which
the turning of the periapsis moves off the sidereal one), JPL's mean semimajor axes, JPL's G M
of Jupiter and of each moon (JUP365) with their uncertainties, the equatorial radius and the
sidereal year of Jupiter (JPL), and J2 from NASA's Jupiter fact sheet. Conventions:
docs/guides/data.md.
"""

import math
from pathlib import Path

from mathematics.core.quantity import DIMENSIONLESS, METRE, SECOND, Dimension, Quantity, decimal
from simulation.epistemic.data import Dataset, Measurement, Source, measured, stated
from simulation.datasets.moons import FACT_SHEET, FACT_SHEET_PERIODS, MOONS

DAY = decimal("86400", SECOND)
HOUR = decimal("3600", SECOND)
KILOMETRE = decimal("1000", METRE)
GM = Dimension(length=3, time=-2)
JULIAN_YEAR = decimal("365.25", DIMENSIONLESS) * DAY
ASTRONOMICAL_UNIT = decimal("149597870700", METRE)  # exact (IAU 2012 Resolution B2)
FILES = Path(__file__).resolve().parent / "files" / "horizons"

SIDEREUS = Source(
    "G. Galilei, Sidereus nuncius (Venice: T. Baglioni, 1610), tr. E. S. Carlos, The Sidereal "
    "Messenger of Galileo Galilei (London: Rivingtons, 1880)",
    where="the observations of 7 to 17 January 1610: 'Jan. 12 ... the distance of each one "
    "from Jupiter was two minutes'; 'Jan. 13 ... The satellite furthest to the east was at a "
    "distance of 2' from Jupiter; there were intervals of 1' only between Jupiter and the "
    "nearest satellite, and between the satellites themselves, west of Jupiter'; 'Jan. 15 ... "
    "the intervals between Jupiter and the three nearest satellites were all equal, and were "
    "of the magnitude of 2' each; but the satellite furthest to the west was distant 4' from "
    "the satellite nearest to it'; at the seventh hour 'the nearest to Jupiter was very "
    "small, and distant from the planet 3'; the distance of the second from this one was 1'; "
    "and of the third from the second 4' 30''; 'Jan. 16 ... at a distance of 0' 40'' from "
    "the planet on either side, and the third was west of Jupiter at a distance of 8''; "
    "'Jan. 17, after sunset 0 hours 30 minutes ... one satellite only to the east, at a "
    "distance of 3' from Jupiter; to the west ... distant 11''; the instrument: 'an angular "
    "distance of some minutes, within an error of one or two minutes'; the outermost 'seems "
    "to me ... to have a periodic time of half a month'. Read in Project Gutenberg's text, "
    "eBook 46036",
    url="https://www.gutenberg.org/ebooks/46036",
)
DISCORSO = Source(
    "G. Galilei, Discorso intorno alle cose che stanno in su l'acqua o che in quella si muovono "
    "(Florence: C. Giunti, 1612), in Le opere di Galileo Galilei, Edizione Nazionale, vol. IV "
    "(Florence: G. Barbera, 1894), pp. 63-64",
    where="'l'investigazion de' tempi delle conversioni ... la quale mi succedette l'aprile "
    "dell'anno passato 1611, mentre era in Roma; dove finalmente m'accertai, che 'l primo ... "
    "passa del suo cerchio gradi 8 e m. 29 in circa per ora, faccendo la 'ntera conversione in "
    "giorni naturali 1 e ore 18 e quasi meza. Il secondo fa nell'orbe suo g. 4, m. 13 "
    "prossimamente per ora, e l'intera revoluzione in giorni 3, or. 13 e un terzo incirca. Il "
    "terzo passa in un'ora gr. 2, m. 6 in circa ... in giorni 7, ore 4 prossimamente. Il "
    "quarto ... passa in ciaschedun'ora gr. 0, m. 54 e quasi mezo ... in giorni 16, or. 18 "
    "prossimamente'. Read in Wikisource's proofread transcription of the Edizione Nazionale",
    url="https://it.wikisource.org/wiki/Discorso_intorno_alle_cose_che_stanno_in_su_l%27acqua_o_che_in_quella_si_muovono",
)
JPL_ELEMENTS = Source(
    "JPL Solar System Dynamics, 'Planetary Satellite Mean Elements', satellites of Jupiter "
    "referred to the local Laplace planes, ephemeris JUP365",
    where="a (km): Io 421800., Europa 671100., Ganymede 1070400., Callisto 1882700.; P "
    "(days) 1.762732, 3.525463, 7.155588, 16.690440, the period of the mean anomaly. "
    "Retrieved 2026-10-08",
    url="https://ssd.jpl.nasa.gov/sats/elem/sep.html",
)
JPL_SATELLITE_GM = Source(
    "JPL Solar System Dynamics, 'Planetary Satellite Physical Parameters', ephemeris JUP365",
    where="Satellites of Jupiter, planet GM: 126686531.9 +- 0.42 km^3 s^-2; GM (km^3/s^2): Io "
    "5959.91547 +- 0.00135, Europa 3202.71210 +- 0.00181, Ganymede 9887.83275 +- 0.00247, "
    "Callisto 7179.28340 +- 0.00324. Retrieved 2026-10-08",
    url="https://ssd.jpl.nasa.gov/sats/phys_par/sep.html",
)
JPL_PLANETS = Source(
    "JPL Solar System Dynamics, 'Planetary Physical Parameters'",
    where="Jupiter: equatorial radius 71492 +- 4 km; sidereal orbit period 11.862615 y. "
    "Retrieved 2026-10-08",
    url="https://ssd.jpl.nasa.gov/planets/phys_par.html",
)
JUPITER_FACT_SHEET = Source(
    "D. R. Williams, 'Jupiter Fact Sheet', NASA Space Science Data Coordinated Archive (last "
    "updated 2 October 2024)",
    where="J2 (x 10^-6) 14,736; semimajor axis (AU) 5.20336301. Retrieved 2026-10-08",
    url="https://nssdc.gsfc.nasa.gov/planetary/factsheet/jupiterfact.html",
)
HORIZONS = Source(
    "JPL Horizons, observer tables of the four moons' offsets from Jupiter (QUANTITIES 6), "
    "geocentric, 7 to 18 January 1610 hourly, ephemeris jup365_merged; the Sun's setting at "
    "Padua",
    where="files/horizons/galilean_offsets_1610_501.txt to _504.txt, sunset_padua_1610.txt "
    "(README.md gives the queries). Retrieved 2026-10-08",
    url="https://ssd.jpl.nasa.gov/horizons/",
)

JPL_AXES_KM = {"Io": "421800", "Europa": "671100", "Ganymede": "1070400",
               "Callisto": "1882700"}  # fmt: skip
JPL_AXIS_GRAIN_KM = "50"  # half the 100 km the table prints to: a bound on its rounding
JUPITER_GM_KM3 = ("126686531.9", "0.42")
MOON_GM_KM3 = {"Io": ("5959.91547", "0.00135"), "Europa": ("3202.71210", "0.00181"),
               "Ganymede": ("9887.83275", "0.00247"), "Callisto": ("7179.28340", "0.00324")}  # fmt: skip
JUPITER_RADIUS_KM = ("71492", "4")
JUPITER_YEAR_YEARS = "11.862615"
JUPITER_J2 = "14736e-6"
JUPITER_DISTANCE_AU = "5.20336301"  # Jupiter's mean distance from the Sun, NASA

# Galileo's periods, 1612, as printed: days, hours, and the grain of the hours he gives them to.
GALILEO_PERIODS = {
    "Io": ("1", "18.5", "0.5"),  # "ore 18 e quasi meza"
    "Europa": ("3", "13.333333333333333", "0.333333333333333"),  # "or. 13 e un terzo"
    "Ganymede": ("7", "4", "1"),  # "ore 4 prossimamente"
    "Callisto": ("16", "18", "1"),  # "or. 18 prossimamente"
}
# His hourly motions along each circle, degrees and minutes of arc: a second form of each period.
GALILEO_HOURLY = {"Io": ("8", "29"), "Europa": ("4", "13"), "Ganymede": ("2", "6"),
                  "Callisto": ("0", "54.5")}  # fmt: skip
BASELINE_DAYS = "449"  # 7 January 1610 to 1 April 1611: an estimate, the dates are not printed
RESOLUTION_ARCMIN = "2"  # "within an error of one or two minutes", a maximum
HALF_A_MONTH_DAYS = "15"  # "a periodic time of half a month", the outermost moon

# The Sidereus nuncius's measured nights: (night of January 1610, hours after sunset, the
# hour as printed, [(minutes east of Jupiter as worked from his figures, the moons it is, the
# number of his measured intervals it sums)]). East is positive. Where Galileo gives intervals
# between satellites, the distances from Jupiter are their sums, and each interval carries his
# error: a sum of k of them has sigma sqrt k times one interval's. Jan. 13 prints no hour; the
# first hour is taken, as on the nights around it.
NIGHTS = (
    (12, "1", "at the first hour", (("2", ("Ganymede",), 1), ("-2", ("Europa",), 1))),
    (13, "1", "no hour printed", (("2", ("Europa",), 1), ("-1", ("Ganymede",), 1),
                                  ("-2", ("Io",), 2), ("-3", ("Callisto",), 3))),
    (15, "3", "at the third hour", (("-2", ("Io",), 1), ("-4", ("Europa",), 2),
                                    ("-6", ("Ganymede",), 3), ("-10", ("Callisto",), 4))),
    (15, "7", "at the seventh hour", (("-3", ("Europa",), 1), ("-4", ("Ganymede",), 2),
                                      ("-8.5", ("Callisto",), 3))),
    (16, "1", "at the first hour", (("0.6666666666666666", ("Io",), 1),
                                    ("-0.6666666666666666", ("Europa", "Ganymede"), 1),
                                    ("-8", ("Callisto",), 1))),
    (17, "0.5", "0 hours 30 minutes", (("3", ("Europa", "Ganymede"), 1),
                                       ("-11", ("Callisto",), 1))),
)  # fmt: skip
HOUR_GRAIN = 0.5  # hours: "at the first hour" read as within half an hour either side


def _minutes_from_horizons(moon):
    """The moon's offset east of Jupiter in minutes of arc, hourly, from Horizons: a dict of
    (day of January 1610, UT hour) to minutes; and the range in au, likewise."""
    code = 501 + MOONS.index(moon)
    text = (FILES / f"galilean_offsets_1610_{code}.txt").read_text()
    table = text.split("$$SOE")[1].split("$$EOE")[0]
    offsets, ranges = {}, {}
    for line in table.strip().splitlines():
        parts = line.split()
        day, hour = int(parts[0].split("-")[2]), int(parts[1][:2])
        offsets[day, hour] = float(parts[2]) / 60.0
        ranges[day, hour] = float(parts[5])
    return offsets, ranges


def sunsets():
    """The Sun's setting at Padua each night, in UT hours, from Horizons's rise and set table."""
    text = (FILES / "sunset_padua_1610.txt").read_text()
    table = text.split("$$SOE")[1].split("$$EOE")[0]
    found = {}
    for line in table.strip().splitlines():
        parts = line.split()
        if parts[2].endswith("s"):
            hours, minutes = parts[1].split(":")
            found[int(parts[0].split("-")[2])] = int(hours) + int(minutes) / 60.0
    return found


def earth_jupiter_au(day, hour):
    """The Earth-Jupiter range at that UT hour of January 1610, au (Horizons's delta)."""
    _, ranges = _minutes_from_horizons("Io")
    return ranges[day, int(hour)]


def galileo_period(moon):
    """Galileo's period of 1612, in seconds, as a measurement: its sigma the grain he gives
    it to, read as a maximum of half a grain, and the timing of his configurations, in
    quadrature (module docstring)."""
    days, hours, grain = GALILEO_PERIODS[moon]
    period = decimal(days, DIMENSIONLESS) * DAY + decimal(hours, DIMENSIONLESS) * HOUR
    rounding = float(grain) * 3600.0 / 2.0 / math.sqrt(3.0)
    sigma_x = float(RESOLUTION_ARCMIN) / math.sqrt(3.0) / 60.0 * math.pi / 180.0  # radians
    seen = float(JPL_AXES_KM[moon]) * 1000.0 / (float(JUPITER_DISTANCE_AU) * 149597870700.0)
    baseline = float(BASELINE_DAYS) * 86400.0
    timing = math.sqrt(2.0) * sigma_x * period.value**2 / (2.0 * math.pi * seen * baseline)
    sigma = math.hypot(rounding, timing)
    return Measurement(
        f"Galileo 1612: {moon}'s period",
        period,
        Quantity(sigma, SECOND),
        DISCORSO,
        note=f"printed {days} d {hours} h, to {grain} h; sigma {sigma / 60.0:.1f} min, "
        f"the grain's {rounding / 60.0:.1f} and the timing's {timing / 60.0:.1f} in quadrature",
        basis="the grain Galileo states ('in circa', 'prossimamente') and his 'one or two "
        "minutes', over an estimated baseline of 449 days",
    )


def hourly_period(moon):
    """The period Galileo's hourly motion gives, 360 degrees over it, in seconds (a second
    form of his figure, worked here; not a reading of its own)."""
    degrees, minutes = (decimal(t, DIMENSIONLESS) for t in GALILEO_HOURLY[moon])
    rate = degrees + minutes / decimal("60", DIMENSIONLESS)
    return decimal("360", DIMENSIONLESS) / rate * HOUR


def sidereal_period(moon):
    """NASA's sidereal period, its last printed digit read as a bound (half a millionth of a
    day): a prediction's range."""
    period = decimal(FACT_SHEET_PERIODS[moon], DIMENSIONLESS) * DAY
    return period.widened_by(Quantity(0.5e-6 * 86400.0, SECOND))


def jupiter_year():
    """Jupiter's sidereal orbital period in seconds (Julian years times `JULIAN_YEAR`)."""
    return decimal(JUPITER_YEAR_YEARS, DIMENSIONLESS) * JULIAN_YEAR


def synodic_period(moon):
    """The period between like configurations seen from the Sun-Jupiter line:
    1/T_syn = 1/T_sid - 1/T_Jupiter."""
    one = decimal("1", DIMENSIONLESS)
    return one / (one / sidereal_period(moon) - one / jupiter_year())


def jpl_axis(moon):
    """JPL's mean semimajor axis, widened by half the 100 km it is printed to."""
    axis = decimal(JPL_AXES_KM[moon], DIMENSIONLESS) * KILOMETRE
    return axis.widened_by(Quantity(float(JPL_AXIS_GRAIN_KM) * 1000.0, METRE))


def jupiter_gm():
    """JPL's G M of Jupiter, printed in km^3/s^2, in m^3/s^2 (a km^3 is 10^9 m^3)."""
    value, sigma = JUPITER_GM_KM3
    return measured("JPL (JUP365): Jupiter's G M", f"{value}e9", f"{sigma}e9", GM,
                    JPL_SATELLITE_GM, note="printed 126686531.9 +- 0.42 km^3 s^-2")  # fmt: skip


def _km3(text):
    return decimal(text, DIMENSIONLESS) * decimal("1e9", GM)


def moon_gm(moon):
    """The moon's own G M, m^3/s^2, widened by three of JPL's sigmas."""
    value, sigma = MOON_GM_KM3[moon]
    return _km3(value).widened_by(Quantity(3.0 * float(sigma) * 1e9, GM))


def jupiter_radius():
    """Jupiter's equatorial radius in metres, widened by three standard uncertainties (A0.40)."""
    value, sigma = JUPITER_RADIUS_KM
    radius = decimal(value, DIMENSIONLESS) * KILOMETRE
    return radius.widened_by(Quantity(3.0 * float(sigma) * 1000.0, METRE))


def ring_pull(r, b, points=720):
    """The mean pull toward the centre, times r^2 / (G m), of a mass m spread evenly round a
    circle of radius b, on a point at r in its plane: the mean over the circle of the point
    mass's pull along the radius, (r - b cos phi) / (r^2 + b^2 - 2 r b cos phi)^(3/2). The
    integrand is smooth and periodic, so the midpoint sum converges faster than any power of
    1 / points; 720 points and 360 differ by under 10^-12 for the four moons."""
    total = 0.0
    for k in range(points):
        phi = 2.0 * math.pi * (k + 0.5) / points
        total += (r - b * math.cos(phi)) / (r * r + b * b - 2.0 * r * b * math.cos(phi)) ** 1.5
    return total / points * r * r


def gm_from_orbit(moon, sidereal):
    """Jupiter's G M from a moon's circle of JPL's radius a in the sidereal period T, by
    Newton's law with Jupiter's oblateness and the other three moons. In Jupiter's equatorial
    plane its potential is -G M / r (1 + J2 R^2 / (2 r^2)) (P2(0) = -1/2), so its pull is
    G M / r^2 (1 + 3/2 J2 (R / r)^2); the moon and Jupiter turn about their common centre
    under G (M + m); each other moon, averaged over the turns of the two about Jupiter, pulls
    as a ring of its mass at its radius (`ring_pull`, inward for an inner moon, outward for an
    outer one). So n^2 a^3 = G (M + m)(1 + 3/2 J2 (R/a)^2) + sum G m_j k_j, k_j the ring's
    pull times a^2 / (G m_j), to first order in J2 and in the moons' masses. The terms left
    out, J4 and the Laplace resonance's forcing, which spaces the conjunctions unevenly, are
    of order 10^-4 and are not bounded here."""
    a = jpl_axis(moon)
    n = decimal("2", DIMENSIONLESS) * decimal(repr(math.pi), DIMENSIONLESS) / sidereal
    ratio = jupiter_radius() / a
    oblate = decimal("1", DIMENSIONLESS) + decimal("1.5", DIMENSIONLESS) * decimal(
        JUPITER_J2, DIMENSIONLESS) * ratio * ratio  # fmt: skip
    others = [other for other in MOONS if other != moon]
    rings = sum((moon_gm(other) * decimal(repr(ring_pull(a.value, jpl_axis(other).value)),
                                          DIMENSIONLESS) for other in others[1:]),
                moon_gm(others[0]) * decimal(repr(ring_pull(a.value, jpl_axis(others[0]).value)),
                                             DIMENSIONLESS))  # fmt: skip
    return (n * n * a * a * a - rings) / oblate - moon_gm(moon)


def galileo_sidereal(moon):
    """Galileo's period, taken as synodic, turned to sidereal: 1/T_sid = 1/T_syn + 1/T_J; its
    sigma carried through, d T_sid / d T_syn = (T_sid / T_syn)^2."""
    found = galileo_period(moon)
    one = decimal("1", DIMENSIONLESS)
    sidereal = one / (one / found.value + one / jupiter_year())
    factor = (sidereal.value / found.value.value) ** 2
    return sidereal, factor * found.sigma.value


def galileo_gm(moon):
    """Jupiter's G M from Galileo's period and JPL's radius, as a measurement: sigma from the
    period's alone, 2 sigma_T / T of it (the radius and J2 enter at 10^-4)."""
    sidereal, sigma_t = galileo_sidereal(moon)
    gm = gm_from_orbit(moon, Quantity(sidereal.value, SECOND))
    sigma = gm.value * 2.0 * sigma_t / sidereal.value
    return Measurement(
        f"Galileo 1612 and JPL's radius: Jupiter's G M from {moon}",
        Quantity(gm.value, GM),
        Quantity(sigma, GM),
        DISCORSO,
        note="n^2 a^3 / (1 + 3/2 J2 (R/a)^2) - G m, n from Galileo's period turned sidereal",
        basis="Galileo's period's sigma, 2 sigma_T / T",
    )


def elongations():
    """The Sidereus nuncius's distances as measurements, minutes of arc east of Jupiter: each
    measured interval sigma 2' / sqrt 3 ('within an error of one or two minutes', a maximum),
    a distance summed from k intervals sqrt k times that."""
    rows = []
    for day, hours, printed, dots in NIGHTS:
        for minutes, moons, intervals in dots:
            one = measured(
                f"Galileo, 1610 Jan. {day} +{hours} h: {' and '.join(moons)}",
                minutes, RESOLUTION_ARCMIN, DIMENSIONLESS, SIDEREUS, kind="maximum",
                note=f"{printed}; minutes of arc, east positive; which moon, from Horizons; "
                f"the sum of {intervals} measured interval(s)")  # fmt: skip
            spread = decimal(repr(math.sqrt(intervals)), DIMENSIONLESS)
            rows.append(Measurement(one.label, one.value, one.sigma * spread, SIDEREUS,
                                    one.note, "maximum"))  # fmt: skip
    return rows


def horizons_minutes(day, hours, moons):
    """Horizons's offset east of Jupiter, minutes of arc, of the moon (or the pair seen as one
    dot) over Galileo's hour read to half an hour either side: the range of the hourly table's
    linear interpolation over that window, sampled every six minutes, and the pair's extent."""
    start = sunsets()[day] + float(hours) - HOUR_GRAIN
    values = []
    for moon in moons:
        offsets, _ = _minutes_from_horizons(moon)
        for k in range(11):
            t = start + k * (2.0 * HOUR_GRAIN) / 10.0
            hour = int(t)
            low, high = offsets[day, hour], offsets.get((day, hour + 1), offsets.get((day + 1, 0)))
            values.append(low + (high - low) * (t - hour))
    low, high = min(values), max(values)
    return Quantity((low + high) / 2.0, DIMENSIONLESS, radius=(high - low) / 2.0)


GALILEOS_MOONS = Dataset(
    "GALILEOS_MOONS",
    "Galileo's moons of Jupiter: the Sidereus nuncius's nights, the Discorso's periods, JPL today",
    DISCORSO,
    [galileo_period(m) for m in MOONS] + [galileo_gm(m) for m in MOONS] + elongations()
    + [
        jupiter_gm(),
        stated("Galileo 1610: the outermost moon's period, days", HALF_A_MONTH_DAYS, DIMENSIONLESS,
               SIDEREUS, note="printed 'a periodic time of half a month'"),
    ],  # fmt: skip
    note="Galileo's periods carry the grain he states and his timing; his distances, his "
    "'one or two minutes'; JPL's G M its own sigma. Which moon each dot is comes from Horizons.",
)
