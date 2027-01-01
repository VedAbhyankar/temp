"""Round-trip tests for production software artifact interoperability (`simulation/api/interop.py`).

Covers Gmsh ASCII `.msh` (v2.2 and v4.1), ParaView/VTK XML `.vtu` and legacy ASCII `.vtk`,
OpenFOAM ASCII cases (including `constant/polyMesh/` and `case.foam`) and fields,
MuJoCo MJCF `.xml`, URDF `.urdf`, glTF 2.0 / GLB `.gltf`/`.glb`, STEP `.step`/`.stp`,
and the `world import-artifact` / `world export-artifact` CLI subcommands.
"""

from __future__ import annotations

import json
import math
import shutil
import struct
from pathlib import Path
import xml.etree.ElementTree as ET

import pytest

from simulation.api import cli, exporters, interop, sdk
from simulation.solvers.fem2d import DelaunayMesh2D, FEMSolver2D
from simulation.solvers.fluid_projection import FluidProjection2D
from simulation.solvers.mesh_dynamics import ClothMesh3D, Mesh2D, Mesh4D, TetMesh3D

ROOT = Path(__file__).resolve().parents[1]


# =============================================================================
# 1. Gmsh .msh (v2.2 and v4.1)
# =============================================================================


@pytest.mark.parametrize("version", ["2.2", "4.1"])
def test_gmsh_delaunay_mesh_round_trip(tmp_path: Path, version: str) -> None:
    mesh = DelaunayMesh2D.rectangle(4, 3, lx=2.0, ly=1.5)
    msh_path = tmp_path / f"plate_v{version}.msh"
    interop.export_gmsh_msh(mesh, msh_path, version=version)

    parsed = interop.import_gmsh_msh(msh_path)
    assert parsed["version"] == version
    assert len(parsed["vertices"]) == len(mesh.nodes)
    assert len(parsed["triangles"]) == len(mesh.triangles)
    assert len(parsed["edges"]) == 14  # perimeter of 4x3 quad grid
    assert "domain" in parsed["physical_tags"]
    assert "boundary" in parsed["physical_tags"]
    assert parsed["physical_tags"]["domain"]["count"] == len(mesh.triangles)

    for (ox, oy), (px, py, pz) in zip(mesh.nodes, parsed["vertices"]):
        assert math.isclose(ox, px, abs_tol=1e-10)
        assert math.isclose(oy, py, abs_tol=1e-10)
        assert math.isclose(pz, 0.0, abs_tol=1e-12)

    rebuilt = interop.to_delaunay_mesh_2d(parsed)
    assert isinstance(rebuilt, DelaunayMesh2D)
    assert len(rebuilt.nodes) == len(mesh.nodes)
    assert len(rebuilt.triangles) == len(mesh.triangles)

    # Confirm rebuilt mesh solves Poisson cleanly via pure-Python P1 Galerkin FEM.
    solver = FEMSolver2D(rebuilt, diffusivity=1.0)
    u = solver.solve_poisson(lambda _x, _y: 1.0, 0.0)
    assert max(u) > 0.0
    assert all(math.isfinite(v) for v in u)


@pytest.mark.parametrize("version", ["2.2", "4.1"])
def test_gmsh_3d_tetrahedra_round_trip(tmp_path: Path, version: str) -> None:
    tet_mesh = {
        "vertices": [
            (0.0, 0.0, 0.0),
            (1.0, 0.0, 0.0),
            (0.0, 1.0, 0.0),
            (0.0, 0.0, 1.0),
            (1.0, 1.0, 1.0),
        ],
        "tetrahedra": [(0, 1, 2, 3), (1, 2, 3, 4)],
        "tetrahedron_physical_tags": [7, 7],
        "physical_tags": {"solid": {"dim": 3, "tag": 7}},
    }
    msh_path = tmp_path / f"tets_v{version}.msh"
    interop.export_gmsh_msh(tet_mesh, msh_path, version=version)

    parsed = interop.import_gmsh_msh(msh_path)
    assert len(parsed["vertices"]) == 5
    assert parsed["tetrahedra"] == [(0, 1, 2, 3), (1, 2, 3, 4)]
    assert parsed["tetrahedron_physical_tags"] == [7, 7]
    assert parsed["physical_tags"]["solid"]["dim"] == 3
    assert parsed["physical_tags"]["solid"]["tag"] == 7


def test_gmsh_v41_noncontiguous_node_tags(tmp_path: Path) -> None:
    msh_text = "\n".join(
        [
            "$MeshFormat",
            "4.1 0 8",
            "$EndMeshFormat",
            "$PhysicalNames",
            "1",
            '2 5 "fluid"',
            "$EndPhysicalNames",
            "$Entities",
            "0 0 1 0",
            "10 0 0 0 1 1 0 1 5 0",
            "$EndEntities",
            "$Nodes",
            "1 3 10 30",
            "2 10 0 3",
            "10",
            "20",
            "30",
            "0.0 0.0 0.0",
            "1.0 0.0 0.0",
            "0.0 1.0 0.0",
            "$EndNodes",
            "$Elements",
            "1 1 100 100",
            "2 10 2 1",
            "100 10 20 30",
            "$EndElements",
            "",
        ]
    )
    msh_path = tmp_path / "sparse_tags.msh"
    msh_path.write_text(msh_text, encoding="utf-8")

    parsed = interop.import_gmsh_msh(msh_path)
    assert parsed["triangles"] == [(0, 1, 2)]
    assert parsed["triangle_physical_tags"] == [5]
    assert parsed["physical_tags"]["fluid"]["count"] == 1


# =============================================================================
# 2. ParaView / VTK XML (.vtu) and legacy ASCII (.vtk)
# =============================================================================


def test_vtu_xml_export_and_import_round_trip(tmp_path: Path) -> None:
    vertices = [
        (0.0, 0.0, 0.0),
        (1.0, 0.0, 0.0),
        (1.0, 1.0, 0.0),
        (0.0, 1.0, 0.0),
        (2.0, 0.5, 0.0),
    ]
    cells = [[0, 1, 2, 3], [1, 4, 2]]
    cell_types = [interop.VTK_QUAD, interop.VTK_TRIANGLE]
    point_data = {
        "temperature": [300.0, 310.0, 320.0, 305.0, 350.0],
        "velocity": [
            (1.0, 0.0, 0.0),
            (0.5, 0.5, 0.0),
            (0.0, 1.0, 0.0),
            (-0.5, 0.5, 0.0),
            (0.0, 0.0, 0.0),
        ],
    }
    cell_data = {"pressure": [101325.0, 101200.0]}

    vtu_path = tmp_path / "mixed.vtu"
    interop.export_vtu_mesh(vertices, cells, cell_types, point_data, cell_data, vtu_path)

    # Confirm valid XML envelope expected by ParaView/VTK readers.
    root = ET.parse(vtu_path).getroot()
    assert root.tag == "VTKFile"
    assert root.attrib["type"] == "UnstructuredGrid"
    piece = root.find("./UnstructuredGrid/Piece")
    assert piece is not None
    assert piece.attrib["NumberOfPoints"] == "5"
    assert piece.attrib["NumberOfCells"] == "2"

    loaded = interop.import_vtk_ascii(vtu_path)
    assert loaded["dataset"] == "UNSTRUCTURED_GRID"
    assert len(loaded["vertices"]) == 5
    assert loaded["cells"] == cells
    assert loaded["cell_types"] == cell_types
    assert loaded["point_data"]["temperature"] == pytest.approx(point_data["temperature"])
    assert len(loaded["point_data"]["velocity"]) == 5
    assert loaded["point_data"]["velocity"][1] == pytest.approx((0.5, 0.5, 0.0))
    assert loaded["cell_data"]["pressure"] == pytest.approx(cell_data["pressure"])


def test_vtk_legacy_unstructured_and_structured_points_import(tmp_path: Path) -> None:
    vtk_text = "\n".join(
        [
            "# vtk DataFile Version 3.0",
            "foamToVTK sample",
            "ASCII",
            "DATASET UNSTRUCTURED_GRID",
            "POINTS 4 float",
            "0 0 0",
            "1 0 0",
            "0 1 0",
            "0 0 1",
            "CELLS 1 5",
            "4 0 1 2 3",
            "CELL_TYPES 1",
            "10",
            "POINT_DATA 4",
            "SCALARS phi double 1",
            "LOOKUP_TABLE default",
            "0.0 1.0 2.0 3.0",
            "VECTORS U double",
            "1 0 0",
            "0 1 0",
            "0 0 1",
            "1 1 1",
            "CELL_DATA 1",
            "FIELD FieldData 1",
            "p 1 1 double",
            "42.5",
            "",
        ]
    )
    vtk_path = tmp_path / "foam_sample.vtk"
    vtk_path.write_text(vtk_text, encoding="utf-8")

    parsed = interop.import_vtk_ascii(vtk_path)
    assert parsed["dataset"] == "UNSTRUCTURED_GRID"
    assert len(parsed["vertices"]) == 4
    assert parsed["cells"] == [[0, 1, 2, 3]]
    assert parsed["cell_types"] == [interop.VTK_TETRA]
    assert parsed["point_data"]["phi"] == pytest.approx([0.0, 1.0, 2.0, 3.0])
    assert parsed["point_data"]["U"][3] == pytest.approx((1.0, 1.0, 1.0))
    assert parsed["cell_data"]["p"] == pytest.approx([42.5])

    # Cross-check compatibility with existing structured-points exporter.
    sp_path = tmp_path / "grid.vtk"
    exporters.export_vtk_structured_points(sp_path, {"density": [[1.0, 2.0], [3.0, 4.0]]})
    sp = interop.import_vtk_ascii(sp_path)
    assert sp["dataset"] == "STRUCTURED_POINTS"
    assert sp["dimensions"] == (2, 2, 1)
    assert sp["point_data"]["density"] == pytest.approx([1.0, 2.0, 3.0, 4.0])


# =============================================================================
# 3. OpenFOAM ASCII case and field interop
# =============================================================================


def test_openfoam_case_export_from_dict_solver_and_scene(tmp_path: Path) -> None:
    expected_files = (
        "system/blockMeshDict",
        "system/controlDict",
        "system/fvSchemes",
        "system/fvSolution",
        "constant/transportProperties",
        "0/U",
        "0/p",
    )

    # 1. From dict config (cavity)
    case1 = tmp_path / "case_dict"
    res1 = interop.export_openfoam_case(
        {"nx": 16, "ny": 16, "length": 1.0, "nu": 0.01, "lid_velocity": 1.0, "boundary": "cavity"},
        case1,
    )
    assert res1["ok"] is True
    for rel in expected_files:
        assert (case1 / rel).is_file()
    bm1 = (case1 / "system/blockMeshDict").read_text(encoding="utf-8")
    assert "(16 16 1)" in bm1
    assert "movingWall" in bm1
    assert "fixedWalls" in bm1
    assert "frontAndBack" in bm1
    tp1 = (case1 / "constant/transportProperties").read_text(encoding="utf-8")
    assert "[0 2 -1 0 0 0 0] 0.01;" in tp1

    # Verify exported uniform fields parse cleanly.
    u_field = interop.import_openfoam_field(case1 / "0/U")
    p_field = interop.import_openfoam_field(case1 / "0/p")
    assert u_field["uniform"] is True
    assert u_field["class"] == "volVectorField"
    assert u_field["value"] == (0.0, 0.0, 0.0)
    assert p_field["uniform"] is True
    assert p_field["class"] == "volScalarField"
    assert p_field["value"] == 0.0

    # 2. From FluidProjection2D solver (channel)
    solver = FluidProjection2D(
        nx=12, ny=8, Lx=2.0, Ly=1.0, nu=0.02, boundary="channel", lid_velocity=0.5
    )
    case2 = tmp_path / "case_solver"
    res2 = interop.export_openfoam_case(solver, case2)
    assert res2["ok"] is True
    bm2 = (case2 / "system/blockMeshDict").read_text(encoding="utf-8")
    assert "(12 8 1)" in bm2
    assert "inlet" in bm2 and "outlet" in bm2

    # 3. From canonical .scene file
    scene_path = ROOT / "worlds" / "general" / "canonical" / "FRONTIER_NAVIER_STOKES_CAVITY.scene"
    case3 = tmp_path / "case_scene"
    res3 = interop.export_openfoam_case(scene_path, case3)
    assert res3["ok"] is True
    assert res3["config"]["nx"] == 20
    assert math.isclose(res3["config"]["nu"], 0.02)


def test_openfoam_nonuniform_field_round_trip(tmp_path: Path) -> None:
    u_vals = [(0.1, 0.0, 0.0), (0.2, -0.05, 0.0), (0.3, 0.05, 0.0), (0.0, 0.0, 0.0)]
    p_vals = [1.5, 0.8, -0.3, 0.0]
    case_dir = tmp_path / "case_nonuniform"
    interop.export_openfoam_case(
        {"nx": 2, "ny": 2, "u_internal": u_vals, "p_internal": p_vals},
        case_dir,
    )

    u_parsed = interop.import_openfoam_field(case_dir / "0/U")
    p_parsed = interop.import_openfoam_field(case_dir / "0/p")
    assert u_parsed["uniform"] is False
    assert u_parsed["count"] == 4
    assert u_parsed["values"] == pytest.approx(u_vals)
    assert p_parsed["uniform"] is False
    assert p_parsed["count"] == 4
    assert p_parsed["values"] == pytest.approx(p_vals)


# =============================================================================
# 4. MuJoCo MJCF .xml import/export and .scene compile + run
# =============================================================================


@pytest.mark.parametrize(
    "scene_rel",
    [
        "worlds/general/PENDULUM.scene",
        "worlds/general/DOUBLE_PENDULUM.scene",
        "worlds/general/canonical/BALL_DROP.scene",
    ],
)
def test_mujoco_mjcf_round_trip_compiles_and_runs(tmp_path: Path, scene_rel: str) -> None:
    scene_file = ROOT / scene_rel
    mjcf_path = tmp_path / f"{scene_file.stem}.xml"
    interop.export_mujoco_mjcf(scene_file, mjcf_path)

    root = ET.parse(mjcf_path).getroot()
    assert root.tag == "mujoco"
    wb = root.find("worldbody")
    assert wb is not None
    assert wb.find("body") is not None
    assert wb.find(".//geom") is not None

    imported_source = interop.import_mujoco_mjcf(mjcf_path, stop_time=0.2)
    assert 'scene "Imported MuJoCo model:' in imported_source
    ran = sdk.run_scene(imported_source, file=str(mjcf_path.with_suffix(".scene")))
    assert ran.ok, ran.report
    assert ran.steps > 0


def test_mujoco_hand_authored_double_pendulum_runs(tmp_path: Path) -> None:
    mjcf_xml = """<?xml version="1.0" encoding="utf-8"?>
<mujoco model="double_pendulum_custom">
  <option timestep="0.002" gravity="0 0 -9.81"/>
  <worldbody>
    <body name="upper_link" pos="0 0 0">
      <inertial pos="0 0 -0.6" mass="2.0" diaginertia="0.01 0.01 0.01"/>
      <joint name="q1" type="hinge" axis="0 1 0" ref="0.4"/>
      <geom name="rod1" type="capsule" fromto="0 0 0 0 0 -0.6" size="0.02"/>
      <body name="lower_link" pos="0 0 -0.6">
        <inertial pos="0 0 -0.5" mass="1.5" diaginertia="0.01 0.01 0.01"/>
        <joint name="q2" type="hinge" axis="0 1 0" ref="-0.25"/>
        <geom name="rod2" type="capsule" fromto="0 0 0 0 0 -0.5" size="0.02"/>
      </body>
    </body>
  </worldbody>
</mujoco>
"""
    xml_path = tmp_path / "custom_double.xml"
    xml_path.write_text(mjcf_xml, encoding="utf-8")

    scene_src = interop.import_mujoco_mjcf(xml_path, stop_time=0.2)
    assert "coordinate q1" in scene_src
    assert "coordinate q2" in scene_src
    assert "0.6 m * sin(q1)" in scene_src
    assert "0.5 m * sin(q2)" in scene_src

    ran = sdk.run_scene(scene_src, file="custom_double.scene")
    assert ran.ok, ran.report
    assert ran.steps > 0


# =============================================================================
# 5. CLI import-artifact / export-artifact integration
# =============================================================================


def test_cli_export_and_import_artifact(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    # Mesh JSON -> Gmsh 4.1 -> import JSON
    mesh_json = tmp_path / "tri.json"
    mesh_json.write_text(
        json.dumps(
            {
                "vertices": [[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0]],
                "triangles": [[0, 1, 2]],
            }
        ),
        encoding="utf-8",
    )
    msh_out = tmp_path / "tri.msh"
    assert (
        cli.main(
            [
                "export-artifact",
                str(mesh_json),
                "--format",
                "gmsh-4.1",
                "-o",
                str(msh_out),
                "--json",
            ]
        )
        == 0
    )
    assert msh_out.is_file()
    out_json = tmp_path / "tri_imported.json"
    assert cli.main(["import-artifact", str(msh_out), "-o", str(out_json), "--json"]) == 0
    parsed = json.loads(out_json.read_text(encoding="utf-8"))
    assert len(parsed["vertices"]) == 3
    assert parsed["triangles"] == [[0, 1, 2]]

    # VTU export + import via CLI
    vtu_spec = tmp_path / "vtu_spec.json"
    vtu_spec.write_text(
        json.dumps(
            {
                "vertices": [[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0]],
                "cells": [[0, 1, 2]],
                "cell_types": [5],
                "point_data": {"u": [0.0, 1.0, 2.0]},
            }
        ),
        encoding="utf-8",
    )
    vtu_out = tmp_path / "tri.vtu"
    assert (
        cli.main(
            ["export-artifact", str(vtu_spec), "--format", "vtu", "-o", str(vtu_out), "--json"]
        )
        == 0
    )
    capsys.readouterr()
    assert cli.main(["import-artifact", str(vtu_out), "--json"]) == 0
    vtu_payload = json.loads(capsys.readouterr().out)
    assert vtu_payload["ok"] is True
    assert vtu_payload["format"] == "vtu"
    assert vtu_payload["data"]["point_data"]["u"] == pytest.approx([0.0, 1.0, 2.0])

    # OpenFOAM export from .scene + field import via CLI
    cavity_scene = ROOT / "worlds" / "general" / "FRONTIER_NAVIER_STOKES_CAVITY.scene"
    foam_dir = tmp_path / "foam_case"
    assert (
        cli.main(
            [
                "export-artifact",
                str(cavity_scene),
                "--format",
                "openfoam",
                "-o",
                str(foam_dir),
                "--json",
            ]
        )
        == 0
    )
    capsys.readouterr()
    assert cli.main(["import-artifact", str(foam_dir / "0/U"), "--json"]) == 0
    u_payload = json.loads(capsys.readouterr().out)
    assert u_payload["format"] == "openfoam-field"
    assert u_payload["data"]["uniform"] is True

    # MJCF export + import to .scene via CLI
    pend_scene = ROOT / "worlds" / "general" / "PENDULUM.scene"
    mjcf_out = tmp_path / "pend.xml"
    reimported_scene = tmp_path / "pend_reimported.scene"
    assert (
        cli.main(
            ["export-artifact", str(pend_scene), "--format", "mjcf", "-o", str(mjcf_out), "--json"]
        )
        == 0
    )
    assert (
        cli.main(
            [
                "import-artifact",
                str(mjcf_out),
                "-o",
                str(reimported_scene),
                "--stop-time",
                "0.2",
                "--json",
            ]
        )
        == 0
    )
    assert reimported_scene.is_file()
    ran = sdk.run_scene(reimported_scene.read_text(encoding="utf-8"), file=str(reimported_scene))
    assert ran.ok, ran.report


def test_mujoco_export_handles_si_unit_suffixes_in_place_tuple(tmp_path: Path) -> None:
    """`export_mujoco_mjcf` parses SI length units and converts distance constraints to hinge joints."""
    rod_scene = ROOT / "worlds" / "general" / "canonical" / "ROD_PENDULUM.scene"
    mjcf_out = tmp_path / "rod_pendulum.xml"
    interop.export_mujoco_mjcf(rod_scene, mjcf_out)
    text = mjcf_out.read_text(encoding="utf-8")
    assert "<mujoco" in text
    assert 'name="Bob"' in text
    assert 'type="hinge"' in text
    assert "<freejoint" not in text
    assert "0.6" in text and "-0.8" in text


# =============================================================================
# 6. OpenFOAM constant/polyMesh/ topology and orientation invariants
# =============================================================================


def _parse_foam_points(path: Path) -> list[tuple[float, float, float]]:
    import re

    text = interop._strip_foam_comments(path.read_text(encoding="utf-8"))
    body = text.split("(", 1)[1].rsplit(")", 1)[0]
    matches = re.findall(r"\(\s*([0-9.eE+-]+)\s+([0-9.eE+-]+)\s+([0-9.eE+-]+)\s*\)", body)
    return [(float(a), float(b), float(c)) for a, b, c in matches]


def _parse_foam_faces(path: Path) -> list[tuple[int, ...]]:
    import re

    text = interop._strip_foam_comments(path.read_text(encoding="utf-8"))
    body = text.split("(", 1)[1].rsplit(")", 1)[0]
    matches = re.findall(r"\d+\(\s*([^)]+)\s*\)", body)
    return [tuple(int(x) for x in m.split()) for m in matches]


def _parse_foam_labels(path: Path) -> list[int]:
    text = interop._strip_foam_comments(path.read_text(encoding="utf-8"))
    body = text.split("(", 1)[1].rsplit(")", 1)[0]
    return [int(x) for x in body.split()]


def _parse_foam_boundary(path: Path) -> list[dict[str, object]]:
    import re

    text = interop._strip_foam_comments(path.read_text(encoding="utf-8"))
    body = text.split("(", 1)[1].rsplit(")", 1)[0]
    patches: list[dict[str, object]] = []
    for pm in re.finditer(r"(\w+)\s*\{([^}]*)\}", body):
        block = pm.group(2)
        ptype = re.search(r"\btype\s+(\w+)\s*;", block)
        nfaces = re.search(r"\bnFaces\s+(\d+)\s*;", block)
        start = re.search(r"\bstartFace\s+(\d+)\s*;", block)
        patches.append(
            {
                "name": pm.group(1),
                "type": ptype.group(1) if ptype else "",
                "nFaces": int(nfaces.group(1)) if nfaces else -1,
                "startFace": int(start.group(1)) if start else -1,
            }
        )
    return patches


def _cell_center_2d_layer(cell_idx: int, nx: int, ny: int, lx: float, ly: float, lz: float) -> tuple[float, float, float]:
    k = cell_idx // (nx * ny)
    rem = cell_idx % (nx * ny)
    j = rem // nx
    i = rem % nx
    return ((i + 0.5) * lx / nx, (j + 0.5) * ly / ny, (k + 0.5) * lz)


@pytest.mark.parametrize("boundary", ["cavity", "channel", "periodic"])
def test_openfoam_polymesh_invariants(tmp_path: Path, boundary: str) -> None:
    nx, ny = 5, 4
    lx, ly, lz = 2.0, 1.0, 0.1
    case_dir = tmp_path / f"foam_{boundary}"
    res = interop.export_openfoam_case(
        {"nx": nx, "ny": ny, "Lx": lx, "Ly": ly, "Lz": lz, "boundary": boundary},
        case_dir,
    )
    assert (case_dir / "case.foam").is_file()
    for rel in (
        "constant/polyMesh/points",
        "constant/polyMesh/faces",
        "constant/polyMesh/owner",
        "constant/polyMesh/neighbour",
        "constant/polyMesh/boundary",
    ):
        assert (case_dir / rel).is_file()

    pts = _parse_foam_points(case_dir / "constant/polyMesh/points")
    faces = _parse_foam_faces(case_dir / "constant/polyMesh/faces")
    owners = _parse_foam_labels(case_dir / "constant/polyMesh/owner")
    nbrs = _parse_foam_labels(case_dir / "constant/polyMesh/neighbour")
    patches = _parse_foam_boundary(case_dir / "constant/polyMesh/boundary")

    expected_pts = 2 * (nx + 1) * (ny + 1)
    expected_cells = nx * ny
    expected_internal = (nx - 1) * ny + nx * (ny - 1)
    expected_boundary = 2 * (nx + ny) + 2 * nx * ny
    assert len(pts) == expected_pts
    assert len(faces) == expected_internal + expected_boundary
    assert len(owners) == len(faces)
    assert len(nbrs) == expected_internal
    assert res["polyMesh"] == {
        "n_points": expected_pts,
        "n_cells": expected_cells,
        "n_faces": expected_internal + expected_boundary,
        "n_internal_faces": expected_internal,
    }

    # Internal faces strictly ordered by ascending (owner, neighbour) with owner < neighbour.
    pairs = [(owners[k], nbrs[k]) for k in range(expected_internal)]
    assert all(o < n for o, n in pairs)
    assert pairs == sorted(pairs)
    assert len(set(pairs)) == len(pairs)

    # Check normal orientation: owner->neighbour for internal faces, outward for boundary faces.
    def _face_normal_and_center(f: tuple[int, ...]) -> tuple[tuple[float, float, float], tuple[float, float, float]]:
        p0, p1, p2 = pts[f[0]], pts[f[1]], pts[f[2]]
        ux, uy, uz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        vx, vy, vz = p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2]
        nvec = (uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx)
        ctr = tuple(sum(pts[idx][d] for idx in f) / len(f) for d in range(3))
        return nvec, ctr  # type: ignore[return-value]

    for k in range(expected_internal):
        nvec, _ = _face_normal_and_center(faces[k])
        co = _cell_center_2d_layer(owners[k], nx, ny, lx, ly, lz)
        cn = _cell_center_2d_layer(nbrs[k], nx, ny, lx, ly, lz)
        dot = sum(nvec[d] * (cn[d] - co[d]) for d in range(3))
        assert dot > 0.0

    cursor = expected_internal
    for patch in patches:
        assert patch["startFace"] == cursor
        nf = int(patch["nFaces"])
        assert nf > 0
        for k in range(cursor, cursor + nf):
            nvec, ctr = _face_normal_and_center(faces[k])
            co = _cell_center_2d_layer(owners[k], nx, ny, lx, ly, lz)
            dot = sum(nvec[d] * (ctr[d] - co[d]) for d in range(3))
            assert dot > 0.0
        cursor += nf
    assert cursor == len(faces)

    # Confirm boundary patch names match 0/U and 0/p boundaryField entries.
    u_txt = (case_dir / "0/U").read_text(encoding="utf-8")
    p_txt = (case_dir / "0/p").read_text(encoding="utf-8")
    for patch in patches:
        pname = str(patch["name"])
        assert pname in u_txt
        assert pname in p_txt


# =============================================================================
# 7. URDF (.urdf) robotics interop
# =============================================================================


@pytest.mark.parametrize(
    "scene_rel",
    [
        "worlds/general/PENDULUM.scene",
        "worlds/general/DOUBLE_PENDULUM.scene",
        "worlds/general/canonical/ROD_PENDULUM.scene",
        "worlds/general/canonical/BALL_DROP.scene",
    ],
)
def test_urdf_round_trip_compiles_and_runs(tmp_path: Path, scene_rel: str) -> None:
    scene_file = ROOT / scene_rel
    urdf_path = tmp_path / f"{scene_file.stem}.urdf"
    interop.export_urdf(scene_file, urdf_path)

    root = ET.parse(urdf_path).getroot()
    assert root.tag == "robot"
    assert root.find("link") is not None
    assert root.find("joint") is not None
    assert root.find(".//inertial") is not None
    assert root.find(".//visual") is not None
    assert root.find(".//collision") is not None

    imported_source = interop.import_urdf(urdf_path, stop_time=0.2)
    assert 'scene "Imported URDF model:' in imported_source
    ran = sdk.run_scene(imported_source, file=str(urdf_path.with_suffix(".scene")))
    assert ran.ok, ran.report
    assert ran.steps > 0


def test_urdf_hand_authored_chain_and_free_body(tmp_path: Path) -> None:
    urdf_xml = """<?xml version="1.0" encoding="utf-8"?>
<robot name="two_link_arm">
  <link name="world"/>
  <joint name="j1" type="revolute">
    <parent link="world"/>
    <child link="link1"/>
    <origin xyz="0 0 0" rpy="0 -0.35 0"/>
    <axis xyz="0 1 0"/>
    <limit lower="-3.14" upper="3.14" effort="50" velocity="20"/>
  </joint>
  <link name="link1">
    <inertial>
      <origin xyz="0 0 -0.7" rpy="0 0 0"/>
      <mass value="1.5"/>
      <inertia ixx="0.06" ixy="0" ixz="0" iyy="0.06" iyz="0" izz="0.002"/>
    </inertial>
    <visual>
      <origin xyz="0 0 -0.35" rpy="0 0 0"/>
      <geometry><cylinder radius="0.02" length="0.7"/></geometry>
    </visual>
    <collision>
      <origin xyz="0 0 -0.35" rpy="0 0 0"/>
      <geometry><cylinder radius="0.02" length="0.7"/></geometry>
    </collision>
  </link>
  <joint name="j2" type="continuous">
    <parent link="link1"/>
    <child link="link2"/>
    <origin xyz="0 0 -0.7" rpy="0 0.25 0"/>
    <axis xyz="0 1 0"/>
  </joint>
  <link name="link2">
    <inertial>
      <origin xyz="0 0 -0.5" rpy="0 0 0"/>
      <mass value="1.0"/>
      <inertia ixx="0.02" ixy="0" ixz="0" iyy="0.02" iyz="0" izz="0.001"/>
    </inertial>
  </link>
</robot>
"""
    urdf_path = tmp_path / "arm.urdf"
    urdf_path.write_text(urdf_xml, encoding="utf-8")

    scene_src = interop.import_urdf(urdf_path, stop_time=0.2)
    assert "coordinate j1" in scene_src
    assert "coordinate j2" in scene_src
    assert "start 0.35 rad" in scene_src
    assert "start -0.25 rad" in scene_src
    assert "0.7 m * sin(j1)" in scene_src
    assert "0.5 m * sin(j2)" in scene_src

    ran = sdk.run_scene(scene_src, file="arm.scene")
    assert ran.ok, ran.report
    assert ran.steps > 0


# =============================================================================
# 8. glTF 2.0 / GLB (.gltf, .glb) 3D mesh interop
# =============================================================================


def test_glb_and_gltf_round_trips_for_all_mesh_types(tmp_path: Path) -> None:
    cases = [
        ("mesh2d", Mesh2D.rectangle(3, 2), 6, 4, True),
        ("cloth3d", ClothMesh3D.grid(5, 4), 20, 24, True),
        ("tet3d", TetMesh3D.box(2, 2, 2), 26, 48, True),
        ("mesh4d", Mesh4D.tesseract(), 16, 48, True),
        ("delaunay", DelaunayMesh2D.rectangle(3, 2, lx=1.5, ly=1.0), 12, 12, False),
    ]
    for label, mesh_obj, exp_v, exp_t, exp_colors in cases:
        glb_path = tmp_path / f"{label}.glb"
        interop.export_glb_mesh(mesh_obj, glb_path)
        raw = glb_path.read_bytes()
        magic, version, total_len = struct.unpack_from("<III", raw, 0)
        assert magic == 0x46546C67
        assert version == 2
        assert total_len == len(raw)
        assert len(raw) % 4 == 0

        loaded = interop.import_glb_mesh(glb_path)
        assert loaded["format"] == "glb"
        assert len(loaded["vertices"]) == exp_v
        assert len(loaded["triangles"]) == exp_t
        assert len(loaded["normals"]) == exp_v
        for nx, ny, nz in loaded["normals"]:
            assert math.isclose(math.sqrt(nx * nx + ny * ny + nz * nz), 1.0, abs_tol=1e-5)
        if exp_colors:
            assert loaded["colors"] is not None
            assert len(loaded["colors"]) == exp_v
        else:
            assert loaded["colors"] is None

    # Embedded .gltf JSON round-trip with explicit stress scalars -> COLOR_0
    spec = {
        "name": "stress_patch",
        "vertices": [(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)],
        "triangles": [(0, 1, 2)],
        "stress": [0.0, 0.5, 1.0],
    }
    gltf_path = tmp_path / "stress.gltf"
    interop.export_glb_mesh(spec, gltf_path)
    doc = json.loads(gltf_path.read_text(encoding="utf-8"))
    assert doc["asset"]["version"] == "2.0"
    assert doc["buffers"][0]["uri"].startswith("data:application/octet-stream;base64,")

    loaded_gltf = interop.import_glb_mesh(gltf_path)
    assert loaded_gltf["format"] == "gltf"
    assert len(loaded_gltf["vertices"]) == 3
    assert loaded_gltf["triangles"] == [(0, 1, 2)]
    assert loaded_gltf["colors"] is not None
    assert len(loaded_gltf["colors"]) == 3


def test_glb_compact_surface_strips_interior_vertices_and_remaps(tmp_path: Path) -> None:
    """`export_glb_mesh` compacts unreferenced interior vertices by default."""
    tet = TetMesh3D.box(3, 3, 3)
    # 4x4x4 lattice = 64 vertices (56 surface, 8 interior)
    compacted_path = tmp_path / "tet3_compact.glb"
    raw_path = tmp_path / "tet3_full.glb"
    interop.export_glb_mesh(tet, compacted_path)
    interop.export_glb_mesh(tet, raw_path, compact_surface=False)

    comp = interop.import_glb_mesh(compacted_path)
    full = interop.import_glb_mesh(raw_path)
    assert len(comp["vertices"]) == 56
    assert len(comp["normals"]) == 56
    assert comp["colors"] is not None and len(comp["colors"]) == 56
    assert len(comp["triangles"]) == len(full["triangles"]) == 108
    assert len(full["vertices"]) == 64

    # Triangle geometry and per-corner normals/colors match exactly after compaction.
    for tri_c, tri_f in zip(comp["triangles"], full["triangles"]):
        for ic, idx_f in zip(tri_c, tri_f):
            assert comp["vertices"][ic] == pytest.approx(full["vertices"][idx_f], abs=1e-6)
            assert comp["normals"][ic] == pytest.approx(full["normals"][idx_f], abs=1e-6)
            assert comp["colors"][ic] == pytest.approx(full["colors"][idx_f], abs=1e-6)


def test_mujoco_hinge_ref_zero_and_keyframe_initial_qpos(tmp_path: Path) -> None:
    """Exported hinge joints keep `ref="0"` and encode initial angles via `<keyframe>`."""
    pend_scene = ROOT / "worlds" / "general" / "PENDULUM.scene"
    pend_xml = tmp_path / "pend.xml"
    interop.export_mujoco_mjcf(pend_scene, pend_xml)
    root = ET.parse(pend_xml).getroot()
    joints = root.findall(".//joint[@type='hinge']")
    assert len(joints) == 1
    assert joints[0].attrib.get("ref") == "0"
    key = root.find("./keyframe/key[@name='initial']")
    assert key is not None
    assert float(key.attrib["qpos"]) == pytest.approx(0.5)

    reimported = interop.import_mujoco_mjcf(pend_xml, stop_time=0.2)
    assert "start 0.5 rad" in reimported

    dbl_scene = ROOT / "worlds" / "general" / "DOUBLE_PENDULUM.scene"
    dbl_xml = tmp_path / "double_pend.xml"
    interop.export_mujoco_mjcf(dbl_scene, dbl_xml)
    droot = ET.parse(dbl_xml).getroot()
    djoints = droot.findall(".//joint[@type='hinge']")
    assert [j.attrib.get("ref") for j in djoints] == ["0", "0"]
    dkey = droot.find("./keyframe/key[@name='initial']")
    assert dkey is not None
    assert [float(x) for x in dkey.attrib["qpos"].split()] == pytest.approx([1.0, 0.5])

    dbl_reimported = interop.import_mujoco_mjcf(dbl_xml, stop_time=0.2)
    assert "start 1 rad" in dbl_reimported
    assert "start 0.5 rad" in dbl_reimported


def test_fmu_export_coupled_concert_hall_is_executable(tmp_path: Path) -> None:
    """Multi-block acoustic baffle scene emits an executable acoustic_box FMU kernel."""
    scene_path = ROOT / "worlds" / "films" / "CONCERT_HALL_ACOUSTIC_BAFFLES.scene"
    out_dir = tmp_path / "concert_hall_fmu"
    fmu = exporters.export_fmu_bundle(
        scene_path.read_text(encoding="utf-8"),
        out_dir,
        model_name="ConcertHallBafflesFMU",
        file=str(scene_path),
    )
    assert fmu["ok"] is True
    assert fmu["executable_step"] is True
    assert fmu["kernel_kind"] == "acoustic_box"
    var_names = [v["name"] for v in fmu["variables"]]
    assert "state0" not in var_names
    assert "energy" in var_names
    assert "probe_pressure" in var_names
    assert "center_pressure" in var_names
    c_src = Path(fmu["c_source"]).read_text(encoding="utf-8")
    assert "pe_fmi_step_once(" in c_src
    assert "pe_fmi_energy(" in c_src
    assert "TWO_WAY" in c_src


# =============================================================================
# 9. STEP (.step / .stp) CAD-to-Mesh bridge
# =============================================================================


def test_step_import_validation_errors(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        interop.import_step_cad(tmp_path / "missing.step")
    dummy = tmp_path / "dummy.step"
    dummy.write_text("ISO-10303-21;\nEND-ISO-10303-21;\n", encoding="utf-8")
    with pytest.raises(ValueError):
        interop.import_step_cad(dummy, dim=4)
    with pytest.raises(ValueError):
        interop.import_step_cad(dummy, dim=2, lc=-0.1)


@pytest.mark.skipif(
    not (shutil.which("gmsh") or Path("/opt/homebrew/bin/gmsh").is_file()),
    reason="gmsh executable not installed",
)
def test_step_import_live_freecad_models() -> None:
    bench_dir = Path("/Users/brokencryptex/Desktop/pe-apples-to-apples-bench/bins/v10_interop/freecad")
    pwh_2d = bench_dir / "plate_with_hole_2d.step"
    pwh_3d = bench_dir / "plate_with_hole_3d.step"
    if not (pwh_2d.is_file() and pwh_3d.is_file()):
        pytest.skip("FreeCAD STEP fixtures not present")

    m2 = interop.import_step_cad(pwh_2d, dim=2, lc=0.2)
    assert m2["version"].startswith("4.")
    assert len(m2["vertices"]) > 20
    assert len(m2["triangles"]) > 20
    assert m2["mesh_dim"] == 2
    d2 = interop.to_delaunay_mesh_2d(m2)
    assert isinstance(d2, DelaunayMesh2D)
    assert len(d2.triangles) == len(m2["triangles"])

    m3 = interop.import_step_cad(pwh_3d, dim=3, lc=0.3)
    assert len(m3["vertices"]) > 30
    assert len(m3["tetrahedra"]) > 30
    assert m3["mesh_dim"] == 3


# =============================================================================
# 10. Format detection & CLI wiring for URDF, glTF/GLB, and STEP
# =============================================================================


def test_detect_artifact_format_and_cli_new_formats(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # URDF export + import via CLI
    pend_scene = ROOT / "worlds" / "general" / "PENDULUM.scene"
    urdf_out = tmp_path / "pend.urdf"
    urdf_scene = tmp_path / "pend_from_urdf.scene"
    assert (
        cli.main(
            ["export-artifact", str(pend_scene), "--format", "urdf", "-o", str(urdf_out), "--json"]
        )
        == 0
    )
    assert interop.detect_artifact_format(urdf_out) == "urdf"
    assert (
        cli.main(
            [
                "import-artifact",
                str(urdf_out),
                "-o",
                str(urdf_scene),
                "--stop-time",
                "0.2",
                "--json",
            ]
        )
        == 0
    )
    ran = sdk.run_scene(urdf_scene.read_text(encoding="utf-8"), file=str(urdf_scene))
    assert ran.ok, ran.report

    # GLB + glTF export + import via CLI (including extensionless binary GLB detection)
    mesh_json = tmp_path / "quad.json"
    mesh_json.write_text(
        json.dumps(
            {
                "vertices": [[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [1.0, 1.0, 0.0], [0.0, 1.0, 0.0]],
                "triangles": [[0, 1, 2], [0, 2, 3]],
                "stress": [0.1, 0.4, 0.9, 0.3],
            }
        ),
        encoding="utf-8",
    )
    glb_out = tmp_path / "quad.glb"
    gltf_out = tmp_path / "quad.gltf"
    assert (
        cli.main(
            ["export-artifact", str(mesh_json), "--format", "glb", "-o", str(glb_out), "--json"]
        )
        == 0
    )
    assert (
        cli.main(
            ["export-artifact", str(mesh_json), "--format", "gltf", "-o", str(gltf_out), "--json"]
        )
        == 0
    )
    extless_glb = tmp_path / "quad_bin"
    extless_glb.write_bytes(glb_out.read_bytes())
    assert interop.detect_artifact_format(extless_glb) == "glb"
    assert interop.detect_artifact_format(gltf_out) == "gltf"

    capsys.readouterr()
    assert cli.main(["import-artifact", str(glb_out), "--json"]) == 0
    glb_payload = json.loads(capsys.readouterr().out)
    assert glb_payload["ok"] is True
    assert glb_payload["format"] == "glb"
    assert len(glb_payload["data"]["vertices"]) == 4
    assert len(glb_payload["data"]["triangles"]) == 2

    # STEP auto-detection
    step_stub = tmp_path / "part.stp"
    step_stub.write_text("ISO-10303-21;\nEND-ISO-10303-21;\n", encoding="utf-8")
    assert interop.detect_artifact_format(step_stub) == "step"

    pwh_2d = Path(
        "/Users/brokencryptex/Desktop/pe-apples-to-apples-bench/bins/v10_interop/freecad/plate_with_hole_2d.step"
    )
    if (shutil.which("gmsh") or Path("/opt/homebrew/bin/gmsh").is_file()) and pwh_2d.is_file():
        capsys.readouterr()
        assert (
            cli.main(
                ["import-artifact", str(pwh_2d), "--dim", "2", "--lc", "0.25", "--json"]
            )
            == 0
        )
        step_payload = json.loads(capsys.readouterr().out)
        assert step_payload["ok"] is True
        assert step_payload["format"] == "step"
        assert len(step_payload["data"]["triangles"]) > 20

