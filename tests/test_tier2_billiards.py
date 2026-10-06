"""Tier 2's trigger to leave: two billiard balls on a collision course.

A 0.17 kg ball rolls at 2 m/s along a frictionless table straight at an
identical ball 1 m away, at rest. On a real table the first stops dead at the
contact and the second leaves at 2 m/s. Tier 2 can move each ball under any
force it is given, but nothing in it says what happens where they touch: a
particle has no size, so they never touch; no force arises between them,
since every force comes from outside (T2.8); and there is no momentum to
share and no impulse to share it with. The first ball passes straight through
the second and rolls on at 2 m/s, and the second never moves.

This test asks Tier 2 for the second ball's 2 m/s after the collision. It
fails with Tier 2's vocabulary, on that assertion, and is marked as an expected
failure, strictly, for that reason alone: the lasting record of what Tier 2
cannot do. Collisions, momentum and impulse are Tier 4's and Tier 7's.
"""

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    agrees,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.particle import Particle
from engine.tier2_dynamics.units import KILOGRAM


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="Tier 2 has no contact: the balls pass through each other, and the second never moves",
)
def test_a_ball_rolling_at_2m_per_s_into_an_identical_ball_at_rest_stops_and_sends_it_off_at_2():
    still = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
    cue = Particle(
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(decimal("2", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("0.17", KILOGRAM),
    )
    target = Particle(x=Vector2(decimal("1", METRE), 0.0 * METRE), v=still, mass=cue.mass)
    for _ in range(100):  # one second, the collision half way through it
        for ball in (cue, target):
            ball.step(decimal("0.01", SECOND))

    assert agrees(target.v[0], decimal("2", METRE_PER_SECOND))  # it never moved
    assert agrees(cue.v[0], 0.0 * METRE_PER_SECOND)
