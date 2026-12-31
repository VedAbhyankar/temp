"""Tests for cloth self-collision BVH + C99 parity, TetMesh3D OBJ compaction, sculpting, and path tracing."""

from __future__ import annotations

import math
from pathlib import Path
import struct
import subprocess
import tempfile

import pytest

from simulation.language.codegen.mesh_c_emitter import (
    compile_and_run_mesh_c,
    detect_openmp_flags,
    emit_cloth_c,
)
from simulation.solvers.mesh_dynamics import (
    ClothMesh3D,
    TetMesh3D,
    _closest_point_triangle_bary,
)
from simulation.solvers.mesh_sculpt import BRUSH_NAMES, MeshSculptor
from viz.film.path_tracer import Material, PathTracerScene, render_path_traced_c99


def _make_two_layer_cloth(
    gap: float = 0.012, *, self_collision: bool = True, thickness: float = 0.04
) -> ClothMesh3D:
    """Create two stacked 4x4 cloth patches within one mesh so VT/EE self-collision activates."""
    nx, ny = 4, 4
    verts = []
    tris = []
    for layer, y_val in enumerate((1.20, 1.20 + gap)):
        base = layer * nx * ny
        for j in range(ny):
            z = -0.45 + (j / (ny - 1)) * 0.90
            for i in range(nx):
                x = -0.45 + (i / (nx - 1)) * 0.90
                verts.append((x, y_val, z))
        for j in range(ny - 1):
            for i in range(nx - 1):
                a = base + j * nx + i
                b = a + 1
                c = a + nx
                d = c + 1
                tris.append((a, c, b))
                tris.append((b, c, d))
    cloth = ClothMesh3D(
        verts,
        tris,
        stiffness=5000.0,
        bend_stiffness=500.0,
        damping=0.4,
        floor_y=0.0,
        contact_radius=0.02,
        self_collision=self_collision,
        thickness=thickness,
        self_friction=0.2,
    )
    # Give the two layers a closing relative velocity so Coulomb friction engages too
    for i in range(nx * ny):
        cloth.vel[i] = [0.25, 0.8, -0.15]
        cloth.vel[nx * ny + i] = [-0.25, -0.8, 0.15]
    return cloth


def test_cloth_self_collision_separates_layers_and_zero_warning_c99():
    th = 0.05
    cloth = _make_two_layer_cloth(gap=0.012, self_collision=True, thickness=th)
    assert cloth.self_collision is True

    # Emit C99 before stepping so initial state matches identically
    emitted = emit_cloth_c(cloth, steps=12, dt=1.0 / 60.0, substeps=6, iterations=3, openmp=False)

    # Verify strict -Wall -Wextra -Werror compile (0 warnings)
    with tempfile.TemporaryDirectory(prefix="pe_sc_warn_") as td:
        src = Path(td) / "cloth_sc.c"
        exe = Path(td) / "cloth_sc"
        src.write_text(emitted.source_code, encoding="utf-8")
        proc = subprocess.run(
            ["clang", "-O3", "-std=c99", "-Wall", "-Wextra", "-Werror", "-ffp-contract=off", str(src), "-lm", "-o", str(exe)],
            capture_output=True,
            text=True,
            check=False,
        )
        assert proc.returncode == 0, f"C99 self-collision warnings/errors:\n{proc.stderr}"

    saw_self_contact = False
    for _ in range(12):
        cloth.step(1.0 / 60.0, substeps=6, iterations=3)
        if cloth.self_contact_count > 0:
            saw_self_contact = True
    assert saw_self_contact, "self-collision should register contacts on closing layers"
    assert math.isfinite(cloth.energy())

    # Check non-interpenetration: non-adjacent VT distances stay separated (>= 0.90 * thickness)
    min_vt = 1e9
    for i in range(len(cloth.pos)):
        pi = (cloth.pos[i][0], cloth.pos[i][1], cloth.pos[i][2])
        for a, b, c in cloth.triangles:
            if i == a or i == b or i == c:
                continue
            pa = (cloth.pos[a][0], cloth.pos[a][1], cloth.pos[a][2])
            pb = (cloth.pos[b][0], cloth.pos[b][1], cloth.pos[b][2])
            pc = (cloth.pos[c][0], cloth.pos[c][1], cloth.pos[c][2])
            cp, _u, _v, _w = _closest_point_triangle_bary(pi, pa, pb, pc)
            d = math.sqrt((pi[0] - cp[0]) ** 2 + (pi[1] - cp[1]) ** 2 + (pi[2] - cp[2]) ** 2)
            if d < min_vt:
                min_vt = d
    assert min_vt >= th * 0.90, f"cloth layers interpenetrated: min_vt={min_vt:.6f} < {th * 0.90:.6f}"

    # Verify < 1e-12 parity vs C99 kernel
    c_res = compile_and_run_mesh_c(emitted, openmp=False)
    err = max(
        abs(cloth.pos[i][k] - c_res["pos"][i][k])
        for i in range(len(cloth.pos))
        for k in range(3)
    )
    assert err < 1e-12, f"self-collision C99 parity drift: {err}"


def test_cloth_self_collision_default_off_and_c99_zero_warnings():
    cloth = ClothMesh3D.grid(nx=6, ny=6)
    assert cloth.self_collision is False
    emitted = emit_cloth_c(cloth, steps=5, dt=1.0 / 60.0, substeps=4, iterations=2, openmp=False)
    with tempfile.TemporaryDirectory(prefix="pe_nosc_warn_") as td:
        src = Path(td) / "cloth.c"
        exe = Path(td) / "cloth"
        src.write_text(emitted.source_code, encoding="utf-8")
        proc = subprocess.run(
            ["clang", "-O3", "-std=c99", "-Wall", "-Wextra", "-Werror", "-ffp-contract=off", str(src), "-lm", "-o", str(exe)],
            capture_output=True,
            text=True,
            check=False,
        )
        assert proc.returncode == 0, f"C99 default cloth warnings/errors:\n{proc.stderr}"


def test_tet_mesh_export_obj_compacts_surface_vertices(tmp_path: Path):
    tet = TetMesh3D.box(nx=3, ny=3, nz=3, size=(1.5, 1.5, 1.5), center=(0.0, 1.5, 0.0))
    assert len(tet.pos) == 64
    assert len(tet.surface_triangles) == 108

    compact_path = tmp_path / "tet_compact.obj"
    tet.export_obj(str(compact_path))  # compact_surface=True default
    verts = []
    faces = []
    for line in compact_path.read_text(encoding="utf-8").splitlines():
        if line.startswith("v "):
            verts.append(line)
        elif line.startswith("f "):
            faces.append([int(tok) for tok in line.split()[1:]])
    assert len(verts) == 56
    assert len(faces) == 108
    used = {idx for f in faces for idx in f}
    assert used == set(range(1, 57)), "every compacted vertex 1..56 must be referenced (0 pruned)"

    full_path = tmp_path / "tet_full.obj"
    tet.export_obj(str(full_path), compact_surface=False)
    full_verts = [ln for ln in full_path.read_text(encoding="utf-8").splitlines() if ln.startswith("v ")]
    assert len(full_verts) == 64


def test_mesh_sculptor_all_brushes_symmetry_undo_redo_and_export(tmp_path: Path):
    assert len(BRUSH_NAMES) == 6
    sculptor = MeshSculptor.icosphere(subdivisions=2, radius=1.0)
    base_verts = [p[:] for p in sculptor.vertices]

    # Ray picking hits front of sphere
    picked = sculptor.pick_surface((0.0, 0.0, 4.0), (0.0, 0.0, -1.0))
    assert picked is not None
    hit, nrm, _tri = picked
    assert abs(hit[2] - 1.0) < 0.08
    assert nrm[2] > 0.7

    for brush in BRUSH_NAMES:
        before = [p[:] for p in sculptor.vertices]
        count = sculptor.apply_brush(
            brush,
            (0.45, 0.25, 0.85),
            radius=0.65,
            strength=0.65,
            delta=(0.15, 0.10, 0.20),
        )
        assert count > 0, f"brush {brush} affected 0 vertices"
        disp = max(
            math.sqrt(
                (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2
            )
            for a, b in zip(before, sculptor.vertices)
        )
        assert disp > 1e-4, f"brush {brush} did not move any vertex"

    # Undo all 6 strokes back to exact initial state
    for _ in range(6):
        assert sculptor.undo() is True
    assert sculptor.can_undo is False
    assert sculptor.can_redo is True
    max_restore_err = max(
        abs(a[k] - b[k]) for a, b in zip(base_verts, sculptor.vertices) for k in range(3)
    )
    assert max_restore_err == 0.0

    # Redo restores sculpted state
    assert sculptor.redo() is True

    # X-symmetry check
    sym = MeshSculptor.icosphere(subdivisions=2, radius=1.0, symmetry_x=True)
    sym.apply_brush("inflate", (0.7, 0.0, 0.7), radius=0.5, strength=0.7)
    pos_disp = max(
        math.sqrt(sum((a[k] - b[k]) ** 2 for k in range(3)))
        for a, b in zip(base_verts, sym.vertices)
        if b[0] > 0.2
    )
    neg_disp = max(
        math.sqrt(sum((a[k] - b[k]) ** 2 for k in range(3)))
        for a, b in zip(base_verts, sym.vertices)
        if b[0] < -0.2
    )
    assert pos_disp > 0.01 and neg_disp > 0.01
    assert abs(pos_disp - neg_disp) < 1e-3

    obj_path = tmp_path / "sculpt.obj"
    usda_path = tmp_path / "sculpt.usda"
    sculptor.export_obj(str(obj_path))
    sculptor.export_usda(str(usda_path))
    assert "v " in obj_path.read_text(encoding="utf-8")
    assert usda_path.read_text(encoding="utf-8").startswith("#usda 1.0")


def test_sculpt_studio_widget_offscreen_render(tmp_path: Path):
    from PySide6.QtWidgets import QApplication
    from viz.views.sculpt_studio import SculptStudioWidget

    app = QApplication.instance() or QApplication([])
    assert app is not None
    widget = SculptStudioWidget()
    widget.set_brush("crease")
    widget.symmetry_box.setChecked(True)
    widget.sculptor.apply_brush("inflate", (0.35, 0.2, 0.9), radius=0.6, strength=0.75)
    widget._sync_history_buttons()
    assert widget.undo_btn.isEnabled() is True

    png_path = tmp_path / "sculpt_studio.png"
    widget.save_png(png_path, width=400, height=300)
    raw = png_path.read_bytes()
    assert raw[:8] == b"\x89PNG\r\n\x1a\n"
    assert len(raw) > 2000

    assert widget.undo() is True
    assert widget.redo() is True
    widget.export_obj(tmp_path / "ui_sculpt.obj")
    widget.export_usda(tmp_path / "ui_sculpt.usda")
    assert (tmp_path / "ui_sculpt.obj").is_file()
    assert (tmp_path / "ui_sculpt.usda").is_file()


def _build_showcase_pathtrace_scene() -> PathTracerScene:
    scene = PathTracerScene(sky_enabled=True, exposure=1.15)
    scene.set_camera((0.0, 2.3, 4.8), (0.0, 0.75, 0.0), fov_deg=42.0)

    floor_m = scene.add_material(Material(kind="lambertian", albedo=(0.70, 0.68, 0.64)))
    cloth_m = scene.add_material(Material(kind="lambertian", albedo=(0.78, 0.28, 0.22)))
    gold_m = scene.add_material(Material(kind="ggx", albedo=(0.94, 0.76, 0.34), roughness=0.18, metallic=0.95))
    glass_m = scene.add_material(Material(kind="glass", albedo=(0.96, 0.99, 0.98), ior=1.5))

    scene.add_quad((-5.0, 0.0, -5.0), (-5.0, 0.0, 5.0), (5.0, 0.0, 5.0), (5.0, 0.0, -5.0), floor_m)
    scene.add_area_light((0.0, 4.0, 1.5), 2.4, 2.4, (8.0, 7.6, 6.8), facing=(0.0, -1.0, -0.25))

    # Sculpted cloth drape
    cloth = ClothMesh3D.grid(nx=10, ny=10, width=2.4, height=2.4, y=1.9, floor_y=0.0)
    cloth.add_sphere_obstacle((0.0, 0.75, 0.0), 0.68)
    for _ in range(30):
        cloth.step(1.0 / 60.0, substeps=4, iterations=2)
    scene.add_mesh(cloth.positions3(), cloth.triangles, cloth_m, smooth_normals=True)

    # GGX metallic sphere & dielectric glass sphere
    scene.add_sphere((-1.55, 0.55, 0.55), 0.55, gold_m, stacks=10, slices=16)
    scene.add_sphere((1.55, 0.55, 0.55), 0.55, glass_m, stacks=10, slices=16)
    return scene


def test_path_tracer_python_and_c99_render_non_blank_pngs(tmp_path: Path):
    scene = _build_showcase_pathtrace_scene()

    # Pure-Python path tracer
    py_png = tmp_path / "pt_python.png"
    w, h, rgb = scene.render_python(48, 36, samples_per_pixel=2, max_depth=4, seed=7)
    assert (w, h) == (48, 36)
    assert len(rgb) == 48 * 36 * 3
    mean_py = sum(rgb) / len(rgb)
    spread_py = max(rgb) - min(rgb)
    assert mean_py > 5.0 and spread_py > 20
    scene.render_python_png(py_png, 48, 36, samples_per_pixel=2, max_depth=4, seed=7)
    assert py_png.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"

    # Standalone C99 (+ OpenMP when available) path tracer with strict 0-warning compile
    c99_png = tmp_path / "pt_c99.png"
    use_omp = detect_openmp_flags("clang") is not None
    res = render_path_traced_c99(
        scene,
        c99_png,
        width=160,
        height=120,
        samples_per_pixel=8,
        max_depth=5,
        openmp=use_omp,
        seed=11,
    )
    assert res["warnings"] == ""
    assert res["mean_luma"] > 10.0
    raw = c99_png.read_bytes()
    assert raw[:8] == b"\x89PNG\r\n\x1a\n"
    ihdr_w, ihdr_h = struct.unpack(">II", raw[16:24])
    assert (ihdr_w, ihdr_h) == (160, 120)
