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
    assert readings.closed_form_gap(scene, bob.id) == ("ended", pytest.approx(0.25, abs=1e-9))
    assert window.error_graph.series("x")  # the stretch before the push is drawn
    assert "closed form ended at t = 0.25 s" in window.error_graph._footnote
    assert "off its line" in window.error_graph._footnote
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
