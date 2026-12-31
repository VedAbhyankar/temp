"""The lowering of a checked program to its intermediate form (I1 to I3, W1 to W3, K1 to K3).

lower(text) parses and checks a program and, where it has no error, gives a form.Form: Scene calls in six phases, each
with its arguments by parameter name, their causes and spans, and the default records of defaults.py. A construct
lowers by its row of the construct table: each call template whose condition holds makes one call. An unstated slot
takes its default; an unstated slot with no default is left to the Scene. A watch, a stop, a bend, a model error and a
law lower by W3. The questions lower to the form's `questions` and make no call.

Within a phase the calls keep the printer's groups (K5) and the program's order, except that a call moves after the
calls that make the names it reads (D9). A construct whose row is `built = false` is E224 (W11).
"""

from __future__ import annotations

import dataclasses
import hashlib
import re
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from simulation.language.lowering import film as film_module
from simulation.language.lowering import action, form as F
from simulation.language.checker import check, defaults, evaluate, expressions
from simulation.language.frontend import errors, expand, lexer
from simulation.language.frontend import parser, tables
from simulation.language.checker import signatures, stance, statements, types
from simulation.language.frontend import syntax as S

GROUP_OF_PHASE = {1: 6, 2: 7, 3: 9, 4: 10, 5: 10}  # K5's groups: the bends, the settings, the declarations, the schedules
GROUP_MODEL = 8  # K5 group 8: the model errors and laws
GROUP_WATCH = 11  # K5 group 11: the watches
GROUP_STOP = 12  # K5 group 12: the stop
ENGINE_COLUMN = "engine"  # the column of a word's row in the construct table: the string the Scene takes (note 161)


def engine_word(words: dict, text: str) -> str:
    """The Scene's string for a word of a slot (note 161): the table's `engine` column, or the word itself where the
    slot's words carry no such column (a word of one spelling in the engine, such as earth)."""
    return words.get(text, {}).get(ENGINE_COLUMN, text)


def _word_pair(text: str):
    """A word pair's value (K13, `ends fixed and fixed`): the builder of its two words (engine_values.word_pair), as
    an I4 value, the Build the run calls."""
    first, connective, second = text.split()
    if connective != "and":
        raise NotLowered(f"a word pair is written `a and b`, and the program gives {text!r}")
    return F.Build("simulation.language.lowering.engine_values.word_pair", {"first": F.Word(first), "second": F.Word(second)})


def _plain(value):
    """A dimensionless number's value (K13, A9.9): the builder that gives the float the Scene takes, from its quantity."""
    return F.Build("simulation.language.lowering.engine_values.plain", {"number": value})


# The bends that lean on the scene's axes (I3, amended 2026-12-02): A2.21's mass tensor is a matrix of the scene's axes,
# and the Scene refuses it in one axis, so the bend is made after `set_axes`, within phase 1's calls but behind the one
# call that makes the axes. The row of `axes` makes the name ("frame", "axes") that these bends refer to.
AXES_BENDS = ("A2.21",)
AXES_MADE = ("frame", "axes")

NONE = "none"  # the constant that lowers to Python's None (W2), as the word none in the form
AXIS_INDEX = {"x": 0, "y": 1, "z": 2}  # the Scene's axis numbers (scene._watched_axis)
MAKERS = ("add_body", "add_object", "add_rate_object", "add_rigid_body", "add_path", "add_curve", "add_static_body",  # names
          "add_point_charge", "add_shell", "add_wire", "add_loop", "add_magnet", "add_monopole",  # K16's sources
          "add_uniform_electric_field", "add_uniform_magnetic_field",  # K15's uniform fields
          "add_ring", "add_bar_on_rails", "add_copper_tube", "carry_magnet",  # K17: induction's named things
          "add_lagrangian_system", "add_string", "add_rocket")  # a system (Tier 10) is declared as ("system", name)
_DIGITS = re.compile(r"[0-9]+")
_INTEGER = re.compile(r"[0-9]+")


from simulation.language.stages import NotLowered, _flatten  # noqa: F401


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


def lower(text, *, file="program.scene", table=None, folder=None, root=None) -> F.Form:
    """The intermediate form of a program (I1), before the action IR. Its includes are read from `folder`, then from
    worlds/parts/ under `root` (S44). Raises LowerError with the errors of the link and the check, or with E224."""
    from simulation.language import stages

    linked = stages.link_stage(
        text, file=file, folder=Path(folder) if folder is not None else Path("."), root=root, table=table
    )
    for first in (linked.parsed.errors, linked.expansion.errors):  # the parse's, then the parts' (S44, S45)
        if first:
            raise LowerError(first)
    checked = stages.check_stage(linked, table=table)
    if linked.errors or checked.errors:
        raise LowerError(sorted(dict.fromkeys(linked.errors + checked.errors), key=errors.sort_key))
    return _Lowering(linked, checked, table if table is not None else tables.load_constructs()).form()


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


def _form_kind(form) -> str | None:
    """The literal after a form's name hole (K11): the joint's `distance` and `hinge`; None where the form has none."""
    named = False
    for element in form.elements:
        if isinstance(element, signatures.Hole):
            named = True
        elif isinstance(element, signatures.Literal) and named:
            return element.text
    return None


def _refs(args) -> tuple:
    keys: list = []

    def walk(value):
        if isinstance(value, F.Reference):
            keys.append((value.kind, value.name))
        elif isinstance(value, F.Anchor):  # K11: the body an anchor is taken from must be made first
            keys.append((value.reference.kind, value.reference.name))
            if value.offset is not None:
                walk(value.offset)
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


def _unsampled(expr) -> bool:
    """Whether an ask's expression reads bodies with no moment and no extreme anywhere (rule 6.6.8): at least one
    reading of an axis (Mars.y, Venus.v.x) and no `at`, `max` or `min` in the expression."""
    found = [node for node in S.walk(expr) if isinstance(node, S.Postfix)]
    if any(node.sample is not None or (node.primary.name is not None and node.primary.name.text.startswith("value_at_"))
           for node in found):
        return False
    return any(node.reading.steps and node.primary.name is not None and len(node.reading.steps) <= 2
               and node.reading.steps[-1].text in ("x", "y", "z") for node in found)


def _reads(node) -> bool:
    """Whether a node of the program holds a reading: a name's reading or sample (W6), anywhere below it."""
    if isinstance(node, S.Postfix) and (node.reading.steps or node.sample is not None):
        return True
    if isinstance(node, (tuple, list)):
        return any(_reads(part) for part in node)
    if dataclasses.is_dataclass(node) and not isinstance(node, (S.Span, S.Token)):
        return any(_reads(getattr(node, field.name)) for field in dataclasses.fields(node)
                   if field.name not in ("span", "comments"))
    return False


def _scalar(question):
    """A question used as an operand of arithmetic: a list of readings (at each) takes none (W6), so it is refused."""
    if question.kind == "at_each":
        raise NotLowered(f"{question.span}: a reading at each occurrence is a list, and takes no arithmetic yet (W6)")
    return question


def _unquote(token):
    """A label's text: a STRING token's text without its quotes (S2), or None where the program gives no label."""
    if token is None:
        return None
    text = token.text
    return text[1:-1] if len(text) >= 2 and text[0] == '"' and text[-1] == '"' else text


class _Lowering:
    """The lowering of one parsed program: its checks, its values, and its calls in order."""

    def __init__(self, linked, checked, table):
        self.tree = linked.parsed.tree
        self.text = linked.text  # the program as written: its hash is the form's source (I1)
        self.file = linked.file
        self.flat = linked.flat  # the program with its parts in place (W1)
        self.origin = linked.origin  # the file and line of each line of the flat text, counted from 1
        self.parts = tuple(linked.parts)
        self.lines = self.flat.split("\n")
        self.sources = {self.file: tuple(self.lines)}
        self.table = table
        self.units = tables.load().units
        self.statements = tuple(self.tree.body.statements)
        self.checked = checked
        self.env = dict(checked.env)
        self.axes = checked.axes
        self.world = checked.world
        self.resolution = linked.resolution
        self.records: tuple = ()

    # ---- the form -----------------------------------------------------------------------------------------------

    def form(self) -> F.Form:
        if self.checked.pending:
            raise NotLowered(f"{', '.join(self.checked.pending)}: the value is undecided before the run, so the lowering "
                             "cannot give it")
        self.records = defaults.defaults_of(self.tree, file=self.file, source=self.flat, table=self.table)
        pending: list = []
        for index, statement in enumerate(self.statements):
            pending.extend(self._statement(index, statement))
        if self.world is not None:  # the action's rows lower to one call, at the first row's place (phase 3)
            first = next(i for i, st in enumerate(self.statements) if isinstance(st.alternative, S.Construct)
                         and st.alternative.word.text in action.ACTION_WORDS)
            call = action.rows_call(self.world, self._span_text(self.statements[first].span))
            pending.append(_Pending(call, 3, GROUP_OF_PHASE[3], first, ("system", "world")))
        ordered = _ordered(pending)
        watches = tuple(F.Watch(item.label, position) for position, item in enumerate(ordered) if item.label)
        return F.Form(
            source=F.Source(self.file, _sha256(self.text), self.parts),
            header=self._header(),
            tier=self._tier(),
            axes=self.axes,
            params=self._params(),
            calls=tuple(item.call for item in ordered),
            watches=watches,
            questions=tuple(self._question(statement) for statement in self.statements
                            if isinstance(statement.alternative, (S.Ask, S.Compare, S.Evidence))),
            defaults=tuple(self._default(record) for record in self.records),
            film=self._film(),
        )

    def _film(self):
        """The film section (S60 to S64): the film statements, presentation only, no Scene call. None where the program
        has none."""
        alts = [s for s in self.statements if isinstance(s.alternative, (S.Film, S.Shot, S.Caption, S.Still))]
        if not alts:
            return None

        def time(expr):
            return self._value(evaluate.expression(expr, file=self.file, sources=self.sources, env=self.env))

        fps, size, shots, captions, stills = None, None, [], [], []
        for statement in alts:
            alt, span = statement.alternative, self._span_text(statement.span)
            if isinstance(alt, S.Film):
                fps = int(alt.fps.text) if alt.fps is not None else fps
                size = (int(alt.width.text), int(alt.height.text)) if alt.width is not None else size
            elif isinstance(alt, S.Shot):
                seconds = repr(float(alt.seconds.text))
                view = None
                if alt.block is not None:  # the view lines of a space shot, checked before (statements.film)
                    view, _ = film_module.read_view(alt.block, lambda e: film_module.outcome_value(
                        evaluate.expression(e, file=self.file, sources=self.sources, env=self.env)),
                        film_module.quoted_name)
                shots.append(F.Shot(alt.layout.text, time(alt.start), time(alt.end), seconds, span, view))
            elif isinstance(alt, S.Caption):
                captions.append(F.Caption(time(alt.at), _unquote(alt.text), span))
            else:
                stills.append(F.Still(time(alt.at), span))
        return F.Film(fps, size, tuple(shots), tuple(captions), tuple(stills))

    # ---- spans and text -------------------------------------------------------------------------------------------

    def _where(self, line: int):
        """The file and its line of a line of the flat text (W1): a part's line is the part's own."""
        if self.origin is None:
            return self.file, line
        return self.origin[line - 1]

    def _span_text(self, span: S.Span) -> str:
        last = span.end_col if span.end_line == span.start_line else span.start_col
        file, line = self._where(span.start_line)
        return f"{file}:{line}:{span.start_col}-{last}"

    def _espan(self, span: S.Span) -> errors.Span:
        last = span.end_col if span.end_line == span.start_line else span.start_col
        file, line = self._where(span.start_line)
        return errors.Span(file, line, span.start_col, last)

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
        return []  # tier, let, param, ask, compare, evidence, find, film, shot, caption, still: no call (W3)

    # ---- questions (W6, I5; B25b) ---------------------------------------------------------------------------------

    def _question(self, statement) -> F.Question:
        """An ask, a compare or an evidence as its Question (I5): its kind, its span, its label and its operands (W6,
        W8, W9)."""
        alt = statement.alternative
        if isinstance(alt, S.Evidence):
            return self._evidence(statement)
        span = self._span_text(statement.span)
        if isinstance(alt, S.Compare):
            left, right = self._operand(alt.left), self._operand(alt.right)
            return F.Question("compare", span, _unquote(alt.label), {"left": left, "right": right})
        if alt.variant is not None:
            raise NotLowered(f"{span}: a question with a variant (W7) is not lowered yet (B25b's next sprint)")
        body = alt.body
        expr = body.assigned if body.assigned is not None else body.expression
        label = body.name.text if body.name is not None and body.assigned is not None else _unquote(alt.label)
        if _unsampled(expr):  # rule 6.6.8: readings with no moment are a function of time, a series
            self._scanning = True
            try:
                inner = self._operand(expr)
            finally:
                self._scanning = False
            title = _unquote(alt.label)
            return F.Question("series", span, label, {"of": _scalar(inner), "title": F.Text(title or label or "")})
        question = self._operand(expr)
        return F.Question(question.kind, question.span, label, question.args)

    def _operand(self, expr) -> F.Question:
        """A question's expression as one Question with no label (W6): one reading, with its moment, extreme or window,
        or an expression over readings and literals, a tree of Questions (B25b's next sprint, W6)."""
        return self._expr_question(expr)

    def _expr_question(self, expr) -> F.Question:
        """An expression (S.Expr) as a Question: a literal where no reading is in it, else the operator Questions over
        its terms, each Question's span the text it covers (W6). `a - b` is kind "arith" with op, left and right."""
        span = self._span_text(expr.span)
        if not _reads(expr):
            return self._literal(expr, span)
        if not expr.rest:
            return self._term_question(expr.first)
        result = self._term_question(expr.first)
        for op, term in expr.rest:
            right = self._term_question(term)
            result = F.Question("arith", self._span_text(S.join(expr.first.span, term.span)), None,
                                {"op": F.Word(op.text), "left": _scalar(result), "right": _scalar(right)})
        return result

    def _term_question(self, term) -> F.Question:
        """A term (S.Term): its unaries joined by `*` and `/`."""
        if not term.rest:
            return self._unary_question(term.first)
        result = self._unary_question(term.first)
        for op, factor in term.rest:
            right = self._unary_question(factor)
            result = F.Question("arith", self._span_text(S.join(term.first.span, factor.span)), None,
                                {"op": F.Word(op.text), "left": _scalar(result), "right": _scalar(right)})
        return result

    def _unary_question(self, unary) -> F.Question:
        """A unary (S.Unary): a minus sign is kind "negate" over its operand; else the power."""
        if unary.minus is None:
            return self._power_question(unary.operand)
        span = self._span_text(unary.span)
        if not _reads(unary):
            return self._literal(unary, span)
        return F.Question("negate", span, None, {"of": _scalar(self._unary_question(unary.operand))})

    def _power_question(self, power) -> F.Question:
        """A power (S.Power): the base, with a constant exponent p/q as kind "power" (E-free: the check made it)."""
        base = self._postfix_question(power.base)
        if power.exponent is None:
            return base
        p, q = power.exponent.ratio()
        args = {"of": _scalar(base), "exponent": F.Count(p)}
        if q != 1:
            args["root"] = F.Count(q)
        return F.Question("power", self._span_text(power.span), None, args)

    def _postfix_question(self, postfix) -> F.Question:
        """A reading, a call over readings, a grouping, or a literal with no reading in it (S.Postfix)."""
        span = self._span_text(postfix.span)
        primary = postfix.primary
        if postfix.reading.steps or postfix.sample is not None:
            return self._reading(postfix, span)
        if not _reads(postfix):
            return self._literal(postfix, span)
        if primary.name is not None and primary.arguments is not None and primary.name.text in ("value_at_min", "value_at_max"):
            slots = evaluate.function_slots(primary)
            if len(slots) != 2:
                raise NotLowered(f"{span}: {primary.name.text} takes the expression that turns and the expression to read there")
            self._scanning = True
            try:
                key, other = self._expr_question(slots[0]), self._expr_question(slots[1])
            finally:
                self._scanning = False
            return F.Question("scan", span, None, {"of": _scalar(key), "kind": F.Word(primary.name.text[-3:]),
                                                   "time": F.Word("value"), "other": _scalar(other)})
        if primary.name is not None and primary.arguments is not None:
            args = tuple(self._expr_question(slot) for slot in evaluate.function_slots(primary))
            return F.Question("call", span, None, {"name": F.Word(primary.name.text), "args": args})
        if len(primary.items) == 1 and primary.unit is None:
            return self._expr_question(primary.items[0])
        raise NotLowered(f"{span}: a vector of readings is not lowered yet (W6)")

    def _literal(self, node, span: str) -> F.Question:
        """A part of the expression with no reading in it: its value, evaluated once by the walk of the program (W6)."""
        if isinstance(node, S.Postfix):
            expr = statements._as_expr(node)
        elif isinstance(node, S.Unary):
            term = S.Term(first=node, rest=(), comments=(), span=node.span)
            expr = S.Expr(first=term, rest=(), comments=(), span=node.span)
        else:
            expr = node
        outcome = evaluate.expression(expr, file=self.file, sources=self.sources, env=self.env)
        return F.Question("literal", span, None, {"value": self._value(outcome)})

    def _evidence(self, statement) -> F.Question:
        """evidence "THEORY": P against dataset KEY "L" [with model "M"] as its Question (W9, S25): the prediction as an
        expression, the dataset key and the label, and the model's label where the program gives one."""
        alt = statement.alternative
        span = self._span_text(statement.span)
        args = {
            "theory": F.Text(_unquote(alt.theory)),
            "prediction": self._operand(alt.prediction),
            "key": F.Text(alt.record.key.text),
            "label": F.Text(_unquote(alt.record.label)),
        }
        if alt.model is not None:
            args["model"] = F.Text(_unquote(alt.model))
        return F.Question("evidence", span, None, args)

    def _reading(self, postfix: S.Postfix, span: str) -> F.Question:
        """A reading of a body (with its sample, W6) or a watch's k-th occurrence's time (E[k].time)."""
        primary, steps, sample = postfix.primary, postfix.reading.steps, postfix.sample
        if primary.name is None:
            return self._scan(postfix, span)
        name = primary.name.text
        if self._is_watch(name):
            return self._occurrence(name, steps, span, sample)
        if self._is_row(name, "variable") and sample is None:  # annex C: a variable's value at the stop
            return F.Question("variable", span, None, {"variable": F.Reference("variable", name),
                                                       "reading": F.Word(steps[0].text)})
        if self._is_field(name) and sample is None:  # annex C: a field's reading of the run
            return F.Question("field", span, None, {"field": F.Reference("field", name),
                                                    "reading": F.Word(steps[0].text)})
        words = [step.text for step in steps]
        if sample is None and getattr(self, "_scanning", False):  # inside `(expr) max`: the reading at the scan's moment
            if len(words) == 1 and words[0] in ("x", "y", "z"):
                role, axis = "x", words[0]
            elif len(words) == 2 and words[0] in ("v", "a") and words[1] in ("x", "y", "z"):
                role, axis = words
            else:
                raise NotLowered(f"{span}: a reading inside a scan names one axis, such as Mars.y or Mars.v.x")
            return F.Question("now", span, None, {"body": F.Reference("body", name), "role": F.Word(role),
                                                   "axis": F.Word(axis)})
        if sample is None:
            raise NotLowered(f"{span}: a reading with no moment and no extreme is not answered yet (W6)")
        if words in ([], ["v"]) and self._is_coordinate(name):
            # rule 6.6.3a: a coordinate of an action world (`along at 2 s`) or its rate (`along.v at 2 s`)
            return self._axis_reading(name, "v" if words else "x", "x", sample, span)
        if not words:  # rule 6.6.3a: a body's place at a moment, `Ball at 2 s`, the vector of its axes
            return self._vector_reading(name, "x", sample, span)
        if len(words) == 1 and words[0] in ("v", "a"):
            return self._vector_reading(name, words[0], sample, span)
        if len(words) == 1 and words[0] in ("x", "y", "z"):
            role, axis = "x", words[0]
        elif len(words) == 2 and words[0] in ("v", "a") and words[1] in ("x", "y", "z"):
            role, axis = words[0], words[1]
        else:
            raise NotLowered(f"{span}: a reading with no axis, such as a vector, is not answered yet")
        return self._axis_reading(name, role, axis, sample, span)

    def _is_coordinate(self, name) -> bool:
        """Whether a name is a `coordinate` row's (an action world's generalized coordinate, rule 6.6.3a)."""
        for st in self.statements:
            alt = st.alternative
            if isinstance(alt, S.Construct) and alt.word.text == "coordinate":
                first = next((i for i in alt.phrase.items if i.word is not None), None)
                if first is not None and first.word.text == name:
                    return True
        return False

    def _is_field(self, name) -> bool:
        """Whether a name is a `field`, `gauge`, or general-solver field construct row (annex C)."""
        return any(
            self._is_row(name, w)
            for w in (
                "field",
                "gauge",
                "fluid_box",
                "acoustic_box",
                "acoustic_3d",
                "maxwell_fdtd",
                "gpe_field",
                "lindblad_system",
                "elastic_solid",
                "fem_domain",
                "plasma_mhd",
                "vlasov_plasma",
                "dirac_field",
                "eigen_well",
                "rg_flow",
                "bssn_spacetime",
                "bridge",
                "microphone",
                "couple",
                "mesh_world",
                "unified_world",
                "world_entity",
                "reacting_flow",
                "adaptive_fem3d",
                "fluid_box_3d",
                "reacting_flow_3d",
                "elasticity_fem3d",
                "nonlinear_fem3d",
                "unstructured_cfd_3d",
                "gpu_compute",
            )
        )

    def _is_row(self, name, word) -> bool:
        """Whether a name is the name of a row of the word (annex C: `field`, `variable`)."""
        for st in self.statements:
            alt = st.alternative
            if isinstance(alt, S.Construct) and alt.word.text == word:
                first = next((i for i in alt.phrase.items if i.word is not None), None)
                if first is not None and first.word.text == name:
                    return True
        return False
    def _scan(self, postfix: S.Postfix, span: str) -> F.Question:
        """`(EXPR) max` or `(EXPR).time max` (core row `scan`): EXPR is an expression over readings with no moment, the
        extreme of its values over the run, or the moment of that extreme."""
        primary, steps, sample = postfix.primary, postfix.reading.steps, postfix.sample
        words = [step.text for step in steps]
        if (sample is None or sample.keyword.text not in ("max", "min") or primary.items is None
                or len(primary.items) != 1 or primary.unit is not None or words not in ([], ["time"])):
            raise NotLowered(f"{span}: a question that begins with no name is `(expression) max` or "
                             f"`(expression).time max` (and `min`)")
        self._scanning = True
        try:
            inner = self._expr_question(primary.items[0])
        finally:
            self._scanning = False
        return F.Question("scan", span, None, {"of": _scalar(inner), "kind": F.Word(sample.keyword.text),
                                               "time": F.Word("time" if words else "value")})

    def _vector_reading(self, name, role, sample, span) -> F.Question:
        """A vector reading `B.v at M` (W6): each axis of the scene's N axes read at the moment M, the readings in one
        vector question (the parts in the axes' order). An extreme or a reading at each occurrence is not a vector yet."""
        if sample.keyword.text != "at" or sample.moment.event is not None:
            raise NotLowered(f"{span}: a vector reading takes one moment; an extreme or each occurrence is not lowered for a vector yet (W6)")
        parts = tuple(self._axis_reading(name, role, axis, sample, span) for axis in ("x", "y", "z")[:self.axes])
        return F.Question("vector", span, None, {"parts": parts})

    def _axis_reading(self, name, role, axis, sample, span) -> F.Question:
        """A reading of one axis of a body (W6): its extreme, its value at each occurrence of an event, or at a moment."""
        args = {"body": F.Reference("body", name), "role": F.Word(role), "axis": F.Word(axis)}
        if sample.keyword.text in ("max", "min"):
            return F.Question("extreme", span, None, {**args, "kind": F.Word(sample.keyword.text)})
        moment = sample.moment
        if moment.event is not None:
            return F.Question("at_each", span, None, {**args, "event": F.Reference("watch", moment.event.text)})
        if moment.primary is not None and moment.primary.name is not None and self._is_watch(moment.primary.name.text):
            if moment.reading is not None and moment.reading.steps:
                raise NotLowered(f"{span}: a moment that is an event's occurrence is not lowered yet")
            return F.Question("at", span, None, {**args, "event": F.Reference("watch", moment.primary.name.text)})
        postfix_time = S.Postfix(primary=moment.primary, reading=moment.reading, sample=None, comments=(),
                                 span=moment.span)
        if _reads(statements._as_expr(postfix_time)):  # rule 6.6.3b: a moment read from the run, `(first.time * 2)`
            return F.Question("at", span, None, {**args, "time": _scalar(self._expr_question(
                statements._as_expr(postfix_time)))})
        outcome = evaluate.expression(statements._as_expr(postfix_time), file=self.file, sources=self.sources,
                                      env=self.env)
        return F.Question("at", span, None, {**args, "time": self._value(outcome)})

    def _occurrence(self, name, steps, span, sample) -> F.Question:
        """E[k].time: the window of the k-th occurrence of a watch (W6, from 1)."""
        words = [step.text for step in steps]
        if sample is not None or words[-1:] != ["time"] or len(words) > 2:
            raise NotLowered(f"{span}: a watch's reading other than its time is not lowered yet (W6)")
        index = 1
        if len(words) == 2:
            if steps[0].kind is not S.TokenKind.NUMBER:
                raise NotLowered(f"{span}: a watch's occurrence is written with an index, E[k].time (W6)")
            index = int(words[0])
        return F.Question("window", span, None, {"event": F.Reference("watch", name), "k": F.Count(index)})

    def _is_watch(self, name) -> bool:
        decl = self.resolution.declarations.get((None, name))
        return decl is not None and decl.kind == "watch"

    def _bend(self, index, statement, alt: S.Bend) -> _Pending:
        span = self._span_text(statement.span)
        items = alt.phrase.items
        if any(item.connective is not None and item.connective.text == "to" for item in items):
            return self._bend_range(index, statement, alt, span)
        if len(items) != 1:
            raise NotLowered(f"bend {alt.assumption.text}: its value is not one item")
        item = items[0]
        at_time_arg = None
        if item.expression is not None:
            # Support mid-run `bend A<t>.<n> <value> at <time>` where `<value> at <time>` parsed as Postfix
            unary = item.expression.first.first if (not item.expression.rest and not item.expression.first.rest) else None
            power = unary.operand if (unary is not None and unary.minus is None and isinstance(unary.operand, S.Power)) else None
            pf = power.base if (power is not None and power.exponent is None and isinstance(power.base, S.Postfix)) else None
            if pf is not None and pf.sample is not None and pf.sample.keyword.text == "at":
                moment = pf.sample.moment
                t_pf = S.Postfix(primary=moment.primary, reading=moment.reading, sample=None, comments=(), span=moment.span)
                t_out = evaluate.expression(statements._as_expr(t_pf), file=self.file, sources=self.sources, env=self.env)
                at_time_arg = F.Argument(self._value(t_out), self._slice(moment.span), self._span_text(moment.span))
                if pf.primary.name is not None and not pf.reading.steps:
                    word_txt = pf.primary.name.text
                    bend = stance._bends().get(alt.assumption.text)
                    value = F.Word(stance.choice_of(bend, word_txt) or word_txt) if (bend is not None and bend.kind == "choice") else F.Word(word_txt)
                    cause = word_txt
                else:
                    val_pf = S.Postfix(primary=pf.primary, reading=pf.reading, sample=None, comments=(), span=pf.primary.span)
                    val_out = evaluate.expression(statements._as_expr(val_pf), file=self.file, sources=self.sources, env=self.env)
                    cause = self._slice(pf.primary.span)
                    value = self._value(val_out, count=bool(_INTEGER.fullmatch(cause)))
                args = {
                    "at_time": at_time_arg,
                    "assumption_id": F.Argument(F.Text(alt.assumption.text)),
                    "value": F.Argument(value, cause, self._span_text(pf.primary.span)),
                }
                return _Pending(F.Call("schedule_bend", 2, "bend", span, args), 2, GROUP_OF_PHASE[2], index, refers=_refs(args))
            outcome = evaluate.expression(item.expression, file=self.file, sources=self.sources, env=self.env)
            cause = self._slice(item.span)
            value = self._value(outcome, count=bool(_INTEGER.fullmatch(cause)))
        else:
            value = F.Word(self._item_text(item)) if item.word is not None else F.Switch(item.connective.text == "on")
            bend = stance._bends().get(alt.assumption.text)
            if isinstance(value, F.Word) and bend is not None and bend.kind == "choice":  # decision A8.5: `_` is a space
                value = F.Word(stance.choice_of(bend, value.word) or value.word)
            cause = None
        args = {"assumption_id": F.Argument(F.Text(alt.assumption.text)),
                "value": F.Argument(value, cause, self._span_text(item.span))}
        return self._bend_pending(alt, span, args, index)

    def _bend_pending(self, alt, span, args, index) -> _Pending:
        """A bend's pending call: phase 1, or phase 2 behind `set_axes` where its assumption leans on the axes (I3)."""
        if alt.assumption.text in AXES_BENDS:
            return _Pending(F.Call("bend", 2, "bend", span, args), 2, GROUP_OF_PHASE[2], index,
                            refers=(*_refs(args), AXES_MADE))
        return _Pending(F.Call("bend", 1, "bend", span, args), 1, GROUP_OF_PHASE[1], index, refers=_refs(args))

    def _bend_range(self, index, statement, alt: S.Bend, span) -> _Pending:
        """A bend's range, `0 to 2` (W3, D22): its two ends, each a quantity, as one pair (I4)."""
        items = alt.phrase.items
        k = next(i for i, item in enumerate(items) if item.connective is not None and item.connective.text == "to")
        ends = []
        for part in (items[:k], items[k + 1:]):
            if len(part) != 1 or part[0].expression is None:
                raise NotLowered(f"bend {alt.assumption.text}: a range's ends are one value each")
            outcome = evaluate.expression(part[0].expression, file=self.file, sources=self.sources, env=self.env)
            ends.append(self._value(outcome))
        if not all(isinstance(end, F.QuantityValue) for end in ends):
            raise NotLowered(f"bend {alt.assumption.text}: a range's ends are quantities")
        cause = self._slice(self._items_span(items))
        args = {"assumption_id": F.Argument(F.Text(alt.assumption.text)),
                "value": F.Argument(F.Pair(ends[0], ends[1]), cause, self._span_text(self._items_span(items)))}
        return self._bend_pending(alt, span, args, index)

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
        steps = [step.text for step in rest.reading.steps]
        condition = rest.condition
        keyword = condition.keyword.text
        decl = self.resolution.declarations.get((None, rest.target.name.text))
        if decl is not None and decl.kind == "field" and len(steps) == 1 and keyword == "reaches":
            outcome = evaluate.expression(condition.expr, file=self.file, sources=self.sources, env=self.env)
            value = self._value(outcome)
            cause = self._slice(condition.expr.span)
            here = self._span_text(condition.expr.span)
            args = {
                "solver_name": F.Argument(F.Text(rest.target.name.text)),
                "member": F.Argument(F.Text(steps[0])),
                "target": F.Argument(value, cause, here),
            }
            return [self._watch_call(index, span, "watch_general", args, label)]
        body = F.Reference("body", rest.target.name.text)
        if keyword in ("max", "min"):
            return [self._extremum(index, span, body, steps, keyword, label)]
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
        if self._is_coordinate(rest.target.name.text) and steps in ([], ["v"]):  # rule 6.6.3b: one quantity
            method, slot = ("watch_velocity", "v") if steps else ("watch_position", "x")
            args = {"object_id": F.Argument(F.Reference("coordinate", rest.target.name.text)),
                    slot: F.Argument(value, cause, here), "axis": F.Argument(self._axis(None))}
            return [self._watch_call(index, span, method, args, label)]
        if head == "v":
            method, slot = "watch_velocity", "v"
            axis = self._axis(steps[1] if len(steps) > 1 else None)
        elif head == "displacement":
            method, slot = "watch_arrival", "displacement"
            axis = self._axis(steps[1] if len(steps) > 1 else None)
        elif head == "theta" and len(steps) == 1:  # A1: a rod's angle, a coordinate of the action world
            coordinate = F.Reference("coordinate", f"{rest.target.name.text}.theta")
            args = {"object_id": F.Argument(coordinate), "x": F.Argument(value, cause, here),
                    "axis": F.Argument(self._axis(None))}
            return [self._watch_call(index, span, "watch_position", args, label)]
        elif head == "proper_time":  # W3, A13.20: when the body's own clock reads tau
            args = {"object_id": F.Argument(body), "tau": F.Argument(value, cause, here)}
            return [self._watch_call(index, span, "watch_proper_time", args, label)]
        elif len(steps) <= 1:
            method, slot = "watch_position", "x"
            axis = self._axis(head)
        else:
            raise NotLowered(f"the watch {label}: the reading {'.'.join(steps)} is not lowered yet")
        args = {"object_id": F.Argument(body), slot: F.Argument(value, cause, here), "axis": F.Argument(axis)}
        return [self._watch_call(index, span, method, args, label)]

    def _extremum(self, index, span, body, steps, kind, label) -> _Pending:
        """A watch on a reading's extremum (W3, D26; B33): `watch W: B.y max` is watch_extremum(B, "position", axis,
        "max"), and `B.v.y max` the velocity's, with the axis as _axis gives it."""
        head = steps[0] if steps else None
        if head == "v":
            reading, name = "velocity", steps[1] if len(steps) > 1 else None
        elif len(steps) <= 1:
            reading, name = "position", head
        else:
            raise NotLowered(f"the watch {label}: the reading {'.'.join(steps)} is not lowered yet")
        args = {"object_id": F.Argument(body), "reading": F.Argument(F.Text(reading)),
                "axis": F.Argument(self._axis(name)), "kind": F.Argument(F.Text(kind))}
        return self._watch_call(index, span, "watch_extremum", args, label)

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
        owned: list = []  # K6: the properties with calls of their own (a rocket's stages), lowered in their place
        if node.block is not None:
            for child in node.block.constructs:
                if child.word.text in row.slots:
                    stated[child.word.text] = child.phrase.items  # a block's property is a slot of its owner (I6)
                    continue
                prop_row = self.table.properties.get((row.word, child.word.text))
                if prop_row is not None and prop_row.calls:
                    owned.append(child)
                else:
                    props[child.word.text] = child
        extra: dict = {}  # K8: every quantity of the owner's property rows is a slot of the owner, stated or not
        for (owner_word, _), prop_row in self.table.properties.items():
            if owner_word == row.word:
                extra.update({name: spec for name, spec in prop_row.slots.items()
                              if name not in row.slots and not spec["type"].startswith(signatures._WORD_TYPE)})  # a property's `name` (a stage names its rocket) does not replace the owner's own
        for word in props:
            prop_row = self.table.properties.get((row.word, word))
            if prop_row is not None and prop_row.slots:  # K8: a stated property's quantities are stated (K3's kind)
                bound = signatures._match_forms(prop_row, props[word].phrase.items)
                if bound is None:
                    raise NotLowered(f"{word}: the phrase matches no form (the checker reports it)")
                stated.update({name.name: name.items for name in bound[1]})
        if extra:
            row = dataclasses.replace(row, slots={**row.slots, **extra})
        owner = self._item_text(stated["name"][0]) if "name" in stated and stated["name"] else None
        record_owner = defaults._owner({"name": stated["name"]}, self.lines) if owner is not None else None
        out: list = []
        form = _form_kind(matched[0])
        for template in row.calls:
            if not self._holds(template, row, stated, props, form):
                continue
            args = self._args(row, template, stated, record_owner)
            method = template["method"]
            phase = template.get("phase", row.phase)  # K4: a schedule's template is phase 5 of I3, its row phase 4
            makes = (row.declares or row.word, owner) if method in MAKERS and owner is not None else None
            if method == "set_axes":
                makes = AXES_MADE
            call = F.Call(method, phase, row.word, span, args)
            out.append(_Pending(call, phase, GROUP_OF_PHASE[phase], index, makes, _refs(args)))
        for word, child in props.items():
            prop_row = self.table.properties.get((row.word, word))
            if prop_row is not None and prop_row.calls:  # K15: a body's charge is set_charge, phase 4 (W2)
                out.extend(self._property(index, span, row, owner, prop_row, child))
        for child in owned:
            out.extend(self._owned(index, span, row, stated, child, owner))
        return out

    def _owned(self, index, span, row, stated, child: S.Construct, owner=None) -> list:
        """K6: a property with calls of its own, made in its place. Its stated values are its phrase's and its block's
        slots; its `name` slot is the owner's name, so a call names the owner's body (a stage's rocket_id, a turning's
        rocket_id). Its calls are whole-line calls of their phase, in the program's order."""
        prop = self.table.properties[(row.word, child.word.text)]
        matched = signatures._match_forms(prop, child.phrase.items)
        if matched is None:
            raise NotLowered(f"{prop.word}: the phrase matches no form (the checker reports it)")
        own = {bound.name: bound.items for bound in matched[1]}
        for grand in (child.block.constructs if child.block is not None else ()):
            if grand.word.text not in prop.slots:
                raise NotLowered(f"{prop.word}: the property {grand.word.text} is no slot of its row")
            own[grand.word.text] = grand.phrase.items
        if "name" in prop.slots and "name" in stated:
            own["name"] = stated["name"]
        out: list = []
        for template in prop.calls:
            if not self._holds(template, prop, own, {}):
                continue
            held = (row.declares or row.word, owner) if owner is not None else None  # a static body is a body (A8.5)
            args = self._args(prop, template, own, None, owner=held)
            call = F.Call(template["method"], prop.phase, prop.word, span, args)
            out.append(_Pending(call, prop.phase, GROUP_OF_PHASE[prop.phase], index, None, _refs(args)))
        return out

    def _property(self, index, span, row, owner, prop_row, child) -> list:
        """A block's property with calls of its own (I6, W2): its slot takes the property's phrase, and a template's
        `owner` argument is the reference to the owning construct's name (a body's charge: set_charge(object_id, charge))."""
        if owner is None:
            raise NotLowered(f"the property {prop_row.word} of {row.word} needs the owner's name, which is not stated")
        stated = {prop_row.word: child.phrase.items}
        out: list = []
        for template in prop_row.calls:
            if not self._holds(template, prop_row, stated, {}):
                continue
            # a static body's property names it as a body (row.declares; A8.5, a static floor's surface)
            args = self._args(prop_row, template, stated, None, owner=(row.declares or row.word, owner))
            call = F.Call(template["method"], prop_row.phase, prop_row.word, span, args)
            out.append(_Pending(call, prop_row.phase, GROUP_OF_PHASE[prop_row.phase], index, None, _refs(args)))
        return out

    def _current(self, key, row, stated, props, form=None):
        """The text a slot or property holds: the stated one, else the default the row gives (K1's `if` and `not_if`).
        The key `form` holds the kind of the matched form (K11, _form_kind)."""
        if key == "form":
            return form
        if key in stated:
            return self._items_text(stated[key])
        if key in props:  # a property's text is its first word when it has one (K8: a shape's kind, K3's kind)
            items = props[key].phrase.items
            if not items:
                return None
            return self._item_text(items[0]) if items[0].word is not None else self._items_text(items)
        if key in row.slots and "default" in row.slots[key]:
            return row.slots[key]["default"]
        return None

    def _holds(self, template, row, stated, props, form=None) -> bool:
        def given(key):
            return key in stated or key in props

        if "when" in template and not given(template["when"]):
            return False
        if "unless" in template and given(template["unless"]):
            return False
        if "unless_any" in template and any(given(key) for key in template["unless_any"]):
            return False
        for key, word in template.get("if", {}).items():
            if self._current(key, row, stated, props, form) != word:
                return False
        for key, word in template.get("not_if", {}).items():
            if self._current(key, row, stated, props, form) == word:
                return False
        return True

    def _args(self, row, template, stated, record_owner, owner=None) -> dict:
        args: dict = {}
        for param, source in template["args"].items():
            if source == NONE:
                args[param] = F.Argument(F.Word(NONE))
            elif " at " in source:  # K11: an anchor, "first at first_offset" (the body and its offset slot)
                args[param] = self._anchor_argument(row, source, stated, record_owner)
            elif source == "owner":  # K15: the owning construct's reference (a body's charge takes its body as object_id)
                if owner is None:
                    raise NotLowered(f"{row.word}: the template's owner argument needs an owning construct")
                args[param] = F.Argument(F.Reference(*owner))
            elif source in row.slots:
                argument = self._slot_argument(row, source, stated, record_owner, direct=True)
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
            # K3: the builder and its arguments; the parameter it fills is `path` (the Scene's path), or the template's
            # build_param (K8) or build_as (K13: the start of a system, a pair the builder makes from two properties)
            target = template.get("build_param") or template.get("build_as") or "path"
            args[target] = F.Argument(F.Build(template["build"], parts))
        for extra in template.get("builds", ()):  # more arguments the Scene takes as objects (body_in_space: a shape, an orientation, orbiters)
            if "when" in extra and extra["when"] not in stated:
                continue
            parts = {}
            for param, source in extra["build_args"].items():
                argument = self._slot_argument(row, source, stated, record_owner)
                if argument is not None:
                    parts[param] = argument.value
            args[extra["build_param"]] = F.Argument(F.Build(extra["build"], parts))
        return args

    def _anchor_argument(self, row, source, stated, record_owner):
        """An anchor (K11, section 2.8's `<anchor>`): the body the slot `first` names and the offset of the slot
        `first_offset`, an I4 Anchor. The offset is None where the program states none (the body's centre)."""
        body, _, offset = source.partition(" at ")
        reference = self._slot_argument(row, body.strip(), stated, record_owner)
        if reference is None or not isinstance(reference.value, F.Reference):
            raise NotLowered(f"{row.word}: the anchor's body {body!r} is no reference to a body")
        place = None
        if offset.strip() in stated:
            place = self._slot_argument(row, offset.strip(), stated, record_owner).value
        return F.Argument(F.Anchor(reference.value, place), None, reference.span)

    def _slot_argument(self, row, name, stated, record_owner, direct: bool = False):
        """The argument a slot gives its template: its stated value with cause and span, else its default with the
        index of its record, else None (the Scene's own default takes it).

        A direct argument (a method's own parameter; the builders' arguments keep their defaults) whose default is
        `origin` lowers to None: the
        engine spells the origin of a pole as None (A1.25; add_path's pole None, the call the preset makes). The
        default record keeps the value `origin` (S36)."""
        spec = row.slots[name]
        if name in stated:
            value, cause, span = self._stated_value(spec["type"], stated[name], spec.get("words", {}))
            return F.Argument(value, cause, span)
        if "default" in spec:
            index = self._record_index(row.word, name, record_owner)
            if direct and spec["default"] == "origin":
                return F.Argument(F.Word(NONE), None, None, index)
            return F.Argument(self._default_value(spec["type"], spec["default"], spec.get("words", {})), None, None,
                              index)
        return None

    def _record_index(self, word, slot, owner):
        for index, record in enumerate(self.records):
            if record.construct == word and record.slot == slot and record.owner == owner:
                return index
        return None

    def _stated_value(self, type_text, items, words):
        """A stated value of a slot (I4): its value, its cause (the expression as written, or a name) and its span."""
        slot = check.slot_type(type_text, self.units)
        span = self._span_text(self._items_span(items))
        if slot.kind in ("word", "switch"):
            text = self._items_text(items)
            if slot.kind == "switch":
                return F.Switch(text == "on"), None, span
            return F.Word(engine_word(words, text)), None, span
        if slot.kind == "wordpair":
            return _word_pair(self._items_text(items)), None, span
        if type_text.startswith("ref "):
            return F.Reference(type_text.split()[1], self._items_text(items)), None, span
        if slot.kind == "untyped":
            return F.Text(self._items_text(items)), None, span
        if evaluate.is_ends(items) and slot.kind == "quantity":
            parts = evaluate.split_ends(self._items_text(items))
            quantity, qtype, backwards = evaluate.ends_quantity(
                parts[0], parts[1], parts[2], file=self.file, sources=self.sources, env=self.env)
            if quantity is None or backwards:
                raise NotLowered(f"the ends {parts[0]} to {parts[1]} are no ends the checker passed")
            return _quantity(quantity, qtype.angle), None, span
        if slot.kind in ("tuples", "floats"):  # K23: a list of tuples, built by one builder from the members in order
            parts: dict = {}
            groups = check.coordinate_groups(items)
            for g, group in enumerate(groups):
                members = check.tuple_components(group[0].expression) if len(group) == 1 else None
                if members is None or len(members) != len(slot.parts):
                    raise NotLowered(f"a tuple of {type_text} has {len(slot.parts)} members, and the program gives "
                                     f"{self._items_text(group)}")
                for m, member in enumerate(members):
                    parts[f"t{g}_{m}"] = self._value(evaluate.expression(member, file=self.file, sources=self.sources,
                                                                         env=self.env))
            builder = "tuple_list" if slot.kind == "tuples" else "float_list"
            return F.Build("simulation.language.lowering.engine_values." + builder, parts), None, span
        if slot.kind == "pair":  # K17: the (low, high) tuple the Scene takes, from two quantities
            groups = check.coordinate_groups(items)
            if len(groups) != 2 or any(len(g) != 1 or g[0].expression is None for g in groups):
                raise NotLowered(f"a pair of {type_text} is two quantities, and the program gives {self._items_text(items)}")
            first, second = (self._value(evaluate.expression(g[0].expression, file=self.file, sources=self.sources,
                                                             env=self.env)) for g in groups)
            return F.Build("simulation.language.lowering.engine_values.pair", {"first": first, "second": second}), None, span
        if slot.kind == "counts":  # decision A11.6: the tuple of whole numbers the Scene takes (a grid's cells)
            parts = {}
            for k, group in enumerate(check.coordinate_groups(items)):
                if len(group) != 1 or group[0].expression is None:
                    raise NotLowered(f"a member of counts is one whole number, and the program gives "
                                     f"{self._items_text(group)}")
                parts[f"v{k}"] = self._value(evaluate.expression(group[0].expression, file=self.file,
                                                                 sources=self.sources, env=self.env), count=True)
            return F.Build("simulation.language.lowering.engine_values.counts", parts), None, span
        if slot.kind in ("list", "components"):  # decisions A11.1, A11.12: a tuple, or a vector of its own count
            parts = {}
            for k, group in enumerate(check.coordinate_groups(items)):
                if len(group) != 1 or group[0].expression is None:
                    raise NotLowered(f"a member of {type_text} is one quantity, and the program gives "
                                     f"{self._items_text(group)}")
                parts[f"v{k}"] = self._value(evaluate.expression(group[0].expression, file=self.file,
                                                                 sources=self.sources, env=self.env))
            builder = "quantity_list" if slot.kind == "list" else "vector_of"
            return F.Build("simulation.language.lowering.engine_values." + builder, parts), None, span
        if slot.kind == "coordinates":  # Tier 10 (K13): one quantity per coordinate, held as the components of a vector
            parts = []
            for group in check.coordinate_groups(items):
                if len(group) != 1 or group[0].expression is None:
                    raise NotLowered(f"a coordinate of {type_text} is one quantity, and the program gives "
                                     f"{self._items_text(group)}")
                value = self._value(evaluate.expression(group[0].expression, file=self.file, sources=self.sources,
                                                        env=self.env))
                if not isinstance(value, F.QuantityValue):
                    raise NotLowered(f"a coordinate of {type_text} is a quantity, and the program gives {value}")
                parts.append(value)
            return F.Vector(tuple(parts)), None, span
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
        value = self._value(outcome, count=slot.kind == "count")
        if slot.kind == "vector1":  # K23: the vector of one component the Scene takes (checked_vector)
            if not isinstance(value, F.QuantityValue):
                raise NotLowered(f"a slot of type {type_text} is one quantity, and the program gives {value}")
            value = F.Vector((value,))
        return (_plain(value) if slot.kind in ("number", "scalar") else value), cause, span

    def _default_value(self, type_text, text, words):
        """A default of the table as an I4 value: a count, a word, zero or a quantity written as the table writes it."""
        slot = check.slot_type(type_text, self.units)
        if slot.kind == "count":
            return F.Count(int(text))
        if slot.kind == "switch":
            return F.Switch(text == "on")
        if slot.kind == "word":
            return F.Word(engine_word(words, text))
        if slot.kind == "wordpair":
            return _word_pair(text)
        if slot.kind == "untyped":
            return F.Text(str(text))
        if slot.kind in ("number", "scalar"):  # a table's plain decimal, with no range (K13's courant default, 1)
            return _plain(F.QuantityValue(float(text), float(text), float(text), (0, 0, 0, 0, 0), 0))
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

    def _slot_spec(self, word: str, slot: str) -> dict:
        """A slot of a top-level row, or of one of its property rows (K8: a body's angle and omega)."""
        row = self.table.top[word]
        if slot in row.slots:
            return row.slots[slot]
        for (owner_word, _), prop in self.table.properties.items():
            if owner_word == word and slot in prop.slots:
                return prop.slots[slot]
        raise KeyError(f"{word}: no slot {slot}")

    def _default(self, record) -> F.Default:
        spec = self._slot_spec(record.construct, record.slot)
        return F.Default(record.construct, record.slot, self._default_value(spec["type"], record.value, spec.get("words", {})),
                         record.assumption, record.sentence)

    # ---- the header, the tier and the parameters ------------------------------------------------------------------

    def _header(self) -> dict:
        header = self.tree.body.header
        if header is None:
            return {}
        out = {"title": F.Text(expressions.quoted_name(header.title).text)}
        if header.annotations is not None:
            for child in header.annotations.constructs:
                value = self._annotation(child.phrase.items)
                if child.word.text == "follow" and isinstance(value, F.Text):
                    value = F.Word(value.text)  # a body's name, quoted or bare, is one name (S2): the printer drops the quotes
                out[child.word.text] = value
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
        return tuple(self._annotation_item(item) for item in items if item.connective is None)

    def _annotation_item(self, item):
        """One item of an annotation that lists several: a word as a word, an expression (`steps 0.1 s, 0.05 s`,
        B40b) as its value, evaluated as a single annotation's is."""
        if item.word is None and item.expression is not None:
            outcome = evaluate.expression(item.expression, file=self.file, sources=self.sources, env=self.env)
            return self._value(outcome)
        return F.Word(self._item_text(item))

    def _tier(self) -> F.Tier:
        stated = None
        for statement in self.statements:
            if isinstance(statement.alternative, S.Tier):
                stated = statement.alternative.label.text  # a label of the ladder (S30), `5` or `11a`; E501 otherwise
        needed = self.checked.needed or "0"
        uses = []
        for statement in self.statements:
            alt = statement.alternative
            if isinstance(alt, S.Construct):
                row = self.table.top.get(alt.word.text)
                if row is not None:
                    tier, assumption = row.need_of(signatures.form_index(row, alt.phrase.items))
                    if tier != "0":
                        uses.append(F.TierUse(row.word, self._span_text(statement.span), tier, assumption))
        return F.Tier(stated, needed, tuple(uses))

    def _params(self) -> tuple:
        out = []
        for statement in self.statements:
            alt = statement.alternative
            if isinstance(alt, S.Param):
                label = expressions.quoted_name(alt.label).text if alt.label is not None else None
                out.append(F.Param(alt.name.text, self._value(self.env[alt.name.text]), label))
        return tuple(out)
