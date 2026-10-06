"""Tier 0's trigger to leave: a thrown ball.

A ball thrown at 20 m/s, 45 degrees above level ground, lands 40.8 m away. Where is it
as it flies? It has two numbers at once, how far along and how high, and a Particle1D's
position is one number. Two particles could carry the two motions side by side, but then
no one object would be the ball.

The test asks Tier 0 for the ball as one object, and a Particle1D refuses a position
that is a pair of lengths. The test is a strict expected failure, the lasting record of
what Tier 0 cannot do. Tier 1 answers it in tests/test_tier1_projectile.py.
"""

import math

import pytest

from engine.tier0_kinematics_scalar import Particle1D
from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    agrees,
    decimal,
    quoted,
)


@pytest.mark.xfail(
    strict=True,
    raises=TypeError,
    reason="Tier 0's position is one number on one line: a thrown ball needs two at once",
)
def test_a_ball_thrown_at_20m_per_s_45_degrees_up_lands_40_8m_away():
    speed, angle = decimal("20", METRE_PER_SECOND), math.radians(45)
    ball = Particle1D(
        x=(0.0 * METRE, 0.0 * METRE),  # along the ground, and up
        v=(speed * math.cos(angle), speed * math.sin(angle)),
        a=(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED)),
    )
    dt = decimal("0.001", SECOND)
    for _ in range(5000):
        ball.step(dt)
        along, up = ball.x
        if up < 0.0 * METRE:
            break
    assert agrees(along, quoted("40.8", METRE))
