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
entered as printed; the line itself is converted in code. Newton prints no uncertainty: each
figure is a statement, and a comparison with it is undecided (A0.40). The Paris foot is the royal foot of the law of 19 frimaire an VIII,
4500/13853 m. Figures are copied as printed and converted in code.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, decimal
from simulation.data import Dataset, Measurement, Source, stated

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
# the Chatelet's standard, is not read against it (docs/sources/TO_READ.md).
PARIS_FOOT = decimal("4500", METRE) / decimal("13853", DIMENSIONLESS)
PARIS_LINE = PARIS_FOOT / decimal("144", DIMENSIONLESS)  # a ligne, 1/12 of a pouce, 1/144 foot


def _feet(label, feet, inches, lines, fraction, note):
    """A length printed in Paris feet, inches and lines, with a fraction of a line as
    (numerator, denominator) or None, as metres: a statement."""
    whole = decimal(lines, DIMENSIONLESS)
    if fraction is not None:
        whole = whole + decimal(fraction[0], DIMENSIONLESS) / decimal(fraction[1], DIMENSIONLESS)
    length = (
        decimal(feet, DIMENSIONLESS) * PARIS_FOOT
        + decimal(inches, DIMENSIONLESS) * PARIS_LINE * decimal("12", DIMENSIONLESS)
        + whole * PARIS_LINE
    )
    return Measurement(label, length, None, PRINCIPIA_1729, note, "unknown")


NEWTON_MOON = Dataset(
    "NEWTON_MOON",
    "Newton's moon test: the Moon's fall in a minute, from the Principia's Book III, Proposition IV",
    PRINCIPIA_1729,
    [
        _feet(
            "Newton's moon test, the Moon's fall in one minute",
            "15",
            "1",
            "1",
            ("4", "9"),
            "Printed 'nearly 15 1/12 Paris feet, or more accurately 15 feet, 1 inch, and 1 line "
            "4/9'.",
        ),
        _feet(
            "Newton's moon test, a body's fall at the Earth's surface in one second",
            "15",
            "1",
            "1",
            ("7", "9"),
            "Printed 'therefore 15 Paris feet, 1 inch, 1 line 7/9', from Huygens's seconds "
            "pendulum by the ratio of a circle's circumference to its diameter, squared.",
        ),
        _feet(
            "Newton's moon test, Huygens's seconds pendulum at Paris",
            "3",
            "0",
            "8",
            ("1", "2"),
            "Printed '3 Paris feet, and 8 lines 1/2 in length, as Mr. Huygens has observed'.",
        ),
        stated(
            "Newton's moon test, the Moon's distance in the Earth's semi-diameters",
            "60",
            DIMENSIONLESS,
            PRINCIPIA_1729,
            "Taken from Vendelin and Huygens; Newton says the distance becomes about 60 1/2 "
            "once Tycho's refractions are corrected.",
        ),
    ],
    note="Newton prints no uncertainty; each figure is a historical statement. The test's "
    "force is the agreement of his two falls, the Moon's and the surface's, which differ by "
    "3/9 of a line, and the dataset holds side by side.",
)
