"""Work, energy and power, worked out from a body's state after a step.

They are diagnostics. They read a particle and leave it as it was, and no step calls them
(A3.5). The spec's kinetic_energy, gravitational_pe and total_mechanical_energy take a
particle. Beneath them, kinetic and potential take plain quantities, so a recorded state
is read the same way.

Derivation: docs/tier_notes/tier3.md, "The formulas".
"""

from engine.tier0_kinematics_scalar.quantity import (
    DimensionError,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
)
from engine.tier2_dynamics.closed_form import POSITIVE, checked_mass, checked_vector
from engine.tier2_dynamics.units import NEWTON


def work(force, displacement):
    """The work a constant force does over a displacement, in joules (A3.2).

    W = F · d
    """
    checked_vector(force, NEWTON, "a force")
    checked_vector(displacement, METRE, "a displacement")
    return force.dot(displacement)


def power(force, velocity):
    """The rate a force does work on a body moving at `velocity`, in watts (A3.6).

    P = F · v
    """
    checked_vector(force, NEWTON, "a force")
    checked_vector(velocity, METRE_PER_SECOND, "a velocity")
    return force.dot(velocity)


def kinetic(mass, velocity, signs=POSITIVE):
    """The kinetic energy of a mass moving at `velocity`, in joules (A3.3).

    K = ½ m v · v
    """
    checked_vector(velocity, METRE_PER_SECOND, "a velocity")
    return 0.5 * checked_mass(mass, signs) * velocity.dot(velocity)  # A2.2, as bent


def potential(mass, field, position, reference):
    """A mass's potential energy in a uniform field, zero at `reference` (A3.4).

        U = -m g · (x - x_ref)

    With g pointing down it is m |g| h, for a height h above the reference.
    """
    checked_vector(field, METRE_PER_SECOND_SQUARED, "a field")
    checked_vector(position, METRE, "a position")
    checked_vector(reference, METRE, "a reference position")
    return -(checked_mass(mass) * field.dot(position - reference))


def kinetic_energy(particle):
    """A body's kinetic energy now (A3.3)."""
    return kinetic(particle.mass, particle.v, getattr(particle, "signs", POSITIVE))


def gravitational_pe(particle, field, reference):
    """A body's potential energy in a uniform field, zero at `reference` (A3.4)."""
    return potential(particle.mass, field, particle.x, reference)


def total_mechanical_energy(particle, field, reference):
    """A body's mechanical energy, worked out after a step to check it (A3.5).

        E = K + U

    In the exact motion under the field alone, E is constant.
    """
    return kinetic_energy(particle) + gravitational_pe(particle, field, reference)


def energy_counting_field(bodies, field, radiated):
    """The energy of bodies and the field between them, with what the field has carried out
    of the region, all in one unit (A3.5):

        E = E_bodies + U_field + E_radiated

    For bodies that act on each other at once through a potential, U_field is zero and E is
    Tier 3's mechanical energy. Since Tier 11c a field holds energy of its own, eps0 (E^2 +
    c^2 B^2) / 2 in each cubic metre, and carries it away at the rate of Poynting's vector:
    the bodies' energy alone is then not kept, this sum is. Each term may be a change since
    a start, and then an isolated system's sum is zero. `radiated` is energy that has left
    the region for good, so it is refused where it is surely negative."""
    for name, term in (("the field's", field), ("the radiated", radiated)):
        if term.dimension != bodies.dimension:  # A3.5: one ledger, one unit
            raise DimensionError(
                f"{name} energy must be in {bodies.dimension}, as the bodies' is, not "
                f"{term.dimension} (A3.5)"
            )
    if radiated.upper < 0.0:  # A3.5: energy that left the region does not return
        raise ValueError(f"the energy radiated is surely not negative, not {radiated!r} (A3.5)")
    return bodies + field + radiated


def _register():
    """Add the kinetic energy to the readings of a body with a mass (A1.12)."""
    from engine.tier1_vectors.telemetry import TELEMETRY
    from engine.tier2_dynamics.particle import Particle

    TELEMETRY.register(
        "kinetic energy", 3, Particle, "the work it would take to bring it to rest", kinetic_energy
    )


_register()
