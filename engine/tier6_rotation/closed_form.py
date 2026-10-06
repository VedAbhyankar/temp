"""Rotation in a plane in closed form (A6.3, A6.4): the torque of a force, the
angular acceleration it gives, the parallel-axis theorem, and the motion of a
body turning under a constant torque, the rotational twin of Tier 0's
x = x0 + v0 t + 1/2 a t^2."""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, SECOND, require
from engine.tier1_vectors.vector import Vector
from engine.tier2_dynamics.closed_form import checked_mass
from engine.tier2_dynamics.units import NEWTON
from engine.tier0_kinematics_scalar.quantity import METRE
from engine.tier6_rotation.units import (
    KILOGRAM_METRE_SQUARED,
    NEWTON_METRE,
    RADIAN_PER_SECOND,
    RADIAN_PER_SECOND_SQUARED,
)


def torque(offset, force):
    """tau = r x F, in N m: the force's turning effect about the point the offset
    `r` is measured from, positive counterclockwise (A6.3)."""
    if not (isinstance(offset, Vector) and isinstance(force, Vector)):
        raise TypeError("a torque is a position vector crossed with a force vector")
    require(offset[0], METRE, "an offset")
    require(force[0], NEWTON, "a force")
    return offset.cross(force)


def angular_acceleration(tau, inertia):
    """alpha = tau / I (A6.4)."""
    require(tau, NEWTON_METRE, "a torque")
    return tau / checked_inertia(inertia)


def checked_inertia(inertia):
    require(inertia, KILOGRAM_METRE_SQUARED, "a moment of inertia")
    if inertia.lower <= 0.0:
        raise ValueError(f"a moment of inertia is surely positive, not {inertia!r}")
    return inertia


def parallel_axis(inertia_about_centre, mass, distance):
    """The moment of inertia about an axis `distance` from the centre of mass,
    parallel to it: I + m d^2 (A6.2)."""
    require(distance, METRE, "a distance between axes")
    return checked_inertia(inertia_about_centre) + checked_mass(mass) * distance * distance


def orientation_at(theta0, omega0, alpha, t):
    """theta(t) = theta0 + omega0 t + 1/2 alpha t^2, under a constant torque (A6.4)."""
    require(theta0, DIMENSIONLESS, "an angle")
    require(omega0, RADIAN_PER_SECOND, "an angular velocity")
    require(alpha, RADIAN_PER_SECOND_SQUARED, "an angular acceleration")
    require(t, SECOND, "a time")
    return theta0 + omega0 * t + alpha * t * t * 0.5


def angular_velocity_at(omega0, alpha, t):
    """omega(t) = omega0 + alpha t, under a constant torque (A6.4)."""
    require(omega0, RADIAN_PER_SECOND, "an angular velocity")
    require(alpha, RADIAN_PER_SECOND_SQUARED, "an angular acceleration")
    return omega0 + alpha * t
