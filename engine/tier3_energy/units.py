"""The units Tier 3 names: the joule, a newton metre, and the watt, a joule per second (A3.7);
since its first re-opening, the kelvin's heat capacities, J/K and J/(kg K) (A3.12)."""

from engine.tier0_kinematics_scalar.quantity import METRE, SECOND, Dimension
from engine.tier2_dynamics.units import KILOGRAM, NEWTON

JOULE = NEWTON * METRE  # kg m^2/s^2
WATT = JOULE / SECOND  # kg m^2/s^3
KELVIN = Dimension(temperature=1)  # A0.42: a base dimension, the one Tier 12's units name
JOULE_PER_KELVIN = JOULE / KELVIN  # a body's heat capacity
JOULE_PER_KILOGRAM_KELVIN = JOULE_PER_KELVIN / KILOGRAM  # a substance's specific heat
