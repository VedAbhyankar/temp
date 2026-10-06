"""The sandbox: every scenario Tier 0 covers can be built, run and read in it.

Each preset loads, runs to its stop, and shows every event validated, with the
Readings table showing the simulation's own figures. The dropped ball, built by
hand through the Objects, Inspector, Watches and time bar, lands exactly as the
preset's ball does, and so does a police chase built in the Watches panel; a
trip with scheduled changes runs from the Inspector. Text that is no number is
refused and changes nothing. The Compare panel halves the step; a run exports
as the simulation's own CSV; the Explainer marks the paragraph for the moment
on the clock; strobe marks come from the record; a broken error bound stops
play and is reported. The command line renders a screenshot.

Run offscreen (QT_QPA_PLATFORM=offscreen); skipped where PySide6 is absent.
"""

import os
import subprocess
import sys

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from engine.tier0_kinematics_scalar import particle as particle_module  # noqa: E402
from registry_checks import ROOT  # noqa: E402
from simulation import presets, readings  # noqa: E402
from viz.formatting import figure_text  # noqa: E402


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


def type_into(field, text):
    field.setText(text)
    field.editingFinished.emit()


def test_the_sandbox_opens_with_its_views_and_every_panel(window):
    assert set(window.docks) == {
        "Objects", "Inspector", "Watches", "Explainer", "Presets", "Compare", "Assumptions",
        "Events", "Readings", "Environment",
    }  # fmt: skip
    assert window.scene.objects() == [] and window.selected is None
    assert window.presets_panel.list.count() == len(presets.ALL)
    held = readings.assumptions_held()
    listed = sum(
        window.assumptions_panel.topLevelItem(i).childCount()
        for i in range(window.assumptions_panel.topLevelItemCount())
    )
    assert listed == len(held)


@pytest.mark.parametrize("key", [preset.key for preset in presets.ALL])
def test_every_preset_loads_runs_to_its_stop_and_shows_its_events_validated(window, key):
    window.load_preset(key)
    assert window.run_to_stop()

    rows = window.events_panel.rows()
    events = readings.event_rows(window.scene)
    assert len(rows) == len(events)
    # No closed form follows a body that gravitation pulls: its events are undetermined and
    # its agreement reads "-" (A5.9); every other event is validated and every other body
    # agrees, a body outside gravitation's set included (A5.15).
    scene = window.scene
    for row, event in zip(rows, events):
        pulled = any(scene.pulled(body["id"]) for body in event["bodies"])
        assert row[5].startswith("undetermined" if pulled else "validated")
    snapshot = readings.snapshot(scene)
    for row, body in zip(window.readings_panel.rows(), snapshot["objects"]):
        agrees = "-" if scene.pulled(body["id"]) else "yes"
        assert row[0] == body["name"] and row[1] == figure_text(body["x"], 9) and row[6] == agrees
    assert not window.track.grab().isNull() and not window.graphs.grab().isNull()


def test_the_ball_drop_built_by_hand_lands_exactly_as_the_presets_does(window):
    type_into(window.time_bar.step_size, "0.001")
    window.objects_panel.add_button.click()
    type_into(window.inspector.name, "Ball")
    type_into(window.inspector.fields["x"], "20")
    type_into(window.inspector.fields["a"], "-9.8")
    window.watches_panel.kind.setCurrentIndex(0)  # reaches a position
    window.watches_panel.value.setText("0")
    window.watches_panel.add_button.click()
    window.watches_panel.list.setCurrentRow(0)
    window.watches_panel.stop_button.click()
    window.time_bar.run_button.click()

    [built] = readings.event_rows(window.scene)
    preset_scene = presets.load(presets.find_preset("BALL_DROP"))
    preset_scene.run()
    [preset] = readings.event_rows(preset_scene)
    assert built["watch"] == preset["watch"] == "Ball reaches x = 0 m"
    for key in ("noticed", "window", "calculator", "validated"):
        assert built[key] == preset[key]


def test_a_chase_built_in_the_watches_panel_meets_at_20s(window):
    window.set_step_size("0.01")
    police = window.add_object("Police car")
    window.apply_field(police, "acceleration", "3")
    speeder = window.add_object("Speeder")
    window.apply_field(speeder, "velocity", "30")
    panel = window.watches_panel
    panel.kind.setCurrentIndex(2)  # meets
    panel.first.setCurrentIndex(panel.first.findData(police))
    panel.second.setCurrentIndex(panel.second.findData(speeder))
    panel.add_button.click()
    window.set_stop_watch(window.scene.watches()[0])
    assert window.run_to_stop()

    [event] = readings.event_rows(window.scene)
    assert event["watch"] == "Police car meets Speeder" and event["validated"] is True
    assert abs(event["calculator"]["value"] - 20.0) <= event["calculator"]["radius"] + 1e-12


def test_a_trip_with_scheduled_changes_runs_from_the_inspector(window):
    window.set_step_size("0.01")
    car = window.add_object("Car")
    type_into(window.inspector.fields["a"], "2")
    for when, becomes in (("10", "0"), ("30", "-4")):
        window.inspector.when.setText(when)
        window.inspector.becomes.setText(becomes)
        window.inspector.add_change.click()
    assert window.inspector.schedule.rowCount() == 2
    window.add_watch("velocity", [car], "0")
    window.set_stop_watch(window.scene.watches()[0])
    assert window.run_to_stop()

    [event] = readings.event_rows(window.scene)
    assert event["validated"] is True and abs(event["calculator"]["value"] - 35.0) < 1e-9
    x_window = event["bodies"][0]["x_window"]
    assert abs(x_window["value"] - 550.0) <= x_window["radius"]


def test_text_that_is_no_number_is_refused_and_changes_nothing(window):
    body = window.add_object()
    before = readings.snapshot(window.scene)

    assert window.apply_field(body, "position", "twenty") is False
    assert window.set_step_size("0") is False  # a step must be surely positive
    assert window.add_watch("velocity", [body], "1 m/s") is False
    assert window.schedule(body, "-1", "2") is False  # a moment already passed
    assert readings.snapshot(window.scene) == before
    assert "refused" in window.last_error


def test_the_compare_panel_halves_the_step(window):
    window.load_preset("HALVING_THE_STEP")
    assert window.compare_panel.sizes.text() == "0.1, 0.05"
    window.compare_panel.run_button.click()

    rows = window.compare_panel.rows()
    assert [row[3] for row in rows] == [
        figure_text(r["events"][0]["noticed"], 7) for r in window.comparisons
    ]
    assert [round(r["events"][0]["noticed"]["value"], 9) for r in window.comparisons] == [2.1, 2.05]
    assert all(row[6] == "validated" for row in rows)
    assert not window.graphs.grab().isNull()  # the runs drawn over the position graph


def test_a_run_exports_as_the_simulations_own_csv(window, tmp_path):
    window.load_preset("CAR_FROM_REST")
    window.run_to_stop()
    path = tmp_path / "run.csv"
    window.export_csv(str(path))
    assert path.read_text(encoding="utf-8") == readings.history_csv(window.scene)


def test_the_explainer_marks_the_paragraph_for_the_moment_on_the_clock(window):
    window.load_preset("THROWN_UP")
    assert window.explainer.marked_text() == ""
    for _ in range(1000):
        window.step_once()
    assert window.explainer.marked_text().startswith("At t = 1 s,")
    window.run_to_stop()
    assert window.explainer.marked_text().startswith("At t = 3.001 s,")
    window.reset()
    assert window.explainer.marked_text() == ""


def test_a_moment_in_days_or_grouped_digits_is_read_in_seconds(window):
    from viz.guide_panels import moment_opening

    assert moment_opening("At t = 87.9 days, back at perihelion") == pytest.approx(87.9 * 86400)
    assert moment_opening("At t = 343 200 s, the probe passes halfway") == 343200
    assert moment_opening("At t = 6000, 12 000 and 18 000 s, at each full period") == 6000
    assert moment_opening("From t = 14 to 50 s, the moon does not circle") == 14
    assert moment_opening("Throughout the run, the energy is kept") is None
    window.load_preset("MERCURY_ELLIPSE")  # stepped every 2 h: 200 steps are 16.7 days
    for _ in range(200):
        window.step_once()
    assert window.explainer.marked_text() == ""  # before its first moment, 43.9 days


def test_strobe_marks_come_from_the_record(window):
    window.load_preset("ODD_NUMBERS")
    window.run_to_stop()
    [ball] = window.scene.objects()
    trace = window.scene.trace(ball.id)
    marks = window._strobe_marks()[ball.id]
    assert marks == [trace.x[k * 1000] for k in range(5)]


def test_a_broken_error_bound_stops_play_and_is_reported(window, monkeypatch):
    def overconfident_step(self, dt):
        self._x = self._x + self._v * dt
        self._v = self._v + self._a * dt

    window.load_preset("BALL_DROP")
    window.set_step_size("0.01")
    monkeypatch.setattr(particle_module.Particle1D, "step", overconfident_step)
    window.play()
    window.step_once()
    assert not window.playing
    assert window.last_error.startswith("Validation failed")


def test_the_command_line_renders_a_screenshot(tmp_path):
    shot = tmp_path / "sandbox.png"
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen")
    done = subprocess.run(
        [sys.executable, "-m", "viz", "--preset", "ROCKET", "--run", "--screenshot", str(shot)],
        cwd=ROOT, env=env, capture_output=True, text=True, timeout=120,
    )  # fmt: skip
    assert done.returncode == 0, done.stderr
    assert shot.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


def test_play_runs_the_clock_on_its_timer_to_the_stop(window, app):
    window.load_preset("BALL_DROP")
    window.time_bar.speed.setCurrentIndex(window.time_bar.speed.count() - 1)  # as fast as it can
    window.time_bar.play_button.click()
    assert window.playing
    for _ in range(2000):
        app.processEvents()
        if not window.playing:
            break
    assert window.scene.stopped and not window.playing
    assert readings.event_rows(window.scene)[0]["validated"] is True


def test_a_stop_at_a_time_is_chosen_in_the_time_bar(window):
    window.set_step_size("0.01")
    window.add_object("Cart")
    window.time_bar.stop.setCurrentIndex(1)
    window.time_bar.stop.activated.emit(1)
    type_into(window.time_bar.stop_time, "2.5")
    assert readings.stop_label(window.scene) == "at t = 2.5 s"
    assert window.run_to_stop()
    assert abs(readings.figure(window.scene.time)["value"] - 2.5) < 1e-9
