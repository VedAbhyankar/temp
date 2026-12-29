"""The units Tier 2 names: the kilogram, and the newton, kg m/s^2 (A2.2)."""

TIER = (2, "")  # the tier that introduced this module

from mathematics.core.quantity import METRE_PER_SECOND_SQUARED, Dimension

KILOGRAM = Dimension(mass=1)  # the SI unit of mass
NEWTON = KILOGRAM * METRE_PER_SECOND_SQUARED  # kg m/s^2
