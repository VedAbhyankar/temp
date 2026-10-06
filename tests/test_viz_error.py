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
