"""Chained runs (docs/language/specification.md, rule 6.4.6): a world that starts from the state of another world at a
moment of its run.

    start from GALILEO_116V_RAMP at leave        # a watch of that world, `leave[2]` its second occurrence,
                                                 # a time `at 0.8 s`, or `at end`, the stop of its run

The hand-over is made before the link stage. The other world is checked and run with one question added for each value
handed (`ask` of a body's place and velocity on each axis, of a coordinate and its rate, at the moment: rules 6.6.3,
6.6.3a and 6.6.3b), and each answer is written into this world as the start its body or coordinate does not state:
`place (V UNIT (LOW to HIGH), ...)` and `velocity (...)` after a `body` line, `start` and `rate` after a `coordinate`
line, each value with its ends as the answer gives them (rule 5.6). The `start from` line itself becomes a comment, so
the program that the later stages read is an ordinary program, and every error they report on it is mapped back to the
line it came from: an error on a written start to the `start from` line.

Refusals: E606 (two `start from` lines), E701 (no such file), E703 (a chain that returns to itself), E802 (the other
world fails to run, or a moment its run cannot reach), E403 (a count of axes that differs). A body that states neither
its start nor is handed one is the ordinary E605 of the later stages.

Standard library, simulation.language and the run.
"""

from __future__ import annotations

import contextvars
import re
from dataclasses import dataclass, field
from pathlib import Path

from simulation.language.frontend import errors

START = re.compile(r"^start\s+from\s+(\S+)\s+at\s+(.+?)\s*(?:#.*)?$")
BODY = re.compile(r'^body\s+("[^"]+"|[A-Za-z_][A-Za-z_0-9]*)\s*(?:#.*)?$')
COORDINATE = re.compile(r"^coordinate\s+([A-Za-z_][A-Za-z_0-9]*)\s*(?:#.*)?$")
AXES = re.compile(r"^axes\s+(\d+)\b")
STOP_AT = re.compile(r"^stop\s+at\s+(.+?)\s*(?:#.*)?$")
STOP_WHEN = re.compile(r"^stop\s+when\s+([A-Za-z_][A-Za-z_0-9]*)\b")
WATCH = re.compile(r"^[A-Za-z_][A-Za-z_0-9]*(\[\d+\])?$")
TIME = re.compile(r"^[0-9.]+(?:e[-+]?\d+)?\s*(s|ms|min|h)$")
ROLES = ("x", "y", "z")
PREFIX = "handed_"  # the names of the questions added to the other world

_CHAIN = contextvars.ContextVar("chain", default=())  # the files of the chain being prepared, outermost first


@dataclass(frozen=True)
class Prepared:
    """A program with its hand-over written in: the text the later stages read, the line of `start from`, the lines
    inserted (numbers in the new text), the other world's file and moment, and the errors of the hand-over."""

    text: str
    line: int
    inserted: tuple = ()
    source: str = ""
    moment: str = ""
    errors: tuple = ()
    handed: dict = field(default_factory=dict)  # name -> the text written for it
    estimated: bool = False  # a handed value was labelled estimated: so is every answer of this world (rule 6.4.6)

    def original_line(self, line: int) -> int:
        """The line of the program as written that a line of the new text comes from (an inserted line: `start from`)."""
        if line in self.inserted:
            return self.line
        return line - sum(1 for n in self.inserted if n < line)

    def map_error(self, error):
        """An error on the new text, moved to the program as written."""
        def moved(span):
            if span.file != self.file:
                return span
            return errors.Span(span.file, self.original_line(span.line), span.first, span.last, span.label)
        return errors.Error(error.code, moved(error.primary), error.message, error.help,
                            tuple(moved(s) for s in error.secondary))

    file: str = ""


def _error(code, file, line, text, first, last, message):
    span = errors.Span(file, line, first, max(first, last))
    return errors.Error(code, span, message, errors.CODES[code]["help"])


def _blocks(lines, pattern):
    """Each block that opens with a line matching `pattern` at the margin: (index of its line, its name, the indented
    lines under it as their stripped text)."""
    found = []
    for index, line in enumerate(lines):
        match = pattern.match(line)
        if not match:
            continue
        inner = []
        for following in lines[index + 1:]:
            if following.strip() and not following[:1].isspace():
                break
            inner.append(following.strip())
        found.append((index, match.group(1), inner))
    return found


def _states(inner, *words):
    return any(re.match(rf"^{word}\b", line) for line in inner for word in words)


def _axes(lines) -> int:
    for line in lines:
        match = AXES.match(line)
        if match:
            return int(match.group(1))
    return 1


def _moment(text, other_lines):
    """The moment as an `at` of a question (rule 6.6.3b), or None where it is no moment of that world."""
    if text == "end":
        for line in other_lines:
            match = STOP_AT.match(line)
            if match:
                return match.group(1)
            match = STOP_WHEN.match(line)
            if match:
                return f"({match.group(1)}.time)"
        return None
    if TIME.match(text):
        return text
    if WATCH.match(text):
        return f"({text}.time)"
    return None


def _quantity_text(value) -> str:
    """A handed value as the language writes a value with its range (rule 5.6, printer.value_text)."""
    from simulation.language.frontend import numbers, printer

    class _Value:  # the attributes printer.value_text reads
        pass

    shown = _Value()
    shown.value, shown.lower, shown.upper = float(value.value), float(value.lower), float(value.upper)
    shown.dimension, shown.angle = value.dimension, getattr(value, "angle", False)
    if shown.lower < 0.0 <= shown.upper or shown.lower <= 0.0 < shown.upper:
        # a range that crosses zero takes no sign on its ends (printer's rule): write it as a value and a radius
        unit = numbers.coherent_unit(shown.dimension, angle=shown.angle)
        radius = max(shown.value - shown.lower, shown.upper - shown.value)
        suffix = f" {unit}" if unit else ""
        return f"{repr(shown.value)}{suffix} +- {repr(radius)}{suffix}"
    return printer.value_text(shown)


def prepare(text: str, *, file: str, folder=None, root=None, check_fn=None, run_fn=None, default_root=None):
    """The program with its hand-over written in (rule 6.4.6), or None where it has no `start from` line."""
    lines = text.split("\n")
    starts = [(n, START.match(line)) for n, line in enumerate(lines, start=1) if START.match(line)]
    if not starts:
        return None
    line, match = starts[0]
    found: list = []
    for n, again in starts[1:]:
        found.append(_error("E606", file, n, lines[n - 1], 1, len(lines[n - 1]),
                            "a world starts from one other world: `start from` is stated once."))
    name, moment_text = match.group(1), match.group(2).strip()
    name_first = lines[line - 1].index(name) + 1
    folder = Path(file).parent if folder is None else Path(folder)
    path = Path(name if name.endswith(".scene") else f"{name}.scene")
    path = path if path.is_absolute() else folder / path
    if not path.is_file():
        found.append(_error("E701", file, line, lines[line - 1], name_first, name_first + len(name) - 1,
                            f"no world {path.name} in this file's folder."))
        return Prepared(text, line, errors=tuple(found), file=file)
    chain = _CHAIN.get()
    here = str(Path(file).resolve())
    if str(path.resolve()) in chain + (here,):
        found.append(_error("E703", file, line, lines[line - 1], name_first, name_first + len(name) - 1,
                            f"the chain of worlds returns to itself through {path.name}."))
        return Prepared(text, line, errors=tuple(found), file=file)
    other_text = path.read_text(encoding="utf-8")
    other = other_text.split("\n")
    moment = _moment(moment_text, other)
    moment_first = lines[line - 1].rindex(moment_text) + 1
    if moment is None:
        found.append(_error("E802", file, line, lines[line - 1], moment_first, len(lines[line - 1]),
                            f"{moment_text} is no moment of {path.name}: write a time, a watch of that world, "
                            f"`LABEL[k]`, or `end`."))
        return Prepared(text, line, errors=tuple(found), file=file)
    axes, other_axes = _axes(lines), _axes(other)
    if axes != other_axes:
        found.append(_error("E403", file, line, lines[line - 1], 1, len(lines[line - 1]),
                            f"this world has {axes} axes and {path.name} has {other_axes}: a handed place has the "
                            f"axes of the world it comes from."))
        return Prepared(text, line, errors=tuple(found), file=file)

    # what this world leaves to be handed, and what the other world holds
    theirs_bodies = {n for _i, n, _inner in _blocks(other, BODY)}
    theirs_coordinates = {n for _i, n, _inner in _blocks(other, COORDINATE)}
    wanted = []  # (index of the line after which the start goes, kind, name, indent)
    for index, body, inner in _blocks(lines, BODY):
        if body in theirs_bodies and not _states(inner, "place", "velocity"):
            wanted.append((index, "body", body))
    for index, coordinate, inner in _blocks(lines, COORDINATE):
        if coordinate in theirs_coordinates and not _states(inner, "start", "rate"):
            wanted.append((index, "coordinate", coordinate))
    if not wanted:
        found.append(_error("E802", file, line, lines[line - 1], name_first, name_first + len(name) - 1,
                            f"no body or coordinate of this world shares a name with one of {path.name} and leaves "
                            f"its start to be handed."))
        return Prepared(text, line, errors=tuple(found), file=file)

    # the other world run once, with a question for each handed value
    asks = {}
    for _index, kind, thing in wanted:
        if kind == "body":
            for axis in ROLES[:axes]:
                asks[(thing, "x", axis)] = f"{thing}.{axis} at {moment}"
                asks[(thing, "v", axis)] = f"{thing}.v.{axis} at {moment}"
        else:
            asks[(thing, "x", None)] = f"{thing} at {moment}"
            asks[(thing, "v", None)] = f"{thing}.v at {moment}"
    labels = {key: f"{PREFIX}{k}" for k, key in enumerate(asks)}
    added = "\n".join(f"ask {labels[key]} = {reading}" for key, reading in asks.items())
    from simulation.language.analysis import answers

    token = _CHAIN.set(chain + (here,))
    try:
        checked = check_fn(other_text + "\n" + added + "\n", file=str(path), folder=path.parent,
                           root=root if root is not None else default_root)
        if checked.form is None:
            first = checked.errors[0] if checked.errors else None
            if first is not None and first.code == "E703":  # the chain returns to itself further on
                found.append(_error("E703", file, line, lines[line - 1], name_first, name_first + len(name) - 1,
                                    f"the chain of worlds returns to itself through {path.name}: {first.message}"))
                return Prepared(text, line, errors=tuple(found), file=file)
            why = f"{first.code}: {first.message}" if first is not None else checked.lowering
            found.append(_error("E802", file, line, lines[line - 1], name_first, name_first + len(name) - 1,
                                f"{path.name} does not run, so it hands nothing: {why}"))
            return Prepared(text, line, errors=tuple(found), file=file)
        ran = run_fn(checked.form)
        if not ran.ok:
            found.append(_error("E802", file, line, lines[line - 1], name_first, name_first + len(name) - 1,
                                f"the run of {path.name} stops before the moment: {ran.errors[0].message}"))
            return Prepared(text, line, errors=tuple(found), file=file)
        got = {a.name: a for a in answers.answer_questions(ran, checked.form)}
    finally:
        _CHAIN.reset(token)
    values, estimated = {}, False
    for key, label in labels.items():
        answer = got.get(label)
        if answer is None or not answer.ok:
            reason = getattr(getattr(answer, "error", None), "message", "no answer") if answer else "no answer"
            found.append(_error("E802", file, line, lines[line - 1], moment_first, len(lines[line - 1]),
                                f"{path.name} cannot hand {asks[key]}: {reason}"))
            return Prepared(text, line, errors=tuple(found), file=file)
        values[key] = answer.value
        estimated = estimated or answer.label == "estimated"

    # the starts written in, after each body's or coordinate's line, in the program's order
    out, inserted, handed = [], [], {}
    after = {index: (kind, thing) for index, kind, thing in wanted}
    for index, written in enumerate(lines):
        if index + 1 == line:
            out.append(f"# {written}   (handed: rule 6.4.6)")
            continue
        out.append(written)
        if index not in after:
            continue
        kind, thing = after[index]
        if kind == "body":
            place = ", ".join(_quantity_text(values[(thing, "x", a)]) for a in ROLES[:axes])
            velocity = ", ".join(_quantity_text(values[(thing, "v", a)]) for a in ROLES[:axes])
            new = [f"  place ({place})", f"  velocity ({velocity})"]
        else:
            new = [f"  start {_quantity_text(values[(thing, 'x', None)])}",
                   f"  rate {_quantity_text(values[(thing, 'v', None)])}"]
        handed[thing] = "\n".join(new)
        for row in new:
            out.append(row)
            inserted.append(len(out))
    return Prepared("\n".join(out), line, tuple(inserted), str(path), moment_text, tuple(found), handed, estimated,
                    file=file)
