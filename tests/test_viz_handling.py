"""The views handled by the pointer, and every window dark ink on white paper.

A body dragged in the plane lands where the pointer left it, typed to the
decimal place one pixel spans, and a component the pointer did not move is
kept exactly; the edit is the Scene's own set_position, and the view holds
still under the drag. The ring at the tip of the selected body's velocity
sets its velocity, the tip following the pointer; Alt-drag from a body at
rest draws a velocity from it. A body without a mass has a ring on its
acceleration when acceleration arrows are shown; a body with a mass has one
on each named force, and a force one of an equal and opposite pair is set as
the pair. In the solid view a dragged body moves across the screen, its depth
kept; on the track it moves along the line. A right click adds a body where
it is made, with or without a mass, and sets a body at rest or removes it.
Play pauses while a body is dragged. Whatever palette the system hands the
application, the windows draw dark text on white.

Run offscreen (QT_QPA_PLATFORM=offscreen); skipped where PySide6 is absent.
"""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from PySide6.QtCore import QPoint, QPointF, Qt  # noqa: E402
from PySide6.QtGui import QColor, QPalette  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402

from engine.tier0_kinematics_scalar.quantity import (  # noqa: E402
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)
from engine.tier1_vectors.vector import Vector2, Vector3  # noqa: E402
from engine.tier2_dynamics.units import KILOGRAM, NEWTON  # noqa: E402
from simulation.scene import Scene  # noqa: E402
from viz.space_view import ARROW  # noqa: E402

MS, MS2 = METRE_PER_SECOND, METRE_PER_SECOND_SQUARED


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


def plane_scene():
    scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
    ball = scene.add_object(
        "Ball",
        x=Vector2(decimal("1", METRE), decimal("2", METRE)),
        v=Vector2(decimal("3", MS), decimal("0.5", MS)),
        a=Vector2(0.0 * MS2, 0.0 * MS2),
    )
    scene.add_object(
        "Marker",
        x=Vector2(decimal("6", METRE), decimal("4", METRE)),
        v=Vector2(0.0 * MS, 0.0 * MS),
        a=Vector2(0.0 * MS2, 0.0 * MS2),
    )
    return scene, ball


def drag(view, start, end, modifier=Qt.KeyboardModifier.NoModifier):
    start, end = QPointF(start).toPoint(), QPointF(end).toPoint()
    QTest.mousePress(view, Qt.MouseButton.LeftButton, modifier, start)
    middle = QPoint((start.x() + end.x()) // 2, (start.y() + end.y()) // 2)
    QTest.mouseMove(view, middle)
    QTest.mouseMove(view, end)
    QTest.mouseRelease(view, Qt.MouseButton.LeftButton, modifier, end)
    QtWidgets.QApplication.processEvents()


def values(vector):
    return [part.value for part in vector]


def test_a_body_dragged_in_the_plane_lands_under_the_pointer_typed_to_a_pixel(window):
    scene, ball = plane_scene()
    window.open_scene(scene)
    QtWidgets.QApplication.processEvents()
    plane = window.plane
    projection = plane.projection()
    start = plane._screen_points()[ball.id]
    drag(plane, start, start + QPointF(80, 0))  # straight across: y untouched

    x = window.scene.reading(ball.id).x
    assert window.selected == ball.id
    assert x[0].value == pytest.approx(1.0 + 80 / projection.scale, abs=1.5 / projection.scale)
    assert x[1].value == 2.0 and x[1].radius == decimal("2", METRE).radius  # kept exactly
    assert plane._view is not None  # the view was held still under the drag
    resolution = 1 / projection.scale
    assert abs(x[0].value / resolution - round(x[0].value / resolution)) < 1.0  # typed to a pixel


def test_the_velocity_ring_sets_the_velocity_its_tip_following_the_pointer(window):
    scene, ball = plane_scene()
    window.open_scene(scene)
    window.select(ball.id)
    QtWidgets.QApplication.processEvents()
    plane = window.plane
    [ring] = [r for r in plane._rings if r.role == "velocity"]
    per_unit = ARROW / plane.speed_reference
    target = ring.base + QPointF(0, -2 * per_unit)  # straight up, 2 m/s
    drag(plane, ring.spot, target)

    v = window.scene.reading(ball.id).v
    assert v[0].value == pytest.approx(0.0, abs=2 / per_unit)
    assert v[1].value == pytest.approx(2.0, abs=2 / per_unit)
    assert window.scene.reading(ball.id).x[0].value == 1.0  # the body itself stays


def test_alt_drag_from_a_body_at_rest_draws_its_velocity(window):
    scene, _ = plane_scene()
    window.open_scene(scene)
    marker = next(o for o in window.scene.objects() if o.name == "Marker")
    QtWidgets.QApplication.processEvents()
    plane = window.plane
    start = plane._screen_points()[marker.id]
    drag(plane, start, start + QPointF(60, 0), Qt.KeyboardModifier.AltModifier)

    v = window.scene.reading(marker.id).v
    assert v[0].value > 0.0 and v[1].value == pytest.approx(0.0, abs=0.1 * v[0].value)
    assert window.scene.reading(marker.id).x[0].value == 6.0  # drawn from it, not moved


def test_a_body_without_a_mass_has_a_ring_on_its_acceleration_when_shown(window):
    scene, ball = plane_scene()
    window.open_scene(scene)
    window.select(ball.id)
    window._set_acceleration_arrows(True)
    QtWidgets.QApplication.processEvents()
    plane = window.plane
    [ring] = [r for r in plane._rings if r.role == "acceleration"]
    drag(plane, ring.spot, ring.base + QPointF(0, 50))  # downward

    a = window.scene.reading(ball.id).a
    assert a[1].value < 0.0 and a[0].value == pytest.approx(0.0, abs=0.05 * abs(a[1].value))


def massive_scene():
    scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
    kilogram = decimal("1", KILOGRAM)
    first = scene.add_body("Skater A", x=Vector2(0.0 * METRE, 0.0 * METRE),
                           v=Vector2(0.0 * MS, 0.0 * MS), mass=kilogram)  # fmt: skip
    second = scene.add_body("Skater B", x=Vector2(decimal("4", METRE), 0.0 * METRE),
                            v=Vector2(0.0 * MS, 0.0 * MS), mass=kilogram)  # fmt: skip
    push = Vector2(decimal("-10", NEWTON), 0.0 * NEWTON)
    scene.set_force_pair(first.id, second.id, "push", push)
    return scene, first, second


def test_a_named_forces_ring_sets_the_force_and_a_pair_stays_a_pair(window):
    scene, first, second = massive_scene()
    window.open_scene(scene)
    window.select(first.id)
    QtWidgets.QApplication.processEvents()
    plane = window.plane
    [ring] = [r for r in plane._rings if r.role == "force" and r.name == "push"]
    per_unit = ARROW / plane.force_reference
    drag(plane, ring.spot, ring.base + QPointF(-20 * per_unit, 0))  # 20 N to the left

    on_first = window.scene.forces(first.id)["push"]
    on_second = window.scene.forces(second.id)["push"]
    assert on_first[0].value == pytest.approx(-20.0, abs=2 / per_unit)
    assert values(on_second) == [-c for c in values(on_first)]  # still equal and opposite


def test_a_body_dragged_in_the_solid_view_moves_across_the_screen_its_depth_kept(window):
    scene = Scene(step_size=decimal("0.01", SECOND), axes=3)
    zero = Vector3(0.0 * MS, 0.0 * MS, 0.0 * MS)
    ball = scene.add_object(
        "Ball",
        x=Vector3(decimal("1", METRE), decimal("2", METRE), decimal("3", METRE)),
        v=zero,
        a=Vector3(0.0 * MS2, 0.0 * MS2, 0.0 * MS2),
    )
    window.open_scene(scene)
    solid = window.solid
    solid.turn_to(0.0, 0.0)  # from the front: x across, y up, z out of the screen
    QtWidgets.QApplication.processEvents()
    projection = solid.projection()
    start = solid._screen_points()[ball.id]
    drag(solid, start, start + QPointF(50, -40))

    x = window.scene.reading(ball.id).x
    assert x[0].value == pytest.approx(1.0 + 50 / projection.scale, abs=1.5 / projection.scale)
    assert x[1].value == pytest.approx(2.0 + 40 / projection.scale, abs=1.5 / projection.scale)
    assert x[2].value == 3.0  # out of the screen: kept exactly


def test_a_body_dragged_on_the_track_moves_along_the_line(window):
    window.new_scene(axes=1)
    window.add_object("Cart")
    [cart] = window.scene.objects()
    QtWidgets.QApplication.processEvents()
    track = window.track
    low, high = track.visible_range()
    start = track._point(track.to_screen(0.0), track._lane(0))
    pixels = 60
    end = start + (QPointF(0, -pixels) if track.vertical else QPointF(pixels, 0))
    drag(track, start, end)

    moved = pixels * (high - low) / track._length()
    assert window.scene.reading(cart.id).x.value == pytest.approx(moved, rel=0.05)


def test_a_right_click_adds_a_body_there_and_sets_a_body_at_rest_or_removes_it(window):
    scene, ball = plane_scene()
    window.open_scene(scene)
    QtWidgets.QApplication.processEvents()
    plane = window.plane
    empty = QPointF(plane.width() * 0.5, plane.height() * 0.5)
    actions = dict(plane.context_actions(empty))
    [add_with_mass] = [t for t in actions if "mass of 1 kg" in t]
    actions[add_with_mass]()
    added = window.scene.objects()[-1]
    there = plane.projection().to_world(empty.x(), empty.y())
    assert added.mass is not None and window.selected == added.id
    assert values(window.scene.reading(added.id).x) == pytest.approx(there, abs=0.05)

    on_ball = dict(plane.context_actions(plane._screen_points()[ball.id]))
    on_ball["Set Ball at rest"]()
    assert values(window.scene.reading(ball.id).v) == [0.0, 0.0]
    on_ball["Remove Ball"]()
    assert ball.id not in [o.id for o in window.scene.objects()]


def test_play_pauses_while_a_body_is_dragged(window):
    scene, ball = plane_scene()
    window.open_scene(scene)
    QtWidgets.QApplication.processEvents()
    window.play()
    plane = window.plane
    start = plane._screen_points()[ball.id]
    drag(plane, start, start + QPointF(30, 30))
    assert not window.playing and "dragged" in window.last_message


def test_every_window_is_dark_ink_on_white_whatever_the_system_palette(app):
    from viz.app import SandboxWindow

    night = QPalette()
    for role, colour in (
        (QPalette.ColorRole.Base, "#101010"),
        (QPalette.ColorRole.Window, "#202020"),
        (QPalette.ColorRole.Text, "#f0f0f0"),
        (QPalette.ColorRole.WindowText, "#f0f0f0"),
    ):
        night.setColor(role, QColor(colour))
    app.setPalette(night)  # what a Mac in dark mode hands the application
    sandbox = SandboxWindow()
    try:
        for widget in (sandbox.plane, sandbox.explainer, sandbox.inspector):
            palette = widget.palette()
            assert palette.base().color().lightness() > 240
            assert palette.text().color().lightness() < 60
            assert palette.windowText().color().lightness() < 60
        sandbox.resize(1200, 800)
        sandbox.show()
        QtWidgets.QApplication.processEvents()
        corner = sandbox.plane.grab().toImage().pixelColor(5, sandbox.plane.height() // 2)
        assert corner.lightness() > 240  # the view's ground is paper
    finally:
        sandbox.close()
