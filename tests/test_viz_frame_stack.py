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

from simulation.observables import readings  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


@pytest.fixture
def window(app):
    from viz.app import SandboxWindow

    sandbox = SandboxWindow()
    sandbox.resize(1500, 950)
    sandbox.show()
    sandbox.panels.open("Vectors")  # the window opens without the bar; the Panels menu offers it
    app.processEvents()
    yield sandbox
    sandbox.pause()
    sandbox.close()


def ball_of(window):
    return next(b.id for b in window.scene.objects() if b.name == "Ball")


def test_the_frame_tab_stacks_a_flat_scene_through_time_and_back(window):
    window.load_preset("BALL_ACROSS_A_MERRY_GO_ROUND")  # a preset that opens stacked
    assert window.stack_mode and window.scene_view() is window.stack
    window.frame_panel.stacked.click()
    assert not window.stack_mode and window.scene_view() is window.plane
    assert not window.frame_panel.stacked.isChecked()
    window.frame_panel.stacked.click()
    assert window.stack_mode and window.scene_view() is window.stack
    assert window.frame_panel.stacked.isChecked()
    window.new_scene(3)  # a scene of three axes is drawn in space: nothing to stack
    window.add_body("Cart", "1", ["0", "0", "0"])
    assert not window.frame_panel.stacked.isEnabled() and window.scene_view() is window.solid


@pytest.mark.parametrize(
    "key", ["BALL_ACROSS_A_MERRY_GO_ROUND", "FOUCAULT_PENDULUM_ON_A_TURNTABLE"]
)
def test_the_named_presets_open_stacked_with_the_scenes_own_frame_beside_the_ride(window, key):
    window.load_preset(key)
    for _ in range(5):  # a few steps of the run, each drawn: the stack is read at each
        window.step_once()
    stack = window.stack
    assert window.stack_mode and window.scene_view() is stack and len(stack._panes) == 2
    assert window.frame_panel.beside.isEnabled() and window.frame_panel.beside.isChecked()
    assert not stack.grab().isNull()


def test_beside_the_ride_the_scenes_own_frame_stands_at_the_left_on_one_scale(window):
    from viz.chrome.frame_stack import GAP

    window.load_preset("BALL_ACROSS_A_MERRY_GO_ROUND")
    assert window.run_to_stop()
    stack, ball = window.stack, ball_of(window)
    ground, ride = stack._panes  # the scene's own frame at the left, the chosen frame at the right
    assert ground.from_frame is False and ground.rider is None
    assert ride.from_frame is True and ride.rider == "Merry-go-round" and ride.turning
    assert ground.chosen == ride.chosen == "Merry-go-round"
    x0, y0, t0 = ground.paths[ball][0]  # the ground's line: every sample on it, as before
    x1, y1, t1 = ground.paths[ball][-1]
    for x, y, t in ground.paths[ball]:
        along = (t - t0) / (t1 - t0)
        assert x == pytest.approx(x0 + along * (x1 - x0), abs=1e-9)
        assert y == pytest.approx(y0 + along * (y1 - y0), abs=1e-9)
    (x_low, x_high), (y_low, y_high) = stack._grown  # one extent over both panes
    places = [(x, y) for pane in stack._panes for found in pane.paths.values() for x, y, _ in found]
    assert x_low <= min(x for x, _ in places) and x_high >= max(x for x, _ in places)
    assert y_low <= min(y for _, y in places) and y_high >= max(y for _, y in places)
    assert 2 * stack._pane_width() + GAP == pytest.approx(stack.width())
    window.frame_panel.beside.click()  # off: the chosen frame alone, as before
    assert len(stack._panes) == 1 and stack._from_frame is True
    window.frame_panel.beside.click()
    assert len(stack._panes) == 2
    window.frame_panel.drawn.click()  # the view drawn from the scene's own frame: one pane
    assert len(stack._panes) == 1 and not window.frame_panel.beside.isEnabled()
    assert stack._from_frame is False
    window.frame_panel.drawn.click()
    assert len(stack._panes) == 2 and window.frame_panel.beside.isEnabled()


def test_the_vector_bar_and_the_show_menu_steer_the_arrows_of_the_stack(window):
    window.load_preset("BALL_ACROSS_A_MERRY_GO_ROUND")
    stack = window.stack
    assert stack.show_velocity and stack.show_acceleration and stack.show_forces  # its shows
    assert not window.vector_bar.isHidden()  # the bar is offered over the stack, as over the plane
    assert not window.vector_bar.buttons["velocity"].isHidden()
    assert not window.vector_bar.buttons["components"].isEnabled()  # no components in the stack
    window.velocity_action.trigger()  # the Show menu's action, as the bar's button triggers it
    assert not stack.show_velocity and not window.vector_bar.buttons["velocity"].isChecked()
    window.acceleration_action.trigger()
    assert stack.show_acceleration is False
    window.force_arrows_action.trigger()
    assert not stack.show_forces
    window.force_arrows_action.trigger()
    assert stack.show_forces
    window.set_force_shown("Coriolis", False)
    assert "Coriolis" in stack.hidden_forces and "Coriolis" in window.plane.hidden_forces
    window.set_force_shown("Coriolis", True)
    assert "Coriolis" not in stack.hidden_forces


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
    window.set_stack_mode(False)  # the plane view's own reading of the same frame
    plane_path = window.plane._paths[ball]
    window.set_stack_mode(True)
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
