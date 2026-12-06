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
from simulation.language import answers as A
from simulation.language import errors, pipeline, toolchain
from simulation.language import run as R


class Outcome:
    """A run's outcome: status, the text of an error (empty when it ran), the run, the form, the answers, the sources."""

    def __init__(self, status, text="", result=None, form=None, answered=None, sources=None):
        self.status, self.text = status, text
        self.result, self.form, self.answered, self.sources = result, form, answered, sources or {}


def run(argv) -> int:
    parser = argparse.ArgumentParser(prog="world.py run", description="Run a program to its stop.")
    parser.add_argument("file", metavar="FILE")
    parser.add_argument("--json", metavar="OUT")
    parser.add_argument("--strict", action="store_true", help="refuse a .world built by another engine")
    args = parser.parse_intermixed_args(argv)
    path = Path(args.file)
    if not path.exists():
        print(f"run: {args.file}: no such file.", file=sys.stderr)
        return 2
    if path.suffix == ".world":
        refusal = artifact_refusal(path, args.strict)
        if refusal[0] is not None:
            return refusal[0]
        outcome = execute_artifact(refusal[1])
        name = Path(outcome.form.source.path).name
    else:
        outcome = execute(path.read_text(encoding="utf-8"), file=args.file, folder=path.parent)
        name = path.name
    if outcome.text:
        print(outcome.text)
        return outcome.status
    lines = show.run_lines(name, outcome.result, outcome.form, outcome.answered, outcome.sources)
    lines += kept_lines(outcome, path)
    lines += forced_lines(outcome, path)
    print("\n".join(lines))
    if args.json:
        record = {"program": name, "stop": outcome.result.stop, "status": outcome.status, "lines": lines}
        Path(args.json).write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return outcome.status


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

    from simulation import data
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
    from simulation.language import principles, regime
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

