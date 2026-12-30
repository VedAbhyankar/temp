"""`run FILE` runs a program (or a built FILE.world) to its stop and prints the watches and the answers as tables.

Exit status: 0 done; 1 the program has an error or a question the run cannot answer (E802); 2 the compiler failed or
the command line is wrong. `--json OUT` also writes the lines to OUT. A .world built by another engine is a warning,
and with `--strict` a refusal.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from scene_tools import show
from simulation.language.analysis import answers as A
from simulation.language.frontend import errors
from simulation.language import pipeline
from simulation.language.lowering import toolchain
from simulation.language.analysis import run as R


class Outcome:
    """A run's outcome: status, the text of an error (empty when it ran), the run, the form, the answers, the sources."""

    def __init__(self, status, text="", result=None, form=None, answered=None, sources=None):
        self.status, self.text = status, text
        self.result, self.form, self.answered, self.sources = result, form, answered, sources or {}


def run(argv) -> int:
    parser = argparse.ArgumentParser(prog="world.py run", description="Run a program to its stop and write the unified verbose bundle.")
    parser.add_argument("file", metavar="FILE")
    parser.add_argument("--json", metavar="OUT")
    parser.add_argument("--out", metavar="DIR", default=None, help="Unified bundle directory (default: artifacts/runs/<stem>/)")
    parser.add_argument("--quiet", action="store_true", help="Skip 01..07 stage files (still writes solution, phase.svg, video_input.json)")
    parser.add_argument("--no-video", action="store_true", help="Skip MP4 rendering (default for world.py run)")
    parser.add_argument("--no-bundle", action="store_true", help="Skip writing the unified output bundle")
    parser.add_argument("--strict", action="store_true", help="refuse a .world built by another engine")
    parser.add_argument("--backend", choices=("reference", "emitted-py"), default="reference",
                        help="the engine that steps the world: the reference engine, or the emit stage's code")
    args = parser.parse_intermixed_args(argv)
    path = Path(args.file)
    if not path.exists():
        print(f"run: {args.file}: no such file.", file=sys.stderr)
        return 2
    if args.backend != "reference":
        return run_emitted(path, args.backend)
    source_text = None
    if path.suffix == ".world":
        refusal = artifact_refusal(path, args.strict)
        if refusal[0] is not None:
            return refusal[0]
        outcome = execute_artifact(refusal[1])
        name = Path(outcome.form.source.path).name
    else:
        source_text = path.read_text(encoding="utf-8")
        outcome = execute(source_text, file=args.file, folder=path.parent)
        name = path.name
    manifest = None
    if source_text is not None and not args.no_bundle:
        from simulation.api.exec_bundle import solve_and_bundle

        out_dir = Path(args.out) if args.out else (Path("artifacts") / "runs" / path.stem)
        manifest = solve_and_bundle(
            source_text,
            out_dir,
            file=str(path),
            folder=path.parent,
            video=False,
            verbose=not args.quiet,
        )
    if outcome.text:
        print(outcome.text)
        if manifest is not None:
            print(f"bundle          {manifest['out_dir']} (phase.svg fault diagram saved)")
        return outcome.status
    lines = show.run_lines(name, outcome.result, outcome.form, outcome.answered, outcome.sources)
    lines += kept_lines(outcome, path)
    lines += forced_lines(outcome, path)
    if manifest is not None:
        lines += [
            "",
            f"bundle          {manifest['out_dir']}",
            f"phase.svg       {manifest['artifacts']['phase_svg']} ({manifest['phase_panels']} panels)",
            f"08_solution     {manifest['artifacts']['08_solution_json']}",
            f"video_input     {manifest['artifacts']['video_input_json']} ({manifest['trajectory_rows']} frames)",
        ]
    print("\n".join(lines))
    if args.json:
        record = {"program": name, "stop": outcome.result.stop, "status": outcome.status, "lines": lines}
        if manifest is not None:
            record["bundle_dir"] = manifest["out_dir"]
            record["artifacts"] = manifest["artifacts"]
        Path(args.json).write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return outcome.status


def run_emitted(path: Path, backend: str) -> int:
    """`run --backend emitted-py`: the world's emitted step run to its stop; each number an enclosure."""
    import time
    from simulation.language.codegen import emit, emit_targets
    text = path.read_text(encoding="utf-8")
    checked = pipeline.check(text, file=str(path), folder=path.parent)
    if checked.errors or checked.form is None:
        return execute(text, file=str(path), folder=path.parent).status or 1
    try:
        made = emit.emit_form(checked.form, path.stem)
    except emit.NotEmitted as waiting:
        print(f"run: {path}: not emitted: {waiting}.", file=sys.stderr)
        return 2
    start = time.perf_counter()
    done = emit_targets.run(made, backend)
    wall = time.perf_counter() - start
    last, seen = done.states[-1], done.seen[-1]
    stop = f"stop when {done.stopped}" if done.stopped else f"stop at {last[-2]:.10g} s"
    lines = show.keys([("program", path.name), ("stop", stop), ("backend", f"{backend}, {made.method}, "
                                                                          f"{len(done.states) - 1} steps, {wall:.3f} s")])
    rows = [(label, "never", "", "") if w is None else (label, f"{0.5 * (w[0] + w[1]):.10g} s", f"{w[0]:.10g}",
                                                        f"{w[1]:.10g}") for label, w in done.windows.items()]
    if rows:
        lines += [""] + show.columns(("watch", "t", "low", "high"), rows)
    frames = frame_rows(done)
    if frames:
        lines += [""] + show.columns(("frame", "lyapunov /s", "verdict"), frames)
    if seen is not None:
        lines += [""] + show.columns(("at the stop", "low", "high"), [
            (name, f"{seen[2 * i]:.12g}", f"{seen[2 * i + 1]:.12g}") for i, name in enumerate(made.observables)])
    print("\n".join(lines))
    return 0


def frame_rows(done):
    """Lohner's frame of each group of coordinates (decision E9): the largest Lyapunov exponent measured while the
    frame held, and whether the enclosure stayed narrow."""
    rows = []
    for names, rate, lost in done.lyapunov():
        if lost is None:
            verdict = "held to the stop: a narrow enclosure"
        else:
            double = f"; a width doubles in {0.6931471805599453 / rate:.3g} s" if rate > 0.0 else ""
            verdict = (f"lost at {lost:.4g} s{double}: chaotic, no narrow enclosure past it (the plain box from "
                       "then on)")
        rows.append((" ".join(names), f"{rate:.3g}", verdict))
    return rows


def kept_lines(outcome, path):
    """The verdicts of a preset's kept evidence (simulation.presets.evidence_kept, M14): a program with no `evidence`
    line and no `no_evidence` reason, whose preset keeps a Python function by the program's key (its file's stem),
    gets that function's rows on the run's scene, as the preset gives them (decision A8.6)."""
    if outcome.form is None or outcome.result is None or path.suffix == ".world":
        return []
    text = path.read_text(encoding="utf-8")
    if any(line.startswith("evidence ") or line.lstrip().startswith("no_evidence ") for line in text.split("\n")):
        return []
    from types import SimpleNamespace

    from simulation.epistemic import data
    from simulation.presets import evidence_kept

    try:
        kept = evidence_kept.found_by(path.stem)
    except KeyError:
        return []
    if kept is None:
        return []
    rows = []
    for entry in kept(outcome.result.scene):
        comparison = data.compare(*entry[:3], entry[3] if len(entry) > 3 else None)
        rows.append(show._evidence_row(entry[0], SimpleNamespace(value=comparison)))
    if not rows:
        return []
    heading = ("kept verdict", "prediction", "record", "σ", "sep/σ", "model", "combined", "evidence")
    return [""] + show.columns(heading, rows)


def forced_lines(outcome, path):
    """A4, god mode: a forced theory's stretches outside its domain and the error accepted there (regime)."""
    from simulation.language.analysis import principles, regime
    if outcome.form is None or outcome.result is None or path.suffix == ".world":
        return []
    world = principles.world_of(path.read_text(encoding="utf-8"), path)
    return regime.out_of_domain(outcome.form, world, outcome.result.scene)


def artifact_refusal(path: Path, strict: bool):
    """(status,) where the .world is refused, or (None, artifact)."""
    try:
        artifact = toolchain.read_artifact(path.read_text(encoding="utf-8"))
    except toolchain.ToolchainError as refusal:
        print(f"run: {path}: {refusal}.", file=sys.stderr)
        return (2,)
    differences = toolchain.stamp_matches(artifact)
    if differences:
        word = "refused" if strict else "warning"
        print(f"run: {path}: {word}: other engine: " + "; ".join(differences) + ".", file=sys.stderr)
        if strict:
            return (2,)
    return (None, artifact)


def execute_artifact(artifact) -> Outcome:
    """A .world run to its stop, answered from the records it carries."""
    form = artifact.form
    sources = {form.source.path: ()}
    result = R.run(form)
    if not result.ok:
        status = 2 if any(error.code == "E901" for error in result.errors) else 1
        return Outcome(status, errors.format_report(result.errors, sources), form=form, sources=sources)
    answered = A.answer_questions(result, form, artifact.records)
    return Outcome(1 if any(a.error is not None for a in answered) else 0, "", result, form, answered, sources)


def execute(text: str, *, file: str, folder=None) -> Outcome:
    """A program's text checked, lowered, run to its stop and answered."""
    checked = pipeline.check(text, file=file, folder=folder)
    sources = {file: tuple(text.split("\n"))}
    if checked.compiler_failed:
        return Outcome(2, errors.format_report(checked.errors, checked.sources), sources=sources)
    if checked.errors:
        return Outcome(1, "\n".join(show.error_lines(checked.errors, checked.sources, file)), sources=sources)
    if checked.form is None:
        return Outcome(2, f"run: {file}: {checked.lowering}.", sources=sources)
    result = R.run(checked.form)
    if not result.ok:
        status = 2 if any(error.code == "E901" for error in result.errors) else 1
        return Outcome(status, errors.format_report(result.errors, sources), sources=sources)
    answered = A.answer_questions(result, checked.form)
    return Outcome(1 if any(a.error is not None for a in answered) else 0, "", result, checked.form, answered, sources)

