"""Local HTTP server and PES1 binary trajectory streamer for the browser workbench.

Uses the single-threaded standard-library `http.server.HTTPServer` (A0.49) to expose `simulation.api.sdk`
over JSON and binary `PES1` endpoints while serving `web/workbench/index.html`.

Standard library, `mathematics/`, `physics/`, and `simulation/` only.
"""

from __future__ import annotations

import base64
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import math
from pathlib import Path
import struct
from typing import Any
from urllib.parse import parse_qs, urlparse

from simulation import paths as pe_paths
from simulation.api import assumptions_explorer as explorer_mod, fitting as fitting_mod, sdk
from simulation.epistemic import phase_diagram
from simulation.language import pipeline as lang_pipeline
from simulation.language.analysis import run as lang_run
from simulation.solvers.state import FieldSlot, WorldState

ROOT = pe_paths.repo_root()
WORKBENCH_HTML = pe_paths.workbench_html()
WORLDS_DIR = pe_paths.worlds_dir()


def _as_float(val: Any) -> float:
    while not isinstance(val, (int, float)):
        if hasattr(val, "value"):
            val = val.value
        else:
            return float(val)
    return float(val)


def _downsample_indices(total: int, max_frames: int) -> list[int]:
    if total <= 0:
        return []
    cap = max(2, int(max_frames))
    if total <= cap:
        return list(range(total))
    step = (total - 1) / (cap - 1)
    idx = [int(round(i * step)) for i in range(cap - 1)] + [total - 1]
    seen: set[int] = set()
    out: list[int] = []
    for k in idx:
        if k not in seen:
            seen.add(k)
            out.append(k)
    return out


def _extract_from_emitted(done, max_frames: int) -> list[WorldState]:
    """Convert an emitted `Run` (interval states and observables) into `WorldState` frames."""
    emitted = done.emitted
    obs_names = list(emitted.observables)
    n_total = len(done.states)
    indices = _downsample_indices(n_total, max_frames)
    frames: list[WorldState] = []

    axis_map = {"x": 0, "y": 1, "z": 2, "w": 3}
    pos_slots: dict[str, dict[int, int]] = {}
    vel_slots: dict[str, dict[int, int]] = {}
    for idx, name in enumerate(obs_names):
        parts = name.split(".")
        if len(parts) == 3 and parts[1] in ("x", "v") and parts[2] in axis_map:
            target = pos_slots if parts[1] == "x" else vel_slots
            target.setdefault(parts[0], {})[axis_map[parts[2]]] = idx

    for k in indices:
        st = done.states[k]
        t_val = 0.5 * (float(st[-2]) + float(st[-1]))
        coords: dict[str, list[float]] = {}
        velocities: dict[str, list[float]] = {}
        scalars: dict[str, float] = {}
        seen = done.seen[k] if k < len(done.seen) else None
        if seen is not None and pos_slots:
            for body, axes_idx in pos_slots.items():
                dim = max(axes_idx) + 1
                vec = [0.0] * dim
                for a, oi in axes_idx.items():
                    lo, hi = float(seen[2 * oi]), float(seen[2 * oi + 1])
                    vec[a] = 0.5 * (lo + hi)
                    scalars[f"{body}.x.{a}.radius"] = 0.5 * (hi - lo)
                coords[body] = vec
            for body, axes_idx in vel_slots.items():
                dim = max(axes_idx) + 1
                vec = [0.0] * dim
                for a, oi in axes_idx.items():
                    lo, hi = float(seen[2 * oi]), float(seen[2 * oi + 1])
                    vec[a] = 0.5 * (lo + hi)
                velocities[body] = vec
        else:
            # Record raw generalized state midpoints when body position observables are absent.
            for si, sname in enumerate(emitted.state[:-1]):
                lo, hi = float(st[2 * si]), float(st[2 * si + 1])
                scalars[sname] = 0.5 * (lo + hi)
                scalars[f"{sname}.radius"] = 0.5 * (hi - lo)
        frames.append(WorldState(t=t_val, coords=coords, velocities=velocities, scalars=scalars))
    return frames


def _extract_from_reference(ran, max_frames: int) -> list[WorldState]:
    """Convert a completed reference `Run` into `WorldState` frames across all solver families."""
    scene = getattr(ran, "scene", None)
    if scene is None:
        return []

    # 1. Direct body traces on `Scene._traces`
    traces = getattr(scene, "_traces", {})
    if traces:
        id_to_name: dict[str, str] = {}
        for (kind, label), obj in getattr(ran, "names", {}).items():
            if kind == "body" and isinstance(obj, str):
                id_to_name[obj] = label
        for obj_id, obj in getattr(scene, "_objects", {}).items():
            id_to_name.setdefault(obj_id, getattr(obj, "name", obj_id))
        first_trace = next(iter(traces.values()))
        n_total = len(first_trace.time)
        indices = _downsample_indices(n_total, max_frames)
        frames: list[WorldState] = []
        for k in indices:
            t_val = float(first_trace.time[k])
            coords: dict[str, list[float]] = {}
            velocities: dict[str, list[float]] = {}
            for oid, tr in traces.items():
                if k >= len(tr.time):
                    continue
                bname = id_to_name.get(oid, oid)
                axes = int(tr.axes)
                coords[bname] = [float(tr.column("x", a)[k]) for a in range(axes)]
                velocities[bname] = [float(tr.column("v", a)[k]) for a in range(axes)]
            frames.append(WorldState(t=t_val, coords=coords, velocities=velocities))
        return frames

    # 2. Action / Lagrangian systems on `Scene._lagrangian.records`
    lagr = getattr(scene, "_lagrangian", None)
    records = getattr(lagr, "records", {}) if lagr is not None else {}
    if records:
        first_rec = next(iter(records.values()))
        hist = getattr(first_rec, "history", ())
        indices = _downsample_indices(len(hist), max_frames)
        frames = []
        for k in indices:
            t_val = float(hist[k][0])
            coords = {}
            scalars = {}
            for rname, rec in records.items():
                rhist = getattr(rec, "history", ())
                if k >= len(rhist):
                    continue
                t_i, phase, energy = rhist[k]
                if energy is not None and math.isfinite(float(energy)):
                    scalars[f"{rname}.energy"] = float(energy)
                sys_obj = rec.system
                q_vals = [_as_float(v) for v in phase.q]
                for qi, qv in enumerate(q_vals):
                    scalars[f"{rname}.q{qi}"] = qv
                if hasattr(sys_obj, "places"):
                    try:
                        pts = sys_obj.places(phase.q, t_i)
                    except Exception:  # noqa: BLE001
                        pts = ()
                    names_list = [
                        p.name for p in getattr(getattr(sys_obj, "world", None), "particles", ())
                    ]
                    if not names_list:
                        names_list = [
                            label
                            for (kind, label), obj in getattr(ran, "names", {}).items()
                            if kind == "body" and getattr(obj, "system", None) == rname
                        ]
                    for bi, pt in enumerate(pts):
                        bname = names_list[bi] if bi < len(names_list) else f"{rname}_{bi}"
                        if hasattr(pt, "components"):
                            coords[bname] = [_as_float(c) for c in pt.components]
                        elif isinstance(pt, (list, tuple)):
                            coords[bname] = [_as_float(c) for c in pt]
                        else:
                            coords[bname] = [_as_float(pt)]
            frames.append(WorldState(t=t_val, coords=coords, scalars=scalars))
        return frames

    # 3. Equation / ODE worlds on `Scene._equation_worlds`
    eq_worlds = getattr(scene, "_equation_worlds", None) or {}
    if eq_worlds:
        first_ew = next(iter(eq_worlds.values()))
        trace = getattr(first_ew, "trace", None) or []
        names = list(getattr(first_ew, "diff", None) or ())
        if trace and names:
            indices = _downsample_indices(len(trace), max_frames)
            frames = []
            for k in indices:
                s_val, y_vec = float(trace[k][0]), [float(v) for v in trace[k][1]]
                scalars = {nm: y_vec[i] for i, nm in enumerate(names) if i < len(y_vec)}
                coords = {}
                if len(y_vec) >= 2:
                    coords["state"] = y_vec[:3]
                elif len(y_vec) == 1:
                    coords["state"] = [s_val, y_vec[0]]
                frames.append(WorldState(t=s_val, coords=coords, scalars=scalars))
            return frames

    # 4. Field worlds on `Scene._field_worlds` (export final grid snapshot as a PES1 field frame)
    fworlds = getattr(scene, "_field_worlds", {})
    if fworlds:
        fields_map: dict[str, FieldSlot] = {}
        t_final = _as_float(getattr(scene, "_time", 0.0))
        for fname, fw in fworlds.items():
            grid = getattr(fw, "grid", None)
            n = getattr(fw, "N", 0)
            comps: dict[str, list[float]] = {}
            if hasattr(fw, "f") and hasattr(fw, "components") and n:
                for a, cname in enumerate(fw.components):
                    comps[cname] = [float(x) for x in fw.f[a * n : (a + 1) * n]]
            elif hasattr(fw, "y") and hasattr(fw, "blocks") and n:
                for bi, (bkind, cname) in enumerate(fw.blocks):
                    if bkind == "value":
                        comps[cname] = [float(x) for x in fw.y[bi * n : (bi + 1) * n]]
            if comps:
                fields_map[fname] = FieldSlot(grid=grid, components=comps)
        if fields_map:
            return [WorldState(t=t_final, fields=fields_map)]

    # 5. General pure-Python solver adapters (`scene._general_solvers`)
    gs_map = getattr(scene, "_general_solvers", None) or {}
    if gs_map:
        first_gs = next(iter(gs_map.values()))
        trace = list(getattr(first_gs, "trace", None) or ())
        if trace:
            indices = _downsample_indices(len(trace), max_frames)
            q_lbl, p_lbl = getattr(first_gs, "labels", ("q", "p", "1", "1"))[:2]
            frames = []
            for k in indices:
                t_i, q_i, p_i = trace[k]
                frames.append(
                    WorldState(
                        t=float(t_i),
                        coords={first_gs.name: [float(q_i), float(p_i)]},
                        scalars={q_lbl: float(q_i), p_lbl: float(p_i)},
                    )
                )
            return frames

    return []


def encode_pes1_stream(frames: list[WorldState]) -> bytes:
    """Pack a sequence of `WorldState` frames into a binary stream: uint32 count + [uint32 len, PES1 bytes]*."""
    chunks = [struct.pack("<I", len(frames))]
    for frame in frames:
        blob = frame.to_binary()
        chunks.append(struct.pack("<I", len(blob)))
        chunks.append(blob)
    return b"".join(chunks)


def decode_pes1_stream(data: bytes) -> list[WorldState]:
    """Decode a binary stream written by `encode_pes1_stream` back into `WorldState` frames."""
    if len(data) < 4:
        raise ValueError("PES1 stream too short")
    count = struct.unpack("<I", data[:4])[0]
    pos = 4
    frames: list[WorldState] = []
    for _ in range(count):
        if pos + 4 > len(data):
            raise ValueError("truncated PES1 frame length prefix")
        size = struct.unpack("<I", data[pos : pos + 4])[0]
        pos += 4
        if pos + size > len(data):
            raise ValueError("truncated PES1 frame body")
        frames.append(WorldState.from_binary(data[pos : pos + size]))
        pos += size
    return frames


def _json_response(status: int, payload: Any) -> tuple[int, str, bytes]:
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    return status, "application/json; charset=utf-8", body


def _read_world_safe(rel_path: str) -> tuple[int, str, bytes]:
    if not rel_path or rel_path.startswith("/") or ".." in Path(rel_path).parts:
        return _json_response(400, {"ok": False, "error": "invalid world path"})
    candidate = (ROOT / rel_path).resolve()
    worlds_root = WORLDS_DIR.resolve()
    try:
        candidate.relative_to(worlds_root)
    except ValueError:
        return _json_response(403, {"ok": False, "error": "path outside worlds/ directory"})
    if not candidate.is_file() or candidate.suffix != ".scene":
        return _json_response(404, {"ok": False, "error": f"world file not found: {rel_path}"})
    return _json_response(
        200,
        {
            "ok": True,
            "path": candidate.relative_to(ROOT).as_posix(),
            "source": candidate.read_text(encoding="utf-8"),
        },
    )


def _resolve_folder(file_hint: str) -> Path:
    if file_hint and not file_hint.startswith("<"):
        candidate = (ROOT / file_hint).resolve()
        try:
            candidate.relative_to(WORLDS_DIR.resolve())
            if candidate.parent.is_dir():
                return candidate.parent
        except ValueError:
            pass
    return WORLDS_DIR


MAX_BODY_BYTES = 1_048_576
MAX_SWEEP_EVALS = 256
MAX_UQ_SAMPLES = 512


def _native_codegen_allowed() -> bool:
    import os

    return os.environ.get("PHYSICS_HTTP_ALLOW_NATIVE", "").strip() in ("1", "true", "yes")


def _run_payload(body: dict[str, Any], *, raw_pes1: bool = False) -> tuple[int, str, bytes]:
    source = str(body.get("source", ""))
    file_hint = str(body.get("file", "<workbench>.scene"))
    backend = str(body.get("backend", "reference"))
    if backend in ("c99", "c99-omp") and not _native_codegen_allowed():
        return _json_response(
            403,
            {
                "ok": False,
                "error": f"backend {backend!r} is disabled over HTTP (set PHYSICS_HTTP_ALLOW_NATIVE=1 to opt in)",
            },
        )
    max_frames = max(1, min(1000, int(body.get("max_frames", 240))))
    folder = _resolve_folder(file_hint)
    try:
        res = sdk.run_scene(source, file=file_hint, folder=folder, backend=backend)
    except ValueError as err:
        return _json_response(400, {"ok": False, "error": str(err)})

    frames: list[WorldState] = []
    if res.ok and res._run is not None:
        if backend == "emitted-py":
            frames = _extract_from_emitted(res._run, max_frames)
        else:
            frames = _extract_from_reference(res._run, max_frames)

    stream = encode_pes1_stream(frames)
    if raw_pes1:
        if not res.ok:
            return _json_response(422, res.to_dict())
        return 200, "application/octet-stream", stream

    payload = res.to_dict()
    payload["pes1_frames"] = len(frames)
    payload["pes1_bytes"] = len(stream)
    payload["pes1_stream_b64"] = base64.b64encode(stream).decode("ascii")
    return 200, "application/json; charset=utf-8", json.dumps(payload, ensure_ascii=False).encode("utf-8")


def dispatch_request(method: str, raw_path: str, body_bytes: bytes = b"") -> tuple[int, str, bytes]:
    """Pure in-process HTTP router used by both `HTTPServer` and automated tests."""
    parsed = urlparse(raw_path)
    path = parsed.path
    qs = parse_qs(parsed.query)

    if method == "GET":
        if path in ("/", "/index.html"):
            if not WORKBENCH_HTML.exists():
                return 404, "text/plain; charset=utf-8", b"workbench HTML missing"
            return 200, "text/html; charset=utf-8", WORKBENCH_HTML.read_bytes()
        if path == "/api/health":
            return _json_response(
                200,
                {
                    "ok": True,
                    "engine": "physics-engine",
                    "pes_format": "PES1",
                    "worlds": len(sdk.list_worlds()),
                },
            )
        if path == "/api/worlds":
            category = qs.get("category", [None])[0]
            return _json_response(200, {"ok": True, "worlds": sdk.list_worlds(category=category)})
        if path == "/api/world":
            rel = qs.get("path", [""])[0]
            return _read_world_safe(rel)
        if path == "/api/tree":
            return _json_response(200, {"ok": True, "tree": sdk.theory_tree()})
        if path == "/api/assumptions":
            aid = qs.get("id", [None])[0]
            try:
                if aid:
                    return _json_response(200, {"ok": True, "assumption": sdk.get_assumption(aid)})
                tier = qs.get("tier", [None])[0]
                query = qs.get("query", [None])[0]
                return _json_response(200, {"ok": True, "assumptions": sdk.list_assumptions(tier=tier, query=query)})
            except KeyError as err:
                return _json_response(404, {"ok": False, "error": str(err)})
        if path == "/api/assumption-space":
            return _json_response(200, {"ok": True, **explorer_mod.assumption_space_graph()})
        if path == "/api/datasets":
            key = qs.get("key", [None])[0]
            try:
                if key:
                    return _json_response(200, {"ok": True, "dataset": sdk.get_dataset(key)})
                query = qs.get("query", [None])[0]
                return _json_response(200, {"ok": True, "datasets": sdk.list_datasets(query=query)})
            except KeyError as err:
                return _json_response(404, {"ok": False, "error": str(err)})
        if path == "/api/materials":
            from simulation.datasets import materials as mat_mod

            cat = qs.get("category", [None])[0]
            return _json_response(200, {"ok": True, "materials": mat_mod.list_materials(category=cat)})
        return _json_response(404, {"ok": False, "error": f"unknown endpoint: {path}"})

    if method == "POST":
        try:
            body = json.loads(body_bytes.decode("utf-8") or "{}")
        except (UnicodeDecodeError, json.JSONDecodeError) as err:
            return _json_response(400, {"ok": False, "error": f"invalid JSON payload: {err}"})
        if not isinstance(body, dict):
            return _json_response(400, {"ok": False, "error": "request body must be a JSON object"})

        source = str(body.get("source", ""))
        file_hint = str(body.get("file", "<workbench>.scene"))
        folder = _resolve_folder(file_hint)

        if path == "/api/check":
            return _json_response(200, sdk.compile_scene(source, file=file_hint, folder=folder).to_dict())
        if path == "/api/run":
            return _run_payload(body, raw_pes1=False)
        if path == "/api/run.pes1":
            return _run_payload(body, raw_pes1=True)
        if path == "/api/emit":
            target = str(body.get("target", "python"))
            try:
                res = sdk.emit_scene(source, file=file_hint, folder=folder, target=target)
            except ValueError as err:
                return _json_response(400, {"ok": False, "error": str(err)})
            return _json_response(200, res.to_dict())
        if path == "/api/principles":
            return _json_response(200, sdk.inspect_principles(source, file=file_hint, folder=folder).to_dict())
        if path == "/api/theory":
            prec = body.get("precision")
            res = sdk.infer_theory(
                source,
                file=file_hint,
                folder=folder,
                precision=float(prec) if prec is not None else None,
                verify=bool(body.get("verify", False)),
                adaptive_map=bool(body.get("map", False)),
            )
            return _json_response(200, res.to_dict())
        if path == "/api/compare-universe":
            sched = [
                (float(item["time_s"]), str(item["assumption_id"]), item["value"])
                for item in (body.get("scheduled_bends") or ())
            ]
            res = explorer_mod.compare_universes(
                source,
                file=file_hint,
                folder=folder,
                bends=body.get("bends"),
                scheduled_bends=sched,
                lifts=body.get("lifts") or (),
            )
            return _json_response(200, res)
        if path == "/api/fit":
            try:
                res = fitting_mod.fit_scene(
                    source,
                    body.get("parameters") or {},
                    body.get("targets") or {},
                    backend=str(body.get("backend", "reference")),
                    max_evals=int(body.get("max_evals", 60)),
                    tol=float(body.get("tol", 1e-6)),
                )
            except ValueError as err:
                return _json_response(400, {"ok": False, "error": str(err)})
            return _json_response(200, res.to_dict())
        if path == "/api/optimize":
            from simulation.api import engineering as eng_mod

            raw_params = body.get("params") or {}
            p_map = {k: (float(v[0]), float(v[1]), float(v[2])) for k, v in raw_params.items()}
            try:
                res = eng_mod.optimize_scene(
                    source,
                    params=p_map,
                    target_answer=str(body.get("target_answer", "")),
                    objective=str(body.get("objective", "minimize")),
                    target_value=float(body["target_value"]) if body.get("target_value") is not None else None,
                    max_evals=int(body.get("max_evals", 24)),
                    file=file_hint,
                    folder=folder,
                )
            except ValueError as err:
                return _json_response(400, {"ok": False, "error": str(err)})
            return _json_response(200, res)
        if path == "/api/uq":
            from simulation.api import engineering as eng_mod

            raw_u = body.get("uncertain_params") or {}
            u_map = {k: (float(v[0]), float(v[1])) for k, v in raw_u.items()}
            try:
                res = eng_mod.uq_scene(
                    source,
                    uncertain_params=u_map,
                    samples=int(body.get("samples", 12)),
                    seed=int(body.get("seed", 42)),
                    method=str(body.get("method", "lhs")),
                    file=file_hint,
                    folder=folder,
                )
            except ValueError as err:
                return _json_response(400, {"ok": False, "error": str(err)})
            return _json_response(200, res)
        if path == "/api/certify":
            from simulation.api import engineering as eng_mod

            return _json_response(200, eng_mod.certify_scene(source, file=file_hint, folder=folder))
        if path == "/api/grade":
            from simulation.api import engineering as eng_mod

            return _json_response(
                200, eng_mod.grade_submission(source, body.get("rubric") or {}, file=file_hint, folder=folder)
            )
        if path == "/api/phase":
            from simulation.language.frontend import errors as lang_errors

            checked = lang_pipeline.check(source, file=file_hint, folder=folder)
            sources_map = {file_hint: tuple(source.split("\n"))}
            if checked.errors or checked.form is None:
                err_txt = (
                    lang_errors.format_report(checked.errors, checked.sources or sources_map)
                    if checked.errors
                    else f"not lowered yet: {checked.lowering}"
                )
                code = getattr(checked.errors[0], "code", "ERR") if checked.errors else "LOWER"
                stage = "lex" if code.startswith("E1") else "parse" if code.startswith("E2") else "link" if code.startswith("E3") else "check" if checked.errors else "lower"
                svg = phase_diagram.diagnostic_fault_svg(f"{Path(file_hint).stem}: fault at {stage}", stage, err_txt.splitlines())
                return _json_response(
                    200,
                    {"ok": False, "stage": stage, "panels": [], "svg": svg, "error": err_txt},
                )
            ran = lang_run.run(checked.form, scene_factory=phase_diagram.figure_scene)
            if not ran.ok:
                err_txt = lang_errors.format_report(ran.errors, sources_map)
                svg = phase_diagram.diagnostic_fault_svg(f"{Path(file_hint).stem}: runtime fault", "run", err_txt.splitlines())
                return _json_response(
                    200,
                    {"ok": False, "stage": "run", "panels": [], "svg": svg, "error": err_txt},
                )
            bare = phase_diagram.panels(ran.scene, ran.names, flow=False)
            moving = [p for p in bare if len({(q, v) for _, q, v in p["path"]}) > 1] or bare
            kept = phase_diagram.most_moving(moving)
            names_sel = [p["name"] for p in kept]
            raw_panels = phase_diagram.panels(ran.scene, ran.names, names_sel) if names_sel else []
            out_panels = []
            for p in raw_panels:
                pts = p["path"]
                step = max(1, len(pts) // 250)
                sampled = [[float(t), float(q), float(v)] for t, q, v in pts[::step]]
                if pts and sampled[-1][0] != float(pts[-1][0]):
                    sampled.append([float(pts[-1][0]), float(pts[-1][1]), float(pts[-1][2])])
                out_panels.append(
                    {
                        "name": p["name"],
                        "q_unit": str(p.get("q_unit", "")),
                        "v_unit": str(p.get("v_unit", "")),
                        "path": sampled,
                        "field": [
                            [float(q), float(v), float(dq), float(dv)]
                            for q, v, dq, dv in p.get("field", ())
                        ],
                        "fixed": [
                            {"q": float(q), "v": float(v), "kind": str(kind)}
                            for q, v, kind in p.get("fixed", ())
                        ],
                        "marks": [
                            {"label": str(m[0]), "time": float(m[1]), "q": float(m[2]), "v": float(m[3])}
                            if len(m) >= 4
                            else {"label": str(m[0]), "q": float(m[1]), "v": float(m[2])}
                            for m in p.get("marks", ())
                        ],
                        "note": str(p.get("note", "")),
                    }
                )
            return _json_response(200, {"ok": True, "stage": "run", "panels": out_panels})
        return _json_response(404, {"ok": False, "error": f"unknown endpoint: {path}"})

    return _json_response(405, {"ok": False, "error": f"method {method} unsupported"})


class WorkbenchHandler(BaseHTTPRequestHandler):
    """Single-threaded HTTP request handler forwarding calls to `dispatch_request`.

    Optional enterprise controls (off by default when env vars are unset):
      - `PHYSICS_API_TOKEN`: requires `Authorization: Bearer <token>` or `X-API-Key: <token>` on `/api/*` (except `/api/health`).
      - `PHYSICS_AUDIT_LOG`: appends JSONL request audit records to the specified file path.
    """

    def _authorized(self) -> bool:
        import hmac
        import os

        token = os.environ.get("PHYSICS_API_TOKEN", "").strip()
        if not token or not self.path.startswith("/api/") or self.path == "/api/health":
            return True
        auth = (self.headers.get("Authorization") or "").strip()
        api_key = (self.headers.get("X-API-Key") or "").strip()
        return hmac.compare_digest(auth, f"Bearer {token}") or hmac.compare_digest(api_key, token)

    def _audit(self, method: str, status: int, started: float) -> None:
        import os
        import time

        log_path = os.environ.get("PHYSICS_AUDIT_LOG", "").strip()
        if not log_path:
            return
        rec = {
            "ts": round(time.time(), 3),
            "method": method,
            "path": self.path,
            "status": int(status),
            "remote": self.client_address[0] if self.client_address else "",
            "duration_ms": round((time.perf_counter() - started) * 1000.0, 2),
        }
        p = Path(log_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

    def _finish(self, status: int, content_type: str, payload: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self) -> None:  # noqa: N802
        import time

        t0 = time.perf_counter()
        if not self._authorized():
            status, ctype, payload = _json_response(401, {"ok": False, "error": "unauthorized"})
        else:
            status, ctype, payload = dispatch_request("GET", self.path)
        self._finish(status, ctype, payload)
        self._audit("GET", status, t0)

    def do_POST(self) -> None:  # noqa: N802
        import time

        t0 = time.perf_counter()
        raw_len = self.headers.get("Content-Length", "0")
        try:
            length = int(raw_len)
        except ValueError:
            status, ctype, payload = _json_response(400, {"ok": False, "error": "invalid Content-Length"})
            self._finish(status, ctype, payload)
            self._audit("POST", status, t0)
            return
        if length < 0 or length > MAX_BODY_BYTES:
            status, ctype, payload = _json_response(
                413, {"ok": False, "error": f"request body exceeds {MAX_BODY_BYTES} bytes"}
            )
            self._finish(status, ctype, payload)
            self._audit("POST", status, t0)
            return
        body = self.rfile.read(length) if length > 0 else b""
        if not self._authorized():
            status, ctype, payload = _json_response(401, {"ok": False, "error": "unauthorized"})
        else:
            status, ctype, payload = dispatch_request("POST", self.path, body)
        self._finish(status, ctype, payload)
        self._audit("POST", status, t0)

    def log_message(self, format: str, *args) -> None:  # noqa: A002
        return


def create_server(host: str = "127.0.0.1", port: int = 8765) -> HTTPServer:
    """Create a bound single-threaded `HTTPServer` serving the workbench and API."""
    return HTTPServer((host, int(port)), WorkbenchHandler)


def serve(host: str = "127.0.0.1", port: int = 8765) -> int:
    """Run the workbench HTTP server until interrupted."""
    httpd = create_server(host, port)
    bound_host, bound_port = httpd.server_address[:2]
    print(f"Physics Engine Workbench listening at http://{bound_host}:{bound_port}/", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()
    return 0
