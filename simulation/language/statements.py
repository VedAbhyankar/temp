"""Sprint B18b of docs/project/plans/language_spec.md (section 12.2): the language's statements typed, S20 to S29, and the
readings of S6 typed from tables/readings.toml.

check(tree, file=..., source=..., resolution=...) reads a parsed program and its names (names.resolve, which already
gives E305 to E310 and so is not repeated here) and reports, at their spans:

- E401 at a watch's target (S20, `reaches`) and at a stop's time (S22), where the types differ;
- E407 at a moment that is neither a time nor an event (S21), E408 at `at each` below the top of an ask (S21);
- E409 where a compare's two sides, or a find's goal and target, differ in type (S26, S27);
- E413 for a law the laws table does not check (S29);
- E414 for a variant whose word is no switch (S24);
- E415 where an evidence's prediction and record differ in dimension (S25);
- E416 where a find's tolerance differs from the goal or is not above zero (S27);
- E417 for a model error's basis that is none of the three (S28).

A reading is typed by its table row (S7: its value is a value of the run, so only its type is known here). A case the
specification does not decide, or a name without a value, is Undecided: it is listed in `Checked.undecided` and reports
nothing, so the checker never guesses (the sprint's rule).

Standard library and the sibling modules of simulation/language only.
"""

from __future__ import annotations

import dataclasses
from dataclasses import dataclass
from functools import lru_cache

from mathematics.quantity import Dimension
from simulation.language import errors, evaluate, names, records, syntax, tables, types
from simulation.language import syntax as S
from simulation.language.syntax import TokenKind as K

LAWS = ("momentum", "energy", "angular_momentum")  # S29: the laws the Laws table checks
TIME = (0, 0, 1, 0, 0)  # the dimension exponents of a time, in DIMENSIONS' order (mass, length, time, current, temp.)
DIMENSION_NAMES = {  # the kind a message gives a type of its dimension (S21, E401's "a length", "a time")
    (0, 1, 0, 0, 0): "a length",
    (1, 0, 0, 0, 0): "a mass",
    (0, 0, 1, 0, 0): "a time",
    (0, 1, -1, 0, 0): "a speed",
    (0, 1, -2, 0, 0): "an acceleration",
    (0, 0, 1, 1, 0): "a charge",
    (0, 0, 0, 0, 0): "a number",
}


@dataclass(frozen=True)
class Checked:
    """The statements' errors, sorted by span (E3), and the cases the sprint leaves undecided, each with its line."""

    errors: tuple
    undecided: tuple


def check(tree, *, file: str = "program.scene", source: str | None = None, resolution=None) -> Checked:
    """The errors of the statements of a parsed program (tree is the File of parser.parse_program)."""
    lines = source.split("\n") if source is not None else []
    if resolution is None:
        resolution = names.resolve(tree, file=file, source=source)
    checker = _Checker(file, lines, resolution, _scene_axes(tree, file))
    checker.run(tree)
    return Checked(tuple(sorted(checker.found, key=errors.sort_key)), tuple(checker.undecided))


def _scene_axes(tree, file) -> int:
    """The scene's axis count (A1.14, S36): the names' count, read from the `axes` line of the program."""
    counter = names._Names(file, None, tables.load(), tables.load_constructs())
    counter.axes_count(tree)
    return counter.axes


@lru_cache(maxsize=1)
def _readings():
    return tables.load_readings()


@lru_cache(maxsize=1)
def _switches() -> tuple:
    """The words whose construct row has the signature `<word> <switch>` (S24); the table names none before Tier 11a."""
    rows = tables.load_constructs().rows
    return tuple(row.word for row in rows if row.owner is None and f"{row.word} <switch>" in row.forms)


def _dimension(exponents) -> Dimension:
    mass, length, time, current, temperature = exponents
    return Dimension(length=length, time=time, mass=mass, temperature=temperature, current=current)


def _span(file, span, label=None) -> errors.Span:
    last = span.end_col if span.end_line == span.start_line else span.start_col
    return errors.Span(file, span.start_line, span.start_col, last, label)


def _kind(t) -> str:
    """The kind of a type as a message writes it: `a length`, `a time`, or the unit for any other quantity."""
    if isinstance(t, types.QuantityType):
        key = tuple(getattr(t.dimension, name) for name in ("mass", "length", "time", "current", "temperature"))
        if t.angle == 1 and key == (0, 0, 0, 0, 0):
            return "an angle"
        if t.angle == 0 and key in DIMENSION_NAMES:
            return DIMENSION_NAMES[key]
        return f"a quantity in {t.text()}"
    return f"a vector of {t.n} components"


def _same(a, b) -> bool:
    return a == b


class _Checker:
    """The walk over one program: the readings' types, the environment of lets, params and asks, and the statements."""

    def __init__(self, file, lines, resolution, axes):
        self.file = file
        self.lines = lines
        self.resolution = resolution
        self.decls = resolution.declarations
        self.axes = axes
        self.found: list = []
        self.undecided: list = []
        self.env: dict = {}
        self.sources = {file: lines}
        self.members = _readings().members("body")
        self.events = _readings().members("event")

    # ---- errors and text -----------------------------------------------------------------------------------------

    def report(self, code, span, message, help_text=None):
        if help_text is None:
            help_text = errors.CODES[code]["help"]
        self.found.append(errors.Error(code, _span(self.file, span), message, help_text, ()))

    def text(self, span) -> str:
        """The source text a span stands for, as written (E1: the operands as written)."""
        return self.lines[span.start_line - 1][span.start_col - 1 : span.end_col]

    def text_between(self, first, last) -> str:
        return self.lines[first.start_line - 1][first.start_col - 1 : last.end_col]

    def undecide(self, span, why):
        self.undecided.append(f"{self.file}:{span.start_line}: {why}")

    # ---- readings (S6, S7): a type from the table -----------------------------------------------------------------

    def reading(self, node: S.Postfix):
        """The type of a reading node (`Ball.y`, `swing[2].time`), as evaluate.expression asks (S7)."""
        head = node.primary.name
        if head is None:
            raise types.Undecided("a reading of a grouping or a record is not typed in B18b")
        return self.reading_of(head, node.reading.steps)

    def reading_of(self, head, steps):
        decl = self.decls.get((None, head.text))
        if decl is None or decl.kind == names.LEFT_OUT:
            return types.ERROR  # names reported it (E305, or the left-out statement's own fault)
        if decl.kind == "body":
            return self.body_reading(steps)
        if decl.kind == "watch":
            return self.event_reading(steps)
        return types.ERROR  # names reported E306: a reading begins at a body or a watch's label

    def body_reading(self, steps):
        if steps and steps[0].kind is K.NAME and steps[0].text in names.AXIS_NAMES:
            # Ball.y: the position's component on an axis (S6, as names reads it); the scene must have that axis
            if steps[0].text not in names.AXIS_NAMES[: self.axes] or len(steps) > 1:
                return types.ERROR  # E308 is names'
            return types.QuantityType(_dimension(self.members["x"].dimension), self.members["x"].angle)
        if not steps or steps[0].kind is K.NUMBER or steps[0].text not in self.members:
            return types.ERROR  # E307 is names'
        row = self.members[steps[0].text]
        dimension = _dimension(row.dimension)
        if row.shape == "quantity":
            return types.QuantityType(dimension, row.angle) if len(steps) == 1 else types.ERROR
        if len(steps) == 1:  # a vector; on a line it is a scalar (S6, S18)
            if self.axes == 1:
                return types.QuantityType(dimension, row.angle)
            return types.VectorType(self.axes, dimension, row.angle)
        axis = steps[1]  # Ball.v.y: the component on an axis the scene has (E308 is names')
        if len(steps) > 2 or axis.kind is not K.NAME or axis.text not in names.AXIS_NAMES[: self.axes]:
            return types.ERROR
        return types.QuantityType(dimension, row.angle)

    def event_reading(self, steps):
        if not steps:
            return types.ERROR
        time = self.events["time"]
        if steps[0].kind is K.NUMBER:  # swing[k].time: the k-th occurrence's time (S6)
            if len(steps) == 2 and steps[1].kind is K.NAME and steps[1].text == "time":
                return types.QuantityType(_dimension(time.dimension), time.angle)
            return types.ERROR
        if steps[0].text == "time" and len(steps) == 1:
            return types.QuantityType(_dimension(time.dimension), time.angle)
        return types.ERROR

    # ---- evaluation with the readings typed -----------------------------------------------------------------------

    def value(self, expr, *, report=True):
        """The Outcome of an expression with its readings typed; None where it is Undecided (reported as such)."""
        try:
            out = evaluate.expression(expr, file=self.file, sources=self.sources, env=self.env, readings=self.reading)
        except types.Undecided as why:
            self.undecide(expr.span, why)
            return None
        if report and out.type is types.ERROR:
            self.found.extend(out.errors)
        return out

    def known(self, out):
        return out is not None and out.type is not types.ERROR

    # ---- the walk ------------------------------------------------------------------------------------------------

    def run(self, tree):
        body = tree.body if isinstance(tree, S.File) else tree  # a File holds its scene or its part
        alternatives = [getattr(node, "alternative", node) for node in body.statements]
        self.environment(alternatives)
        for alt in alternatives:
            self.samples(alt)
        for alt in alternatives:
            self.statement(alt)
        self.film(alternatives)

    def environment(self, alternatives):
        """The values the names of lets and params take, before the statements: lets in the order of their uses (S8),
        params as written. Their own errors are other sprints' (B15b, B18a) and are not reported here."""
        params = [alt for alt in alternatives if isinstance(alt, S.Param)]
        lets = {alt.name.text: alt for alt in alternatives if isinstance(alt, S.Let)}
        for alt in params:
            out = self.value(alt.value, report=False)
            if self.known(out):
                self.env[alt.name.text] = out
        for name in self.resolution.lets:
            alt = lets.get(name)
            if alt is None:
                continue
            out = self.value(alt.value, report=False)
            if self.known(out):
                self.env[name] = out

    # ---- moments and `at each` (S21), over every sample of every statement -----------------------------------------

    def samples(self, alt):
        top = self.ask_top(alt)
        for node in _walk(alt):
            if not isinstance(node, S.Sample) or node.moment is None:
                continue
            if node.moment.event is not None:
                if node is not top:
                    self.report("E408", node.span, "at each stands at the top of an ask",
                                "ask READING at each EVENT")
                continue
            self.moment(node.moment)

    def ask_top(self, alt):
        """The sample of an ask whose expression is one reading with its sample, the only place `at each` stands."""
        if not isinstance(alt, S.Ask):
            return None
        expr = alt.body.assigned if alt.body.assigned is not None else alt.body.expression
        if expr is None or expr.rest or expr.first.rest:
            return None
        unary = expr.first.first
        if unary.minus is not None or not isinstance(unary.operand, S.Power) or unary.operand.exponent is not None:
            return None
        return unary.operand.base.sample

    def moment(self, moment):
        """A moment is a time or an event (S21): E407 where its type is neither."""
        if moment.primary is None:
            return
        head = moment.primary.name
        if head is not None and not moment.primary.arguments and self.is_watch(head):
            return  # a watch's label, or its k-th occurrence: an event
        postfix = S.Postfix(primary=moment.primary, reading=moment.reading, sample=None, comments=(), span=moment.span)
        out = self.value(_as_expr(postfix), report=False)
        if not self.known(out) or not isinstance(out.type, types.QuantityType):
            return
        if out.type.angle == 0 and _key(out.type) == TIME:
            return
        self.report("E407", moment.span,
                    f"a moment is a time or an event, and {self.text(moment.span)} is {_kind(out.type)}.",
                    "write a time, such as 3 s, or a watch's label.")

    def is_watch(self, token) -> bool:
        decl = self.decls.get((None, token.text))
        return decl is not None and decl.kind == "watch"

    # ---- the statements ------------------------------------------------------------------------------------------

    def statement(self, alt):
        if isinstance(alt, S.Watch):
            self.watch(alt)
        elif isinstance(alt, S.Stop):
            self.stop(alt)
        elif isinstance(alt, S.Ask):
            self.ask(alt)
        elif isinstance(alt, S.Compare):
            self.compare(alt)
        elif isinstance(alt, S.Evidence):
            self.evidence(alt)
        elif isinstance(alt, S.Find):
            self.find(alt)
        elif isinstance(alt, S.ModelError):
            self.model_error(alt)
        elif isinstance(alt, S.Laws):
            self.laws(alt)

    def watch(self, alt):
        """The watch's reading and its condition (S20), with the head and steps read as names reads them."""
        if alt.rest is None:
            head, steps, condition = alt.head, alt.reading.steps, alt.condition
        elif alt.rest.target is None:
            head, steps, condition = alt.head, alt.rest.reading.steps, alt.rest.condition
        else:
            head, steps, condition = alt.rest.target.name, alt.rest.reading.steps, alt.rest.condition
        if condition is None or condition.keyword.text != "reaches" or condition.expr is None:
            return
        reading = self.reading_of(head, steps)
        target = self.value(condition.expr)
        if not self.known(target) or reading is types.ERROR:
            return
        if not _same(reading, target.type):
            written = self.reading_text(head, steps)
            self.report(
                "E401", condition.expr.span,
                f"{written} is {_kind(reading)}, and the target {self.text(condition.expr.span)} is "
                f"{_kind(target.type)}.",
                self.place_help(written, reading),
            )

    def place_help(self, written, reading):
        if isinstance(reading, types.QuantityType) and _key(reading) == (0, 1, 0, 0, 0):
            return f"watch for a place: {written} reaches 0 m."
        return f"give the target in {types._written(reading)}."

    def reading_text(self, head, steps) -> str:
        out = head.text
        for step in steps:
            out += f"[{step.text}]" if step.kind is K.NUMBER else f".{step.text}"
        return out

    # ---- the film (S60 to S64) ------------------------------------------------------------------------------------

    def film_time(self, expr, what):
        """A film statement's time in seconds (S60): E401 where it is no time; None where it is not known."""
        out = self.value(expr)
        if not self.known(out) or not isinstance(out.type, types.QuantityType):
            return None
        if not (out.type.angle == 0 and _key(out.type) == TIME):
            self.report("E401", expr.span, f"{what} is a time, and {self.text(expr.span)} is {_kind(out.type)}.",
                        "write a time, such as 3 s.")
            return None
        return out.value.value

    def film(self, alternatives):
        """The film's statements: S60 (a shot's clock runs from before to), S61 (the clock runs forward from shot to
        shot), S62 (a frame rate, a size and a shot's seconds above zero), S63 (a caption and a still inside the film),
        and the layout's word (S15)."""
        from simulation.language import film as film_module

        previous_end, length = None, 0.0
        shots = [a for a in alternatives if isinstance(a, S.Shot)]
        for alt in alternatives:
            if isinstance(alt, S.Film):
                for token, name in ((alt.fps, "frame rate"), (alt.width, "width"), (alt.height, "height")):
                    if token is not None and int(token.text) == 0:
                        self.report("E430", token.span, f"the film's {name} is not above zero.",
                                    f"write a {name} above zero.")
        for alt in shots:
            word = alt.layout.text
            if word not in film_module.LAYOUTS:
                self.report("E413", alt.layout.span,
                            f"layout takes one of {', '.join(film_module.LAYOUTS)}; found {word}.")
            start = self.film_time(alt.start, "a shot's from")
            end = self.film_time(alt.end, "a shot's to")
            if start is not None and end is not None:
                if not start < end:
                    self.report("E428", alt.start.span,
                                f"the shot runs the clock from {self.text(alt.start.span)} to "
                                f"{self.text(alt.end.span)}, and {self.text(alt.start.span)} is not before "
                                f"{self.text(alt.end.span)}.")
                if previous_end is not None and start < previous_end - 1e-15 * max(abs(start), 1e-300):
                    self.report("E429", alt.start.span,
                                f"the shot starts at {self.text(alt.start.span)}, before the shot before it ends at "
                                f"{previous_end:g} s.", f"start the shot at {previous_end:g} s or later: a film runs its "
                                "clock forward.")
                previous_end = end
            seconds = float(alt.seconds.text)
            if not seconds > 0:
                self.report("E430", alt.seconds.span, "the film's seconds of a shot is not above zero.",
                            "write the seconds of the shot above zero, such as seconds 8.")
            length += seconds
        if not shots:
            length = film_module.DEFAULT_SECONDS
        for alt in alternatives:
            if isinstance(alt, (S.Caption, S.Still)):
                what = "a caption's at" if isinstance(alt, S.Caption) else "a still's at"
                at = self.film_time(alt.at, what)
                if at is not None and not 0.0 <= at <= length:
                    kind = "caption" if isinstance(alt, S.Caption) else "still"
                    self.report("E431", alt.at.span,
                                f"the {kind} at {self.text(alt.at.span)} lies outside the film, which lasts "
                                f"{length:g} s.", f"put the {kind} from 0 s to {length:g} s of the film's time.")

    def stop(self, alt):
        if alt.at is None:
            return
        out = self.value(alt.at)
        if not self.known(out) or not isinstance(out.type, types.QuantityType):
            return
        if not (out.type.angle == 0 and _key(out.type) == TIME):
            self.report("E401", alt.at.span,
                        f"the stop is a time, and {self.text(alt.at.span)} is {_kind(out.type)}.",
                        "stop at a time, such as 1 s.")

    def ask(self, alt):
        body = alt.body
        expr = body.assigned if body.assigned is not None else body.expression
        if expr is None:
            return
        if alt.variant is not None and alt.variant.switch.text not in _switches():
            self.variant_refused(alt.variant)
        out = self.value(expr)
        if body.name is not None and body.assigned is not None and self.known(out):
            self.env[body.name.text] = out  # S23: the label is declared in the namespace (S4) and used by later statements

    def variant_refused(self, variant):
        switches = _switches()
        help_text = ("name a switch: " + ", ".join(switches[:-1]) + " or " + switches[-1] + "."
                     if len(switches) > 1 else
                     f"name a switch: {switches[0]}." if switches else
                     "no switch is in the construct table yet (the rows of Tiers 11a and 13b are not built).")
        self.report("E414", variant.switch.span,
                    f"{variant.switch.text} is no switch, so the variant cannot turn it {variant.state.text}.",
                    help_text)

    def compare(self, alt):
        left, right = self.value(alt.left), self.value(alt.right)
        if self.known(left) and self.known(right) and not _same(left.type, right.type):
            self.found.append(types._e409(left.type, right.type, _span(self.file, alt.right.span)))

    def evidence(self, alt):
        prediction = self.value(alt.prediction)
        record = records.record(alt.record.key.text, _label(alt.record.label.text),
                                span=_span(self.file, alt.record.span))
        if isinstance(record, errors.Error):
            self.found.append(record)  # E711 and E712 are the records' (B15c), whatever the prediction is (B15c)
            return
        if not self.known(prediction):
            return
        if alt.model is not None:
            self.undecide(alt.span, "the `with model` clause is left to the model errors' check (S25)")
        wanted = types.QuantityType(record.type.dimension, record.type.angle)
        if isinstance(prediction.type, types.QuantityType) and prediction.type == wanted:
            return
        self.report("E415", alt.prediction.span,
                    f"the prediction is in {types._written(prediction.type)}, and the record in "
                    f"{types._written(wanted)}.",
                    "a prediction of the record's dimension")

    def find(self, alt):
        goal, target = self.value(alt.quantity), self.value(alt.target)
        tolerance = self.value(alt.tolerance)
        if self.known(goal) and self.known(target) and not _same(goal.type, target.type):
            self.found.append(types._e409(goal.type, target.type, _span(self.file, alt.target.span)))
            return
        if not (self.known(goal) and self.known(tolerance)):
            return
        if not _same(tolerance.type, goal.type):
            self.tolerance_refused(alt, tolerance, goal, "")
        elif isinstance(tolerance.type, types.QuantityType) and tolerance.value is not None \
                and not tolerance.value.value > 0:
            self.tolerance_refused(alt, tolerance, goal, "not above zero")

    def tolerance_refused(self, alt, tolerance, goal, why):
        goal_text = self.text_between(alt.quantity.span, alt.target.span)
        if why:
            message = (f"the tolerance {self.text(alt.tolerance.span)} is {why}, and the goal {goal_text} is "
                       f"{_kind(goal.type)}.")
        else:
            message = (f"the tolerance {self.text(alt.tolerance.span)} is {_kind(tolerance.type)}, and the goal "
                       f"{goal_text} is {_kind(goal.type)}.")
        self.report("E416", alt.tolerance.span, message,
                    f"give the tolerance in the goal's dimension: within 1 cm." if not why else None)

    def model_error(self, alt):
        from simulation.data import MODEL_BASES  # the data module's bases (A0.40, DATA.md)

        basis = alt.method.text.strip('"')
        if basis not in MODEL_BASES:
            self.report("E417", alt.method.span, f'"{basis}" is no basis of a model error.')

    def laws(self, alt):
        for name in alt.names:
            if name.text not in LAWS:
                self.report("E413", name.span,
                            f"laws takes one of {', '.join(LAWS)}; found {name.text}.")


def _label(text: str) -> str:
    """A STRING token's text without its quotes (the records' labels are written so)."""
    return text[1:-1] if len(text) >= 2 and text[0] == text[-1] == '"' else text


def _key(t):
    return tuple(getattr(t.dimension, name) for name in ("mass", "length", "time", "current", "temperature"))


def _as_expr(postfix: S.Postfix) -> S.Expr:
    """A reading as the expression the walk of evaluate.expression takes (the wrapping has no operator)."""
    span = postfix.span
    power = S.Power(base=postfix, exponent=None, comments=(), span=span)
    unary = S.Unary(minus=None, operand=power, comments=(), span=span)
    term = S.Term(first=unary, rest=(), comments=(), span=span)
    return S.Expr(first=term, rest=(), comments=(), span=span)


def _walk(node):
    """Every syntax node under a node, the node first, in field order; tokens and spans are leaves."""
    yield node
    for field in dataclasses.fields(node):
        value = getattr(node, field.name)
        for child in _items(value):
            yield from _walk(child)


def _items(value):
    if isinstance(value, tuple):
        for item in value:
            yield from _items(item)
    elif dataclasses.is_dataclass(value) and not isinstance(value, (S.Token, S.Span)):
        yield value
