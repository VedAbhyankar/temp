"""The check stage: one walk over a linked program (README, "The check stage").

check() visits each statement once, the header's annotations first. Each node goes to four jobs: Tiers (stance.py:
tiers, bends, axes, views), Slots (this module: the types and units of the slots, the calls), Statements
(statements.py: the readings, the moments, the watches, the stop, the asks, the film) and Counts (defaults.py: the
repeated statements, the required slots, the overlapping forces). Each primary under the node goes to Tiers and Slots.
The names are the link's (names.resolve); the lets and params take their values before the walk. A judgement that
needs the whole program (the stated tier, the axes, the stop, the film's length) waits for finish(). The action's rows
are checked by action.py at the end.

A slot's type is the text of the table's `type` field: `count`, `quantity U`, `vector U`, `quantity angle`,
`word: a | b`, `switch`. Other types (`text`, `ref body`) are not checked here. A value the evaluator leaves undecided
refuses nothing.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from mathematics.core.quantity import Dimension
from simulation.language.lowering import action
from simulation.language.checker import defaults, evaluate, signatures, stance, statements
from simulation.language.frontend import errors, names
from simulation.language.frontend import syntax as S, tables
from simulation.language.checker import types

_INTEGER = re.compile(r"[0-9]+")
_DECIMAL = re.compile(r"[0-9]*\.[0-9]+([eE][+-]?[0-9]+)?|[0-9]+[eE][+-]?[0-9]+")
_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
_LEADING_NUMBER = re.compile(r"[0-9]+(\.[0-9]+)?")
_UNIT_PART = re.compile(r"[A-Za-z_]+(?:\^-?[0-9]+)?")
_SWITCH_WORDS = (("on",), ("off",))
_ANGLE_WORD = "angle"


@dataclass(frozen=True)
class Checked:
    """What the check stage hands to the lower stage: the errors by span (the link's not repeated), the values of the
    lets and params (env), the names whose value is undecided before the run (pending), the axes, the tier the
    program needs and the tier it stands on, the action's world (or None), and what the walk leaves undecided."""

    errors: tuple
    env: dict
    pending: tuple
    axes: int
    needed: str
    tier: str
    world: object = None
    undecided: tuple = ()


@dataclass(frozen=True)
class SlotType:
    """A slot's type read from its table string: kind is count, quantity, vector, word, switch or untyped; quantity
    holds a QuantityType (a vector's component type) and unit its unit as the table writes it; words holds the word
    sequences of a word or switch slot."""

    kind: str
    quantity: object = None
    words: tuple = ()
    unit: str = ""
    parts: tuple = ()  # a tuple slot's members, each (QuantityType, unit as written): `tuples s, m/s`


# A slot's name in a help where the name is not the word the reader needs: the x of a body is its place along x (S18).
_SLOT_WORDS = {"x": "place", "v": "velocity", "a": "acceleration", "omega": "angular_velocity"}  # annex A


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
    if text == "counts":  # decision A11.6: one or more whole numbers, `cells 60 and 60`, a tuple of counts
        return SlotType("counts")
    if text == "coordinates":  # a list of coordinates of any count and unit (Tier 10): the Scene checks their units
        return SlotType("coordinates")
    if text == "switch":
        return SlotType("switch", words=_SWITCH_WORDS)
    if text == "number":  # K13: a dimensionless quantity the engine takes as a float (engine_values.plain)
        return SlotType("number", quantity=_unit_type("1", units), unit="1")
    if text.startswith("scalar "):  # Accepts EITHER a bare number OR a Quantity matching SI unit U
        unit = text[len("scalar "):]
        return SlotType("scalar", quantity=_unit_type(unit, units), unit=unit)
    if text.startswith("quantity "):
        unit = text[len("quantity "):]
        return SlotType("quantity", quantity=_unit_type(unit, units), unit=unit)
    for head in ("tuples ", "floats "):  # K23: a list of tuples, `(1.0 s, 20.0 m/s) and (2.0 s, 0 m/s)`; floats give
        if text.startswith(head):  # the engine's plain numbers (the legs of a van der Waals fluid), tuples its quantities
            units_written = tuple(part.strip() for part in text[len(head):].split(","))
            return SlotType(head.strip(), parts=tuple((_unit_type(u, units), u) for u in units_written))
    if text.startswith("pair "):  # K17: two quantities of one unit, `extent -0.5 m and 0.5 m`, the Scene's (low, high) tuple
        unit = text[len("pair "):]
        return SlotType("pair", quantity=_unit_type(unit, units), unit=unit)
    if text.startswith("list "):  # decision A11.1: one or more quantities of one unit, `400 nm and 700 nm`, a tuple
        unit = text[len("list "):]
        return SlotType("list", quantity=_unit_type(unit, units), unit=unit)
    if text.startswith("components "):  # decision A11.12: as a list, made a vector of its own count (a hole's corner)
        unit = text[len("components "):]
        return SlotType("components", quantity=_unit_type(unit, units), unit=unit)
    if text.startswith("vector1 "):  # K23: a place on the one axis a wall leaves, written as a quantity; the Scene takes a
        unit = text[len("vector1 "):]  # vector of one component (the lowering lifts it)
        return SlotType("vector1", quantity=_unit_type(unit, units), unit=unit)
    if text.startswith("vector "):
        unit = text[len("vector "):]
        return SlotType("vector", quantity=_unit_type(unit, units), unit=unit)
    if text.startswith(signatures._WORD_TYPE):
        return SlotType("word", words=signatures.word_alternatives(text))
    if text.startswith(_PAIR_TYPE):
        return SlotType("wordpair", words=_pair_alternatives(text))
    return SlotType("untyped")


def tuple_components(expr):
    """The expressions of a parenthesised list `(a, b, ...)` written alone as an expression (two or more members), or
    None where the expression is anything else. The members of a tuple slot are read one by one against their units."""
    if expr is None or expr.rest or expr.first.rest or expr.first.first.minus is not None:
        return None
    power = expr.first.first.operand
    if power.exponent is not None:
        return None
    postfix = power.base
    if postfix.reading.steps or postfix.sample is not None:
        return None
    primary = postfix.primary
    if len(primary.items) < 2 or primary.unit is not None or primary.number is not None or primary.name is not None:
        return None
    return tuple(primary.items)


def coordinate_groups(items) -> list:
    """The coordinates of a list of them (Tier 10, K13): the items between connectives, `and` or a comma, each group
    one coordinate (`start 0.5 rad and 0.0 rad` gives two groups of one expression each)."""
    groups, current = [], []
    for item in items:
        if item.connective is not None:
            if current:
                groups.append(current)
            current = []
        else:
            current.append(item)
    if current:
        groups.append(current)
    return groups


_PAIR_TYPE = "word pair:"  # K13: `word pair: fixed and fixed | ...`, the two words of a string's ends (A9.10)


def _pair_alternatives(text: str) -> tuple:
    """Each alternative of a word pair's type as its three items, `first and second` (the connective between)."""
    alternatives = tuple(tuple(alt.split()) for alt in text[len(_PAIR_TYPE):].split("|"))
    if any(len(alt) != 3 or alt[1] != "and" for alt in alternatives):
        raise ValueError(f"the type {text!r} lists an alternative that is no pair of words written `a and b`")
    return alternatives


def _one_token_for(slot: SlotType, texts) -> str | None:
    """The word of the slot that the texts spell as two or more words (`velocity verlet` for velocity_verlet), or None."""
    spelled = " ".join(texts)
    for alt in slot.words:
        if "_" in alt[0] and " ".join(alt[0].split("_")) == spelled:
            return alt[0]
    return None


def _article(name: str) -> str:
    return "an" if name[0].lower() in "aeioux" else "a"


def _listed(words) -> str:
    texts = [" ".join(alt) for alt in words]
    if len(texts) == 1:
        return texts[0]
    return ", ".join(texts[:-1]) + " and " + texts[-1]


def _dimensionless(t) -> bool:
    return t.dimension == Dimension() and t.angle == 0


def _whole(value) -> bool:
    """A count's value (a Quantity) is exactly a whole number: its range is one point, and the point is an integer."""
    return value.lower == value.upper and float(value.value).is_integer()


def _unit_of(t) -> str:
    """The unit a quantity or vector type is written in (the messages' `in U`); an angle is written in rad."""
    if hasattr(t, "text"):
        return t.text()
    return types._written(t)


def _factor_words(name_text: str, power: int, plural: bool) -> str:
    """One unit with its power in words: the name_text without its `the`, in the plural when asked; a square or a
    cubic for the powers 2 and 3."""
    noun = name_text.removeprefix("the ")
    if plural:
        noun += "s"
    if power == 1:
        return noun
    if power == 2:
        return f"square {noun}"
    if power == 3:
        return f"cubic {noun}"
    return f"{noun} to the power {power}"


def _factors(part: str, units: dict) -> list:
    """The (name_text, power) of each unit in a part of a table string, in order."""
    out = []
    for token in _UNIT_PART.findall(part):
        name, _, power = token.partition("^")
        if name not in units:
            raise ValueError(f"the unit {name!r} is in no slot type's text, and the unit table does not hold it")
        out.append((units[name].name_text, int(power) if power else 1))
    return out


def unit_words(text: str, units: dict) -> str:
    """A slot's unit, written in words for a help (B18c): each unit's name_text (the units table), the numerator in the
    plural and the denominator after `per`: `kg/m^3` is kilograms per cubic metre; an angle is radians."""
    if text == _ANGLE_WORD:
        text = "rad"
    numerator, _, denominator = text.partition("/")
    top = _factors(numerator, units)
    bottom = _factors(denominator, units)
    head = " ".join(_factor_words(name, power, plural=i == len(top) - 1) for i, (name, power) in enumerate(top))
    words = head or "one"
    if bottom:
        words += " per " + " ".join(_factor_words(name, power, plural=False) for name, power in bottom)
    return words


class Slots:
    """The job of the walk for S14 to S18: each construct's slots and each call of a function. A check against the
    axes waits for the axes (walk.later)."""

    def __init__(self, walk):
        self.walk, self.file, self.sources, self.env, self.table = walk, walk.file, walk.sources, walk.env, walk.table
        self.units, self.functions = walk.units, walk.functions
        self.kinds = {name: declared.kind for (_, name), declared in walk.resolution.declarations.items()}
        self.found, self.undecided = walk.found, walk.undecided

    def visit(self, alt):
        if isinstance(alt, S.Construct):
            self.top(alt)

    def primary(self, node: S.Primary):
        """A call of a function of the function table: its count of arguments (E425) and its named arguments (E426),
        by evaluate.call_shape (S17)."""
        if node.name is not None and node.arguments is not None and node.name.text in self.functions:
            self.found.extend(evaluate.call_shape(node, file=self.file, sources=self.sources))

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
        if slot.kind == "coordinates":  # one coordinate, a quantity of any unit (Tier 10; see coordinate_groups)
            if isinstance(result.type, types.QuantityType):
                return
            self.error("E401", expr.span, f"{name} takes coordinates, one quantity each, and {self.text(expr.span)} "
                       "is not a quantity.", f"write each coordinate as a quantity, such as {name} 0.5 rad and 0.5 rad.")
            return
        if slot.kind in ("quantity", "number", "vector1"):  # a number is a quantity with no unit (K13): `lenz_sign 1 m` is refused
            if result.type == slot.quantity:
                return
            return self.mismatch(name, expr, result, slot, axes=1)
        if slot.kind == "scalar":  # accepts bare dimensionless number OR SI quantity matching slot.unit
            if result.type == types.QuantityType(Dimension(), 0) or result.type == slot.quantity:
                return
            return self.error(
                "E401",
                expr.span,
                f"{name} takes a number or a quantity in {slot.unit}, and {self.text(expr.span)} is {_unit_of(result.type)}.",
                f"write {name} as a bare number or with unit {slot.unit}.",
            )
        if slot.kind == "vector":
            # S18: V(n, D, k) of the scene's n; Q(D, k) also, the place along x (on a line it is the only form).
            def judge():
                if isinstance(result.type, types.VectorType):
                    if result.type.n == self.walk.axes and result.type.component() == slot.quantity:
                        return
                elif result.type == slot.quantity:
                    return
                self.mismatch(name, expr, result, slot, axes=self.walk.axes)
            self.walk.later.append(judge)

    def count(self, name: str, expr):
        written = self.text(expr.span)
        if _INTEGER.fullmatch(written):
            return
        if _NAME.fullmatch(written):
            return self.count_name(name, written, expr.span)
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

    def count_name(self, name: str, written: str, node_span):
        """A name in a count slot (B18c): a let or a param whose value is a count fills it; one whose value is a length
        or a decimal is E412 at the name. A name with no value given to the checker is undecided."""
        if self.kinds.get(written) not in ("let", "param") or written not in self.env:
            self.undecided.append(f"{name} takes a count, and {written} has no value to check here")
            return
        result = self.env[written]
        if result.type is types.ERROR:
            return  # the let's own value is refused where it is written
        if isinstance(result.type, types.QuantityType) and _dimensionless(result.type):
            if _whole(result.value):
                return
            what = "a decimal"
        else:
            what = evaluate.type_words(result.type)
        self.error("E412", node_span, f"{name} is a count, and {written} is {what}.",
                   f"write a whole number of {name}, such as 4.")

    def mismatch(self, name, expr, result, slot: SlotType, axes):
        written = self.text(expr.span)
        desc, help_text = self.wanted(name, slot, axes, written)
        self.error("E401", expr.span,
                   f"{_article(_SLOT_WORDS.get(name, name))} {_SLOT_WORDS.get(name, name)} is {desc}, and {written} is {evaluate.type_words(result.type)}.", help_text)

    def word_mismatch(self, name, slot: SlotType, word, axes):
        """A word (`on`, `and`: a connective) where the slot takes a number, a quantity or a vector."""
        desc, help_text = self.wanted(name, slot, axes, word.text)
        self.error("E401", word.span, f"{_article(_SLOT_WORDS.get(name, name))} {_SLOT_WORDS.get(name, name)} is {desc}, and {word.text} is a word.", help_text)

    def wanted(self, name, slot: SlotType, axes, written):
        """What the slot takes, as the phrase of E401 and its help."""
        wanted = slot.quantity
        slot_word = _SLOT_WORDS.get(name, name)
        if axes == 1 and _dimensionless(wanted):
            desc = "a number with no unit"
            help_text = f"write the {name} as a number, such as {self.lead(written)}."
        elif axes == 1:
            desc = f"in {_unit_of(wanted)}"
            help_text = (f"write the {slot_word} in {unit_words(slot.unit, self.units)}, such as "
                         f"{self.example(written, wanted)}.")
        else:
            desc = f"a vector of {axes} components in {_unit_of(wanted)}"
            if _unit_of(wanted) == "m":
                desc += f", or a place in {_unit_of(wanted)}"
            zeros = ", ".join("0" for _ in range(axes))
            help_text = (f"write the {name} as {axes} components in {unit_words(slot.unit, self.units)}, such as "
                         f"({zeros}) {_unit_of(wanted)}.")
        return desc, help_text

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
        one = _one_token_for(slot, texts)
        if one is not None:
            self.error("E225", node_span, f"{row_word} takes {one} as one word; found {found}.",
                       f"write {row_word} {one}")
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
            if row.word == "body":
                self.body_rules(node)
            for child in node.block.constructs:
                self.prop(child, row)

    # the combinations of a body's properties the Scene cannot take (S32, E423), each read from the second property
    _FORBIDDEN_PAIRS = frozenset(frozenset(pair) for pair in (
        ("mass", "gm"), ("a", "mass"), ("a", "gm"), ("a", "rate"), ("gm", "shape")))

    def body_rules(self, node):
        """E423 (S32): a body's properties that the Scene cannot take together, reported at the later property's word.
        The pairs `mass` with `gm`, `a` with `mass`, `gm` or `rate`, and `gm` with `shape`; `angle` or `omega` with no
        `shape`; `radius` with neither `mass` nor `gm`. A later property that closes a pair with an earlier one is
        reported once, at its word."""
        children = node.block.constructs
        body = self.text(node.phrase.span).strip()
        names = [child.word.text for child in children]
        seen = []
        for child, name in zip(children, names):
            for earlier in seen:
                if frozenset((earlier, name)) in self._FORBIDDEN_PAIRS:
                    self._pair_error(child, body, {earlier, name})
                    break
            seen.append(name)
        for child, name in zip(children, names):
            if name == "shape" and "mass" not in names and "gm" not in names:  # K8: the Scene's add_rigid_body takes a mass
                self.error("E423", child.word.span, f"{body} has a shape, and a shape takes a mass (A6.2).",
                           "give the body a mass, or leave the shape out.")
            if name in ("angle", "omega") and "shape" not in names:
                word = _SLOT_WORDS.get(name, name)
                self.error("E423", child.word.span, f"{body} has {word}, and {word} needs a shape.",
                           f"leave the {word} out, or give the body a shape.")

    def _pair_error(self, child, body, pair):
        """The message of one forbidden pair, with the assumption it rests on where the registry names one."""
        if pair == {"a", "mass"}:
            message = f"{body} has a mass, and a body with a mass is moved by its forces and fields."
            help_text = ("leave the acceleration out and write a force, or leave the mass out; a body without a mass "
                         "takes an acceleration.")
        elif pair == {"a", "gm"}:
            message = f"{body} has a G M, and a body with a G M is moved by its forces and fields."
            help_text = ("leave the acceleration out and write a force, or leave the G M out; a body without a G M "
                         "takes an acceleration.")
        elif pair == {"a", "rate"}:
            message = f"{body} has a rate, and a body with a rate has its velocity given by its place (A0.45)."
            help_text = "leave the acceleration out, or leave the rate out."
        elif pair == {"mass", "gm"}:
            message = f"{body} is given by a mass and a G M, and a body is given by one of them (A5.43)."
            help_text = "leave one of them out."
        else:  # gm with shape
            message = f"{body} has a G M and a shape; a shape takes a mass (A5.43)."
            help_text = "leave the G M out and give a mass, or leave the shape out."
        self.error("E423", child.word.span, message, help_text)

    def hole(self, row, bound):
        slot_row = row.slots[bound.name]
        slot = slot_type(slot_row["type"], self.units)
        items = bound.items
        if slot.kind in ("switch", "word", "wordpair"):
            self.words(bound.name, slot, items, row.word, self.span_of(items))
            return
        if slot.kind == "untyped":
            return
        self.single(bound.name, slot, items)

    def single(self, name, slot: SlotType, items):
        """A value of a count, quantity or vector slot: one expression is typed; a bare name is undecided (names are
        typed by no slot yet); anything else is no value of the slot's kind, which the matcher has not allowed."""
        if slot.kind == "quantity" and evaluate.is_ends(items):
            self.ends(name, slot, items)  # the ends form, `LOW to HIGH UNIT` (parity cause B)
            return
        if slot.kind == "coordinates":  # each coordinate of the list is a value of its own (Tier 10)
            for group in coordinate_groups(items):
                if len(group) == 1 and group[0].expression is not None:
                    self.value(name, slot, group[0].expression)
                elif len(group) == 1 and group[0].word is not None:
                    self.undecided.append(f"{name} takes a value of its own kind, and {group[0].word.text} is a name: "
                                          "names are typed by no slot yet")
            return
        if slot.kind in ("tuples", "floats"):  # each group is one tuple, its members read against the slot's units
            for group in coordinate_groups(items):
                members = tuple_components(group[0].expression) if len(group) == 1 else None
                if members is None or len(members) != len(slot.parts):
                    wanted = ", ".join(u for _, u in slot.parts)
                    self.error("E401", self.span_of(group or items), f"{name} takes tuples of {len(slot.parts)} values "
                               f"({wanted}), and the program gives {self.text(self.span_of(group or items))}.",
                               f"write each tuple with a value in {wanted}, in that order, one tuple each side of and.")
                    continue
                for member, (kind, unit) in zip(members, slot.parts):
                    self.value(name, SlotType("quantity", quantity=kind, unit=unit), member)
            return
        if slot.kind == "counts":  # decision A11.6: each member a count
            for group in coordinate_groups(items):
                if len(group) == 1 and group[0].expression is not None:
                    self.count(name, group[0].expression)
            return
        if slot.kind in ("list", "components"):  # decisions A11.1, A11.12: each quantity in the slot's unit
            element = SlotType("quantity", quantity=slot.quantity, unit=slot.unit)
            for group in coordinate_groups(items):
                if len(group) == 1 and group[0].expression is not None:
                    self.value(name, element, group[0].expression)
                elif len(group) == 1 and group[0].word is not None:
                    self.undecided.append(f"{name} takes a value of its own kind, and {group[0].word.text} is a name: "
                                          "names are typed by no slot yet")
            return
        if slot.kind == "pair":  # two quantities of the slot's unit, one each side of `and`
            groups = coordinate_groups(items)
            if len(groups) != 2:
                self.error("E401", self.span_of(items), f"{name} takes two quantities in {_unit_of(slot.quantity)}, one "
                           f"each side of and, and the program gives {len(groups)}.",
                           f"write the {name} as two values in {unit_words(slot.unit, self.units)}, such as 0 {slot.unit} "
                           f"and 1 {slot.unit}.")
                return
            element = SlotType("quantity", quantity=slot.quantity, unit=slot.unit)
            for group in groups:
                if len(group) == 1 and group[0].expression is not None:
                    self.value(name, element, group[0].expression)
                elif len(group) == 1 and group[0].connective is not None:
                    self.word_mismatch(name, element, group[0].connective, 1)
                elif len(group) == 1 and group[0].word is not None:
                    self.undecided.append(f"{name} takes a value of its own kind, and {group[0].word.text} is a name: "
                                          "names are typed by no slot yet")
            return
        if slot.kind == "vector1" and len(coordinate_groups(items)) > 1:  # one place on the one axis (a list is refused)
            self.error("E401", self.span_of(items), f"{name} is one value in {_unit_of(slot.quantity)}, and the program "
                       f"gives {len(coordinate_groups(items))}.", f"write the {name} as one value in "
                       f"{unit_words(slot.unit, self.units)}.")
            return
        if slot.kind in ("untyped", "word", "switch", "wordpair") or len(items) != 1:
            return
        if items[0].connective is not None and slot.kind in ("quantity", "number", "scalar", "vector", "vector1"):
            # a connective (`on`, `off`, `and`) where a number stands: a word is no value of a number slot
            if slot.kind == "vector":
                self.walk.later.append(lambda: self.word_mismatch(name, slot, items[0].connective, self.walk.axes))
            else:
                self.word_mismatch(name, slot, items[0].connective, 1)
            return
        if items[0].expression is not None:
            self.value(name, slot, items[0].expression)
        elif items[0].word is not None and slot.kind == "count":
            self.count_name(name, items[0].word.text, items[0].word.span)
        elif items[0].word is not None:
            self.undecided.append(f"{name} takes a value of its own kind, and {items[0].word.text} is a name: names "
                                  f"are typed by no slot yet")

    def ends(self, name, slot: SlotType, items):
        """The ends form of a quantity slot: LOW to HIGH UNIT, read by evaluate.ends_quantity (E427 when LOW > HIGH)."""
        span = self.span_of(items)
        parts = evaluate.split_ends(self.text(span))
        if parts is None:
            return  # a line that breaks the form: the lowering reports it
        quantity, qtype, backwards = evaluate.ends_quantity(
            parts[0], parts[1], parts[2], file=self.file, sources=self.sources, env=self.env)
        if backwards:
            self.error("E427", span, f"the ends of {name} are written backwards: {parts[0]} is above {parts[1]}",
                       errors.CODES["E427"]["help"])
        elif quantity is not None and qtype != slot.quantity:
            self.error("E402", span, f"{name} takes {slot.quantity.text()}, and the ends are in {qtype.text()}",
                       errors.CODES["E402"]["help"])

    def span_of(self, items):
        first, last = items[0].span, items[-1].span
        return S.Span(first.start_line, first.start_col, last.end_line, last.end_col)

    def word_fault(self, node, row, items) -> bool:
        """A phrase no form derives with the word slots as they are. The two-word spelling of a word (E225) is found
        first. Then, where a form derives it with a switch's runs of words open, the switch that takes a word it
        does not list is E418 (a word slot takes one item, so its wrong word is E413 in words()). True when reported."""
        if self.two_word_spelling(row, items):
            return True
        runs = self.runs(items)
        slots = {name: runs for name, slot in row.slots.items() if slot["type"] == "switch"}
        for form in signatures._forms(row):
            bound = signatures.derive(form, items, slots)
            if bound is None:
                continue
            for hole in bound:
                slot = slot_type(row.slots[hole.name]["type"], self.units)
                if slot.kind not in ("word", "switch", "wordpair"):
                    continue
                texts = tuple(self.item_text(item) for item in hole.items)
                if texts in slot.words:
                    continue
                self.words(hole.name, slot, hole.items, row.word, self.span_of(hole.items))
                return True
        return False

    def two_word_spelling(self, row, items) -> bool:
        """E225 for a phrase that spells a word slot's one-identifier word as two words (`velocity verlet` for
        velocity_verlet, the spelling of version 0): the first run of the items that spells such a word is reported
        at its span. True when reported."""
        for name, slot_row in row.slots.items():
            slot = slot_type(slot_row["type"], self.units)
            if slot.kind != "word":
                continue
            for alt in slot.words:
                parts = alt[0].split("_")
                if len(parts) < 2:
                    continue
                for start in range(len(items) - len(parts) + 1):
                    texts = tuple(self.item_text(item) for item in items[start:start + len(parts)])
                    if texts == tuple(parts):
                        self.error("E225", self.span_of(items[start:start + len(parts)]),
                                   f"{row.word} takes {alt[0]} as one word; found {' '.join(parts)}.",
                                   f"write {row.word} {alt[0]}")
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
            if slot.kind in ("word", "switch", "wordpair"):
                self.words(word, slot, items, owner.word, self.span_of(items) if items else child.span)
            elif slot.kind == "untyped" and word in ("material", "obstacle_sdf") and items:
                raw = self.text(self.span_of(items)).strip().strip('"').strip("'")
                if word == "material":
                    from simulation.datasets.materials import get_material

                    try:
                        get_material(raw)
                    except KeyError as err:
                        self.error("E413", self.span_of(items), str(err), "use `world materials` to list valid materials.")
                elif word == "obstacle_sdf":
                    from simulation.solvers.geometry import parse_sdf_spec

                    try:
                        parse_sdf_spec(raw)
                    except ValueError as err:
                        self.error(
                            "E413",
                            self.span_of(items),
                            str(err),
                            'expected "circle cx cy r", "box x0 y0 x1 y1", "airfoil cx cy chord thickness angle", or "baffle x0 y0 x1 y1 thickness".',
                        )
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


# ---- the walk ---------------------------------------------------------------------------------------------------------


def check(tree, *, file: str = "program.scene", source: str, table=None, resolution=None, declared=()) -> Checked:
    """The check stage on a parsed tree and its text (the flat text, with the parts in place). resolution is the link's
    (names.resolve on the same tree); without it the names are resolved here, with `declared` as left out."""
    table = table if table is not None else tables.load_constructs()
    if resolution is None:
        resolution = names.resolve(tree, file=file, source=source, constructs=table, declared=tuple(declared))
    return _Walk(tree, file, source, table, resolution).run()


class _Walk:
    """The one walk: the shared state of the jobs, and the list of every error found."""

    def __init__(self, tree, file, source, table, resolution):
        self.tree, self.file, self.table, self.resolution = tree, file, table, resolution
        self.lines = source.split("\n")
        self.sources = {file: tuple(self.lines)}
        loaded = tables.load()
        self.units, self.functions = loaded.units, loaded.functions
        self.found: list = []
        self.undecided: list = []
        self.later: list = []  # the judgements that wait for the axes
        self.axes, self.needed, self.tier = 1, "0", "0"
        self.env: dict = {}
        self.pending = self.values()

    def values(self) -> tuple:
        """The lets and params, each evaluated once its names have values (the lets in their order of use, E310 aside).
        Their errors are found; the names left undecided are returned."""
        pending = {}
        terms = names.action_lets(self.tree)  # A6.8: a let of t or the world's names is the action's to compile
        for statement in self.tree.body.statements:
            alt = statement.alternative
            if isinstance(alt, (S.Let, S.Param)) and alt.name.text not in terms:
                pending[alt.name.text] = alt
        progress = True
        while pending and progress:
            progress = False
            for name, alt in list(pending.items()):
                try:
                    outcome = evaluate.expression(alt.value, file=self.file, sources=self.sources, env=self.env)
                except types.Undecided:
                    continue
                self.env[name] = outcome
                self.found.extend(outcome.errors)
                del pending[name]
                progress = True
        return tuple(pending)

    def run(self) -> Checked:
        tiers = stance.Tiers(self)
        jobs = (tiers, Slots(self), statements.Statements(self), defaults.Counts(self))
        header = getattr(self.tree.body, "header", None)
        annotations = header.annotations.constructs if header is not None and header.annotations is not None else ()
        for node in annotations:
            tiers.annotation(node)
            self.primaries(node, jobs)
        for statement in self.tree.body.statements:
            for job in jobs:
                job.visit(statement.alternative)
            self.primaries(statement, jobs)
        for job in jobs:
            if hasattr(job, "finish"):
                job.finish()  # Tiers first: it sets the axes
        for judge in self.later:
            judge()
        world = None
        if action.has_rows(self.tree):  # the action's rows: one ActionWorld, checked by action.py (E230 to E237)
            world, refused = action.rows(self.tree, file=self.file, sources=self.sources, table=self.table,
                                         axes=self.axes, env=self.env)
            self.found.extend(refused)
        found = tuple(sorted(dict.fromkeys(self.found), key=errors.sort_key))
        return Checked(found, self.env, self.pending, self.axes, self.needed, self.tier, world, tuple(self.undecided))

    @staticmethod
    def primaries(node, jobs) -> None:
        for inner in S.walk(node):
            if isinstance(inner, S.Primary):
                jobs[0].primary(inner)
                jobs[1].primary(inner)
