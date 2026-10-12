"""The constants Tier 14d names: Planck's h, with Boltzmann's k (Tier 12) and the speed of light c (Tier 11a).

The SI of 2019 fixes h, k and c exactly (A11.2), so each is held as a decimal with no radius. Tier 14d
also needs pi to the precision of binary64, held as Tier 1 holds it.
"""

import math

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, SECOND, Quantity, decimal
from engine.tier3_energy.units import JOULE
from engine.tier5_gravitation.units import G, SUN_GM
from engine.tier11a_charge.units import ATOMIC_MASS_UNIT

PLANCK = decimal("6.62607015e-34", JOULE * SECOND)  # J s, exact (SI 2019, A11.2)
PI = Quantity(math.pi, DIMENSIONLESS, radius=0.5 * math.ulp(math.pi))  # as Tier 1's

# Tier 14d's white dwarf: the reduced Planck constant, the hydrogen atom's mass, and the Sun's mass and radius.
HBAR = PLANCK.value / (2 * math.pi)  # J s, from h exactly (A11.2)
HYDROGEN_MASS = 1.00782503223 * ATOMIC_MASS_UNIT.value  # kg: the hydrogen atom (CODATA 2018 relative mass, u)
SOLAR_MASS = SUN_GM.value / G.value  # kg: the Sun's GM (A5.2) over G, the mass a measurement of the Sun's GM fixes
SOLAR_RADIUS = 6.957e8  # m: IAU 2015's nominal solar radius, exact
