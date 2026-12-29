"""Work, energy and power, worked out from a body's state after a step.

They are diagnostics. They read a particle and leave it as it was, and no step calls them
(A3.5). The spec's kinetic_energy, gravitational_pe and total_mechanical_energy take a
particle. Beneath them, kinetic and potential take plain quantities, so a recorded state
is read the same way.

Derivation: docs/notes/tier_notes/tier3.md, "The formulas".
"""

TIER = (3, "")  # the tier that introduced this module

from mathematics.core.quantity import METRE, METRE_PER_SECOND, METRE_PER_SECOND_SQUARED
from mathematics.geometry.vector import _square
from physics.dynamics.closed_form import POSITIVE, checked_mass, checked_vector
from mathematics.core.units_dynamics import NEWTON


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


def kinetic(mass, velocity, signs=POSITIVE, norm=None):
    """The kinetic energy of a mass moving at `velocity`, in joules (A3.3).

    K = ½ m |v|² = ½ m Σ v_i²

    Each component is squared by Tier 1's _square (A1.3), whose range is that of the square
    of a value within its range, so no range of a square falls below zero, and a sum of
    squares is at least zero (docs/notes/rigor/archive/tier2_4_audit.md, section 4.7). The mass enters
    once, as ½ m, and each component once, so for a positive mass K's range is the exact
    one and for a negative mass (A2.2 bent) the product with m keeps the bound.

    norm: the norm |v| is measured by, a Tier 1 Metric; None is Euclid's, our universe's
    (A1.26), whose square is the sum of the squares of the components, taken without a root.
    A scene that bends A1.26 passes its own norm, and K is ½ m times that length squared,
    the length's square taken by _square.
    """
    checked_vector(velocity, METRE_PER_SECOND, "a velocity")
    mass = checked_mass(mass, signs)  # A2.2, as bent
    if norm is None or norm.name == "euclidean":  # A1.26: Euclid's norm, the dot product's
        total = _square(velocity[0])
        for axis in range(1, velocity.axes):
            total = total + _square(velocity[axis])
        return 0.5 * mass * total
    size = norm.length(velocity)  # A1.26 bent: the length by the universe's norm
    return 0.5 * mass * _square(size)


def potential(mass, field, position, reference, signs=POSITIVE):
    """A mass's potential energy in a uniform field, zero at `reference` (A3.4).

        U = -m g · (x - x_ref)

    With g pointing down it is m |g| h, for a height h above the reference.
    """
    checked_vector(field, METRE_PER_SECOND_SQUARED, "a field")
    checked_vector(position, METRE, "a position")
    checked_vector(reference, METRE, "a reference position")
    return -(checked_mass(mass, signs) * field.dot(position - reference))  # A2.2, as bent


def kinetic_energy(particle):
    """A body's kinetic energy now (A3.3)."""
    return kinetic(particle.mass, particle.v, getattr(particle, "signs", POSITIVE))


def gravitational_pe(particle, field, reference):
    """A body's potential energy in a uniform field, zero at `reference` (A3.4)."""
    signs = getattr(particle, "signs", POSITIVE)  # A2.2, as its universe has it
    return potential(particle.mass, field, particle.x, reference, signs)


def total_mechanical_energy(particle, field, reference):
    """A body's mechanical energy, worked out after a step to check it (A3.5).

        E = K + U

    In the exact motion under the field alone, E is constant.
    """
    return kinetic_energy(particle) + gravitational_pe(particle, field, reference)


def _register():
    """Add the kinetic energy to the readings of a body with a mass (A1.12)."""
    from physics.kinematics.telemetry import TELEMETRY
    from physics.dynamics.particle import Particle

    TELEMETRY.register(
        "kinetic energy", 3, Particle, "the work it would take to bring it to rest", kinetic_energy
    )


_register()
