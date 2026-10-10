"""The units Tier 9 names (A9.1, A9.3).

- a stiffness: N/m, kg/s^2, the force a spring gives per metre of stretch
- a cubic stiffness: N/m^3, the cubic term's force per metre cubed
- a damping coefficient: N s/m, kg/s, the force per unit of velocity
- an angular frequency: rad/s, 1/s; a frequency: Hz, also 1/s
- the speed of light c, exact by the SI's definition of the metre (SI Brochure, 9th edition,
  2019, section 2.3.1): the bound no speed of sound passes in our universe (A9.26)

Derivation: docs/tier_notes/tier9.md, "Units".
"""

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, SECOND, Quantity
from engine.tier2_dynamics.units import NEWTON

STIFFNESS = NEWTON / METRE  # kg/s^2
CUBIC_STIFFNESS = NEWTON / (METRE * METRE * METRE)  # kg/(m^2 s^2)
DAMPING = NEWTON * SECOND / METRE  # kg/s
PER_SECOND = (METRE / METRE) / SECOND  # an angular frequency in rad/s, or a frequency in Hz
LIGHT = Quantity(299792458.0, METRE_PER_SECOND)  # exact: the metre is defined by it
