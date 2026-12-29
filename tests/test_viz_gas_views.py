"""The Gas panel's histogram and gauge board: they draw what simulation.gas_readings reads of
the chosen gas, bars and curve and gauges, dark on white, and compute nothing.

Run offscreen (QT_QPA_PLATFORM=offscreen); skipped where PySide6 is absent."""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from mathematics.core.quantity import METRE, SECOND, decimal  # noqa: E402
from mathematics.geometry.vector import Vector  # noqa: E402
from mathematics.core.units_dynamics import KILOGRAM  # noqa: E402
from physics.thermodynamics.units import KELVIN  # noqa: E402
from simulation.observables import gas_readings  # noqa: E402
from simulation.scene import Scene  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


@pytest.fixture(scope="module")
def scene():
    scene = Scene(step_size=decimal("10e-12", SECOND))
    scene.set_axes(2)
    size = Vector(decimal("12e-9", METRE), decimal("12e-9", METRE))
    scene.add_gas("argon", 80, size, decimal("273.15", KELVIN), decimal("6.6335e-26", KILOGRAM),
                  decimal("0.34e-9", METRE), 2, settle=decimal("60e-12", SECOND))  # fmt: skip
    for _ in range(25):
        scene.step()
    return scene


def colours(widget):
    """Counts of the paper's white, dark ink, the bars' blue and the curve's orange pixels."""
    image = widget.grab().toImage()
    found = {"white": 0, "dark": 0, "bar": 0, "curve": 0}
    for x in range(0, image.width(), 2):
        for y in range(0, image.height(), 2):
            c = image.pixelColor(x, y)
            r, g, b = c.red(), c.green(), c.blue()
            found["white"] += r > 250 and g > 250 and b > 250
            found["dark"] += r < 60 and g < 60 and b < 60
            found["bar"] += (r, g, b) == (158, 202, 225)
            found["curve"] += abs(r - 213) < 6 and abs(g - 94) < 6 and b < 6
    return found


def test_the_histogram_draws_the_bars_the_curve_and_its_words_from_the_reading(app, scene):
    from viz.views.gas_views import SpeedHistogram

    widget = SpeedHistogram()
    widget.resize(520, 340)
    widget.show_state("argon", gas_readings.speed_histogram(scene, "argon"))
    widget.show()
    app.processEvents()
    assert "80 discs now" in widget.text() and "Rayleigh curve at 273.15 K (proven)" in widget.text()
    assert "±√n band" in widget.text()
    found = colours(widget)
    assert found["white"] > 0.4 * 260 * 170  # white paper
    assert found["bar"] > 100 and found["curve"] > 20 and found["dark"] > 50
    widget.show_state("", None)
    assert widget.text() == "A gas's speeds are drawn here."


def test_the_gauge_board_gives_each_wall_the_temperature_and_z(app, scene):
    from viz.views.gas_views import GaugeBoard

    board = GaugeBoard()
    board.resize(420, 340)
    reading = gas_readings.gauges(scene, "argon")
    board.show_state("argon", reading)
    board.show()
    app.processEvents()
    lines = board.lines()
    assert "temperature 273.15" in lines[0] and "proven" in lines[0]
    assert sum("wall:" in line for line in lines) == 4 and "N/m" in lines[1]
    assert lines[-1].startswith("Z at ") and "Henderson" in lines[-1]
    assert lines[-2].startswith("σ: block-averaged standard error over t = ")
    assert colours(board)["bar"] > 100
    board.show_state("argon", {**reading, "walls": [], "z": None})
    assert board.lines()[-1] == "pressures and Z: after the settling time"


def test_the_gas_panel_shows_the_chosen_gases_views(app, scene):
    from viz.controls.gas_panel import GasPanel

    panel = GasPanel(lambda *a: None, lambda *a: None)
    panel.refresh(scene)
    assert panel.histogram.text().startswith("argon: speeds of 80 discs")
    assert panel.gauges.lines()[0].startswith("argon: temperature")
