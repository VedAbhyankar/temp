"""The constant Tier 5 names: G, Newton's constant of gravitation, CODATA
2018's 6.67430e-11 m^3 kg^-1 s^-2, its range the standard uncertainty CODATA
gives, 0.00015e-11: a measurement's range, not a proof's (T5.1)."""

from engine.tier0_kinematics_scalar.quantity import Dimension, Quantity

G = Quantity(6.67430e-11, Dimension(length=3, time=-2, mass=-1), radius=0.00015e-11)
