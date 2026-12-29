"""The error record of the scene language (E1 to E3 of docs/project/plans/language_spec.md, part 1).

An error is a record of six fields: its code, its primary span, its message, its help, its secondary
spans and its phase. The phase is the table's, read from ``tables/codes.toml`` (section 4.4) with the
code; the table is read here with ``tomllib`` until ``next/tables.py`` (B1) loads it.

A report prints the errors in the order of their primary spans, up to 50, and then the count of the
rest (E3, T2); the text form is the one of E1, the JSON form one object a line.
"""

from __future__ import annotations

import json
import tomllib
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

CODES_PATH = Path(__file__).resolve().parents[1] / "tables" / "codes.toml"

# The twelve phases the table of section 4.4 uses (E1).
PHASES = (
    "lexical",
    "syntax",
    "names",
    "types",
    "tiers",
    "counts",
    "parts",
    "data",
    "params",
    "lowering",
    "run",
    "compiler",
)

# The families of phases by the first digit of a code (E2): the digit 7 holds the expansions
# (70x parts, 71x data, 73x params), the digit 8 the lowering and the run (E801, E802).
FAMILIES = {
    "1": ("lexical",),
    "2": ("syntax",),
    "3": ("names",),
    "4": ("types",),
    "5": ("tiers",),
    "6": ("counts",),
    "7": ("parts", "data", "params"),
    "8": ("lowering", "run"),
    "9": ("compiler",),
}

MAX_SHOWN = 50


def _load_codes(path: Path = CODES_PATH) -> dict[str, dict[str, str]]:
    with path.open("rb") as handle:
        data = tomllib.load(handle)
    table: dict[str, dict[str, str]] = {}
    for row in data["code"]:
        for key in ("code", "phase", "rule", "message", "help"):
            if not isinstance(row.get(key), str) or not row[key]:
                raise ValueError(f"{path.name}: a code row lacks its {key}: {row!r}")
        code = row["code"]
        if code in table:
            raise ValueError(f"{path.name}: the code {code} is listed twice")
        if row["phase"] not in PHASES:
            raise ValueError(f"{path.name}: {code} has the phase {row['phase']!r}; E1 names twelve phases and this is none of them")
        if row["phase"] not in FAMILIES[code[1]]:
            raise ValueError(f"{path.name}: {code} is in the phase {row['phase']!r}, outside its family (E2)")
        table[code] = row
    return table


CODES: dict[str, dict[str, str]] = _load_codes()


@dataclass(frozen=True)
class Span:
    """A span of text: one line, its first and last columns (characters from 1, both ends included)."""

    file: str
    line: int
    first: int
    last: int
    label: str | None = None

    def __post_init__(self) -> None:
        if not self.file:
            raise ValueError("a span names its file")
        if self.line < 1:
            raise ValueError(f"a span's line is counted from 1, not {self.line}")
        if not 1 <= self.first <= self.last:
            raise ValueError(f"a span's columns run from 1 and first <= last, not {self.first}-{self.last}")
        if self.label is not None and not self.label:
            raise ValueError("a span's label, when given, is not empty")

    @classmethod
    def parse(cls, text: str) -> "Span":
        """A span read from its text, FILE:LINE:FIRST-LAST (E1, I5)."""
        head, _, columns = text.rpartition(":")
        file, _, line = head.rpartition(":")
        first, _, last = columns.partition("-")
        if not (file and line.isdigit() and first.isdigit() and last.isdigit()):
            raise ValueError(f"a span is FILE:LINE:FIRST-LAST, not {text!r} (E1)")
        return cls(file, int(line), int(first), int(last))

    @classmethod
    def of(cls, file: str, span, label: str | None = None) -> "Span":
        """The span of a syntax span: its first line, from its first column to its last (to its first column where it
        runs over several lines)."""
        last = span.end_col if span.end_line == span.start_line else span.start_col
        return cls(file, span.start_line, span.start_col, last, label)


@dataclass(frozen=True)
class Error:
    """An error of E1: code, primary span, message, help and secondary spans; the phase is the code's."""

    code: str
    primary: Span
    message: str
    help: str
    secondary: tuple[Span, ...] = ()

    def __post_init__(self) -> None:
        if self.code not in CODES:
            raise ValueError(f"{self.code!r} is no code of the table of section 4.4")
        if not self.message or not self.help:
            raise ValueError(f"{self.code} needs its message and its help")
        if not isinstance(self.secondary, tuple):
            object.__setattr__(self, "secondary", tuple(self.secondary))
        for span in self.secondary:
            if span.label is None:
                raise ValueError(f"{self.code}: a secondary span needs its label")

    @property
    def phase(self) -> str:
        return CODES[self.code]["phase"]


def edit_distance(a: str, b: str) -> int:
    """The Levenshtein distance of two texts: the fewest insertions, deletions and substitutions."""
    previous = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        current = [i]
        for j, y in enumerate(b, 1):
            current.append(min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + (x != y)))
        previous = current
    return previous[-1]


def sort_key(error: Error) -> tuple[str, int, int, int]:
    """The order of a report: the primary spans, by file, line and columns."""
    span = error.primary
    return (span.file, span.line, span.first, span.last)


def select(errors: Iterable[Error]) -> tuple[list[Error], int]:
    """The errors a report shows, in the order of their primary spans, at most 50, and the count of the rest."""
    ordered = sorted(errors, key=sort_key)
    return ordered[:MAX_SHOWN], max(0, len(ordered) - MAX_SHOWN)


def format_error(error: Error, sources: Mapping[str, Sequence[str]]) -> str:
    """One error in the form of E1: the header, the source lines that carry a label, and the help.

    ``sources`` maps a file to its lines, the first line at index 0. A primary span shows its label
    only where the error compares two things; otherwise the header alone stands for it.
    """
    spans = [error.primary, *error.secondary]
    labelled = [span for span in spans if span.label is not None]
    header_span = error.primary
    out = [
        f"{header_span.file}:{header_span.line}:{header_span.first}-{header_span.last}: "
        f"error {error.code}: {_with_rule(error)}"
    ]
    lines_shown = sorted({span.line for span in labelled})
    width = max((len(str(number)) for number in lines_shown), default=1)
    for number in lines_shown:
        text = _source_line(sources, labelled, number)
        out.append(f"  {str(number).rjust(width)} | {text}".rstrip())
        for span in sorted((s for s in labelled if s.line == number), key=lambda s: (s.first, s.last)):
            dashes = "-" * (span.last - span.first + 1)
            pad = " " * (span.first - 1)
            out.append(f"{' ' * (width + 3)}| {pad}{dashes} {span.label}")
    out.append(f"  help: {error.help}")
    return "\n".join(out)


def rule_of(code: str) -> str:
    """The rule of the specification that the code enforces (docs/language/specification.md)."""
    return CODES.get(code, {}).get("rule", "")


def _with_rule(error: Error) -> str:
    """The message with the rule it states, `(rule 6.3.3)` (specification, rule 9.2)."""
    message = error.message.rstrip()
    if "(rule " in message or not rule_of(error.code):
        return message
    end = "." if message.endswith(".") else ""
    return f"{message[:-1] if end else message} (rule {rule_of(error.code)}){end}"


def _source_line(sources: Mapping[str, Sequence[str]], labelled: Sequence[Span], number: int) -> str:
    for span in labelled:
        if span.line == number:
            lines = sources[span.file]
            if number > len(lines):
                raise ValueError(f"{span.file} has {len(lines)} lines; line {number} is shown")
            return lines[number - 1]
    raise ValueError(f"no labelled span on line {number}")


def format_report(errors: Iterable[Error], sources: Mapping[str, Sequence[str]]) -> str:
    """The text report: the errors shown (E3), then ``and N errors more`` where the report stops at 50."""
    shown, rest = select(errors)
    blocks = [format_error(error, sources) for error in shown]
    if rest:
        blocks.append(f"and {rest} errors more")
    return "\n".join(blocks)


def as_json(error: Error) -> dict[str, object]:
    """The JSON object of an error, with the fields of E1 in their order."""
    span = error.primary
    return {
        "code": error.code,
        "phase": error.phase,
        "file": span.file,
        "line": span.line,
        "first": span.first,
        "last": span.last,
        "message": error.message,
        "rule": rule_of(error.code),
        "help": error.help,
        "label": span.label,
        "secondary": [
            {"file": s.file, "line": s.line, "first": s.first, "last": s.last, "label": s.label}
            for s in error.secondary
        ],
    }


def format_json(errors: Iterable[Error]) -> list[str]:
    """One JSON object a line for each error shown (the first 50 in the order of their spans)."""
    shown, _rest = select(errors)
    return [json.dumps(as_json(error), ensure_ascii=False) for error in shown]
