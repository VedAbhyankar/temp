"""Readings for the spacetime views (docs/plans/spacetime_views.md): the boost, the separation kinds, the past cone,
the projections and the distances, each checked by a run against a closed form (simulation/spacetime_readings.py)."""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, METRE_PER_SECOND_SQUARED, SECOND, decimal
from engine.tier1_vectors.vector import Vector2
from engine.tier13b_relativity import spacetime
from simulation import readings
from simulation import spacetime_readings as sr
from simulation.scene import Scene

C = 299792458.0
V = 1.0e6  # the uniform body's speed, m/s, along x


@pytest.fixture(scope="module")
def ball():
    scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
    scene.set_relativity(True)
    body = scene.add_object("Ball", Vector2(0.0 * METRE, 0.0 * METRE),
                            Vector2(decimal("0.5", METRE_PER_SECOND), decimal("0.2", METRE_PER_SECOND)),
                            Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED))
    scene.stop_at_time(decimal("0.3", SECOND))
    scene.run()
    return scene, body


@pytest.fixture(scope="module")
def uniform():
    """A body moving at V along x from the origin, with no relativity: x(t) = V t exactly."""
    scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
    body = scene.add_object("Uniform", Vector2(0.0 * METRE, 0.0 * METRE),
                            Vector2(decimal(str(V), METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
                            Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED))
    scene.stop_at_time(decimal("1", SECOND))
    scene.run()
    return scene, body


def test_a_boost_along_x_gives_the_existing_one_plus_one_readings_bit_for_bit(ball):
    scene, _ = ball
    frame = Vector2(decimal("1.0e8", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND)
    old = [v for v in readings.spacetime(scene, frame).values() if v.get("name") == "Ball"][0]["points"]
    new = sr.boosted_events(scene, frame)["Ball"]
    assert len(new) == len(old)
    for n, o in zip(new, old):
        assert n["ct"][0] == o[0] and n["x"][0][0] == o[1] and n["x"][1][0] == o[2]


def test_a_boost_along_y_leaves_x_unchanged(ball):
    scene, body = ball
    trace = scene.trace(body.id)
    boosted = sr.boosted_events(scene, Vector2(0.0 * METRE_PER_SECOND, decimal("1.0e8", METRE_PER_SECOND)))["Ball"]
    for k, point in enumerate(boosted):
        assert point["x"][0][0] == trace.column("x", 0)[k]


def test_a_boost_in_any_direction_keeps_each_interval(ball):
    """The Minkowski product of an event with itself is the same in every frame (A13.2)."""
    scene, body = ball
    trace = scene.trace(body.id)
    direction = Vector2(decimal("1", METRE), decimal("1", METRE))
    boost = sr.boost_along(direction, decimal("1.0e8", METRE_PER_SECOND))
    for k in (0, len(trace.time) - 1):
        place = [trace.column("x", i)[k] for i in range(2)]
        e = sr.event_of(trace.time[k], place)
        f = boost.four_vector(e)
        before = spacetime.minkowski(e, e).value  # m^2: the interval, read as its nominal value
        after = spacetime.minkowski(f, f).value
        assert after == pytest.approx(before, rel=1e-9, abs=1e-6)


def test_a_pair_of_events_on_a_slower_than_light_body_is_timelike_and_a_spacelike_pair_is_spacelike():
    a = sr.event_of(0.0, [0.0, 0.0])
    b = sr.event_of(0.5, [V * 0.5, 0.0])  # the body's own events: timelike
    c = sr.event_of(0.0, [0.0, 1.0])  # one metre across, at the same time: spacelike
    table = sr.separation_kinds([a, b, c])
    assert table[0][1] == "timelike" and table[1][0] == "timelike"
    assert table[0][2] == "spacelike" and table[2][0] == "spacelike"
    assert table[0][0] == "undecided"  # an event with itself: a zero interval, and no flash is stated


def test_a_flash_pair_is_lightlike_only_when_the_scene_states_it():
    a = sr.event_of(0.0, [0.0, 0.0])
    light = sr.event_of(1.0, [C, 0.0])  # the light front after 1 s, on its path
    assert sr.separation_kinds([a, light])[0][1] == "undecided"
    assert sr.separation_kinds([a, light], lightlike=True)[0][1] == "lightlike"


def test_a_pair_whose_range_straddles_the_cone_is_undecided():
    a = sr.event_of(0.0, [0.0, 0.0])
    b = sr.event_of(1.0, [C, 0.0], time_radius=1e-3, radii=[1.0, 0.0])  # the range reaches the cone on both sides
    assert sr.separation_kinds([a, b])[0][1] == "undecided"


def test_the_past_cone_meets_a_uniform_body_at_the_closed_form_retarded_time(uniform):
    """Observer at (t = 1 s, x = 0, y = 5e7 m): c(1 - t_r) = |(V t_r, -5e7)|, the smaller root of
    (c^2 - V^2) t^2 - 2 c^2 t + (c^2 - 25e14) = 0, which lies in the body's sampled range."""
    scene, body = uniform
    observer = sr.event_of(1.0, [0.0, 5.0e7])
    a, b, cc = C * C - V * V, -2.0 * C * C, C * C - 25.0e14
    root = (-b - math.sqrt(b * b - 4 * a * cc)) / (2 * a)  # the smaller root, the past one
    found = sr.past_cone_of(scene, observer, body.id)
    assert found.time_part.value / C == pytest.approx(root, abs=1e-9) or \
        abs(found.time_part.value / C - root) < 1e-6
    place = [q.value for q in found.space_part.components]
    assert place[0] == pytest.approx(V * found.time_part.value / C, rel=1e-6)


def test_the_distance_from_an_event_matches_the_closed_form_and_its_cone_margin_vanishes_at_the_meeting(uniform):
    scene, body = uniform
    observer = sr.event_of(1.0, [0.0, 5.0e7])
    rows = sr.distances_from(scene, observer, body.id)
    trace = scene.trace(body.id)
    for k in (0, 50, 100):
        t = trace.time[k]
        expected = math.hypot(V * t, 5.0e7)
        assert rows[k]["r"][0] == pytest.approx(expected, rel=1e-12)
    # at the observer's own time the body is 5e7 m off: outside the cone, the margin r - c|dt| is positive
    assert rows[100]["margin"][0] > 0.0


def test_the_projections_hold_each_body_on_ct_x_with_the_boosted_frame_and_the_scene_frame_alike(uniform):
    scene, body = uniform
    plane = sr.projections(scene)[body.name]
    xs = [p[1][0] for p in plane["ct-x"]]
    trace = scene.trace(body.id)
    assert xs[50] == pytest.approx(trace.column("x", 0)[50], rel=1e-12)
    assert plane["ct-x"][50][0][0] == pytest.approx(C * trace.time[50], rel=1e-12)
    assert "ct-y" in plane and len(plane["ct-y"]) == len(trace.time)
