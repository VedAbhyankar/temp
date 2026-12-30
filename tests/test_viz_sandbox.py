"""The sandbox: every scenario Tier 0 covers can be built, run and read in it.

The window opens on the preset gallery, every preset a card by tier; a click loads one, and a
search narrows them. Each preset loads, runs to its stop, and shows every event validated, with
the Readings table showing the simulation's own figures: the values first, each with its range
once asked for. The dropped ball, built by hand through the Bodies list, the Inspector, the
Watches and the run bar, lands exactly as the preset's ball does, and so does a police chase
built in the Watches panel; a trip with scheduled changes runs from the Inspector. Text that is
no number is refused and changes nothing. The Compare panel halves the step; a run exports as
the simulation's own CSV; the Explainer marks the paragraph for the moment on the clock; strobe
marks come from the record; a broken error bound stops play and is reported. The common actions
have shortcuts, each named in its tooltip; the drawer of graphs and tables folds away. The
command line renders a screenshot.

Run offscreen (QT_QPA_PLATFORM=offscreen); skipped where PySide6 is absent.
"""

import os
import subprocess
import sys
import time

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")
from PySide6.QtCore import Qt  # noqa: E402

from physics.kinematics import line_particle as particle_module  # noqa: E402
from registry_checks import ROOT  # noqa: E402
from simulation import presets  # noqa: E402
from simulation.observables import readings
from viz.chrome.formatting import figure_text  # noqa: E402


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


@pytest.fixture(scope="module")
def sweep_window(app):
    from PySide6 import QtCore
    from viz.app import SandboxWindow

    sandbox = SandboxWindow()
    yield sandbox
    sandbox.pause()
    sandbox.close()
    sandbox.deleteLater()
    app.sendPostedEvents(None, QtCore.QEvent.Type.DeferredDelete)
    app.processEvents()


def type_into(field, text):
    field.setText(text)
    field.editingFinished.emit()


def test_the_sandbox_opens_with_its_views_and_every_panel(window):
    side = [window.side_tabs.tabText(i) for i in range(window.side_tabs.count())]
    assert side == ["Guide", "Body", "Environment", "Assumptions", "Universe"]
    assert window.drawer.titles() == ["Graphs", "Readings", "Events", "Evidence", "Compare"]
    assert window.side_tabs.widget(1) is window.body_page
    assert window.drawer.page("Events") is window.events_page
    assert window.stage.currentWidget() in (window.gallery, window.gallery.parent())  # the way in
    assert window.scene.objects() == [] and window.selected is None
    assert sorted(window.gallery.cards) == sorted(p.key for p in presets.ALL)
    held = readings.assumptions_held()
    listed = sum(
        window.assumptions_panel.topLevelItem(i).childCount()
        for i in range(window.assumptions_panel.topLevelItemCount())
    )
    assert listed == len(held)


def test_a_card_in_the_gallery_loads_its_preset_and_the_search_narrows_the_cards(window):
    gallery = window.gallery
    gallery.search.setText("monkey")
    assert gallery.visible_keys() == ["MONKEY_AND_HUNTER"]
    gallery.search.returnPressed.emit()  # Enter loads the first card shown
    assert window.preset.key == "MONKEY_AND_HUNTER"
    assert window.stage.currentWidget() is window.scene_split
    assert window.side_tabs.currentWidget() is window.explainer
    gallery.search.clear()
    window.gallery_action.trigger()  # P: back to the gallery, the card of the scene marked
    assert window.stage.currentWidget() in (gallery, gallery.parent())
    assert gallery.cards["MONKEY_AND_HUNTER"].property("current")
    gallery.cards["BALL_DROP"].picked.emit("BALL_DROP")
    assert window.preset.key == "BALL_DROP" and window.stage.currentWidget() is window.scene_split
    assert window.top_bar.title.text() == "Ball dropped from 20 m"


def test_the_gallery_rail_keeps_a_place_for_every_tier_and_counts_the_presets_shown(window):
    from viz.tiers import TIERS, tier_key

    gallery, rail = window.gallery, window.gallery.rail
    listed = [rail.item(row).data(Qt.ItemDataRole.UserRole) for row in range(rail.count())]
    assert listed[: len(TIERS)] == [tier for tier, _ in TIERS]  # Tier 0 to Tier 19, in order
    built = {tier_key(preset.tier) for preset in presets.ALL}
    for row, tier in enumerate(listed):
        item = rail.item(row)
        if tier in built:
            assert item.flags() & Qt.ItemFlag.ItemIsEnabled and "preset" in item.text()
        else:  # a tier still being built keeps its place, faded
            assert not item.flags() & Qt.ItemFlag.ItemIsEnabled and "being built" in item.text()
    gallery.search.setText("monkey")
    counts = {rail.item(row).data(Qt.ItemDataRole.UserRole): rail.item(row).text()
              for row in range(rail.count())}  # fmt: skip
    assert counts["1"].endswith("1 preset") and counts["0"].endswith("0 presets")
    gallery.search.clear()


# Tier 10's longest runs, 40 s to 3 min each in the sandbox (2026-10-07): CI runs them, and a
# local run may deselect them with -m "not slow"
SLOW_PRESETS = {"DOUBLE_PENDULUM_SECTIONS", "LAGRANGE_POINTS", "KEPLER_IN_HAMILTONS_FORM",
                "FOUCAULT_PANTHEON",
                # a minute or more each on 2026-11-29 (tests/conftest.py samples the rest):
                "ATWOODS_MACHINE", "SLINKY_ON_THE_MOON", "FLYBY_CANNOT_CAPTURE", "FOLLOW_STUN_DRAW",
                "GALILEOS_FOLIO_116V_FLIGHTS", "INVERSE_CUBE_SPIRAL"}  # fmt: skip


@pytest.mark.parametrize(
    "key",
    [
        pytest.param(preset.key, marks=pytest.mark.slow) if preset.key in SLOW_PRESETS
        else preset.key
        for preset in presets.ALL
    ],  # fmt: skip
)
def test_every_preset_loads_runs_to_its_stop_and_shows_its_events_validated(sweep_window, key):
    sweep_window.load_preset(key, preview=False)
    assert sweep_window.run_to_stop()
    sweep_window.readings_panel.set_ranges(True)  # each value with its range

    rows = sweep_window.events_panel.rows()
    events = readings.event_rows(sweep_window.scene)
    assert len(rows) == len(events)
    # No closed form follows a body that gravitation pulls: its events are undetermined and
    # its agreement reads "-" (A5.9); every other event is validated and every other body
    # agrees, a body outside gravitation's set included (A5.15).
    scene = sweep_window.scene
    for row, event in zip(rows, events):
        pulled = any(scene.pulled(body["id"]) for body in event["bodies"])
        assert row[5].startswith("undetermined" if pulled else "validated")
    snapshot = readings.snapshot(scene)
    for row, body in zip(sweep_window.readings_panel.rows(), snapshot["objects"]):
        agrees = "-" if scene.pulled(body["id"]) else "yes"
        assert row[0] == body["name"] and row[1] == figure_text(body["x"], 9) and row[6] == agrees
    assert not sweep_window.track.grab().isNull() and not sweep_window.graphs.grab().isNull()


def test_the_ball_drop_built_by_hand_lands_exactly_as_the_presets_does(window):
    # BALL_DROP (simulation/presets/tier0.py ball_drop): two axes, the Earth's real pull (P4, item 72,
    # so no acceleration is typed), the ball at y = 20 m at rest, stopped where y = 0 m.
    type_into(window.time_bar.step_size, "0.001")
    window.set_axes(2)  # the 2D switch
    choice = window.environment_panel.planet_choice  # the environment panel's planet choice
    choice.setCurrentIndex(choice.findData("earth"))
    choice.activated.emit(choice.currentIndex())  # as a user's pick does: it calls set_planet
    window.bodies_panel.add_massive.trigger()  # "A body with a mass of 1 kg": the planet pulls a massive body only
    assert window.side_tabs.currentWidget() is window.body_page  # the body made, inspected
    type_into(window.inspector.name, "Ball")
    type_into(window.inspector.components[("x", 1)], "20")  # the height, the y component
    window.watches_panel.kind.setCurrentIndex(0)  # reaches a position
    window.watches_panel.axis.setCurrentIndex(window.watches_panel.axis.findData(1))  # along y
    window.watches_panel.value.setText("0")
    window.watches_panel.add_button.click()
    window.watches_panel.list.setCurrentRow(0)
    window.watches_panel.stop_button.click()
    window.time_bar.run_button.click()

    [built] = readings.event_rows(window.scene)
    preset_scene = presets.load(presets.find_preset("BALL_DROP"))
    preset_scene.run()
    [preset] = readings.event_rows(preset_scene)
    assert built["watch"] == preset["watch"] == "Ball reaches y = 0 m"
    assert built["validated"] is True and preset["validated"] is True
    assert abs(built["noticed"]["value"] - preset["noticed"]["value"]) <= 0.002
    assert abs(built["calculator"]["value"] - preset["calculator"]["value"]) <= 0.002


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
    editor = window.inspector.schedule_editor
    for when, becomes in (("10", "-2"), ("30", "-4")):  # each adds to the car's acceleration
        editor.when.setText(when)
        editor.becomes.setText(becomes)
        editor.add_change.click()
    assert editor.schedule.rowCount() == 2
    assert window.inspector.schedule_section.summary.text() == "2 changes"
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
    window.set_step_size("0.001")
    for _ in range(1000):
        window.step_once()
    assert window.explainer.marked_text().startswith("At t = 1 s,")
    window.run_to_stop()
    assert window.explainer.marked_text().startswith("At t = 2.99")
    window.reset()
    assert window.explainer.marked_text() == ""


def test_a_moment_in_days_or_grouped_digits_is_read_in_seconds(window):
    from viz.controls.guide_panels import moment_opening

    assert moment_opening("t = 87.9 days. Back at perihelion") == pytest.approx(87.9 * 86400)
    assert moment_opening("t = 343 200 s. The probe passes halfway") == 343200
    assert moment_opening("t = 6000, 12 000, 18 000. At each full period") == 6000
    assert moment_opening("t = 14 to 50. The moon does not circle") == 14
    assert moment_opening("Throughout, the energy is kept") is None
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

    window.load_preset("THROWN_UP")  # a body of one axis (BALL_DROP, a program of two axes, holds a Particle)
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
    deadline = time.monotonic() + 30  # Play paces by the wall clock; a recorded run's end is followed by the live catch-up
    while (window.playing or not window.scene.stopped) and time.monotonic() < deadline:
        app.processEvents()
        time.sleep(0.005)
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


def test_the_readings_show_the_values_first_and_their_ranges_and_columns_when_asked(window):
    window.load_preset("LAUNCH_45")
    for _ in range(500):
        window.step_once()
    [ball] = readings.snapshot(window.scene)["objects"]
    panel = window.readings_panel
    [row] = panel.rows()
    assert row[1] == figure_text(ball["x"], 9, ranges=False) and "±" not in row[1]
    assert panel.table.item(0, 1).toolTip() == figure_text(ball["x"], 9)  # the range, on hover
    hidden = [panel.table.isColumnHidden(c) for c in range(panel.table.columnCount())]
    assert hidden[:10] == [False, False, False, False, True, True, False, True, True, True]
    panel.set_ranges(True)
    panel.set_all_columns(True)
    [row] = panel.rows()
    assert row[1] == figure_text(ball["x"], 9) and "±" in row[1]
    assert not any(panel.table.isColumnHidden(c) for c in range(panel.table.columnCount()))


def test_the_common_actions_have_shortcuts_named_in_their_tooltips(window):
    for action, keys in ((window.play_action, "Space"), (window.step_action, "Right"),
                         (window.reset_action, "R"), (window.run_action, "Ctrl+R"),
                         (window.fit_action, "F"), (window.gallery_action, "P"),
                         (window.drawer_action, "G"), (window.remove_action, "Del")):  # fmt: skip
        assert action.shortcut().toString() == keys and f"({action.shortcut().toString()})" in (
            action.toolTip().replace("Delete", "Del")
        )
    window.load_preset("BALL_DROP")
    window.play_action.trigger()
    assert window.playing and window.time_bar.play_button.text() == "Pause"
    window.play_action.trigger()
    assert not window.playing
    before_speed = window.speed
    window.faster_action.trigger()
    assert window.speed > before_speed


def test_the_drawer_folds_away_and_opens_again(window, app):
    window.load_preset("BALL_DROP")
    app.processEvents()
    if window.drawer.is_folded:  # the window opens with the view at its full height
        assert window.scene_split.sizes()[1] < 60
        window.drawer_action.trigger()  # G opens it
        app.processEvents()
        assert not window.drawer.is_folded and window.drawer.maximumHeight() >= 200
    window.drawer_action.trigger()  # G
    app.processEvents()
    assert window.drawer.is_folded and not window.drawer_action.isChecked()
    assert window.drawer.maximumHeight() < 60
    window.drawer.tabBarClicked.emit(1)  # a tab clicked opens it
    app.processEvents()
    assert not window.drawer.is_folded and window.drawer_action.isChecked()


def test_the_evidence_page_sets_each_theory_beside_its_measurement(window, monkeypatch):
    from simulation.epistemic.data import Measurement, UpperLimit
    from simulation.datasets import find

    measured = find("GRAVITATION")["G"]
    printed = Measurement("G as printed", measured.value, None, measured.source, basis="unknown")
    bound = UpperLimit("a bound on G", measured.value * 2.0, "", measured.source)

    def evidence(scene):
        return [("Newton, the constant as measured", measured.value, measured),
                ("A constant twice as large", measured.value * 2.0, measured),
                ("Newton, beside a figure with no sigma", measured.value, printed),
                ("Newton, beside a bound", measured.value, bound)]  # fmt: skip

    window.load_preset("CAR_FROM_REST")  # no evidence: the page reports the absence
    window.drawer.setCurrentWidget(window.evidence_panel)
    assert window.evidence_panel.rows() == [] and not window.evidence_panel.note.isHidden()
    monkeypatch.setattr(presets.find_preset("BALL_DROP"), "evidence", evidence)
    window.load_preset("BALL_DROP")

    found = readings.evidence(window.scene, window.preset)
    panel = window.evidence_panel
    verdicts = ["agrees", "disagrees", "undecided", "allowed"]
    assert panel.verdicts() == [row["verdict"] for row in found] == verdicts
    [agrees, disagrees, undecided, allowed] = panel.rows()
    assert agrees[0] == "Newton, the constant as measured" and agrees[1] == "G"
    assert agrees[4] == "0σ (measured σ)" and agrees[6] == "agrees" and disagrees[6] == "disagrees"
    assert disagrees[5].endswith("σ") and float(disagrees[5][:-1]) > 5
    assert undecided[3].endswith("(σ unknown)") and undecided[4] == undecided[5] == "-"
    assert allowed[3].startswith("below ") and allowed[4] == "0.5 of the limit"
    assert "statistical" in panel.table.horizontalHeaderItem(6).text()
    assert "CODATA" in panel.sources.text() and panel.note.isHidden()


def test_each_bodys_colour_marks_it_wherever_it_is_named(window):
    window.load_preset("CHASE")
    window.run_to_stop()
    window.drawer.setCurrentWidget(window.readings_page)
    for row in range(window.readings_panel.table.rowCount()):
        assert not window.readings_panel.table.item(row, 0).icon().isNull()
    assert not window.events_panel.table.item(0, 0).icon().isNull()  # both bodies of a meeting
    assert not window.watches_panel.list.item(0).icon().isNull()
    assert not window.time_bar.stop.itemIcon(2).isNull()
    assert not window.watches_panel.first.itemIcon(0).isNull()


def test_a_later_tiers_page_and_overlay_join_the_sandbox(window):
    from PySide6.QtWidgets import QLabel

    read, drawn = [], []

    class Overlay:
        def show_state(self, snapshot):
            drawn.append(("state", snapshot["time"]["value"]))

        def paint(self, painter, projection, view):
            drawn.append(("paint", view))

    page = window.add_readings_page(
        "joined", "Joined", QLabel(), "A later tier's readings",
        shown=lambda snapshot: snapshot["axes"] > 1,
        read=lambda scene, snapshot, found: read.append(found),
    )  # fmt: skip
    switch = window.add_overlay(Overlay(), "Joined marks", "A later tier's marks", ("plane",))
    assert switch in window.show_menu.actions()
    window.load_preset("THROWN_UP")  # a line: the page is not offered (BALL_DROP is a plane program now)
    assert window.readings_page.switch.buttons["joined"].isHidden() and read == []
    window.load_preset("LAUNCH_45")
    assert not window.readings_page.switch.buttons["joined"].isHidden() and read[-1] is page
    window.plane.grab()
    assert ("paint", window.plane) in drawn
    switch.trigger()  # off: the plane draws it no more
    drawn.clear()
    window.plane.grab()
    assert not any(kind == "paint" for kind, _ in drawn)


def test_a_program_first_plays_at_the_speed_that_shows_its_run_in_seconds(window):
    """Coulomb's balance stops at 10 µs: at 1× its run would pass in 10 µs of play, so the window first plays it at
    1e-6×, 10 s of play. A run of 5 to 20 s at 1× keeps 1× (viz.clock.paced_speed)."""
    from viz.clock import paced_speed

    assert [paced_speed(h) for h in (1e-5, 0.15, 10.0, 40.0, 618300.0)] == [1e-6, 0.02, 1.0, 5.0, 50000.0]
    corpus = ROOT / "tests" / "language" / "corpus"
    assert window.open_program(corpus / "tier11a" / "COULOMBS_BALANCE.scene")
    assert window.speed == 1e-6 and window.time_bar.speed.currentText() == "1e-06\u00d7"
