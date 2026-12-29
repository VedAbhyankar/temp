"""The sandbox at Tier 9: the Springs page and the springs drawn in the plane and in space.

A block on a spring offers the Springs page, its row the reading's own figures, and the coil
drawn from the block to the anchor in the plane view and in the solid view. A chain lists its
lowest modes; a string is drawn through its nodes. The page's controls add a spring between
two bodies and take one away, each a Scene call; a stiffness of zero is refused, naming A9.1.

Run offscreen (QT_QPA_PLATFORM=offscreen); skipped where PySide6 is absent.
"""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")
QtGui = pytest.importorskip("PySide6.QtGui")

from simulation.observables import readings  # noqa: E402
from viz.overlays import spring_overlay  # noqa: E402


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


def test_a_block_on_a_spring_offers_the_springs_page_and_draws_its_coil(window, app):
    window.load_preset("SPRING_AND_MASS")
    window.refresh()
    app.processEvents()
    assert not window.readings_page.switch.buttons["springs"].isHidden()
    [row] = window.springs_panel.rows()
    [reading] = readings.springs(window.scene)
    assert row[0] == "Spring" and row[-1] == "chosen" == reading["provenance"]
    [coil] = window.spring_overlay.drawn["springs"]
    assert coil["ends"][1] == [0.0, 1.0, 0.0] and coil["sign"] == "pulls"
    for view in (window.plane, window.solid):
        image = QtGui.QImage(400, 300, QtGui.QImage.Format.Format_ARGB32)
        view.render(image)


def test_a_chain_lists_its_modes_and_a_string_is_drawn_through_its_nodes(window, app):
    window.load_preset("A_MILLION_BEADS")
    window.refresh()
    app.processEvents()
    modes = window.springs_panel.modes
    assert modes.rowCount() == 8 and modes.item(1, 0).text() == "6 beads"
    assert modes.item(1, 3).text().startswith("2570.4")
    window.load_preset("PLUCKED_AT_A_FIFTH")
    window.refresh()
    app.processEvents()
    [string] = window.spring_overlay.drawn["strings"]
    assert len(string["points"]) == 66 and string["points"][13][1] == pytest.approx(0.003)
    assert "r = 1" in window.springs_panel.strings.text()


def test_the_page_adds_a_spring_and_refuses_a_stiffness_of_zero(window, app):
    window.load_preset("A_MILLION_BEADS")
    window.refresh()
    panel = window.springs_panel
    panel.first.setCurrentIndex(0)
    panel.second.setCurrentIndex(6)
    before = len(window.scene.springs())
    panel.stiffness.setText("0")
    panel.add.click()
    assert len(window.scene.springs()) == before and "A9.1" in window.last_error
    panel.stiffness.setText("50")
    panel.add.click()
    assert len(window.scene.springs()) == before + 1


def test_a_coil_zigzags_across_the_line_between_its_ends():
    start, end = spring_overlay.QPointF(0, 0), spring_overlay.QPointF(100, 0)
    points = spring_overlay.coil(start, end, coils=2, width=5.0)
    assert [p.y() for p in points] == [0, 5.0, -5.0, 5.0, 0]
