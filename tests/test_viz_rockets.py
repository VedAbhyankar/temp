"""The sandbox at Tier 4's re-opening: the Rockets page and the Mass graph (A4.15).

The Rockets page is offered in a plane or in space. Its controls add a rocket at the origin,
add a stage under it and point its thrust, each the Scene's own call; a stage added during a
run is refused, naming A4.15. Its table reads simulation.mixins.rockets.rows.

Run offscreen (QT_QPA_PLATFORM=offscreen); skipped where PySide6 is absent.
"""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from simulation.mixins import rockets  # noqa: E402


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


def test_a_rocket_and_its_stage_are_added_from_the_rockets_page_and_burn(window, app):
    window.new_scene(axes=2)
    window.refresh()
    app.processEvents()
    assert not window.readings_page.switch.buttons["rockets"].isHidden()
    page = window.rockets_panel
    page.name.setText("Test rocket")
    page.payload.setText("10")
    page.angles[0].setText("90")
    page.add_rocket.click()
    [held] = window.scene.rockets().values()
    page.dry.setText("2")
    page.propellant.setText("8")
    page.flow.setText("4")
    page.exhaust.setText("1000")
    page.add_stage.click()
    assert window.scene.get_object(held.object_id).mass.value == 20.0
    window.scene.step()
    window.refresh()
    app.processEvents()
    [row] = page.rows()
    [found] = rockets.rows(window.scene)
    assert row[0] == "Test rocket" and found["mass"] < 20.0
    page.add_stage.click()  # during a run: refused, and nothing changes (A4.15)
    assert "A4.15" in window.last_error
    assert len(held.stages) == 1


def test_the_rockets_page_reads_a_presets_rockets(window, app):
    window.load_preset("TWO_STAGES")
    window.refresh()
    app.processEvents()
    names = [row[0] for row in window.rockets_panel.rows()]
    assert names == ["One stage", "Two stages"]
