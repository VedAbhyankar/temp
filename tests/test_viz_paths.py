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


def test_six_switches_in_the_show_menu_the_path_the_acceleration_parts_and_the_circle_on_at_first(window):
    assert set(window.path_actions) == set(PARTS)
    assert [window.path_actions[p].isChecked() for p in PARTS] == [True, False, False, True, True, True]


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


def test_a_circle_of_radius_two_metres_added_from_the_sandbox_reads_its_radius_back(window):
    from simulation.observables import readings

    name = window.add_path("circle", "2", "1")
    assert name, "the sandbox refused the path"
    row = next(p for p in readings.snapshot(window.scene)["paths"] if p["name"] == name)
    assert row["radius"]["value"] == pytest.approx(2.0, abs=1e-12)
    assert row["kind"] == "circle"


def test_each_plane_family_is_added_from_the_sandbox_and_the_helix_is_refused_in_the_plane(window):
    for family in ("spun-up wheel", "cycloid", "S-bend"):
        assert window.add_path(family, "2", "1"), family
    assert window.add_path("helix", "2", "1") is False  # a helix is in three axes (A1.20)
