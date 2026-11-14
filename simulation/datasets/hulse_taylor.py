"""The Hulse-Taylor binary pulsar PSR B1913+16: the masses, orbit and orbital decay that Tier 15d's
prediction is set against.

Every figure is as Weisberg and Huang print it (arXiv:1606.02744, read 2026-10-12), with its
standard uncertainty: each "±" in their text is taken as one standard deviation. The period is
printed in days and converted here exactly, 86 400 s to the day. Conventions: docs/guides/data.md.

The paper's printed prediction, -2.40263 ± 0.00005 × 10⁻¹² (Section 5, eq. 22), is a prediction
and not a measurement, so it is not a row: Tier 15d computes its own and the test sets it beside
the paper's.
"""

import math

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, SECOND, Quantity
from simulation.data import Dataset, Source, measured

WEISBERG_HUANG = Source(
    "J. M. Weisberg and Y. Huang, 'Relativistic Measurements from Timing the Binary Pulsar "
    "PSR B1913+16', The Astrophysical Journal 829, 55 (2016), doi:10.3847/0004-637X/829/1/55",
    where="the abstract (the masses, the ratio 0.9983 ± 0.0016); Table 2 (P_b, e, the observed "
    "Ṗ_b); Section 4.1, eq. 15 (the Galactic term and the intrinsic Ṗ_b); Section 5, eq. 22 (the "
    "prediction). Read as arXiv:1606.02744 on 2026-10-12",
    url="https://doi.org/10.3847/0004-637X/829/1/55",
)
PERIOD_DAY_TO_SECOND = 86400  # exact, the SI day

HULSE_TAYLOR = Dataset(
    "HULSE_TAYLOR",
    "PSR B1913+16: the masses, the orbit and the orbital decay of the Hulse-Taylor pulsar",
    WEISBERG_HUANG,
    [
        measured(
            "mass of the pulsar", "1.438", "0.001", DIMENSIONLESS, WEISBERG_HUANG,
            note="In solar masses (M_⊙), as printed.",
        ),
        measured(
            "mass of the companion", "1.390", "0.001", DIMENSIONLESS, WEISBERG_HUANG,
            note="In solar masses (M_⊙), as printed.",
        ),
        measured(
            "orbital period P_b", "27906.979586515", "0.000000259", SECOND, WEISBERG_HUANG,
            note="0.322997448918(3) d in the paper, × 86 400 s/d exactly: 3 × 10⁻¹² d = 2.6 × 10⁻⁷ s.",
        ),
        measured(
            "orbital eccentricity e", "0.6171340", "0.0000004", DIMENSIONLESS, WEISBERG_HUANG,
            note="Table 2, as printed: 0.6171340(4).",
        ),
        measured(
            "periastron advance ω̇", "4.226585", "0.000004", DIMENSIONLESS, WEISBERG_HUANG,
            note="Table 2, in degrees per Julian year: 4.226585(4).",
        ),
        measured(
            "Einstein delay γ", "0.004307", "0.000004", SECOND, WEISBERG_HUANG,
            note="Table 2: 0.004307(4) under a column headed ms; the value is in seconds, 4.307 ms, "
            "the one that gives the printed masses.",
        ),
        measured(
            "observed period derivative Ṗ_b^obs", "-2.423e-12", "0.001e-12", DIMENSIONLESS,
            WEISBERG_HUANG, note="Table 2: −2.423(1) × 10⁻¹², before the Galactic correction.",
        ),
        measured(
            "Galactic period derivative Ṗ_b^gal", "-0.025e-12", "0.004e-12", DIMENSIONLESS,
            WEISBERG_HUANG,
            note="Section 4.1: −(0.025 ± 0.004) × 10⁻¹², from R0, Θ0 and the pulsar's distance "
            "and proper motion; its error is set by the distance.",
        ),
        measured(
            "intrinsic period derivative Ṗ_b^intr", "-2.398e-12", "0.004e-12", DIMENSIONLESS,
            WEISBERG_HUANG,
            note="Section 4.1, eq. 15: Ṗ_b^obs − Ṗ_b^gal = −(2.398 ± 0.004) × 10⁻¹². The figure "
            "the Tier 15d prediction is set against.",
        ),
        measured(
            "observed over predicted Ṗ_b", "0.9983", "0.0016", DIMENSIONLESS, WEISBERG_HUANG,
            note="The paper's ratio of the intrinsic decay to the general relativistic prediction "
            "(abstract; Section 5).",
        ),
    ],
    note="Read from arXiv:1606.02744 on 2026-10-12; the journal's pages were not read.",
)


# The record's figures as the ranges Tier 15d's formulas take, each three standard uncertainties either side
# (A0.40), read from the rows above: the masses in solar masses, P_b in seconds, ω̇ in rad/s, γ in seconds.
DAY = 86400.0  # s, exact: a day of 86 400 SI seconds
YEAR = 365.25 * DAY  # s, exact: the Julian year of pulsar timing
_DEG_PER_YEAR = math.pi / 180.0 / YEAR  # rad/s per deg/yr, one rounding of each factor

MASS_PULSAR = HULSE_TAYLOR["mass of the pulsar"].range
MASS_COMPANION = HULSE_TAYLOR["mass of the companion"].range
PERIOD = HULSE_TAYLOR["orbital period P_b"].range
ECCENTRICITY = HULSE_TAYLOR["orbital eccentricity e"].range
OBSERVED_INTRINSIC = HULSE_TAYLOR["intrinsic period derivative Ṗ_b^intr"].range
ADVANCE = HULSE_TAYLOR["periastron advance ω̇"].range * Quantity(_DEG_PER_YEAR, DIMENSIONLESS / SECOND)
EINSTEIN_DELAY = HULSE_TAYLOR["Einstein delay γ"].range

