"""Tier 4's trigger to leave: two discs colliding off centre.

A 0.17 kg billiard ball of radius 0.0285 m strikes an identical ball at rest a glancing
blow, their centres 0.03 m apart across the line of motion. The cloth's grip at the
contact sets the struck ball spinning, at a rate fixed by how its mass is spread about
its centre. Tier 4's bodies are points, with no orientation, angular velocity or moment
of inertia (A4.4, A4.5). The test asks for the struck ball's spin and is a strict expected
failure, the lasting record of what Tier 4 cannot do. Rotation is Tier 6's.
"""

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    agrees,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.particle import Particle
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier4_momentum import collisions


@pytest.mark.xfail(
    strict=True,
    raises=AttributeError,
    reason="Tier 4's bodies are points: no orientation, no angular velocity, nothing spins",
)
def test_a_glancing_blow_between_two_billiard_balls_sets_the_struck_one_spinning():
    def ball(x, y, vx):
        return Particle(
            x=Vector2(decimal(x, METRE), decimal(y, METRE)),
            v=Vector2(decimal(vx, METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
            mass=decimal("0.17", KILOGRAM),
        )

    cue, target = ball("0", "0", "2"), ball("0.048", "0.03", "0")
    v_cue, v_target = collisions.elastic(cue.mass, cue.x, cue.v, target.mass, target.x, target.v)
    target.v = v_target
    assert agrees(target.angular_velocity, target.angular_velocity)  # it has none to read
