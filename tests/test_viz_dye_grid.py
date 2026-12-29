"""Tier 13a: the sandbox draws a dye grid's c(x) beside the walkers when the scene holds a grid,
and draws none when it holds none. The view reads the readings' rows only.

Run offscreen (QT_QPA_PLATFORM=offscreen); skipped where PySide6 is absent.
"""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from simulation import presets  # noqa: E402
from simulation.observables import system_readings


@pytest.fixture(scope="module")
def app():
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


def test_the_view_draws_the_grid_beside_the_walkers_when_the_scene_holds_a_grid(app):
    from viz.views.systems_view import SystemsView

    scene = presets.load(presets.find_preset("DYE_IN_A_STREAM"))
    assert scene.grid_fields() == ["Fluorescein grid in a stream"]
    rows = system_readings.view_rows(scene)
    kinds = [row["kind"] for row in rows]
    assert kinds == ["brownian grains", "dye grid"]  # the walkers, then the grid beside them
    [grid] = [row for row in rows if row["kind"] == "dye grid"]
    assert len(grid["x"]) == len(grid["c"]) == 1000
    assert grid["speed"] == pytest.approx(1e-3, rel=1e-12)
    view = SystemsView()
    view.resize(900, 420)
    view.show_state(rows)
    assert not view.grab().isNull()


def test_the_view_draws_no_grid_when_the_scene_holds_none(app):
    scene = presets.load(presets.find_preset("LIFEGUARD_FERMAT"))
    assert scene.grid_fields() == []
    assert all(row["kind"] != "dye grid" for row in system_readings.view_rows(scene))
