"""Prescribed paths in the Scene (A1.25): placed by the engine's closed form at the scene's
clock, their acceleration split in the readings."""

import pytest

from mathematics.core.quantity import METRE, METRE_PER_SECOND_SQUARED, SECOND, Quantity, decimal
from physics.kinematics import curvilinear
from mathematics.geometry.vector import AxisCountError, Vector3, Vector2
from simulation.observables import readings
from simulation.scene import Scene

ORIGIN = Vector2(0.0 * METRE, 0.0 * METRE)


def stone():
    return curvilinear.circle(ORIGIN, decimal("2", METRE), Quantity(0.0), decimal("3", SECOND**-1))


def test_a_path_is_read_at_the_scenes_clock_and_split():
    scene = Scene(axes=2)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.add_path("Stone", stone(), pole=ORIGIN)
    scene.stop_at_time(decimal("0.5", SECOND))
    assert scene.run()
    [row] = readings.snapshot(scene)["paths"]
    exact = stone().state(scene.time)
    assert row["r"] == readings.figure(exact.r)
    assert row["normal"]["value"] == pytest.approx(18.0, abs=1e-12)
    assert row["radius"]["value"] == pytest.approx(2.0, abs=1e-12)
    assert row["polar"]["radial"]["value"] == pytest.approx(-18.0, abs=1e-12)
    assert len(row["trace"]) >= 161 and row["refused"] is None  # 160 intervals, halved where the path turns fast


def test_a_path_needs_a_plane_or_a_solid_scene_of_its_own_axes():
    with pytest.raises(ValueError, match="A1.25"):
        Scene(axes=1).add_path("Stone", stone())
    flat = curvilinear.constant_acceleration(
        Vector3(*(0.0 * METRE for _ in range(3))),
        Vector3(*(decimal("1", METRE / SECOND) for _ in range(3))),
        Vector3(*(0.0 * METRE_PER_SECOND_SQUARED for _ in range(3))),
    )
    with pytest.raises(AxisCountError):
        Scene(axes=2).add_path("Flight", flat)
