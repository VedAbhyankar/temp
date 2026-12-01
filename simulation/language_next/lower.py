"""Sprint B23 of docs/project/plans/language_spec.md (section 12.2): the lowering of a checked program to its intermediate
form (I1 to I3, W1 to W3, K1 to K3).

lower(text) parses a program, checks it with every pass (names, the tiers and the axes, the statements, the slots and
the counts), and, where it has no error, lowers it to a form.Form: one list of Scene calls in six phases (I3), each
call a method of the Scene's interface with its arguments by parameter name, the causes and spans the program wrote,
and the default records of defaults.py. A construct lowers by its row of the construct table (W2): each call template
whose condition holds makes one call, its arguments the slots' values, the stated ones with their causes and spans, the
unstated ones with their defaults (K1, K2, K3). A watch, a stop, a bend, a model error and a law lower by W3. A program's
questions (ask, compare, evidence, find) are the form's `questions`, which sprint B25 writes; they lower to no call here.

The calls of a phase stand in the printer's groups (K5, I3), and within a group in the program's order, except that a
call moves after the calls that make the names it refers to, and no further (a stable topological order), so a force
written above its body is made after the body (D9).

Choices of this sprint, each recorded where the text is read:
- a template's argument that names an unstated slot with no default is omitted, so the Scene's own default takes it
  (the radius of a body); an unstated slot with a default takes that default, with its record's index where a record exists;
- the constant "none" lowers to the word none (Word("none")), which the run turns into Python's None (W2);
- a template's `not_if` reads a slot's value, stated or defaulted, and makes the call unless the slot holds the word
  (K1's `axes` made only where N is not 1), and `unless_any` makes it where none of the listed slots is stated (K2);
- a template's `build` and `build_args` give the argument `path` a Build value (K3), the builder and its arguments.

Includes and sweeps are not lowered here: their expansion (W1, B21) gives the families, and a program that has one is
refused with NotLowered. A construct whose row is `built = false` is refused with E224 (W11), as is a watch extreme
until build sprint B33 adds its call.

Standard library and the sibling modules of simulation/language_next only.
"""

from __future__ import annotations

import hashlib
import re
from collections import defaultdict
from dataclasses import dataclass

from simulation.language_next import check, defaults, errors, evaluate, expressions, form as F, lexer, names, parser
from simulation.language_next import signatures, stance, statements, tables, types
from simulation.language_next import syntax as S

GROUP_OF_PHASE = {1: 6, 2: 7, 3: 9, 4: 10, 5: 10}  # K5's groups: the bends, the settings, the declarations, the schedules
GROUP_MODEL = 8  # K5 group 8: the model errors and laws
GROUP_WATCH = 11  # K5 group 11: the watches
GROUP_STOP = 12  # K5 group 12: the stop
NONE = "none"  # the constant that lowers to Python's None (W2), as the word none in the form
AXIS_INDEX = {"x": 0, "y": 1, "z": 2}  # the Scene's axis numbers (scene._watched_axis)
MAKERS = ("add_body", "add_object", "add_rate_object", "add_rigid_body", "add_path")  # the calls that declare a name
_DIGITS = re.compile(r"[0-9]+")
_INTEGER = re.compile(r"[0-9]+")


class NotLowered(Exception):
    """A program or a feature the lowering does not build yet: its sprint or ruling is named in the message."""


class LowerError(Exception):
    """A program the lowering refuses: the errors of its checks (E1), or E224 for a construct not yet built (W11)."""

    def __init__(self, found):
        self.errors = tuple(found)
        super().__init__("; ".join(f"{e.code} {e.message}" for e in self.errors))


@dataclass(frozen=True)
class _Pending:
    """One call before its order is fixed: its phase and K5 group, the statement's index, the key it makes and the keys
    its references name (for the stable order), and the watch's label where it is a watch."""

    call: F.Call
    phase: int
    group: int
    index: int
    makes: tuple = None
    refers: tuple = ()
    label: str = None


def lower(text, *, file="program.scene", table=None) -> F.Form:
    """The intermediate form of a program (I1). Raises LowerError with the checks' errors, or with E224, and
    NotLowered where the program uses a feature this sprint does not build."""
    table = table if table is not None else tables.load_constructs()
    parsed = parser.parse_program(text, path=file)
    if parsed.errors or parsed.tree is None:
        raise LowerError(parsed.errors)
    return _Lowering(parsed, text, file, table).form()


def diagnose(text, *, file="program.scene", table=None) -> tuple:
    """The errors of a program's checks (E1) without lowering it, sorted by span: the parse's, or else the checks of
    _Lowering.checks. A value the checker leaves undecided is passed over (the check command, B26)."""
    table = table if table is not None else tables.load_constructs()
    parsed = parser.parse_program(text, path=file)
    if parsed.errors or parsed.tree is None:
        return tuple(parsed.errors)
    return tuple(_Lowering(parsed, text, file, table).checks(strict=False))


def _ordered(pending) -> list:
    """The calls in the order of I3: by phase, then by K5 group, then by the program's order; within a phase a call moves
    after the calls that make the names it refers to, and no further (a stable topological order)."""
    by_phase = defaultdict(list)
    for item in sorted(pending, key=lambda p: (p.phase, p.group, p.index)):
        by_phase[item.phase].append(item)
    out: list = []
    for phase in sorted(by_phase):
        out.extend(_stable(by_phase[phase]))
    return out


def _stable(items) -> list:
    rest = list(items)
    out = []
    while rest:
        pick = 0
        for i, candidate in enumerate(rest):
            blocked = any(
                other is not candidate and other.makes is not None and other.makes in candidate.refers
                for other in rest
            )
            if not blocked:
                pick = i
                break
        out.append(rest.pop(pick))
    return out


def _refs(args) -> tuple:
    keys: list = []

    def walk(value):
        if isinstance(value, F.Reference):
            keys.append((value.kind, value.name))
        elif isinstance(value, F.Vector):
            for component in value.components:
                walk(component)
        elif isinstance(value, F.Build):
            for part in value.args.values():
                walk(part)

    for argument in args.values():
        walk(argument.value)
    return tuple(keys)


def _dims(dimension) -> tuple:
    return (dimension.length, dimension.time, dimension.mass, dimension.temperature, dimension.current)


def _quantity(q, angle: int) -> F.QuantityValue:
    return F.QuantityValue(float(q.value), float(q.lower), float(q.upper), _dims(q.dimension), angle)


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class _Lowering:
    """The lowering of one parsed program: its checks, its values, and its calls in order."""

    def __init__(self, parsed, text: str, file: str, table):
        self.tree = parsed.tree
        self.declared = parsed.declared
        self.text = text
        self.file = file
        self.lines = text.split("\n")
        self.sources = {file: tuple(self.lines)}
        self.table = table
        self.units = tables.load(1).units
        self.statements = tuple(self.tree.body.statements)
        self.env: dict = {}
        self.axes = 1
        self.records: tuple = ()
        self.resolution = None
        self.stanced = None

    # ---- the form -----------------------------------------------------------------------------------------------

    def checks(self, *, strict: bool = True) -> list:
        """The errors of every check (E1), sorted by span and given once each: the names, the tiers and axes, the
        values, the slots and calls, the statements and the counts. Sets the program's axes, its resolution and its
        stance. With strict True a value the checker leaves undecided raises NotLowered, as the lowering needs; with
        False it is passed over, as the check command needs."""
        self.resolution = names.resolve(self.tree, file=self.file, source=self.text, constructs=self.table,
                                        declared=self.declared)
        self.stanced = stance.check(self.tree, file=self.file, source=self.text, table=self.table)
        self.axes = self.stanced.axes
        found = list(self.resolution.errors) + list(self.stanced.errors)
        found += self._values(self.resolution, strict)
        checked = check.check(self.tree, file=self.file, sources=self.sources, env=self.env, names=self.resolution,
                              table=self.table)
        found += list(checked.errors)
        found += list(statements.check(self.tree, file=self.file, source=self.text,
                                       resolution=self.resolution).errors)
        found += defaults.counts(self.tree, file=self.file, source=self.text, table=self.table)
        return sorted(dict.fromkeys(found), key=errors.sort_key)

    def form(self) -> F.Form:
        for statement in self.statements:
            if isinstance(statement.alternative, S.Include):
                raise NotLowered("an include: the parts are expanded before the lowering (W1, B21), which the "
                                 "lowering does not take yet")
            if isinstance(statement.alternative, S.Sweep):
                raise NotLowered("a sweep: the family's members are lowered per member (W1, B21), not yet")
        found = self.checks()
        if found:
            raise LowerError(found)
        stanced = self.stanced
        self.records = defaults.defaults_of(self.tree, file=self.file, source=self.text, table=self.table)
        pending: list = []
        for index, statement in enumerate(self.statements):
            pending.extend(self._statement(index, statement))
        ordered = _ordered(pending)
        watches = tuple(F.Watch(item.label, position) for position, item in enumerate(ordered) if item.label)
        return F.Form(
            source=F.Source(self.file, _sha256(self.text)),
            header=self._header(),
            tier=self._tier(stanced),
            axes=self.axes,
            params=self._params(),
            member={},
            calls=tuple(item.call for item in ordered),
            watches=watches,
            questions=(),
            defaults=tuple(self._default(record) for record in self.records),
        )

    def _values(self, resolution, strict: bool = True) -> list:
        """The lets and params, each evaluated once its names have values (the lets in their order of use, E310 aside)."""
        pending = {}
        for statement in self.statements:
            alt = statement.alternative
            if isinstance(alt, (S.Let, S.Param)):
                pending[alt.name.text] = alt
        errs: list = []
        progress = True
        while pending and progress:
            progress = False
            for name, alt in list(pending.items()):
                try:
                    outcome = evaluate.expression(alt.value, file=self.file, sources=self.sources, env=self.env)
                except types.Undecided:
                    continue
                self.env[name] = outcome
                errs.extend(outcome.errors)
                del pending[name]
                progress = True
        if pending and strict:
            raise NotLowered(f"{', '.join(pending)}: the value is undecided before the run, so the lowering cannot give it")
        return errs

    # ---- spans and text -------------------------------------------------------------------------------------------

    def _span_text(self, span: S.Span) -> str:
        last = span.end_col if span.end_line == span.start_line else span.start_col
        return f"{self.file}:{span.start_line}:{span.start_col}-{last}"

    def _espan(self, span: S.Span) -> errors.Span:
        last = span.end_col if span.end_line == span.start_line else span.start_col
        return errors.Span(self.file, span.start_line, span.start_col, last)

    def _slice(self, span: S.Span) -> str:
        if span.start_line != span.end_line:
            return " ".join(self.lines[span.start_line - 1: span.end_line])
        return self.lines[span.start_line - 1][span.start_col - 1: span.end_col]

    def _items_span(self, items) -> S.Span:
        first, last = items[0].span, items[-1].span
        return S.Span(first.start_line, first.start_col, last.end_line, last.end_col)

    def _item_text(self, item) -> str:
        if item.word is not None:
            return item.word.text
        if item.connective is not None:
            return item.connective.text
        text = self._slice(item.expression.span)
        if len(text) >= 2 and text[0] == '"' and text[-1] == '"':
            return text[1:-1]  # a quoted name or text: the text without its quotes (S2)
        return text

    def _items_text(self, items) -> str:
        return " ".join(self._item_text(item) for item in items)

    def _e224(self, span: S.Span, what: str) -> errors.Error:
        return errors.Error("E224", self._espan(span), f"{what} is in the language, and its lowering is not built",
                            "the re-opening that builds it")

    # ---- statements -----------------------------------------------------------------------------------------------

    def _statement(self, index, statement) -> list:
        alt = statement.alternative
        if isinstance(alt, S.Construct):
            return self._construct(index, alt, self._span_text(statement.span))
        if isinstance(alt, S.Bend):
            return [self._bend(index, statement, alt)]
        if isinstance(alt, S.ModelError):
            return [self._model(index, statement, alt)]
        if isinstance(alt, S.Laws):
            return [self._law(index, statement, name) for name in alt.names]
        if isinstance(alt, S.Watch):
            return self._watch(index, statement, alt)
        if isinstance(alt, S.Stop):
            return [self._stop(index, statement, alt)]
        return []  # tier, let, param, ask, compare, evidence, find: no call (W3)

    def _bend(self, index, statement, alt: S.Bend) -> _Pending:
        span = self._span_text(statement.span)
        items = alt.phrase.items
        if any(item.connective is not None and item.connective.text == "to" for item in items):
            raise NotLowered("a bend with a range (its pair of quantities, W3) is not lowered yet")
        if len(items) != 1:
            raise NotLowered(f"bend {alt.assumption.text}: its value is not one item")
        item = items[0]
        if item.expression is None:
            value = F.Word(self._item_text(item)) if item.word is not None else F.Switch(item.connective.text == "on")
            cause = None
        else:
            outcome = evaluate.expression(item.expression, file=self.file, sources=self.sources, env=self.env)
            cause = self._slice(item.span)
            value = self._value(outcome, count=bool(_INTEGER.fullmatch(cause)))
        args = {"assumption_id": F.Argument(F.Text(alt.assumption.text)),
                "value": F.Argument(value, cause, self._span_text(item.span))}
        return _Pending(F.Call("bend", 1, "bend", span, args), 1, GROUP_OF_PHASE[1], index, refers=_refs(args))

    def _model(self, index, statement, alt: S.ModelError) -> _Pending:
        span = self._span_text(statement.span)
        outcome = evaluate.expression(alt.value, file=self.file, sources=self.sources, env=self.env)
        args = {
            "label": F.Argument(F.Text(expressions.quoted_name(alt.label).text)),
            "size": F.Argument(self._value(outcome), self._slice(alt.value.span), self._span_text(alt.value.span)),
            "basis": F.Argument(F.Text(expressions.quoted_name(alt.method).text)),
            "source": F.Argument(F.Text(expressions.quoted_name(alt.source).text)),
        }
        return _Pending(F.Call("carry_model_error", 2, "model", span, args), 2, GROUP_MODEL, index)

    def _law(self, index, statement, name) -> _Pending:
        span = self._span_text(statement.span)
        args = {"law": F.Argument(F.Text(name.text)), "on": F.Argument(F.Switch(True))}
        return _Pending(F.Call("set_law_check", 2, "laws", span, args), 2, GROUP_MODEL, index)

    def _stop(self, index, statement, alt: S.Stop) -> _Pending:
        span = self._span_text(statement.span)
        if alt.at is not None:
            outcome = evaluate.expression(alt.at, file=self.file, sources=self.sources, env=self.env)
            args = {"time": F.Argument(self._value(outcome), self._slice(alt.at.span), self._span_text(alt.at.span))}
            return _Pending(F.Call("stop_at_time", 6, "stop", span, args), 6, GROUP_STOP, index)
        key = ("watch", alt.when.text)
        args = {"watch": F.Argument(F.Reference("watch", alt.when.text))}
        return _Pending(F.Call("stop_when", 6, "stop", span, args), 6, GROUP_STOP, index, refers=(key,), label=None)

    def _watch(self, index, statement, alt: S.Watch) -> list:
        span = self._span_text(statement.span)
        label = alt.head.text
        rest = alt.rest
        if rest is None or rest.target is None or rest.condition is None:
            raise NotLowered(f"the watch {label}: a watch without its target is not lowered yet")
        body = F.Reference("body", rest.target.name.text)
        steps = [step.text for step in rest.reading.steps]
        condition = rest.condition
        keyword = condition.keyword.text
        if keyword in ("max", "min"):
            raise LowerError([self._e224(statement.span, f"the watch {label} ({keyword})")])
        if keyword == "meets":
            second = F.Reference("body", condition.target.name.text)
            axis = self._axis(condition.on.text if condition.on is not None else None)
            args = {"first_id": F.Argument(body), "second_id": F.Argument(second), "axis": F.Argument(axis)}
            return [self._watch_call(index, span, "watch_meeting", args, label)]
        if keyword != "reaches":
            raise NotLowered(f"the watch {label}: {keyword} is not lowered yet")
        outcome = evaluate.expression(condition.expr, file=self.file, sources=self.sources, env=self.env)
        value = self._value(outcome)
        cause = self._slice(condition.expr.span)
        here = self._span_text(condition.expr.span)
        head = steps[0] if steps else None
        if head == "v":
            method, slot = "watch_velocity", "v"
            axis = self._axis(steps[1] if len(steps) > 1 else None)
        elif head == "displacement":
            method, slot = "watch_arrival", "displacement"
            axis = self._axis(steps[1] if len(steps) > 1 else None)
        elif head == "proper_time":
            raise NotLowered(f"the watch {label}: the proper time is Tier 13b's (A13.20), which is lowered later")
        elif len(steps) <= 1:
            method, slot = "watch_position", "x"
            axis = self._axis(head)
        else:
            raise NotLowered(f"the watch {label}: the reading {'.'.join(steps)} is not lowered yet")
        args = {"object_id": F.Argument(body), slot: F.Argument(value, cause, here), "axis": F.Argument(axis)}
        return [self._watch_call(index, span, method, args, label)]

    def _watch_call(self, index, span, method, args, label) -> _Pending:
        return _Pending(F.Call(method, 5, "watch", span, args), 5, GROUP_WATCH, index, makes=("watch", label),
                        refers=_refs(args), label=label)

    def _axis(self, name) -> F.Word | F.Count:
        """The Scene's axis of a watch (W3): None on a line, else the axis number of x, y or z."""
        if self.axes == 1 or name is None:
            return F.Word(NONE)
        if name not in AXIS_INDEX:
            raise NotLowered(f"the axis {name} is not x, y or z")
        return F.Count(AXIS_INDEX[name])

    # ---- constructs (W2, K1 to K3) --------------------------------------------------------------------------------

    def _construct(self, index, node: S.Construct, span: str) -> list:
        row = self.table.top.get(node.word.text)
        if row is None:
            raise NotLowered(f"{node.word.text}: the table holds no row for it (the checker reports it)")
        if not row.built:
            raise LowerError([self._e224(node.word.span, row.word)])
        matched = signatures._match_forms(row, node.phrase.items)
        if matched is None:
            raise NotLowered(f"{row.word}: the phrase matches no form (the checker reports it)")
        stated = {bound.name: bound.items for bound in matched[1]}
        props: dict = {}
        if node.block is not None:
            for child in node.block.constructs:
                if child.word.text in row.slots:
                    stated[child.word.text] = child.phrase.items  # a block's property is a slot of its owner (I6)
                else:
                    props[child.word.text] = child
        for word in props:
            prop_row = self.table.properties.get((row.word, word))
            if prop_row is not None and prop_row.calls:
                raise NotLowered(f"the property {word} of {row.word} has calls, which its sprint builds")
        owner = self._item_text(stated["name"][0]) if "name" in stated and stated["name"] else None
        record_owner = defaults._owner({"name": stated["name"]}, self.lines) if owner is not None else None
        out: list = []
        for template in row.calls:
            if not self._holds(template, row, stated, props):
                continue
            args = self._args(row, template, stated, record_owner)
            method = template["method"]
            makes = (row.word, owner) if method in MAKERS and owner is not None else None
            call = F.Call(method, row.phase, row.word, span, args)
            out.append(_Pending(call, row.phase, GROUP_OF_PHASE[row.phase], index, makes, _refs(args)))
        return out

    def _current(self, key, row, stated, props):
        """The text a slot or property holds: the stated one, else the default the row gives (K1's `if` and `not_if`)."""
        if key in stated:
            return self._items_text(stated[key])
        if key in props:
            return self._items_text(props[key].phrase.items) if props[key].phrase.items else None
        if key in row.slots and "default" in row.slots[key]:
            return row.slots[key]["default"]
        return None

    def _holds(self, template, row, stated, props) -> bool:
        def given(key):
            return key in stated or key in props

        if "when" in template and not given(template["when"]):
            return False
        if "unless" in template and given(template["unless"]):
            return False
        if "unless_any" in template and any(given(key) for key in template["unless_any"]):
            return False
        for key, word in template.get("if", {}).items():
            if self._current(key, row, stated, props) != word:
                return False
        for key, word in template.get("not_if", {}).items():
            if self._current(key, row, stated, props) == word:
                return False
        return True

    def _args(self, row, template, stated, record_owner) -> dict:
        args: dict = {}
        for param, source in template["args"].items():
            if source == NONE:
                args[param] = F.Argument(F.Word(NONE))
            elif source in row.slots:
                argument = self._slot_argument(row, source, stated, record_owner)
                if argument is not None:
                    args[param] = argument
            else:
                raise NotLowered(f"{row.word}: the template's argument {source!r} names no slot and is no constant")
        if "build" in template:
            parts: dict = {}
            for param, source in template["build_args"].items():
                argument = self._slot_argument(row, source, stated, record_owner)
                if argument is not None:
                    parts[param] = argument.value
            args["path"] = F.Argument(F.Build(template["build"], parts))  # K3: the builder and its arguments
        return args

    def _slot_argument(self, row, name, stated, record_owner):
        """The argument a slot gives its template: its stated value with cause and span, else its default with the
        index of its record, else None (the Scene's own default takes it)."""
        spec = row.slots[name]
        if name in stated:
            value, cause, span = self._stated_value(spec["type"], stated[name])
            return F.Argument(value, cause, span)
        if "default" in spec:
            index = self._record_index(row.word, name, record_owner)
            return F.Argument(self._default_value(spec["type"], spec["default"]), None, None, index)
        return None

    def _record_index(self, word, slot, owner):
        for index, record in enumerate(self.records):
            if record.construct == word and record.slot == slot and record.owner == owner:
                return index
        return None

    def _stated_value(self, type_text, items):
        """A stated value of a slot (I4): its value, its cause (the expression as written, or a name) and its span."""
        slot = check.slot_type(type_text, self.units)
        span = self._span_text(self._items_span(items))
        if slot.kind in ("word", "switch"):
            text = self._items_text(items)
            if slot.kind == "switch":
                return F.Switch(text == "on"), None, span
            return F.Word(text), None, span
        if type_text.startswith("ref "):
            return F.Reference(type_text.split()[1], self._items_text(items)), None, span
        if slot.kind == "untyped":
            return F.Text(self._items_text(items)), None, span
        if len(items) != 1:
            raise NotLowered(f"a slot of type {type_text} takes one value, and the program gives {len(items)}")
        item = items[0]
        if item.expression is not None:
            outcome = evaluate.expression(item.expression, file=self.file, sources=self.sources, env=self.env)
            cause = self._slice(item.span)
        else:
            name = item.word.text
            if name not in self.env:
                raise NotLowered(f"{name}: a name with no value to lower")
            outcome = self.env[name]
            cause = name
        return self._value(outcome, count=slot.kind == "count"), cause, span

    def _default_value(self, type_text, text):
        """A default of the table as an I4 value: a count, a word, zero or a quantity written as the table writes it."""
        slot = check.slot_type(type_text, self.units)
        if slot.kind == "count":
            return F.Count(int(text))
        if slot.kind == "switch":
            return F.Switch(text == "on")
        if slot.kind == "word":
            return F.Word(text)
        if text in ("zero", "origin"):
            zero = F.QuantityValue(0.0, 0.0, 0.0, _dims(slot.quantity.dimension), slot.quantity.angle)
            if slot.kind == "vector" and self.axes > 1:
                return F.Vector((zero,) * self.axes)
            return zero
        parsed = expressions.parse_expression(lexer.lex(text, self.file).tokens, 0, file=self.file)
        if not isinstance(parsed.node, S.Expr):
            raise NotLowered(f"the default {text!r} of a slot of type {type_text} is no expression")
        outcome = evaluate.expression(parsed.node, file=self.file, sources={self.file: (text,)}, env=self.env)
        return self._value(outcome, count=slot.kind == "count")

    def _value(self, outcome, *, count: bool = False):
        """An evaluated outcome as an I4 value: a vector, a count, or a quantity with its angle exponent."""
        t = outcome.type
        if isinstance(t, types.VectorType):
            return F.Vector(tuple(_quantity(component, t.angle) for component in outcome.value))
        if isinstance(t, types.QuantityType):
            if count:
                return F.Count(int(outcome.value.value))
            return _quantity(outcome.value, t.angle)
        raise NotLowered(f"a value of the type {evaluate.type_words(t)} has no I4 value yet")

    def _default(self, record) -> F.Default:
        spec = self.table.top[record.construct].slots[record.slot]
        return F.Default(record.construct, record.slot, self._default_value(spec["type"], record.value),
                         record.assumption, record.sentence)

    # ---- the header, the tier and the parameters ------------------------------------------------------------------

    def _header(self) -> dict:
        header = self.tree.body.header
        if header is None:
            return {}
        out = {"title": F.Text(expressions.quoted_name(header.title).text)}
        if header.annotations is not None:
            for child in header.annotations.constructs:
                out[child.word.text] = self._annotation(child.phrase.items)
        return out

    def _annotation(self, items):
        if len(items) == 1 and items[0].word is not None:
            return F.Word(items[0].word.text)
        if len(items) == 1 and items[0].expression is not None:
            text = self._slice(items[0].span)
            if text.startswith('"'):
                return F.Text(self._item_text(items[0]))
            outcome = evaluate.expression(items[0].expression, file=self.file, sources=self.sources, env=self.env)
            return self._value(outcome, count=bool(_INTEGER.fullmatch(text)))
        return tuple(F.Word(self._item_text(item)) for item in items if item.connective is None)

    def _tier(self, stanced) -> F.Tier:
        stated = None
        for statement in self.statements:
            if isinstance(statement.alternative, S.Tier):
                label = statement.alternative.label.text
                if not _DIGITS.fullmatch(label):
                    raise NotLowered(f"tier {label}: a tier with a letter is lowered by its sprint")
                stated = int(label)
        needed = int(_DIGITS.match(stanced.needed).group(0)) if stanced.needed else 0
        uses = []
        for statement in self.statements:
            alt = statement.alternative
            if isinstance(alt, S.Construct):
                row = self.table.top.get(alt.word.text)
                if row is not None and int(_DIGITS.match(row.tier).group(0)) > 0:
                    uses.append(F.TierUse(row.word, self._span_text(statement.span),
                                          int(_DIGITS.match(row.tier).group(0)), row.assumption))
        return F.Tier(stated, needed, tuple(uses))

    def _params(self) -> tuple:
        out = []
        for statement in self.statements:
            alt = statement.alternative
            if isinstance(alt, S.Param):
                label = expressions.quoted_name(alt.label).text if alt.label is not None else None
                out.append(F.Param(alt.name.text, self._value(self.env[alt.name.text]), label))
        return tuple(out)
