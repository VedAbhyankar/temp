"""Momentum and impulse, worked out from a body's state: p = m v, and the
impulse a force gives over a time, J = F dt, which is the momentum it adds
(T4.1, T4.2). Like Tier 3's energy, momentum is read after a step, and nothing in a step uses it."""

from engine.tier0_kinematics_scalar.quantity import (
    METRE_PER_SECOND,
    SECOND,
    require,
)
from engine.tier1_vectors.telemetry import TELEMETRY
from engine.tier1_vectors.vector import Vector
from engine.tier2_dynamics.closed_form import checked_mass, checked_vector
from engine.tier2_dynamics.particle import Particle
from engine.tier2_dynamics.units import NEWTON
from engine.tier4_momentum.units import NEWTON_SECOND


def of(mass, velocity):
    """p = m v, in kg m/s (T4.1)."""
    checked_vector(velocity, METRE_PER_SECOND, "a velocity")
    return velocity * checked_mass(mass)


def momentum(particle):
    """A body's momentum now (T4.1)."""
    return of(particle.mass, particle.v)


def total_momentum(bodies):
    """The sum of m v over (mass, velocity) pairs: an isolated system's, kept
    by every collision and every pair of forces (T4.3)."""
    bodies = list(bodies)
    if not bodies:
        raise ValueError("a total momentum needs at least one body")
    total = None
    for mass, velocity in bodies:
        p = of(mass, velocity)
        total = p if total is None else total + p
    return total


def impulse(force, duration):
    """J = F dt: what a constant force acting for `duration` adds to a body's
    momentum, in N s = kg m/s (T4.2)."""
    checked_vector(force, NEWTON, "a force")
    require(duration, SECOND, "a duration")
    if duration.lower < 0.0:
        raise ValueError(f"a force acts for a time that is not negative, not {duration!r}")
    return force * duration


def zero(axes):
    """No momentum, on `axes` axes."""
    return Vector(*(0.0 * NEWTON_SECOND for _ in range(axes)))


TELEMETRY.register("momentum", 4, Particle, "its mass times its velocity", momentum)
