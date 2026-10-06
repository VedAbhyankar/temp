"""Newton's second law in closed form, the calculator's: the acceleration a
net force gives a mass (A2.3), and the weight a uniform field gives it (A2.7).
The motion that follows is Tier 1's calculator's, on that acceleration."""

from engine.tier0_kinematics_scalar.quantity import (
    METRE_PER_SECOND_SQUARED,
    DimensionError,
    require,
)
from engine.tier1_vectors.vector import Vector
from engine.tier2_dynamics.units import KILOGRAM, NEWTON


def acceleration(net_force, mass):
    """a = F / m: the net force, a vector of newtons, times one over the mass (A2.3)."""
    checked_vector(net_force, NEWTON, "a net force")
    return net_force * (1 / checked_mass(mass))


def weight(mass, field):
    """The force a uniform field of strength g, in m/s^2 (N/kg), gives a mass:
    m g. One mass both feels the field and resists it, so its weight over its
    mass is g again, whatever the mass (A2.7)."""
    checked_vector(field, METRE_PER_SECOND_SQUARED, "a field")
    return field * checked_mass(mass)


def checked_mass(mass):
    """A2.2: a mass is a number of kilograms, surely positive."""
    require(mass, KILOGRAM, "a mass")
    if mass.lower <= 0.0:
        raise ValueError(f"a mass is surely positive, not {mass!r}")
    return mass


def checked_vector(value, dimension, role):
    if not isinstance(value, Vector):
        raise TypeError(f"{role} is a vector in {dimension}, not {value!r}")
    if value.dimension != dimension:
        raise DimensionError(f"{role} must be in {dimension}, not {value.dimension}: {value}")
    return value
