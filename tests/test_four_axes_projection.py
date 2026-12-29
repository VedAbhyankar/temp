"""A space of four axes in the sandbox (A1.14): drawn as its projection on the plane of its first
two axes, labelled as a projection, with the other two axes' numbers read beside it.

FOUR_AXES_ORBITS opens in the plane view, and the readings give each body's shadow on x and y
(simulation.readings.projection). A body whose orbit lies in the z-w plane has no x or y, so it
is drawn at the origin, and its z and w are numbers in the Body page and on the view.

Run offscreen (QT_QPA_PLATFORM=offscreen); the window tests skip where PySide6 is absent.
"""

import math
import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from simulation.epistemic import inputs  # noqa: E402
from simulation import presets
from simulation.observables import readings
from simulation.scene import Scene  # noqa: E402

KEY = "FOUR_AXES_ORBITS"


def _run(steps):
    scene = presets.load(presets.find_preset(KEY))
    for _ in range(steps):
        scene.step()
    return scene


def test_the_projection_is_the_shadow_on_the_first_two_axes():
    scene = _run(20)
    snapshot = readings.snapshot(scene)
    projected = readings.projection(scene, snapshot)
    assert projected["projection"]["plane"] == ["x", "y"]
    assert projected["projection"]["left_out"] == ["z", "w"]
    for body in projected["objects"]:
        reading = scene.reading(body["id"])
        for key, vector in (("x", reading.x), ("v", reading.v), ("a", reading.a)):
            drawn = body[key]["components"]
            assert len(drawn) == 2
            assert drawn[0]["value"] == pytest.approx(vector[0].value, abs=1e-15)
            assert drawn[1]["value"] == pytest.approx(vector[1].value, abs=1e-15)
            length = math.hypot(vector[0].value, vector[1].value)
            assert body[key]["magnitude"]["value"] == pytest.approx(length, abs=1e-9)


def test_the_axes_left_out_are_numbers_in_the_readout():
    scene = _run(20)
    snapshot = readings.snapshot(scene)
    projected = readings.projection(scene, snapshot)
    for body in snapshot["objects"]:
        reading = scene.reading(body["id"])
        left = projected["projection"]["bodies"][body["id"]]
        assert left["x"][0]["value"] == pytest.approx(reading.x[2].value, abs=1e-15)
        assert left["x"][1]["value"] == pytest.approx(reading.x[3].value, abs=1e-15)
        assert left["v"][1]["value"] == pytest.approx(reading.v[3].value, abs=1e-15)


def test_the_fast_body_on_the_z_w_plane_is_drawn_at_the_origin():
    scene = _run(20)
    projected = readings.projection(scene, readings.snapshot(scene))
    fast = next(b for b in projected["objects"] if b["name"].startswith("Fast body"))
    assert fast["x"]["components"][0]["value"] == pytest.approx(0.0, abs=1e-9)
    assert fast["x"]["components"][1]["value"] == pytest.approx(0.0, abs=1e-9)
    left = projected["projection"]["bodies"][fast["id"]]
    assert left["x"][1]["value"] > 0.1  # w grows along the body's velocity along w (A1.14)


def test_a_scene_of_other_axes_is_its_own_snapshot():
    scene = Scene()
    scene.set_axes(2)  # not four axes
    snapshot = readings.snapshot(scene)
    assert snapshot["axes"] != 4
    assert readings.projection(scene, snapshot) is snapshot


def test_the_displacement_arrow_of_a_projection_is_its_shadow():
    scene = _run(20)
    body = readings.snapshot(scene)["objects"][1]["id"]  # the slow body, in the x-y plane
    shadow = readings.displacement(scene, body, 0.0, shadow=True)["vector"]
    assert len(shadow["components"]) == 2
    whole = readings.displacement(scene, body, 0.0)["vector"]
    assert len(whole["components"]) == 4


def test_a_source_has_no_arguments_in_four_axes():
    assert inputs.source_arguments("point charge", 4) is None
    assert inputs.source_arguments("point charge", 3) == "x y z q"


@pytest.fixture(scope="module")
def app():
    QtWidgets = pytest.importorskip("PySide6.QtWidgets")
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


@pytest.fixture
def window(app):
    from viz.app import SandboxWindow

    sandbox = SandboxWindow()
    yield sandbox
    sandbox.pause()
    sandbox.close()


def test_the_sandbox_opens_the_four_axis_preset_as_a_projection(window):
    window.load_preset(KEY)
    assert window.scene_view() is window.plane
    assert window.plane.projected["plane"] == ["x", "y"]
    assert window.plane.projected["left_out"] == ["z", "w"]
    assert not any(action.isChecked() for action in window.axes_actions.values())
    for _ in range(10):
        window.step_once()
    assert "w = " in window.inspector.left_out_note.text()


def test_the_views_draw_a_projection_with_every_vector_on(window):
    window.load_preset(KEY)
    for action in (window.velocity_action, window.acceleration_action, window.force_arrows_action,
                   window.position_action, window.displacement_action, window.components_action,
                   window.time_graphs_action):  # fmt: skip
        if not action.isChecked():  # trigger runs the switch's handler, as a click does
            action.trigger()
    window._set_values(True)
    window.graph_component.setCurrentIndex(3)  # the w component, read in the graphs (A1.14)
    window.refresh()
    assert window.plane.projected is not None
    assert window.plane.show_displacement and window.plane.show_components
    assert "w = " in window.inspector.left_out_note.text()
