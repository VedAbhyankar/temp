"""Cavendish weighs the Earth (1798): his results for the Earth's mean density, his apparatus's
weights and distance, and the modern Earth's figure to set beside them.

Read on 2026-10-07 in the Royal Society's text as the Philosophical Transactions archive's
OCR gives it (jimclifford.ca/philosophical-transactions-ocr-1665-1869, jstor-106988). The
table "The following Table contains the Result of the Experiments" prints 29 densities, the
first 6 made with the first wire and the other 23 with the stiffer one; his text gives 5.48
for the mean of each set, and the extreme difference of the 23 as .75. He prints no
uncertainty: the mean's sigma is estimated from the scatter of his repeated results,
s / sqrt(n), labelled so (DATA.md, rule 2). The mean of the first six printed values is
5.31, not 5.48; the lesson tells that story without settling it.

The weights: "Each of the weights weighs 2439000 grains"; their centres "8.85 inches from
the middle line of the case" when brought to the balls. A grain is 64.79891 mg and an inch
25.4 mm, both exact since the international yard and pound of 1959; the grain of 1798 is
taken as the same (an estimate).

The modern Earth: the mean density 3 G M / (4 pi G a^2 b), the volume that of the GRS80
ellipsoid, a = 6 378 137 m and b = 6 356 752.3141 m (H. Moritz, 'Geodetic Reference System
1980', Journal of Geodesy 74, 128-133, 2000), G M from IERS 2010 and G from CODATA 2018 as
Tier 5 holds them.
"""

import math

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, Quantity, decimal
from engine.tier2_dynamics.units import KILOGRAM
from simulation.data import Dataset, Measurement, Source, stated

CAVENDISH_1798 = Source(
    "H. Cavendish, 'Experiments to determine the density of the earth', Philosophical "
    "Transactions of the Royal Society of London 88, 469-526 (1798)",
    "the table of results under 'Conclusion', and the paragraph after it; the weights and "
    "distance in the section on the attraction of the weights",
    "https://www.jstor.org/stable/106988",
)
MORITZ_2000 = Source(
    "H. Moritz, 'Geodetic Reference System 1980', Journal of Geodesy 74, 128-133 (2000)",
    "the defining a = 6 378 137 m and the derived b = 6 356 752.3141 m",
)

# The 29 densities as printed, water 1, in the table's order.
FIRST_WIRE = ("5.5", "5.61", "4.88", "5.07", "5.26", "5.55")
SECOND_WIRE = (
    "5.36", "5.29", "5.58", "5.65", "5.57", "5.53", "5.62", "5.29", "5.44", "5.34", "5.79",
    "5.1", "5.27", "5.39", "5.42", "5.47", "5.63", "5.34", "5.46", "5.3", "5.75", "5.68",
    "5.85",
)  # fmt: skip

GRAIN = decimal("0.00006479891", KILOGRAM)  # exact since 1959
INCH = decimal("0.0254", METRE)  # exact since 1959
WEIGHT = decimal("2439000", DIMENSIONLESS) * GRAIN  # 158.04 kg
DISTANCE = decimal("8.85", DIMENSIONLESS) * INCH  # 0.22479 m, centre to centre
EQUATOR = decimal("6378137", METRE)  # GRS80, defining
POLE = decimal("6356752.3141", METRE)  # GRS80, derived


def mean_of(label, texts, note):
    """The mean of repeated results as a Measurement, sigma = s / sqrt(n), s their standard
    deviation with n - 1 degrees of freedom (DATA.md, rule 2)."""
    values = [float(t) for t in texts]
    n = len(values)
    mean = sum(values) / n
    s = math.sqrt(sum((v - mean) ** 2 for v in values) / (n - 1))
    return Measurement(
        label,
        Quantity(mean, DIMENSIONLESS),
        Quantity(s / math.sqrt(n), DIMENSIONLESS),
        CAVENDISH_1798,
        note,
        f"scatter of {n} repeated results",
    )


CAVENDISH = Dataset(
    "cavendish",
    "Cavendish weighs the Earth: the mean density, water 1",
    CAVENDISH_1798,
    [
        mean_of(
            "Cavendish's density, the mean of his 23 results with the second wire",
            SECOND_WIRE,
            "Cavendish: 'by a mean of those made with the latter wire, it comes out' 5.48",
        ),
        mean_of(
            "Cavendish's density, the mean of all 29 results",
            FIRST_WIRE + SECOND_WIRE,
            "Every result in his table, both wires",
        ),
        stated("Cavendish's density as he states it", "5.48", DIMENSIONLESS, CAVENDISH_1798),
    ],
    "No uncertainty is printed: each mean's sigma is its results' scatter over sqrt(n).",
)
