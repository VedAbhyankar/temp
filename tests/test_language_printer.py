"""The canonical printer of the scene language (language_spec.md section 8, K1 to K9; build sprint B22).

The check of B22: the example of K2 printed exactly; the canonical order of K5; the layout of K6; comments kept (K7);
names quoted where reserved (S2); print(parse(print(t))) = print(t) on every accepted program. The parser (B11) has
not landed, so the trees here are built by hand with the builders below, and the round trip waits for it: its test
is skipped with the reason until `simulation.language.parser` imports.
"""

import math
import random
from pathlib import Path

import pytest

from mathematics.core.quantity import Dimension
from simulation.language.checker import evaluate, expressions
from simulation.language.frontend import lexer, numbers, printer
from simulation.language.frontend import syntax as S
from simulation.language.frontend import tables
from simulation.language.frontend.syntax import Span, Token, TokenKind

ROOT = Path(__file__).resolve().parents[1]
ACCEPTED = sorted((ROOT / "tests" / "language" / "accepted").glob("*.scene"))
SPAN = Span(1, 1, 1, 1)
OPS = {"+": TokenKind.PLUS, "-": TokenKind.MINUS, "*": TokenKind.STAR, "/": TokenKind.SLASH}

# The construct table of these tests: step and integrator (phase 2, in this order in the file), body with its four
# properties (phase 3) and force (phase 4). The fixture of B17 gives body phase 1, which I3 does not allow (phase 1
# holds the bends alone); these tests use their own table.
TABLE = """
[[construct]]
word = "axes"
forms = ["axes <axes>"]
slots.axes = { type = "count", required = false, default = "1", assumption = "A1.14" }
block = []
phase = 2
once = true
tier = "0"
assumption = "A1.14"
calls = [ { method = "set_axes", args = { axes = "axes" }, when = "axes" } ]

[[construct]]
word = "step"
forms = ["step <time>"]
slots.time = { type = "quantity s", required = true }
block = []
phase = 2
once = true
tier = "0"
assumption = "none"
calls = [ { method = "set_step_size", args = { time = "time" } } ]

[[construct]]
word = "integrator"
forms = ["integrator <method>"]
slots.method = { type = "word: explicit_euler | velocity_verlet", required = true }
block = []
phase = 2
once = true
tier = "0"
assumption = "none"
calls = [ { method = "set_integrator", args = { method = "method" } } ]

[[construct]]
word = "body"
forms = ["body <name>"]
slots.name = { type = "name body", required = true }
block = ["x", "v", "a", "mass"]
phase = 3
once = false
tier = "0"
assumption = "none"
calls = [ { method = "add_body", args = { name = "name" } } ]
"""

PROPERTY = """
[[construct]]
word = "{word}"
owner = "body"
forms = ["{word} <value>"]
slots.value = {{ type = "{type}", required = true }}
block = []
phase = 3
once = true
tier = "0"
assumption = "none"
calls = [ {{ method = "set_{word}", args = {{ value = "value" }} }} ]
"""

FORCE = """
[[construct]]
word = "force"
forms = ["force <name> on <body> = <vector force>"]
slots.name = { type = "name force", required = true }
block = []
phase = 4
once = false
tier = "0"
assumption = "none"
calls = [ { method = "set_force", args = { name = "name" } } ]
"""


@pytest.fixture
def table(tmp_path):
    text = TABLE + "".join(
        PROPERTY.format(word=word, type=kind)
        for word, kind in (("x", "vector length"), ("v", "vector speed"), ("a", "vector acceleration"),
                           ("mass", "mass"))
    ) + FORCE
    (tmp_path / "tier00.toml").write_text(text, encoding="utf-8")
    return tables.load_constructs(directory=tmp_path)


# ---- builders: the trees of checked programs, by hand --------------------------------------------------------------


def tok(kind, text):
    return Token(kind, text, SPAN)


def node(cls, **fields):
    fields.setdefault("comments", ())
    fields.setdefault("span", SPAN)
    return cls(**fields)


def unit(text):
    """A unit as the grammar gives it: powers above one slash, a single power or a parenthesised group below."""
    head, slash, below = text.partition("/")

    def power(symbol_and_exponent):
        symbol, _, exponent = symbol_and_exponent.partition("^")
        exp = None
        if exponent:
            minus = tok(TokenKind.MINUS, "-") if exponent.startswith("-") else None
            exp = node(S.Exponent, minus=minus, value=tok(TokenKind.NUMBER, exponent.lstrip("-")))
        return node(S.UnitPower, symbol=tok(TokenKind.NAME, symbol), exponent=exp)

    product = None
    one = None
    if head == "1":
        one = tok(TokenKind.NUMBER, "1")
    else:
        product = node(S.UnitProduct, powers=tuple(power(s) for s in head.split()))
    below_node = None
    if slash:
        if below.startswith("("):
            below_node = node(S.UnitBelow, power=None, group=tuple(power(s) for s in below[1:-1].split()))
        else:
            below_node = node(S.UnitBelow, power=power(below), group=())
    return node(S.Unit, product=product, one=one, below=below_node)


def primary(**fields):
    base = dict(number=None, unit=None, uncertainty=None, name=None, arguments=None, string=None, items=(),
                record=None)
    base.update(fields)
    return node(S.Primary, **base)


def num(text, unit_text=None, uncertainty=None):
    return primary(number=tok(TokenKind.NUMBER, text),
                   unit=unit(unit_text) if unit_text else None, uncertainty=uncertainty)


def qty(text):
    """`20 m/s` or `0.5`: a number with its unit."""
    number, _, unit_text = text.partition(" ")
    return num(number, unit_text or None)


def nm(text, args=None):
    return primary(name=tok(TokenKind.NAME, text), arguments=args)


def quoted(text):
    """A STRING token holding the text as written, quotes included."""
    return primary(string=tok(TokenKind.STRING, text))


def group(*exprs, unit_text=None):
    return primary(items=tuple(exprs), unit=unit(unit_text) if unit_text else None)


def member(name):
    return tok(TokenKind.NAME, name)


def index(number):
    return tok(TokenKind.NUMBER, number)


def U(prim, *, reading=(), sample=None, exponent=None, minus=False):
    """A unary: its primary with a reading, a sample, a power and a minus sign."""
    exp = None
    if exponent is not None:
        exp = node(S.Exponent, minus=tok(TokenKind.MINUS, "-") if exponent.startswith("-") else None,
                   value=tok(TokenKind.NUMBER, exponent.lstrip("-")))
    postfix = node(S.Postfix, primary=prim, reading=node(S.ReadingTail, steps=tuple(reading)), sample=sample)
    power = node(S.Power, base=postfix, exponent=exp)
    return node(S.Unary, minus=tok(TokenKind.MINUS, "-") if minus else None, operand=power)


def term(*items):
    """`U * U / U`: unaries with their operators between them."""
    rest = tuple((tok(OPS[op], op), operand) for op, operand in zip(items[1::2], items[2::2]))
    return node(S.Term, first=items[0], rest=rest)


def expr(*items):
    """`T + T - T`: terms with their operators between them."""
    rest = tuple((tok(OPS[op], op), operand) for op, operand in zip(items[1::2], items[2::2]))
    return node(S.Expr, first=items[0], rest=rest)


def X(prim, **kw):
    """A single-term expression of one primary."""
    return expr(term(U(prim, **kw)))


def moment_at(text):
    return node(S.Sample, keyword=tok(TokenKind.KEYWORD, "at"), moment=node(
        S.Moment, event=None, primary=qty(text), reading=node(S.ReadingTail, steps=())), comments=())


def w(text):
    return node(S.Item, word=tok(TokenKind.NAME, text), expression=None, connective=None)


def c(text):
    kind = {"=": TokenKind.EQUALS, ",": TokenKind.COMMA}.get(text, TokenKind.KEYWORD)
    return node(S.Item, word=None, expression=None, connective=tok(kind, text))


def e(expression):
    return node(S.Item, word=None, expression=expression, connective=None)


def construct(word, *items, block=None, comments=()):
    return node(S.Construct, word=tok(TokenKind.NAME, word), phrase=node(S.Phrase, items=tuple(items)),
                block=block, comments=comments)


def block(*constructs, comments=()):
    return node(S.Block, constructs=tuple(constructs), comments=comments)


def stmt(alt, comments=()):
    return node(S.Statement, alternative=alt, comments=comments)


def let(name, value, comments=()):
    return stmt(node(S.Let, name=tok(TokenKind.NAME, name), value=value), comments)


def stop_at(text):
    return stmt(node(S.Stop, at=X(qty(text)), when=None))


def program(statements, *, title="Test", annotations=None, comments=(), header_comments=()):
    header = node(S.Header, title=tok(TokenKind.STRING, f'"{title}"'), annotations=annotations,
                  comments=header_comments)
    scene = node(S.SceneFile, header=header, statements=tuple(statements), comments=())
    return node(S.File, body=scene, comments=comments)


def write(tree, table):
    return printer.write_program(tree, table)


# ---- K2: the example -----------------------------------------------------------------------------------------------


def test_the_example_of_K2_prints_exactly(table):
    # The input is K2's program, with the block's properties written mass before x.
    cart = construct("body", w("Cart"), block=block(
        construct("mass", e(X(qty("20 kg")))),
        construct("x", e(X(qty("0 m")))),
    ))
    push = construct("force", w("push"), c("on"), w("Cart"), c("="), e(X(qty("200 N"))), c("from"),
                     e(X(qty("0 s"))), c("to"), e(X(qty("2 s"))))
    tree = program([stmt(cart), stmt(push), stop_at("3 s")], title="One push")
    expected = (
        ''
        'scene "One push"\n'
        '\n'
        'body Cart\n'
        '  place 0 m\n'
        '  mass 20 kg\n'
        '\n'
        'force push on Cart = 200 N from 0 s to 2 s\n'
        '\n'
        'stop at 3 s\n'
    )
    assert write(tree, table) == expected


def test_the_output_ends_with_one_newline(table):
    text = write(program([stop_at("3 s")]), table)
    assert text.endswith("stop at 3 s\n") and not text.endswith("\n\n")


# ---- K5: the canonical order -----------------------------------------------------------------------------------------


def test_the_statements_stand_in_the_groups_of_K5(table):
    # Written out of order: stop, watch, force, body, step, tier, let. K5 gives tier, let, step, body, force, watch, stop.
    watch = stmt(node(S.Watch, head=tok(TokenKind.NAME, "landing"), rest=node(
        S.WatchRest, target=node(S.Target, name=tok(TokenKind.NAME, "Ball"), comments=()),
        reading=node(S.ReadingTail, steps=(member("x"),)),
        condition=node(S.Condition, keyword=tok(TokenKind.KEYWORD, "reaches"), expr=X(qty("0 m")), target=None,
                        on=None)), reading=None, condition=None))
    force = stmt(construct("force", w("push"), c("on"), w("Ball"), c("="), e(X(qty("2 N")))))
    body = stmt(construct("body", w("Ball"), block=block(construct("x", e(X(qty("20 m")))))))
    step = stmt(construct("step", e(X(qty("0.01 s")))))
    tier = stmt(node(S.Tier, label=tok(TokenKind.NUMBER, "0")))
    tree = program([stop_at("3 s"), watch, force, body, step, tier, let("pull", X(qty("9.8 m/s^2")))], title="Scrambled")
    expected = (
        ''
        'scene "Scrambled"\n'
        '\n'
        'tier 0\n'
        '\n'
        'let pull = 9.8 m/s^2\n'
        '\n'
        'step 0.01 s\n'
        '\n'
        'body Ball\n'
        '  place 20 m\n'
        '\n'
        'force push on Ball = 2 N\n'
        '\n'
        'watch landing: Ball.x reaches 0 m\n'
        '\n'
        'stop at 3 s\n'
    )
    assert write(tree, table) == expected


def test_a_let_moves_after_the_names_it_uses_and_no_further(table):
    # c uses a, so c follows a; b is ready before a and keeps its place in front of it.
    tree = program([
        let("k", X(nm("a"))),
        let("b", X(qty("1 m"))),
        let("a", X(qty("3 m"))),
    ])
    lines = write(tree, table).splitlines()
    assert lines[2:] == ["let b = 1 m", "let a = 3 m", "let k = a"]


def test_settings_of_the_frame_stand_in_the_table_order_not_the_program_order(table):
    # The table lists step before integrator; the program writes integrator first.
    tree = program([
        stmt(construct("integrator", w("velocity_verlet"))),
        stmt(construct("step", e(X(qty("0.01 s"))))),
    ])
    assert write(tree, table).splitlines()[2:] == ["step 0.01 s", "integrator velocity_verlet"]


def test_a_cycle_of_names_is_refused(table):
    tree = program([let("a", X(nm("b"))), let("b", X(nm("a")))])
    with pytest.raises(printer.PrinterError, match="cycle"):
        write(tree, table)


def test_a_construct_the_table_does_not_hold_is_refused(table):
    tree = program([stmt(construct("nothing", w("here")))])
    with pytest.raises(printer.PrinterError, match="no construct"):
        write(tree, table)


def test_a_property_the_block_does_not_list_is_refused(table):
    tree = program([stmt(construct("body", w("Ball"), block=block(construct("colour", e(X(nm("red")))))))])
    with pytest.raises(printer.PrinterError, match="no property"):
        write(tree, table)


# ---- K6: the layout ----------------------------------------------------------------------------------------------


def test_operators_calls_and_powers_lay_out_as_K6_gives(table):
    call = nm("polar", args=node(S.Arguments, items=(
        node(S.Argument, name=None, assigned=None, expression=X(qty("20 m/s"))),
        node(S.Argument, name=None, assigned=None, expression=X(qty("45 deg"))),
    ), comments=()))
    tree = program([
        let("v", expr(term(U(call)), "+", term(U(num("2", None), exponent="2", minus=True), "*", U(nm("dt"))))),
        let("w", X(group(X(qty("2 m"))), exponent="-1")),
        let("r", X(nm("Rod"), reading=(member("end"),))),
        let("p", expr(term(U(nm("a")), "/", U(nm("b"))), "-", term(U(qty("3")))))
    ])
    assert write(tree, table).splitlines()[2:] == [
        "let v = polar(20 m/s, 45 deg) + -2^2 * dt",
        "let w = (2 m)^-1",
        "let r = Rod.end",
        "let p = a / b - 3",
    ]


def test_units_print_as_written_with_degrees_as_deg(table):
    tree = program([
        let("a", X(qty("3 m/s^2"))),
        let("b", X(qty("2 kg/(m s^2)"))),
        let("k", X(qty("0.5 1/s"))),
        let("d", X(qty("3 kg m^-1 s^-2"))),
        let("e", X(qty("45 degrees"))),
        let("f", X(qty("3750 mph"))),
    ])
    assert write(tree, table).splitlines()[2:] == [
        "let a = 3 m/s^2",
        "let b = 2 kg/(m s^2)",
        "let k = 0.5 1/s",
        "let d = 3 kg m^-1 s^-2",
        "let e = 45 deg",
        "let f = 3750 mph",
    ]


def test_uncertainties_print_in_their_three_forms(table):
    tree = program([
        let("u", X(primary(
            number=tok(TokenKind.NUMBER, "0.17"), unit=unit("kg"),
            uncertainty=node(S.Uncertainty, plus_minus=tok(TokenKind.PLUS_MINUS, "+-"),
                             number=tok(TokenKind.NUMBER, "0.5"), unit=unit("g"), quoted=None, low=None,
                             high=None)))),
        let("t", X(primary(number=tok(TokenKind.NUMBER, "2.02"), unit=unit("s"),
                           uncertainty=node(S.Uncertainty, plus_minus=None, number=None, unit=None,
                                            quoted=tok(TokenKind.KEYWORD, "quoted"), low=None, high=None)))),
        let("x", X(primary(number=tok(TokenKind.NUMBER, "1"), unit=unit("m"),
                           uncertainty=node(S.Uncertainty, plus_minus=None, number=None, unit=None, quoted=None,
                                            low=tok(TokenKind.NUMBER, "0.9"), high=tok(TokenKind.NUMBER, "1.1"))))),
    ])
    assert write(tree, table).splitlines()[2:] == [
        "let u = 0.17 kg +- 0.5 g",
        "let t = 2.02 s (quoted)",
        "let x = 1 m (0.9 to 1.1)",
    ]


def test_samples_watches_and_asks_lay_out_as_their_grammar(table):
    ball = [member("y")]
    watch_top = stmt(node(S.Watch, head=tok(TokenKind.NAME, "top"), rest=node(
        S.WatchRest, target=node(S.Target, name=tok(TokenKind.NAME, "Ball"), comments=()),
        reading=node(S.ReadingTail, steps=(member("v"), member("y"))),
        condition=node(S.Condition, keyword=tok(TokenKind.KEYWORD, "reaches"), expr=X(qty("0 m/s")), target=None,
                        on=None)), reading=None, condition=None))
    watch_max = stmt(node(S.Watch, head=tok(TokenKind.NAME, "Ball"), rest=node(
        S.WatchRest, target=None, reading=node(S.ReadingTail, steps=(member("x"),)),
        condition=node(S.Condition, keyword=tok(TokenKind.KEYWORD, "max"), expr=None, target=None, on=None)),
        reading=None, condition=None))
    ask_each = stmt(node(S.Ask, body=node(S.AskBody, name=None, assigned=None, expression=X(
        nm("Ball"), reading=ball, sample=node(S.Sample, keyword=tok(TokenKind.KEYWORD, "at"), moment=node(
            S.Moment, event=tok(TokenKind.NAME, "top"), primary=None, reading=None, comments=()), comments=())),
        comments=()), label=None, variant=None))
    sample_max = stmt(node(S.Ask, body=node(S.AskBody, name=None, assigned=None, expression=X(
        nm("Ball"), reading=(member("x"),), sample=node(S.Sample, keyword=tok(TokenKind.KEYWORD, "max"),
                                                        moment=None, comments=())), comments=()),
        label=None, variant=None))
    tree = program([watch_top, watch_max, ask_each, sample_max])
    assert write(tree, table).splitlines()[2:] == [
        "watch top: Ball.v.y reaches 0 m/s",
        "watch Ball.x max",
        "",
        "ask Ball.y at each top",
        "ask Ball.x max",
    ]


def test_questions_print_with_their_labels_and_variants(table):
    compare = stmt(node(S.Compare, left=X(nm("Ball"), reading=(member("x"),)),
                        right=X(qty("3 m")), label=tok(TokenKind.STRING, '"check"')))
    swing_difference = expr(
        term(U(nm("swing"), reading=(index("2"), member("time")))),
        "-",
        term(U(nm("swing"), reading=(index("1"), member("time")))),
    )
    period = expr(term(U(num("2")), "*", U(group(swing_difference))))
    ask_period = stmt(node(S.Ask, body=node(S.AskBody, name=tok(TokenKind.NAME, "period"), assigned=period,
                                            expression=None, comments=()), label=None,
                           variant=node(S.Variant, switch=tok(TokenKind.NAME, "relativity"),
                                        state=tok(TokenKind.KEYWORD, "off"), comments=())))
    tree = program([compare, ask_period])
    assert write(tree, table).splitlines()[2:] == [
        'compare Ball.x with 3 m as "check"',
        "ask period = 2 * (swing[2].time - swing[1].time) with relativity off",
    ]


# ---- K5 and K6: the header, the annotations and the shows -------------------------------------------------------


def test_the_annotations_stand_in_K5_order_and_show_words_in_SHOWS_order(table):
    annotations = block(
        construct("stacked"),
        construct("show", w("forces"), c(","), w("position")),
        construct("view", w("vertical")),
        construct("follow", w("Ball")),
    )
    tree = program([], title="T", annotations=annotations)
    assert write(tree, table) == 'scene "T"\n  follow Ball\n  view vertical\n  show position, forces\n  stacked\n'


def test_the_show_words_are_the_presets_SHOWS():
    from simulation.presets.preset import SHOWS as PRESET_SHOWS

    # The presets label `time graphs` with a space; the language writes the word time_graphs (section 2.7).
    # The presets' last two shows, the phase portrait and the section, are drawn by the sandbox: the language names
    # the others, in the presets' order.
    named = tuple(word.replace(" ", "_") for word in PRESET_SHOWS)
    assert printer.SHOWS == named[: len(printer.SHOWS)]
    assert named[len(printer.SHOWS) :] == ("phase_portrait", "section", "system")


def test_a_part_file_holds_its_title_and_its_params_with_no_header(table):
    place = node(S.Param, name=tok(TokenKind.NAME, "place"),
                 value=X(group(X(qty("1.496e11")), X(qty("0")), unit_text="m")),
                 low=X(group(X(qty("1.4e11")), X(qty("0")), unit_text="m")),
                 high=X(group(X(qty("1.6e11")), X(qty("0")), unit_text="m")), label=None, comments=())
    part = node(S.PartFile, title=tok(TokenKind.STRING, '"The Earth"'), statements=(stmt(place),), comments=())
    tree = node(S.File, body=part, comments=())
    assert write(tree, table) == (
        ''
        'part "The Earth"\n'
        '\n'
        'param place = (1.496e11, 0) m in [(1.4e11, 0) m, (1.6e11, 0) m]\n'
    )


# ---- K7: comments ----------------------------------------------------------------------------------------------


def test_a_comment_stays_with_its_statement_when_K5_moves_it(table):
    body = stmt(construct("body", w("Ball"), block=block(
        construct("x", e(X(qty("1 m"))), comments=("# where it starts",)),
    )), comments=("# the ball",))
    stop = stmt(node(S.Stop, at=X(qty("3 s")), when=None), comments=("# the end",))
    lines = write(program([stop, body]), table).splitlines()
    # the stop stands after the body's block, and L3 reads a comment before a dedent as that block's end comment, so
    # the stop's own comment is printed there, indented, to read back to the same text (see the tests of L3 below)
    assert lines[2:] == ["# the ball", "body Ball", "  # where it starts", "  place 1 m", "  # the end", "", "stop at 3 s"]


def test_a_comment_before_a_block_stays_before_its_first_construct(table):
    body = stmt(construct("body", w("Ball"), block=block(
        construct("x", e(X(qty("1 m")))),
        construct("mass", e(X(qty("2 kg")))),
        comments=("# the properties",),
    )))
    lines = write(program([body]), table).splitlines()
    assert lines[2:] == ["body Ball", "  # the properties", "  place 1 m", "  mass 2 kg"]


def test_a_file_and_header_comment_stand_before_their_lines(table):
    tree = program([stop_at("3 s")], comments=("# file",), header_comments=("# header",))
    assert write(tree, table).splitlines()[:2] == ["# file", "# header"]


# ---- S2: names quoted where reserved ------------------------------------------------------------------------------


def test_a_bare_name_is_quoted_only_where_a_keyword_unit_or_function_holds_it(table):
    tree = program([
        stmt(construct("body", e(X(nm("A"))))),
        stmt(construct("body", e(X(nm("Ball"))))),
        stmt(construct("body", e(X(nm("at"))))),
        let("x", expr(term(U(nm("m"))), "*", term(U(qty("2"))))),
    ])
    assert write(tree, table).splitlines()[2:] == [
        'let x = "m" * 2',
        "",
        'body "A"',
        "body Ball",
        'body "at"',
    ]


def test_a_quoted_string_keeps_its_quotes_as_a_name_or_a_text(table):
    # A STRING is a quoted name or a text by its slot; the tree gives both one token, so the quotes stay.
    tree = program([
        stmt(construct("body", e(X(quoted('"Ball"'))))),
        stmt(construct("body", e(X(quoted('"Cue ball"'))))),
        let("y", X(quoted('"Ball"'))),
    ])
    assert write(tree, table).splitlines()[2:] == [
        'let y = "Ball"',
        "",
        'body "Ball"',
        'body "Cue ball"',
    ]


def test_a_quoted_name_keeps_its_escapes_and_a_text_stays_as_written(table):
    tree = program([stmt(construct("body", e(X(quoted('"the \\"long\\" plank"')))))],
                   title='the \\"big\\" plank')
    lines = write(tree, table).splitlines()
    assert lines[0] == 'scene "the \\"big\\" plank"'
    assert lines[2] == 'body "the \\"long\\" plank"'


# ---- The round trip, now that the parser (B11) is in ------------------------------------------------------------

from simulation.language.frontend import parser  # noqa: E402

FIXTURE_GAP = (
    "the round trip runs on this module's fixture table, which holds no row for a construct or property the program "
    "uses (K2 to K8 and B17 add them); the parser accepts the program, so the printer's PrinterError is the gap"
)
ROUND_TRIP_GAPS = {
    "G10.scene": FIXTURE_GAP, "G3.scene": FIXTURE_GAP, "L13.scene": FIXTURE_GAP, "L2.scene": FIXTURE_GAP,
    "S14.scene": FIXTURE_GAP, "S15.scene": FIXTURE_GAP, "S18.scene": FIXTURE_GAP, "S30.scene": FIXTURE_GAP,
}


def _round_trip_params():
    params = []
    for path in ACCEPTED:
        if path.name in ROUND_TRIP_GAPS:
            params.append(pytest.param(path, marks=pytest.mark.xfail(strict=True, reason=ROUND_TRIP_GAPS[path.name])))
        else:
            params.append(path)
    return params


@pytest.mark.parametrize("path", _round_trip_params(), ids=lambda p: p.name)
def test_print_of_parse_of_print_is_print_on_every_accepted_program(path, table):
    text = printer.write_program(parser.parse(path.read_text(encoding="utf-8")), table)
    assert printer.write_program(parser.parse(text), table) == text


# ---- K7 and L3: a comment at column 0 after a block is the block's end comment --------------------------------------

MOVED_AFTER_A_BLOCK = """scene "T"

body Ball
  place 1 m
  # waits on the first
# waits on the second
step 0.01 s
# waits on the third
body Pin
  place 2 m
  velocity 0 m/s
# waits on the last
stop at 3 s
"""


def _print_twice(text, table):
    once = printer.write_program(parser.parse(text), table)
    return once, printer.write_program(parser.parse(once), table)


def test_a_comment_at_column_0_after_a_block_prints_as_the_blocks_end_comment_and_the_print_is_stable(table):
    # K5 moves `step` above the bodies, so the comment that stood before `body Pin` now follows the block of
    # `body Ball`; L3 reads a comment before a dedent as that block's end comment, so it prints indented the first time
    once, twice = _print_twice(MOVED_AFTER_A_BLOCK, table)
    assert once == twice
    lines = once.splitlines()
    first = lines.index("body Ball")
    assert lines[first:first + 6] == [
        "body Ball", "  place 1 m", "  # waits on the first", "  # waits on the second", "  # waits on the third",
        "body Pin",
    ]
    assert lines[-3:] == ["  # waits on the last", "", "stop at 3 s"]


def test_comments_after_a_block_stay_in_the_order_they_were_written(table):
    once, _ = _print_twice(MOVED_AFTER_A_BLOCK, table)
    waits = [line.strip() for line in once.splitlines() if line.strip().startswith("# waits")]
    assert waits == ["# waits on the first", "# waits on the second", "# waits on the third", "# waits on the last"]


def test_a_statement_comment_after_the_header_annotations_prints_stable(table):
    text = 'scene "T"\n  show position\n\n# the step\nstep 0.01 s\n'
    once, twice = _print_twice(text, table)
    assert once == twice


def test_the_print_of_every_corpus_program_is_a_fixed_point_of_print_after_parse():
    from simulation.language import pipeline

    seen = {}
    for folder in sorted((ROOT / "worlds").glob("tier*")):
        if folder.is_dir():
            for path in sorted(folder.glob("*.scene")):
                seen[(folder.name, path.name)] = path
    for path in sorted((ROOT / "tests" / "language" / "corpus").rglob("*.scene")):
        seen.setdefault((path.parent.name, path.name), path)
    unstable = []
    for path in (seen[key] for key in sorted(seen)):
        once = pipeline.format_text(path.read_text(encoding="utf-8"), file=str(path))
        if once is not None and pipeline.format_text(once, file=str(path)) != once:
            unstable.append(path.name)
    assert not unstable, unstable


# ---- K3 and K4: a value with no cause (B22b) -------------------------------------------------------------------------


def causeless_let(name, lower, value, upper, dimension=Dimension(), angle=0):
    """`let NAME = V (L to U)`: a value with no cause as the tree holds it (section 12.5, B22)."""
    value_node = node(S.ValueNoCause, lower=lower, value=value, upper=upper, dimension=dimension, angle=angle)
    return let(name, X(primary(value=value_node)))


def _read_expression(text):
    """(lower, value, upper) of a printed number, read by the expression reader (the ends form is an expression)."""
    parsed = expressions.parse_expression(lexer.lex(text, "x.scene").tokens, 0, file="x.scene")
    got = evaluate.expression(parsed.node, file="x.scene", sources={"x.scene": (text,)}, env=None).value
    return got.lower, got.value, got.upper


def value_line(table, lower, value, upper, dimension=Dimension(), angle=0):
    """The printed `let x = ...` line of one value with no cause."""
    return write(program([causeless_let("x", lower, value, upper, dimension, angle)]), table).splitlines()[-1]


def test_K3_the_sum_of_0_1_and_0_2_with_no_cause_prints_its_shortest_ends(table):
    assert value_line(table, 0.29999999999999993, 0.1 + 0.2, 0.3000000000000001) == (
        "let x = 0.30000000000000004 (0.29999999999999993 to 0.3000000000000001)"
    )


def test_K3_a_value_alone_whose_decimal_is_not_exact_prints_exactly(table):
    assert value_line(table, 0.1, 0.1, 0.1) == "let x = 0.1 (exactly)"


def test_K3_a_value_alone_whose_decimal_is_exact_prints_nothing_after(table):
    assert value_line(table, 0.5, 0.5, 0.5) == "let x = 0.5"
    assert value_line(table, 3.0, 3.0, 3.0) == "let x = 3.0"


def test_K3_the_ends_of_a_value_with_a_unit_follow_the_unit(table):
    # The grammar gives NUMBER [unit] [uncertainty]: the unit stands between the number and its ends.
    newton = Dimension(mass=1, length=1, time=-2)
    assert value_line(table, 0.29999999999999993, 0.1 + 0.2, 0.3000000000000001, newton) == (
        "let x = 0.30000000000000004 N (0.29999999999999993 to 0.3000000000000001)"
    )


def test_K4_the_coherent_units_print_as_K4_gives(table):
    assert value_line(table, 2.0, 2.0, 2.0, Dimension(mass=1, length=1, time=-2)) == "let x = 2.0 N"
    assert value_line(table, 0.5, 0.5, 0.5, Dimension(length=1, time=-2)) == "let x = 0.5 m/s^2"
    assert value_line(table, 3.0, 3.0, 3.0, Dimension(mass=1, length=-1, time=-2)) == "let x = 3.0 kg/(m s^2)"
    assert value_line(table, 4.0, 4.0, 4.0, Dimension(length=-1, time=-1)) == "let x = 4.0 1/(m s)"


def test_K4_an_angle_prints_in_rad_and_a_dimensionless_value_has_no_unit(table):
    assert value_line(table, 0.5, 0.5, 0.5, angle=1) == "let x = 0.5 rad"
    assert value_line(table, 0.5, 0.5, 0.5) == "let x = 0.5"


def test_K4_an_angle_with_a_dimension_prints_the_radian_after_the_base_units(table):
    # The radian stands after the SI units in the numerator, as types.py writes it (`m rad/s`).
    assert value_line(table, 0.5, 0.5, 0.5, Dimension(length=1), angle=1) == "let x = 0.5 m rad"


def test_K4_the_units_printed_are_units_of_the_table(table):
    units = tables.load().units
    for name in ("N", "m", "s", "kg", "rad", "A", "K"):
        assert name in units, name


def test_a_value_with_exactly_in_the_tree_prints_exactly(table):
    exactly = node(S.Uncertainty, plus_minus=None, number=None, unit=None, quoted=None, low=None, high=None,
                   exactly=tok(TokenKind.KEYWORD, "exactly"))
    tree = program([let("x", X(primary(number=tok(TokenKind.NUMBER, "0.1"), unit=None, uncertainty=exactly)))])
    assert write(tree, table).splitlines()[-1] == "let x = 0.1 (exactly)"


def test_a_value_with_no_cause_reads_back_to_the_same_three_numbers_bit_for_bit(table):
    # Fixed seed; each value's range is its own value widened by a few binary64 steps either way (K3's property).
    rng = random.Random(22)
    for _ in range(2000):
        magnitude = rng.uniform(1.0, 10.0) * 10.0 ** rng.randint(-300, 300)
        value = math.copysign(magnitude, rng.choice((-1.0, 1.0)))
        lower, upper = value, value
        for _ in range(rng.randint(0, 3)):
            lower = math.nextafter(lower, -math.inf)
        for _ in range(rng.randint(0, 3)):
            upper = math.nextafter(upper, math.inf)
        dimension = rng.choice((Dimension(), Dimension(mass=1, length=1, time=-2), Dimension(length=1, time=-2)))
        angle = rng.choice((0, 0, 1))
        line = value_line(table, lower, value, upper, dimension, angle)
        number = line[len("let x = "):]
        unit = numbers.coherent_unit(dimension, angle=angle)
        if unit:
            number = number.replace(" " + unit, "", 1)  # the unit stands between the number and its ends (K3)
        assert _read_expression(number) == (lower, value, upper), line


def test_a_signed_zero_reads_back_with_its_sign(table):
    line = value_line(table, -0.0, -0.0, -0.0)
    number = line[len("let x = "):]
    assert math.copysign(1.0, evaluate.read_printed(number)[1]) == -1.0


def test_a_written_positive_zero_reads_as_positive_zero():
    for text in ("0.0", "0", "0.0 (exactly)", "0.0 (0.0 to 0.0)"):
        for end in evaluate.read_printed(text):
            assert end == 0.0 and math.copysign(1.0, end) == 1.0, text


def test_a_written_negative_zero_reads_as_negative_zero_at_each_end():
    lower, value, upper = evaluate.read_printed("-0.0 (-0.0 to 0.0)")
    assert math.copysign(1.0, lower) == -1.0
    assert math.copysign(1.0, value) == -1.0
    assert math.copysign(1.0, upper) == 1.0


# ---- K5 and K7 after B26: the owner's slots, and the comments at a block's end --------------------------------------

SLOT_TABLE = """
[[construct]]
word = "body"
forms = ["body <name>"]
slots.name = { type = "name body", required = true }
slots.x = { type = "vector length", required = false }
slots.mass = { type = "mass", required = false }
block = []
phase = 3
once = false
tier = "0"
assumption = "none"
calls = [ { method = "add_body", args = { name = "name" } } ]
"""


@pytest.fixture
def slot_table(tmp_path):
    (tmp_path / "tier00.toml").write_text(SLOT_TABLE, encoding="utf-8")
    return tables.load_constructs(directory=tmp_path)


def test_a_block_property_that_is_a_slot_of_its_owner_takes_the_slots_order(slot_table):
    # The properties x and mass are slots of body (K2, I6): the printer reads them in the slots' order, as check reads them.
    cart = construct("body", w("Cart"), block=block(
        construct("mass", e(X(qty("20 kg")))),
        construct("x", e(X(qty("0 m")))),
    ))
    assert write(program([stmt(cart)]), slot_table).splitlines()[-3:] == [
        "body Cart", "  place 0 m", "  mass 20 kg"]


def test_a_block_property_that_is_neither_a_slot_nor_a_row_is_refused(slot_table):
    cart = construct("body", w("Cart"), block=block(construct("colour", e(X(nm("red"))))))
    with pytest.raises(printer.PrinterError, match="no property"):
        write(program([stmt(cart)]), slot_table)


def test_a_comment_at_the_end_of_a_block_stays_at_the_end_of_that_block(table):
    # K7: a comment before a DEDENT is the block's end comment (L3); the printer writes it after the block's last line.
    cart = construct("body", w("Cart"), block=node(
        S.Block, constructs=(construct("mass", e(X(qty("20 kg")))),), comments=(), end_comments=("# end of Cart",)))
    assert write(program([stmt(cart)]), table).splitlines()[-2:] == ["  mass 20 kg", "  # end of Cart"]
