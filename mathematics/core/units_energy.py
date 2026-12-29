"""The units Tier 3 names: the joule, a newton metre, and the watt, a joule per second (A3.7);
since its first re-opening, the kelvin's heat capacities, J/K and J/(kg K) (A3.12)."""

TIER = (3, "")  # the tier that introduced this module

from mathematics.core.quantity import METRE, SECOND, Dimension
from mathematics.core.units_dynamics import KILOGRAM, NEWTON

JOULE = NEWTON * METRE  # kg m^2/s^2
WATT = JOULE / SECOND  # kg m^2/s^3
KELVIN = Dimension(temperature=1)  # A0.42: a base dimension, the one Tier 12's units name
JOULE_PER_KELVIN = JOULE / KELVIN  # a body's heat capacity
JOULE_PER_KILOGRAM_KELVIN = JOULE_PER_KELVIN / KILOGRAM  # a substance's specific heat
