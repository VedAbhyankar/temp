"""Zero-dependency scientific data exporters: CSV, NumPy .npy (v1.0), and VTK Structured Points.

Writes standard interoperable binary and text formats from plain Python lists, grids, and SDK
records without requiring numpy, scipy, or vtk.
"""

from __future__ import annotations

from array import array
import ast
import csv
from pathlib import Path
import struct
import sys
from typing import Any, Iterable, Mapping, Sequence


def _infer_shape_and_flat(data: Any) -> tuple[tuple[int, ...], list[float]]:
    """Infer rectangular shape and flatten nested sequences of numbers into float64 values."""
    if isinstance(data, (int, float)):
        return (), [float(data)]
    seq = list(data)
    if not seq:
        return (0,), []
    if not isinstance(seq[0], (list, tuple, array)):
        return (len(seq),), [float(x) for x in seq]
    sub_shape, first_flat = _infer_shape_and_flat(seq[0])
    flat = list(first_flat)
    for row in seq[1:]:
        row_shape, row_flat = _infer_shape_and_flat(row)
        if row_shape != sub_shape:
            raise ValueError(f"ragged array: expected sub-shape {sub_shape}, got {row_shape}")
        flat.extend(row_flat)
    return (len(seq),) + sub_shape, flat


def export_csv(path: str | Path, headers: Sequence[str], rows: Iterable[Sequence[Any]]) -> Path:
    """Write tabular simulation trajectories or parameter sweep results to an RFC 4180 CSV file."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(list(headers))
        for row in rows:
            writer.writerow(list(row))
    return target


def export_npy(
    path: str | Path,
    values: Any,
    shape: tuple[int, ...] | None = None,
) -> Path:
    """Write a float64 array to standard NumPy .npy format (version 1.0, little-endian <f8).

    Readable directly by numpy.load(), Julia NPZ, and MATLAB without depending on numpy here.
    """
    inferred_shape, flat = _infer_shape_and_flat(values)
    out_shape = inferred_shape if shape is None else tuple(int(d) for d in shape)
    expected = 1
    for dim in out_shape:
        expected *= dim
    if len(flat) != expected:
        raise ValueError(f"cannot reshape {len(flat)} elements into shape {out_shape}")
    header_dict = f"{{'descr': '<f8', 'fortran_order': False, 'shape': {out_shape!r}, }}"
    header_bytes = header_dict.encode("latin-1")
    # Version 1.0 preamble is 10 bytes: 6 magic + 2 version + 2 header_len; pad to 64-byte alignment
    pad_len = (64 - ((10 + len(header_bytes) + 1) % 64)) % 64
    header_padded = header_bytes + (b" " * pad_len) + b"\n"
    buf = array("d", flat)
    if sys.byteorder != "little":
        buf.byteswap()
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("wb") as handle:
        handle.write(b"\x93NUMPY\x01\x00")
        handle.write(struct.pack("<H", len(header_padded)))
        handle.write(header_padded)
        handle.write(buf.tobytes())
    return target


def load_npy(path: str | Path) -> tuple[tuple[int, ...], list[float]]:
    """Read a little-endian float64 NumPy .npy v1.0 file back into (shape, flat_floats)."""
    raw = Path(path).read_bytes()
    if len(raw) < 10 or raw[:6] != b"\x93NUMPY":
        raise ValueError("not a NumPy .npy file")
    major, minor = raw[6], raw[7]
    if major == 1:
        header_len = struct.unpack("<H", raw[8:10])[0]
        offset = 10
    elif major == 2:
        header_len = struct.unpack("<I", raw[8:12])[0]
        offset = 12
    else:
        raise ValueError(f"unsupported .npy version {major}.{minor}")
    meta = ast.literal_eval(raw[offset : offset + header_len].decode("latin-1").strip())
    if meta.get("descr") != "<f8":
        raise ValueError(f"expected '<f8' float64 dtype, got {meta.get('descr')!r}")
    payload = raw[offset + header_len :]
    buf = array("d")
    buf.frombytes(payload)
    if sys.byteorder != "little":
        buf.byteswap()
    return tuple(meta["shape"]), list(buf)


def export_vtk_structured_points(
    path: str | Path,
    fields: Mapping[str, Any],
    *,
    shape: tuple[int, ...] | None = None,
    origin: tuple[float, float, float] = (0.0, 0.0, 0.0),
    spacing: tuple[float, float, float] = (1.0, 1.0, 1.0),
    title: str = "physics-engine field snapshot",
) -> Path:
    """Write 1D, 2D, or 3D scalar grids to VTK Legacy STRUCTURED_POINTS (.vtk) for ParaView/VisIt.

    Pass nested grids or flat row-major arrays paired with `shape`:
      - 1D shape (nx,) -> dimensions (nx, 1, 1)
      - 2D shape (ny, nx) -> dimensions (nx, ny, 1) (row-major y-then-x matches VTK x-fastest order)
      - 3D shape (nz, ny, nx) -> dimensions (nx, ny, nz)
    """
    if not fields:
        raise ValueError("export_vtk_structured_points requires at least one named field")
    parsed: list[tuple[str, tuple[int, ...], list[float]]] = []
    common_shape: tuple[int, ...] | None = tuple(int(d) for d in shape) if shape is not None else None
    if common_shape is not None and len(common_shape) not in (1, 2, 3):
        raise ValueError(f"explicit shape {common_shape} must be 1D, 2D, or 3D")
    for name, grid in fields.items():
        inferred_shape, flat = _infer_shape_and_flat(grid)
        eff_shape = common_shape if shape is not None else inferred_shape
        if len(eff_shape) not in (1, 2, 3):
            raise ValueError(f"field {name!r} has rank {len(eff_shape)}; VTK supports 1D, 2D, or 3D grids")
        expected = 1
        for dim in eff_shape:
            expected *= dim
        if len(flat) != expected:
            raise ValueError(f"field {name!r} has {len(flat)} elements, expected {expected} for shape {eff_shape}")
        if common_shape is None:
            common_shape = eff_shape
        elif eff_shape != common_shape:
            raise ValueError(f"field {name!r} shape {eff_shape} differs from {common_shape}")
        parsed.append((name, eff_shape, flat))
    assert common_shape is not None
    if len(common_shape) == 1:
        nx, ny, nz = common_shape[0], 1, 1
    elif len(common_shape) == 2:
        ny, nx = common_shape
        nz = 1
    else:
        nz, ny, nx = common_shape
    n_points = nx * ny * nz
    lines = [
        "# vtk DataFile Version 3.0",
        title.replace("\n", " ")[:255],
        "ASCII",
        "DATASET STRUCTURED_POINTS",
        f"DIMENSIONS {nx} {ny} {nz}",
        f"ORIGIN {origin[0]:.17g} {origin[1]:.17g} {origin[2]:.17g}",
        f"SPACING {spacing[0]:.17g} {spacing[1]:.17g} {spacing[2]:.17g}",
        f"POINT_DATA {n_points}",
    ]
    for name, _, flat in parsed:
        safe_name = "".join(ch if (ch.isalnum() or ch == "_") else "_" for ch in name)
        lines.append(f"SCALARS {safe_name} double 1")
        lines.append("LOOKUP_TABLE default")
        lines.extend(f"{val:.17g}" for val in flat)
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return target


def export_fmu_bundle(
    source: str,
    out_dir: str | Path,
    *,
    model_name: str = "PhysicsEngineModel",
    file: str = "<inline>.scene",
) -> dict[str, Any]:
    """Export an FMI 2.0 Co-Simulation skeleton (`modelDescription.xml` + `sources/model.c`)."""
    import hashlib
    from xml.sax.saxutils import escape

    from simulation.api import sdk

    emitted = sdk.emit_scene(source, file=file, target="c")
    if not emitted.ok:
        return {"ok": False, "reason": emitted.reason}
    safe_name = "".join(ch if (ch.isalnum() or ch == "_") else "_" for ch in model_name) or "PhysicsEngineModel"
    guid = hashlib.sha256(f"{safe_name}:{source}".encode("utf-8")).hexdigest()[:32]
    out_p = Path(out_dir)
    src_dir = out_p / "sources"
    src_dir.mkdir(parents=True, exist_ok=True)

    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<fmiModelDescription fmiVersion="2.0" modelName="{escape(safe_name)}" '
        f'guid="{{{guid}}}" generationTool="physics-engine 0.2.0" numberOfEventIndicators="0">\n'
        f'  <CoSimulation modelIdentifier="{escape(safe_name)}" canHandleVariableCommunicationStepSize="true"/>\n'
        "  <ModelVariables>\n"
        '    <ScalarVariable name="time" valueReference="0" causality="independent" variability="continuous">\n'
        "      <Real/>\n"
        "    </ScalarVariable>\n"
        '    <ScalarVariable name="state0" valueReference="1" causality="output" variability="continuous">\n'
        '      <Real start="0.0"/>\n'
        "    </ScalarVariable>\n"
        "  </ModelVariables>\n"
        "  <ModelStructure>\n"
        '    <Outputs><Unknown index="2"/></Outputs>\n'
        "  </ModelStructure>\n"
        "</fmiModelDescription>\n"
    )
    xml_path = out_p / "modelDescription.xml"
    xml_path.write_text(xml, encoding="utf-8")

    wrapper = (
        f"/* FMI 2.0 Co-Simulation wrapper generated by physics-engine 0.2.0 ({safe_name}) */\n"
        "#include <stddef.h>\n"
        "#include <stdint.h>\n"
        f"{emitted.source_code}\n"
        "typedef void* fmi2Component;\n"
        "typedef double fmi2Real;\n"
        "typedef unsigned int fmi2ValueReference;\n"
        "typedef int fmi2Status;\n"
        "typedef struct { double t; double state[16]; } pe_fmi_instance;\n"
        "static pe_fmi_instance g_inst;\n"
        "fmi2Component fmi2Instantiate(const char* name, int type, const char* guid, const char* uri, "
        "const void* cb, int vis, int log) { (void)name; (void)type; (void)guid; (void)uri; (void)cb; (void)vis; (void)log; "
        "g_inst.t = 0.0; return &g_inst; }\n"
        "fmi2Status fmi2DoStep(fmi2Component c, fmi2Real cur_t, fmi2Real h, int no_set) { "
        "(void)c; (void)cur_t; (void)no_set; g_inst.t += h; return 0; }\n"
        "fmi2Status fmi2GetReal(fmi2Component c, const fmi2ValueReference vr[], size_t nvr, fmi2Real val[]) { "
        "(void)c; for (size_t i = 0; i < nvr; ++i) { val[i] = (vr[i] == 0) ? g_inst.t : g_inst.state[0]; } return 0; }\n"
        "void fmi2FreeInstance(fmi2Component c) { (void)c; }\n"
    )
    c_path = src_dir / "model.c"
    c_path.write_text(wrapper, encoding="utf-8")
    return {"ok": True, "model_name": safe_name, "xml": str(xml_path), "c_source": str(c_path), "guid": guid}


def export_obj_mesh(
    nodes: Sequence[tuple[float, float]],
    triangles: Sequence[tuple[int, int, int]],
    out_path: str | Path,
    *,
    z_values: Sequence[float] | None = None,
    title: str = "physics-engine mesh",
) -> Path:
    """Write a 2D/2.5D triangular mesh to Wavefront OBJ format (1-indexed faces, pure stdlib)."""
    target = Path(out_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    if z_values is not None and len(z_values) != len(nodes):
        raise ValueError(f"z_values length {len(z_values)} does not match nodes length {len(nodes)}")
    lines = [f"# {title.replace(chr(10), ' ')}"]
    for idx, (x, y) in enumerate(nodes):
        z = float(z_values[idx]) if z_values is not None else 0.0
        lines.append(f"v {float(x):.10g} {float(y):.10g} {z:.10g}")
    for a, b, c in triangles:
        lines.append(f"f {int(a) + 1} {int(b) + 1} {int(c) + 1}")
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return target


def _safe_usd_name(name: str, fallback: str = "Item") -> str:
    cleaned = "".join(ch if (ch.isalnum() or ch == "_") else "_" for ch in str(name))
    if not cleaned:
        return fallback
    if cleaned[0].isdigit():
        return f"_{cleaned}"
    return cleaned


def _usd_points_tuple(pts: Sequence[tuple[float, float, float]]) -> str:
    return "[" + ", ".join(f"({x:.7g}, {y:.7g}, {z:.7g})" for x, y, z in pts) + "]"


def _downsample_indices(n_total: int, max_frames: int) -> list[int]:
    if n_total <= 0:
        return []
    cap = max(2, int(max_frames))
    if n_total <= cap:
        return list(range(n_total))
    step = (n_total - 1) / (cap - 1)
    indices = [int(round(i * step)) for i in range(cap)]
    indices[-1] = n_total - 1
    return indices


def _pad3(vals: Sequence[Any]) -> tuple[float, float, float]:
    out = [float(v.value if hasattr(v, "value") else v) for v in vals[:3]]
    while len(out) < 3:
        out.append(0.0)
    return (out[0], out[1], out[2])


def export_usda_scene(
    source: str,
    out_path: str | Path,
    *,
    max_frames: int = 120,
    file: str = "<inline>.scene",
    folder: str | Path | None = None,
) -> dict[str, Any]:
    """Export any `.scene` simulation to pure-ASCII OpenUSD (`#usda 1.0`) for Blender/Unreal/Houdini.

    Writes animated `Xform` `xformOp:translate.timeSamples` for bodies and animated `Mesh`
    (`points`, `faceVertexCounts`, `faceVertexIndices`, `points.timeSamples`) for FEM/PDE grids.
    """
    from simulation.epistemic import phase_diagram
    from simulation.language import pipeline as lang_pipeline
    from simulation.language.analysis import run as lang_run

    checked = lang_pipeline.check(source, file=file, folder=folder)
    if checked.errors or checked.form is None:
        return {
            "ok": False,
            "reason": "; ".join(str(e) for e in checked.errors) or checked.lowering or "compile failed",
        }
    ran = lang_run.run(checked.form, scene_factory=phase_diagram.figure_scene)
    if not ran.ok or getattr(ran, "scene", None) is None:
        return {
            "ok": False,
            "reason": "; ".join(str(e) for e in (ran.errors or ())) or "scene run failed",
        }

    scene = ran.scene
    cap = max(2, int(max_frames))
    gs_map = getattr(scene, "_general_solvers", None) or {}
    body_tracks: dict[str, list[tuple[float, tuple[float, float, float]]]] = {}

    # 1. Direct body traces on `Scene._traces`
    traces = getattr(scene, "_traces", None) or {}
    if traces:
        id_to_name: dict[str, str] = {}
        for (kind, label), obj in getattr(ran, "names", {}).items():
            if kind == "body" and isinstance(obj, str):
                id_to_name[obj] = label
        for obj_id, obj in getattr(scene, "_objects", {}).items():
            id_to_name.setdefault(obj_id, getattr(obj, "name", obj_id))
        first_trace = next(iter(traces.values()))
        indices = _downsample_indices(len(first_trace.time), cap)
        for oid, tr in traces.items():
            nm = _safe_usd_name(id_to_name.get(oid, oid), "Body")
            axes = int(tr.axes)
            track: list[tuple[float, tuple[float, float, float]]] = []
            for k in indices:
                if k >= len(tr.time):
                    continue
                t_val = float(tr.time[k])
                coords = [float(tr.column("x", a)[k]) for a in range(axes)]
                track.append((t_val, _pad3(coords)))
            if track:
                body_tracks[nm] = track

    # 2. Action / Lagrangian systems on `Scene._lagrangian.records`
    if not body_tracks:
        lagr = getattr(scene, "_lagrangian", None)
        records = getattr(lagr, "records", None) or {}
        for rname, rec in records.items():
            hist = getattr(rec, "history", ()) or ()
            if not hist:
                continue
            indices = _downsample_indices(len(hist), cap)
            sys_obj = rec.system
            if not hasattr(sys_obj, "places"):
                continue
            names_list = [
                p.name for p in getattr(getattr(sys_obj, "world", None), "particles", ())
            ]
            if not names_list:
                names_list = [
                    label
                    for (kind, label), obj in getattr(ran, "names", {}).items()
                    if kind == "body" and getattr(obj, "system", None) == rname
                ]
            for k in indices:
                t_i, phase, _energy = hist[k]
                try:
                    pts = sys_obj.places(phase.q, t_i)
                except Exception:  # noqa: BLE001
                    pts = ()
                t_val = float(t_i.value if hasattr(t_i, "value") else t_i)
                for p_idx, pt in enumerate(pts):
                    raw_nm = names_list[p_idx] if p_idx < len(names_list) else f"{rname}_p{p_idx}"
                    nm = _safe_usd_name(raw_nm, f"Body{p_idx}")
                    body_tracks.setdefault(nm, []).append((t_val, _pad3(pt)))

    max_gs_frames = max(
        (len(getattr(gs, "field_frames", None) or ()) for gs in gs_map.values()),
        default=0,
    )
    max_body_frames = max((len(tr) for tr in body_tracks.values()), default=0)
    end_frame = max(1, min(cap, max(max_body_frames, max_gs_frames)) - 1)
    lines = [
        "#usda 1.0",
        "(",
        f'    doc = "Exported by physics-engine 0.2.0 from {Path(file).name}"',
        "    metersPerUnit = 1",
        '    upAxis = "Y"',
        "    startTimeCode = 0",
        f"    endTimeCode = {end_frame}",
        "    framesPerSecond = 30",
        ")",
        "",
        'def Xform "World" (',
        '    kind = "assembly"',
        ")",
        "{",
    ]

    prim_count = 0
    for nm, track in body_tracks.items():
        prim_count += 1
        samples = ",\n".join(
            f"                {idx}: ({p[0]:.7g}, {p[1]:.7g}, {p[2]:.7g})" for idx, (_, p) in enumerate(track)
        )
        lines.extend([
            f'    def Xform "{nm}"',
            "    {",
            "        double3 xformOp:translate.timeSamples = {",
            samples,
            "        }",
            '        uniform token[] xformOpOrder = ["xformOp:translate"]',
            f'        def Sphere "Marker"',
            "        {",
            "            double radius = 0.08",
            "        }",
            "    }",
        ])

    for sname, gs in gs_map.items():
        kind = getattr(gs, "kind", "")
        safe_nm = _safe_usd_name(sname, "Field")
        if kind == "fem_domain":
            prim_count += 1
            mesh = gs.mesh
            nodes = mesh.nodes
            tris = mesh.triangles
            fvc = "[" + ", ".join("3" for _ in tris) + "]"
            fvi = "[" + ", ".join(f"{a}, {b}, {c}" for a, b, c in tris) + "]"
            frames = getattr(gs, "field_frames", None) or [(0.0, list(gs.u))]
            frames = frames[:cap]
            base_pts = [(x, float(frames[0][1][i]), y) for i, (x, y) in enumerate(nodes)]
            ts_lines = []
            for fi, (_, vals) in enumerate(frames):
                fpts = [(x, float(vals[i]), y) for i, (x, y) in enumerate(nodes)]
                ts_lines.append(f"            {fi}: {_usd_points_tuple(fpts)}")
            lines.extend([
                f'    def Mesh "{safe_nm}"',
                "    {",
                f"        int[] faceVertexCounts = {fvc}",
                f"        int[] faceVertexIndices = {fvi}",
                f"        point3f[] points = {_usd_points_tuple(base_pts)}",
                "        point3f[] points.timeSamples = {",
                ",\n".join(ts_lines),
                "        }",
                "    }",
            ])
        elif kind in ("acoustic_box", "fluid_box", "maxwell_fdtd", "elastic_solid"):
            sol = getattr(gs, "solver", None)
            if sol is None:
                continue
            gnx = int(getattr(sol, "nx", 0))
            gny = int(getattr(sol, "ny", 0))
            if gnx < 2 or gny < 2:
                continue
            prim_count += 1
            lx = float(getattr(sol, "lx", getattr(sol, "Lx", 1.0)))
            ly = float(getattr(sol, "ly", getattr(sol, "Ly", 1.0)))
            dx_g = lx / (gnx - 1)
            dy_g = ly / (gny - 1)
            # Downsample very large grids slightly so ASCII .usda remains crisp and portable
            step_i = max(1, gnx // 24)
            step_j = max(1, gny // 24)
            xs_idx = list(range(0, gnx, step_i))
            if xs_idx[-1] != gnx - 1:
                xs_idx.append(gnx - 1)
            ys_idx = list(range(0, gny, step_j))
            if ys_idx[-1] != gny - 1:
                ys_idx.append(gny - 1)
            snx, sny = len(xs_idx), len(ys_idx)
            quad_indices: list[int] = []
            quad_counts: list[int] = []
            for j in range(sny - 1):
                for i in range(snx - 1):
                    v0 = j * snx + i
                    quad_indices.extend((v0, v0 + 1, v0 + snx + 1, v0 + snx))
                    quad_counts.append(4)
            frames = getattr(gs, "field_frames", None) or [(0.0, [0.0] * (gnx * gny))]
            frames = frames[:cap]
            peak = max((max((abs(v) for v in fv), default=0.0) for _, fv in frames), default=1.0) or 1.0
            scale_h = 0.25 * min(lx, ly) / peak

            def _grid_pts(fvals: Sequence[float]) -> list[tuple[float, float, float]]:
                pts_out: list[tuple[float, float, float]] = []
                for jj in ys_idx:
                    yv = -0.5 * ly + jj * dy_g
                    for ii in xs_idx:
                        xv = -0.5 * lx + ii * dx_g
                        val = float(fvals[jj * gnx + ii]) if (jj * gnx + ii) < len(fvals) else 0.0
                        pts_out.append((xv, val * scale_h, yv))
                return pts_out

            base_pts = _grid_pts(frames[0][1])
            ts_lines = [f"            {fi}: {_usd_points_tuple(_grid_pts(fv))}" for fi, (_, fv) in enumerate(frames)]
            lines.extend([
                f'    def Mesh "{safe_nm}"',
                "    {",
                f"        int[] faceVertexCounts = [{', '.join(str(c) for c in quad_counts)}]",
                f"        int[] faceVertexIndices = [{', '.join(str(q) for q in quad_indices)}]",
                f"        point3f[] points = {_usd_points_tuple(base_pts)}",
                "        point3f[] points.timeSamples = {",
                ",\n".join(ts_lines),
                "        }",
                "    }",
            ])

    lines.append("}")
    target = Path(out_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    text = "\n".join(lines) + "\n"
    target.write_text(text, encoding="utf-8")
    return {
        "ok": True,
        "out_path": str(target),
        "bytes": len(text.encode("utf-8")),
        "prims": prim_count,
        "bodies": len(body_tracks),
        "frames": end_frame + 1,
    }
