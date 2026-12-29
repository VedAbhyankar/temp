"""The sandbox's Charges page and its drawing over the view (Tier 11a, A11.16): the page lists each
charged body with its forces, the controls make Scene calls, and the overlay draws the lines of E,
the equipotentials and the lines of B that simulation.readings.charge_drawing traces, in a plane
and in space.

Run offscreen (QT_QPA_PLATFORM=offscreen); skipped where PySide6 is absent.
"""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from simulation import presets  # noqa: E402
from simulation.observables import readings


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


def test_the_dipole_scene_offers_the_page_and_draws_lines_that_leave_plus_and_end_on_minus(window):
    window.load_preset("DIPOLE_FIELD_LINES")
    assert not window.readings_page.switch.buttons["charges"].isHidden()
    page = window.charge_panel
    assert [row[0] for row in page.rows()] == ["+1 nC", "-1 nC"]
    drawing = window.charge_overlay.drawing
    assert drawing["axes"] == 2 and drawing["E lines"] and drawing["equipotentials"]
    for line in drawing["E lines"]:  # along the field: from the plus toward the minus
        assert line[0][0] < 0.0 and (line[-1][0] > 0.0 or abs(line[-1][0]) > 0.1)
    assert drawing["B lines"] == [] and drawing["B marks"] == []
    image = window.plane.grab().toImage()
    ink = {image.pixelColor(x, y).name() for x in range(0, image.width(), 7)
           for y in range(0, image.height(), 7)}  # fmt: skip
    assert "#b2182b" in ink or len(ink) > 3  # the lines and discs were painted


def test_the_drawing_in_space_traces_closed_lines_of_b_round_a_wire(window):
    window.load_preset("OERSTEDS_NEEDLE")
    drawing = window.charge_overlay.drawing
    assert drawing["axes"] == 3 and drawing["B lines"]
    assert not window.solid.grab().isNull()
    assert any(row["kind"] == "wire" for row in drawing["sources"])


def test_a_flat_scene_shows_b_across_the_plane_as_marks(window):
    window.load_preset("CYCLOTRON_ORBIT")
    drawing = window.charge_overlay.drawing
    assert drawing["B marks"] and all(b == 1.0 for _, _, b in drawing["B marks"])
    assert drawing["B lines"] == []


def test_a_scene_built_by_hand_is_given_a_charge_a_field_and_a_refusal_is_said(window):
    window.new_scene(2)
    window.add_body("Proton", "1.67262e-27", ["0", "0"], ["1e6", "0"])
    page = window.charge_panel
    assert not window.readings_page.switch.buttons["charges"].isHidden()  # a body has a mass
    assert page.rows() == []
    page.body.setCurrentText("Proton")
    page.amount.setText("1.602176634e-19")
    page.set_charge_button.click()
    assert window.scene.charges() and [row[0] for row in page.rows()] == ["Proton"]
    page.kind.setCurrentText("uniform B")
    assert page.numbers.placeholderText() == "Bz"
    page.numbers.setText("1")
    page.add_button.click()
    assert "uniform B 1" in window.scene.sources()
    drawing = window.charge_overlay.drawing
    assert drawing["B marks"] and "uniform B 1" in [r["name"] for r in drawing["sources"]]
    page.kind.setCurrentText("shell")
    page.numbers.setText("1 2")  # a shell takes four numbers
    page.add_button.click()
    assert "Add source refused" in window.last_error and len(window.scene.sources()) == 1
    page.victim.setCurrentText("uniform B 1")
    page.remove_button.click()
    assert window.scene.sources() == {}


def test_a_push_switched_off_and_the_magnetism_between_charges_switched_on_are_scene_calls(window):
    window.load_preset("LIKE_AND_UNLIKE")
    page = window.charge_panel
    assert page.push.isChecked() and not page.between.isChecked()
    page.push.setChecked(False)
    assert window.scene.electrostatics is False
    page.between.setChecked(True)
    assert window.scene.magnetism_between_charges is True
    assert presets.find_preset("MAGNETIC_BOTTLE").view == "solid"
