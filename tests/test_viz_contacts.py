"""The sandbox at Tier 7: static bodies, contact mode, restitution and the contacts drawn.

The window's title names Tier 7 for a scene in contact mode or with a static body.
A floor is drawn at its true size; each contact's points, normals and pushes are
drawn over the plane while they are recent, from the readings' own figures; the
Contacts tab lists every contact as readings.contact_rows has it. The toolbar's
restitution field shows the scene's e, takes a new one before a run and refuses one
above 1, naming A7.6. The Objects panel adds a static body from its form.

Run offscreen (QT_QPA_PLATFORM=offscreen); skipped where PySide6 is absent.
"""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from simulation import readings  # noqa: E402
from viz import contact_overlay  # noqa: E402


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


def type_into(field, text):
    field.setText(text)
    field.editingFinished.emit()


def test_a_bounce_shows_its_contact_in_the_tab_and_over_the_plane(window, app):
    window.load_preset("BALL_BOUNCES_LOWER")
    assert "Tier 7" in window.windowTitle()
    assert window.restitution_action.isVisible() and window.restitution_field.text() == "0.5"
    while not window.scene.contacts():
        window.scene.step()
    window.refresh()
    app.processEvents()
    assert window.readings_tabs.isTabVisible(4) and not window.readings_tabs.isTabVisible(3)
    [row] = window.contacts_panel.rows()
    [contact] = readings.contact_rows(window.scene)
    assert row[1] == "Ball and Floor" and "3.32464" in row[4] and contact["points"]
    [(drawn, age)] = window.plane._contacts
    assert drawn == contact and age == 0.0
    assert not window.plane.grab().isNull()
    window.scene.step()
    window.refresh()
    assert [row for row, _ in contact_overlay.recent(readings.snapshot(window.scene))] == [contact]


def test_restitution_is_typed_before_a_run_and_one_above_1_is_refused(window):
    window.new_scene(2)
    window.set_collisions("contact")
    type_into(window.restitution_field, "0.8")
    assert window.scene.restitution.value == 0.8
    type_into(window.restitution_field, "1.5")
    assert window.scene.restitution.value == 0.8
    assert "A7.6" in window.statusBar().currentMessage()


def test_the_objects_panel_adds_a_static_body_and_the_title_names_tier_7(window):
    window.new_scene(2)
    panel = window.objects_panel
    panel.new_name.setText("Floor")
    panel.new_position[0].setText("0")
    panel.new_position[1].setText("-0.5")
    panel.new_shape.setCurrentIndex(panel.new_shape.findData("box"))
    panel.new_size.setText("4")
    panel.new_height.setText("1")
    panel.add_static_button.click()
    [floor] = window.scene.objects()
    assert floor.static and floor.name == "Floor"
    assert "Tier 7" in window.windowTitle()
    assert readings.snapshot(window.scene)["objects"][0]["static"]["shape"] == "a box 4 m by 1 m"
