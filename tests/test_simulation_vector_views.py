"""What the vector views draw, read from the simulation: the displacement since a chosen
start (Δr = r - r_start, with its ranges) and a body's recorded track (time and a place per
axis). The launch at 45 degrees is the scene: 20 m/s, a = (0, -9.8) m/s^2, stepped every 1 ms.
"""

import math

import pytest

from simulation import presets
from simulation.observables import readings


def launched(steps):
    scene = presets.load(presets.find_preset("LAUNCH_45"))
    for _ in range(steps):
        scene.step()
    return scene, scene.objects()[0].id


def test_displacement_from_the_launch_is_the_place_less_the_start():
    scene, ball = launched(1000)  # t = 1 s
    found = readings.displacement(scene, ball)
    place = readings.figure(scene.reading(ball).x)
    assert found["since"]["value"] == 0.0
    assert found["start"]["components"][0]["value"] == 0.0
    for part, whole in zip(found["vector"]["components"], place["components"]):
        assert part["value"] == pytest.approx(whole["value"], abs=1e-12)
    assert found["vector"]["magnitude"]["value"] == pytest.approx(
        math.hypot(*(c["value"] for c in place["components"])), rel=1e-12
    )


def test_displacement_from_a_later_start_is_the_change_since_then():
    scene, ball = launched(1000)
    found = readings.displacement(scene, ball, since=0.5)
    assert found["since"]["value"] == pytest.approx(0.5, abs=1e-9)
    trace = scene.trace(ball)
    now = [trace.column("x", axis)[-1] for axis in range(2)]
    start = [c["value"] for c in found["start"]["components"]]
    for axis in range(2):
        assert found["vector"]["components"][axis]["value"] == pytest.approx(
            now[axis] - start[axis], abs=1e-12
        )
    # the ranges of the two places add: the displacement is no better known than its parts
    assert found["vector"]["components"][1]["radius"] >= found["start"]["components"][1]["radius"]


def test_a_start_after_the_run_is_the_latest_sample():
    scene, ball = launched(10)
    found = readings.displacement(scene, ball, since=99.0)
    assert found["since"]["value"] == pytest.approx(0.01, abs=1e-9)
    assert all(c["value"] == 0.0 for c in found["vector"]["components"])  # no change yet


def test_a_line_has_no_displacement_vector():
    scene = presets.load(presets.find_preset("CAR_FROM_REST"))  # a one-axis line (BALL_DROP is two-axis now)
    scene.step()
    assert readings.displacement(scene, scene.objects()[0].id) is None


def test_the_track_is_time_and_a_place_per_axis():
    scene, ball = launched(1000)
    found = readings.track(scene, ball)
    assert found["axes"] == 2 and found["name"] == "Ball"
    assert len(found["time"]) == len(found["places"][0]) == len(found["places"][1]) == 1001
    assert found["time"][-1] == pytest.approx(1.0)
    along = 20.0 * math.cos(math.pi / 4)
    assert found["places"][0][-1] == pytest.approx(along * 1.0, rel=1e-6)
    assert len(found["radii"]) == 2


def test_a_long_track_is_thinned_evenly_keeping_both_ends():
    scene, ball = launched(1000)
    found = readings.track(scene, ball, most=100)
    assert len(found["time"]) <= 101
    assert found["time"][0] == 0.0 and found["time"][-1] == pytest.approx(1.0)


def test_the_stop_moment_is_the_time_a_scene_stops_at_or_none():
    orbit = presets.load(presets.find_preset("ORBIT_IN_COMPONENTS"))
    assert readings.stop_moment(orbit) == 6000.0
    scene, _ = launched(0)  # stops when the ball lands: a watch has no moment yet
    assert readings.stop_moment(scene) is None
