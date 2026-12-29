"""The units Tier 6 names (A6.1).

- an angle: a plain number, in radians, as Tier 1's angles are
- an angular velocity: rad/s, and an angular acceleration: rad/s^2
- a torque: a newton metre, kg m^2/s^2, the dimension of a joule
- a moment of inertia: kg m^2
- an angular momentum: kg m^2/s, the dimension of a joule second

The units algebra cannot tell a torque from a joule.

Derivation: docs/notes/tier_notes/tier6.md, "Units".
"""

TIER = (6, "")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, METRE, SECOND
from mathematics.core.units_dynamics import KILOGRAM, NEWTON

RADIAN = DIMENSIONLESS
RADIAN_PER_SECOND = DIMENSIONLESS / SECOND
RADIAN_PER_SECOND_SQUARED = DIMENSIONLESS / (SECOND * SECOND)
NEWTON_METRE = NEWTON * METRE  # kg m^2/s^2
KILOGRAM_METRE_SQUARED = KILOGRAM * METRE * METRE
ANGULAR_MOMENTUM = KILOGRAM_METRE_SQUARED / SECOND  # kg m^2/s
