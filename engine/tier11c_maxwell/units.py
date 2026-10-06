"""The electromagnetic units and constants Tier 11c names, each written once.

c and e are exact by the SI of 2019. The magnetic constant mu0 is measured (CODATA 2018,
1.25663706212(19) x 10^-6 N/A^2) and carries three standard uncertainties as its range
(A5.2's convention, A0.40). eps0 = 1 / (mu0 c^2) and k = (mu0 / 4 pi) c^2 are derived from
it, so eps0 mu0 c^2 = 1 within the ranges (A11.33).
"""

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Dimension,
    Quantity,
    decimal,
)
from engine.tier1_vectors.angles import PI
from engine.tier2_dynamics.units import NEWTON
from engine.tier3_energy.units import JOULE, WATT

SIGMAS = 3  # a measured constant's range: three standard uncertainties either side (A0.40)

AMPERE = Dimension(current=1)
COULOMB = AMPERE * SECOND
VOLT = WATT / AMPERE  # kg m^2/(s^3 A)
VOLT_PER_METRE = VOLT / METRE  # the unit of E, and of c B
TESLA = NEWTON / (AMPERE * METRE)  # kg/(s^2 A)
FARAD = COULOMB / VOLT
HENRY = VOLT * SECOND / AMPERE
OHM = VOLT / AMPERE
JOULE_PER_CUBIC_METRE = JOULE / METRE**3  # an energy density, u
WATT_PER_SQUARE_METRE = WATT / METRE**2  # an energy flux, the Poynting vector S
AMPERE_PER_SQUARE_METRE = AMPERE / METRE**2  # a current density, J
COULOMB_PER_CUBIC_METRE = COULOMB / METRE**3  # a charge density, rho

C = decimal("299792458", METRE_PER_SECOND)  # exact: the definition of the metre
E_CHARGE = decimal("1.602176634e-19", COULOMB)  # exact: the definition of the ampere
MU0 = Quantity(
    1.25663706212e-6, NEWTON / AMPERE**2, radius=SIGMAS * 0.00000000019e-6
)  # A0.40: CODATA 2018, three standard uncertainties
EPSILON0 = 1.0 / (MU0 * C * C)  # 8.8541878128e-12 F/m, derived (A11.33)
COULOMB_CONSTANT = MU0 * C * C / (4.0 * PI)  # 8.9875517923e9 N m^2/C^2, derived


def constants(speed=C):
    """(c, eps0, mu0) of a universe whose light travels at `speed`, mu0 kept as measured.

        eps0 = 1 / (mu0 c^2)

    Our universe's c gives EPSILON0 itself; another speed is a what if (A11.51)."""
    if speed.lower <= 0.0:  # A11.51: light's speed is surely positive
        raise ValueError(f"light's speed must be surely positive, not {speed!r}")
    if speed.value == C.value and speed.radius == 0.0:
        return C, EPSILON0, MU0
    return speed, 1.0 / (MU0 * speed * speed), MU0
