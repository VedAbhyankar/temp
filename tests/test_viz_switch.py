"""The 2D/3D switch, as UniverseBuilder has it.

The scene toolbar switches a scene between a line, a plane (2D) and space (3D). A plane
made space keeps every body in the plane z = 0, and the solid view turns to face it;
space flattens back when every body lies and moves in z = 0, and a body out of the
plane refuses it, the status bar saying which and why; the switch then still shows the
scene's own axes.

In space a new body is made, as UniverseBuilder makes one, on the plane the view
shows: the coordinate plane through the origin the solid view faces most squarely,
z = 0 from the front and in the turned view first shown (the plane a flat scene lies
in), y = 0 from above, x = 0 from the side. A drag moves a body within the plane
through its own place that the view faces, and a ring sets its arrow within it, the
component along the line of sight kept: no out-of-plane velocity unless a person asks
for one from another side.

Run offscreen (QT_QPA_PLATFORM=offscreen); skipped where PySide6 is absent.
"""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from PySide6.QtCore import QPointF, Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402

from simulation.observables import readings  # noqa: E402
from viz.overlays.projection import SolidProjection  # noqa: E402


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


def components(figure):
    return [part["value"] for part in figure["components"]]


def body_named(window, name):
    return next(b for b in readings.snapshot(window.scene)["objects"] if b["name"] == name)


@pytest.mark.parametrize(
    "azimuth, elevation, axis", [(30.0, 20.0, 2), (0.0, 0.0, 2), (0.0, 90.0, 1), (-90.0, 0.0, 0)]
)
def test_the_solid_view_faces_the_plane_it_looks_at_most_squarely(azimuth, elevation, axis):
    view = SolidProjection(azimuth, elevation, 40.0, (1.0, 2.0, 3.0), 800, 600)
    assert view.facing_axis() == axis
    point = view.on_plane(130.0, 410.0, axis, 0.0)  # under the pixel, on the plane faced
    assert abs(point[axis]) < 1e-9
    px, py, _ = view.to_screen(*point)
    assert abs(px - 130.0) < 1e-6 and abs(py - 410.0) < 1e-6
    step = view.in_plane(25.0, -10.0, axis, 7.0)  # a drag: drawn as itself, its axis held
    assert abs(step[axis] - 7.0) < 1e-9
    assert all(abs(a - b) < 1e-9 for a, b in zip(view.offset(*step), (25.0, -10.0)))


def test_a_plane_made_space_keeps_its_bodies_in_z_0_and_flattens_back(window):
    window.load_preset("FORCES_ADD")
    assert window.scene.axes == 2 and window.axes_actions[2].isChecked()
    window.axes_actions[3].trigger()  # the toolbar's 3D
    assert window.scene.axes == 3 and window.scene_view() is window.solid
    assert window.axes_actions[3].isChecked()
    assert (window.solid.azimuth, window.solid.elevation) == (30.0, 20.0)
    assert window.solid.projection().facing_axis() == 2  # facing the plane z = 0
    for body in readings.snapshot(window.scene)["objects"]:
        assert body["x"]["components"][2]["value"] == 0.0
        assert all(f["components"][2]["value"] == 0.0 for f in body["forces"].values())
    assert "stays in the plane z = 0" in window.last_message
    window.axes_actions[2].trigger()  # every body still lies in z = 0
    assert window.scene.axes == 2 and window.scene_view() is window.plane


def test_space_with_a_body_out_of_the_plane_refuses_to_flatten_and_says_why(window):
    window.new_scene(3)
    window.add_body("Probe", x=["1", "2", "3"])
    window.axes_actions[2].trigger()
    assert window.scene.axes == 3 and window.axes_actions[3].isChecked()
    assert "Probe's position has z = 3 m" in window.last_error
    window.add_object("Marker")
    window.step_once()
    assert window.set_axes(2) is False and "before a run" in window.last_error


def test_in_space_a_new_body_is_made_on_the_plane_the_view_faces(window):
    window.new_scene(3)
    view = window.solid
    for turn, axis in (((30.0, 20.0), 2), ((0.0, 90.0), 1), ((-90.0, 0.0), 0)):
        view.turn_to(*turn)
        place = QPointF(0.3 * view.width(), 0.4 * view.height())
        texts = [text for text, _ in view.context_actions(place)]
        where = next(t for t in texts if t.startswith("Add a body at"))
        parts = where.split("(")[1].split(")")[0].split(", ")
        assert parts[axis] == "0", where  # on the plane faced, through the origin
        dict(view.context_actions(place))[where]()
    zs = [components(b["x"]) for b in readings.snapshot(window.scene)["objects"]]
    assert zs[0][2] == 0.0 and zs[1][1] == 0.0 and zs[2][0] == 0.0


def test_a_drag_in_space_keeps_the_axis_the_view_looks_along(window):
    window.new_scene(3)
    window.add_body("Ball", x=["0", "0", "0"], v=["1", "0", "0"])
    view = window.solid
    view.turn_to(30.0, 20.0)
    QTest.qWait(10)
    ball = window.scene.objects()[0].id
    start = view._screen_points()[ball].toPoint()
    QTest.mousePress(view, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, start)
    QTest.mouseMove(view, start + QPointF(60, -40).toPoint())
    QTest.mouseRelease(view, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier,
                       start + QPointF(60, -40).toPoint())  # fmt: skip
    x = components(body_named(window, "Ball")["x"])
    assert x[2] == 0.0 and (x[0] != 0.0 or x[1] != 0.0)  # moved within z = 0

    view.grab()  # the ring at the velocity's tip, drawn
    [ring] = [r for r in view._rings if r.role == "velocity"]
    tip = ring.spot.toPoint()
    QTest.mousePress(view, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, tip)
    QTest.mouseMove(view, tip + QPointF(0, -50).toPoint())
    QTest.mouseRelease(view, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier,
                       tip + QPointF(0, -50).toPoint())  # fmt: skip
    v = components(body_named(window, "Ball")["v"])
    assert v[2] == 0.0 and v[1] > 0.0  # set within the plane faced: no velocity along z
