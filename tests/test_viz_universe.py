"""The sandbox's Universe panel: each bendable assumption with its control (A0.43).

The panel lists every assumption a scene may bend, our rule beside this universe's. Typing a
range into A7.6's field bends it, the scene's own bend; the restitution field then takes
1.5, which our universe refuses naming A7.6. The bent assumption turns purple in the
Assumptions panel; a bend chosen before a run is refused mid-run, naming A0.43; and Ours
gives the rule back.

Run offscreen (QT_QPA_PLATFORM=offscreen); skipped where PySide6 is absent.
"""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from simulation.observables import readings  # noqa: E402
from viz.chrome.widgets import BENT_COLOUR  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


@pytest.fixture
def window(app):
    from viz.app import SandboxWindow

    sandbox = SandboxWindow()
    yield sandbox
    sandbox.pause()
    sandbox.close()


def type_into(field, text):
    field.setText(text)
    field.editingFinished.emit()


def test_the_universe_panel_bends_restitution_and_the_assumptions_panel_shows_it(window, app):
    window.load_preset("BALL_BOUNCES_LOWER")
    panel = window.universe_panel
    titles = [row[0] for row in panel.rows()]
    assert any(title.startswith("A7.6") for title in titles)
    assert any(title.startswith("A1.3") for title in titles)
    assert window.set_restitution("1.5") is False and "A7.6" in window.last_error
    type_into(panel.groups["A7.6"]["control"], "-1 to 2")
    assert window.scene.bends() and panel.groups["A7.6"]["row"]["bent"]
    assert "e lies within -1 and 2" in panel.groups["A7.6"]["here"].text()
    assert window.set_restitution("1.5") is not False
    assert window.scene.restitution.value == 1.5
    item = window.assumptions_panel._items["A7.6"]
    assert item.foreground(0).color().name() == BENT_COLOUR
    [energy] = [row for row in readings.laws(window.scene) if row["law"] == "energy"]
    assert energy["bent"] == ["A7.6"]
    window.scene.step()
    window.refresh()
    assert not panel.groups["A7.6"]["control"].isEnabled()
    assert window.unbend("A7.6") is False and "A0.43" in window.last_error
    window.reset()
    assert window.set_restitution("1") is not False
    panel.groups["A7.6"]["restore"].click()
    assert window.scene.bends() == {}
    assert item.foreground(0).color().name() != BENT_COLOUR


def test_the_metric_is_chosen_from_the_universe_panel_as_from_the_environment(window, app):
    window.new_scene(2)
    control = window.universe_panel.groups["A1.3"]["control"]
    control.activated.emit(control.findData("manhattan"))
    assert window.scene.metric.name == "manhattan"
    window.refresh()
    assert window.environment_panel.metric_choice.currentData() == "manhattan"


def test_the_norm_is_listed_by_the_metric_and_changes_live_mid_run(window, app):
    window.load_preset("MANHATTAN_SPEEDS")
    panel = window.universe_panel
    titles = [row[0] for row in panel.rows()]
    assert titles[0].startswith("A1.3") and titles[1].startswith("A1.26")
    norm, metric = panel.groups["A1.26"], panel.groups["A1.3"]
    assert norm["row"]["bent"] and norm["control"].currentData() == "manhattan"
    for _ in range(3):
        window.step_once()
    assert norm["control"].isEnabled() and not metric["control"].isEnabled()
    control = norm["control"]
    control.activated.emit(control.findData("chebyshev"))
    assert window.scene.norm.name == "chebyshev" and window.scene.metric.name == "euclidean"
    assert "largest" in norm["here"].text()
    control.activated.emit(control.findData("euclidean"))
    assert window.scene.bends() == {} and norm["here"].text() == "This universe: ours."


def test_descartes_rules_of_impact_are_chosen_and_undone_from_the_universe_panel(window, app):
    window.load_preset("DESCARTES_RULES_OF_IMPACT")
    panel = window.universe_panel
    found = panel.groups["A4.16"]
    assert found["row"]["bent"] and found["control"].currentData() == "descartes"
    assert "Descartes's seven rules" in found["here"].text()
    found["restore"].click()  # Ours: Newton's pair law again (A4.16)
    assert "A4.16" not in window.scene.bends()
    control = found["control"]
    control.activated.emit(control.findData("descartes"))
    assert window.scene.bends()["A4.16"] == "descartes"


def test_no_widget_attribute_shadows_a_paint_device_virtual_so_the_screen_does_not_crash(window):
    """PySide calls a Python attribute named like a virtual of QPaintDevice (metric, paintEngine)
    as the override of that virtual. The panel's combo named metric was not callable, and the
    sandbox segfaulted at show on screen (2026-11-30); offscreen, the call QPaintDevice.width
    on the panel segfaults the same way."""
    from PySide6.QtWidgets import QWidget

    virtuals = ("metric", "paintEngine")
    shadows = [
        (type(widget).__name__, name)
        for widget in [window, *window.findChildren(QWidget)]
        for name in virtuals
        if name in vars(widget)
    ]
    assert shadows == []
