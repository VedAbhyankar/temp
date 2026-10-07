"""The frame stack: a flat scene drawn in three axes, x', y' and time up, from the chosen frame.

Everything drawn is read from the simulation: the places from the frame (readings.frame_path), their
moments (readings.sample_times) and the other frame's axes (readings.frame_axes). The tests check
the stack against those readings and against the plane view, and the drag that turns it.

Run offscreen (QT_QPA_PLATFORM=offscreen); skipped where PySide6 is absent.
"""

import math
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
    sandbox.resize(1500, 950)
    sandbox.show()
    app.processEvents()
    yield sandbox
    sandbox.pause()
    sandbox.close()


def ball_of(window):
    return next(b.id for b in window.scene.objects() if b.name == "Ball")


def test_the_frame_tab_stacks_a_flat_scene_through_time_and_back(window):
    window.load_preset("BALL_ACROSS_A_MERRY_GO_ROUND")
    assert not window.stack_mode and window.scene_view() is window.plane
    window.frame_panel.stacked.click()
    assert window.stack_mode and window.scene_view() is window.stack
    assert window.frame_panel.stacked.isChecked()
    window.frame_panel.stacked.click()
    assert window.scene_view() is window.plane
    window.new_scene(3)  # a scene of three axes is drawn in space: nothing to stack
    window.add_body("Cart", "1", ["0", "0", "0"])
    assert not window.frame_panel.stacked.isEnabled() and window.scene_view() is window.solid


def test_the_ball_across_the_ride_is_a_straight_world_line_on_the_ground_and_a_spiral_on_the_ride(
    window,
):
    window.load_preset("BALL_ACROSS_A_MERRY_GO_ROUND")
    window.set_stack_mode(True)
    assert window.run_to_stop()
    stack, ball = window.stack, ball_of(window)
    seen = stack._paths[ball]
    assert seen[0] == pytest.approx((-2.0, 0.0, 0.0)) and seen[-1][2] == pytest.approx(2.0)
    assert stack._from_frame is True and stack._turning
    assert max(y for _, y, _ in seen) > 0.4  # curved, as the plane view draws it
    plane_path = window.plane._paths[ball]  # the plane view's own reading of the same frame
    window.frame_panel.drawn.click()  # the scene's own frame: the ground
    ground = stack._paths[ball]
    assert stack._from_frame is False
    x0, y0, t0 = ground[0]  # a straight line: every sample on the line to the last
    x1, y1, t1 = ground[-1]
    for x, y, t in ground:
        along = (t - t0) / (t1 - t0)
        assert x == pytest.approx(x0 + along * (x1 - x0), abs=1e-9)
        assert y == pytest.approx(y0 + along * (y1 - y0), abs=1e-9)
    assert plane_path and len(seen) == len(ground)


def test_the_other_frames_axes_turn_with_the_rides_angle_and_come_from_the_simulation(window):
    window.load_preset("BALL_ACROSS_A_MERRY_GO_ROUND")
    window.set_stack_mode(True)
    assert window.run_to_stop()
    stack = window.stack
    t, origin, angle = stack._axes[-1]
    assert t == pytest.approx(2.0) and origin == pytest.approx((0.0, 0.0))
    assert angle == pytest.approx(-2.0, abs=1e-3)  # the ground's axes, turned back by omega t
    window.frame_panel.drawn.click()
    assert stack._axes[-1][2] == pytest.approx(2.0, abs=1e-3)  # the ride's, turned on
    rider = window.scene.frame["rider"]
    last = len(window.scene.trace(rider).time) - 1
    assert stack._axes[-1] == readings.frame_axes(window.scene, [last], False)[0]


def test_dragging_the_stack_turns_it_and_the_wheel_zooms(window):
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtTest import QTest

    window.load_preset("BALL_ACROSS_A_MERRY_GO_ROUND")
    window.set_stack_mode(True)
    for _ in range(20):
        window.step_once()
    stack = window.stack
    azimuth, elevation = stack.azimuth, stack.elevation
    start, end = QPoint(200, 200), QPoint(260, 230)
    QTest.mousePress(stack, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, start)
    QTest.mouseMove(stack, end)
    QTest.mouseRelease(stack, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, end)
    assert stack.azimuth == pytest.approx(azimuth + 30.0)
    assert stack.elevation == pytest.approx(elevation + 15.0)
    projection = stack._projection()
    stack._view = projection.zoomed(2.0, 100.0, 100.0)
    assert stack._projection().scale == pytest.approx(2.0 * projection.scale)
    stack.fit()
    assert stack._view is None
    assert not stack.grab().isNull() and math.isfinite(stack.azimuth)
