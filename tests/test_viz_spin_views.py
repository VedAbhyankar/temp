"""The spin systems' drawings (Tier 14c): a beam's two spots filling as atoms arrive, and a pair
run's four correlations with S set against its bounds. They draw what simulation.system_readings
reads, dark on white, and compute nothing.

Run offscreen (QT_QPA_PLATFORM=offscreen); skipped where PySide6 is absent."""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")
QtGui = pytest.importorskip("PySide6.QtGui")

from PySide6.QtCore import QRectF  # noqa: E402
from PySide6.QtGui import QColor, QImage, QPainter  # noqa: E402

from mathematics.core.quantity import SECOND, Quantity, decimal  # noqa: E402
from simulation.observables import system_readings  # noqa: E402
from simulation.presets import find_preset  # noqa: E402
from simulation.scene import Scene  # noqa: E402
from viz.views import spin_view  # noqa: E402
from viz.views.systems_view import SystemsView  # noqa: E402

INK = QColor(20, 20, 20)
BLUE = (31, 95, 168)
ORANGE = (200, 100, 43)
SIZE = (620, 360)


@pytest.fixture(scope="module")
def app():
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


def _built(name):
    scene = Scene()
    find_preset(name).build(scene)
    return scene


def _paint(draw, row):
    """The drawing of `row` on white, as an image; draw(painter, box, row, ink)."""
    image = QImage(SIZE[0], SIZE[1], QImage.Format.Format_ARGB32)
    image.fill(QColor(255, 255, 255))
    painter = QPainter(image)
    draw(painter, QRectF(0, 0, SIZE[0], SIZE[1]), row, INK)
    painter.end()
    return image


def _count(image, rgb, tolerance=10):
    found = 0
    for x in range(0, image.width(), 2):
        for y in range(0, image.height(), 2):
            c = image.pixelColor(x, y)
            found += abs(c.red() - rgb[0]) <= tolerance and abs(c.green() - rgb[1]) <= tolerance \
                and abs(c.blue() - rgb[2]) <= tolerance  # fmt: skip
    return found


def test_the_beam_spots_fill_as_atoms_arrive(app):
    scene = _built("STERN_GERLACH_SILVER")
    beam = scene.system("silver")
    beam.advance_to(Quantity(0.005, SECOND))  # five batches of 100 atoms
    early = _count(_paint(spin_view.paint_beam, system_readings.spin_beam_row(scene, "silver")),
                   BLUE) + _count(_paint(spin_view.paint_beam,
                                         system_readings.spin_beam_row(scene, "silver")),
                                  ORANGE)  # fmt: skip
    beam.advance_to(Quantity(1e9, SECOND))
    row = system_readings.spin_beam_row(scene, "silver")
    late = _count(_paint(spin_view.paint_beam, row), BLUE) + _count(_paint(spin_view.paint_beam, row),
                                                                  ORANGE)  # fmt: skip
    assert row["atoms"] == 4000
    assert late > early > 0


def test_a_beam_draws_its_two_spots_in_blue_and_orange_and_its_text_dark(app):
    scene = _built("STERN_GERLACH_SILVER")
    scene.system("silver").advance_to(Quantity(1e9, SECOND))
    image = _paint(spin_view.paint_beam, system_readings.spin_beam_row(scene, "silver"))
    assert _count(image, BLUE) > 0 and _count(image, ORANGE) > 0
    assert _count(image, (20, 20, 20)) > 0


def test_a_beam_with_no_atoms_yet_says_so_and_draws_no_spot(app):
    scene = Scene()
    scene.add_spin_beam("beam", n_atoms=50, seed=3, batch=10)
    image = _paint(spin_view.paint_beam, system_readings.spin_beam_row(scene, "beam"))
    assert _count(image, BLUE) == 0 and _count(image, ORANGE) == 0


def test_a_pair_run_draws_its_singlet_correlations_and_S_in_blue(app):
    scene = _built("BELL_CHSH")
    scene.system("singlet").advance_to(Quantity(1e9, SECOND))
    row = system_readings.spin_pair_row(scene, "singlet")
    image = _paint(spin_view.paint_pairs, row)
    assert _count(image, BLUE) > 0
    assert _count(image, ORANGE) == 0
    assert len(row["correlations"]) == 4 and row["S"] > 2.5


def test_a_local_run_draws_in_orange_and_a_run_with_no_pairs_says_so(app):
    scene = _built("BELL_CHSH")
    scene.system("local").advance_to(Quantity(1e9, SECOND))
    image = _paint(spin_view.paint_pairs, system_readings.spin_pair_row(scene, "local"))
    assert _count(image, ORANGE) > 0 and _count(image, BLUE) == 0
    empty = Scene(step_size=decimal("1e-3", SECOND))
    empty.add_spin_pairs("none", n_pairs=10, seed=1, a=scene.system("local").settings[0],
                         a_prime=scene.system("local").settings[1],
                         b=scene.system("local").settings[2], b_prime=scene.system("local").settings[3])  # fmt: skip
    blank = _paint(spin_view.paint_pairs, system_readings.spin_pair_row(empty, "none"))
    assert _count(blank, BLUE) == 0 and _count(blank, ORANGE) == 0


def test_the_systems_view_draws_a_beam_and_a_pair_run_side_by_side(app):
    scene = _built("BELL_CHSH")
    scene.add_spin_beam("beam", n_atoms=100, seed=2, batch=50)
    scene.system("beam").advance_to(Quantity(1e9, SECOND))
    for name in ("singlet", "local"):
        scene.system(name).advance_to(Quantity(1e9, SECOND))
    rows = [system_readings.spin_beam_row(scene, "beam"),
            system_readings.spin_pair_row(scene, "singlet")]  # fmt: skip
    view = SystemsView()
    view.resize(900, 400)
    view.show_state(rows)
    image = view.grab().toImage()
    assert image.width() == 900
    assert _count(image, BLUE) > 0 and _count(image, ORANGE) > 0
