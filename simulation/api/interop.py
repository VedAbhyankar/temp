"""Bidirectional interoperability with production CAE, CFD, visualization, CAD, and robotics formats.

Provides pure-Python 3.11+ standard-library importers and exporters for:
  - Gmsh ASCII `.msh` (v2.2 and v4.1) compatible with Gmsh, FEniCSx, COMSOL, and ANSYS;
  - ParaView / VTK XML UnstructuredGrid (`.vtu`) and legacy ASCII (`.vtk`);
  - OpenFOAM ASCII cases (`blockMeshDict`, `controlDict`, `fvSchemes`, `fvSolution`,
    `transportProperties`, `constant/polyMesh/`, `case.foam`, `0/U`, `0/p`) and fields;
  - MuJoCo MJCF (`.xml`) rigid-body and multi-body chain import/export to runnable `.scene` code;
  - URDF (`.urdf`) robotics link/joint import/export to runnable `.scene` code;
  - glTF 2.0 / GLB (`.gltf`, `.glb`) binary and embedded 3D mesh import/export with normals and colors;
  - STEP (`.step`, `.stp`) CAD-to-mesh bridging through an installed `gmsh` executable.

Standard library only; zero `numpy`, `scipy`, or `ctypes` dependencies (`A0.49`).
"""

from __future__ import annotations

import base64
import json
import math
import re
import shutil
import struct
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Mapping, Sequence
import xml.etree.ElementTree as ET

# Gmsh element type codes -> node count and topological dimension.
_GMSH_ELEM_INFO: dict[int, tuple[int, int, str]] = {
    1: (2, 1, "edges"),  # 2-node line
    2: (3, 2, "triangles"),  # 3-node triangle
    3: (4, 2, "quads"),  # 4-node quadrangle
    4: (4, 3, "tetrahedra"),  # 4-node tetrahedron
    15: (1, 0, "points"),  # 1-node point
}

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

_GMSH_NAME_BY_ELEM_KEY: dict[str, int] = {
    "edges": 1,
    "triangles": 2,
    "quads": 3,
    "tetrahedra": 4,
}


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


# =============================================================================
# 1. Gmsh .msh (v2.2 and v4.1 ASCII) importer and exporter
# =============================================================================


def _read_gmsh_sections(text: str) -> dict[str, list[str]]:
    sections: dict[str, list[str]] = {}
    lines = text.splitlines()
    idx = 0
    total = len(lines)
    while idx < total:
        line = lines[idx].strip()
        if line.startswith("$") and not line.startswith("$End"):
            name = line[1:].strip()
            end_marker = f"$End{name}"
            idx += 1
            body: list[str] = []
            while idx < total and lines[idx].strip() != end_marker:
                raw = lines[idx].strip()
                if raw:
                    body.append(raw)
                idx += 1
            sections[name] = body
        idx += 1
    return sections


def _parse_gmsh_physical_names(lines: list[str]) -> dict[tuple[int, int], str]:
    out: dict[tuple[int, int], str] = {}
    if not lines:
        return out
    count = int(lines[0].split()[0])
    for line in lines[1 : 1 + count]:
        match = re.match(r'^(\d+)\s+(\d+)\s+"([^"]*)"\s*$', line)
        if match:
            dim = int(match.group(1))
            tag = int(match.group(2))
            out[(dim, tag)] = match.group(3)
        else:
            parts = line.split(maxsplit=2)
            if len(parts) == 3:
                out[(int(parts[0]), int(parts[1]))] = parts[2].strip('"')
    return out


def _parse_gmsh_v2_nodes(
    lines: list[str],
) -> tuple[list[tuple[float, float, float]], list[int], dict[int, int]]:
    count = int(lines[0].split()[0])
    vertices: list[tuple[float, float, float]] = []
    node_tags: list[int] = []
    tag_to_idx: dict[int, int] = {}
    for line in lines[1 : 1 + count]:
        parts = line.split()
        if len(parts) < 4:
            continue
        ntag = int(parts[0])
        tag_to_idx[ntag] = len(vertices)
        node_tags.append(ntag)
        vertices.append((float(parts[1]), float(parts[2]), float(parts[3])))
    return vertices, node_tags, tag_to_idx


def _parse_gmsh_v2_elements(
    lines: list[str],
    tag_to_idx: dict[int, int],
) -> tuple[dict[str, list[tuple[int, ...]]], dict[str, list[int]]]:
    groups: dict[str, list[tuple[int, ...]]] = {
        "edges": [],
        "triangles": [],
        "quads": [],
        "tetrahedra": [],
    }
    group_tags: dict[str, list[int]] = {
        "edges": [],
        "triangles": [],
        "quads": [],
        "tetrahedra": [],
    }
    if not lines:
        return groups, group_tags
    count = int(lines[0].split()[0])
    for line in lines[1 : 1 + count]:
        parts = [int(p) for p in line.split()]
        if len(parts) < 3:
            continue
        elem_type = parts[1]
        num_tags = parts[2]
        info = _GMSH_ELEM_INFO.get(elem_type)
        if info is None or info[2] not in groups:
            continue
        n_nodes, _, key = info
        tag_start = 3
        phys_tag = parts[tag_start] if num_tags >= 1 and len(parts) > tag_start else 0
        node_start = tag_start + num_tags
        raw_nodes = parts[node_start : node_start + n_nodes]
        if len(raw_nodes) != n_nodes:
            continue
        conn = tuple(tag_to_idx[nt] for nt in raw_nodes)
        groups[key].append(conn)
        group_tags[key].append(phys_tag)
    return groups, group_tags


def _parse_gmsh_v4_entities(lines: list[str]) -> dict[tuple[int, int], int]:
    """Return mapping `(dim, entity_tag) -> primary_physical_tag`."""
    mapping: dict[tuple[int, int], int] = {}
    if not lines:
        return mapping
    counts = [int(x) for x in lines[0].split()[:4]]
    while len(counts) < 4:
        counts.append(0)
    idx = 1
    for dim, n_ent in enumerate(counts):
        for _ in range(n_ent):
            if idx >= len(lines):
                break
            parts = lines[idx].split()
            idx += 1
            if not parts:
                continue
            ent_tag = int(parts[0])
            phys_count_pos = 4 if dim == 0 else 7
            if len(parts) > phys_count_pos:
                n_phys = int(parts[phys_count_pos])
                if n_phys > 0 and len(parts) > phys_count_pos + 1:
                    mapping[(dim, ent_tag)] = int(parts[phys_count_pos + 1])
    return mapping


def _parse_gmsh_v4_nodes(
    lines: list[str],
) -> tuple[list[tuple[float, float, float]], list[int], dict[int, int]]:
    vertices: list[tuple[float, float, float]] = []
    node_tags: list[int] = []
    tag_to_idx: dict[int, int] = {}
    if not lines:
        return vertices, node_tags, tag_to_idx
    header = lines[0].split()
    num_blocks = int(header[0])
    idx = 1
    for _ in range(num_blocks):
        bhead = lines[idx].split()
        idx += 1
        parametric = int(bhead[2])
        n_in_block = int(bhead[3])
        block_tags: list[int] = []
        for _ in range(n_in_block):
            block_tags.append(int(lines[idx].split()[0]))
            idx += 1
        for ntag in block_tags:
            coords = lines[idx].split()
            idx += 1
            tag_to_idx[ntag] = len(vertices)
            node_tags.append(ntag)
            vertices.append((float(coords[0]), float(coords[1]), float(coords[2])))
            if parametric:
                # Parametric coordinates follow x, y, z on the same line in Gmsh v4.1.
                pass
    return vertices, node_tags, tag_to_idx


def _parse_gmsh_v4_elements(
    lines: list[str],
    tag_to_idx: dict[int, int],
    entity_phys: dict[tuple[int, int], int],
) -> tuple[dict[str, list[tuple[int, ...]]], dict[str, list[int]]]:
    groups: dict[str, list[tuple[int, ...]]] = {
        "edges": [],
        "triangles": [],
        "quads": [],
        "tetrahedra": [],
    }
    group_tags: dict[str, list[int]] = {
        "edges": [],
        "triangles": [],
        "quads": [],
        "tetrahedra": [],
    }
    if not lines:
        return groups, group_tags
    header = lines[0].split()
    num_blocks = int(header[0])
    idx = 1
    for _ in range(num_blocks):
        bhead = lines[idx].split()
        idx += 1
        dim = int(bhead[0])
        ent_tag = int(bhead[1])
        elem_type = int(bhead[2])
        n_in_block = int(bhead[3])
        info = _GMSH_ELEM_INFO.get(elem_type)
        phys_tag = entity_phys.get((dim, ent_tag), ent_tag)
        for _ in range(n_in_block):
            parts = [int(p) for p in lines[idx].split()]
            idx += 1
            if info is None or info[2] not in groups:
                continue
            n_nodes, _, key = info
            raw_nodes = parts[1 : 1 + n_nodes]
            if len(raw_nodes) != n_nodes:
                continue
            conn = tuple(tag_to_idx[nt] for nt in raw_nodes)
            groups[key].append(conn)
            group_tags[key].append(phys_tag)
    return groups, group_tags


def import_gmsh_msh(path: str | Path) -> dict[str, Any]:
    """Read an ASCII Gmsh `.msh` file (v2.2 or v4.1) into a structured mesh dictionary.

    The returned dict exposes `vertices` (3D), `nodes_2d` (compatible with `DelaunayMesh2D`),
    `edges`, `triangles`, `quads`, `tetrahedra`, `physical_tags`, and per-element physical tags.
    """
    text = Path(path).read_text(encoding="utf-8")
    sections = _read_gmsh_sections(text)
    if "MeshFormat" not in sections or not sections["MeshFormat"]:
        raise ValueError(f"missing $MeshFormat section in {path}")
    fmt_parts = sections["MeshFormat"][0].split()
    version = fmt_parts[0]
    file_type = int(fmt_parts[1]) if len(fmt_parts) > 1 else 0
    if file_type != 0:
        raise ValueError(f"only ASCII Gmsh .msh files are supported (got file_type={file_type})")
    if not (version.startswith("2.") or version.startswith("4.")):
        raise ValueError(f"unsupported Gmsh .msh version {version!r}; expected 2.2 or 4.1")

    phys_names = _parse_gmsh_physical_names(sections.get("PhysicalNames", []))
    if "Nodes" not in sections:
        raise ValueError(f"missing $Nodes section in {path}")
    if "Elements" not in sections:
        raise ValueError(f"missing $Elements section in {path}")

    if version.startswith("2."):
        vertices, node_tags, tag_to_idx = _parse_gmsh_v2_nodes(sections["Nodes"])
        groups, group_tags = _parse_gmsh_v2_elements(sections["Elements"], tag_to_idx)
    else:
        entity_phys = _parse_gmsh_v4_entities(sections.get("Entities", []))
        vertices, node_tags, tag_to_idx = _parse_gmsh_v4_nodes(sections["Nodes"])
        groups, group_tags = _parse_gmsh_v4_elements(sections["Elements"], tag_to_idx, entity_phys)

    physical_tags: dict[str, dict[str, Any]] = {}
    for (dim, tag), name in sorted(phys_names.items()):
        physical_tags[name] = {"dim": dim, "tag": tag, "count": 0}
    for key, dim in (("edges", 1), ("triangles", 2), ("quads", 2), ("tetrahedra", 3)):
        for ptag in group_tags[key]:
            if ptag == 0:
                continue
            pname = phys_names.get((dim, ptag))
            if pname is None:
                pname = f"dim{dim}_tag{ptag}"
                phys_names[(dim, ptag)] = pname
                physical_tags[pname] = {"dim": dim, "tag": ptag, "count": 0}
            physical_tags[pname]["count"] += 1

    return {
        "version": version,
        "vertices": vertices,
        "nodes_2d": [(x, y) for x, y, _ in vertices],
        "edges": groups["edges"],
        "triangles": groups["triangles"],
        "quads": groups["quads"],
        "tetrahedra": groups["tetrahedra"],
        "node_tags": node_tags,
        "physical_tags": physical_tags,
        "edge_physical_tags": group_tags["edges"],
        "triangle_physical_tags": group_tags["triangles"],
        "quad_physical_tags": group_tags["quads"],
        "tetrahedron_physical_tags": group_tags["tetrahedra"],
    }


def to_delaunay_mesh_2d(mesh: Mapping[str, Any]) -> Any:
    """Convert a structured mesh dict returned by `import_gmsh_msh` into a `DelaunayMesh2D`."""
    from simulation.solvers.fem2d import DelaunayMesh2D

    raw_nodes = mesh.get("nodes_2d") or mesh.get("vertices") or mesh.get("nodes") or []
    nodes_2d = [(float(p[0]), float(p[1])) for p in raw_nodes]
    triangles = [(int(a), int(b), int(c)) for a, b, c in mesh.get("triangles", [])]
    return DelaunayMesh2D(nodes_2d, triangles)


def _prepare_mesh_for_gmsh(mesh: Any) -> dict[str, Any]:
    """Prepare a `DelaunayMesh2D` or mesh dictionary for Gmsh export."""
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
        # Infer boundary edges for DelaunayMesh2D-like triangular meshes when none are supplied.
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
        # Gmsh v4.1 ASCII with explicit $Entities so physical tags round-trip cleanly.
        entity_blocks: dict[tuple[int, int, int], list[tuple[int, ...]]] = {}
        ent_phys_by_dim: dict[int, dict[int, int]] = {0: {}, 1: {}, 2: {}, 3: {}}
        for _, dim, gmsh_type, elems, ptags in elem_buckets:
            for conn, ptag in zip(elems, ptags):
                ent_id = ptag if ptag > 0 else 1
                entity_blocks.setdefault((dim, ent_id, gmsh_type), []).append(conn)
                ent_phys_by_dim[dim][ent_id] = ent_id

        max_dim = 3 if data["tetrahedra"] else (2 if (data["triangles"] or data["quads"]) else 1)
        # Ensure the node-hosting entity exists in $Entities.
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


# =============================================================================
# 2. ParaView / VTK XML UnstructuredGrid (.vtu) and legacy ASCII (.vtk)
# =============================================================================


def _encode_vtk_array(values: Sequence[Any]) -> tuple[int, str]:
    """Return `(num_components, ascii_payload)` for scalar or vector/tuple field values."""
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

    ET.indent(root, space="  ")
    xml_bytes = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(xml_bytes + b"\n")
    return target


def _decode_vtk_values(raw_nums: list[float], ncomp: int) -> list[Any]:
    if ncomp <= 1:
        return raw_nums
    return [tuple(raw_nums[i : i + ncomp]) for i in range(0, len(raw_nums), ncomp)]


def import_vtu_mesh(path: str | Path) -> dict[str, Any]:
    """Read a VTK XML UnstructuredGrid (`.vtu`) file into a Python dictionary."""
    tree = ET.parse(Path(path))
    root = tree.getroot()
    if root.tag != "VTKFile" or root.attrib.get("type") != "UnstructuredGrid":
        raise ValueError(f"expected VTKFile type='UnstructuredGrid' in {path}")
    piece = root.find("./UnstructuredGrid/Piece")
    if piece is None:
        raise ValueError(f"missing UnstructuredGrid/Piece in {path}")

    pts_da = piece.find("./Points/DataArray")
    vertices: list[tuple[float, float, float]] = []
    if pts_da is not None and (pts_da.text or "").strip():
        nums = [float(x) for x in pts_da.text.split()]
        vertices = [(nums[i], nums[i + 1], nums[i + 2]) for i in range(0, len(nums), 3)]

    cells: list[list[int]] = []
    cell_types: list[int] = []
    cells_el = piece.find("./Cells")
    if cells_el is not None:
        arrays = {da.attrib.get("Name", ""): da for da in cells_el.findall("./DataArray")}
        conn = (
            [int(x) for x in (arrays["connectivity"].text or "").split()]
            if "connectivity" in arrays
            else []
        )
        offsets = (
            [int(x) for x in (arrays["offsets"].text or "").split()] if "offsets" in arrays else []
        )
        if "types" in arrays:
            cell_types = [int(x) for x in (arrays["types"].text or "").split()]
        prev = 0
        for off in offsets:
            cells.append(conn[prev:off])
            prev = off

    def _read_data_section(tag: str) -> dict[str, list[Any]]:
        out: dict[str, list[Any]] = {}
        sec = piece.find(f"./{tag}")
        if sec is None:
            return out
        for da in sec.findall("./DataArray"):
            name = da.attrib.get("Name", "")
            ncomp = int(da.attrib.get("NumberOfComponents", "1"))
            nums = [float(x) for x in (da.text or "").split()]
            out[name] = _decode_vtk_values(nums, ncomp)
        return out

    return {
        "dataset": "UNSTRUCTURED_GRID",
        "title": Path(path).name,
        "vertices": vertices,
        "cells": cells,
        "cell_types": cell_types,
        "point_data": _read_data_section("PointData"),
        "cell_data": _read_data_section("CellData"),
    }


def _consume_floats(tokens: list[str], pos: int, count: int) -> tuple[list[float], int]:
    end = pos + count
    if end > len(tokens):
        raise ValueError(f"unexpected end of VTK data: expected {count} values")
    return [float(t) for t in tokens[pos:end]], end


def _parse_vtk_attributes(
    tokens: list[str], pos: int, n_items: int
) -> tuple[dict[str, list[Any]], int]:
    """Parse VTK legacy SCALARS, VECTORS, and FIELD blocks after POINT_DATA or CELL_DATA."""
    data: dict[str, list[Any]] = {}
    stop_keywords = {"POINT_DATA", "CELL_DATA", "POINTS", "CELLS", "CELL_TYPES", "POLYGONS"}
    total = len(tokens)
    while pos < total:
        kw = tokens[pos]
        if kw in stop_keywords:
            break
        if kw == "SCALARS":
            name = tokens[pos + 1]
            # Format: SCALARS name type [numComp] [LOOKUP_TABLE tableName]
            pos += 3
            ncomp = 1
            if pos < total and tokens[pos].isdigit():
                ncomp = int(tokens[pos])
                pos += 1
            if pos < total and tokens[pos] == "LOOKUP_TABLE":
                pos += 2
            vals, pos = _consume_floats(tokens, pos, n_items * ncomp)
            data[name] = _decode_vtk_values(vals, ncomp)
        elif kw == "VECTORS":
            name = tokens[pos + 1]
            pos += 3
            vals, pos = _consume_floats(tokens, pos, n_items * 3)
            data[name] = _decode_vtk_values(vals, 3)
        elif kw == "FIELD":
            # FIELD FieldData numArrays
            num_arrays = int(tokens[pos + 2])
            pos += 3
            for _ in range(num_arrays):
                aname = tokens[pos]
                ncomp = int(tokens[pos + 1])
                ntuples = int(tokens[pos + 2])
                pos += 4  # skip dataType token
                vals, pos = _consume_floats(tokens, pos, ncomp * ntuples)
                data[aname] = _decode_vtk_values(vals, ncomp)
        elif kw == "LOOKUP_TABLE":
            # Skip standalone lookup table definition if present.
            n_entries = int(tokens[pos + 2])
            pos += 3 + 4 * n_entries
        else:
            pos += 1
    return data, pos


def import_vtk_ascii(path: str | Path) -> dict[str, Any]:
    """Read legacy ASCII `.vtk` (`UNSTRUCTURED_GRID`, `POLYDATA`, `STRUCTURED_POINTS`) or `.vtu`.

    Compatible with OpenFOAM `foamToVTK`, FEniCSx legacy `.vtk`, and ParaView `.vtu` exports.
    """
    text = Path(path).read_text(encoding="utf-8")
    stripped = text.lstrip()
    if stripped.startswith("<?xml") or stripped.startswith("<VTKFile"):
        return import_vtu_mesh(path)

    lines = text.splitlines()
    if len(lines) < 4 or not lines[0].lstrip().startswith("# vtk DataFile"):
        raise ValueError(f"not a legacy ASCII VTK file: {path}")
    title = lines[1].strip()
    fmt = lines[2].strip().upper()
    if fmt != "ASCII":
        raise ValueError(f"only ASCII VTK files are supported (got {fmt!r})")

    tokens = "\n".join(lines[3:]).split()
    pos = 0
    total = len(tokens)
    dataset = ""
    vertices: list[tuple[float, float, float]] = []
    cells: list[list[int]] = []
    cell_types: list[int] = []
    point_data: dict[str, list[Any]] = {}
    cell_data: dict[str, list[Any]] = {}
    dimensions: tuple[int, int, int] | None = None
    origin: tuple[float, float, float] | None = None
    spacing: tuple[float, float, float] | None = None

    while pos < total:
        kw = tokens[pos]
        if kw == "DATASET":
            dataset = tokens[pos + 1].upper()
            pos += 2
        elif kw == "DIMENSIONS":
            dimensions = (int(tokens[pos + 1]), int(tokens[pos + 2]), int(tokens[pos + 3]))
            pos += 4
        elif kw == "ORIGIN":
            origin = (float(tokens[pos + 1]), float(tokens[pos + 2]), float(tokens[pos + 3]))
            pos += 4
        elif kw == "SPACING":
            spacing = (float(tokens[pos + 1]), float(tokens[pos + 2]), float(tokens[pos + 3]))
            pos += 4
        elif kw == "POINTS":
            n_pts = int(tokens[pos + 1])
            pos += 3
            coords, pos = _consume_floats(tokens, pos, n_pts * 3)
            vertices = [(coords[i], coords[i + 1], coords[i + 2]) for i in range(0, len(coords), 3)]
        elif kw == "CELLS":
            n_cells = int(tokens[pos + 1])
            pos += 3
            for _ in range(n_cells):
                k = int(tokens[pos])
                pos += 1
                cells.append([int(tokens[pos + j]) for j in range(k)])
                pos += k
        elif kw == "CELL_TYPES":
            n_ct = int(tokens[pos + 1])
            pos += 2
            cell_types = [int(tokens[pos + j]) for j in range(n_ct)]
            pos += n_ct
        elif kw == "POLYGONS":
            n_poly = int(tokens[pos + 1])
            pos += 3
            for _ in range(n_poly):
                k = int(tokens[pos])
                pos += 1
                cells.append([int(tokens[pos + j]) for j in range(k)])
                cell_types.append(VTK_TRIANGLE if k == 3 else (VTK_QUAD if k == 4 else 7))
                pos += k
        elif kw == "POINT_DATA":
            n_pd = int(tokens[pos + 1])
            pos += 2
            parsed, pos = _parse_vtk_attributes(tokens, pos, n_pd)
            point_data.update(parsed)
        elif kw == "CELL_DATA":
            n_cd = int(tokens[pos + 1])
            pos += 2
            parsed, pos = _parse_vtk_attributes(tokens, pos, n_cd)
            cell_data.update(parsed)
        else:
            pos += 1

    if dataset == "STRUCTURED_POINTS" and dimensions is not None:
        nx, ny, nz = dimensions
        ox, oy, oz = origin or (0.0, 0.0, 0.0)
        sx, sy, sz = spacing or (1.0, 1.0, 1.0)
        if not vertices and nx * ny * nz <= 100_000:
            vertices = [
                (ox + i * sx, oy + j * sy, oz + k * sz)
                for k in range(nz)
                for j in range(ny)
                for i in range(nx)
            ]

    out: dict[str, Any] = {
        "dataset": dataset,
        "title": title,
        "vertices": vertices,
        "cells": cells,
        "cell_types": cell_types,
        "point_data": point_data,
        "cell_data": cell_data,
    }
    if dimensions is not None:
        out["dimensions"] = dimensions
        out["origin"] = origin or (0.0, 0.0, 0.0)
        out["spacing"] = spacing or (1.0, 1.0, 1.0)
    return out


# =============================================================================
# 3. OpenFOAM ASCII case and field interop
# =============================================================================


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


def _extract_fluid_config(fluid_config_or_scene: Any) -> dict[str, Any]:
    """Extract normalized OpenFOAM case parameters from a dict, solver, Scene, or `.scene`."""
    solver_obj = None
    if isinstance(fluid_config_or_scene, Mapping):
        cfg = dict(fluid_config_or_scene)
        boundary = str(cfg.get("boundary", "cavity")).strip().lower()
        if boundary == "auto":
            boundary = (
                "cavity"
                if abs(float(cfg.get("lid_velocity", cfg.get("lid_speed", 1.0)))) > 0
                else "periodic"
            )
        lx = float(cfg.get("Lx", cfg.get("lx", cfg.get("length", 1.0))))
        ly = float(cfg.get("Ly", cfg.get("ly", lx)))
        lz = float(cfg.get("Lz", cfg.get("lz", 0.1 * min(lx, ly))))
        return {
            "nx": int(cfg.get("nx", 20)),
            "ny": int(cfg.get("ny", 20)),
            "nz": int(cfg.get("nz", 1)),
            "Lx": lx,
            "Ly": ly,
            "Lz": lz,
            "nu": float(cfg.get("nu", cfg.get("viscosity", 0.01))),
            "rho": float(cfg.get("rho", cfg.get("density", 1.0))),
            "lid_velocity": float(cfg.get("lid_velocity", cfg.get("lid_speed", 1.0))),
            "boundary": boundary,
            "end_time": float(cfg.get("end_time", cfg.get("stop_time", 0.5))),
            "dt": float(cfg.get("dt", cfg.get("step", 0.005))),
            "write_interval": int(cfg.get("write_interval", 20)),
            "application": str(cfg.get("application", "icoFoam")),
            "u_internal": cfg.get("u_internal"),
            "p_internal": cfg.get("p_internal"),
        }

    # Path or raw `.scene` text
    if isinstance(fluid_config_or_scene, (str, Path)):
        p = Path(fluid_config_or_scene)
        src = p.read_text(encoding="utf-8") if p.exists() else str(fluid_config_or_scene)
        return _parse_fluid_from_scene_source(src)

    # Adapter (`_FluidBoxAdapter`) or `FluidProjection2D` or `Scene`
    if hasattr(fluid_config_or_scene, "_general_solvers"):
        gs_map = getattr(fluid_config_or_scene, "_general_solvers") or {}
        for gs in gs_map.values():
            if getattr(gs, "kind", "") == "fluid_box":
                solver_obj = gs.solver
                break
        if solver_obj is None:
            raise ValueError("scene contains no fluid_box solver")
    elif (
        hasattr(fluid_config_or_scene, "solver")
        and getattr(fluid_config_or_scene, "kind", "") == "fluid_box"
    ):
        solver_obj = fluid_config_or_scene.solver
    elif hasattr(fluid_config_or_scene, "nx") and hasattr(fluid_config_or_scene, "nu"):
        solver_obj = fluid_config_or_scene
    else:
        raise TypeError("expected fluid config dict, FluidProjection2D, Scene, or .scene source")

    lx = float(getattr(solver_obj, "Lx", 1.0))
    ly = float(getattr(solver_obj, "Ly", lx))
    return {
        "nx": int(solver_obj.nx),
        "ny": int(solver_obj.ny),
        "nz": 1,
        "Lx": lx,
        "Ly": ly,
        "Lz": 0.1 * min(lx, ly),
        "nu": float(solver_obj.nu),
        "rho": float(getattr(solver_obj, "rho", 1.0)),
        "lid_velocity": float(getattr(solver_obj, "lid_velocity", 1.0)),
        "boundary": str(getattr(solver_obj, "boundary", "cavity")).lower(),
        "end_time": float(getattr(solver_obj, "t", 0.0) or 0.5),
        "dt": 0.005,
        "write_interval": 20,
        "application": "icoFoam",
        "u_internal": None,
        "p_internal": None,
    }


def _parse_fluid_from_scene_source(source: str) -> dict[str, Any]:
    nx = 20
    ny = 20
    length = 1.0
    nu = 0.01
    lid_speed = 1.0
    boundary = "cavity"
    dt = 0.005
    end_time = 1.0
    in_fluid = False
    for raw in source.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("step "):
            m = re.search(r"step\s+([0-9.eE+-]+)", line)
            if m:
                dt = float(m.group(1))
        elif line.startswith("stop at "):
            m = re.search(r"stop\s+at\s+([0-9.eE+-]+)", line)
            if m:
                end_time = float(m.group(1))
        elif line.startswith("fluid_box "):
            in_fluid = True
        elif in_fluid:
            parts = line.split()
            if len(parts) < 2:
                in_fluid = False
                continue
            key, val = parts[0], parts[1]
            if key == "nx":
                nx = int(float(val))
            elif key == "ny":
                ny = int(float(val))
            elif key == "viscosity":
                nu = float(val)
            elif key == "lid_speed":
                lid_speed = float(val)
            elif key == "length":
                length = float(val)
            elif key == "boundary":
                boundary = val.strip('"').lower()
            else:
                in_fluid = False
    if boundary == "auto":
        boundary = "cavity" if abs(lid_speed) > 0 else "periodic"
    return {
        "nx": nx,
        "ny": ny,
        "nz": 1,
        "Lx": length,
        "Ly": length,
        "Lz": 0.1 * length,
        "nu": nu,
        "rho": 1.0,
        "lid_velocity": lid_speed,
        "boundary": boundary,
        "end_time": end_time,
        "dt": dt,
        "write_interval": max(1, int(round(end_time / max(dt * 10.0, 1e-12)))),
        "application": "icoFoam",
        "u_internal": None,
        "p_internal": None,
    }


def _build_openfoam_polymesh(
    nx: int,
    ny: int,
    nz: int,
    lx: float,
    ly: float,
    lz: float,
    boundary: str,
) -> tuple[dict[str, str], dict[str, int]]:
    """Build ASCII OpenFOAM `constant/polyMesh/` files for a structured hex grid."""
    if nx < 1 or ny < 1 or nz < 1:
        raise ValueError(f"OpenFOAM mesh dimensions must be positive, got ({nx}, {ny}, {nz})")

    def _pt(i: int, j: int, k: int) -> int:
        return (k * (ny + 1) + j) * (nx + 1) + i

    def _cell(i: int, j: int, k: int) -> int:
        return (k * ny + j) * nx + i

    dx = lx / nx
    dy = ly / ny
    dz = lz / nz

    points: list[tuple[float, float, float]] = [
        (i * dx, j * dy, k * dz)
        for k in range(nz + 1)
        for j in range(ny + 1)
        for i in range(nx + 1)
    ]

    internal_faces: list[tuple[tuple[int, int, int, int], int, int]] = []
    # Iteration order (k, j, i) with neighbor offsets (+1, +nx, +nx*ny) yields ascending (owner, neighbour).
    for k in range(nz):
        for j in range(ny):
            for i in range(nx):
                own = _cell(i, j, k)
                if i + 1 < nx:
                    # Normal points in +x: (+y) x (+z) = +x
                    face = (
                        _pt(i + 1, j, k),
                        _pt(i + 1, j + 1, k),
                        _pt(i + 1, j + 1, k + 1),
                        _pt(i + 1, j, k + 1),
                    )
                    internal_faces.append((face, own, _cell(i + 1, j, k)))
                if j + 1 < ny:
                    # Normal points in +y: (+z) x (+x) = +y
                    face = (
                        _pt(i, j + 1, k),
                        _pt(i, j + 1, k + 1),
                        _pt(i + 1, j + 1, k + 1),
                        _pt(i + 1, j + 1, k),
                    )
                    internal_faces.append((face, own, _cell(i, j + 1, k)))
                if k + 1 < nz:
                    # Normal points in +z: (+x) x (+y) = +z
                    face = (
                        _pt(i, j, k + 1),
                        _pt(i + 1, j, k + 1),
                        _pt(i + 1, j + 1, k + 1),
                        _pt(i, j + 1, k + 1),
                    )
                    internal_faces.append((face, own, _cell(i, j, k + 1)))

    # Collect exterior boundary faces by geometric side with outward-pointing normals.
    top_faces: list[tuple[tuple[int, int, int, int], int]] = []
    bottom_faces: list[tuple[tuple[int, int, int, int], int]] = []
    left_faces: list[tuple[tuple[int, int, int, int], int]] = []
    right_faces: list[tuple[tuple[int, int, int, int], int]] = []
    back_faces: list[tuple[tuple[int, int, int, int], int]] = []
    front_faces: list[tuple[tuple[int, int, int, int], int]] = []

    for k in range(nz):
        for i in range(nx):
            # top (j = ny - 1): +z x +x = +y
            top_faces.append(
                (
                    (_pt(i, ny, k), _pt(i, ny, k + 1), _pt(i + 1, ny, k + 1), _pt(i + 1, ny, k)),
                    _cell(i, ny - 1, k),
                )
            )
            # bottom (j = 0): +x x +z = -y
            bottom_faces.append(
                (
                    (_pt(i, 0, k), _pt(i + 1, 0, k), _pt(i + 1, 0, k + 1), _pt(i, 0, k + 1)),
                    _cell(i, 0, k),
                )
            )
    for k in range(nz):
        for j in range(ny):
            # left (i = 0): +z x +y = -x
            left_faces.append(
                (
                    (_pt(0, j, k), _pt(0, j, k + 1), _pt(0, j + 1, k + 1), _pt(0, j + 1, k)),
                    _cell(0, j, k),
                )
            )
            # right (i = nx - 1): +y x +z = +x
            right_faces.append(
                (
                    (_pt(nx, j, k), _pt(nx, j + 1, k), _pt(nx, j + 1, k + 1), _pt(nx, j, k + 1)),
                    _cell(nx - 1, j, k),
                )
            )
    for j in range(ny):
        for i in range(nx):
            # back (k = 0): +y x +x = -z
            back_faces.append(
                (
                    (_pt(i, j, 0), _pt(i, j + 1, 0), _pt(i + 1, j + 1, 0), _pt(i + 1, j, 0)),
                    _cell(i, j, 0),
                )
            )
            # front (k = nz - 1): +x x +y = +z
            front_faces.append(
                (
                    (_pt(i, j, nz), _pt(i + 1, j, nz), _pt(i + 1, j + 1, nz), _pt(i, j + 1, nz)),
                    _cell(i, j, nz - 1),
                )
            )

    if boundary == "channel":
        patch_defs: list[tuple[str, str, str | None, list[tuple[tuple[int, int, int, int], int]]]] = [
            ("inlet", "patch", None, left_faces),
            ("outlet", "patch", None, right_faces),
            ("fixedWalls", "wall", None, top_faces + bottom_faces),
            ("frontAndBack", "empty", None, back_faces + front_faces),
        ]
    elif boundary == "periodic":
        patch_defs = [
            ("left", "cyclic", "right", left_faces),
            ("right", "cyclic", "left", right_faces),
            ("bottom", "cyclic", "top", bottom_faces),
            ("top", "cyclic", "bottom", top_faces),
            ("frontAndBack", "empty", None, back_faces + front_faces),
        ]
    else:
        patch_defs = [
            ("movingWall", "wall", None, top_faces),
            ("fixedWalls", "wall", None, left_faces + right_faces + bottom_faces),
            ("frontAndBack", "empty", None, back_faces + front_faces),
        ]

    all_faces: list[tuple[int, int, int, int]] = [f for f, _, _ in internal_faces]
    owners: list[int] = [own for _, own, _ in internal_faces]
    neighbours: list[int] = [nbr for _, _, nbr in internal_faces]

    boundary_entries: list[str] = []
    for pname, ptype, nbr_patch, pfaces in patch_defs:
        start_face = len(all_faces)
        n_faces = len(pfaces)
        for face, own in pfaces:
            all_faces.append(face)
            owners.append(own)
        extra = ""
        if ptype == "wall":
            extra = "        inGroups        List<word> 1(wall);\n"
        elif ptype == "empty":
            extra = "        inGroups        List<word> 1(empty);\n"
        elif ptype == "cyclic" and nbr_patch is not None:
            extra = (
                "        inGroups        List<word> 1(cyclic);\n"
                f"        neighbourPatch  {nbr_patch};\n"
            )
        boundary_entries.append(
            f"    {pname}\n"
            "    {\n"
            f"        type            {ptype};\n"
            f"{extra}"
            f"        nFaces          {n_faces};\n"
            f"        startFace       {start_face};\n"
            "    }"
        )

    n_points = len(points)
    n_cells = nx * ny * nz
    n_faces_total = len(all_faces)
    n_internal = len(internal_faces)
    note_line = (
        f'    note            "nPoints:{n_points} nCells:{n_cells} '
        f'nFaces:{n_faces_total} nInternalFaces:{n_internal}";\n'
    )

    def _header_with_note(cls: str, obj: str) -> str:
        hdr = _foam_header(cls, obj, "constant/polyMesh")
        return hdr.replace("    object      ", f"{note_line}    object      ", 1)

    pts_body = "\n".join(f"({_fmt_float(x)} {_fmt_float(y)} {_fmt_float(z)})" for x, y, z in points)
    points_txt = (
        _foam_header("vectorField", "points", "constant/polyMesh")
        + f"{n_points}\n(\n{pts_body}\n)\n\n"
        + "// ************************************************************************* //\n"
    )

    faces_body = "\n".join(f"4({a} {b} {c} {d})" for a, b, c, d in all_faces)
    faces_txt = (
        _foam_header("faceList", "faces", "constant/polyMesh")
        + f"{n_faces_total}\n(\n{faces_body}\n)\n\n"
        + "// ************************************************************************* //\n"
    )

    owner_body = "\n".join(str(o) for o in owners)
    owner_txt = (
        _header_with_note("labelList", "owner")
        + f"{len(owners)}\n(\n{owner_body}\n)\n\n"
        + "// ************************************************************************* //\n"
    )

    nbr_body = "\n".join(str(n) for n in neighbours)
    neighbour_txt = (
        _header_with_note("labelList", "neighbour")
        + f"{len(neighbours)}\n(\n{nbr_body}\n)\n\n"
        + "// ************************************************************************* //\n"
    )

    boundary_txt = (
        _foam_header("polyBoundaryMesh", "boundary", "constant/polyMesh")
        + f"{len(patch_defs)}\n(\n"
        + "\n".join(boundary_entries)
        + "\n)\n\n"
        + "// ************************************************************************* //\n"
    )

    poly_files = {
        "constant/polyMesh/points": points_txt,
        "constant/polyMesh/faces": faces_txt,
        "constant/polyMesh/owner": owner_txt,
        "constant/polyMesh/neighbour": neighbour_txt,
        "constant/polyMesh/boundary": boundary_txt,
    }
    stats = {
        "n_points": n_points,
        "n_cells": n_cells,
        "n_faces": n_faces_total,
        "n_internal_faces": n_internal,
    }
    return poly_files, stats


def export_openfoam_case(fluid_config_or_scene: Any, out_dir: str | Path) -> dict[str, Any]:
    """Write an OpenFOAM ASCII case with ParaView-ready `constant/polyMesh/` and `case.foam`."""
    cfg = _extract_fluid_config(fluid_config_or_scene)
    nx, ny, nz = cfg["nx"], cfg["ny"], cfg["nz"]
    lx, ly, lz = cfg["Lx"], cfg["Ly"], cfg["Lz"]
    nu = cfg["nu"]
    u_lid = cfg["lid_velocity"]
    boundary = cfg["boundary"]

    root = Path(out_dir)
    for sub in ("system", "constant/polyMesh", "0"):
        (root / sub).mkdir(parents=True, exist_ok=True)

    # Vertices for hex block [0, Lx] x [0, Ly] x [0, Lz].
    verts_txt = (
        f"    (0 0 0)\n"
        f"    ({_fmt_float(lx)} 0 0)\n"
        f"    ({_fmt_float(lx)} {_fmt_float(ly)} 0)\n"
        f"    (0 {_fmt_float(ly)} 0)\n"
        f"    (0 0 {_fmt_float(lz)})\n"
        f"    ({_fmt_float(lx)} 0 {_fmt_float(lz)})\n"
        f"    ({_fmt_float(lx)} {_fmt_float(ly)} {_fmt_float(lz)})\n"
        f"    (0 {_fmt_float(ly)} {_fmt_float(lz)})\n"
    )

    if boundary == "channel":
        bm_boundary = (
            "    inlet\n    {\n        type patch;\n        faces\n        (\n"
            "            (0 4 7 3)\n        );\n    }\n"
            "    outlet\n    {\n        type patch;\n        faces\n        (\n"
            "            (2 6 5 1)\n        );\n    }\n"
            "    fixedWalls\n    {\n        type wall;\n        faces\n        (\n"
            "            (3 7 6 2)\n            (1 5 4 0)\n        );\n    }\n"
            "    frontAndBack\n    {\n        type empty;\n        faces\n        (\n"
            "            (0 3 2 1)\n            (4 5 6 7)\n        );\n    }\n"
        )
        u_bc = (
            f"    inlet\n    {{\n        type            fixedValue;\n"
            f"        value           uniform ({_fmt_float(u_lid)} 0 0);\n    }}\n"
            "    outlet\n    {\n        type            zeroGradient;\n    }\n"
            "    fixedWalls\n    {\n        type            noSlip;\n    }\n"
            "    frontAndBack\n    {\n        type            empty;\n    }\n"
        )
        p_bc = (
            "    inlet\n    {\n        type            zeroGradient;\n    }\n"
            "    outlet\n    {\n        type            fixedValue;\n"
            "        value           uniform 0;\n    }\n"
            "    fixedWalls\n    {\n        type            zeroGradient;\n    }\n"
            "    frontAndBack\n    {\n        type            empty;\n    }\n"
        )
    elif boundary == "periodic":
        bm_boundary = (
            "    left\n    {\n        type cyclic;\n        neighbourPatch right;\n"
            "        faces\n        (\n            (0 4 7 3)\n        );\n    }\n"
            "    right\n    {\n        type cyclic;\n        neighbourPatch left;\n"
            "        faces\n        (\n            (2 6 5 1)\n        );\n    }\n"
            "    bottom\n    {\n        type cyclic;\n        neighbourPatch top;\n"
            "        faces\n        (\n            (1 5 4 0)\n        );\n    }\n"
            "    top\n    {\n        type cyclic;\n        neighbourPatch bottom;\n"
            "        faces\n        (\n            (3 7 6 2)\n        );\n    }\n"
            "    frontAndBack\n    {\n        type empty;\n        faces\n        (\n"
            "            (0 3 2 1)\n            (4 5 6 7)\n        );\n    }\n"
        )
        u_bc = (
            "    left\n    {\n        type            cyclic;\n    }\n"
            "    right\n    {\n        type            cyclic;\n    }\n"
            "    bottom\n    {\n        type            cyclic;\n    }\n"
            "    top\n    {\n        type            cyclic;\n    }\n"
            "    frontAndBack\n    {\n        type            empty;\n    }\n"
        )
        p_bc = u_bc
    else:
        bm_boundary = (
            "    movingWall\n    {\n        type wall;\n        faces\n        (\n"
            "            (3 7 6 2)\n        );\n    }\n"
            "    fixedWalls\n    {\n        type wall;\n        faces\n        (\n"
            "            (0 4 7 3)\n            (2 6 5 1)\n            (1 5 4 0)\n        );\n    }\n"
            "    frontAndBack\n    {\n        type empty;\n        faces\n        (\n"
            "            (0 3 2 1)\n            (4 5 6 7)\n        );\n    }\n"
        )
        u_bc = (
            f"    movingWall\n    {{\n        type            fixedValue;\n"
            f"        value           uniform ({_fmt_float(u_lid)} 0 0);\n    }}\n"
            "    fixedWalls\n    {\n        type            noSlip;\n    }\n"
            "    frontAndBack\n    {\n        type            empty;\n    }\n"
        )
        p_bc = (
            "    movingWall\n    {\n        type            zeroGradient;\n    }\n"
            "    fixedWalls\n    {\n        type            zeroGradient;\n    }\n"
            "    frontAndBack\n    {\n        type            empty;\n    }\n"
        )

    block_mesh_dict = (
        _foam_header("dictionary", "blockMeshDict")
        + "scale   1;\n\n"
        + f"vertices\n(\n{verts_txt});\n\n"
        + f"blocks\n(\n    hex (0 1 2 3 4 5 6 7) ({nx} {ny} {nz}) simpleGrading (1 1 1)\n);\n\n"
        + "edges\n(\n);\n\n"
        + f"boundary\n(\n{bm_boundary});\n\n"
        + "mergePatchPairs\n(\n);\n\n"
        + "// ************************************************************************* //\n"
    )

    control_dict = (
        _foam_header("dictionary", "controlDict", "system")
        + f"application     {cfg['application']};\n\n"
        + "startFrom       startTime;\n"
        + "startTime       0;\n"
        + "stopAt          endTime;\n"
        + f"endTime         {_fmt_float(cfg['end_time'])};\n"
        + f"deltaT          {_fmt_float(cfg['dt'])};\n"
        + "writeControl    timeStep;\n"
        + f"writeInterval   {cfg['write_interval']};\n"
        + "purgeWrite      0;\n"
        + "writeFormat     ascii;\n"
        + "writePrecision  12;\n"
        + "writeCompression off;\n"
        + "timeFormat      general;\n"
        + "timePrecision   8;\n"
        + "runTimeModifiable true;\n\n"
        + "// ************************************************************************* //\n"
    )

    fv_schemes = (
        _foam_header("dictionary", "fvSchemes", "system")
        + "ddtSchemes\n{\n    default         Euler;\n}\n\n"
        + "gradSchemes\n{\n    default         Gauss linear;\n}\n\n"
        + "divSchemes\n{\n    default         none;\n"
        + "    div(phi,U)      Gauss linear;\n}\n\n"
        + "laplacianSchemes\n{\n    default         Gauss linear orthogonal;\n}\n\n"
        + "interpolationSchemes\n{\n    default         linear;\n}\n\n"
        + "snGradSchemes\n{\n    default         orthogonal;\n}\n\n"
        + "// ************************************************************************* //\n"
    )

    fv_solution = (
        _foam_header("dictionary", "fvSolution", "system")
        + "solvers\n{\n"
        + "    p\n    {\n        solver          PCG;\n"
        + "        preconditioner  DIC;\n"
        + "        tolerance       1e-06;\n"
        + "        relTol          0.05;\n    }\n\n"
        + "    pFinal\n    {\n        $p;\n        relTol          0;\n    }\n\n"
        + "    U\n    {\n        solver          smoothSolver;\n"
        + "        smoother        symGaussSeidel;\n"
        + "        tolerance       1e-05;\n"
        + "        relTol          0;\n    }\n}\n\n"
        + "PISO\n{\n"
        + "    nCorrectors     2;\n"
        + "    nNonOrthogonalCorrectors 0;\n"
        + "    pRefCell        0;\n"
        + "    pRefValue       0;\n}\n\n"
        + "// ************************************************************************* //\n"
    )

    transport_props = (
        _foam_header("dictionary", "transportProperties", "constant")
        + f"nu              [0 2 -1 0 0 0 0] {_fmt_float(nu)};\n\n"
        + "// ************************************************************************* //\n"
    )

    u_internal = cfg.get("u_internal")
    if u_internal:
        rows = "\n".join(
            f"({_fmt_float(v[0])} {_fmt_float(v[1])} {_fmt_float(v[2])})" for v in u_internal
        )
        u_int_txt = f"nonuniform List<vector>\n{len(u_internal)}\n(\n{rows}\n)\n;\n\n"
    else:
        u_int_txt = "uniform (0 0 0);\n\n"

    p_internal = cfg.get("p_internal")
    if p_internal:
        rows = "\n".join(_fmt_float(v) for v in p_internal)
        p_int_txt = f"nonuniform List<scalar>\n{len(p_internal)}\n(\n{rows}\n)\n;\n\n"
    else:
        p_int_txt = "uniform 0;\n\n"

    u_field = (
        _foam_header("volVectorField", "U", "0")
        + "dimensions      [0 1 -1 0 0 0 0];\n\n"
        + f"internalField   {u_int_txt}"
        + f"boundaryField\n{{\n{u_bc}}}\n\n"
        + "// ************************************************************************* //\n"
    )

    p_field = (
        _foam_header("volScalarField", "p", "0")
        + "dimensions      [0 2 -2 0 0 0 0];\n\n"
        + f"internalField   {p_int_txt}"
        + f"boundaryField\n{{\n{p_bc}}}\n\n"
        + "// ************************************************************************* //\n"
    )

    poly_files, poly_stats = _build_openfoam_polymesh(nx, ny, nz, lx, ly, lz, boundary)

    files_map = {
        "system/blockMeshDict": block_mesh_dict,
        "system/controlDict": control_dict,
        "system/fvSchemes": fv_schemes,
        "system/fvSolution": fv_solution,
        "constant/transportProperties": transport_props,
        **poly_files,
        "0/U": u_field,
        "0/p": p_field,
        "case.foam": "",
    }
    written: list[str] = []
    for rel, content in files_map.items():
        fp = root / rel
        fp.write_text(content, encoding="utf-8")
        written.append(str(fp))

    return {
        "ok": True,
        "out_dir": str(root),
        "files": written,
        "polyMesh": poly_stats,
        "config": {k: v for k, v in cfg.items() if k not in ("u_internal", "p_internal")},
    }


def _strip_foam_comments(text: str) -> str:
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)
    text = re.sub(r"//[^\n]*", "", text)
    return text


def import_openfoam_field(path: str | Path) -> dict[str, Any]:
    """Read an OpenFOAM ASCII `volScalarField` or `volVectorField` into Python lists."""
    raw = Path(path).read_text(encoding="utf-8")
    clean = _strip_foam_comments(raw)

    cls_m = re.search(r"\bclass\s+(\w+)\s*;", clean)
    obj_m = re.search(r'\bobject\s+"?([^";\s]+)"?\s*;', clean)
    dim_m = re.search(r"\bdimensions\s*\[\s*([^\]]+)\s*\]\s*;", clean)

    field_class = cls_m.group(1) if cls_m else ""
    obj_name = obj_m.group(1) if obj_m else Path(path).name
    dimensions = [float(x) for x in dim_m.group(1).split()] if dim_m else []

    if field_class and field_class not in ("volScalarField", "volVectorField"):
        raise ValueError(f"unsupported OpenFOAM field class {field_class!r}")

    # Match uniform vector or scalar.
    uv_m = re.search(
        r"\binternalField\s+uniform\s*\(\s*([0-9.eE+-]+)\s+([0-9.eE+-]+)\s+([0-9.eE+-]+)\s*\)\s*;",
        clean,
    )
    us_m = re.search(r"\binternalField\s+uniform\s+([0-9.eE+-]+)\s*;", clean)
    # Match nonuniform List<scalar|vector> N ( ... ) ;
    nu_m = re.search(
        r"\binternalField\s+nonuniform\s+List<\s*(scalar|vector)\s*>\s+(\d+)\s*\((.*?)\)\s*;",
        clean,
        flags=re.DOTALL,
    )

    if nu_m:
        kind = nu_m.group(1)
        declared_count = int(nu_m.group(2))
        body = nu_m.group(3).strip()
        if kind == "scalar":
            values: list[Any] = [float(x) for x in body.split()]
            if len(values) != declared_count:
                raise ValueError(
                    f"OpenFOAM scalar list count mismatch: declared {declared_count}, parsed {len(values)}"
                )
            eff_class = field_class or "volScalarField"
        else:
            vecs = re.findall(
                r"\(\s*([0-9.eE+-]+)\s+([0-9.eE+-]+)\s+([0-9.eE+-]+)\s*\)",
                body,
            )
            values = [(float(a), float(b), float(c)) for a, b, c in vecs]
            if len(values) != declared_count:
                raise ValueError(
                    f"OpenFOAM vector list count mismatch: declared {declared_count}, parsed {len(values)}"
                )
            eff_class = field_class or "volVectorField"
        return {
            "class": eff_class,
            "object": obj_name,
            "dimensions": dimensions,
            "uniform": False,
            "kind": kind,
            "count": declared_count,
            "value": None,
            "values": values,
        }

    if uv_m:
        vec = (float(uv_m.group(1)), float(uv_m.group(2)), float(uv_m.group(3)))
        return {
            "class": field_class or "volVectorField",
            "object": obj_name,
            "dimensions": dimensions,
            "uniform": True,
            "kind": "vector",
            "count": None,
            "value": vec,
            "values": [vec],
        }

    if us_m:
        val = float(us_m.group(1))
        return {
            "class": field_class or "volScalarField",
            "object": obj_name,
            "dimensions": dimensions,
            "uniform": True,
            "kind": "scalar",
            "count": None,
            "value": val,
            "values": [val],
        }

    raise ValueError(f"could not parse internalField in OpenFOAM file {path}")


# =============================================================================
# 4. MuJoCo MJCF .xml importer and exporter
# =============================================================================


def _parse_floats(text: str | None, default: tuple[float, ...]) -> tuple[float, ...]:
    if not text:
        return default
    parts = text.split()
    return tuple(float(p) for p in parts)


def _safe_ident(name: str, fallback: str = "body") -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_]", "_", name.strip())
    if not cleaned:
        return fallback
    if cleaned[0].isdigit():
        cleaned = f"_{cleaned}"
    return cleaned


def _body_mass_from_mjcf(elem: ET.Element) -> float:
    inertial = elem.find("inertial")
    if inertial is not None and "mass" in inertial.attrib:
        return max(1e-9, float(inertial.attrib["mass"]))
    total = 0.0
    for geom in elem.findall("geom"):
        if "mass" in geom.attrib:
            total += float(geom.attrib["mass"])
        else:
            density = float(geom.attrib.get("density", "1000"))
            gtype = geom.attrib.get("type", "sphere")
            sizes = _parse_floats(geom.attrib.get("size"), (0.05,))
            if gtype == "sphere":
                r = sizes[0]
                total += density * (4.0 / 3.0) * math.pi * (r**3)
            elif gtype == "capsule" and len(sizes) >= 2:
                r, h = sizes[0], 2.0 * sizes[1]
                total += density * (math.pi * r * r * h + (4.0 / 3.0) * math.pi * (r**3))
            elif gtype == "cylinder" and len(sizes) >= 2:
                r, h = sizes[0], 2.0 * sizes[1]
                total += density * math.pi * r * r * h
            elif gtype == "box" and len(sizes) >= 3:
                total += density * 8.0 * sizes[0] * sizes[1] * sizes[2]
    return max(1e-6, total) if total > 0.0 else 1.0


def _link_length_from_mjcf(elem: ET.Element, child_bodies: list[ET.Element]) -> float:
    """Infer rigid link length from geom `fromto`, inertial `pos`, or first child body `pos`."""
    for geom in elem.findall("geom"):
        if "fromto" in geom.attrib:
            vals = _parse_floats(geom.attrib["fromto"], (0.0, 0.0, 0.0, 0.0, 0.0, -1.0))
            if len(vals) >= 6:
                dx, dy, dz = vals[3] - vals[0], vals[4] - vals[1], vals[5] - vals[2]
                ln = math.sqrt(dx * dx + dy * dy + dz * dz)
                if ln > 1e-6:
                    return ln
    inertial = elem.find("inertial")
    if inertial is not None and "pos" in inertial.attrib:
        px, py, pz = _as_vec3(_parse_floats(inertial.attrib["pos"], (0.0, 0.0, 0.0)))
        ln = math.sqrt(px * px + py * py + pz * pz)
        if ln > 1e-6:
            return ln
    if child_bodies:
        cpos = _as_vec3(_parse_floats(child_bodies[0].attrib.get("pos"), (0.0, 0.0, 0.0)))
        ln = math.sqrt(cpos[0] ** 2 + cpos[1] ** 2 + cpos[2] ** 2)
        if ln > 1e-6:
            return ln
    for geom in elem.findall("geom"):
        gpos = _as_vec3(_parse_floats(geom.attrib.get("pos"), (0.0, 0.0, 0.0)))
        ln = math.sqrt(gpos[0] ** 2 + gpos[1] ** 2 + gpos[2] ** 2)
        if ln > 1e-6:
            return ln
    return 1.0


def import_mujoco_mjcf(path: str | Path, *, stop_time: float = 2.0) -> str:
    """Translate a MuJoCo MJCF `.xml` rigid-body or multi-body file into runnable `.scene` text."""
    tree = ET.parse(Path(path))
    root = tree.getroot()
    if root.tag != "mujoco":
        raise ValueError(f"expected <mujoco> root element in {path}, got <{root.tag}>")

    model_name = root.attrib.get("model", Path(path).stem).replace('"', "'")
    option = root.find("option")
    step_s = 0.001
    if option is not None and "timestep" in option.attrib:
        raw_dt = float(option.attrib["timestep"])
        step_s = min(max(raw_dt, 1e-4), 0.01)

    worldbody = root.find("worldbody")
    if worldbody is None:
        raise ValueError(f"missing <worldbody> in MJCF file {path}")

    keyframe_qpos: list[float] = []
    keyframe_qvel: list[float] = []
    keyframe_el = root.find("keyframe")
    if keyframe_el is not None:
        key_el = keyframe_el.find("key[@name='initial']")
        if key_el is None:
            key_el = keyframe_el.find("key")
        if key_el is not None:
            if "qpos" in key_el.attrib:
                keyframe_qpos = [float(x) for x in key_el.attrib["qpos"].split()]
            if "qvel" in key_el.attrib:
                keyframe_qvel = [float(x) for x in key_el.attrib["qvel"].split()]

    coords: list[tuple[str, float, float]] = []
    bodies_expr: list[tuple[str, float, str, str]] = []
    bodies_free: list[tuple[str, float, float, float]] = []
    used_names: set[str] = set()
    qpos_cursor = 0
    qvel_cursor = 0

    def _unique(raw: str, fallback: str) -> str:
        base = _safe_ident(raw, fallback)
        name = base
        k = 2
        while name in used_names:
            name = f"{base}_{k}"
            k += 1
        used_names.add(name)
        return name

    def _walk_body(elem: ET.Element, parent_x_terms: list[str], parent_y_terms: list[str]) -> None:
        nonlocal qpos_cursor, qvel_cursor
        bname = _unique(elem.attrib.get("name", "Body"), "Body")
        mass = _body_mass_from_mjcf(elem)
        children = elem.findall("body")
        freejoint = elem.find("freejoint")
        joints = elem.findall("joint")
        j_free = freejoint is not None or any(j.attrib.get("type") == "free" for j in joints)

        pos = _as_vec3(_parse_floats(elem.attrib.get("pos"), (0.0, 0.0, 0.0)))
        if not joints and not j_free and not parent_x_terms and not parent_y_terms:
            # Treat top-level unconstrained body with geoms as a free body under gravity.
            bodies_free.append((bname, mass, pos[0], pos[2] if abs(pos[2]) > 1e-12 else pos[1]))
            return
        if j_free and not parent_x_terms and not parent_y_terms:
            bodies_free.append((bname, mass, pos[0], pos[2] if abs(pos[2]) > 1e-12 else pos[1]))
            qpos_cursor += 7
            qvel_cursor += 6
            return

        x_terms = list(parent_x_terms)
        y_terms = list(parent_y_terms)

        if freejoint is not None:
            qpos_cursor += 7
            qvel_cursor += 6

        for joint in joints:
            jtype = joint.attrib.get("type", "hinge").lower()
            jname = _unique(joint.attrib.get("name", f"q_{bname}"), "q")
            if jtype == "free":
                qpos_cursor += 7
                qvel_cursor += 6
                continue
            if jtype == "ball":
                qpos_cursor += 4
                qvel_cursor += 3
                continue
            ref_val = (
                keyframe_qpos[qpos_cursor]
                if qpos_cursor < len(keyframe_qpos)
                else float(joint.attrib.get("ref", "0.0"))
            )
            vel_val = keyframe_qvel[qvel_cursor] if qvel_cursor < len(keyframe_qvel) else 0.0
            if jtype == "hinge":
                length = _link_length_from_mjcf(elem, children)
                coords.append((jname, ref_val, vel_val))
                x_terms.append(f"{_fmt_float(length)} m * sin({jname})")
                y_terms.append(f"-{_fmt_float(length)} m * cos({jname})")
                qpos_cursor += 1
                qvel_cursor += 1
            elif jtype == "slide":
                axis = _as_vec3(_parse_floats(joint.attrib.get("axis"), (1.0, 0.0, 0.0)))
                coords.append((jname, ref_val, vel_val))
                if abs(axis[0]) >= abs(axis[2]):
                    x_terms.append(f"1 m * {jname}")
                else:
                    y_terms.append(f"1 m * {jname}")
                qpos_cursor += 1
                qvel_cursor += 1

        if x_terms or y_terms:
            x_expr = " + ".join(x_terms) if x_terms else "0 m"
            y_expr = " + ".join(y_terms) if y_terms else "0 m"
            y_expr = y_expr.replace(" + -", " - ")
            bodies_expr.append((bname, mass, x_expr, y_expr))

        for child in children:
            _walk_body(child, x_terms, y_terms)

    for top_body in worldbody.findall("body"):
        _walk_body(top_body, [], [])

    lines: list[str] = [
        f'scene "Imported MuJoCo model: {model_name}"',
        f'  description "Rigid-body system imported from MuJoCo MJCF {Path(path).name}."',
        '  no_evidence "imported MuJoCo MJCF mechanical specification"',
        "",
    ]

    if coords:
        lines.extend(
            [
                "tier 10",
                "",
                "axes 2",
                f"step {_fmt_float(step_s)} s",
                "planet earth",
                "theory newtonian",
                "",
            ]
        )
        for cname, start, rate in coords:
            lines.extend(
                [
                    f"coordinate {cname}",
                    f"  start {_fmt_float(start)} rad",
                    f"  rate {_fmt_float(rate)} rad/s",
                ]
            )
        for bname, mass, x_expr, y_expr in bodies_expr:
            lines.extend(
                [
                    f"body {bname}",
                    f"  mass {_fmt_float(mass)} kg",
                    f"  place = ({x_expr}, {y_expr})",
                ]
            )
        lines.extend(["", f"stop at {_fmt_float(stop_time)} s", ""])
    elif bodies_free:
        lines.extend(
            [
                "axes 2",
                "tier 0",
                f"step {_fmt_float(step_s)} s",
                "planet earth",
                "",
            ]
        )
        for bname, mass, x0, y0 in bodies_free:
            lines.extend(
                [
                    f"body {bname}",
                    f"  mass {_fmt_float(mass)} kg",
                    f"  place ({_fmt_float(x0)}, {_fmt_float(y0)}) m",
                    "  velocity (0.0, 0.0) m/s",
                    "",
                ]
            )
        lines.append(f"stop at {_fmt_float(stop_time)} s")
        lines.append("")
    else:
        raise ValueError(f"no rigid bodies found in MJCF file {path}")

    return "\n".join(lines)


def _parse_place_tuple(text: str) -> tuple[float, float, float]:
    """Parse a comma-separated `(x [unit], y [unit][, z [unit]])` tuple in SI metres."""
    unit_scale = {"m": 1.0, "cm": 1e-2, "mm": 1e-3, "km": 1e3, "": 1.0}
    vals = []
    for raw_tok in text.split(","):
        tok = raw_tok.strip()
        tm = re.match(r"^([0-9.eE+-]+)\s*([A-Za-z]*)$", tok)
        if tm and tm.group(2) in unit_scale:
            vals.append(float(tm.group(1)) * unit_scale[tm.group(2)])
        else:
            vals.append(float(tok))
    return _as_vec3(vals)


def _parse_scene_for_mjcf(source: str) -> dict[str, Any]:
    """Extract model title, step size, coordinates, bodies, anchors, and distance constraints."""
    title = "physics_engine_model"
    step_s = 0.001
    gravity = (0.0, 0.0, -9.80665)
    coords: dict[str, dict[str, float]] = {}
    bodies: list[dict[str, Any]] = []
    anchors: dict[str, tuple[float, float, float]] = {}
    constraints: list[dict[str, Any]] = []
    cur_kind: str | None = None
    cur_name = ""
    cur_body: dict[str, Any] | None = None

    for raw in source.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("scene "):
            m = re.match(r'^scene\s+"([^"]*)"', line)
            if m:
                title = m.group(1)
            cur_kind = None
            continue
        if line.startswith("step "):
            m = re.search(r"step\s+([0-9.eE+-]+)", line)
            if m:
                step_s = float(m.group(1))
            continue
        if line.startswith("coordinate "):
            cur_kind = "coordinate"
            cur_name = line.split()[1]
            coords[cur_name] = {"start": 0.0, "rate": 0.0}
            continue
        if line.startswith("body "):
            cur_kind = "body"
            cur_name = line.split()[1]
            cur_body = {"name": cur_name, "mass": 1.0, "place_expr": "", "place_vec": None}
            bodies.append(cur_body)
            continue
        if line.startswith("world_entity "):
            cur_kind = "world_entity"
            cur_name = line.split()[1]
            cur_body = {
                "name": cur_name,
                "mass": 1.0,
                "place_expr": "",
                "place_vec": [0.0, 0.0, 0.0],
                "kind": "body",
            }
            bodies.append(cur_body)
            continue
        if line.startswith("anchor "):
            cur_kind = "anchor"
            cur_name = line.split()[1]
            anchors[cur_name] = (0.0, 0.0, 0.0)
            continue
        if line.startswith("constraint "):
            cur_kind = None
            cm = re.match(
                r"^constraint\s+\S+\s+distance\(\s*([A-Za-z_][A-Za-z0-9_]*)\s*,\s*"
                r"([A-Za-z_][A-Za-z0-9_]*)\s*\)\s*=\s*([0-9.eE+-]+)\s*([A-Za-z]*)",
                line,
            )
            if cm:
                u_scale = {"m": 1.0, "cm": 1e-2, "mm": 1e-3, "km": 1e3, "": 1.0}.get(
                    cm.group(4), 1.0
                )
                constraints.append(
                    {
                        "a": cm.group(1),
                        "b": cm.group(2),
                        "length": float(cm.group(3)) * u_scale,
                    }
                )
            continue
        if line.startswith(
            ("stop ", "watch ", "ask ", "spring ", "force ", "field ", "boundary ", "probe ", "film ")
        ):
            cur_kind = None
            continue

        if cur_kind == "coordinate" and cur_name in coords:
            if line.startswith("start "):
                m = re.search(r"start\s+([0-9.eE+-]+)", line)
                if m:
                    coords[cur_name]["start"] = float(m.group(1))
            elif line.startswith("rate "):
                m = re.search(r"rate\s+([0-9.eE+-]+)", line)
                if m:
                    coords[cur_name]["rate"] = float(m.group(1))
        elif cur_kind == "anchor" and cur_name in anchors:
            if line.startswith("place "):
                m = re.search(r"place\s*\(([^)]+)\)", line)
                if m:
                    anchors[cur_name] = _parse_place_tuple(m.group(1))
        elif cur_kind == "body" and cur_body is not None:
            if line.startswith("mass "):
                m = re.search(r"mass\s+([0-9.eE+-]+)", line)
                if m:
                    cur_body["mass"] = float(m.group(1))
            elif line.startswith("place ="):
                cur_body["place_expr"] = line.split("=", 1)[1].strip()
            elif line.startswith("place "):
                m = re.search(r"place\s*\(([^)]+)\)", line)
                if m:
                    cur_body["place_vec"] = _parse_place_tuple(m.group(1))
        elif cur_kind == "world_entity" and cur_body is not None:
            pv = list(cur_body["place_vec"] or [0.0, 0.0, 0.0])
            if line.startswith("mass "):
                m = re.search(r"mass\s+([0-9.eE+-]+)", line)
                if m:
                    cur_body["mass"] = max(1e-6, float(m.group(1)))
            elif line.startswith("x "):
                m = re.search(r"x\s+([0-9.eE+-]+)", line)
                if m:
                    pv[0] = float(m.group(1))
            elif line.startswith("y "):
                m = re.search(r"y\s+([0-9.eE+-]+)", line)
                if m:
                    pv[1] = float(m.group(1))
            elif line.startswith("z "):
                m = re.search(r"z\s+([0-9.eE+-]+)", line)
                if m:
                    pv[2] = float(m.group(1))
            elif line.startswith("kind "):
                cur_body["kind"] = line.split()[1]
            cur_body["place_vec"] = tuple(pv)

    return {
        "title": title,
        "step": step_s,
        "gravity": gravity,
        "coords": coords,
        "bodies": bodies,
        "anchors": anchors,
        "constraints": constraints,
    }


def _extract_link_lengths(expr: str) -> list[tuple[str, float]]:
    """Extract ordered `(coord_name, length_m)` pairs from a pendulum `place` expression."""
    matches = re.findall(r"([0-9.eE+-]+)\s*m?\s*\*\s*sin\(\s*([A-Za-z_][A-Za-z0-9_]*)\s*\)", expr)
    return [(cname, float(length)) for length, cname in matches]


def export_mujoco_mjcf(scene_or_source: Any, path: str | Path) -> Path:
    """Export a `.scene` source string, file path, or dict spec to valid MuJoCo MJCF `.xml`."""
    if isinstance(scene_or_source, Mapping):
        spec = dict(scene_or_source)
        title = str(spec.get("title", "physics_engine_model"))
        step_s = float(spec.get("step", 0.001))
        gravity = _as_vec3(spec.get("gravity", (0.0, 0.0, -9.80665)))
        coords = spec.get("coords", {})
        bodies = list(spec.get("bodies", []))
        anchors = dict(spec.get("anchors") or {})
        constraints = list(spec.get("constraints") or [])
    else:
        if isinstance(scene_or_source, Path) or (
            isinstance(scene_or_source, str)
            and "\n" not in scene_or_source
            and Path(scene_or_source).exists()
        ):
            src = Path(scene_or_source).read_text(encoding="utf-8")
        else:
            src = str(scene_or_source)
        parsed = _parse_scene_for_mjcf(src)
        title = parsed["title"]
        step_s = parsed["step"]
        gravity = parsed["gravity"]
        coords = parsed["coords"]
        bodies = parsed["bodies"]
        anchors = parsed["anchors"]
        constraints = parsed["constraints"]

    root = ET.Element("mujoco", {"model": _safe_ident(title, "physics_model")})
    ET.SubElement(root, "compiler", {"angle": "radian", "coordinate": "local"})
    ET.SubElement(
        root,
        "option",
        {
            "timestep": _fmt_float(step_s),
            "gravity": f"{_fmt_float(gravity[0])} {_fmt_float(gravity[1])} {_fmt_float(gravity[2])}",
        },
    )
    worldbody = ET.SubElement(root, "worldbody")
    ET.SubElement(worldbody, "light", {"diffuse": "0.8 0.8 0.8", "pos": "0 0 4", "dir": "0 0 -1"})

    anchored_by_body: dict[str, tuple[str, float]] = {}
    for cst in constraints:
        a_name, b_name, length = cst["a"], cst["b"], float(cst["length"])
        if b_name in anchors:
            anchored_by_body[a_name] = (b_name, length)
        elif a_name in anchors:
            anchored_by_body[b_name] = (a_name, length)

    # Partition bodies into hinge-chain bodies, distance-constrained rod bodies, and free bodies.
    chain_bodies: list[tuple[dict[str, Any], list[tuple[str, float]]]] = []
    rod_bodies: list[tuple[dict[str, Any], str, float]] = []
    free_bodies: list[dict[str, Any]] = []
    for body in bodies:
        links = _extract_link_lengths(body.get("place_expr", ""))
        if links:
            chain_bodies.append((body, links))
        elif body["name"] in anchored_by_body:
            anch_name, rod_len = anchored_by_body[body["name"]]
            rod_bodies.append((body, anch_name, rod_len))
        else:
            free_bodies.append(body)

    qpos_init: list[float] = []
    qvel_init: list[float] = []
    has_chain_or_rod = bool(chain_bodies or rod_bodies)

    if chain_bodies:
        # Sort by chain depth so parent links wrap child links cleanly.
        chain_bodies.sort(key=lambda pair: len(pair[1]))
        parent_el_by_chain: dict[tuple[str, ...], ET.Element] = {}
        for body, links in chain_bodies:
            coord_key = tuple(c for c, _ in links)
            parent_key = coord_key[:-1]
            parent_el = parent_el_by_chain.get(parent_key, worldbody)
            joint_coord, link_len = links[-1]
            pos_str = "0 0 0"
            if parent_key in parent_el_by_chain:
                prev_len = links[-2][1]
                pos_str = f"0 0 -{_fmt_float(prev_len)}"
            b_el = ET.SubElement(
                parent_el,
                "body",
                {"name": _safe_ident(body["name"], "link"), "pos": pos_str},
            )
            ET.SubElement(
                b_el,
                "inertial",
                {
                    "pos": f"0 0 -{_fmt_float(link_len)}",
                    "mass": _fmt_float(body.get("mass", 1.0)),
                    "diaginertia": "1e-3 1e-3 1e-3",
                },
            )
            cmeta = coords.get(joint_coord, {"start": 0.0, "rate": 0.0})
            qpos_init.append(float(cmeta.get("start", 0.0)))
            qvel_init.append(float(cmeta.get("rate", 0.0)))
            ET.SubElement(
                b_el,
                "joint",
                {
                    "name": _safe_ident(joint_coord, "hinge"),
                    "type": "hinge",
                    "axis": "0 1 0",
                    "pos": "0 0 0",
                    "ref": "0",
                },
            )
            ET.SubElement(
                b_el,
                "geom",
                {
                    "name": f"{_safe_ident(body['name'], 'link')}_rod",
                    "type": "capsule",
                    "fromto": f"0 0 0 0 0 -{_fmt_float(link_len)}",
                    "size": "0.02",
                },
            )
            ET.SubElement(
                b_el,
                "geom",
                {
                    "name": f"{_safe_ident(body['name'], 'link')}_bob",
                    "type": "sphere",
                    "pos": f"0 0 -{_fmt_float(link_len)}",
                    "size": "0.06",
                    "mass": _fmt_float(body.get("mass", 1.0)),
                },
            )
            parent_el_by_chain[coord_key] = b_el

    if rod_bodies:
        for body, anch_name, _rod_len in rod_bodies:
            ax, ay, az = anchors.get(anch_name, (0.0, 0.0, 0.0))
            bx, by, bz = body.get("place_vec") or (0.0, 0.0, -_rod_len)
            is_2d = abs(az) < 1e-12 and abs(bz) < 1e-12
            p_mj = (ax, 0.0, ay) if is_2d else (ax, ay, az)
            b_mj = (bx, 0.0, by) if is_2d else (bx, by, bz)
            dx, dy, dz = b_mj[0] - p_mj[0], b_mj[1] - p_mj[1], b_mj[2] - p_mj[2]
            b_name = _safe_ident(body["name"], "link")
            b_el = ET.SubElement(
                worldbody,
                "body",
                {
                    "name": b_name,
                    "pos": f"{_fmt_float(p_mj[0])} {_fmt_float(p_mj[1])} {_fmt_float(p_mj[2])}",
                },
            )
            ET.SubElement(
                b_el,
                "inertial",
                {
                    "pos": f"{_fmt_float(dx)} {_fmt_float(dy)} {_fmt_float(dz)}",
                    "mass": _fmt_float(body.get("mass", 1.0)),
                    "diaginertia": "1e-3 1e-3 1e-3",
                },
            )
            ET.SubElement(
                b_el,
                "joint",
                {
                    "name": f"{b_name}_hinge",
                    "type": "hinge",
                    "axis": "0 1 0",
                    "pos": "0 0 0",
                    "ref": "0",
                },
            )
            qpos_init.append(0.0)
            qvel_init.append(0.0)
            ET.SubElement(
                b_el,
                "geom",
                {
                    "name": f"{b_name}_rod",
                    "type": "capsule",
                    "fromto": f"0 0 0 {_fmt_float(dx)} {_fmt_float(dy)} {_fmt_float(dz)}",
                    "size": "0.02",
                },
            )
            ET.SubElement(
                b_el,
                "geom",
                {
                    "name": f"{b_name}_bob",
                    "type": "sphere",
                    "pos": f"{_fmt_float(dx)} {_fmt_float(dy)} {_fmt_float(dz)}",
                    "size": "0.06",
                    "mass": _fmt_float(body.get("mass", 1.0)),
                },
            )

    if free_bodies:
        ET.SubElement(worldbody, "geom", {"name": "floor", "type": "plane", "size": "5 5 0.1"})
        for body in free_bodies:
            px, py, pz = body.get("place_vec") or (0.0, 0.0, 1.0)
            # Map engine 2D (x, y) vertical plane to MuJoCo (x, 0, z) when z is zero.
            mj_pos = (px, 0.0, py) if abs(pz) < 1e-12 else (px, py, pz)
            qpos_init.extend((mj_pos[0], mj_pos[1], mj_pos[2], 1.0, 0.0, 0.0, 0.0))
            qvel_init.extend((0.0, 0.0, 0.0, 0.0, 0.0, 0.0))
            b_el = ET.SubElement(
                worldbody,
                "body",
                {
                    "name": _safe_ident(body["name"], "body"),
                    "pos": f"{_fmt_float(mj_pos[0])} {_fmt_float(mj_pos[1])} {_fmt_float(mj_pos[2])}",
                },
            )
            ET.SubElement(b_el, "freejoint", {"name": f"{_safe_ident(body['name'], 'body')}_free"})
            ET.SubElement(
                b_el,
                "geom",
                {
                    "name": f"{_safe_ident(body['name'], 'body')}_geom",
                    "type": "sphere",
                    "size": "0.1",
                    "mass": _fmt_float(body.get("mass", 1.0)),
                },
            )

    if has_chain_or_rod and qpos_init:
        kf_el = ET.SubElement(root, "keyframe")
        key_attrs = {
            "name": "initial",
            "qpos": " ".join(_fmt_float(v) for v in qpos_init),
        }
        if any(abs(v) > 0.0 for v in qvel_init):
            key_attrs["qvel"] = " ".join(_fmt_float(v) for v in qvel_init)
        ET.SubElement(kf_el, "key", key_attrs)

    ET.indent(root, space="  ")
    xml_bytes = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(xml_bytes + b"\n")
    return target


# =============================================================================
# 5. URDF (.urdf) robotics importer and exporter
# =============================================================================


def _rod_inertia_attribs(mass: float, length: float) -> dict[str, str]:
    """Compute diagonal inertia tensor attributes for a thin rod of mass `m` and length `L`."""
    m = max(1e-9, float(mass))
    ln = max(1e-6, float(length))
    ixx = (1.0 / 12.0) * m * ln * ln + 1e-4 * m
    iyy = ixx
    izz = max(1e-6, 1e-3 * m)
    return {
        "ixx": _fmt_float(ixx),
        "ixy": "0",
        "ixz": "0",
        "iyy": _fmt_float(iyy),
        "iyz": "0",
        "izz": _fmt_float(izz),
    }


def _add_urdf_rod_and_bob(
    link_el: ET.Element,
    dx: float,
    dy: float,
    dz: float,
    radius_rod: float = 0.02,
    radius_bob: float = 0.06,
) -> None:
    """Attach cylinder rod and sphere bob `<visual>` and `<collision>` elements."""
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    mid_xyz = f"{_fmt_float(0.5 * dx)} {_fmt_float(0.5 * dy)} {_fmt_float(0.5 * dz)}"
    # Cylinder axis in URDF is local Z; compute pitch around Y for planar (x, z) rod.
    pitch = math.atan2(-dx, -dz) if length > 1e-9 else 0.0
    rod_rpy = f"0 {_fmt_float(pitch)} 0"

    for tag in ("visual", "collision"):
        rod_el = ET.SubElement(link_el, tag)
        ET.SubElement(rod_el, "origin", {"xyz": mid_xyz, "rpy": rod_rpy})
        geom = ET.SubElement(rod_el, "geometry")
        ET.SubElement(geom, "cylinder", {"radius": _fmt_float(radius_rod), "length": _fmt_float(max(1e-4, length))})
        if tag == "visual":
            mat = ET.SubElement(rod_el, "material", {"name": "steel"})
            ET.SubElement(mat, "color", {"rgba": "0.55 0.60 0.68 1.0"})

    bob_xyz = f"{_fmt_float(dx)} {_fmt_float(dy)} {_fmt_float(dz)}"
    for tag in ("visual", "collision"):
        bob_el = ET.SubElement(link_el, tag)
        ET.SubElement(bob_el, "origin", {"xyz": bob_xyz, "rpy": "0 0 0"})
        geom = ET.SubElement(bob_el, "geometry")
        ET.SubElement(geom, "sphere", {"radius": _fmt_float(radius_bob)})
        if tag == "visual":
            mat = ET.SubElement(bob_el, "material", {"name": "copper"})
            ET.SubElement(mat, "color", {"rgba": "0.85 0.45 0.18 1.0"})


def export_urdf(scene_or_source: Any, path: str | Path) -> Path:
    """Export a `.scene` source string, file path, or dict spec to standard URDF (`.urdf`)."""
    if isinstance(scene_or_source, Mapping):
        spec = dict(scene_or_source)
        title = str(spec.get("title", "physics_engine_robot"))
        coords = dict(spec.get("coords") or {})
        bodies = list(spec.get("bodies") or [])
        anchors = dict(spec.get("anchors") or {})
        constraints = list(spec.get("constraints") or [])
    else:
        if isinstance(scene_or_source, Path) or (
            isinstance(scene_or_source, str)
            and "\n" not in scene_or_source
            and Path(scene_or_source).exists()
        ):
            src = Path(scene_or_source).read_text(encoding="utf-8")
        else:
            src = str(scene_or_source)
        parsed = _parse_scene_for_mjcf(src)
        title = parsed["title"]
        coords = parsed["coords"]
        bodies = parsed["bodies"]
        anchors = parsed["anchors"]
        constraints = parsed["constraints"]

    root = ET.Element("robot", {"name": _safe_ident(title, "physics_robot")})
    ET.SubElement(root, "link", {"name": "world"})

    anchored_by_body: dict[str, tuple[str, float]] = {}
    for cst in constraints:
        a_name, b_name, length = cst["a"], cst["b"], float(cst["length"])
        if b_name in anchors:
            anchored_by_body[a_name] = (b_name, length)
        elif a_name in anchors:
            anchored_by_body[b_name] = (a_name, length)

    chain_bodies: list[tuple[dict[str, Any], list[tuple[str, float]]]] = []
    rod_bodies: list[tuple[dict[str, Any], str, float]] = []
    free_bodies: list[dict[str, Any]] = []
    for body in bodies:
        links = _extract_link_lengths(body.get("place_expr", ""))
        if links:
            chain_bodies.append((body, links))
        elif body["name"] in anchored_by_body:
            anch_name, rod_len = anchored_by_body[body["name"]]
            rod_bodies.append((body, anch_name, rod_len))
        else:
            free_bodies.append(body)

    if chain_bodies:
        chain_bodies.sort(key=lambda pair: len(pair[1]))
        link_name_by_chain: dict[tuple[str, ...], str] = {}
        for body, links in chain_bodies:
            coord_key = tuple(c for c, _ in links)
            parent_key = coord_key[:-1]
            parent_link = link_name_by_chain.get(parent_key, "world")
            joint_coord, link_len = links[-1]
            lname = _safe_ident(body["name"], "link")
            jname = _safe_ident(joint_coord, "joint")
            mass = float(body.get("mass", 1.0))

            origin_xyz = "0 0 0"
            if parent_key in link_name_by_chain:
                prev_len = links[-2][1]
                origin_xyz = f"0 0 -{_fmt_float(prev_len)}"
            q0 = float(coords.get(joint_coord, {}).get("start", 0.0))
            # Rotating (0, 0, -L) by rpy=(0, -q0, 0) around +Y yields (+L*sin(q0), 0, -L*cos(q0)).
            origin_rpy = f"0 {_fmt_float(-q0)} 0"

            j_el = ET.SubElement(root, "joint", {"name": jname, "type": "revolute"})
            ET.SubElement(j_el, "parent", {"link": parent_link})
            ET.SubElement(j_el, "child", {"link": lname})
            ET.SubElement(j_el, "origin", {"xyz": origin_xyz, "rpy": origin_rpy})
            ET.SubElement(j_el, "axis", {"xyz": "0 1 0"})
            ET.SubElement(
                j_el,
                "limit",
                {"lower": "-3.14159265", "upper": "3.14159265", "effort": "100", "velocity": "100"},
            )

            l_el = ET.SubElement(root, "link", {"name": lname})
            in_el = ET.SubElement(l_el, "inertial")
            ET.SubElement(in_el, "origin", {"xyz": f"0 0 -{_fmt_float(link_len)}", "rpy": "0 0 0"})
            ET.SubElement(in_el, "mass", {"value": _fmt_float(mass)})
            ET.SubElement(in_el, "inertia", _rod_inertia_attribs(mass, link_len))
            _add_urdf_rod_and_bob(l_el, 0.0, 0.0, -link_len)

            link_name_by_chain[coord_key] = lname

    for body, anch_name, rod_len in rod_bodies:
        ax, ay, az = anchors.get(anch_name, (0.0, 0.0, 0.0))
        bx, by, bz = body.get("place_vec") or (0.0, 0.0, -rod_len)
        is_2d = abs(az) < 1e-12 and abs(bz) < 1e-12
        p_urdf = (ax, 0.0, ay) if is_2d else (ax, ay, az)
        b_urdf = (bx, 0.0, by) if is_2d else (bx, by, bz)
        dx, dy, dz = b_urdf[0] - p_urdf[0], b_urdf[1] - p_urdf[1], b_urdf[2] - p_urdf[2]
        eff_len = math.sqrt(dx * dx + dy * dy + dz * dz) or rod_len
        q0 = math.atan2(dx, -dz) if eff_len > 1e-12 else 0.0

        lname = _safe_ident(body["name"], "link")
        mass = float(body.get("mass", 1.0))

        j_el = ET.SubElement(root, "joint", {"name": f"{lname}_joint", "type": "revolute"})
        ET.SubElement(j_el, "parent", {"link": "world"})
        ET.SubElement(j_el, "child", {"link": lname})
        ET.SubElement(
            j_el,
            "origin",
            {
                "xyz": f"{_fmt_float(p_urdf[0])} {_fmt_float(p_urdf[1])} {_fmt_float(p_urdf[2])}",
                "rpy": f"0 {_fmt_float(-q0)} 0",
            },
        )
        ET.SubElement(j_el, "axis", {"xyz": "0 1 0"})
        ET.SubElement(
            j_el,
            "limit",
            {"lower": "-3.14159265", "upper": "3.14159265", "effort": "100", "velocity": "100"},
        )

        l_el = ET.SubElement(root, "link", {"name": lname})
        in_el = ET.SubElement(l_el, "inertial")
        ET.SubElement(in_el, "origin", {"xyz": f"0 0 -{_fmt_float(eff_len)}", "rpy": "0 0 0"})
        ET.SubElement(in_el, "mass", {"value": _fmt_float(mass)})
        ET.SubElement(in_el, "inertia", _rod_inertia_attribs(mass, eff_len))
        _add_urdf_rod_and_bob(l_el, 0.0, 0.0, -eff_len)

    for body in free_bodies:
        px, py, pz = body.get("place_vec") or (0.0, 0.0, 1.0)
        urdf_pos = (px, 0.0, py) if abs(pz) < 1e-12 else (px, py, pz)
        lname = _safe_ident(body["name"], "body")
        mass = float(body.get("mass", 1.0))
        radius = 0.1

        j_el = ET.SubElement(root, "joint", {"name": f"{lname}_fixed", "type": "fixed"})
        ET.SubElement(j_el, "parent", {"link": "world"})
        ET.SubElement(j_el, "child", {"link": lname})
        ET.SubElement(
            j_el,
            "origin",
            {
                "xyz": f"{_fmt_float(urdf_pos[0])} {_fmt_float(urdf_pos[1])} {_fmt_float(urdf_pos[2])}",
                "rpy": "0 0 0",
            },
        )

        l_el = ET.SubElement(root, "link", {"name": lname})
        in_el = ET.SubElement(l_el, "inertial")
        ET.SubElement(in_el, "origin", {"xyz": "0 0 0", "rpy": "0 0 0"})
        ET.SubElement(in_el, "mass", {"value": _fmt_float(mass)})
        i_val = 0.4 * mass * radius * radius
        ET.SubElement(
            in_el,
            "inertia",
            {
                "ixx": _fmt_float(i_val),
                "ixy": "0",
                "ixz": "0",
                "iyy": _fmt_float(i_val),
                "iyz": "0",
                "izz": _fmt_float(i_val),
            },
        )
        for tag in ("visual", "collision"):
            v_el = ET.SubElement(l_el, tag)
            ET.SubElement(v_el, "origin", {"xyz": "0 0 0", "rpy": "0 0 0"})
            geom = ET.SubElement(v_el, "geometry")
            ET.SubElement(geom, "sphere", {"radius": _fmt_float(radius)})

    ET.indent(root, space="  ")
    xml_bytes = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(xml_bytes + b"\n")
    return target


def _urdf_link_mass(link_el: ET.Element) -> float:
    inertial = link_el.find("inertial")
    if inertial is not None:
        mass_el = inertial.find("mass")
        if mass_el is not None and "value" in mass_el.attrib:
            return max(1e-9, float(mass_el.attrib["value"]))
    return 1.0


def _urdf_link_length(link_el: ET.Element, child_joints: list[ET.Element]) -> float:
    for cj in child_joints:
        orig = cj.find("origin")
        if orig is not None and "xyz" in orig.attrib:
            x, y, z = _as_vec3(_parse_floats(orig.attrib["xyz"], (0.0, 0.0, 0.0)))
            ln = math.sqrt(x * x + y * y + z * z)
            if ln > 1e-6:
                return ln
    inertial = link_el.find("inertial")
    if inertial is not None:
        orig = inertial.find("origin")
        if orig is not None and "xyz" in orig.attrib:
            x, y, z = _as_vec3(_parse_floats(orig.attrib["xyz"], (0.0, 0.0, 0.0)))
            ln = math.sqrt(x * x + y * y + z * z)
            if ln > 1e-6:
                return ln
    for tag in ("visual", "collision"):
        for vc in link_el.findall(tag):
            geom = vc.find("geometry")
            if geom is None:
                continue
            cyl = geom.find("cylinder")
            if cyl is not None and "length" in cyl.attrib:
                ln = float(cyl.attrib["length"])
                if ln > 1e-6:
                    return ln
            box = geom.find("box")
            if box is not None and "size" in box.attrib:
                sx, sy, sz = _as_vec3(_parse_floats(box.attrib["size"], (0.0, 0.0, 0.0)))
                ln = max(sx, sy, sz)
                if ln > 1e-6:
                    return ln
    return 1.0


def import_urdf(path: str | Path, *, stop_time: float = 2.0) -> str:
    """Translate a URDF (`.urdf`) robot description into runnable `.scene` text."""
    tree = ET.parse(Path(path))
    root = tree.getroot()
    if root.tag != "robot":
        raise ValueError(f"expected <robot> root element in {path}, got <{root.tag}>")

    robot_name = root.attrib.get("name", Path(path).stem).replace('"', "'")
    links: dict[str, ET.Element] = {}
    for link_el in root.findall("link"):
        lname = link_el.attrib.get("name", "")
        if lname:
            links[lname] = link_el

    children_by_parent: dict[str, list[ET.Element]] = {}
    child_link_names: set[str] = set()
    for joint_el in root.findall("joint"):
        p_el = joint_el.find("parent")
        c_el = joint_el.find("child")
        if p_el is None or c_el is None:
            continue
        pname = p_el.attrib.get("link", "")
        cname = c_el.attrib.get("link", "")
        if pname and cname:
            children_by_parent.setdefault(pname, []).append(joint_el)
            child_link_names.add(cname)

    roots = [lname for lname in links if lname not in child_link_names]
    if not roots:
        raise ValueError(f"no root links found in URDF file {path}")

    coords: list[tuple[str, float, float]] = []
    bodies_expr: list[tuple[str, float, str, str]] = []
    bodies_free: list[tuple[str, float, float, float]] = []
    used_names: set[str] = set()

    def _unique(raw: str, fallback: str) -> str:
        base = _safe_ident(raw, fallback)
        name = base
        k = 2
        while name in used_names:
            name = f"{base}_{k}"
            k += 1
        used_names.add(name)
        return name

    def _walk(
        link_name: str,
        parent_x_terms: list[str],
        parent_y_terms: list[str],
        world_offset: tuple[float, float, float],
        incoming_joint: ET.Element | None,
    ) -> None:
        link_el = links.get(link_name)
        child_joints = children_by_parent.get(link_name, [])
        x_terms = list(parent_x_terms)
        y_terms = list(parent_y_terms)
        next_offset = world_offset

        if incoming_joint is not None and link_el is not None:
            jtype = incoming_joint.attrib.get("type", "fixed").lower()
            jname_raw = incoming_joint.attrib.get("name", f"q_{link_name}")
            orig_el = incoming_joint.find("origin")
            xyz = (
                _as_vec3(_parse_floats(orig_el.attrib.get("xyz"), (0.0, 0.0, 0.0)))
                if orig_el is not None
                else (0.0, 0.0, 0.0)
            )
            rpy = (
                _as_vec3(_parse_floats(orig_el.attrib.get("rpy"), (0.0, 0.0, 0.0)))
                if orig_el is not None
                else (0.0, 0.0, 0.0)
            )
            next_offset = (
                world_offset[0] + xyz[0],
                world_offset[1] + xyz[1],
                world_offset[2] + xyz[2],
            )
            bname = _unique(link_name, "Link")
            mass = _urdf_link_mass(link_el)

            if jtype in ("revolute", "continuous"):
                jname = _unique(jname_raw, "q")
                ref_val = -rpy[1]
                link_len = _urdf_link_length(link_el, child_joints)
                coords.append((jname, ref_val, 0.0))
                x_terms.append(f"{_fmt_float(link_len)} m * sin({jname})")
                y_terms.append(f"-{_fmt_float(link_len)} m * cos({jname})")
                x_expr = " + ".join(x_terms) if x_terms else "0 m"
                y_expr = (" + ".join(y_terms) if y_terms else "0 m").replace(" + -", " - ")
                bodies_expr.append((bname, mass, x_expr, y_expr))
            elif jtype == "prismatic":
                jname = _unique(jname_raw, "s")
                axis_el = incoming_joint.find("axis")
                axis = (
                    _as_vec3(_parse_floats(axis_el.attrib.get("xyz"), (1.0, 0.0, 0.0)))
                    if axis_el is not None
                    else (1.0, 0.0, 0.0)
                )
                coords.append((jname, 0.0, 0.0))
                if abs(axis[0]) >= abs(axis[2]):
                    x_terms.append(f"1 m * {jname}")
                else:
                    y_terms.append(f"1 m * {jname}")
                x_expr = " + ".join(x_terms) if x_terms else "0 m"
                y_expr = (" + ".join(y_terms) if y_terms else "0 m").replace(" + -", " - ")
                bodies_expr.append((bname, mass, x_expr, y_expr))
            elif jtype == "floating" or (jtype == "fixed" and not child_joints and not x_terms and not y_terms):
                y_plane = next_offset[2] if abs(next_offset[2]) > 1e-12 else next_offset[1]
                bodies_free.append((bname, mass, next_offset[0], y_plane))
            elif jtype == "fixed" and (x_terms or y_terms):
                x_expr = " + ".join(x_terms) if x_terms else "0 m"
                y_expr = (" + ".join(y_terms) if y_terms else "0 m").replace(" + -", " - ")
                bodies_expr.append((bname, mass, x_expr, y_expr))

        for cj in child_joints:
            c_el = cj.find("child")
            if c_el is not None:
                cname = c_el.attrib.get("link", "")
                if cname in links:
                    _walk(cname, x_terms, y_terms, next_offset, cj)

    for rname in roots:
        _walk(rname, [], [], (0.0, 0.0, 0.0), None)

    lines: list[str] = [
        f'scene "Imported URDF model: {robot_name}"',
        f'  description "Rigid-body system imported from URDF {Path(path).name}."',
        '  no_evidence "imported URDF mechanical specification"',
        "",
    ]

    if coords:
        lines.extend(
            [
                "tier 10",
                "",
                "axes 2",
                "step 0.001 s",
                "planet earth",
                "theory newtonian",
                "",
            ]
        )
        for cname, start, rate in coords:
            lines.extend(
                [
                    f"coordinate {cname}",
                    f"  start {_fmt_float(start)} rad",
                    f"  rate {_fmt_float(rate)} rad/s",
                ]
            )
        for bname, mass, x_expr, y_expr in bodies_expr:
            lines.extend(
                [
                    f"body {bname}",
                    f"  mass {_fmt_float(mass)} kg",
                    f"  place = ({x_expr}, {y_expr})",
                ]
            )
        lines.extend(["", f"stop at {_fmt_float(stop_time)} s", ""])
    elif bodies_free:
        lines.extend(
            [
                "axes 2",
                "tier 0",
                "step 0.001 s",
                "planet earth",
                "",
            ]
        )
        for bname, mass, x0, y0 in bodies_free:
            lines.extend(
                [
                    f"body {bname}",
                    f"  mass {_fmt_float(mass)} kg",
                    f"  place ({_fmt_float(x0)}, {_fmt_float(y0)}) m",
                    "  velocity (0.0, 0.0) m/s",
                    "",
                ]
            )
        lines.append(f"stop at {_fmt_float(stop_time)} s")
        lines.append("")
    else:
        raise ValueError(f"no rigid bodies found in URDF file {path}")

    return "\n".join(lines)


# =============================================================================
# 6. glTF 2.0 / GLB (.gltf, .glb) pure-Python 3D mesh importer and exporter
# =============================================================================

_GLB_MAGIC = 0x46546C67  # b"glTF"
_GLB_VERSION = 2
_GLB_CHUNK_JSON = 0x4E4F534A  # b"JSON"
_GLB_CHUNK_BIN = 0x004E4942  # b"BIN\x00"

_GLTF_BYTE = 5120
_GLTF_UBYTE = 5121
_GLTF_SHORT = 5122
_GLTF_USHORT = 5123
_GLTF_UINT = 5125
_GLTF_FLOAT = 5126

_GLTF_TYPE_COUNT: dict[str, int] = {
    "SCALAR": 1,
    "VEC2": 2,
    "VEC3": 3,
    "VEC4": 4,
    "MAT2": 4,
    "MAT3": 9,
    "MAT4": 16,
}

_GLTF_COMP_FMT: dict[int, tuple[str, int]] = {
    _GLTF_BYTE: ("b", 1),
    _GLTF_UBYTE: ("B", 1),
    _GLTF_SHORT: ("h", 2),
    _GLTF_USHORT: ("H", 2),
    _GLTF_UINT: ("I", 4),
    _GLTF_FLOAT: ("f", 4),
}


def _ramp_stress_rgb(val: float) -> tuple[float, float, float]:
    """Map scalar stress fraction in [0, 1] to a blue-cyan-amber-red RGB color."""
    x = max(0.0, min(1.0, float(val)))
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


def _ramp_w_rgb(val: float) -> tuple[float, float, float]:
    """Map 4D coordinate fraction in [-1, 1] to a diverging cyan-neutral-gold RGB color."""
    x = max(-1.0, min(1.0, float(val)))
    if x >= 0.0:
        return (0.45 + 0.55 * x, 0.52 + 0.22 * x, 0.62 - 0.52 * x)
    a = -x
    return (0.45 - 0.36 * a, 0.52 + 0.28 * a, 0.62 + 0.38 * a)


def _compute_vertex_normals(
    vertices: Sequence[tuple[float, float, float]],
    triangles: Sequence[tuple[int, int, int]],
) -> list[tuple[float, float, float]]:
    """Compute area-weighted unit vertex normals for a triangle mesh."""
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
    """Extract vertices, triangles, normals, and optional colors from supported mesh types."""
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
            colors = [_ramp_stress_rgb(s / peak) for s in scalars]
        name = str(mesh_or_obj.get("name", "Mesh"))
    elif cls_name == "Mesh4D" and hasattr(mesh_or_obj, "project_stereographic"):
        pts3, w_vals, _edges, tris = mesh_or_obj.project_stereographic()
        vertices = [_as_vec3(p) for p in pts3]
        triangles = [(int(a), int(b), int(c)) for a, b, c in tris]
        peak = max((abs(float(w)) for w in w_vals), default=1.0) or 1.0
        colors = [_ramp_w_rgb(float(w) / peak) for w in w_vals]
    elif cls_name == "TetMesh3D":
        vertices = [_as_vec3(p) for p in mesh_or_obj.positions3()]
        triangles = [(int(a), int(b), int(c)) for a, b, c in mesh_or_obj.surface_triangles]
        if hasattr(mesh_or_obj, "smooth_normals"):
            normals = [_as_vec3(n) for n in mesh_or_obj.smooth_normals()]
        if hasattr(mesh_or_obj, "vertex_stress"):
            stress = [float(s) for s in mesh_or_obj.vertex_stress()]
            peak = max((abs(s) for s in stress), default=1.0) or 1.0
            colors = [_ramp_stress_rgb(s / peak) for s in stress]
    elif cls_name == "ClothMesh3D":
        vertices = [_as_vec3(p) for p in mesh_or_obj.positions3()]
        triangles = [(int(a), int(b), int(c)) for a, b, c in mesh_or_obj.triangles]
        if hasattr(mesh_or_obj, "smooth_normals"):
            normals = [_as_vec3(n) for n in mesh_or_obj.smooth_normals()]
        if hasattr(mesh_or_obj, "vertex_stress"):
            stress = [float(s) for s in mesh_or_obj.vertex_stress()]
            peak = max((abs(s) for s in stress), default=1.0) or 1.0
            colors = [_ramp_stress_rgb(s / peak) for s in stress]
    elif cls_name == "Mesh2D":
        vertices = [(float(p[0]), float(p[1]), 0.0) for p in mesh_or_obj.pos]
        triangles = [(int(a), int(b), int(c)) for a, b, c in mesh_or_obj.triangles]
        if hasattr(mesh_or_obj, "vertex_stress"):
            stress = [float(s) for s in mesh_or_obj.vertex_stress()]
            peak = max((abs(s) for s in stress), default=1.0) or 1.0
            colors = [_ramp_stress_rgb(s / peak) for s in stress]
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
    """Export a 2D/3D/4D mesh or dict to binary glTF 2.0 (`.glb`) or embedded `.gltf`.

    When `compact_surface` is true (default), unreferenced interior vertices are removed and
    triangle indices, normals, and vertex colors are remapped to the compacted surface array.
    """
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
                "target": 34962,  # ARRAY_BUFFER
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
            "target": 34963,  # ELEMENT_ARRAY_BUFFER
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
                        "mode": 4,  # TRIANGLES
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


def _decode_gltf_accessor(
    gltf: Mapping[str, Any],
    buffers: Sequence[bytes],
    acc_index: int,
) -> list[Any]:
    acc = gltf["accessors"][acc_index]
    bv = gltf["bufferViews"][acc["bufferView"]]
    buf = buffers[bv.get("buffer", 0)]
    comp_type = int(acc["componentType"])
    fmt_char, comp_size = _GLTF_COMP_FMT[comp_type]
    n_comp = _GLTF_TYPE_COUNT[acc["type"]]
    count = int(acc["count"])
    stride = int(bv.get("byteStride") or (comp_size * n_comp))
    base_off = int(bv.get("byteOffset", 0)) + int(acc.get("byteOffset", 0))
    scaled = bool(acc.get("normalized", False))

    scale_div = 1.0
    if scaled:
        if comp_type == _GLTF_UBYTE:
            scale_div = 255.0
        elif comp_type == _GLTF_USHORT:
            scale_div = 65535.0
        elif comp_type == _GLTF_BYTE:
            scale_div = 127.0
        elif comp_type == _GLTF_SHORT:
            scale_div = 32767.0

    unpack_fmt = f"<{n_comp}{fmt_char}"
    out: list[Any] = []
    for idx in range(count):
        off = base_off + idx * stride
        vals = struct.unpack_from(unpack_fmt, buf, off)
        if scaled and comp_type != _GLTF_FLOAT:
            vals = tuple(max(-1.0, float(v) / scale_div) for v in vals)
        elif comp_type == _GLTF_FLOAT:
            vals = tuple(float(v) for v in vals)
        out.append(vals[0] if n_comp == 1 else vals)
    return out


def import_glb_mesh(path: str | Path) -> dict[str, Any]:
    """Read a binary glTF 2.0 (`.glb`) or JSON `.gltf` file into a structured mesh dictionary."""
    p = Path(path)
    raw = p.read_bytes()
    buffers: list[bytes] = []
    fmt_tag = "glb"

    if len(raw) >= 12 and struct.unpack_from("<I", raw, 0)[0] == _GLB_MAGIC:
        magic, version, declared_len = struct.unpack_from("<III", raw, 0)
        if magic != _GLB_MAGIC or version != _GLB_VERSION:
            raise ValueError(f"unsupported GLB version {version} in {path}")
        end = min(len(raw), declared_len)
        pos = 12
        gltf: dict[str, Any] | None = None
        while pos + 8 <= end:
            chunk_len, chunk_type = struct.unpack_from("<II", raw, pos)
            pos += 8
            payload = raw[pos : pos + chunk_len]
            pos += chunk_len
            if chunk_type == _GLB_CHUNK_JSON:
                gltf = json.loads(payload.decode("utf-8"))
            elif chunk_type == _GLB_CHUNK_BIN:
                buffers.append(payload)
        if gltf is None:
            raise ValueError(f"missing JSON chunk in GLB file {path}")
    else:
        fmt_tag = "gltf"
        gltf = json.loads(raw.decode("utf-8"))
        for buf_meta in gltf.get("buffers", []):
            uri = str(buf_meta.get("uri", ""))
            if uri.startswith("data:"):
                _, _, b64_part = uri.partition(",")
                buffers.append(base64.b64decode(b64_part))
            elif uri:
                buffers.append((p.parent / uri).read_bytes())
            else:
                buffers.append(b"")

    vertices: list[tuple[float, float, float]] = []
    normals: list[tuple[float, float, float]] = []
    colors: list[tuple[float, float, float]] = []
    triangles: list[tuple[int, int, int]] = []
    has_colors = False
    mesh_name = p.stem

    meshes = gltf.get("meshes", [])
    if meshes:
        mesh_name = str(meshes[0].get("name", mesh_name))

    for mesh in meshes:
        for prim in mesh.get("primitives", []):
            mode = int(prim.get("mode", 4))
            if mode != 4:
                continue
            attrs = prim.get("attributes", {})
            if "POSITION" not in attrs:
                continue
            base_v = len(vertices)
            pos_vals = _decode_gltf_accessor(gltf, buffers, int(attrs["POSITION"]))
            vertices.extend(_as_vec3(v) for v in pos_vals)
            if "NORMAL" in attrs:
                nrm_vals = _decode_gltf_accessor(gltf, buffers, int(attrs["NORMAL"]))
                normals.extend(_as_vec3(n) for n in nrm_vals)
            if "COLOR_0" in attrs:
                has_colors = True
                col_vals = _decode_gltf_accessor(gltf, buffers, int(attrs["COLOR_0"]))
                colors.extend((float(c[0]), float(c[1]), float(c[2])) for c in col_vals)
            if "indices" in prim:
                idx_vals = _decode_gltf_accessor(gltf, buffers, int(prim["indices"]))
                for k in range(0, len(idx_vals) - 2, 3):
                    triangles.append(
                        (base_v + int(idx_vals[k]), base_v + int(idx_vals[k + 1]), base_v + int(idx_vals[k + 2]))
                    )
            else:
                for k in range(0, len(pos_vals) - 2, 3):
                    triangles.append((base_v + k, base_v + k + 1, base_v + k + 2))

    if len(normals) != len(vertices):
        normals = _compute_vertex_normals(vertices, triangles)
    if has_colors and len(colors) != len(vertices):
        has_colors = False

    bmin, bmax = (0.0, 0.0, 0.0), (0.0, 0.0, 0.0)
    if vertices:
        bx = _bbox(vertices)
        bmin, bmax = (bx[0], bx[1], bx[2]), (bx[3], bx[4], bx[5])

    return {
        "format": fmt_tag,
        "name": mesh_name,
        "vertices": vertices,
        "triangles": triangles,
        "normals": normals,
        "colors": colors if has_colors else None,
        "bounds": {"min": bmin, "max": bmax},
    }


# =============================================================================
# 7. STEP (.step / .stp) CAD-to-Mesh bridge via Gmsh
# =============================================================================


def _find_gmsh_binary() -> str:
    found = shutil.which("gmsh")
    if found:
        return found
    fallback = Path("/opt/homebrew/bin/gmsh")
    if fallback.is_file():
        return str(fallback)
    raise FileNotFoundError(
        "gmsh executable is required for STEP CAD meshing; install gmsh or add it to PATH"
    )


def import_step_cad(
    path: str | Path,
    *,
    dim: int = 2,
    lc: float | None = None,
) -> dict[str, Any]:
    """Mesh a CAD `.step`/`.stp` file via `gmsh` into `.msh` v4.1 and parse via `import_gmsh_msh`."""
    step_path = Path(path)
    if not step_path.is_file():
        raise FileNotFoundError(f"STEP file does not exist: {step_path}")
    mesh_dim = int(dim)
    if mesh_dim not in (2, 3):
        raise ValueError(f"dim must be 2 or 3 for STEP meshing, got {dim!r}")
    if lc is not None and float(lc) <= 0.0:
        raise ValueError(f"lc must be positive when provided, got {lc!r}")

    gmsh_bin = _find_gmsh_binary()
    with tempfile.TemporaryDirectory(prefix="pe_step_") as tmpdir:
        out_msh = Path(tmpdir) / f"{step_path.stem}.msh"
        cmd = [
            gmsh_bin,
            str(step_path),
            f"-{mesh_dim}",
            "-format",
            "msh41",
            "-nopopup",
        ]
        if lc is not None:
            cmd.extend(["-clmax", _fmt_float(float(lc))])
        cmd.extend(["-o", str(out_msh)])
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if proc.returncode != 0 or not out_msh.is_file():
            tail = ((proc.stderr or "") + "\n" + (proc.stdout or "")).strip()[-800:]
            raise RuntimeError(
                f"gmsh failed to mesh {step_path} (exit {proc.returncode}): {tail}"
            )
        parsed = import_gmsh_msh(out_msh)

    parsed["source_step"] = str(step_path)
    parsed["mesh_dim"] = mesh_dim
    parsed["gmsh_binary"] = gmsh_bin
    if lc is not None:
        parsed["lc"] = float(lc)
    return parsed


def detect_artifact_format(path: str | Path) -> str:
    """Infer an artifact format token from file extension or header content."""
    p = Path(path)
    suffix = p.suffix.lower()
    if suffix == ".msh":
        return "gmsh"
    if suffix == ".vtu":
        return "vtu"
    if suffix == ".vtk":
        return "vtk"
    if suffix == ".xml":
        return "mjcf"
    if suffix == ".urdf":
        return "urdf"
    if suffix == ".glb":
        return "glb"
    if suffix == ".gltf":
        return "gltf"
    if suffix in (".step", ".stp"):
        return "step"
    raw_head = p.read_bytes()[:2048]
    if len(raw_head) >= 4 and struct.unpack_from("<I", raw_head, 0)[0] == _GLB_MAGIC:
        return "glb"
    head = raw_head.decode("utf-8", errors="ignore")
    if "FoamFile" in head and "internalField" in head:
        return "openfoam-field"
    if "$MeshFormat" in head:
        return "gmsh"
    if "<VTKFile" in head:
        return "vtu"
    if "# vtk DataFile" in head:
        return "vtk"
    if "<mujoco" in head:
        return "mjcf"
    if "<robot" in head:
        return "urdf"
    if "ISO-10303-21;" in head:
        return "step"
    raise ValueError(f"cannot infer artifact format for {path}; pass --format explicitly")


def mesh_dict_to_json(mesh: Mapping[str, Any]) -> str:
    """Serialize a mesh or field dict cleanly to JSON."""
    return json.dumps(mesh, indent=2, ensure_ascii=False)
