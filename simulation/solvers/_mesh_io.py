"""Pure-stdlib low-level mesh I/O writers shared by solvers and `simulation.api`.

Keeps `simulation/solvers/` free of upward imports into `simulation/api/` while providing
identical OBJ, OpenUSD (`#usda 1.0`), Gmsh `.msh`, VTK XML `.vtu`, OpenFOAM header, and
glTF 2.0 / GLB serialization. Zero `numpy`, `scipy`, or `ctypes` dependencies (`A0.49`).
"""

from __future__ import annotations

import base64
import json
import math
from pathlib import Path
import struct
from typing import Any, Mapping, Sequence
import xml.etree.ElementTree as ET

# VTK cell type constants.
VTK_VERTEX = 1
VTK_LINE = 3
VTK_TRIANGLE = 5
VTK_QUAD = 9
VTK_TETRA = 10
VTK_HEXAHEDRON = 12
VTK_WEDGE = 13
VTK_PYRAMID = 14

_VTK_TYPE_ALIASES: dict[str, int] = {
    "vertex": VTK_VERTEX,
    "point": VTK_VERTEX,
    "line": VTK_LINE,
    "edge": VTK_LINE,
    "triangle": VTK_TRIANGLE,
    "tri": VTK_TRIANGLE,
    "quad": VTK_QUAD,
    "quadrilateral": VTK_QUAD,
    "tetra": VTK_TETRA,
    "tet": VTK_TETRA,
    "tetrahedron": VTK_TETRA,
    "hex": VTK_HEXAHEDRON,
    "hexahedron": VTK_HEXAHEDRON,
    "wedge": VTK_WEDGE,
    "pyramid": VTK_PYRAMID,
}

_GLB_MAGIC = 0x46546C67
_GLB_VERSION = 2
_GLB_CHUNK_JSON = 0x4E4F534A
_GLB_CHUNK_BIN = 0x004E4942
_GLTF_USHORT = 5123
_GLTF_UINT = 5125
_GLTF_FLOAT = 5126


def _fmt_float(val: float) -> str:
    return f"{float(val):.12g}"


def _as_vec3(pt: Sequence[float]) -> tuple[float, float, float]:
    x = float(pt[0]) if len(pt) > 0 else 0.0
    y = float(pt[1]) if len(pt) > 1 else 0.0
    z = float(pt[2]) if len(pt) > 2 else 0.0
    return (x, y, z)


def _resolve_vtk_cell_type(ct: int | str) -> int:
    if isinstance(ct, int):
        return ct
    key = str(ct).strip().lower()
    if key.isdigit():
        return int(key)
    if key in _VTK_TYPE_ALIASES:
        return _VTK_TYPE_ALIASES[key]
    raise ValueError(f"unsupported VTK cell type: {ct!r}")


def _safe_usd_name(name: str, fallback: str = "Item") -> str:
    cleaned = "".join(ch if (ch.isalnum() or ch == "_") else "_" for ch in str(name))
    if not cleaned:
        return fallback
    if cleaned[0].isdigit():
        return f"_{cleaned}"
    return cleaned


def _usd_points_tuple(pts: Sequence[tuple[float, float, float]]) -> str:
    return "[" + ", ".join(f"({x:.7g}, {y:.7g}, {z:.7g})" for x, y, z in pts) + "]"


def _stress_to_rgb(t: float) -> tuple[float, float, float]:
    """Map normalized stress in [0, 1] to a blue-cyan-amber-red RGB color ramp."""
    x = max(0.0, min(1.0, float(t)))
    stops = (
        (0.00, (0.14, 0.32, 0.72)),
        (0.35, (0.06, 0.72, 0.84)),
        (0.70, (0.96, 0.62, 0.08)),
        (1.00, (0.94, 0.24, 0.22)),
    )
    for k in range(len(stops) - 1):
        t0, c0 = stops[k]
        t1, c1 = stops[k + 1]
        if x <= t1:
            u = (x - t0) / max(1e-9, t1 - t0)
            return (
                c0[0] + u * (c1[0] - c0[0]),
                c0[1] + u * (c1[1] - c0[1]),
                c0[2] + u * (c1[2] - c0[2]),
            )
    return stops[-1][1]


def _w_to_rgb(w_norm: float) -> tuple[float, float, float]:
    """Map normalized 4D `w`-coordinate in [-1, 1] to a diverging cyan-neutral-gold ramp."""
    x = max(-1.0, min(1.0, float(w_norm)))
    if x >= 0.0:
        return (0.45 + 0.55 * x, 0.52 + 0.22 * x, 0.62 - 0.52 * x)
    a = -x
    return (0.45 - 0.36 * a, 0.52 + 0.28 * a, 0.62 + 0.38 * a)


def _mesh_to_usd_spec(mesh_or_spec: Any, default_name: str) -> dict[str, Any]:
    """Normalize a Mesh2D/ClothMesh3D/TetMesh3D/Mesh4D instance or dict spec for USD export."""
    if isinstance(mesh_or_spec, Mapping):
        return dict(mesh_or_spec)
    cls_name = type(mesh_or_spec).__name__
    if cls_name == "Mesh4D" and hasattr(mesh_or_spec, "project_stereographic"):
        pts3, w_vals, _edges, tris = mesh_or_spec.project_stereographic()
        return {
            "name": default_name,
            "points": [(0, pts3)],
            "triangles": list(tris),
            "scalar_name": "w_coord",
            "scalars": [(0, w_vals)],
        }
    if cls_name == "TetMesh3D":
        return {
            "name": default_name,
            "points": [(0, mesh_or_spec.positions3())],
            "triangles": list(mesh_or_spec.surface_triangles),
            "scalar_name": "stress",
            "scalars": [(0, mesh_or_spec.vertex_stress())],
        }
    if cls_name == "ClothMesh3D":
        return {
            "name": default_name,
            "points": [(0, mesh_or_spec.positions3())],
            "triangles": list(mesh_or_spec.triangles),
            "scalar_name": "stress",
            "scalars": [(0, mesh_or_spec.vertex_stress())],
        }
    if cls_name == "Mesh2D":
        pts3 = [(float(p[0]), float(p[1]), 0.0) for p in mesh_or_spec.pos]
        return {
            "name": default_name,
            "points": [(0, pts3)],
            "triangles": list(mesh_or_spec.triangles),
            "scalar_name": "stress",
            "scalars": [(0, mesh_or_spec.vertex_stress())],
        }
    raise TypeError(f"unsupported mesh object for OpenUSD export: {cls_name}")


def export_obj_mesh(
    nodes: Sequence[tuple[float, ...]],
    triangles: Sequence[tuple[int, int, int]],
    out_path: str | Path,
    *,
    z_values: Sequence[float] | None = None,
    title: str = "physics-engine mesh",
) -> Path:
    """Write a 2D/2.5D/3D triangular mesh to Wavefront OBJ format (1-indexed faces, pure stdlib)."""
    target = Path(out_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    if z_values is not None and len(z_values) != len(nodes):
        raise ValueError(f"z_values length {len(z_values)} does not match nodes length {len(nodes)}")
    lines = [f"# {title.replace(chr(10), ' ')}"]
    for idx, pt in enumerate(nodes):
        x = float(pt[0])
        y = float(pt[1])
        if z_values is not None:
            z = float(z_values[idx])
        elif len(pt) >= 3:
            z = float(pt[2])
        else:
            z = 0.0
        lines.append(f"v {x:.10g} {y:.10g} {z:.10g}")
    for a, b, c in triangles:
        lines.append(f"f {int(a) + 1} {int(b) + 1} {int(c) + 1}")
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return target


def export_mesh_dynamics_usda(
    path: str | Path,
    meshes: Any,
    *,
    fps: int = 30,
    start_frame: int = 0,
    title: str = "physics-engine mesh dynamics",
) -> Path:
    """Export 2D/3D/4D XPBD mesh trajectories directly to pure-ASCII OpenUSD (`#usda 1.0`)."""
    if isinstance(meshes, Mapping):
        entries = [(_safe_usd_name(k, "Mesh"), _mesh_to_usd_spec(v, str(k))) for k, v in meshes.items()]
    elif isinstance(meshes, (list, tuple)):
        entries = [
            (_safe_usd_name(f"{type(m).__name__}_{i}", f"Mesh{i}"), _mesh_to_usd_spec(m, f"Mesh{i}"))
            for i, m in enumerate(meshes)
        ]
    else:
        nm = _safe_usd_name(type(meshes).__name__, "Mesh")
        entries = [(nm, _mesh_to_usd_spec(meshes, nm))]

    if not entries:
        raise ValueError("export_mesh_dynamics_usda requires at least one mesh")

    end_frame = int(start_frame)
    for _nm, spec in entries:
        pts_frames = spec.get("points") or ()
        if pts_frames:
            end_frame = max(end_frame, max(int(f) for f, _ in pts_frames))
    if end_frame < int(start_frame):
        end_frame = int(start_frame)

    lines = [
        "#usda 1.0",
        "(",
        f'    doc = "{title.replace(chr(10), " ")}"',
        "    metersPerUnit = 1",
        '    upAxis = "Y"',
        f"    startTimeCode = {int(start_frame)}",
        f"    endTimeCode = {int(end_frame)}",
        f"    framesPerSecond = {int(fps)}",
        ")",
        "",
        'def Xform "World" (',
        '    kind = "assembly"',
        ")",
        "{",
    ]

    for prim_name, spec in entries:
        tris = list(spec.get("triangles") or ())
        pts_frames = list(spec.get("points") or ())
        if not pts_frames:
            raise ValueError(f"mesh {prim_name!r} has no vertex point frames")
        scalar_name = _safe_usd_name(str(spec.get("scalar_name") or "stress"), "stress")
        scalar_frames = list(spec.get("scalars") or ())
        color_frames = list(spec.get("colors") or ())
        is_w = scalar_name == "w_coord" or scalar_name == "w"

        if not color_frames and scalar_frames:
            peak = max(
                (max((abs(float(v)) for v in vals), default=0.0) for _, vals in scalar_frames),
                default=1.0,
            )
            peak = peak if peak > 1e-12 else 1.0
            for fidx, vals in scalar_frames:
                if is_w:
                    rgb_list = [_w_to_rgb(float(v) / peak) for v in vals]
                else:
                    rgb_list = [_stress_to_rgb(float(v) / peak) for v in vals]
                color_frames.append((fidx, rgb_list))

        fvc = "[" + ", ".join("3" for _ in tris) + "]"
        fvi = "[" + ", ".join(f"{int(a)}, {int(b)}, {int(c)}" for a, b, c in tris) + "]"
        base_pts = [
            (float(p[0]), float(p[1]), float(p[2]) if len(p) >= 3 else 0.0) for p in pts_frames[0][1]
        ]

        lines.extend(
            [
                f'    def Mesh "{prim_name}"',
                "    {",
                f"        int[] faceVertexCounts = {fvc}",
                f"        int[] faceVertexIndices = {fvi}",
                f"        point3f[] points = {_usd_points_tuple(base_pts)}",
                "        point3f[] points.timeSamples = {",
                ",\n".join(
                    f"            {int(fi)}: {_usd_points_tuple([(float(p[0]), float(p[1]), float(p[2]) if len(p) >= 3 else 0.0) for p in fpts])}"
                    for fi, fpts in pts_frames
                ),
                "        }",
            ]
        )
        if color_frames:
            base_cols = color_frames[0][1]
            lines.append(
                f'        color3f[] primvars:displayColor = {_usd_points_tuple(base_cols)} (\n            interpolation = "vertex"\n        )'
            )
            lines.append("        color3f[] primvars:displayColor.timeSamples = {")
            lines.append(
                ",\n".join(
                    f"            {int(fi)}: {_usd_points_tuple(cols)}" for fi, cols in color_frames
                )
            )
            lines.append("        }")
        if scalar_frames:
            base_sc = "[" + ", ".join(f"{float(v):.7g}" for v in scalar_frames[0][1]) + "]"
            lines.append(
                f'        float[] primvars:{scalar_name} = {base_sc} (\n            interpolation = "vertex"\n        )'
            )
            lines.append(f"        float[] primvars:{scalar_name}.timeSamples = {{")
            lines.append(
                ",\n".join(
                    f"            {int(fi)}: [" + ", ".join(f"{float(v):.7g}" for v in vals) + "]"
                    for fi, vals in scalar_frames
                )
            )
            lines.append("        }")
        lines.append("    }")

    lines.append("}")
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return target


def _foam_header(cls: str, obj: str, location: str = "") -> str:
    loc_line = f'    location    "{location}";\n' if location else ""
    return (
        "/*--------------------------------*- C++ -*----------------------------------*\\\n"
        "| =========                 |                                                 |\n"
        "| \\\\      /  F ield         | OpenFOAM: The Open Source CFD Toolbox           |\n"
        "|  \\\\    /   O peration     | Generated by physics-engine interop             |\n"
        "|   \\\\  /    A nd           |                                                 |\n"
        "|    \\\\/     M anipulation  |                                                 |\n"
        "\\*---------------------------------------------------------------------------*/\n"
        "FoamFile\n"
        "{\n"
        "    version     2.0;\n"
        "    format      ascii;\n"
        f"    class       {cls};\n"
        f"{loc_line}"
        f"    object      {obj};\n"
        "}\n"
        "// * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * //\n\n"
    )


def _prepare_mesh_for_gmsh(mesh: Any) -> dict[str, Any]:
    if isinstance(mesh, Mapping):
        raw_verts = mesh.get("vertices") or mesh.get("nodes") or mesh.get("nodes_2d") or []
        vertices = [_as_vec3(v) for v in raw_verts]
        edges = [tuple(int(i) for i in e) for e in mesh.get("edges", [])]
        triangles = [tuple(int(i) for i in t) for t in mesh.get("triangles", [])]
        quads = [tuple(int(i) for i in q) for q in mesh.get("quads", [])]
        tetrahedra = [tuple(int(i) for i in t) for t in mesh.get("tetrahedra", [])]
        edge_tags = list(mesh.get("edge_physical_tags", []))
        tri_tags = list(mesh.get("triangle_physical_tags", []))
        quad_tags = list(mesh.get("quad_physical_tags", []))
        tet_tags = list(mesh.get("tetrahedron_physical_tags", []))
        raw_phys = mesh.get("physical_tags") or {}
    else:
        raw_nodes = getattr(mesh, "nodes", None) or getattr(mesh, "vertices", None)
        if raw_nodes is None:
            raise TypeError("mesh must be a dict or an object with .nodes and .triangles")
        vertices = [_as_vec3(v) for v in raw_nodes]
        triangles = [tuple(int(i) for i in t) for t in getattr(mesh, "triangles", ())]
        tetrahedra = [tuple(int(i) for i in t) for t in getattr(mesh, "tetrahedra", ())]
        quads = [tuple(int(i) for i in q) for q in getattr(mesh, "quads", ())]
        edges = [tuple(int(i) for i in e) for e in getattr(mesh, "edges", ())]
        edge_tags = []
        tri_tags = []
        quad_tags = []
        tet_tags = []
        raw_phys = {}
        if not edges and triangles:
            ecount: dict[tuple[int, int], int] = {}
            for a, b, c in triangles:
                for u, v in ((a, b), (b, c), (c, a)):
                    key = (u, v) if u < v else (v, u)
                    ecount[key] = ecount.get(key, 0) + 1
            edges = sorted(e for e, cnt in ecount.items() if cnt == 1)

    if len(edge_tags) != len(edges):
        edge_tags = [1] * len(edges)
    if len(tri_tags) != len(triangles):
        tri_tags = [2 if edges else 1] * len(triangles)
    if len(quad_tags) != len(quads):
        quad_tags = [2 if edges else 1] * len(quads)
    if len(tet_tags) != len(tetrahedra):
        tet_tags = [3 if (triangles or quads) else 1] * len(tetrahedra)

    phys_names: dict[tuple[int, int], str] = {}
    if isinstance(raw_phys, Mapping):
        for k, v in raw_phys.items():
            if isinstance(k, tuple) and len(k) == 2:
                phys_names[(int(k[0]), int(k[1]))] = str(v)
            elif isinstance(v, Mapping) and "dim" in v and "tag" in v:
                phys_names[(int(v["dim"]), int(v["tag"]))] = str(k)
            elif isinstance(v, int):
                dim = 3 if tetrahedra else (2 if (triangles or quads) else 1)
                phys_names[(dim, int(v))] = str(k)

    if not phys_names:
        if edges:
            phys_names[(1, edge_tags[0])] = "boundary"
        if triangles:
            phys_names[(2, tri_tags[0])] = "domain"
        elif quads:
            phys_names[(2, quad_tags[0])] = "domain"
        if tetrahedra:
            phys_names[(3, tet_tags[0])] = "volume"

    return {
        "vertices": vertices,
        "edges": edges,
        "triangles": triangles,
        "quads": quads,
        "tetrahedra": tetrahedra,
        "edge_tags": edge_tags,
        "tri_tags": tri_tags,
        "quad_tags": quad_tags,
        "tet_tags": tet_tags,
        "phys_names": phys_names,
    }


def _bbox(
    vertices: Sequence[tuple[float, float, float]],
) -> tuple[float, float, float, float, float, float]:
    if not vertices:
        return (0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
    xs = [p[0] for p in vertices]
    ys = [p[1] for p in vertices]
    zs = [p[2] for p in vertices]
    return (min(xs), min(ys), min(zs), max(xs), max(ys), max(zs))


def export_gmsh_msh(
    mesh: Any,
    path: str | Path,
    version: str = "2.2",
) -> Path:
    """Export a `DelaunayMesh2D` or structured mesh dict to ASCII Gmsh `.msh` (v2.2 or v4.1)."""
    ver = str(version).strip()
    if ver not in ("2.2", "4.1"):
        raise ValueError(f"unsupported Gmsh version {version!r}; expected '2.2' or '4.1'")
    data = _prepare_mesh_for_gmsh(mesh)
    vertices: list[tuple[float, float, float]] = data["vertices"]
    if not vertices:
        raise ValueError("cannot export empty mesh to Gmsh .msh")

    phys_names: dict[tuple[int, int], str] = data["phys_names"]
    elem_buckets: list[tuple[str, int, int, list[tuple[int, ...]], list[int]]] = [
        ("edges", 1, 1, data["edges"], data["edge_tags"]),
        ("triangles", 2, 2, data["triangles"], data["tri_tags"]),
        ("quads", 2, 3, data["quads"], data["quad_tags"]),
        ("tetrahedra", 3, 4, data["tetrahedra"], data["tet_tags"]),
    ]

    total_elems = sum(len(elems) for _, _, _, elems, _ in elem_buckets)
    lines: list[str] = ["$MeshFormat", f"{ver} 0 8", "$EndMeshFormat"]

    if phys_names:
        lines.append("$PhysicalNames")
        lines.append(str(len(phys_names)))
        for (dim, tag), name in sorted(phys_names.items()):
            safe = name.replace('"', "'")
            lines.append(f'{dim} {tag} "{safe}"')
        lines.append("$EndPhysicalNames")

    if ver == "2.2":
        lines.append("$Nodes")
        lines.append(str(len(vertices)))
        for idx, (x, y, z) in enumerate(vertices, start=1):
            lines.append(f"{idx} {_fmt_float(x)} {_fmt_float(y)} {_fmt_float(z)}")
        lines.append("$EndNodes")

        lines.append("$Elements")
        lines.append(str(total_elems))
        etag = 1
        for _, _, gmsh_type, elems, ptags in elem_buckets:
            for conn, ptag in zip(elems, ptags):
                nodes_1 = " ".join(str(i + 1) for i in conn)
                ent_id = ptag if ptag > 0 else 1
                lines.append(f"{etag} {gmsh_type} 2 {ent_id} {ent_id} {nodes_1}")
                etag += 1
        lines.append("$EndElements")
    else:
        entity_blocks: dict[tuple[int, int, int], list[tuple[int, ...]]] = {}
        ent_phys_by_dim: dict[int, dict[int, int]] = {0: {}, 1: {}, 2: {}, 3: {}}
        for _, dim, gmsh_type, elems, ptags in elem_buckets:
            for conn, ptag in zip(elems, ptags):
                ent_id = ptag if ptag > 0 else 1
                entity_blocks.setdefault((dim, ent_id, gmsh_type), []).append(conn)
                ent_phys_by_dim[dim][ent_id] = ent_id

        max_dim = 3 if data["tetrahedra"] else (2 if (data["triangles"] or data["quads"]) else 1)
        if 1 not in ent_phys_by_dim[max_dim]:
            ent_phys_by_dim[max_dim][1] = 1
        node_ent_tag = sorted(ent_phys_by_dim[max_dim].keys())[0]

        bx = _bbox(vertices)
        bbox_str = " ".join(_fmt_float(v) for v in bx)
        lines.append("$Entities")
        lines.append(
            f"{len(ent_phys_by_dim[0])} {len(ent_phys_by_dim[1])} "
            f"{len(ent_phys_by_dim[2])} {len(ent_phys_by_dim[3])}"
        )
        for dim in (1, 2, 3):
            for ent_id in sorted(ent_phys_by_dim[dim].keys()):
                ptag = ent_phys_by_dim[dim][ent_id]
                lines.append(f"{ent_id} {bbox_str} 1 {ptag} 0")
        lines.append("$EndEntities")

        lines.append("$Nodes")
        lines.append(f"1 {len(vertices)} 1 {len(vertices)}")
        lines.append(f"{max_dim} {node_ent_tag} 0 {len(vertices)}")
        for idx in range(1, len(vertices) + 1):
            lines.append(str(idx))
        for x, y, z in vertices:
            lines.append(f"{_fmt_float(x)} {_fmt_float(y)} {_fmt_float(z)}")
        lines.append("$EndNodes")

        lines.append("$Elements")
        lines.append(f"{len(entity_blocks)} {total_elems} 1 {max(1, total_elems)}")
        etag = 1
        for (dim, ent_id, gmsh_type), conns in sorted(entity_blocks.items()):
            lines.append(f"{dim} {ent_id} {gmsh_type} {len(conns)}")
            for conn in conns:
                nodes_1 = " ".join(str(i + 1) for i in conn)
                lines.append(f"{etag} {nodes_1}")
                etag += 1
        lines.append("$EndElements")

    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return target


def _encode_vtk_array(values: Sequence[Any]) -> tuple[int, str]:
    if not values:
        return (1, "")
    first = values[0]
    if isinstance(first, (list, tuple)):
        ncomp = len(first)
        flat = " ".join(_fmt_float(float(c)) for row in values for c in row)
        return (ncomp, flat)
    return (1, " ".join(_fmt_float(float(v)) for v in values))


def export_vtu_mesh(
    vertices: Sequence[Sequence[float]],
    cells: Sequence[Sequence[int]],
    cell_types: Sequence[int | str],
    point_data: Mapping[str, Sequence[Any]] | None,
    cell_data: Mapping[str, Sequence[Any]] | None,
    path: str | Path,
) -> Path:
    """Export an unstructured mesh and field arrays to ParaView VTK XML (`.vtu`)."""
    if len(cells) != len(cell_types):
        raise ValueError(
            f"cells length {len(cells)} differs from cell_types length {len(cell_types)}"
        )

    n_pts = len(vertices)
    n_cells = len(cells)
    norm_types = [_resolve_vtk_cell_type(ct) for ct in cell_types]

    root = ET.Element(
        "VTKFile",
        {"type": "UnstructuredGrid", "version": "1.0", "byte_order": "LittleEndian"},
    )
    grid = ET.SubElement(root, "UnstructuredGrid")
    piece = ET.SubElement(
        grid,
        "Piece",
        {"NumberOfPoints": str(n_pts), "NumberOfCells": str(n_cells)},
    )

    if point_data:
        pd_el = ET.SubElement(piece, "PointData")
        for name, vals in point_data.items():
            if len(vals) != n_pts:
                raise ValueError(
                    f"point_data[{name!r}] length {len(vals)} differs from vertex count {n_pts}"
                )
            ncomp, payload = _encode_vtk_array(vals)
            da = ET.SubElement(
                pd_el,
                "DataArray",
                {
                    "type": "Float64",
                    "Name": str(name),
                    "NumberOfComponents": str(ncomp),
                    "format": "ascii",
                },
            )
            da.text = payload

    if cell_data:
        cd_el = ET.SubElement(piece, "CellData")
        for name, vals in cell_data.items():
            if len(vals) != n_cells:
                raise ValueError(
                    f"cell_data[{name!r}] length {len(vals)} differs from cell count {n_cells}"
                )
            ncomp, payload = _encode_vtk_array(vals)
            da = ET.SubElement(
                cd_el,
                "DataArray",
                {
                    "type": "Float64",
                    "Name": str(name),
                    "NumberOfComponents": str(ncomp),
                    "format": "ascii",
                },
            )
            da.text = payload

    pts_el = ET.SubElement(piece, "Points")
    pts_da = ET.SubElement(
        pts_el,
        "DataArray",
        {"type": "Float64", "NumberOfComponents": "3", "format": "ascii"},
    )
    pts_flat: list[str] = []
    for v in vertices:
        x, y, z = _as_vec3(v)
        pts_flat.extend((_fmt_float(x), _fmt_float(y), _fmt_float(z)))
    pts_da.text = " ".join(pts_flat)

    cells_el = ET.SubElement(piece, "Cells")
    conn_list: list[str] = []
    offsets_list: list[str] = []
    running = 0
    for c in cells:
        for idx in c:
            conn_list.append(str(int(idx)))
        running += len(c)
        offsets_list.append(str(running))
    ET.SubElement(
        cells_el, "DataArray", {"type": "Int32", "Name": "connectivity", "format": "ascii"}
    ).text = " ".join(conn_list)
    ET.SubElement(
        cells_el, "DataArray", {"type": "Int32", "Name": "offsets", "format": "ascii"}
    ).text = " ".join(offsets_list)
    ET.SubElement(
        cells_el, "DataArray", {"type": "UInt8", "Name": "types", "format": "ascii"}
    ).text = " ".join(str(t) for t in norm_types)

    if hasattr(ET, "indent"):
        ET.indent(root, space="  ")
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    xml_text = '<?xml version="1.0"?>\n' + ET.tostring(root, encoding="unicode") + "\n"
    target.write_text(xml_text, encoding="utf-8")
    return target


def _compute_vertex_normals(
    vertices: Sequence[tuple[float, float, float]],
    triangles: Sequence[tuple[int, int, int]],
) -> list[tuple[float, float, float]]:
    acc = [[0.0, 0.0, 0.0] for _ in range(len(vertices))]
    for a, b, c in triangles:
        va, vb, vc = vertices[a], vertices[b], vertices[c]
        ux, uy, uz = vb[0] - va[0], vb[1] - va[1], vb[2] - va[2]
        vx, vy, vz = vc[0] - va[0], vc[1] - va[1], vc[2] - va[2]
        nx = uy * vz - uz * vy
        ny = uz * vx - ux * vz
        nz = ux * vy - uy * vx
        for idx in (a, b, c):
            acc[idx][0] += nx
            acc[idx][1] += ny
            acc[idx][2] += nz
    out: list[tuple[float, float, float]] = []
    for nx, ny, nz in acc:
        mag = math.sqrt(nx * nx + ny * ny + nz * nz)
        if mag > 1e-18:
            out.append((nx / mag, ny / mag, nz / mag))
        else:
            out.append((0.0, 0.0, 1.0))
    return out


def _extract_mesh_for_gltf(mesh_or_obj: Any) -> dict[str, Any]:
    cls_name = type(mesh_or_obj).__name__
    normals: list[tuple[float, float, float]] | None = None
    colors: list[tuple[float, float, float]] | None = None
    name = cls_name

    if isinstance(mesh_or_obj, Mapping):
        raw_verts = (
            mesh_or_obj.get("vertices")
            or mesh_or_obj.get("positions")
            or mesh_or_obj.get("nodes")
            or mesh_or_obj.get("nodes_2d")
            or []
        )
        raw_tris = (
            mesh_or_obj.get("triangles")
            or mesh_or_obj.get("faces")
            or mesh_or_obj.get("indices")
            or []
        )
        vertices = [_as_vec3(v) for v in raw_verts]
        triangles = [(int(t[0]), int(t[1]), int(t[2])) for t in raw_tris]
        if mesh_or_obj.get("normals"):
            normals = [_as_vec3(n) for n in mesh_or_obj["normals"]]
        if mesh_or_obj.get("colors"):
            colors = [
                (
                    max(0.0, min(1.0, float(c[0]))),
                    max(0.0, min(1.0, float(c[1]))),
                    max(0.0, min(1.0, float(c[2]))),
                )
                for c in mesh_or_obj["colors"]
            ]
        elif mesh_or_obj.get("stress") or mesh_or_obj.get("scalars"):
            scalars = [float(s) for s in (mesh_or_obj.get("stress") or mesh_or_obj.get("scalars"))]
            peak = max((abs(s) for s in scalars), default=1.0) or 1.0
            colors = [_stress_to_rgb(s / peak) for s in scalars]
        name = str(mesh_or_obj.get("name", "Mesh"))
    elif cls_name == "Mesh4D" and hasattr(mesh_or_obj, "project_stereographic"):
        pts3, w_vals, _edges, tris = mesh_or_obj.project_stereographic()
        vertices = [_as_vec3(p) for p in pts3]
        triangles = [(int(a), int(b), int(c)) for a, b, c in tris]
        peak = max((abs(float(w)) for w in w_vals), default=1.0) or 1.0
        colors = [_w_to_rgb(float(w) / peak) for w in w_vals]
    elif cls_name == "TetMesh3D":
        vertices = [_as_vec3(p) for p in mesh_or_obj.positions3()]
        triangles = [(int(a), int(b), int(c)) for a, b, c in mesh_or_obj.surface_triangles]
        if hasattr(mesh_or_obj, "smooth_normals"):
            normals = [_as_vec3(n) for n in mesh_or_obj.smooth_normals()]
        if hasattr(mesh_or_obj, "vertex_stress"):
            stress = [float(s) for s in mesh_or_obj.vertex_stress()]
            peak = max((abs(s) for s in stress), default=1.0) or 1.0
            colors = [_stress_to_rgb(s / peak) for s in stress]
    elif cls_name == "ClothMesh3D":
        vertices = [_as_vec3(p) for p in mesh_or_obj.positions3()]
        triangles = [(int(a), int(b), int(c)) for a, b, c in mesh_or_obj.triangles]
        if hasattr(mesh_or_obj, "smooth_normals"):
            normals = [_as_vec3(n) for n in mesh_or_obj.smooth_normals()]
        if hasattr(mesh_or_obj, "vertex_stress"):
            stress = [float(s) for s in mesh_or_obj.vertex_stress()]
            peak = max((abs(s) for s in stress), default=1.0) or 1.0
            colors = [_stress_to_rgb(s / peak) for s in stress]
    elif cls_name == "Mesh2D":
        vertices = [(float(p[0]), float(p[1]), 0.0) for p in mesh_or_obj.pos]
        triangles = [(int(a), int(b), int(c)) for a, b, c in mesh_or_obj.triangles]
        if hasattr(mesh_or_obj, "vertex_stress"):
            stress = [float(s) for s in mesh_or_obj.vertex_stress()]
            peak = max((abs(s) for s in stress), default=1.0) or 1.0
            colors = [_stress_to_rgb(s / peak) for s in stress]
    elif hasattr(mesh_or_obj, "nodes") and hasattr(mesh_or_obj, "triangles"):
        vertices = [_as_vec3(p) for p in mesh_or_obj.nodes]
        triangles = [(int(a), int(b), int(c)) for a, b, c in mesh_or_obj.triangles]
    elif hasattr(mesh_or_obj, "vertices") and hasattr(mesh_or_obj, "triangles"):
        vertices = [_as_vec3(p) for p in mesh_or_obj.vertices]
        triangles = [(int(a), int(b), int(c)) for a, b, c in mesh_or_obj.triangles]
    else:
        raise TypeError(f"unsupported mesh object for glTF/GLB export: {cls_name}")

    if not vertices:
        raise ValueError("cannot export empty mesh to glTF/GLB")
    if not triangles:
        raise ValueError("cannot export mesh with zero triangles to glTF/GLB")
    if normals is None or len(normals) != len(vertices):
        normals = _compute_vertex_normals(vertices, triangles)
    if colors is not None and len(colors) != len(vertices):
        colors = None
    return {
        "name": name,
        "vertices": vertices,
        "triangles": triangles,
        "normals": normals,
        "colors": colors,
    }


def export_glb_mesh(
    mesh_or_obj: Any, path: str | Path, compact_surface: bool = True
) -> Path:
    """Export a 2D/3D/4D mesh or dict to binary glTF 2.0 (`.glb`) or embedded `.gltf`."""
    data = _extract_mesh_for_gltf(mesh_or_obj)
    vertices: list[tuple[float, float, float]] = data["vertices"]
    triangles: list[tuple[int, int, int]] = data["triangles"]
    normals: list[tuple[float, float, float]] = data["normals"]
    colors: list[tuple[float, float, float]] | None = data["colors"]

    if compact_surface:
        used_mask = [False] * len(vertices)
        for a, b, c in triangles:
            used_mask[a] = True
            used_mask[b] = True
            used_mask[c] = True
        if not all(used_mask):
            remap: dict[int, int] = {}
            new_vertices: list[tuple[float, float, float]] = []
            new_normals: list[tuple[float, float, float]] = []
            new_colors: list[tuple[float, float, float]] | None = [] if colors is not None else None
            for old_idx, is_used in enumerate(used_mask):
                if is_used:
                    remap[old_idx] = len(new_vertices)
                    new_vertices.append(vertices[old_idx])
                    new_normals.append(normals[old_idx])
                    if new_colors is not None and colors is not None:
                        new_colors.append(colors[old_idx])
            vertices = new_vertices
            normals = new_normals
            colors = new_colors
            triangles = [(remap[a], remap[b], remap[c]) for a, b, c in triangles]

    bin_buf = bytearray()
    buffer_views: list[dict[str, Any]] = []
    accessors: list[dict[str, Any]] = []

    def _pad4(buf: bytearray) -> None:
        rem = len(buf) % 4
        if rem:
            buf.extend(b"\x00" * (4 - rem))

    def _push_vec3(vecs: Sequence[tuple[float, float, float]], *, include_bounds: bool = False) -> int:
        _pad4(bin_buf)
        offset = len(bin_buf)
        for x, y, z in vecs:
            bin_buf.extend(struct.pack("<fff", float(x), float(y), float(z)))
        byte_len = len(bin_buf) - offset
        bv_idx = len(buffer_views)
        buffer_views.append(
            {
                "buffer": 0,
                "byteOffset": offset,
                "byteLength": byte_len,
                "target": 34962,
            }
        )
        acc: dict[str, Any] = {
            "bufferView": bv_idx,
            "byteOffset": 0,
            "componentType": _GLTF_FLOAT,
            "count": len(vecs),
            "type": "VEC3",
        }
        if include_bounds:
            xs = [v[0] for v in vecs]
            ys = [v[1] for v in vecs]
            zs = [v[2] for v in vecs]
            acc["min"] = [min(xs), min(ys), min(zs)]
            acc["max"] = [max(xs), max(ys), max(zs)]
        acc_idx = len(accessors)
        accessors.append(acc)
        return acc_idx

    pos_acc = _push_vec3(vertices, include_bounds=True)
    nrm_acc = _push_vec3(normals)
    attributes: dict[str, int] = {"POSITION": pos_acc, "NORMAL": nrm_acc}
    if colors is not None:
        attributes["COLOR_0"] = _push_vec3(colors)

    _pad4(bin_buf)
    idx_offset = len(bin_buf)
    use_u16 = len(vertices) <= 65535
    idx_comp = _GLTF_USHORT if use_u16 else _GLTF_UINT
    idx_fmt = "<H" if use_u16 else "<I"
    flat_indices = [i for tri in triangles for i in tri]
    for idx_val in flat_indices:
        bin_buf.extend(struct.pack(idx_fmt, int(idx_val)))
    idx_byte_len = len(bin_buf) - idx_offset
    _pad4(bin_buf)

    idx_bv = len(buffer_views)
    buffer_views.append(
        {
            "buffer": 0,
            "byteOffset": idx_offset,
            "byteLength": idx_byte_len,
            "target": 34963,
        }
    )
    idx_acc = len(accessors)
    accessors.append(
        {
            "bufferView": idx_bv,
            "byteOffset": 0,
            "componentType": idx_comp,
            "count": len(flat_indices),
            "type": "SCALAR",
            "min": [min(flat_indices)],
            "max": [max(flat_indices)],
        }
    )

    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    is_gltf_json = target.suffix.lower() == ".gltf"

    buffer_entry: dict[str, Any] = {"byteLength": len(bin_buf)}
    if is_gltf_json:
        b64 = base64.b64encode(bytes(bin_buf)).decode("ascii")
        buffer_entry["uri"] = f"data:application/octet-stream;base64,{b64}"

    gltf_doc: dict[str, Any] = {
        "asset": {"version": "2.0", "generator": "physics-engine interop"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"name": data["name"], "mesh": 0}],
        "meshes": [
            {
                "name": data["name"],
                "primitives": [
                    {
                        "attributes": attributes,
                        "indices": idx_acc,
                        "mode": 4,
                    }
                ],
            }
        ],
        "buffers": [buffer_entry],
        "bufferViews": buffer_views,
        "accessors": accessors,
    }

    if is_gltf_json:
        target.write_text(json.dumps(gltf_doc, indent=2) + "\n", encoding="utf-8")
        return target

    json_bytes = json.dumps(gltf_doc, separators=(",", ":")).encode("utf-8")
    jpad = (4 - (len(json_bytes) % 4)) % 4
    if jpad:
        json_bytes += b" " * jpad

    bin_bytes = bytes(bin_buf)
    total_len = 12 + 8 + len(json_bytes) + 8 + len(bin_bytes)
    header = struct.pack("<III", _GLB_MAGIC, _GLB_VERSION, total_len)
    chunk_json_hdr = struct.pack("<II", len(json_bytes), _GLB_CHUNK_JSON)
    chunk_bin_hdr = struct.pack("<II", len(bin_bytes), _GLB_CHUNK_BIN)
    target.write_bytes(header + chunk_json_hdr + json_bytes + chunk_bin_hdr + bin_bytes)
    return target


__all__ = [
    "VTK_HEXAHEDRON",
    "VTK_TETRA",
    "_foam_header",
    "export_glb_mesh",
    "export_gmsh_msh",
    "export_mesh_dynamics_usda",
    "export_obj_mesh",
    "export_vtu_mesh",
]
