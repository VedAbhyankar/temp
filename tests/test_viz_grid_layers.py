"""The sandbox at Tier 11c: E and c B drawn on the plane as the run plays.

The Fields page and the overlay read readings.grid_layers alone: a bump of c B painted on a
plane is a colour map, the E it makes round it arrows, and the shares of the field held as E
and as B trade as the run plays. A scene with no grid has no layers. Run offscreen; skipped
where PySide6 is absent.
"""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from simulation.observables import readings  # noqa: E402
from simulation.presets import find_preset, load  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


@pytest.fixture
def window(app):
    from viz.app import SandboxWindow

    sandbox = SandboxWindow()
    sandbox.resize(1600, 1000)
    sandbox.show()
    yield sandbox
    sandbox.pause()
    sandbox.close()


def test_the_layers_of_a_painted_bump_are_a_map_of_b_and_arrows_of_e():
    scene = load(find_preset("PAINT_B_WATCH_E"))
    start = readings.grid_layers(scene)
    assert start["B"]["map"] is not None and start["E"]["map"] is None
    assert start["B"]["arrows"] is None and start["E"]["arrows"]
    assert start["energy_shares"] == (0.0, 1.0)  # only B was painted
    for _ in range(12):
        scene.step()
    later = readings.grid_layers(scene)
    assert later["energy_shares"][0] > 0.2  # the curl of B has made E: the shares trade
    assert later["E"]["largest_in_plane"] > 0.0
    assert abs(sum(later["energy_shares"]) - 1.0) < 1e-12


def test_a_scene_with_no_grid_has_no_layers():
    scene = load(find_preset("BALL_DROP"))
    assert readings.grid_names(scene) == [] and readings.grid_layers(scene) is None


def test_the_window_draws_the_layers_and_clears_them_with_the_scene(window):
    window.load_preset("PAINT_B_WATCH_E")
    for _ in range(6):
        window.step_once()
    assert window.grid_overlay.reading is not None
    assert "estimated" in window.grid_page.heading.text()  # the E/B share bar is an estimate
    assert window.grid_overlay.points() == [(0.0, 0.0), (0.6, 0.6)]
    window.plane.grab()  # paints the map, the arrows and the legend without error
    window.grid_page.map_choice.setCurrentIndex(1)  # E across the plane: this grid holds none
    window.grid_page._chosen()
    window.plane.grab()
    window.load_preset("BALL_DROP")
    assert window.grid_overlay.reading is None
