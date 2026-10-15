"""Huygens's fall in one second, as he printed it in *De vi centrifuga* (Pass 1, P3).

*De vi centrifuga* was written in 1659 and published in the *Opuscula postuma* (Leiden, 1703).
Proposition V's demonstration, on p. 280 of the *Œuvres complètes*, vol. XVI (1929), reads: "altitudinem AB quam
uno secundo mobile cadens perlabitur esse pedum Rhenoland. 15 7½ pollicum": the height a falling body passes
through in one second is 15 Rhineland feet and 7½ inches. The text was read at the DBNL edition on 2026-10-15.

Least counts: the printed 7½ inches has a least count of ½ inch, so the figure carries a quarter inch either side.
The Rhineland foot is 0.3139 m by the NAHC encyclopedia (a secondary source; no primary
standard was read); its least count is taken as 10⁻⁴ m, half of it either side. Huygens's second is the second of his own
clock, unverified here. The fall in one second is h = ½ g t² at t = 1 s, so g = 2h.
"""

from engine.tier0_kinematics_scalar.quantity import METRE, SECOND, Quantity
from simulation.data import Measurement, Source

DE_VI_CENTRIFUGA = Source(
    "C. Huygens, De vi centrifuga (1659; in Opuscula postuma, Leiden, 1703), Proposition V; "
    "Œuvres complètes, vol. XVI (Percussion, 1929)",
    where="p. 280: 'altitudinem AB quam uno secundo mobile cadens perlabitur esse pedum Rhenoland. "
    "15 7½ pollicum'",
    url="https://www.dbnl.org/tekst/huyg003oeuv16_01/huyg003oeuv16_01_0014.php",
)

RHINELAND_FOOT = Quantity(0.3139, METRE, 5.0e-5)  # secondary source: its least count, half either side
FEET = Quantity(15.625)  # 15 feet and 7 1/2 inches, 7 1/2 inches being 7.5 / 12 = 0.625 feet
QUARTER_INCH = Quantity(0.25 / 12.0) * RHINELAND_FOOT  # the half of the printed half-inch's least count

HUYGENS_FALL = Measurement(
    "Huygens: the height a body falls through in one second, 15 Rhineland feet 7 1/2 inches",
    (FEET * RHINELAND_FOOT).widened_by(QUARTER_INCH),
    None,
    DE_VI_CENTRIFUGA,
    "printed as above: a historical statement, no uncertainty printed; the range is the least count",
    "unknown",
)

HUYGENS_G = 2.0 * HUYGENS_FALL.value / (Quantity(1.0, SECOND) ** 2)  # h = ½ g t², at t = 1 s
