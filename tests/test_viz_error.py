"""The sandbox's Error tab and Compare's errors: forward Euler's error, shown.

Under the graphs, the Error tab draws the selected body's simulated position
and velocity less the calculator's at every step, with the range the step
declared, as the simulation reads them (readings.error_history). Compare, at
several step sizes, gives each run's position error at its end beside the
error declared, and its ratio to the error at the smallest step: in
proportion to the step. Every number is the simulation's.

Run offscreen (QT_QPA_PLATFORM=offscreen); skipped where PySide6 is absent.
"""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from simulation import readings  # noqa: E402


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


def test_the_error_tab_draws_the_readings_error_history(window):
    window.load_preset("EULER_ERROR_GROWS")
    window.run_to_stop()
    [car] = window.scene.objects()
    window.select(car.id)
    window.graph_tabs.setCurrentWidget(window.error_graph)
    window.refresh()
    history = readings.error_history(window.scene, car.id)

    for role in ("x", "v"):
        assert window.error_graph.series(role) == [
            (row["time"], row[f"{role}_error"][0]["value"], row[f"{role}_error"][0]["radius"])
            for row in history
        ]
    assert abs(window.error_graph.series("x")[-1][1] + 1.0) < 1e-9  # 1 m behind at 10 s
    window.error_graph.grab()


def test_the_error_tab_follows_the_component_the_graphs_plot(window):
    window.load_preset("LAUNCH_45")
    window.run_to_stop()
    [ball] = window.scene.objects()
    window.select(ball.id)
    window.graph_tabs.setCurrentWidget(window.error_graph)
    window.graph_component.setCurrentIndex(window.graph_component.findData(1))
    window.refresh()
    history = readings.error_history(window.scene, ball.id)

    assert window.error_graph.series("x")[-1][1] == history[-1]["x_error"][1]["value"]


def test_compare_gives_each_runs_error_at_its_end_in_proportion_to_the_step(window):
    window.load_preset("EULER_ERROR_GROWS")
    window.compare("0.1, 0.05, 0.01, 0.001")
    rows = window.compare_panel.error_rows()
    errors = window.position_errors(window.comparisons)

    assert len(rows) == 4 and [round(e["error"], 9) for e in errors] == [-1.0, -0.5, -0.1, -0.01]
    assert [row[4] for row in rows] == ["100×", "50×", "10×", "1×"]
    assert all(abs(e["error"]) <= e["declared"] for e in errors)


def _pushed_bob(push_y):
    """Blumenau's bob run to 0.25 s, a 1 N push set on it (along x, or along y off its line)."""
    from engine.tier0_kinematics_scalar.quantity import SECOND, decimal
    from engine.tier1_vectors.vector import Vector2
    from engine.tier2_dynamics.units import NEWTON
    from simulation import presets

    scene = presets.load(presets.find_preset("FOUCAULT_PENDULUM_AT_BLUMENAU"))
    bob = next(o for o in scene.objects() if o.name == "Bob")
    scene.stop_at_time(decimal("0.25", SECOND))
    assert scene.run()
    along = Vector2(0.0 * NEWTON, decimal("1", NEWTON))
    push = along if push_y else Vector2(decimal("1", NEWTON), 0.0 * NEWTON)
    scene.set_force(bob.id, "push", push)
    scene.stop_at_time(decimal("0.5", SECOND))
    assert scene.run()
    return scene, bob


def test_the_error_tab_names_the_time_a_held_bodys_form_ended_off_its_line(window, app):
    """A9.25: a push off the line ends the closed form; the stretch before is drawn, and the
    tab says when the form ended."""
    scene, bob = _pushed_bob(push_y=True)
    window.open_scene(scene)
    window.select(bob.id)
    window.graph_tabs.setCurrentWidget(window.error_graph)
    window.refresh()
    app.processEvents()
    kind, cause, ended = readings.closed_form_gap(scene, bob.id)
    assert kind == "ended" and cause[0] == "A9.25" and ended == pytest.approx(0.25, abs=1e-9)
    assert window.error_graph.series("x")  # the stretch before the push is drawn
    assert "closed form ended at t = 0.25 s" in window.error_graph._footnote
    assert "off every line" in window.error_graph._footnote and "(A9.25)" in window.error_graph._footnote
    assert "gravitation" not in window.error_graph._footnote
    window.error_graph.grab()


def test_a_held_body_that_stays_on_its_line_has_no_reason_given(window, app):
    scene, bob = _pushed_bob(push_y=False)
    window.open_scene(scene)
    window.select(bob.id)
    window.graph_tabs.setCurrentWidget(window.error_graph)
    window.refresh()
    assert readings.closed_form_gap(scene, bob.id) is None
    assert window.error_graph._footnote is None


def _spring_scene(**options):
    """A 1 kg body at (1.1, 0) m on a 100 N/m spring from the origin, rest length 1 m;
    -1 kg with A2.2 bent where `runaway` is set."""
    from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
    from engine.tier1_vectors.vector import Vector2
    from engine.tier2_dynamics.units import KILOGRAM
    from engine.tier9_oscillation.units import STIFFNESS
    from simulation.scene import Scene

    scene = Scene()
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_integrator("velocity verlet")
    zero = 0.0 * METRE_PER_SECOND
    if options.get("runaway"):
        scene.bend("A2.2", "either")
    body = scene.add_body(
        "Block",
        x=Vector2(decimal("1.1", METRE), 0.0 * METRE),
        v=Vector2(zero, options.get("sideways", zero)),
        mass=decimal("-1" if options.get("runaway") else "1", KILOGRAM),
    )
    if options.get("negative"):
        scene.bend("A9.1", "either sign")
    k = "-100" if options.get("negative") else "100"
    scene.add_spring(
        "Spring", body.id, decimal(k, STIFFNESS), anchor=Vector2(0.0 * METRE, 0.0 * METRE),
        rest_length=decimal("1", METRE), cubic=options.get("cubic"),
    )  # fmt: skip
    return scene, body


def _show(window, scene, body):
    window.open_scene(scene)
    window.select(body.id)
    window.graph_tabs.setCurrentWidget(window.error_graph)
    window.refresh()


def test_a_held_body_not_yet_stepped_waits_for_its_first_stretch(window):
    scene, body = _spring_scene()
    assert readings.closed_form_gap(scene, body.id) == ("unstepped", None, None)
    _show(window, scene, body)
    assert "closed form begins at the first step" in window.error_graph._note
    assert "no closed-form" not in window.error_graph._note


def test_between_stretches_the_next_step_begins_a_new_one(window):
    from engine.tier0_kinematics_scalar.quantity import decimal
    from engine.tier1_vectors.vector import Vector2
    from engine.tier2_dynamics.units import NEWTON

    scene, bob = _pushed_bob(push_y=False)
    scene.set_force(bob.id, "push", Vector2(decimal("2", NEWTON), 0.0 * NEWTON))  # paused
    kind, cause, ended = readings.closed_form_gap(scene, bob.id)
    assert kind == "between" and cause is None and ended == pytest.approx(0.5, abs=1e-9)
    _show(window, scene, bob)
    assert "begins at the next step" in window.error_graph._footnote
    assert "push took it" not in window.error_graph._footnote
    scene.step()
    assert readings.closed_form_gap(scene, bob.id) is None  # the new stretch holds


def test_the_words_for_an_anchor_reached_name_it():
    from viz.refresh import error_words

    note, footnote = error_words("Block", ("anchor", None, 0.31))
    assert "anchor" in note and "A9.25" in footnote and "0.31" in footnote


def test_a_body_whose_place_spans_its_springs_anchor_shows_the_anchor_reached(window):
    """A body at 0.5 +/- 1 mm from its spring's anchor, a second body keeping its own form:
    the first step reaches the anchor, the body's form ends there (A9.25) and the tab shows the form ending there."""
    from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, Quantity, decimal
    from engine.tier1_vectors.vector import Vector2
    from engine.tier2_dynamics.units import KILOGRAM
    from engine.tier9_oscillation.units import STIFFNESS

    scene, body = _spring_scene()
    body.particle.x = Vector2(Quantity(0.0005, METRE, 0.001), 0.0 * METRE)
    body.particle.v = Vector2(decimal("1", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND)
    calm = scene.add_body(
        "Calm", x=Vector2(decimal("5", METRE), decimal("3", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND), mass=decimal("1", KILOGRAM),
    )  # fmt: skip
    scene.add_spring(
        "Other", calm.id, decimal("100", STIFFNESS),
        anchor=Vector2(decimal("4", METRE), decimal("3", METRE)), rest_length=decimal("0", METRE),
    )  # fmt: skip
    scene.step()
    assert readings.closed_form_gap(scene, calm.id) is None
    assert readings.closed_form_gap(scene, body.id) == ("anchor", None, 0.0)
    _show(window, scene, body)
    assert "reached a spring's anchor" in window.error_graph._footnote


@pytest.mark.parametrize(
    "options, identifier, words",
    [
        ({"cubic": "1e4"}, "A9.24", "cubic spring"),
        ({"sideways": "1"}, "A9.25", "off every line"),
        ({"negative": True}, "A9.1", "stiffness of zero or below"),
        ({"runaway": True}, "A2.2", "mass that may be below zero"),
    ],
)
def test_each_cause_of_never_having_a_form_is_read_from_the_state(window, options, identifier, words):
    from engine.tier0_kinematics_scalar.quantity import METRE_PER_SECOND, decimal
    from engine.tier9_oscillation.units import CUBIC_STIFFNESS

    if "cubic" in options:
        options = {"cubic": decimal(options["cubic"], CUBIC_STIFFNESS)}
    if "sideways" in options:
        options = {"sideways": decimal(options["sideways"], METRE_PER_SECOND)}
    scene, body = _spring_scene(**options)
    scene.step()
    kind, cause, ended = readings.closed_form_gap(scene, body.id)
    assert kind == "never" and ended is None
    assert cause[0] == identifier and words in cause[1]
    _show(window, scene, body)
    assert f"({identifier})" in window.error_graph._note and words in window.error_graph._note
    assert "gravitation" not in window.error_graph._note


def test_a_contact_two_drives_and_a_second_body_are_named():
    from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, decimal
    from engine.tier1_vectors.vector import Vector2
    from engine.tier2_dynamics.units import KILOGRAM, NEWTON
    from engine.tier9_oscillation.units import PER_SECOND, STIFFNESS

    amplitude = Vector2(decimal("1", NEWTON), 0.0 * NEWTON)

    scene, body = _spring_scene()
    scene.set_driving_force(body.id, "One", amplitude, decimal("3", PER_SECOND))
    scene.set_driving_force(body.id, "Two", amplitude, decimal("5", PER_SECOND))
    found = readings.closed_form_gap(scene, body.id)
    assert found[0] == "never" and found[1][0] == "A9.25" and "more than one drive" in found[1][1]

    scene, body = _spring_scene()
    other = scene.add_body(
        "Other", x=Vector2(decimal("2", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND), mass=decimal("1", KILOGRAM),
    )  # fmt: skip
    scene.add_spring("Link", body.id, decimal("50", STIFFNESS), second_id=other.id)
    found = readings.closed_form_gap(scene, body.id)
    assert found[1][0] == "A9.25" and "another body" in found[1][1]

    scene, body = _spring_scene()
    scene.add_contact_spring(
        "Contact", body.id, decimal("0.5", METRE), anchor=Vector2(0.0 * METRE, 0.0 * METRE),
        law="hooke", stiffness=decimal("1000", STIFFNESS),
    )  # fmt: skip
    found = readings.closed_form_gap(scene, body.id)
    assert found[1][0] == "A9.12" and "contact" in found[1][1]
