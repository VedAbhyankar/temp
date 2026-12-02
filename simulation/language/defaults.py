"""The counts and the defaults of a program (sprint B20, docs/project/plans/language_spec.md sections 3.6, 3.8 and 12.2).

counts: the repeated-statement rules S50 to S56 and the label of a model error (S28), with E601 to E608 and E610 at their
spans, and E605 (S36), a required slot with no value and no default (counts).
defaults_of: the default records of S35 and S36, read from the construct table: each slot a row the program's tier
admits leaves unstated, where the slot has a default and an assumption (K2: a slot whose default rests on no assumption
records none; K1: the assumption stands on the slot). A once row the program leaves out records its settings; a row that
repeats records each instance's unstated slots, with the instance's owner (its body or path).
force_spans: the forces of S56 read from their lines, each start and end with its range (a start written with a range
keeps it), the spans the overlap check of E608 reads.

E601 is not reached: the parser refuses a second `scene` line with E200 (B11, tested there), so the tree holds one
header. A program's tier is its tier line (S51), or else the highest tier of the rows it uses (approximately S30's tier
needed: a planet's word carries no tier in the table, so `planet earth` adds nothing here).
"""

from __future__ import annotations

import re
from types import SimpleNamespace
from dataclasses import dataclass

from simulation.language import errors, evaluate, signatures
from simulation.language import syntax as S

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


def _span(file, span) -> errors.Span:
    last = span.end_col if span.end_line == span.start_line else span.start_col
    return errors.Span(file, span.start_line, span.start_col, last)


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
    return _slice(lines, _join(items[0].span, items[-1].span))


def _join(first, last) -> S.Span:
    return S.Span(first.start_line, first.start_col, last.end_line, last.end_col)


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


def counts(tree, *, file: str, source: str, table) -> list:
    """The count errors of a program: E602, E603, E604 (a scene with no stop, at its last line), E605, E606, E607, E608
    and E610, each at its span with the words of the error table (S50 to S56, S28)."""
    lines = source.split("\n")
    statements = [s.alternative for s in tree.body.statements]
    found: list = []

    tiers = [a for a in statements if isinstance(a, S.Tier)]
    for extra in tiers[1:]:
        found.append(errors.Error("E602", _span(file, extra.span), "the program has a second tier line", "keep one"))
    stops = [a for a in statements if isinstance(a, S.Stop)]
    for extra in stops[1:]:
        found.append(errors.Error("E603", _span(file, extra.span), "the program has a second stop", "keep one"))
    if isinstance(tree.body, S.SceneFile) and not stops:
        last = max(i for i, line in enumerate(lines, 1) if line.strip())
        found.append(errors.Error(
            "E604", errors.Span(file, last, 1, len(lines[last - 1].rstrip())),
            "the program has no stop, so its run would go on to the run's limit of 2 000 000 steps (A0.33).",
            "write stop at a time, such as stop at 3 s, or stop when a watch fires."))

    films = [a for a in statements if isinstance(a, S.Film)]
    for extra in films[1:]:
        found.append(errors.Error("E611", _span(file, extra.span), "the program has a second film line", "keep one"))

    labels: set = set()
    for model in statements:
        if isinstance(model, S.ModelError):
            if model.label.text in labels:
                found.append(errors.Error("E610", _span(file, model.span),
                                          f"the model error {model.label.text} is stated twice", "one line a label"))
            labels.add(model.label.text)

    settings: set = set()
    for construct in _constructs(tree):
        row = table.top.get(construct.word.text)
        if row is None:
            continue
        if row.once:
            if construct.word.text in settings:
                found.append(errors.Error("E606", _span(file, construct.word.span),
                                          f"the setting {construct.word.text} is stated twice", "keep one"))
            settings.add(construct.word.text)
        bound = _bind(row, construct)
        if bound is None:
            continue  # E220 is the matcher's (signatures.check)
        for name, slot in row.slots.items():
            if not slot.get("required") or "default" in slot or name in bound or name in signatures.hole_names(row):
                continue
            if slot.get("kinds") and _kind(construct) not in slot["kinds"]:
                continue
            if any(child.word.text == name for child in _children(construct)):
                continue
            found.append(errors.Error(
                "E605", _span(file, construct.word.span), f"{name} of {construct.word.text} has no value and no default",
                f"write the value of {name}"))
        found.extend(_repeated_properties(construct, file, lines, table))

    found.extend(_overlapping_forces(force_spans(tree, file=file, source=source), file))
    return found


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
            found.append(errors.Error("E607", _span(file, child.word.span), f"{owner} has two {word} lines", "keep one"))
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


def force_spans(tree, *, file: str, source: str) -> list:
    """The forces of the program read from their lines (S56): `force NAME on BODY = VALUE from START [to END]`. A force
    whose from-to phrase is not as written (no `to`, or no `from`) is left out."""
    lines = source.split("\n")
    out = []
    for construct in _constructs(tree):
        if construct.word.text == _FORCE:
            span = _force(construct, file, lines)
            if span is not None:
                out.append(span)
    return out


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
