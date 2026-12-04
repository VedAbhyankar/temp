"""Build a tier's lab page from its runs: docs/lab/tier<N>.html.

    python tools/build_lab.py 0            writes docs/lab/tier0.html
    python tools/build_lab.py 0 --check    reports whether the written page is current

One page a tier: every preset of the tier by its family, each with its description, the figures read from
the preset's run (the position and the velocity against time, each with its calculator's curve and its
range band, drawn by tools/figlib), its explainer (simulation/presets/explainers/KEY.md) and the stage of
the walkthrough (docs/lab/walkthrough/tier<N>.md) that runs it, and the guide pages of the tier. No figure is
typed by hand: each is a figlib function of numbers the run gave. The page ends with what it lacks, read
from what was found missing, so the next stop knows what to add.
"""

import csv
import html
import io
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

from figlib import page, plots  # noqa: E402
from simulation import presets, readings, run_cache  # noqa: E402
from simulation.presets.preset import EXPLAINERS  # noqa: E402
from viz.program_section import explainer_with_program  # noqa: E402
from mathematics.quantity import Quantity, SECOND  # noqa: E402

FAMILIES = {
    0: [
        ("Base cases", "tier0", "TIER0_PRESETS"),
        ("Thought experiments", "tier0_thought", "TIER0_THOUGHT_PRESETS"),
        ("Historical apparatus", "tier0_history", "TIER0_HISTORY_PRESETS"),
        ("Galileo's plane and folio 107v", "tier0_worlds", "TIER0_WORLDS_PRESETS"),
        ("Alternate universe", "tier0_bends", "TIER0_BENDS_PRESETS"),
        ("Stop 1: the apparatus of the specs", "tier0_stop01", "TIER0_STOP01_PRESETS"),
    ],
    1: [
        ("Base cases", "tier1", "TIER1_PRESETS"),
        ("Thought experiments", "tier1_thought", "TIER1_THOUGHT_PRESETS"),
        ("Curvilinear motion", "tier1_curvilinear", "TIER1_CURVILINEAR_PRESETS"),
        ("Stone from the mast", "tier1_mast", "TIER1_MAST_PRESETS"),
        ("Galileo's folio 116v", "tier1_folio", "TIER1_FOLIO_PRESETS"),
        ("Handedness", "tier1_handedness", "TIER1_HANDEDNESS_PRESETS"),
        ("Speeds that do not add", "tier1_worlds", "TIER1_WORLDS_PRESETS"),
        ("Alternate universe", "tier1_bends", "TIER1_BENDS_PRESETS"),
        ("Stop 1: projectiles, air and the metric", "tier1_stop01", "TIER1_STOP01_PRESETS"),
        ("Stop 1: sweeps, couples and the taxicab circle", "tier1_families", "TIER1_FAMILY_PRESETS"),
    ],
}
MAX_POINTS = 160
LAB_CSS = """
main > section.fam, main > section { padding-block: 2.6rem 0.5rem; }
article.preset { border-top: 1px solid var(--rule); margin-top: 2.4rem; padding-top: 0.4rem; }
article.preset h3 { font-family: var(--font-display); font-size: 1.5rem; margin-top: 1.4rem; }
article.preset h4 { font-family: var(--font-mono); font-size: 0.78rem; font-weight: 500; letter-spacing: 0.08em; text-transform: uppercase; color: var(--ink-2); margin: 1.6rem 0 0.5rem; }
article.preset h5, article.preset h6 { font-size: 1rem; margin: 1.2rem 0 0.4rem; }
.charts { margin: 1rem 0; }
.charts figcaption { margin: 0.3rem 0 0; }
figure { margin: 0; }
.run { font-family: var(--font-mono); font-size: 0.78rem; }
.refused { color: var(--refuse); font-family: var(--font-mono); }
details { margin: 1rem 0; max-width: var(--wide); border: 1px solid var(--rule); border-radius: 6px; background: var(--sheet); padding: 0 1rem; }
details[open] { padding-bottom: 0.4rem; }
summary { cursor: pointer; font-family: var(--font-mono); font-size: 0.8rem; letter-spacing: 0.06em; text-transform: uppercase; color: var(--ink-2); padding: 0.7rem 0; }
pre { white-space: pre-wrap; overflow-wrap: anywhere; max-width: 100%; }
details pre { overflow-x: auto; background: var(--code-bg); padding: 0.7rem 0.9rem; border-radius: 4px; }
details h4 { margin-top: 1.2rem; }
article.preset > table, details table { display: block; overflow-x: auto; margin: 1rem 0; }
"""


def reason_sentence(reason):
    """A preset's no_evidence reason as one sentence: capitalised, its colons as semicolons, a full stop at its end."""
    text = reason.strip().replace(": ", "; ")
    text = text[:1].upper() + text[1:]
    return text if text.endswith((".", "?")) else text + "."


def family_presets(tier):
    """[(family name, [Preset])] of a tier, in the family order."""
    import importlib

    out = []
    for name, module, attribute in FAMILIES[tier]:
        out.append((name, list(getattr(importlib.import_module(f"simulation.presets.{module}"), attribute))))
    return out


# --- a small Markdown to HTML (the subset the explainers and walkthroughs use) -------------------------

def inline(text):
    text = html.escape(text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<em>\1</em>", text)
    return re.sub(r"\[([^\]]+)\]\(preset:([A-Z0-9_]+)\)", r'<a href="#\2">\1</a>', text)


def markdown(source, shift=0):
    """HTML for a Markdown text: headings (shifted down `shift` levels), paragraphs, lists, fences, tables."""
    out, lines, i = [], source.split("\n"), 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            j = i + 1
            while j < len(lines) and not lines[j].startswith("```"):
                j += 1
            out.append("<pre><code>" + html.escape("\n".join(lines[i + 1 : j])) + "</code></pre>")
            i = j + 1
        elif re.match(r"#{1,6} ", line):
            level = min(6, len(line.split(" ")[0]) + shift)
            out.append(f"<h{level}>{inline(line.lstrip('# '))}</h{level}>")
            i += 1
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                if not re.match(r"^\|[\s:|-]+\|$", lines[i]):
                    rows.append([c.strip() for c in lines[i].strip("|").split("|")])
                i += 1
            head, body = rows[0], rows[1:]
            out.append("<table><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr></thead><tbody>"
                       + "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body) + "</tbody></table>")
        elif re.match(r"\s*([-*]|\d+\.) ", line):
            tag = "ol" if re.match(r"\s*\d+\.", line) else "ul"
            items = []
            while i < len(lines) and re.match(r"\s*([-*]|\d+\.) ", lines[i]):
                items.append(inline(re.sub(r"^\s*([-*]|\d+\.) ", "", lines[i])))
                i += 1
            out.append(f"<{tag}>" + "".join(f"<li>{x}</li>" for x in items) + f"</{tag}>")
        elif line.strip():
            para = [line]
            i += 1
            while i < len(lines) and lines[i].strip() and not re.match(r"(#{1,6} |```|\||\s*([-*]|\d+\.) )", lines[i]):
                para.append(lines[i])
                i += 1
            out.append("<p>" + inline(" ".join(para)) + "</p>")
        else:
            i += 1
    return "".join(out)


def walkthrough_sections(tier):
    """{preset key: the Markdown of the walkthrough stage that loads it}, from the '## N. ... (preset:KEY)' headings."""
    path = ROOT / "docs" / "lab" / "walkthrough" / f"tier{tier}.md"
    if not path.exists():
        return {}
    sections, current, keys = {}, [], []
    for line in path.read_text().split("\n") + ["## end"]:
        if line.startswith("## "):
            for key in keys:
                sections[key] = "\n".join(current)
            current, keys = [line], re.findall(r"preset:([A-Z0-9_]+)", line) if re.match(r"## \d+\.", line) else []
        else:
            current.append(line)
    return sections


# --- the figures read from a run ------------------------------------------------------------------------

def run_columns(scene):
    """{body name: {column heading: [values]}} read from the run's history, the CSV the sandbox writes."""
    rows = list(csv.DictReader(io.StringIO(readings.history_csv(scene))))
    bodies = {}
    for row in rows:
        body = bodies.setdefault(row["name"], {})
        for heading, value in row.items():
            body.setdefault(heading, []).append(float(value) if value not in ("", None) and heading not in ("object", "name") else None)
    return bodies


def thin(points):
    step = max(1, len(points) // MAX_POINTS)
    out = points[::step]
    return out if out[-1] == points[-1] else out + [points[-1]]


def figures_of(scene, key):
    """The responsive figures of a run: position against time and velocity against time, one curve a body."""
    bodies = run_columns(scene)
    out = []
    for stems, unit, name, shown in ((("x", "y", "z"), "m", "position", "m"), (("v", "v_x", "v_y", "v_z"), "m_per_s", "velocity", "m/s")):
        curves, tmin, tmax, reach = [], 0.0, 0.0, 0.0
        for k, (body, cols) in enumerate(bodies.items()):
            heads = [f"{stem}_{unit}" for stem in stems if f"{stem}_{unit}" in cols]
            if not heads:
                continue
            head = max(heads, key=lambda h: (max(v for v in cols[h] if v is not None) - min(v for v in cols[h] if v is not None)))
            times = cols["time_s"]
            pts = thin([(t, v) for t, v in zip(times, cols[head])])
            stem = head[: -len(unit) - 1]
            radius = cols.get(f"{stem}_radius_{unit}")
            ink = ("range", "truth", "pass", "refuse", "#6b33a6", "#0d6577")[k % 6]
            c = dict(pts=pts, ink=ink, label=body)
            if radius and any(r and r > 0 for r in radius):
                full = list(zip(times, cols[head], radius))
                sub = thin([(t, v, r) for t, v, r in full])
                c["band"] = ([v - r for _, v, r in sub], [v + r for _, v, r in sub])
                c["pts"] = [(t, v) for t, v, _ in sub]
                reach = max([reach] + [r for r in radius if r is not None])
            curves.append(c)
            calc = cols.get(f"calculator_{head}")
            if calc and any(v is not None for v in calc):
                cp = thin([(t, v) for t, v in zip(times, calc) if v is not None])
                curves.append(dict(pts=cp, ink="ink", label=f"{body}, calculator", dash="4 3", key=False))  # the caption names them
            tmin, tmax = min(tmin, min(times)), max(tmax, max(times))  # a run may go backwards in time (A0.2)
        if not curves:
            continue
        # the view box holds the bands too: a band reaches its range's ends, beyond the centre values
        ys = [p[1] for c in curves for p in c["pts"]] + [v for c in curves if "band" in c for v in c["band"][0] + c["band"][1]]
        lo, hi = min(ys), max(ys)
        centres = [p[1] for c in curves for p in c["pts"]]
        # a curve whose spread lies within its own radius has no extent to draw: the figure would show its noise
        if hi - lo < 1e-12 or max(centres) - min(centres) <= reach:
            continue
        pad = (hi - lo) * 0.06
        xt, yt = plots.nice_ticks(tmin, tmax, 4, " s"), plots.nice_ticks(lo - pad, hi + pad, 4)
        caption = (f"{name.capitalize()} against time, read from the run of {key} (solid: the simulation's value; band: its range, "
                   "where it has one; dashed: the calculator's closed form).")
        out.append(page.figure(plots.graph, caption, curves, xlim=(tmin, tmax), ylim=(lo - pad, hi + pad), xticks=xt, yticks=yt,
                               xlabel="time, s", ylabel=f"{name}, {shown}"))
    return out + vector_figures(key, history_series(bodies))


# --- the figures of a body of two or three axes ----------------------------------------------------------

COMPONENTS = ("x", "y", "z")
INKS = ("range", "truth", "pass")


def history_series(bodies):
    """[(label, times, {axis: positions}, {axis: velocities})] of each body and each prescribed path of two or more axes
    in the run's history (the paths are rows of it, as the bodies are: readings.history_csv)."""
    series = []
    for body, cols in bodies.items():
        pos = {a: cols[f"{a}_m"] for a in COMPONENTS if f"{a}_m" in cols}
        vel = {a: cols[f"v_{a}_m_per_s"] for a in COMPONENTS if f"v_{a}_m_per_s" in cols}
        if len(pos) < 2:  # a line's body is drawn by the one-axis figures
            continue
        keep = thin(list(range(len(cols["time_s"]))))
        series.append((body, [cols["time_s"][i] for i in keep],
                       {a: [v[i] for i in keep] for a, v in pos.items()},
                       {a: [v[i] for i in keep] for a, v in vel.items()}))
    return series


def _span(lo, hi, floor=1.0):
    """[lo, hi] with a margin of 6 %; a zero extent is widened by `floor` so the view box has a size."""
    if hi - lo < 1e-12:
        lo, hi = lo - floor / 2, hi + floor / 2
    pad = (hi - lo) * 0.06
    return lo - pad, hi + pad


def vector_figures(key, series):
    """The path of each body in the plane (y against x), then each component of position and of velocity against time."""
    out = []
    plane = [(label, list(zip(pos["x"], pos["y"]))) for label, _, pos, _ in series if "x" in pos and "y" in pos
             and min(max(pos[a]) - min(pos[a]) for a in ("x", "y")) > 1e-9]  # a straight line has its x-t graph below
    if plane:
        xlo, xhi = _span(min(p[0] for _, pts in plane for p in pts), max(p[0] for _, pts in plane for p in pts))
        ylo, yhi = _span(min(p[1] for _, pts in plane for p in pts), max(p[1] for _, pts in plane for p in pts))
        curves = [dict(pts=pts, ink=INKS[k % 3], label=label) for k, (label, pts) in enumerate(plane)]
        caption = (f"The path in the plane, read from the run of {key}: y against x, each body's places from its run "
                   "(the first two axes).")
        out.append(page.figure(plots.graph, caption, curves, xlim=(xlo, xhi), ylim=(ylo, yhi),
                               xticks=plots.nice_ticks(xlo, xhi, 4, " m"), yticks=plots.nice_ticks(ylo, yhi, 4, " m"),
                               xlabel="x, m", ylabel="y, m"))
    for label, times, pos, vel in series:  # one figure per body and quantity: a body's axes, one curve each
        for data, name, shown in ((pos, "position", "m"), (vel, "velocity", "m/s")):
            curves = [dict(pts=list(zip(times, data[axis])), ink=INKS[a], label=axis)
                      for a, axis in enumerate(COMPONENTS) if axis in data and max(data[axis]) - min(data[axis]) > 1e-9]
            tmin, tmax = (min(times), max(times)) if times else (0.0, 0.0)
            values = [v for c in data.values() for v in c]
            if not curves or tmax - tmin <= 0 or max(values) - min(values) < 1e-12:  # a flat curve has no extent to draw
                continue
            lo, hi = _span(min(values), max(values))
            caption = (f"{label}: its {name} along each axis against time, read from the run of {key} (solid: the "
                       "simulation's value, one curve an axis).")
            out.append(page.figure(plots.graph, caption, curves, xlim=(tmin, tmax), ylim=(lo, hi),
                                   xticks=plots.nice_ticks(tmin, tmax, 4, " s"), yticks=plots.nice_ticks(lo, hi, 4),
                                   xlabel="time, s", ylabel=f"{name}, {shown}"))
    return out


def _cell(value):
    """An event cell: a value with a range as "value ± radius", anything else as text."""
    if isinstance(value, dict) and "value" in value:
        try:
            return f"{value['value']:.7g} ± {value.get('radius', 0):.2g}"
        except (TypeError, ValueError):
            return str(value)
    if isinstance(value, float):
        return f"{value:.7g}"
    return str(value)


def events_table(scene):
    try:
        rows = readings.event_rows(scene)
    except Exception:  # a scene with no watch has no events
        return ""
    if not rows:
        return ""
    head = ("event", "#", "noticed at, s", "proven window, s", "calculator, s", "verdict")
    cells = []
    for r in rows:  # the bodies' state windows stay in the run's record; the table gives the verdict
        verdict = {True: "validated", False: "refuted"}.get(r["validated"], "undetermined")
        if r.get("reason") and r["validated"] is not True:
            verdict += f": {r['reason']}"
        cells.append((r["watch"], r["number"], r["noticed"], r["window"], r["calculator"], verdict))
    return ("<h4>Events</h4><div class=\"table-scroll\"><table><thead><tr>" + "".join(f"<th>{h}</th>" for h in head)
            + "</tr></thead><tbody>" + "".join(
                "<tr>" + "".join(f"<td>{html.escape(_cell(c))}</td>" for c in r) + "</tr>" for r in cells)
            + "</tbody></table></div>")


def build(tier):
    walk = walkthrough_sections(tier)
    guides = sorted((ROOT / "docs" / "lab" / "guide" / "pages").glob(f"tier{tier}_*.html"))
    lacking = []
    toc, body = [], []
    count = 0
    families = family_presets(tier)
    for n, (family, items) in enumerate(families, 1):
        toc.append(family)
        if n > 1:
            body.append("</section>")
        body.append(f'<section id="fam{n}"><h2><span class="sec">{n}</span>{html.escape(family)}</h2>'
                    "<p class=\"muted\">" + " · ".join(f'<a href="#{p.key}">{html.escape(p.name)}</a>' for p in items) + "</p>")
        for p in items:
            count += 1
            body.append(f'<article class="preset" id="{p.key}"><h3>{html.escape(p.name)}</h3><p>{inline(p.description)}</p>'
                        f'<p class="muted">Open it: <code>python3 -m viz --preset {p.key}</code></p>')
            try:
                scene, steps = run_cache.preset_run(p)
                figs = figures_of(scene, p.key)
                if not figs:
                    lacking.append(f"{p.key}: the run gave no position or velocity curve to draw (no body of one axis with a changing value)")
                body.append('<div class="charts">' + "".join(figs) + "</div>" + events_table(scene))
                body.append(f"<p class='muted run'>The run: {steps} steps, stopped {html.escape(str(readings.stop_label(scene)))}.</p>")
            except Exception as error:  # a run that fails is listed on the page
                lacking.append(f"{p.key}: the run failed ({type(error).__name__}: {error})")
                body.append(f"<p class='refused'>The run failed: {html.escape(str(error))[:300]}</p>")
            ex = EXPLAINERS / f"{p.key}.md"
            if ex.exists():
                body.append("<details open><summary>Explainer</summary>" + markdown(explainer_with_program(p), 2) + "</details>")
            else:
                lacking.append(f"{p.key}: no explainer file")
            if p.key in walk:
                body.append("<details><summary>The walkthrough's stage</summary>" + markdown(walk[p.key], 2) + "</details>")
            else:
                lacking.append(f"{p.key}: no stage of docs/lab/walkthrough/tier{tier}.md loads it")
            if getattr(p, "evidence", None) is None:
                reason = getattr(p, "no_evidence", None)
                if reason:  # a stated reason: no measurement belongs to this preset
                    body.append(f"<p class='muted'>No measurement belongs to this preset. {inline(reason_sentence(reason))}</p>")
                else:
                    lacking.append(f"{p.key}: no evidence (a measurement beside the theory's prediction)")
            body.append("</article>")
    body.append("</section>")
    if not guides:
        lacking.append(f"no guide page for Tier {tier} (docs/lab/guide/pages/tier{tier}_*.html); the walkthrough's hardest parts have none")
    lacking.append("figures the run does not give: free-body diagrams, vectors on the path and the apparatus of each historical preset "
                   "(the library has the composites; the preset must hand the geometry to them)")
    lacking.append("the sandbox's own views (the screenshots of docs/lab/walkthrough/ are not placed)")
    lede = (f"{count} presets in {len(toc)} families, each with its figures read from its run, its explainer and the walkthrough's "
            "stage that loads it. Built by <code>tools/build_lab.py</code> from the runs; a built page is output: edit the source and rebuild.")
    header = (f'<header class="masthead"><p class="kicker">Physics engine · Tier {tier} · the lab page</p>'
              f'<h1>Tier {tier}: the presets</h1><p class="lede">{lede}</p>'
              '<p class="muted" style="max-width: 62ch"><a href="guide/index.html">Every guide</a> · '
              f'<a href="../notes/tier_notes/tier{tier}.md">the lesson</a> · <a href="walkthrough/tier{tier}.md">the walkthrough</a></p></header>')
    nav = ('<nav class="contents" aria-label="Contents"><p>Families</p><ol>'
           + "".join(f'<li><a href="#fam{n}"><span>{n}</span>{html.escape(name)}</a></li>' for n, (name, _) in enumerate(families, 1))
           + ('<li><a href="#guides"><span>G</span>Guide pages</a></li>' if guides else "")
           + '<li><a href="#lacks"><span>L</span>What this page lacks</a></li></ol></nav>')
    guide_html = ('<section id="guides"><h2>Guide pages</h2><ul>' + "".join(f'<li><a href="guide/pages/{g.name}">{g.stem}</a></li>' for g in guides) + "</ul></section>") if guides else ""
    tail = '<section id="lacks"><h2>What this page lacks</h2><ul>' + "".join(f"<li>{html.escape(x)}</li>" for x in lacking) + "</ul></section>"
    style = (ROOT / "docs" / "lab" / "guide" / "style.css").read_text() + page.FIG_CSS + LAB_CSS
    doc = (f'<!doctype html><html lang="en" data-theme="light"><head><meta charset="utf-8">'
           '<meta name="viewport" content="width=device-width, initial-scale=1">'
           f"<title>Tier {tier} lab page</title><style>{style}</style></head><body><div class=\"page\">{header}{nav}"
           f"<main>{''.join(body)}{guide_html}{tail}</main></div></body></html>")
    return doc, lacking


def main(argv):
    tier = int(argv[0])
    text, lacking = build(tier)
    out = ROOT / "docs" / "lab" / f"tier{tier}.html"
    if "--check" in argv:
        current = out.exists() and out.read_text() == text
        print("current" if current else "stale")
        return 0 if current else 1
    out.write_text(text)
    print(out, len(text), "bytes;", len(lacking), "things lacking")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
