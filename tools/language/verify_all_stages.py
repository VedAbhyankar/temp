"""End-to-end verification harness across all `.scene` compiler, analysis, phase, and film stages.

Exercises every standalone `.scene` program in `worlds/` through:
  1. lex -> parse -> link -> check -> lower (`pipeline.check`)
  2. straight-line C99/WASM interval emission readiness (`emit.emit_form`)
  3. reference execution (`run.run` + `answers.answer_questions`) with optional step/time budget
  4. symbolic principles & regime placement (`principles` / `regime`)
  5. directed `(q, p)` phase-space portrait generation (`phase_diagram` + `phase.draw`)
  6. film rendering smoke verification (`scene_tools.render`) on `worlds/films/*.scene`

Usage:
    python3 tools/language/verify_all_stages.py --limit 30 --out logs/stage_audit.json
    python3 tools/language/verify_all_stages.py --run --phase --films --out logs/stage_audit.json
    python3 tools/language/verify_all_stages.py --check   # fast CI gate over curated stage matrix
"""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys
import tempfile
import time
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

from simulation.epistemic import phase_diagram
from simulation.language import pipeline
from simulation.language.analysis import answers as language_answers
from simulation.language.analysis import principles as language_principles
from simulation.language.analysis import run as language_run
from simulation.language.codegen import emit as language_emit
from simulation.language.lowering import action as language_action
from scene_tools import phase as phase_tool

WORLDS_DIR = ROOT / "worlds"

CI_CURATED_WORLDS = (
    "worlds/tier0/BALL_DROP.scene",
    "worlds/tier1/PROJECTILE_45.scene",
    "worlds/general/ROD_PENDULUM.scene",
    "worlds/general/DAMPED_OSCILLATOR.scene",
    "worlds/book/MOON_MONTH.scene",
    "worlds/general/LANE_EMDEN_N3.scene",
    "worlds/general/HARMONIC_WELL_LEVELS.scene",
    "worlds/library/ROD_PENDULUM_IDEAL.scene",
)


def _discover_worlds(category: str | None = None, limit: int | None = None) -> list[Path]:
    paths = [
        p
        for p in sorted(WORLDS_DIR.rglob("*.scene"))
        if p.relative_to(WORLDS_DIR).parts[0] != "parts"
    ]
    if category:
        paths = [p for p in paths if p.relative_to(WORLDS_DIR).parts[0] == category]
    if limit is not None:
        paths = paths[: max(0, int(limit))]
    return paths


def verify_one(
    path: Path,
    *,
    do_run: bool = False,
    do_phase: bool = False,
    do_principles: bool = False,
    run_budget_s: float = 8.0,
) -> dict[str, Any]:
    """Run all requested stages on one `.scene` file and return a structured audit record."""
    path = Path(path).resolve()
    rel = path.relative_to(ROOT).as_posix()
    category = path.relative_to(WORLDS_DIR).parts[0]
    text = path.read_text(encoding="utf-8")
    t0 = time.perf_counter()

    rec: dict[str, Any] = {
        "path": rel,
        "category": category,
        "compile_ok": False,
        "emittable": False,
        "emit_method": None,
        "emit_reason": "",
        "run_ok": None,
        "steps": 0,
        "stopped": None,
        "answer_count": 0,
        "answer_errors": 0,
        "principles_ok": None,
        "phase_ok": None,
        "phase_panels": 0,
        "phase_flows": 0,
        "error": "",
    }

    checked = pipeline.check(text, file=str(path), folder=path.parent)
    if checked.errors or checked.form is None:
        rec["error"] = (
            f"{checked.errors[0].code}: {checked.errors[0].message}"
            if checked.errors
            else (checked.lowering or "not lowered")
        )
        rec["wall_s"] = round(time.perf_counter() - t0, 4)
        return rec

    rec["compile_ok"] = True
    form = checked.form
    try:
        made = language_emit.emit_form(form, path.stem)
        rec["emittable"] = True
        rec["emit_method"] = made.method
    except language_emit.NotEmitted as waiting:
        rec["emit_reason"] = str(waiting)

    ran = None
    if do_run or do_phase or do_principles:
        try:
            ran = language_run.run(
                form,
                scene_factory=lambda: phase_diagram.figure_scene(run_budget_s),
            )
            rec["run_ok"] = bool(ran.ok)
            rec["stopped"] = bool(ran.stopped)
            rec["steps"] = int(getattr(ran.scene, "_steps", 0))
            if not ran.ok:
                rec["error"] = f"{ran.errors[0].code}: {ran.errors[0].message}" if ran.errors else "run failed"
            else:
                answered = language_answers.answer_questions(ran, form)
                rec["answer_count"] = len(answered)
                rec["answer_errors"] = sum(1 for a in answered if a.error is not None)
        except Exception as exc:  # noqa: BLE001
            rec["run_ok"] = False
            rec["error"] = f"{type(exc).__name__}: {exc}"

    if do_principles and ran is not None and ran.ok:
        try:
            _, world = language_action.through(form)
            if isinstance(world, str):
                world = language_principles._rows_world(form)
            if world is not None:
                sections = language_principles.report(world, ran.scene, ran.names)
                rec["principles_ok"] = bool(sections)
            else:
                rec["principles_ok"] = False
        except Exception as exc:  # noqa: BLE001
            rec["principles_ok"] = False
            rec["error"] = rec["error"] or f"principles: {type(exc).__name__}: {exc}"

    if do_phase and ran is not None and ran.ok:
        try:
            title = form.header["title"].text if "title" in form.header else path.stem
            panels, svg = phase_tool.draw(ran.scene, ran.names, f"{path.stem}: {title}", path.stem)
            rec["phase_ok"] = svg is not None
            rec["phase_panels"] = len(panels)
            rec["phase_flows"] = sum(1 for p in panels if p.get("field"))
        except Exception as exc:  # noqa: BLE001
            rec["phase_ok"] = False
            rec["error"] = rec["error"] or f"phase: {type(exc).__name__}: {exc}"

    rec["wall_s"] = round(time.perf_counter() - t0, 4)
    return rec


def smoke_verify_films(film_paths: list[Path] | None = None) -> list[dict[str, Any]]:
    """Render short 1-second 320x180 @ 10fps smoke tests for `worlds/films/*.scene`."""
    from scene_tools import render as render_tool

    targets = film_paths if film_paths is not None else sorted((WORLDS_DIR / "films").glob("*.scene"))
    results: list[dict[str, Any]] = []
    with tempfile.TemporaryDirectory(prefix="physics_film_smoke_") as tmp:
        for path in targets:
            out_dir = Path(tmp) / path.stem
            t0 = time.perf_counter()
            row: dict[str, Any] = {"path": path.relative_to(ROOT).as_posix(), "ok": False, "mp4_bytes": 0, "error": ""}
            try:
                rc = render_tool.run([str(path), "--out", str(out_dir), "--seconds", "1.0", "--fps", "10", "--size", "320x180"])
                mp4 = out_dir / "film.mp4"
                row["ok"] = rc == 0 and mp4.exists() and mp4.stat().st_size > 0
                row["mp4_bytes"] = mp4.stat().st_size if mp4.exists() else 0
                if not row["ok"]:
                    row["error"] = f"render exited {rc}"
            except Exception as exc:  # noqa: BLE001
                row["error"] = f"{type(exc).__name__}: {exc}"
            row["wall_s"] = round(time.perf_counter() - t0, 3)
            results.append(row)
    return results


def summarize(records: list[dict[str, Any]], films: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    emit_reasons = Counter(r["emit_reason"][:80] for r in records if r["compile_ok"] and not r["emittable"])
    summary: dict[str, Any] = {
        "total": len(records),
        "compile_ok": sum(1 for r in records if r["compile_ok"]),
        "compile_fail": sum(1 for r in records if not r["compile_ok"]),
        "emittable": sum(1 for r in records if r["emittable"]),
        "run_checked": sum(1 for r in records if r["run_ok"] is not None),
        "run_ok": sum(1 for r in records if r["run_ok"] is True),
        "run_fail": sum(1 for r in records if r["run_ok"] is False),
        "principles_ok": sum(1 for r in records if r["principles_ok"] is True),
        "phase_checked": sum(1 for r in records if r["phase_ok"] is not None),
        "phase_ok": sum(1 for r in records if r["phase_ok"] is True),
        "phase_with_flow": sum(1 for r in records if r["phase_flows"] > 0),
        "top_emit_blockers": emit_reasons.most_common(10),
        "failures": [r for r in records if (not r["compile_ok"]) or (r["run_ok"] is False)],
    }
    if films is not None:
        summary["films"] = films
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify all stages of .scene programs across worlds/.")
    parser.add_argument("--category", default=None, help="Filter worlds/ subdirectory.")
    parser.add_argument("--limit", type=int, default=None, help="Cap number of worlds checked.")
    parser.add_argument("--run", action="store_true", help="Execute every world on reference backend.")
    parser.add_argument("--principles", action="store_true", help="Verify symbolic principles report.")
    parser.add_argument("--phase", action="store_true", help="Verify directed phase-space SVG generation.")
    parser.add_argument("--films", action="store_true", help="Smoke-render worlds/films/*.scene to MP4.")
    parser.add_argument("--budget", type=float, default=6.0, help="CPU seconds cap per run (default 6.0).")
    parser.add_argument("--out", default=None, help="Write JSON audit report to PATH.")
    parser.add_argument("--check", action="store_true", help="Curated CI gate over representative worlds.")
    args = parser.parse_args(argv)

    if args.check:
        paths = [ROOT / rel for rel in CI_CURATED_WORLDS if (ROOT / rel).exists()]
        records = [
            verify_one(p, do_run=True, do_phase=True, do_principles=True, run_budget_s=args.budget)
            for p in paths
        ]
        summary = summarize(records)
        print(json.dumps(summary, indent=2))
        return 0 if summary["compile_fail"] == 0 and summary["run_fail"] == 0 else 1

    paths = _discover_worlds(category=args.category, limit=args.limit)
    records = [
        verify_one(
            p,
            do_run=args.run,
            do_phase=args.phase,
            do_principles=args.principles,
            run_budget_s=args.budget,
        )
        for p in paths
    ]
    films = smoke_verify_films() if args.films else None
    summary = summarize(records, films=films)
    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps({"summary": summary, "records": records}, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    film_bad = any(not f["ok"] for f in (films or ()))
    return 0 if summary["compile_fail"] == 0 and summary["run_fail"] == 0 and not film_bad else 1


if __name__ == "__main__":
    sys.exit(main())
