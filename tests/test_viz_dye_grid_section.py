"""Tier 13a: the sandbox's Dye grid page sets a dye grid's current. A legal speed changes the grid's
speed from the present moment (A13a.1.1); an illegal one, past the Courant bound, or text no speed
reads, is refused, names its assumption, and leaves the grid as it was. The page is offered while
the scene holds a grid and not otherwise.

Run offscreen (QT_QPA_PLATFORM=offscreen); skipped where PySide6 is absent.
"""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from simulation import presets  # noqa: E402
from simulation.observables import system_readings

GRID = "Fluorescein grid in a stream"
# The stream's window: dx = 2e-5 m, dt = 0.02 s: the Courant bound is dx / dt = 1e-3 m/s (A13a.1.1).
LEGAL = "0.0005"  # C = 0.5
PAST_THE_BOUND = "0.002"  # C = 2: refused


@pytest.fixture(scope="module")
def app():
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


@pytest.fixture(scope="module")
def window(app):
    from viz.app import SandboxWindow

    sandbox = SandboxWindow()
    sandbox.resize(1600, 1000)
    sandbox.show()
    yield sandbox
    sandbox.pause()
    sandbox.close()


@pytest.fixture
def page(window, app):
    """The Dye grid page over the stream's grid at its start."""
    window.pause()
    show(window, "DYE_IN_A_STREAM")
    app.processEvents()
    return window.dye_grid_page


def show(window, key):
    preset = presets.find_preset(key)
    window._show_scene(presets.load(preset), preset)
    window.refresh()


def offered(window, key):
    """Whether the drawer's Readings offers the page `key` (its tab is shown)."""
    tabs = window.readings_page.tabs
    return tabs.isTabVisible(window.readings_page._keys.index(key))


def test_the_page_is_offered_while_the_scene_holds_a_grid_and_not_otherwise(window, page, app):
    assert offered(window, "dye grid")
    assert page.grid.currentText() == GRID
    show(window, "LIFEGUARD_FERMAT")
    app.processEvents()
    assert not offered(window, "dye grid")


def test_a_legal_speed_changes_the_grid_speed_from_the_present_moment(window, page):
    scene = window.scene
    assert scene.field_profile(GRID)["speed"].value == pytest.approx(1e-3, rel=1e-12)
    window.last_error = ""
    page.speed.setText(LEGAL)
    page.set_button.click()
    assert scene.field_profile(GRID)["speed"].value == pytest.approx(5e-4, rel=1e-12)
    assert system_readings.dye_grid(scene, GRID)["speed"] == pytest.approx(5e-4, rel=1e-12)
    assert window.last_error == ""  # accepted: no refusal is shown
    assert page.note.text().startswith("Speed 0.0005 m/s")


def test_a_speed_past_the_courant_bound_is_refused_and_the_grid_is_left_as_it_was(window, page):
    scene = window.scene
    scene.step()  # some dye carried before the attempt
    before_c = list(scene.system(GRID).c)
    before_time = scene.field_profile(GRID)["time"].value
    page.speed.setText(PAST_THE_BOUND)
    page.set_button.click()
    assert scene.system(GRID).c == before_c
    assert scene.field_profile(GRID)["speed"].value == pytest.approx(1e-3, rel=1e-12)
    assert scene.field_profile(GRID)["time"].value == pytest.approx(before_time, rel=1e-15)
    assert "refused" in window.last_error and "A13a.1.1" in window.last_error
    assert page.speed.text() == "0.001"  # the field shows the speed the grid still has


def test_text_no_speed_reads_is_refused_and_the_grid_is_left_as_it_was(window, page):
    scene = window.scene
    page.speed.setText("fast")
    page.set_button.click()
    assert scene.field_profile(GRID)["speed"].value == pytest.approx(1e-3, rel=1e-12)
    assert "refused" in window.last_error
    assert page.speed.text() == "0.001"
