"""The bends Stop 1 opened (A1.13: velocities add): the refusals that keep our universe's rule."""

import pytest

from mathematics.quantity import METRE, METRE_PER_SECOND, METRE_PER_SECOND_SQUARED, SECOND, decimal
from mathematics.vector import Vector, Vector2
from physics.relativity.special.lorentz import FasterThanLightError
from simulation import readings
from simulation.scene import Scene


def _two_ships(speed):
    scene = Scene()
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    zero = 0.0 * METRE_PER_SECOND
    a = scene.add_object("A", x=Vector.zero(2, METRE), v=Vector2(decimal(speed, METRE_PER_SECOND), zero),
                         a=Vector.zero(2, METRE_PER_SECOND_SQUARED))  # fmt: skip
    b = scene.add_object("B", x=Vector2(decimal("500", METRE), decimal("30", METRE)),
                         v=Vector2(-decimal(speed, METRE_PER_SECOND), zero),
                         a=Vector.zero(2, METRE_PER_SECOND_SQUARED))  # fmt: skip
    return scene, a, b


def test_in_our_universe_velocities_subtract_with_no_limit_on_the_result():
    scene, a, b = _two_ships("60")
    assert readings.relative(scene, a.id, b.id)["speed"]["value"] == pytest.approx(120.0)
    assert scene.bends() == {}


def test_a_limiting_speed_that_may_be_zero_or_negative_is_refused_by_the_bend():
    scene, _, _ = _two_ships("60")
    for text in ("-1", "-100"):
        with pytest.raises(ValueError, match="A1.13"):
            scene.bend("A1.13", decimal(text, METRE_PER_SECOND))


def test_under_a_limit_two_velocities_add_to_less_and_a_speed_at_the_limit_is_refused():
    scene, a, b = _two_ships("60")
    scene.bend("A1.13", decimal("100", METRE_PER_SECOND))
    assert readings.relative(scene, a.id, b.id)["speed"]["value"] == pytest.approx(120 / 1.36)
    scene.unbend("A1.13")  # the limiting speed 0 m/s is ours: Galileo's subtraction again
    assert readings.relative(scene, a.id, b.id)["speed"]["value"] == pytest.approx(120.0)
    scene.bend("A1.13", decimal("50", METRE_PER_SECOND))  # the ships move at 60: faster than this universe allows
    with pytest.raises(FasterThanLightError, match="reaches the speed of light"):
        readings.relative(scene, a.id, b.id)
