"""The Bohr magneton, CODATA 2022, as NIST prints it on its page for the constant (Tier 14b.3).

NIST's page (Value?mub) reads 9.274 010 0657(29) x 10^-24 J T^-1, read 2026-10-20. The project derives mu_B from the
CODATA 2022 record as e h / 4 pi m_e (zeeman.py), and the comparison is made by the Zeeman base-case preset. The
uncertainty (29) is one standard deviation in the last two printed digits.
"""

from engine.tier0_kinematics_scalar.quantity import Dimension
from simulation.data import Dataset, Source, measured

JOULE_PER_TESLA = Dimension(current=1, length=2)  # J/T = A m^2

CODATA_2022_SOURCE = Source(
    "P. J. Mohr, D. B. Newell, B. N. Taylor and E. Tiesinga, CODATA recommended values of the fundamental physical "
    "constants: 2022, Rev. Mod. Phys. 97, 025002 (2025), doi:10.1103/RevModPhys.97.025002",
    where="Value?mub: 9.274 010 0657(29) x 10^-24 J T^-1, CODATA 2022, read 2026-10-20",
    url="https://physics.nist.gov/cgi-bin/cuu/Value?mub",
)

BOHR_MAGNETON_CODATA = Dataset(
    "BOHR_MAGNETON_CODATA",
    "The Bohr magneton, CODATA 2022, as NIST prints it",
    CODATA_2022_SOURCE,
    [
        measured("BOHR_MAGNETON_CODATA2022", "9.2740100657e-24", "0.0000000029e-24", JOULE_PER_TESLA,
                 CODATA_2022_SOURCE, note="standard uncertainty, the (29) of the last two printed digits"),  # fmt: skip
    ],
    note="NIST's printed value; the project's derived value is compared with it in the Zeeman base-case preset.",
)
