"""The electron's anomalous magnetic moment and the fine-structure constant, as measured (docs/DATA.md).

The anomaly is Fan, Myers, Sukra and Gabrielse's eq. (6), g/2 = 1.001 159 652 180 59 (13), read
from the arXiv text of 2209.13084 as printed; a_e = g/2 - 1, so its figure is the same with the
1 removed. alpha^-1 is CODATA 2022's value, as NIST prints it.
"""

from engine.tier0_kinematics_scalar.quantity import Dimension
from simulation.data import Dataset, Source, measured

DIMENSIONLESS = Dimension()

FAN_2023 = Source(
    "X. Fan, T. G. Myers, B. A. D. Sukra and G. Gabrielse, 'Measurement of the Electron Magnetic "
    "Moment', Physical Review Letters 130, 071801 (2023)",
    where="eq. (6): -mu/mu_B = g/2 = 1.001 159 652 180 59 (13) [0.13 ppt]; read from the arXiv text "
    "arXiv:2209.13084 (2026-10-12)",
    url="https://doi.org/10.1103/PhysRevLett.130.071801",
)
CODATA_2022 = Source(
    "E. Tiesinga, P. J. Mohr, D. B. Newell and B. N. Taylor, 'CODATA recommended values of the "
    "fundamental physical constants: 2022', Reviews of Modern Physics 97, 025002 (2025)",
    where="the inverse fine-structure constant, as NIST prints the 2022 value (read 2026-10-12)",
    url="https://physics.nist.gov/cgi-bin/cuu/Value?alphinv",
)

ELECTRON_ANOMALY = Dataset(
    "ELECTRON_ANOMALY",
    "The electron's anomalous magnetic moment a_e = (g - 2)/2, and the fine-structure constant",
    FAN_2023,
    [
        measured("a_e", "0.00115965218059", "0.00000000000013", DIMENSIONLESS, FAN_2023,
                 note="g/2 = 1.001 159 652 180 59 (13); the (13) is 1.3e-13 in a_e"),
        measured("alpha^-1", "137.035999177", "0.000000021", DIMENSIONLESS, CODATA_2022,
                 note="CODATA 2022; the value Tier 17b reads"),
    ],  # fmt: skip
    note="Read by Tier 17b's tests (tests/test_tier17b_data.py) and by its notes.",
)
