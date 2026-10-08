"""Tier 11b in the sandbox: the Circuits page reads each circuit's current and the terms of its
loop law from simulation.readings, and the induced-E overlay draws the ramped solenoids' field
as arrows that run round the axis (A11.25, A11.28, A11.31).

Run offscreen (QT_QPA_PLATFORM=offscreen); skipped where PySide6 is absent.
"""

import math
import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from simulation import presets, readings  # noqa: E402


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


def test_the_circuits_page_reads_the_lc_circuits_loop_law(window):
    window.load_preset("LC_SLOSH")
    for _ in range(100):  # a quarter period, 50 us
        window.step_once()
    window.refresh()
    [row] = window.circuits_panel.rows()
    assert row[0] == "Circuit (lumped)" and row[1].startswith("-0.0316211")
    # the loop law: the coil's voltage and the capacitor's cancel, with no EMF and no resistance
    assert row[4].startswith("0.0103094") and row[5].startswith("-0.0103094")
    assert "kept." in window.circuits_panel.heading.text()


def test_the_overlay_draws_the_betatrons_induced_field_round_the_axis(window):
    window.load_preset("BETATRON")
    window.refresh()
    field = window.induced_overlay.field
    assert {coil["name"] for coil in field["solenoids"]} == {"Guide field", "Core"}
    for sample in field["samples"]:
        x, y = sample["x"]
        ex, ey = sample["E"]
        # E runs round the axis: no part along the radius, clockwise for a rising B
        assert abs(ex * x + ey * y) <= 1e-9 * math.hypot(ex, ey) * math.hypot(x, y)
        assert x * ey - y * ex < 0.0 or (x, y) == (0.0, 0.0)
    assert readings.circuits(presets.load(presets.find_preset("BETATRON")))["rows"] == []
