"""The sandbox's Spin page (Tier 14c): a beam's magnet angle and a Bell run's analysers and model,
each set through the window's scene calls, so that a refusal changes nothing and is reported.

The window is a SceneCalls with the app's _attempt: a refusal (a ValueError, TypeError,
ArithmeticError or KeyError) is caught and reported as False. Run offscreen; skipped where PySide6
is absent."""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from mathematics.core.quantity import SECOND, Quantity  # noqa: E402
from simulation.observables import system_readings  # noqa: E402
from simulation.presets import find_preset  # noqa: E402
from simulation.scene import Scene  # noqa: E402
from viz.scene_calls import SceneCalls  # noqa: E402
from viz.controls.spin_panel import SpinPanel  # noqa: E402

REFUSED = (ValueError, TypeError, ArithmeticError, KeyError)


class Window(SceneCalls):
    """The sandbox's edits without the window: the same _attempt, and a refresh that does nothing."""

    def __init__(self, scene):
        self.scene = scene
        self.refreshes = 0

    def _attempt(self, what, call):
        try:
            result = call()
        except REFUSED:
            return False
        self.refreshes += 1
        return result if result is not None else True

    def refresh(self):
        self.refreshes += 1


@pytest.fixture(scope="module")
def app():
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


def _built(name):
    scene = Scene()
    find_preset(name).build(scene)
    return scene


def _page(scene):
    window = Window(scene)
    panel = SpinPanel(window)
    panel.refresh(scene)
    return window, panel


def test_the_page_shows_the_magnet_angle_of_a_beam_and_hides_the_analysers(app):
    scene = _built("STERN_GERLACH_SILVER")
    _, panel = _page(scene)
    assert not panel.beam_box.isHidden() and panel.pair_box.isHidden()
    assert panel.axis.text() == "0"
    assert "Nothing drawn yet" in panel.note.text()


def test_setting_the_magnet_angle_before_the_run_applies_it_and_the_reading_follows(app):
    scene = _built("STERN_GERLACH_SILVER")
    _, panel = _page(scene)
    panel.axis.setText("90")
    panel.axis_button.click()
    assert system_readings.spin_beam_row(scene, "silver")["axis degrees"] == pytest.approx(90.0)
    assert panel.axis.text() == "90"


def test_a_magnet_angle_after_atoms_are_drawn_is_refused_and_the_field_shows_the_old_angle(app):
    scene = _built("STERN_GERLACH_SILVER")
    scene.system("silver").advance_to(Quantity(0.001, SECOND))
    _, panel = _page(scene)
    panel.axis.setText("45")
    panel.axis_button.click()
    assert system_readings.spin_beam_row(scene, "silver")["axis degrees"] == pytest.approx(0.0)
    assert panel.axis.text() == "0"
    assert "Drawn" in panel.note.text()


def test_a_magnet_angle_that_is_no_number_is_refused_without_an_exception(app):
    scene = _built("STERN_GERLACH_SILVER")
    window, panel = _page(scene)
    assert window.set_beam_axis("silver", "north") is False
    panel.axis.setText("north")
    panel.axis_button.click()
    assert system_readings.spin_beam_row(scene, "silver")["axis degrees"] == pytest.approx(0.0)


def test_the_page_shows_a_pair_run_with_its_four_analysers_and_its_model(app):
    scene = _built("BELL_CHSH")
    _, panel = _page(scene)
    panel.system.setCurrentText("singlet")
    panel.refresh(scene)
    assert panel.beam_box.isHidden() and not panel.pair_box.isHidden()
    assert panel.angles["a'"].text() == "-90"
    assert panel.angles["b"].text() == "135"
    assert panel.model.currentText() == "singlet"


def test_setting_the_analysers_and_the_model_before_the_run_applies_them(app):
    scene = _built("BELL_CHSH")
    _, panel = _page(scene)
    panel.system.setCurrentText("local")
    panel.refresh(scene)
    for name, text in zip(("a", "a'", "b", "b'"), ("10", "-80", "100", "30")):
        panel.angles[name].setText(text)
    panel.model.setCurrentText("singlet")
    panel.pair_button.click()
    settings = system_readings.spin_settings(scene, "local")
    assert settings["angles"] == pytest.approx({"a": 10.0, "a'": -80.0, "b": 100.0, "b'": 30.0})
    assert settings["model"] == "singlet"


def test_the_analysers_after_pairs_are_drawn_are_refused_and_the_fields_show_the_old_choices(app):
    scene = _built("BELL_CHSH")
    scene.system("singlet").advance_to(Quantity(0.001, SECOND))
    _, panel = _page(scene)
    panel.system.setCurrentText("singlet")
    panel.refresh(scene)
    panel.angles["a"].setText("33")
    panel.model.setCurrentText("local")
    panel.pair_button.click()
    settings = system_readings.spin_settings(scene, "singlet")
    assert settings["angles"]["a"] == pytest.approx(0.0)
    assert settings["model"] == "singlet"
    assert panel.angles["a"].text() == "0"
    assert panel.model.currentText() == "singlet"


def test_an_unknown_model_is_refused_by_the_window_and_changes_nothing(app):
    scene = _built("BELL_CHSH")
    window, _ = _page(scene)
    assert window.set_pair_model("singlet", "bell") is False
    assert system_readings.spin_settings(scene, "singlet")["model"] == "singlet"


def test_the_page_says_so_when_the_scene_holds_no_spin_system(app):
    scene = Scene()
    _, panel = _page(scene)
    assert panel.note.text() == "No spin system in the scene."
    assert panel.beam_box.isHidden() and panel.pair_box.isHidden()
