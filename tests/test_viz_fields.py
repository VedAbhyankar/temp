"""The sandbox draws the environment and the bodies' vectors.

The vector field and the potential field are two settings of the sandbox, one action
each, in the View menu and in the top bar's Show menu. They hold whatever scene or
preset is shown: a preset loaded, the scene reset or a new scene made leaves them as
they were. With them on, the plane draws what readings.field_samples reads over the
region it shows: the potential phi as a heat map with equipotentials, and the field g
as arrows of one length coloured by |g| on a colour scale its legend gives. A field's
size spans decades near a point mass, and its colours then follow log |g|.

A body's arrows are drawn to scale, one scale per quantity, or of one length shaded by
their size; a pointer over an arrow names it with its components and its size, each
with its range, as over a field arrow it names g and phi there.

Run offscreen (QT_QPA_PLATFORM=offscreen); skipped where PySide6 is absent.
"""

import os
import time

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from PySide6.QtCore import QPointF  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402

from simulation.observables import readings  # noqa: E402
from viz.overlays import field_overlay as overlay  # noqa: E402
from viz.app import REGION_MS  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


@pytest.fixture
def window(app):
    from viz.app import SandboxWindow

    sandbox = SandboxWindow()
    sandbox.resize(1500, 950)
    sandbox.show()
    app.processEvents()
    yield sandbox
    sandbox.pause()
    sandbox.close()


def settled(window, view, timeout=10.0):
    """Wait until `view`'s field samples answer the region it shows. The window reads them
    again REGION_MS after a zoom, a pan or a resize, and a relayout after a preset loads
    resizes the view; under load both can come later than any fixed pause."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        QTest.qWait(REGION_MS // 3)
        quiet = not window._region_timer.isActive()
        if quiet and (not view.overlay_shown() or view.field_covers(view.field_request())):
            return view
    raise AssertionError(f"the field samples did not settle within {timeout} s")


def painted(window):
    """The plane painted once its samples have settled, so what it drew can be read back."""
    settled(window, window.plane).grab()
    return window.plane


def test_the_two_fields_are_one_action_each_in_the_view_menu_and_the_show_menu(window):
    menu = next(a.menu() for a in window.menuBar().actions() if a.text() == "View")
    texts = [a.text() for a in menu.actions()]
    assert "Vector field" in texts and "Potential field" in texts
    shown = window.show_menu.actions()
    assert window.vector_field_action in shown and window.potential_field_action in shown
    assert not window.plane.show_field and not window.plane.show_potential

    window.vector_field_action.trigger()  # the Show menu's item and the View menu's are one
    assert window.plane.show_field and window.vector_field_action.isChecked()
    window.set_potential_field_shown(True)  # the window's own call, as the action makes
    assert window.plane.show_potential and window.potential_field_action.isChecked()
    window.set_vector_field_shown(False)
    assert not window.plane.show_field and not window.vector_field_action.isChecked()


def test_the_fields_stay_shown_through_presets_resets_and_new_scenes(window):
    window.set_vector_field_shown(True)
    window.set_potential_field_shown(True)
    window.load_preset("EARTH_AND_MOON")
    samples = window.plane.field_samples
    assert samples is not None and samples["acting"] == ["gravitation"]
    window.step_once()
    window.reset()
    window.load_preset("SYMPLECTIC_FALL")
    assert window.plane.show_field and window.plane.show_potential
    assert window.plane.field_samples["acting"] == ["uniform field"]
    window.new_scene(3)  # the solid view draws them: the plane, hidden, holds none
    assert window.solid.show_field and window.plane.field_samples is None
    assert window.solid.field_samples["acting"] == []
    window.new_scene(1)  # a line draws no field
    assert window.solid.field_samples is None
    window.new_scene(2)
    assert window.vector_field_action.isChecked() and window.potential_field_action.isChecked()


def test_the_plane_draws_the_samples_the_simulation_reads_over_the_region_it_shows(window):
    window.set_vector_field_shown(True)
    window.set_potential_field_shown(True)
    window.load_preset("EARTH_AND_MOON")
    plane = painted(window)
    samples = plane.field_samples
    request = plane.field_request()
    assert plane.field_covers(request) and request["plane"] == (0, 1)
    (x_low, x_high), (y_low, y_high) = plane.projection().visible()
    assert samples["xs"][0] < x_low and samples["xs"][-1] > x_high  # past every edge
    assert samples["ys"][0] < y_low and samples["ys"][-1] > y_high
    again = readings.field_samples(window.scene, request["bounds"], request["count"])
    assert again["phi"] == samples["phi"] and again["g"] == samples["g"]  # nothing of its own
    assert plane._field_arrows  # arrows drawn, one per node they stand on
    centre, tail, tip, (i, j) = plane._field_arrows[0]
    length = ((tip.x() - tail.x()) ** 2 + (tip.y() - tail.y()) ** 2) ** 0.5
    assert all(
        abs(((b.x() - a.x()) ** 2 + (b.y() - a.y()) ** 2) ** 0.5 - length) < 1e-6
        for _, a, b, _ in plane._field_arrows
    )  # every arrow one length: its colour carries the size
    scale = overlay.field_scale(samples)
    assert scale.log  # |g| spans decades between the Earth and the far corners
    text = plane._hover_text(centre)
    assert text.startswith("field at (") and "|g| =" in text and "φ =" in text


def test_a_colour_scale_is_log_where_sizes_span_decades_and_clips_a_wells_few_deepest(window):
    sizes = overlay.ColourScale.for_sizes([0.001, 0.01, 0.1, 1.0] * 30 + [1e9])
    assert sizes.log and sizes.clipped == (False, True) and sizes.high <= 1.0
    assert abs(sizes.fraction(0.01) - 1 / 3) < 1e-9  # a decade a third of the way
    flat = overlay.ColourScale.for_sizes([9.8] * 10)
    assert flat.flat and not flat.log and flat.fraction(9.8) == 0.5
    uniform = overlay.ColourScale.for_potential([float(v) for v in range(100)])
    assert uniform.clipped == (False, False) and uniform.low == 0.0
    well = overlay.ColourScale.for_potential([-1e9] + [-float(v) for v in range(100)])
    assert well.clipped == (True, False) and well.low > -1e9


def test_equipotentials_follow_the_levels_through_the_grid_as_joined_curves():
    # phi = x^2 + y^2 on a grid: the level 1 is the unit circle, one closed curve.
    xs = ys = [-2.0 + 0.25 * k for k in range(17)]
    values = [[x * x + y * y for x in xs] for y in ys]
    [curve] = overlay.contour_lines(xs, ys, values, 1.0)
    assert curve[0] == curve[-1] and len(curve) > 8
    assert all(abs((x * x + y * y) ** 0.5 - 1.0) < 0.04 for x, y in curve)
    values[8][8] = None  # a node of no value leaves its cells out
    assert overlay.contour_lines(xs, ys, values, 0.01) == []


def test_body_arrows_are_drawn_to_scale_or_of_one_length_and_named_under_the_pointer(window):
    window.load_preset("MERCURY_ELLIPSE")
    if hasattr(window, "velocity_action") and not window.velocity_action.isChecked():
        window.velocity_action.trigger()
    for _ in range(3):  # the Sun starts at rest, and is soon moving at 1e-6 of Mercury's speed
        window.step_once()
    plane = painted(window)
    assert plane._too_short >= 1  # the Sun's velocity is no pixel long
    window.equal_arrows_action.trigger()  # View > Arrows of one length, size by shade
    assert plane.equal_arrows and window.solid.equal_arrows
    plane = painted(window)
    assert plane._too_short == 0
    tails = {}
    for tail, tip, text in plane._arrows:
        tails[text.split(":")[1].split()[0]] = (
            (tip.x() - tail.x()) ** 2 + (tip.y() - tail.y()) ** 2
        ) ** 0.5
    assert abs(tails["velocity"] - 46.0) < 1e-6  # EQUAL pixels, whatever its size
    tail, tip, text = plane._arrows[-1]
    middle = QPointF(0.5 * (tail.x() + tip.x()), 0.5 * (tail.y() + tip.y()))
    named = plane._hover_text(middle)
    assert named == text and "size" in named and "m/s" in named
    rows = plane._legend_rows(plane.palette().text().color())
    assert any("pale" in row[-1] and "deep" in row[-1] for row in rows)
    window.set_equal_arrows(False)
    assert not plane.equal_arrows and not window.equal_arrows_action.isChecked()


def test_in_space_the_fields_are_drawn_on_the_plane_the_solid_view_faces(window):
    # The Earth and the Moon made space: from the front, and in the turned view first
    # shown, the field is drawn on the plane z = 0 they lie in; from above, on y = 0.
    window.set_vector_field_shown(True)
    window.set_potential_field_shown(True)
    window.load_preset("EARTH_AND_MOON")
    window.set_axes(3)
    solid = settled(window, window.solid)
    samples = solid.field_samples
    assert samples["plane"] == [0, 1] and samples["across"] == 0.0
    assert len(samples["g"][0][0]) == 3  # every component of g, to draw it as space sees it
    solid.grab()
    assert solid._field_arrows
    centre = solid._field_arrows[0][0]
    assert solid._hover_text(centre).startswith("field at (")
    solid.turn_to(0.0, 90.0)
    settled(window, solid)
    assert solid.field_samples["plane"] == [0, 2]  # the plane y = 0, faced from above
    assert solid.field_covers(solid.field_request())
