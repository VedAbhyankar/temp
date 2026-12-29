"""The unit Tier 4 names: the newton second, kg m/s, of momentum and of impulse (A4.1)."""

TIER = (4, "")  # the tier that introduced this module

from mathematics.core.quantity import SECOND
from mathematics.core.units_dynamics import NEWTON

NEWTON_SECOND = NEWTON * SECOND  # kg m/s
