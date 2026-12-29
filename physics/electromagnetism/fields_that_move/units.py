"""The electromagnetic units and constants Tier 11c names: Tier 11a's, each written once there,
and the few that a moving field adds.

c and e are exact by the SI of 2019. The magnetic constant mu0 is measured (CODATA 2022,
1.25663706127(20) x 10^-6 N/A^2) and carries three standard uncertainties as its range;
eps0 = 1 / (mu0 c^2) and k = (mu0 / 4 pi) c^2 are derived from it (A11.33).
"""

TIER = (11, "c")  # the tier that introduced this module

from mathematics.core.quantity import METRE, METRE_PER_SECOND  # noqa: F401
from mathematics.core.units_energy import JOULE, WATT
from physics.electromagnetism.charge.units import (
    AMPERE,
    COULOMB,
    COULOMB_CONSTANT,
    COULOMB_METRE,
    COULOMB_PER_CUBIC_METRE,
    EPSILON0,
    FARAD,
    HENRY,
    MU0,
    OHM,
    TESLA,
    VOLT,
    VOLT_PER_METRE,
)
from physics.electromagnetism.charge.units import ELEMENTARY_CHARGE as E_CHARGE  # noqa: F401
from physics.electromagnetism.charge.units import SPEED_OF_LIGHT as C

JOULE_PER_CUBIC_METRE = JOULE / METRE**3  # an energy density, u
WATT_PER_SQUARE_METRE = WATT / METRE**2  # an energy flux, the Poynting vector S
AMPERE_PER_SQUARE_METRE = AMPERE / METRE**2  # a current density, J


def constants(speed=C):
    """(c, eps0, mu0) of a universe whose light travels at `speed`, mu0 kept as measured.

        eps0 = 1 / (mu0 c^2)

    Our universe's c gives EPSILON0 itself; another speed is a what if (A11.51)."""
    if speed.lower <= 0.0:  # A11.51: light's speed is surely positive
        raise ValueError(f"light's speed must be surely positive, not {speed!r}")
    if speed.value == C.value and speed.radius == 0.0:
        return C, EPSILON0, MU0
    return speed, 1.0 / (MU0 * speed * speed), MU0
