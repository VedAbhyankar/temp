"""The parser: a hand-written recursive-descent reader of the grammar of docs/project/plans/language.md, section 4.

One method per rule. The tree it returns (syntax.py) has no dimensions and no bodies yet: those are
checked by compile.py. A syntax error names the token found and the rule being read, and a unit or a
statement the grammar has but the compiler does not lower yet is kept as an Unbuilt node.
"""

from simulation.language.lexer import tokenize
from simulation.language.syntax import (
    Ask,
    Between,
    Bend,
    ModelError,
    Binary,
    Body,
    Call,
    Compare,
    Force,
    Path,
    Accelerate,
    ClockRegister,
    Header,
    Laws,
    Let,
    Moment,
    Name,
    Negate,
    Number,
    LanguageError,
    Param,
    Power,
    Program,
    Prop,
    Quantity,
    Reading,
    Setting,
    Shape,
    Stop,
    Text,
    Unbuilt,
    Vector,
    Watch,
)
from simulation.language.units import UNITS

PROPERTIES = ("mass", "x", "v", "a", "radius", "charge", "gm", "angle", "omega", "lifetime", "colour", "rate")
PATH_KINDS = ("circle", "constant_acceleration", "cycloid", "sine", "helix", "polygon")
PATH_PROPERTIES = ("centre", "radius", "phase", "rate", "rate_change", "x", "v", "a", "start", "speed", "amplitude",
                   "wavenumber", "climb", "kicks", "period", "pole")
SHAPES = ("disc", "box", "dumbbell", "ring")
UNBUILT = ("seed", "gas", "field", "pair", "joint", "spring", "grid", "wave",
           "conductor", "screen", "find")
SETTING_WORDS = ("integrator", "metric", "collisions")


def parse(text, path="<program>"):
    """The program's tree. Raises LanguageError at the first place the grammar refuses."""
    return _Parser(tokenize(text, path), path).program()


class _Parser:
    def __init__(self, tokens, path):
        self.tokens, self.pos, self.path = tokens, 0, path

    # --- the token stream -------------------------------------------------------------------

    def peek(self, ahead=0):
        return self.tokens[min(self.pos + ahead, len(self.tokens) - 1)]

    def take(self):
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def is_word(self, text, ahead=0):
        tok = self.peek(ahead)
        return tok.kind == "NAME" and tok.text == text

    def is_op(self, text, ahead=0):
        tok = self.peek(ahead)
        return tok.kind == "OP" and tok.text == text

    def error(self, tok, message, fix):
        return LanguageError(self.path, tok.line, tok.col, message, fix)

    def describe(self, tok):
        if tok.kind == "NEWLINE":
            return "the end of the line"
        if tok.kind in ("INDENT", "DEDENT", "EOF"):
            return "the end of a block" if tok.kind == "DEDENT" else "the end of the program"
        return f"{tok.text!r}" if tok.kind != "STRING" else f"the text {tok.text}"

    def expect(self, kind, text=None, rule="a statement"):
        tok = self.peek()
        if tok.kind != kind or (text is not None and tok.text != text):
            wanted = text if text is not None else kind.lower()
            raise self.error(tok, f"in {rule}, expected {wanted}, found {self.describe(tok)}.",
                             f"Write {wanted} where the line needs it.")
        return self.take()

    def end_line(self):
        tok = self.peek()
        if tok.kind != "NEWLINE":
            raise self.error(tok, f"a statement ends at its line; {self.describe(tok)} follows.",
                             "Remove the rest of the line, or put it on its own line.")
        self.take()

    def skip_line(self, keyword):
        """The rest of an unbuilt statement's line, kept as one node."""
        start = self.take()
        while self.peek().kind != "NEWLINE":
            self.take()
        self.end_line()
        return Unbuilt(start.line, start.col, keyword)

    # --- the program and its statements ----------------------------------------------------

    def program(self):
        statements = []
        while self.peek().kind != "EOF":
            statements.append(self.statement())
        return Program(1, 1, statements)

    def statement(self):
        tok = self.peek()
        if tok.kind != "NAME":
            raise self.error(tok, f"a statement begins with a word, found {self.describe(tok)}.",
                             "Start the line with a statement's word, such as body, force or watch.")
        word = tok.text
        if word in ("body", "static"):
            return self.block()
        if word == "scene":
            self.take()
            title = self.expect("STRING", rule="the scene's header")
            self.end_line()
            return Header(tok.line, tok.col, title.text[1:-1])
        if word == "tier":
            return self.tier_line()
        if word in ("step", "restitution"):
            self.take()
            value = self.expr()
            self.end_line()
            return Setting(tok.line, tok.col, word, value)
        if word == "axes":
            self.take()
            value = self.expect("NUMBER", rule="the axes line")
            self.end_line()
            return Setting(tok.line, tok.col, word, int(value.text))
        if word in SETTING_WORDS:
            self.take()
            words = []
            while self.peek().kind == "NAME":
                words.append(self.take().text)
            self.end_line()
            return Setting(tok.line, tok.col, word, " ".join(words))
        if word == "planet":
            self.take()
            name = self.take()
            if name.kind not in ("NAME", "STRING"):
                raise self.error(name, "a planet line names a planet, such as earth.",
                                 "Write planet earth, or planet none.")
            self.end_line()
            return Setting(tok.line, tok.col, word, name.text.strip('"'))
        if word in ("gravitation", "relativity", "electrostatics"):
            self.take()
            state = self.take()
            if state.text not in ("on", "off"):
                raise self.error(state, f"{word} is on or off.", f"Write {word} on.")
            self.end_line()
            return Setting(tok.line, tok.col, word, state.text == "on")
        if word == "laws":
            self.take()
            names = []
            while self.peek().kind == "NAME":
                names.append(self.take().text)
            self.end_line()
            return Laws(tok.line, tok.col, names)
        if word == "force":
            return self.force()
        if word == "path":
            return self.path_block()
        if word == "accelerate":
            return self.accelerate()
        if word == "clock":
            return self.clock()
        if word == "watch":
            return self.watch()
        if word == "stop":
            return self.stop()
        if word == "ask":
            return self.ask()
        if word == "compare":
            return self.compare()
        if word == "param":
            self.take()
            name = self.expect("NAME", rule="a param line")
            self.expect("OP", "=", rule="a param line")
            value = self.expr()
            low = high = None
            if self.is_word("in"):
                self.take()
                self.expect("OP", "[", rule="a param's range")
                low = self.expr()
                self.expect("OP", ",", rule="a param's range")
                high = self.expr()
                self.expect("OP", "]", rule="a param's range")
            self.end_line()
            return Param(tok.line, tok.col, name.text, value, low, high)
        if word == "let":
            self.take()
            name = self.expect("NAME", rule="a let line")
            self.expect("OP", "=", rule="a let line")
            value = self.expr()
            self.end_line()
            return Let(tok.line, tok.col, name.text, value)
        if word == "bend":
            return self.bend()
        if word == "model":
            return self.model_error()
        if word in UNBUILT:
            return self.skip_line(word)
        raise self.error(tok, f"{word} is not a statement of the language.",
                         "The statements are listed in docs/project/plans/language.md, section 4.")

    def bend(self):
        tok = self.take()
        assumption = self.expect("ASSUMPTION", rule="a bend line")
        value = self.expr()  # a number, a name (right, on, off) or an expression with its unit
        self.end_line()
        return Bend(tok.line, tok.col, assumption.text, value)

    def model_error(self):
        tok = self.take()
        self.expect("NAME", "error", rule="a model error line")
        label = self.expect("STRING", rule="a model error line")
        size = self.expr()
        self.expect("NAME", "by", rule="a model error line")
        basis = self.expect("STRING", rule="a model error line")
        self.expect("NAME", "from", rule="a model error line")
        source = self.expect("STRING", rule="a model error line")
        self.end_line()
        return ModelError(tok.line, tok.col, label.text[1:-1], size, basis.text[1:-1], source.text[1:-1])

    def tier_line(self):
        tok = self.take()
        number = self.expect("NUMBER", rule="the tier line")
        text = number.text
        letter = self.peek()
        if letter.kind == "NAME" and len(letter.text) == 1 and letter.col == number.col + len(text):
            text += self.take().text  # the half tiers: 13a, 13b
        self.end_line()
        return Setting(tok.line, tok.col, "tier", text)

    def block(self):
        head = self.take()
        if self.peek().kind not in ("NAME", "STRING"):
            raise self.error(self.peek(), f"in a {head.text} line, expected a name for it.",
                             f"Write {head.text} Ball, with the body's name.")
        name = self.take()
        self.end_line()
        self.expect("INDENT", rule=f"a {head.text} block")
        props = []
        while self.peek().kind != "DEDENT":
            props.append(self.prop(head.text))
        self.take()
        return Body(head.line, head.col, head.text, name.text.strip('"'), props)

    def prop(self, owner):
        tok = self.peek()
        if tok.kind != "NAME" or (tok.text not in PROPERTIES and tok.text != "shape"):
            raise self.error(tok, f"a {owner} has no property {self.describe(tok)}.",
                             "Its properties are mass, x, v, a, radius, charge, gm, angle, omega, "
                             "lifetime, colour and shape.")
        self.take()
        if tok.text == "shape":
            kind = self.take()
            if kind.text not in SHAPES:
                raise self.error(kind, f"a shape is one of {', '.join(SHAPES)}, not {kind.text}.",
                                 "Write shape disc 0.1 m, or shape box 4 m by 1 m.")
            dims = [self.expr()]
            if kind.text == "box":
                self.expect("NAME", "by", rule="a box shape")
                dims.append(self.expr())
            self.end_line()
            return Prop(tok.line, tok.col, "shape", Shape(kind.line, kind.col, kind.text, dims))
        value = self.expr()
        self.end_line()
        return Prop(tok.line, tok.col, tok.text, value)

    def force(self):
        tok = self.take()
        name = self.take()
        self.expect("NAME", "on", rule="a force line")
        body = self.take()
        self.expect("OP", "=", rule="a force line")
        value = self.expr()
        start = end = None
        if self.is_word("from"):
            self.take()
            start = self.expr()
            if self.is_word("to"):
                self.take()
                end = self.expr()
        elif self.is_word("at"):
            self.take()
            start = self.expr()
        self.end_line()
        return Force(tok.line, tok.col, name.text.strip('"'), body.text.strip('"'), value, start, end)

    def path_block(self):
        """path NAME, then a block: `kind` and the quantities that define the path (A1.20, A1.25)."""
        head = self.take()
        if self.peek().kind not in ("NAME", "STRING"):
            raise self.error(self.peek(), "in a path line, expected a name for it.", "Write path Stone, with the name.")
        name = self.take()
        self.end_line()
        self.expect("INDENT", rule="a path block")
        props = []
        while self.peek().kind != "DEDENT":
            tok = self.peek()
            if tok.kind != "NAME" or (tok.text != "kind" and tok.text not in PATH_PROPERTIES):
                raise self.error(tok, f"a path has no property {self.describe(tok)}.",
                                 f"Its lines are kind and {', '.join(PATH_PROPERTIES)}.")
            self.take()
            if tok.text == "kind":
                kind = self.take()
                if kind.text not in PATH_KINDS:
                    raise self.error(kind, f"a path's kind is one of {', '.join(PATH_KINDS)}, not {kind.text}.",
                                     "Write kind circle, for a body going round a centre.")
                self.end_line()
                props.append(Prop(tok.line, tok.col, "kind", Name(kind.line, kind.col, kind.text)))
            else:
                value = self.expr()
                self.end_line()
                props.append(Prop(tok.line, tok.col, tok.text, value))
        self.take()
        return Path(head.line, head.col, name.text.strip('"'), props)

    def accelerate(self):
        """accelerate BODY by VECTOR from T to T2: the body's acceleration gains the vector over the time (A0.26)."""
        tok = self.take()
        body = self.take()
        self.expect("NAME", "by", rule="an accelerate line")
        value = self.expr()
        self.expect("NAME", "from", rule="an accelerate line")
        start = self.expr()
        end = None
        if self.is_word("to"):
            self.take()
            end = self.expr()
        self.end_line()
        return Accelerate(tok.line, tok.col, body.text.strip('"'), value, start, end)

    def clock(self):
        """clock register TICK places N: the time held as ticks cut after N binary places (A0.44, A0.46)."""
        tok = self.take()
        self.expect("NAME", "register", rule="a clock line")
        tick = self.expr()
        self.expect("NAME", "places", rule="a clock line")
        places = self.expect("NUMBER", rule="a clock line")
        self.end_line()
        return ClockRegister(tok.line, tok.col, tick, int(places.text))

    def watch(self):
        tok = self.take()
        label = None
        if self.peek().kind == "NAME" and self.is_op(":", 1):
            label = self.take().text
            self.take()
        head = self.take()
        if head.kind not in ("NAME", "STRING"):
            raise self.error(head, "a watch names a body and a reading, such as Ball.y reaches 0 m.",
                             "Write watch landing: Ball.y reaches 0 m.")
        if self.is_word("meets"):
            self.take()
            other = self.take()
            axis = None
            if self.is_word("on"):
                self.take()
                axis = self.expect("NAME", rule="a meeting's axis").text
            self.end_line()
            return Watch(tok.line, tok.col, label, Name(head.line, head.col, head.text.strip('"')), "meets",
                         Name(other.line, other.col, other.text.strip('"')), axis)
        reading = self.reading_tail(head)
        op = self.take()
        if op.text not in ("reaches", "max", "min") or op.kind != "NAME":
            raise self.error(op, f"a watch says reaches, max or min, not {op.text!r}.",
                             "Write Ball.y reaches 0 m, or Ball.y max.")
        value = self.expr() if op.text == "reaches" else None
        self.end_line()
        return Watch(tok.line, tok.col, label, reading, op.text, value, None)

    def stop(self):
        tok = self.take()
        if self.is_word("at"):
            self.take()
            value = self.expr()
            self.end_line()
            return Stop(tok.line, tok.col, value, None)
        if self.is_word("when"):
            self.take()
            name = self.expect("NAME", rule="a stop line")
            self.end_line()
            return Stop(tok.line, tok.col, None, name.text)
        raise self.error(self.peek(), "a stop says at a moment or when a watch fires.",
                         "Write stop at 3 s, or stop when landing.")

    def ask(self):
        tok = self.take()
        label = None
        if self.peek().kind == "NAME" and self.is_op("=", 1):
            label = self.take().text
            self.take()
        if self.is_word("angle") and self.is_word("between", 1):
            self.take()
            self.take()
            first = self.reading_tail(self.take())
            self.expect("NAME", "and", rule="an angle question")
            second = self.reading_tail(self.take())
            question = Between(tok.line, tok.col, first, second)
        else:
            question = self.expr()
        moment = None
        if self.is_word("at"):
            self.take()
            if self.is_word("each"):
                self.take()
                moment = Moment(tok.line, tok.col, ("each", self.expect("NAME", rule="an each moment").text))
            else:
                moment = Moment(tok.line, tok.col, self.expr())
        as_text = None
        if self.is_word("as"):
            self.take()
            as_text = self.expect("STRING", rule="an as clause").text[1:-1]
        self.end_line()
        return Ask(tok.line, tok.col, label, question, moment, as_text)

    def compare(self):
        tok = self.take()
        value = self.expr()
        self.expect("NAME", "with", rule="a compare line")
        if self.is_word("dataset"):
            self.take()
            dataset = self.reading_tail(self.take())
            against = dataset
        else:
            against = self.expr()
        as_text = None
        if self.is_word("as"):
            self.take()
            as_text = self.expect("STRING", rule="an as clause").text[1:-1]
        self.end_line()
        return Compare(tok.line, tok.col, value, against, as_text)

    # --- expressions ---------------------------------------------------------------------

    def expr(self):
        node = self.term()
        while self.peek().kind == "OP" and self.peek().text in ("+", "-"):
            op = self.take()
            node = Binary(op.line, op.col, op.text, node, self.term())
        return node

    def term(self):
        node = self.factor()
        while self.peek().kind == "OP" and self.peek().text in ("*", "/"):
            op = self.take()
            node = Binary(op.line, op.col, op.text, node, self.factor())
        return node

    def factor(self):
        if self.is_op("-"):
            tok = self.take()
            return Negate(tok.line, tok.col, self.factor())
        node = self.primary()
        if self.is_op("^"):
            self.take()
            exponent = self.expect("NUMBER", rule="a power")
            node = Power(node.line, node.col, node, int(exponent.text))
        return node

    def primary(self):
        tok = self.peek()
        if tok.kind == "NUMBER":
            return self.number()
        if tok.kind == "NAME":
            self.take()
            if self.is_op("(") and self.peek().col == tok.col + len(tok.text):
                return self.call(tok)
            if self.is_op(".") or self.is_op("["):
                return self.reading_tail(tok)
            return Name(tok.line, tok.col, tok.text)
        if tok.kind == "STRING":
            self.take()
            if self.is_op("."):
                return self.reading_tail(tok)
            return Text(tok.line, tok.col, tok.text[1:-1])
        if tok.kind == "OP" and tok.text == "(":
            self.take()
            first = self.expr()
            if self.is_op(","):
                items = [first]
                while self.is_op(","):
                    self.take()
                    items.append(self.expr())
                self.expect("OP", ")", rule="a vector")
                return Vector(tok.line, tok.col, items, self.unit())
            self.expect("OP", ")", rule="a parenthesis")
            return first
        raise self.error(tok, f"an expression needs a number, a name, a string or a parenthesis, "
                              f"found {self.describe(tok)}.",
                         "Write the value, such as 20 m, or a name it was given.")

    def number(self):
        tok = self.take()
        uncertainty = None
        if tok.text == "1" and self.is_op("/") and self._unit_next(1):  # 1/s: the value one in a reciprocal unit
            self.take()
            unit = self._reciprocal()
        else:
            unit = self.unit()  # quantity = NUMBER unit [ uncertainty ], language.md section 4: 0.17 kg +- 0.5 g
        if self.is_op("+-"):
            self.take()
            radius = self.expect("NUMBER", rule="an uncertainty")
            uncertainty = ("+-", radius.text, self.unit())
        elif self.is_op("(") and self.is_word("quoted", 1) and self.is_op(")", 2):
            self.pos += 3
            uncertainty = ("quoted", None, None)
        if self.is_word("from") and self.is_word("dataset", 1):
            raise self.error(self.peek(), "a dataset is not read by this compiler yet.",
                             "Write the figure with its unit and its uncertainty, +- or (quoted).")
        if unit is None and uncertainty is None:
            return Number(tok.line, tok.col, tok.text)
        return Quantity(tok.line, tok.col, tok.text, unit or (), uncertainty)

    def call(self, name):
        self.take()  # the (
        args = []
        if not self.is_op(")"):
            args.append(self.expr())
            while self.is_op(","):
                self.take()
                args.append(self.expr())
        self.expect("OP", ")", rule=f"a call to {name.text}")
        return Call(name.line, name.col, name.text, args)

    def reading_tail(self, head):
        """A body, an event or a name, then its properties and indexes: Ball.v.y, swing[2].time."""
        parts = [head.text.strip('"')]
        while True:
            if self.is_op("["):
                self.take()
                index = self.expect("NUMBER", rule="an index")
                self.expect("OP", "]", rule="an index")
                parts[-1] += f"[{index.text}]"
            elif self.is_op(".") and self.peek(1).kind == "NAME":
                self.take()
                parts.append(self.take().text)
            else:
                break
        return Reading(head.line, head.col, parts)

    def unit(self):
        """A unit after a number or a vector: unitpart { [ "/" ] unitpart } (a product, or a quotient by "/"), each
        part a unit name with an optional integer power, or the reciprocal "1/" product (section 4 of language.md).
        Returns (name, exponent, sign) parts, or None."""
        if self._reciprocal_next():
            self.take()  # the 1
            self.take()  # the /
            return self._reciprocal()
        return self._product(quotient=True)

    def _reciprocal(self):
        """The unit after "1/": one product of unit names, inverted as a whole, so 1/s is s^-1 and 1/m s is
        (m s)^-1. A quotient after it is refused: 1/m/s is ambiguous, so the product is written 1/m s."""
        return tuple((name, exponent, -sign) for name, exponent, sign in self._product(quotient=False))

    def _product(self, quotient):
        if not self._unit_next():
            return None
        parts, sign = [], 1
        while True:
            name = self.take().text
            exponent = 1
            if self.is_op("^"):
                self.take()
                negative = self.is_op("-")
                if negative:
                    self.take()
                exponent = int(self.expect("NUMBER", rule="a unit's power").text)
                exponent = -exponent if negative else exponent
            parts.append((name, exponent, sign))
            sign = 1
            if self.is_op("/") and self._unit_next(1):
                if not quotient:
                    raise self.error(self.peek(), "a reciprocal takes one product of units: 1/m/s is ambiguous.",
                                     "Write 1/m s for the reciprocal of m s, or 1/m and 1/s on their own.")
                self.take()
                sign = -1
            elif not self._unit_next():
                break
        return tuple(parts)

    def _reciprocal_next(self):
        """Whether the next tokens are "1", "/" and a unit name: the reciprocal of a unit."""
        return self.peek().kind == "NUMBER" and self.peek().text == "1" and self.is_op("/", 1) and self._unit_next(2)


    def _unit_next(self, ahead=0):
        tok = self.peek(ahead)
        return tok.kind == "NAME" and tok.text in UNITS
