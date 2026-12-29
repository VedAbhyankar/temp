"""Bodies turning in three axes in the sandbox (Tier 6, A6.21): each body's principal axes, its
angular momentum L and its angular velocity ω drawn in the solid view, and read as system_readings
rows of the kind "body in space" (the kind view_rows lacked before, so the presets showed "No
systems in the scene").

The axes are the body's orientation turned into the scene's axes (A6.17): unit and at right
angles, and ω in the scene's axes is the body's ω along its own axes carried by those axes.

Run offscreen (QT_QPA_PLATFORM=offscreen); the window tests skip where PySide6 is absent.
"""

import math
import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from simulation import presets  # noqa: E402
from simulation.observables import system_readings

RACKET = "TENNIS_RACKET_FLIP"
TIER6 = ("TENNIS_RACKET_FLIP", "POINSOT_CONSTRUCTION", "TOUTATIS_TUMBLES", "MOON_LIBRATION",
         "PRECESSION_OF_THE_EQUINOXES")  # fmt: skip


def _run(key, steps):
    scene = presets.load(presets.find_preset(key))
    for _ in range(steps):
        scene.step()
    return scene


def _components(figure):
    return [c["value"] for c in figure["components"]]


def test_view_rows_gives_each_body_in_space_its_kind():
    scene = _run(RACKET, 30)
    rows = [
        row
        for row in system_readings.view_rows(scene)
        if row["kind"] == system_readings.BODY_IN_SPACE
    ]
    assert len(rows) == 1
    assert rows[0]["name"] == "Racket"
    assert rows[0]["watch"] == "flip"
    assert system_readings.spinning_rows(scene) == rows


def test_the_principal_axes_are_unit_and_at_right_angles():
    scene = _run(RACKET, 30)
    axes = system_readings.spinning(scene, "Racket")["axes"]
    vectors = [_components(axis) for axis in axes]
    for k, a in enumerate(vectors):
        assert math.hypot(*a) == pytest.approx(1.0, abs=1e-12)
        for b in vectors[k + 1 :]:
            assert sum(p * q for p, q in zip(a, b)) == pytest.approx(0.0, abs=1e-12)


def test_angular_momentum_and_velocity_are_the_scene_axes_readings():
    scene = _run(RACKET, 30)
    body = scene.system("Racket").body
    row = system_readings.spinning(scene, "Racket")
    assert _components(row["angular_momentum"]) == pytest.approx(
        [c.value for c in body.angular_momentum()], abs=1e-15
    )
    spin = _components(row["angular_velocity"])
    assert math.hypot(*spin) == pytest.approx(math.hypot(*[w.value for w in body.omega]), rel=1e-12)


def test_the_spin_in_the_scene_is_its_components_along_the_principal_axes():
    scene = _run(RACKET, 30)
    body = scene.system("Racket").body
    row = system_readings.spinning(scene, "Racket")
    total = [0.0, 0.0, 0.0]
    for k in range(3):
        along = [c.value for c in body.axis(k)]
        for i in range(3):
            total[i] += body.omega[k].value * along[i]
    assert _components(row["angular_velocity"]) == pytest.approx(total, abs=1e-12)


def test_the_momentum_stays_fixed_in_space_while_the_axes_turn():
    scene = _run(RACKET, 0)
    first = system_readings.spinning(scene, "Racket")["angular_momentum"]
    scene = _run(RACKET, 150)
    later = system_readings.spinning(scene, "Racket")["angular_momentum"]
    assert later["magnitude"]["value"] == pytest.approx(first["magnitude"]["value"], rel=1e-6)
    assert _components(later) == pytest.approx(_components(first), abs=1e-6)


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


@pytest.mark.parametrize("key", TIER6)
def test_every_tier6_body_in_space_preset_opens_in_the_solid_view(window, key):
    window.load_preset(key)
    for _ in range(3):
        window.step_once()
    assert window.scene_view() is window.solid
    assert window.solid.overlays  # the spin overlays are switched on
    assert window.spin_axes_overlay.rows
    assert window.spin_axes_overlay.points()


def test_the_spin_switches_are_in_the_show_menu_and_hide_their_part(window):
    window.load_preset(RACKET)
    window.refresh()
    assert window.spin_momentum_overlay in window.solid.overlays
    window.spin_momentum_action.setChecked(False)
    assert window.spin_momentum_overlay not in window.solid.overlays
    assert window.spin_axes_overlay in window.solid.overlays
    assert window.spin_momentum_action in window.show_menu.actions()
