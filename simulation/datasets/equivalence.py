"""Tests of the equivalence of gravitational and inertial mass, which Tier 2's A2.7 assumes.

The Eötvös ratio eta of two bodies is the difference of their free-fall accelerations over
their mean, 2 (a1 - a2) / (a1 + a2): zero if the mass that weighs is the mass that resists.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, decimal, sqrt
from simulation.data import Dataset, Measurement, Source

MICROSCOPE_2022 = Source(
    "P. Touboul, G. Métris, M. Rodrigues, J. Bergé, A. Robert et al. (MICROSCOPE "
    "Collaboration), 'MICROSCOPE Mission: Final Results of the Test of the Equivalence "
    "Principle', Physical Review Letters 129, 121102 (2022)",
    where="the abstract: eta(Ti, Pt) = [-1.5 +- 2.3 (stat) +- 1.5 (syst)] x 10^-15 at 1 sigma",
    url="https://arxiv.org/abs/2209.15487",
)

# The two uncertainties as the abstract prints them, independent, so added in quadrature
# into one standard uncertainty (JCGM 100:2008, section 5.1.2): 2.75 x 10^-15.
STATISTICAL = decimal("2.3e-15", DIMENSIONLESS)
SYSTEMATIC = decimal("1.5e-15", DIMENSIONLESS)

EQUIVALENCE = Dataset(
    "EQUIVALENCE",
    "Gravitational and inertial mass compared",
    MICROSCOPE_2022,
    [
        Measurement(
            "eta(Ti, Pt)",
            decimal("-1.5e-15", DIMENSIONLESS),
            sqrt(STATISTICAL * STATISTICAL + SYSTEMATIC * SYSTEMATIC),
            MICROSCOPE_2022,
            note="A titanium and a platinum alloy test mass falling together round the Earth "
            "in a drag-free satellite, over a mission of two and a half years; the statistical "
            "and systematic uncertainties added in quadrature.",
        ),
    ],
    note="The ratio is dimensionless; its uncertainty is one standard deviation.",
)
