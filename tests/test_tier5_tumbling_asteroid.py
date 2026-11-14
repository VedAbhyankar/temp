"""Tier 5's trigger to leave: an asteroid tumbling as it falls.

An elongated asteroid, two 1e9 kg lumps joined 100 m apart, drifts past a
planet, turning end over end once a minute. Gravitation pulls each lump a
little differently, so the asteroid's spin changes: a torque, about its centre,
from the difference of the pulls. Tier 5 can pull bodies on one another and
step them by real integrators, but its bodies are points: none has an
orientation, a spin, or a moment of inertia, so a tumbling body cannot be
written, let alone its spin changed by a torque. Gravitation and the N-body
solver know where a body is, and nothing of which way it faces.

This test asks Tier 5 for the asteroid's spin. It fails with Tier 5's
vocabulary, a body having no angular velocity to read, and is marked as an
expected failure, strictly, for that reason alone: the lasting record of what
Tier 5 cannot do. Rotation and rigid bodies are Tier 6's.
"""

import pytest

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, decimal
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.particle import Particle
from engine.tier2_dynamics.units import KILOGRAM


@pytest.mark.xfail(
    strict=True,
    raises=AttributeError,
    reason="Tier 5's bodies are points: no orientation, no spin, no moment of inertia",
)
def test_an_elongated_asteroid_passing_a_planet_has_its_spin_changed_by_the_pull():
    asteroid = Particle(
        x=Vector2(decimal("1e7", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, decimal("3000", METRE_PER_SECOND)),
        mass=decimal("2e9", KILOGRAM),
    )
    assert asteroid.angular_velocity is not None  # it has none to read
