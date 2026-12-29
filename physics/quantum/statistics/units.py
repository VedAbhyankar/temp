"""The constants Tier 14d names: Planck's h, with Boltzmann's k (Tier 12) and the speed of light c (Tier 11a).

The SI of 2019 fixes h, k and c exactly (A11.2), so each is held as a decimal with no radius. Tier 14d
also needs pi to the precision of binary64, held as Tier 1 holds it.
"""

TIER = (14, "d")  # the tier that introduced this module

import math

from mathematics.core.quantity import DIMENSIONLESS, SECOND, Quantity, decimal
from mathematics.core.units_energy import JOULE
from physics.gravitation.units import G, SUN_GM

PLANCK = decimal("6.62607015e-34", JOULE * SECOND)  # J s, exact (SI 2019, A11.2)
PI = Quantity(math.pi, DIMENSIONLESS, radius=0.5 * math.ulp(math.pi))  # as Tier 1's

# Tier 14d's white dwarf: the reduced Planck constant, and the Sun's mass and radius. The mass per electron of a
# carbon and oxygen core is mu_e m_u with m_u = ATOMIC_MASS_UNIT (the atomic mass unit, A14d.2).
# An estimate: the binary64 quotient of h's float by 2π's float, relative error under 3 × 2^-53, its range not
# carried (audit G6)
HBAR = PLANCK.value / (2 * math.pi)  # J s
# kg: the Sun's GM (A5.2) over G, an estimate: G's relative standard uncertainty 2.2e-5 is not carried (audit D1)
SOLAR_MASS = SUN_GM.value / G.value
SOLAR_RADIUS = 6.957e8  # m: IAU 2015's nominal solar radius, exact
