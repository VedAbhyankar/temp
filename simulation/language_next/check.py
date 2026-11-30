"""Sprint B18a of docs/project/plans/language_spec.md (section 12.2): the types of the slots of a construct.

check(tree, ...) walks a parsed program. Each construct is matched to its row of the construct table (signatures.py,
B17); each value written in a slot is typed against the slot's type (S18):

- a count (S14) is a whole number with no unit: a decimal, a quantity or an expression is E412;
- a quantity (S18) has its unit's dimension and angle exponent: otherwise E401, with both types written as units;
- a vector (S18) takes V(n, D, k) for the scene's n (the program's `axes`, one unless it says otherwise, B16), and on
  a line, in one axis, Q(D, k); in two or three axes it also takes Q(D, k), the place along x;
- a switch (S15) takes on or off (E418); a word slot takes one of its words (E413), found by reading the phrase's
  words against each form with the word slots open, so the error names the words the slot lists;
- a block's properties are checked against the owner's slots first (K2's ruling, I6), then against the property rows
  of the table, and a property neither holds is E222.

A call's arguments are counted and named against the function table (S17). The spec gives no code for a wrong count
or name, so those are reported in `undecided`, and no error is raised. A value the evaluator leaves undecided (a name: names
are typed by no slot yet, or a case the specification does not decide) is also in `undecided` and refuses nothing.
The phrase no form derives is E220 (signatures.py), and a construct with no row is E221.

Types are read from the strings of the table's `type` fields: `count`, `quantity U`, `vector U` (U a unit of the unit
table, its exponents read with the product of its powers), `quantity angle`, `word: a | b`, `switch`. Any other type
(`text`, `ref body`) is not checked here and is not undecided either: it has no row of its own yet.
"""

from __future__ import annotations

import dataclasses
import re
from dataclasses import dataclass

from mathematics.quantity import Dimension
from simulation.language_next import errors, evaluate, signatures, syntax as S, tables, types
from simulation.language_next.syntax import TokenKind

_INTEGER = re.compile(r"[0-9]+")
_DECIMAL = re.compile(r"[0-9]*\.[0-9]+([eE][+-]?[0-9]+)?|[0-9]+[eE][+-]?[0-9]+")
_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
_LEADING_NUMBER = re.compile(r"[0-9]+(\.[0-9]+)?")
_UNIT_PART = re.compile(r"[A-Za-z_]+(?:\^-?[0-9]+)?")
_SWITCH_WORDS = (("on",), ("off",))
_ANGLE_WORD = "angle"


@dataclass(frozen=True)
class Checked:
    """The errors of the slots and the calls (E1), and what the checker leaves undecided, as the messages say."""

    errors: tuple
    undecided: tuple


@dataclass(frozen=True)
class SlotType:
    """A slot's type read from its table string: kind is count, quantity, vector, word, switch or untyped; quantity
    holds a QuantityType (a vector's component type); words holds the word sequences of a word or switch slot."""

    kind: str
    quantity: object = None
    words: tuple = ()


def _unit_type(text: str, units: dict):
    """The type of a unit written in a table string: `m^3/s^2`, `m rad/s`, `1/s`, `kg`, or `angle` (Q(1, 1))."""
    if text == _ANGLE_WORD:
        return types.QuantityType(Dimension(), 1)
    numerator, _, denominator = text.partition("/")
    exponents = [0, 0, 0, 0, 0]  # mass, length, time, current, temperature (the order of tables.DIMENSIONS)
    angle = 0
    for part, sign in ((numerator, 1), (denominator, -1)):
        for token in _UNIT_PART.findall(part):
            name, _, power = token.partition("^")
            power = sign * (int(power) if power else 1)
            if name not in units:
                raise ValueError(f"the slot type {text!r} names the unit {name!r}, which the unit table does not hold")
            row = units[name]
            exponents = [e + power * r for e, r in zip(exponents, row.exponents)]
            angle += power * row.angle
    mass, length, time, current, temperature = exponents
    return types.QuantityType(Dimension(length, time, mass=mass, temperature=temperature, current=current), angle)


def slot_type(text: str, units: dict) -> SlotType:
    """A slot's type, read from its string of the table (see the module's text)."""
    if text == "count":
        return SlotType("count")
    if text == "switch":
        return SlotType("switch", words=_SWITCH_WORDS)
    if text.startswith("quantity "):
        return SlotType("quantity", quantity=_unit_type(text[len("quantity "):], units))
    if text.startswith("vector "):
        return SlotType("vector", quantity=_unit_type(text[len("vector "):], units))
    if text.startswith(signatures._WORD_TYPE):
        return SlotType("word", words=signatures.word_alternatives(text))
    return SlotType("untyped")


def _article(name: str) -> str:
    return "an" if name[0].lower() in "aeioux" else "a"


def _listed(words) -> str:
    texts = [" ".join(alt) for alt in words]
    if len(texts) == 1:
        return texts[0]
    return ", ".join(texts[:-1]) + " and " + texts[-1]


def _dimensionless(t) -> bool:
    return t.dimension == Dimension() and t.angle == 0


def _unit_of(t) -> str:
    """The unit a quantity type is written in (the messages' `in U`); an angle is written in rad."""
    return t.text()


class _Checker:
    def __init__(self, file, sources, env, table, units, functions, axes):
        self.file = file
        self.sources = sources
        self.env = env
        self.table = table
        self.units = units
        self.functions = functions
        self.axes = axes
        self.found: list = []
        self.undecided: list = []

    # ---- positions and typing -----------------------------------------------------------------------------------

    def span(self, node_span) -> errors.Span:
        last = node_span.end_col if node_span.end_line == node_span.start_line else node_span.start_col
        return errors.Span(self.file, node_span.start_line, node_span.start_col, last)

    def text(self, node_span) -> str:
        line = self.sources[self.file][node_span.start_line - 1]
        return line[node_span.start_col - 1: node_span.end_col]

    def outcome(self, expr):
        try:
            return evaluate.expression(expr, file=self.file, sources=self.sources, env=self.env)
        except types.Undecided as why:
            self.undecided.append(str(why))
            return None

    def error(self, code, node_span, message, help_text):
        self.found.append(errors.Error(code=code, primary=self.span(node_span), message=message, help=help_text))

    # ---- the slots ----------------------------------------------------------------------------------------------

    def value(self, name: str, slot: SlotType, expr):
        """One expression written in a slot of kind count, quantity or vector."""
        if slot.kind == "count":
            return self.count(name, expr)
        result = self.outcome(expr)
        if result is None:
            return
        if result.type is types.ERROR:
            self.found.extend(result.errors)
            return
        if slot.kind == "quantity":
            if result.type == slot.quantity:
                return
            return self.mismatch(name, expr, result, slot.quantity, axes=1)
        if slot.kind == "vector":
            # S18: V(n, D, k) of the scene's n; Q(D, k) also, the place along x (on a line it is the only form).
            if isinstance(result.type, types.VectorType):
                if result.type.n == self.axes and result.type.component() == slot.quantity:
                    return
            elif result.type == slot.quantity:
                return
            return self.mismatch(name, expr, result, slot.quantity, axes=self.axes)

    def count(self, name: str, expr):
        written = self.text(expr.span)
        if _INTEGER.fullmatch(written):
            return
        if _NAME.fullmatch(written):
            self.undecided.append(f"{name} takes a count, and {written} is a name: names are typed by no slot yet")
            return
        if _DECIMAL.fullmatch(written):
            what = "a decimal"
        else:
            result = self.outcome(expr)
            if result is None:
                return
            if result.type is types.ERROR:
                self.found.extend(result.errors)
                return
            what = "a quantity" if isinstance(result.type, types.QuantityType) and not _dimensionless(result.type) \
                else "an expression"
        self.error("E412", expr.span, f"{name} is a count, and {written} is {what}.",
                   f"write a whole number of {name}, such as 4.")

    def mismatch(self, name, expr, result, wanted, axes):
        written = self.text(expr.span)
        article = _article(name)
        if axes == 1 and _dimensionless(wanted):
            desc = "a number with no unit"
            help_text = f"write the {name} as a number, such as {self.lead(written)}."
        elif axes == 1:
            desc = f"in {_unit_of(wanted)}"
            help_text = f"write the {name} in {_unit_of(wanted)}, such as {self.example(written, wanted)}."
        else:
            desc = f"a vector of {axes} components in {_unit_of(wanted)}, or a place in {_unit_of(wanted)}"
            zeros = ", ".join("0" for _ in range(axes))
            help_text = (f"write the {name} as {axes} components in {_unit_of(wanted)}, such as "
                         f"({zeros}) {_unit_of(wanted)}.")
        self.error("E401", expr.span, f"{article} {name} is {desc}, and {written} is {evaluate._words(result.type)}.",
                   help_text)

    def lead(self, written):
        found = _LEADING_NUMBER.match(written)
        return found.group(0) if found else "0.9"

    def example(self, written, wanted):
        number = self.lead(written)
        return f"{number} {_unit_of(wanted)}"

    def words(self, name, slot: SlotType, items, row_word, node_span):
        """A word or switch slot's items, against its words; E418 for a switch, E413 for a word slot."""
        texts = tuple(self.item_text(item) for item in items)
        if any(text is None for text in texts):
            return
        if tuple(texts) in slot.words:
            return
        found = " ".join(texts)
        if slot.kind == "switch":
            self.error("E418", node_span, f"{name} is on or off.", "on, or off")
            return
        listed = _listed(slot.words)
        self.error("E413", node_span, f"{row_word} takes one of {listed}; found {found}.",
                   f"write {row_word} {' '.join(slot.words[0])}, or another of {listed}.")

    def item_text(self, item):
        if item.expression is not None:
            return None
        if item.word is not None:
            return item.word.text
        if item.connective is not None:
            return item.connective.text
        return None

    # ---- constructs and properties ------------------------------------------------------------------------------

    def top(self, node: S.Construct):
        row = self.table.top.get(node.word.text)
        if row is None:
            self.found.extend(signatures.check(node, self.table, self.file))
            return
        self.construct(node, row)

    def construct(self, node: S.Construct, row):
        items = node.phrase.items
        matched = signatures._match_forms(row, items)
        if matched is None:
            if not self.word_fault(node, row, items):
                self.found.append(signatures._no_form(row.word, row, node.phrase.span, self.file))
            return
        _, bound = matched
        for hole in bound:
            self.hole(row, hole)
        if node.block is not None:
            for child in node.block.constructs:
                self.prop(child, row)

    def hole(self, row, bound):
        slot_row = row.slots[bound.name]
        slot = slot_type(slot_row["type"], self.units)
        items = bound.items
        if slot.kind in ("switch", "word"):
            self.words(bound.name, slot, items, row.word, self.span_of(items))
            return
        if slot.kind == "untyped":
            return
        self.single(bound.name, slot, items)

    def single(self, name, slot: SlotType, items):
        """A value of a count, quantity or vector slot: one expression is typed; a bare name is undecided (names are
        typed by no slot yet); anything else is no value of the slot's kind, which the matcher has not allowed."""
        if slot.kind in ("untyped", "word", "switch") or len(items) != 1:
            return
        if items[0].expression is not None:
            self.value(name, slot, items[0].expression)
        elif items[0].word is not None:
            self.undecided.append(f"{name} takes a value of its own kind, and {items[0].word.text} is a name: names "
                                  f"are typed by no slot yet")

    def span_of(self, items):
        first, last = items[0].span, items[-1].span
        return S.Span(first.start_line, first.start_col, last.end_line, last.end_col)

    def word_fault(self, node, row, items) -> bool:
        """A phrase no form derives with the word slots as they are: where a form derives it with every run of words
        open, the word or switch slot that takes a word the slot does not list is E413 or E418. True when reported."""
        runs = self.runs(items)
        slots = {name: runs for name, slot in row.slots.items()
                 if slot["type"].startswith(signatures._WORD_TYPE) or slot["type"] == "switch"}
        for form in signatures._forms(row):
            bound = signatures.derive(form, items, slots)
            if bound is None:
                continue
            for hole in bound:
                slot = slot_type(row.slots[hole.name]["type"], self.units)
                if slot.kind not in ("word", "switch"):
                    continue
                texts = tuple(self.item_text(item) for item in hole.items)
                if texts in slot.words:
                    continue
                self.words(hole.name, slot, hole.items, row.word, self.span_of(hole.items))
                return True
        return False

    def runs(self, items):
        """Every run of consecutive items that are words or connectives, as the word-text sequences a slot may take."""
        out = []
        for start in range(len(items)):
            for end in range(start + 1, len(items) + 1):
                texts = tuple(self.item_text(item) for item in items[start:end])
                if any(text is None for text in texts):
                    break
                out.append(texts)
        return tuple(out)

    def prop(self, child: S.Construct, owner):
        word = child.word.text
        if word in owner.slots:
            slot = slot_type(owner.slots[word]["type"], self.units)
            items = child.phrase.items
            if slot.kind in ("word", "switch"):
                self.words(word, slot, items, owner.word, self.span_of(items) if items else child.span)
            else:
                self.single(word, slot, items)
            return
        prop = self.table.properties.get((owner.word, word))
        if prop is None:
            listed = ", ".join(owner.block) if owner.block else "none"
            self.found.append(errors.Error(
                code="E222", primary=self.span(child.word.span),
                message=f"a {owner.word} has no property {word}", help=f"{owner.word}'s properties: {listed}"))
            return
        self.construct(child, prop)


def _axes(tree, sources, file) -> int:
    """The scene's axes: the count of its `axes` construct (B16), one where the program names none."""
    for node in _statements(tree):
        if isinstance(node, S.Construct) and node.word.text == "axes" and node.phrase.items:
            expr = node.phrase.items[0].expression
            if expr is not None:
                line = sources[file][expr.span.start_line - 1]
                written = line[expr.span.start_col - 1: expr.span.end_col]
                if _INTEGER.fullmatch(written):
                    return int(written)
    return 1


def _statements(tree):
    body = tree.body
    for statement in getattr(body, "statements", ()):
        yield statement.alternative


def _nodes(value):
    """Every syntax node under value, depth first."""
    if isinstance(value, (tuple, list)):
        for item in value:
            yield from _nodes(item)
    elif dataclasses.is_dataclass(value) and not isinstance(value, type):
        yield value
        for field in dataclasses.fields(value):
            yield from _nodes(getattr(value, field.name))


def _calls(tree, functions, undecided):
    """Each call of a function of the function table: its count of arguments and its named arguments (S17)."""
    for node in _nodes(tree):
        if not isinstance(node, S.Primary) or node.name is None or node.name.text not in functions:
            continue
        name = node.name.text
        row = functions[name]
        arguments = node.arguments.items if node.arguments is not None else ()
        wanted = [argument.name for argument in row.args]
        for argument in arguments:
            if argument.name is not None and argument.name.text not in wanted:
                undecided.append(f"{name} takes no argument named {argument.name.text}: no code is given for it (S17)")
        if len(arguments) != len(row.args):
            undecided.append(f"{name} takes {len(row.args)} argument{'' if len(row.args) == 1 else 's'}, and the "
                             f"call gives {len(arguments)}: no code is given for another count (S17)")


def check(tree, *, file="program.scene", sources, env=None, table=None) -> Checked:
    """The slot errors of a parsed program (the tree of parser.parse_program), and what is undecided.

    sources maps the file to its lines, read for the values' texts. env gives the values of the names in scope, each an
    evaluate.Outcome; a name not in it is undecided. table is the construct table (tables.load_constructs by default)."""
    constructs = table if table is not None else tables.load_constructs()
    loaded = tables.load(1)
    axes = _axes(tree, sources, file)
    checker = _Checker(file, sources, dict(env or {}), constructs, loaded.units, loaded.functions, axes)
    for statement in _statements(tree):
        if isinstance(statement, S.Construct):
            checker.top(statement)
    _calls(tree, loaded.functions, checker.undecided)
    return Checked(tuple(sorted(checker.found, key=errors.sort_key)), tuple(checker.undecided))
