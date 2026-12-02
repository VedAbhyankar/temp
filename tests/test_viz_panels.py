"""The calm window and the Panels menu: the sandbox opens on the view, the run bar and the Guide;
every other panel is one click away in the Panels menu, opened on demand, and remembered.

Run offscreen (QT_QPA_PLATFORM=offscreen); skipped where PySide6 is absent.
"""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")
from PySide6.QtCore import QSettings  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


@pytest.fixture
def window(app):
    from viz.app import SandboxWindow

    sandbox = SandboxWindow()
    sandbox.resize(1500, 950)
    sandbox.show()
    yield sandbox
    sandbox.pause()
    sandbox.close()


def side_open(window):
    tabs = window.side_tabs
    return [tabs.tabText(i) for i in range(tabs.count()) if tabs.isTabVisible(i)]


def test_the_window_opens_calm(window):
    window.load_preset("LAUNCH_45")
    assert side_open(window) == ["Guide"]  # the preset's explanation, alone beside the view
    assert window.drawer.open_titles() == [] and not window.drawer.isVisible()
    assert not window.vector_bar.isVisible()  # arrows are drawn if switched on; the bar is offered
    assert not window.time_bar.extras.isVisible()  # the stop controls are behind one button
    assert window.panels.open_titles() == []
    bar = window.time_bar  # play, step, reset, speed, fit, the time and the step: on the bar
    for widget in (bar.play_button, bar.step_button, bar.reset_button, bar.speed, bar.fit_button,
                   bar.clock, bar.step_size):  # fmt: skip
        assert widget.isVisible()


def test_every_panel_is_one_click_away_in_the_panels_menu(window):
    window.load_preset("LAUNCH_45")
    menu = window.panels_menu
    items = {action.text(): action for action in menu.actions() if action.isCheckable()}
    assert set(items) == {
        "Body", "Environment", "Assumptions", "Universe", "Graphs", "Readings", "Events",
        "Evidence", "Compare", "Vectors", "Stop controls",
    }  # fmt: skip
    for title in ("Body", "Environment", "Assumptions", "Universe"):
        items[title].trigger()
        assert title in side_open(window)
        assert window.side_tabs.tabText(window.side_tabs.currentIndex()) == title
    for title in ("Graphs", "Readings", "Events", "Evidence", "Compare"):
        items[title].trigger()
        assert title in window.drawer.open_titles()
        assert window.drawer.tabText(window.drawer.currentIndex()) == title
        assert not window.drawer.is_folded
    items["Vectors"].trigger()
    assert window.vector_bar.isVisible()
    items["Stop controls"].trigger()
    assert window.time_bar.extras.isVisible() and window.time_bar.more_button.isChecked()
    items["Environment"].trigger()  # a second click puts it away again
    assert "Environment" not in side_open(window)


def test_a_panel_the_code_raises_is_opened_first(window):
    window.load_preset("LAUNCH_45")
    window.show_laws()  # the law flag's click
    assert "Environment" in side_open(window) and window.panels.is_open("Environment")
    window.drawer.setCurrentWidget(window.evidence_panel)  # a page brought forward by a control
    assert "Evidence" in window.drawer.open_titles() and window.panels.is_open("Evidence")
    window.drawer_action.trigger()  # G folds it; the page stays offered
    assert window.drawer.is_folded and "Evidence" in window.drawer.open_titles()


def test_closing_the_last_drawer_page_gives_the_view_the_height_back(window):
    window.load_preset("LAUNCH_45")
    window.panels.open("Graphs")
    assert window.drawer.isVisible()
    window.panels.close("Graphs")
    assert not window.drawer.isVisible()
    window.drawer_action.trigger()  # G with no page open: the graphs
    assert window.panels.is_open("Graphs") and not window.drawer.is_folded


def test_what_the_user_opened_is_remembered(app, tmp_path):
    from viz.app import SandboxWindow
    path = str(tmp_path / "panels.ini")
    first = SandboxWindow()
    first.panels.settings = QSettings(path, QSettings.Format.IniFormat)
    first.panels.open("Environment")
    first.panels.open("Readings")
    first.panels.open("Vectors")
    first.close()
    second = SandboxWindow()
    assert second.panels.open_titles() == []  # a headless window reads nothing of its own
    second.panels.settings = QSettings(path, QSettings.Format.IniFormat)
    second.panels.restore()
    assert set(second.panels.open_titles()) == {"Environment", "Readings", "Vectors"}
    assert "Environment" in side_open(second) and "Readings" in second.drawer.open_titles()
    second.close()
