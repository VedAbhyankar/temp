"""Tier 0's trigger to leave: a thrown ball.

A ball thrown at 20 m/s, 45 degrees above the level ground, lands 40.8 m away:
the textbook range v**2 * sin(2*theta) / g. Where is the ball as it flies? Two
numbers at once: how far along the ground, and how high. A Particle1D's
position is one number on one line, so Tier 0 cannot say where the ball is.

Two particles could carry the two motions side by side, one along the ground
at a steady 14.14 m/s and one up and down under -9.8 m/s^2: that is Galileo's
independence of the horizontal and the vertical, and Tier 0 can run it. But
then no one object is the ball: nothing holds its position, nothing can say
how far it is from the thrower, and nothing moves it as one thing.

This test asks Tier 0 for the ball as one object. It fails with Tier 0's
vocabulary (a Particle1D refuses a position that is a pair of lengths), and it
is marked as an expected failure, strictly: the day a tier gives a body a
position of more than one number, Tier 1's Vector, it passes, the strict mark
turns that into a failure, and the mark must be removed deliberately.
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
