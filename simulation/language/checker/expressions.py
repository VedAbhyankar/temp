"""The parser of the expressions and units (sections 2.5 and 2.6).

parse_expression(tokens, start) reads the expression that begins at token `start`; parse_unit(tokens, start) reads the
unit. The first token decides each production; there is no backtracking. The errors are E214, E215, E217 and E218;
the parse goes on after each (E3). A production that fails gives None and the index where it failed (`failed_at`),
where the statements' parser reports E200. Only the returned node carries the comments of its first token (L3).
"""

from __future__ import annotations

from fractions import Fraction

import re
from dataclasses import dataclass, replace
from typing import Optional, Union

from simulation.language.frontend import errors
from simulation.language.frontend import syntax as S
from simulation.language.frontend.syntax import Span, Token
from simulation.language.frontend.syntax import TokenKind as K

_CONSTANTS = []


def _constants():
    """The function table's constants, read once (a bare `pi` is the call pi())."""
    if not _CONSTANTS:
        from simulation.language.frontend import tables  # read at the first name, so the parser imports no table at load
        _CONSTANTS.append(tables.constant_names())
    return _CONSTANTS[0]

_INTEGER = re.compile(r"[0-9]+")
_QUOTE_ESCAPE = re.compile(r'\\(["\\])')


def quoted_name(token: Token) -> Token:
    """A quoted name as a NAME token holding its text without quotes, with `\\"` and `\\\\` read as one character each
    (L10): `"Ball"` is Ball (S2), so a quoted name and a bare name with the same text are one name."""
    return Token(kind=K.NAME, text=_QUOTE_ESCAPE.sub(r"\1", token.text[1:-1]), span=token.span)


@dataclass(frozen=True)
class Parsed:
    """The result of a parse: the node (None where no production begins or where one fails), the index of the first
    token it did not read, the errors it reported in the order found, and the index of the token where a production
    failed (None where no production began)."""

    node: Optional[Union[S.Expr, S.Unit]]
    end: int
    errors: tuple[errors.Error, ...]
    failed_at: Optional[int] = None


class _Fail(Exception):
    """A production is not met at token `index`; the caller reports E200 there (section 4.4)."""

    def __init__(self, index: int):
        super().__init__(index)
        self.index = index


class _Parser:
    def __init__(self, tokens, file: str, trivia, word: Optional[str] = None):
        self.tokens = tuple(tokens)
        self.file = file
        self.trivia = trivia
        self.pos = 0
        self.errors: list[errors.Error] = []
        self.word = word  # the word the statement expects after this expression (E215's help), or None
        self.nesting = 0  # the parentheses and brackets open around the token read (E215 names the word only at 0)

    # ---- tokens -------------------------------------------------------------------------------------------------

    def peek(self, k: int = 0) -> Token:
        return self.tokens[min(self.pos + k, len(self.tokens) - 1)]

    def at(self, kind: K, text: Optional[str] = None, k: int = 0) -> bool:
        token = self.peek(k)
        return token.kind is kind and (text is None or token.text == text)

    def advance(self) -> Token:
        token = self.peek()
        if token.kind is not K.EOF:
            self.pos += 1
        return token

    def expect(self, kind: K, text: Optional[str] = None) -> Token:
        if not self.at(kind, text):
            raise _Fail(self.pos)
        return self.advance()

    def need(self, node):
        if node is None:
            raise _Fail(self.pos)
        return node

    # ---- spans, text, comments, errors --------------------------------------------------------------------------

    def span(self, first: int, last: int) -> Span:
        """The span of the tokens from index `first` to index `last`; an empty range has the start of `first`."""
        begin = self.tokens[first].span
        if last < first:
            return Span(begin.start_line, begin.start_col, begin.start_line, begin.start_col)
        end = self.tokens[last].span
        return Span(begin.start_line, begin.start_col, end.end_line, end.end_col)

    def written(self, first: int, last: int) -> str:
        """The tokens from `first` to `last` as written: a space where the source had one (E1's text at fault)."""
        out: list[str] = []
        previous: Optional[Token] = None
        for token in self.tokens[first : last + 1]:
            if previous is not None and (
                token.span.start_line != previous.span.end_line or token.span.start_col > previous.span.end_col + 1
            ):
                out.append(" ")
            out.append(token.text)
            previous = token
        return "".join(out)

    def report(self, code: str, first: int, last: int, message: str, help_text: Optional[str] = None) -> None:
        begin = self.tokens[first].span
        end = self.tokens[last].span
        self.errors.append(
            errors.Error(
                code=code,
                primary=errors.Span(self.file, begin.start_line, begin.start_col, end.end_col),
                message=message,
                help=errors.CODES[code]["help"] if help_text is None else help_text,
            )
        )

    def comments(self, index: int) -> tuple[str, ...]:
        if not self.trivia or index >= len(self.trivia):
            return ()
        return tuple(comment.text for comment in self.trivia[index])

    # ---- expressions (section 2.5) ------------------------------------------------------------------------------

    def expr(self) -> Optional[S.Expr]:
        first = self.pos
        head = self.term()
        if head is None:
            return None
        rest: list[tuple[Token, S.Term]] = []
        while self.at(K.PLUS) or self.at(K.MINUS):
            operator = self.advance()
            rest.append((operator, self.need(self.term())))
        return S.Expr(first=head, rest=tuple(rest), comments=(), span=self.span(first, self.pos - 1))

    def term(self) -> Optional[S.Term]:
        first = self.pos
        head = self.unary()
        if head is None:
            return None
        rest: list[tuple[Token, S.Unary]] = []
        while self.at(K.STAR) or self.at(K.SLASH):
            operator = self.advance()
            factor = self.need(self.unary())
            numerator = rest[-1] if rest else (None, head)
            if operator.kind is K.SLASH and (numerator[0] is None or numerator[0].kind is K.STAR) \
                    and _bare_number(numerator[1]) and _number_with_unit(factor):
                rest.extend(_numeral(operator, factor))  # a fraction before its unit: `1 / 6 s` is (1/6) s (rule 4.4a)
            else:
                rest.append((operator, factor))
        return S.Term(first=head, rest=tuple(rest), comments=(), span=self.span(first, self.pos - 1))

    def unary(self) -> Optional[S.Unary]:
        first = self.pos
        if self.at(K.MINUS):
            minus = self.advance()
            operand = self.need(self.unary())
            return S.Unary(minus=minus, operand=operand, comments=(), span=self.span(first, self.pos - 1))
        power = self.power()
        if power is None:
            return None
        if self.at(K.UNIT):
            self.unit_after_expression(power)
        return S.Unary(minus=None, operand=power, comments=(), span=self.span(first, self.pos - 1))

    def power(self) -> Optional[S.Power]:
        first = self.pos
        base = self.postfix()
        if base is None:
            return None
        exponent = None
        if self.at(K.CARET):
            exponent = self.exponent()
            while self.at(K.CARET):  # a second power: E217 at each further caret (G11)
                self.bad_exponent(self.pos)
        return S.Power(base=base, exponent=exponent, comments=(), span=self.span(first, self.pos - 1))

    def exponent(self) -> Optional[S.Exponent]:
        """The exponent after the caret at the current token: a number, or a fraction of numbers in parentheses, each
        with an optional minus (rule 5.3), else E217."""
        caret = self.pos
        if self.number_ahead(1):
            self.advance()
            return self.exponent_digits()
        if self.at(K.LPAREN, k=1):
            found = self.grouped_exponent()
            if found is not None:
                return found
        self.bad_exponent(caret)
        return None

    def grouped_exponent(self) -> Optional[S.Exponent]:
        """"(" [ "-" ] NUMBER [ "/" NUMBER ] ")" after the caret, else None with the position left at the caret."""
        caret = self.pos
        self.advance()
        first = self.pos
        self.advance()
        minus = self.advance() if self.at(K.MINUS) else None
        value, below = None, None
        if self.at(K.NUMBER):
            value = self.advance()
            if self.at(K.SLASH) and self.at(K.NUMBER, k=1):
                self.advance()
                below = self.advance()
        if value is None or not self.at(K.RPAREN) or (below is not None and Fraction(below.text) == 0):
            self.pos = caret
            return None
        self.advance()
        return S.Exponent(minus=minus, value=value, below=below, grouped=True, comments=(),
                          span=self.span(first, self.pos - 1))

    def exponent_digits(self) -> S.Exponent:
        """[ "-" ] NUMBER, read where a number is known to follow."""
        first = self.pos
        minus = self.advance() if self.at(K.MINUS) else None
        value = self.advance()
        return S.Exponent(minus=minus, value=value, comments=(), span=self.span(first, self.pos - 1))

    def bad_exponent(self, caret: int) -> None:
        """E217 at the caret at `caret` through the exponent that is no constant number: an optional minus and one
        name, number or parenthesised group."""
        self.pos = caret + 1
        if self.at(K.MINUS):
            self.advance()
        token = self.peek()
        if token.kind is K.LPAREN:
            self.skip_group()
        elif token.kind in (K.NAME, K.NUMBER):
            self.advance()
        else:
            raise _Fail(self.pos)
        found = self.written(caret + 1, self.pos - 1)
        self.report("E217", caret, self.pos - 1, f"an exponent is a number or a fraction in parentheses; found {found}.")

    def skip_group(self) -> None:
        depth = 0
        while True:
            token = self.peek()
            if token.kind in (K.NEWLINE, K.EOF):
                raise _Fail(self.pos)
            self.advance()
            if token.kind is K.LPAREN:
                depth += 1
            elif token.kind is K.RPAREN:
                depth -= 1
                if depth == 0:
                    return

    def number_ahead(self, k: int) -> bool:
        """Whether a number literal, with an optional minus before it, begins k tokens ahead."""
        j = k + 1 if self.at(K.MINUS, k=k) else k
        return self.at(K.NUMBER, k=j)

    def integer_ahead(self, k: int) -> bool:
        """Whether an integer literal, with an optional minus before it, begins k tokens ahead."""
        j = k + 1 if self.at(K.MINUS, k=k) else k
        return self.at(K.NUMBER, k=j) and _INTEGER.fullmatch(self.peek(j).text) is not None

    def postfix(self) -> Optional[S.Postfix]:
        first = self.pos
        primary = self.primary()
        if primary is None:
            return None
        reading = self.reading_tail()
        sample = None
        if self.at(K.KEYWORD, "at") or self.at(K.KEYWORD, "max") or self.at(K.KEYWORD, "min"):
            sample = self.sample()
        span = self.span(first, self.pos - 1)
        return S.Postfix(primary=primary, reading=reading, sample=sample, comments=(), span=span)

    def sample(self) -> S.Sample:
        first = self.pos
        keyword = self.advance()
        moment = self.moment() if keyword.text == "at" else None
        return S.Sample(keyword=keyword, moment=moment, comments=(), span=self.span(first, self.pos - 1))

    def moment(self) -> S.Moment:
        first = self.pos
        if self.at(K.KEYWORD, "each"):
            self.advance()
            event = self.expect(K.NAME)
            return S.Moment(event=event, primary=None, reading=None, comments=(), span=self.span(first, self.pos - 1))
        primary = self.need(self.primary())
        reading = self.reading_tail()
        return S.Moment(event=None, primary=primary, reading=reading, comments=(), span=self.span(first, self.pos - 1))

    def name_token(self) -> Token:
        """A NAME, or a unit's symbol where a member is named (`A.m`): no unit stands after a dot (rule 3.6)."""
        if self.at(K.UNIT):
            token = self.advance()
            return Token(kind=K.NAME, text=token.text, span=token.span)
        return self.expect(K.NAME)

    def reading_tail(self) -> S.ReadingTail:
        first = self.pos
        steps: list[Token] = []
        while True:
            if self.at(K.DOT):
                self.advance()
                steps.append(self.name_token())
            elif self.at(K.LBRACKET):
                self.advance()
                index = self.expect(K.NUMBER)
                if _INTEGER.fullmatch(index.text) is None:
                    raise _Fail(self.pos - 1)
                self.expect(K.RBRACKET)
                steps.append(index)
            else:
                break
        return S.ReadingTail(steps=tuple(steps), comments=(), span=self.span(first, self.pos - 1))

    # ---- primaries ----------------------------------------------------------------------------------------------

    def primary(self) -> Optional[S.Primary]:
        token = self.peek()
        if token.kind is K.NUMBER:
            return self.number()
        if token.kind in (K.NAME, K.UNIT):  # a unit follows a number alone; here this token is a name (rule 3.6)
            first = self.pos
            self.advance()
            if token.kind is K.UNIT:
                token = Token(kind=K.NAME, text=token.text, span=token.span)
            arguments = self.arguments() if self.at(K.LPAREN) else None
            if arguments is None and token.text in _constants():  # a constant (`pi`): a call with no arguments
                arguments = S.Arguments(items=(), comments=(), span=token.span)
            return self.make_primary(first, name=token, arguments=arguments)
        if token.kind is K.STRING:  # a quoted name (S2): its name node holds its text without quotes
            first = self.pos
            self.advance()
            return self.make_primary(first, name=quoted_name(token))
        if self.at(K.KEYWORD, "dataset"):
            return self.record()
        if token.kind is K.LPAREN:
            return self.group()
        return None

    def make_primary(self, first: int, **fields) -> S.Primary:
        values: dict = dict(
            number=None, unit=None, uncertainty=None, name=None, arguments=None, string=None, items=(), record=None
        )
        values.update(fields)
        return S.Primary(comments=(), span=self.span(first, self.pos - 1), **values)

    def number(self) -> S.Primary:
        first = self.pos
        number = self.advance()
        unit = self.unit() if self.starts_unit() else None
        uncertainty = self.uncertainty() if self.uncertainty_ahead() else None
        has_unit = unit is not None or (uncertainty is not None and uncertainty.unit is not None)
        if has_unit and self.at(K.NUMBER):
            self.number_after_quantity()
        return self.make_primary(first, number=number, unit=unit, uncertainty=uncertainty)

    def number_after_quantity(self) -> None:
        """E215 at the number that follows a quantity; the number and the reciprocal unit it starts are read and
        left out, so the parse goes on after them (E3)."""
        first = self.pos
        token = self.advance()
        if self.starts_unit():
            self.unit(report=False)
        elif self.at(K.SLASH) and (self.at(K.UNIT, k=1) or (self.at(K.LPAREN, k=1) and self.at(K.UNIT, k=2))):
            self.advance()
            self.unit_below()
        message = f"a number after a quantity begins its reciprocal unit, as in 1/s; found {token.text}."
        if self.word is not None and self.nesting == 0:
            help_text = f"separate the values with the word {self.word}, or write 1 1/s"
            self.report("E215", first, first, message, help_text=help_text)
        else:
            self.report("E215", first, first, message)

    def uncertainty_ahead(self) -> bool:
        return self.at(K.PLUS_MINUS) or (
            self.at(K.LPAREN)
            and (self.at(K.KEYWORD, "quoted", 1) or self.at(K.KEYWORD, "exactly", 1) or self.at(K.NUMBER, k=1))
        )

    def uncertainty(self) -> S.Uncertainty:
        """uncertainty = "+-" NUMBER [ unit ] | "(" ( "quoted" | "exactly" | NUMBER "to" NUMBER ) ")" (K3)."""
        first = self.pos
        if self.at(K.PLUS_MINUS):
            sign = self.advance()
            number = self.expect(K.NUMBER)
            unit = self.unit() if self.starts_unit() else None
            return S.Uncertainty(
                plus_minus=sign, number=number, unit=unit, quoted=None, low=None, high=None, comments=(),
                span=self.span(first, self.pos - 1), exactly=None,
            )
        self.expect(K.LPAREN)
        quoted = exactly = low = high = None
        if self.at(K.KEYWORD, "quoted"):
            quoted = self.advance()
        elif self.at(K.KEYWORD, "exactly"):
            exactly = self.advance()
        else:
            low = self.expect(K.NUMBER)
            self.expect(K.KEYWORD, "to")
            high = self.expect(K.NUMBER)
        self.expect(K.RPAREN)
        return S.Uncertainty(
            plus_minus=None, number=None, unit=None, quoted=quoted, low=low, high=high, comments=(),
            span=self.span(first, self.pos - 1), exactly=exactly,
        )

    def record(self) -> S.Primary:
        first = self.pos
        self.advance()
        key = self.expect(K.NAME)
        label = self.expect(K.STRING)
        record = S.Record(key=key, label=label, comments=(), span=self.span(first, self.pos - 1))
        return self.make_primary(first, record=record)

    def group(self) -> S.Primary:
        """A parenthesis: one expression is a grouping, two or more separated by commas a vector (G12). A unit after a
        grouping of one expression is E218 (G16: a unit follows a number or a vector only); it is read and left out."""
        first = self.pos
        self.expect(K.LPAREN)
        self.nesting += 1
        ends_at: list[int] = []
        try:
            items = [self.component(ends_at)]
            while self.at(K.COMMA):
                self.advance()
                items.append(self.component(ends_at))
        finally:
            self.nesting -= 1
        if len(items) == 1 and isinstance(items[0], S.Component):
            raise _Fail(ends_at[0])  # the ends form is a component of a vector; a grouping holds one expression
        self.expect(K.RPAREN)
        unit = None
        if self.starts_unit():
            if len(items) == 1:
                self.unit_after_grouping()
            else:
                unit = self.unit()
        return self.make_primary(first, unit=unit, items=tuple(items))

    def component(self, ends_at: list) -> S.Expr | S.Component:
        """A component of a vector: an expression, or the ends form `LOW to HIGH` (parity cause B). The index of the
        `to` is appended to ends_at, so that a grouping of one ends form is refused at its `to`."""
        first = self.pos
        low = self.need(self.expr())
        if not self.at(K.KEYWORD, "to"):
            return low
        ends_at.append(self.pos)
        self.advance()
        high = self.need(self.expr())
        return S.Component(low=low, high=high, comments=(), span=self.span(first, self.pos - 1))

    def unit_after_grouping(self) -> None:
        """E218 at the unit after a grouping of one expression, through the unit (the parse goes on after it, E3)."""
        first = self.pos
        self.unit(report=False)
        written = self.written(first, self.pos - 1)
        message = f"a unit stands after a number or a vector; {written} follows a grouping."
        self.report("E218", first, self.pos - 1, message)

    def arguments(self) -> S.Arguments:
        first = self.pos
        self.expect(K.LPAREN)
        items: list[S.Argument] = []
        self.nesting += 1
        try:
            if not self.at(K.RPAREN):
                items.append(self.argument())
                while self.at(K.COMMA):
                    self.advance()
                    items.append(self.argument())
        finally:
            self.nesting -= 1
        self.expect(K.RPAREN)
        return S.Arguments(items=tuple(items), comments=(), span=self.span(first, self.pos - 1))

    def argument(self) -> S.Argument:
        first = self.pos
        if self.at(K.NAME) and self.at(K.EQUALS, k=1):
            name = self.advance()
            self.advance()
            assigned = self.need(self.expr())
            span = self.span(first, self.pos - 1)
            return S.Argument(name=name, assigned=assigned, expression=None, comments=(), span=span)
        expression = self.need(self.expr())
        span = self.span(first, self.pos - 1)
        return S.Argument(name=None, assigned=None, expression=expression, comments=(), span=span)

    # ---- units (section 2.6) ------------------------------------------------------------------------------------

    def starts_unit(self) -> bool:
        """A UNIT, or the ONE of `1/` (a NUMBER of text 1) followed by a slash and a unit below it (D5, LL(3))."""
        if self.at(K.UNIT):
            return True
        return self.at(K.NUMBER, "1") and self.at(K.SLASH, k=1) and (
            self.at(K.UNIT, k=2) or (self.at(K.LPAREN, k=2) and self.at(K.UNIT, k=3))
        )

    def unit(self, report: bool = True) -> S.Unit:
        """unit = unit_product [ "/" unit_below ] | ONE "/" unit_below (G16). The slash is a unit's only where a UNIT
        follows it, or a parenthesis that opens on a UNIT (place 8 of section 2.10); otherwise it is a division."""
        first = self.pos
        if self.at(K.NUMBER):  # ONE: the reciprocal unit 1/s
            one = self.advance()
            self.expect(K.SLASH)
            below = self.unit_below()
            node = S.Unit(product=None, one=one, below=below, comments=(), span=self.span(first, self.pos - 1))
            self.extra_powers(first, report, [], below)
            return node
        powers = [self.unit_power()]
        while self.at(K.UNIT):
            powers.append(self.unit_power())
        product = S.UnitProduct(powers=tuple(powers), comments=(), span=self.span(first, self.pos - 1))
        below = None
        if self.at(K.SLASH) and (self.at(K.UNIT, k=1) or (self.at(K.LPAREN, k=1) and self.at(K.UNIT, k=2))):
            self.advance()
            below = self.unit_below()
        node = S.Unit(product=product, one=None, below=below, comments=(), span=self.span(first, self.pos - 1))
        self.extra_powers(first, report, powers, below)
        return node

    def extra_powers(self, first: int, report: bool, numerator: list, below: S.UnitBelow) -> None:
        """E214: a UNIT after a slashed unit, which reads two ways (D4). The message gives both readings."""
        if not self.at(K.UNIT):
            return
        extra: list[S.UnitPower] = []
        while self.at(K.UNIT):
            extra.append(self.unit_power())
        if not report:
            return
        below_powers = list(below.group) if below.power is None else [below.power]
        below_text = " ".join(power_text(p) for p in below_powers)
        head = " ".join(power_text(p) for p in numerator + extra)
        if len(below_powers) > 1:
            den_one = f"{head}/({below_text})"
        else:
            den_one = f"{head}/{below_text}"
        num_two = " ".join(power_text(p) for p in numerator) or "1"
        den_two = f"({below_text} {' '.join(power_text(p) for p in extra)})"
        reading_one = den_one
        reading_two = f"{num_two}/{den_two}"
        written = self.written(first, self.pos - 1)
        written = self.written(first, self.pos - 1)
        self.report(
            "E214",
            first,
            self.pos - 1,
            f"{written} reads two ways, {reading_one} or {reading_two}.",
            help_text=(
                f"write {reading_two}, or {reading_one}; a slash takes the one unit or the parenthesised product "
                "after it."
            ),
        )

    def unit_power(self) -> S.UnitPower:
        first = self.pos
        symbol = self.expect(K.UNIT)
        exponent = None
        if self.at(K.CARET) and self.integer_ahead(1):
            self.advance()
            exponent = self.exponent_digits()
        return S.UnitPower(symbol=symbol, exponent=exponent, comments=(), span=self.span(first, self.pos - 1))

    def unit_below(self) -> S.UnitBelow:
        first = self.pos
        if self.at(K.LPAREN):
            self.advance()
            powers = [self.unit_power()]
            while self.at(K.UNIT):
                powers.append(self.unit_power())
            self.expect(K.RPAREN)
            return S.UnitBelow(power=None, group=tuple(powers), comments=(), span=self.span(first, self.pos - 1))
        power = self.unit_power()
        return S.UnitBelow(power=power, group=(), comments=(), span=self.span(first, self.pos - 1))

    def unit_after_expression(self, power: S.Power) -> None:
        """E218: a unit after a name, a string, a call, a reading, a record or a power. The unit is read and left
        out, so the parse goes on after it (E3)."""
        first = self.pos
        self.unit(report=False)
        written = self.written(first, self.pos - 1)
        self.report(
            "E218",
            first,
            self.pos - 1,
            f"a unit stands after a number or a vector; {written} follows {describe(power)}.",
        )


def power_text(power: S.UnitPower) -> str:
    """A unit power as written: its symbol, and its exponent with its minus."""
    if power.exponent is None:
        return power.symbol.text
    minus = "-" if power.exponent.minus is not None else ""
    return f"{power.symbol.text}^{minus}{power.exponent.value.text}"


def describe(power: S.Power) -> str:
    """What an operand of a unit is, in E218's words."""
    if power.exponent is not None:
        return "a power"
    postfix = power.base
    if postfix.sample is not None or postfix.reading.steps:
        return "a reading"
    primary = postfix.primary
    if primary.record is not None:
        return "a record"
    if primary.string is not None:
        return "a string"
    if primary.arguments is not None:
        return "a call"
    if primary.name is not None:
        return "a name"
    if len(primary.items) == 1:
        return "a grouping"
    return "an expression"


def parse_expression(
    tokens, start: int = 0, *, file: str = "program.scene", trivia=(), word: Optional[str] = None
) -> Parsed:
    """The expression of section 2.5 at token index `start`, with its errors (E214, E215, E217, E218). `word` is the
    word the statement expects after the expression (for example "in" after a param's value), which E215's help names;
    the statements' parser passes it where it knows the word, and it is None inside a construct's phrase."""
    parser = _Parser(tokens, file, trivia, word)
    parser.pos = start
    try:
        node = parser.expr()
    except _Fail as fail:
        return Parsed(node=None, end=fail.index, errors=tuple(parser.errors), failed_at=fail.index)
    if node is None:
        return Parsed(node=None, end=start, errors=tuple(parser.errors))
    return Parsed(
        node=replace(node, comments=parser.comments(start)),
        end=parser.pos,
        errors=tuple(parser.errors),
    )


def parse_unit(tokens, start: int = 0, *, file: str = "program.scene", trivia=()) -> Parsed:
    """The unit of section 2.6 at token index `start`, with its errors (E214, E218 do not arise here)."""
    parser = _Parser(tokens, file, trivia)
    parser.pos = start
    if not parser.starts_unit():
        return Parsed(node=None, end=start, errors=())
    try:
        node = parser.unit()
    except _Fail as fail:
        return Parsed(node=None, end=fail.index, errors=tuple(parser.errors), failed_at=fail.index)
    return Parsed(node=replace(node, comments=parser.comments(start)), end=parser.pos, errors=tuple(parser.errors))


def _primary_of(unary: S.Unary) -> Optional[S.Primary]:
    """The primary of a unary with no minus, no power, no reading and no sample, else None."""
    if unary.minus is not None or unary.operand.exponent is not None:
        return None
    postfix = unary.operand.base
    if postfix.sample is not None or postfix.reading.steps:
        return None
    return postfix.primary


def _bare_number(unary: S.Unary) -> bool:
    """A number written with no unit and no uncertainty, the numerator of a fraction numeral (rule 4.4a)."""
    primary = _primary_of(unary)
    return primary is not None and primary.number is not None and primary.unit is None and primary.uncertainty is None


def _number_with_unit(unary: S.Unary) -> bool:
    """A number written with its unit and no uncertainty, the divisor of a fraction numeral (rule 4.4a)."""
    primary = _primary_of(unary)
    return primary is not None and primary.number is not None and primary.unit is not None \
        and primary.uncertainty is None


def _numeral(slash: Token, divisor: S.Unary) -> list:
    """`a / b u` as `a / b` times `1 u` (rule 4.4a): the divisor without its unit, then a factor of one unit, joined by
    a `*` whose `written` is NUMERAL, so that the printer writes the program back as it was written."""
    primary = _primary_of(divisor)
    bare = replace(primary, unit=None)
    one = replace(primary, number=Token(K.NUMBER, "1", primary.number.span))
    def wrap(p: S.Primary) -> S.Unary:
        postfix = replace(divisor.operand.base, primary=p)
        return replace(divisor, operand=replace(divisor.operand, base=postfix))
    star = Token(K.STAR, "*", slash.span, written=NUMERAL)
    return [(slash, wrap(bare)), (star, wrap(one))]


NUMERAL = "numeral"
