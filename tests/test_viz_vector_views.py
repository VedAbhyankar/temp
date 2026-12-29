"""The vector views: a toggle for each vector, the components beside the vector, and x-t and y-t
beside the path, from Tier 1 on.

A scene of one axis (Tier 0) shows only its track and x-t: the vector bar is hidden and the
vector actions are off. A scene of two axes offers the place r from the origin, the displacement
from a chosen start, the velocity, the acceleration, each force by name and the net force, the
components along the axes, and x(t) and y(t) beside the path. A preset can ask for any of them.
Every arrow and every graph point is one the simulation read out.

Run offscreen (QT_QPA_PLATFORM=offscreen); skipped where PySide6 is absent.
"""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from mathematics.core.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)
from mathematics.geometry.vector import Vector2  # noqa: E402
from mathematics.core.units_dynamics import KILOGRAM, NEWTON  # noqa: E402
from simulation import presets  # noqa: E402
from simulation.observables import readings
from simulation.scene import Scene  # noqa: E402

MS, MS2 = METRE_PER_SECOND, METRE_PER_SECOND_SQUARED

pytestmark = pytest.mark.slow  # one sandbox window is built for the module


@pytest.fixture(scope="module")
def app():
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


@pytest.fixture(scope="module")
def sandbox(app):
    from viz.app import SandboxWindow

    shown = SandboxWindow()
    shown.resize(1600, 980)
    shown.show()
    app.processEvents()
    yield shown
    shown.pause()
    shown.close()


@pytest.fixture
def window(sandbox):
    """The one sandbox, with the views' settings as a new window has them."""
    sandbox.apply_shows(("velocity", "forces"))
    sandbox.panels.open("Vectors")  # the window opens without the bar; the Panels menu offers it
    yield sandbox
    sandbox.pause()


def thrown_ball():
    scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
    ball = scene.add_object(
        "Ball",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(decimal("15", MS), decimal("20", MS)),
        a=Vector2(0.0 * MS2, decimal("-9.8", MS2)),
    )
    return scene, ball


def pushed_block():
    scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
    block = scene.add_body(
        "Block",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * MS, 0.0 * MS),
        mass=decimal("2", KILOGRAM),
    )
    scene.set_force(block.id, "push", Vector2(decimal("6", NEWTON), decimal("8", NEWTON)))
    return scene, block


def step(window, count):
    for _ in range(count):
        window.step_once()
    QtWidgets.QApplication.processEvents()


def hovers(window):
    """The texts of the arrows the plane drew in its last paint."""
    window.plane.grab()
    return [text for _, _, text in window.plane._arrows]


def test_a_line_has_no_vectors_to_show(window):
    window.load_preset("THROWN_UP")  # a line; BALL_DROP is a plane's since the planet's pull (a mass) replaced the given 9.8
    assert not window.vector_bar.isVisible()
    assert not window.component_graphs.isVisible()
    for action in (window.position_action, window.displacement_action,
                   window.components_action, window.time_graphs_action):  # fmt: skip
        assert not action.isEnabled()


def test_a_plane_offers_the_bar_and_a_toggle_for_each_vector(window):
    scene, ball = thrown_ball()
    window.open_scene(scene)
    step(window, 50)
    assert window.vector_bar.isVisible()
    assert window.position_action.isEnabled() and window.displacement_action.isEnabled()
    assert set(window.vector_bar.buttons) == {
        "position", "displacement", "gap", "relative velocity", "velocity", "acceleration", "components", "time graphs", "orbit",
    }  # fmt: skip
    assert not any("position r" in text for text in hovers(window))
    window.position_action.trigger()  # the Show menu's item, and the button follows it
    assert window.plane.show_position and window.vector_bar.buttons["position"].isChecked()
    assert any("position r" in text for text in hovers(window))
    window.position_action.trigger()
    assert not any("position r" in text for text in hovers(window))


def test_the_position_arrow_is_the_places_own_components_from_the_origin(window):
    scene, ball = thrown_ball()
    window.open_scene(scene)
    step(window, 100)
    window.position_action.trigger()
    place = readings.figure(window.scene.reading(ball.id).x)
    [text] = [t for t in hovers(window) if "position r" in t]
    from viz.chrome.formatting import figure_text

    assert figure_text(place, 6) in text


def test_the_displacement_is_measured_from_the_start_chosen(window):
    scene, ball = thrown_ball()
    window.open_scene(scene)
    step(window, 100)
    window.displacement_action.trigger()
    assert window.set_displacement_start("0.5")
    shown = window.plane.displacements[ball.id]
    assert shown["since"]["value"] == pytest.approx(0.5, abs=1e-9)
    assert shown == readings.displacement(window.scene, ball.id, 0.5)
    assert any("displacement" in text for text in hovers(window))
    assert not window.set_displacement_start("soon")  # refused, and the start is kept
    assert window.displacement_start == pytest.approx(0.5)


def test_each_force_is_hidden_by_its_name(window):
    scene, block = pushed_block()
    window.open_scene(scene)
    step(window, 20)
    names = [name for _, name in window.vector_bar._force_names]
    assert names == ["push", "net force"]
    assert window.vector_bar.forces_button.isVisible()
    assert any("push" in t for t in hovers(window))
    window.set_force_shown("push", False)
    assert not any(": push" in t for t in hovers(window))
    assert any("net force" in t for t in hovers(window))
    window.set_force_shown("net force", False)
    assert not any("net force" in t for t in hovers(window))
    window.set_force_shown("push", True)
    window.set_force_shown("net force", True)
    assert any("net force" in t for t in hovers(window))


def test_a_scene_without_a_mass_offers_no_forces_menu(window):
    scene, _ = thrown_ball()
    window.open_scene(scene)
    assert not window.vector_bar.forces_button.isVisible()


def test_components_are_drawn_along_the_axes_from_the_tail(window, app):
    scene, _ = thrown_ball()
    window.open_scene(scene)
    step(window, 20)
    from PySide6.QtGui import QImage

    def ink():
        picture = window.plane.grab().toImage()
        return sum(
            1
            for x in range(0, picture.width(), 2)
            for y in range(0, picture.height(), 2)
            if picture.pixelColor(x, y).alpha()
            and picture.pixelColor(x, y).blue() > 180
            and picture.pixelColor(x, y).red() < 140
        )

    assert isinstance(window.plane.grab().toImage(), QImage)
    plain = ink()
    window.components_action.trigger()
    assert window.plane.show_components
    assert ink() > plain  # arrows of v_x and v_y, in the velocity's blue, beside it


def test_the_time_graphs_sit_beside_the_path_and_hold_the_recorded_track(window):
    scene, ball = thrown_ball()
    window.open_scene(scene)
    step(window, 100)
    assert not window.component_graphs.isVisible()
    window.time_graphs_action.trigger()
    assert window.component_graphs.isVisible()
    [track] = window.component_graphs._tracks
    assert track == readings.track(window.scene, ball.id, track["time"].__len__() + 1)
    assert track["axes"] == 2 and len(track["places"]) == 2
    low, high = window.component_graphs.value_range(1)
    assert low < 0.0 < high  # the whole previewed run's heights, from the throw
    window.new_scene(1)
    assert not window.component_graphs.isVisible()  # a line has x-t on the track alone


def test_the_projectile_preset_draws_what_it_asks(window):
    window.load_preset("PROJECTILE_IN_COMPONENTS")
    plane = window.plane
    assert plane.show_velocity and plane.show_acceleration and plane.show_displacement
    assert plane.show_components and not plane.show_position
    assert window.time_graphs_action.isChecked() and window.component_graphs.isVisible()
    assert not window.position_action.isChecked()
    assert presets.find_preset("PROJECTILE_IN_COMPONENTS").tier == 1


def test_a_preset_can_only_ask_for_what_the_views_draw():
    from simulation.presets.preset import Preset

    with pytest.raises(ValueError):
        Preset("LAUNCH_45", "x", "y", lambda scene: None, focus="Ball", view="plane",
               shows=("curl",))  # fmt: skip
