"""A path of least time on the sandbox's optical table (Tier 11d, A11.86): the table draws it, its
two ends are handles, and a drag moves an end by move_fermat_point.

Run offscreen (QT_QPA_PLATFORM=offscreen); skipped where PySide6 is absent.
"""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from simulation import presets  # noqa: E402
from simulation.observables import system_readings


@pytest.fixture(scope="module")
def app():
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


def test_the_table_draws_a_path_of_least_time_and_a_drag_moves_its_end(app):
    from PySide6.QtCore import QRectF

    from viz.views import optics_view
    from viz.app import SandboxWindow
    from viz.views.systems_view import SystemsView

    scene = presets.load(presets.find_preset("LIFEGUARD_FERMAT"))
    view = SystemsView()
    view.resize(700, 700)
    view.show_state(system_readings.view_rows(scene))
    assert not view.grab().isNull()
    [row] = system_readings.view_rows(scene)
    kinds = {kind for kind, _, _ in optics_view.handles(row, QRectF(0, 0, 700, 700))}
    assert kinds == {"fermat start", "fermat end"}
    window = SandboxWindow()
    window.scene = scene
    window.drag_optics("Beach", "fermat end", "Lifeguard to swimmer", 30.0, -20.0)
    assert scene.optical_table("Beach").fermat["Lifeguard to swimmer"]["end"][1].value == -20.0
    window.drag_optics("Beach", "fermat end", "Lifeguard to swimmer", 30.0, 10.0)  # refused
    assert scene.optical_table("Beach").fermat["Lifeguard to swimmer"]["end"][1].value == -20.0
    window.pause()
