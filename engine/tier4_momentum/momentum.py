"""Momentum and impulse, worked out from a body's state (A4.1, A4.2).

Like Tier 3's energy, momentum is read after a step, and nothing in a step uses it.

Derivation: docs/tier_notes/tier4.md, "Momentum and the newton second" and "Impulse".
"""

from engine.tier0_kinematics_scalar.quantity import (
    METRE_PER_SECOND,
    SECOND,
    require,
)
from engine.tier1_vectors.telemetry import TELEMETRY
from engine.tier1_vectors.vector import Vector
from engine.tier2_dynamics.closed_form import POSITIVE, checked_mass, checked_vector
from engine.tier2_dynamics.particle import Particle
from engine.tier2_dynamics.units import NEWTON
from engine.tier4_momentum.units import NEWTON_SECOND


def of(mass, velocity, signs=POSITIVE):
    """The momentum of a mass moving at `velocity`, in kg m/s (A4.1).

    p = m v
    """
    checked_vector(velocity, METRE_PER_SECOND, "a velocity")
    return velocity * checked_mass(mass, signs)  # A2.2, as the universe has it


def momentum(particle):
    """A body's momentum now (A4.1)."""
    return of(particle.mass, particle.v, getattr(particle, "signs", POSITIVE))


def total_momentum(bodies, field=None, signs=POSITIVE):
    """The total momentum, Σ m v + P_field, of `bodies`, an iterable of (mass, velocity)
    pairs, each mass checked against `signs`, the universe's (A2.2), and of the field between
    them, `field`, a momentum vector or None (A4.3).

    Every collision and every pair of equal and opposite forces keeps Σ m v. Since Tier 11c
    the pushes between moving charges need not pair: the field between them holds momentum,
    eps0 times the integral of E x B, and what it gives the bodies it loses, so an isolated
    system keeps the sum with the field's share counted. None is the field of bodies that act
    on each other at once, which holds no momentum.
    """
    bodies = list(bodies)
    if not bodies:
        raise ValueError("a total momentum needs at least one body")
    total = None
    for mass, velocity in bodies:
        p = of(mass, velocity, signs)
        total = p if total is None else total + p
    if field is None:
        return total
    checked_vector(field, NEWTON_SECOND, "a field's momentum")  # A4.3: the field's share
    if field.axes != total.axes:  # A4.3: one space for the bodies and the field
        raise ValueError(f"the field's momentum has {field.axes} axes, the bodies' {total.axes}")
    return total + field


def impulse(force, duration):
    """The momentum a constant force adds to a body over `duration`, in N s = kg m/s (A4.2).

    J = F dt
    """
    checked_vector(force, NEWTON, "a force")
    require(duration, SECOND, "a duration")
    if duration.lower < 0.0:
        raise ValueError(f"a force acts for a time that is not negative, not {duration!r}")
    return force * duration


def zero(axes):
    """The zero momentum on `axes` axes."""
    return Vector.zero(axes, NEWTON_SECOND)


TELEMETRY.register("momentum", 4, Particle, "its mass times its velocity", momentum)
