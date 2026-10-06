"""Newton's second law in closed form, for the calculator.

It holds the acceleration a net force gives a mass (A2.3) and the weight a uniform field
gives it (A2.7). Tier 1's calculator works out the motion that follows.

Derivation: docs/tier_notes/tier2.md, "a = F·(1/m), with its range".
"""

from engine.tier0_kinematics_scalar.quantity import (
    METRE_PER_SECOND_SQUARED,
    DimensionError,
    require,
)
from engine.tier1_vectors.vector import Vector
from engine.tier2_dynamics.units import KILOGRAM, NEWTON


def acceleration(net_force, mass):
    """The acceleration a net force, a vector of newtons, gives a mass (A2.3).

        a = F * (1/m)
    """
    checked_vector(net_force, NEWTON, "a net force")
    return net_force * (1 / checked_mass(mass))


def weight(mass, field):
    """The weight a uniform field gives a mass.

        W = m g

    field: g, in m/s^2, which is N/kg
    One mass both feels the field and resists it, so W / m is g whatever the mass (A2.7).
    """
    checked_vector(field, METRE_PER_SECOND_SQUARED, "a field")
    return field * checked_mass(mass)


def checked_mass(mass):
    """`mass`, checked to be a surely positive number of kilograms (A2.2)."""
    require(mass, KILOGRAM, "a mass")
    if mass.lower <= 0.0:  # A2.2
        raise ValueError(f"a mass is surely positive, not {mass!r}")
    return mass


def checked_vector(value, dimension, role):
    """`value`, checked to be a Vector of `dimension`; `role` names it in a refusal."""
    if not isinstance(value, Vector):
        raise TypeError(f"{role} is a vector in {dimension}, not {value!r}")
    if value.dimension != dimension:
        raise DimensionError(f"{role} must be in {dimension}, not {value.dimension}: {value}")
    return value
