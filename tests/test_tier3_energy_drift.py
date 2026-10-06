"""Tier 3's trigger to leave: forward Euler does not keep a falling ball's energy.

A 1 kg ball dropped from 20 m, stepped at dt = 0.1 s for 100 s, ought to keep the 196 J
it started with, since only its weight acts. Its energy's nominal value climbs by
½ m g² t dt, 480.2 J over the 100 s, and a hundredth of that at dt = 0.001 s. Euler's
range still holds the 196 J, so the engine admits the drift. The test asks for the
energy to a millionth and is a strict expected failure, the lasting record of the drift.
The spec gives the cure to Tier 5: a symplectic integrator, whose energy error stays
bounded over any length of run.
"""

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics import closed_form
from engine.tier2_dynamics.particle import Particle
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier3_energy import energy

EARTH = Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
GROUND = Vector2(0.0 * METRE, 0.0 * METRE)


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="forward Euler's energy climbs by 1/2 m g^2 t dt: 480.2 J of 196 J over 100 s",
)
def test_a_ball_falling_for_100s_at_dt_0_1s_keeps_its_mechanical_energy_to_a_millionth():
    ball = Particle(
        x=Vector2(0.0 * METRE, decimal("20", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    start = energy.total_mechanical_energy(ball, EARTH, GROUND)
    for _ in range(1000):
        ball.apply_force(closed_form.weight(ball.mass, EARTH))
        ball.step(decimal("0.1", SECOND))
    now = energy.total_mechanical_energy(ball, EARTH, GROUND)

    assert abs(now.value - start.value) <= 1e-6 * start.value
