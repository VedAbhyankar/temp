"""Sprint B22 of docs/project/plans/language_spec.md (section 12.2): the canonical printer of section 8 (K1 to K9).

write_program(tree, constructs) writes a checked tree of syntax.py as the program's text. The tree's text is kept as
the author wrote it: numbers, units, uncertainties and text strings print as their tokens (K3, L8), and a unit prints
as written except `degrees`, which prints `deg` (K6, D16). The statements stand in the canonical order of K5, in
groups separated by one blank line; the construct table gives each construct's phase (I3) and each block's order of
properties (K5, group 9). A comment stays on the statement it precedes (K7). A name prints bare where it is an
identifier that no keyword, unit or function holds, and quoted otherwise (S2, K6).

The printer reads no Scene: it writes what the author set (K1). A value with no cause (K3's second rule, K4) is a
ValueNoCause node (B22b): its number, its unit and its ends come from numbers.py, and the unit follows the number as
the grammar gives it (NUMBER [unit] [uncertainty]).
"""

from __future__ import annotations

import dataclasses
import functools
import re
from dataclasses import dataclass

from simulation.language.frontend import spelling
from simulation.language.frontend import numbers
from simulation.language.frontend import syntax as S
from simulation.language.frontend import tables
from simulation.language.frontend.syntax import Token, TokenKind

# The shows of section 2.7, in the order of simulation/presets/preset.py's SHOWS (K5, group 2).
SHOWS = (
    "position",
    "displacement",
    "gap",
    "relative_velocity",
    "velocity",
    "acceleration",
    "forces",
    "components",
    "time_graphs",
    "orbit",
    "handedness",
    "error_graph",
    "compare_steps",
    "contacts",
    "charges",
)
# The annotations of section 2.7, in K5's order (group 2).
ANNOTATIONS = ("description", "follow", "view", "show", "strobe", "scale", "stacked", "steps", "saved", "no_evidence",
               "zoom", "link")

# The groups of K5. Group 1 holds the header (or the part's title), printed in one group.
TIERS, INCLUDES, LETS, BENDS, SETTINGS, MODEL, DECLARATIONS, THINGS, WATCHES, STOP, QUESTIONS, FILM = range(3, 15)
FILM_ORDER = {S.Film: 0, S.Shot: 1, S.Caption: 2, S.Still: 3}  # K5 group 14: the film's line, its shots, captions, stills
PHASE_GROUP = {1: BENDS, 2: SETTINGS, 3: DECLARATIONS, 4: THINGS, 5: THINGS}

_STRING_ESCAPE = re.compile(r'\\(["\\])')


class PrinterError(ValueError):
    """A tree the printer cannot write: a construct the table does not hold, or a name the program cannot use."""


@functools.lru_cache(maxsize=None)
def _lexicon():
    """The words a bare name may not be (S2) and the identifier form of L7, from the tables of one version."""
    loaded = tables.load()
    reserved = frozenset(loaded.keywords) | frozenset(loaded.units) | frozenset(loaded.functions)
    identifier = next(cls.pattern for cls in loaded.tokens if cls.name == "identifier")
    return reserved, identifier


def _unquote(text):
    """The content of a STRING token: its quotes out, `\\"` and `\\\\` read as one character each (L10)."""
    return _STRING_ESCAPE.sub(r"\1", text[1:-1])


def _quote(content):
    """A name or text as a STRING token: its escapes written as L10 gives them."""
    return '"' + content.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _names_used(node, found):
    """The names a tree refers to: each Primary's bare name or quoted name (S2), gathered into `found`."""
    if isinstance(node, (tuple, list)):
        for item in node:
            _names_used(item, found)
        return
    if not dataclasses.is_dataclass(node) or isinstance(node, Token):
        return
    if isinstance(node, S.Primary):
        if node.name is not None:
            found.add(node.name.text)
        if node.string is not None:
            found.add(_unquote(node.string.text))
    for field in dataclasses.fields(node):
        if field.name not in ("span", "comments"):
            _names_used(getattr(node, field.name), found)


@dataclass(frozen=True)
class _Entry:
    """A statement of the program in its place: its group (K5), its sub-order within the group, its program order,
    its lines, and for a let or a param, the name it declares and the names it uses (K5, group 5)."""

    group: int
    sub: int
    index: int
    lines: tuple
    declares: str | None
    uses: frozenset
    lead: int = 0  # how many of the lines are the statement's own comments, which stand before its first line (L3)


def _last_code_column(lines):
    """The column of the last line that is neither blank nor a comment, or 0 where there is none."""
    for line in reversed(lines):
        text = line.lstrip(" ")
        if text and not text.startswith("#"):
            return len(line) - len(text)
    return 0


def _reads_as_decimal(value):
    """Whether the decimal repr of the value, written plainly, reads back to the value's ends: a decimal that no
    binary64 holds reads to its nearest number widened by one ulp on each side (L13), so `0.01 s` is its own range."""
    from fractions import Fraction
    import math

    number = value.value
    if Fraction(repr(number)) == Fraction(number):
        return False  # an exact decimal reads to one point, and a range is no point
    return value.lower == math.nextafter(number, -math.inf) and value.upper == math.nextafter(number, math.inf)


def value_text(value):
    """A value with no cause (K3, K4): its number as repr writes it, its unit by K4 (a unit the author wrote
    prints as written, K6), then its ends or `(exactly)`, which follow the unit as the grammar gives them (L8).

    A range is written as its ends, `V UNIT (LOW to HIGH)`, in every context an expression reads (the bare
    `LOW to HIGH UNIT` is a slot's value only, so a `let` line cannot carry it). Each end is repr of its binary64,
    the shortest decimal that reads back to it nearest (evaluate reads each end so for an exact unit), so the
    round trip is bit for bit (parity cause B's ruling)."""
    unit = numbers.coherent_unit(value.dimension, angle=value.angle)
    suffix = " " + unit if unit else ""
    if value.lower == value.upper:
        text = numbers.print_range(value.lower, value.value, value.upper)
        number = repr(value.value)
        if not text.startswith(number):
            raise PrinterError(f"the text {text!r} of a value does not begin with its number {number!r}")
        return number + suffix + text[len(number):]
    if _reads_as_decimal(value):
        return repr(value.value) + suffix  # the decimal reads back to these very ends (one ulp either side, L13)
    if value.upper < 0.0:
        # the ends take no sign (expressions.uncertainty reads NUMBER): a range below zero is written under one
        # minus, on its magnitude, and the unary minus negates its ends exactly
        return f"-{repr(abs(value.value))}{suffix} ({repr(abs(value.upper))} to {repr(abs(value.lower))})"
    if value.lower < 0.0:
        raise PrinterError(f"the range {value.lower!r} to {value.upper!r} crosses zero: its ends take no sign")
    return f"{repr(value.value)}{suffix} ({repr(value.lower)} to {repr(value.upper)})"


class _Writer:
    """The printer's state: the construct table and the words of the version's lexicon."""

    def __init__(self, constructs):
        self.constructs = constructs
        self.table_order = {id(row): position for position, row in enumerate(constructs.rows)}
        self.reserved, self.identifier = _lexicon()

    # ---- names, numbers, units and values (K3, K4, K6) -------------------------------------------------------------

    def ident(self, token):
        """A name as S2 writes it. A NAME is bare where it is an identifier no keyword, unit or function holds, and
        quoted otherwise. A STRING prints as the author wrote it: the tree gives a quoted name and a text the same
        token, and `description "Ball"` must stay a text, so the printer keeps the quotes (see the report of B22)."""
        if token.kind is TokenKind.STRING:
            return token.text
        if token.kind is not TokenKind.NAME:
            raise PrinterError(f"a name is a NAME or a STRING, not {token.kind.name} {token.text!r}")
        if self.identifier.fullmatch(token.text) and token.text not in self.reserved:
            return token.text
        return _quote(token.text)

    def exponent(self, exponent):
        return exponent.written()

    def unit_power(self, power):
        symbol = "deg" if power.symbol.text == "degrees" else power.symbol.text
        if power.exponent is not None:
            symbol += "^" + self.exponent(power.exponent)
        return symbol

    def unit(self, unit):
        if unit.product is not None:
            head = " ".join(self.unit_power(power) for power in unit.product.powers)
        else:
            head = unit.one.text
        if unit.below is not None:
            below = unit.below
            if below.power is not None:
                head += "/" + self.unit_power(below.power)
            else:
                head += "/(" + " ".join(self.unit_power(power) for power in below.group) + ")"
        return head

    def uncertainty(self, uncertainty):
        if uncertainty.plus_minus is not None:
            text = "+- " + uncertainty.number.text
            if uncertainty.unit is not None:
                text += " " + self.unit(uncertainty.unit)
            return text
        if uncertainty.quoted is not None:
            return "(" + uncertainty.quoted.text + ")"
        if uncertainty.exactly is not None:
            return "(exactly)"
        return "(" + uncertainty.low.text + " to " + uncertainty.high.text + ")"

    def value(self, value):
        """A value with no cause, as value_text writes it (K3, K4)."""
        return value_text(value)

    def record(self, record):
        return "dataset " + self.ident(record.key) + " " + record.label.text

    def primary(self, primary):
        if primary.value is not None:
            return self.value(primary.value)
        if primary.number is not None:
            text = primary.number.text
            if primary.unit is not None:
                text += " " + self.unit(primary.unit)
            if primary.uncertainty is not None:
                text += " " + self.uncertainty(primary.uncertainty)
            return text
        if primary.name is not None:
            if primary.arguments is not None and not primary.arguments.items and \
                    primary.arguments.span == primary.name.span:  # a constant, written bare (`pi`)
                return primary.name.text
            if primary.arguments is not None:
                # A call: the name of a function is the call's name, bare (NAME [arguments], section 2.5).
                return primary.name.text + "(" + ", ".join(self.argument(a) for a in primary.arguments.items) + ")"
            return self.ident(primary.name)
        if primary.string is not None:
            return self.ident(primary.string)
        if primary.record is not None:
            return self.record(primary.record)
        if primary.items:
            text = "(" + ", ".join(self.component(e) for e in primary.items) + ")"
            if primary.unit is not None:
                text += " " + self.unit(primary.unit)
            return text
        raise PrinterError("a primary holds no form")

    def argument(self, argument):
        if argument.name is not None:
            return self.ident(argument.name) + " = " + self.expr(argument.assigned)
        return self.expr(argument.expression)

    def reading(self, tail):
        """A reading's path: `.name` for a member, `[n]` for an index, with no space (section 2.5)."""
        out = ""
        for step in tail.steps:
            out += "." + step.text if step.kind is TokenKind.NAME else "[" + step.text + "]"
        return out

    def moment(self, moment):
        if moment.event is not None:
            return "each " + self.ident(moment.event)
        return self.primary(moment.primary) + self.reading(moment.reading)

    def postfix(self, postfix):
        text = self.primary(postfix.primary) + self.reading(postfix.reading)
        if postfix.sample is not None:
            sample = postfix.sample
            if sample.keyword.text == "at":
                text += " at " + self.moment(sample.moment)
            else:
                text += " " + sample.keyword.text
        return text

    def power(self, power):
        text = self.postfix(power.base)
        if power.exponent is not None:
            text += "^" + self.exponent(power.exponent)
        return text

    def unary(self, unary):
        if unary.minus is not None:
            operand = unary.operand
            inner = self.unary(operand) if isinstance(operand, S.Unary) else self.power(operand)
            return "-" + inner
        return self.power(unary.operand)

    def term(self, term):
        text = self.unary(term.first)
        for op, operand in term.rest:
            if op.written == "numeral":  # the unit of a fraction numeral, written after its divisor (rule 4.4a)
                text += " " + self.unit(operand.operand.base.primary.unit)
                continue
            text += " " + op.text + " " + self.unary(operand)
        return text

    def component(self, item):
        """A vector's component: an expression, or the ends form `LOW to HIGH` (parity cause B)."""
        if isinstance(item, S.Component):
            return self.expr(item.low) + " to " + self.expr(item.high)
        return self.expr(item)

    def expr(self, expr):
        text = self.term(expr.first)
        for op, operand in expr.rest:
            text += " " + op.text + " " + self.term(operand)
        return text

    # ---- phrases, statements and blocks (K5, K6) -------------------------------------------------------------------

    def item(self, item):
        if item.word is not None:
            return self.ident(item.word)
        if item.expression is not None:
            return self.expr(item.expression)
        return item.connective.text

    def phrase(self, phrase):
        """The items one space apart, a comma against the item before it (K6)."""
        text = ""
        for item in phrase.items:
            piece = self.item(item)
            if piece == ",":
                text += ","
            else:
                text += (" " if text else "") + piece
        return text

    def head(self, construct, owner=None):
        key = construct.word.text  # the word of the language (annex A): as written, else the key's word
        text = construct.word.written or spelling.word_of(key, owner)
        if text != key and (spelling.defines(key, owner) if owner else spelling.defines_key(key)):
            text += " ="
        phrase = self.phrase(construct.phrase)
        return text + (" " + phrase if phrase else "")

    def comments(self, texts, indent):
        return ["  " * indent + text for text in texts]

    def ordered(self, block, key):
        """The block's constructs in the order of `key` (a stable sort). The block's own comments go with the
        first construct the program holds, since they stand before its first line (L3)."""
        first = block.constructs[0] if block.constructs else None
        pairs = sorted(enumerate(block.constructs), key=lambda pair: (key(pair[1]), pair[0]))
        return [(child, block.comments if child is first else ()) for _, child in pairs]

    def property_row(self, row, child):
        """The construct-table row of a block's property, or None where the property is a slot of its owner: the
        owner's slots are read first, as check.py reads them (K2, I6), and the property rows of the table after."""
        word = child.word.text
        if row is None:
            raise PrinterError(f"{word!r} is a property of a construct that has no block in the table")
        if word in row.slots:
            return None
        found = self.constructs.properties.get((row.word, word))
        if found is None:
            raise PrinterError(f"{row.word!r} has no property {word!r} in the construct table")
        return found

    def body(self, construct, row, indent, owner=None):
        """A construct and its properties, each block's properties in the order of its owner's slots and block (K5)."""
        lines = ["  " * indent + self.head(construct, owner)]
        if construct.block is not None:
            for child, extra in self.ordered(construct.block, lambda c: self.block_key(row, c)):
                child_row = self.property_row(row, child)
                lines += self.comments(extra, indent + 1) + self.comments(child.comments, indent + 1)
                lines += self.body(child, child_row, indent + 1, row.word if row is not None else None)
            lines += self.comments(construct.block.end_comments, indent + 1)  # K7: a comment at a block's end stays
        return lines

    def block_key(self, row, child):
        """A property's place in its owner's block (K5, group 9): the properties the block lists come first, in the
        block's order, then the owner's slots in the order of the construct table's rows (K2)."""
        word = child.word.text
        self.property_row(row, child)  # raises when neither a slot nor a property row holds the word
        if word in row.block:
            return (0, row.block.index(word))
        return (1, list(row.slots).index(word))

    def top_row(self, construct):
        row = self.constructs.top.get(construct.word.text)
        if row is None:
            raise PrinterError(f"{construct.word.text!r} is no construct of the table")
        return row

    def single(self, alt):
        """A statement that is one line (D18), other than a construct."""
        if isinstance(alt, S.Tier):
            return "tier " + alt.label.text
        if isinstance(alt, S.Let):
            return "let " + self.ident(alt.name) + " = " + self.expr(alt.value)
        if isinstance(alt, S.Param):
            text = (
                "param " + self.ident(alt.name) + " = " + self.expr(alt.value)
                + " in [" + self.expr(alt.low) + ", " + self.expr(alt.high) + "]"
            )
            return text + (" as " + alt.label.text if alt.label is not None else "")
        if isinstance(alt, S.Include):
            text = "include " + self.ident(alt.name)
            if alt.bindings:
                text += " with " + ", ".join(self.ident(b.name) + " = " + self.expr(b.value) for b in alt.bindings)
            return text
        if isinstance(alt, S.Bend):
            phrase = self.phrase(alt.phrase)
            return "bend " + alt.assumption.text + (" " + phrase if phrase else "")
        if isinstance(alt, S.ModelError):
            return (
                "model error " + alt.label.text + " " + self.expr(alt.value)
                + " by " + alt.method.text + " from " + alt.source.text
            )
        if isinstance(alt, S.Laws):
            return "laws " + " ".join(self.ident(name) for name in alt.names)
        if isinstance(alt, S.Watch):
            return self.watch(alt)
        if isinstance(alt, S.Stop):
            if alt.at is not None:
                return "stop at " + self.expr(alt.at)
            return "stop when " + self.ident(alt.when)
        if isinstance(alt, S.Ask):
            return self.ask(alt)
        if isinstance(alt, S.Evidence):
            text = (
                "evidence " + alt.theory.text + ": " + self.expr(alt.prediction)
                + " against " + self.record(alt.record)
            )
            return text + (" with model " + alt.model.text if alt.model is not None else "")
        if isinstance(alt, S.Compare):
            text = "compare " + self.expr(alt.left) + " with " + self.expr(alt.right)
            return text + (" as " + alt.label.text if alt.label is not None else "")
        if isinstance(alt, S.Film):
            text = "film"
            if alt.fps is not None:
                text += " fps " + alt.fps.text
            if alt.width is not None:
                text += f" size {alt.width.text} x {alt.height.text}"
            return text
        if isinstance(alt, S.Shot):
            return ("shot layout " + self.ident(alt.layout) + " from " + self.expr(alt.start) + " to "
                    + self.expr(alt.end) + " seconds " + alt.seconds.text)
        if isinstance(alt, S.Caption):
            return "caption at " + self.expr(alt.at) + " " + alt.text.text
        if isinstance(alt, S.Still):
            return "still at " + self.expr(alt.at)
        raise PrinterError(f"no form of {type(alt).__name__}")

    def target(self, target):
        return self.ident(target.name)

    def watch(self, watch):
        if watch.rest is not None:
            rest = watch.rest
            head = self.ident(watch.head)
            if rest.target is not None:
                head += ": " + self.target(rest.target)
            reading, condition = rest.reading, rest.condition
        else:
            head = self.ident(watch.head)
            reading, condition = watch.reading, watch.condition
        return "watch " + head + self.reading(reading) + " " + self.condition(condition)

    def condition(self, condition):
        keyword = condition.keyword.text
        if keyword == "reaches":
            return "reaches " + self.expr(condition.expr)
        if keyword == "meets":
            text = "meets " + self.target(condition.target)
            return text + (" on " + self.ident(condition.on) if condition.on is not None else "")
        return keyword

    def ask(self, ask):
        body = ask.body
        if body.name is not None:
            text = "ask " + self.ident(body.name) + " = " + self.expr(body.assigned)
        else:
            text = "ask " + self.expr(body.expression)
        if ask.label is not None:
            text += " as " + ask.label.text
        if ask.variant is not None:
            text += " with " + self.ident(ask.variant.switch) + " " + ask.variant.state.text
        return text

    def show_line(self, construct):
        """`show` lists its words in the order of SHOWS, a comma and a space between them (K5, K6)."""
        words = [item.word for item in construct.phrase.items if item.word is not None]
        for word in words:
            name = self.ident(word)
            if name not in SHOWS:
                raise PrinterError(f"{name!r} is no show of SHOWS")
        names = sorted((self.ident(word) for word in words), key=SHOWS.index)
        return "show " + ", ".join(names)

    def annotations(self, block, indent):
        """The header's annotations in K5's order (group 2); the words of `show` in the order of SHOWS."""
        lines = []

        def key(child):
            word = child.word.text
            if word not in ANNOTATIONS:
                raise PrinterError(f"{word!r} is no annotation of section 2.7")
            return ANNOTATIONS.index(word)

        for child, extra in self.ordered(block, key):
            lines += self.comments(extra, indent) + self.comments(child.comments, indent)
            if child.word.text == "show":
                line = self.show_line(child)
            else:
                line = self.head(child)
            lines.append("  " * indent + line)
        lines += self.comments(block.end_comments, indent)  # K7: a comment at the header's end stays
        return lines

    def statement_entry(self, index, statement):
        alt = statement.alternative
        lines = self.comments(statement.comments, 0)
        if isinstance(alt, S.Construct) and alt.word.text == "start" and alt.block is None:
            lines += self.comments(alt.comments, 0)  # rule 6.4.6: `start from WORLD at MOMENT`, a setting
            lead = len(lines)
            lines.append("start " + self.phrase(alt.phrase))
            return _Entry(SETTINGS, len(self.table_order), index, tuple(lines), None, frozenset(), lead)
        if isinstance(alt, S.Construct):
            row = self.top_row(alt)
            lines += self.comments(alt.comments, 0)
            lead = len(lines)
            lines += self.body(alt, row, 0)
            group = PHASE_GROUP.get(row.phase)
            if group is None:
                raise PrinterError(f"{alt.word.text!r} has phase {row.phase}, which I3 places in no group of K5")
            sub = self.table_order[id(row)] if group == SETTINGS else 0
            return _Entry(group, sub, index, tuple(lines), None, frozenset(), lead)
        lines += self.comments(alt.comments, 0)
        lead = len(lines)
        lines.append(self.single(alt))
        if isinstance(alt, S.Shot) and alt.block is not None:  # the view lines of a space shot, one level in
            for position, child in enumerate(alt.block.constructs):
                lines += self.comments(alt.block.comments if position == 0 else (), 1)  # K7: comments stay
                lines += self.comments(child.comments, 1)
                lines.append("  " + child.word.text + (" " + self.phrase(child.phrase) if child.phrase.items else ""))
            lines += self.comments(alt.block.end_comments, 1)
        group = {
            S.Tier: TIERS, S.Include: INCLUDES, S.Let: LETS, S.Param: LETS, S.Bend: BENDS,
            S.ModelError: MODEL, S.Laws: MODEL, S.Watch: WATCHES, S.Stop: STOP,
            S.Ask: QUESTIONS, S.Evidence: QUESTIONS, S.Compare: QUESTIONS,
            S.Film: FILM, S.Shot: FILM, S.Caption: FILM, S.Still: FILM,
        }[type(alt)]
        declares = alt.name.text if isinstance(alt, (S.Let, S.Param)) else None
        uses = set()
        if group == LETS:
            _names_used(alt, uses)
        sub = FILM_ORDER.get(type(alt), 0)
        return _Entry(group, sub, index, tuple(lines), declares, frozenset(uses), lead)

    def in_name_order(self, lets):
        """The lets and params: each after the names it uses, the rest in the program's order (K5, group 5).
        A statement moves only as far as its names need, so the earliest statement that is ready goes next (I3)."""
        declared = {}
        for position, entry in enumerate(lets):
            if entry.declares is not None:
                declared.setdefault(entry.declares, position)
        needs = [
            {declared[name] for name in entry.uses if name in declared and declared[name] != position}
            for position, entry in enumerate(lets)
        ]
        done, order, remaining = set(), [], list(range(len(lets)))
        while remaining:
            ready = [position for position in remaining if needs[position] <= done]
            if not ready:
                raise PrinterError("the lets and params name one another in a cycle (E310)")
            position = ready[0]
            remaining.remove(position)
            done.add(position)
            order.append(lets[position])
        return order

    def grouped(self, entries, lines):
        """Appends the statements to `lines` (the header's, which end where the first group begins), the groups of K5 a
        blank line apart.

        A comment that stands before a dedent is the end comment of the block (L3), so a statement's own comments that
        come to stand right after a block (K5 moved the statements about) are written as that block's end comments, at
        the column of the block's last line and before the blank line of the group: the text then reads back to the
        same tree, and print(parse(print(t))) = print(t) (K7)."""
        entries = sorted(entries, key=lambda e: (e.group, e.sub, e.index))
        groups = {}
        for entry in entries:
            groups.setdefault(entry.group, []).append(entry)
        if LETS in groups:
            groups[LETS] = self.in_name_order(groups[LETS])
        for group in sorted(groups):
            first = True
            for entry in groups[group]:
                code, comments = entry.lines[entry.lead:], entry.lines[:entry.lead]
                column = _last_code_column(lines)
                if comments and column:
                    lines.extend(" " * column + text for text in comments)
                    comments = ()
                if first:
                    lines.append("")
                    first = False
                lines.extend(comments)
                lines.extend(code)
        return lines

    def program(self, tree):
        lines = self.comments(tree.comments, 0)
        body = tree.body
        lines += self.comments(body.comments, 0)
        if isinstance(body, S.SceneFile):
            header = body.header
            lines += self.comments(header.comments, 0)
            lines.append("scene " + header.title.text)
            if header.annotations is not None:
                lines += self.annotations(header.annotations, 1)
        elif isinstance(body, S.PartFile):
            lines.append("part " + body.title.text)
        else:
            raise PrinterError(f"no form of {type(body).__name__}")
        entries = [self.statement_entry(i, st) for i, st in enumerate(body.statements)]
        self.grouped(entries, lines)
        return "\n".join(lines) + "\n"


def write_program(tree, constructs):
    """The program's text for a checked tree (K1): one statement a line, the groups of K5 one blank line apart, two
    spaces of indent a block level (K6), the comments kept before their statements (K7), and a final newline.

    `constructs` is the construct table (tables.load_constructs): each construct's phase and the order of its
    block's properties come from it; a word it does not hold is a PrinterError."""
    writer = _Writer(constructs)
    return writer.program(tree)
