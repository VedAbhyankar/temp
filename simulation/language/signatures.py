"""Sprint B17 of docs/project/plans/language_spec.md (section 12.2): the matcher of the construct table (section 2.8, I6).

A form is a signature of the table's file read into a production: its word first, then literals (words, `=`, `,`),
holes and `[ ]` for an option and `{ }` for a repetition. In the file a hole names its slot (`<start>`), and the slot's
type stands in the row's `slots` (I6); the signatures of section 2.8 are the same forms written by slot type, which is
the manual's notation; the file names the slot. A slot whose type begins `word:` takes one of the word sequences the type lists
(`word: explicit_euler | velocity_verlet`); every other slot takes one phrase item. A word is one identifier (note 161):
a word slot takes one token, and the old two-word spelling `velocity verlet` is E225, found by check.py. The matcher
checks no type: that is B18a's.

derive() matches a form's phrase items, the phrase of the generic form (G8), in the form's order, and binds each hole
to the items it took, by its slot's name. check() reports E220 (no form of the word derives the phrase), E221 (the word
is no construct, with the nearest construct word) and E222 (a block's property the word does not have), each from the
construct table.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from simulation.language import errors
from simulation.language.syntax import TokenKind

_PIECE = re.compile(r"\s*(<[^<>]*>|[\[\]{}=,]|[A-Za-z_][A-Za-z0-9_]*)")
_IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
_WORD_TYPE = "word:"


class FormError(ValueError):
    """A form that is not a signature of the table's notation."""


@dataclass(frozen=True)
class Literal:
    """A word, or `=` or `,`, that the phrase must hold at its place."""

    text: str


@dataclass(frozen=True)
class Hole:
    """A hole: the name of its slot in the row's `slots`."""

    name: str


@dataclass(frozen=True)
class Option:
    """`[ ... ]`: its elements, or nothing."""

    elements: tuple


@dataclass(frozen=True)
class Repeat:
    """`{ ... }`: its elements, zero or more times."""

    elements: tuple


@dataclass(frozen=True)
class Form:
    """One signature: its text, its word (the first element) and all its elements, the word included."""

    text: str
    word: str
    elements: tuple


@dataclass(frozen=True)
class Bound:
    """A hole, by its slot's name, and the phrase items it took, in the phrase's order."""

    name: str
    items: tuple


def parse_form(text):
    """The form read from its text; FormError on a notation the table does not give."""
    tokens = []
    pos = 0
    while text[pos:].strip():
        match = _PIECE.match(text, pos)
        if match is None:
            raise FormError(f"{text!r}: the character {text[pos:].lstrip()[0]!r} is in no form of the table")
        tokens.append(match.group(1))
        pos = match.end()
    elements, end = _sequence(tokens, 0, None, text)
    if end != len(tokens):
        raise FormError(f"{text!r}: the form ends before its last token")
    if not elements or not isinstance(elements[0], Literal) or not _IDENTIFIER.fullmatch(elements[0].text):
        raise FormError(f"{text!r}: a form begins with its construct word")
    names = [hole.name for hole in _holes(elements)]
    if len(set(names)) != len(names):
        raise FormError(f"{text!r}: a slot is named twice")
    return Form(text, elements[0].text, elements)


def _holes(elements):
    for element in elements:
        if isinstance(element, Hole):
            yield element
        elif isinstance(element, (Option, Repeat)):
            yield from _holes(element.elements)


def _sequence(tokens, i, closer, text):
    elements = []
    while i < len(tokens):
        token = tokens[i]
        if token == closer:
            return tuple(elements), i + 1
        if token in ("]", "}"):
            raise FormError(f"{text!r}: {token!r} closes nothing")
        if token == "[":
            inner, i = _sequence(tokens, i + 1, "]", text)
            elements.append(Option(inner))
        elif token == "{":
            inner, i = _sequence(tokens, i + 1, "}", text)
            elements.append(Repeat(inner))
        elif token.startswith("<"):
            elements.append(_hole(token, text))
            i += 1
        else:
            elements.append(Literal(token))
            i += 1
    if closer is not None:
        raise FormError(f"{text!r}: the bracket for {closer!r} is never closed")
    return tuple(elements), i


def _hole(token, text):
    name = token[1:-1].strip()
    if not _IDENTIFIER.fullmatch(name):
        raise FormError(f"{text!r}: {token} is no slot's name; a hole names its slot, as in <start>")
    return Hole(name)


def word_alternatives(slot_type):
    """The words a slot's type lists (`word: a | b_c`), each as a one-item tuple, or None for a slot that takes one
    item. A word is one identifier (note 161): a listed word of two words is a FormError."""
    if not slot_type.startswith(_WORD_TYPE):
        return None
    alternatives = tuple(tuple(alt.split()) for alt in slot_type[len(_WORD_TYPE):].split("|"))
    if any(len(alt) != 1 or not _IDENTIFIER.fullmatch(alt[0]) for alt in alternatives):
        raise FormError(f"the type {slot_type!r} lists a word that is no one identifier")
    return alternatives


def _text_of(item):
    if item.expression is not None:
        return None
    if item.word is not None:
        return item.word.text
    if item.connective is not None:
        return item.connective.text
    return None


def _punctuation(item):
    return item.connective is not None and item.connective.kind in (TokenKind.COMMA, TokenKind.EQUALS)


def _holdable(item):
    if item.expression is not None or item.word is not None:
        return True
    return item.connective is not None and not _punctuation(item)


def _hole_ends(alternatives, items, pos):
    if alternatives is None:
        if pos < len(items) and _holdable(items[pos]):
            yield pos + 1
        return
    for alt in alternatives:
        if pos + len(alt) > len(items):
            continue
        if all(_text_of(items[pos + k]) == alt[k] for k in range(len(alt))):
            yield pos + len(alt)


def _derive(elements, items, pos, word_slots):
    """Each way the elements derive items from pos, as (end, bound holes), in the order the form gives."""
    if not elements:
        yield pos, ()
        return
    head, rest = elements[0], elements[1:]
    if isinstance(head, Literal):
        if pos < len(items) and _text_of(items[pos]) == head.text:
            yield from _derive(rest, items, pos + 1, word_slots)
    elif isinstance(head, Hole):
        for end in _hole_ends(word_slots.get(head.name), items, pos):
            for stop, bound in _derive(rest, items, end, word_slots):
                yield stop, (Bound(head.name, tuple(items[pos:end])),) + bound
    elif isinstance(head, Option):
        for end, bound in _derive(head.elements, items, pos, word_slots):
            for stop, more in _derive(rest, items, end, word_slots):
                yield stop, bound + more
        yield from _derive(rest, items, pos, word_slots)
    elif isinstance(head, Repeat):
        for end, bound in _derive(head.elements, items, pos, word_slots):
            if end == pos:
                continue
            for stop, more in _derive((head,) + rest, items, end, word_slots):
                yield stop, bound + more
        yield from _derive(rest, items, pos, word_slots)


def derive(form, items, word_slots=None):
    """The holes of the form, bound by slot name to the phrase items, when the form derives all of them; None
    otherwise. word_slots maps a slot's name to its word sequences (word_alternatives); a slot absent from it takes
    one item."""
    items = tuple(items)
    for end, bound in _derive(form.elements[1:], items, 0, word_slots or {}):
        if end == len(items):
            return bound
    return None


def _distance(a, b):
    previous = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        current = [i]
        for j, cb in enumerate(b, 1):
            current.append(min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + (ca != cb)))
        previous = current
    return previous[-1]


def nearest_word(word, words):
    """The word of `words` at the least edit distance from `word`; ties go to the earlier in alphabetical order."""
    candidates = sorted(words)
    if not candidates:
        return None
    return min(candidates, key=lambda other: (_distance(word, other), other))


def _span(file, span):
    last = span.end_col if span.end_line == span.start_line else span.start_col
    return errors.Span(file, span.start_line, span.start_col, last)


def _forms(row):
    """The row's forms, read; FormError when a hole names no slot of the row."""
    forms = []
    for text in row.forms:
        form = parse_form(text)
        for hole in _holes(form.elements):
            if hole.name not in row.slots:
                raise FormError(f"{row.where}: the form {text!r} holds the slot {hole.name!r}, which the row's "
                                f"slots do not name")
        forms.append(form)
    return forms


def _word_slots(row):
    return {name: word_alternatives(slot["type"]) for name, slot in row.slots.items()
            if word_alternatives(slot["type"]) is not None}


def _match_forms(row, items):
    """The first form of the row that derives the items, with its bound holes; None when none does."""
    word_slots = _word_slots(row)
    for form in _forms(row):
        bound = derive(form, items, word_slots)
        if bound is not None:
            return form, bound
    return None


def hole_names(row):
    """The names of the holes of every form of the row (K6): a required slot that a form holds is bound by the form
    the phrase derives, so the count check skips it."""
    return {hole.name for form in _forms(row) for hole in _holes(form.elements)}


def form_index(row, items):
    """The index of the first form of the row that derives the items (K6), or None when none does."""
    word_slots = _word_slots(row)
    for index, form in enumerate(_forms(row)):
        if derive(form, items, word_slots) is not None:
            return index
    return None


def check(construct, table, file):
    """The errors of one construct against the construct table: E221 for a word that is no construct, E220 for a
    phrase no form derives (its block is not checked then), E222 for a block's property its word does not have."""
    word = construct.word.text
    row = table.top.get(word)
    if row is None:
        near = nearest_word(word, table.top)
        help_text = f"the nearest construct word is {near}" if near else "the table holds no construct"
        return [errors.Error("E221", _span(file, construct.word.span), f"{word} is no construct of the language",
                             help_text)]
    if _match_forms(row, construct.phrase.items) is None:
        return [_no_form(word, row, construct.phrase.span, file)]
    found = []
    if construct.block is not None:
        for child in construct.block.constructs:
            found.extend(_check_property(child, row, table, file))
    return found


def _no_form(word, row, span, file):
    return errors.Error("E220", _span(file, span), f"the phrase matches no form of {word}",
                        f"{word}'s forms: " + "; ".join(row.forms))


def _check_property(child, owner, table, file):
    word = child.word.text
    prop = table.properties.get((owner.word, word))
    if prop is None:
        listed = ", ".join(owner.block) if owner.block else "none"
        return [errors.Error("E222", _span(file, child.word.span), f"a {owner.word} has no property {word}",
                             f"{owner.word}'s properties: {listed}")]
    if _match_forms(prop, child.phrase.items) is None:
        return [_no_form(word, prop, child.phrase.span, file)]
    found = []
    if child.block is not None:
        for grandchild in child.block.constructs:
            found.extend(_check_property(grandchild, prop, table, file))
    return found
