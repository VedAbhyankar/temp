"""The speed of sound in air as Newton and Laplace's readers had it: Newton's inputs and
result of 1687 to 1726, the ratios of the specific heats Laplace used in 1816 and after, and
the two measurements of 1822 and 1823 that settled the matter.

Each figure as its source prints it, converted in code. Newton's and the specific heats'
figures carry no uncertainty their sources state, so they are statements (A0.40); Moll and
van Beek's speed has a sigma from the scatter of their two nights, one degree of freedom.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, SECOND, decimal
from simulation.data import Dataset, Measurement, Source, measured, stated

SPEED = METRE / SECOND
INCH = decimal("0.0254", METRE)  # exact, by the international yard and pound agreement of 1959
FOOT = decimal("0.3048", METRE)  # the same agreement; the English foot of 1700 differs by less
# than 1 part in 10^4 (the Exchequer standards), well inside every comparison below

NEWTON = Source(
    "I. Newton, Philosophiae naturalis principia mathematica, 3rd ed. (1726), Book II, "
    "Proposition 50, Scholium; translated by A. Motte (1729), as printed in the American "
    "edition of 1846",
    where="the scholium's computation: rain-water to quicksilver 'about 1 to 13 2/3', air to "
    "water 'about 1 to 870', the quicksilver at 30 inches, so the uniform air 356700 inches "
    "or 29725 feet high; 'a pendulum 39 1/5 inches in length completes one oscillation, "
    "composed of its going and return, in two seconds'; 'in one second 979 feet'; 'by "
    "experiments ... about 1142 feet of English measure, or 1070 feet of French measure'. "
    "Read on 2026-10-07 at Wikisource",
    url="https://en.wikisource.org/wiki/The_Mathematical_Principles_of_Natural_Philosophy_"
    "(1846)/BookII-VIII",
)
MOLL_VAN_BEEK = Source(
    "G. Moll and A. van Beek, 'An account of experiments on the velocity of sound, made in "
    "Holland', Philosophical Transactions of the Royal Society of London 114 (1824), JSTOR "
    "107725",
    where="the reciprocal cannon shots of 27 and 28 June 1823: 'the mean velocity of sound in "
    "air perfectly dry, and at 0 temperature, was 332m,05'; 'the difference between the "
    "observations of both days, when reduced to dry air, and 0 cent. is 0m,66'; Laplace's "
    "c'/c 'from experiments of Messrs. LaRoche and Berard ... equal to 1.4954; but later and "
    "more accurate experiments of Messrs. Gay Lussac and Welter brought it to 1.3748'; their "
    "table: Arago, Prony, Mathieu, Bouvard, Humboldt and Gay Lussac, 1822, '331.05 at 0'. "
    "Read on 2026-10-07 from the OCR text at jimclifford.ca, Philosophical Transactions OCR "
    "1665-1869",
    url="https://jimclifford.ca/philosophical-transactions-ocr-1665-1869/articles/jstor-107725/",
)


def _ratio(label, top, bottom, note):
    """A ratio Newton printed as a fraction, held as the quotient, its sigma unknown."""
    value = decimal(top, DIMENSIONLESS) / decimal(bottom, DIMENSIONLESS)
    return Measurement(label, value, None, NEWTON, note, "unknown")


def _scaled(label, text, unit, source, note=""):
    """A figure printed in feet or inches, held in metres, its sigma unknown (A0.40)."""
    value = decimal(text, DIMENSIONLESS) * unit
    return Measurement(label, value, None, source, note, "unknown")


SOUND_HISTORY = Dataset(
    "SOUND_HISTORY",
    "Newton's sound of 1687, Laplace's correction of 1816, and the cannon of 1822 and 1823",
    NEWTON,
    [
        _ratio("Newton: air to water, by weight", "1", "870", "printed as 'about 1 to 870'"),
        _ratio("Newton: quicksilver to water, by weight", "41", "3",
               "printed as 'about 13 2/3'"),
        _scaled("Newton: the quicksilver's height", "30", INCH, NEWTON),
        _scaled("Newton: the pendulum of two seconds a swing there and back", "39.2", INCH,
                NEWTON, "printed as '39 1/5 inches'"),
        _scaled("Newton's sound, from these", "979", FOOT / SECOND, NEWTON),
        _scaled("sound measured, as Newton quotes it", "1142", FOOT / SECOND, NEWTON,
                "'by experiments', the experimenters unnamed here; Derham's cannon at "
                "Upminster, published 1708, gave the same figure (search summaries; to "
                "read). No uncertainty stated."),
        stated("Delaroche and Berard: c_p / c_v of air, as Laplace used it", "1.4954",
               DIMENSIONLESS, MOLL_VAN_BEEK),
        stated("Gay-Lussac and Welter: c_p / c_v of air", "1.3748", DIMENSIONLESS,
               MOLL_VAN_BEEK),
        measured("dry air at 0 C, Moll and van Beek, 1823", "332.05", "0.33", SPEED,
                 MOLL_VAN_BEEK, "standard",
                 "Their two nights' means, reduced to dry air at 0 C, differ by 0.66 m/s: the "
                 "standard error of the mean of two is half that difference, 0.33 m/s, a "
                 "sigma with one degree of freedom (DATA.md, rule 2), itself uncertain by a "
                 "factor of order two."),
        stated("dry air at 0 C, the Bureau des longitudes, 1822", "331.05", SPEED,
               MOLL_VAN_BEEK, "Arago, Prony, Mathieu, Bouvard, Humboldt and Gay-Lussac, "
               "Villejuif and Montlhery, as Moll and van Beek's table gives it; no "
               "uncertainty there."),
    ],
    note="Newton's figures are statements, so a verdict on them is undecided; the run from "
    "them shows their arithmetic. Moll and van Beek's sigma is from two nights alone.",
)
