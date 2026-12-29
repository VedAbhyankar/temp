"""Newton's moon test, as he printed it: how far the Moon falls in a minute.

In Book III, Proposition IV of the Principia Newton took the Moon's mean distance as 60
semi-diameters of the Earth, its revolution among the fixed stars as 27 days 7 hours 43
minutes, and the Earth's circumference as 123 249 600 Paris feet "as the French have found by
mensuration". From these "the versed sine of that arc, which the moon, in the space of one
minute of time, would by its mean motion describe at the distance of 60 semi-diameters of the
earth, is nearly 15 1/12 Paris feet, or more accurately 15 feet, 1 inch, and 1 line 4/9". A body
falling at the Earth's surface falls 15 Paris feet, 1 inch, 1 line 7/9 in a second, he finds
from Huygens's pendulum of "3 Paris feet, and 8 lines 1/2". The fractions of a line are read
on the page of the 1846 edition that Wikisource transcribes and has validated (p. 392), and
entered as printed; the line itself is converted in code. Newton prints no uncertainty: his
figures are statements, undecided (A0.40), except the Moon's fall, whose sigma is his distance's. The Paris foot is the royal foot of the law of 19 frimaire an VIII,
4500/13853 m. Figures are copied as printed and converted in code.
"""

import math

from mathematics.core.quantity import DIMENSIONLESS, METRE, SECOND, Quantity, decimal
from mathematics.special.angles import PI
from simulation.epistemic.data import Dataset, Measurement, Source, measured, stated

PRINCIPIA_1729 = Source(
    "I. Newton, The Mathematical Principles of Natural Philosophy, translated by A. Motte, "
    "London: Benjamin Motte (1729), Book III, Proposition IV, Theorem IV; the same text in "
    "Motte's translation as revised by W. Davis, New York: Daniel Adee (1846), p. 391 to 392",
    where="'the mean distance of 60 diameters in the syzygies'; 'one revolution of the moon, in "
    "respect of the fixed stars, to be completed in 27 d. 7 h. 43'; 'the circumference of the "
    "earth to amount to 123249600 Paris feet'; 'the versed sine of that arc, which the moon, in "
    "the space of one minute of time, would by its mean motion describe at the distance of 60 "
    "semi-diameters of the earth, is nearly 15 1/12 Paris feet, or more accurately 15 feet, 1 "
    "inch, and 1 line 4/9'; 'a pendulum oscillating seconds in the latitude of Paris will be 3 "
    "Paris feet, and 8 lines 1/2 in length, as Mr. Huygens has observed'; 'the space which a "
    "heavy body describes by falling in one second of time ... is therefore 15 Paris feet, 1 "
    "inch, 1 line 7/9' (the 1846 edition, p. 392, as Wikisource transcribes it, page 398 of "
    "its scan, validated)",
    url="https://en.wikisource.org/wiki/Page:Newton's_Principia_(1846).djvu/398",
)

# The royal foot, exactly: the law of 19 frimaire an VIII (10 December 1799) makes the metre
# 443.296 lignes, and a foot is 144 lignes, 144/443.296 = 4500/13853 m. Newton's foot, from
# the Chatelet's standard, is not read against it (docs/project/sources/TO_READ.md).
PARIS_FOOT = decimal("4500", METRE) / decimal("13853", DIMENSIONLESS)
PARIS_LINE = PARIS_FOOT / decimal("144", DIMENSIONLESS)  # a ligne, 1/12 of a pouce, 1/144 foot


# --- Book III, Proposition IV in full: the distances it lists, the period, the circumference,
# and the Sun's share of the Moon's pull from Proposition III (the 1846 edition, pp. 391-392).

PRINCIPIA_PROP_IV = Source(
    "I. Newton, The Mathematical Principles of Natural Philosophy, tr. A. Motte (New York: "
    "D. Adee, 1846), Book III, Prop. III and its Corollary, and Prop. IV, pp. 391-392",
    where="p. 391: 'The mean distance of the moon from the earth in the syzygies in "
    "semi-diameters of the earth, is, according to Ptolemy and most astronomers, 59; according "
    "to Vendelin and Huygens, 60; to Copernicus, 60 1/3; to Street, 60 2/5; and to Tycho, "
    "56 1/2'; Tycho's refractions 'increase the moon's horizontal parallax ... by a twelfth or "
    "fifteenth part of the whole parallax. Correct this error, and the distance will become "
    "about 60 1/2 semi-diameters'; 'one revolution of the moon, in respect of the fixed stars, "
    "to be completed in 27d.7h.43''; 'the circumference of the earth to amount to 123249600 "
    "Paris feet, as the French have found by mensuration'; Prop. III: the Sun's action 'is to "
    "the centripetal force of the moon as 2 to 357,45, or nearly so; that is, as 1 to "
    "178 29/40'; its Corollary: 'augment the mean centripetal force ... first in the proportion "
    "of 177 29/40 to 178 29/40'; p. 392: on two bodies about their common centre 'the distance "
    "of the centres of the moon and earth from one another will be 60 1/2 semi-diameters'. Read "
    "from Wikisource's validated transcription, pages 397 and 398 of its scan",
    url="https://en.wikisource.org/wiki/Page:Newton's_Principia_(1846).djvu/397",
)

# The five astronomers' distances as Newton lists them, a whole and a fraction of a line.
ASTRONOMERS = (
    ("Ptolemy and most astronomers", "59", None),
    ("Vendelin and Huygens", "60", None),
    ("Copernicus", "60", ("1", "3")),
    ("Street", "60", ("2", "5")),
    ("Tycho", "56", ("1", "2")),
)
TYCHO_CORRECTED = ("60", ("1", "2"))  # Newton's "about 60 1/2" once the refractions are right
# The distance Newton computes with: "Let us assume the mean distance of 60 diameters [semi-diameters]
# in the syzygies" (PRINCIPIA_1729, as its `where` quotes it), the figure of his moon test's 15 1/12 feet
NEWTON_ASSUMED = ("60", None)
NEWTON_PERIOD = ("27", "7", "43")  # days, hours, minutes: the Moon's sidereal revolution
NEWTON_CIRCUMFERENCE_FEET = "123249600"  # Paris feet, Picard's 57 060 toises a degree, times 360 x 6
SUN_SHARE = ("178", ("29", "40"))  # the Moon's pull is 178 29/40 times the Sun's disturbing force


def _whole_and_fraction(whole, fraction):
    value = decimal(whole, DIMENSIONLESS)
    if fraction is not None:
        value = value + decimal(fraction[0], DIMENSIONLESS) / decimal(fraction[1], DIMENSIONLESS)
    return value


def astronomers_distances(tycho_corrected=False):
    """The five distances of Prop. IV in the Earth's semi-diameters, Tycho's as printed or as
    Newton corrects it."""
    values = [_whole_and_fraction(whole, fraction) for _, whole, fraction in ASTRONOMERS]
    if tycho_corrected:
        values[-1] = _whole_and_fraction(*TYCHO_CORRECTED)
    return values


def _astronomers_mean(tycho_corrected):
    """The mean of the five distances, sigma the standard deviation of their mean, s / sqrt 5:
    five astronomers' readings of one quantity (A0.40, DATA.md rule 2), as Newton's table of
    Jupiter's moons is read (datasets/moons.py)."""
    readings = astronomers_distances(tycho_corrected)
    count = len(readings)
    mean = sum(readings[1:], readings[0]) / decimal(str(count), DIMENSIONLESS)
    values = [r.value for r in readings]
    centre = sum(values) / count
    spread = math.sqrt(sum((v - centre) ** 2 for v in values) / (count - 1) / count)
    which = "Tycho's corrected to 60 1/2" if tycho_corrected else "Tycho's 56 1/2 as printed"
    return Measurement(
        f"Prop. IV: the Moon's distance, five astronomers, {which}",
        mean,
        decimal(repr(spread), DIMENSIONLESS),
        PRINCIPIA_PROP_IV,
        note="in the Earth's semi-diameters; the mean of Ptolemy's, Vendelin and Huygens's, "
        "Copernicus's, Street's and Tycho's distances, sigma the standard deviation of the mean",
        basis="the scatter of five astronomers' readings",
    )


def newton_period():
    """Newton's sidereal lunar period from *Principia* Book III Prop. IV (27 d 7 h 43 min), in seconds."""
    days, hours, minutes = (decimal(text, DIMENSIONLESS) for text in NEWTON_PERIOD)
    return (days * decimal("86400", SECOND) + hours * decimal("3600", SECOND)
            + minutes * decimal("60", SECOND))  # fmt: skip


def picard_radius():
    """The Earth's semi-diameter from Newton's circumference, in metres: 123 249 600 Paris
    feet over 2 pi. The Paris foot is the royal foot of 1799 (PARIS_FOOT)."""
    return decimal(NEWTON_CIRCUMFERENCE_FEET, DIMENSIONLESS) * PARIS_FOOT / (2.0 * PI)


def newton_distance(semidiameters=NEWTON_ASSUMED):
    """Newton's Moon: the 60 Earth semidiameters Prop. IV assumes and computes its moon test with
    (NEWTON_ASSUMED), each semidiameter Picard's radius (picard_radius). Prop. IV's 60 1/2, Tycho's
    distance corrected (TYCHO_CORRECTED), is the figure the 60 stands beside, and a scene may ask
    for it."""
    return _whole_and_fraction(*semidiameters) * picard_radius()


def sun_augmentation():
    """Newton's factor 178 29/40 over 177 29/40, the Moon's mean pull restored by the Sun's
    disturbing share (Prop. III, Cor.)."""
    share = _whole_and_fraction(*SUN_SHARE)
    return share / (share - decimal("1", DIMENSIONLESS))


MOON_FACT_SHEET = Source(
    "D. R. Williams, 'Moon Fact Sheet', NASA Space Science Data Coordinated Archive (last "
    "updated 11 January 2024)",
    where="Orbital parameters (for orbit about the Earth): 'Semimajor axis (10^6 km) 0.3844'; "
    "'Revolution period (days) 27.3217'. Retrieved 2026-10-08; no uncertainty printed",
    url="https://nssdc.gsfc.nasa.gov/planetary/factsheet/moonfact.html",
)

# The Moon's mean distance and sidereal period as the fact sheet prints them (Pass 1, P1). The sheet
# prints no uncertainty: each figure carries half its least count either side, 10^5 m for 0.3844 x
# 10^6 km and 10^-4 d for 27.3217 d (DATA.md). The day is 86 400 s by definition, exact.
DAY = Quantity(86400.0, SECOND)
MOON_MEAN_DISTANCE = Quantity(3.844e8, METRE, 5.0e4)  # 0.3844 x 10^6 km, least count 10^5 m
MOON_SIDEREAL_PERIOD = Quantity(27.3217, DIMENSIONLESS, 5.0e-5) * DAY  # 27.3217 d, least count 10^-4 d

PROP_IV = Dataset(
    "PROP_IV",
    "The Principia's Book III, Prop. IV in full: the Moon's distance by five astronomers, its "
    "period, the Earth's circumference and the Sun's share; and the Moon today",
    PRINCIPIA_PROP_IV,
    [
        _astronomers_mean(False),
        _astronomers_mean(True),
        # sigma = least count / (2 sqrt 3): the minute is 60 s (sigma 17 s), the sheet's 0.3844 x 10^6 km
        # is 10^5 m (sigma 2.9 x 10^4 m) and its 27.3217 d is 10^-4 d (sigma 2.9 x 10^-5 d)
        stated("Prop. IV: the Moon's sidereal revolution, 27 d 7 h 43 min", "2360580", SECOND,
               PRINCIPIA_PROP_IV, "27 d 7 h 43 min as printed, converted to seconds; printed to "
               "the minute with no resolution cited: no sigma, undecided."),
        measured("NASA: the Moon's semimajor axis", "384400000", "100000", METRE, MOON_FACT_SHEET,
                 kind="least count", note="printed 0.3844 x 10^6 km, least count 10^5 m"),
        measured("NASA: the Moon's revolution period", "27.3217", "0.0001", DIMENSIONLESS,
                 MOON_FACT_SHEET, kind="least count", note="in days, least count 10^-4 d"),
    ],
    note="Newton's five distances are read as repeated readings of one quantity; his period "
    "carries its least count, a minute. The fact sheet prints no uncertainty: its figures' sigma is "
    "their least count (the printed unit or minute, the sheet's last digit).",
)


def _feet_length(feet, inches, lines, fraction):
    """A length printed in Paris feet, inches and lines, with a fraction of a line as
    (numerator, denominator), as metres. The foot and line are exact by the law of 1799
    (PARIS_FOOT), so the conversion adds nothing; the identity of Newton's foot with the royal
    foot is not counted (TO_READ.md)."""
    whole = decimal(lines, DIMENSIONLESS)
    if fraction is not None:
        whole = whole + decimal(fraction[0], DIMENSIONLESS) / decimal(fraction[1], DIMENSIONLESS)
    return (
        decimal(feet, DIMENSIONLESS) * PARIS_FOOT
        + decimal(inches, DIMENSIONLESS) * PARIS_LINE * decimal("12", DIMENSIONLESS)
        + whole * PARIS_LINE
    )


def _feet(label, feet, inches, lines, fraction, note):
    """A figure printed in Paris feet, with no uncertainty and none to be estimated: a
    statement (A0.40). Newton cites no instrument's resolution, so the last printed fraction of
    a line is not a least count (data.md); the figure is undecided."""
    return Measurement(label, _feet_length(feet, inches, lines, fraction), None,
                       PRINCIPIA_1729, note, "unknown")


def _moon_fall_in_a_minute():
    """Newton's fall of the Moon in a minute, at his distance of 60 semi-diameters. Its sigma is
    the distance's: the fall goes as 1/d^2, so sigma_fall = fall 2 sigma_d / d, where sigma_d is
    the scatter of the five astronomers' distances with Tycho's corrected to 60 1/2 (the mean's
    standard deviation, PROP_IV). That is about 1 per cent, far above the least count of a fraction of a
    line: the figure's error is his distance's, which the digits of the fall do not show."""
    fall = _feet_length("15", "1", "1", ("4", "9"))
    spread = _astronomers_mean(True).sigma.value  # in semi-diameters
    distance = _whole_and_fraction(*NEWTON_ASSUMED).value  # 60 semi-diameters
    return Measurement(
        "Newton's moon test, the Moon's fall in one minute",
        Quantity(fall.value, METRE),
        Quantity(fall.value * 2.0 * spread / distance, METRE),
        PRINCIPIA_1729,
        "Printed 'nearly 15 1/12 Paris feet, or more accurately 15 feet, 1 inch, and 1 line 4/9', "
        "at 60 semi-diameters. Sigma is his distance's: 2 sigma_d / d with the scatter of five "
        "astronomers' distances, Tycho's corrected (PROP_IV). The fraction's own digits are not "
        "counted.",
        "distance's scatter, propagated",
    )


NEWTON_MOON = Dataset(
    "NEWTON_MOON",
    "Newton's moon test: the Moon's fall in a minute, from the Principia's Book III, Proposition IV",
    PRINCIPIA_1729,
    [
        _moon_fall_in_a_minute(),
        _feet(
            "Newton's moon test, a body's fall at the Earth's surface in one second",
            "15",
            "1",
            "1",
            ("7", "9"),
            "Printed 'therefore 15 Paris feet, 1 inch, 1 line 7/9', from Huygens's seconds "
            "pendulum by the ratio of a circle's circumference to its diameter, squared. Derived "
            "from the pendulum, which is itself printed to a half line: no sigma, undecided.",
        ),
        _feet(
            "Newton's moon test, Huygens's seconds pendulum at Paris",
            "3",
            "0",
            "8",
            ("1", "2"),
            "Printed '3 Paris feet, and 8 lines 1/2 in length, as Mr. Huygens has observed'. "
            "No instrument resolution is cited: no sigma, undecided.",
        ),
        stated(
            "Newton's moon test, the Moon's distance in the Earth's semi-diameters",
            "60",
            DIMENSIONLESS,
            PRINCIPIA_1729,
            note="Taken from Vendelin and Huygens; Newton says the distance becomes about 60 1/2 "
            "once Tycho's refractions are corrected. A figure he took as an input: no sigma, "
            "undecided. Its spread is carried by the fall's sigma.",
        ),
    ],
    note="Newton prints no uncertainty. The Moon's fall carries his distance's error, about 1 per "
    "cent; the surface's fall and Huygens's pendulum are printed to a fraction of a line with no "
    "resolution cited, so they stay undecided. The test's force is the agreement of his two "
    "falls, which differ by 3/9 of a line, and the dataset holds them side by side.",
)
