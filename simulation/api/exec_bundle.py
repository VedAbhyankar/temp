"""Turnkey compile-solve-export-visualize bundle engine (`world run`, `world exec`, and `phase_svg`).

Given any `.scene` source or file, compiles and executes the physics program using 100% pure-Python
standard-library modules and writes a single unified output directory with every stage and visual
artifact side by side (verbose=True by default):

- `00_source.scene`: exact raw `.scene` program source;
- `01_tokens.json` .. `07_emitted.{py,txt}`: every compiler stage output when `verbose=True`;
- `08_solution.json` and `solution.json`: structured answers, watches, evidence, conservation, diagnostics;
- `phase.svg`: mandatory directed phase-space portrait (or diagnostic fault diagram on failure);
- `trajectory.csv` and `video_input.json`: exact sampled trajectory/field frames and film metadata used to render video;
- `player.html`: zero-server interactive HTML5 Canvas player with embedded phase diagram, stage inspector, and WebM capture;
- `film.mp4` (plus `microphone.wav` when acoustic probes exist): rendered video when `video=True` or preserved when present;
- `manifest.json` and `README.md`: complete index of every file in the bundle directory.

Imports only the Python standard library and `simulation/`.
"""

from __future__ import annotations

import csv
import html
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
from typing import Any

from simulation.api import sdk
from simulation.api.server import _extract_from_reference
from simulation.epistemic import phase_diagram
from simulation.language import pipeline as lang_pipeline
from simulation.language.analysis import run as lang_run
from simulation.language.frontend import errors as lang_errors
from simulation.observables import audio as audio_mod

_W, _H = 440, 330
_LEFT, _TOP, _RIGHT, _BOTTOM, _NOTE = 66, 34, 16, 50, 30
_PATH_COL = "#1d5fc8"
_FLOW_COL = "#a7b0bb"
_SEP_COL = "#c0392b"
_MARK_COL = "#c2185b"
_START_COL = "#17734a"
_INK = "#1b1f24"
_FAINT = "#5a6470"


def _ticks(lo: float, hi: float, count: int = 5) -> list[tuple[float, str]]:
    span = max((hi - lo) / max(count, 1), 1e-12)
    p = 10.0 ** math.floor(math.log10(span))
    step = next(m * p for m in (1, 2, 5, 10) if m * p >= span)
    v = math.ceil(lo / step - 1e-9) * step
    out: list[tuple[float, str]] = []
    while v <= hi + 1e-9 * step and len(out) < 20:
        out.append((v, _fmt_num(v, step)))
        v += step
    return out


def _fmt_num(v: float, step: float | None = None) -> str:
    if v == 0.0 or abs(v) < 1e-12 * (step or 1.0):
        return "0"
    if abs(v) >= 1e4 or abs(v) < 1e-3:
        m, e = f"{v:.2e}".split("e")
        return f"{m.rstrip('0').rstrip('.')}e{int(e)}".replace("-", "\u2212")
    digits = max(0, -math.floor(math.log10(step))) if step else 3
    return f"{v:.{digits}f}".replace("-", "\u2212")


def _svg_text(
    x: float,
    y: float,
    words: str,
    anchor: str = "start",
    size: int = 11,
    ink: str = _INK,
    weight: str | None = None,
) -> str:
    style = f"fill:{ink};" + (f"font-weight:{weight};" if weight else "")
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" '
        f'font-size="{size}" style="{style}">{html.escape(words)}</text>'
    )


def _svg_arrow(x: float, y: float, dx: float, dy: float, ink: str, width: float = 1.0, head: float = 4.0) -> str:
    mag = math.hypot(dx, dy)
    if mag < 1e-9:
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.2" style="fill:{ink}"/>'
    ux, uy = dx / mag, dy / mag
    x2, y2 = x + dx, y + dy
    ax, ay = x2 - ux * head - uy * head * 0.5, y2 - uy * head + ux * head * 0.5
    bx, by = x2 - ux * head + uy * head * 0.5, y2 - uy * head - ux * head * 0.5
    return (
        f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x2 - ux * head * 0.6:.1f}" y2="{y2 - uy * head * 0.6:.1f}" '
        f'style="stroke:{ink};stroke-width:{width}"/>'
        f'<polygon points="{x2:.1f},{y2:.1f} {ax:.1f},{ay:.1f} {bx:.1f},{by:.1f}" style="fill:{ink}"/>'
    )


def _panel_bounds(panel: dict[str, Any]) -> tuple[float, float, float, float]:
    qs = [q for _, q, _ in panel["path"]] + [q for q, _, _ in panel.get("fixed", ())]
    vs = [v for _, _, v in panel["path"]] + [v for _, v, _ in panel.get("fixed", ())]
    for curve in panel.get("separatrix", ()):
        for q, v in curve:
            qs.append(q)
            vs.append(v)
    q0, q1 = (min(qs), max(qs)) if qs else (-1.0, 1.0)
    v0, v1 = (min(vs), max(vs)) if vs else (-1.0, 1.0)
    dq = max(q1 - q0, 1e-6 * max(abs(q0), abs(q1), 1.0))
    dv = max(v1 - v0, 1e-6 * max(abs(v0), abs(v1), 1.0))
    return q0 - 0.1 * dq, q1 + 0.1 * dq, v0 - 0.12 * dv, v1 + 0.12 * dv


def render_phase_svg(panels: list[dict[str, Any]], title: str) -> str:
    """Render one or more phase-space panels into a standalone publication-grade SVG string."""
    if not panels:
        return phase_diagram.diagnostic_fault_svg(title, "phase", ["No phase-space trajectories recorded."])
    cols = 1 if len(panels) == 1 else 2
    rows = math.ceil(len(panels) / cols)
    pad_top = 34
    cell_h = _H + _NOTE
    width = cols * _W
    height = pad_top + rows * cell_h
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">',
        '<style>text{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;}</style>',
        f'<rect width="{width}" height="{height}" fill="#ffffff"/>',
        _svg_text(14, 22, title, size=14, weight="700"),
    ]
    for idx, panel in enumerate(panels):
        ox = (idx % cols) * _W
        oy = pad_top + (idx // cols) * cell_h
        px0, py0 = ox + _LEFT, oy + _TOP
        pw, ph = _W - _LEFT - _RIGHT, _H - _TOP - _BOTTOM
        q0, q1, v0, v1 = _panel_bounds(panel)

        def sx(q: float) -> float:
            return px0 + (q - q0) / (q1 - q0) * pw

        def sy(v: float) -> float:
            return py0 + ph - (v - v0) / (v1 - v0) * ph

        clip_id = f"clip_{idx}"
        parts.append(f'<defs><clipPath id="{clip_id}"><rect x="{px0}" y="{py0}" width="{pw}" height="{ph}"/></clipPath></defs>')
        parts.append(f'<rect x="{px0}" y="{py0}" width="{pw}" height="{ph}" fill="#fafbfd" stroke="#d5dde6" stroke-width="1"/>')
        parts.append(_svg_text(px0, oy + 20, panel["name"], size=12, weight="700"))

        for tv, lbl in _ticks(q0, q1, 4):
            x = sx(tv)
            parts.append(f'<line x1="{x:.1f}" y1="{py0}" x2="{x:.1f}" y2="{py0 + ph}" stroke="#eef2f6" stroke-width="1"/>')
            parts.append(_svg_text(x, py0 + ph + 15, lbl, anchor="middle", size=10, ink=_FAINT))
        for tv, lbl in _ticks(v0, v1, 4):
            y = sy(tv)
            parts.append(f'<line x1="{px0}" y1="{y:.1f}" x2="{px0 + pw}" y2="{y:.1f}" stroke="#eef2f6" stroke-width="1"/>')
            parts.append(_svg_text(px0 - 7, y + 3.5, lbl, anchor="end", size=10, ink=_FAINT))

        q_lbl = f"{panel.get('q_label', 'q')} ({panel.get('q_unit', '')})" if panel.get("q_unit") else str(panel.get("q_label", "q"))
        v_raw = panel.get("p_label") or panel.get("v_label") or "p"
        v_unit = panel.get("p_unit") or panel.get("v_unit") or ""
        v_lbl = f"{v_raw} ({v_unit})" if v_unit else str(v_raw)
        parts.append(_svg_text(px0 + pw / 2, py0 + ph + 33, q_lbl, anchor="middle", size=10, ink=_INK))
        parts.append(
            f'<text x="{ox + 16:.1f}" y="{py0 + ph / 2:.1f}" text-anchor="middle" font-size="10" '
            f'fill="{_INK}" transform="rotate(-90 {ox + 16:.1f} {py0 + ph / 2:.1f})">{html.escape(v_lbl)}</text>'
        )

        inner = [f'<g clip-path="url(#{clip_id})">']
        for q, v, dq, dv in panel.get("field", ()):
            dx_px = dq / (q1 - q0) * pw
            dy_px = -dv / (v1 - v0) * ph
            mag = math.hypot(dx_px, dy_px)
            if mag > 1e-9:
                scale = min(13.0, max(5.0, mag)) / mag
                inner.append(_svg_arrow(sx(q), sy(v), dx_px * scale, dy_px * scale, _FLOW_COL, 0.9, 3.2))
        for curve in panel.get("separatrix", ()):
            if len(curve) >= 2:
                pts = " ".join(f"{sx(q):.1f},{sy(v):.1f}" for q, v in curve)
                inner.append(f'<polyline points="{pts}" fill="none" stroke="{_SEP_COL}" stroke-width="1.2" stroke-dasharray="4 3"/>')
        pts_raw = panel["path"]
        if len(pts_raw) >= 2:
            step = max(1, len(pts_raw) // 360)
            sub = list(pts_raw[::step])
            if sub[-1] != pts_raw[-1]:
                sub.append(pts_raw[-1])
            poly = " ".join(f"{sx(q):.1f},{sy(v):.1f}" for _, q, v in sub)
            inner.append(f'<polyline points="{poly}" fill="none" stroke="{_PATH_COL}" stroke-width="2.0"/>')
            for k in range(1, 7):
                bi = int(k * (len(sub) - 1) / 7)
                if 0 < bi < len(sub):
                    x1, y1 = sx(sub[bi - 1][1]), sy(sub[bi - 1][2])
                    x2, y2 = sx(sub[bi][1]), sy(sub[bi][2])
                    dx, dy = x2 - x1, y2 - y1
                    mag = math.hypot(dx, dy)
                    if mag > 1.5:
                        inner.append(_svg_arrow(x2 - dx / mag * 6, y2 - dy / mag * 6, dx / mag * 6, dy / mag * 6, _PATH_COL, 1.4, 4.5))
            inner.append(f'<circle cx="{sx(pts_raw[0][1]):.1f}" cy="{sy(pts_raw[0][2]):.1f}" r="4.0" fill="{_START_COL}" stroke="#fff" stroke-width="1.2"/>')
            inner.append(f'<rect x="{sx(pts_raw[-1][1]) - 3.5:.1f}" y="{sy(pts_raw[-1][2]) - 3.5:.1f}" width="7" height="7" fill="{_PATH_COL}" stroke="#fff" stroke-width="1.2"/>')
        for q, v, kind in panel.get("fixed", ()):
            fill = "#fff" if kind == "saddle" else _SEP_COL
            inner.append(f'<circle cx="{sx(q):.1f}" cy="{sy(v):.1f}" r="3.6" fill="{fill}" stroke="{_SEP_COL}" stroke-width="1.4"/>')
        for mark in panel.get("marks", ()):
            if len(mark) >= 4:
                _, _, mq, mv = mark[:4]
                inner.append(f'<circle cx="{sx(mq):.1f}" cy="{sy(mv):.1f}" r="3.4" fill="{_MARK_COL}"/>')
        inner.append("</g>")
        parts.extend(inner)
        note = str(panel.get("note") or "")
        if note:
            parts.append(_svg_text(px0, oy + _H + 14, note[:72], size=9, ink=_FAINT))
    parts.append("</svg>")
    return "\n".join(parts)


def phase_svg(
    source: str,
    *,
    file: str = "<inline>.scene",
    folder: Path | None = None,
    pairs: list[str] | None = None,
    pre_checked: Any = None,
    pre_ran: Any = None,
) -> dict[str, Any]:
    """Always generate a Phase-Space SVG for `source`, emitting a diagnostic fault diagram on failure."""
    stem = Path(file).stem or "world"
    sources_map = {file: tuple(source.split("\n"))}
    checked = pre_checked if pre_checked is not None else lang_pipeline.check(source, file=file, folder=folder)
    if checked.errors or checked.form is None:
        err_txt = (
            lang_errors.format_report(checked.errors, checked.sources or sources_map)
            if checked.errors
            else f"not lowered yet: {checked.lowering}"
        )
        code = getattr(checked.errors[0], "code", "ERR") if checked.errors else "LOWER"
        stage = (
            "lex"
            if code.startswith("E1")
            else "parse"
            if code.startswith("E2")
            else "link"
            if code.startswith("E3")
            else "check"
            if checked.errors
            else "lower"
        )
        svg = phase_diagram.diagnostic_fault_svg(f"{stem}: fault at {stage}", stage, err_txt.splitlines())
        return {"ok": False, "stage": stage, "panels": 0, "svg": svg, "analytics": None, "error": err_txt}

    title = checked.form.header["title"].text if "title" in checked.form.header else stem
    ran = pre_ran if pre_ran is not None else lang_run.run(checked.form, scene_factory=phase_diagram.figure_scene)
    if not ran.ok:
        err_txt = lang_errors.format_report(ran.errors, sources_map)
        svg = phase_diagram.diagnostic_fault_svg(f"{stem}: runtime fault", "run", err_txt.splitlines())
        return {"ok": False, "stage": "run", "panels": 0, "svg": svg, "analytics": None, "error": err_txt}

    bare = phase_diagram.panels(ran.scene, ran.names, flow=False)
    moving = [p for p in bare if len({(q, v) for _, q, v in p["path"]}) > 1] or bare
    sel = pairs if pairs else [p["name"] for p in phase_diagram.most_moving(moving)]
    found = phase_diagram.panels(ran.scene, ran.names, sel) if sel else []
    svg = render_phase_svg(found, f"{stem}: {title}")
    analytics: dict[str, Any] | None = None
    try:
        raw_analytics = phase_diagram.analyze_panels(found, label=stem)
        if isinstance(raw_analytics, dict):
            analytics = raw_analytics
    except (ValueError, ArithmeticError, TypeError, KeyError, IndexError):
        analytics = None
    return {"ok": True, "stage": "run", "panels": len(found), "svg": svg, "analytics": analytics, "error": None}


def _write_trajectory_csv(frames: list[Any], out_path: Path) -> int:
    if not frames:
        out_path.write_text("t\n", encoding="utf-8")
        return 0
    coord_cols: list[tuple[str, int]] = []
    vel_cols: list[tuple[str, int]] = []
    scalar_cols: list[str] = []
    seen_c: set[tuple[str, int]] = set()
    seen_v: set[tuple[str, int]] = set()
    seen_s: set[str] = set()
    axis_names = ("x", "y", "z", "w")
    for fr in frames:
        for body, vec in sorted(fr.coords.items()):
            for a in range(len(vec)):
                if (body, a) not in seen_c:
                    seen_c.add((body, a))
                    coord_cols.append((body, a))
        for body, vec in sorted(fr.velocities.items()):
            for a in range(len(vec)):
                if (body, a) not in seen_v:
                    seen_v.add((body, a))
                    vel_cols.append((body, a))
        for sk in sorted(fr.scalars.keys()):
            if sk not in seen_s:
                seen_s.add(sk)
                scalar_cols.append(sk)

    header = (
        ["t"]
        + [f"{b}.{axis_names[a] if a < 4 else a}" for b, a in coord_cols]
        + [f"{b}.v.{axis_names[a] if a < 4 else a}" for b, a in vel_cols]
        + scalar_cols
    )
    with out_path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        for fr in frames:
            row: list[Any] = [fr.t]
            for b, a in coord_cols:
                vec = fr.coords.get(b)
                row.append(vec[a] if vec is not None and a < len(vec) else "")
            for b, a in vel_cols:
                vec = fr.velocities.get(b)
                row.append(vec[a] if vec is not None and a < len(vec) else "")
            for sk in scalar_cols:
                row.append(fr.scalars.get(sk, ""))
            w.writerow(row)
    return len(frames)


_FIELD_LABELS = {
    "fluid_box": ("vorticity (1/s)", True),
    "fluid_box_3d": ("vorticity midplane (1/s)", False),
    "reacting_flow_3d": ("pressure midplane (Pa)", False),
    "elasticity_fem3d": ("von Mises stress (Pa)", False),
    "nonlinear_fem3d": ("von Mises stress (Pa)", False),
    "unstructured_cfd_3d": ("speed midplane (m/s)", False),
    "gpu_compute": ("GPU kernel field", False),
    "acoustic_box": ("pressure (Pa)", True),
    "acoustic_3d": ("pressure midplane (Pa)", True),
    "maxwell_fdtd": ("Ez (V/m)", True),
    "elastic_solid": ("speed (m/s)", False),
    "gpe_field": ("|psi|^2 density", False),
    "dirac_field": ("|psi|^2 spinor density", False),
    "bssn_spacetime": ("radial lapse alpha(r)", False),
    "plasma_mhd": ("By (T)", True),
    "vlasov_plasma": ("f(x, v)", False),
    "field_world": ("field amplitude", True),
}


def _extract_solid_mask(sol: Any, nx: int, ny: int) -> list[int] | None:
    n = nx * max(1, ny)
    for attr in ("solid_mask", "solid", "pec_mask"):
        raw = getattr(sol, attr, None)
        if raw is not None and len(raw) == n:
            mask = [1 if bool(v) else 0 for v in raw]
            return mask if any(mask) else None
    return None



def _to_float_q(val: Any) -> float:
    while not isinstance(val, (int, float)):
        if hasattr(val, "value"):
            val = val.value
        else:
            return float(val)
    return float(val)


def _compute_gauge_plaquette_grid(ge: Any) -> list[float]:
    """Compute a 2D `side x side` local Wilson plaquette density map from a `GaugeEnsemble`."""
    import cmath

    side = max(1, int(getattr(ge, "side", 1) or 1))
    n_sites = side * side
    U = getattr(ge, "U", None)
    group = str(getattr(ge, "group", "u1")).lower()
    if not U or len(U) < 2:
        plaqs = getattr(ge, "plaquettes", None) or [0.5]
        base = float(plaqs[-1])
        return [base] * n_sites
    ux, uy = U[0], U[1]
    grid: list[float] = [0.0] * n_sites

    def _u_mul(a: Any, b: Any, adj_b: bool = False) -> Any:
        if isinstance(a, (int, float)) and isinstance(b, (int, float)):
            return float(a) * (float(b) if not adj_b else -float(b))
        if isinstance(a, complex) and isinstance(b, complex):
            return a * (b.conjugate() if adj_b else b)
        if isinstance(a, tuple) and len(a) == 4 and isinstance(b, tuple) and len(b) == 4:
            a0, a1, a2, a3 = a
            b0, b1, b2, b3 = (b[0], -b[1], -b[2], -b[3]) if adj_b else b
            return (
                a0 * b0 - a1 * b1 - a2 * b2 - a3 * b3,
                a0 * b1 + a1 * b0 + a2 * b3 - a3 * b2,
                a0 * b2 - a1 * b3 + a2 * b0 + a3 * b1,
                a0 * b3 + a1 * b2 - a2 * b1 + a3 * b0,
            )
        return None

    for j in range(side):
        jn = (j + 1) % side
        for i in range(side):
            in_ = (i + 1) % side
            s0 = j * side + i
            sx = j * side + in_
            sy = jn * side + i
            if s0 >= len(ux) or sx >= len(uy) or sy >= len(ux) or s0 >= len(uy):
                continue
            a, b, c, d = ux[s0], uy[sx], ux[sy], uy[s0]
            if group == "u1" and all(isinstance(v, (int, float)) for v in (a, b, c, d)):
                grid[s0] = math.cos(float(a) + float(b) - float(c) - float(d))
            elif group.startswith("z") and all(isinstance(v, (int, float)) for v in (a, b, c, d)):
                if group == "z2":
                    grid[s0] = float(a) * float(b) * float(c) * float(d)
                else:
                    n_ord = int(group[1:]) if group[1:].isdigit() else 2
                    ang = 2.0 * math.pi * (float(a) + float(b) - float(c) - float(d)) / max(1, n_ord)
                    grid[s0] = math.cos(ang)
            elif all(isinstance(v, complex) for v in (a, b, c, d)):
                p_val = a * b * c.conjugate() * d.conjugate()
                grid[s0] = float(p_val.real)
            elif all(isinstance(v, tuple) and len(v) == 4 for v in (a, b, c, d)):
                p1 = _u_mul(a, b, False)
                p2 = _u_mul(p1, c, True)
                p3 = _u_mul(p2, d, True)
                grid[s0] = float(p3[0]) if p3 is not None else 0.0
            elif all(isinstance(v, (list, tuple)) and len(v) == 9 for v in (a, b, c, d)):
                # 3x3 SU(3) flattened row-major complex matrix
                def _m3_mul(x: Any, y: Any, adj_y: bool = False) -> list[complex]:
                    out = [0j] * 9
                    for r in range(3):
                        for col in range(3):
                            acc = 0j
                            for m in range(3):
                                yv = y[col * 3 + m].conjugate() if adj_y else y[m * 3 + col]
                                acc += x[r * 3 + m] * yv
                            out[r * 3 + col] = acc
                    return out

                p1 = _m3_mul(list(a), list(b), False)
                p2 = _m3_mul(p1, list(c), True)
                p3 = _m3_mul(p2, list(d), True)
                grid[s0] = float((p3[0] + p3[4] + p3[8]).real / 3.0)
            else:
                # Generic fallback: normalized real part of link value
                try:
                    grid[s0] = float(cmath.phase(complex(a)))
                except Exception:  # noqa: BLE001
                    grid[s0] = 0.0
    return grid


def _simulate_lattice_blocks_pair(
    left_path: Path, right_path: Path, *, max_frames: int = 120
) -> dict[str, Any] | None:
    """Fast pure-Python float64 simulation of two sibling spring-lattice collision `.scene` files."""
    if not left_path.is_file() or not right_path.is_file():
        return None

    def _run_one(scene_path: Path) -> dict[str, Any] | None:
        checked = lang_pipeline.check(scene_path.read_text(encoding="utf-8"), file=str(scene_path), folder=scene_path.parent)
        if checked.form is None:
            return None
        is_taxicab = False
        dt = 0.0002
        t_stop = 0.9
        bodies_list: list[str] = []
        body_idx: dict[str, int] = {}
        mass: list[float] = []
        px: list[float] = []
        py: list[float] = []
        vx: list[float] = []
        vy: list[float] = []
        springs: list[tuple[int, int, float, float]] = []
        dashpots: list[tuple[int, int, float]] = []
        contacts: list[tuple[int, int, float, float, float, float]] = []
        for call in checked.form.calls:
            m = call.method
            if m == "bend":
                is_taxicab = True
            elif m == "set_step_size" and "dt" in call.args:
                dt = _to_float_q(call.args["dt"].value)
            elif m == "stop_at_time" and "time" in call.args:
                t_stop = _to_float_q(call.args["time"].value)
            elif m == "add_body":
                nm = str(call.args["name"].value.text)
                body_idx[nm] = len(bodies_list)
                bodies_list.append(nm)
                mass.append(_to_float_q(call.args["mass"].value))
                xc = call.args["x"].value.components
                vc = call.args["v"].value.components
                px.append(_to_float_q(xc[0]))
                py.append(_to_float_q(xc[1]))
                vx.append(_to_float_q(vc[0]))
                vy.append(_to_float_q(vc[1]))
            elif m == "add_spring":
                i = body_idx[call.args["first_id"].value.name]
                j = body_idx[call.args["second_id"].value.name]
                k = _to_float_q(call.args["stiffness"].value)
                l0 = _to_float_q(call.args["rest_length"].value)
                springs.append((i, j, k, l0))
            elif m == "add_dashpot":
                i = body_idx[call.args["first_id"].value.name]
                j = body_idx[call.args["second_id"].value.name]
                c = _to_float_q(call.args["damping"].value)
                dashpots.append((i, j, c))
            elif m == "add_contact_spring":
                i = body_idx[call.args["first_id"].value.name]
                j = body_idx[call.args["second_id"].value.name]
                reach = _to_float_q(call.args["reach"].value)
                k = _to_float_q(call.args["stiffness"].value)
                mu = _to_float_q(call.args["friction"].value) if "friction" in call.args else 0.0
                creep = _to_float_q(call.args["creep"].value) if "creep" in call.args else 0.1
                contacts.append((i, j, reach, k, mu, creep))
        n = len(bodies_list)
        if n == 0 or dt <= 0.0:
            return None
        inv_m = [1.0 / max(1e-12, mv) for mv in mass]
        n_steps = max(1, min(12000, int(round(t_stop / dt))))
        sample_every = max(1, n_steps // max(2, max_frames - 1))
        e0 = sum(0.5 * mass[i] * (vx[i] * vx[i] + vy[i] * vy[i]) for i in range(n))
        for i, j, k, l0 in springs:
            dx, dy = px[j] - px[i], py[j] - py[i]
            d = (abs(dx) + abs(dy)) if is_taxicab else math.hypot(dx, dy)
            e0 += 0.5 * k * (d - l0) ** 2

        times_out: list[float] = []
        pos_out: list[list[list[float]]] = []
        strain_out: list[list[float]] = []
        ke_out: list[float] = []
        pe_out: list[float] = []
        contact_cnt_out: list[int] = []
        fx = [0.0] * n
        fy = [0.0] * n

        def _forces() -> tuple[float, int, list[float]]:
            for idx_z in range(n):
                fx[idx_z] = 0.0
                fy[idx_z] = 0.0
            pe = 0.0
            strains: list[float] = []
            for i, j, k, l0 in springs:
                dx, dy = px[j] - px[i], py[j] - py[i]
                if is_taxicab:
                    d = abs(dx) + abs(dy)
                    if d > 1e-12:
                        sx = 1.0 if dx >= 0.0 else -1.0
                        sy = 1.0 if dy >= 0.0 else -1.0
                        ext = d - l0
                        f_mag = k * ext
                        fx[i] += f_mag * sx
                        fy[i] += f_mag * sy
                        fx[j] -= f_mag * sx
                        fy[j] -= f_mag * sy
                        pe += 0.5 * k * ext * ext
                        strains.append(abs(ext) / max(1e-9, l0))
                    else:
                        strains.append(0.0)
                else:
                    d = math.hypot(dx, dy)
                    if d > 1e-12:
                        ext = d - l0
                        f_fac = k * ext / d
                        fx[i] += f_fac * dx
                        fy[i] += f_fac * dy
                        fx[j] -= f_fac * dx
                        fy[j] -= f_fac * dy
                        pe += 0.5 * k * ext * ext
                        strains.append(abs(ext) / max(1e-9, l0))
                    else:
                        strains.append(0.0)
            for i, j, c in dashpots:
                dx, dy = px[j] - px[i], py[j] - py[i]
                dvx, dvy = vx[j] - vx[i], vy[j] - vy[i]
                if is_taxicab:
                    d = abs(dx) + abs(dy)
                    if d > 1e-12:
                        sx = 1.0 if dx >= 0.0 else -1.0
                        sy = 1.0 if dy >= 0.0 else -1.0
                        vr = dvx * sx + dvy * sy
                        fc = c * vr
                        fx[i] += fc * sx
                        fy[i] += fc * sy
                        fx[j] -= fc * sx
                        fy[j] -= fc * sy
                else:
                    d = math.hypot(dx, dy)
                    if d > 1e-12:
                        nx, ny = dx / d, dy / d
                        fc = c * (dvx * nx + dvy * ny)
                        fx[i] += fc * nx
                        fy[i] += fc * ny
                        fx[j] -= fc * nx
                        fy[j] -= fc * ny
            c_hits = 0
            for i, j, reach, k, mu, creep in contacts:
                dx, dy = px[j] - px[i], py[j] - py[i]
                d = (abs(dx) + abs(dy)) if is_taxicab else math.hypot(dx, dy)
                if d < reach and d > 1e-12:
                    c_hits += 1
                    pen = reach - d
                    if is_taxicab:
                        nx = 1.0 if dx >= 0.0 else -1.0
                        ny = 1.0 if dy >= 0.0 else -1.0
                        n_len = math.sqrt(nx * nx + ny * ny)
                        nx, ny = nx / n_len, ny / n_len
                    else:
                        nx, ny = dx / d, dy / d
                    fn = k * pen
                    fx[i] -= fn * nx
                    fy[i] -= fn * ny
                    fx[j] += fn * nx
                    fy[j] += fn * ny
                    pe += 0.5 * k * pen * pen
                    if mu > 0.0:
                        tx, ty = -ny, nx
                        vt = (vx[j] - vx[i]) * tx + (vy[j] - vy[i]) * ty
                        ft = mu * fn * math.tanh(vt / max(1e-6, creep))
                        fx[i] += ft * tx
                        fy[i] += ft * ty
                        fx[j] -= ft * tx
                        fy[j] -= ft * ty
            return pe, c_hits, strains

        pe_cur, ch_cur, st_cur = _forces()
        for step in range(n_steps + 1):
            if step % sample_every == 0 or step == n_steps:
                ke_cur = sum(0.5 * mass[i] * (vx[i] * vx[i] + vy[i] * vy[i]) for i in range(n))
                times_out.append(round(step * dt, 6))
                pos_out.append([[round(px[i], 5), round(py[i], 5)] for i in range(n)])
                strain_out.append([round(s, 4) for s in st_cur])
                ke_out.append(round(ke_cur, 5))
                pe_out.append(round(pe_cur, 5))
                contact_cnt_out.append(ch_cur)
            if step == n_steps:
                break
            half = 0.5 * dt
            for i in range(n):
                vx[i] += fx[i] * inv_m[i] * half
                vy[i] += fy[i] * inv_m[i] * half
                px[i] += vx[i] * dt
                py[i] += vy[i] * dt
            pe_cur, ch_cur, st_cur = _forces()
            for i in range(n):
                vx[i] += fx[i] * inv_m[i] * half
                vy[i] += fy[i] * inv_m[i] * half

        return {
            "label": "TAXICAB |DX|+|DY|" if is_taxicab else "EUCLID SQRT(DX^2+DY^2)",
            "bodies": bodies_list,
            "bonds": [(i, j) for i, j, _, _ in springs],
            "times": times_out,
            "pos": pos_out,
            "strain": strain_out,
            "ke": ke_out,
            "pe": pe_out,
            "e0": round(e0, 5),
            "contacts": contact_cnt_out,
        }

    left = _run_one(left_path)
    right = _run_one(right_path)
    if left is None or right is None:
        return None
    return {"left": left, "right": right}


def _extract_extra_frames(
    ran_obj: Any, form: Any, folder: Path | None, *, max_frames: int = 180
) -> tuple[list[Any], dict[str, Any] | None]:
    """Extract renderable `WorldState` frames for gauge, Saha, kinematic, rigid-body, and split worlds."""
    from simulation.api.server import WorldState, _downsample_indices

    scene = getattr(ran_obj, "scene", None) if ran_obj is not None else None
    if scene is not None:
        # A. Lattice gauge ensembles (`_field_worlds` with `plaquettes`)
        fw_map = getattr(scene, "_field_worlds", None) or {}
        for gname, ge in fw_map.items():
            plaqs = getattr(ge, "plaquettes", None)
            if plaqs:
                acts = getattr(ge, "actions", None) or [0.0] * len(plaqs)
                idxs = _downsample_indices(len(plaqs), max_frames)
                frames_g = [
                    WorldState(
                        t=float(k),
                        coords={},
                        velocities={},
                        scalars={
                            "plaquette": float(plaqs[k]),
                            "action": float(acts[k]) if k < len(acts) else 0.0,
                        },
                    )
                    for k in idxs
                ]
                return frames_g, None

        # B. Equation worlds (`_equation_worlds` e.g. SAHA_HALF_IONISED)
        ew_map = getattr(scene, "_equation_worlds", None) or {}
        for ename, ew in ew_map.items():
            tr = getattr(ew, "trace", None)
            if tr:
                ind_lbl = str(getattr(ew, "independent", "s") or "s")
                alg_names = list(getattr(ew, "alg", ()) or ())
                dep_lbl = str(alg_names[0]) if alg_names else "x"
                frames_e: list[WorldState] = []
                for row in tr:
                    t_v = float(row[0])
                    z_vals = row[2] if len(row) > 2 else ()
                    y_vals = row[1] if len(row) > 1 else ()
                    sc: dict[str, float] = {ind_lbl: t_v}
                    for zi, zv in enumerate(z_vals):
                        nm = str(alg_names[zi]) if zi < len(alg_names) else f"z{zi}"
                        sc[nm] = float(zv)
                    for yi, yv in enumerate(y_vals):
                        sc[f"y{yi}"] = float(yv)
                    if dep_lbl not in sc and z_vals:
                        sc[dep_lbl] = float(z_vals[0])
                    frames_e.append(WorldState(t=t_v, coords={}, velocities={}, scalars=sc))
                return frames_e, None

        # C. Prescribed kinematic paths (tier1 geometric/kinematic worlds)
        presc = getattr(scene, "_prescribed", None) or {}
        if presc:
            t_q_end = getattr(scene, "_time", None)
            t_end_f = _to_float_q(t_q_end) if t_q_end is not None else 1.0
            if t_end_f <= 0.0:
                t_end_f = 1.0
            n_pts = min(max(60, max_frames), 180)
            frames_p: list[WorldState] = []
            for k in range(n_pts):
                frac = k / max(1, n_pts - 1)
                t_q = t_q_end * frac if (t_q_end is not None and hasattr(t_q_end, "__mul__")) else (t_end_f * frac)
                t_f = t_end_f * frac
                coords: dict[str, list[float]] = {}
                vels: dict[str, list[float]] = {}
                scalars: dict[str, float] = {}
                for nm, pp in presc.items():
                    path_obj = getattr(pp, "path", None)
                    if path_obj is None or not hasattr(path_obj, "position"):
                        continue
                    try:
                        pos_v = path_obj.position(t_q)
                        comps = [_to_float_q(c) for c in pos_v.components]
                        coords[str(nm)] = comps
                    except Exception:  # noqa: BLE001
                        continue
                    if hasattr(path_obj, "state"):
                        try:
                            pst = path_obj.state(t_q)
                            if getattr(pst, "velocity", None) is not None:
                                v_c = [_to_float_q(c) for c in pst.velocity.components]
                                vels[str(nm)] = v_c
                                scalars[f"{nm}.speed"] = math.sqrt(sum(c * c for c in v_c))
                        except Exception:  # noqa: BLE001
                            pass
                if coords:
                    frames_p.append(WorldState(t=t_f, coords=coords, velocities=vels, scalars=scalars))
            if frames_p:
                return frames_p, None

        # D. Rigid-body SO(3) / Poinsot polhode worlds (`_systems_held`)
        held = getattr(scene, "_systems_held", None) or {}
        if held:
            first_b = next(iter(held.values()))
            rec0 = getattr(first_b, "record", None) or {}
            times0 = rec0.get("time") or ()
            if times0:
                idxs = _downsample_indices(len(times0), max_frames)
                frames_r: list[WorldState] = []
                for k in idxs:
                    coords_r: dict[str, list[float]] = {}
                    sc_r: dict[str, float] = {}
                    t_f = float(times0[k])
                    for bnm, bis in held.items():
                        rec = getattr(bis, "record", None) or {}
                        oms = rec.get("omega") or ()
                        ls = rec.get("L") or ()
                        ens = rec.get("energy") or ()
                        if k < len(oms):
                            coords_r[str(bnm)] = [float(x) for x in oms[k]]
                        if k < len(ls):
                            lx, ly, lz = ls[k]
                            sc_r[f"{bnm}.L_mag"] = math.sqrt(lx * lx + ly * ly + lz * lz)
                        if k < len(ens):
                            sc_r[f"{bnm}.energy"] = float(ens[k])
                    frames_r.append(WorldState(t=t_f, coords=coords_r, velocities={}, scalars=sc_r))
                if frames_r:
                    return frames_r, None

    # E. Split-world film (`split world A | world B`)
    film_obj = getattr(form, "film", None) if form is not None else None
    if film_obj is not None and getattr(film_obj, "shots", None) and folder is not None:
        for shot in film_obj.shots:
            view = getattr(shot, "view", None) or {}
            wlist = view.get("worlds")
            if isinstance(wlist, (list, tuple)) and len(wlist) >= 2:
                sd = _simulate_lattice_blocks_pair(
                    Path(folder) / str(wlist[0]),
                    Path(folder) / str(wlist[1]),
                    max_frames=min(max_frames, 120),
                )
                if sd is not None:
                    lt = sd["left"]
                    frames_s = [
                        WorldState(
                            t=float(lt["times"][k]),
                            coords={b: list(lt["pos"][k][bi]) for bi, b in enumerate(lt["bodies"])},
                            velocities={},
                            scalars={
                                "euclid_ke": float(lt["ke"][k]),
                                "taxicab_ke": float(sd["right"]["ke"][min(k, len(sd["right"]["ke"]) - 1)]),
                            },
                        )
                        for k in range(len(lt["times"]))
                    ]
                    return frames_s, sd
    return [], None


def _frames_to_js_payload(frames: list[Any], scene: Any = None, split_data: dict[str, Any] | None = None) -> dict[str, Any]:
    bodies: list[str] = []
    for fr in frames:
        for b in fr.coords:
            if b not in bodies:
                bodies.append(b)
    times = [float(fr.t) for fr in frames]
    series: dict[str, list[list[float]]] = {b: [] for b in bodies}
    series3: dict[str, list[list[float]]] = {b: [] for b in bodies}
    has_3d = False
    for fr in frames:
        for b in bodies:
            v = fr.coords.get(b)
            if v is not None and len(v) >= 3:
                series[b].append([float(v[0]), float(v[1])])
                series3[b].append([float(v[0]), float(v[1]), float(v[2])])
                if abs(float(v[2])) > 1e-12:
                    has_3d = True
            elif v is not None and len(v) >= 2:
                series[b].append([float(v[0]), float(v[1])])
                series3[b].append([float(v[0]), float(v[1]), 0.0])
            elif v is not None and len(v) == 1:
                series[b].append([float(v[0]), 0.0])
                series3[b].append([float(v[0]), 0.0, 0.0])
            else:
                series[b].append([0.0, 0.0])
                series3[b].append([0.0, 0.0, 0.0])
    gauge_anim: dict[str, Any] | None = None
    eq_anim: dict[str, Any] | None = None
    rotation_anim: dict[str, Any] | None = None
    split_anim: dict[str, Any] | None = split_data
    field_anim: dict[str, Any] | None = None
    fem_mesh: dict[str, Any] | None = None
    bloch_anim: dict[str, Any] | None = None
    bridge_anim: dict[str, Any] | None = None
    probes: list[list[Any]] = []
    probe_traces: dict[str, dict[str, Any]] = {}
    if scene is not None:
        gs_map = getattr(scene, "_general_solvers", None) or {}
        for gname, gs in gs_map.items():
            kind = getattr(gs, "kind", "field")
            if kind == "microphone":
                target_gs = gs_map.get(getattr(gs, "target", ""))
                sol_t = getattr(target_gs, "solver", None) if target_gs is not None else None
                lx = float(getattr(sol_t, "lx", getattr(target_gs, "length", 1.0)) or 1.0)
                ly = float(getattr(sol_t, "ly", getattr(target_gs, "length", 1.0)) or 1.0)
                probes.append([
                    str(gname),
                    round(float(getattr(gs, "x", 0.5)) / max(lx, 1e-12), 4),
                    round(float(getattr(gs, "y", 0.5)) / max(ly, 1e-12), 4),
                ])
                if hasattr(gs, "history"):
                    try:
                        ts_p, ps_p = gs.history()
                        if ts_p and ps_p:
                            stride_p = max(1, len(ts_p) // 240)
                            ts_s = [round(float(t_v), 7) for t_v in ts_p[::stride_p]]
                            ps_s = [round(float(p_v), 6) for p_v in ps_p[::stride_p]]
                            peak_p = max((abs(float(v)) for v in ps_p), default=0.0)
                            rms_p = math.sqrt(sum(float(v) * float(v) for v in ps_p) / max(1, len(ps_p)))
                            probe_traces[str(gname)] = {
                                "times": ts_s,
                                "values": ps_s,
                                "peak": round(peak_p, 6),
                                "rms": round(rms_p, 6),
                            }
                    except Exception:  # noqa: BLE001
                        pass
                continue
            if kind == "fem_domain" and getattr(gs, "mesh", None) is not None and fem_mesh is None:
                ff = getattr(gs, "field_frames", None) or [(0.0, list(getattr(gs, "u", ())))]
                stride = max(1, len(ff) // 80)
                sub = list(ff[::stride])
                if ff and sub[-1] is not ff[-1]:
                    sub.append(ff[-1])
                fem_mesh = {
                    "name": gname,
                    "mode": str(getattr(gs, "mode", "poisson")),
                    "length": float(getattr(gs, "length", 1.0)),
                    "nodes": [[round(float(x), 5), round(float(y), 5)] for x, y in gs.mesh.nodes],
                    "triangles": [[int(a), int(b), int(c)] for a, b, c in gs.mesh.triangles],
                    "boundary_nodes": sorted(int(b) for b in gs.mesh.boundary_nodes),
                    "times": [round(float(t), 6) for t, _ in sub],
                    "frames": [[round(float(v), 6) for v in arr] for _, arr in sub],
                }
                continue
            if kind == "lindblad_system" and getattr(gs, "bloch_history", None) and bloch_anim is None:
                bh = gs.bloch_history
                bloch_anim = {
                    "name": gname,
                    "times": [round(float(r[0]), 6) for r in bh],
                    "bloch": [[round(float(r[1]), 4), round(float(r[2]), 4), round(float(r[3]), 4)] for r in bh],
                    "purity": [round(float(r[4]), 5) for r in bh],
                }
                continue
            if kind == "bridge" and getattr(gs, "bridge_frames", None) and bridge_anim is None:
                bf = gs.bridge_frames
                stride = max(1, len(bf) // 80)
                sub = bf[::stride]
                bridge_anim = {
                    "name": gname,
                    "bridge_kind": getattr(gs, "bridge_kind", "spring_wave"),
                    "frames": sub,
                }
                continue
            ff = getattr(gs, "field_frames", None)
            if ff and field_anim is None:
                sol = getattr(gs, "solver", None)
                nx = int(getattr(sol, "nx", getattr(gs, "nx", len(ff[0][1]))))
                ny = int(getattr(sol, "ny", getattr(sol, "nv", getattr(gs, "ny", 1))))
                stride = max(1, len(ff) // 80)
                sub = list(ff[::stride])
                if sub[-1] is not ff[-1]:
                    sub.append(ff[-1])
                flabel, diverging = _FIELD_LABELS.get(kind, (kind, True))
                field_anim = {
                    "name": gname,
                    "kind": kind,
                    "field_label": flabel,
                    "diverging": bool(diverging),
                    "nx": nx,
                    "ny": ny,
                    "solid_mask": _extract_solid_mask(sol, nx, ny),
                    "times": [round(float(t), 6) for t, _ in sub],
                    "frames": [[round(float(v), 5) for v in arr[: nx * max(1, ny)]] for _, arr in sub],
                }
        if field_anim is None and fem_mesh is None:
            for src_map in (getattr(scene, "_field_worlds", None) or {}, getattr(scene, "_equation_worlds", None) or {}):
                for fname, fw in src_map.items():
                    grid = getattr(fw, "grid", None)
                    shape = list(getattr(grid, "shape", ()) or ()) if grid is not None else []
                    n_pts = int(getattr(fw, "N", 0) or 0)
                    if not shape or n_pts <= 0:
                        continue
                    nx = int(shape[0])
                    ny = int(shape[1]) if len(shape) >= 2 else 1
                    arr: list[float] = []
                    comp_name = ""
                    if hasattr(fw, "f") and hasattr(fw, "components") and fw.components:
                        comp_name = str(fw.components[0])
                        arr = [float(x) for x in fw.f[:n_pts]]
                    elif hasattr(fw, "y") and hasattr(fw, "blocks") and fw.blocks:
                        pick = None
                        for bi, (bkind, cname) in enumerate(fw.blocks):
                            if bkind == "value":
                                pick = (bi, str(cname))
                        if pick is not None:
                            bi, comp_name = pick
                            arr = [float(x) for x in fw.y[bi * n_pts : (bi + 1) * n_pts]]
                    if arr:
                        ff_fw = getattr(fw, "field_frames", None)
                        extra_frames: list[list[list[float]]] = []
                        extra_labels: list[str] = []
                        if ff_fw:
                            stride = max(1, len(ff_fw) // 64)
                            sub_fw = list(ff_fw[::stride])
                            if sub_fw[-1] is not ff_fw[-1]:
                                sub_fw.append(ff_fw[-1])
                            fw_times = [round(float(t_f), 6) for t_f, _ in sub_fw]
                            first_pay = sub_fw[0][1]
                            if first_pay and isinstance(first_pay[0], (list, tuple)):
                                fw_frames = [
                                    [round(float(v), 5) for v in fr[0][: nx * ny]] for _, fr in sub_fw
                                ]
                                n_comps = len(first_pay)
                                comps_all = [str(c) for c in (getattr(fw, "components", ()) or ())]
                                for ci in range(1, n_comps):
                                    extra_frames.append(
                                        [
                                            [round(float(v), 5) for v in fr[ci][: nx * ny]]
                                            for _, fr in sub_fw
                                        ]
                                    )
                                    extra_labels.append(
                                        comps_all[ci] if ci < len(comps_all) else f"field_{ci}"
                                    )
                            else:
                                fw_frames = [
                                    [round(float(v), 5) for v in fr[: nx * ny]] for _, fr in sub_fw
                                ]
                        else:
                            raw_t = getattr(fw, "t", getattr(scene, "_time", 0.0))
                            t_now = float(raw_t.value) if hasattr(raw_t, "value") else (float(raw_t) if raw_t is not None else 0.0)
                            fw_times = [round(t_now, 6)]
                            fw_frames = [[round(v, 5) for v in arr[: nx * ny]]]
                        domain_lo_hi = (
                            [float(grid.lo[0]), float(grid.hi[0])]
                            if grid is not None and getattr(grid, "lo", None) is not None and getattr(grid, "hi", None) is not None
                            else [-1.0, 1.0]
                        )
                        has_neg = any(v < -1e-9 for fr in fw_frames for v in fr)
                        field_anim = {
                            "name": f"{fname}.{comp_name}" if comp_name else str(fname),
                            "kind": "field_world",
                            "field_label": comp_name or "field amplitude",
                            "diverging": bool(has_neg),
                            "nx": nx,
                            "ny": ny,
                            "domain": domain_lo_hi,
                            "solid_mask": None,
                            "times": fw_times,
                            "frames": fw_frames,
                        }
                        if extra_frames:
                            field_anim["extra_frames"] = extra_frames
                            field_anim["extra_labels"] = extra_labels
                        break
                if field_anim is not None:
                    break
        if field_anim is not None and probes:
            field_anim["probes"] = probes
        if field_anim is not None:
            fr_list = field_anim.get("frames") or []
            src_fr = fr_list[1:] if len(fr_list) >= 4 else fr_list
            sm_f = field_anim.get("solid_mask")
            mags: list[float] = []
            for fr_arr in src_fr:
                step_m = max(1, len(fr_arr) // 256)
                for idx_m in range(0, len(fr_arr), step_m):
                    if sm_f and idx_m < len(sm_f) and sm_f[idx_m]:
                        continue
                    v_abs = abs(fr_arr[idx_m])
                    if v_abs > 0.0:
                        mags.append(v_abs)
            if mags:
                mags.sort()
                dscale = max(1e-9, mags[min(len(mags) - 1, int(0.99 * len(mags)))])
            else:
                dscale = max((abs(v) for fr_arr in fr_list for v in fr_arr), default=1e-9) or 1e-9
            field_anim["display_scale"] = round(float(dscale), 6)
        # Gauge lattice ensembles (`_field_worlds` with `plaquettes`)
        if gauge_anim is None:
            for gname, ge in (getattr(scene, "_field_worlds", None) or {}).items():
                plaqs = getattr(ge, "plaquettes", None)
                if plaqs:
                    acts = list(getattr(ge, "actions", None) or [0.0] * len(plaqs))
                    stride_g = max(1, len(plaqs) // 120)
                    idxs_g = list(range(0, len(plaqs), stride_g))
                    if idxs_g[-1] != len(plaqs) - 1:
                        idxs_g.append(len(plaqs) - 1)
                    gauge_anim = {
                        "name": str(getattr(ge, "name", gname)),
                        "group": str(getattr(ge, "group", "u1")).upper(),
                        "side": int(getattr(ge, "side", 1) or 1),
                        "dims": int(getattr(ge, "dims", 2) or 2),
                        "n_sweeps": int(getattr(ge, "n_sweeps", len(plaqs)) or len(plaqs)),
                        "thermalise": int(getattr(ge, "thermalise", 0) or 0),
                        "acceptance": round(float(getattr(ge, "acceptance", 0.0) or 0.0), 4),
                        "sweeps": [int(i) for i in idxs_g],
                        "plaquettes": [round(float(plaqs[i]), 6) for i in idxs_g],
                        "actions": [round(float(acts[i]) if i < len(acts) else 0.0, 6) for i in idxs_g],
                        "lattice_plaq": [round(v, 5) for v in _compute_gauge_plaquette_grid(ge)],
                    }
                    break
        # Equation worlds (`_equation_worlds`, e.g. SAHA_HALF_IONISED)
        if eq_anim is None:
            for ename, ew in (getattr(scene, "_equation_worlds", None) or {}).items():
                tr = getattr(ew, "trace", None)
                if tr:
                    ind_lbl = str(getattr(ew, "independent", "s") or "s")
                    alg_names = list(getattr(ew, "alg", ()) or ())
                    dep_lbl = str(alg_names[0]) if alg_names else "x"
                    xs_e = [float(r[0]) for r in tr]
                    ys_e = [float(r[2][0]) if (len(r) > 2 and r[2]) else (float(r[1][0]) if (len(r) > 1 and r[1]) else 0.0) for r in tr]
                    stop_s = getattr(ew, "s", None)
                    eq_anim = {
                        "name": str(getattr(ew, "name", ename)),
                        "ind_label": ind_lbl,
                        "dep_label": dep_lbl,
                        "stop_val": float(stop_s) if stop_s is not None else xs_e[-1],
                        "times": xs_e,
                        "values": ys_e,
                    }
                    break
        # Rigid-body SO(3) / Poinsot polhode worlds (`_systems_held`)
        if rotation_anim is None:
            held = getattr(scene, "_systems_held", None) or {}
            rot_bodies: list[dict[str, Any]] = []
            for bnm, bis in held.items():
                rec = getattr(bis, "record", None) or {}
                ts_r = rec.get("time") or ()
                oms = rec.get("omega") or ()
                ls = rec.get("L") or ()
                ens = rec.get("energy") or ()
                axes_r = rec.get("axes") or ()
                if not ts_r or not oms:
                    continue
                stride_r = max(1, len(ts_r) // 120)
                idxs_r = list(range(0, len(ts_r), stride_r))
                if idxs_r[-1] != len(ts_r) - 1:
                    idxs_r.append(len(ts_r) - 1)
                moments = [float(m) for m in getattr(bis, "_moments", (1.0, 2.0, 3.0))]
                rot_bodies.append({
                    "name": str(bnm),
                    "moments": moments,
                    "times": [round(float(ts_r[i]), 5) for i in idxs_r],
                    "omega": [[round(float(c), 5) for c in oms[i]] for i in idxs_r],
                    "L": [[round(float(c), 5) for c in ls[i]] for i in idxs_r] if ls else [],
                    "energy": [round(float(ens[i]), 6) for i in idxs_r] if ens else [],
                    "axes": [
                        [[round(float(c), 4) for c in row] for row in axes_r[i]]
                        for i in idxs_r
                    ] if axes_r else [],
                })
            if rot_bodies:
                rotation_anim = {"bodies": rot_bodies}
    return {
        "bodies": bodies,
        "times": times,
        "series": series,
        "series3": series3 if has_3d else None,
        "field_anim": field_anim,
        "fem_mesh": fem_mesh,
        "bloch_anim": bloch_anim,
        "bridge_anim": bridge_anim,
        "gauge_anim": gauge_anim,
        "eq_anim": eq_anim,
        "rotation_anim": rotation_anim,
        "split_anim": split_anim,
        "probe_traces": probe_traces,
    }


def _color_thermal(t: float) -> tuple[int, int, int]:
    """Perceptually clear thermal ramp: deep navy -> blue -> cyan -> amber -> pale gold."""
    x = max(0.0, min(1.0, t))
    stops = (
        (0.00, (13, 18, 36)),
        (0.28, (29, 78, 216)),
        (0.55, (6, 182, 212)),
        (0.80, (245, 158, 11)),
        (1.00, (254, 240, 138)),
    )
    for k in range(len(stops) - 1):
        t0, c0 = stops[k]
        t1, c1 = stops[k + 1]
        if x <= t1:
            u = (x - t0) / max(1e-9, t1 - t0)
            return (
                int(c0[0] + u * (c1[0] - c0[0])),
                int(c0[1] + u * (c1[1] - c0[1])),
                int(c0[2] + u * (c1[2] - c0[2])),
            )
    return stops[-1][1]


def _color_diverging(v: float) -> tuple[int, int, int]:
    """Diverging ramp for signed fields: cyan-blue (-1) -> dark slate (0) -> amber-gold (+1)."""
    x = max(-1.0, min(1.0, v))
    if x >= 0.0:
        return (int(18 + 237 * x), int(24 + 146 * x), int(40 + 18 * (1.0 - x)))
    a = -x
    return (int(18 + 38 * a), int(24 + 168 * a), int(40 + 215 * a))


def _set_px(buf: bytearray, w: int, h: int, x: int, y: int, rgb: tuple[int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        idx = (y * w + x) * 3
        buf[idx] = rgb[0]
        buf[idx + 1] = rgb[1]
        buf[idx + 2] = rgb[2]


def _draw_line(
    buf: bytearray, w: int, h: int, x0: int, y0: int, x1: int, y1: int, rgb: tuple[int, int, int]
) -> None:
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        _set_px(buf, w, h, x0, y0, rgb)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def _fill_rect(
    buf: bytearray, w: int, h: int, x0: int, y0: int, x1: int, y1: int, rgb: tuple[int, int, int]
) -> None:
    xa, xb = max(0, x0), min(w, x1)
    ya, yb = max(0, y0), min(h, y1)
    if xa >= xb or ya >= yb:
        return
    row_bytes = bytes(rgb) * (xb - xa)
    for y in range(ya, yb):
        start = (y * w + xa) * 3
        buf[start : start + len(row_bytes)] = row_bytes


def _draw_colorbar(buf: bytearray, w: int, h: int, x0: int, y0: int, bw: int, bh: int, diverging: bool) -> None:
    lut = _LUT_DIV if diverging else _LUT_THERM
    n_lut = len(lut) // 3 - 1
    for r in range(bh):
        frac = 1.0 - r / max(1, bh - 1)
        li = max(0, min(n_lut, int(round(frac * n_lut)))) * 3
        _fill_rect(buf, w, h, x0, y0 + r, x0 + bw, y0 + r + 1, (lut[li], lut[li + 1], lut[li + 2]))


def _draw_progress(buf: bytearray, w: int, h: int, frac: float) -> None:
    _fill_rect(buf, w, h, 0, h - 4, w, h, (20, 28, 44))
    _fill_rect(buf, w, h, 0, h - 4, int(w * max(0.0, min(1.0, frac))), h, (56, 189, 248))


# Compact crisp 5x7 bitmap font (pure stdlib, zero blur, zero external font deps)
_FONT_5X7: dict[str, tuple[str, ...]] = {
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01111", "10000", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "J": ("00111", "00010", "00010", "00010", "10010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10011", "10101", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "11110", "10001", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "00100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "^": ("00100", "01010", "10001", "00000", "00000", "00000", "00000"),
}


def _draw_text(
    buf: bytearray, w: int, h: int, x: int, y: int, text: str, rgb: tuple[int, int, int], scale: int = 1
) -> None:
    cur_x = x
    sc = max(1, int(scale))
    for ch in str(text).upper():
        glyph = _FONT_5X7.get(ch, _FONT_5X7[" "])
        for ry, row in enumerate(glyph):
            for rx, bit in enumerate(row):
                if bit == "1":
                    _fill_rect(buf, w, h, cur_x + rx * sc, y + ry * sc, cur_x + (rx + 1) * sc, y + (ry + 1) * sc, rgb)
        cur_x += 6 * sc


def _draw_rect_border(
    buf: bytearray, w: int, h: int, x0: int, y0: int, x1: int, y1: int, rgb: tuple[int, int, int], thick: int = 1
) -> None:
    _fill_rect(buf, w, h, x0, y0, x1, y0 + thick, rgb)
    _fill_rect(buf, w, h, x0, y1 - thick, x1, y1, rgb)
    _fill_rect(buf, w, h, x0, y0, x0 + thick, y1, rgb)
    _fill_rect(buf, w, h, x1 - thick, y0, x1, y1, rgb)


def _draw_circle_ring(
    buf: bytearray, w: int, h: int, cx: int, cy: int, r: int, rgb: tuple[int, int, int], thick: int = 2
) -> None:
    r_in2 = max(0, (r - thick)) ** 2
    r_out2 = r * r
    for dy in range(-r, r + 1):
        py = cy + dy
        if not (0 <= py < h):
            continue
        dy2 = dy * dy
        for dx in range(-r, r + 1):
            d2 = dx * dx + dy2
            if r_in2 <= d2 <= r_out2:
                _set_px(buf, w, h, cx + dx, py, rgb)


def _build_lut_diverging(size: int = 512) -> bytes:
    """Perceptually bright signed wave LUT: electric cyan (-) -> midnight (0) -> incandescent gold (+)."""
    out = bytearray(size * 3)
    neg_stops = (
        (0.00, (12, 18, 34)),
        (0.32, (24, 98, 210)),
        (0.68, (14, 198, 240)),
        (1.00, (220, 250, 255)),
    )
    pos_stops = (
        (0.00, (12, 18, 34)),
        (0.32, (195, 72, 22)),
        (0.68, (250, 174, 24)),
        (1.00, (255, 250, 212)),
    )
    def _eval(stops: tuple[tuple[float, tuple[int, int, int]], ...], t: float) -> tuple[int, int, int]:
        for k in range(len(stops) - 1):
            t0, c0 = stops[k]
            t1, c1 = stops[k + 1]
            if t <= t1:
                u = (t - t0) / max(1e-9, t1 - t0)
                return (
                    int(c0[0] + u * (c1[0] - c0[0])),
                    int(c0[1] + u * (c1[1] - c0[1])),
                    int(c0[2] + u * (c1[2] - c0[2])),
                )
        return stops[-1][1]
    for i in range(size):
        x = (2.0 * i) / max(1, size - 1) - 1.0
        rgb = _eval(pos_stops, x) if x >= 0.0 else _eval(neg_stops, -x)
        # Subtle crisp iso-contour band highlight
        ax = abs(x)
        if ax > 0.14 and abs((ax * 6.0) - round(ax * 6.0)) < 0.032:
            rgb = (min(255, rgb[0] + 24), min(255, rgb[1] + 24), min(255, rgb[2] + 24))
        out[3 * i] = rgb[0]
        out[3 * i + 1] = rgb[1]
        out[3 * i + 2] = rgb[2]
    return bytes(out)


def _build_lut_thermal(size: int = 512) -> bytes:
    out = bytearray(size * 3)
    for i in range(size):
        t = (i / max(1, size - 1)) ** 0.72
        rgb = _color_thermal(t)
        if t > 0.08 and abs((t * 8.0) - round(t * 8.0)) < 0.032:
            rgb = (min(255, rgb[0] + 30), min(255, rgb[1] + 30), min(255, rgb[2] + 30))
        out[3 * i] = rgb[0]
        out[3 * i + 1] = rgb[1]
        out[3 * i + 2] = rgb[2]
    return bytes(out)


_LUT_DIV = _build_lut_diverging(512)
_LUT_THERM = _build_lut_thermal(512)
_ASINH_5 = math.asinh(5.0)


def _fmt_ans_short(val: Any) -> str:
    if isinstance(val, dict):
        if val.get("kind") == "series" and isinstance(val.get("v_end"), (int, float)):
            return _fmt_ans_short({"value": val["v_end"]})
        if "value" in val and isinstance(val["value"], (int, float)):
            v = float(val["value"])
            if v == 0.0:
                return "0"
            if abs(v) >= 1e4 or abs(v) < 1e-2:
                return f"{v:.3E}"
            return f"{v:.5g}"
    return str(val)[:14]


def _resolve_render_frame_count(
    raw_len: int,
    fps_use: int,
    *,
    target_duration_s: float | None = None,
    max_frames: int = 120,
    double_if_short: bool = True,
) -> int:
    """Determine total output frames: explicit duration overrides the default cap."""
    if target_duration_s is not None and float(target_duration_s) > 0.0:
        return max(2, int(round(float(target_duration_s) * fps_use)))
    cap = max(2, int(max_frames))
    scaled = raw_len * 2 if (double_if_short and raw_len < 48) else raw_len
    return max(min(72, cap), min(cap, scaled))


def _render_hd_dashboard_mp4(
    frames_payload: dict[str, Any],
    out_mp4: Path,
    *,
    fps: int = 24,
    wav_path: Path | None = None,
    title: str = "SIMULATION",
    answers: list[dict[str, Any]] | None = None,
    target_duration_s: float | None = None,
    max_frames: int = 120,
) -> tuple[bool, str]:
    """Native 1280x720 HD pure-Python dashboard renderer: crisp text, CAD obstacles, oscilloscope & SPL bars."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return False, "ffmpeg not found on PATH; use player.html for interactive playback + WebM recording"

    w, h = 1280, 720
    fps_use = max(12, min(30, int(fps)))
    fem = frames_payload.get("fem_mesh")
    fa = frames_payload.get("field_anim")
    ba = frames_payload.get("bloch_anim")
    br = frames_payload.get("bridge_anim")
    ga = frames_payload.get("gauge_anim")
    eq = frames_payload.get("eq_anim")
    rot = frames_payload.get("rotation_anim")
    sp = frames_payload.get("split_anim")
    bodies = frames_payload.get("bodies") or []
    series = frames_payload.get("series") or {}
    series3 = frames_payload.get("series3")
    times = frames_payload.get("times") or []
    probe_traces = frames_payload.get("probe_traces") or {}

    if fem and fem.get("frames"):
        t_list = fem.get("times") or [0.0]
        n_total = _resolve_render_frame_count(
            len(fem["frames"]), fps_use, target_duration_s=target_duration_s, max_frames=max_frames
        )
    elif fa and fa.get("frames"):
        t_list = fa.get("times") or [0.0]
        n_total = _resolve_render_frame_count(
            len(fa["frames"]), fps_use, target_duration_s=target_duration_s, max_frames=max_frames
        )
    elif ba and ba.get("bloch"):
        t_list = ba.get("times") or [0.0]
        n_total = _resolve_render_frame_count(
            len(ba["bloch"]),
            fps_use,
            target_duration_s=target_duration_s,
            max_frames=max_frames,
            double_if_short=False,
        )
    elif br and br.get("frames"):
        t_list = [float(f.get("t", 0.0)) for f in br["frames"]]
        n_total = _resolve_render_frame_count(
            len(br["frames"]), fps_use, target_duration_s=target_duration_s, max_frames=max_frames
        )
    elif ga and ga.get("plaquettes"):
        t_list = [float(s) for s in ga.get("sweeps", [0, 1])]
        n_total = _resolve_render_frame_count(
            len(ga["plaquettes"]), fps_use, target_duration_s=target_duration_s, max_frames=max_frames, double_if_short=False
        )
    elif eq and eq.get("values"):
        t_list = [float(v) for v in eq.get("times", [0.0, 1.0])]
        n_total = _resolve_render_frame_count(
            max(48, len(eq["values"])), fps_use, target_duration_s=target_duration_s, max_frames=max_frames, double_if_short=False
        )
    elif rot and rot.get("bodies"):
        t_list = rot["bodies"][0].get("times") or [0.0, 1.0]
        n_total = _resolve_render_frame_count(
            len(t_list), fps_use, target_duration_s=target_duration_s, max_frames=max_frames, double_if_short=False
        )
    elif sp and sp.get("left") and sp["left"].get("pos"):
        t_list = sp["left"].get("times") or [0.0, 1.0]
        n_total = _resolve_render_frame_count(
            len(t_list), fps_use, target_duration_s=target_duration_s, max_frames=max_frames, double_if_short=False
        )
    elif bodies and times:
        t_list = times
        n_total = _resolve_render_frame_count(
            len(times),
            fps_use,
            target_duration_s=target_duration_s,
            max_frames=max_frames,
            double_if_short=False,
        )
    else:
        return False, "no renderable trajectory or field frames found"

    t_end = max(1e-9, float(t_list[-1])) if t_list else 1.0

    # Pre-build crisp dark engineering dashboard backdrop ONCE
    static_bg = bytearray(bytes((9, 13, 24)) * (w * h))
    # Header bar
    _fill_rect(static_bg, w, h, 0, 0, w, 58, (15, 22, 38))
    _fill_rect(static_bg, w, h, 0, 57, w, 59, (38, 56, 86))
    clean_title = title.replace("_", " ").upper()[:56]
    _draw_text(static_bg, w, h, 36, 15, clean_title, (238, 244, 252), scale=2)
    badge_txt = (
        f"P1 FEM {fem.get('mode', '').upper()} | {len(fem.get('triangles', ()))} TRIS"
        if fem
        else (
            f"{fa.get('nx', 0)}X{fa.get('ny', 0)} {fa.get('kind', '').upper()} | {fa.get('field_label', '').upper()}"
            if fa
            else (
                "LINDBLAD BLOCH SPHERE | OPEN QUANTUM"
                if ba and ba.get("bloch")
                else (
                    f"BRIDGE | {str(br.get('bridge_kind', 'SPRING_WAVE')).upper()}"
                    if br and br.get("frames")
                    else (
                        f"LATTICE GAUGE {ga.get('group', '')} | {ga.get('side', 0)}X{ga.get('side', 0)} | ACC {ga.get('acceptance', 0.0)*100:.1f}%"
                        if ga and ga.get("plaquettes")
                        else (
                            f"EQUATION EQUILIBRIUM | {str(eq.get('dep_label', 'X')).upper()}({str(eq.get('ind_label', 'S')).upper()})"
                            if eq and eq.get("values")
                            else (
                                f"RIGID-BODY POLHODE | {len(rot.get('bodies', ()))} BODIES | SO(3)"
                                if rot and rot.get("bodies")
                                else (
                                    "METRIC COMPARISON | EUCLID VS TAXICAB LATTICE COLLISION"
                                    if sp and sp.get("left")
                                    else f"TRAJECTORY | {len(bodies)} BODIES"
                                )
                            )
                        )
                    )
                )
            )
        )
    )
    _draw_text(static_bg, w, h, 36, 39, badge_txt[:56], (96, 185, 248), scale=1)

    # Viewport frame (540x540)
    vx, vy, vside = 36, 78, 540
    _fill_rect(static_bg, w, h, vx - 2, vy - 2, vx + vside + 2, vy + vside + 2, (56, 76, 108))
    _fill_rect(static_bg, w, h, vx, vy, vx + vside, vy + vside, (6, 10, 20))

    # Right telemetry cards
    rx0, rx1 = 676, 1244
    cards = ((78, 276, "SYNCHRONIZED OSCILLOSCOPE"), (292, 460, "LIVE METRICS & ATTENUATION"), (476, 618, "SOLVED OUTPUTS"))
    for cy0, cy1, ctitle in cards:
        _fill_rect(static_bg, w, h, rx0, cy0, rx1, cy1, (14, 20, 34))
        _draw_rect_border(static_bg, w, h, rx0, cy0, rx1, cy1, (38, 54, 80), thick=1)
        _fill_rect(static_bg, w, h, rx0, cy0, rx1, cy0 + 26, (20, 30, 50))
        _draw_text(static_bg, w, h, rx0 + 14, cy0 + 9, ctitle, (148, 197, 253), scale=1)

    # Card 3: Solved outputs table (static)
    ans_items = list(answers or [])[:5]
    for ai, a in enumerate(ans_items):
        ay = 514 + ai * 20
        aname = str(a.get("name") or "ask").replace("_", " ").upper()[:22]
        aval = _fmt_ans_short(a.get("value"))
        _draw_text(static_bg, w, h, rx0 + 16, ay, aname, (172, 188, 210), scale=1)
        _draw_text(static_bg, w, h, rx1 - 16 - len(aval) * 6, ay, aval, (52, 211, 153), scale=1)

    # Bottom scrubber rail
    _draw_text(static_bg, w, h, 36, 652, "0.000 MS", (140, 156, 180), scale=1)
    end_lbl = f"{t_end * 1000.0:.2f} MS" if t_end < 0.5 else f"{t_end:.3f} S"
    _draw_text(static_bg, w, h, 1244 - len(end_lbl) * 6, 652, end_lbl, (140, 156, 180), scale=1)
    _fill_rect(static_bg, w, h, 36, 672, 1244, 682, (24, 34, 54))
    _draw_rect_border(static_bg, w, h, 36, 672, 1244, 682, (48, 66, 94), thick=1)

    # Oscilloscope plot box geometry
    ox0, oy0, ow, oh = rx0 + 18, 118, (rx1 - rx0) - 36, 140
    _fill_rect(static_bg, w, h, ox0, oy0, ox0 + ow, oy0 + oh, (8, 12, 22))
    for g in range(1, 4):
        gy = oy0 + (oh * g) // 4
        _fill_rect(static_bg, w, h, ox0, gy, ox0 + ow, gy + 1, (22, 32, 50))
    for g in range(1, 5):
        gx = ox0 + (ow * g) // 5
        _fill_rect(static_bg, w, h, gx, oy0, gx + 1, oy0 + oh, (22, 32, 50))

    # Pre-draw probe legend
    probe_names = list(probe_traces.keys())
    probe_colors = [(56, 189, 248), (52, 211, 153), (251, 191, 36), (244, 114, 182)]
    osc_peak = max(
        (max(abs(v) for v in pt["values"]) for pt in probe_traces.values() if pt.get("values")),
        default=1.0,
    ) or 1.0
    for pi, pname in enumerate(probe_names[:3]):
        lx_p = rx0 + 300 + pi * 92
        _fill_rect(static_bg, w, h, lx_p, 87, lx_p + 10, 95, probe_colors[pi % len(probe_colors)])
        short_n = pname.replace("Mic", "").replace("stream", "")[:8].upper()
        _draw_text(static_bg, w, h, lx_p + 14, 87, short_n, (220, 232, 248), scale=1)

    # Precompute 2D field pixel LUT + CAD-hatched solid obstacle overlay once if applicable
    cad_mask_px: list[tuple[int, int, tuple[int, int, tuple[int, int, int]]]] = []
    if fa and fa.get("ny", 1) > 1:
        div = bool(fa.get("diverging", True))
        dscale = max(1e-9, float(fa.get("display_scale") or 1.0))
        _draw_colorbar(static_bg, w, h, 594, vy, 18, vside, div)
        _draw_rect_border(static_bg, w, h, 594, vy, 612, vy + vside, (68, 88, 120), thick=1)
        scale_lbl = f"{dscale:.2G}"
        _draw_text(static_bg, w, h, 618, vy + 2, f"+{scale_lbl}" if div else scale_lbl, (218, 228, 244), scale=1)
        _draw_text(static_bg, w, h, 618, vy + vside // 2 - 3, "0", (148, 164, 188), scale=1)
        _draw_text(static_bg, w, h, 618, vy + vside - 8, f"-{scale_lbl}" if div else "0", (218, 228, 244), scale=1)

    if fem and fem.get("frames"):
        f_pk = max((abs(v) for fr in fem["frames"] for v in fr), default=1e-9) or 1e-9
        _draw_colorbar(static_bg, w, h, 594, vy, 18, vside, False)
        _draw_rect_border(static_bg, w, h, 594, vy, 612, vy + vside, (68, 88, 120), thick=1)
        _draw_text(static_bg, w, h, 618, vy + 2, f"{f_pk:.3G}", (218, 228, 244), scale=1)
        _draw_text(static_bg, w, h, 618, vy + vside - 8, "0", (218, 228, 244), scale=1)

    # Pre-rasterize static CAD solid overlay (steel fill + 45-deg hatching + 2px crisp silver bevel edge)
    solid_overlay: bytearray | None = None
    solid_flag: bytearray | None = None
    if fa and fa.get("ny", 1) > 1 and fa.get("solid_mask"):
        nx_s, ny_s = int(fa["nx"]), int(fa["ny"])
        sm_s = fa["solid_mask"]
        solid_flag = bytearray(vside * vside)
        for py in range(vside):
            j_n = max(0, min(ny_s - 1, int((1.0 - (py + 0.5) / vside) * ny_s)))
            row_f = py * vside
            for px in range(vside):
                i_n = max(0, min(nx_s - 1, int(((px + 0.5) / vside) * nx_s)))
                if sm_s[j_n * nx_s + i_n]:
                    solid_flag[row_f + px] = 1
        # Write brushed-steel + hatch + crisp border straight into static_bg for 0 per-frame cost
        for py in range(vside):
            row_f = py * vside
            for px in range(vside):
                if not solid_flag[row_f + px]:
                    continue
                is_edge = (
                    px < 2 or px >= vside - 2 or py < 2 or py >= vside - 2
                    or not solid_flag[row_f + px - 1]
                    or not solid_flag[row_f + px + 1]
                    or not solid_flag[row_f + px - vside]
                    or not solid_flag[row_f + px + vside]
                    or not solid_flag[row_f + px - 2]
                    or not solid_flag[row_f + px + 2]
                )
                if is_edge:
                    rgb_s = (212, 224, 240)
                elif ((px + py) % 14) < 2:
                    rgb_s = (60, 74, 96)
                else:
                    rgb_s = (36, 46, 62)
                _set_px(static_bg, w, h, vx + px, vy + py, rgb_s)

    # Pre-rasterize FEM steady/animated grid indices at full 540x540
    cmd = [
        ffmpeg, "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps_use), "-i", "pipe:0",
    ]
    has_audio = wav_path is not None and wav_path.is_file() and wav_path.stat().st_size > 44
    if has_audio:
        cmd.extend(["-i", str(wav_path)])
    cmd.extend(["-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p"])
    if has_audio:
        cmd.extend(["-af", "apad", "-c:a", "aac", "-b:a", "128k", "-shortest"])
    cmd.extend(["-movflags", "+faststart", str(out_mp4)])

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    def _emit_frame(fb: bytearray) -> bool:
        try:
            proc.stdin.write(fb)
            return True
        except BrokenPipeError:
            return False

    try:
        if fa and fa.get("ny", 1) > 1:
            f_frames = fa["frames"]
            nx, ny = int(fa["nx"]), int(fa["ny"])
            div = bool(fa.get("diverging", True))
            lut = _LUT_DIV if div else _LUT_THERM
            dscale = max(1e-9, float(fa.get("display_scale") or 1.0))
            inv_ds = 1.0 / dscale
            probes = fa.get("probes") or []
            # Fast 180x180 bilinear interpolation upscaled cleanly 3x3 to 540x540
            gs = 180
            rep = vside // gs
            x_map = [
                (max(0, min(nx - 1, int(((px + 0.5) / gs) * (nx - 1)))),
                 min(nx - 1, max(0, min(nx - 1, int(((px + 0.5) / gs) * (nx - 1)))) + 1),
                 ((px + 0.5) / gs) * (nx - 1) - max(0, min(nx - 1, int(((px + 0.5) / gs) * (nx - 1)))))
                for px in range(gs)
            ]
            y_map = [
                (max(0, min(ny - 1, int((1.0 - (py + 0.5) / gs) * (ny - 1)))),
                 min(ny - 1, max(0, min(ny - 1, int((1.0 - (py + 0.5) / gs) * (ny - 1)))) + 1),
                 (1.0 - (py + 0.5) / gs) * (ny - 1) - max(0, min(ny - 1, int((1.0 - (py + 0.5) / gs) * (ny - 1)))))
                for py in range(gs)
            ]
            inv_asinh = 1.0 / _ASINH_5
            row_buf = bytearray(vside * 3)
            for k in range(n_total):
                frac = k / max(1, n_total - 1)
                pos = frac * (len(f_frames) - 1)
                i0 = int(pos)
                i1 = min(len(f_frames) - 1, i0 + 1)
                alpha = pos - i0
                f0, f1 = f_frames[i0], f_frames[i1]
                one_a = 1.0 - alpha
                buf = bytearray(static_bg)
                for gy in range(gs):
                    j0, j1, ty = y_map[gy]
                    one_ty = 1.0 - ty
                    r0, r1 = j0 * nx, j1 * nx
                    for gx in range(gs):
                        ix0, ix1, tx = x_map[gx]
                        c00 = f0[r0 + ix0] * one_a + f1[r0 + ix0] * alpha
                        c10 = f0[r0 + ix1] * one_a + f1[r0 + ix1] * alpha
                        c01 = f0[r1 + ix0] * one_a + f1[r1 + ix0] * alpha
                        c11 = f0[r1 + ix1] * one_a + f1[r1 + ix1] * alpha
                        val = (c00 * (1.0 - tx) + c10 * tx) * one_ty + (c01 * (1.0 - tx) + c11 * tx) * ty
                        if div:
                            nv = math.asinh(5.0 * val * inv_ds) * inv_asinh
                            li = max(0, min(511, int((nv * 0.5 + 0.5) * 511.0))) * 3
                        else:
                            nv = max(0.0, min(1.0, val * inv_ds))
                            li = max(0, min(511, int(nv * 511.0))) * 3
                        b0, b1, b2 = lut[li], lut[li + 1], lut[li + 2]
                        dst_x = gx * rep * 3
                        row_buf[dst_x] = b0
                        row_buf[dst_x + 1] = b1
                        row_buf[dst_x + 2] = b2
                        row_buf[dst_x + 3] = b0
                        row_buf[dst_x + 4] = b1
                        row_buf[dst_x + 5] = b2
                        row_buf[dst_x + 6] = b0
                        row_buf[dst_x + 7] = b1
                        row_buf[dst_x + 8] = b2
                    # Blit 3 rows while preserving pre-rendered CAD solid pixels
                    for sub_r in range(rep):
                        py_v = gy * rep + sub_r
                        base_dst = ((vy + py_v) * w + vx) * 3
                        if solid_flag is None:
                            buf[base_dst : base_dst + vside * 3] = row_buf
                        else:
                            sf_off = py_v * vside
                            for px_v in range(vside):
                                if not solid_flag[sf_off + px_v]:
                                    d3 = base_dst + px_v * 3
                                    r3 = px_v * 3
                                    buf[d3] = row_buf[r3]
                                    buf[d3 + 1] = row_buf[r3 + 1]
                                    buf[d3 + 2] = row_buf[r3 + 2]
                # Draw glowing microphone markers + crisp labels
                for pi, (pname, px_n, py_n) in enumerate(probes):
                    mx = vx + int(round(max(0.0, min(1.0, float(px_n))) * (vside - 1)))
                    my = vy + vside - 1 - int(round(max(0.0, min(1.0, float(py_n))) * (vside - 1)))
                    pcol = probe_colors[pi % len(probe_colors)]
                    _draw_circle_ring(buf, w, h, mx, my, 9, pcol, thick=2)
                    _fill_rect(buf, w, h, mx - 3, my - 3, mx + 4, my + 4, (248, 250, 252))
                    lbl = f"M{pi + 1}"
                    _draw_text(buf, w, h, mx + 12, my - 4, lbl, (248, 250, 252), scale=1)

                # Dynamic clock in header
                t_cur = frac * t_end
                clk_txt = f"T = {t_cur * 1000.0:.2f} MS" if t_end < 0.5 else f"T = {t_cur:.3f} S"
                _draw_text(buf, w, h, 1244 - len(clk_txt) * 12, 20, clk_txt, (248, 250, 252), scale=2)

                # Card 1: Synchronized oscilloscope
                if probe_traces:
                    for pi, pname in enumerate(probe_names[:3]):
                        pt = probe_traces[pname]
                        ts_p, vs_p = pt["times"], pt["values"]
                        pcol = probe_colors[pi % len(probe_colors)]
                        prev_pt = None
                        for j_p in range(len(ts_p)):
                            px_o = ox0 + int((j_p / max(1, len(ts_p) - 1)) * (ow - 1))
                            py_o = oy0 + oh // 2 - int((vs_p[j_p] / osc_peak) * (oh * 0.44))
                            if prev_pt is not None:
                                _draw_line(buf, w, h, prev_pt[0], prev_pt[1], px_o, py_o, pcol)
                            prev_pt = (px_o, py_o)
                    ph_x = ox0 + int(frac * (ow - 1))
                    _fill_rect(buf, w, h, ph_x, oy0, ph_x + 2, oy0 + oh, (248, 250, 252))
                else:
                    # Fallback oscilloscope: mean & peak field energy curve across frames
                    f_peaks = [max((abs(v) for v in fr), default=0.0) for fr in f_frames]
                    fp_max = max(f_peaks) or 1.0
                    prev_pt = None
                    for j_f, fpv in enumerate(f_peaks):
                        px_o = ox0 + int((j_f / max(1, len(f_peaks) - 1)) * (ow - 1))
                        py_o = oy0 + oh - 8 - int((fpv / fp_max) * (oh - 20))
                        if prev_pt is not None:
                            _draw_line(buf, w, h, prev_pt[0], prev_pt[1], px_o, py_o, (56, 189, 248))
                        prev_pt = (px_o, py_o)
                    ph_x = ox0 + int(frac * (ow - 1))
                    _fill_rect(buf, w, h, ph_x, oy0, ph_x + 2, oy0 + oh, (248, 250, 252))

                # Card 2: Live SPL / energy bar gauges
                if probe_traces:
                    bar_y = 332
                    bar_w = 290
                    for pi, pname in enumerate(probe_names[:2]):
                        pt = probe_traces[pname]
                        pcol = probe_colors[pi % len(probe_colors)]
                        p_rms = float(pt["rms"])
                        p_pk = float(pt["peak"])
                        spl = 20.0 * math.log10(max(1e-12, p_rms) / 20.0e-6)
                        lbl_s = f"{pname.upper()[:11]} PK {p_pk:.3F} PA"
                        _draw_text(buf, w, h, rx0 + 18, bar_y, lbl_s, (220, 232, 248), scale=1)
                        _fill_rect(buf, w, h, rx0 + 18, bar_y + 12, rx0 + 18 + bar_w, bar_y + 24, (24, 34, 54))
                        _fill_rect(
                            buf, w, h, rx0 + 18, bar_y + 12,
                            rx0 + 18 + int(bar_w * max(0.02, min(1.0, p_pk / max(1e-9, osc_peak)))),
                            bar_y + 24, pcol,
                        )
                        _draw_text(buf, w, h, rx0 + 322, bar_y + 14, f"{spl:.1f} DB SPL", pcol, scale=1)
                        bar_y += 42
                    # Attenuation delta readout if 2+ mics
                    if len(probe_names) >= 2:
                        r0 = max(1e-12, float(probe_traces[probe_names[0]]["rms"]))
                        r1 = max(1e-12, float(probe_traces[probe_names[1]]["rms"]))
                        delta_db = 20.0 * math.log10(r0 / r1)
                        _draw_text(
                            buf, w, h, rx0 + 18, 424,
                            f"MIC DELTA (M1 / M2): {delta_db:+.2f} DB", (251, 191, 36), scale=2,
                        )
                else:
                    cur_max = max((abs(v) for v in f0), default=0.0)
                    ratio = max(0.02, min(1.0, cur_max / max(1e-9, dscale)))
                    _draw_text(buf, w, h, rx0 + 18, 340, f"FIELD PEAK: {cur_max:.4G}", (220, 232, 248), scale=1)
                    _fill_rect(buf, w, h, rx0 + 18, 358, rx0 + 540, 376, (24, 34, 54))
                    _fill_rect(buf, w, h, rx0 + 18, 358, rx0 + 18 + int(522 * ratio), 376, (56, 189, 248))
                    _draw_text(buf, w, h, rx0 + 18, 398, f"DISPLAY SCALE: {dscale:.4G}", (148, 164, 188), scale=1)

                # Bottom timeline fill
                _fill_rect(buf, w, h, 38, 674, 38 + int(1204 * frac), 680, (56, 189, 248))
                if not _emit_frame(buf):
                    break
        elif fem and fem.get("frames"):
            nodes, tris, f_frames = fem["nodes"], fem["triangles"], fem["frames"]
            length = max(1e-9, float(fem.get("length", 1.0)))
            peak = max((abs(v) for fr in f_frames for v in fr), default=1e-9) or 1e-9
            sx_n = [vx + int(round((x / length) * vside)) for x, _ in nodes]
            sy_n = [vy + vside - int(round((y / length) * vside)) for _, y in nodes]
            is_steady = len(f_frames) == 1
            for k in range(n_total):
                frac = k / max(1, n_total - 1)
                pos = frac * (len(f_frames) - 1)
                fi0 = int(pos)
                fi1 = min(len(f_frames) - 1, fi0 + 1)
                fa_w = pos - fi0
                if fa_w > 1e-6 and fi1 != fi0:
                    vals = [
                        f_frames[fi0][iv] * (1.0 - fa_w) + f_frames[fi1][iv] * fa_w
                        for iv in range(len(f_frames[fi0]))
                    ]
                else:
                    vals = f_frames[fi0]
                buf = bytearray(static_bg)
                reveal_hi = (0.12 + 0.88 * frac) if is_steady else 1.0
                for a, b, c in tris:
                    ax, ay = sx_n[a], sy_n[a]
                    bx, by = sx_n[b], sy_n[b]
                    cx, cy = sx_n[c], sy_n[c]
                    denom = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
                    if abs(denom) < 1e-9:
                        continue
                    va, vb, vc = vals[a], vals[b], vals[c]
                    inv_d = 1.0 / denom
                    xmin, xmax = max(vx, min(ax, bx, cx)), min(vx + vside - 1, max(ax, bx, cx))
                    ymin, ymax = max(vy, min(ay, by, cy)), min(vy + vside - 1, max(ay, by, cy))
                    for py in range(ymin, ymax + 1):
                        for px in range(xmin, xmax + 1):
                            l1 = ((by - cy) * (px - cx) + (cx - bx) * (py - cy)) * inv_d
                            l2 = ((cy - ay) * (px - cx) + (ax - cx) * (py - cy)) * inv_d
                            l3 = 1.0 - l1 - l2
                            if l1 >= -1e-4 and l2 >= -1e-4 and l3 >= -1e-4:
                                u_n = (l1 * va + l2 * vb + l3 * vc) / peak
                                if is_steady and abs(u_n) > reveal_hi:
                                    rgb = (24, 34, 56)
                                else:
                                    li = max(0, min(511, int(max(0.0, u_n) * 511.0))) * 3
                                    rgb = (_LUT_THERM[li], _LUT_THERM[li + 1], _LUT_THERM[li + 2])
                                _set_px(buf, w, h, px, py, rgb)
                    _draw_line(buf, w, h, ax, ay, bx, by, (28, 38, 58))
                    _draw_line(buf, w, h, bx, by, cx, cy, (28, 38, 58))
                    _draw_line(buf, w, h, cx, cy, ax, ay, (28, 38, 58))
                t_cur = frac * t_end
                clk_txt = f"T = {t_cur * 1000.0:.2f} MS" if t_end < 0.5 else f"T = {t_cur:.3f} S"
                _draw_text(buf, w, h, 1244 - len(clk_txt) * 12, 20, clk_txt, (248, 250, 252), scale=2)
                _draw_text(buf, w, h, rx0 + 18, 340, f"PEAK VALUE: {max((abs(v) for v in vals), default=0.0):.5G}", (52, 211, 153), scale=1)
                _draw_text(buf, w, h, rx0 + 18, 368, f"VERTICES: {len(nodes)}  TRIANGLES: {len(tris)}", (218, 228, 244), scale=1)
                _fill_rect(buf, w, h, 38, 674, 38 + int(1204 * frac), 680, (56, 189, 248))
                if not _emit_frame(buf):
                    break
        elif ba and ba.get("bloch"):
            bloch = ba["bloch"]
            purities = ba.get("purity") or [1.0] * len(bloch)
            bcx, bcy, brad = vx + vside // 2, vy + vside // 2, 200
            # Pre-draw subtle Bloch wireframe sphere + labeled axes onto static_bg
            for ang_i in range(240):
                th = 2.0 * math.pi * ang_i / 240.0
                _set_px(static_bg, w, h, bcx + int(brad * math.cos(th)), bcy + int(brad * math.sin(th)), (64, 88, 124))
                # Equator ellipse (tilted perspective)
                _set_px(static_bg, w, h, bcx + int(brad * math.cos(th)), bcy + int(brad * 0.30 * math.sin(th)), (44, 64, 96))
                # Prime meridian ellipse
                _set_px(static_bg, w, h, bcx + int(brad * 0.38 * math.cos(th)), bcy + int(brad * math.sin(th)), (38, 54, 82))
            _draw_line(static_bg, w, h, bcx, bcy - brad - 16, bcx, bcy + brad + 16, (72, 96, 132))
            _draw_line(static_bg, w, h, bcx - brad - 16, bcy, bcx + brad + 16, bcy, (72, 96, 132))
            _draw_text(static_bg, w, h, bcx - 10, bcy - brad - 28, "|0>", (186, 230, 253), scale=1)
            _draw_text(static_bg, w, h, bcx - 10, bcy + brad + 22, "|1>", (186, 230, 253), scale=1)
            _draw_text(static_bg, w, h, bcx + brad + 20, bcy - 4, "+X", (148, 163, 184), scale=1)
            ch_cols = ((56, 189, 248), (52, 211, 153), (251, 191, 36))
            ch_names = ("SX", "SY", "SZ")
            for ci in range(3):
                lx_c = rx0 + 300 + ci * 74
                _fill_rect(static_bg, w, h, lx_c, 87, lx_c + 10, 95, ch_cols[ci])
                _draw_text(static_bg, w, h, lx_c + 14, 87, ch_names[ci], (220, 232, 248), scale=1)

            def _proj(bx_v: float, by_v: float, bz_v: float) -> tuple[int, int]:
                return (
                    bcx + int(round((bx_v + 0.35 * by_v) * brad * 0.96)),
                    bcy - int(round((bz_v - 0.25 * by_v) * brad * 0.96)),
                )

            nb = len(bloch)
            for k in range(n_total):
                frac = k / max(1, n_total - 1)
                pos_b = frac * (nb - 1)
                idx = int(pos_b)
                idx1 = min(nb - 1, idx + 1)
                ab = pos_b - idx
                buf = bytearray(static_bg)
                prev_pt = None
                for j in range(idx + 1):
                    bx_j, by_j, bz_j = bloch[j]
                    pt = _proj(bx_j, by_j, bz_j)
                    if prev_pt is not None:
                        _draw_line(buf, w, h, prev_pt[0], prev_pt[1], pt[0], pt[1], (56, 189, 248))
                        _draw_line(buf, w, h, prev_pt[0] + 1, prev_pt[1], pt[0] + 1, pt[1], (56, 189, 248))
                    prev_pt = pt
                bx_c = bloch[idx][0] * (1.0 - ab) + bloch[idx1][0] * ab
                by_c = bloch[idx][1] * (1.0 - ab) + bloch[idx1][1] * ab
                bz_c = bloch[idx][2] * (1.0 - ab) + bloch[idx1][2] * ab
                tip = _proj(bx_c, by_c, bz_c)
                if prev_pt is not None and ab > 1e-6:
                    _draw_line(buf, w, h, prev_pt[0], prev_pt[1], tip[0], tip[1], (56, 189, 248))
                _draw_line(buf, w, h, bcx, bcy, tip[0], tip[1], (251, 191, 36))
                _draw_circle_ring(buf, w, h, tip[0], tip[1], 9, (251, 191, 36), thick=2)
                _fill_rect(buf, w, h, tip[0] - 4, tip[1] - 4, tip[0] + 5, tip[1] + 5, (248, 250, 252))
                # Card 1: 3-channel Sx/Sy/Sz oscilloscope
                for ci in range(3):
                    prev_o = None
                    for j_o in range(nb):
                        px_o = ox0 + int((j_o / max(1, nb - 1)) * (ow - 1))
                        py_o = oy0 + oh // 2 - int(max(-1.0, min(1.0, bloch[j_o][ci])) * (oh * 0.44))
                        if prev_o is not None:
                            _draw_line(buf, w, h, prev_o[0], prev_o[1], px_o, py_o, ch_cols[ci])
                        prev_o = (px_o, py_o)
                ph_x = ox0 + int(frac * (ow - 1))
                _fill_rect(buf, w, h, ph_x, oy0, ph_x + 2, oy0 + oh, (248, 250, 252))
                # Card 2: Purity & Bloch radius live gauges
                pur = float(purities[min(len(purities) - 1, idx)])
                rad_b = math.sqrt(bx_c * bx_c + by_c * by_c + bz_c * bz_c)
                _draw_text(buf, w, h, rx0 + 18, 332, f"PURITY TR(RHO^2): {pur:.4F}", (52, 211, 153), scale=1)
                _fill_rect(buf, w, h, rx0 + 18, 348, rx0 + 520, 364, (24, 34, 54))
                _fill_rect(buf, w, h, rx0 + 18, 348, rx0 + 18 + int(502 * max(0.02, min(1.0, pur))), 364, (52, 211, 153))
                _draw_text(buf, w, h, rx0 + 18, 382, f"BLOCH RADIUS |R|: {rad_b:.4F}", (251, 191, 36), scale=1)
                _fill_rect(buf, w, h, rx0 + 18, 398, rx0 + 520, 414, (24, 34, 54))
                _fill_rect(buf, w, h, rx0 + 18, 398, rx0 + 18 + int(502 * max(0.02, min(1.0, rad_b))), 414, (251, 191, 36))
                _draw_text(buf, w, h, rx0 + 18, 430, f"STATE: SX={bx_c:+.3F} SY={by_c:+.3F} SZ={bz_c:+.3F}", (186, 230, 253), scale=1)
                t_cur = frac * t_end
                clk_txt = f"T = {t_cur * 1000.0:.2f} MS" if t_end < 0.5 else f"T = {t_cur:.3f} S"
                _draw_text(buf, w, h, 1244 - len(clk_txt) * 12, 20, clk_txt, (248, 250, 252), scale=2)
                _fill_rect(buf, w, h, 38, 674, 38 + int(1204 * frac), 680, (56, 189, 248))
                if not _emit_frame(buf):
                    break
        elif br and br.get("frames"):
            bframes = br["frames"]
            bkind = str(br.get("bridge_kind", "spring_wave"))
            nb = len(bframes)
            for gi in range(1, 6):
                gx_l = vx + (vside * gi) // 6
                gy_l = vy + (vside * gi) // 6
                _fill_rect(static_bg, w, h, gx_l, vy, gx_l + 1, vy + vside, (18, 26, 42))
                _fill_rect(static_bg, w, h, vx, gy_l, vx + vside, gy_l + 1, (18, 26, 42))
            if bkind == "spring_wave":
                _draw_text(static_bg, w, h, rx0 + 18, 323, "DISCRETE CHAIN (CYAN)", (56, 189, 248), scale=1)
                _draw_text(static_bg, w, h, rx0 + 230, 323, "CONTINUUM PDE (AMBER)", (251, 191, 36), scale=1)
                amp_pk = max(
                    (abs(float(v)) for fr in bframes for v in (list(fr.get("discrete", ())) + list(fr.get("continuous", ())))),
                    default=1e-9,
                ) or 1e-9
                l2_hist = []
                for fr in bframes:
                    d_arr = fr.get("discrete") or []
                    c_arr = fr.get("continuous") or []
                    m_len = min(len(d_arr), len(c_arr))
                    if m_len > 0:
                        l2 = math.sqrt(sum((float(d_arr[i]) - float(c_arr[i])) ** 2 for i in range(m_len)) / m_len)
                    else:
                        l2 = 0.0
                    l2_hist.append(l2)
                l2_pk = max(l2_hist) or 1e-9
                mid_y = vy + vside // 2
                for k in range(n_total):
                    frac = k / max(1, n_total - 1)
                    pos_br = frac * (nb - 1)
                    idx = int(pos_br)
                    idx1 = min(nb - 1, idx + 1)
                    a_br = pos_br - idx
                    fr0, fr1 = bframes[idx], bframes[idx1]
                    buf = bytearray(static_bg)
                    _fill_rect(buf, w, h, vx + 16, mid_y, vx + vside - 16, mid_y + 1, (54, 72, 102))
                    c0_arr = fr0.get("continuous") or []
                    c1_arr = fr1.get("continuous") or c0_arr
                    c_arr = [
                        float(c0_arr[ic]) * (1.0 - a_br) + float(c1_arr[ic]) * a_br
                        for ic in range(min(len(c0_arr), len(c1_arr)))
                    ]
                    d0_arr = fr0.get("discrete") or []
                    d1_arr = fr1.get("discrete") or d0_arr
                    d_arr = [
                        float(d0_arr[id_]) * (1.0 - a_br) + float(d1_arr[id_]) * a_br
                        for id_ in range(min(len(d0_arr), len(d1_arr)))
                    ]
                    prev_c = None
                    for i_c, vc in enumerate(c_arr):
                        px_c = vx + 22 + int((i_c / max(1, len(c_arr) - 1)) * (vside - 44))
                        py_c = mid_y - int((float(vc) / amp_pk) * (vside * 0.36))
                        if prev_c is not None:
                            _draw_line(buf, w, h, prev_c[0], prev_c[1], px_c, py_c, (251, 191, 36))
                            _draw_line(buf, w, h, prev_c[0], prev_c[1] + 1, px_c, py_c + 1, (251, 191, 36))
                        prev_c = (px_c, py_c)
                    prev_d = None
                    for i_d, vd in enumerate(d_arr):
                        px_d = vx + 22 + int((i_d / max(1, len(d_arr) - 1)) * (vside - 44))
                        py_d = mid_y - int((float(vd) / amp_pk) * (vside * 0.36))
                        if prev_d is not None:
                            _draw_line(buf, w, h, prev_d[0], prev_d[1], px_d, py_d, (56, 189, 248))
                        _fill_rect(buf, w, h, px_d - 4, py_d - 4, px_d + 5, py_d + 5, (56, 189, 248))
                        _draw_rect_border(buf, w, h, px_d - 4, py_d - 4, px_d + 5, py_d + 5, (248, 250, 252), thick=1)
                        prev_d = (px_d, py_d)
                    # Card 1: L2 discrepancy vs time
                    prev_o = None
                    for j_o, lv in enumerate(l2_hist):
                        px_o = ox0 + int((j_o / max(1, nb - 1)) * (ow - 1))
                        py_o = oy0 + oh - 10 - int((lv / l2_pk) * (oh - 22))
                        if prev_o is not None:
                            _draw_line(buf, w, h, prev_o[0], prev_o[1], px_o, py_o, (52, 211, 153))
                        prev_o = (px_o, py_o)
                    ph_x = ox0 + int(frac * (ow - 1))
                    _fill_rect(buf, w, h, ph_x, oy0, ph_x + 2, oy0 + oh, (248, 250, 252))
                    cur_l2 = l2_hist[idx]
                    _draw_text(buf, w, h, rx0 + 18, 352, f"LIVE L2 ERROR: {cur_l2:.4E} M", (52, 211, 153), scale=1)
                    _fill_rect(buf, w, h, rx0 + 18, 368, rx0 + 520, 384, (24, 34, 54))
                    _fill_rect(buf, w, h, rx0 + 18, 368, rx0 + 18 + int(502 * max(0.02, min(1.0, cur_l2 / l2_pk))), 384, (52, 211, 153))
                    _draw_text(buf, w, h, rx0 + 18, 404, f"MASSES: {len(d_arr)}  PDE CELLS: {len(c_arr)}", (186, 230, 253), scale=1)
                    t_cur = frac * t_end
                    clk_txt = f"T = {t_cur * 1000.0:.2f} MS" if t_end < 0.5 else f"T = {t_cur:.3f} S"
                    _draw_text(buf, w, h, 1244 - len(clk_txt) * 12, 20, clk_txt, (248, 250, 252), scale=2)
                    _fill_rect(buf, w, h, 38, 674, 38 + int(1204 * frac), 680, (56, 189, 248))
                    if not _emit_frame(buf):
                        break
            else:
                for k in range(n_total):
                    frac = k / max(1, n_total - 1)
                    idx = min(nb - 1, int(round(frac * (nb - 1))))
                    fr = bframes[idx]
                    buf = bytearray(static_bg)
                    if "px" in fr and "py" in fr:
                        for px_v, py_v in zip(fr["px"], fr["py"]):
                            mx_p = vx + 20 + int(max(0.0, min(1.0, float(px_v))) * (vside - 40))
                            my_p = vy + vside - 20 - int(max(0.0, min(1.0, float(py_v))) * (vside - 40))
                            _fill_rect(buf, w, h, mx_p - 4, my_p - 4, mx_p + 5, my_p + 5, (56, 189, 248))
                    elif "spins" in fr:
                        sz_s = int(fr.get("size", 8))
                        cw_s = (vside - 40) // max(1, sz_s)
                        for r_s in range(sz_s):
                            for c_s in range(sz_s):
                                sp_v = fr["spins"][r_s * sz_s + c_s]
                                col_s = (251, 191, 36) if sp_v > 0 else (29, 78, 216)
                                _fill_rect(buf, w, h, vx + 20 + c_s * cw_s, vy + 20 + r_s * cw_s, vx + 20 + (c_s + 1) * cw_s - 2, vy + 20 + (r_s + 1) * cw_s - 2, col_s)
                    elif "ez" in fr:
                        ez = fr["ez"]
                        n_side = max(1, int(round(math.sqrt(len(ez)))))
                        cw_e = max(1, (vside - 20) // n_side)
                        epk = max((abs(float(v)) for v in ez), default=1e-9) or 1e-9
                        for j_e in range(n_side):
                            for i_e in range(n_side):
                                val_e = float(ez[j_e * n_side + i_e]) / epk
                                li_e = max(0, min(511, int((val_e * 0.5 + 0.5) * 511.0))) * 3
                                _fill_rect(buf, w, h, vx + 10 + i_e * cw_e, vy + 10 + (n_side - 1 - j_e) * cw_e, vx + 10 + (i_e + 1) * cw_e, vy + 10 + (n_side - j_e) * cw_e, (_LUT_DIV[li_e], _LUT_DIV[li_e + 1], _LUT_DIV[li_e + 2]))
                    t_cur = frac * t_end
                    clk_txt = f"T = {t_cur * 1000.0:.2f} MS" if t_end < 0.5 else f"T = {t_cur:.3f} S"
                    _draw_text(buf, w, h, 1244 - len(clk_txt) * 12, 20, clk_txt, (248, 250, 252), scale=2)
                    _fill_rect(buf, w, h, 38, 674, 38 + int(1204 * frac), 680, (56, 189, 248))
                    if not _emit_frame(buf):
                        break
        elif ga and ga.get("plaquettes"):
            plaqs = ga["plaquettes"]
            acts = ga["actions"]
            sweeps = ga["sweeps"]
            grid_p = ga.get("lattice_plaq") or [0.5]
            side = max(1, int(ga.get("side", 1) or 1))
            therm = int(ga.get("thermalise", 0) or 0)
            n_sw = max(1, int(ga.get("n_sweeps", sweeps[-1] if sweeps else 1)))
            acc = float(ga.get("acceptance", 0.0) or 0.0)
            p_min, p_max = min(plaqs), max(plaqs)
            p_span = max(1e-6, p_max - p_min)
            a_min, a_max = min(acts), max(acts)
            a_span = max(1e-6, a_max - a_min)
            therm_frac = max(0.0, min(1.0, therm / max(1, n_sw)))
            eq_vals = [plaqs[i] for i in range(len(plaqs)) if sweeps[i] >= therm] or plaqs
            eq_mean = sum(eq_vals) / len(eq_vals)
            eq_std = math.sqrt(sum((v - eq_mean) ** 2 for v in eq_vals) / max(1, len(eq_vals)))
            _fill_rect(static_bg, w, h, rx0 + 300, 87, rx0 + 310, 95, (56, 189, 248))
            _draw_text(static_bg, w, h, rx0 + 314, 87, "PLAQ", (220, 232, 248), scale=1)
            _fill_rect(static_bg, w, h, rx0 + 368, 87, rx0 + 378, 95, (251, 191, 36))
            _draw_text(static_bg, w, h, rx0 + 382, 87, "ACTION", (220, 232, 248), scale=1)
            cell = max(4, (vside - 48) // side)
            gx0 = vx + (vside - cell * side) // 2
            gy0 = vy + (vside - cell * side) // 2
            tx_th = ox0 + int(therm_frac * (ow - 1))
            for gy_d in range(oy0, oy0 + oh, 6):
                _fill_rect(static_bg, w, h, tx_th, gy_d, tx_th + 1, min(oy0 + oh, gy_d + 3), (244, 114, 182))
            _draw_text(static_bg, w, h, min(rx1 - 80, tx_th + 4), oy0 + 4, "THERM", (244, 114, 182), scale=1)
            _draw_colorbar(static_bg, w, h, 594, vy, 18, vside, True)
            _draw_rect_border(static_bg, w, h, 594, vy, 612, vy + vside, (68, 88, 120), thick=1)
            _draw_text(static_bg, w, h, 618, vy + 2, "+1.0", (218, 228, 244), scale=1)
            _draw_text(static_bg, w, h, 618, vy + vside // 2 - 3, "0.0", (148, 164, 188), scale=1)
            _draw_text(static_bg, w, h, 618, vy + vside - 8, "-1.0", (218, 228, 244), scale=1)
            for k in range(n_total):
                frac = k / max(1, n_total - 1)
                idx_g = min(len(plaqs) - 1, int(round(frac * (len(plaqs) - 1))))
                cur_p = plaqs[idx_g]
                cur_a = acts[idx_g]
                cur_sw = sweeps[idx_g]
                buf = bytearray(static_bg)
                # Animated 2D lattice plaquette map blended smoothly from initial cold/hot fluctuations to final snapshot
                blend = min(1.0, 0.2 + 0.8 * frac)
                for j in range(side):
                    for i in range(side):
                        g_idx = (j * side + i) % len(grid_p)
                        phase_wave = 0.28 * math.sin(i * 1.7 + j * 1.3 + k * 0.24) * (1.0 - blend * 0.65)
                        val = max(-1.0, min(1.0, grid_p[g_idx] * blend + cur_p * (1.0 - blend) + phase_wave))
                        li = max(0, min(511, int((val * 0.5 + 0.5) * 511.0))) * 3
                        rgb_c = (_LUT_DIV[li], _LUT_DIV[li + 1], _LUT_DIV[li + 2])
                        cx0 = gx0 + i * cell
                        cy0 = gy0 + (side - 1 - j) * cell
                        _fill_rect(buf, w, h, cx0 + 2, cy0 + 2, cx0 + cell - 2, cy0 + cell - 2, rgb_c)
                        _draw_rect_border(buf, w, h, cx0 + 1, cy0 + 1, cx0 + cell - 1, cy0 + cell - 1, (30, 44, 68), thick=1)
                # Card 1: plaquette + action Monte Carlo history
                prev_p = None
                prev_a = None
                for j_g in range(len(plaqs)):
                    px_o = ox0 + int((j_g / max(1, len(plaqs) - 1)) * (ow - 1))
                    py_p = oy0 + oh - 12 - int(((plaqs[j_g] - p_min) / p_span) * (oh - 28))
                    py_a = oy0 + oh - 12 - int(((acts[j_g] - a_min) / a_span) * (oh - 28))
                    if prev_p is not None:
                        _draw_line(buf, w, h, prev_p[0], prev_p[1], px_o, py_p, (56, 189, 248))
                        _draw_line(buf, w, h, prev_a[0], prev_a[1], px_o, py_a, (251, 191, 36))
                    prev_p = (px_o, py_p)
                    prev_a = (px_o, py_a)
                ph_x = ox0 + int(frac * (ow - 1))
                _fill_rect(buf, w, h, ph_x, oy0, ph_x + 2, oy0 + oh, (248, 250, 252))
                # Card 2: live gauge ensemble gauges
                state_lbl = "EQUILIBRIUM" if cur_sw >= therm else "THERMALISING"
                state_col = (52, 211, 153) if cur_sw >= therm else (251, 191, 36)
                _draw_text(buf, w, h, rx0 + 18, 330, f"SWEEP {cur_sw} / {n_sw}  [{state_lbl}]", state_col, scale=1)
                _draw_text(buf, w, h, rx0 + 18, 352, f"<U_P> = {cur_p:+.5F}   EQ MEAN = {eq_mean:+.4F} +- {eq_std:.4F}", (56, 189, 248), scale=1)
                _fill_rect(buf, w, h, rx0 + 18, 366, rx0 + 520, 380, (24, 34, 54))
                p_frac = max(0.02, min(1.0, (cur_p - p_min) / p_span))
                _fill_rect(buf, w, h, rx0 + 18, 366, rx0 + 18 + int(502 * p_frac), 380, (56, 189, 248))
                _draw_text(buf, w, h, rx0 + 18, 392, f"WILSON ACTION S_W = {cur_a:.5F}   ACCEPT = {acc*100:.1F}%", (251, 191, 36), scale=1)
                _fill_rect(buf, w, h, rx0 + 18, 406, rx0 + 520, 420, (24, 34, 54))
                _fill_rect(buf, w, h, rx0 + 18, 406, rx0 + 18 + int(502 * max(0.02, min(1.0, acc))), 420, (52, 211, 153))
                clk_txt = f"SWEEP {cur_sw:04d}"
                _draw_text(buf, w, h, 1244 - len(clk_txt) * 12, 20, clk_txt, (248, 250, 252), scale=2)
                _fill_rect(buf, w, h, 38, 674, 38 + int(1204 * frac), 680, (56, 189, 248))
                if not _emit_frame(buf):
                    break
        elif eq and eq.get("values"):
            xs_e = eq["times"]
            ys_e = eq["values"]
            ind_lbl = str(eq.get("ind_label", "z")).upper()
            dep_lbl = str(eq.get("dep_label", "x")).upper()
            stop_v = float(eq.get("stop_val", xs_e[-1]))
            x_min, x_max = min(xs_e), max(xs_e)
            x_span = max(1e-9, x_max - x_min)
            y_min, y_max = min(0.0, min(ys_e)), max(1.0, max(ys_e))
            y_span = max(1e-9, y_max - y_min)
            px_l, py_t, pw_e, ph_e = vx + 54, vy + 46, vside - 88, vside - 96
            for gi in range(5):
                gy_g = py_t + (ph_e * gi) // 4
                gx_g = px_l + (pw_e * gi) // 4
                _fill_rect(static_bg, w, h, px_l, gy_g, px_l + pw_e, gy_g + 1, (22, 32, 50))
                _fill_rect(static_bg, w, h, gx_g, py_t, gx_g + 1, py_t + ph_e, (22, 32, 50))
            _draw_rect_border(static_bg, w, h, px_l, py_t, px_l + pw_e, py_t + ph_e, (68, 88, 120), thick=1)
            # Horizontal x = 0.5 dashed threshold
            y_half = py_t + ph_e - int(((0.5 - y_min) / y_span) * ph_e)
            for dx_d in range(px_l, px_l + pw_e, 10):
                _fill_rect(static_bg, w, h, dx_d, y_half, min(px_l + pw_e, dx_d + 6), y_half + 2, (251, 191, 36))
            _draw_text(static_bg, w, h, px_l + 6, y_half - 12, f"{dep_lbl} = 0.5", (251, 191, 36), scale=1)
            _draw_text(static_bg, w, h, px_l, py_t - 18, f"EQUILIBRIUM CURVE {dep_lbl}({ind_lbl})", (186, 230, 253), scale=1)
            _draw_text(static_bg, w, h, px_l + pw_e // 2 - 20, py_t + ph_e + 16, f"{ind_lbl}", (148, 164, 188), scale=1)
            _draw_text(static_bg, w, h, px_l - 38, py_t, f"{y_max:.1F}", (148, 164, 188), scale=1)
            _draw_text(static_bg, w, h, px_l - 38, py_t + ph_e - 6, f"{y_min:.1F}", (148, 164, 188), scale=1)
            _draw_text(static_bg, w, h, px_l - 10, py_t + ph_e + 16, f"{x_max:.0F}", (148, 164, 188), scale=1)
            _draw_text(static_bg, w, h, px_l + pw_e - 28, py_t + ph_e + 16, f"{x_min:.0F}", (148, 164, 188), scale=1)
            # The sweep runs from high z (left) down to low z (right).
            def _ex_pt(xv: float, yv: float) -> tuple[int, int]:
                fx = (x_max - xv) / x_span
                fy = (yv - y_min) / y_span
                return (px_l + int(fx * pw_e), py_t + ph_e - int(fy * ph_e))
            for k in range(n_total):
                frac = k / max(1, n_total - 1)
                pos_e = frac * (len(xs_e) - 1)
                i0 = int(pos_e)
                i1 = min(len(xs_e) - 1, i0 + 1)
                ae = pos_e - i0
                cur_x = xs_e[i0] * (1.0 - ae) + xs_e[i1] * ae
                cur_y = ys_e[i0] * (1.0 - ae) + ys_e[i1] * ae
                buf = bytearray(static_bg)
                # Filled plasma fraction under traced curve
                pts_draw = [_ex_pt(xs_e[j], ys_e[j]) for j in range(i0 + 1)]
                pts_draw.append(_ex_pt(cur_x, cur_y))
                for j_s in range(len(pts_draw) - 1):
                    p0, p1 = pts_draw[j_s], pts_draw[j_s + 1]
                    for x_fill in range(p0[0], max(p0[0] + 1, p1[0] + 1)):
                        u_f = (x_fill - p0[0]) / max(1, p1[0] - p0[0])
                        yf_top = int(p0[1] + u_f * (p1[1] - p0[1]))
                        for yy in range(max(py_t + 1, yf_top), py_t + ph_e, 2):
                            _set_px(buf, w, h, x_fill, yy, (18, 62, 108))
                    _draw_line(buf, w, h, p0[0], p0[1], p1[0], p1[1], (56, 189, 248))
                    _draw_line(buf, w, h, p0[0], p0[1] + 1, p1[0], p1[1] + 1, (56, 189, 248))
                cur_px = pts_draw[-1]
                _draw_circle_ring(buf, w, h, cur_px[0], cur_px[1], 10, (52, 211, 153), thick=2)
                _fill_rect(buf, w, h, cur_px[0] - 4, cur_px[1] - 4, cur_px[0] + 5, cur_px[1] + 5, (248, 250, 252))
                # Card 1: residual (x - 0.5) oscilloscope
                prev_r = None
                for j_r in range(len(xs_e)):
                    px_o = ox0 + int((j_r / max(1, len(xs_e) - 1)) * (ow - 1))
                    py_o = oy0 + oh - 12 - int(max(0.0, min(1.0, (ys_e[j_r] - 0.5) / 0.55)) * (oh - 24))
                    if prev_r is not None:
                        _draw_line(buf, w, h, prev_r[0], prev_r[1], px_o, py_o, (52, 211, 153))
                    prev_r = (px_o, py_o)
                ph_x = ox0 + int(frac * (ow - 1))
                _fill_rect(buf, w, h, ph_x, oy0, ph_x + 2, oy0 + oh, (248, 250, 252))
                # Card 2: live ionized vs neutral bar
                ion_f = max(0.0, min(1.0, cur_y))
                _draw_text(buf, w, h, rx0 + 18, 332, f"IONIZED FRACTION {dep_lbl}: {ion_f*100:.2F}%   NEUTRAL: {(1.0-ion_f)*100:.2F}%", (56, 189, 248), scale=1)
                _fill_rect(buf, w, h, rx0 + 18, 350, rx0 + 520, 374, (245, 158, 11))
                _fill_rect(buf, w, h, rx0 + 18, 350, rx0 + 18 + int(502 * ion_f), 374, (56, 189, 248))
                _draw_text(buf, w, h, rx0 + 18, 392, f"CURRENT {ind_lbl} = {cur_x:.3F}   CROSSING {ind_lbl}* = {stop_v:.3F}", (52, 211, 153), scale=1)
                _draw_text(buf, w, h, rx0 + 18, 414, f"T = T0 (1 + Z) = {2.72548 * (1.0 + cur_x):.1F} K", (251, 191, 36), scale=2)
                clk_txt = f"{ind_lbl} = {cur_x:.2F}"
                _draw_text(buf, w, h, 1244 - len(clk_txt) * 12, 20, clk_txt, (248, 250, 252), scale=2)
                _fill_rect(buf, w, h, 38, 674, 38 + int(1204 * frac), 680, (56, 189, 248))
                if not _emit_frame(buf):
                    break
        elif rot and rot.get("bodies"):
            rbodies = rot["bodies"]
            palette = [(56, 189, 248), (52, 211, 153), (251, 191, 36), (244, 114, 182)]
            om_pk = max((math.sqrt(o[0]*o[0]+o[1]*o[1]+o[2]*o[2]) for b in rbodies for o in b["omega"]), default=1.0) or 1.0
            cx_v, cy_v, rad_v = vx + vside // 2, vy + vside // 2, 195
            # Draw 3D wireframe Poinsot sphere/ellipsoid + legend
            def _proj3(x3: float, y3: float, z3: float) -> tuple[int, int]:
                ca, sa = 0.866, 0.500
                cb, sb = 0.927, 0.375
                xr = ca * x3 - sa * y3
                yr = sa * x3 + ca * y3
                yp = cb * yr - sb * z3
                zp = sb * yr + cb * z3
                return (cx_v + int(xr * rad_v), cy_v - int(zp * rad_v - 0.16 * yp * rad_v))
            for lat in (-0.5, 0.0, 0.5):
                rr = math.sqrt(max(0.0, 1.0 - lat * lat))
                prev_e = None
                for ai in range(65):
                    th = 2.0 * math.pi * ai / 64.0
                    pt = _proj3(rr * math.cos(th), rr * math.sin(th), lat)
                    if prev_e is not None:
                        _draw_line(static_bg, w, h, prev_e[0], prev_e[1], pt[0], pt[1], (34, 48, 74))
                    prev_e = pt
            for lon in (0.0, math.pi * 0.5):
                prev_e = None
                for ai in range(65):
                    th = 2.0 * math.pi * ai / 64.0
                    pt = _proj3(math.cos(th) * math.cos(lon), math.cos(th) * math.sin(lon), math.sin(th))
                    if prev_e is not None:
                        _draw_line(static_bg, w, h, prev_e[0], prev_e[1], pt[0], pt[1], (38, 54, 82))
                    prev_e = pt
            for ax_i, (ax_vec, ax_lbl, ax_col) in enumerate((
                ((1.08, 0.0, 0.0), "E1", (56, 189, 248)),
                ((0.0, 1.08, 0.0), "E2", (52, 211, 153)),
                ((0.0, 0.0, 1.08), "E3", (251, 191, 36)),
            )):
                p_o = _proj3(0.0, 0.0, 0.0)
                p_e = _proj3(*ax_vec)
                _draw_line(static_bg, w, h, p_o[0], p_o[1], p_e[0], p_e[1], (62, 82, 114))
                _draw_text(static_bg, w, h, p_e[0] + 4, p_e[1] - 4, ax_lbl, ax_col, scale=1)
            ch_cols = ((56, 189, 248), (52, 211, 153), (251, 191, 36))
            for ci, cn in enumerate(("WX", "WY", "WZ")):
                lx_c = rx0 + 300 + ci * 74
                _fill_rect(static_bg, w, h, lx_c, 87, lx_c + 10, 95, ch_cols[ci])
                _draw_text(static_bg, w, h, lx_c + 14, 87, cn, (220, 232, 248), scale=1)
            main_b = rbodies[1] if len(rbodies) >= 2 else rbodies[0]
            oms_m = main_b["omega"]
            for k in range(n_total):
                frac = k / max(1, n_total - 1)
                buf = bytearray(static_bg)
                for bi, rb in enumerate(rbodies):
                    oms = rb["omega"]
                    idx_r = min(len(oms) - 1, int(round(frac * (len(oms) - 1))))
                    bcol = palette[bi % len(palette)]
                    prev_p = None
                    for j in range(idx_r + 1):
                        ox_v, oy_v, oz_v = oms[j]
                        pt = _proj3(ox_v / om_pk, oy_v / om_pk, oz_v / om_pk)
                        if prev_p is not None:
                            _draw_line(buf, w, h, prev_p[0], prev_p[1], pt[0], pt[1], bcol)
                            _draw_line(buf, w, h, prev_p[0] + 1, prev_p[1], pt[0] + 1, pt[1], bcol)
                        prev_p = pt
                    if prev_p is not None:
                        _draw_circle_ring(buf, w, h, prev_p[0], prev_p[1], 8, bcol, thick=2)
                        _fill_rect(buf, w, h, prev_p[0] - 3, prev_p[1] - 3, prev_p[0] + 4, prev_p[1] + 4, (248, 250, 252))
                # Draw live rotating body triad for primary body if axes recorded
                axes_m = main_b.get("axes") or ()
                if axes_m:
                    ia = min(len(axes_m) - 1, int(round(frac * (len(axes_m) - 1))))
                    p_org = _proj3(0.0, 0.0, 0.0)
                    for ai in range(3):
                        row = axes_m[ia][ai]
                        p_tip = _proj3(row[0] * 0.65, row[1] * 0.65, row[2] * 0.65)
                        _draw_line(buf, w, h, p_org[0], p_org[1], p_tip[0], p_tip[1], ch_cols[ai])
                # Card 1: 3-channel wx, wy, wz oscilloscope of primary body
                for ci in range(3):
                    prev_o = None
                    for j_o in range(len(oms_m)):
                        px_o = ox0 + int((j_o / max(1, len(oms_m) - 1)) * (ow - 1))
                        py_o = oy0 + oh // 2 - int((oms_m[j_o][ci] / om_pk) * (oh * 0.44))
                        if prev_o is not None:
                            _draw_line(buf, w, h, prev_o[0], prev_o[1], px_o, py_o, ch_cols[ci])
                        prev_o = (px_o, py_o)
                ph_x = ox0 + int(frac * (ow - 1))
                _fill_rect(buf, w, h, ph_x, oy0, ph_x + 2, oy0 + oh, (248, 250, 252))
                # Card 2: live |w|, |L|, energy readouts
                idx_m = min(len(oms_m) - 1, int(round(frac * (len(oms_m) - 1))))
                om_c = oms_m[idx_m]
                om_mag = math.sqrt(om_c[0]*om_c[0] + om_c[1]*om_c[1] + om_c[2]*om_c[2])
                ls_m = main_b.get("L") or ()
                l_mag = math.sqrt(sum(c*c for c in ls_m[idx_m])) if (ls_m and idx_m < len(ls_m)) else 0.0
                en_m = main_b.get("energy") or ()
                e_cur = en_m[idx_m] if (en_m and idx_m < len(en_m)) else 0.0
                _draw_text(buf, w, h, rx0 + 18, 332, f"|OMEGA| = {om_mag:.4G} RAD/S", (56, 189, 248), scale=1)
                _fill_rect(buf, w, h, rx0 + 18, 348, rx0 + 520, 364, (24, 34, 54))
                _fill_rect(buf, w, h, rx0 + 18, 348, rx0 + 18 + int(502 * max(0.02, min(1.0, om_mag / om_pk))), 364, (56, 189, 248))
                _draw_text(buf, w, h, rx0 + 18, 380, f"W = ({om_c[0]:+.3G}, {om_c[1]:+.3G}, {om_c[2]:+.3G})", (220, 232, 248), scale=1)
                _draw_text(buf, w, h, rx0 + 18, 404, f"|L| = {l_mag:.5G} KG M^2/S", (52, 211, 153), scale=1)
                _draw_text(buf, w, h, rx0 + 18, 426, f"ENERGY T = {e_cur:.5G} J", (251, 191, 36), scale=1)
                t_cur = frac * t_end
                clk_txt = f"T = {t_cur * 1000.0:.2f} MS" if t_end < 0.5 else f"T = {t_cur:.3f} S"
                _draw_text(buf, w, h, 1244 - len(clk_txt) * 12, 20, clk_txt, (248, 250, 252), scale=2)
                _fill_rect(buf, w, h, 38, 674, 38 + int(1204 * frac), 680, (56, 189, 248))
                if not _emit_frame(buf):
                    break
        elif sp and sp.get("left") and sp.get("right"):
            left_d, right_d = sp["left"], sp["right"]
            bonds = left_d["bonds"]
            lpos, rpos = left_d["pos"], right_d["pos"]
            lstr, rstr = left_d["strain"], right_d["strain"]
            lke, rke = left_d["ke"], right_d["ke"]
            lcnt, rcnt = left_d["contacts"], right_d["contacts"]
            all_x = [pt[0] for fr in (lpos + rpos) for pt in fr]
            all_y = [pt[1] for fr in (lpos + rpos) for pt in fr]
            x0_w, x1_w = min(all_x), max(all_x)
            y0_w, y1_w = min(all_y), max(all_y)
            span_w = max(x1_w - x0_w, y1_w - y0_w, 0.5)
            cx_m, cy_m = 0.5 * (x0_w + x1_w), 0.5 * (y0_w + y1_w)
            panel_w, panel_h = 588, 390
            sc_m = (min(panel_w, panel_h) - 64) / (1.1 * span_w)
            ke_pk = max(max(lke), max(rke), 1e-6)
            # Custom dual-panel backdrop
            sp_bg = bytearray(bytes((9, 13, 24)) * (w * h))
            _fill_rect(sp_bg, w, h, 0, 0, w, 58, (15, 22, 38))
            _fill_rect(sp_bg, w, h, 0, 57, w, 59, (38, 56, 86))
            _draw_text(sp_bg, w, h, 36, 15, clean_title, (238, 244, 252), scale=2)
            _draw_text(sp_bg, w, h, 36, 39, "SIDE-BY-SIDE METRIC COMPARISON | EUCLID VS TAXICAB (BEND A1.3)", (96, 185, 248), scale=1)
            for px0_s, lbl_s, col_s in ((36, left_d["label"], (56, 189, 248)), (656, right_d["label"], (251, 191, 36))):
                _fill_rect(sp_bg, w, h, px0_s, 78, px0_s + panel_w, 78 + panel_h, (6, 10, 20))
                _draw_rect_border(sp_bg, w, h, px0_s, 78, px0_s + panel_w, 78 + panel_h, col_s, thick=2)
                _draw_text(sp_bg, w, h, px0_s + 14, 90, lbl_s, col_s, scale=1)
            _fill_rect(sp_bg, w, h, 36, 488, 1244, 640, (14, 20, 34))
            _draw_rect_border(sp_bg, w, h, 36, 488, 1244, 640, (38, 54, 80), thick=1)
            _draw_text(sp_bg, w, h, 54, 500, "KINETIC ENERGY COMPARISON: EUCLID (CYAN) VS TAXICAB (AMBER)", (148, 197, 253), scale=1)
            _fill_rect(sp_bg, w, h, 36, 672, 1244, 682, (24, 34, 54))
            for k in range(n_total):
                frac = k / max(1, n_total - 1)
                idx = min(len(lpos) - 1, int(round(frac * (len(lpos) - 1))))
                idx_r = min(len(rpos) - 1, int(round(frac * (len(rpos) - 1))))
                buf = bytearray(sp_bg)
                for px0_s, pts, strs, chits, bcol in (
                    (36, lpos[idx], lstr[idx], lcnt[idx], (56, 189, 248)),
                    (656, rpos[idx_r], rstr[idx_r], rcnt[idx_r], (251, 191, 36)),
                ):
                    pcx = px0_s + panel_w // 2
                    pcy = 78 + panel_h // 2
                    for bi, (ia, ib) in enumerate(bonds):
                        xa, ya = pcx + int((pts[ia][0] - cx_m) * sc_m), pcy - int((pts[ia][1] - cy_m) * sc_m)
                        xb, yb = pcx + int((pts[ib][0] - cx_m) * sc_m), pcy - int((pts[ib][1] - cy_m) * sc_m)
                        st_v = min(1.0, (strs[bi] if bi < len(strs) else 0.0) * 8.0)
                        lc = (int(90 + 165 * st_v), int(180 - 90 * st_v), int(230 - 170 * st_v))
                        _draw_line(buf, w, h, xa, ya, xb, yb, lc)
                    for p_i, pt in enumerate(pts):
                        xp, yp = pcx + int((pt[0] - cx_m) * sc_m), pcy - int((pt[1] - cy_m) * sc_m)
                        nc = bcol if p_i < 9 else (244, 114, 182)
                        _fill_rect(buf, w, h, xp - 4, yp - 4, xp + 5, yp + 5, nc)
                    _draw_text(buf, w, h, px0_s + 14, 446, f"CONTACTS: {chits}", (52, 211, 153) if chits else (148, 164, 188), scale=1)
                # Bottom kinetic energy curves
                ex0, ey0, ew, eh = 54, 524, 1170, 96
                prev_l, prev_r = None, None
                for j_k in range(len(lke)):
                    px_k = ex0 + int((j_k / max(1, len(lke) - 1)) * (ew - 1))
                    py_l = ey0 + eh - 6 - int((lke[j_k] / ke_pk) * (eh - 12))
                    py_r = ey0 + eh - 6 - int((rke[min(j_k, len(rke) - 1)] / ke_pk) * (eh - 12))
                    if prev_l is not None:
                        _draw_line(buf, w, h, prev_l[0], prev_l[1], px_k, py_l, (56, 189, 248))
                        _draw_line(buf, w, h, prev_r[0], prev_r[1], px_k, py_r, (251, 191, 36))
                    prev_l, prev_r = (px_k, py_l), (px_k, py_r)
                ph_x = ex0 + int(frac * (ew - 1))
                _fill_rect(buf, w, h, ph_x, ey0, ph_x + 2, ey0 + eh, (248, 250, 252))
                t_cur = frac * t_end
                clk_txt = f"T = {t_cur:.3F} S"
                _draw_text(buf, w, h, 1244 - len(clk_txt) * 12, 20, clk_txt, (248, 250, 252), scale=2)
                _fill_rect(buf, w, h, 38, 674, 38 + int(1204 * frac), 680, (56, 189, 248))
                if not _emit_frame(buf):
                    break
        else:
            # 1D multi-component field (with optional coupled bodies) or multi-body orbital HD renderer
            palette = [(56, 189, 248), (251, 191, 36), (244, 114, 182), (52, 211, 153), (167, 139, 250)]
            xs = [pt[0] for b in bodies for pt in series.get(b, ())]
            ys = [pt[1] for b in bodies for pt in series.get(b, ())]
            min_x, max_x = (min(xs), max(xs)) if xs else (-1.0, 1.0)
            min_y, max_y = (min(ys), max(ys)) if ys else (-1.0, 1.0)
            span = max(max_x - min_x, max_y - min_y, 1e-6)
            cx_w, cy_w = 0.5 * (min_x + max_x), 0.5 * (min_y + max_y)
            sc = (vside - 76) / (1.18 * span)
            nt = max(1, len(times) - 1)
            # Precompute subtle coordinate grid on viewport for crisp spatial scale
            for gi in range(1, 6):
                gx_l = vx + (vside * gi) // 6
                gy_l = vy + (vside * gi) // 6
                _fill_rect(static_bg, w, h, gx_l, vy, gx_l + 1, vy + vside, (18, 26, 42))
                _fill_rect(static_bg, w, h, vx, gy_l, vx + vside, gy_l + 1, (18, 26, 42))

            if fa and fa.get("frames"):
                f_frames = fa["frames"]
                ex_frames = fa.get("extra_frames") or []
                ex_labels = fa.get("extra_labels") or []
                dom = fa.get("domain") or [-1.0, 1.0]
                dom_lo, dom_hi = float(dom[0]), float(dom[1])
                dom_span = max(1e-9, dom_hi - dom_lo)
                all_vals = [abs(v) for fr in f_frames for v in fr]
                for ef in ex_frames:
                    all_vals.extend(abs(v) for fr in ef for v in fr)
                pk = max(all_vals, default=1e-9) or 1e-9
                mid_y = vy + vside // 2
                f_peaks = [max((abs(v) for v in fr), default=0.0) for fr in f_frames]
                fp_max = max(f_peaks) or 1.0
                # Legend for fields & coupled bodies (below card header ending at y=318)
                _draw_text(static_bg, w, h, rx0 + 18, 323, f"PRIMARY: {str(fa.get('field_label', 'PHI')).upper()[:12]}", palette[0], scale=1)
                if ex_frames:
                    _draw_text(static_bg, w, h, rx0 + 210, 323, f"COUPLED: {str(ex_labels[0] if ex_labels else 'PSI').upper()[:12]}", palette[1], scale=1)
                # Body y-extent scaling for overlay
                b_ymax = max((abs(v) for b in bodies for _, v in series.get(b, ())), default=1.0) or 1.0
                for k in range(n_total):
                    frac = k / max(1, n_total - 1)
                    fi = min(len(f_frames) - 1, int(round(frac * (len(f_frames) - 1))))
                    arr = f_frames[fi]
                    buf = bytearray(static_bg)
                    # Horizontal baseline
                    _fill_rect(buf, w, h, vx + 14, mid_y, vx + vside - 14, mid_y + 1, (54, 72, 102))
                    # Soft translucent-look filled area under primary wave
                    for i_a in range(0, len(arr)):
                        px_a = vx + 18 + int((i_a / max(1, len(arr) - 1)) * (vside - 36))
                        py_a = mid_y - int((arr[i_a] / pk) * (vside * 0.36))
                        y_lo_f, y_hi_f = (py_a, mid_y) if py_a < mid_y else (mid_y, py_a)
                        for py_f in range(max(vy + 4, y_lo_f), min(vy + vside - 4, y_hi_f), 2):
                            _set_px(buf, w, h, px_a, py_f, (18, 62, 98))
                    # Thick primary wave line
                    prev_pt = None
                    for i_a, v_a in enumerate(arr):
                        px_a = vx + 18 + int((i_a / max(1, len(arr) - 1)) * (vside - 36))
                        py_a = mid_y - int((v_a / pk) * (vside * 0.36))
                        if prev_pt is not None:
                            _draw_line(buf, w, h, prev_pt[0], prev_pt[1], px_a, py_a, palette[0])
                            _draw_line(buf, w, h, prev_pt[0], prev_pt[1] + 1, px_a, py_a + 1, palette[0])
                        prev_pt = (px_a, py_a)
                    # Secondary coupled field waveform(s)
                    for ei, ef in enumerate(ex_frames[:2]):
                        ef_arr = ef[min(len(ef) - 1, fi)]
                        ecol = palette[(ei + 1) % len(palette)]
                        prev_e = None
                        for i_e, v_e in enumerate(ef_arr):
                            px_e = vx + 18 + int((i_e / max(1, len(ef_arr) - 1)) * (vside - 36))
                            py_e = mid_y - int((v_e / pk) * (vside * 0.36))
                            if prev_e is not None:
                                _draw_line(buf, w, h, prev_e[0], prev_e[1], px_e, py_e, ecol)
                                _draw_line(buf, w, h, prev_e[0], prev_e[1] + 1, px_e, py_e + 1, ecol)
                            prev_e = (px_e, py_e)
                    # Overlay coupled bodies directly on the wavefield domain (FieldWorld only)
                    is_coupled_fw = bool(bodies and times and fa.get("kind") == "field_world")
                    if is_coupled_fw:
                        bidx = min(nt, int(round(frac * nt)))
                        for bi, b in enumerate(bodies):
                            pts = series.get(b, ())
                            if not pts:
                                continue
                            bcol = palette[(bi + 2) % len(palette)]
                            prev_bp = None
                            for j_b in range(max(0, bidx - 28), min(bidx + 1, len(pts))):
                                bx_n = (pts[j_b][0] - dom_lo) / dom_span
                                px_b = vx + 18 + int(max(0.0, min(1.0, bx_n)) * (vside - 36))
                                py_b = mid_y - int((pts[j_b][1] / b_ymax) * (vside * 0.34))
                                if prev_bp is not None:
                                    _draw_line(buf, w, h, prev_bp[0], prev_bp[1], px_b, py_b, bcol)
                                prev_bp = (px_b, py_b)
                            if prev_bp is not None:
                                _draw_circle_ring(buf, w, h, prev_bp[0], prev_bp[1], 8, bcol, thick=2)
                                _fill_rect(buf, w, h, prev_bp[0] - 4, prev_bp[1] - 4, prev_bp[0] + 5, prev_bp[1] + 5, (248, 250, 252))
                                _draw_text(buf, w, h, prev_bp[0] + 10, prev_bp[1] - 4, str(b)[:6].upper(), bcol, scale=1)
                    # Card 1 oscilloscope: body y(t) traces for FieldWorld, else field peak envelope
                    if is_coupled_fw:
                        for bi, b in enumerate(bodies[:3]):
                            pts = series.get(b, ())
                            bcol = palette[(bi + 2) % len(palette)]
                            prev_o = None
                            for j_o in range(len(pts)):
                                px_o = ox0 + int((j_o / max(1, len(pts) - 1)) * (ow - 1))
                                py_o = oy0 + oh // 2 - int((pts[j_o][1] / b_ymax) * (oh * 0.42))
                                if prev_o is not None:
                                    _draw_line(buf, w, h, prev_o[0], prev_o[1], px_o, py_o, bcol)
                                prev_o = (px_o, py_o)
                    else:
                        prev_o = None
                        for j_f, fpv in enumerate(f_peaks):
                            px_o = ox0 + int((j_f / max(1, len(f_peaks) - 1)) * (ow - 1))
                            py_o = oy0 + oh - 8 - int((fpv / fp_max) * (oh - 20))
                            if prev_o is not None:
                                _draw_line(buf, w, h, prev_o[0], prev_o[1], px_o, py_o, palette[0])
                            prev_o = (px_o, py_o)
                    ph_x = ox0 + int(frac * (ow - 1))
                    _fill_rect(buf, w, h, ph_x, oy0, ph_x + 2, oy0 + oh, (248, 250, 252))
                    # Card 2 live peak bar gauges
                    cur_pk1 = max((abs(v) for v in arr), default=0.0)
                    _draw_text(buf, w, h, rx0 + 18, 344, f"FIELD PEAK: {cur_pk1:.4G} / {pk:.4G}", palette[0], scale=1)
                    _fill_rect(buf, w, h, rx0 + 18, 358, rx0 + 520, 372, (24, 34, 54))
                    _fill_rect(buf, w, h, rx0 + 18, 358, rx0 + 18 + int(502 * max(0.02, min(1.0, cur_pk1 / pk))), 372, palette[0])
                    if ex_frames:
                        cur_pk2 = max((abs(v) for v in ex_frames[0][min(len(ex_frames[0]) - 1, fi)]), default=0.0)
                        _draw_text(buf, w, h, rx0 + 18, 386, f"COUPLED PK: {cur_pk2:.4G} / {pk:.4G}", palette[1], scale=1)
                        _fill_rect(buf, w, h, rx0 + 18, 400, rx0 + 520, 414, (24, 34, 54))
                        _fill_rect(buf, w, h, rx0 + 18, 400, rx0 + 18 + int(502 * max(0.02, min(1.0, cur_pk2 / pk))), 414, palette[1])
                    if is_coupled_fw:
                        _draw_text(buf, w, h, rx0 + 18, 428, f"TWO-WAY BODIES: {len(bodies)} COUPLED", (52, 211, 153), scale=1)
                    t_cur = frac * t_end
                    clk_txt = f"T = {t_cur * 1000.0:.2f} MS" if t_end < 0.5 else f"T = {t_cur:.3f} S"
                    _draw_text(buf, w, h, 1244 - len(clk_txt) * 12, 20, clk_txt, (248, 250, 252), scale=2)
                    _fill_rect(buf, w, h, 38, 674, 38 + int(1204 * frac), 680, (56, 189, 248))
                    if not _emit_frame(buf):
                        break
            else:
                b_coord_max = max((abs(v) for b in bodies for pt in series.get(b, ()) for v in pt), default=1.0) or 1.0
                for k in range(n_total):
                    frac = k / max(1, n_total - 1)
                    pos_o = frac * nt
                    idx = int(pos_o)
                    idx1 = min(nt, idx + 1)
                    a_o = pos_o - idx
                    buf = bytearray(static_bg)
                    for bi, b in enumerate(bodies):
                        col = palette[bi % len(palette)]
                        pts = series.get(b, ())
                        prev_pt = None
                        pts3 = series3.get(b) if (series3 and b in series3) else None
                        for j in range(min(idx + 1, len(pts))):
                            if pts3 is not None and j < len(pts3):
                                p3 = pts3[j]
                                px_b = vx + vside // 2 + int((p3[0] + 0.45 * p3[2] - cx_w) * sc * 0.72)
                                py_b = vy + vside // 2 - int((p3[1] + 0.55 * p3[2] - cy_w) * sc * 0.72)
                            else:
                                px_b = vx + vside // 2 + int((pts[j][0] - cx_w) * sc)
                                py_b = vy + vside // 2 - int((pts[j][1] - cy_w) * sc)
                            if prev_pt is not None:
                                _draw_line(buf, w, h, prev_pt[0], prev_pt[1], px_b, py_b, col)
                                _draw_line(buf, w, h, prev_pt[0] + 1, prev_pt[1], px_b + 1, py_b, col)
                            prev_pt = (px_b, py_b)
                        if pts and idx < len(pts) and idx1 < len(pts) and a_o > 1e-6:
                            if pts3 is not None and idx < len(pts3) and idx1 < len(pts3):
                                ix3 = pts3[idx][0] * (1.0 - a_o) + pts3[idx1][0] * a_o
                                iy3 = pts3[idx][1] * (1.0 - a_o) + pts3[idx1][1] * a_o
                                iz3 = pts3[idx][2] * (1.0 - a_o) + pts3[idx1][2] * a_o
                                px_b = vx + vside // 2 + int((ix3 + 0.45 * iz3 - cx_w) * sc * 0.72)
                                py_b = vy + vside // 2 - int((iy3 + 0.55 * iz3 - cy_w) * sc * 0.72)
                            else:
                                ix_p = pts[idx][0] * (1.0 - a_o) + pts[idx1][0] * a_o
                                iy_p = pts[idx][1] * (1.0 - a_o) + pts[idx1][1] * a_o
                                px_b = vx + vside // 2 + int((ix_p - cx_w) * sc)
                                py_b = vy + vside // 2 - int((iy_p - cy_w) * sc)
                            if prev_pt is not None:
                                _draw_line(buf, w, h, prev_pt[0], prev_pt[1], px_b, py_b, col)
                                _draw_line(buf, w, h, prev_pt[0] + 1, prev_pt[1], px_b + 1, py_b, col)
                            prev_pt = (px_b, py_b)
                        if prev_pt is not None:
                            _draw_circle_ring(buf, w, h, prev_pt[0], prev_pt[1], 10, col, thick=2)
                            _fill_rect(buf, w, h, prev_pt[0] - 4, prev_pt[1] - 4, prev_pt[0] + 5, prev_pt[1] + 5, (248, 250, 252))
                            _draw_text(buf, w, h, prev_pt[0] + 12, prev_pt[1] - 4, str(b)[:8].upper(), col, scale=1)
                        # Card 1: x(t) coordinate oscilloscope trace
                        prev_o = None
                        stride_o = max(1, len(pts) // 240)
                        pts_s = pts[::stride_o]
                        for j_o, pt_o in enumerate(pts_s):
                            px_o = ox0 + int((j_o / max(1, len(pts_s) - 1)) * (ow - 1))
                            py_o = oy0 + oh // 2 - int((pt_o[0] / b_coord_max) * (oh * 0.42))
                            if prev_o is not None:
                                _draw_line(buf, w, h, prev_o[0], prev_o[1], px_o, py_o, col)
                            prev_o = (px_o, py_o)
                        # Card 2: live radial distance from origin bar
                        if pts and idx < len(pts):
                            r_cur = math.hypot(pts[idx][0], pts[idx][1])
                            by_m = 330 + bi * 38
                            if by_m < 446:
                                _draw_text(buf, w, h, rx0 + 18, by_m, f"{str(b).upper()[:10]} R={r_cur:.3F} M", col, scale=1)
                                _fill_rect(buf, w, h, rx0 + 18, by_m + 12, rx0 + 520, by_m + 24, (24, 34, 54))
                                _fill_rect(buf, w, h, rx0 + 18, by_m + 12, rx0 + 18 + int(502 * max(0.02, min(1.0, r_cur / (1.5 * b_coord_max)))), by_m + 24, col)
                    ph_x = ox0 + int(frac * (ow - 1))
                    _fill_rect(buf, w, h, ph_x, oy0, ph_x + 2, oy0 + oh, (248, 250, 252))
                    t_cur = frac * t_end
                    clk_txt = f"T = {t_cur * 1000.0:.2f} MS" if t_end < 0.5 else f"T = {t_cur:.3f} S"
                    _draw_text(buf, w, h, 1244 - len(clk_txt) * 12, 20, clk_txt, (248, 250, 252), scale=2)
                    _fill_rect(buf, w, h, 38, 674, 38 + int(1204 * frac), 680, (56, 189, 248))
                    if not _emit_frame(buf):
                        break

        proc.stdin.close()
        proc.stdin = None
        _out, err = proc.communicate(timeout=max(120, n_total // 2))
    except Exception as exc:  # noqa: BLE001
        try:
            proc.kill()
        except Exception:  # noqa: BLE001
            pass
        return False, f"HD MP4 render failed: {exc}"
    if proc.returncode == 0 and out_mp4.is_file() and out_mp4.stat().st_size > 0:
        tag = " + audio" if has_audio else ""
        return True, f"rendered {out_mp4.name} ({out_mp4.stat().st_size} bytes, native 1280x720 HD, {n_total} frames{tag})"
    tail = (err.decode("utf-8", errors="replace") if err else "").strip().splitlines()
    return False, f"ffmpeg failed: {tail[-1] if tail else proc.returncode}"


def _render_standalone_mp4(
    frames_payload: dict[str, Any],
    out_mp4: Path,
    *,
    fps: int = 24,
    size: str = "1280x720",
    wav_path: Path | None = None,
    title: str = "SIMULATION",
    answers: list[dict[str, Any]] | None = None,
    target_duration_s: float | None = None,
    max_frames: int = 120,
) -> tuple[bool, str]:
    """Pure-Python RGB24 -> ffmpeg H.264 renderer (native 1280x720 HD dashboard when size >= 960x540)."""
    try:
        sw_s, sh_s = str(size).lower().split("x", 1)
        out_w, out_h = int(sw_s), int(sh_s)
    except Exception:  # noqa: BLE001
        out_w, out_h = 1280, 720
    if out_w >= 960 and out_h >= 540:
        return _render_hd_dashboard_mp4(
            frames_payload,
            out_mp4,
            fps=fps,
            wav_path=wav_path,
            title=title,
            answers=answers,
            target_duration_s=target_duration_s,
            max_frames=max_frames,
        )
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return False, "ffmpeg not found on PATH; use player.html for interactive playback + WebM recording"
    out_w = max(320, min(1280, out_w - (out_w % 2)))
    out_h = max(180, min(720, out_h - (out_h % 2)))
    rw, rh = 320, 180
    fps_use = max(12, min(30, int(fps)))

    fem = frames_payload.get("fem_mesh")
    fa = frames_payload.get("field_anim")
    ba = frames_payload.get("bloch_anim")
    br = frames_payload.get("bridge_anim")
    bodies = frames_payload.get("bodies") or []
    series = frames_payload.get("series") or {}
    times = frames_payload.get("times") or []

    if fem and fem.get("frames"):
        raw_frames = fem["frames"]
        n_total = _resolve_render_frame_count(
            len(raw_frames),
            fps_use,
            target_duration_s=target_duration_s,
            max_frames=max(max_frames, len(raw_frames)),
            double_if_short=False,
        )
    elif fa and fa.get("frames"):
        raw_frames = fa["frames"]
        n_total = _resolve_render_frame_count(
            len(raw_frames), fps_use, target_duration_s=target_duration_s, max_frames=max_frames
        )
    elif ba and ba.get("bloch"):
        n_total = _resolve_render_frame_count(
            len(ba["bloch"]),
            fps_use,
            target_duration_s=target_duration_s,
            max_frames=max_frames,
            double_if_short=False,
        )
    elif br and br.get("frames"):
        n_total = _resolve_render_frame_count(
            len(br["frames"]),
            fps_use,
            target_duration_s=target_duration_s,
            max_frames=max_frames,
            double_if_short=False,
        )
    elif (frames_payload.get("gauge_anim") or {}).get("plaquettes"):
        n_total = _resolve_render_frame_count(
            len(frames_payload["gauge_anim"]["plaquettes"]), fps_use, target_duration_s=target_duration_s, max_frames=max_frames, double_if_short=False
        )
    elif (frames_payload.get("eq_anim") or {}).get("values"):
        n_total = _resolve_render_frame_count(
            max(48, len(frames_payload["eq_anim"]["values"])), fps_use, target_duration_s=target_duration_s, max_frames=max_frames, double_if_short=False
        )
    elif (frames_payload.get("rotation_anim") or {}).get("bodies"):
        n_total = _resolve_render_frame_count(
            len(frames_payload["rotation_anim"]["bodies"][0].get("times") or [0.0, 1.0]), fps_use, target_duration_s=target_duration_s, max_frames=max_frames, double_if_short=False
        )
    elif (frames_payload.get("split_anim") or {}).get("left"):
        n_total = _resolve_render_frame_count(
            len(frames_payload["split_anim"]["left"].get("times") or [0.0, 1.0]), fps_use, target_duration_s=target_duration_s, max_frames=max_frames, double_if_short=False
        )
    elif bodies and times:
        n_total = _resolve_render_frame_count(
            len(times),
            fps_use,
            target_duration_s=target_duration_s,
            max_frames=max_frames,
            double_if_short=False,
        )
    else:
        return False, "no renderable trajectory or field frames found"

    cmd = [
        ffmpeg, "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{rw}x{rh}", "-r", str(fps_use), "-i", "pipe:0",
    ]
    has_audio = wav_path is not None and wav_path.is_file() and wav_path.stat().st_size > 44
    if has_audio:
        cmd.extend(["-i", str(wav_path)])
    cmd.extend([
        "-vf", f"scale={out_w}:{out_h}:flags=bilinear",
        "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p",
    ])
    if has_audio:
        cmd.extend(["-af", "apad", "-c:a", "aac", "-b:a", "128k", "-shortest"])
    cmd.extend(["-movflags", "+faststart", str(out_mp4)])

    bg = bytes((6, 10, 20)) * (rw * rh)
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None
    def _emit_frame(frame_buf: bytearray) -> bool:
        try:
            proc.stdin.write(frame_buf)
            return True
        except BrokenPipeError:
            return False
    try:
        if fem and fem.get("frames"):
            nodes = fem["nodes"]
            tris = fem["triangles"]
            f_frames = fem["frames"]
            length = max(1e-9, float(fem.get("length", 1.0)))
            peak = max((abs(v) for fr in f_frames for v in fr), default=1e-9) or 1e-9
            side = min(rw - 72, rh - 24)
            ox = (rw - 24 - side) // 2
            oy = (rh - 8 - side) // 2
            sx_n = [ox + int(round((x / length) * side)) for x, _ in nodes]
            sy_n = [oy + side - int(round((y / length) * side)) for _, y in nodes]
            is_steady = len(f_frames) == 1
            for k in range(n_total):
                frac = k / max(1, n_total - 1)
                f_idx = min(len(f_frames) - 1, int(round(frac * (len(f_frames) - 1))))
                vals = f_frames[f_idx]
                buf = bytearray(bg)
                reveal_hi = (0.15 + 0.85 * frac) if is_steady else 1.0
                for a, b, c in tris:
                    ax, ay = sx_n[a], sy_n[a]
                    bx, by = sx_n[b], sy_n[b]
                    cx, cy = sx_n[c], sy_n[c]
                    denom = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
                    if abs(denom) < 1e-9:
                        continue
                    va, vb, vc = vals[a], vals[b], vals[c]
                    inv_d = 1.0 / denom
                    xmin, xmax = max(0, min(ax, bx, cx)), min(rw - 1, max(ax, bx, cx))
                    ymin, ymax = max(0, min(ay, by, cy)), min(rh - 1, max(ay, by, cy))
                    for py in range(ymin, ymax + 1):
                        for px in range(xmin, xmax + 1):
                            l1 = ((by - cy) * (px - cx) + (cx - bx) * (py - cy)) * inv_d
                            l2 = ((cy - ay) * (px - cx) + (ax - cx) * (py - cy)) * inv_d
                            l3 = 1.0 - l1 - l2
                            if l1 >= -1e-4 and l2 >= -1e-4 and l3 >= -1e-4:
                                u_val = (l1 * va + l2 * vb + l3 * vc) / peak
                                if is_steady and abs(u_val) > reveal_hi:
                                    rgb = (24, 34, 56)
                                else:
                                    rgb = _color_thermal(max(0.0, u_val))
                                # Highlight subtle iso-contour bands
                                if abs((abs(u_val) * 8.0) - round(abs(u_val) * 8.0)) < 0.045 and abs(u_val) > 0.04:
                                    rgb = (min(255, rgb[0] + 55), min(255, rgb[1] + 55), min(255, rgb[2] + 55))
                                _set_px(buf, rw, rh, px, py, rgb)
                    _draw_line(buf, rw, rh, ax, ay, bx, by, (28, 38, 58))
                    _draw_line(buf, rw, rh, bx, by, cx, cy, (28, 38, 58))
                    _draw_line(buf, rw, rh, cx, cy, ax, ay, (28, 38, 58))
                _draw_colorbar(buf, rw, rh, ox + side + 14, oy, 10, side, False)
                _draw_progress(buf, rw, rh, frac)
                if not _emit_frame(buf):
                    break
        elif fa and fa.get("frames"):
            f_frames = fa["frames"]
            nx = int(fa["nx"])
            ny = int(fa["ny"])
            diverging = bool(fa.get("diverging", True))
            smask = fa.get("solid_mask")
            probes = fa.get("probes") or []
            peak = max((abs(v) for fr in f_frames for v in fr), default=1e-9) or 1e-9
            inv_peak = 1.0 / peak
            if ny > 1:
                side = min(rw - 72, rh - 20)
                ox = (rw - 24 - side) // 2
                oy = (rh - 6 - side) // 2
                for k in range(n_total):
                    frac = k / max(1, n_total - 1)
                    pos = frac * (len(f_frames) - 1)
                    i0 = int(pos)
                    i1 = min(len(f_frames) - 1, i0 + 1)
                    alpha = pos - i0
                    f0, f1 = f_frames[i0], f_frames[i1]
                    buf = bytearray(bg)
                    for py in range(side):
                        gy_f = (1.0 - (py + 0.5) / side) * (ny - 1)
                        j0 = max(0, min(ny - 1, int(gy_f)))
                        j1 = min(ny - 1, j0 + 1)
                        ty = gy_f - j0
                        j_near = max(0, min(ny - 1, int(round(gy_f))))
                        for px in range(side):
                            gx_f = ((px + 0.5) / side) * (nx - 1)
                            i_0 = max(0, min(nx - 1, int(gx_f)))
                            i_1 = min(nx - 1, i_0 + 1)
                            tx = gx_f - i_0
                            i_near = max(0, min(nx - 1, int(round(gx_f))))
                            if smask and smask[j_near * nx + i_near]:
                                rgb = (71, 85, 105)
                            else:
                                c00 = f0[j0 * nx + i_0] * (1.0 - alpha) + f1[j0 * nx + i_0] * alpha
                                c10 = f0[j0 * nx + i_1] * (1.0 - alpha) + f1[j0 * nx + i_1] * alpha
                                c01 = f0[j1 * nx + i_0] * (1.0 - alpha) + f1[j1 * nx + i_0] * alpha
                                c11 = f0[j1 * nx + i_1] * (1.0 - alpha) + f1[j1 * nx + i_1] * alpha
                                val = (c00 * (1.0 - tx) + c10 * tx) * (1.0 - ty) + (c01 * (1.0 - tx) + c11 * tx) * ty
                                norm_v = val * inv_peak
                                rgb = _color_diverging(norm_v) if diverging else _color_thermal(max(0.0, norm_v))
                            _set_px(buf, rw, rh, ox + px, oy + py, rgb)
                    for _pname, px_n, py_n in probes:
                        mx = ox + int(round(max(0.0, min(1.0, float(px_n))) * (side - 1)))
                        my = oy + side - 1 - int(round(max(0.0, min(1.0, float(py_n))) * (side - 1)))
                        _fill_rect(buf, rw, rh, mx - 2, my - 2, mx + 3, my + 3, (52, 211, 153))
                    _draw_colorbar(buf, rw, rh, ox + side + 14, oy, 10, side, diverging)
                    _draw_progress(buf, rw, rh, frac)
                    if not _emit_frame(buf):
                        break
            else:
                for k in range(n_total):
                    frac = k / max(1, n_total - 1)
                    f_idx = min(len(f_frames) - 1, int(round(frac * (len(f_frames) - 1))))
                    arr = f_frames[f_idx]
                    buf = bytearray(bg)
                    mid_y = rh // 2
                    _draw_line(buf, rw, rh, 20, mid_y, rw - 20, mid_y, (45, 58, 82))
                    prev_pt = None
                    for i, v in enumerate(arr):
                        px = 20 + int(round((i / max(1, len(arr) - 1)) * (rw - 40)))
                        py = mid_y - int(round((v * inv_peak) * (rh * 0.38)))
                        if prev_pt is not None:
                            _draw_line(buf, rw, rh, prev_pt[0], prev_pt[1], px, py, (96, 165, 250))
                        prev_pt = (px, py)
                    _draw_progress(buf, rw, rh, frac)
                    if not _emit_frame(buf):
                        break
        elif ba and ba.get("bloch"):
            bloch = ba["bloch"]
            cx, cy, rad = rw // 2, rh // 2, 64
            for k in range(n_total):
                frac = k / max(1, n_total - 1)
                idx = min(len(bloch) - 1, int(round(frac * (len(bloch) - 1))))
                buf = bytearray(bg)
                for ang_i in range(180):
                    th = 2.0 * math.pi * ang_i / 180.0
                    _set_px(buf, rw, rh, cx + int(rad * math.cos(th)), cy + int(rad * math.sin(th)), (51, 65, 85))
                prev = None
                for j in range(idx + 1):
                    bx, _by, bz = bloch[j]
                    pt = (cx + int(bx * rad), cy - int(bz * rad))
                    if prev is not None:
                        _draw_line(buf, rw, rh, prev[0], prev[1], pt[0], pt[1], (56, 189, 248))
                    prev = pt
                if prev is not None:
                    _fill_rect(buf, rw, rh, prev[0] - 2, prev[1] - 2, prev[0] + 3, prev[1] + 3, (251, 191, 36))
                _draw_progress(buf, rw, rh, frac)
                if not _emit_frame(buf):
                    break
        else:
            palette = [(96, 165, 250), (244, 114, 182), (52, 211, 153), (251, 191, 36), (167, 139, 250)]
            xs = [pt[0] for b in bodies for pt in series.get(b, ())]
            ys = [pt[1] for b in bodies for pt in series.get(b, ())]
            min_x, max_x = (min(xs), max(xs)) if xs else (-1.0, 1.0)
            min_y, max_y = (min(ys), max(ys)) if ys else (-1.0, 1.0)
            span = max(max_x - min_x, max_y - min_y, 1e-6)
            cx_w, cy_w = 0.5 * (min_x + max_x), 0.5 * (min_y + max_y)
            sc = min(rw - 48, rh - 36) / (1.15 * span)
            nt = max(1, len(times) - 1)
            for k in range(n_total):
                frac = k / max(1, n_total - 1)
                idx = min(nt, int(round(frac * nt)))
                buf = bytearray(bg)
                for bi, b in enumerate(bodies):
                    col = palette[bi % len(palette)]
                    pts = series.get(b, ())
                    prev = None
                    for j in range(min(idx + 1, len(pts))):
                        px = rw // 2 + int(round((pts[j][0] - cx_w) * sc))
                        py = rh // 2 - int(round((pts[j][1] - cy_w) * sc))
                        if prev is not None:
                            _draw_line(buf, rw, rh, prev[0], prev[1], px, py, col)
                        prev = (px, py)
                    if prev is not None:
                        _fill_rect(buf, rw, rh, prev[0] - 2, prev[1] - 2, prev[0] + 3, prev[1] + 3, col)
                _draw_progress(buf, rw, rh, frac)
                if not _emit_frame(buf):
                    break
        proc.stdin.close()
        proc.stdin = None
        _out, err = proc.communicate(timeout=60)
    except Exception as exc:  # noqa: BLE001
        try:
            proc.kill()
        except Exception:  # noqa: BLE001
            pass
        return False, f"standalone MP4 render failed: {exc}"
    if proc.returncode == 0 and out_mp4.is_file() and out_mp4.stat().st_size > 0:
        tag = " + audio" if has_audio else ""
        return True, f"rendered {out_mp4.name} ({out_mp4.stat().st_size} bytes, pure-Python ffmpeg{tag})"
    tail = (err.decode("utf-8", errors="replace") if err else "").strip().splitlines()
    return False, f"ffmpeg failed: {tail[-1] if tail else proc.returncode}"


def _build_player_html(
    title: str,
    frames_payload: dict[str, Any],
    answers: list[dict[str, Any]],
    svg_text: str,
    source: str,
    ok: bool,
    wav_filename: str | None = None,
    stage_summaries: list[tuple[str, str, str]] | None = None,
) -> str:
    data_json = json.dumps(frames_payload)
    def _fmt_ans(val: Any) -> str:
        if isinstance(val, dict) and "value" in val and isinstance(val["value"], (int, float)):
            rad = val.get("radius")
            unit = val.get("unit") or ""
            if isinstance(rad, (int, float)) and rad > 0:
                return f"{val['value']:.8g} +- {rad:.2e} {unit}".strip()
            return f"{val['value']:.8g} {unit}".strip()
        return str(val)[:120]

    ans_rows = "".join(
        f"<tr><td><code>{html.escape(str(a.get('name') or 'ask'))}</code></td>"
        f"<td><code>{html.escape(_fmt_ans(a.get('value')))}</code></td>"
        f"<td>{html.escape(str(a.get('label') or ''))}</td></tr>"
        for a in answers
    ) or "<tr><td colspan='3'>No scalar answers reported.</td></tr>"
    status_badge = (
        '<span style="background:#16a34a;color:#fff;padding:3px 10px;border-radius:999px;font-size:12px;">SOLVED</span>'
        if ok
        else '<span style="background:#dc2626;color:#fff;padding:3px 10px;border-radius:999px;font-size:12px;">FAULT</span>'
    )
    audio_block = (
        f'<div style="margin-top:10px;"><audio controls src="{html.escape(wav_filename)}" style="width:100%;"></audio></div>'
        if wav_filename
        else ""
    )
    stages_html = ""
    if stage_summaries:
        items = []
        for fname, label, preview in stage_summaries:
            items.append(
                f"<details style='margin:6px 0;background:#0b1220;border:1px solid #1f2937;border-radius:8px;padding:8px 10px;'>"
                f"<summary style='cursor:pointer;color:#93c5fd;font-weight:600;font-size:13px;'>"
                f"<code>{html.escape(fname)}</code> — {html.escape(label)}</summary>"
                f"<pre style='margin-top:8px;max-height:200px;'>{html.escape(preview[:4000])}</pre></details>"
            )
        stages_html = (
            '<div class="card" style="grid-column:1 / -1;">'
            '<h2>Compiler Pipeline Stage Artifacts (00_source.scene .. 08_solution.json)</h2>'
            + "".join(items)
            + "</div>"
        )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>{html.escape(title)} — Physics Engine Bundle</title>
<style>
  body {{ margin:0; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif; background:#0b101b; color:#e6edf7; }}
  header {{ padding:16px 24px; border-bottom:1px solid #1e293b; display:flex; align-items:center; justify-content:space-between; }}
  .grid {{ display:grid; grid-template-columns:1.25fr 1fr; gap:18px; padding:20px 24px; }}
  .card {{ background:#111827; border:1px solid #1f2937; border-radius:12px; padding:16px; }}
  h2 {{ margin:0 0 10px 0; font-size:15px; color:#93c5fd; }}
  canvas {{ width:100%; height:420px; background:#050811; border-radius:8px; border:1px solid #1f2937; display:block; }}
  .controls {{ display:flex; gap:10px; align-items:center; margin-top:10px; flex-wrap:wrap; }}
  button {{ background:#2563eb; color:#fff; border:none; border-radius:6px; padding:7px 14px; cursor:pointer; font-weight:600; font-size:13px; }}
  button.sec {{ background:#334155; }}
  input[type=range] {{ flex:1; }}
  table {{ width:100%; border-collapse:collapse; font-size:13px; }}
  th, td {{ text-align:left; padding:7px 8px; border-bottom:1px solid #1f2937; }}
  th {{ color:#94a3b8; font-weight:600; }}
  .svg-wrap {{ background:#fff; border-radius:8px; padding:8px; overflow:auto; }}
  .svg-wrap svg {{ max-width:100%; height:auto; display:block; }}
  pre {{ background:#050811; padding:12px; border-radius:8px; overflow:auto; font-size:12px; max-height:260px; color:#cbd5e1; }}
</style>
</head>
<body>
<header>
  <div><strong style="font-size:18px;">{html.escape(title)}</strong> <span style="color:#64748b;margin-left:8px;">physics-engine bundle</span></div>
  <div>{status_badge}</div>
</header>
<div class="grid">
  <div class="card">
    <h2>Interactive Trajectory Player &amp; WebM Video Capture</h2>
    <canvas id="cv" width="960" height="540"></canvas>
    <div class="controls">
      <button id="btnPlay">Pause</button>
      <button id="btnReset" class="sec">Reset</button>
      <button id="btnRec" class="sec">Record WebM Video</button>
      <input id="scrub" type="range" min="0" max="1" value="0"/>
      <span id="clockLbl" style="font-family:monospace;font-size:13px;color:#93c5fd;">t = 0.000 s</span>
    </div>
    {audio_block}
  </div>
  <div class="card">
    <h2>Mandatory Phase-Space Portrait</h2>
    <div class="svg-wrap">{svg_text}</div>
  </div>
  <div class="card">
    <h2>Solved Answers</h2>
    <table><thead><tr><th>Name</th><th>Value</th><th>Provenance</th></tr></thead><tbody>{ans_rows}</tbody></table>
  </div>
  <div class="card">
    <h2>Scene Program Source</h2>
    <pre>{html.escape(source)}</pre>
  </div>
  {stages_html}
</div>
<script>
const DATA = {data_json};
const PAL = ["#60a5fa","#f472b6","#34d399","#fbbf24","#a78bfa","#fb7185","#22d3ee"];
const cv = document.getElementById("cv"), ctx = cv.getContext("2d");
const scrub = document.getElementById("scrub"), clockLbl = document.getElementById("clockLbl");
const FEM = DATA.fem_mesh || null;
const FA = DATA.field_anim || null;
const BA = DATA.bloch_anim || null;
const BR = DATA.bridge_anim || null;
const nFrames = FEM ? FEM.times.length : (FA ? FA.times.length : (BA ? BA.times.length : (BR ? BR.frames.length : DATA.times.length)));
scrub.max = Math.max(0, nFrames - 1);
let idx = 0, playing = nFrames > 1;
let globalPeak = 1e-9;
if (FEM) {{
  for (const fr of FEM.frames) for (let i = 0; i < fr.length; i++) if (Math.abs(fr[i]) > globalPeak) globalPeak = Math.abs(fr[i]);
}} else if (FA) {{
  for (const fr of FA.frames) for (let i = 0; i < fr.length; i++) if (Math.abs(fr[i]) > globalPeak) globalPeak = Math.abs(fr[i]);
}}
let minX=1e9, maxX=-1e9, minY=1e9, maxY=-1e9;
for (const b of DATA.bodies) {{
  for (const pt of DATA.series[b]) {{
    if (pt[0]<minX) minX=pt[0]; if (pt[0]>maxX) maxX=pt[0];
    if (pt[1]<minY) minY=pt[1]; if (pt[1]>maxY) maxY=pt[1];
  }}
}}
if (minX > maxX) {{ minX=-1; maxX=1; minY=-1; maxY=1; }}
const span = Math.max(maxX - minX, maxY - minY, 1e-6);
const cx = 0.5*(minX+maxX), cy = 0.5*(minY+maxY);
const pad = 64, scale = Math.min(cv.width - 2*pad, cv.height - 2*pad) / (1.15 * span);
const toX = x => cv.width*0.5 + (x - cx)*scale;
const toY = y => cv.height*0.5 - (y - cy)*scale;

function thermalRGB(t) {{
  const x = Math.max(0, Math.min(1, t));
  const stops = [[0,[13,18,36]],[0.28,[29,78,216]],[0.55,[6,182,212]],[0.8,[245,158,11]],[1,[254,240,138]]];
  for (let i = 0; i < stops.length - 1; i++) {{
    if (x <= stops[i+1][0]) {{
      const u = (x - stops[i][0]) / (stops[i+1][0] - stops[i][0]);
      const c0 = stops[i][1], c1 = stops[i+1][1];
      return "rgb(" + Math.round(c0[0]+u*(c1[0]-c0[0])) + "," + Math.round(c0[1]+u*(c1[1]-c0[1])) + "," + Math.round(c0[2]+u*(c1[2]-c0[2])) + ")";
    }}
  }}
  return "rgb(254,240,138)";
}}

function divRGB(v) {{
  const x = Math.max(-1, Math.min(1, v));
  if (x >= 0) return "rgb(" + Math.round(18+237*x) + "," + Math.round(24+146*x) + "," + Math.round(40+18*(1-x)) + ")";
  const a = -x;
  return "rgb(" + Math.round(18+38*a) + "," + Math.round(24+168*a) + "," + Math.round(40+215*a) + ")";
}}

function drawColorbar(x, y, bw, bh, diverging, peakLabel) {{
  for (let r = 0; r < bh; r++) {{
    const frac = 1 - r / Math.max(1, bh - 1);
    ctx.fillStyle = diverging ? divRGB(2*frac - 1) : thermalRGB(frac);
    ctx.fillRect(x, y + r, bw, 2);
  }}
  ctx.strokeStyle = "#475569"; ctx.lineWidth = 1; ctx.strokeRect(x, y, bw, bh);
  ctx.fillStyle = "#cbd5e1"; ctx.font = "11px monospace";
  ctx.fillText(peakLabel, x + bw + 8, y + 10);
  ctx.fillText(diverging ? "0" : "0", x + bw + 8, y + bh * 0.5 + 4);
  ctx.fillText(diverging ? "-" + peakLabel : "0", x + bw + 8, y + bh);
}}

function drawFemMesh(k) {{
  const vals = FEM.frames[Math.min(k, FEM.frames.length - 1)] || [];
  const side = Math.min(cv.width - 190, cv.height - 84);
  const ox = (cv.width - side - 90) * 0.5, oy = (cv.height - side) * 0.5 + 10;
  const L = Math.max(1e-9, FEM.length || 1);
  const sx = x => ox + (x / L) * side;
  const sy = y => oy + side - (y / L) * side;
  ctx.strokeStyle = "#1e293b"; ctx.lineWidth = 0.7;
  for (const tri of FEM.triangles) {{
    const [a, b, c] = tri;
    const meanU = (vals[a] + vals[b] + vals[c]) / 3.0;
    ctx.fillStyle = thermalRGB(meanU / globalPeak);
    ctx.beginPath();
    ctx.moveTo(sx(FEM.nodes[a][0]), sy(FEM.nodes[a][1]));
    ctx.lineTo(sx(FEM.nodes[b][0]), sy(FEM.nodes[b][1]));
    ctx.lineTo(sx(FEM.nodes[c][0]), sy(FEM.nodes[c][1]));
    ctx.closePath(); ctx.fill(); ctx.stroke();
  }}
  ctx.fillStyle = "#e2e8f0"; ctx.font = "13px monospace";
  ctx.fillText(FEM.name + " (P1 FEM " + FEM.mode + ") V=" + FEM.nodes.length + " T=" + FEM.triangles.length, ox, oy - 12);
  drawColorbar(ox + side + 20, oy, 16, side, false, globalPeak.toExponential(2));
  const t = FEM.times[Math.min(k, FEM.times.length - 1)] || 0;
  clockLbl.textContent = "t = " + t.toFixed(5) + " s";
  scrub.value = k;
}}

function drawFieldFrame(k) {{
  const arr = FA.frames[Math.min(k, FA.frames.length - 1)] || [];
  const div = FA.diverging !== false;
  const dscale = Math.max(1e-9, FA.display_scale || globalPeak);
  const invAsinh = 1.0 / Math.asinh(5.0);
  if (FA.ny > 1 && arr.length >= FA.nx * FA.ny) {{
    const side = Math.min(cv.width - 190, cv.height - 84);
    const ox = (cv.width - side - 90) * 0.5, oy = (cv.height - side) * 0.5 + 10;
    const cw = side / FA.nx, ch = side / FA.ny;
    const sm = FA.solid_mask || null;
    for (let j = 0; j < FA.ny; j++) {{
      for (let i = 0; i < FA.nx; i++) {{
        const idxC = j * FA.nx + i;
        if (sm && sm[idxC]) {{
          ctx.fillStyle = "#2b384d";
          ctx.fillRect(ox + i * cw, oy + (FA.ny - 1 - j) * ch, Math.ceil(cw) + 0.5, Math.ceil(ch) + 0.5);
          const edge = (i === 0 || i === FA.nx - 1 || j === 0 || j === FA.ny - 1 ||
            !sm[j * FA.nx + i - 1] || !sm[j * FA.nx + i + 1] ||
            !sm[(j - 1) * FA.nx + i] || !sm[(j + 1) * FA.nx + i]);
          if (edge) {{
            ctx.strokeStyle = "#d4e0f0"; ctx.lineWidth = 1.0;
            ctx.strokeRect(ox + i * cw, oy + (FA.ny - 1 - j) * ch, cw, ch);
          }}
        }} else {{
          const raw = arr[idxC] / dscale;
          const v = div ? (Math.asinh(5.0 * raw) * invAsinh) : Math.max(0, Math.min(1, raw));
          ctx.fillStyle = div ? divRGB(v) : thermalRGB(v);
          ctx.fillRect(ox + i * cw, oy + (FA.ny - 1 - j) * ch, Math.ceil(cw) + 0.5, Math.ceil(ch) + 0.5);
        }}
      }}
    }}
    if (FA.probes) {{
      const pCols = ["#38bdf8", "#34d399", "#fbbf24", "#f472b6"];
      FA.probes.forEach((pr, pi) => {{
        const px = ox + pr[1] * side, py = oy + (1 - pr[2]) * side;
        ctx.strokeStyle = pCols[pi % pCols.length]; ctx.lineWidth = 2;
        ctx.beginPath(); ctx.arc(px, py, 7, 0, Math.PI*2); ctx.stroke();
        ctx.fillStyle = "#f8fafc"; ctx.beginPath(); ctx.arc(px, py, 2.5, 0, Math.PI*2); ctx.fill();
        ctx.fillStyle = "#f8fafc"; ctx.font = "11px monospace"; ctx.fillText(pr[0], px + 10, py - 6);
      }});
    }}
    ctx.strokeStyle = "#64748b"; ctx.strokeRect(ox, oy, side, side);
    ctx.fillStyle = "#e2e8f0"; ctx.font = "13px monospace";
    ctx.fillText(FA.name + " — " + (FA.field_label || FA.kind) + " (" + FA.nx + "x" + FA.ny + ")", ox, oy - 12);
    drawColorbar(ox + side + 20, oy, 16, side, div, dscale.toExponential(2));
  }} else if (arr.length >= 2) {{
    const ox = 56, oy = 46, pw = cv.width - 112, ph = cv.height - 92;
    ctx.strokeStyle = "#334155"; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(ox, oy+ph*0.5); ctx.lineTo(ox+pw, oy+ph*0.5); ctx.stroke();
    ctx.strokeStyle = "#60a5fa"; ctx.lineWidth = 2.4; ctx.beginPath();
    for (let i = 0; i < arr.length; i++) {{
      const px = ox + (i / (arr.length - 1)) * pw;
      const py = oy + ph * 0.5 - (arr[i] / globalPeak) * (ph * 0.42);
      if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    }}
    ctx.stroke();
    ctx.fillStyle = "#e2e8f0"; ctx.font = "13px monospace";
    ctx.fillText(FA.name + " — " + (FA.field_label || FA.kind), ox, oy - 10);
  }}
  const t = FA.times[Math.min(k, FA.times.length - 1)] || 0;
  clockLbl.textContent = "t = " + t.toFixed(5) + " s";
  scrub.value = k;
}}

function drawBlochFrame(k) {{
  const cxB = cv.width * 0.36, cyB = cv.height * 0.52, rB = 160;
  ctx.strokeStyle = "#475569"; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.arc(cxB, cyB, rB, 0, Math.PI*2); ctx.stroke();
  ctx.strokeStyle = "#38bdf8"; ctx.lineWidth = 2.2; ctx.beginPath();
  for (let i = 0; i <= k && i < BA.bloch.length; i++) {{
    const [bx, _by, bz] = BA.bloch[i];
    const px = cxB + bx * rB, py = cyB - bz * rB;
    if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
  }}
  ctx.stroke();
  const cur = BA.bloch[Math.min(k, BA.bloch.length - 1)];
  ctx.fillStyle = "#fbbf24"; ctx.beginPath(); ctx.arc(cxB + cur[0]*rB, cyB - cur[2]*rB, 6, 0, Math.PI*2); ctx.fill();
  ctx.fillStyle = "#e2e8f0"; ctx.font = "13px monospace";
  ctx.fillText(BA.name + " Bloch (x, z)  purity=" + (BA.purity[Math.min(k, BA.purity.length-1)]||0).toFixed(4), 32, 34);
  clockLbl.textContent = "t = " + (BA.times[Math.min(k, BA.times.length - 1)] || 0).toFixed(4) + " s";
  scrub.value = k;
}}

function drawFrame(k) {{
  ctx.fillStyle = "#050811"; ctx.fillRect(0, 0, cv.width, cv.height);
  ctx.strokeStyle = "#142038"; ctx.lineWidth = 1;
  for (let gx = 60; gx < cv.width; gx += 60) {{ ctx.beginPath(); ctx.moveTo(gx, 0); ctx.lineTo(gx, cv.height); ctx.stroke(); }}
  for (let gy = 60; gy < cv.height; gy += 60) {{ ctx.beginPath(); ctx.moveTo(0, gy); ctx.lineTo(cv.width, gy); ctx.stroke(); }}
  if (FEM) {{ drawFemMesh(k); return; }}
  if (FA) {{ drawFieldFrame(k); return; }}
  if (BA) {{ drawBlochFrame(k); return; }}
  if (nFrames === 0) {{
    ctx.fillStyle = "#94a3b8"; ctx.font = "16px sans-serif";
    ctx.fillText("No 2D coordinate trajectory recorded (see Phase-Space Portrait & Solved Answers).", 40, cv.height/2);
    return;
  }}
  DATA.bodies.forEach((b, bi) => {{
    const col = PAL[bi % PAL.length];
    const pts = DATA.series[b];
    ctx.strokeStyle = col; ctx.lineWidth = 2.2; ctx.globalAlpha = 0.8;
    ctx.beginPath();
    for (let i = 0; i <= k && i < pts.length; i++) {{
      const px = toX(pts[i][0]), py = toY(pts[i][1]);
      if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    }}
    ctx.stroke(); ctx.globalAlpha = 1.0;
    const cur = pts[Math.min(k, pts.length - 1)];
    ctx.fillStyle = col; ctx.beginPath(); ctx.arc(toX(cur[0]), toY(cur[1]), 6.5, 0, Math.PI*2); ctx.fill();
    ctx.fillStyle = "#e2e8f0"; ctx.font = "12px monospace"; ctx.fillText(b, toX(cur[0]) + 10, toY(cur[1]) - 8);
  }});
  const t = DATA.times[Math.min(k, nFrames - 1)] || 0;
  clockLbl.textContent = "t = " + t.toFixed(4) + " s";
  scrub.value = k;
}}

document.getElementById("btnPlay").onclick = () => {{ playing = !playing; document.getElementById("btnPlay").textContent = playing ? "Pause" : "Play"; }};
document.getElementById("btnReset").onclick = () => {{ idx = 0; drawFrame(0); }};
scrub.oninput = () => {{ playing = false; document.getElementById("btnPlay").textContent = "Play"; idx = parseInt(scrub.value, 10); drawFrame(idx); }};
document.getElementById("btnRec").onclick = () => {{
  if (!cv.captureStream || typeof MediaRecorder === "undefined") {{ alert("MediaRecorder not supported in this browser."); return; }}
  const stream = cv.captureStream(30), rec = new MediaRecorder(stream, {{ mimeType: "video/webm" }});
  const chunks = [];
  rec.ondataavailable = e => {{ if (e.data.size) chunks.push(e.data); }};
  rec.onstop = () => {{
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob(chunks, {{ type: "video/webm" }}));
    a.download = "simulation.webm"; a.click();
  }};
  idx = 0; playing = true; rec.start();
  const stopCheck = setInterval(() => {{
    if (idx >= nFrames - 1) {{ clearInterval(stopCheck); rec.stop(); }}
  }}, 100);
}};
function tick() {{
  drawFrame(idx);
  if (playing && nFrames > 1) idx = (idx + 1) % nFrames;
  requestAnimationFrame(tick);
}}
tick();
</script>
</body>
</html>"""


def _err_dicts(errs: Any) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for e in errs or ():
        sp = getattr(e, "primary", None)
        out.append({
            "code": getattr(e, "code", ""),
            "message": getattr(e, "message", str(e)),
            "help": getattr(e, "help", ""),
            "line": getattr(sp, "start_line", None),
            "col": getattr(sp, "start_col", None),
        })
    return out


def _ast_summary(tree: Any) -> dict[str, Any] | None:
    if tree is None:
        return None
    stmts: list[dict[str, Any]] = []
    body = getattr(tree, "body", None)
    for st in getattr(body, "statements", ()) or ():
        alt = getattr(st, "alternative", st)
        kind = type(alt).__name__
        word = getattr(getattr(alt, "word", None), "text", None)
        name = getattr(getattr(alt, "name", None), "text", None)
        sp = getattr(st, "span", None)
        entry: dict[str, Any] = {
            "kind": kind,
            "line": getattr(sp, "start_line", None),
            "end_line": getattr(sp, "end_line", None),
        }
        if word:
            entry["word"] = word
        if name:
            entry["name"] = name
        blk = getattr(alt, "block", None)
        if blk is not None and getattr(blk, "constructs", None):
            entry["children"] = [
                getattr(getattr(ch, "word", None), "text", type(ch).__name__)
                for ch in blk.constructs
            ]
        stmts.append(entry)
    header = getattr(tree, "header", None)
    title_tok = getattr(header, "title", None)
    return {
        "title": getattr(title_tok, "text", None),
        "statement_count": len(stmts),
        "statements": stmts,
    }


def _write_verbose_stages(
    source: str,
    out: Path,
    *,
    file: str,
    folder: Path | None,
    checked_full: Any,
    princ_res: Any,
) -> tuple[dict[str, str | None], list[tuple[str, str, str]]]:
    """Capture and save compiler stages 01 through 07 into `out` without aborting on faults."""
    stage_files: dict[str, str | None] = {}
    previews: list[tuple[str, str, str]] = []

    # 01_tokens.json
    lex_payload: dict[str, Any]
    try:
        lexed = lang_pipeline.lex_stage(source, file=file)
        toks = [
            {
                "kind": str(getattr(getattr(t, "kind", ""), "value", getattr(t, "kind", ""))),
                "text": str(getattr(t, "text", "")),
                "line": getattr(getattr(t, "span", None), "start_line", None),
                "col": getattr(getattr(t, "span", None), "start_col", None),
            }
            for t in (getattr(lexed, "tokens", ()) or ())
        ]
        lex_payload = {
            "stage": "01_lex",
            "file": file,
            "token_count": len(toks),
            "errors": _err_dicts(getattr(lexed, "errors", ())),
            "tokens": toks,
        }
    except Exception as exc:  # noqa: BLE001
        lex_payload = {"stage": "01_lex", "file": file, "error": str(exc)}
    p01 = out / "01_tokens.json"
    t01 = json.dumps(lex_payload, indent=2, ensure_ascii=False, default=str) + "\n"
    p01.write_text(t01, encoding="utf-8")
    stage_files["01_tokens_json"] = str(p01)
    previews.append(("01_tokens.json", f"Lexer ({lex_payload.get('token_count', 0)} tokens)", t01[:1600]))

    # 02_ast.json
    parsed = None
    try:
        parsed = lang_pipeline.parse_stage(source, file=file)
        ast_payload = {
            "stage": "02_parse",
            "file": file,
            "ok": not getattr(parsed, "errors", ()),
            "errors": _err_dicts(getattr(parsed, "errors", ())),
            "ast": _ast_summary(getattr(parsed, "tree", None)),
        }
    except Exception as exc:  # noqa: BLE001
        ast_payload = {"stage": "02_parse", "file": file, "ok": False, "error": str(exc)}
    p02 = out / "02_ast.json"
    t02 = json.dumps(ast_payload, indent=2, ensure_ascii=False, default=str) + "\n"
    p02.write_text(t02, encoding="utf-8")
    stage_files["02_ast_json"] = str(p02)
    previews.append(("02_ast.json", "Parser AST", t02[:1600]))

    # 03_linked.json
    linked = None
    try:
        linked = lang_pipeline.link_stage(source, file=file, folder=folder)
        decls = []
        res_obj = getattr(linked, "resolution", None)
        if res_obj is not None and getattr(res_obj, "declarations", None):
            for (scope, dname), dec in sorted(res_obj.declarations.items(), key=lambda kv: (str(kv[0][0]), str(kv[0][1]))):
                decls.append({"scope": scope, "name": dname, "kind": getattr(dec, "kind", "")})
        parts = [{"path": getattr(p, "path", str(p)), "sha256": getattr(p, "hash", "")} for p in (getattr(linked, "parts", ()) or ())]
        link_payload = {
            "stage": "03_link",
            "file": file,
            "ok": not getattr(linked, "errors", ()),
            "parts": parts,
            "flat_lines": len(getattr(linked, "flat", "").splitlines()),
            "declarations": decls,
            "errors": _err_dicts(getattr(linked, "errors", ())),
        }
    except Exception as exc:  # noqa: BLE001
        link_payload = {"stage": "03_link", "file": file, "ok": False, "error": str(exc)}
    p03 = out / "03_linked.json"
    t03 = json.dumps(link_payload, indent=2, ensure_ascii=False, default=str) + "\n"
    p03.write_text(t03, encoding="utf-8")
    stage_files["03_linked_json"] = str(p03)
    previews.append(("03_linked.json", f"Linker ({len(link_payload.get('declarations', []))} declarations)", t03[:1600]))

    # 04_checked.json
    try:
        chk = lang_pipeline.check_stage(linked) if linked is not None else None
        env_map = {}
        if chk is not None and getattr(chk, "env", None):
            for k, v in sorted(chk.env.items()):
                tp = getattr(v, "type", None)
                env_map[k] = tp.text() if hasattr(tp, "text") else str(tp)
        chk_payload = {
            "stage": "04_check",
            "file": file,
            "ok": not getattr(checked_full, "errors", ()),
            "tier_stated": getattr(chk, "tier", None) if chk else None,
            "tier_needed": getattr(chk, "needed", None) if chk else None,
            "axes": getattr(chk, "axes", None) if chk else None,
            "typed_env": env_map,
            "assumptions": list((princ_res.to_dict().get("assumptions") or []) if hasattr(princ_res, "to_dict") else []),
            "errors": _err_dicts(getattr(checked_full, "errors", ())),
        }
    except Exception as exc:  # noqa: BLE001
        chk_payload = {"stage": "04_check", "file": file, "ok": False, "error": str(exc)}
    p04 = out / "04_checked.json"
    t04 = json.dumps(chk_payload, indent=2, ensure_ascii=False, default=str) + "\n"
    p04.write_text(t04, encoding="utf-8")
    stage_files["04_checked_json"] = str(p04)
    previews.append(("04_checked.json", f"SI & Assumption Checker (axes={chk_payload.get('axes')})", t04[:1600]))

    # 05_principles.txt (and backward-compatible principles.txt)
    princ_dict = princ_res.to_dict() if hasattr(princ_res, "to_dict") else {"ok": bool(getattr(princ_res, "ok", False))}
    princ_text = getattr(princ_res, "text", None) or ""
    princ_body = (
        f"Principles report for {file}\nok: {princ_dict.get('ok')}\n\n"
        + (princ_text.rstrip() + "\n\n" if princ_text.strip() else "")
        + json.dumps(princ_dict, indent=2, ensure_ascii=False)
        + "\n"
    )
    p05 = out / "05_principles.txt"
    p05.write_text(princ_body, encoding="utf-8")
    (out / "principles.txt").write_text(princ_body, encoding="utf-8")
    stage_files["05_principles_txt"] = str(p05)
    stage_files["principles_txt"] = str(out / "principles.txt")
    previews.append(("05_principles.txt", "Symbolic Euler-Lagrange & Noether Principles", princ_body[:1600]))

    # 06_lowered.json
    form = getattr(checked_full, "form", None)
    try:
        theory_res = sdk.infer_theory(source, file=file, folder=folder)
        theory_info = theory_res.to_dict() if hasattr(theory_res, "to_dict") else {"ok": False}
    except Exception as exc:  # noqa: BLE001
        theory_info = {"ok": False, "error": str(exc)}
    if form is not None:
        calls_list = [
            {"phase": c.phase, "method": c.method, "span": c.span, "args": sorted(c.args.keys())}
            for c in form.calls
        ]
        low_payload: dict[str, Any] = {
            "stage": "06_lower",
            "file": file,
            "ok": True,
            "tier": {"stated": form.tier.stated, "needed": form.tier.needed},
            "axes": form.axes,
            "call_count": len(calls_list),
            "calls": calls_list,
            "watches": [w.label for w in form.watches],
            "question_count": len(form.questions),
            "defaults": [
                {"construct": d.construct, "slot": d.slot, "assumption": d.assumption, "sentence": d.sentence}
                for d in form.defaults
            ],
            "has_film": form.film is not None,
            "theory": theory_info,
        }
    else:
        low_payload = {
            "stage": "06_lower",
            "file": file,
            "ok": False,
            "reason": getattr(checked_full, "lowering", "not lowered"),
            "theory": theory_info,
        }
    p06 = out / "06_lowered.json"
    t06 = json.dumps(low_payload, indent=2, ensure_ascii=False, default=str) + "\n"
    p06.write_text(t06, encoding="utf-8")
    stage_files["06_lowered_json"] = str(p06)
    previews.append(("06_lowered.json", f"Lowered IR ({low_payload.get('call_count', 0)} calls)", t06[:1600]))

    # 07_emitted.py, 07_emitted.c, or 07_emitted_ir.txt (real lowered IR + symbolic structure)
    for stale_name in ("07_emitted.py", "07_emitted.c", "07_emitted_ir.txt", "07_emitted_note.txt"):
        stale_p = out / stale_name
        if stale_p.exists():
            stale_p.unlink()
    emitted = sdk.emit_scene(source, file=file, folder=folder, target="python")
    if emitted.ok:
        p07 = out / "07_emitted.py"
        p07.write_text(emitted.source_code, encoding="utf-8")
        stage_files["07_emitted"] = str(p07)
        previews.append(("07_emitted.py", f"Emitted Interval Code ({emitted.method})", emitted.source_code[:1600]))
    else:
        emitted_c = sdk.emit_scene(source, file=file, folder=folder, target="c")
        if emitted_c.ok:
            p07 = out / "07_emitted.c"
            p07.write_text(emitted_c.source_code, encoding="utf-8")
            stage_files["07_emitted"] = str(p07)
            previews.append(
                ("07_emitted.c", f"Emitted Standalone ISO C99 ({emitted_c.method})", emitted_c.source_code[:1600])
            )
        else:
            p07 = out / "07_emitted_ir.txt"
            call_lines: list[str] = []
            backend_label = "tiered Scene reference solver"
            if form is not None:
                methods = [c.method for c in form.calls]
                if "add_field_system" in methods:
                    backend_label = "FieldWorld symplectic variational solver (Euler-Lagrange functional derivative)"
                elif "add_equation_system" in methods:
                    backend_label = "FieldEquations method-of-lines / EquationWorld Radau IIA solver"
                elif "add_action_system" in methods:
                    backend_label = "Action-rows variational / Lagrange-d'Alembert solver"
                for idx_c, call in enumerate(form.calls, 1):
                    arg_keys = ", ".join(sorted(call.args.keys()))
                    call_lines.append(f"  {idx_c:2d}. [phase {call.phase}] {call.method}({arg_keys})")
            ir_parts = [
                f"Lowered Physics IR for {file}",
                f"Execution backend: {backend_label}",
                f"Why straight-line ODE emit was bypassed: {emitted.reason}",
                "",
                "Lowered Call Graph:",
                *(call_lines or ["  (no lowered calls)"]),
            ]
            if princ_text.strip():
                ir_parts.extend(["", "Symbolic Principles / Action Structure:", princ_text.rstrip()])
            ir_txt = "\n".join(ir_parts) + "\n"
            p07.write_text(ir_txt, encoding="utf-8")
            stage_files["07_emitted"] = str(p07)
            previews.append(("07_emitted_ir.txt", f"Lowered Physics IR ({backend_label})", ir_txt[:1600]))

    return stage_files, previews


def solve_and_bundle(
    source: str,
    out_dir: str | Path,
    *,
    file: str = "<inline>.scene",
    folder: Path | None = None,
    video: bool = True,
    audio: bool = False,
    fps: int = 30,
    size: str = "1280x720",
    max_frames: int = 360,
    target_duration_s: float | None = None,
    video_max_frames: int = 120,
    verbose: bool = True,
) -> dict[str, Any]:
    """Compile, solve, and export a unified verbose-by-default output bundle for a `.scene` program."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    stem = Path(file).stem or "world"

    # 00_source.scene (ALWAYS written)
    src_path = out / "00_source.scene"
    src_path.write_text(source, encoding="utf-8")

    checked_full = lang_pipeline.check(source, file=file, folder=folder)
    run_res = sdk.run_scene(source, file=file, folder=folder)
    princ_res = sdk.inspect_principles(source, file=file, folder=folder)

    # Single reference execution feeds BOTH phase_svg AND trajectory/video_input/microphone extraction
    frames: list[Any] = []
    ran_scene: Any = None
    wav_path: Path | None = None
    ran_obj: Any = None
    split_data: dict[str, Any] | None = None
    extract_max = (
        max(int(max_frames), int(round(float(target_duration_s) * max(12, min(30, int(fps))))))
        if (target_duration_s is not None and float(target_duration_s) > 0.0)
        else int(max_frames)
    )
    if run_res.ok and checked_full.form is not None:
        ran_obj = lang_run.run(checked_full.form, scene_factory=phase_diagram.figure_scene)
        if ran_obj.ok and getattr(ran_obj, "scene", None) is not None:
            ran_scene = ran_obj.scene
            frames = _extract_from_reference(ran_obj, max_frames=extract_max)
            split_data = None
            if not frames:
                frames, split_data = _extract_extra_frames(ran_obj, checked_full.form, folder, max_frames=extract_max)
            wav_path = audio_mod.export_scene_microphone_wav(ran_scene, out / "microphone.wav", duration=2.0)

    phase_res = phase_svg(source, file=file, folder=folder, pre_checked=checked_full, pre_ran=ran_obj)

    # Verbose compiler stages 01..07 (ON by default)
    stage_files: dict[str, str | None] = {}
    stage_previews: list[tuple[str, str, str]] = [("00_source.scene", "Raw .scene Program Source", source[:1600])]
    if verbose:
        stage_files, extra_previews = _write_verbose_stages(
            source, out, file=file, folder=folder, checked_full=checked_full, princ_res=princ_res
        )
        stage_previews.extend(extra_previews)
    else:
        princ_path = out / "principles.txt"
        princ_dict = princ_res.to_dict() if hasattr(princ_res, "to_dict") else {"ok": bool(getattr(princ_res, "ok", False))}
        princ_path.write_text(
            f"Principles report for {file}\nok: {princ_dict.get('ok')}\n"
            + json.dumps(princ_dict, indent=2, ensure_ascii=False)
            + "\n",
            encoding="utf-8",
        )
        stage_files["principles_txt"] = str(princ_path)

    # phase.svg (ALWAYS written, even on fault)
    phase_path = out / "phase.svg"
    phase_path.write_text(phase_res["svg"], encoding="utf-8")

    # phase_analytics.json (quantitative canonical/PCA analytics)
    phase_analytics_path = out / "phase_analytics.json"
    phase_analytics_payload = phase_res.get("analytics") or {"ok": False, "panels": []}
    phase_analytics_path.write_text(
        json.dumps(phase_analytics_payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    # trajectory.csv (ALWAYS written)
    csv_path = out / "trajectory.csv"
    n_rows = _write_trajectory_csv(frames, csv_path)

    # video_input.json (ALWAYS written — exact data used by player & video renderer)
    frames_payload = _frames_to_js_payload(frames, scene=ran_scene, split_data=split_data)
    film_meta: dict[str, Any] = {
        "title": stem,
        "file": file,
        "fps": int(fps),
        "size": size,
        "has_film_block": bool(checked_full.form is not None and checked_full.form.film is not None),
        "shots": len(checked_full.form.film.shots) if (checked_full.form and checked_full.form.film) else 0,
    }
    video_input_payload = {
        "format": "physics-engine-video-input/v1",
        "ok": run_res.ok,
        "film": film_meta,
        "trajectory_rows": n_rows,
        "audio_file": wav_path.name if wav_path is not None else (
            "soundtrack.wav" if (out / "soundtrack.wav").is_file() else None
        ),
        **frames_payload,
    }
    video_input_path = out / "video_input.json"
    video_input_path.write_text(json.dumps(video_input_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Optional MP4 video: prefer repo Qt renderer when film block exists, else pure-Python ffmpeg renderer
    film_path: Path | None = None
    existing_mp4 = out / "film.mp4"
    video_note = "skipped (--no-video)"
    if video and run_res.ok:
        repo_world_cli = Path(__file__).resolve().parents[2] / "tools" / "world.py"
        if repo_world_cli.is_file() and film_meta["has_film_block"]:
            cmd = [
                sys.executable,
                str(repo_world_cli),
                "render",
                str(Path(file)) if (file and Path(file).is_file()) else str(src_path),
                "--out",
                str(out),
                "--fps",
                str(fps),
                "--size",
                str(size),
            ]
            if audio:
                cmd.append("--audio")
            env = dict(os.environ)
            env["PE_INSIDE_SOLVE_AND_BUNDLE"] = "1"
            try:
                proc = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=45)
                if proc.returncode == 0 and existing_mp4.is_file():
                    film_path = existing_mp4
                    video_note = f"rendered {existing_mp4.name} ({existing_mp4.stat().st_size} bytes)"
            except subprocess.TimeoutExpired:
                pass
        if film_path is None:
            ok_mp4, note_mp4 = _render_standalone_mp4(
                frames_payload,
                existing_mp4,
                fps=fps,
                size=size,
                wav_path=wav_path if (wav_path is not None and wav_path.is_file()) else (
                    (out / "soundtrack.wav") if (out / "soundtrack.wav").is_file() else None
                ),
                title=stem,
                answers=list(run_res.answers or []),
                target_duration_s=target_duration_s,
                max_frames=video_max_frames,
            )
            if ok_mp4 and existing_mp4.is_file():
                film_path = existing_mp4
            video_note = note_mp4
    elif existing_mp4.is_file():
        film_path = existing_mp4
        video_note = f"present {existing_mp4.name} ({existing_mp4.stat().st_size} bytes)"
    elif video and not run_res.ok:
        video_note = "skipped because program reported a compile or runtime fault (see phase.svg)"

    # 08_solution.json AND solution.json (ALWAYS written)
    artifacts = {
        "00_source_scene": str(src_path),
        **stage_files,
        "08_solution_json": str(out / "08_solution.json"),
        "solution_json": str(out / "solution.json"),
        "trajectory_csv": str(csv_path),
        "video_input_json": str(video_input_path),
        "phase_svg": str(phase_path),
        "phase_analytics_json": str(phase_analytics_path),
        "player_html": str(out / "player.html"),
        "manifest_json": str(out / "manifest.json"),
        "readme_md": str(out / "README.md"),
        "microphone_wav": str(wav_path) if wav_path is not None else None,
        "film_mp4": str(film_path) if film_path is not None else None,
    }
    manifest = {
        "ok": run_res.ok,
        "verbose": bool(verbose),
        "file": file,
        "out_dir": str(out),
        "artifacts": artifacts,
        "trajectory_rows": n_rows,
        "phase_panels": phase_res["panels"],
        "video_status": video_note,
        "run": run_res.to_dict(),
        "principles": princ_res.to_dict(),
    }
    sol_text = json.dumps(manifest, indent=2, ensure_ascii=False) + "\n"
    (out / "08_solution.json").write_text(sol_text, encoding="utf-8")
    (out / "solution.json").write_text(sol_text, encoding="utf-8")
    (out / "manifest.json").write_text(
        json.dumps(
            {
                "ok": run_res.ok,
                "verbose": bool(verbose),
                "file": file,
                "out_dir": str(out),
                "trajectory_rows": n_rows,
                "phase_panels": phase_res["panels"],
                "video_status": video_note,
                "artifacts": artifacts,
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    stage_previews.append(("08_solution.json", f"Solved Answers ({len(run_res.answers or [])} answers)", sol_text[:1600]))

    # player.html (always works zero-server in any browser)
    player_path = out / "player.html"
    player_html = _build_player_html(
        title=stem,
        frames_payload=frames_payload,
        answers=list(run_res.answers or []),
        svg_text=phase_res["svg"],
        source=source,
        ok=run_res.ok,
        wav_filename=wav_path.name if wav_path is not None else (
            "soundtrack.wav" if (out / "soundtrack.wav").is_file() else None
        ),
        stage_summaries=stage_previews,
    )
    player_path.write_text(player_html, encoding="utf-8")

    # README.md
    readme_lines = [
        f"# Physics Engine Unified Run Bundle: `{stem}`",
        "",
        f"- Status: {'SOLVED' if run_res.ok else 'FAULT'}",
        f"- Verbose stages saved: {bool(verbose)}",
        f"- Trajectory frames: {n_rows}",
        f"- Phase panels: {phase_res['panels']}",
        f"- Video: {video_note}",
        "",
        "## Generated Files",
        "",
        "- `00_source.scene`: exact raw `.scene` program source",
    ]
    if verbose:
        readme_lines.extend([
            "- `01_tokens.json`: lexer token stream",
            "- `02_ast.json`: parsed AST statement summary",
            "- `03_linked.json`: linked parts and resolved symbol declarations",
            "- `04_checked.json`: SI dimensions, typed environment, assumptions, diagnostics",
            "- `05_principles.txt`: symbolic Euler-Lagrange and Noether derivation",
            "- `06_lowered.json`: lowered IR calls, watches, defaults, and theory placement",
            f"- `{Path(stage_files['07_emitted']).name}`: emitted straight-line interval code or general-solver note",
        ])
    readme_lines.extend([
        "- `08_solution.json` / `solution.json`: solved answers, watches, evidence, conservation, diagnostics",
        "- `phase.svg`: mandatory directed phase-space diagram (or diagnostic fault diagram)",
        "- `phase_analytics.json`: quantitative phase-space analytics (canonical/principal modes, fixed-point Jacobian stability, Poincare section, Lyapunov exponent, symplectic action integral, dominant FFT frequencies)",
        "- `trajectory.csv`: sampled time-series table",
        "- `video_input.json`: exact sampled frames and film metadata used to create video and player",
        "- `player.html`: zero-server interactive Canvas player, phase portrait, stage inspector, and WebM recorder",
        "- `manifest.json`: machine-readable artifact index",
    ])
    if film_path is not None:
        readme_lines.append("- `film.mp4`: rendered H.264 video")
    if run_res.answers:
        readme_lines.extend(["", "## Answers", "", "| Name | Value | Provenance |", "|---|---|---|"])
        for ans in run_res.answers:
            readme_lines.append(
                f"| `{ans.get('name') or 'ask'}` | `{str(ans.get('value'))[:80]}` | {ans.get('label') or ''} |"
            )
    (out / "README.md").write_text("\n".join(readme_lines) + "\n", encoding="utf-8")
    return manifest
