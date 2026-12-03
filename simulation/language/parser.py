"""Build sprint B11 of docs/project/plans/language_spec.md (section 12.2): the statements of sections 2.2 to 2.4
and 2.7, and the generic form of the Scene's constructs.

``parse_program(text, path)`` lexes a program (lexer.lex) and parses it into a syntax.File, with every error it finds:
the lexical errors of the lexer and the syntax errors of this module (E200 to E204, E210, E216), with those of the
expressions (E214, E215, E217, E218) that expressions.parse_expression reports. ``parse(text, path)`` gives the tree
alone and raises ParseError when the program has an error.

The thirteen places of section 2.10 are decided here by the first token where a production can be told apart, and by
the one token of lookahead the place needs (watch's label by its colon, ask's label by its equals sign, a name's
expression by the token after it, a statement by its keyword). The generic construct (section 2.4) is parsed without any
table: its phrase is a sequence of words, connectives, commas, equals signs and expressions, and the checker matches it
against the construct table later (section 2.8).

Comments (L3, K7): a comment before a line is on the line's first token; a comment at the end of a line is on its
NEWLINE and goes to the line's node; a comment before an indented block is on its INDENT and goes to the block's
`comments`; a comment after a block's last line, before its DEDENT, is on the last NEWLINE and goes to the block's
`end_comments`. A name node holds its text without quotes (S2, expressions.quoted_name).

The recovery (E4, E5; build sprint B12) is panic mode: an error is reported once at its span, the line is skipped to its
NEWLINE and a block the line opens to its DEDENT, and an unexpected indent skips its whole block. A let, param, sweep or
find that a fault leaves out, and a top-level construct, still declare the name read before the fault (`ParsedProgram.
declared`). A broken header is reported and the statements after it are read.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional

from simulation.language import errors
from simulation.language import syntax as S
from simulation.language.expressions import parse_expression, quoted_name
from simulation.language.lexer import lex
from simulation.language.syntax import Span, Token
from simulation.language.syntax import TokenKind as K

# The statements' keywords (section 2.2) and the words of section 2.7's annotations, which a part file holds not (E202).
STATEMENT_WORDS = (
    "tier", "let", "param", "sweep", "include", "bend", "model", "laws", "watch", "stop", "ask", "evidence", "compare",
    "find", "film", "shot", "caption", "still",
)
FILM_WORDS = ("film", "shot", "caption", "still")  # presentation statements, which a part file holds not (E202)
ANNOTATIONS = ("description", "follow", "view", "show", "strobe", "scale", "stacked", "steps", "saved", "no_evidence")
CONNECTIVES = ("on", "off", "from", "to", "by", "between", "and", "with", "in", "over")
# The tokens that continue an expression after a NAME (G9, section 2.10 place 10): then the NAME begins it.
CONTINUES_EXPRESSION = (K.LPAREN, K.DOT, K.LBRACKET, K.CARET, K.STAR, K.SLASH, K.PLUS, K.MINUS)
CONTINUES_KEYWORDS = ("at", "max", "min")
_INTEGER = re.compile(r"[0-9]+")
_OPENERS = {K.LPAREN: K.RPAREN, K.LBRACKET: K.RBRACKET}


class ParseError(Exception):
    """A program with errors, given by parse(): its errors, sorted by span."""

    def __init__(self, found: tuple):
        super().__init__("; ".join(f"{e.code} {e.message}" for e in found))
        self.errors = found


@dataclass(frozen=True)
class ParsedProgram:
    """The result of parse_program: the tree (None when the version line or the body could not be read), every
    error, the lexer's and the parser's, sorted by span (E3), and the name tokens of the statements a syntax error left
    out where the name was read before the fault (E5): a later use of such a name is no E305."""

    tree: Optional[S.File]
    errors: tuple
    declared: tuple = ()


class _Fail(Exception):
    """A production is not met at token `index`: E200 in RULE, expecting the tokens listed."""

    def __init__(self, index: int, rule: str, expected: list):
        super().__init__(index)
        self.index = index
        self.rule = rule
        self.expected = expected


class _Abandon(Exception):
    """A line is refused after its error is reported; the line is skipped from `index` on (E4)."""

    def __init__(self, index: int):
        super().__init__(index)
        self.index = index


def describe(token: Token) -> str:
    """A token as E200 names it: its text, or the word for a token with no text."""
    if token.kind is K.NEWLINE:
        return "end of line"
    if token.kind is K.EOF:
        return "end of file"
    if token.kind is K.INDENT:
        return "an indent"
    if token.kind is K.DEDENT:
        return "a dedent"
    return token.text


class _Parser:
    def __init__(self, tokens, trivia, file: str):
        self.tokens = tuple(tokens)
        self.trivia = trivia
        self.file = file
        self.pos = 0
        self.errors: list[errors.Error] = []
        self.header_pending = False  # a scene file whose first line is no header: E201, and the header is read later
        self.late_header: Optional[S.Header] = None
        self.declared: list = []  # the name tokens of left-out statements (E5)

    def report(self, error: errors.Error) -> None:
        """Keep an error unless one is already reported at its primary span: a fault is reported once (E5)."""
        p = error.primary
        if any(e.primary.line == p.line and e.primary.first == p.first and e.primary.last == p.last
               for e in self.errors):
            return
        self.errors.append(error)

    # ---- tokens and spans ---------------------------------------------------------------------------------------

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

    def node_span(self, first: int) -> Span:
        begin = self.tokens[first].span
        last = self.tokens[max(first, self.pos - 1)].span
        return Span(begin.start_line, begin.start_col, last.end_line, last.end_col)

    def err_span(self, first: int, last: int) -> errors.Span:
        """The span of the tokens from `first` to `last` on one line (E1); a span over lines is its first line."""
        begin = self.tokens[first].span
        end = self.tokens[max(first, last)].span
        last_col = end.end_col if end.end_line == begin.start_line else begin.end_col
        return errors.Span(self.file, begin.start_line, begin.start_col, last_col)

    # ---- comments (L3, K7) --------------------------------------------------------------------------------------

    def comments_at(self, index: int) -> tuple:
        if not self.trivia or index >= len(self.trivia):
            return ()
        return tuple(comment.text for comment in self.trivia[index])

    def line_comments(self, newline: int) -> tuple:
        """The comments on a line's NEWLINE: those on the line (trailing) and those after it, before a DEDENT or the end
        (the rest, which belong at the end of a block or of the file)."""
        line = self.tokens[newline].span.start_line
        found = self.trivia[newline] if self.trivia and newline < len(self.trivia) else ()
        trailing = tuple(c.text for c in found if c.span.start_line == line)
        rest = tuple(c.text for c in found if c.span.start_line != line)
        return trailing, rest

    # ---- the expected tokens ------------------------------------------------------------------------------------

    def expect_kw(self, word: str, rule: str) -> Token:
        if self.at(K.KEYWORD, word):
            return self.advance()
        raise _Fail(self.pos, rule, [f'"{word}"'])

    def expect(self, kind: K, rule: str, expected: str, text: Optional[str] = None) -> Token:
        if self.at(kind, text):
            return self.advance()
        raise _Fail(self.pos, rule, [expected])

    def name(self, rule: str) -> Token:
        """A NAME; a unit's symbol in a name's place is read as a NAME too, so names.py reports it as E303 (S2)."""
        if self.at(K.UNIT) or self.keyword_as_name():
            token = self.advance()
            return Token(kind=K.NAME, text=token.text, span=token.span)
        return self.expect(K.NAME, rule, "NAME")

    def keyword_as_name(self) -> bool:
        """A keyword in a name's place is read as a NAME too, so names.py reports it as E302 at its span (S2); a
        connective is no name, and stays E200 where it stands."""
        return self.at(K.KEYWORD) and self.peek().text not in CONNECTIVES

    def text_name(self, rule: str) -> Token:
        """A NAME or a quoted name, as a name node (S2): a quoted name's token holds its text without quotes."""
        if self.at(K.STRING):
            return quoted_name(self.advance())
        return self.expect(K.NAME, rule, "NAME")

    def string(self, rule: str) -> Token:
        return self.expect(K.STRING, rule, "STRING")

    def newline(self, rule: str) -> int:
        """The index of the NEWLINE that ends the line; the NEWLINE is read."""
        if not self.at(K.NEWLINE):
            raise _Fail(self.pos, rule, ["end of line"])
        index = self.pos
        self.advance()
        return index

    def value(self, rule: str, word: Optional[str] = None) -> S.Expr:
        """An expression (section 2.5); its errors are kept, and a value that is no expression fails (E200)."""
        start = self.pos
        result = parse_expression(self.tokens, start, file=self.file, trivia=self.trivia, word=word)
        self.errors.extend(result.errors)
        if result.node is None:
            raise _Fail(start if result.failed_at is None else result.failed_at, rule, ["a value"])
        self.pos = result.end
        return result.node

    # ---- the file (section 2.2, G1 to G4) -----------------------------------------------------------------------

    def program(self) -> S.File:
        first = 0
        lead = self.comments_at(first)
        version = None
        if self.at(K.KEYWORD, "language"):
            self.advance()
            number = self.expect(K.NUMBER, "version", "an integer")
            newline = self.newline("version")
            trailing, _ = self.line_comments(newline)
            version = S.Version(number=number, comments=trailing, span=self.node_span(first))
        if self.at(K.KEYWORD, "part"):
            body = self.part_file()
        else:
            body = self.scene_file()
        return S.File(version=version, body=body, comments=lead, span=self.node_span(0))

    def part_file(self) -> S.PartFile:
        first = self.pos
        lead = self.comments_at(first)
        self.advance()
        title = self.string("part")
        newline = self.newline("part")
        trailing, _ = self.line_comments(newline)
        statements = self.statements(part=True)
        return S.PartFile(title=title, statements=statements, comments=lead + trailing, span=self.node_span(first))

    def scene_file(self) -> S.SceneFile:
        header = None
        if self.at(K.KEYWORD, "scene"):
            start = self.pos
            try:
                header = self.header()
            except _Fail as fail:  # a broken header is reported and skipped, and the statements after it are read (E4)
                self.report_fail(fail, start)
                self.recover(fail.index)
        else:
            token = self.peek()
            message = (
                'a scene file opens with its header, scene "title", after the version line; '
                f"found {describe(token)}."
            )
            self.errors.append(errors.Error("E201", self.err_span(self.pos, self.pos), message, _help("E201")))
            self.header_pending = True  # the header read later, after the statements before it (G2's example)
        statements = self.statements(part=False)
        if header is None:
            header = self.late_header
        return S.SceneFile(header=header, statements=statements, comments=(), span=self.node_span(0))

    def header(self) -> S.Header:
        first = self.pos
        lead = self.comments_at(first)
        self.advance()
        title = self.string("header")
        newline = self.newline("header")
        trailing, _ = self.line_comments(newline)
        annotations = self.block() if self.at(K.INDENT) else None
        return S.Header(title=title, annotations=annotations, comments=lead + trailing, span=self.node_span(first))

    # ---- statements (section 2.2 and 2.3) -----------------------------------------------------------------------

    def statements(self, part: bool) -> tuple:
        out = []
        while not self.at(K.EOF):
            start = self.pos
            try:
                if self.header_pending and self.at(K.KEYWORD, "scene"):
                    self.late_header = self.header()
                    self.header_pending = False
                    continue
                out.append(self.statement(part))
            except _Fail as fail:
                self.report_fail(fail, start)
                self.left_out(start, fail.index, top=True)
                self.recover(fail.index)
            except _Abandon as abandon:
                self.recover(abandon.index)
        return tuple(out)

    def left_out(self, start: int, fault: int, top: bool) -> None:
        """E5: a statement a fault leaves out still declares the name the parser read before the fault. Those are a
        let, a param, a sweep and a find (the name after the keyword), and a top-level construct (its first word after
        the construct's word, `body Ball`); a name is read when it lies between the statement's start and the fault."""
        first = start + 1
        if first >= fault or first >= len(self.tokens):
            return
        token = self.tokens[start]
        name = self.tokens[first]
        if token.kind is K.KEYWORD and token.text in ("let", "param", "sweep", "find"):
            if name.kind is K.NAME:
                self.declared.append(name)
        elif top and token.kind is K.NAME:
            if name.kind is K.NAME:
                self.declared.append(name)
            elif name.kind is K.STRING:
                self.declared.append(quoted_name(name))

    def statement(self, part: bool) -> S.Statement:
        start = self.pos
        token = self.peek()
        if part and token.kind is K.KEYWORD and token.text == "scene":
            self.part_holds(token, "scene", ".")
            raise _Abandon(start)
        if token.kind is K.NAME:
            if part and token.text in ANNOTATIONS:
                self.part_holds(token, token.text, ".")
            construct = self.construct()
            return S.Statement(alternative=construct, comments=(), span=self.node_span(start))
        if token.kind is K.KEYWORD and token.text in STATEMENT_WORDS:
            if part and token.text in ("tier", "stop", "sweep", "include") + FILM_WORDS:
                tail = "; the scene that includes it says when it ends." if token.text == "stop" else "."
                self.part_holds(token, token.text, tail)
            lead = self.comments_at(start)
            node = getattr(self, "st_" + token.text)()
            newline = self.newline(token.text)
            trailing, rest = self.line_comments(newline)
            if self.at(K.EOF):
                trailing = trailing + rest
            return S.Statement(alternative=node, comments=lead + trailing, span=self.node_span(start))
        raise _Fail(start, "statement", [f'"{word}"' for word in STATEMENT_WORDS] + ["NAME"])

    def part_holds(self, token: Token, word: str, tail: str) -> None:
        """E202 at the word: a part file holds no scene, tier, stop, sweep, include or annotation (G3). The line is
        still read, so the errors after it are kept (E3)."""
        message = f"a part holds no {word}{tail}"
        span = errors.Span(self.file, token.span.start_line, token.span.start_col, token.span.end_col)
        self.errors.append(errors.Error("E202", span, message, f"remove the {word} line from the part"))

    def st_tier(self) -> S.Tier:
        first = self.pos
        self.advance()
        token = self.peek()
        if (token.kind is K.NUMBER and _INTEGER.fullmatch(token.text)) or token.kind is K.LABEL:
            self.advance()
        else:
            raise _Fail(self.pos, "tier", ["an integer", "a label"])
        return S.Tier(label=token, comments=(), span=self.node_span(first))

    def st_let(self) -> S.Let:
        first = self.pos
        self.advance()
        name = self.name("let")
        self.expect(K.EQUALS, "let", '"="')
        value = self.value("let")
        return S.Let(name=name, value=value, comments=(), span=self.node_span(first))

    def st_param(self) -> S.Param:
        first = self.pos
        self.advance()
        name = self.name("param")
        self.expect(K.EQUALS, "param", '"="')
        value = self.value("param", word="in")
        self.expect_kw("in", "param")
        self.expect(K.LBRACKET, "param", '"["')
        low = self.value("param")
        self.expect(K.COMMA, "param", '","')
        high = self.value("param")
        self.expect(K.RBRACKET, "param", '"]"')
        label = None
        if self.at(K.KEYWORD, "as"):
            self.advance()
            label = self.string("param")
        return S.Param(name=name, value=value, low=low, high=high, label=label, comments=(),
                       span=self.node_span(first))

    def st_sweep(self) -> S.Sweep:
        first = self.pos
        self.advance()
        name = self.name("sweep")
        self.expect_kw("over", "sweep")
        head = self.value("sweep", word="to")
        rest: list = []
        end = step = None
        if self.at(K.KEYWORD, "to"):
            self.advance()
            end = self.value("sweep")
            self.expect_kw("by", "sweep")
            step = self.value("sweep")
        else:
            while self.at(K.COMMA):
                self.advance()
                rest.append(self.value("sweep"))
        return S.Sweep(name=name, first=head, rest=tuple(rest), end=end, step=step, comments=(),
                       span=self.node_span(first))

    def st_include(self) -> S.Include:
        first = self.pos
        self.advance()
        name = self.name("include")
        bindings: list = []
        if self.at(K.KEYWORD, "with"):
            self.advance()
            bindings.append(self.binding())
            while self.at(K.COMMA):
                self.advance()
                bindings.append(self.binding())
        return S.Include(name=name, bindings=tuple(bindings), comments=(), span=self.node_span(first))

    def binding(self) -> S.Binding:
        first = self.pos
        name = self.name("binding")
        self.expect(K.EQUALS, "binding", '"="')
        value = self.value("binding")
        return S.Binding(name=name, value=value, comments=(), span=self.node_span(first))

    def st_bend(self) -> S.Bend:
        first = self.pos
        self.advance()
        assumption = self.expect(K.ASSUMPTION, "bend", "ASSUMPTION")
        phrase = self.phrase()
        return S.Bend(assumption=assumption, phrase=phrase, comments=(), span=self.node_span(first))

    def st_model(self) -> S.ModelError:
        first = self.pos
        self.advance()
        if not self.at(K.NAME, "error"):
            raise _Fail(self.pos, "model", ['"error"'])
        self.advance()
        label = self.string("model")
        value = self.value("model", word="by")
        self.expect_kw("by", "model")
        method = self.string("model")
        self.expect_kw("from", "model")
        source = self.string("model")
        return S.ModelError(label=label, value=value, method=method, source=source, comments=(),
                            span=self.node_span(first))

    def st_laws(self) -> S.Laws:
        first = self.pos
        self.advance()
        names = [self.name("laws")]
        while self.at(K.NAME):
            names.append(self.advance())
        return S.Laws(names=tuple(names), comments=(), span=self.node_span(first))

    def st_watch(self) -> S.Watch:
        first = self.pos
        self.advance()
        if self.at(K.STRING):
            head = quoted_name(self.advance())
            reading = self.reading_tail()
            condition = self.condition()
            return S.Watch(head=head, rest=None, reading=reading, condition=condition, comments=(),
                           span=self.node_span(first))
        head = self.name("watch")
        if self.at(K.NAME) or self.at(K.STRING):
            self.errors.append(errors.Error(
                "E203", self.err_span(self.pos, self.pos),
                f"in a watch, a label is followed by a colon; found {describe(self.peek())} after the label "
                f"{head.text}.",
                _help("E203"),
            ))
            target = self.target("watch")
            reading = self.reading_tail()
            condition = self.condition()
            rest = S.WatchRest(target=target, reading=reading, condition=condition, comments=(),
                               span=self.node_span(first))
            return S.Watch(head=head, rest=rest, reading=None, condition=None, comments=(), span=self.node_span(first))
        if self.at(K.COLON):
            self.advance()
            target = self.target("watch")
            reading = self.reading_tail()
            condition = self.condition()
            rest = S.WatchRest(target=target, reading=reading, condition=condition, comments=(),
                               span=self.node_span(first))
            return S.Watch(head=head, rest=rest, reading=None, condition=None, comments=(), span=self.node_span(first))
        reading = self.reading_tail()
        condition = self.condition()
        rest = S.WatchRest(target=None, reading=reading, condition=condition, comments=(), span=self.node_span(first))
        return S.Watch(head=head, rest=rest, reading=None, condition=None, comments=(), span=self.node_span(first))

    def target(self, rule: str) -> S.Target:
        first = self.pos
        token = self.text_name(rule)
        return S.Target(name=token, comments=(), span=self.node_span(first))

    def reading_tail(self) -> S.ReadingTail:
        first = self.pos
        steps: list = []
        while True:
            if self.at(K.DOT):
                self.advance()
                steps.append(self.name("reading"))
            elif self.at(K.LBRACKET):
                self.advance()
                index = self.expect(K.NUMBER, "reading", "an integer")
                if _INTEGER.fullmatch(index.text) is None:
                    raise _Fail(self.pos - 1, "reading", ["an integer"])
                self.expect(K.RBRACKET, "reading", '"]"')
                steps.append(index)
            else:
                break
        return S.ReadingTail(steps=tuple(steps), comments=(), span=self.node_span(first))

    def condition(self) -> S.Condition:
        first = self.pos
        token = self.peek()
        if token.kind is K.KEYWORD and token.text == "reaches":
            self.advance()
            expr = self.value("watch", word=None)
            return S.Condition(keyword=token, expr=expr, target=None, on=None, comments=(),
                               span=self.node_span(first))
        if token.kind is K.KEYWORD and token.text == "meets":
            self.advance()
            target = self.target("watch")
            on = None
            if self.at(K.KEYWORD, "on"):
                self.advance()
                on = self.name("watch")
            return S.Condition(keyword=token, expr=None, target=target, on=on, comments=(),
                               span=self.node_span(first))
        if token.kind is K.KEYWORD and token.text in ("max", "min"):
            self.advance()
            return S.Condition(keyword=token, expr=None, target=None, on=None, comments=(),
                               span=self.node_span(first))
        raise _Fail(self.pos, "watch", ['"reaches"', '"meets"', '"max"', '"min"'])

    def st_film(self) -> S.Film:
        first = self.pos
        self.advance()
        fps = width = height = None
        if self.at(K.NAME, "fps"):
            self.advance()
            fps = self.integer("film")
        if self.at(K.NAME, "size"):
            self.advance()
            width = self.integer("film")
            self.expect(K.NAME, "film", "'x'", "x")
            height = self.integer("film")
        return S.Film(fps=fps, width=width, height=height, comments=(), span=self.node_span(first))

    def st_shot(self) -> S.Shot:
        first = self.pos
        self.advance()
        self.expect(K.NAME, "shot", "'layout'", "layout")
        layout = self.name("shot")
        self.expect_kw("from", "shot")
        start = self.value("shot", word="to")
        self.expect_kw("to", "shot")
        end = self.value("shot", word="seconds")
        self.expect(K.NAME, "shot", "'seconds'", "seconds")
        seconds = self.expect(K.NUMBER, "shot", "NUMBER")
        return S.Shot(layout=layout, start=start, end=end, seconds=seconds, comments=(), span=self.node_span(first))

    def st_caption(self) -> S.Caption:
        first = self.pos
        self.advance()
        self.expect_kw("at", "caption")
        at = self.value("caption")
        text = self.string("caption")
        return S.Caption(at=at, text=text, comments=(), span=self.node_span(first))

    def st_still(self) -> S.Still:
        first = self.pos
        self.advance()
        self.expect_kw("at", "still")
        return S.Still(at=self.value("still"), comments=(), span=self.node_span(first))

    def integer(self, rule: str) -> Token:
        """An INTEGER: a NUMBER with no point and no exponent (section 2.1)."""
        token = self.peek()
        if token.kind is K.NUMBER and _INTEGER.fullmatch(token.text):
            return self.advance()
        raise _Fail(self.pos, rule, ["an integer"])

    def st_stop(self) -> S.Stop:
        first = self.pos
        self.advance()
        if self.at(K.KEYWORD, "at"):
            self.advance()
            at = self.value("stop")
            return S.Stop(at=at, when=None, comments=(), span=self.node_span(first))
        if self.at(K.KEYWORD, "when"):
            self.advance()
            when = self.name("stop")
            return S.Stop(at=None, when=when, comments=(), span=self.node_span(first))
        raise _Fail(self.pos, "stop", ['"at"', '"when"'])

    def st_ask(self) -> S.Ask:
        first = self.pos
        self.advance()
        if (self.at(K.NAME) or self.keyword_as_name()) and self.at(K.EQUALS, k=1):
            name = self.name("ask")
            self.advance()
            assigned = self.value("ask")
            body = S.AskBody(name=name, assigned=assigned, expression=None, comments=(),
                             span=self.node_span(first))
        else:
            expression = self.value("ask")
            body = S.AskBody(name=None, assigned=None, expression=expression, comments=(),
                             span=self.node_span(first))
        label = None
        if self.at(K.KEYWORD, "as"):
            self.advance()
            label = self.string("ask")
        variant = None
        if self.at(K.KEYWORD, "with"):
            variant_first = self.pos
            self.advance()
            switch = self.name("ask")
            state = self.peek()
            if state.kind is K.KEYWORD and state.text in ("on", "off"):
                self.advance()
            else:
                raise _Fail(self.pos, "ask", ['"on"', '"off"'])
            variant = S.Variant(switch=switch, state=state, comments=(),
                                span=self.node_span(variant_first))
        return S.Ask(body=body, label=label, variant=variant, comments=(), span=self.node_span(first))

    def st_evidence(self) -> S.Evidence:
        first = self.pos
        self.advance()
        theory = self.string("evidence")
        self.expect(K.COLON, "evidence", '":"')
        prediction = self.value("evidence", word="against")
        self.expect_kw("against", "evidence")
        if not self.at(K.KEYWORD, "dataset"):  # E204 at the value that stands where the record should
            start = self.pos
            self.value("evidence")
            message = "evidence sets a prediction against a dataset record; found a value."
            self.errors.append(errors.Error("E204", self.err_span(start, self.pos - 1), message, _help("E204")))
            raise _Abandon(self.pos)
        record_first = self.pos
        self.advance()
        key = self.name("evidence")
        label = self.string("evidence")
        record = S.Record(key=key, label=label, comments=(), span=self.node_span(record_first))
        model = None
        if self.at(K.KEYWORD, "with"):
            self.advance()
            self.expect_kw("model", "evidence")
            model = self.string("evidence")
        return S.Evidence(theory=theory, prediction=prediction, record=record, model=model, comments=(),
                          span=self.node_span(first))

    def st_compare(self) -> S.Compare:
        first = self.pos
        self.advance()
        left = self.value("compare", word="with")
        self.expect_kw("with", "compare")
        right = self.value("compare")
        label = None
        if self.at(K.KEYWORD, "as"):
            self.advance()
            label = self.string("compare")
        return S.Compare(left=left, right=right, label=label, comments=(), span=self.node_span(first))

    def st_find(self) -> S.Find:
        first = self.pos
        self.advance()
        name = self.name("find")
        self.expect_kw("where", "find")
        quantity = self.value("find")
        self.expect(K.EQUALS, "find", '"="')
        target = self.value("find", word="within")
        self.expect_kw("within", "find")
        tolerance = self.value("find")
        return S.Find(name=name, quantity=quantity, target=target, tolerance=tolerance, comments=(),
                      span=self.node_span(first))

    # ---- the generic construct (section 2.4) --------------------------------------------------------------------

    def construct(self) -> S.Construct:
        """construct = NAME phrase NEWLINE [ block ]; its line's comments are its own (L3)."""
        first = self.pos
        lead = self.comments_at(first)
        word = self.advance()
        phrase = self.phrase()
        newline = self.newline(word.text)
        trailing, rest = self.line_comments(newline)
        block = self.block() if self.at(K.INDENT) else None
        if block is None and self.at(K.EOF):  # comments after the last line of the file belong to that line (L3)
            trailing = trailing + rest
        return S.Construct(word=word, phrase=phrase, block=block, comments=lead + trailing,
                           span=self.node_span(first))

    def phrase(self) -> S.Phrase:
        first = self.pos
        items: list = []
        while not self.at(K.NEWLINE) and not self.at(K.EOF):
            items.append(self.item())
        return S.Phrase(items=tuple(items), comments=(), span=self.node_span(first))

    def item(self) -> S.Item:
        """item = NAME expr_after_name | expr_not_name | connective | "," | "=" (G8, G9). A NAME that continues no
        expression is a word (place 10 of section 2.10)."""
        first = self.pos
        token = self.peek()
        if token.kind is K.NAME and not self._continues(1):
            self.advance()
            return S.Item(word=token, expression=None, connective=None, comments=(), span=self.node_span(first))
        if self._begins_value(token):
            expression = self.value("phrase")
            self.two_values_in_a_row()
            return S.Item(word=None, expression=expression, connective=None, comments=(),
                          span=self.node_span(first))
        if token.kind is K.KEYWORD and token.text in CONNECTIVES:
            self.advance()
            return S.Item(word=None, expression=None, connective=token, comments=(), span=self.node_span(first))
        if token.kind in (K.COMMA, K.EQUALS):
            self.advance()
            return S.Item(word=None, expression=None, connective=token, comments=(), span=self.node_span(first))
        raise _Fail(self.pos, "phrase", ["a word", "a value", "a connective", '","', '"="'])

    def _continues(self, k: int) -> bool:
        token = self.peek(k)
        return token.kind in CONTINUES_EXPRESSION or (token.kind is K.KEYWORD and token.text in CONTINUES_KEYWORDS)

    def _begins_value(self, token: Token) -> bool:
        if token.kind in (K.NAME, K.NUMBER, K.STRING, K.LPAREN, K.MINUS):
            return True
        return token.kind is K.KEYWORD and token.text == "dataset"

    def two_values_in_a_row(self) -> None:
        """E216: a value that follows a value with no word or comma between them (G10); the second is read and
        reported, so the parse goes on after it (E3)."""
        if not (self.at(K.NUMBER) or self.at(K.STRING) or self.at(K.LPAREN) or self.at(K.KEYWORD, "dataset")):
            return
        start = self.pos
        second = parse_expression(self.tokens, start, file=self.file, trivia=self.trivia)
        self.errors.extend(second.errors)
        if second.node is None:
            raise _Fail(start if second.failed_at is None else second.failed_at, "phrase", ["a word", "a connective"])
        self.pos = second.end
        written = " ".join(t.text for t in self.tokens[start:second.end])
        message = f"two values stand in a row; found {written} after a value."
        self.errors.append(errors.Error("E216", self.err_span(start, second.end - 1), message, _help("E216")))

    # ---- blocks and the recovery -------------------------------------------------------------------------------

    def block(self) -> S.Block:
        """block = INDENT construct { construct } DEDENT (section 2.4). A broken line is reported and skipped, and the
        block goes on (E4)."""
        first = self.pos
        lead = self.comments_at(first)
        self.advance()
        constructs: list = []
        while not self.at(K.DEDENT) and not self.at(K.EOF):
            start = self.pos
            try:
                constructs.append(self.construct())
            except _Fail as fail:
                self.report_fail(fail, start)
                self.left_out(start, fail.index, top=False)
                self.recover(fail.index)
            except _Abandon as abandon:
                self.recover(abandon.index)
        end_comments: tuple = ()
        if self.pos > 0 and self.at(K.DEDENT) and self.tokens[self.pos - 1].kind is K.NEWLINE:
            _, end_comments = self.line_comments(self.pos - 1)
        if self.at(K.DEDENT):
            self.advance()
        return S.Block(constructs=tuple(constructs), comments=lead, span=self.node_span(first),
                       end_comments=end_comments)

    def report_fail(self, fail: _Fail, start: int) -> None:
        """E200 at the token where the production fails, or E210 at the bracket left open when the line ends (L6)."""
        token = self.tokens[fail.index]
        if token.kind in (K.NEWLINE, K.EOF):
            opened = self.open_bracket(start, fail.index)
            if opened is not None:
                message = "the bracket opened here is not closed on its line."
                self.report(errors.Error("E210", self.err_span(opened, opened), message, _help("E210")))
                return
        message = f"in {fail.rule}, expected one of {{{', '.join(fail.expected)}}}, found {describe(token)}."
        help_text = f"the form of {fail.rule}"
        self.report(errors.Error("E200", self.err_span(fail.index, fail.index), message, help_text))

    def open_bracket(self, start: int, end: int) -> Optional[int]:
        """The innermost bracket open between `start` and `end`, or None."""
        stack: list = []
        for index in range(start, min(end, len(self.tokens))):
            kind = self.tokens[index].kind
            if kind in _OPENERS:
                stack.append(index)
            elif kind in (K.RPAREN, K.RBRACKET) and stack and self.tokens[stack[-1]].kind in _OPENERS:
                if _OPENERS[self.tokens[stack[-1]].kind] is kind:
                    stack.pop()
        return stack[-1] if stack else None

    def recover(self, index: int) -> None:
        """Skip the line from `index` to its NEWLINE, and a block the line opens, to its DEDENT (E4)."""
        self.pos = index
        if self.at(K.DEDENT):  # a stray dedent is passed over
            self.advance()
            return
        if self.at(K.INDENT):  # an unexpected indent: its whole block is skipped, to its own DEDENT (E4)
            self.skip_block()
            return
        while not self.at(K.NEWLINE) and not self.at(K.EOF):
            self.advance()
        if self.at(K.NEWLINE):
            self.advance()
        if self.at(K.INDENT):
            self.skip_block()

    def skip_block(self) -> None:
        """Skip the INDENT at the current token and every token to its matching DEDENT."""
        depth = 0
        while not self.at(K.EOF):
            token = self.advance()
            if token.kind is K.INDENT:
                depth += 1
            elif token.kind is K.DEDENT:
                depth -= 1
                if depth == 0:
                    return


def _help(code: str) -> str:
    return errors.CODES[code]["help"]


def parse_program(text: str, path: str = "program.scene") -> ParsedProgram:
    """The tree of a program and all its errors (lexical and syntactic), sorted by span."""
    lexed = lex(text, file=path)
    parser = _Parser(lexed.tokens, lexed.trivia, path)
    tree = None
    try:
        tree = parser.program()
    except _Fail as fail:
        parser.report_fail(fail, 0)
    found: list = []
    for error in sorted(list(lexed.errors) + parser.errors, key=errors.sort_key):
        if not any(e.primary == error.primary for e in found):  # a fault is reported once (E5)
            found.append(error)
    return ParsedProgram(tree=tree, errors=tuple(found), declared=tuple(parser.declared))


def parse(text: str, path: str = "program.scene") -> S.File:
    """The tree of a program with no error; a program with an error raises ParseError."""
    result = parse_program(text, path)
    if result.errors or result.tree is None:
        raise ParseError(result.errors)
    return result.tree
