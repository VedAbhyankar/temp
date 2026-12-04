"""The text of each stage's output, for `world.py stage NAME FILE` and the commands (docs/language/stages.md).

Each function takes a stage's output and returns lines: aligned columns or key-value lines, no prose.
Standard library and simulation/language only.
"""

from __future__ import annotations

import json

from mathematics.vector import Vector
from simulation import data
from simulation.language import answers as A
from simulation.language import errors, form as F, numbers, pipeline
from simulation.language import run as R
from simulation.language.table import columns, keys, num


# ---- lex, parse, link -------------------------------------------------------------------------------------------


def lex_lines(lexed) -> list:
    rows = [(f"{t.span.start_line}:{t.span.start_col}", t.kind.name, t.text) for t in lexed.tokens]
    return columns(("at", "kind", "text"), rows)


def parse_lines(parsed, text: str) -> list:
    tree = parsed.tree
    if tree is None:
        return []
    lines = text.split("\n")
    body = tree.body
    head = getattr(body, "header", None)
    rows = []
    if head is not None:
        rows.append((head.span.start_line, "Header", lines[head.span.start_line - 1].strip()))
    elif hasattr(body, "title"):
        rows.append((body.span.start_line, "PartFile", lines[body.span.start_line - 1].strip()))
    for statement in body.statements:
        node = statement.alternative
        line = statement.span.start_line
        extra = statement.span.end_line - line
        source = lines[line - 1].strip()
        if len(source) > 60:
            source = source[:57] + "..."
        rows.append((line, type(node).__name__ + (f" +{extra}" if extra else ""), source))
    return columns(("line", "node", "source"), rows)


def link_lines(linked) -> list:
    out = keys([("parts", len(linked.parts))])
    if linked.parts:
        out += ["  " + line for line in columns(None, [(p.path, p.sha256[:12]) for p in linked.parts])]
    if linked.resolution is None:
        return out
    rows = [(d.kind, d.name if d.owner is None else f"{d.owner}.{d.name}", d.span.start_line if d.span else "-")
            for d in linked.resolution.declarations.values()]
    out += keys([("names", len(rows))]) + ["  " + line for line in columns(("kind", "name", "line"), rows)]
    return out


# ---- check, lower ---------------------------------------------------------------------------------------------


def error_lines(found, sources, file) -> list:
    if not found:
        return [f"{file}: 0 errors."]
    return errors.format_report(found, sources).split("\n") + [f"{file}: {len(found)} errors."]


def _arg_text(value) -> str:
    if isinstance(value, F.QuantityValue):
        return num(value.value, 6)
    if isinstance(value, F.Vector):
        return "(" + ", ".join(_arg_text(c) for c in value.components) + ")"
    if isinstance(value, F.Reference):
        return value.name
    if isinstance(value, F.Build):
        return value.builder + "(...)"
    return pipeline._plain(value)


def lower_lines(form, as_json: bool = False) -> list:
    if as_json:
        return F.form_to_json(form, indent=2).split("\n")
    watches = {w.call: w.label for w in form.watches}
    rows = []
    for n, call in enumerate(form.calls):
        args = " ".join(f"{k}={_arg_text(a.value)}" for k, a in call.args.items())
        if len(args) > 70:
            args = args[:67] + "..."
        rows.append((n, call.phase, call.method, args + (f"  -> {watches[n]}" if n in watches else "")))
    out = pipeline.record_lines(pipeline.Checked(form.source.path, (), {}, form))
    return out + [""] + columns(("n", "phase", "call", "arguments"), rows)


# ---- run ----------------------------------------------------------------------------------------------------------


def quantity_cells(q) -> tuple:
    """(value with unit, lower end, upper end) of a reading."""
    unit = numbers.coherent_unit(q.dimension, angle=getattr(q, "angle", 0))
    unit = "" if unit in ("", "1") else f" {unit}"
    lower, upper = q.value - q.radius, q.value + q.radius
    text = numbers.print_range(lower, q.value, upper)
    value = text.split(" (", 1)[0]
    return f"{value}{unit}", repr(lower), repr(upper)


def value_cells(value) -> tuple:
    if isinstance(value, A.Agreement):
        return value.verdict, "gap", repr(value.gap)
    if isinstance(value, Vector):
        cells = [quantity_cells(c) for c in value]
        return ("(" + ", ".join(c[0] for c in cells) + ")",
                "(" + ", ".join(c[1] for c in cells) + ")", "(" + ", ".join(c[2] for c in cells) + ")")
    if isinstance(value, (list, tuple)):
        return "[" + ", ".join(value_cells(v)[0] for v in value) + "]", "", ""
    return quantity_cells(value)


def watch_rows(result, form) -> list:
    rows = []
    for watch in form.watches:
        found = []
        while True:
            answer = A.answer(result, A.Window(A.Event(watch.label, len(found) + 1)))
            if answer.error is not None:
                break
            found.append(answer)
        if not found:
            rows.append((watch.label, "never", "", "", ""))
        for n, answer in enumerate(found, start=1):
            name = watch.label if len(found) == 1 else f"{watch.label}[{n}]"
            rows.append((name,) + quantity_cells(answer.value) + (answer.label,))
    return rows


def run_lines(name: str, result, form, answered, sources) -> list:
    out = keys([("program", name), ("stop", result.stop)])
    rows = watch_rows(result, form)
    if rows:
        out += [""] + columns(("watch", "t", "low", "high", "label"), rows)
    plain, evidence, refused = [], [], []
    for index, answer in enumerate(answered, start=1):
        label = answer.name or f"#{index}"
        if answer.error is not None:
            refused += errors.format_error(answer.error, sources).split("\n")
        elif isinstance(answer.value, data.Comparison):
            evidence.append((answer.name or answer.value.theory, answer))
        else:
            plain.append((label,) + value_cells(answer.value) + (answer.label + (f" {answer.variant}" if answer.variant
                                                                                   else ""),))
    if plain:
        out += [""] + columns(("answer", "value", "low", "high", "label"), plain)
    if evidence:
        out += [""] + columns(("evidence", "verdict", "prediction", "record", "σ", "sep/σ", "model", "combined"),
                              [_evidence_row(label, a) for label, a in evidence])
    return out + refused


def _evidence_row(label, answer) -> tuple:
    c = answer.value
    m = c.measurement
    sigma = getattr(m, "sigma", None)
    model = c.model_error
    return (label if len(label) <= 40 else label[:37] + "...", c.verdict, quantity_cells(c.prediction)[0],
            _measured(m.value, sigma), num(sigma.value) if sigma is not None else "-",
            num(c.separation) if c.separation is not None else "-",
            num(model.size.value) if model is not None else "-",
            num(c.combined.value) if model is not None else "-")


def _measured(value, sigma) -> str:
    """A record's value to the last figure its sigma supports (sigma in 2 significant figures)."""
    if sigma is None or float(f"{sigma.value:.2g}") == 0.0:
        return quantity_cells(value)[0]
    from math import floor, log10
    place = max(1 - int(floor(log10(float(f"{sigma.value:.2g}")))), 0)
    unit = quantity_cells(value)[0].split(" ", 1)
    return f"{round(value.value, place):.{place}f}" + (f" {unit[1]}" if len(unit) > 1 else "")


def family_lines(rows, sources) -> list:
    answers = next((answered for _key, answered, _errs in rows if answered), [])
    header = ["member"] + [a.name or f"#{i}" for i, a in enumerate(answers, start=1)]
    table, notes = [], []
    for key, answered, run_errors in rows:
        if answered is None:
            table.append([key] + ["error"] * (len(header) - 1))
            notes += run_errors
            continue
        cells = [key]
        for answer in answered:
            if answer.error is not None:
                cells.append("E802")
                notes.append(errors.format_error(answer.error, sources))
            elif isinstance(answer.value, data.Comparison):
                cells.append(answer.value.verdict)
            else:
                cells.append(value_cells(answer.value)[0])
        table.append(cells)
    return columns(header, table) + notes


def json_lines(obj) -> list:
    return json.dumps(obj, indent=2, ensure_ascii=False).split("\n")


__all__ = ["lex_lines", "parse_lines", "link_lines", "error_lines", "lower_lines", "run_lines", "family_lines", "R"]
