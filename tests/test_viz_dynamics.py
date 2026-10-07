"""The sandbox at Tier 2: bodies with a mass, moved by forces, built and read.

A body with a mass added in the Bodies panel's form is the very body the
scene's add_body makes from the same numbers, and a line refuses one. A
named force set in the Inspector's Forces, typed by components or as a
length and an angle, is the scene's force by that name; ended there, the
scene has it no more. A force set as a pair through the Inspector acts
equal and opposite on the two bodies, and its end, scheduled there, ends
both. The planet and the uniform field chosen in the Environment panel are
the scene's, each in its own section, and the Scene holds both at once; a
new mass mid-run is refused, the scene unchanged and the refusal in the
status bar. A body with a mass has no acceleration fields: the Inspector
reads out the acceleration its forces give. The force arrows the views draw are the
snapshot's own forces, weight and net force, on one newton scale. Built
Tier 2 scenes (two masses falling together under Earth's field, a cart and
a car pushed by 200 N until 2 s, skaters pushing apart) run to their stops
in the window with every event validated, and the Readings give each body's
mass and net force. The net force has no graph of its own: the Trace records
x, v and a per step, and a(t), the net force over the mass, is plotted.

Run offscreen (QT_QPA_PLATFORM=offscreen); skipped where PySide6 is absent.
"""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from engine.tier0_kinematics_scalar.quantity import (  # noqa: E402
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)
from engine.tier1_vectors.vector import Vector2, Vector3  # noqa: E402
from engine.tier2_dynamics.units import KILOGRAM, NEWTON  # noqa: E402
from simulation import inputs, readings  # noqa: E402
from simulation.scene import Scene  # noqa: E402
from viz.formatting import body_label, figure_text  # noqa: E402
from viz.readings_panels import ReadingsPanel  # noqa: E402
from viz.space_view import OVERSHOOT  # noqa: E402

MS, MS2 = METRE_PER_SECOND, METRE_PER_SECOND_SQUARED
EARTH = Vector2(0.0 * MS2, decimal("-9.8", MS2))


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


def type_into(field, text):
    field.setText(text)
    field.editingFinished.emit()


def at(x="0", y="0"):
    return Vector2(decimal(x, METRE), decimal(y, METRE))


def moving(x="0", y="0"):
    return Vector2(decimal(x, MS), decimal(y, MS))


def newtons(x, y):
    return Vector2(decimal(x, NEWTON), decimal(y, NEWTON))


def kg(text):
    return decimal(text, KILOGRAM)


def values(figure):
    return [part["value"] for part in figure["components"]]


def body_named(window, name):
    return next(b for b in readings.snapshot(window.scene)["objects"] if b["name"] == name)


def id_of(window, name):
    return next(b.id for b in window.scene.objects() if b.name == name)


def falling():
    """Two masses dropped together from 20 m in Earth's field."""
    scene = Scene(step_size=decimal("0.001", SECOND), axes=2)
    scene.set_gravity(EARTH)
    light = scene.add_body("Light ball", x=at(y="20"), v=moving(), mass=kg("2"))
    heavy = scene.add_body("Heavy ball", x=at("1", "20"), v=moving(), mass=kg("10"))
    landings = [scene.watch_position(b.id, 0.0 * METRE, axis=1) for b in (light, heavy)]
    scene.stop_when(landings[1])
    return scene


def pushed():
    """A 20 kg cart and a 1000 kg car pushed by 200 N each; the push ends at 2 s."""
    scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
    cart = scene.add_body("Cart", x=at(), v=moving(), mass=kg("20"))
    car = scene.add_body("Car", x=at(y="5"), v=moving(), mass=kg("1000"))
    for body in (cart, car):
        scene.set_force(body.id, "push", newtons("200", "0"))
        scene.schedule_force(body.id, decimal("2", SECOND), "push", None)
    scene.watch_velocity(cart.id, decimal("10", MS), axis=0)
    scene.stop_at_time(decimal("3", SECOND))
    return scene


def skaters():
    """Two skaters pushing apart, 200 N each way, until 0.5 s."""
    scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
    light = scene.add_body("Light skater", x=at(), v=moving(), mass=kg("50"))
    heavy = scene.add_body("Heavy skater", x=at("1"), v=moving(), mass=kg("100"))
    scene.set_force_pair(heavy.id, light.id, "push", newtons("200", "0"))
    scene.schedule_force_pair(heavy.id, light.id, decimal("0.5", SECOND), "push", None)
    scene.watch_position(heavy.id, decimal("2", METRE), axis=0)
    scene.stop_at_time(decimal("2", SECOND))
    return scene


# --- adding a body with a mass --------------------------------------------------------------


def test_a_body_with_a_mass_added_in_the_bodies_panel_is_the_scenes_own_body(window):
    window.new_scene(2)
    panel = window.bodies_panel
    assert panel.new_body.isHidden()  # the form is put away until the Add menu asks for it
    panel.add_typed.trigger()  # Add, a body with a mass typed in full: the form opens
    assert not panel.new_body.isHidden() and panel.new_body.expanded
    assert panel.new_position[2].isHidden()
    panel.new_name.setText("Cart")
    panel.new_mass.setText("20")
    texts = ["0", "5", "0", "1.5", "0", "0"]  # x, y, z, v_x, v_y, v_z: z unused in a plane
    for field, text in zip(panel.new_position + panel.new_velocity, texts):
        field.setText(text)
    panel.add_massive_button.click()

    made = Scene(axes=2)
    made.add_body("Cart", x=at(y="5"), v=moving("1.5"), mass=kg("20"))
    assert readings.snapshot(window.scene)["objects"] == readings.snapshot(made)["objects"]
    [cart] = readings.snapshot(window.scene)["objects"]
    assert panel.list.item(0).text() == body_label(cart) == "Cart · 20 kg"
    assert window.selected == cart["id"] and window.windowTitle().endswith("Newtonian dynamics")

    window.new_scene(3)
    assert not panel.new_position[2].isHidden()
    panel.add_massive_button.click()
    [body] = readings.snapshot(window.scene)["objects"]
    assert body["x"]["axes"] == 3 and body["mass"]["value"] == 20.0

    window.new_scene(1)  # a line takes no body with a mass (A2.17)
    assert panel.new_body.isHidden() and not panel.add_massive.isEnabled()
    assert window.add_body("Ball") is False and window.scene.objects() == []
    assert "two or three axes" in window.last_error


def test_a_mass_that_is_no_mass_is_refused_and_changes_nothing(window):
    window.new_scene(2)
    for text in ("0", "-1", "heavy"):
        assert window.add_body("Cart", text) is False
        assert window.scene.objects() == [] and "refused" in window.last_error


# --- the Inspector of a body with a mass ----------------------------------------------------


def test_a_body_with_a_mass_has_its_mass_in_place_of_acceleration_fields(window):
    window.new_scene(2)
    cart = window.add_body("Cart", "20")
    window.set_force(cart, "push", ["200", "0"])
    inspector = window.inspector
    form = inspector.form

    assert not inspector.mass_section.isHidden() and form.isRowVisible(inspector.caused)
    assert not form.isRowVisible(inspector._component_rows["a"])
    assert not inspector.forces_section.isHidden()
    assert inspector.schedule_editor.adding.isHidden()
    assert inspector.mass.text() == "20"
    body = body_named(window, "Cart")
    assert inspector.caused.text().startswith(figure_text(body["a"], 6, ranges=False))
    assert figure_text(body["a"], 12) in inspector.caused.toolTip()  # its range, on hover
    assert values(body["a"]) == [10.0, 0.0]
    assert window.apply_component(cart, "acceleration", 0, "3") is False
    assert "accelerated by forces" in window.last_error
    shown = dict(inspector.value_rows())
    assert shown["mass m"] == figure_text(body["mass"], 12)
    assert shown["net force F"] == figure_text(body["net_force"], 12)
    assert shown["weight m g"] == "none: no field"

    kinematic = window.add_object("Ball")  # a body whose acceleration is given: as before
    assert window.selected == kinematic
    assert form.isRowVisible(inspector._component_rows["a"])
    assert inspector.mass_section.isHidden() and inspector.forces_section.isHidden()
    assert not inspector.schedule_editor.adding.isHidden()


def test_a_named_force_set_and_ended_in_the_inspector_is_the_scenes_force(window):
    window.new_scene(2)
    cart = window.add_body("Cart", "20")
    inspector = window.inspector.forces_editor
    inspector.force_name.setText("push")
    for field, text in zip(inspector.force_components, ["200", "0"]):
        field.setText(text)
    inspector.set_force_button.click()

    [(name, force)] = window.scene.forces(cart).items()
    assert name == "push"
    assert readings.figure(force) == readings.figure(inputs.entered_vector("force", ["200", "0"]))
    body = body_named(window, "Cart")
    net, magnitude = body["net_force"], body["net_force"]["magnitude"]
    assert inspector.rows() == [
        ["push", figure_text(body["forces"]["push"], 8, ranges=False), "200 N"],
        ["weight m g", "none (no field)", "-"],
        ["net force", figure_text(net, 8, ranges=False), figure_text(magnitude, 8, ranges=False)],
    ]
    assert inspector.forces.item(2, 1).toolTip() == figure_text(net, 8)  # the range, on hover

    inspector.force_length.setText("100")  # the same force, edited as a length and an angle
    inspector.force_angles[0].setText("90")
    inspector.set_force_by_angles.click()
    typed = inputs.entered_by_angles("force", "100", ["90"])
    assert readings.figure(window.scene.forces(cart)["push"]) == readings.figure(typed)

    inspector.force_name.setText("wind")
    inspector.end_force_button.click()  # no force by that name: nothing to end
    assert "no force named 'wind'" in window.last_error and len(window.scene.forces(cart)) == 1
    inspector.force_name.setText("")
    inspector.set_force_button.click()
    assert "a force needs a name" in window.last_error

    inspector.forces.cellClicked.emit(0, 0)  # the table's row gives the force to edit
    assert inspector.force_name.text() == "push"
    inspector.end_force_button.click()
    assert window.scene.forces(cart) == {} and inspector.rows()[0][0] == "weight m g"


def test_a_force_pair_set_through_the_inspector_is_equal_and_opposite(window):
    window.new_scene(2)
    window.set_step_size("0.01")
    light = window.add_body("Light skater", "50")
    heavy = window.add_body("Heavy skater", "100", ["1", "0"])
    inspector = window.inspector.forces_editor
    assert window.selected == heavy
    partner = inspector.force_partner
    assert [partner.itemText(i) for i in range(partner.count())] == [
        "this body alone",
        "it and, opposite, Light skater",
    ]
    partner.setCurrentIndex(partner.findData(light))
    inspector.force_name.setText("push")
    for field, text in zip(inspector.force_components, ["200", "0"]):
        field.setText(text)
    inspector.set_force_button.click()
    inspector.force_when.setText("0.5")  # the pair ends together, at 0.5 s
    inspector.end_force_button.click()

    on_heavy = readings.figure(window.scene.forces(heavy)["push"])
    on_light = readings.figure(window.scene.forces(light)["push"])
    assert values(on_heavy) == [200.0, 0.0] and values(on_light) == [-200.0, 0.0]
    assert [c["radius"] for c in on_heavy["components"]] == [
        c["radius"] for c in on_light["components"]
    ]
    assert [row["force"] for row in readings.schedule_rows(window.scene)] == [None, None]
    assert window.inspector.schedule_editor.schedule.item(0, 1).text() == "push ends"
    assert window.inspector.schedule_section.header.text() == "Scheduled changes of force"
    window.set_stop_time("2")
    assert window.run_to_stop()

    made = skaters()
    made.run()
    for name in ("Light skater", "Heavy skater"):
        built = body_named(window, name)
        coded = next(b for b in readings.snapshot(made)["objects"] if b["name"] == name)
        assert built["x"] == coded["x"] and built["v"] == coded["v"]
    assert values(body_named(window, "Light skater")["v"])[0] == pytest.approx(-2.0, abs=1e-12)
    assert values(body_named(window, "Heavy skater")["v"])[0] == pytest.approx(1.0, abs=1e-12)


def test_a_mass_typed_mid_run_is_refused_and_the_scene_is_unchanged(window):
    window.new_scene(2)
    window.add_body("Block", "2")
    type_into(window.inspector.mass, "4")  # at the start: choosing the body
    assert body_named(window, "Block")["mass"]["value"] == 4.0
    window.step_once()
    before = readings.snapshot(window.scene)

    type_into(window.inspector.mass, "5")
    assert window.last_error.startswith("The mass refused")
    assert "chosen before a run" in window.last_error
    assert readings.snapshot(window.scene) == before
    assert window.inspector.mass.text() == "4"
    window.reset()  # back at the start, the mass may be chosen again
    type_into(window.inspector.mass, "5")
    assert body_named(window, "Block")["mass"]["value"] == 5.0


# --- the field ------------------------------------------------------------------------------


def test_the_planet_and_the_uniform_field_are_chosen_in_the_environment_panel(window):
    window.new_scene(2)
    env = window.environment_panel
    choice = env.planet_choice
    assert env.planet.isEnabled() and choice.currentData() is None
    choice.activated.emit(choice.findData("earth"))  # the Earth's real pull, G M / r^2
    assert window.scene.planet == "earth" and window.scene.gravity is None
    assert choice.currentData() == "earth" and env.planet.summary.text().startswith("the Earth")

    window.new_scene(3)
    choice.activated.emit(choice.findData("moon"))
    assert window.scene.planet == "moon"
    for line, text in zip(env.uniform_components, ["0", "-3.71", "0"]):
        line.setText(text)
    env.uniform_button.click()  # a uniform field, typed by its components, beside the Moon
    assert window.scene.planet == "moon" and window.scene.gravity is not None
    choice.activated.emit(choice.findData(None))  # the Moon taken away, the uniform field kept
    assert window.scene.planet is None
    summary = f"g = {figure_text(readings.figure(window.scene.gravity), 6, ranges=False)}"
    assert env.uniform.summary.text() == summary
    assert window.add_body("Probe", "3")
    header = window.readings_panel.clock.text()
    assert f"field g = {figure_text(readings.snapshot(window.scene)['gravity'])}" in header
    assert values(body_named(window, "Probe")["weight"]) == pytest.approx([0.0, -11.13, 0.0])

    window.step_once()  # a field of the environment changes at any moment (A5.15)
    assert choice.isEnabled()  # set_gravity is code's one choice of pull, the others taken away
    assert window.set_gravity("earth") and window.scene.planet == "earth"
    assert window.scene.gravity is None
    weight = values(body_named(window, "Probe")["weight"])  # m g at its place, 3 kg
    assert weight[1] == pytest.approx(-29.4607, abs=1e-3)
    assert window.set_gravity("none") and window.scene.gravity is None
    assert window.scene.planet is None

    window.new_scene(1)  # a line has no field
    assert not env.line_note.isHidden() and not env.planet.isEnabled()
    assert window.set_gravity("earth") is False and "two or three axes" in window.last_error
    assert window.set_planet("earth") is False


# --- the views and the readings -------------------------------------------------------------


def test_the_force_arrows_drawn_are_the_snapshots_forces_weight_and_net_force(window):
    scene = falling()
    light = next(b for b in scene.objects() if b.name == "Light ball")
    scene.set_force(light.id, "wind", newtons("3", "0"))
    ball = scene.add_object("Kinematic ball", x=at("2", "20"), v=moving(), a=EARTH)
    window.open_scene(scene)
    view = window.plane
    snapshot = readings.snapshot(window.scene)

    for body in snapshot["objects"]:
        arrows = view.force_arrows[body["id"]]
        if body["id"] == ball.id:
            assert arrows == []  # no mass, no forces drawn
            continue
        assert arrows == [("force", n, f) for n, f in body["forces"].items()] + [
            ("weight", "weight", body["weight"]),
            ("net", "net force", body["net_force"]),
        ]
    sizes = [f["magnitude"]["value"] for arrows in view.force_arrows.values() for *_, f in arrows]
    assert max(sizes) == pytest.approx(98.0)  # the heavy ball's weight sets the one scale:
    assert view.force_reference == 100.0 and max(sizes) <= OVERSHOOT * view.force_reference
    assert not view.grab().isNull()

    window.force_arrows_action.trigger()  # View > Force arrows, off
    assert not view.show_forces and not window.solid.show_forces
    window.force_arrows_action.trigger()
    assert view.show_forces and window.solid.show_forces


def test_a_solid_scene_draws_its_forces_too(window):
    scene = Scene(step_size=decimal("0.01", SECOND), axes=3)
    scene.set_gravity(Vector3(0.0 * MS2, decimal("-9.8", MS2), 0.0 * MS2))
    up = Vector3(0.0 * METRE, decimal("10", METRE), 0.0 * METRE)
    still = Vector3(0.0 * MS, 0.0 * MS, 0.0 * MS)
    ball = scene.add_body("Ball", x=up, v=still, mass=kg("2"))
    wind = Vector3(0.0 * NEWTON, 0.0 * NEWTON, decimal("8", NEWTON))
    scene.set_force(ball.id, "wind", wind)
    window.open_scene(scene)

    assert window.scene_view() is window.solid
    [body] = readings.snapshot(window.scene)["objects"]
    assert [kind for kind, *_ in window.solid.force_arrows[ball.id]] == ["force", "weight", "net"]
    assert values(body["net_force"]) == pytest.approx([0.0, -19.6, 8.0])
    assert not window.solid.grab().isNull()


def test_the_readings_give_each_bodys_mass_and_net_force(window):
    scene = pushed()
    scene.add_object("Marker", x=at("0", "9"), v=moving(), a=Vector2(0.0 * MS2, 0.0 * MS2))
    window.open_scene(scene)
    window.readings_panel.set_ranges(True)
    headings = ReadingsPanel.headings(2, masses=True)
    assert headings[-4:-1] == ["mass", "net force (F_x, F_y)", "length |F|"]
    assert headings[-1] == "momentum (p_x, p_y)"  # Tier 4's column, last
    assert ReadingsPanel.headings(2) == headings[:-4]  # Tier 1's columns, unchanged
    rows = window.readings_panel.rows()
    for row, body in zip(rows, readings.snapshot(window.scene)["objects"]):
        if "mass" in body:
            net = body["net_force"]
            assert row[-4:-1] == [
                figure_text(body["mass"], 9),
                figure_text(net, 9),
                figure_text(net["magnitude"], 9),
            ]
            assert row[-1] == figure_text(body["momentum"], 9)
        else:
            assert row[-4:] == ["-", "-", "-", "-"]
    assert rows[0][-3] == "(200, 0) N"
    assert "field g: none" in window.readings_panel.clock.text()


@pytest.mark.parametrize("build", [falling, pushed, skaters])
def test_a_built_tier_2_scene_runs_to_its_stop_with_its_events_validated(window, build):
    window.open_scene(build())
    assert window.scene_view() is window.plane
    assert window.run_to_stop()
    window.readings_panel.set_ranges(True)

    events = readings.event_rows(window.scene)
    rows = window.events_panel.rows()
    assert len(rows) == len(events) > 0 and all(row[5] == "validated" for row in rows)
    snapshot = readings.snapshot(window.scene)
    for row, body in zip(window.readings_panel.rows(), snapshot["objects"]):
        assert row[0] == body["name"] and row[1] == figure_text(body["x"], 9) and row[6] == "yes"
        assert row[10] == figure_text(body["mass"], 9)
    assert not window.plane.grab().isNull() and not window.graphs.grab().isNull()


def test_the_cart_and_car_pushed_until_2s_reach_20_and_0_4_m_per_s(window):
    window.open_scene(pushed())
    assert window.run_to_stop()
    cart, car = (body_named(window, name) for name in ("Cart", "Car"))
    assert values(cart["v"])[0] == pytest.approx(20.0, abs=1e-9)
    assert values(car["v"])[0] == pytest.approx(0.4, abs=1e-12)
    assert values(cart["net_force"]) == [0.0, 0.0]  # the push has ended: each coasts
    window.select(id_of(window, "Cart"))
    assert [row["force"] for row in readings.schedule_rows(window.scene, window.selected)] == [None]
    assert window.inspector.schedule_editor.schedule.item(0, 1).text() == "push ends"


def test_the_cart_and_car_built_in_the_sandbox_run_as_the_scene_built_in_code(window):
    window.new_scene(2)
    window.set_step_size("0.01")
    panel, inspector = window.bodies_panel, window.inspector.forces_editor
    panel.add_typed.trigger()  # the form stays open for the second body
    for name, mass, y in (("Cart", "20", "0"), ("Car", "1000", "5")):
        panel.new_name.setText(name)
        panel.new_mass.setText(mass)
        panel.new_position[1].setText(y)
        panel.add_massive_button.click()
        inspector.force_name.setText("push")
        for field, text in zip(inspector.force_components, ["200", "0"]):
            field.setText(text)
        inspector.force_when.setText("")
        inspector.set_force_button.click()
        inspector.force_when.setText("2")
        inspector.end_force_button.click()
    window.add_watch("velocity", [id_of(window, "Cart")], "10", axis=0)
    window.set_stop_time("3")
    assert window.run_to_stop()

    made = pushed()
    made.run()
    assert readings.event_rows(window.scene) == readings.event_rows(made)
    for name in ("Cart", "Car"):
        coded = next(b for b in readings.snapshot(made)["objects"] if b["name"] == name)
        assert body_named(window, name)["x"] == coded["x"]
        assert body_named(window, name)["v"] == coded["v"]


def test_the_third_law_box_turns_the_reaction_off_before_a_run_and_says_why(window):
    window.new_scene(2)
    light = window.add_body("Light skater", "50")
    heavy = window.add_body("Heavy skater", "100", ["1", "0"])
    window.scene.set_force_pair(heavy, light, "push", newtons("200", "0"))
    window.refresh()
    window._raise_panel("Environment")  # the Environment's Third law section holds the box
    window.environment_panel.third_law.set_expanded(True)
    box = window.environment_panel.third_law_box
    assert box.isVisible() and box.isChecked() and box.isEnabled()
    box.click()  # off: the push acts on the heavy skater alone (A2.19)
    assert window.scene.third_law is False and not box.isChecked()
    assert window.environment_panel.third_law.summary.text().startswith("off")  # seen folded
    assert "push" not in window.scene.forces(light)
    assert window.scene.laws()["momentum"][0] is False
    box.click()  # on again: the reaction is made once more (A2.18)
    assert values(readings.figure(window.scene.forces(light)["push"])) == [-200.0, 0.0]
    window.step_once()
    assert not box.isEnabled() and "Reset" in box.toolTip()
    assert window.set_third_law(False) is False and "A2.19" in window.last_error


def test_the_frame_tab_reads_the_scene_from_a_body_and_counts_its_forces(window):
    window.new_scene(2)
    window.set_gravity("earth")
    window.add_body("Elevator", "1000", ["0", "100"])
    window.add_body("Apple", "0.2", ["0", "101.5"])
    panel = window.frame_panel
    window.refresh()
    assert panel.rider.currentData() is None and "inertial" in panel.heading.text()
    panel.rider.activated.emit(panel.rider.findText("riding Elevator"))
    assert window.scene.frame is not None and panel.counted.isChecked()
    assert "hold for every body" in panel.heading.text()
    assert [row[0] for row in panel.rows()] == ["Elevator", "Apple"]
    panel.counted.click()  # uncounted: the weights act on bodies that do not fall
    assert window.scene.fictitious_forces is False
    assert "fail for Elevator, Apple" in panel.heading.text()
    assert {row[-1] for row in panel.rows()} == {"no"}


def test_a_body_on_the_earth_names_the_planets_turning_the_scene_leaves_out(window):
    """A5.27: the inspector and the Planet section show the bound on what the planet's
    turning would add, read from the snapshot's turning_left_out."""
    window.load_preset("MASSES_FALL_TOGETHER")
    body = next(b for b in readings.snapshot(window.scene)["objects"] if b["id"] == window.selected)
    assert body["turning_left_out"] is not None
    for note in (window.inspector.turning_note, window.environment_panel.turning_note):
        assert not note.isHidden() and "A5.27" in note.text() and "m/s" in note.text()
    window.new_scene(2)
    window.refresh()
    assert window.environment_panel.turning_note.isHidden()


def test_the_plane_is_drawn_from_the_chosen_frame(window):
    """A2.20, A6.13: the merry-go-round's ball runs straight on the ground and curves on the
    ride; the elevator's apple floats where it was let go. The view only reads the frame."""
    window.load_preset("BALL_ACROSS_A_MERRY_GO_ROUND")
    assert window.run_to_stop()
    plane = window.plane
    ball = next(b.id for b in window.scene.objects() if b.name == "Ball")
    assert plane.drawn_in == {
        "rider": "Merry-go-round",
        "turning": True,
        "counted": True,
        "origin": window.scene.frame["rider"],
    }
    curved = plane._paths[ball]
    assert curved[0] == pytest.approx((-2.0, 0.0)) and max(y for _, y in curved) > 0.4
    assert not plane.has_ground and not plane._watches
    window.frame_panel.drawn.click()  # the scene's own frame: a straight line
    assert plane.drawn_in is None and window.draw_in_frame is False
    assert {round(y, 12) for _, y in plane._paths[ball]} == {0.0}
    window.frame_panel.drawn.click()
    window.load_preset("APPLE_IN_A_FALLING_ELEVATOR")
    assert window.run_to_stop()
    apple = next(b for b in plane._bodies if b["name"] == "Apple")
    assert values(apple["x"])[1] == pytest.approx(1.5, abs=1e-5)  # floats, the tide aside
    assert {kind for kind, _, _ in plane.force_arrows[apple["id"]]} >= {"weight", "frame"}
    assert {round(y, 4) for _, y in plane._paths[apple["id"]]} == {1.5}


def plain(vector):
    """A vector of the scene's, as its values."""
    return [part.value for part in vector]


def drag_in(view, start, end):
    """A press at `start`, a move and a release at `end`, in view pixels."""
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtTest import QTest

    start, end = start.toPoint(), end.toPoint()
    QTest.mousePress(view, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, start)
    QTest.mouseMove(view, QPoint((start.x() + end.x()) // 2, (start.y() + end.y()) // 2))
    QTest.mouseMove(view, end)
    QTest.mouseRelease(view, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, end)
    QtWidgets.QApplication.processEvents()


def turned_ride(window, steps=50):
    """The merry-go-round preset, stepped until its axes stand at a quarter radian or more."""
    window.load_preset("BALL_ACROSS_A_MERRY_GO_ROUND")
    for _ in range(steps):
        window.step_once()
    QtWidgets.QApplication.processEvents()
    ball = next(b.id for b in window.scene.objects() if b.name == "Ball")
    return window.plane, ball, window.scene.frame["rider"]


def drawn_place(plane, object_id):
    body = next(b for b in plane._bodies if b["id"] == object_id)
    return values(body["x"])


def test_a_body_dragged_in_a_turning_frame_lands_where_the_frame_draws_it(window):
    """A6.13: the drag is read back through simulation.frames.in_scene, so the ball drawn
    under the pointer stands, in the scene, at X + R x' for the axes' angle then."""
    from PySide6.QtCore import QPointF

    plane, ball, ride = turned_ride(window)
    scale = plane.projection().scale
    before = drawn_place(plane, ball)
    start = plane._screen_points()[ball]
    drag_in(plane, start, start + QPointF(60, -40))
    after = drawn_place(plane, ball)
    assert after[0] == pytest.approx(before[0] + 60 / scale, abs=2 / scale)
    assert after[1] == pytest.approx(before[1] + 40 / scale, abs=2 / scale)
    theta = window.scene.reading(ride).x  # the ride sits at the origin; its angle is the spin's
    angle = float(window.scene.get_object(ride).particle.orientation.value)
    assert angle > 0.4
    placed = plain(window.scene.reading(ball).x)
    import math

    turned = (
        math.cos(angle) * after[0] - math.sin(angle) * after[1],
        math.sin(angle) * after[0] + math.cos(angle) * after[1],
    )  # R x', read here to check the scene's own place
    assert placed == pytest.approx(turned, abs=1e-6)
    assert plain(theta) == [0.0, 0.0]  # the rider stays at the scene's origin


def test_the_rider_of_a_frame_is_selected_by_a_click_and_moved_by_no_drag(window):
    from PySide6.QtCore import QPointF

    plane, ball, ride = turned_ride(window)
    start = plane._screen_points()[ride]
    drag_in(plane, start, start + QPointF(50, 50))
    assert window.selected == ride
    assert plain(window.scene.reading(ride).x) == [0.0, 0.0]
    assert plain(window.scene.reading(ride).v) == [0.0, 0.0]
    assert not [r for r in plane._rings if r.object_id == ride and r.role == "velocity"]


def test_the_velocity_ring_in_a_turning_frame_sets_the_velocity_the_frame_reads(window):
    from simulation import frames as chosen_frames

    plane, ball, ride = turned_ride(window)
    window.select(ball)
    QtWidgets.QApplication.processEvents()
    from viz.vector_arrows import ARROW

    [ring] = [r for r in plane._rings if r.object_id == ball and r.role == "velocity"]
    per_unit = ARROW / plane.speed_reference
    from PySide6.QtCore import QPointF

    drag_in(plane, ring.spot, ring.base + QPointF(0, -1 * per_unit))  # v' = (0, 1) m/s
    seen = chosen_frames.drawn(window.scene)[ball]["v"]
    assert plain(seen) == pytest.approx([0.0, 1.0], abs=2 / per_unit)
    assert plain(window.scene.reading(ball).v) != pytest.approx([0.0, 1.0], abs=0.1)


def test_set_at_rest_and_add_a_body_follow_the_frame_the_plane_is_drawn_from(window):
    from simulation import frames as chosen_frames

    plane, ball, ride = turned_ride(window)
    window.set_at_rest(ball)
    seen = chosen_frames.drawn(window.scene)[ball]["v"]
    assert plain(seen) == pytest.approx([0.0, 0.0], abs=1e-9)  # at rest as the frame reads it
    assert plain(window.scene.reading(ball).v) != [
        0.0,
        0.0,
    ]  # the scene's body moves with the ride
    window._add_here(["1", "0.5"], True)  # a body at x' = (1, 0.5) m of the frame
    added = window.selected
    assert added not in (ball, ride)
    assert plain(chosen_frames.drawn(window.scene)[added]["x"]) == pytest.approx(
        [1.0, 0.5], abs=1e-9
    )
    assert plain(window.scene.reading(added).v) == [0.0, 0.0]  # at rest in the scene
    window.frame_panel.drawn.click()  # drawn in the scene's own frame: the plain edit again
    window.set_at_rest(ball)
    assert plain(window.scene.reading(ball).v) == [0.0, 0.0]
