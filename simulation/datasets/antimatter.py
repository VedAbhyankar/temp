"""Antimatter falling, measured: ALPHA-g's antihydrogen in the Earth's pull.

ALPHA-g held antihydrogen atoms in a vertical magnetic trap at CERN, let them out slowly
through its top and bottom, and counted which way they left. The balance it found between
up and down gives the antiatoms' fall in units of g, the local free fall of matter. A
negative inertial mass with a negative gravitational mass, Bondi's negative mass, falls
down at 1 g; a positive inertia with a negative gravitational mass, antigravity, would fall
up at -1 g. Figures are copied as printed and converted in code.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, decimal, sqrt
from simulation.data import Dataset, Measurement, Source

ANDERSON_2023 = Source(
    "E. K. Anderson et al. (ALPHA Collaboration), 'Observation of the effect of gravity on "
    "the motion of antimatter', Nature 621, 716-722 (2023), doi 10.1038/s41586-023-06527-1",
    where="the abstract: a_g = (0.75 +- 0.13 (statistical + systematic) +- 0.16 "
    "(simulation)) g",
    url="https://doi.org/10.1038/s41586-023-06527-1",
)

# The paper prints its measurement and simulation uncertainties apart; their sum in
# quadrature is the combined standard uncertainty (JCGM 100:2008, section 5.1.2).
MEASURED = decimal("0.13", DIMENSIONLESS)
SIMULATED = decimal("0.16", DIMENSIONLESS)

ANTIMATTER = Dataset(
    "ANTIMATTER",
    "Antihydrogen falling in the Earth's pull: ALPHA-g",
    ANDERSON_2023,
    [
        Measurement(
            "ALPHA-g, antihydrogen's fall over g",
            decimal("0.75", DIMENSIONLESS),
            sqrt(MEASURED * MEASURED + SIMULATED * SIMULATED),
            ANDERSON_2023,
            note="0.13 (statistical and systematic) and 0.16 (simulation), combined in "
            "quadrature here: 0.206. It tests the sign of antimatter's gravitational mass "
            "against its inertial mass, which is positive; it bears on a negative gravitational "
            "mass, and cannot tell a negative inertial mass of Bondi's kind from ours.",
        ),
    ],
)
