"""Measured constants of gravitation that the engine's Tier 5 uses (engine/tier5_gravitation/units.py)."""

from engine.tier0_kinematics_scalar.quantity import Dimension
from simulation.data import Dataset, Source, measured

CODATA_2018 = Source(
    "E. Tiesinga, P. J. Mohr, D. B. Newell and B. N. Taylor, 'CODATA recommended values of the "
    "fundamental physical constants: 2018', Reviews of Modern Physics 93, 025010 (2021)",
    where="the Newtonian constant of gravitation, 6.674 30(15) x 10^-11 m^3 kg^-1 s^-2",
    url="https://physics.nist.gov/cgi-bin/cuu/Value?bg",
)
IERS_2010 = Source(
    "G. Petit and B. Luzum (eds.), IERS Conventions (2010), IERS Technical Note No. 36, "
    "Frankfurt am Main: Verlag des Bundesamts fuer Kartographie und Geodaesie (2010)",
    where="Table 1.1, the geocentric gravitational constant GM, TCG-compatible",
    url="https://www.iers.org/IERS/EN/Publications/TechnicalNotes/tn36.html",
)

GRAVITATION = Dataset(
    "GRAVITATION",
    "Newton's constant and the Earth's GM",
    CODATA_2018,
    [
        measured(
            "G", "6.67430e-11", "0.00015e-11", Dimension(length=3, time=-2, mass=-1), CODATA_2018
        ),
        measured(
            "Earth's GM",
            "3.986004418e14",
            "8e5",
            Dimension(length=3, time=-2),
            IERS_2010,
            note="Measured from satellites' orbits; G alone is known to 22 parts per million.",
        ),
    ],
    note="Both uncertainties are standard uncertainties, one standard deviation.",
)
