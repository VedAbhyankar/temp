"""The sandbox's frame toggle: the three axes at the origin, labelled with the frame's handedness,
and the cross products the scene reads through Scene.cross drawn as arrows and named (A1.27).
The toggle is off in a new scene, and the four handedness presets open with it on. The A1.27
bend is chosen in the Universe panel, right or left, as every other bend is. Drawn offscreen;
skipped where PySide6 is absent.
"""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

PRESETS = ("RIGHT_HAND_WHEEL", "MIRROR_HELIX", "LEFT_HANDED_WORLD", "FLAT_CROSS_PRODUCT")


@pytest.fixture(scope="module")
def app():
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


@pytest.fixture(scope="module")
def window(app):
    from viz.app import SandboxWindow

    sandbox = SandboxWindow()
    sandbox.resize(1600, 1000)
    sandbox.show()
    yield sandbox
    sandbox.pause()
    sandbox.close()


def test_the_frame_toggle_is_in_the_show_menu_and_off_in_a_new_scene(window):
    window.new_scene(3)
    assert window.handedness_action.text().startswith("Frame: axes")
    assert window.handedness_action in window.show_menu.actions()
    assert not window.handedness_action.isChecked()
    assert window.handedness_overlay not in window.plane.overlays
    assert window.handedness_overlay not in window.solid.overlays


def test_the_toggle_adds_the_overlay_to_the_plane_and_the_solid_view(window):
    window.new_scene(3)
    window.handedness_action.setChecked(True)
    assert window.handedness_overlay in window.plane.overlays
    assert window.handedness_overlay in window.solid.overlays
    window.handedness_action.setChecked(False)
    assert window.handedness_overlay not in window.plane.overlays


@pytest.mark.parametrize("key", PRESETS)
def test_each_handedness_preset_opens_with_the_toggle_on(window, key):
    window.load_preset(key)
    assert window.handedness_action.isChecked()
    assert window.handedness_overlay in window.solid.overlays
    assert window.handedness_overlay.reading is not None


@pytest.mark.parametrize("key", PRESETS)
def test_each_handedness_preset_draws_the_frame_and_its_cross_products(window, key):
    window.load_preset(key)
    for _ in range(3):
        window.step_once()
    window.plane.grab()  # paints the axes, the handedness and each cross product without error
    window.solid.grab()
    reading = window.handedness_overlay.reading
    assert len(reading["axes"]) == 3 and reading["triple"]["value"] in (1.0, -1.0)


def test_the_wheels_omega_is_drawn_from_its_pole_as_an_arrow_along_the_axle(window):
    window.load_preset("RIGHT_HAND_WHEEL")
    [omega] = window.handedness_overlay.reading["vectors"]
    assert omega["name"] == "Valve" and omega["symbol"] == "ω"
    assert [c["value"] for c in omega["vector"]["components"]][2] == pytest.approx(2.0, abs=1e-3)
    assert all(c["value"] == 0.0 for c in omega["at"]["components"])  # the hub, the origin


def test_a_left_handed_world_reads_left_and_its_omega_points_down_the_axle(window):
    window.load_preset("LEFT_HANDED_WORLD")
    reading = window.handedness_overlay.reading
    assert reading["handedness"] == "left" and reading["triple"]["value"] == -1.0
    [omega] = reading["vectors"]
    assert omega["vector"]["components"][2]["value"] == pytest.approx(-2.0, abs=1e-3)
    window.plane.grab()


def test_a_flat_cross_product_is_a_symbol_along_z_read_from_the_snapshot(window):
    window.load_preset("FLAT_CROSS_PRODUCT")
    window.step_once()
    reading = window.handedness_overlay.reading
    assert reading["handedness"] == "right"
    [row] = [r for r in reading["vectors"] if r["symbol"] == "r × v"]
    assert row["name"] == "Ball" and row["vector"]["components"][0]["value"] == 0.0
    assert row["vector"]["components"][2]["value"] != 0.0  # the scalar, drawn along z
    window.plane.grab()


def test_the_overlay_changes_the_drawing_of_the_solid_view(window):
    window.load_preset("RIGHT_HAND_WHEEL")
    window.handedness_action.setChecked(False)
    without = window.solid.grab().toImage()
    window.handedness_action.setChecked(True)
    with_frame = window.solid.grab().toImage()
    assert without != with_frame


def test_a_line_has_no_frame_to_read(app):
    from simulation.observables import readings
    from simulation.scene import Scene

    scene = Scene()  # one axis: Tier 0's line, no cross product
    assert readings.snapshot(scene)["handedness"] is None


def test_the_a1_27_bend_is_chosen_in_the_universe_panel_right_or_left(window):
    window.new_scene(3)
    panel = window.universe_panel
    group = panel.groups["A1.27"]
    control = group["control"]
    assert control.currentData() == "right" and not group["row"]["bent"]
    control.activated.emit(control.findData("left"))
    assert window.scene.frame_handedness()["handedness"] == "left"
    window.refresh()
    assert window.handedness_overlay.reading["handedness"] == "left"  # the snapshot reads the bend
    assert panel.groups["A1.27"]["row"]["bent"]
    group["restore"].click()
    assert window.scene.frame_handedness()["handedness"] == "right"
    assert window.scene.bends() == {}


def test_a_flat_wheels_omega_is_drawn_in_the_plane_and_the_solid_view(window):
    window.load_preset("UNIFORM_CIRCLE")
    window.handedness_action.setChecked(True)
    window.refresh()
    row = window.handedness_overlay.reading["vectors"][0]
    assert row["vector"]["axes"] == 3  # the scalar of a plane, drawn along z
    window.plane.grab()
    window.solid.grab()
    window.handedness_action.setChecked(False)
