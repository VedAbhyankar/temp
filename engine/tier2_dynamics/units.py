"""The units Tier 2 names: the kilogram, the SI unit of mass, and the newton,
the force that gives one kilogram one metre per second squared (T2.1)."""

from engine.tier0_kinematics_scalar.quantity import METRE_PER_SECOND_SQUARED, Dimension

KILOGRAM = Dimension(mass=1)
NEWTON = KILOGRAM * METRE_PER_SECOND_SQUARED  # kg m/s^2
