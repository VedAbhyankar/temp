"""`run FILE` (T8): checks, lowers and runs a program to its stop (W5), then prints each watch's window and each answer of
W6 to W9 with its range and its label, proven or estimated, and each E802 with its span. A program that holds an error is
printed as `check` prints it, exit 1; a program the compiler cannot lower yet (a sweep, W1) gives its reason, exit 2.

`run FILE.world` runs a linked artifact (the toolchain's last step) with no source file and no worlds/ tree: the same
lines, the same exit status. The artifact's engine stamp is compared with the running engine's: a difference is a warning
on the standard error, and with `--strict` a refusal (exit 2). `--json OUT` writes the printed lines to OUT as JSON.

The helpers `execute` and `answer_lines` are shared with `ask` (ask.py): one run of a program's text, its answers printed
the same way. Standard library and simulation/language only.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from mathematics.vector import Vector
from simulation import data
from simulation.language import answers as A
from simulation.language import errors, numbers
from simulation.language import pipeline, toolchain
from simulation.language import run as R


def run(argv) -> int:
    parser = argparse.ArgumentParser(prog="world.py run", description="Check, run to the stop, and answer (T8).")
    parser.add_argument("file", metavar="FILE")
    parser.add_argument("--json", metavar="OUT", help="also write the printed answers to OUT as JSON")
    parser.add_argument("--strict", action="store_true", help="refuse an artifact built by another engine")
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
        print(family_table(outcome.family, outcome.sources))
        return outcome.status
    lines = [f"{name}: run to {outcome.result.stop}."] + watch_lines(outcome.result, outcome.form) \
        + answer_lines(outcome.answered, outcome.sources)
    print("\n".join(lines))
    if args.json:
        record = {"program": name, "stop": outcome.result.stop, "status": outcome.status, "lines": lines[1:]}
        Path(args.json).write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return outcome.status


def artifact_refusal(path: Path, strict: bool):
    """The artifact at `path` read and its stamp compared with the running engine's: (status,) where it is refused, or
    (None, artifact) where it runs (a difference is warned of on the standard error)."""
    try:
        artifact = toolchain.read_artifact(path.read_text(encoding="utf-8"))
    except toolchain.ToolchainError as refusal:
        print(f"run: {path}: {refusal}.", file=sys.stderr)
        return (2,)
    differences = toolchain.stamp_matches(artifact)
    if differences:
        word = "refused" if strict else "warning"
        print(f"run: {path}: {word}: built by another engine: " + "; ".join(differences) + ".", file=sys.stderr)
        if strict:
            return (2,)
    return (None, artifact)


def execute_artifact(artifact) -> "Outcome":
    """One run of a linked artifact: its form on a fresh Scene, run to the stop, answered from the records it carries
    (the datasets are not read)."""
    form = artifact.form
    sources = {form.source.path: ()}
    result = R.run(form)
    if not result.ok:
        status = 2 if any(error.code == "E901" for error in result.errors) else 1
        return Outcome(status, errors.format_report(result.errors, sources), form=form, sources=sources)
    answered = A.answer_questions(result, form, artifact.records)
    status = 1 if any(a.error is not None for a in answered) else 0
    return Outcome(status, "", result, form, answered, sources)


class Outcome:
    """A run's outcome: its status (0 done, 1 an error of the person's, 2 the compiler's), the text of its error or
    reason (`text`, empty when it ran), and on a run: the run, the form, the answers (W6 to W9) and the sources."""

    def __init__(self, status, text="", result=None, form=None, answered=None, sources=None, family=None):
        self.status, self.text = status, text
        self.result, self.form, self.answered, self.sources = result, form, answered, sources or {}
        self.family = family  # a program with sweeps: one (key, run, answers, errors) a member (W1), else None


def execute(text: str, *, file: str, folder=None) -> Outcome:
    """One run of a program's text: its checks, its lowering, the run to its stop, and its answers (W6 to W9)."""
    checked = pipeline.check(text, file=file, folder=folder)
    sources = {file: tuple(text.split("\n"))}
    if checked.compiler_failed:
        return Outcome(2, errors.format_report(checked.errors, checked.sources), sources=sources)
    if checked.errors:
        report = errors.format_report(checked.errors, checked.sources) + "\n" + pipeline.summary_text(checked)
        return Outcome(1, report, sources=sources)
    if checked.family:
        return family_outcome(checked.family, file, sources)
    if checked.form is None:
        return Outcome(2, f"run: {file}: {checked.lowering}.", sources=sources)
    result = R.run(checked.form)
    if not result.ok:
        status = 2 if any(error.code == "E901" for error in result.errors) else 1
        return Outcome(status, errors.format_report(result.errors, sources), sources=sources)
    answered = A.answer_questions(result, checked.form)
    status = 1 if any(a.error is not None for a in answered) else 0
    return Outcome(status, "", result, checked.form, answered, sources)


def family_outcome(family, file: str, sources) -> Outcome:
    """Each member of a family run to its stop and answered (W1): one row a member, its answers in order, and the errors of
    the members that do not run. The status is 1 where a member holds an error of the person's, else 0."""
    rows, status = [], 0
    for key, form in family:
        result = R.run(form)
        if not result.ok:
            status = 1
            rows.append((key, None, [errors.format_error(error, sources) for error in result.errors]))
            continue
        answered = A.answer_questions(result, form)
        if any(answer.error is not None for answer in answered):
            status = 1
        rows.append((key, answered, []))
    return Outcome(status, "", sources=sources, family=rows)


def family_table(rows, sources) -> str:
    """The table of a family's answers (W1): a row a member, a column a named answer, each cell its value with its
    range and its label, or E802 where the run cannot answer it; the errors and the E802 blocks follow the table."""
    answers = next((answered for _key, answered, _errs in rows if answered), [])
    names = [answer.name or f"answer {index}" for index, answer in enumerate(answers, start=1)]
    table = [["member"] + names]
    notes = []
    for key, answered, run_errors in rows:
        if answered is None:
            table.append([key] + ["error"] * len(names))
            notes.extend(run_errors)
            continue
        cells = [key]
        for answer in answered:
            if answer.error is not None:
                cells.append("E802")
                notes.append(errors.format_error(answer.error, sources))
            elif isinstance(answer.value, data.Comparison):
                cells.append(answer.label)
            else:
                cells.append(f"{value_text(answer.value)}, {answer.label}")
        table.append(cells)
    widths = [max(len(row[column]) for row in table) for column in range(len(table[0]))]
    lines = ["  ".join(cell.ljust(width) for cell, width in zip(row, widths)).rstrip() for row in table]
    return "\n".join(lines + notes)


def watch_lines(result, form) -> list:
    """Each watch's firings (W6), one line a firing (T8); a watch that never fires has one line saying so."""
    lines = []
    for watch in form.watches:
        lines.extend("  " + line for line in watch_line(result, watch.label))
    return lines


def watch_line(result, label: str) -> list:
    """A watch's windows: for each firing, the stretch of time the event surely lies in (W6), or one line where it
    never fires. A watch that fires once is named plainly; one that fires again numbers each firing (`label[2]`)."""
    first = A.answer(result, A.Window(A.Event(label)))
    if first.error is not None:
        return [f"{label} never fires in this run."]
    answers = [first]
    while True:
        more = A.answer(result, A.Window(A.Event(label, len(answers) + 1)))
        if more.error is not None:
            break
        answers.append(more)
    lines = []
    for number, answer in enumerate(answers, start=1):
        name = label if len(answers) == 1 else f"{label}[{number}]"
        how = "proven" if answer.label == "proven" else "estimated"
        lines.append(f"{name} fires at {quantity_text(answer.value)}, {how}.")
    return lines


def answer_lines(answered, sources) -> list:
    """Each answer as a line: its label or its number, its value with the range, its label; each E802 at its span.
    An evidence (W9) is a block of lines (evidence_lines)."""
    lines = []
    for index, answer in enumerate(answered, start=1):
        name = answer.name or f"answer {index}"
        if answer.error is not None:
            lines.append("  " + errors.format_error(answer.error, sources).replace("\n", "\n  "))
            continue
        if isinstance(answer.value, data.Comparison):
            lines.extend(evidence_lines(answer))
            continue
        lines.append(f"  {name} = {value_text(answer.value)}, {answer.label}"
                     + (f" ({answer.variant})" if answer.variant else "") + ".")
    return lines


def evidence_lines(answer) -> list:
    """An evidence (W9) as lines: the theory and its verdict, the prediction with its range, the record with its
    standard uncertainty and its source, then the separation in standard uncertainties (or, with no sigma, the gap),
    and the model error the program gives, combined with the sigma in quadrature (item 72)."""
    comparison = answer.value
    measurement = comparison.measurement
    lines = [f'  evidence "{comparison.theory}": {comparison.verdict}, {answer.label}.',
             f"    prediction {quantity_text(comparison.prediction)}."]
    sigma = getattr(measurement, "sigma", None)
    record = f"    record {measurement.label}: {quantity_text(measurement.value)}"
    if sigma is None:
        lines.append(record + ", printed with no uncertainty (no sigma).")
    else:
        lines.append(f"    record {measurement.label}: {_measured_text(measurement.value, sigma)}"
                     " (one standard uncertainty).")
    lines.append(f"    source: {measurement.source.citation}, {measurement.source.where}.")
    if comparison.separation is None:
        gap = comparison.prediction - measurement.value
        lines.append(f"    prediction minus record: {quantity_text(gap)}. With no sigma the verdict is undecided"
                     " (A0.40).")
    else:
        lines.append(f"    separation {comparison.separation:.4g} standard uncertainties"
                     f" (at least {comparison.least:.4g}).")
    if comparison.model_error is not None:
        lines.append(f"    model error {_estimate_text(comparison.model_error.size, 2)}"
                     f" ({comparison.model_error.basis}); combined with the sigma: "
                     f"{_estimate_text(comparison.combined, 2)}.")
    return lines


def _unit_of(q) -> str:
    unit = numbers.coherent_unit(q.dimension, angle=getattr(q, "angle", 0))
    return "" if unit in ("", "1") else f" {unit}"


def _estimate_text(q, digits: int) -> str:
    """An estimate (a model error, a combination with one): its value to `digits` significant figures and its unit,
    never "exactly": the size is a labelled estimate, and the figures past its digits mean nothing."""
    return f"{float(f'{q.value:.{digits}g}')!r}{_unit_of(q)}"


def _measured_text(value, sigma) -> str:
    """A measured value as `value +- sigma`: the sigma to two significant figures, the value to the sigma's last
    figure (the least count it supports)."""
    s = float(f"{sigma.value:.2g}")
    if s == 0.0:
        return f"{_estimate_text(value, 6)} +- {_estimate_text(sigma, 2)}"
    from math import floor, log10
    place = 1 - int(floor(log10(s)))
    v = round(value.value, place)
    text = f"{v:.{max(place, 0)}f}"
    return f"{text}{_unit_of(value)} +- {s:.{max(place, 0)}f}{_unit_of(sigma)}"


def value_text(value) -> str:
    """A value of an answer: a quantity with its range, a list of them, or a verdict of compare and evidence."""
    if isinstance(value, A.Agreement):
        return f"{value.verdict} (gap {value.gap!r})"
    if hasattr(value, "verdict") and hasattr(value, "separation"):
        return f"{value.verdict} ({value.separation!r} standard uncertainties)"
    if isinstance(value, Vector):  # a vector reading: each component's range, in the axes' order
        return "(" + ", ".join(quantity_text(component) for component in value) + ")"
    if isinstance(value, (list, tuple)):
        return "[" + ", ".join(value_text(item) for item in value) + "]"
    return quantity_text(value)


def quantity_text(q) -> str:
    """A quantity as K3 and K4 write a range: its value, its unit, its ends (`2.019 s (2.018 to 2.02)`)."""
    lower, upper = q.value - q.radius, q.value + q.radius
    unit = numbers.coherent_unit(q.dimension, angle=getattr(q, "angle", 0))
    text = numbers.print_range(lower, q.value, upper)
    if " (" in text:
        number, ends = text.split(" (", 1)
        text = f"{number} {unit} ({ends}" if unit not in ("", "1") else f"{number} ({ends}"
    elif unit not in ("", "1"):
        text = f"{text} {unit}"
    return text
