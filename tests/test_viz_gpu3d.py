"""The GPU 3D view (viz.gpu3d, owner note 156) builds offscreen and holds one sphere for each body
it is given. Qt Quick 3D draws nothing offscreen (it needs a graphics API on a screen), so this
checks what the view hands the scene graph, the instanced spheres and the line segments; the
picture is the screenshot under docs/project/plans/gpu_3d_view/. Skipped where PySide6 has no
Qt Quick 3D (PySide6-Addons)."""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("PySide6.QtQuick3D")

from PySide6.QtWidgets import QApplication  # noqa: E402

from viz.gpu3d.benchmark import PATH_POINTS, stress_frames  # noqa: E402
from viz.gpu3d.view import Gpu3DView  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


@pytest.mark.parametrize("count", [1, 10, 100])
def test_the_view_draws_a_sphere_for_each_body(app, count):
    view = Gpu3DView()
    snapshot, paths = next(stress_frames(count, 1))
    view.show_state(snapshot, [], paths, {}, {}, None)
    assert view.sphere_count == count
    assert view.bodies.count == count
    assert view.segment_count == count * (PATH_POINTS)  # a path of 51 places has 50 segments


def test_the_view_reads_a_flat_scene_in_the_plane_z_equals_zero(app):
    view = Gpu3DView()
    snapshot, paths = next(stress_frames(3, 1))
    for body in snapshot["objects"]:
        body["x"] = {**body["x"], "components": body["x"]["components"][:2]}
    flat = {key: [p[:2] for p in found] for key, found in paths.items()}
    view.show_state(snapshot, [], flat, {}, {}, None)
    assert view.sphere_count == 3
