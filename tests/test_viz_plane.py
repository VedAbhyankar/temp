"""The sandbox at Tier 1: scenes of two and three axes drawn, edited and read.

A flat scene is drawn in the plane, x along and y up at one scale, and a
solid one in the solid view, turned by dragging; a line goes back to the
track. Every Tier 1 scene runs to its stop in the sandbox with its events
validated, and every panel reads as the simulation does: the Readings and
Events tables, the Inspector's components, the motion of one body seen from
another. A velocity component typed into the Inspector changes that
component alone, and a speed with its angles gives the very vector a preset
builds from them, so the 45 degree launch built by hand lands exactly as the
preset's ball does. A watch added in the Watches panel asks along the axis
picked there. The graphs plot the component chosen; strobe marks and the
CSV come from the record. A Tier 1 preset loads in its own view, in the
sandbox and in the lessons.

The drawing geometry is plain and checked on its own: the plane keeps one
scale on both axes, so a circle stays a circle; the solid view keeps y up at
zero elevation however it is turned; lines are cut to the view however far
it is zoomed in.

Run offscreen (QT_QPA_PLATFORM=offscreen); skipped where PySide6 is absent.
"""

import math
import os
import shutil

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from PySide6.QtCore import QPoint, QPointF, Qt  # noqa: E402
from PySide6.QtGui import QWheelEvent  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402

from registry_checks import ROOT  # noqa: E402
from simulation.epistemic import inputs  # noqa: E402
from simulation import presets
from simulation.observables import readings
from simulation.presets import preset as preset_module  # noqa: E402
from simulation.presets.programs import WORLDS  # noqa: E402
from simulation.presets.preset import Preset  # noqa: E402
from simulation.scene import Scene  # noqa: E402
from viz.chrome.formatting import (
    component_figure,
    components_range_text,
    figure_text,
    number,
    range_text,
)
from viz.controls.readings_panels import ReadingsPanel  # noqa: E402
from viz.overlays.projection import (
    PlaneProjection,
    SolidProjection,
    clipped_segment,
    fitted_plane,
    fitted_solid,
    visible_runs,
)

# Tier 1's scenes, by their build functions, with the view each is drawn in.
SCENES = {
    "launch_45": "plane",
    "same_upward_speed": "plane",
    "complementary_angles": "plane",
    "rolled_off_a_table": "plane",
    "semi_parabola": "plane",
    "monkey_and_hunter": "plane",
    "cliff_launch": "plane",
    "kick_to_the_side": "solid",
    "river_crossing": "plane",
    "rain_and_car": "plane",
    "sideways_burn": "plane",
}


@pytest.fixture(scope="module")
def app():
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


@pytest.fixture
def window(app):
    from viz.app import SandboxWindow

    sandbox = SandboxWindow()
    sandbox.resize(1600, 980)
    sandbox.show()
    app.processEvents()
    yield sandbox
    sandbox.pause()
    sandbox.close()


@pytest.fixture
def tier1_presets(monkeypatch, tmp_path):
    """Tier 1's scenes as presets of their own views, as the registry is to hold
    them: stand-ins, each with a stub explainer, added to presets.ALL here."""
    builds = {build: program_build(build) for build in SCENES}  # read before the explainers move
    monkeypatch.setattr(preset_module, "EXPLAINERS", tmp_path)
    made = []
    for build, view in SCENES.items():
        key = f"STAND_IN_{build.upper()}"
        (tmp_path / f"{key}.md").write_text(f"Built by {build}.\n\nt = 1. A second in.\n")
        made.append(
            Preset(
                key, build.replace("_", " ").capitalize(), f"Tier 1's {build}.",
                builds[build], focus=None, view=view, tier=1,
            )
        )  # fmt: skip
    monkeypatch.setattr(presets, "ALL", presets.ALL + made)
    return made


def program_build(build):
    """The build of Tier 1's preset of this name, from its program (Tier 1 is cut over: worlds/tier1/KEY.scene)."""
    return Preset.from_program(WORLDS / "tier1" / f"{build.upper()}.scene").build


def built(build):
    """A fresh scene built by one of Tier 1's programs."""
    scene = Scene()
    program_build(build)(scene)
    return scene


def type_into(field, text):
    field.setText(text)
    field.editingFinished.emit()


def components(figure):
    return [part["value"] for part in figure["components"]]


def body_named(window, name):
    return next(b for b in readings.snapshot(window.scene)["objects"] if b["name"] == name)


# --- the drawing geometry -------------------------------------------------------------------


def test_the_plane_keeps_one_scale_on_both_axes_so_a_circle_stays_a_circle():
    projection = PlaneProjection(3.0, -2.0, 17.5, 800, 500)
    cx, cy = projection.to_screen(3.0, -2.0)
    assert (cx, cy) == (400.0, 250.0)  # the centre at the middle
    for angle in range(0, 360, 15):
        px, py = projection.to_screen(
            3.0 + math.cos(math.radians(angle)), -2.0 + math.sin(math.radians(angle))
        )
        assert math.hypot(px - cx, py - cy) == pytest.approx(17.5, rel=1e-12)
    assert projection.to_screen(3.0, -1.0)[1] < cy  # y up: higher is drawn higher
    assert projection.to_screen(4.0, -2.0)[0] > cx  # x along: to the right
    assert projection.to_world(*projection.to_screen(12.25, 7.5)) == pytest.approx((12.25, 7.5))
    assert projection.offset(1.0, 2.0) == (1.0, -2.0)


def test_the_plane_fits_a_region_whole_and_zooms_and_pans_about_the_pointer():
    fitted = fitted_plane([(0.0, 40.8), (0.0, 10.2)], 800, 300, 40)
    for x, y in ((0.0, 0.0), (40.8, 10.2), (0.0, 10.2), (40.8, 0.0)):
        px, py = fitted.to_screen(x, y)
        assert 40 - 1e-9 <= px <= 760 + 1e-9 and 40 - 1e-9 <= py <= 260 + 1e-9
    assert fitted.scale == pytest.approx(min(720 / 40.8, 220 / 10.2))

    held = fitted.to_world(600.0, 100.0)
    zoomed = fitted.zoomed(2.0, 600.0, 100.0)
    assert zoomed.scale == pytest.approx(2.0 * fitted.scale)
    assert zoomed.to_world(600.0, 100.0) == pytest.approx(held)
    panned = fitted.panned(30.0, -12.0)
    assert panned.to_screen(*held) == pytest.approx((630.0, 88.0))
    (x_low, x_high), (y_low, y_high) = fitted.visible()
    assert x_low < 0.0 < 40.8 < x_high and y_low < 0.0 < 10.2 < y_high


@pytest.mark.parametrize("azimuth", [0.0, 30.0, -90.0, 135.0, 271.5])
def test_turning_the_solid_view_keeps_y_up_at_zero_elevation(azimuth):
    projection = SolidProjection(azimuth, 0.0, 10.0, (1.0, 2.0, 3.0), 600, 400)
    base = projection.to_screen(1.0, 2.0, 3.0)
    up = projection.to_screen(1.0, 3.0, 3.0)
    assert base[:2] == (300.0, 200.0)
    assert up[0] == pytest.approx(base[0], abs=1e-12) and up[1] == pytest.approx(base[1] - 10.0)
    for step in ((1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.3, -0.4, 1.2)):
        right, upward, toward = projection.turned(*step)
        assert math.hypot(right, upward, toward) == pytest.approx(math.hypot(*step))  # no stretch
        assert projection.turned(*step)[1] == pytest.approx(step[1])  # a level step stays level


def test_the_solid_views_face_the_scene_as_named():
    front = SolidProjection(0.0, 0.0, 1.0, (0.0, 0.0, 0.0), 0, 0)
    assert front.turned(1, 0, 0) == pytest.approx((1, 0, 0))  # x to the right
    assert front.turned(0, 0, 1) == pytest.approx((0, 0, 1))  # z out of the screen
    top = SolidProjection(0.0, 90.0, 1.0, (0.0, 0.0, 0.0), 0, 0)
    assert top.turned(0, 1, 0) == pytest.approx((0, 0, 1))  # y toward the person, from above
    assert top.turned(0, 0, 1) == pytest.approx((0, -1, 0))  # z drawn downward
    side = SolidProjection(-90.0, 0.0, 1.0, (0.0, 0.0, 0.0), 0, 0)
    assert side.turned(0, 0, 1) == pytest.approx((1, 0, 0))  # z to the right
    assert SolidProjection(0.0, 120.0, 1.0, (0, 0, 0), 0, 0).elevation == 90.0


def test_the_solid_view_fits_a_box_and_pans_and_zooms_about_the_pointer():
    box = [(0.0, 40.8), (0.0, 10.2), (0.0, 20.4)]
    fitted = fitted_solid(box, 30.0, 20.0, 700, 400, 36)
    for x in box[0]:
        for y in box[1]:
            for z in box[2]:
                px, py, _ = fitted.to_screen(x, y, z)
                assert 36 - 1e-9 <= px <= 664 + 1e-9 and 36 - 1e-9 <= py <= 364 + 1e-9
    zoomed = fitted.zoomed(1.5, 500.0, 120.0)
    assert zoomed.scale == pytest.approx(1.5 * fitted.scale)
    panned = fitted.panned(25.0, 10.0)
    before, after = fitted.to_screen(10.0, 5.0, 5.0), panned.to_screen(10.0, 5.0, 5.0)
    assert (after[0] - before[0], after[1] - before[1]) == pytest.approx((25.0, 10.0))
    turned = fitted.turned_by(15.0, -5.0)
    assert (turned.azimuth, turned.elevation) == (45.0, 15.0)


def test_lines_are_cut_to_the_view_however_far_it_is_zoomed_in():
    rect = (0.0, 0.0, 100.0, 50.0)
    inside = ((10.0, 10.0), (90.0, 40.0))
    piece = clipped_segment(*inside, rect)
    assert piece[0] is inside[0] and piece[1] is inside[1]  # untouched
    assert clipped_segment((-50.0, 25.0), (150.0, 25.0), rect) == ((0.0, 25.0), (100.0, 25.0))
    assert clipped_segment((-5.0, -5.0), (-1.0, 60.0), rect) is None
    assert clipped_segment((-1e13, 25.0), (1e13, 25.0), rect) == ((0.0, 25.0), (100.0, 25.0))
    runs = visible_runs([(10.0, 10.0), (50.0, 20.0), (500.0, 20.0), (600.0, 30.0), (60, 30)], rect)
    assert runs == [[(10.0, 10.0), (50.0, 20.0), (100.0, 20.0)], [(100.0, 30.0), (60, 30)]]


def test_vector_figures_are_written_component_by_component():
    scene = built("launch_45")
    for _ in range(100):
        scene.step()
    [ball] = readings.snapshot(scene)["objects"]
    x = ball["x"]
    first, second = (component_figure(x, axis) for axis in (0, 1))
    assert figure_text(x, 6) == f"({figure_text(first, 6)[:-2]}, {figure_text(second, 6)[:-2]}) m"
    assert range_text(x, 6).startswith("(") and range_text(x, 6).endswith(") m")
    assert components_range_text(x, ["x", "y"]).startswith("x ")
    assert ReadingsPanel.headings(3)[1] == "position (x, y, z)"
    assert ReadingsPanel.headings(1) == ReadingsPanel.HEADINGS


# --- views swap with the number of axes -----------------------------------------------------


def test_a_flat_scene_is_drawn_in_the_plane_a_solid_one_in_the_solid_view_a_line_on_the_track(
    window,
):
    assert window.scene_view() is window.track
    window.open_scene(built("launch_45"))
    assert window.scene_view() is window.plane and window.plane.isVisible()
    assert not window.track.isVisible() and not window.graph_header.isHidden()  # the header sits in the Graphs page: shown unless hidden
    window.open_scene(built("kick_to_the_side"))
    assert window.scene_view() is window.solid and window.solid.isVisible()
    assert [window.graph_component.itemText(i) for i in range(3)] == ["x", "y", "z"]

    window.load_preset("THROWN_UP")  # back to a line (BALL_DROP is a plane's since the planet's pull): Tier 0's views and panels
    assert window.scene_view() is window.track and window.track.isVisible()
    assert not window.graph_header.isVisible()
    assert window.readings_page.switch.buttons["relative"].isHidden()
    assert window.readings_panel.table.columnCount() == len(ReadingsPanel.HEADINGS)
    assert window.inspector.form.isRowVisible(window.inspector.fields["x"].parentWidget())
    assert not window.inspector.form.isRowVisible(window.inspector.speed.parentWidget())
    assert not window.watches_panel.form.isRowVisible(window.watches_panel.axis)


def test_a_new_scene_has_one_two_or_three_axes_and_an_empty_one_changes_its_own(window):
    texts = [action.text() for action in window.new_scene_menu.actions()]
    assert texts == ["A line, 1 axis", "A plane, 2 axes", "Space, 3 axes"]
    window.new_scene_menu.actions()[2].trigger()
    assert window.scene.axes == 3 and window.scene_view() is window.solid
    assert window.axes_actions[3].isChecked() and window.axes_actions[3].isEnabled()

    window.axes_actions[2].trigger()  # the empty scene takes two axes
    assert window.scene.axes == 2 and window.scene_view() is window.plane
    window.bodies_panel.add_button.click()
    [body] = readings.snapshot(window.scene)["objects"]
    assert body["x"]["axes"] == 2 and components(body["v"]) == [0.0, 0.0]
    assert window.axes_actions[2].isChecked() and window.axes_actions[3].isEnabled()
    # a body lying on x with no mass is a line's again (Stop 1, step 3, re-opening 35 of Tier 0)
    assert window.set_axes(1) and window.scene.axes == 1
    assert window.set_axes(2) and window.scene.axes == 2
    assert window.set_axes(3) and window.scene.axes == 3  # the body stays in z = 0
    [body] = readings.snapshot(window.scene)["objects"]
    assert components(body["x"]) == [0.0, 0.0, 0.0]
    assert window.set_axes(2) and window.scene.axes == 2
    assert window.new_scene(4) is False and window.scene.axes == 2


# --- every Tier 1 scene, run in the sandbox --------------------------------------------------


@pytest.mark.parametrize("build", list(SCENES))
def test_every_tier_1_scene_runs_to_its_stop_and_reads_as_the_simulation_reads_it(window, build):
    window.open_scene(built(build))
    assert window.scene_view() is {"plane": window.plane, "solid": window.solid}[SCENES[build]]
    assert window.run_to_stop()
    window.readings_panel.set_ranges(True)

    events = readings.event_rows(window.scene)
    rows = window.events_panel.rows()
    assert len(rows) == len(events) > 0 and all(row[5] == "validated" for row in rows)
    snapshot = readings.snapshot(window.scene)
    for row, body in zip(window.readings_panel.rows(), snapshot["objects"]):
        assert row[0] == body["name"] and row[1] == figure_text(body["x"], 9) and row[6] == "yes"
        assert row[8] == figure_text(body["v"]["magnitude"], 9)
    selected = next(b for b in snapshot["objects"] if b["id"] == window.selected)
    for symbol in ("x", "v", "a"):
        for axis in range(window.scene.axes):
            field = window.inspector.components[symbol, axis]
            assert field.text() == number(selected[symbol]["components"][axis]["value"], 10)
    shown = dict(window.inspector.value_rows())
    assert shown["speed |v|"] == figure_text(selected["v"]["magnitude"], 12)
    for name, figure in selected["telemetry"].items():
        assert shown[f"telemetry: {name}"] == figure_text(figure, 12)
    assert shown["agrees with the calculator"] == "yes"
    assert not window.scene_view().grab().isNull() and not window.graphs.grab().isNull()


def test_a_tier_1_preset_loads_in_its_own_view_and_runs_as_the_sandbox_tests_expect(
    window, tier1_presets
):
    for preset in tier1_presets:
        window.load_preset(preset.key)
        view = {"plane": window.plane, "solid": window.solid}[preset.view]
        assert window.scene_view() is view and window.preset is preset
        assert window.explainer.browser.toPlainText().startswith(preset.name)
        assert window.run_to_stop()
        window.readings_panel.set_ranges(True)
        rows = window.events_panel.rows()
        assert len(rows) == len(readings.event_rows(window.scene))
        assert all(row[5] == "validated" for row in rows)
        snapshot = readings.snapshot(window.scene)
        for row, body in zip(window.readings_panel.rows(), snapshot["objects"]):
            assert row[0] == body["name"]
            assert row[1] == figure_text(body["x"], 9) and row[6] == "yes"
        assert not window.track.grab().isNull() and not window.graphs.grab().isNull()


def test_a_fitted_plane_shows_the_whole_run_from_its_start(window):
    window.open_scene(built("launch_45"))
    (x_low, x_high), (y_low, y_high) = window.plane.world_bounds()
    assert x_low < 0.0 and x_high > 40.8 and y_low < 0.0 and y_high > 10.2  # the run previewed
    window.run_to_stop()
    [ball] = window.scene.objects()
    trace = window.scene.trace(ball.id)
    path = window.plane._paths[ball.id]
    assert path[0] == (trace.column("x", 0)[0], trace.column("x", 1)[0])
    assert path[-1] == (trace.column("x", 0)[-1], trace.column("x", 1)[-1])



def test_a_fitted_line_shows_the_whole_run_from_its_start(window):
    """The car from rest covers 100 m in 10 s: the track is fitted to 0 to 100 m before Play, and holds still as the
    car moves (it was fitted to the car at its start, 1 m wide, and widened as the run went on)."""
    assert window.open_program(ROOT / "worlds" / "tier0" / "CAR_FROM_REST.scene")
    window.refresh()
    low, high = window.track.visible_range()
    assert low < 0.0 and high > 100.0

# --- editing in two and three axes ----------------------------------------------------------


def test_a_velocity_component_typed_in_the_inspector_changes_that_component_alone(window):
    window.open_scene(built("launch_45"))
    before = body_named(window, "Ball")
    field = window.inspector.components["v", 0]

    field.editingFinished.emit()  # left untouched: nothing is rounded to the digits shown
    assert body_named(window, "Ball") == before
    type_into(field, "12")

    after = body_named(window, "Ball")
    assert components(after["v"])[0] == 12.0
    assert after["v"]["components"][1] == before["v"]["components"][1]  # range and all
    assert after["x"] == before["x"] and after["a"] == before["a"]
    assert window.inspector.components["v", 0].text() == "12"
    assert window.apply_component(window.selected, "velocity", 1, "fast") is False
    assert "refused" in window.last_error and body_named(window, "Ball") == after


def test_a_speed_and_angles_typed_in_the_inspector_give_the_presets_own_vectors(window):
    window.new_scene(2)
    window.bodies_panel.add_button.click()
    window.inspector.speed.setText("20")
    window.inspector.angles[0].setText("45")
    window.inspector.set_direction.click()
    [ball] = readings.snapshot(window.scene)["objects"]
    [preset_ball] = readings.snapshot(built("launch_45"))["objects"]
    assert ball["v"] == preset_ball["v"]

    window.new_scene(3)
    window.bodies_panel.add_button.click()
    assert window.inspector.angle_labels[0].text() == "elevation"
    window.inspector.speed.setText("20")
    window.inspector.angles[0].setText("45")
    window.inspector.angles[1].setText("30")
    window.inspector.speed.returnPressed.emit()
    [kick] = readings.snapshot(window.scene)["objects"]
    turned = readings.snapshot(built("kick_to_the_side"))["objects"][1]
    assert kick["v"] == turned["v"]
    window.inspector.angles[1].setText("north")
    window.inspector.set_direction.click()
    assert "refused" in window.last_error and readings.snapshot(window.scene)["objects"] == [kick]


def test_the_45_degree_launch_built_by_hand_lands_exactly_as_the_presets_ball_does(window):
    window.new_scene(2)
    type_into(window.time_bar.step_size, "0.001")
    window.bodies_panel.add_button.click()
    type_into(window.inspector.name, "Ball")
    window.inspector.speed.setText("20")
    window.inspector.angles[0].setText("45")
    window.inspector.set_direction.click()
    from simulation.mechanics.uniform_field import surface_pull  # the preset's pull since the planet's own replaced 9.8 (2.888 s -> 2.882 s)

    type_into(window.inspector.components["a", 1], repr(-surface_pull("earth").value))
    panel = window.watches_panel
    assert panel.form.isRowVisible(panel.axis) and panel.axis.currentText() == "y"
    panel.kind.setCurrentIndex(0)  # reaches a position
    panel.value.setText("0")
    panel.add_button.click()
    panel.list.setCurrentRow(0)
    panel.stop_button.click()
    window.time_bar.run_button.click()

    [made] = readings.event_rows(window.scene)
    preset_scene = built("launch_45")
    preset_scene.run()
    landing = readings.event_rows(preset_scene)[1]
    assert made["watch"] == landing["watch"] == "Ball reaches y = 0 m"
    for key in ("noticed", "validated"):  # the typed pull is a bare number: its range is the preset's alone, so the windows differ
        assert made[key] == landing[key]


def test_a_watch_added_in_the_watches_panel_asks_along_the_axis_picked(window):
    window.open_scene(built("monkey_and_hunter"))
    panel = window.watches_panel
    panel.first.setCurrentIndex(panel.first.findText("Dart"))
    panel.kind.setCurrentIndex(2)  # meets
    panel.second.setCurrentIndex(panel.second.findText("Monkey"))
    panel.axis.setCurrentIndex(panel.axis.findText("y"))
    panel.add_button.click()
    panel.kind.setCurrentIndex(1)  # reaches a velocity
    panel.axis.setCurrentIndex(panel.axis.findText("y"))
    panel.value.setText("0")
    panel.add_button.click()

    meeting, velocity = window.scene.watches()[1:]
    assert (meeting.kind, meeting.axis, velocity.kind, velocity.axis) == (
        "meeting",
        1,
        "velocity",
        1,
    )
    labels = [panel.list.item(i).text() for i in range(panel.list.count())]
    assert labels[1:] == ["Dart meets Monkey along y", "Dart reaches v_y = 0 m/s"]
    assert [panel.axis.itemText(i) for i in range(panel.axis.count())] == ["x", "y"]


def test_scheduled_changes_typed_component_by_component_burn_the_probe_sideways(window):
    window.new_scene(2)
    type_into(window.time_bar.step_size, "0.001")  # the preset's step
    window.bodies_panel.add_button.click()
    type_into(window.inspector.name, "Probe")
    type_into(window.inspector.components["v", 0], "10")
    editor = window.inspector.schedule_editor
    editor.when.setText("2")  # adds (0, 2) m/s^2 from 2 s until 7 s, as the preset does
    for field, text in zip(editor.becomes_components, ["0", "2"]):
        field.setText(text)
    editor.until.setText("7")
    editor.add_change.click()
    assert editor.schedule.rowCount() == 1
    text = editor.schedule.item(0, 1).text()
    assert "adds (0, 2) m/s^2" in text and "until 7 s" in text and "total (0, 2) m/s^2" in text
    window.set_stop_time("12")
    assert window.run_to_stop()

    preset_scene = built("sideways_burn")
    preset_scene.run()
    [probe], [preset_probe] = (
        readings.snapshot(s)["objects"] for s in (window.scene, preset_scene)
    )
    assert probe["x"] == preset_probe["x"] and probe["v"] == preset_probe["v"]


# --- reading two and three axes ------------------------------------------------------------


def test_the_relative_panel_reads_as_readings_relative(window):
    window.open_scene(built("river_crossing"))
    window.run_to_stop()
    window.readings_tabs.setCurrentWidget(window.relative_panel)
    ids = {body.name: body.id for body in window.scene.objects()}
    panel = window.relative_panel
    panel.of.setCurrentIndex(panel.of.findText("Boat"))
    panel.of.activated.emit(panel.of.currentIndex())
    panel.seen_from.setCurrentIndex(panel.seen_from.findText("Float"))
    panel.seen_from.activated.emit(panel.seen_from.currentIndex())

    seen = readings.relative(window.scene, of=ids["Boat"], seen_from=ids["Float"])
    assert panel.rows() == [
        ["relative v_x", figure_text(component_figure(seen["velocity"], 0), 12)],
        ["relative v_y", figure_text(component_figure(seen["velocity"], 1), 12)],
        ["speed", figure_text(seen["speed"], 12)],
        ["relative x", figure_text(component_figure(seen["position"], 0), 12)],
        ["relative y", figure_text(component_figure(seen["position"], 1), 12)],
        ["distance", figure_text(seen["distance"], 12)],
    ]
    assert panel.rows()[1][1] == "4 m/s" and panel.rows()[0][1] == "0 m/s"
    window.reset()  # the panel follows the scene
    assert panel.rows()[4][1] == figure_text(component_figure(
        readings.relative(window.scene, of=ids["Boat"], seen_from=ids["Float"])["position"], 1
    ), 12) == "0 m"  # fmt: skip

    window.load_preset("THROWN_UP")  # a line: BALL_DROP stands on the planet's pull and is a plane's (the Scene refuses it on a line)
    assert panel.rows() == [] and "Tier 1's" in panel.note.text()


def test_the_events_panel_gives_each_bodys_window_axis_by_axis(window):
    window.open_scene(built("monkey_and_hunter"))
    window.run_to_stop()
    [event] = readings.event_rows(window.scene)
    dart = event["bodies"][0]
    details = window.events_panel.details.text()
    assert "Dart meets Monkey along x (#1): validated" in details
    position = components_range_text(dart["x_window"], ["x", "y"], 8)
    assert f"Dart: position over the window {position}" in details
    assert components_range_text(dart["v_window"], ["v_x", "v_y"], 8) in details


def test_the_graphs_plot_the_component_chosen_beside_the_calculators_curve(window):
    window.open_scene(built("launch_45"))
    window.run_to_stop()
    [ball] = window.scene.objects()
    trace = window.scene.trace(ball.id)
    assert window.graph_component.currentText() == "y"  # heights first
    assert window.graphs._traces[ball.id]["x"] is trace.column("x", 1)
    assert window.graphs._titles == ["y (m)", "v_y (m/s)", "a_y (m/s²)"]

    window.graph_component.setCurrentIndex(0)
    assert window.graphs._traces[ball.id]["v"] is trace.column("v", 0)
    assert window.graphs._titles[1] == "v_x (m/s)"
    from viz.refresh import CALCULATOR_SAMPLES  # the curves sit on a fixed grid since eb0d4945 (it was 160 even samples)

    samples = readings.calculator_curve_grid(window.scene, ball.id, CALCULATOR_SAMPLES, {})
    assert window.graphs._calculator[ball.id] == [(t, x[0], v[0]) for t, x, v in samples]
    rect = window.graphs._plot_rects()[0]
    assert "x = " in window.graphs.hover_text(QPointF(rect.center()))
    assert "v_x = " in window.graphs.hover_text(QPointF(rect.center()))


def test_strobe_marks_and_the_csv_of_a_flat_run_come_from_the_record(window, tmp_path):
    window.open_scene(built("launch_45"))
    window.set_strobe("0.5")
    window.run_to_stop()
    [ball] = window.scene.objects()
    trace = window.scene.trace(ball.id)
    x, y = trace.column("x", 0), trace.column("x", 1)
    assert window._strobe_marks()[ball.id] == [(x[k * 500], y[k * 500]) for k in range(6)]
    path = tmp_path / "run.csv"
    window.export_csv(str(path))
    assert path.read_text(encoding="utf-8") == readings.history_csv(window.scene)
    assert path.read_text(encoding="utf-8").startswith("object,name,time_s,time_radius_s,x_m,")


# --- the views' controls --------------------------------------------------------------------


def test_clicking_a_body_in_the_plane_selects_it_and_the_wheel_zooms_about_the_pointer(window):
    window.open_scene(built("monkey_and_hunter"))
    QtWidgets.QApplication.processEvents()
    monkey = next(b.id for b in window.scene.objects() if b.name == "Monkey")
    spot = window.plane._screen_points()[monkey]
    QTest.mouseClick(window.plane, Qt.MouseButton.LeftButton, pos=spot.toPoint())
    assert window.selected == monkey

    before = window.plane.projection()
    held = before.to_world(200.0, 100.0)
    window.plane.wheelEvent(
        QWheelEvent(
            QPointF(200.0, 100.0), QPointF(200.0, 100.0), QPoint(0, 0), QPoint(0, 120),
            Qt.MouseButton.NoButton, Qt.KeyboardModifier.NoModifier,
            Qt.ScrollPhase.NoScrollPhase, False,
        )
    )  # fmt: skip
    after = window.plane.projection()
    assert after.scale > before.scale and after.to_world(200.0, 100.0) == pytest.approx(held)
    window.fit_view()
    assert window.plane.projection().scale == pytest.approx(before.scale)


def test_the_solid_view_turns_when_dragged_and_faces_the_scene_from_its_buttons(window):
    window.open_scene(built("kick_to_the_side"))
    solid = window.solid
    start = (solid.azimuth, solid.elevation)
    empty = QPoint(int(solid._drawn_width() - 40), solid.height() - 40)
    QTest.mousePress(solid, Qt.MouseButton.LeftButton, pos=empty)
    QTest.mouseMove(solid, empty + QPoint(-40, 20))
    QTest.mouseRelease(solid, Qt.MouseButton.LeftButton, pos=empty + QPoint(-40, 20))
    assert (solid.azimuth, solid.elevation) == (start[0] + 20.0, start[1] + 10.0)

    top = next(b for b in solid.buttons.findChildren(QtWidgets.QToolButton) if "Top" in b.text())
    top.click()
    assert (solid.azimuth, solid.elevation) == (0.0, 90.0)
    solid.side_button.click()
    assert not solid.show_side_views and not window.side_views_action.isChecked()
    assert not solid.grab().isNull()


def test_the_lessons_open_a_tier_1_preset_in_its_view_and_offer_no_new_scene(
    app, monkeypatch, tmp_path, tier1_presets
):
    import viz.lessons

    notes = tmp_path / "docs" / "notes" / "tier_notes"
    notes.mkdir(parents=True)
    shutil.copy(ROOT / "docs" / "notes" / "tier_notes" / "tier0.md", notes / "tier0.md")
    links = "\n".join(f"- [{p.name}](preset:{p.key})" for p in tier1_presets)
    (notes / "tier1.md").write_text(f"# Tier 1: vector kinematics\n\n{links}\n", encoding="utf-8")
    monkeypatch.setattr(viz.lessons, "ROOT", tmp_path)
    monkeypatch.setattr(viz.lessons, "NOTES", notes)

    lessons = viz.lessons.LessonsWindow()
    try:
        assert [lesson.tier for lesson in lessons.lessons] == [0, 1]
        kick = next(p for p in tier1_presets if p.view == "solid")
        assert lessons.load_preset(kick.key)
        assert lessons.scene_view() is lessons.solid and lessons.scene.axes == 3
        assert lessons.open_lesson(1) and lessons.scene_view() is lessons.solid  # a lesson's own
        lessons.load_preset(tier1_presets[0].key)
        assert lessons.scene_view() is lessons.plane
        assert lessons.new_scene_menu is None and not hasattr(lessons, "axes_actions")
        assert lessons.drawer.page("Readings") is lessons.readings_page
    finally:
        lessons.close()


def test_a_line_scene_offers_no_relative_motion_and_asks_no_axis(window):
    window.load_preset("CHASE")
    window.readings_tabs.setCurrentWidget(window.relative_panel)
    window.refresh()
    assert window.readings_tabs.currentWidget() is window.readings_panel
    assert not window.relative_panel.of.isEnabled()
    assert window.add_watch("position", [window.scene.objects()[0].id], "5", axis=1) is False
    assert "refused" in window.last_error and "a line has one axis" in window.last_error
    assert window.apply_vector(window.selected, "velocity", ["1", "2"]) is False
    assert window.apply_component(window.selected, "velocity", 0, "1") is False
    assert (
        readings.snapshot(window.scene)["objects"]
        == readings.snapshot(presets.load(presets.find_preset("CHASE")))["objects"]
    )
    assert inputs.UNIT_SYMBOLS["position"] == window.watches_panel.unit.text()
