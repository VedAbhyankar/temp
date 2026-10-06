"""The units Tier 6 names (T6.1). An angle is a plain number, in radians, as
Tier 1's angles are; an angular velocity is radians per second and an angular
acceleration radians per second squared. A torque is a newton metre, kg m^2/s^2:
the dimension of a joule, from which the units algebra cannot tell it, though a
torque is a position crossed with a force and a work a force dotted with a
displacement. A moment of inertia is a kilogram square metre, and an angular
momentum a kilogram square metre per second, the dimension of a joule second."""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, SECOND
from engine.tier2_dynamics.units import KILOGRAM, NEWTON

RADIAN = DIMENSIONLESS
RADIAN_PER_SECOND = DIMENSIONLESS / SECOND
RADIAN_PER_SECOND_SQUARED = DIMENSIONLESS / (SECOND * SECOND)
NEWTON_METRE = NEWTON * METRE  # kg m^2/s^2
KILOGRAM_METRE_SQUARED = KILOGRAM * METRE * METRE
ANGULAR_MOMENTUM = KILOGRAM_METRE_SQUARED / SECOND  # kg m^2/s
