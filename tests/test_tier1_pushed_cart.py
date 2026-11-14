"""Tier 1's trigger to leave: the same push, a shopping cart and a car.

Push a 20 kg cart and a 1000 kg car with the same 200 N for 2 s: the cart reaches
20 m/s, the car 0.4 m/s. Tier 1 moves both once it is told their accelerations, and
nothing in it says why one push moves the cart fifty times faster. The test asks
Tier 1's particle to take a push, and it has no apply_force and no mass. The test is
a strict expected failure, the lasting record of what Tier 1 cannot do. Tier 2
answers it with F = ma (tests/test_tier2_dynamics.py).
"""

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    Dimension,
    agrees,
    decimal,
)
from engine.tier1_vectors.particle import Particle
from engine.tier1_vectors.vector import Vector2


@pytest.mark.xfail(
    strict=True,
    raises=AttributeError,
    reason="Tier 1's particle takes no push: it has no apply_force and no mass to divide by",
)
def test_the_same_200N_push_for_2s_speeds_a_20kg_cart_to_20m_per_s_and_a_1000kg_car_to_0_4():
    newton = Dimension(mass=1, length=1, time=-2)  # kg m/s^2
    kilogram = Dimension(mass=1)
    push = Vector2(decimal("200", newton), 0.0 * newton)
    still = Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED)
    at_rest = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
    cart = Particle(x=Vector2(0.0 * METRE, 0.0 * METRE), v=at_rest, a=still)
    car = Particle(x=Vector2(0.0 * METRE, 0.0 * METRE), v=at_rest, a=still)
    for body, mass in ((cart, decimal("20", kilogram)), (car, decimal("1000", kilogram))):
        for _ in range(200):
            body.apply_force(push, mass)
            body.step(decimal("0.01", SECOND))
    assert agrees(cart.v[0], 20.0 * METRE_PER_SECOND)
    assert agrees(car.v[0], decimal("0.4", METRE_PER_SECOND))
