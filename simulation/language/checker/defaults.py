"""The counts and the default records of a program (S28, S35, S36, S50 to S56).

Counts, a job of the check stage's walk (check.py), reports the repeated-statement rules (E601 to E608, E610, E611)
and a required slot with no value and no default (E605); it reads each force's start and end for the overlap check
of E608. defaults_of() gives the default records: each slot of a row the program's tier admits that the program
leaves unstated, where the slot has a default and an assumption. A program's tier is its tier line (S51), else the highest tier of the rows it uses.
"""

from __future__ import annotations

import re
from types import SimpleNamespace
from dataclasses import dataclass

from simulation.language.frontend import spelling
from simulation.language.frontend import errors
from simulation.language.checker import evaluate, signatures
from simulation.language.frontend import syntax as S

RANGE = "exact"  # S36: every default is exact
RUN_LIMIT = "2 000 000"  # A0.33: the limit of run(), simulation.scene.RUN_STEP_LIMIT
_TIER = re.compile(r"([0-9]+)([a-z]?)")
_FORCE = "force"


@dataclass(frozen=True)
class Default:
    """A default record (S35): the construct, its owner (the body or path it belongs to; None for a setting), the slot,
    the value as the table writes it, its range (S36), the assumption that licenses it and the sentence a reader checks."""

    construct: str
    owner: str | None
    slot: str
    value: str
    range: str
    assumption: str
    sentence: str


@dataclass(frozen=True)
class ForceSpan:
    """A force of S56: its body and name, the line it is set on, its start and end as written and with their values
    (in s) and ranges, and the span of its from-to phrase."""

    body: str
    name: str
    line: int
    start_text: str
    end_text: str
    start_lower: float
    start_value: float
    start_upper: float
    end_lower: float
    end_value: float
    end_upper: float
    span: errors.Span


# ---- spans and text ---------------------------------------------------------------------------------------------------


def _slice(lines, span) -> str:
    if span.start_line != span.end_line:
        return " ".join(lines[span.start_line - 1 : span.end_line])
    return lines[span.start_line - 1][span.start_col - 1 : span.end_col]


def _tier(text: str) -> tuple[int, str]:
    """A tier as a sortable key: 5 is (5, ""), 11a is (11, "a"); 11a sorts before 11b and after 11."""
    found = _TIER.fullmatch(text)
    if found is None:
        raise ValueError(f"a tier is a number and an optional letter, not {text!r}")
    return int(found.group(1)), found.group(2)


def _constructs(tree) -> list:
    return [s.alternative for s in tree.body.statements if isinstance(s.alternative, S.Construct)]


def _children(construct) -> tuple:
    return construct.block.constructs if construct.block is not None else ()


def _bind(row, construct):
    """The slots the row's form binds in the phrase, as {slot: items}, and whether a form derives the phrase at all."""
    matched = signatures._match_forms(row, construct.phrase.items)
    if matched is None:
        return None
    return {bound.name: bound.items for bound in matched[1]}


def _owner(bound, lines) -> str:
    """The name an instance is known by: its `name` slot as written."""
    items = bound["name"]
    return _slice(lines, S.join(items[0].span, items[-1].span))


def _kind(construct) -> str | None:
    for child in _children(construct):
        if child.word.text == "kind" and child.phrase.items and child.phrase.items[0].word is not None:
            return child.phrase.items[0].word.text
    return None


def _program_tier(tree, table) -> tuple[int, str]:
    for statement in tree.body.statements:
        if isinstance(statement.alternative, S.Tier):
            try:
                return _tier(statement.alternative.label.text)
            except ValueError:
                break
    highest = (0, "")
    for construct in _constructs(tree):
        row = table.top.get(construct.word.text)
        if row is None:
            continue
        highest = max(highest, _tier(row.tier))
        for child in _children(construct):
            prop = table.properties.get((row.word, child.word.text))
            if prop is not None:
                highest = max(highest, _tier(prop.tier))
    return highest


# ---- the counts -------------------------------------------------------------------------------------------------------


class Counts:
    """The job of the walk (check.py) for the counts: E602, E603, E604 (a scene with no stop, at its last line), E605,
    E606, E607, E608, E610 and E611, each at its span with the words of the error table (S50 to S56, S28)."""

    def __init__(self, walk):
        self.walk, self.file, self.lines, self.table = walk, walk.file, walk.lines, walk.table
        self.seen = {"tier": 0, "stop": 0, "film": 0}
        self.labels: set = set()
        self.settings: set = set()
        self.forces: list = []

    def add(self, code, span, message, help_text):
        self.walk.found.append(errors.Error(code, span, message, help_text))

    def visit(self, alt):
        for kind, cls, code in (("tier", S.Tier, "E602"), ("stop", S.Stop, "E603"), ("film", S.Film, "E611")):
            if isinstance(alt, cls):
                self.seen[kind] += 1
                if self.seen[kind] > 1:
                    word = "stop" if kind == "stop" else f"{kind} line"
                    self.add(code, errors.Span.of(self.file, alt.span), f"the program has a second {word}", "keep one")
        if isinstance(alt, S.ModelError):
            if alt.label.text in self.labels:
                self.add("E610", errors.Span.of(self.file, alt.span),
                         f"the model error {alt.label.text} is stated twice", "one line a label")
            self.labels.add(alt.label.text)
        if isinstance(alt, S.Construct):
            self.construct(alt)

    def construct(self, construct):
        if construct.word.text == _FORCE:
            span = _force(construct, self.file, self.lines)
            if span is not None:
                self.forces.append(span)
        row = self.table.top.get(construct.word.text)
        if row is None:
            return
        if row.once:
            if construct.word.text in self.settings:
                self.add("E606", errors.Span.of(self.file, construct.word.span),
                         f"the setting {construct.word.text} is stated twice", "keep one")
            self.settings.add(construct.word.text)
        bound = _bind(row, construct)
        if bound is None:
            return  # E220 is the matcher's (signatures.check)
        for name, slot in row.slots.items():
            if not slot.get("required") or "default" in slot or name in bound or name in signatures.hole_names(row):
                continue
            if slot.get("kinds") and _kind(construct) not in slot["kinds"]:
                continue
            if any(child.word.text == name for child in _children(construct)):
                continue
            if name == "mass" and any(child.word.text == "place_by" for child in _children(construct)):
                continue  # rule 6.2.3a: a prescribed place needs no mass; the action's rows ask for it where it acts
            self.add("E605", errors.Span.of(self.file, construct.word.span),
                     f"{spelling.word_of(name, construct.word.text)} of {spelling.word_of(construct.word.text)} has no "
                     f"value and no default", f"write the value of {spelling.word_of(name, construct.word.text)}")
        self.walk.found.extend(_repeated_properties(construct, self.file, self.lines, self.table))

    def finish(self):
        lines = self.lines
        if isinstance(self.walk.tree.body, S.SceneFile) and not self.seen["stop"]:
            last = max(i for i, line in enumerate(lines, 1) if line.strip())
            self.add("E604", errors.Span(self.file, last, 1, len(lines[last - 1].rstrip())),
                     "the program has no stop, so its run would go on to the run's limit of 2 000 000 steps (A0.33).",
                     "write stop at a time, such as stop at 3 s, or stop when a watch fires.")
        self.walk.found.extend(_overlapping_forces(self.forces, self.file))


def _repeated_properties(construct, file, lines, table) -> list:
    """E607: a property stated twice in its block, at the second's word; NAME is the owner as written."""
    row = table.top.get(construct.word.text)
    owner = construct.word.text
    if row is not None:
        bound = _bind(row, construct)
        if bound is not None and "name" in bound:
            owner = _owner(bound, lines)
    found, seen = [], set()
    for child in _children(construct):
        word = child.word.text
        prop = table.properties.get((construct.word.text, word))
        if prop is not None and not prop.once:
            continue  # a repeatable property (K6: a rocket's stages, each a stage of its own)
        if word in seen:
            found.append(errors.Error("E607", errors.Span.of(file, child.word.span),
                                      f"{owner} has two {child.word.written or word} lines", "keep one"))
        seen.add(word)
    return found


def _overlapping_forces(spans, file) -> list:
    """E608: a second force of one body with one name whose span of time overlaps an earlier one's. The spans are
    compared by their values, and the window of the overlap is written from the two starts and ends as written."""
    found = []
    for index, later in enumerate(spans):
        for earlier in spans[:index]:
            if (earlier.body, earlier.name) != (later.body, later.name):
                continue
            if not (earlier.start_value < later.end_value and later.start_value < earlier.end_value):
                continue
            low = later.start_text if later.start_value >= earlier.start_value else earlier.start_text
            high = earlier.end_text if earlier.end_value <= later.end_value else later.end_text
            found.append(errors.Error(
                "E608", later.span,
                f"{later.body}'s force {later.name} is set twice from {low} to {high}: at line {earlier.line} from "
                f"{earlier.start_text} to {earlier.end_text}, and here from {later.start_text}.",
                f"give the second force another name to add the two, or start it at {earlier.end_text} to change the "
                "first."))
            break
    return found


# ---- the forces of S56 -------------------------------------------------------------------------------------------------


def _force(construct, file, lines):
    items = construct.phrase.items
    if items[0].word is None:
        return None
    body = _after(items, "on")
    start = _after(items, "from")
    end = _after(items, "to")
    if body is None or body.item.word is None or start is None or end is None:
        return None
    start_outcome = _value(start.item.expression, file, lines)
    end_outcome = _value(end.item.expression, file, lines)
    if start_outcome is None or end_outcome is None:
        return None
    from_token = start.connective
    span = errors.Span(file, from_token.span.start_line, from_token.span.start_col, construct.phrase.span.end_col)
    return ForceSpan(
        body=body.item.word.text, name=items[0].word.text, line=construct.span.start_line,
        start_text=_slice(lines, start.item.span), end_text=_slice(lines, end.item.span),
        start_lower=start_outcome.lower, start_value=start_outcome.value, start_upper=start_outcome.upper,
        end_lower=end_outcome.lower, end_value=end_outcome.value, end_upper=end_outcome.upper, span=span,
    )


@dataclass(frozen=True)
class _After:
    item: object  # the phrase item after a connective
    connective: object  # the connective's token


def _after(items, connective):
    """The item after the connective's first occurrence, with the connective's token; None where it is absent."""
    for index, item in enumerate(items[:-1]):
        if item.connective is not None and item.connective.text == connective:
            return _After(items[index + 1], item.connective)
    return None


def _value(expr, file, lines):
    """The value of a quantity written in the program: its nominal value and range, in SI, or None."""
    if expr is None:
        return None
    outcome = evaluate.expression(expr, file=file, sources={file: lines})
    quantity = outcome.value
    if quantity is None or not hasattr(quantity, "lower"):
        return None
    return _Ends(quantity.lower, quantity.value, quantity.upper)


@dataclass(frozen=True)
class _Ends:
    lower: float
    value: float
    upper: float


# ---- the default records ----------------------------------------------------------------------------------------------


def defaults_of(tree, *, file: str, source: str, table) -> tuple:
    """The default records of the program (S35, S36), sorted by construct, owner and slot."""
    lines = source.split("\n")
    tier = _program_tier(tree, table)
    constructs = _constructs(tree)
    out: list = []
    for row in table.top.values():
        if not row.built or _tier(row.tier) > tier:
            continue
        instances = [c for c in constructs if c.word.text == row.word]
        if row.once and not instances:
            out.extend(_records(row, tier, bound={}, stated=(), kind=None, owner=None, lines=lines))
            continue
        for construct in instances:
            bound = _bind(row, construct)
            if bound is None:
                continue
            owner = _owner(bound, lines) if "name" in bound else None
            stated = tuple(child.word.text for child in _children(construct))
            out.extend(_records(row, tier, bound=bound, stated=stated, kind=_kind(construct), owner=owner,
                                lines=lines))
            out.extend(_property_records(table, row, tier, construct, owner, lines))
    return tuple(sorted(out, key=lambda d: (d.construct, d.owner or "", d.slot)))


def _property_records(table, row, tier, construct, owner, lines) -> list:
    """The defaults of an owner's property rows that carry quantities (K8: a body's angle and omega), as records of the
    owner: each property's slots are read as the owner's slots, and the property's word stands for the owner's own."""
    stated = tuple(child.word.text for child in _children(construct))
    out = []
    for (owner_word, word), prop in table.properties.items():
        if owner_word != row.word or not prop.slots:
            continue
        if word in ("angle", "omega") and "shape" not in stated:
            continue  # E423: a body's angle and omega need a shape, so a body with none has no turning to default
        shim = SimpleNamespace(word=row.word, slots=prop.slots, tier=prop.tier)
        out.extend(_records(shim, tier, bound={}, stated=stated, kind=_kind(construct), owner=owner, lines=lines))
    return out


def _records(row, tier, *, bound, stated, kind, owner, lines) -> list:
    out = []
    for slot, spec in row.slots.items():
        if "default" not in spec or spec.get("assumption", "none") == "none":
            continue  # K2: a default that rests on no assumption records none
        if slot in bound or slot in stated:
            continue
        if _tier(spec.get("tier", row.tier)) > tier:
            continue
        if spec.get("kinds") and kind not in spec["kinds"]:
            continue
        value = spec["default"]
        if owner is None:
            sentence = f"{slot} {value}, the Scene's default"
        else:
            sentence = f"{owner}'s {slot} {value}, the default"
        out.append(Default(row.word, owner, slot, value, RANGE, spec["assumption"], sentence))
    return out
