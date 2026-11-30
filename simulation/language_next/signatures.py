"""Sprint B17 of docs/project/plans/language_spec.md (section 12.2): the matcher of the construct table (section 2.8, I6).

A form is a signature of section 2.8 read into a production: its word first, then literals (words, `=`, `,`), typed
holes `<...>`, `[ ]` for an option and `{ }` for a repetition; a hole `<word: a | b>` takes one of its word sequences.
derive() matches a form's phrase items, the phrase of the generic form (G8), in the form's order; each hole takes the
items it consumed. check() reports E220 (no form of the word derives the phrase), E221 (the word is no construct, with
the nearest construct word) and E222 (a block's property the word does not have), each from the construct table.

The matcher binds each hole to the items it takes. Naming the slot that a hole takes is left open: section 2.8 and
I6 write a hole as its type, and I6's example writes it as a named slot with its type in `slots`; not decided here.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from simulation.language_next import errors
from simulation.language_next.syntax import TokenKind

_PIECE = re.compile(r"\s*(<[^<>]*>|[\[\]{}=,]|[A-Za-z_][A-Za-z0-9_]*)")
_IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


class FormError(ValueError):
    """A form that is not a signature of section 2.8."""


@dataclass(frozen=True)
class Literal:
    """A word, or `=` or `,`, that the phrase must hold at its place."""

    text: str


@dataclass(frozen=True)
class Hole:
    """A typed hole: text is its notation as written; alternatives holds the word sequences of a `<word: ...>` hole."""

    text: str
    alternatives: tuple | None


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
    """A hole of the form and the phrase items it took, in the phrase's order."""

    hole: Hole
    items: tuple


def parse_form(text):
    """The form read from its text; FormError on a notation that section 2.8 does not give."""
    tokens = []
    pos = 0
    while text[pos:].strip():
        match = _PIECE.match(text, pos)
        if match is None:
            raise FormError(f"{text!r}: the character {text[pos:].lstrip()[0]!r} is in no signature of section 2.8")
        tokens.append(match.group(1))
        pos = match.end()
    elements, end = _sequence(tokens, 0, None, text)
    if end != len(tokens):
        raise FormError(f"{text!r}: the form ends before its last token")
    if not elements or not isinstance(elements[0], Literal) or not _IDENTIFIER.fullmatch(elements[0].text):
        raise FormError(f"{text!r}: a form begins with its construct word")
    return Form(text, elements[0].text, elements)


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
    content = token[1:-1].strip()
    if not content:
        raise FormError(f"{text!r}: an empty hole")
    if content.startswith("word:"):
        alternatives = tuple(tuple(alt.split()) for alt in content[len("word:"):].split("|"))
        for alt in alternatives:
            if not alt or not all(_IDENTIFIER.fullmatch(word) for word in alt):
                raise FormError(f"{text!r}: the alternatives of {token} are words")
        return Hole(content, alternatives)
    if "|" in content:
        raise FormError(f"{text!r}: {token} has a '|' outside a word hole")
    return Hole(content, None)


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


def _hole_ends(hole, items, pos):
    if hole.alternatives is None:
        if pos < len(items) and _holdable(items[pos]):
            yield pos + 1
        return
    for alt in hole.alternatives:
        if pos + len(alt) > len(items):
            continue
        if all(_text_of(items[pos + k]) == alt[k] for k in range(len(alt))):
            yield pos + len(alt)


def _derive(elements, items, pos):
    """Each way the elements derive items from pos, as (end, bound holes), in the order the form gives."""
    if not elements:
        yield pos, ()
        return
    head, rest = elements[0], elements[1:]
    if isinstance(head, Literal):
        if pos < len(items) and _text_of(items[pos]) == head.text:
            yield from _derive(rest, items, pos + 1)
    elif isinstance(head, Hole):
        for end in _hole_ends(head, items, pos):
            for stop, bound in _derive(rest, items, end):
                yield stop, (Bound(head, tuple(items[pos:end])),) + bound
    elif isinstance(head, Option):
        for end, bound in _derive(head.elements, items, pos):
            for stop, more in _derive(rest, items, end):
                yield stop, bound + more
        yield from _derive(rest, items, pos)
    elif isinstance(head, Repeat):
        for end, bound in _derive(head.elements, items, pos):
            if end == pos:
                continue
            for stop, more in _derive((head,) + rest, items, end):
                yield stop, bound + more
        yield from _derive(rest, items, pos)


def derive(form, items):
    """The holes of the form bound to the phrase items, when the form derives all of them; None otherwise."""
    items = tuple(items)
    for end, bound in _derive(form.elements[1:], items, 0):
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
    return tuple(parse_form(text) for text in row.forms)


def _match_forms(row, items):
    """The first form of the row that derives the items, with its bound holes; None when none does."""
    for form in _forms(row):
        bound = derive(form, items)
        if bound is not None:
            return form, bound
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
