"""Newton's moon test, as he printed it: how far the Moon falls in a minute.

In Book III, Proposition IV of the Principia Newton took the Moon's mean distance as 60
semi-diameters of the Earth, its revolution among the fixed stars as 27 days 7 hours 43
minutes, and the Earth's circumference as 123 249 600 Paris feet "as the French have found by
mensuration". From these "the versed sine of that arc, which the moon, in the space of one
minute of time, would by its mean motion describe at the distance of 60 semi-diameters of the
earth, is nearly 15 1/12 Paris feet, or more accurately 15 feet, 1 inch, and 1 line" and a
fraction of a line. A body falling at the Earth's surface falls the same in a second, he
finds from Huygens's pendulum of "3 Paris feet, and 8 lines" and a fraction. The fractions of
a line are printed in the 1729 and 1846 translations in glyphs the scans' text does not give
back (docs/sources/TO_READ.md), so the distances are entered to the line and the fraction
is left out. Newton prints no uncertainty: each figure is a statement, and a comparison with
it is undecided (A0.40). The Paris foot is the royal foot of the law of 19 frimaire an VIII,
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
    "inch, and 1 line'; 'a pendulum oscillating seconds in the latitude of Paris will be 3 "
    "Paris feet, and 8 lines' and a fraction, 'as Mr. Huygens has observed'",
    url="https://archive.org/details/bim_eighteenth-century_principia-english-th_newton-sir-isaac_1729_2",
)

# The royal foot, exactly: the law of 19 frimaire an VIII (10 December 1799) makes the metre
# 443.296 lignes, and a foot is 144 lignes, 144/443.296 = 4500/13853 m. Newton's foot, from
# the Chatelet's standard, is not read against it (docs/sources/TO_READ.md).
PARIS_FOOT = decimal("4500", METRE) / decimal("13853", DIMENSIONLESS)
PARIS_LINE = PARIS_FOOT / decimal("144", DIMENSIONLESS)  # a ligne, 1/12 of a pouce, 1/144 foot


def _feet(label, feet, inches, lines, note):
    """A length printed in Paris feet, inches and lines, as metres, a statement."""
    length = (
        decimal(feet, DIMENSIONLESS) * PARIS_FOOT
        + decimal(inches, DIMENSIONLESS) * PARIS_LINE * decimal("12", DIMENSIONLESS)
        + decimal(lines, DIMENSIONLESS) * PARIS_LINE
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
            "Printed 'nearly 15 1/12 Paris feet, or more accurately 15 feet, 1 inch, and 1 line' "
            "and a fraction of a line, left out here.",
        ),
        _feet(
            "Newton's moon test, a body's fall at the Earth's surface in one second",
            "15",
            "1",
            "1",
            "From Huygens's seconds pendulum, 'is therefore 15 Paris feet, 1 inch, 1 line' and a "
            "fraction, left out here.",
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
    "force is the agreement of his two falls to the line, which the dataset holds side by side.",
)
