"""The units Tier 3 names: the joule, a newton metre, kg m^2/s^2, and the watt,
a joule per second (A3.7)."""

from engine.tier0_kinematics_scalar.quantity import METRE, SECOND
from engine.tier2_dynamics.units import NEWTON

JOULE = NEWTON * METRE  # kg m^2/s^2
WATT = JOULE / SECOND  # kg m^2/s^3
