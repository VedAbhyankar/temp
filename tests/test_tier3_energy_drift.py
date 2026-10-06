"""Tier 3's trigger to leave: forward Euler does not keep a falling ball's energy.

The spec's own trigger: take off the Euler integrator's mask. A 1 kg ball
dropped from 20 m in Earth's field, stepped at dt = 0.1 s for 100 s, ought to
keep its mechanical energy, kinetic plus potential, at the 196 J it started
with: nothing but its weight acts on it, and its weight's work is exactly what
its potential energy loses. Tier 3 can now measure it after every step, and the
measurement says otherwise: the energy's nominal value climbs by 1/2 m g^2 t dt,
480.2 J over the 100 s, a hundredth of that at dt = 0.001 s. Euler's position
lags the motion it is stepping, by exactly the error it declares; its range
still holds the 196 J, so nothing is wrong that the engine does not admit. But
an integrator that kept the energy itself would not need the admission.

This test asks Tier 3 to keep the energy to a millionth over the 100 s. It
fails with Tier 3's integrator, Tier 0's forward Euler, on that assertion,
and is marked as an expected failure, strictly, for that reason alone: the
lasting record of the drift. The spec gives the cure to Tier 5: a symplectic
integrator, which keeps a bounded energy error over any length of run.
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
