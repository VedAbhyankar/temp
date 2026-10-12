"""The constants Tier 14d names: Planck's h, with Boltzmann's k (Tier 12) and the speed of light c (Tier 11a).

The SI of 2019 fixes h, k and c exactly (A11.2), so each is held as a decimal with no radius. Tier 14d
also needs pi to the precision of binary64, held as Tier 1 holds it.
"""

import math

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, SECOND, Quantity, decimal
from engine.tier3_energy.units import JOULE

PLANCK = decimal("6.62607015e-34", JOULE * SECOND)  # J s, exact (SI 2019, A11.2)
PI = Quantity(math.pi, DIMENSIONLESS, radius=0.5 * math.ulp(math.pi))  # as Tier 1's
