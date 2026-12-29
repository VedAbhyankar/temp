"""The sandbox's wave bench panel (Tier 11d, A11.84, A11.85): the panel draws the bench's rows, a
click on a plot places the experiment's probe through move_probe, and the menu's what-if is a
Scene call.

Run offscreen (QT_QPA_PLATFORM=offscreen); skipped where PySide6 is absent.
"""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from mathematics.core.quantity import DIMENSIONLESS, METRE, decimal  # noqa: E402
from simulation.observables import system_readings  # noqa: E402
from simulation.scene import Scene  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


def bench_scene():
    scene = Scene()
    scene.add_wave_bench("Bench")
    scene.add_newtons_rings("Bench", "Rings", decimal("1", METRE), [decimal("570.95e-9", METRE)])
    scene.add_gap("Bench", "Gap", "N-BK7", "air", decimal("0.7853981633974483", DIMENSIONLESS),
                  decimal("500e-9", METRE), [decimal("100e-9", METRE)], decimal("600e-9", METRE))
    return scene


def test_the_panel_draws_a_bench_and_a_click_on_a_plot_places_its_probe(app):
    from PySide6.QtCore import QPointF, QRectF

    from viz.views import wave_bench_view
    from viz.views.systems_view import SystemsView

    scene = bench_scene()
    view = SystemsView()
    view.resize(700, 700)
    view.show_state(system_readings.view_rows(scene))
    assert not view.grab().isNull()
    [row] = system_readings.view_rows(scene)
    box = QRectF(0, 0, 700, 700)
    areas = wave_bench_view.experiment_areas(row, box)
    _, _, plot = areas[0]
    name, x = wave_bench_view.probe_hit(row, box, QPointF(plot.center().x(), plot.center().y()))
    assert name == "Rings" and 0.0 < x < row["experiments"][0]["span"][1]
    assert wave_bench_view.probe_hit(row, box, QPointF(1.0, 1.0)) is None


def test_the_sandbox_probes_and_bends_a_bench_by_scene_calls(app):
    from viz.app import SandboxWindow

    window = SandboxWindow()
    window.scene = bench_scene()
    window.probe_bench("Bench", "Rings", 0.0005)
    assert window.scene.wave_bench("Bench").experiments["Rings"].probe == pytest.approx(0.0005)
    window.bench_what_if("Bench", "no half-wave flip", True)
    assert window.scene.wave_bench("Bench").what_ifs == {"no half-wave flip"}
    window.probe_bench("Bench", "Rings", 5.0)  # off the screen: refused, nothing changes
    assert window.scene.wave_bench("Bench").experiments["Rings"].probe == pytest.approx(0.0005)
    window.pause()
