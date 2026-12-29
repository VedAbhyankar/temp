"""Rotation in a plane in closed form, the rotational twin of Tier 0's calculator (A6.3, A6.4).

It holds the torque of a force, the angular acceleration it gives, the parallel-axis
theorem, and the turning under a constant torque.

Derivation: docs/notes/tier_notes/tier6.md, "The moment of inertia" and the section after.
"""

TIER = (6, "")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, METRE, SECOND, require
from physics.dynamics.closed_form import POSITIVE, checked_mass, checked_vector
from mathematics.core.units_dynamics import NEWTON
from mathematics.core.units_rotation import (
    KILOGRAM_METRE_SQUARED,
    NEWTON_METRE,
    RADIAN_PER_SECOND,
    RADIAN_PER_SECOND_SQUARED,
)


def torque(offset, force):
    """The turning effect of `force` applied at `offset` from a point, in N m (A6.3).

    τ = r × F, with r the offset, positive counterclockwise
    """
    checked_vector(offset, METRE, "an offset")
    checked_vector(force, NEWTON, "a force")
    return offset.cross(force)


def angular_acceleration(tau, inertia):
    """The angular acceleration a torque gives a moment of inertia (A6.4).

    α = τ / I
    """
    require(tau, NEWTON_METRE, "a torque")
    return tau / checked_inertia(inertia)


def checked_inertia(inertia):
    """`inertia`, checked to be a surely positive number of kg m^2."""
    require(inertia, KILOGRAM_METRE_SQUARED, "a moment of inertia")
    if inertia.lower <= 0.0:
        raise ValueError(f"a moment of inertia is surely positive, not {inertia!r}")
    return inertia


def parallel_axis(inertia_about_centre, mass, distance, signs=POSITIVE):
    """The moment of inertia about an axis parallel to one through the centre of mass (A6.2).

        I_d = I + m d²

    distance: d, between the two axes
    """
    require(distance, METRE, "a distance between axes")
    mass = checked_mass(mass, signs)  # A2.2, as the universe has it
    return checked_inertia(inertia_about_centre) + mass * distance * distance


def orientation_at(theta0, omega0, alpha, t):
    """The orientation at time t under a constant torque (A6.4).

    θ(t) = θ0 + ω0 t + ½ α t²
    """
    require(theta0, DIMENSIONLESS, "an angle")
    require(omega0, RADIAN_PER_SECOND, "an angular velocity")
    require(alpha, RADIAN_PER_SECOND_SQUARED, "an angular acceleration")
    require(t, SECOND, "a time")
    return theta0 + omega0 * t + alpha * t * t * 0.5


def angular_velocity_at(omega0, alpha, t):
    """The angular velocity at time t under a constant torque (A6.4).

    ω(t) = ω0 + α t
    """
    require(omega0, RADIAN_PER_SECOND, "an angular velocity")
    require(alpha, RADIAN_PER_SECOND_SQUARED, "an angular acceleration")
    return omega0 + alpha * t
