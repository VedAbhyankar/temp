"""Readings for the spacetime views (docs/plans/spacetime_views.md): the boost, the separation kinds, the past cone,
the projections and the distances, each checked by a run against a closed form (simulation/spacetime_readings.py)."""

import pytest

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, METRE_PER_SECOND_SQUARED, SECOND, decimal
from engine.tier1_vectors.vector import Vector2
from engine.tier13b_relativity import spacetime
from simulation import readings
from simulation import spacetime_readings as sr
from simulation.scene import Scene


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
