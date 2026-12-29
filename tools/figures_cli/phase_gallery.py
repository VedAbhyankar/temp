"""The directed phase diagram of every program, preset and showcase rendering (owner note 176).

    python tools/figures_cli/phase_gallery.py [--jobs N] [--limit S] [--only TEXT] [--again KIND,...] [--renderings DIR]
    python tools/figures_cli/phase_gallery.py one KIND NAME SOURCE OUT.svg     (one diagram, as the pool runs it)

The programs are those of `git ls-files "worlds/*.scene"`; the presets those of simulation.presets.ALL, a preset
built from a program of worlds/ taking that program's diagram; the renderings the .scene files of the showcase
folders. Each diagram is simulation.phase_diagram's, drawn from the run's nominal values. The SVGs go to
docs/assets/phase/<group>/, a rendering's also to phase.svg beside its films, and docs/assets/phase/index.html lists
them by tier and folder with the reason wherever the flow is not drawn. A diagram already made is not made again
unless --again names its outcome (drawn, path, timeout, failed, or all); the records are in logs/phase_gallery/.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import subprocess
import sys
import time
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

PHASE = ROOT / "docs" / "assets" / "phase"
RECORDS = ROOT / "logs" / "phase_gallery"
RENDERINGS = ROOT / "artifacts" / "films"
RUN_SECONDS = 40  # processor time of a run; a longer run is drawn up to there and labelled as capped
FREE_RUN_STEPS = 1000  # steps of a preset with no stop of its own
OUTCOMES = ("drawn", "path", "timeout", "failed")
LINE = "phase.svg: the directed phase diagram of the run (tools/figures_cli/phase_gallery.py)."


# ---- one diagram ------------------------------------------------------------------------------------------------


def _scene_of_program(path):
    """(scene, names, title, whether the run reached its stop) of a program."""
    from simulation.epistemic import phase_diagram
    from simulation.language.frontend import errors
    from simulation.language import pipeline
    from simulation.language.analysis import run as R

    text = path.read_text(encoding="utf-8")
    checked = pipeline.check(text, file=str(path), folder=path.parent)
    if checked.errors:
        raise ValueError(errors.format_report(checked.errors, checked.sources)[:600])
    if checked.form is None:
        raise ValueError(f"not lowered: {checked.lowering}")
    result = R.run(checked.form, scene_factory=lambda: phase_diagram.figure_scene(RUN_SECONDS))
    if not result.ok:
        raise ValueError(errors.format_report(result.errors, {str(path): tuple(text.split("\n"))})[:600])
    title = checked.form.header["title"].text if "title" in checked.form.header else path.stem
    return result.scene, result.names, title, result.stopped, checked.form


def _scene_of_preset(key):
    from mathematics.core.quantity import SECOND, Quantity
    from simulation.epistemic import phase_diagram
    from simulation import presets

    preset = next(p for p in presets.ALL if p.key == key)
    scene = phase_diagram.figure_scene(RUN_SECONDS)
    preset.build(scene)
    if scene.stop is not None:
        stopped = bool(scene.run())
    else:
        start = time.process_time()
        for _ in range(FREE_RUN_STEPS):
            scene.step()
            if time.process_time() - start > RUN_SECONDS:
                break
        stopped = True
    return scene, None, preset.name, stopped, None


def one(kind, name, source, out):
    """Draws one diagram and returns its record: the outcome, and the reasons where no flow is drawn."""
    from scene_tools import phase

    record = {"kind": kind, "name": name, "source": str(source)}
    try:
        if kind == "preset":
            scene, names, title, stopped, _ = _scene_of_preset(source)
        else:
            scene, names, title, stopped, _ = _scene_of_program(Path(source))
        cut = "" if stopped else f" (run drawn up to t = {scene.time.value:.4g} s, short of its stop)"
        found, drawing = phase.draw(scene, names, f"{name}: {title}{cut}", name)
        if drawing is None:
            return dict(record, outcome="failed", reason="nothing to draw: no moving body and no coordinate")
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        Path(out).write_text(drawing, encoding="utf-8")
        reasons = sorted({p["note"] for p in found if p["note"]})
        flows = sum(1 for p in found if p["field"])
        return dict(record, outcome="drawn" if flows else "path", reason="; ".join(reasons), panels=len(found),
                    flows=flows, cut=cut.strip(), title=title, svg=str(out))
    except Exception as failure:  # noqa: BLE001 - every failure is a row of the gallery
        where = traceback.extract_tb(failure.__traceback__)[-1]
        return dict(record, outcome="failed", reason=f"{type(failure).__name__}: {failure} "
                    f"[{Path(where.filename).name}:{where.lineno}]")


# ---- the whole gallery ------------------------------------------------------------------------------------------


def programs():
    listed = subprocess.run(["git", "ls-files", "worlds/*.scene"], cwd=ROOT, capture_output=True, text=True, check=True)
    return [ROOT / line for line in listed.stdout.split()]


def _tier_of(path):
    found = re.search(r"^tier (\d+[a-z]?)[ \t]*$", path.read_text(encoding="utf-8"), re.M)
    return found.group(1) if found else "none"


def jobs_of(renderings):
    """[(kind, group, name, source, svg, tier)], and {preset key: the program that draws it}."""
    from simulation import presets

    jobs, shared = [], {}
    listed = set(programs())
    for path in sorted(listed):
        group = str(path.parent.relative_to(ROOT))
        jobs.append(("program", group, path.stem, path, PHASE / group / f"{path.stem}.svg", _tier_of(path)))
    for preset in presets.ALL:
        if preset.program is not None and preset.program.resolve() in listed:
            shared[preset.key] = (preset, preset.program.resolve())
            continue
        jobs.append(("preset", "presets", preset.key, preset.key, PHASE / "presets" / f"{preset.key}.svg",
                     str(preset.tier)))
    for folder in sorted(p for p in renderings.glob("*") if p.is_dir() and p.name != "phase"):
        for k, path in enumerate(sorted(folder.glob("*.scene"))):
            name = f"{folder.name}__{path.stem}"
            jobs.append(("rendering", "renderings", name, path, PHASE / "renderings" / f"{name}.svg", _tier_of(path)))
    return jobs, shared


def _record_of(job):
    return RECORDS / f"{job[0]}__{job[1].replace('/', '_')}__{job[2]}.json"


def _run_job(job, limit):
    kind, group, name, source, svg, tier = job
    start = time.time()
    command = [sys.executable, str(Path(__file__).resolve()), "one", kind, name, str(source), str(svg)]
    try:
        done = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=limit)
        lines = [line for line in done.stdout.splitlines() if line.startswith("RECORD ")]
        record = json.loads(lines[-1][7:]) if lines else {
            "kind": kind, "name": name, "outcome": "failed",
            "reason": f"exit {done.returncode}: {done.stderr.strip()[-400:]}"}
    except subprocess.TimeoutExpired:
        record = {"kind": kind, "name": name, "outcome": "timeout", "reason": f"over {limit:g} s"}
    record.update(group=group, tier=tier, source=str(source), seconds=round(time.time() - start, 1))
    _record_of(job).write_text(json.dumps(record), encoding="utf-8")
    return record


def _tier_key(tier):
    found = re.match(r"(\d+)([a-z]?)", tier)
    return (int(found.group(1)), found.group(2)) if found else (99, tier)


def index(records):
    """docs/assets/phase/index.html: every diagram by tier and folder, the reason wherever the flow is not drawn."""
    counts = {kind: {o: 0 for o in OUTCOMES} for kind in ("program", "preset", "rendering")}
    groups = {}
    for r in records:
        counts[r["kind"]][r["outcome"]] += 1
        groups.setdefault((_tier_key(r["tier"]), r["tier"], r["group"]), []).append(r)
    rows = "".join(f"<tr><th>{kind}s</th>" + "".join(f"<td>{c[o]}</td>" for o in OUTCOMES) + "</tr>"
                   for kind, c in counts.items())
    parts = ['<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Phase diagrams</title><style>'
             "body{font:14px/1.45 system-ui,sans-serif;margin:24px;background:#fff;color:#1b1f24}"
             ".grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(360px,1fr));gap:14px}"
             "figure{margin:0;border:1px solid #d7dbe0;border-radius:6px;padding:8px}img{width:100%;height:240px;"
             "object-fit:contain}figcaption{word-break:break-word}small{color:#5a6470;display:block}"
             "td,th{border:1px solid #d7dbe0;padding:3px 10px;text-align:right}table{border-collapse:collapse}"
             "</style></head><body><h1>Directed phase diagrams</h1><p>Every program, preset and rendering, by tier "
             "and folder. A diagram shows the run's path, the flow of the equations, the fixed points and the "
             "separatrices; where no flow is drawn, the reason is under it.</p><table><tr><th></th><th>flow drawn"
             f"</th><th>path only</th><th>timed out</th><th>failed</th></tr>{rows}</table>"]
    for (_, tier, group), found in sorted(groups.items()):
        parts.append(f"<h2>Tier {html.escape(tier)}: {html.escape(group)}</h2><div class=\"grid\">")
        for r in sorted(found, key=lambda r: r["name"]):
            picture = ""
            if r.get("svg"):
                href = html.escape(str(Path(r["svg"]).relative_to(PHASE)))
                picture = f'<a href="{href}"><img loading="lazy" src="{href}" alt="{html.escape(r["name"])}"></a>'
            words = [html.escape(r["name"])]
            if r.get("cut"):
                words.append(f"<small>{html.escape(r['cut'])}</small>")
            if r.get("reason"):
                lead = {"drawn": "Some panels: ", "path": "Path only: ", "timeout": "Timed out: "}.get(r["outcome"],
                                                                                                     "Failed: ")
                words.append(f"<small>{lead}{html.escape(r['reason'][:300])}</small>")
            parts.append(f"<figure>{picture}<figcaption>{''.join(words)}</figcaption></figure>")
        parts.append("</div>")
    PHASE.mkdir(parents=True, exist_ok=True)
    (PHASE / "index.html").write_text("".join(parts) + "</body></html>\n", encoding="utf-8")
    return counts


def _beside_films(record):
    """A rendering's diagram as phase.svg in its folder (phase_NAME.svg for a second program), named in its README."""
    source = Path(record["source"])
    first = sorted(source.parent.glob("*.scene"))[0]
    name = "phase.svg" if source == first else f"phase_{source.stem}.svg"
    (source.parent / name).write_text(Path(record["svg"]).read_text(encoding="utf-8"), encoding="utf-8")
    readme = source.parent / "README.md"
    line = LINE.replace("phase.svg", name)
    text = readme.read_text(encoding="utf-8") if readme.exists() else ""
    if line not in text:
        readme.write_text(text.rstrip("\n") + ("\n\n" if text else "") + line + "\n", encoding="utf-8")


def main(argv):
    if argv[:1] == ["one"]:
        print("RECORD " + json.dumps(one(*argv[1:5])))
        return 0
    parser = argparse.ArgumentParser(description="Every program's directed phase diagram.")
    parser.add_argument("--jobs", type=int, default=6)
    parser.add_argument("--limit", type=float, default=120.0)
    parser.add_argument("--only", default="", help="names holding this text")
    parser.add_argument("--again", default="", help="outcomes to make again: drawn,path,timeout,failed or all")
    parser.add_argument("--renderings", type=Path, default=RENDERINGS)
    args = parser.parse_args(argv)
    again = set(OUTCOMES) if args.again == "all" else set(args.again.split(","))
    RECORDS.mkdir(parents=True, exist_ok=True)
    jobs, shared = jobs_of(args.renderings)
    todo = []
    for job in jobs:
        kept = _record_of(job)
        if (args.only in job[2] or args.only in job[1]) and (
            not kept.exists() or json.loads(kept.read_text())["outcome"] in again
        ):
            todo.append(job)
    print(f"{len(todo)} of {len(jobs)} diagrams to make; {len(shared)} presets take their program's", flush=True)
    start = time.time()
    with ThreadPoolExecutor(min(args.jobs, 6)) as pool:
        futures = [pool.submit(_run_job, job, args.limit) for job in todo]
        for n, future in enumerate(as_completed(futures), 1):
            r = future.result()
            print(f"{n}/{len(todo)} {r['outcome']:7s} {r['seconds']:6.1f} s {r['kind']} {r['name']}: "
                  f"{r.get('reason', '')[:160]!r}", flush=True)
    records = [json.loads(_record_of(job).read_text()) for job in jobs if _record_of(job).exists()]
    by_source = {r["source"]: r for r in records if r["kind"] == "program"}
    for key, (preset, path) in shared.items():  # a preset of a program is its program's row
        if str(path) in by_source:
            row = dict(by_source[str(path)], kind="preset", group="presets", name=key, tier=str(preset.tier))
            records.append(row)
    for record in records:
        if record["kind"] == "rendering" and record.get("svg"):
            _beside_films(record)
    counts = index(records)
    print(f"DONE in {time.time() - start:.0f} s: {counts}; {PHASE / 'index.html'}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
