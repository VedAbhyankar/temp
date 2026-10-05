"""Tier 1's trigger to leave: the same push, a shopping cart and a car.

Push a 20 kg shopping cart and a 1000 kg car with the same 200 N for 2 s: the
cart reaches 20 m/s, the car 0.4 m/s. Tier 1 can move both: give the cart an
acceleration of 10 m/s^2 and the car one of 0.2 m/s^2, and every number comes
out right. But it has to be told both accelerations. Nothing in it says why
one push moves the cart fifty times faster than the car: kinematics has no
vocabulary for "push" or "heavier". A push is a force, measured in newtons,
kg m/s^2, and Tier 1 knows two dimensions only, length and time; there is no
kilogram to write it in, no mass to divide it by.

This test asks Tier 1 for the push. It fails with Tier 1's vocabulary (a
dimension with a mass in it cannot be made), and it is marked as an expected
failure, strictly, for that reason alone: the record of what Tier 1 cannot do.
Tier 2 answers it in its own vocabulary (F = ma). When the engine's dimensions
gain a mass, this test fails another way (Tier 1's particle takes no push), and
the strict mark makes that a failure to look at, the moment Tier 2 opens.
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
    raises=TypeError,
    reason="Tier 1 has no mass and no force: a push cannot be written, let alone divided by a mass",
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
