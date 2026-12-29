"""The moons of Jupiter as Newton tabled them, and as they are known today: the data Tier 5's
Galilean moons preset sets beside the third law of each universe, and beside Newton's weight
of Jupiter (docs/project/plans/archive/scenarios.md).

Newton's table opens Book III's Phaenomena: "That the circumjovial planets ... describe areas
proportional to the times of description; and that their periodic times ... are in the
sesquiplicate proportion of their distances from its centre". It gives the four periods, and
each moon's distance as four observers found it, in semi-diameters of Jupiter: Borelli,
Townly with the micrometer, Cassini with the telescope, and Cassini from the eclipses of the
satellites. The four readings of one distance are repeated readings of one quantity, so each
distance's sigma is the standard deviation of their mean, s / sqrt 4 (A0.40, DATA.md rule 2).
Read on 2026-10-07 from Wikisource's validated transcription of Motte's translation, the 1846
American edition, p. 386 (the table) and p. 398 (Book III, Prop. VIII, Cor. 1, Jupiter's weight
1/1067).

The modern figures are NASA's Jovian Satellite Fact Sheet (sidereal periods to the millionth
of a day, semi-major axes to 100 km) and DE440's G M of the Sun and of Jupiter's system. The
fact sheet prints no uncertainty: its rows are statements, and the comparisons with them are
undecided (A0.40). Conventions: docs/guides/data.md.
"""

import math

from mathematics.core.quantity import DIMENSIONLESS, METRE, SECOND, decimal
from simulation.epistemic.data import Dataset, Measurement, Source

DAY = decimal("86400", SECOND)
HOUR = decimal("3600", SECOND)
MINUTE = decimal("60", SECOND)

PRINCIPIA_PHAENOMENA = Source(
    "I. Newton, The Mathematical Principles of Natural Philosophy, tr. A. Motte (New York: "
    "D. Adee, 1846), Book III, Phaenomenon I",
    where="p. 386: 'The periodic times of the satellites of Jupiter. 1d.18h.27'.34''. "
    "3d.13h.13' 42''. 7d.3h.42' 36''. 16d.16h.32' 9''.' and the distances in semi-diameters of "
    "Jupiter: Borelli 5 2/3, 8 2/3, 14, 24 2/3; Townly by the micrometer 5,52, 8,78, 13,47, "
    "24,72; Cassini by the telescope 5, 8, 13, 23; Cassini by the eclipses of the satellites "
    "5 2/3, 9, 14 23/60, 25 3/10; from the periodic times 5,667, 9,017, 14,384, 25,299. Read from "
    "Wikisource's validated transcription",
    url="https://en.wikisource.org/wiki/Page:Newton%27s_Principia_(1846).djvu/392",
)
PRINCIPIA_WEIGHTS = Source(
    "I. Newton, The Mathematical Principles of Natural Philosophy, tr. A. Motte (New York: "
    "D. Adee, 1846), Book III, Prop. VIII, Cor. 1",
    where="p. 398: from Venus's period 224d.16 3/4h, the outmost circumjovial satellite's "
    "16d.16 8/15h and its greatest heliocentric elongation 8' 16'', 'the weight of equal bodies, "
    "at equal distances from the centres of the sun, of Jupiter, of Saturn, and of the earth ... "
    "were one to another, as 1, 1/1067, 1/3021, and 1/169282 respectively'. Read from "
    "Wikisource's validated transcription",
    url="https://en.wikisource.org/wiki/Page:Newton%27s_Principia_(1846).djvu/404",
)
FACT_SHEET = Source(
    "D. R. Williams, 'Jovian Satellite Fact Sheet', NASA Space Science Data Coordinated Archive "
    "(last updated 6 December 2023)",
    where="Orbital parameters: semi-major axis (10^3 km) Io 421.8, Europa 671.1, Ganymede 1070.4, "
    "Callisto 1882.7; orbital period (days) 1.769138, 3.551181, 7.154553, 16.689017. Retrieved "
    "2026-10-07",
    url="https://nssdc.gsfc.nasa.gov/planetary/factsheet/joviansatfact.html",
)

MOONS = ("Io", "Europa", "Ganymede", "Callisto")
# Newton's periods, as printed: days, hours, minutes, seconds.
NEWTON_PERIODS = {
    "Io": ("1", "18", "27", "34"),
    "Europa": ("3", "13", "13", "42"),
    "Ganymede": ("7", "3", "42", "36"),
    "Callisto": ("16", "16", "32", "9"),
}
# The four observers' distances, as printed, in semi-diameters of Jupiter: a whole, and a
# fraction as (numerator, denominator), or a decimal.
OBSERVERS = ("Borelli", "Townly by the micrometer", "Cassini by the telescope",
             "Cassini by the eclipses of the satellites")  # fmt: skip
NEWTON_DISTANCES = {
    "Io": (("5", "2", "3"), ("5.52",), ("5",), ("5", "2", "3")),
    "Europa": (("8", "2", "3"), ("8.78",), ("8",), ("9",)),
    "Ganymede": (("14",), ("13.47",), ("13",), ("14", "23", "60")),
    "Callisto": (("24", "2", "3"), ("24.72",), ("23",), ("25", "3", "10")),
}
NEWTON_JUPITER_WEIGHT = ("1", "1067")  # the weight toward Jupiter, the Sun's being 1
FACT_SHEET_AXES_KM = {"Io": "421.8e3", "Europa": "671.1e3", "Ganymede": "1070.4e3",
                      "Callisto": "1882.7e3"}  # fmt: skip
FACT_SHEET_PERIODS = {"Io": "1.769138", "Europa": "3.551181", "Ganymede": "7.154553",
                      "Callisto": "16.689017"}  # fmt: skip
KILOMETRE = decimal("1000", METRE)


def newton_period(moon):
    """Newton's period, his days, hours, minutes and seconds in seconds."""
    d, h, m, s = (decimal(t, DIMENSIONLESS) for t in NEWTON_PERIODS[moon])
    return d * DAY + h * HOUR + m * MINUTE + s * decimal("1", SECOND)


def _reading(printed):
    whole = decimal(printed[0], DIMENSIONLESS)
    if len(printed) == 1:
        return whole
    return whole + decimal(printed[1], DIMENSIONLESS) / decimal(printed[2], DIMENSIONLESS)


def observed(moon):
    """The four observers' distances of the moon, in semi-diameters of Jupiter."""
    return [_reading(p) for p in NEWTON_DISTANCES[moon]]


def _distance(moon):
    """The four readings' mean, sigma the standard deviation of the mean, s / sqrt(4) (A0.40,
    DATA.md rule 2)."""
    readings = observed(moon)
    count = len(readings)
    mean = sum(readings[1:], readings[0]) / decimal(str(count), DIMENSIONLESS)
    values = [r.value for r in readings]
    centre = sum(values) / count
    spread = math.sqrt(sum((v - centre) ** 2 for v in values) / (count - 1) / count)
    sigma = decimal(repr(spread), DIMENSIONLESS)
    return Measurement(
        f"Newton's table: {moon}'s distance",
        mean,
        sigma,
        PRINCIPIA_PHAENOMENA,
        note="the mean of Borelli's, Townly's and Cassini's two readings, in semi-diameters of "
        "Jupiter; sigma the standard deviation of their mean",
        basis="the scatter of four observers' readings",
    )


def fact_sheet_axis(moon):
    """NASA Jovian Satellite Fact Sheet semimajor axis for `moon`, in metres."""
    return decimal(FACT_SHEET_AXES_KM[moon], DIMENSIONLESS) * KILOMETRE


def fact_sheet_period(moon):
    """NASA Jovian Satellite Fact Sheet sidereal orbital period for `moon`, in seconds."""
    return decimal(FACT_SHEET_PERIODS[moon], DIMENSIONLESS) * DAY


GALILEAN_MOONS = Dataset(
    "GALILEAN_MOONS",
    "Jupiter's four moons: Newton's table of four observers and NASA's fact sheet",
    PRINCIPIA_PHAENOMENA,
    [_distance(m) for m in MOONS]
    + [
        Measurement(
            "Newton: Jupiter's weight, the Sun's being 1",
            decimal(NEWTON_JUPITER_WEIGHT[0], DIMENSIONLESS)
            / decimal(NEWTON_JUPITER_WEIGHT[1], DIMENSIONLESS),
            None,
            PRINCIPIA_WEIGHTS,
            note="printed as the fraction 1/1067; no uncertainty: history, its comparisons "
            "undecided",
            basis="unknown",
        )
    ],
    note="Newton's distances in semi-diameters of Jupiter; his periods are held in "
    "NEWTON_PERIODS and the fact sheet's in FACT_SHEET_PERIODS, the times the third law starts "
    "from.",
)
