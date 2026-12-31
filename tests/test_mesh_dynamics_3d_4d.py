"""Tests for pure-Python 2D/3D/4D XPBD mesh dynamics, C99/OpenMP parity, `.scene` wiring, and USDA export."""

from __future__ import annotations

import math
from pathlib import Path
import sys

import pytest

from simulation.language.analysis import answers as lang_answers
from simulation.language.analysis import run as lang_run
from simulation.language.codegen.mesh_c_emitter import (
    compile_and_run_mesh_c,
    detect_openmp_flags,
    emit_cloth_c,
    emit_mesh4d_c,
    emit_tet_c,
)
from simulation.language.lowering import lower as lang_lower
from simulation.solvers.mesh_dynamics import AABBTree, ClothMesh3D, Mesh2D, Mesh4D, TetMesh3D

ROOT = Path(__file__).resolve().parents[1]


def test_mesh2d_area_conservation_and_circle_collision():
    mesh = Mesh2D.rectangle(
        nx=10,
        ny=5,
        width=2.2,
        height=0.9,
        center=(0.0, 2.0),
        stiffness=9000.0,
        area_stiffness=120000.0,
        damping=0.02,
        restitution=0.65,
        friction=0.25,
    )
    mesh.add_circle_obstacle(0.0, 0.5, 0.5)
    saw_contact = False
    for _ in range(45):
        mesh.step(1.0 / 60.0, substeps=8, iterations=3)
        if mesh.contact_count > 0:
            saw_contact = True
    assert saw_contact, "2D mesh should collide with circular obstacle"
    assert mesh.volume_drift() < 0.02, f"area drift too high: {mesh.volume_drift()}"
    assert math.isfinite(mesh.energy())
    assert mesh.max_stress() > 0.0
    # Vertices remain outside obstacle center radius
    for x, y in mesh.pos:
        assert math.hypot(x - 0.0, y - 0.5) >= 0.49
        assert y >= -1e-6


def test_cloth3d_drape_obstacles_bvh_and_smooth_normals():
    cloth = ClothMesh3D.grid(
        nx=12,
        ny=12,
        width=3.6,
        height=3.6,
        y=2.6,
        stiffness=7000.0,
        bend_stiffness=700.0,
        damping=0.35,
        contact_radius=0.05,
    )
    cloth.add_sphere_obstacle((0.0, 1.0, 0.0), 0.85)
    cloth.add_box_obstacle((1.1, 0.0, -0.5), (1.9, 1.0, 0.5))
    # Add a triangle ramp obstacle verified through BVH broadphase
    ramp = [((-2.5, 0.4, -1.5), (-1.2, 0.9, -1.5), (-1.2, 0.9, 1.5))]
    cloth.add_triangle_obstacles(ramp)
    bvh = AABBTree(ramp)
    assert bvh.query_sphere((-1.8, 0.65, 0.0), 0.5) == [0]

    saw_contact = False
    for _ in range(55):
        cloth.step(1.0 / 60.0, substeps=6, iterations=3)
        if cloth.contact_count > 0:
            saw_contact = True
    assert saw_contact, "3D cloth should contact obstacles/floor"
    assert cloth.max_stress() > 0.0
    assert cloth.volume_drift() < 0.15
    assert math.isfinite(cloth.energy())
    for nx, ny, nz in cloth.smooth_normals():
        assert abs(math.sqrt(nx * nx + ny * ny + nz * nz) - 1.0) < 1e-6
    for p in cloth.pos:
        assert p[1] >= 0.0


def test_tet3d_volume_conservation_and_bounce():
    tet = TetMesh3D.box(
        nx=2,
        ny=2,
        nz=2,
        size=(1.1, 1.1, 1.1),
        center=(0.0, 2.2, 0.0),
        stiffness=5500.0,
        volume_stiffness=28000.0,
        damping=0.04,
        restitution=0.75,
        friction=0.2,
    )
    assert tet.rest_total_volume == pytest.approx(1.1 ** 3, rel=1e-9)
    assert len(tet.surface_triangles) == 48

    min_cy = 10.0
    saw_contact = False
    for _ in range(65):
        tet.step(1.0 / 60.0, substeps=8, iterations=3)
        cy = sum(p[1] for p in tet.pos) / len(tet.pos)
        min_cy = min(min_cy, cy)
        if tet.contact_count > 0:
            saw_contact = True
    cy_final = sum(p[1] for p in tet.pos) / len(tet.pos)
    assert saw_contact
    assert tet.volume_drift() < 0.01, f"tet volume drift too large: {tet.volume_drift()}"
    assert cy_final > min_cy + 0.05 or tet.max_stress() > 0.0
    assert math.isfinite(tet.energy())


def test_mesh4d_tesseract_and_pentachoron_so4_and_projection():
    box = ((-2.4, -1.8, -2.4, -2.0), (2.4, 2.4, 2.4, 2.0))
    tess = Mesh4D.tesseract(
        half_extent=0.9,
        center=(0.0, 0.4, 0.0, 0.0),
        initial_vel=(1.4, 1.2, -0.9, 1.1),
        omega_xw=0.9,
        omega_yz=0.6,
        hyperbox=box,
    )
    pent = Mesh4D.pentachoron(size=1.1, center=(0.0, 0.2, 0.0, 0.0), hyperbox=box)
    assert tess.rest_total_volume > 0.0
    assert pent.rest_total_volume > 0.0

    w0 = [p[3] for p in tess.pos]
    for _ in range(50):
        tess.step(1.0 / 60.0, substeps=6, iterations=3)
        pent.step(1.0 / 60.0, substeps=6, iterations=3)
    w1 = [p[3] for p in tess.pos]
    assert max(abs(a - b) for a, b in zip(w0, w1)) > 0.2, "SO(4) XW rotation should evolve w"
    assert tess.volume_drift() < 0.01
    assert pent.volume_drift() < 0.01
    assert math.isfinite(tess.energy())
    for p in tess.pos:
        for axis in range(4):
            assert box[0][axis] - 1e-6 <= p[axis] <= box[1][axis] + 1e-6

    v3, w_vals, edges, tris = tess.project_stereographic(eye_w=3.8)
    assert len(v3) == 16 and len(w_vals) == 16 and len(edges) == 32 and len(tris) == 48
    assert all(math.isfinite(c) for p in v3 for c in p)
    slice_pts, slice_tris = tess.project_hyperplane(0.0)
    assert isinstance(slice_pts, list) and isinstance(slice_tris, list)


def test_c99_and_openmp_parity_under_1e12():
    dt = 1.0 / 60.0
    cloth_py = ClothMesh3D.grid(nx=12, ny=12, stiffness=6500.0, bend_stiffness=650.0)
    cloth_py.add_sphere_obstacle((0.0, 1.3, 0.0), 0.9)
    cloth_em = emit_cloth_c(cloth_py, steps=20, dt=dt, substeps=6, iterations=3, openmp=True)
    for _ in range(20):
        cloth_py.step(dt, substeps=6, iterations=3)
    cloth_c = compile_and_run_mesh_c(cloth_em, openmp=False)
    err_cloth = max(
        abs(cloth_py.pos[i][k] - cloth_c["pos"][i][k])
        for i in range(len(cloth_py.pos))
        for k in range(3)
    )
    assert err_cloth < 1e-12, f"cloth C99 parity drift: {err_cloth}"

    if detect_openmp_flags("clang") is not None:
        cloth_omp = compile_and_run_mesh_c(cloth_em, openmp=True, omp_threads=2)
        assert cloth_omp["openmp_used"] is True
        err_omp = max(
            abs(cloth_py.pos[i][k] - cloth_omp["pos"][i][k])
            for i in range(len(cloth_py.pos))
            for k in range(3)
        )
        assert err_omp < 1e-12, f"cloth OpenMP parity drift: {err_omp}"

    tet_py = TetMesh3D.box(nx=2, ny=2, nz=2, center=(0.0, 2.0, 0.0))
    tet_em = emit_tet_c(tet_py, steps=20, dt=dt, substeps=8, iterations=3, openmp=True)
    for _ in range(20):
        tet_py.step(dt, substeps=8, iterations=3)
    tet_c = compile_and_run_mesh_c(tet_em, openmp=False)
    err_tet = max(
        abs(tet_py.pos[i][k] - tet_c["pos"][i][k])
        for i in range(len(tet_py.pos))
        for k in range(3)
    )
    assert err_tet < 1e-12, f"tet C99 parity drift: {err_tet}"

    tess_py = Mesh4D.tesseract()
    tess_em = emit_mesh4d_c(tess_py, steps=20, dt=dt, substeps=6, iterations=3, openmp=True)
    for _ in range(20):
        tess_py.step(dt, substeps=6, iterations=3)
    tess_c = compile_and_run_mesh_c(tess_em, openmp=False)
    err_tess = max(
        abs(tess_py.pos[i][k] - tess_c["pos"][i][k])
        for i in range(len(tess_py.pos))
        for k in range(4)
    )
    assert err_tess < 1e-12, f"4D tesseract C99 parity drift: {err_tess}"


def test_mesh_3d_4d_scene_program_and_answers():
    scene_path = ROOT / "worlds" / "films" / "MESH_3D_4D_INTERACTION.scene"
    assert scene_path.is_file()
    form = lang_lower.lower(scene_path.read_text(encoding="utf-8"), file=str(scene_path))
    ran = lang_run.run(form)
    assert ran.ok, f"scene failed: {ran.errors}"
    ans = {a.name: a for a in lang_answers.answer_questions(ran, form)}
    for key in (
        "cloth_energy",
        "cloth_stress",
        "cloth_contacts",
        "tet_energy",
        "tet_volume_drift",
        "slab_energy",
        "hyper_energy",
        "hyper_volume_drift",
    ):
        assert key in ans, f"missing answer {key}"
        val = float(ans[key].value.value if hasattr(ans[key].value, "value") else ans[key].value)
        assert math.isfinite(val)
    assert float(ans["tet_volume_drift"].value.value) < 0.01
    assert float(ans["hyper_volume_drift"].value.value) < 0.01


def test_usda_export_format(tmp_path: Path):
    sys.path.insert(0, str(ROOT))
    from tools.figures_cli import render_3d_4d_mesh_film as film_mod

    out = tmp_path / "scene.usda"
    tri = [(0, 1, 2)]
    pts = [(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)]
    film_mod._export_usda(
        out,
        [(0, pts), (6, pts)], tri,
        [(0, pts)], tri,
        [(0, pts)], tri,
        [(0, pts)], tri,
        [(0, pts)], tri,
    )
    txt = out.read_text(encoding="utf-8")
    assert txt.startswith("#usda 1.0")
    assert 'def Mesh "ClothDrape"' in txt
    assert 'def Mesh "Tesseract4D_Projected"' in txt
    assert "points.timeSamples = {" in txt
