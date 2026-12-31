"""Tests for 3D adaptive tetrahedral mesher, P1 FEM solver, CAD engine, and CAD Studio UI."""

from __future__ import annotations

import math
import os
from pathlib import Path
import shutil
import struct
import subprocess
import pytest

from simulation.solvers.cad_author import (
    BoxPart,
    CADDocument,
    CylinderPart,
    ExtrudeSolid,
    RevolveSolid,
    SpherePart,
    eval_param_expr,
    surface_volume_estimate,
)
from simulation.solvers.tet_mesh3d import (
    AdaptiveTetMesh3D,
    FEMSolver3D,
    orient3d,
    tet_quality,
    tet_volume,
)


def test_orient3d_exact_near_coplanar():
    a = (0.0, 0.0, 0.0)
    b = (1.0, 1.0, 1.0)
    c = (2.0, 2.0, 2.0 + 1e-15)
    d = (3.0, 3.0, 3.0)
    val = orient3d(a, b, c, d)
    assert val == 0.0 or math.isfinite(val)

    # Strictly positive corner tet and its swapped negative twin.
    assert orient3d((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)) == pytest.approx(1.0)
    assert orient3d((0.0, 0.0, 0.0), (0.0, 1.0, 0.0), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0)) == pytest.approx(-1.0)

    # Perturbed near-coplanar plane where naive float subtraction cancels out.
    p0 = (1.0, 0.0, 0.0)
    p1 = (1.0 + 1e-8, 1.0, 0.0)
    p2 = (1.0, 0.0, 1.0)
    p3 = (1.0 + 1e-14, 0.5, 0.5)
    det_pos = orient3d(p0, p1, p2, p3)
    det_neg = orient3d(p0, p2, p1, p3)
    assert det_pos != 0.0
    assert math.copysign(1.0, det_pos) == -math.copysign(1.0, det_neg)


def test_box_mesh_quality_and_conformity():
    n = 4
    mesh = AdaptiveTetMesh3D.box(((0.0, 0.0, 0.0), (1.0, 1.0, 1.0)), subdivisions=n)
    ok, msg = mesh.check_conforming()
    assert ok, msg
    report = mesh.quality_report()
    assert report["num_nodes"] == (n + 1) ** 3
    assert report["num_tets"] == 6 * n**3
    assert report["num_boundary_faces"] == 12 * n**2
    assert report["all_positive_volume"] is True
    assert report["total_volume"] == pytest.approx(1.0, rel=1e-12)
    assert report["min_dihedral_deg"] > 30.0
    assert report["max_dihedral_deg"] < 120.0
    assert report["min_radius_ratio"] > 0.5

    # Regular tetrahedron attains unit radius ratio and 70.5288 deg dihedral angle.
    reg = tet_quality((1.0, 1.0, 1.0), (1.0, -1.0, -1.0), (-1.0, 1.0, -1.0), (-1.0, -1.0, 1.0))
    assert reg["radius_ratio"] == pytest.approx(1.0, rel=1e-12)
    assert reg["min_dihedral_deg"] == pytest.approx(math.degrees(math.acos(1.0 / 3.0)), rel=1e-9)


def test_rivara_adaptive_refinement_stays_conforming():
    mesh = AdaptiveTetMesh3D.box(((0.0, 0.0, 0.0), (1.0, 1.0, 1.0)), subdivisions=3)
    initial_tets = len(mesh.tets)

    # Local corner indicator triggers targeted Rivara longest-edge bisection.
    splits = mesh.refine_by_indicator(
        lambda x, y, z: math.exp(-30.0 * ((x - 0.15) ** 2 + (y - 0.15) ** 2 + (z - 0.15) ** 2)),
        fraction=0.15,
    )
    assert splits > 0
    assert len(mesh.tets) > initial_tets
    ok, msg = mesh.check_conforming()
    assert ok, msg
    rep = mesh.quality_report()
    assert rep["all_positive_volume"] is True
    assert rep["total_volume"] == pytest.approx(1.0, rel=1e-11)
    assert rep["min_dihedral_deg"] > 10.0

    # Gradient-driven refinement using a localized peak field.
    u_peak = [
        math.exp(-25.0 * ((x - 0.8) ** 2 + (y - 0.8) ** 2 + (z - 0.8) ** 2))
        for x, y, z in mesh.nodes
    ]
    before_grad = len(mesh.tets)
    splits2 = mesh.refine_by_gradient(u_peak, fraction=0.12)
    assert splits2 > 0
    assert len(mesh.tets) > before_grad
    ok2, msg2 = mesh.check_conforming()
    assert ok2, msg2
    rep2 = mesh.quality_report()
    assert rep2["all_positive_volume"] is True
    assert rep2["total_volume"] == pytest.approx(1.0, rel=1e-11)


def test_from_sdf_sphere_conformance_and_volume():
    radius = 0.8
    sdf = lambda x, y, z: math.sqrt(x * x + y * y + z * z) - radius
    mesh = AdaptiveTetMesh3D.from_sdf(
        sdf,
        ((-1.0, -1.0, -1.0), (1.0, 1.0, 1.0)),
        subdivisions=5,
        refine_passes=1,
        project_boundary=True,
    )
    ok, msg = mesh.check_conforming()
    assert ok, msg
    rep = mesh.quality_report()
    assert rep["all_positive_volume"] is True
    assert rep["min_dihedral_deg"] > 4.0

    exact_vol = (4.0 / 3.0) * math.pi * radius**3
    rel_vol_err = abs(rep["total_volume"] - exact_vol) / exact_vol
    assert rel_vol_err < 0.08

    # Boundary nodes lie close to the sphere surface.
    bnodes = mesh.boundary_nodes()
    max_abs_sdf = max(abs(sdf(*mesh.nodes[i])) for i in bnodes)
    assert max_abs_sdf < 0.25


def test_fem_solver_3d_linear_exact_and_o_h2_convergence():
    # Non-homogeneous linear exact solution is reproduced to PCG tolerance.
    mesh_lin = AdaptiveTetMesh3D.box(((0.0, 0.0, 0.0), (1.0, 1.0, 1.0)), subdivisions=3)
    solver_lin = FEMSolver3D(mesh_lin)
    exact_lin = lambda x, y, z: 2.0 * x - 3.0 * y + z + 0.5
    u_lin = solver_lin.solve_poisson(0.0, dirichlet_fn=exact_lin, tol=1e-13)
    assert solver_lin.max_nodal_error(u_lin, exact_lin) < 1e-10

    # O(h^2) convergence on unit cube: u(x,y,z) = sin(pi x) sin(pi y) sin(pi z).
    exact = lambda x, y, z: math.sin(math.pi * x) * math.sin(math.pi * y) * math.sin(math.pi * z)
    source = lambda x, y, z: 3.0 * math.pi * math.pi * exact(x, y, z)
    ns = (4, 8, 12)
    errs: list[float] = []
    hs: list[float] = []
    for n in ns:
        m = AdaptiveTetMesh3D.box(((0.0, 0.0, 0.0), (1.0, 1.0, 1.0)), subdivisions=n)
        s = FEMSolver3D(m)
        u = s.solve_poisson(source, dirichlet_fn=0.0, tol=1e-12)
        errs.append(s.l2_error(u, exact, relative=True))
        hs.append(1.0 / n)

    rate_4_8 = math.log(errs[0] / errs[1]) / math.log(hs[0] / hs[1])
    rate_8_12 = math.log(errs[1] / errs[2]) / math.log(hs[1] / hs[2])
    assert 1.80 <= rate_4_8 <= 2.25
    assert 1.85 <= rate_8_12 <= 2.25
    assert errs[-1] < 0.05


def test_mesh_exports_and_gmsh_check(tmp_path: Path):
    mesh = AdaptiveTetMesh3D.box(((0.0, 0.0, 0.0), (1.0, 1.0, 1.0)), subdivisions=3)
    solver = FEMSolver3D(mesh)
    u = solver.solve_poisson(1.0, dirichlet_fn=0.0)
    vols = [tet_volume(*[mesh.nodes[i] for i in t]) for t in mesh.tets]

    msh_path = mesh.to_msh(tmp_path / "cube.msh", version="4.1")
    vtu_path = mesh.to_vtu(tmp_path / "cube.vtu", point_data={"u": u}, cell_data={"vol": vols})
    obj_path = mesh.to_obj(tmp_path / "cube.obj")
    glb_path = mesh.to_glb(tmp_path / "cube.glb")
    usda_path = mesh.to_usda(tmp_path / "cube.usda")

    msh_text = msh_path.read_text(encoding="utf-8")
    assert "$MeshFormat" in msh_text and "4.1 0 8" in msh_text
    assert "$Entities" in msh_text and "$Elements" in msh_text

    vtu_text = vtu_path.read_text(encoding="utf-8")
    assert "UnstructuredGrid" in vtu_text and 'Name="u"' in vtu_text and 'Name="vol"' in vtu_text

    obj_text = obj_path.read_text(encoding="utf-8")
    assert obj_text.count("\nv ") == len(mesh.nodes)
    assert obj_text.count("\nf ") == len(mesh.boundary_faces())

    glb_raw = glb_path.read_bytes()
    assert glb_raw[:4] == b"glTF"

    usda_text = usda_path.read_text(encoding="utf-8")
    assert usda_text.startswith("#usda 1.0") and 'def Mesh "TetMesh"' in usda_text

    gmsh_bin = shutil.which("gmsh") or ("/opt/homebrew/bin/gmsh" if Path("/opt/homebrew/bin/gmsh").exists() else None)
    if gmsh_bin is not None:
        proc = subprocess.run(
            [gmsh_bin, "-check", str(msh_path)],
            capture_output=True,
            text=True,
            check=False,
        )
        combined = (proc.stdout + proc.stderr).lower()
        assert proc.returncode == 0, f"gmsh -check failed: {combined}"
        assert "0 errors" in combined or "error" not in combined, combined


def test_cad_primitives_booleans_json_and_exports(tmp_path: Path):
    # Safe expression evaluator permits math and rejects arbitrary calls.
    assert eval_param_expr("sqrt(w*w + h*h)", {"w": 3.0, "h": 4.0}) == pytest.approx(5.0)
    with pytest.raises(ValueError):
        eval_param_expr("__import__('os').system('echo hi')", {})

    doc = CADDocument(
        name="Bracket Assembly",
        params={"w": 2.0, "d": 1.2, "t": 0.4, "r_boss": 0.45, "r_hole": 0.22},
    )
    box = BoxPart("base", ("w", "d", "t"))
    boss = CylinderPart("boss", "r_boss", "t * 2.0", (0.0, 0.0, "t * 0.5"))
    hole = CylinderPart("hole", "r_hole", "t * 4.0", (0.0, 0.0, "t * 0.4"))
    cap = SpherePart("cap", 0.25, (0.8, 0.0, 0.2))
    wedge = ExtrudeSolid("wedge", [(-0.2, -0.2), (0.2, -0.2), (0.0, 0.25)], depth=0.3, center=(-0.7, 0.0, 0.2))
    ring = RevolveSolid(
        "ring",
        [(0.3, -0.1), (0.5, -0.1), (0.5, 0.1), (0.3, 0.1)],
        center=(0.0, 0.0, 0.0),
    )

    # Verify analytic SDF signs on every primitive type.
    assert box.distance(0.0, 0.0, 0.0, doc.params) < 0.0
    assert box.distance(2.0, 0.0, 0.0, doc.params) > 0.0
    assert boss.distance(0.0, 0.0, 0.2, doc.params) < 0.0
    assert cap.distance(0.8, 0.0, 0.2, doc.params) == pytest.approx(-0.25)
    assert wedge.distance(-0.7, 0.0, 0.2, doc.params) < 0.0
    assert ring.distance(0.4, 0.0, 0.0, doc.params) < 0.0
    assert ring.distance(0.0, 0.0, 0.0, doc.params) > 0.0

    # CSG union, subtract, intersect semantics.
    u = doc.union(box, boss, name="body")
    sub = doc.subtract(u, hole, name="drilled")
    inter = doc.intersect(box, cap, name="corner_inter")
    assert sub.distance(0.0, 0.0, 0.2, doc.params) > 0.0  # bored out center
    assert sub.distance(0.32, 0.0, 0.2, doc.params) < 0.0  # solid flange ring
    assert inter.distance(0.8, 0.0, 0.1, doc.params) < 0.0  # inside both box and cap
    assert inter.distance(0.0, 0.0, 0.0, doc.params) > 0.0  # outside cap
    doc.root_name = sub.name

    # JSON save/load round-trip preserves params, nodes, and SDF values.
    json_path = tmp_path / "bracket.cad.json"
    doc.save_json(json_path)
    loaded = CADDocument.load_json(json_path)
    assert loaded.name == doc.name
    assert loaded.params == doc.params
    assert loaded.root_name == doc.root_name
    for pt in ((0.0, 0.0, 0.2), (0.35, 0.0, 0.2), (0.9, 0.0, 0.0)):
        assert loaded.evaluate_sdf().distance(*pt) == pytest.approx(doc.evaluate_sdf().distance(*pt))

    # Parametric update changes bounding size and extracted volume.
    v0, t0 = loaded.extract_surface(resolution=14)
    vol0 = surface_volume_estimate(v0, t0)
    assert len(t0) > 100
    assert vol0 > 0.0
    loaded.set_param("w", 2.8)
    v1, t1 = loaded.extract_surface(resolution=14)
    vol1 = surface_volume_estimate(v1, t1)
    assert vol1 > vol0

    # Binary STL, ASCII STL, OBJ, and .scene exports.
    stl_bin = loaded.export_stl(tmp_path / "part_bin.stl", resolution=12, binary=True)
    raw = stl_bin.read_bytes()
    n_tris = struct.unpack_from("<I", raw, 80)[0]
    assert n_tris > 0
    assert len(raw) == 84 + 50 * n_tris

    stl_asc = loaded.export_stl(tmp_path / "part_asc.stl", resolution=12, binary=False)
    asc_text = stl_asc.read_text(encoding="utf-8")
    assert asc_text.startswith("solid ") and "endsolid " in asc_text

    obj_path = loaded.export_obj(tmp_path / "part.obj", resolution=12)
    assert "\nf " in obj_path.read_text(encoding="utf-8")

    scene_path = tmp_path / "part.scene"
    scene_src = loaded.emit_scene(scene_path, resolution=12)
    assert 'scene "Bracket Assembly"' in scene_src
    assert "axes 3" in scene_src and "# param w = 2.8" in scene_src
    assert scene_path.exists()


def test_cad_studio_widget_offscreen_render_and_exports(tmp_path: Path):
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication
    from viz.views.cad_studio import CADStudioWidget

    app = QApplication.instance() or QApplication([])
    widget = CADStudioWidget(surface_resolution=14)
    widget.resize(1280, 760)
    widget.show()
    app.processEvents()

    # Exercise parameter update, projection toggle, CSG primitive + boolean, and tet refinement.
    widget.set_parameter("plate_w", 2.4)
    widget._proj_combo.setCurrentText("Orthographic")
    widget.add_sphere_primitive()
    widget.apply_csg("union", "flange_with_bore", "sphere_1")
    quality = widget.refine_tet_mesh(subdivisions=4, refine_passes=1)
    assert quality["all_positive_volume"] is True
    assert quality["num_tets"] > 50

    # Export all 4 formats non-interactively.
    stl_out = widget.export_stl(tmp_path / "studio.stl")
    msh_out = widget.export_msh(tmp_path / "studio.msh")
    vtu_out = widget.export_vtu(tmp_path / "studio.vtu")
    scene_out = widget.export_scene(tmp_path / "studio.scene")
    assert stl_out.stat().st_size > 84
    assert "$MeshFormat" in msh_out.read_text(encoding="utf-8")
    assert "UnstructuredGrid" in vtu_out.read_text(encoding="utf-8")
    assert "scene " in scene_out.read_text(encoding="utf-8")

    # Capture rendered UI screenshot inside tmp_path.
    widget._proj_combo.setCurrentText("Perspective")
    app.processEvents()
    png_path = tmp_path / "cad_studio.png"
    pixmap = widget.grab()
    assert pixmap.save(str(png_path), "PNG")
    assert png_path.stat().st_size > 5_000
    img = pixmap.toImage()
    assert img.width() == 1280 and img.height() == 760
    widget.close()
    app.processEvents()
