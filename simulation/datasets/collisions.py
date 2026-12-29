"""Newton's pendulum collisions, measured: the third law's test, and restitution's ratios.

Newton let pendulums of ten feet swing into one another from descents of 8, 12 and 16
feet, measured each body's motion by the chord of its arc, and found the changes of motion
equal and opposite "without an error of 3 inches". Balls of wound wool parted with a
relative speed "about 5 to 9" of the one they met with, glass "about 15 to 16". Figures are
copied as printed and converted in code.
"""

from mathematics.core.quantity import DIMENSIONLESS, decimal, sqrt
from simulation.epistemic.data import Dataset, Measurement, Source, upper_limit

SCHOLIUM_1729 = Source(
    "I. Newton, The Mathematical Principles of Natural Philosophy, translated by A. Motte, "
    "London: Benjamin Motte (1729), Axioms, or Laws of Motion, the Scholium after "
    "Corollary VI",
    where="the Scholium: 'pendulums of ten feet', 'a descent through large spaces, as of 8, "
    "12, or 16 feet, I found always, without an error of 3 inches, that ... equal changes "
    "towards the contrary parts were produced in their motions'; wool 'as about 5 to 9', "
    "glass 'as about 15 to 16'",
    url="https://en.wikisource.org/wiki/The_Mathematical_Principles_of_Natural_Philosophy_"
    "(1729)/Axioms,_or_Laws_of_Motion",
)

INCHES_IN_A_FOOT = decimal("12", DIMENSIONLESS)  # exact, by definition
ERROR = decimal("3", DIMENSIONLESS)  # inches
LEAST_DESCENT = decimal("8", DIMENSIONLESS) * INCHES_IN_A_FOOT  # 8 feet, in inches


def _ratio(label, top, bottom, note):
    """A ratio Newton prints as 'about top to bottom': a statement, its sigma unknown."""
    value = decimal(top, DIMENSIONLESS) / decimal(bottom, DIMENSIONLESS)
    return Measurement(label, value, None, SCHOLIUM_1729, note, "unknown")


COLLISIONS = Dataset(
    "COLLISIONS",
    "Newton's pendulum collisions: equal changes of motion, and the ratios of restitution",
    SCHOLIUM_1729,
    [
        upper_limit(
            "Newton's pendulums, the changes of motion unequal by",
            ERROR / LEAST_DESCENT,
            "",
            DIMENSIONLESS,
            SCHOLIUM_1729,
            note="3 inches in the least descent, 8 feet: 1/32 of the motion. The reading of "
            "the 3 inches as a share of the descent is this dataset's; Newton states no "
            "confidence.",
        ),
        Measurement(
            "momentum imbalance, pendulums",
            decimal("0", DIMENSIONLESS),
            ERROR / LEAST_DESCENT / sqrt(decimal("3", DIMENSIONLESS)),
            SCHOLIUM_1729,
            "The same statement read as a stated maximum, a rectangular uncertainty, "
            "sigma = a / sqrt(3) with a = 1/32 of the motion: 0.018 (JCGM 100:2008, "
            "section 4.3.7; docs/project/plans/decisions.md, decision 3).",
            "stated maximum",
        ),
        _ratio(
            "Wool, restitution",
            "5",
            "9",
            "Balls of wool thread wound tight: 'as about 5 to 9'.",
        ),
        _ratio(
            "Glass, restitution",
            "15",
            "16",
            "Balls of glass: 'as about 15 to 16'.",
        ),
    ],
    note="Newton's bound states no confidence; the ratios are printed as 'about', with no "
    "account of their precision, so every comparison with them is undecided (A0.40). The "
    "same bound read as a stated maximum gives the imbalance a standard uncertainty, 0.018.",
)
