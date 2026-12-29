"""A0.50: a body that lands stays where it landed.

A scene of several flights has several landings and a run stops at one. `Scene.rest_when` ends one body's flight at
its watch's event and leaves the others running; the program says it as `rest BODY from WATCH`. These tests run
two plain flights, one in the plane and one on a line, and the program that says the same.
"""

from mathematics.core.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)
from mathematics.geometry.vector import Vector2
from simulation.language import pipeline
from simulation.language.analysis import run as language_run
from simulation.scene import Scene

G = decimal("9.8", METRE_PER_SECOND_SQUARED)
DOWN = Vector2(0.0 * METRE_PER_SECOND_SQUARED, -G)
GROUND = 0.0 * METRE


def _two_flights():
    scene = Scene()
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    low = scene.add_object("Low", x=Vector2(0.0 * METRE, 0.0 * METRE), v=Vector2(decimal("5", METRE_PER_SECOND), decimal("5", METRE_PER_SECOND)), a=DOWN)
    high = scene.add_object("High", x=Vector2(0.0 * METRE, 0.0 * METRE), v=Vector2(decimal("5", METRE_PER_SECOND), decimal("15", METRE_PER_SECOND)), a=DOWN)
    first = scene.watch_position(low.id, GROUND, axis=1)
    last = scene.watch_position(high.id, GROUND, axis=1)
    scene.rest_when(low.id, first)
    scene.stop_when(last)
    return scene, low, high, first, last


def test_a_body_that_lands_stays_at_its_landing_while_the_others_fly_on():
    scene, low, high, first, last = _two_flights()
    scene.run()
    landed = scene.get_object(low.id).particle
    assert all(abs(c.value) == 0.0 for c in landed.v.components)  # no velocity
    assert all(abs(c.value) == 0.0 for c in landed.a.components)  # and no acceleration
    x, y = landed.x.components
    assert x.lower <= 5.0 * (2.0 * 5.0 / 9.8) <= x.upper  # 5 m/s along for 1.0204 s
    assert y.lower <= 0.0 <= y.upper  # the height it landed at holds the ground
    other = scene.get_object(high.id).particle
    assert abs(other.v.components[1].value) > 10.0  # the other body is still moving when the run stops


def test_a_line_rests_at_its_event_and_a_reset_sets_it_flying_again():
    scene = Scene()
    scene.set_step_size(decimal("0.001", SECOND))
    ball = scene.add_object("Ball", x=decimal("4.9", METRE), v=0.0 * METRE_PER_SECOND, a=-G)
    late = scene.add_object("Late", x=decimal("19.6", METRE), v=0.0 * METRE_PER_SECOND, a=-G)
    first = scene.watch_position(ball.id, GROUND)
    last = scene.watch_position(late.id, GROUND)
    scene.rest_when(ball.id, first)
    scene.stop_when(last)
    scene.run()
    resting = scene.get_object(ball.id).particle
    assert resting.v.value == 0.0 and resting.x.lower <= 0.0 <= resting.x.upper
    scene.reset()
    assert scene.get_object(ball.id).particle.x.value == 4.9 and scene.get_object(ball.id).particle.v.value == 0.0
    scene.run()
    assert scene.get_object(ball.id).particle.v.value == 0.0  # it rests again at its event


def test_the_program_says_it_as_rest_from_a_watch():
    text = """scene "Two flights"
axes 2
tier 1
step 0.001 s

body Low
  place (0.0 m, 0.0 m)
  velocity (5.0 m/s, 5.0 m/s)
  acceleration (0.0 m/s^2, -9.8 m/s^2)
body High
  place (0.0 m, 0.0 m)
  velocity (5.0 m/s, 15.0 m/s)
  acceleration (0.0 m/s^2, -9.8 m/s^2)

watch w1: Low.y reaches 0.0 m
watch w2: High.y reaches 0.0 m

rest Low from w1

stop when w2
"""
    checked = pipeline.check(text, file="two.scene")
    assert not checked.errors, checked.errors[0].message
    made = language_run.run(checked.form)
    assert made.stopped
    low, high = made.scene.objects()
    assert all(c.value == 0.0 for c in low.particle.v.components)
    assert abs(high.particle.v.components[1].value) > 10.0
