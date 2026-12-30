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
        return {"ok": False, "stage": stage, "panels": 0, "svg": svg, "error": err_txt}

    title = checked.form.header["title"].text if "title" in checked.form.header else stem
    ran = pre_ran if pre_ran is not None else lang_run.run(checked.form, scene_factory=phase_diagram.figure_scene)
    if not ran.ok:
        err_txt = lang_errors.format_report(ran.errors, sources_map)
        svg = phase_diagram.diagnostic_fault_svg(f"{stem}: runtime fault", "run", err_txt.splitlines())
        return {"ok": False, "stage": "run", "panels": 0, "svg": svg, "error": err_txt}

    bare = phase_diagram.panels(ran.scene, ran.names, flow=False)
    moving = [p for p in bare if len({(q, v) for _, q, v in p["path"]}) > 1] or bare
    sel = pairs if pairs else [p["name"] for p in phase_diagram.most_moving(moving)]
    found = phase_diagram.panels(ran.scene, ran.names, sel) if sel else []
    svg = render_phase_svg(found, f"{stem}: {title}")
    return {"ok": True, "stage": "run", "panels": len(found), "svg": svg, "error": None}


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


def _frames_to_js_payload(frames: list[Any], scene: Any = None) -> dict[str, Any]:
    bodies: list[str] = []
    for fr in frames:
        for b in fr.coords:
            if b not in bodies:
                bodies.append(b)
    times = [float(fr.t) for fr in frames]
    series: dict[str, list[list[float]]] = {b: [] for b in bodies}
    for fr in frames:
        for b in bodies:
            v = fr.coords.get(b)
            if v is not None and len(v) >= 2:
                series[b].append([float(v[0]), float(v[1])])
            elif v is not None and len(v) == 1:
                series[b].append([float(v[0]), 0.0])
            else:
                series[b].append([0.0, 0.0])
    field_anim: dict[str, Any] | None = None
    bloch_anim: dict[str, Any] | None = None
    bridge_anim: dict[str, Any] | None = None
    if scene is not None and not bodies:
        gs_map = getattr(scene, "_general_solvers", None) or {}
        for gname, gs in gs_map.items():
            kind = getattr(gs, "kind", "field")
            if kind == "lindblad_system" and getattr(gs, "bloch_history", None) and bloch_anim is None:
                bh = gs.bloch_history
                bloch_anim = {
                    "name": gname,
                    "times": [round(float(r[0]), 6) for r in bh],
                    "bloch": [[round(float(r[1]), 4), round(float(r[2]), 4), round(float(r[3]), 4)] for r in bh],
                    "purity": [round(float(r[4]), 5) for r in bh],
                }
            elif kind == "bridge" and getattr(gs, "bridge_frames", None) and bridge_anim is None:
                bf = gs.bridge_frames
                stride = max(1, len(bf) // 80)
                sub = bf[::stride]
                bridge_anim = {
                    "name": gname,
                    "bridge_kind": getattr(gs, "bridge_kind", "spring_wave"),
                    "frames": sub,
                }
            ff = getattr(gs, "field_frames", None)
            if ff and field_anim is None:
                sol = getattr(gs, "solver", None)
                nx = int(getattr(sol, "nx", getattr(gs, "nx", len(ff[0][1]))))
                ny = int(getattr(sol, "ny", getattr(sol, "nv", getattr(gs, "ny", 1))))
                stride = max(1, len(ff) // 80)
                sub = ff[::stride]
                field_anim = {
                    "name": gname,
                    "kind": kind,
                    "nx": nx,
                    "ny": ny,
                    "times": [round(float(t), 6) for t, _ in sub],
                    "frames": [[round(float(v), 5) for v in arr[: nx * max(1, ny)]] for _, arr in sub],
                }
    return {
        "bodies": bodies,
        "times": times,
        "series": series,
        "field_anim": field_anim,
        "bloch_anim": bloch_anim,
        "bridge_anim": bridge_anim,
    }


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
const FA = DATA.field_anim || null;
const nFrames = FA ? FA.times.length : DATA.times.length;
scrub.max = Math.max(0, nFrames - 1);
let idx = 0, playing = nFrames > 1;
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

function drawFieldFrame(k) {{
  const arr = FA.frames[Math.min(k, FA.frames.length - 1)] || [];
  let peak = 1e-9;
  for (let i = 0; i < arr.length; i++) if (Math.abs(arr[i]) > peak) peak = Math.abs(arr[i]);
  if (FA.ny > 1 && arr.length >= FA.nx * FA.ny) {{
    const side = Math.min(cv.width - 120, cv.height - 80);
    const ox = 0.5 * (cv.width - side), oy = 0.5 * (cv.height - side);
    const cw = side / FA.nx, ch = side / FA.ny;
    for (let j = 0; j < FA.ny; j++) {{
      for (let i = 0; i < FA.nx; i++) {{
        const v = arr[j * FA.nx + i] / peak;
        let r, g, b;
        if (v >= 0) {{ r = Math.round(14 + 241 * v); g = Math.round(20 + 165 * v); b = Math.round(38 + 40 * (1 - v)); }}
        else {{ const a = -v; r = Math.round(14 + 45 * a); g = Math.round(20 + 175 * a); b = Math.round(38 + 217 * a); }}
        ctx.fillStyle = "rgb(" + r + "," + g + "," + b + ")";
        ctx.fillRect(ox + i * cw, oy + (FA.ny - 1 - j) * ch, Math.ceil(cw), Math.ceil(ch));
      }}
    }}
    ctx.strokeStyle = "#64748b"; ctx.strokeRect(ox, oy, side, side);
    ctx.fillStyle = "#e2e8f0"; ctx.font = "13px monospace";
    ctx.fillText(FA.name + " (" + FA.kind + ") " + FA.nx + "x" + FA.ny, ox, oy - 10);
  }} else if (arr.length >= 2) {{
    const ox = 56, oy = 46, pw = cv.width - 112, ph = cv.height - 92;
    ctx.strokeStyle = "#60a5fa"; ctx.lineWidth = 2.4; ctx.beginPath();
    for (let i = 0; i < arr.length; i++) {{
      const px = ox + (i / (arr.length - 1)) * pw;
      const py = oy + ph * 0.5 - (arr[i] / peak) * (ph * 0.42);
      if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    }}
    ctx.stroke();
    ctx.fillStyle = "#e2e8f0"; ctx.font = "13px monospace";
    ctx.fillText(FA.name + " (" + FA.kind + ")", ox, oy - 10);
  }}
  const t = FA.times[Math.min(k, FA.times.length - 1)] || 0;
  clockLbl.textContent = "t = " + t.toFixed(5) + " s";
  scrub.value = k;
}}

function drawFrame(k) {{
  ctx.fillStyle = "#050811"; ctx.fillRect(0, 0, cv.width, cv.height);
  ctx.strokeStyle = "#142038"; ctx.lineWidth = 1;
  for (let gx = 60; gx < cv.width; gx += 60) {{ ctx.beginPath(); ctx.moveTo(gx, 0); ctx.lineTo(gx, cv.height); ctx.stroke(); }}
  for (let gy = 60; gy < cv.height; gy += 60) {{ ctx.beginPath(); ctx.moveTo(0, gy); ctx.lineTo(cv.width, gy); ctx.stroke(); }}
  if (FA) {{ drawFieldFrame(k); return; }}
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
    if run_res.ok and checked_full.form is not None:
        ran_obj = lang_run.run(checked_full.form, scene_factory=phase_diagram.figure_scene)
        if ran_obj.ok and getattr(ran_obj, "scene", None) is not None:
            ran_scene = ran_obj.scene
            frames = _extract_from_reference(ran_obj, max_frames=max_frames)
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

    # trajectory.csv (ALWAYS written)
    csv_path = out / "trajectory.csv"
    n_rows = _write_trajectory_csv(frames, csv_path)

    # video_input.json (ALWAYS written — exact data used by player & video renderer)
    frames_payload = _frames_to_js_payload(frames, scene=ran_scene)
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

    # Optional MP4 video via repo `tools/world.py render` when PySide6 + tools exist
    film_path: Path | None = None
    existing_mp4 = out / "film.mp4"
    video_note = "skipped (--no-video)"
    if video and run_res.ok:
        repo_world_cli = Path(__file__).resolve().parents[2] / "tools" / "world.py"
        if repo_world_cli.is_file():
            cmd = [
                sys.executable,
                str(repo_world_cli),
                "render",
                str(src_path),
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
            proc = subprocess.run(cmd, capture_output=True, text=True, env=env)
            if proc.returncode == 0 and existing_mp4.is_file():
                film_path = existing_mp4
                video_note = f"rendered {existing_mp4.name} ({existing_mp4.stat().st_size} bytes)"
            else:
                tail = (proc.stderr or proc.stdout or "").strip().splitlines()
                video_note = f"MP4 renderer unavailable ({tail[-1] if tail else 'no PySide6'}); use player.html for interactive playback + WebM recording"
        else:
            video_note = "standalone wheel install (no Qt renderer); use player.html for interactive playback + WebM recording"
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
