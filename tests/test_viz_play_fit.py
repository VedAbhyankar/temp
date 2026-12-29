"""Play and fit on the presets of Tiers 0 and 1 (tools/bench/sandbox_sweep.py): every preset of a sample of six
plays with the Play button, its bodies stay inside the view, and a view the person zoomed follows them."""

import importlib.util
import os
import sys
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("PySide6")

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("sandbox_sweep", ROOT / "tools" / "sandbox_sweep.py")
sweep = importlib.util.module_from_spec(spec)
sys.modules["sandbox_sweep"] = sweep
spec.loader.exec_module(sweep)

# a line, a plane, a solid, a step of an hour (one step a frame), a run backward, a quick plane
SAMPLE = ["CAR_FROM_REST", "LAUNCH_45", "MIRROR_HELIX", "MOON_CENTRIPETAL", "TIME_RUN_BACKWARDS", "CLIFF_LAUNCH"]


@pytest.fixture(scope="module")
def window():
    from PySide6 import QtWidgets

    from viz.app import SandboxWindow

    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    window = SandboxWindow()
    window.resize(*sweep.SIZE)
    window.show()
    yield app, window
    window.close()


@pytest.mark.parametrize("zoomed", [False, True])
def test_the_sample_plays_and_stays_in_view(window, zoomed):
    app, win = window
    for key in SAMPLE:
        row = sweep.sweep_one(app, win, key, 40, immediate=False, zoomed=zoomed)
        assert row["play_advanced"] > 0.0, f"{key}: Play does not advance the clock"
        assert row["step_advanced"] > 0.0, f"{key}: Step does not advance the clock"
        assert row["frames_out"] == 0, f"{key}: a body leaves the view for {row['frames_out']} frames"
