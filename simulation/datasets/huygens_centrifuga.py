"""Huygens's fall in one second, as he printed it in *De vi centrifuga* (Pass 1, P3).

*De vi centrifuga* was written in 1659 and published in the *Opuscula postuma* (Leiden, 1703).
Proposition V's demonstration, on pp. 279 to 280 of the *Œuvres complètes*, vol. XVI (1929), reads: "Quum calculus
doceat altitudinem AB quam uno secundo mobile cadens perlabitur esse pedum Rhenoland. 15.7½ pollicum": since
calculation shows that the height a falling body passes through in one second is 15 Rhineland feet and 7½ inches.
He worked the figure from his pendulum; no fall was timed. The text was read at the DBNL edition on
2026-10-15, whose page mark before the sentence is p. 279.

Least counts: the printed 7½ inches has a least count of ½ inch, so the figure carries a quarter inch either side.
The Rhineland foot is 0.3139 m by the NAHC encyclopedia (a secondary source; no primary
standard was read); its least count is taken as 10⁻⁴ m, half of it either side. Huygens's second is the second of his own
clock, unverified here. The fall in one second is h = ½ g t² at t = 1 s, so g = 2h.
"""

from mathematics.core.quantity import DIMENSIONLESS, METRE, SECOND, Quantity, decimal
from simulation.epistemic.data import Measurement, Source

DE_VI_CENTRIFUGA = Source(
    "C. Huygens, De vi centrifuga (1659; in Opuscula postuma, Leiden, 1703), Proposition V; "
    "Œuvres complètes, vol. XVI (Percussion, 1929)",
    where="pp. 279-280: 'Quum calculus doceat altitudinem AB quam uno secundo mobile cadens "
    "perlabitur esse pedum Rhenoland. 15.7½ pollicum'",
    url="https://www.dbnl.org/tekst/huyg003oeuv16_01/huyg003oeuv16_01_0014.php",
)

# Secondary source (NAHC encyclopedia), printed to 10^-4 m: half of that either side
RHINELAND_FOOT = decimal("0.3139", METRE).widened_by(decimal("0.00005", METRE))
INCHES_A_FOOT = decimal("12", DIMENSIONLESS)  # the Rhineland foot of 12 inches (duimen)
# As printed: 15 feet and 7 1/2 inches, in feet
FEET = decimal("15", DIMENSIONLESS) + (decimal("7", DIMENSIONLESS) + decimal("1", DIMENSIONLESS)
                                       / decimal("2", DIMENSIONLESS)) / INCHES_A_FOOT  # fmt: skip
# The printed half inch is its least count: a quarter inch either side
QUARTER_INCH = decimal("0.25", DIMENSIONLESS) / INCHES_A_FOOT * RHINELAND_FOOT

HUYGENS_FALL = Measurement(
    "Huygens: the height a body falls through in one second, 15 Rhineland feet 7 1/2 inches",
    (FEET * RHINELAND_FOOT).widened_by(QUARTER_INCH),
    None,
    DE_VI_CENTRIFUGA,
    "printed as above: calculated from his pendulum, and no fall was timed; derived from a pendulum "
    "printed to a half inch: no sigma (undecided); the range is the least count of the 7 1/2 inches",
    "unknown",
)

HUYGENS_G = 2.0 * HUYGENS_FALL.value / (Quantity(1.0, SECOND) ** 2)  # h = ½ g t², at t = 1 s
