"""Work, energy and power, worked out from a body's state: diagnostics that read
a particle after a step and leave it as it was (A3.5). Nothing here is called by a
step; energy checks the motion, it does not drive it.

The free functions the spec names take a particle: kinetic_energy,
gravitational_pe and total_mechanical_energy. Beneath them, kinetic and
potential take the plain quantities, so a recorded state can be read the same
way.
"""

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
)
from engine.tier2_dynamics.closed_form import checked_mass, checked_vector
from engine.tier2_dynamics.units import NEWTON


def work(force, displacement):
    """The work a constant force does over a displacement: F . d, in joules (A3.2)."""
    checked_vector(force, NEWTON, "a force")
    checked_vector(displacement, METRE, "a displacement")
    return force.dot(displacement)


def power(force, velocity):
    """The rate a force does work on a body moving at `velocity`: F . v, in watts (A3.6)."""
    checked_vector(force, NEWTON, "a force")
    checked_vector(velocity, METRE_PER_SECOND, "a velocity")
    return force.dot(velocity)


def kinetic(mass, velocity):
    """1/2 m v . v, in joules (A3.3)."""
    checked_vector(velocity, METRE_PER_SECOND, "a velocity")
    return 0.5 * checked_mass(mass) * velocity.dot(velocity)


def potential(mass, field, position, reference):
    """A mass's potential energy in a uniform field g: -m g . (x - x_ref), zero at
    the reference point; for g pointing down it is m |g| h, h the height above the
    reference (A3.4)."""
    checked_vector(field, METRE_PER_SECOND_SQUARED, "a field")
    checked_vector(position, METRE, "a position")
    checked_vector(reference, METRE, "a reference position")
    return -(checked_mass(mass) * field.dot(position - reference))


def kinetic_energy(particle):
    """A body's kinetic energy now (A3.3)."""
    return kinetic(particle.mass, particle.v)


def gravitational_pe(particle, field, reference):
    """A body's potential energy in a uniform field, zero at `reference` (A3.4)."""
    return potential(particle.mass, field, particle.x, reference)


def total_mechanical_energy(particle, field, reference):
    """Kinetic plus potential: in the exact motion under the field alone it never
    changes; computed after a step, it checks the step (A3.5)."""
    return kinetic_energy(particle) + gravitational_pe(particle, field, reference)


def _register():
    """Telemetry grows (A1.12): a body with a mass now reports its kinetic energy."""
    from engine.tier1_vectors.telemetry import TELEMETRY
    from engine.tier2_dynamics.particle import Particle

    TELEMETRY.register(
        "kinetic energy", 3, Particle, "the work it would take to bring it to rest", kinetic_energy
    )


_register()
