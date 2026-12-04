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
    """A run's outcome: status, the text of an error (empty when it ran), the run, the form, the answers, the sources,
    and a sweep's rows (key, answers, errors)."""

    def __init__(self, status, text="", result=None, form=None, answered=None, sources=None, family=None):
        self.status, self.text = status, text
        self.result, self.form, self.answered, self.sources = result, form, answered, sources or {}
        self.family = family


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
    if outcome.family is not None:
        print("\n".join(show.family_lines(outcome.family, outcome.sources)))
        return outcome.status
    lines = show.run_lines(name, outcome.result, outcome.form, outcome.answered, outcome.sources)
    print("\n".join(lines))
    if args.json:
        record = {"program": name, "stop": outcome.result.stop, "status": outcome.status, "lines": lines}
        Path(args.json).write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return outcome.status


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
    if checked.family:
        return family_outcome(checked.family, sources)
    if checked.form is None:
        return Outcome(2, f"run: {file}: {checked.lowering}.", sources=sources)
    result = R.run(checked.form)
    if not result.ok:
        status = 2 if any(error.code == "E901" for error in result.errors) else 1
        return Outcome(status, errors.format_report(result.errors, sources), sources=sources)
    answered = A.answer_questions(result, checked.form)
    return Outcome(1 if any(a.error is not None for a in answered) else 0, "", result, checked.form, answered, sources)


def family_outcome(family, sources) -> Outcome:
    rows, status = [], 0
    for key, form in family:
        result = R.run(form)
        if not result.ok:
            status = 1
            rows.append((key, None, [errors.format_error(error, sources) for error in result.errors]))
            continue
        answered = A.answer_questions(result, form)
        status = status or int(any(answer.error is not None for answer in answered))
        rows.append((key, answered, []))
    return Outcome(status, "", sources=sources, family=rows)
