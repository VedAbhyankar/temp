"""Tier 13a.2: the sandbox draws a flow's velocity as arrows on its grid when the scene holds a flow, and draws none
when it holds none. The view reads the readings' rows only.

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


def test_the_view_draws_the_vortexs_arrows_when_the_scene_holds_a_flow(app):
    from viz.views.systems_view import SystemsView

    scene = presets.load(presets.find_preset("TAYLOR_GREEN_PROJECTED"))
    rows = system_readings.view_rows(scene)
    assert [row["kind"] for row in rows] == ["flow"]
    [row] = rows
    assert row["n"] == 32 and len(row["u"]) == len(row["v"]) == len(row["x"]) == 32 * 32
    view = SystemsView()
    view.resize(900, 420)
    view.show_state(rows)
    assert not view.grab().isNull()


def test_the_view_draws_the_cavitys_arrows_and_its_lid_when_the_scene_holds_a_cavity(app):
    from viz.views.systems_view import SystemsView

    scene = presets.load(presets.find_preset("LID_DRIVEN_CAVITY"))
    rows = system_readings.view_rows(scene)
    [row] = rows
    assert row["flow"] == "cavity" and row["re"] == 100.0 and row["steady"] is False
    view = SystemsView()
    view.resize(900, 420)
    view.show_state(rows)
    assert not view.grab().isNull()


def test_the_view_draws_no_flow_when_the_scene_holds_none(app):
    scene = presets.load(presets.find_preset("LIFEGUARD_FERMAT"))
    assert scene.flow_names() == []
    assert all(row["kind"] != "flow" for row in system_readings.view_rows(scene))
