"""The tiers, the bends and the axes of a program (sprint B19; rules S30 to S34 of docs/project/plans/language_spec.md).

S30: each construct, each word of a word slot, each property, each function and each bend carries the tier it needs,
read from the construct table (tables/constructs), the function table (tables/functions.toml) and the registry of bends
(simulation.universe.BENDS). The tier a program needs is the latest of them, read against physics/tiers.py's LABELS. A
stated tier that is no label is E501; each construct above a stated tier is E502 at its span. S31: with a planet, the
mass's tier and the tier of a stated axes count above one are not needed. S33: a bend names a registered assumption
(E503, which lists the bendable ids) and its phrase has the form the registry gives (E504). S34: the program's vectors
have one count of components (E419); a stated axes equals that count (E420); a view suits the axes (E422).

A vector is a grouping of two or more expressions, or a call of a function whose result is V(n, ...) in the function
table. A scene with no vector has one axis, and a stated axes count stands for the scene where no vector is written.
"""

from __future__ import annotations

import dataclasses
import re
from dataclasses import dataclass
from functools import lru_cache

from physics import tiers as ladder
from simulation.language import errors, signatures, tables
from simulation.language import syntax as S

VIEWS = {"vertical": (1, 2), "horizontal": (1, 2), "plane": (2, 4), "solid": (3,)}  # S34, B40b; systems shows any scene; a plane draws the first two axes of four (FOUR_AXES_ORBITS)
ALWAYS_VIEW = "systems"
PLANET_OFF = ("none", "")
_NUMBER = r"[+-]?[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?"
_END = rf"{_NUMBER}(?: \S+)?"
_RANGE = re.compile(rf"{_END} to {_END}")
_PLAIN = re.compile(_NUMBER)
_QUANTITY = re.compile(rf"{_NUMBER} \S+")
_WORD = re.compile(r"[A-Za-z_][A-Za-z_0-9]*")
_VECTOR_RESULT = re.compile(r"V\(([0-9]+),")
_DIGITS = re.compile(r"[0-9]+")
_BENDABLE_SHOWN = 6
_E419_HELP = "write every vector with the scene's axes: (0, 0) m in a plane, or a vector of 3 for space."


@dataclass(frozen=True)
class Checked:
    """The errors of the tiers, bends and axes (E1); the tier the program needs (S30), the tier it stands on (the stated
    tier, or the needed one with none), its axes (S34); and what the checker leaves undecided, as the messages say."""

    errors: tuple
    needed: str
    tier: str
    axes: int
    undecided: tuple = ()


@dataclass(frozen=True)
class _Need:
    """One tier a span needs: the tier, its assumption, the text it is named by (E502's C) and the span it is at."""

    tier: str
    assumption: str
    subject: str
    span: S.Span


@lru_cache(maxsize=1)
def _bends() -> dict:
    """The registry of bends. Importing simulation.presets registers each tier's bends (universe.register_bend)."""
    from simulation import presets  # noqa: F401  (the import is the registration)
    from simulation import universe

    return universe.BENDS


def _listed(words) -> str:
    """Words in a list: "a", "a or b", "a, b or c"."""
    words = list(words)
    return " or ".join(words) if len(words) <= 2 else ", ".join(words[:-1]) + " or " + words[-1]


def _numeric_key(assumption: str) -> tuple:
    return tuple(int(part) for part in _DIGITS.findall(assumption))


def _bendable_ids() -> list:
    """The bendable ids in the order of the ladder, each tier's ids by their numbers (T6)."""
    bends = _bends()
    return sorted(bends, key=lambda key: (ladder.position(bends[key].tier), _numeric_key(key)))


def _distance(a: str, b: str) -> int:
    """The Levenshtein distance of two labels."""
    previous = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        current = [i]
        for j, y in enumerate(b, 1):
            current.append(min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + (x != y)))
        previous = current
    return previous[-1]


def _nearest_labels(label: str) -> str:
    """The three labels nearest to a text that is no label, in the ladder's order."""
    ranked = sorted(range(len(ladder.LABELS)), key=lambda i: (_distance(label, ladder.LABELS[i]), i))[:3]
    return ", ".join(ladder.LABELS[i] for i in sorted(ranked))


def _nodes(value):
    """Every syntax node under value, depth first."""
    if isinstance(value, (tuple, list)):
        for item in value:
            yield from _nodes(item)
    elif dataclasses.is_dataclass(value) and not isinstance(value, type):
        yield value
        for field in dataclasses.fields(value):
            yield from _nodes(getattr(value, field.name))


def _text(lines, span: S.Span) -> str:
    """The text a span covers, read from the source lines; a span over several lines is read from its first line."""
    line = lines[span.start_line - 1]
    if span.start_line == span.end_line:
        return line[span.start_col - 1: span.end_col].strip()
    return line[span.start_col - 1:].strip()


def _err_span(file: str, lines, span: S.Span, label: str | None = None) -> errors.Span:
    """The error record's span of a syntax span: its line, its first and last columns, and a label."""
    last = span.end_col if span.end_line == span.start_line else len(lines[span.start_line - 1])
    return errors.Span(file, span.start_line, span.start_col, last, label)


def _phrase_span(node: S.Construct) -> S.Span:
    """The span a construct's phrase covers, or its word where the phrase is empty."""
    return node.phrase.span if node.phrase.items else node.word.span


class _Stance:
    """The walk of one program: its needs, its vectors, its stated axes, its view and its bends."""

    def __init__(self, tree, file: str, lines: list, table):
        self.file, self.lines = file, lines
        self.table = table
        self.functions = tables.load(1).functions
        self.found: list = []
        self.needs: list = []
        self.statements = [statement.alternative for statement in tree.body.statements]
        self.tree = tree
        self.planet_on = self._planet_on()
        self.stated_axes, self.axes_span = self._stated_axes()

    def error(self, code, span, message, help_text, secondary=()):
        self.found.append(errors.Error(code, span, message, help_text, tuple(secondary)))

    def need(self, tier, assumption: str, subject: str, span: S.Span) -> None:
        """A span that needs a tier; the tier is a label of the ladder (the registry's bends give whole numbers)."""
        self.needs.append(_Need(ladder.key(tier), assumption, subject, span))

    def _constructs(self):
        return [statement for statement in self.statements if isinstance(statement, S.Construct)]

    def _phrase_text(self, node: S.Construct) -> str:
        return _text(self.lines, node.phrase.span) if node.phrase.items else ""

    def _planet_on(self) -> bool:
        """A scene that stands on a planet other than none (S31)."""
        for node in self._constructs():
            if node.word.text == "planet" and self._phrase_text(node) not in PLANET_OFF:
                return True
        return False

    def _stated_axes(self):
        """The count of the axes line and its span, or (None, None) where no axes line gives a whole number."""
        for node in self._constructs():
            if node.word.text == "axes" and node.phrase.items and node.phrase.items[0].expression is not None:
                expression = node.phrase.items[0].expression
                written = _text(self.lines, expression.span)
                if _DIGITS.fullmatch(written):
                    return int(written), expression.span
        return None, None

    def constructs(self) -> None:
        """The tiers of the top-level constructs, their words, their properties and their functions (S30)."""
        for node in self._constructs():
            row = self.table.top.get(node.word.text)
            if row is None:
                continue
            subject = f"{node.word.text} {self._phrase_text(node)}".strip()
            span = _phrase_span(node)
            if row.form_tiers:  # K6: the matched form's tier (restitution's pair and number forms)
                index = signatures.form_index(row, node.phrase.items)
                if index is not None:
                    self.need(*row.need_of(index), subject, span)
            elif row.tier:
                self.need(row.tier, row.assumption, subject, span)
            phrase = self._phrase_text(node)
            for slot in row.slots.values():
                words = slot.get("words", {})
                if phrase in words:
                    self.need(words[phrase]["tier"], words[phrase]["assumption"], subject, span)
            if node.block is not None:
                for child in node.block.constructs:
                    self._property(row, child)
            if node.word.text == "axes" and self.stated_axes is not None and self.stated_axes > 1 and not self.planet_on:
                self.need("1", "A1.14", subject, span)  # a count above one needs Tier 1 (A1.14, tier00.toml's note)

    def _property(self, row, child: S.Construct) -> None:
        word = child.word.text
        if self.planet_on and word == "mass":
            return  # S31: the planet's pull is the ground, and a planet's bodies need no tier for their mass
        subject = f"{word} {self._phrase_text(child)}".strip()
        span = _phrase_span(child)
        prop = self.table.properties.get((row.word, word))
        slot = row.slots.get(word, {})
        if prop is not None and prop.tier:
            self.need(prop.tier, prop.assumption, subject, span)
        if "tier" in slot:
            self.need(slot["tier"], slot.get("assumption", "none"), subject, span)
        words = slot.get("words", {})
        phrase = self._phrase_text(child)
        if phrase in words:
            self.need(words[phrase]["tier"], words[phrase]["assumption"], subject, span)

    def functions_and_vectors(self):
        """Every call of a function of the table (S30), and every vector (S34): a grouping of two or more expressions,
        or a call whose result is V(n, ...)."""
        vectors = []
        exempt = self._tuple_members()
        for node in _nodes(self.tree):
            if not isinstance(node, S.Primary):
                continue
            if node.items and len(node.items) >= 2 and node.span not in exempt:
                vectors.append((len(node.items), node.span))
            if node.name is not None and node.arguments is not None and node.name.text in self.functions:
                row = self.functions[node.name.text]
                self.need(row.tier, row.assumption, _text(self.lines, node.span), node.span)
                match = _VECTOR_RESULT.match(row.result)
                if match:
                    vectors.append((int(match.group(1)), node.span))
        return sorted(vectors, key=lambda vector: (vector[1].start_line, vector[1].start_col))

    def _tuple_members(self) -> set:
        """The spans of the primaries written in a tuple slot (`stretches (1.0 s, 20.0 m/s)`, K23): a tuple of a list is
        no vector of the scene's axes, so S34 does not count its members."""
        words = set()
        for row in self.table.top.values():
            words.update(name for name, spec in row.slots.items() if spec["type"].startswith(("tuples ", "floats ")))
        spans = set()
        for node in _nodes(self.tree):
            if isinstance(node, S.Construct) and node.word.text in words:
                spans.update(inner.span for inner in _nodes(node.phrase) if isinstance(inner, S.Primary))
        return spans

    def bends(self) -> None:
        """Each bend names a registered assumption (E503) and has its form (E504); each needs its tier (S33)."""
        bends = _bends()
        for statement in self.statements:
            if not isinstance(statement, S.Bend):
                continue
            key = statement.assumption.text
            if key not in bends:
                self.error(
                    "E503", _err_span(self.file, self.lines, statement.assumption.span),
                    f"{key} is no assumption a scene may bend.",
                    f"the bendable assumptions are {', '.join(_bendable_ids()[:_BENDABLE_SHOWN])}, ...; "
                    "python tools/world.py bends lists each with its statement and its value.",
                )
                continue
            bend = bends[key]
            self.need(bend.tier, key, f"bend {key}", statement.assumption.span)
            if bend.kind == "per axis":
                continue  # undecided: the per-axis form is not read yet (see the report)
            text = _text(self.lines, statement.phrase.span)
            if not self._fits(bend, text):
                form = self._form(bend)
                self.error(
                    "E504", _err_span(self.file, self.lines, statement.phrase.span),
                    f"the bend of {key} takes {form}; found {self._found(text)}.",
                    f"write {key}'s value as {form}.",
                )

    @staticmethod
    def _fits(bend, text: str) -> bool:
        if bend.kind == "range":
            return bool(_RANGE.fullmatch(text))
        if bend.kind == "switch":
            return text in ("on", "off")
        if bend.kind == "choice":
            return text in bend.choices
        if bend.kind == "number":
            return bool(_QUANTITY.fullmatch(text) if bend.unit else _PLAIN.fullmatch(text))
        return True

    @staticmethod
    def _form(bend) -> str:
        if bend.kind == "range":
            return "a range, L to U"
        if bend.kind == "switch":
            return "a switch, on or off"
        if bend.kind == "choice":
            if all(_PLAIN.fullmatch(word) for word in bend.choices):
                return f"a count, one of {_listed(bend.choices)}"
            return f"a word, one of {_listed(bend.choices)}"
        return f"a quantity in {bend.unit}" if bend.unit else "a plain number"

    @staticmethod
    def _found(text: str) -> str:
        if _RANGE.fullmatch(text):
            kind = "a range"
        elif text in ("on", "off"):
            kind = "a switch"
        elif _PLAIN.fullmatch(text):
            kind = "a number"
        elif _QUANTITY.fullmatch(text):
            kind = "a quantity"
        elif _WORD.fullmatch(text):
            kind = "a word"
        else:
            kind = "a phrase"
        return f"{kind}, {text}"

    def tier_statement(self) -> str | None:
        """The stated tier, or None: a label that is no label of the ladder is E501 (S30)."""
        labels = [statement for statement in self.statements if isinstance(statement, S.Tier)]
        if not labels:
            return None
        label = labels[0].label
        key = ladder.key(label.text)
        if key in ladder.LABELS:
            return key
        self.error(
            "E501", _err_span(self.file, self.lines, label.span),
            f"{label.text} is no tier of the ladder.",
            f"the nearest labels: {_nearest_labels(key)}.",
        )
        return None

    def tier_needs(self, stated: str | None) -> str:
        """The tier the program needs, and E502 at each construct above the stated tier (S30)."""
        by_span: dict = {}
        for need in self.needs:
            span = (need.span.start_line, need.span.start_col, need.span.end_line, need.span.end_col)
            if span not in by_span or ladder.position(need.tier) > ladder.position(by_span[span].tier):
                by_span[span] = need
        unique = sorted(by_span.values(), key=lambda n: (n.span.start_line, n.span.start_col))
        needed = max((need.tier for need in unique), key=ladder.position, default="0")
        if stated is not None:
            for need in unique:
                if ladder.position(need.tier) > ladder.position(stated):
                    self.error(
                        "E502", _err_span(self.file, self.lines, need.span),
                        f"this scene stands on Tier {stated}, and {need.subject} needs Tier {need.tier} "
                        f"({need.assumption}).",
                        f"write tier {need.tier}, or leave {need.subject} out.",
                    )
        return needed

    def axes(self, vectors) -> int:
        """The program's axes, N (S34): one count for every vector, E419 where they differ, E420 where a stated count
        differs from them. A program with no vector has one axis unless its axes line says otherwise."""
        counts = {count for count, _ in vectors}
        if len(counts) > 1:
            first_count, first_span = vectors[0]
            secondary = [
                _err_span(self.file, self.lines, span, f"{count} components")
                for count, span in vectors[1:] if count != first_count
            ]
            self.error(
                "E419", _err_span(self.file, self.lines, first_span, f"{first_count} components"),
                "the program's vectors have different counts of components.", _E419_HELP, secondary,
            )
            return self.stated_axes or 1
        derived = counts.pop() if counts else None
        if derived is not None and self.stated_axes is not None and self.stated_axes != derived:
            self.error(
                "E420", _err_span(self.file, self.lines, self.axes_span, f"{self.stated_axes} axes"),
                f"the program states {self.stated_axes} axes, and its vectors have {derived} components.",
                f"write axes {derived}, the count its vectors have, or vectors of {self.stated_axes} components.",
                [_err_span(self.file, self.lines, vectors[0][1], f"{derived} components")],
            )
        if self.stated_axes is not None:
            return self.stated_axes
        return derived or 1

    def views(self, axes: int) -> None:
        """A view that does not show a scene of the axes (E422, S34)."""
        header = getattr(self.tree.body, "header", None)
        annotations = getattr(header, "annotations", None)
        if annotations is None:
            return
        for node in annotations.constructs:
            if node.word.text != "view" or not node.phrase.items or node.phrase.items[0].word is None:
                continue
            word = node.phrase.items[0].word
            if word.text not in VIEWS or axes in VIEWS[word.text]:
                continue
            shows = [view for view, counts in VIEWS.items() if axes in counts] + [ALWAYS_VIEW]
            self.error(
                "E422", _err_span(self.file, self.lines, word.span),
                f"the view {word.text} does not show a scene of {axes} axes.",
                f"the views for {axes} axes: {_listed(shows)}.",
            )


def check(tree, *, file: str = "program.scene", source: str, table=None) -> Checked:
    """The tiers, bends and axes of a parsed program (tree is the File of parser.parse_program), with its source text.

    table is the construct table (tables.load_constructs by default)."""
    lines = source.split("\n")
    stance = _Stance(tree, file, lines, table if table is not None else tables.load_constructs())
    stated = stance.tier_statement()
    stance.constructs()
    vectors = stance.functions_and_vectors()
    stance.bends()
    axes = stance.axes(vectors)
    needed = stance.tier_needs(stated)
    stance.views(axes)
    found = sorted(stance.found, key=errors.sort_key)
    return Checked(tuple(found), needed, stated or needed, axes)
