"""Saved runs (decision 6 of docs/plans/decisions.md): a preset's full run, too long for the two
minutes a preset may take, computed once and saved with its seed and the content hash of the
code that made it; the sandbox plays it, tools/run_preset.py prints it, and the test marked slow
runs it again and checks every saved reading bit for bit.

The three orbits of Tier 5 (EUCLIDEAN_ORBIT, TAXICAB_ORBIT_BY_POTENTIAL, TAXICAB_ORBIT_BY_FORCE)
run live for 12.16 or 16 s; their 73 s runs, three turns of the Euclidean circle, are saved, and
the explainers, the notes and the book quote those.
"""

import os
import time

import pytest

from simulation import presets
from simulation.presets import saved_runs

SAVED = [preset for preset in presets.ALL if preset.saved is not None]


def test_every_saved_run_is_in_the_repository_with_its_seed_its_stop_and_its_code():
    assert {p.key for p in SAVED} == {
        "EUCLIDEAN_ORBIT",
        "TAXICAB_ORBIT_BY_POTENTIAL",
        "TAXICAB_ORBIT_BY_FORCE",
    }
    for preset in SAVED:
        found = saved_runs.load(preset.key)
        assert found is not None, preset.key
        assert found["key"] == preset.key and found["seed"] == preset.saved.seed
        assert found["stop"] == preset.saved.stop == "73"
        assert len(found["code"]) == 64  # a SHA-256 in hexadecimal
        assert found["frames"][0]["t"] == 0.0
        assert found["moments"][-1]["label"] == "end"
        assert found["moments"][-1]["time"]["value"] == pytest.approx(73.0, abs=1e-9)
        assert found["steps"] == 14600  # 73 s of 5 ms steps
        labels = [m["label"] for m in found["moments"][:-1]]
        assert labels == [f"at {float(m)} s" for m in preset.saved.moments]


def test_the_quoted_readings_are_the_saved_runs():
    """The figures the explainers quote from the 73 s runs, read from the saved files."""
    end = {p.key: saved_runs.load(p.key)["moments"][-1] for p in SAVED}

    def moon(moment):
        return [c["value"] for c in moment["bodies"][1]["x"]["components"]]

    assert moon(end["EUCLIDEAN_ORBIT"]) == pytest.approx([5.92, 8.06], abs=0.005)
    assert moon(end["TAXICAB_ORBIT_BY_FORCE"]) == pytest.approx([-69.6, -24.9], abs=0.05)
    potential = end["TAXICAB_ORBIT_BY_POTENTIAL"]["system"]["mechanical"]
    assert potential["value"] == pytest.approx(-1.4298, abs=5e-5)
    assert potential["radius"] == pytest.approx(0.99, abs=0.005)


def test_a_saved_run_names_whether_the_code_now_made_it():
    found = dict(saved_runs.load("EUCLIDEAN_ORBIT"))
    found["code"] = "0" * 64
    assert not saved_runs.made_by_this_code(found)
    assert "--record" in saved_runs.provenance(found)
    found["code"] = saved_runs.code_hash(presets.find_preset("EUCLIDEAN_ORBIT"))
    assert "made by this code" in saved_runs.provenance(found)
    files = {p.name for p in saved_runs.code_files(presets.find_preset("EUCLIDEAN_ORBIT"))}
    assert {"scene.py", "fields.py", "tier5.py", "preset.py", "saved_runs.py"} <= files
    assert "tier11a.py" not in files  # another tier's presets
    assert saved_runs.frame_at(found, 12.16)["t"] <= 12.16 < saved_runs.frame_at(found, 12.3)["t"]


@pytest.mark.slow  # each run takes eight to thirteen minutes; CI runs it
@pytest.mark.parametrize("preset", SAVED, ids=[p.key for p in SAVED])
def test_a_saved_run_run_again_gives_every_saved_reading_bit_for_bit(preset):
    found = saved_runs.record(preset)
    saved = saved_runs.load(preset.key)
    for key in ("key", "seed", "stop", "step_size", "steps", "stopped", "moments", "frames"):
        assert found[key] == saved[key], key  # floats compared exactly, as JSON keeps them


def _window():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    QtWidgets = pytest.importorskip("PySide6.QtWidgets")
    from viz.app import SandboxWindow

    QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    return SandboxWindow()


def test_the_sandbox_refuses_a_saved_run_made_by_code_since_changed(monkeypatch):
    """A stale run is not played: the page says so and names the command that saves it again.
    Its frames still size the preview (the time axis and the fitted view), so loading runs
    nothing long."""
    monkeypatch.setattr(saved_runs, "made_by_this_code", lambda found: False)
    window = _window()
    try:
        began = time.monotonic()
        window.load_preset("TAXICAB_ORBIT_BY_POTENTIAL")
        assert time.monotonic() - began < 30.0
        panel = window.saved_run_panel
        assert panel.found is None and panel.offered and window.horizon == 16.0
        assert panel.heading.text().startswith("Not played: the saved run of TAXICAB_ORBIT_BY_P")
        assert "--record" in panel.heading.text()
        assert window.saved_run_overlay.points() == []
    finally:
        window.close()


def test_the_sandbox_plays_a_saved_run_and_draws_its_path(monkeypatch):
    # The hash goes stale whenever engine/ or simulation/ changes, until the run is saved again
    # (the slow test above checks the readings); here the playing is tested as for a current run.
    monkeypatch.setattr(saved_runs, "made_by_this_code", lambda found: True)
    window = _window()
    try:
        began = time.monotonic()
        window.load_preset("TAXICAB_ORBIT_BY_POTENTIAL")
        assert time.monotonic() - began < 30.0  # the preview read from the saved run, nothing stepped
        assert window.horizon == 16.0  # the live run's stop
        moon = [b.id for b in window.scene.objects() if b.name == "Moon"][0]
        (low_x, high_x), _ = window.preview_extents[moon]
        assert low_x == pytest.approx(-20.852, abs=0.5) and high_x == 6.0  # to t = 16 s
        panel = window.saved_run_panel
        assert panel.found["key"] == "TAXICAB_ORBIT_BY_POTENTIAL"
        assert panel.slider.maximum() == len(panel.found["frames"]) - 1
        assert window.saved_run_overlay in window.plane.overlays
        panel.show_frame(panel.slider.maximum())
        assert panel.now.toPlainText().startswith("t = 73 s")
        assert "end: t = 73" in panel.moments.toPlainText()
        panel.show_frame(0)
        panel.play()
        assert panel.playing
        panel._tick()
        assert panel.index > 0
        panel.pause()
        assert window.saved_run_overlay.points()
        window.plane.grab()  # the path and the ring drawn without error
        assert readings_scene_untouched(window)
        window.load_preset("BALL_DROP")
        assert panel.found is None and window.saved_run_overlay.points() == []
    finally:
        window.close()


def readings_scene_untouched(window):
    """Playing the saved run leaves the live scene at its start."""
    return window.scene.time.value == 0.0
