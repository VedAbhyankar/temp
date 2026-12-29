"""Recorded play of a scene with prescribed paths: the recording holds the simulation's own reading of each path
at moments of the run (readings.prescribed_samples), and a frame drawn from it shows the paths as the live
scene reads them there, bit for bit; the window plays from it where the engine cannot keep pace.

Run offscreen (QT_QPA_PLATFORM=offscreen); skipped where PySide6 is absent.
"""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from simulation import presets  # noqa: E402
from simulation.observables import readings
from simulation.scene import Scene  # noqa: E402
from tools.bench.compare_runs import plain  # noqa: E402

KEY = "STONE_FROM_THE_MAST"


def _built():
    scene = Scene()
    next(p for p in presets.ALL if p.key == KEY).build(scene)
    return scene


def test_the_samples_of_a_run_are_the_live_scenes_readings_there():
    scene = _built()
    [run] = readings.compare_step_sizes(scene, [scene.step_size])
    samples = readings.prescribed_samples(run["scene"], 40)
    assert len(samples["times"]) <= 41 and samples["times"][0] == 0.0
    stride = round(samples["times"][1] / run["scene"].step_size.value)
    live = _built()
    for k, moment in enumerate(samples["times"]):
        while len(live.trace(live.objects()[0].id).time) - 1 < k * stride:
            live.step()
        assert live.time.value == moment
        shown = [{a: b for a, b in row.items() if a != "trace"} for row in readings.snapshot(live)["paths"]]
        assert plain(shown) == plain(samples["paths"][k])


def test_a_scene_with_no_prescribed_path_has_no_samples():
    scene = Scene()
    next(p for p in presets.ALL if p.key == "BALL_DROP").build(scene)
    [run] = readings.compare_step_sizes(scene, [scene.step_size])
    assert readings.prescribed_samples(run["scene"]) is None


def test_a_recording_draws_the_paths_at_the_playhead():
    from viz.recorded_play import Recording

    scene = _built()
    [run] = readings.compare_step_sizes(scene, [scene.step_size])
    record = Recording(run["scene"], 0, readings.prescribed_samples(run["scene"], 40))
    base = readings.snapshot(_built())
    shown = record.display(base, 0.5)
    [row] = shown["paths"]
    assert row["trace"] is base["paths"][0]["trace"]  # one horizon's trace is every moment's
    assert row["time"]["value"] <= 0.5 < row["time"]["value"] + 0.05
    assert row["r"] != base["paths"][0]["r"]  # the path's rider has moved since the start
