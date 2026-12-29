"""The types of the statements (S20 to S29) and of the readings (S6, tables/readings.toml).

The job reports E401 (a watch's target or a stop's time of another type), E407 (a moment that is no time and no event),
E408 (`at each` below the top of an ask), E409 (the two sides of a compare), E413 (a law the laws table does not
check), E414 (a variant that is no switch), E415 (an evidence's prediction and record of other dimensions) and E417
(a model error's basis). A case the specification does not decide is listed in `undecided` and reports nothing.
"""

from __future__ import annotations

from functools import lru_cache

from mathematics.core.quantity import Dimension
from simulation.language.lowering import action
from simulation.language.frontend import errors, names, records, tables
from simulation.language.checker import evaluate, types
from simulation.language.frontend import syntax as S
from simulation.language.frontend.syntax import TokenKind as K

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


def _coordinate_lines(tree) -> dict:
    """{name: {"start": expression, "rate": expression}} of the program's `coordinate` rows."""
    found = {}
    for statement in tree.body.statements:
        node = statement.alternative
        if not isinstance(node, S.Construct) or node.word.text != "coordinate" or not node.phrase.items:
            continue
        name = action._Rows.name(node.phrase.items)
        lines = {}
        for child in node.block.constructs if node.block is not None else ():
            exprs = [i.expression for i in child.phrase.items if i.expression is not None]
            if len(exprs) == 1:
                lines[child.word.text] = exprs[0]
        found[name] = lines
    return found


class Statements:
    """The job of the walk (check.py) for S20 to S29 and S60 to S64: the readings' types, the moments, and each
    statement's own rules. The names' values are the walk's; an ask's label joins them for the later statements."""

    def __init__(self, walk):
        self.file, self.lines, self.sources = walk.file, walk.lines, walk.sources
        self.decls = walk.resolution.declarations
        self.axes = walk.resolution.axes
        self.found, self.undecided = walk.found, walk.undecided
        self.env = {name: out for name, out in walk.env.items() if out.type is not types.ERROR}
        self.members = _readings().members("body")
        self.events = _readings().members("event")
        self.film_length, self.previous_end, self.film_shots = 0.0, None, False
        self.later: list = []  # the captions and stills, judged once the film's length is known
        self.coordinates = _coordinate_lines(walk.tree)

    # ---- errors and text -----------------------------------------------------------------------------------------

    def report(self, code, span, message, help_text=None):
        if help_text is None:
            help_text = errors.CODES[code]["help"]
        self.found.append(errors.Error(code, errors.Span.of(self.file, span), message, help_text, ()))

    def text(self, span) -> str:
        """The source text a span stands for, as written (E1: the operands as written)."""
        return self.lines[span.start_line - 1][span.start_col - 1 : span.end_col]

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
        if decl.kind == "body" and head.text in self.coordinates:
            return self.coordinate_reading(self.coordinates[head.text], steps)
        if decl.kind == "body":
            return self.body_reading(steps)
        if decl.kind == "watch":
            return self.event_reading(steps)
        return types.ERROR  # names reported E306: a reading begins at a body or a watch's label

    def coordinate_reading(self, lines, steps):
        """A coordinate is one quantity, of its start's unit, and `.v` and `.a` its rates (rule 6.6.3b): never a
        vector of the scene's axes."""
        order = {(): 0, ("v",): 1, ("a",): 2}.get(tuple(step.text for step in steps))
        if order is None:
            return types.ERROR  # E307 is names'
        for word, per_second in (("start", 0), ("rate", 1)):  # either line states the unit
            out = None if lines.get(word) is None else self.value(lines[word], report=False)
            if self.known(out) and isinstance(out.type, types.QuantityType):
                dimension = out.type.dimension * _dimension((0, 0, per_second - order, 0, 0))
                return types.QuantityType(dimension, out.type.angle)
        raise types.Undecided("a coordinate with no start and no rate takes its unit from the world it starts from")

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

    def visit(self, alt):
        self.samples(alt)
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
        elif isinstance(alt, S.ModelError):
            self.model_error(alt)
        elif isinstance(alt, S.Laws):
            self.laws(alt)
        elif isinstance(alt, (S.Film, S.Shot)):
            self.film(alt)
        elif isinstance(alt, (S.Caption, S.Still)):
            self.later.append(alt)

    # ---- moments and `at each` (S21), over every sample of every statement -----------------------------------------

    def samples(self, alt):
        top = self.ask_top(alt)
        for node in S.walk(alt, (S.Token, S.Span)):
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
        if reading != target.type:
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

    def film(self, alt):
        """The film's statements: S60 (a shot's clock runs from before to), S61 (the clock runs forward from shot to
        shot), S62 (a frame rate, a size and a shot's seconds above zero) and the layout's word (S15)."""
        from simulation.language.lowering import film as film_module

        if isinstance(alt, S.Film):
            for token, name in ((alt.fps, "frame rate"), (alt.width, "width"), (alt.height, "height")):
                if token is not None and int(token.text) == 0:
                    self.report("E430", token.span, f"the film's {name} is not above zero.",
                                f"write a {name} above zero.")
            return
        self.film_shots = True
        word = alt.layout.text
        if word not in film_module.LAYOUTS:
            self.report("E413", alt.layout.span,
                        f"layout takes one of {', '.join(film_module.LAYOUTS)}; found {word}.")
        space = word in film_module.VIEW_LAYOUTS
        if alt.block is not None:
            if not space:
                self.report("E413", alt.block.span, f"a shot of layout {word} takes no view lines.",
                            f"write layout {film_module.SPACE} or {film_module.LEVELS}, or remove the view lines.")
            else:
                def value(expr):
                    out = self.value(expr)
                    return film_module.outcome_value(out) if self.known(out) else None

                _, problems = film_module.read_view(alt.block, value, film_module.quoted_name)
                for span, message in problems:
                    self.report("E413", span, f"in a shot's view line, {message}.",
                                "see the view lines of a space shot in docs/language/specification.md.")
        start = self.film_time(alt.start, "a shot's from")
        end = self.film_time(alt.end, "a shot's to")
        if start is not None and end is not None:
            if not start < end:
                self.report("E428", alt.start.span,
                            f"the shot runs the clock from {self.text(alt.start.span)} to "
                            f"{self.text(alt.end.span)}, and {self.text(alt.start.span)} is not before "
                            f"{self.text(alt.end.span)}.")
            previous_end = None if space else self.previous_end  # a space shot replays a run made before the film
            if previous_end is not None and start < previous_end - 1e-15 * max(abs(start), 1e-300):
                self.report("E429", alt.start.span,
                            f"the shot starts at {self.text(alt.start.span)}, before the shot before it ends at "
                            f"{previous_end:g} s.", f"start the shot at {previous_end:g} s or later: a film runs its "
                            "clock forward.")
            self.previous_end = end
        seconds = float(alt.seconds.text)
        if not seconds > 0:
            self.report("E430", alt.seconds.span, "the film's seconds of a shot is not above zero.",
                        "write the seconds of the shot above zero, such as seconds 8.")
        self.film_length += seconds

    def finish(self):
        """S63: a caption and a still inside the film."""
        from simulation.language.lowering import film as film_module

        length = self.film_length if self.film_shots else film_module.DEFAULT_SECONDS
        for alt in self.later:
            if isinstance(alt, S.Caption):
                for name, reading in film_module.caption_quotes(alt.text.text):
                    if reading not in film_module.READINGS:
                        self.report("E413", alt.text.span,
                                    f"a caption quotes {{{name}.{reading}}}; a quote reads one of "
                                    f"{', '.join(film_module.READINGS)}.")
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
        if self.known(left) and self.known(right) and left.type != right.type:
            self.found.append(types._e409(left.type, right.type, errors.Span.of(self.file, alt.right.span)))

    def evidence(self, alt):
        prediction = self.value(alt.prediction)
        record = records.record(alt.record.key.text, _label(alt.record.label.text),
                                span=errors.Span.of(self.file, alt.record.span))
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

    def model_error(self, alt):
        from simulation.epistemic.data import MODEL_BASES  # the data module's bases (A0.40, DATA.md)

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
