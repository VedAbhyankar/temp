"""The sandbox at Tier 7: static bodies, contact mode, restitution and the contacts drawn.

The window's title names Tier 7 for a scene in contact mode or with a static body.
A floor is drawn at its true size; each contact's points, normals and pushes are
drawn over the plane while they are recent, from the readings' own figures; the
Readings' Contacts page lists every contact as readings.contact_rows has it. The
Environment's Collisions and contacts section shows the scene's e, takes a new one
before a run and refuses one above 1, naming A7.6; it gives a pair its own e and
takes it back. The Bodies panel adds a static body from its form, and the Inspector
shows it with its shape and no motion.

Run offscreen (QT_QPA_PLATFORM=offscreen); skipped where PySide6 is absent.
"""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from simulation.observables import readings  # noqa: E402
from viz.overlays import contact_overlay  # noqa: E402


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


def test_a_bounce_shows_its_contact_on_its_page_and_over_the_plane(window, app):
    window.load_preset("BALL_BOUNCES_LOWER")
    assert "Tier 7" in window.windowTitle()
    assert window.contact_overlay not in window.plane.overlays  # calm by default: drawn where shown
    window.contacts_action.trigger()  # Show, Contacts: on
    restitution = window.environment_panel.restitution
    assert not restitution.isHidden() and restitution.scene_field.text() == "0.5"
    while not window.scene.contacts():
        window.scene.step()
    window.refresh()
    app.processEvents()
    switch = window.readings_page.switch.buttons
    assert not switch["contacts"].isHidden() and switch["collisions"].isHidden()
    [row] = window.contacts_panel.rows()
    [contact] = readings.contact_rows(window.scene)
    assert row[1] == "Ball and Floor" and "3.32464" in row[4] and contact["points"]
    assert not window.contacts_panel.table.item(0, 1).icon().isNull()  # the bodies' colours
    [(drawn, age)] = window.contact_overlay.contacts
    assert drawn == contact and age == 0.0
    assert window.contact_overlay in window.plane.overlays
    assert not window.plane.grab().isNull()
    window.scene.step()
    window.refresh()
    assert [row for row, _ in contact_overlay.recent(readings.snapshot(window.scene))] == [contact]
    window.contacts_action.trigger()  # Show, Contacts: off again
    assert window.contact_overlay not in window.plane.overlays


def test_restitution_is_typed_before_a_run_and_one_above_1_is_refused(window):
    window.new_scene(2)
    window.set_collisions("contact")
    field = window.environment_panel.restitution.scene_field
    type_into(field, "0.8")
    assert window.scene.restitution.value == 0.8
    type_into(field, "1.5")
    assert window.scene.restitution.value == 0.8 and field.text() == "0.8"
    assert "A7.6" in window.statusBar().currentMessage()


def test_a_pair_is_given_its_own_restitution_and_takes_the_scenes_again(window):
    window.load_preset("BALL_BOUNCES_LOWER")
    floor, ball = window.scene.objects()
    controls = window.environment_panel.restitution
    controls.first.setCurrentIndex(controls.first.findData(ball.id))
    controls.second.setCurrentIndex(controls.second.findData(floor.id))
    controls.pair_field.setText("0.9")
    controls.set_button.click()
    assert window.scene.pair_restitution(ball.id, floor.id).value == 0.9
    assert "Floor and Ball, e = 0.9" in controls.pairs.text()
    controls.clear_button.click()
    assert window.scene.pair_restitutions() == []
    assert window.scene.pair_restitution(ball.id, floor.id).value == 0.5


def test_the_bodies_panel_adds_a_static_body_and_the_title_names_tier_7(window):
    window.new_scene(2)
    panel = window.bodies_panel
    assert panel.add_static.isEnabled() and panel.new_static.isHidden()
    panel.add_static.trigger()  # Add, a static body: its form opens
    assert not panel.new_static.isHidden() and panel.new_static.expanded
    panel.static_name.setText("Floor")
    panel.static_position[0].setText("0")
    panel.static_position[1].setText("-0.5")
    panel.static_shape.setCurrentIndex(panel.static_shape.findData("box"))
    panel.static_size.setText("4")
    panel.static_height.setText("1")
    panel.add_static_button.click()
    [floor] = window.scene.objects()
    assert floor.static and floor.name == "Floor"
    assert "Tier 7" in window.windowTitle()
    assert readings.snapshot(window.scene)["objects"][0]["static"]["shape"] == "a box 4 m by 1 m"
    inspector = window.inspector
    assert inspector.static_note.text().startswith("A static body: a box 4 m by 1 m")
    assert inspector.motion_section.header.text() == "Place"
    assert inspector.schedule_section.isHidden()
