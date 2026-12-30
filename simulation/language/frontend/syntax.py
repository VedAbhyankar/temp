"""The tokens and the syntax tree of the scene language (language_spec.md, sections 1.2 and 2.2 to 2.6).

A token is its kind, its text as written and its span. A tree node is a frozen dataclass with one class for each of the
49 productions of sections 2.2 to 2.6 that have a node, named in CamelCase from the production's name. The two
left-factored forms of section 2.5 (expr_after_name, expr_not_name) are the parser's alone and have no node: a name
that begins an expression is an Expr, as its production gives it.

A node keeps a field for each part of its production that the tree needs: the chosen token or node of a choice, a
tuple for a repetition, None for an option that is absent. Keywords are not kept, since the node's class says them.

Every node has `comments`: the texts of the comments the parser attaches to it (L3), in order, on the node its token
begins. Comments are compared (K2). Spaces and blank lines are not kept. Every node has `span`, which is left out of
equality (K2): two trees that differ only in where their text stands are equal.
"""

from __future__ import annotations

from fractions import Fraction
from dataclasses import dataclass, field, fields, is_dataclass
from enum import Enum
from typing import Optional, Union

from mathematics.core.quantity import Dimension


@dataclass(frozen=True)
class Span:
    """Where a token or a node stands: its first and last line and column, counted from 1, both ends included (E1)."""

    start_line: int
    start_col: int
    end_line: int
    end_col: int


def join(first: Span, last: Span) -> Span:
    """The span from the start of `first` to the end of `last`."""
    return Span(first.start_line, first.start_col, last.end_line, last.end_col)


def text(lines, span: Span) -> str:
    """The text a span covers on its first line, as written."""
    return lines[span.start_line - 1][span.start_col - 1 : span.end_col]


_NODE_FIELDS: dict[type, tuple[str, ...] | None] = {}


def walk(value, skip=()):
    """Every node under value, depth first, the value first. Tuples and lists are opened; a node of a class in `skip`
    is left out with all the nodes under it."""
    kind = type(value)
    if kind is tuple or kind is list:
        for item in value:
            yield from walk(item, skip)
        return
    fnames = _NODE_FIELDS.get(kind)
    if fnames is None:
        if kind in _NODE_FIELDS:
            return
        if is_dataclass(value) and not isinstance(value, type):
            fnames = tuple(f.name for f in fields(value))
            _NODE_FIELDS[kind] = fnames
        else:
            _NODE_FIELDS[kind] = None
            return
    if skip and isinstance(value, skip):
        return
    yield value
    for fname in fnames:
        yield from walk(getattr(value, fname), skip)


class TokenKind(Enum):
    """The token classes of section 1.2, and the operators and punctuation of the grammar."""

    ASSUMPTION = "ASSUMPTION"
    NUMBER = "NUMBER"
    LABEL = "LABEL"
    NAME = "NAME"
    KEYWORD = "KEYWORD"
    UNIT = "UNIT"
    STRING = "STRING"
    NEWLINE = "NEWLINE"
    INDENT = "INDENT"
    DEDENT = "DEDENT"
    EOF = "EOF"
    PLUS_MINUS = "+-"
    PLUS = "+"
    MINUS = "-"
    STAR = "*"
    SLASH = "/"
    CARET = "^"
    LPAREN = "("
    RPAREN = ")"
    LBRACKET = "["
    RBRACKET = "]"
    COMMA = ","
    COLON = ":"
    DOT = "."
    EQUALS = "="
    BAR = "|"


@dataclass(frozen=True)
class Token:
    """A token: its class, the text as written (L8 keeps a number as text), and its span."""

    kind: TokenKind
    text: str
    span: Span = field(compare=False)
    written: Optional[str] = field(default=None, compare=False)  # the word of the language where text is its key (annex A)


# ---- Programs and statements (section 2.2) -------------------------------------------------------------------------


@dataclass(frozen=True)
class File:
    """file = ( scene_file | part_file ) EOF ;"""

    body: Union[SceneFile, PartFile]
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class SceneFile:
    """scene_file = header { statement } ;"""

    header: Optional[Header]  # None where the scene has no header (E201)
    statements: tuple[Statement, ...]
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class PartFile:
    """part_file = "part" STRING NEWLINE { statement } ;"""

    title: Token
    statements: tuple[Statement, ...]
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class Header:
    """header = "scene" STRING NEWLINE [ block ] ;  (the block holds the annotations, section 2.7)"""

    title: Token
    annotations: Optional[Block]
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class Statement:
    """statement = tier | let | param | include | bend | model_error | laws | watch | stop | ask | evidence |
    compare | film | shot | caption | still | construct ;"""

    alternative: Union[
        Tier, Let, Param, Include, Bend, ModelError, Laws, Watch, Stop, Ask, Evidence, Compare,
        Film, Shot, Caption, Still, Construct
    ]
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class Tier:
    """tier = "tier" ( INTEGER | LABEL ) NEWLINE ;"""

    label: Token
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class Let:
    """let = "let" NAME "=" expr NEWLINE ;"""

    name: Token
    value: Expr
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class Param:
    """param = "param" NAME "=" expr "in" "[" expr "," expr "]" [ "as" STRING ] NEWLINE ;"""

    name: Token
    value: Expr
    low: Expr
    high: Expr
    label: Optional[Token]
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class Include:
    """include = "include" NAME [ "with" binding { "," binding } ] NEWLINE ;"""

    name: Token
    bindings: tuple[Binding, ...]
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class Binding:
    """binding = NAME "=" expr ;"""

    name: Token
    value: Expr
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class Bend:
    """bend = "bend" ASSUMPTION phrase NEWLINE ;"""

    assumption: Token
    phrase: Phrase
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class ModelError:
    """model_error = "model" 'error' STRING expr "by" STRING "from" STRING NEWLINE ;"""

    label: Token
    value: Expr
    method: Token
    source: Token
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class Laws:
    """laws = "laws" NAME { NAME } NEWLINE ;"""

    names: tuple[Token, ...]
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class Film:
    """film = "film" [ 'fps' INTEGER ] [ 'size' INTEGER 'x' INTEGER ] NEWLINE ;"""

    fps: Optional[Token]
    width: Optional[Token]
    height: Optional[Token]
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class Shot:
    """shot = "shot" 'layout' NAME "from" expr "to" expr 'seconds' NUMBER NEWLINE [ block ] ;

    The block holds the shot's view lines (the `space` layout): `camera`, `frame`, `split` and `table`, each a
    construct line read by simulation/language/lowering/film.py (read_view)."""

    layout: Token
    start: Expr
    end: Expr
    seconds: Token
    comments: tuple[str, ...]
    span: Span = field(compare=False)
    block: Optional["Block"] = None


@dataclass(frozen=True)
class Caption:
    """caption = "caption" "at" expr STRING NEWLINE ;"""

    at: Expr
    text: Token
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class Still:
    """still = "still" "at" expr NEWLINE ;"""

    at: Expr
    comments: tuple[str, ...]
    span: Span = field(compare=False)


# ---- Watches, the stop, questions and evidence (section 2.3) -------------------------------------------------------


@dataclass(frozen=True)
class Watch:
    """watch = "watch" ( NAME watch_rest | STRING reading_tail condition ) NEWLINE ;

    After a NAME the node keeps `rest`; after a STRING it keeps `reading` and `condition`."""

    head: Token
    rest: Optional[WatchRest]
    reading: Optional[ReadingTail]
    condition: Optional[Condition]
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class WatchRest:
    """watch_rest = ":" target reading_tail condition | reading_tail condition ;

    `target` is set only with the colon; the NAME before it is the label."""

    target: Optional[Target]
    reading: ReadingTail
    condition: Condition
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class Target:
    """target = NAME | STRING ;"""

    name: Token
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class ReadingTail:
    """reading_tail = { "." NAME | "[" INTEGER "]" } ;

    Each step is a NAME token (a member) or a NUMBER token with no point (an index), in the order written."""

    steps: tuple[Token, ...]
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class Condition:
    """condition = "reaches" expr | "meets" target [ "on" NAME ] | "max" | "min" ;

    `keyword` is the word that begins the condition; `expr` is set for reaches, `target` and `on` for meets."""

    keyword: Token
    expr: Optional[Expr]
    target: Optional[Target]
    on: Optional[Token]
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class Stop:
    """stop = "stop" ( "at" expr | "when" NAME ) NEWLINE ;"""

    at: Optional[Expr]
    when: Optional[Token]
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class Ask:
    """ask = "ask" ask_body [ "as" STRING ] [ variant ] NEWLINE ;"""

    body: AskBody
    label: Optional[Token]
    variant: Optional[Variant]
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class AskBody:
    """ask_body = NAME ( "=" expr | expr_after_name ) | expr_not_name ;

    A NAME followed by "=" keeps `name` and `assigned`. Otherwise the whole expression is `expression`, and a
    name that begins it is inside that expression."""

    name: Optional[Token]
    assigned: Optional[Expr]
    expression: Optional[Expr]
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class Variant:
    """variant = "with" NAME ( "on" | "off" ) ;"""

    switch: Token
    state: Token
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class Evidence:
    """evidence = "evidence" STRING ":" expr "against" record [ "with" "model" STRING ] NEWLINE ;"""

    theory: Token
    prediction: Expr
    record: Record
    model: Optional[Token]
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class Compare:
    """compare = "compare" expr "with" expr [ "as" STRING ] NEWLINE ;"""

    left: Expr
    right: Expr
    label: Optional[Token]
    comments: tuple[str, ...]
    span: Span = field(compare=False)


# ---- The generic form of the Scene's constructs (section 2.4) ------------------------------------------------------


@dataclass(frozen=True)
class Construct:
    """construct = NAME phrase NEWLINE [ block ] ;"""

    word: Token
    phrase: Phrase
    block: Optional[Block]
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class Block:
    """block = INDENT construct { construct } DEDENT ;

    `comments` are the comments before its first line (attached to the INDENT, L3); `end_comments` are the comments
    at its end, after its last line and before its DEDENT (L3, K7), empty where the block has none."""

    constructs: tuple[Construct, ...]
    comments: tuple[str, ...]
    span: Span = field(compare=False)
    end_comments: tuple[str, ...] = ()


@dataclass(frozen=True)
class Phrase:
    """phrase = { item } ;"""

    items: tuple[Item, ...]
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class Item:
    """item = NAME expr_after_name | expr_not_name | connective | "," | "=" ;

    A word alone (a NAME that continues no expression) keeps `word`; an expression, one that may begin with a name,
    keeps `expression`; a connective, a comma or an equals sign keeps `connective`."""

    word: Optional[Token]
    expression: Optional[Expr]
    connective: Optional[Token]
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class Connective:
    """connective = "on" | "off" | "from" | "to" | "by" | "between" | "and" | "with" | "in" | "over" ;"""

    keyword: Token
    comments: tuple[str, ...]
    span: Span = field(compare=False)


# ---- Expressions, readings and records (section 2.5) ---------------------------------------------------------------


@dataclass(frozen=True)
class Expr:
    """expr = term { ( "+" | "-" ) term } ;

    `rest` holds each operator token with the term after it."""

    first: Term
    rest: tuple[tuple[Token, Term], ...]
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class Term:
    """term = unary { ( "*" | "/" ) unary } ;"""

    first: Unary
    rest: tuple[tuple[Token, Unary], ...]
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class Unary:
    """unary = "-" unary | power ;

    With a minus sign, `minus` is set and `operand` is the unary under it; otherwise `operand` is the power."""

    minus: Optional[Token]
    operand: Union[Unary, Power]
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class Power:
    """power = postfix [ "^" exponent ] ;"""

    base: Postfix
    exponent: Optional[Exponent]
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class Exponent:
    """exponent = [ "-" ] NUMBER | "(" [ "-" ] NUMBER [ "/" NUMBER ] ")" ;"""

    minus: Optional[Token]
    value: Token
    comments: tuple[str, ...]
    span: Span = field(compare=False)
    below: Optional[Token] = None
    grouped: bool = False

    def ratio(self) -> tuple[int, int]:
        """The exponent as the exact fraction p/q in lowest terms, q > 0 (rule 5.3, T-Pow): 1.5 is (3, 2)."""
        exact = Fraction(self.value.text) / Fraction(self.below.text if self.below is not None else 1)
        if self.minus is not None:
            exact = -exact
        return exact.numerator, exact.denominator

    def written(self) -> str:
        """The exponent as written, in its canonical spacing."""
        text = ("-" if self.minus is not None else "") + self.value.text
        if self.below is not None:
            text += "/" + self.below.text
        return f"({text})" if self.grouped else text


@dataclass(frozen=True)
class Postfix:
    """postfix = primary reading_tail [ sample ] ;"""

    primary: Primary
    reading: ReadingTail
    sample: Optional[Sample]
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class Sample:
    """sample = "at" moment | "max" | "min" ;

    `keyword` is the word that begins the sample; `moment` is set for "at"."""

    keyword: Token
    moment: Optional[Moment]
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class Moment:
    """moment = "each" NAME | primary reading_tail ;

    After "each" the node keeps `event`; otherwise `primary` and `reading`."""

    event: Optional[Token]
    primary: Optional[Primary]
    reading: Optional[ReadingTail]
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class ValueNoCause:
    """A value with no cause (K3, K4): a number node with no source text (section 12.5, B22). It holds its three
    binary64 numbers (`lower`, `value`, `upper`), its dimension and its angle exponent (S10: Q(D, k)). The parser
    never makes one; the printer writes its text by K3 and its unit by K4. `span` is None: it has no source text."""

    lower: float
    value: float
    upper: float
    dimension: Dimension
    angle: int
    comments: tuple[str, ...] = ()
    span: Optional[Span] = field(default=None, compare=False)


@dataclass(frozen=True)
class Primary:
    """primary = NUMBER [ unit ] [ uncertainty ] | NAME [ arguments ] | STRING | "(" expr { "," expr } ")" [ unit ]
    | record ;

    Exactly one form's fields are set: `number` with `unit` and `uncertainty`; `name` with `arguments`; `string`;
    `items` (one expression is a grouping, two or more a vector) with `unit`; or `record`. A value with no cause
    (ValueNoCause) is not a form of the grammar: it is set in `value` alone, and the parser never makes one."""

    number: Optional[Token]
    unit: Optional[Unit]
    uncertainty: Optional[Uncertainty]
    name: Optional[Token]
    arguments: Optional[Arguments]
    string: Optional[Token]
    items: tuple[Expr, ...]
    record: Optional[Record]
    comments: tuple[str, ...]
    span: Span = field(compare=False)
    value: Optional[ValueNoCause] = None


@dataclass(frozen=True)
class Component:
    """A component of a vector in the ends form (the ruling of parity cause B): `LOW to HIGH [UNIT]`, which takes the
    place of an expression in a vector's `items` (expressions.group). A grouping of one expression takes no ends form.

    `low` and `high` are the two expressions; a unit written after HIGH is part of `high`, as in a phrase's ends form."""

    low: Expr
    high: Expr
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class Arguments:
    """arguments = "(" [ argument { "," argument } ] ")" ;"""

    items: tuple[Argument, ...]
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class Argument:
    """argument = NAME ( "=" expr | expr_after_name ) | expr_not_name ;

    A NAME followed by "=" keeps `name` and `assigned`; otherwise the whole expression is `expression`."""

    name: Optional[Token]
    assigned: Optional[Expr]
    expression: Optional[Expr]
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class Record:
    """record = "dataset" NAME STRING ;"""

    key: Token
    label: Token
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class Uncertainty:
    """uncertainty = "+-" NUMBER [ unit ] | "(" ( "quoted" | "exactly" | NUMBER "to" NUMBER ) ")" ;

    The "+-" form keeps `plus_minus`, `number` and `unit`; the parenthesis keeps `quoted`, `exactly`, or `low` and
    `high` (K3)."""

    plus_minus: Optional[Token]
    number: Optional[Token]
    unit: Optional[Unit]
    quoted: Optional[Token]
    low: Optional[Token]
    high: Optional[Token]
    comments: tuple[str, ...]
    span: Span = field(compare=False)
    exactly: Optional[Token] = None


# ---- Units (section 2.6) -------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Unit:
    """unit = unit_product [ "/" unit_below ] | ONE "/" unit_below ;

    The first form keeps `product` and, after a slash, `below`; the reciprocal keeps `one` and `below`."""

    product: Optional[UnitProduct]
    one: Optional[Token]
    below: Optional[UnitBelow]
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class UnitProduct:
    """unit_product = unit_power { unit_power } ;"""

    powers: tuple[UnitPower, ...]
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class UnitBelow:
    """unit_below = unit_power | "(" unit_power { unit_power } ")" ;

    A single power keeps `power`; a parenthesised product keeps `group`."""

    power: Optional[UnitPower]
    group: tuple[UnitPower, ...]
    comments: tuple[str, ...]
    span: Span = field(compare=False)


@dataclass(frozen=True)
class UnitPower:
    """unit_power = UNIT [ "^" [ "-" ] INTEGER ] ;"""

    symbol: Token
    exponent: Optional[Exponent]
    comments: tuple[str, ...]
    span: Span = field(compare=False)
