"""The sandbox at Tier 8: the Constraints section, a control for every Tier 8 Scene setting.

The section sits in the Environment, offered in a plane. Its controls each make one of the
Scene's own calls through the window: the solver (A8.20), the error frame (A8.22), warm starting
(A8.6), the passes a step (A7.7), the position correction with Baumgarte's fraction and the slop
(A8.7), a body's surface, a pair of surfaces' friction chosen or measured (A8.3, A8.16), and a
joint added or taken away (A8.15). A refusal changes nothing and names its assumption. Each value
shown is the simulation's, from readings.constraint_settings.

Run offscreen (QT_QPA_PLATFORM=offscreen); skipped where PySide6 is absent.
"""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from simulation import presets  # noqa: E402
from simulation.observables import readings

STATIC_STEEL = "Mild steel on mild steel, dry, static"
SLIDING_STEEL = "Mild steel on mild steel, dry, sliding"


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
def section(window, app):
    """The Constraints section over a Tier 8 stack at its start."""
    window.pause()
    show(window, "STACK_RESTS")
    app.processEvents()
    section = window.constraints_section
    for line in (section.static, section.kinetic, section.beta, section.length,
                 section.radius, section.wheel_mass, *section.anchor_first,
                 *section.anchor_second, *section.axle):  # fmt: skip
        line.clear()  # what an earlier test typed into the shared window
    for combo in (section.static_data, section.kinetic_data):
        combo.setCurrentIndex(0)
    section.rest_law.setChecked(False)  # what an earlier test ticked
    for combo in (section.first_surface, section.second_surface, section.surface):
        combo.setCurrentText("")
    window.refresh()
    return section


def show(window, key):
    """A preset's scene in the window, without the preview a load runs (the stack's takes
    minutes of interval arithmetic)."""
    preset = presets.find_preset(key)
    window._show_scene(presets.load(preset), preset)
    window.refresh()


def spy(scene, monkeypatch, name):
    """The arguments of each call the window makes of the scene's `name`."""
    calls, original = [], getattr(scene, name)

    def recorded(*args, **kwargs):
        calls.append(args)
        return original(*args, **kwargs)

    monkeypatch.setattr(scene, name, recorded)
    return calls


def choose(combo, key):
    index = combo.findData(key)
    assert index >= 0, key
    combo.setCurrentIndex(index)
    combo.activated.emit(index)


def body_id(window, name):
    return next(b.id for b in window.scene.objects() if b.name == name)


def test_the_section_is_offered_in_a_plane_and_not_on_a_line(window, section, app):
    assert not section.isHidden() and section in window.environment_panel.sections
    assert section.summary.text().startswith("tier 8, 10 passes, warm, 0 joints")
    window.new_scene(1)
    window.refresh()
    app.processEvents()
    assert section.isHidden()


def test_the_solver_drop_down_calls_set_solver_and_a_refusal_changes_nothing(
    window, app, monkeypatch
):
    show(window, "BALL_BOUNCES_LOWER")
    section = window.constraints_section
    calls = spy(window.scene, monkeypatch, "set_solver")
    assert window.scene.solver == "tier 7"
    choose(section.choices["set_solver"], "tier 8")
    assert calls == [("tier 8",)] and window.scene.solver == "tier 8"
    assert window.scene.warm_starting  # A8.6: warm started by default
    choose(section.choices["set_solver"], "tier 7")  # its memory is on: Tier 7 has none
    assert window.scene.solver == "tier 8" and "no memory" in window.last_error


def test_the_error_frame_drop_down_calls_set_error_frame_and_a_refusal_changes_nothing(
    section, window, monkeypatch
):
    calls = spy(window.scene, monkeypatch, "set_error_frame")
    drop_down = section.choices["set_error_frame"]
    assert drop_down.currentData() == "lohner"  # A8.22: Lohner's turned frame is the default
    choose(drop_down, "axes")
    assert calls == [("axes",)] and window.scene.error_frame() == "axes"
    assert drop_down.currentData() == "axes"
    assert readings.constraint_settings(window.scene)["error_frame"] == "axes"
    window.scene.step()
    window.refresh()
    assert not drop_down.isEnabled() and "Reset" in drop_down.toolTip()
    choose(drop_down, "lohner")  # a refusal: the run has begun
    assert window.scene.error_frame() == "axes"
    assert "chosen before a run (A8.22)" in window.last_error


def test_warm_starting_calls_the_scene_and_is_chosen_before_a_run(section, window, monkeypatch):
    calls = spy(window.scene, monkeypatch, "set_warm_starting")
    assert section.warm.isChecked()
    section.warm.click()
    assert calls == [(False,)] and not window.scene.warm_starting
    assert not section.warm.isChecked()
    section.warm.click()
    assert window.scene.warm_starting
    window.scene.step()
    window.refresh()
    assert not section.warm.isEnabled() and "Reset" in section.warm.toolTip()


def test_the_passes_a_step_are_typed_and_a_bad_count_is_refused(section, window, monkeypatch):
    calls = spy(window.scene, monkeypatch, "set_iterations")
    assert section.iterations.text() == "10"
    section.iterations.setText("25")
    section.iterations_button.click()
    assert calls == [(25,)] and window.scene.iterations == 25
    for bad in ("0", "2.5", "many"):
        section.iterations.setText(bad)
        section.iterations_button.click()
        assert window.scene.iterations == 25 and "refused" in window.last_error
    assert "A7.7" in window.last_error


def test_the_position_correction_is_chosen_with_its_fraction_and_slop(
    section, window, monkeypatch
):
    calls = spy(window.scene, monkeypatch, "set_position_correction")
    choose(section.correction, "projection")
    assert calls == [("projection", None, None)]
    assert window.scene.position_correction[0] == "projection"
    section.correction.setCurrentIndex(section.correction.findData("baumgarte"))
    section.beta.setText("0.3")
    section.slop.setText("0.0002")
    section.correction_button.click()
    kind, fraction, slop = window.scene.position_correction
    assert kind == "baumgarte" and fraction.value == 0.3 and slop.value == 0.0002
    section.beta.setText("2")
    section.correction_button.click()
    assert window.scene.position_correction[1].value == 0.3 and "Baumgarte" in window.last_error
    section.beta.setText("0.3")
    section.slop.setText("-1")
    section.correction_button.click()
    assert window.scene.position_correction[2].value == 0.0002 and "slop" in window.last_error


def test_a_body_is_given_a_surface_and_has_it_taken_away(section, window, monkeypatch):
    calls = spy(window.scene, monkeypatch, "set_surface")
    box = body_id(window, "Box 1")
    choose(section.body_surface, box)
    section.surface.setCurrentText("wood")
    section.surface_button.click()
    assert calls == [(box, "wood")] and window.scene.surface(box) == "wood"
    assert "Box 1: wood" in section.surfaces_note.text()
    assert "wood" in readings.constraint_settings(window.scene)["surface_names"]
    section.surface.setCurrentText("")
    section.surface_button.click()
    assert window.scene.surface(box) is None


def test_a_pair_of_surfaces_is_given_chosen_coefficients_and_loses_them(
    section, window, monkeypatch
):
    calls = spy(window.scene, monkeypatch, "set_friction")
    section.first_surface.setCurrentText("wood")
    section.second_surface.setCurrentText("felt")
    section.static.setText("0.5")
    section.kinetic.setText("0.4")
    section.friction_button.click()
    [(first, second, static, kinetic)] = calls
    assert (first, second) == ("wood", "felt") and static.value == 0.5 and kinetic.value == 0.4
    pair = window.scene.friction_of("wood", "felt")
    assert pair.static.origin == "chosen" and pair.kinetic.value.value == 0.4
    assert "wood on felt" in section.friction_note.text() or "felt on wood" in (
        section.friction_note.text()
    )
    section.friction_clear.click()
    assert window.scene.friction_of("wood", "felt") is None
    assert "frictionless" in section.friction_note.text()


def test_a_pair_takes_its_coefficients_from_the_data_and_says_so(section, window):
    section.first_surface.setCurrentText("steel")
    section.second_surface.setCurrentText("steel")
    choose(section.static_data, STATIC_STEEL)
    choose(section.kinetic_data, SLIDING_STEEL)
    assert not section.static.isEnabled()
    section.friction_button.click()
    pair = window.scene.friction_of("steel", "steel")
    assert pair.static.origin == "measured" and pair.static.value.value == 0.74
    assert pair.kinetic.measurement.label == SLIDING_STEEL
    assert "measured" in section.friction_note.text()


def test_a_row_needs_both_coefficients_and_both_surfaces(section, window):
    section.first_surface.setCurrentText("wood")
    section.second_surface.setCurrentText("felt")
    section.static.setText("0.5")
    section.kinetic.setText("")
    section.friction_button.click()
    assert window.scene.friction_of("wood", "felt") is None and "both" in window.last_error
    section.second_surface.setCurrentText("")
    section.kinetic.setText("0.4")
    section.friction_button.click()
    assert window.scene.friction_table() == [] and "pair of surfaces" in window.last_error


def test_a_rope_joins_a_body_to_a_fixed_place_and_is_taken_away(section, window, monkeypatch):
    calls = spy(window.scene, monkeypatch, "add_rope")
    box = body_id(window, "Box 3")
    choose(section.kind, "rope")
    choose(section.first, box)
    choose(section.second, None)
    section.anchor_second[0].setText("0")
    section.anchor_second[1].setText("1.5")
    section.add_button.click()
    assert len(calls) == 1 and calls[0][0] == "Joint 1"
    [joint] = window.scene.joints().values()
    assert joint.kind == "rope" and joint.second_id is None
    assert joint.length.value == pytest.approx(1.0)  # from the box's centre, (0, 0.5), to (0, 1.5)
    assert "Joint 1: rope, Box 3 and a fixed place" in section.joints_note.text()
    assert section.chosen_joint.count() == 1
    section.remove_button.click()
    assert window.scene.joints() == {} and section.joints_note.text() == "No joints."


def test_a_distance_joint_holds_two_bodies_at_a_typed_length(section, window, monkeypatch):
    calls = spy(window.scene, monkeypatch, "add_distance_joint")
    choose(section.kind, "distance")
    choose(section.first, body_id(window, "Box 1"))
    choose(section.second, body_id(window, "Box 2"))
    section.length.setText("0.25")
    section.add_button.click()
    assert len(calls) == 1
    joint = window.scene.joint("Joint 1")
    assert joint.kind == "distance" and joint.length.value == 0.25
    section.length.setText("")
    section.add_button.click()  # blank: the centres' distance now
    assert window.scene.joint("Joint 2").length.value == pytest.approx(0.2)


def test_a_revolute_joint_pins_a_body_at_a_pivot(section, window, monkeypatch):
    calls = spy(window.scene, monkeypatch, "add_revolute_joint")
    choose(section.kind, "revolute")
    assert not section.anchor_second_row.isEnabled() and not section.length.isEnabled()
    choose(section.first, body_id(window, "Box 2"))
    choose(section.second, None)
    section.anchor_first[0].setText("0.2")
    section.anchor_first[1].setText("0.3")
    section.add_button.click()
    assert len(calls) == 1 and window.scene.joint("Joint 1").kind == "revolute"
    assert window.scene.joint("Joint 1").length is None


def test_a_pulley_hangs_two_bodies_over_a_wheel_ideal_or_massive(section, window, monkeypatch):
    calls = spy(window.scene, monkeypatch, "add_pulley")
    choose(section.kind, "pulley")
    assert section.axle_row.isEnabled() and section.radius.isEnabled()
    choose(section.first, body_id(window, "Box 1"))
    choose(section.second, body_id(window, "Box 3"))
    section.axle[0].setText("0")
    section.axle[1].setText("2")
    section.radius.setText("0.05")
    section.add_button.click()  # blank mass: an ideal wheel (A8.26)
    assert len(calls) == 1
    joint = window.scene.joint("Joint 1")
    assert joint.kind == "pulley" and joint.wheel_id is None
    section.wheel_mass.setText("0.2")
    section.add_button.click()  # a massive wheel, a disc pinned at the axle (A8.27)
    joint = window.scene.joint("Joint 2")
    assert joint.kind == "pulley" and joint.wheel_id is not None
    assert window.scene.joint("Joint 2 axle").kind == "revolute"
    choose(section.kind, "distance")
    assert not section.axle_row.isEnabled() and not section.wheel_mass.isEnabled()


def test_a_pulley_needs_two_bodies_and_its_axle(section, window):
    choose(section.kind, "pulley")
    choose(section.first, body_id(window, "Box 1"))
    choose(section.second, body_id(window, "Box 3"))
    section.add_button.click()
    assert window.scene.joints() == {} and "axle and radius are typed" in window.last_error


def test_a_fixed_place_must_be_typed_and_a_refusal_adds_no_joint(section, window):
    choose(section.kind, "rope")
    choose(section.first, body_id(window, "Box 3"))
    choose(section.second, None)
    section.add_button.click()
    assert window.scene.joints() == {} and "fixed place is typed" in window.last_error


def test_the_controls_wait_for_a_reset_after_a_run_begins(section, window):
    window.scene.step()
    window.refresh()
    for widget in (section.correction, section.iterations_button, section.surface_button,
                   section.friction_button, section.choices["set_solver"]):  # fmt: skip
        assert not widget.isEnabled()
    assert section.add_button.isEnabled() and section.remove_button.isEnabled()  # at any moment


def test_the_rest_law_is_set_with_both_typed_coefficients_and_shown(section, window):
    """A8.24, the sandbox's control: the static coefficient grows with the time at rest; the
    typed kinetic is mu_0, the typed static mu_inf, and the note says the law."""
    from physics.constraints.friction import SaturatingRepose

    section.first_surface.setCurrentText("oak")
    section.second_surface.setCurrentText("oak")
    section.static.setText("0.4647")
    section.kinetic.setText("0.108")
    section.rest_law.setChecked(True)
    section.friction_button.click()
    window.refresh()
    pair = window.scene.friction_of("oak", "oak")
    assert isinstance(pair.friction.repose, SaturatingRepose)
    assert pair.friction.repose.mu0 == 0.108 and pair.friction.repose.mu_inf == 0.4647
    assert "rests" in section.friction_note.text() and "τ 0.943" in section.friction_note.text()


def test_the_rest_law_needs_both_coefficients_typed_and_changes_nothing_else(section, window):
    section.first_surface.setCurrentText("oak")
    section.second_surface.setCurrentText("oak")
    section.static.setText("0.4647")
    section.kinetic.clear()
    section.rest_law.setChecked(True)
    section.friction_button.click()
    assert window.scene.friction_of("oak", "oak") is None  # refused: nothing set
