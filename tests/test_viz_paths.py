"""The sandbox at Tier 1's re-opening 9: prescribed paths, T, N, the two parts of the
acceleration and the osculating circle drawn on the plane from the snapshot's "paths" alone
(A1.25). Run offscreen; skipped where PySide6 is absent.
"""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

PARTS = ("path", "tangent", "normal", "along", "across", "circle")
PRESETS = ("UNIFORM_CIRCLE", "WHEEL_SPUN_UP", "CAR_THROUGH_A_BEND", "PROJECTILE_DECOMPOSED",
           "CYCLOID_CUSP", "MOON_CENTRIPETAL", "HUYGENS_CENTRIFUGA", "S_BEND")  # fmt: skip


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


def test_six_switches_in_the_show_menu_the_path_alone_on_at_first(window):
    assert set(window.path_actions) == set(PARTS)
    assert [window.path_actions[p].isChecked() for p in PARTS] == [True] + [False] * 5


@pytest.mark.parametrize("key", PRESETS)
def test_each_curvilinear_preset_draws_every_part_from_the_snapshot(window, key):
    window.load_preset(key)
    for part in PARTS:
        window.path_actions[part].setChecked(True)
    for _ in range(3):
        window.step_once()
    [row] = window.path_overlays["path"].rows
    assert row["trace"] and window.path_overlays["path"].points()
    assert window.path_overlays["circle"].points() == []  # only the trace widens the view
    window.plane.grab()  # paints the trace, T, N, both parts and the circle without error


def test_the_cusp_draws_the_body_with_no_frame(window):
    window.load_preset("CYCLOID_CUSP")  # t = 0: the valve rests on the ground
    for part in PARTS:
        window.path_actions[part].setChecked(True)
    [row] = window.path_overlays["path"].rows
    assert row["refused"] and row["tangent"] is None and row["radius"] is None
    window.plane.grab()
    window.load_preset("COMPLEMENTARY_ANGLES")  # a plane with no prescribed path
    assert window.path_overlays["path"].rows == []
