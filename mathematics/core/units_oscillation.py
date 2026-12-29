"""The units Tier 9 names (A9.1, A9.3, A9.27).

- a stiffness: N/m, kg/s^2, the force a spring gives per metre of stretch
- a cubic stiffness: N/m^3, the cubic term's force per metre cubed
- a damping coefficient: N s/m, kg/s, the force per unit of velocity
- an angular frequency: rad/s, 1/s; a frequency: Hz, also 1/s
- a density in kg/m^3, a viscosity in Pa s and an area in m^2, for air drag (A9.27)
- the speed of light c, exact by the SI's definition of the metre (SI Brochure, 9th edition,
  2019, section 2.3.1): the bound no speed of sound passes in our universe (A9.26)

Derivation: docs/notes/tier_notes/tier9.md, "Units".
"""

TIER = (9, "")  # the tier that introduced this module

from mathematics.core.quantity import METRE, METRE_PER_SECOND, SECOND, Quantity
from mathematics.core.units_dynamics import KILOGRAM, NEWTON

STIFFNESS = NEWTON / METRE  # kg/s^2
CUBIC_STIFFNESS = NEWTON / (METRE * METRE * METRE)  # kg/(m^2 s^2)
DAMPING = NEWTON * SECOND / METRE  # kg/s
PER_SECOND = (METRE / METRE) / SECOND  # an angular frequency in rad/s, or a frequency in Hz
LIGHT = Quantity(299792458.0, METRE_PER_SECOND)  # exact: the metre is defined by it
DENSITY = KILOGRAM / (METRE * METRE * METRE)  # a fluid's density, kg/m^3 (A9.27)
VISCOSITY = NEWTON * SECOND / (METRE * METRE)  # a fluid's dynamic viscosity, Pa s (A9.27)
AREA = METRE * METRE  # a body's cross-section facing the flow (A9.27)
