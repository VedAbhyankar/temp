"""Tier 0's top of a throw: a watch on a reading's extremum (the Tier 0 re-opening of D26, B6).

A ball thrown up at 20 m/s on the Earth's surface pull, a = -g_R, reaches its highest point at
t = v0 / g_R (2.04 s) and at the height v0^2 / (2 g_R) (20.39 m). Its acceleration is given
outright (A0.14) and holds through each step (A0.15), so the step's quadratic places the vertex
at t = t0 - v0/a, inside the step that holds it. The event's window is the stretch of time the
vertex surely lies in, from the ranges of v0 and a; its value is the hull of the reading over
that window. The velocity's extremum lies at the step's end where the acceleration changes sign.

Each number is read from the scene and checked against the closed form.
"""

import pytest

from mathematics.core.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    agrees,
    decimal,
)
from physics.kinematics import line_closed_form as closed_form
from simulation.scene import Scene
from simulation.mechanics.uniform_field import surface_pull

THROW_SPEED = decimal("20", METRE_PER_SECOND)
AT_REST = 0.0 * METRE_PER_SECOND
GROUND = 0.0 * METRE


def test_a_ball_thrown_up_at_20_m_per_s_tops_out_inside_a_step_at_its_closed_form_moment():
    g = surface_pull("earth")
    scene = Scene()
    ball = scene.add_object("ball", GROUND, THROW_SPEED, -g)
    top = scene.watch_extremum(ball.id, "position", None, "max")
    scene.stop_at_time(decimal("3", SECOND))
    scene.run()
    [event] = scene.occurrences(top)
    moment = closed_form.time_at_velocity(THROW_SPEED, -g, AT_REST)  # v0 / g_R
    height = closed_form.position_at(GROUND, THROW_SPEED, -g, moment)  # v0^2 / (2 g_R)
    assert agrees(event.window, moment)  # A0.15: the vertex of the step's quadratic, t0 - v0/a
    assert agrees(event.value, height)
    dt = scene.step_size.value
    assert event.noticed.value - dt < event.window.value <= event.noticed.value  # inside a step
    assert event.window.radius < dt / 100.0  # the window is the vertex's own range, far below a step


def test_a_ball_thrown_down_reaches_its_lowest_point_and_no_maximum_is_noticed():
    g = surface_pull("earth")
    scene = Scene()
    ball = scene.add_object("ball", GROUND, -THROW_SPEED, g)  # the vertex opens up: a minimum
    bottom = scene.watch_extremum(ball.id, "position", None, "min")
    top = scene.watch_extremum(ball.id, "position", None, "max")
    scene.stop_at_time(decimal("3", SECOND))
    scene.run()
    [event] = scene.occurrences(bottom)
    moment = closed_form.time_at_velocity(-THROW_SPEED, g, AT_REST)  # -v0 / g_R, as v0 < 0
    depth = closed_form.position_at(GROUND, -THROW_SPEED, g, moment)  # -v0^2 / (2 g_R)
    assert agrees(event.window, moment)  # A0.15: the vertex of the step's quadratic, t0 - v0/a
    assert agrees(event.value, depth)
    assert scene.occurrences(top) == []  # a vertex of the other kind is not the watch's event


def test_a_cart_whose_acceleration_turns_negative_at_1_s_peaks_in_velocity_there():
    scene = Scene()
    cart = scene.add_object("cart", GROUND, AT_REST, decimal("1", METRE_PER_SECOND_SQUARED))
    scene.schedule_acceleration(
        cart.id, decimal("1", SECOND), decimal("-2", METRE_PER_SECOND_SQUARED)
    )  # a change of -2 m/s^2 at 1 s: the acceleration is -1 m/s^2 from then on
    peak = scene.watch_extremum(cart.id, "velocity", None, "max")
    scene.stop_at_time(decimal("1.5", SECOND))
    scene.run()
    [event] = scene.occurrences(peak)
    assert agrees(event.window, decimal("1", SECOND))  # A0.15: a changes sign at a step's end
    assert agrees(event.value, decimal("1", METRE_PER_SECOND))  # v(1 s) = 1 m/s, the closed form
    assert event.validated is None  # a velocity's extremum has no moment of the calculator


def test_a_reading_or_an_extremum_that_is_not_named_is_refused():
    scene = Scene()
    ball = scene.add_object("ball", GROUND, THROW_SPEED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
    with pytest.raises(ValueError, match="reading"):
        scene.watch_extremum(ball.id, "acceleration", None, "max")
    with pytest.raises(ValueError, match="max"):
        scene.watch_extremum(ball.id, "position", None, "top")
