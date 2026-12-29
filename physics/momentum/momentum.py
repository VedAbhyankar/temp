"""Momentum and impulse, worked out from a body's state (A4.1, A4.2).

Like Tier 3's energy, momentum is read after a step, and nothing in a step uses it.

Derivation: docs/notes/tier_notes/tier4.md, "Momentum and the newton second" and "Impulse".
"""

TIER = (4, "")  # the tier that introduced this module

from mathematics.core.enforcement import INPUT, decide, enforce
from mathematics.core.quantity import METRE_PER_SECOND, SECOND, Quantity, require
from physics.kinematics.telemetry import TELEMETRY
from mathematics.geometry.vector import Vector
from physics.dynamics.closed_form import POSITIVE, checked_mass, checked_vector
from physics.dynamics.particle import Particle
from mathematics.core.units_dynamics import NEWTON
from mathematics.core.units_momentum import NEWTON_SECOND


def of(mass, velocity, signs=POSITIVE):
    """The momentum of a mass moving at `velocity`, in kg m/s (A4.1).

    p = m v
    """
    checked_vector(velocity, METRE_PER_SECOND, "a velocity", "A4.1")
    return velocity * checked_mass(mass, signs)  # A2.2, as the universe has it


def momentum(particle):
    """A body's momentum now (A4.1)."""
    return of(particle.mass, particle.v, getattr(particle, "signs", POSITIVE))


def total_momentum(bodies, signs=POSITIVE):
    """The total momentum, Σ m v, of `bodies`, an iterable of (mass, velocity) pairs.

    Every collision and every pair of equal and opposite forces keeps it (A4.3).
    """
    bodies = list(bodies)
    enforce("A4.2", bool(bodies),  # an empty sum has no dimension
            "a total momentum needs at least one body", ValueError)  # fmt: skip
    total = None
    for mass, velocity in bodies:
        p = of(mass, velocity, signs)
        total = p if total is None else total + p
    return total


def impulse(force, duration):
    """The momentum a constant force adds to a body over `duration`, in N s = kg m/s (A4.2).

    J = F dt
    """
    checked_vector(force, NEWTON, "a force", "A4.2")
    require(duration, SECOND, "a duration")
    # A4.2: F dt is proven for either sign of dt, so the sign is the law's chosen domain
    enforce("A4.2", decide(duration, ">=", Quantity(0.0, SECOND)),
            f"a force acts for a time that is not negative, not {duration!r}",
            ValueError, lift=INPUT)  # fmt: skip
    return force * duration


def zero(axes):
    """The zero momentum on `axes` axes."""
    return Vector.zero(axes, NEWTON_SECOND)


TELEMETRY.register("momentum", 4, Particle, "its mass times its velocity", momentum)
