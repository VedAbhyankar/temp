"""The electron's anomalous magnetic moment and the fine-structure constant, as measured (docs/guides/data.md).

The anomaly is Fan, Myers, Sukra and Gabrielse's eq. (6), g/2 = 1.001 159 652 180 59 (13), read
from the arXiv text of 2209.13084 as printed; a_e = g/2 - 1, so its figure is the same with the
1 removed. alpha^-1 is CODATA 2022's value, as NIST prints it.
"""

from engine.tier0_kinematics_scalar import records
from engine.tier0_kinematics_scalar.quantity import Dimension
from simulation.data import Dataset, Source, measured

DIMENSIONLESS = Dimension()

FAN_2023 = records.FAN_2023  # one record for every tier (Tier 0's re-opening 30)
CODATA_2022 = Source(
    records.CODATA_2022_CITATION,
    where="the inverse fine-structure constant, as NIST prints the 2022 value (read 2026-10-12)",
    url="https://physics.nist.gov/cgi-bin/cuu/Value?alphinv",
)

ELECTRON_ANOMALY = Dataset(
    "ELECTRON_ANOMALY",
    "The electron's anomalous magnetic moment a_e = (g - 2)/2, and the fine-structure constant",
    FAN_2023,
    [
        records.G_FACTOR_ANOMALY,  # the one record of a_e, Fan et al. 2023
        measured("alpha^-1", "137.035999177", "0.000000021", DIMENSIONLESS, CODATA_2022,
                 note="CODATA 2022; the value Tier 17b reads"),
    ],  # fmt: skip
    note="Read by Tier 17b's tests (tests/test_tier17b_data.py) and by its notes.",
)
