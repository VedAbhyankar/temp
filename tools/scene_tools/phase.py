"""`phase FILE [--out PATH.svg|.png] [--pairs NAME ...]`: runs a program and draws its directed phase diagram, one
(q, p) panel a degree of freedom (simulation.phase_diagram): the run's path with arrowheads evenly spaced in time,
the flow of the equations as short arrows on a grid, the fixed points, the separatrices, the start, the stop and each
watch's firing. A panel with no flow says why in one line under it.

Exit status: 0 drawn; 1 the program has an error; 2 the command line is wrong or the program does not lower.
The default output is FILE's stem with `_phase.svg` beside the program. A .png is drawn by rsvg-convert where it is
installed, else by Qt's SVG renderer.
"""

from __future__ import annotations

import argparse
import html
import math
import shutil
import subprocess
import sys
from pathlib import Path

from simulation.epistemic import phase_diagram
from simulation.language.frontend import errors
from simulation.language import pipeline
from simulation.language.analysis import run as R

W, H = 440, 330  # one panel
LEFT, TOP, RIGHT, BOTTOM = 66, 34, 16, 50
NOTE = 30  # the line under a panel
PATH, FLOW, SEPARATRIX, MARK, START, INK, FAINT = "#1d5fc8", "#a7b0bb", "#c0392b", "#c2185b", "#17734a", "#1b1f24", "#5a6470"
ARROWS = 8  # arrowheads on a path, evenly spaced in time


def run(argv) -> int:
    parser = argparse.ArgumentParser(prog="world.py phase", description="The directed phase diagram of a program.")
    parser.add_argument("file", metavar="FILE")
    parser.add_argument("--out", metavar="PATH", help="PATH.svg or PATH.png (default: FILE's stem + _phase.svg)")
    parser.add_argument("--pairs", nargs="+", metavar="NAME", help="the panels to draw, by name or 1-based number")
    args = parser.parse_intermixed_args(argv)
    path = Path(args.file)
    if not path.exists():
        print(f"phase: {args.file}: no such file.", file=sys.stderr)
        return 2
    text = path.read_text(encoding="utf-8")
    out = Path(args.out) if args.out else path.with_name(f"{path.stem}_phase.svg")
    res = phase_svg_for_source(text, file=args.file, folder=path.parent, pairs=args.pairs)
    if res["svg"]:
        write(res["svg"], out)
    if not res["ok"]:
        if res["errors"]:
            print(res["errors"])
        print(f"wrote {out} (diagnostic fault phase diagram at stage {res['stage']})")
        return 1
    for p in res["panel_data"]:
        flow = f"{len(p['field'])} flow arrows" if p["field"] else f"no flow: {p['note']}"
        fixed = ", ".join(f"{kind} at {q:.4g}" for q, _, kind in p["fixed"]) or "no fixed point"
        print(f"{p['name']}: {flow}; {fixed}; {len(p['separatrix'])} separatrix curves; {len(p['marks'])} watch marks")
    print(f"wrote {out}")
    return 0


def phase_svg_for_source(
    text: str,
    *,
    file: str = "<inline>.scene",
    folder: Path | None = None,
    pairs=None,
) -> dict:
    """Always generate a phase-space SVG for `text`, including diagnostic fault SVGs when compile or run fails.

    Returns `{ok, stage, svg, panel_data, errors}`.
    """
    stem = Path(file).stem
    sources = {file: tuple(text.split("\n"))}
    checked = pipeline.check(text, file=file, folder=folder)
    if checked.errors:
        report = errors.format_report(checked.errors, checked.sources or sources)
        first_code = getattr(checked.errors[0], "code", "ERR")
        stage = "lex" if first_code.startswith("E1") else "parse" if first_code.startswith("E2") else "link" if first_code.startswith("E3") else "check"
        svg = diagnostic_figure(f"{stem}: fault at {stage}", stage, report.splitlines())
        return {"ok": False, "stage": stage, "svg": svg, "panel_data": [], "errors": report}
    if checked.form is None:
        msg = f"not lowered yet: {checked.lowering}"
        svg = diagnostic_figure(f"{stem}: fault at lower", "lower", [msg])
        return {"ok": False, "stage": "lower", "svg": svg, "panel_data": [], "errors": msg}

    title = checked.form.header["title"].text if "title" in checked.form.header else stem
    result = R.run(checked.form, scene_factory=phase_diagram.figure_scene)
    if not result.ok:
        report = errors.format_report(result.errors, sources)
        partial = []
        fault_clock = None
        if getattr(result, "scene", None) is not None:
            fault_clock = float(result.scene.time.value)
            try:
                bare = phase_diagram.panels(result.scene, getattr(result, "names", None), flow=False)
                partial = phase_diagram.most_moving(bare)
            except Exception:
                partial = []
        svg = diagnostic_figure(
            f"{stem}: runtime fault at t = {fault_clock:.4g} s" if fault_clock is not None else f"{stem}: runtime fault",
            "run",
            report.splitlines(),
            partial_panels=partial,
            fault_clock=fault_clock,
        )
        return {"ok": False, "stage": "run", "svg": svg, "panel_data": partial, "errors": report}

    try:
        found, drawing = draw(result.scene, result.names, f"{stem}: {title}", stem, pairs)
    except KeyError as missing:
        msg = str(missing.args[0])
        svg = diagnostic_figure(f"{stem}: panel selection error", "phase", [msg])
        return {"ok": False, "stage": "phase", "svg": svg, "panel_data": [], "errors": msg}
    if not found or drawing is None:
        msg = "No moving body, coordinate, ODE variable, or field snapshot found in this run."
        svg = diagnostic_figure(f"{stem}: {title}", "phase", [msg])
        return {"ok": True, "stage": "phase", "svg": svg, "panel_data": [], "errors": ""}
    return {"ok": True, "stage": "run", "svg": drawing, "panel_data": found, "errors": ""}


def draw(scene, names, title, stem, pairs=None):
    """(the panels, the SVG) of a run's Scene, the SVG None where it has nothing to draw: a program's or a preset's."""
    omitted = ""
    if not pairs:  # a degree of freedom that never moved is left out, unless --pairs names it
        bare = phase_diagram.panels(scene, names, flow=False)
        moving = [p for p in bare if len({(q, v) for _, q, v in p["path"]}) > 1] or bare
        for p in bare:
            if p not in moving:
                print(f"{p['name']}: no motion in the run, left out (name it in --pairs to draw it)")
        kept = phase_diagram.most_moving(moving)
        if len(kept) < len(moving):
            omitted = f"{len(kept)} of {len(moving)} degrees of freedom drawn (--pairs names others)"
            print(omitted)
        pairs = [p["name"] for p in kept]
    found = phase_diagram.panels(scene, names, pairs) if pairs else []
    if not found:
        return found, None
    return found, figure(found, f"{stem}: {omitted}" if omitted else title)


def write(drawing, out):
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.suffix.lower() != ".png":
        out.write_text(drawing, encoding="utf-8")
        return
    tool = shutil.which("rsvg-convert")
    if tool:
        subprocess.run([tool, "-z", "2", "-b", "white", "-o", str(out)], input=drawing.encode("utf-8"), check=True)
        return
    from PySide6.QtCore import QByteArray
    from PySide6.QtGui import QColor, QGuiApplication, QImage, QPainter
    from PySide6.QtSvg import QSvgRenderer

    app = QGuiApplication.instance() or QGuiApplication([])  # noqa: F841 - the renderer needs one
    renderer = QSvgRenderer(QByteArray(drawing.encode("utf-8")))
    size = renderer.defaultSize() * 2
    image = QImage(size, QImage.Format_ARGB32)
    image.fill(QColor("white"))
    painter = QPainter(image)
    renderer.render(painter)
    painter.end()
    image.save(str(out))


# ---- the drawing ------------------------------------------------------------------------------------------------


def _ticks(lo, hi, count=5):
    span = (hi - lo) / count
    p = 10.0 ** math.floor(math.log10(span))
    step = next(m * p for m in (1, 2, 5, 10) if m * p >= span)
    v, out = math.ceil(lo / step - 1e-9) * step, []
    while v <= hi + 1e-9 * step:
        out.append((v, _number(v, step)))
        v += step
    return out


def _number(v, step=None):
    if v == 0 or abs(v) < 1e-12 * (step or 1.0):
        return "0"
    if abs(v) >= 1e4 or abs(v) < 1e-3:
        mantissa, exponent = f"{v:.2e}".split("e")
        return f"{mantissa.rstrip('0').rstrip('.')}e{int(exponent)}".replace("-", "−")
    digits = max(0, -math.floor(math.log10(step))) if step else 3
    return f"{v:.{digits}f}".replace("-", "−")


def _text(x, y, words, anchor="start", size=11, ink=INK, weight=None, halo=False):
    style = f"fill:{ink};"
    if weight:
        style += f"font-weight:{weight};"
    if halo:
        style += "paint-order:stroke;stroke:#fff;stroke-width:3;stroke-linejoin:round;"
    return (f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" style="{style}">'
            f"{html.escape(words)}</text>")


def _arrow(x, y, dx, dy, ink, width=1.0, head=4.0):
    size = math.hypot(dx, dy)
    if size < 1e-9:
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.2" style="fill:{ink}"/>'
    ux, uy = dx / size, dy / size
    x2, y2 = x + dx, y + dy
    a = (x2 - ux * head - uy * head * 0.5, y2 - uy * head + ux * head * 0.5)
    b = (x2 - ux * head + uy * head * 0.5, y2 - uy * head - ux * head * 0.5)
    return (f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x2 - ux * head * 0.6:.1f}" y2="{y2 - uy * head * 0.6:.1f}" '
            f'style="stroke:{ink};stroke-width:{width}"/>'
            f'<polygon points="{x2:.1f},{y2:.1f} {a[0]:.1f},{a[1]:.1f} {b[0]:.1f},{b[1]:.1f}" style="fill:{ink}"/>')


def _wrap(words, width):
    lines, line = [], ""
    for word in words.split():
        if len(line) + len(word) + 1 > width and line:
            lines.append(line)
            line = word
        else:
            line = f"{line} {word}".strip()
    return lines + ([line] if line else [])


def panel_svg(p, index):
    """One panel at the origin, W wide and H + its note's height tall."""
    q0, q1, p0, p1 = p["box"]
    fw, fh = W - LEFT - RIGHT, H - TOP - BOTTOM
    sx, sy = fw / (q1 - q0), fh / (p1 - p0)

    def X(q):
        return LEFT + (q - q0) * sx

    def Y(v):
        return TOP + (p1 - v) * sy

    out = [f'<rect x="{LEFT}" y="{TOP}" width="{fw}" height="{fh}" style="fill:#fff;stroke:none"/>']
    for v, word in _ticks(q0, q1):
        out.append(f'<line x1="{X(v):.1f}" y1="{TOP}" x2="{X(v):.1f}" y2="{TOP + fh}" style="stroke:#e6e9ed"/>')
        out.append(_text(X(v), TOP + fh + 15, word, "middle", 10, FAINT))
    for v, word in _ticks(p0, p1):
        out.append(f'<line x1="{LEFT}" y1="{Y(v):.1f}" x2="{LEFT + fw}" y2="{Y(v):.1f}" style="stroke:#e6e9ed"/>')
        out.append(_text(LEFT - 5, Y(v) + 3.5, word, "end", 10, FAINT))
    out.append(f'<rect x="{LEFT}" y="{TOP}" width="{fw}" height="{fh}" style="fill:none;stroke:{FAINT};'
               'stroke-width:1"/>')
    clip = f"c{index}"
    body = []
    if p["field"]:
        cell = min(fw / phase_diagram.GRID[0], fh / phase_diagram.GRID[1])
        shafts, heads = [], []  # every arrow of the flow in two elements: one a gallery of a thousand pages holds
        sizes = [math.hypot(dq * sx, dp * sy) for _, _, dq, dp in p["field"]]
        top = max(sizes) or 1.0
        for (q, v, dq, dp), size in zip(p["field"], sizes):
            if size == 0.0:
                heads.append(f"M{X(q) - 1:.1f} {Y(v):.1f}h2v1h-2z")
                continue
            length = 0.72 * cell * (0.35 + 0.65 * math.sqrt(size / top))
            ux, uy = dq * sx / size, -dp * sy / size
            x, y = X(q) - 0.5 * length * ux, Y(v) - 0.5 * length * uy
            x2, y2 = x + length * ux, y + length * uy
            shafts.append(f"M{x:.1f} {y:.1f}L{x2 - ux * 2.4:.1f} {y2 - uy * 2.4:.1f}")
            heads.append(f"M{x2:.1f} {y2:.1f}L{x2 - ux * 4 - uy * 2:.1f} {y2 - uy * 4 + ux * 2:.1f}"
                         f"L{x2 - ux * 4 + uy * 2:.1f} {y2 - uy * 4 - ux * 2:.1f}z")
        body.append(f'<path d="{"".join(shafts)}" style="fill:none;stroke:{FLOW};stroke-width:1"/>'
                    f'<path d="{"".join(heads)}" style="fill:{FLOW}"/>')
    for line in p["separatrix"]:
        drawn = " ".join(f"{X(q):.1f},{Y(v):.1f}" for q, v in line)
        body.append(f'<polyline points="{drawn}" style="fill:none;stroke:{SEPARATRIX};stroke-width:1.4;'
                    'stroke-dasharray:5 3"/>')
    path = p["path"]
    drawn = " ".join(f"{X(q):.1f},{Y(v):.1f}" for _, q, v in path)
    body.append(f'<polyline points="{drawn}" style="fill:none;stroke:{PATH};stroke-width:1.8;stroke-linejoin:round"/>')
    t0, t1 = path[0][0], path[-1][0]
    if t1 > t0 and len(path) > 4:
        for k in range(ARROWS):
            t = t0 + (t1 - t0) * (k + 0.5) / ARROWS
            j = min(range(len(path)), key=lambda i: abs(path[i][0] - t))
            a, b = path[max(0, j - 2)], path[min(len(path) - 1, j + 2)]
            dx, dy = X(b[1]) - X(a[1]), Y(b[2]) - Y(a[2])
            size = math.hypot(dx, dy)
            if size > 0.3:
                body.append(_arrow(X(path[j][1]) - 5 * dx / size, Y(path[j][2]) - 5 * dy / size, 10 * dx / size,
                                   10 * dy / size, PATH, 1.8, 8.0))
    out.append(f'<clipPath id="{clip}"><rect x="{LEFT}" y="{TOP}" width="{fw}" height="{fh}"/></clipPath>'
               f'<g clip-path="url(#{clip})">{"".join(body)}</g>')
    for q, v, kind in p["fixed"]:
        if kind == "saddle":
            out.append(f'<rect x="{X(q) - 4:.1f}" y="{Y(v) - 4:.1f}" width="8" height="8" '
                       f'style="fill:#fff;stroke:{SEPARATRIX};stroke-width:1.6" transform="rotate(45 {X(q):.1f} {Y(v):.1f})"/>')
        else:
            out.append(f'<circle cx="{X(q):.1f}" cy="{Y(v):.1f}" r="4" style="fill:#fff;stroke:{INK};stroke-width:1.6"/>')
        out.append(_text(X(q), Y(v) - 8, kind, "middle", 9.5, INK, halo=True))
    (_, qa, va), (_, qb, vb) = path[0], path[-1]
    out.append(f'<circle cx="{X(qa):.1f}" cy="{Y(va):.1f}" r="4.5" style="fill:{START};stroke:#fff;stroke-width:1.2"/>')
    out.append(_text(X(qa) + 7, Y(va) + 15, "start", "start", 10, START, "600", True))
    out.append(f'<rect x="{X(qb) - 4.5:.1f}" y="{Y(vb) - 4.5:.1f}" width="9" height="9" '
               f'style="fill:{INK};stroke:#fff;stroke-width:1.2"/>')
    out.append(_text(X(qb) - 6, Y(vb) + 15, "stop", "end", 10, INK, "600", True))
    for n, (label, q, v, t) in enumerate(p["marks"][:6]):
        out.append(f'<circle cx="{X(q):.1f}" cy="{Y(v):.1f}" r="3.6" style="fill:{MARK};stroke:#fff;stroke-width:1"/>')
        left = X(q) < LEFT + 0.5 * fw
        crowded = any(abs(X(a) - X(q)) < 110 and abs(Y(b) - Y(v)) < 8 for a, b, _ in p["fixed"])  # their names
        out.append(_text(X(q) + (7 if left else -7), Y(v) - (21 if crowded else 9) - 12 * n, f"{label}, t = {t:.4g} s",
                         "start" if left else "end", 10, MARK, halo=True))
    out.append(_text(LEFT + fw / 2, TOP + fh + 34, f"{p['q_label']} ({p['q_unit']})", "middle", 11))
    out.append(_text(LEFT - 4, TOP - 8, f"{p['p_label']} ({p['p_unit']})", "start", 11))
    out.append(_text(W - RIGHT, TOP - 8, p["name"], "end", 12, INK, "700"))
    note = ("Path only: " + p["note"] + ".") if p["note"] else (
        "Flow with the other coordinates held at their values at the stop." if p.get("held") else "")
    if note:
        for k, line in enumerate(_wrap(note, 72)[:2]):
            out.append(_text(LEFT - 50, H + 2 + 12 * k, line, "start", 9.5, FAINT))
    return "".join(out)


def figure(found, title):
    """The whole drawing: the panels in a grid, a title and a key."""
    cols = 1 if len(found) == 1 else 2 if len(found) <= 4 else 3
    rows = math.ceil(len(found) / cols)
    width = cols * W
    head = 52 if width > 700 else 70
    height = head + rows * (H + NOTE)
    parts = [f'<rect width="{width}" height="{height}" style="fill:#fff"/>',
             _text(14, 22, title[:110], "start", 13, INK, "700")]
    key = [(PATH, "path, arrows every 1/8 of the run"), (FLOW, "flow of the equations"),
           (SEPARATRIX, "separatrix"), (MARK, "watch")]
    x, y = 14, 38
    for ink, words in key:
        if x + 30 + 6.2 * len(words) > width:
            x, y = 14, y + 15
        parts.append(f'<line x1="{x}" y1="{y}" x2="{x + 16}" y2="{y}" style="stroke:{ink};stroke-width:2"/>')
        parts.append(_text(x + 20, y + 4, words, "start", 10, FAINT))
        x += 30 + 6.2 * len(words)
    for n, p in enumerate(found):
        dx, dy = (n % cols) * W, head + (n // cols) * (H + NOTE)
        parts.append(f'<g transform="translate({dx},{dy})">{panel_svg(p, n)}</g>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" '
            f'height="{height}" role="img" aria-label="{html.escape(title)}" '
            'style="font-family:Menlo, Consolas, monospace">' + "".join(parts) + "</svg>\n")


def diagnostic_figure(title, stage, error_lines, partial_panels=None, fault_clock=None):
    """Diagnostic phase-space SVG emitted even when a program faults at compile time or mid-run.

    If `partial_panels` contains trajectory data before a runtime crash/refusal, plots the partial
    phase trajectory with a red fault cross at the last reached state plus the error banner below.
    Otherwise renders empty dashed phase axes overlaid with the exact stage fault diagnostic.
    """
    fault_col = "#b91c1c"
    fault_bg = "#fef2f2"
    wrapped_lines = []
    for raw in error_lines:
        clean = raw.rstrip()
        if not clean:
            continue
        while len(clean) > 86:
            wrapped_lines.append(clean[:86])
            clean = "  " + clean[86:]
        wrapped_lines.append(clean)
    shown_lines = wrapped_lines[:14]
    diag_h = 44 + 16 * max(2, len(shown_lines))

    if partial_panels:
        cols = 1 if len(partial_panels) == 1 else 2 if len(partial_panels) <= 4 else 3
        rows = math.ceil(len(partial_panels) / cols)
        width = max(680, cols * W)
        head = 52
        body_h = rows * (H + NOTE)
        height = head + body_h + diag_h + 18
        parts = [
            f'<rect width="{width}" height="{height}" style="fill:#fff"/>',
            f'<rect x="0" y="0" width="{width}" height="{head - 6}" style="fill:{fault_bg}"/>',
            _text(14, 22, f"DIAGNOSTIC PHASE DIAGRAM — {title[:85]}", "start", 13, fault_col, "700"),
            _text(14, 39, f"Stage: {stage.upper()} · Partial trajectory plotted up to fault marker (✕)", "start", 10.5, FAINT),
        ]
        for n, p in enumerate(partial_panels):
            dx, dy = (n % cols) * W, head + (n // cols) * (H + NOTE)
            q0, q1, p0, p1 = p["box"]
            fw, fh = W - LEFT - RIGHT, H - TOP - BOTTOM
            sx, sy = fw / (q1 - q0), fh / (p1 - p0)
            _, qf, pf = p["path"][-1]
            fx, fy = LEFT + (qf - q0) * sx, TOP + (p1 - pf) * sy
            marker = (
                f'<line x1="{fx - 7:.1f}" y1="{fy - 7:.1f}" x2="{fx + 7:.1f}" y2="{fy + 7:.1f}" style="stroke:{fault_col};stroke-width:2.6"/>'
                f'<line x1="{fx - 7:.1f}" y1="{fy + 7:.1f}" x2="{fx + 7:.1f}" y2="{fy - 7:.1f}" style="stroke:{fault_col};stroke-width:2.6"/>'
                + _text(fx + 9, fy - 6, f"FAULT t={fault_clock:.4g}s" if fault_clock is not None else "FAULT", "start", 10, fault_col, "700", True)
            )
            parts.append(f'<g transform="translate({dx},{dy})">{panel_svg(p, n)}{marker}</g>')
        dy_box = head + body_h + 6
    else:
        width = 720
        head = 52
        plot_h = 190
        height = head + plot_h + diag_h + 24
        fw, fh = width - 110, plot_h - 46
        parts = [
            f'<rect width="{width}" height="{height}" style="fill:#fff"/>',
            f'<rect x="0" y="0" width="{width}" height="{head - 6}" style="fill:{fault_bg}"/>',
            _text(14, 22, f"DIAGNOSTIC PHASE DIAGRAM — {title[:85]}", "start", 13, fault_col, "700"),
            _text(14, 39, f"Halted at stage: {stage.upper()} · No trajectory produced; inspect error details below", "start", 10.5, FAINT),
            f'<rect x="74" y="{head + 16}" width="{fw}" height="{fh}" style="fill:#fafafa;stroke:{fault_col};stroke-width:1.2;stroke-dasharray:6 4"/>',
            f'<line x1="74" y1="{head + 16 + fh / 2:.1f}" x2="{74 + fw}" y2="{head + 16 + fh / 2:.1f}" style="stroke:#e5e7eb"/>',
            f'<line x1="{74 + fw / 2:.1f}" y1="{head + 16}" x2="{74 + fw / 2:.1f}" y2="{head + 16 + fh}" style="stroke:#e5e7eb"/>',
            _text(74 + fw / 2, head + 16 + fh / 2 - 4, f"✕ Halted in `{stage}` before phase-space integration", "middle", 12, fault_col, "700"),
            _text(74 + fw / 2, head + 16 + fh / 2 + 16, "Fix the highlighted diagnostic below and re-run `world phase`.", "middle", 10.5, FAINT),
            _text(74 + fw / 2, head + 16 + fh + 18, "q (generalized coordinate)", "middle", 10.5, FAINT),
            _text(64, head + 16 + fh / 2, "p", "end", 11, FAINT),
        ]
        dy_box = head + plot_h + 6

    parts.append(
        f'<rect x="14" y="{dy_box}" width="{width - 28}" height="{diag_h}" rx="6" '
        f'style="fill:{fault_bg};stroke:{fault_col};stroke-width:1.2"/>'
    )
    parts.append(_text(26, dy_box + 20, f"Compiler / Runtime Diagnostic ({stage.upper()}):", "start", 11, fault_col, "700"))
    for idx, line in enumerate(shown_lines):
        parts.append(_text(26, dy_box + 38 + 16 * idx, line, "start", 10, INK))

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" '
        f'height="{height}" role="img" aria-label="{html.escape(title)}" '
        'style="font-family:Menlo, Consolas, monospace">' + "".join(parts) + "</svg>\n"
    )
