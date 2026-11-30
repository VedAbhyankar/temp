"""Build sprint B10 of docs/project/plans/language_spec.md (section 12.2): the expressions and units of sections 2.5 and
2.6 (the expressions part of tests/test_language_parser.py; the statements part comes with B11).

The check: every expression written in the accepted examples parses to the end of its text; the precedence of G11
(`-2^2` is -4, `(2 m)^-1`); vectors of G12; calls of G13 with named arguments; readings and samples of G14; records;
the uncertainty's forms with `(exactly)`; the unit's slash at LL(3) (place 8 of section 2.10); and E214, E215, E217 and
E218 at their spans.
"""

from __future__ import annotations

import functools
from pathlib import Path

import pytest

from simulation.language_next import syntax as S
from simulation.language_next.expressions import parse_expression, parse_unit
from simulation.language_next.lexer import lex
from simulation.language_next.syntax import TokenKind as K

ROOT = Path(__file__).resolve().parents[1]
ACCEPTED = ROOT / "tests" / "language" / "accepted"


def _lex(program: str):
    result = lex(program, file="t.scene")
    assert result.errors == (), [e.code for e in result.errors]
    return result.tokens


def _rhs(text: str):
    """The tokens of `let v = TEXT` and the index of TEXT's first token."""
    tokens = _lex(f'language 1\nscene "x"\nlet v = {text}\n')
    start = next(i for i, t in enumerate(tokens) if t.kind is K.EQUALS) + 1
    return tokens, start


def _expr(text: str) -> S.Expr:
    tokens, start = _rhs(text)
    parsed = parse_expression(tokens, start, file="t.scene")
    assert parsed.errors == (), [e.code for e in parsed.errors]
    assert parsed.node is not None
    return parsed.node


def _primary(text: str) -> S.Primary:
    """The primary of an expression that is one postfix with no power, sample or operator."""
    return _expr(text).first.first.operand.base.primary


def _program_errors(program: str, line: int, text: str):
    """The errors of the expression on `line` that begins at the first token of `text` there."""
    tokens = _lex(program)
    start = next(i for i, t in enumerate(tokens) if t.span.start_line == line and t.text == text)
    parsed = parse_expression(tokens, start, file="t.scene")
    return parsed


def _span(error):
    p = error.primary
    return (p.line, p.first, p.last)


# ---- every expression of the accepted examples parses to the end of its text -----------------------------

ACCEPTED_EXPRESSIONS = [
    "-9.8 m/s^2",
    "0 m",
    "(0, 0) m",
    "(200, 0) N",
    "(1.496e11, 0) m",
    "(1.4e11, 0) m",
    "3.986004418e14 m^3/s^2 +- 8e5 m^3/s^2",
    "4186 J/(kg K)",
    "0.1 1/s",
    "3 um",
    "45 deg (quoted)",
    "1e300 m",
    "1 deg",
    "3 rad/s",
    "0.3 m",
    "omega * r / 1 rad",
    "(omega * r / 1 rad, 0 m/s)",
    "(3, 4) m",
    "norm(p)",
    'dataset CODATA_2022 "electron mass"',
    "20 m/s * sin(45 deg)",
    "0.9",
    "2 m - 2 m +- 1 mm",
    "1 m / (gap + 1 m)",
    "surface_pull(earth)",
    "Ball.y at each top",
    "2 * (swing[2].time - swing[1].time)",
    "Muon.proper_time at arrival",
    "Ball.x at landing",
    "35 m",
    "1 cm",
    "0 m/s",
    "polar(20 m/s, 45 deg)",
    "2 * height",
    "20 m",
    "0.5 kg",
    "3 s",
    "0.1 s",
    "10 deg",
    "80 deg",
    "(0, 1.1) m",
    "(0, 20) m",
    "2 kg",
    'dataset NEWTON_MOON_TEST "the Moon\'s fall in one second"',
    "Moon.a.x at 0 s",
    "Ball.v.y",
    "Cart",
]


@pytest.mark.parametrize("text", ACCEPTED_EXPRESSIONS)
def test_an_expression_of_the_accepted_examples_parses_to_its_end(text):
    source = "\n".join(p.read_text(encoding="utf-8") for p in sorted(ACCEPTED.glob("*.scene")))
    assert text in source, "the expression is written in an accepted example"
    tokens, start = _rhs(text)
    parsed = parse_expression(tokens, start, file="t.scene")
    assert parsed.errors == (), [e.code for e in parsed.errors]
    assert parsed.node is not None
    assert tokens[parsed.end].kind is K.NEWLINE


SPEC_EXPRESSIONS = [
    "Electron.x.x at 1 us / 1 us",
    "0.17 kg +- 0.5 g",
    "2.02 s (quoted)",
    "0.1 (exactly)",
    "1.5 (1.4 to 1.6)",
    "(3, 4) m",
    "swing[2].time",
    '"Cue ball".v',
    "polar (20 m/s, 45 deg)",
    "Proton.y max",
    "Ball.y at each top",
    "Ball.v at landing",
]


@pytest.mark.parametrize("text", SPEC_EXPRESSIONS)
def test_an_expression_of_section_2_5_parses_to_its_end(text):
    tokens, start = _rhs(text)
    parsed = parse_expression(tokens, start, file="t.scene")
    assert parsed.errors == (), [e.code for e in parsed.errors]
    assert tokens[parsed.end].kind is K.NEWLINE


# ---- precedence (G11) -----------------------------------------------------------------------------------------------


def test_minus_binds_looser_than_the_power_so_minus_two_squared_is_minus_four():
    node = _expr("-2^2")
    unary = node.first.first
    assert unary.minus is not None
    inner = unary.operand
    assert isinstance(inner, S.Unary) and inner.minus is None
    power = inner.operand
    assert isinstance(power, S.Power)
    assert power.base.primary.number.text == "2"
    assert power.exponent.minus is None and power.exponent.value.text == "2"


def test_a_negative_power_of_a_grouped_quantity_is_one_over_the_quantity():
    node = _expr("(2 m)^-1")
    power = node.first.first.operand
    assert isinstance(power, S.Power)
    group = power.base.primary
    assert len(group.items) == 1 and group.unit is None
    inner = group.items[0].first.first.operand.base.primary
    assert inner.number.text == "2" and inner.unit.product.powers[0].symbol.text == "m"
    assert power.exponent.minus is not None and power.exponent.value.text == "1"


def test_multiplication_binds_tighter_than_addition():
    node = _expr("1 + 2 * 3")
    assert len(node.rest) == 1 and node.rest[0][0].kind is K.PLUS
    assert node.rest[0][1].rest[0][0].kind is K.STAR


# ---- vectors (G12) --------------------------------------------------------------------------------------------------


def test_a_vector_takes_its_unit_once_for_every_component():
    primary = _primary("(3, 4) m")
    assert len(primary.items) == 2
    assert primary.unit.product.powers[0].symbol.text == "m"


def test_one_expression_in_parentheses_is_a_grouping_not_a_vector():
    primary = _primary("(3)")
    assert len(primary.items) == 1 and primary.unit is None


# ---- calls (G13) ----------------------------------------------------------------------------------------------------


def test_a_call_takes_its_arguments_whatever_the_space_before_the_parenthesis():
    primary = _primary("polar (20 m/s, 45 deg)")
    assert primary.name.text == "polar"
    args = primary.arguments.items
    assert len(args) == 2
    assert all(a.name is None and a.expression is not None for a in args)


def test_a_named_argument_is_the_name_then_its_expression():
    args = _primary("f(x = 2, 3)").arguments.items
    assert args[0].name.text == "x" and args[0].assigned is not None
    assert args[1].name is None and args[1].expression is not None


# ---- readings and samples (G14) ------------------------------------------------------------------------------------


def test_a_reading_path_takes_names_and_indexes_in_the_order_written():
    postfix = _expr("swing[2].time").first.first.operand.base
    assert [s.kind for s in postfix.reading.steps] == [K.NUMBER, K.NAME]
    assert postfix.reading.steps[1].text == "time"


def test_a_sample_at_a_moment_binds_tighter_than_division():
    node = _expr("Electron.x.x at 1 us / 1 us")
    term = node.first
    assert len(term.rest) == 1 and term.rest[0][0].kind is K.SLASH
    postfix = term.first.operand.base
    assert [s.text for s in postfix.reading.steps] == ["x", "x"]
    assert postfix.sample.keyword.text == "at"
    assert postfix.sample.moment.primary.number.text == "1"
    assert postfix.sample.moment.primary.unit is not None


def test_a_sample_at_each_event_keeps_the_event_name():
    sample = _expr("Ball.y at each top").first.first.operand.base.sample
    assert sample.moment.event.text == "top" and sample.moment.primary is None


def test_a_maximum_over_the_run_is_a_sample_with_no_moment():
    sample = _expr("Proton.y max").first.first.operand.base.sample
    assert sample.keyword.text == "max" and sample.moment is None


# ---- records and uncertainties ------------------------------------------------------------------------------------


def test_a_dataset_record_keeps_its_key_and_its_label():
    record = _primary('dataset NEWTON_MOON_TEST "the Moon\'s fall in one second"').record
    assert record.key.text == "NEWTON_MOON_TEST"
    assert record.label.text == '"the Moon\'s fall in one second"'


def test_a_plus_minus_uncertainty_takes_its_own_unit():
    unc = _primary("0.17 kg +- 0.5 g").uncertainty
    assert unc.plus_minus is not None and unc.number.text == "0.5" and unc.unit is not None


def test_quoted_is_the_half_unit_form():
    unc = _primary("45 deg (quoted)").uncertainty
    assert unc.quoted is not None and unc.exactly is None


def test_exactly_is_the_exact_form():
    unc = _primary("0.1 (exactly)").uncertainty
    assert unc.exactly is not None and unc.quoted is None and unc.low is None


def test_the_ends_form_keeps_its_lower_and_upper_end():
    unc = _primary("1.5 (1.4 to 1.6)").uncertainty
    assert unc.low.text == "1.4" and unc.high.text == "1.6"


# ---- units (L12, G16) -----------------------------------------------------------------------------------------------


def test_a_reciprocal_unit_keeps_its_one_and_its_below():
    unit = _primary("0.1 1/s").unit
    assert unit.one.text == "1" and unit.product is None
    assert unit.below.power.symbol.text == "s"


def test_a_parenthesised_product_below_the_slash_is_a_group():
    unit = _primary("4186 J/(kg K)").unit
    assert unit.product.powers[0].symbol.text == "J"
    assert [p.symbol.text for p in unit.below.group] == ["kg", "K"]


def test_a_unit_power_takes_an_integer_exponent_and_its_minus():
    unit = _primary("3 m^3/s^2").unit
    assert unit.product.powers[0].exponent.value.text == "3"
    assert unit.below.power.exponent.value.text == "2"
    neg = _primary("2 m^-1").unit.product.powers[0].exponent
    assert neg.minus is not None and neg.value.text == "1"


def test_a_slash_before_a_number_is_a_division_and_not_a_unit():
    node = _expr("2 m / 3")
    primary = node.first.first.operand.base.primary
    assert primary.unit.below is None
    assert node.first.rest[0][0].kind is K.SLASH


def test_a_slash_before_a_parenthesised_name_is_a_division():
    node = _expr("1 m / (gap + 1 m)")
    primary = node.first.first.operand.base.primary
    assert primary.unit.below is None and node.first.rest[0][0].kind is K.SLASH


def test_a_slash_before_a_unit_is_the_unit_slash():
    primary = _primary("20 m/s")
    assert primary.unit.product.powers[0].symbol.text == "m"
    assert primary.unit.below.power.symbol.text == "s"


def test_parse_unit_reads_a_unit_at_its_index():
    tokens = _lex('language 1\nscene "x"\nlet v = kg/(m s)\n')
    start = next(i for i, t in enumerate(tokens) if t.text == "kg")
    parsed = parse_unit(tokens, start, file="t.scene")
    assert parsed.errors == ()
    assert parsed.node.product.powers[0].symbol.text == "kg"
    assert len(parsed.node.below.group) == 2


# ---- E214, E215, E217, E218 at their spans ------------------------------------------------------------------------


def test_E214_reads_kg_slash_m_s_as_two_ways_at_the_golden_span():
    parsed = _program_errors('language 1\nscene "Example"\nlet mu = 1 kg/m s\n', 3, "1")
    assert [e.code for e in parsed.errors] == ["E214"]
    error = parsed.errors[0]
    assert _span(error) == (3, 12, 17)
    assert error.message == "kg/m s reads two ways, kg s/m or kg/(m s)."
    assert error.help == (
        "write kg/(m s), or kg s/m; a slash takes the one unit or the parenthesised product after it."
    )


@pytest.mark.parametrize(
    ("line", "first"),
    [("let mu = 1 kg s/m", "1"), ("let mu = 1 kg/(m s)", "1"), ("let c_p = 4186 J/(kg K)", "4186")],
)
def test_E214_is_not_reported_for_a_written_unit_that_reads_one_way(line, first):
    parsed = _program_errors(f'language 1\nscene "Example"\n{line}\n', 3, first)
    assert parsed.errors == ()


def test_E215_marks_the_number_after_a_quantity_at_its_span():
    parsed = _program_errors('language 1\nscene "Example"\nclock register 0.1 s 23\n', 3, "0.1")
    assert [e.code for e in parsed.errors] == ["E215"]
    assert _span(parsed.errors[0]) == (3, 22, 23)


def test_E215_takes_the_reciprocal_unit_of_a_number_after_a_quantity():
    parsed = _program_errors('language 1\nscene "Example"\nlet x = 2 m 1/s\n', 3, "2")
    assert [e.code for e in parsed.errors] == ["E215"]
    assert _span(parsed.errors[0]) == (3, 13, 13)


def test_E217_refuses_a_second_power_at_the_second_caret_through_its_exponent():
    parsed = _program_errors('language 1\nscene "Example"\nlet p = 2^3^2\n', 3, "2")
    assert [e.code for e in parsed.errors] == ["E217"]
    assert _span(parsed.errors[0]) == (3, 12, 13)


def test_E217_refuses_a_name_as_an_exponent_through_the_caret():
    parsed = _program_errors('language 1\nscene "Example"\nlet p = 2^x\n', 3, "2")
    assert [e.code for e in parsed.errors] == ["E217"]
    assert _span(parsed.errors[0]) == (3, 10, 11)


def test_E217_refuses_a_decimal_exponent_through_the_caret():
    parsed = _program_errors('language 1\nscene "Example"\nlet p = 2^1.5\n', 3, "2")
    assert [e.code for e in parsed.errors] == ["E217"]
    assert _span(parsed.errors[0]) == (3, 10, 13)


def test_E218_refuses_a_unit_after_a_name_through_the_unit():
    parsed = _program_errors('language 1\nscene "Example"\nlet x = omega rad/s\n', 3, "omega")
    assert [e.code for e in parsed.errors] == ["E218"]
    assert _span(parsed.errors[0]) == (3, 15, 19)


def test_E218_is_not_reported_for_a_unit_after_a_number():
    parsed = _program_errors('language 1\nscene "Example"\nlet x = 2 m\n', 3, "2")
    assert parsed.errors == ()


# ---- where an expression ends, and where a parse fails --------------------------------------------------------


def test_an_expression_ends_where_a_word_begins():
    tokens = _lex('language 1\nscene "Example"\nclock register 0.1 s places 23\n')
    start = next(i for i, t in enumerate(tokens) if t.text == "0.1")
    parsed = parse_expression(tokens, start, file="t.scene")
    assert parsed.node is not None and parsed.errors == ()
    assert tokens[parsed.end].text == "places"


def test_no_expression_begins_at_a_keyword_and_nothing_is_read():
    tokens = _lex('language 1\nscene "Example"\nlet v = 2\n')
    start = next(i for i, t in enumerate(tokens) if t.text == "let")
    parsed = parse_expression(tokens, start, file="t.scene")
    assert parsed.node is None and parsed.end == start and parsed.failed_at is None


def test_a_missing_operand_fails_at_the_token_where_it_is_missing():
    tokens = _lex('language 1\nscene "Example"\nlet x = 2 +\n')
    start = next(i for i, t in enumerate(tokens) if t.text == "2")
    parsed = parse_expression(tokens, start, file="t.scene")
    assert parsed.node is None
    assert tokens[parsed.failed_at].kind is K.NEWLINE


# ==== The statements (B11): sections 2.2 to 2.4 and 2.7, the thirteen places of 2.10, and E200 to E218 ==================

from simulation.language_next import parser as P  # noqa: E402

GOOD_HEAD = 'language 1\nscene "Example"\n'
CORPUS_ROOTS = (ROOT / "worlds", ROOT / "tests" / "language" / "corpus")


def _run(text: str, path: str = "t.scene"):
    return P.parse_program(text, path)


def _codes(text: str) -> list:
    return [e.code for e in _run(text).errors]


def _only_error(text: str):
    result = _run(text)
    assert len(result.errors) == 1, [(e.code, e.message) for e in result.errors]
    return result.errors[0]


def _statements(text: str):
    result = _run(text)
    assert result.errors == (), [(e.code, e.message) for e in result.errors]
    return [s.alternative for s in result.tree.body.statements]


def _node_primary(expression):
    """The primary of an expression without a sign, a power or a unit around it (section 2.5)."""
    return expression.first.first.operand.base.primary


def _node_postfix(expression):
    return expression.first.first.operand.base


def _at(error):
    return (error.primary.line, error.primary.first, error.primary.last)


# ---- each statement form (sections 2.2 and 2.3) ------------------------------------------------------------------


def test_each_keyword_statement_gives_its_node():
    text = GOOD_HEAD + (
        "tier 5\n"
        "tier 13b\n"
        "let weight = 9.8 m/s^2\n"
        'param elevation = 45 deg in [30 deg, 60 deg] as "angle"\n'
        "sweep n over 1, 2, 3\n"
        "sweep speed over 0 m/s to 2 m/s by 0.5 m/s\n"
        "include Launcher with speed = 20 m/s, angle = 45 deg\n"
        "bend A5.7 with the step\n"
        'model error "the step" 0.01 s by "Euler" from "Hairer"\n'
        "laws Newton Kepler\n"
        "stop at 3 s\n"
        "stop when landing\n"
    )
    kinds = [type(a) for a in _statements(text)]
    assert kinds == [
        S.Tier, S.Tier, S.Let, S.Param, S.Sweep, S.Sweep, S.Include, S.Bend, S.ModelError, S.Laws, S.Stop, S.Stop,
    ]


def test_a_param_keeps_its_value_bounds_and_label():
    param = _statements(GOOD_HEAD + 'param elevation = 45 deg in [30 deg, 60 deg] as "angle"\n')[0]
    assert param.name.text == "elevation" and param.label.text == '"angle"'
    assert _node_primary(param.low).number.text == "30"


def test_a_sweep_keeps_its_list_or_its_range():
    listed = _statements(GOOD_HEAD + "sweep n over 1, 2, 3\n")[0]
    assert listed.end is None and len(listed.rest) == 2
    ranged = _statements(GOOD_HEAD + "sweep speed over 0 m/s to 2 m/s by 0.5 m/s\n")[0]
    assert ranged.rest == () and ranged.end is not None and ranged.step is not None


def test_a_watch_has_its_label_its_reading_and_its_condition():
    labelled = _statements(GOOD_HEAD + "watch landing: Ball.x reaches 0 m\n")[0]
    assert labelled.head.text == "landing"
    assert labelled.rest.target.name.text == "Ball"
    assert labelled.rest.reading.steps[0].text == "x"
    assert labelled.rest.condition.keyword.text == "reaches"
    extreme = _statements(GOOD_HEAD + "watch top: Ball.y max\n")[0]
    assert extreme.rest.condition.keyword.text == "max" and extreme.rest.condition.expr is None


def test_a_watch_of_a_quoted_body_reads_it_by_its_name():
    watch = _statements(GOOD_HEAD + 'watch "Cue ball".v meets Target on x\n')[0]
    assert watch.rest is None and watch.head.text == "Cue ball"
    assert watch.reading.steps[0].text == "v"
    assert watch.condition.keyword.text == "meets" and watch.condition.on.text == "x"


def test_a_stop_an_ask_and_its_variant():
    ask = _statements(GOOD_HEAD + 'ask landing = Ball.v at landing as "speed" with drag on\n')[0]
    assert ask.body.name.text == "landing" and ask.label.text == '"speed"'
    assert ask.variant.switch.text == "drag" and ask.variant.state.text == "on"
    bare = _statements(GOOD_HEAD + "ask Ball.v\n")[0]
    assert bare.body.name is None and bare.body.expression is not None


def test_evidence_compare_and_find_give_their_nodes():
    text = GOOD_HEAD + (
        'evidence "Newton": Moon.a.x at 0 s against dataset NEWTON_MOON "the fall"\n'
        'compare Ball.x with 3 m as "check"\n'
        "find elevation where range = 35 m within 1 cm\n"
    )
    assert [type(a) for a in _statements(text)] == [S.Evidence, S.Compare, S.Find]


# ---- the generic form (section 2.4) and its blocks ---------------------------------------------------------------


def test_a_construct_line_holds_its_word_and_its_phrase_items():
    construct = _statements(GOOD_HEAD + "force push on Cart = (200, 0) N from 0 s to 2 s\n")[0]
    assert construct.word.text == "force"
    items = construct.phrase.items
    assert items[0].word.text == "push"
    assert items[1].connective.text == "on"
    assert items[2].word.text == "Cart"
    assert items[3].connective.text == "="
    assert items[4].expression is not None and items[5].connective.text == "from"


def test_a_block_holds_its_constructs_and_its_comments_at_both_ends():
    text = GOOD_HEAD + (
        "body Ball\n"
        "  # the properties\n"
        "  x 20 m\n"
        "  v 0 m/s  # at rest\n"
        "  # the end of the ball\n"
        "stop at 3 s\n"
    )
    block = _statements(text)[0].block
    assert [c.word.text for c in block.constructs] == ["x", "v"]
    assert block.comments == () and block.constructs[0].comments == ("# the properties",)
    assert block.end_comments == ("# the end of the ball",)
    assert block.constructs[1].comments == ("# at rest",)


def test_a_block_with_no_comment_at_its_end_has_none():
    body = _statements(GOOD_HEAD + "body Ball\n  x 20 m\n")[0]
    assert body.block.end_comments == ()


def test_a_block_node_defaults_its_end_comments_so_old_constructions_work():
    block = S.Block(constructs=(), comments=(), span=S.Span(1, 1, 1, 1))
    assert block.end_comments == ()


def test_a_name_node_holds_its_text_without_quotes():
    let = _statements(GOOD_HEAD + 'let y = "Ball"\n')[0]
    assert _node_primary(let.value).name.text == "Ball"
    body = _statements(GOOD_HEAD + 'body "Cue ball"\n')[0]
    assert _node_primary(body.phrase.items[0].expression).name.text == "Cue ball"


def test_the_header_annotations_are_a_block_of_constructs():
    text = 'language 1\nscene "Ball"\n  view vertical\n  follow Ball\n  show position, velocity\ntier 0\n'
    tree = _run(text).tree
    assert tree.body.header.annotations is not None
    assert [c.word.text for c in tree.body.header.annotations.constructs] == ["view", "follow", "show"]


def test_a_part_file_opens_with_its_title_and_holds_no_header():
    tree = _run('language 1\npart "The Earth"\nparam place = (1.496e11, 0) m in [(1.4e11, 0) m, (1.6e11, 0) m]\n').tree
    assert isinstance(tree.body, S.PartFile) and tree.body.title.text == '"The Earth"'
    assert [type(s.alternative) for s in tree.body.statements] == [S.Param]


def test_a_program_parses_to_a_file_with_its_version_and_comments():
    tree = _run("# the file\nlanguage 1  # the version\n" + GOOD_HEAD[len("language 1\n"):] + "tier 0\n").tree
    assert tree.comments == ("# the file",)
    assert tree.version.number.text == "1" and tree.version.comments == ("# the version",)


# ---- the thirteen places of section 2.10, each decided both ways -------------------------------------------------


def test_place_1_a_keyword_begins_its_statement_and_a_name_a_construct():
    assert [type(a) for a in _statements(GOOD_HEAD + "let x = 1 m\n")] == [S.Let]
    assert [type(a) for a in _statements(GOOD_HEAD + "body x\n")] == [S.Construct]


def test_place_2_a_scene_or_a_part_follows_the_version_line():
    assert isinstance(_run(GOOD_HEAD).tree.body, S.SceneFile)
    assert isinstance(_run('language 1\npart "P"\n').tree.body, S.PartFile)


def test_place_3_a_watch_label_has_its_colon_and_a_reading_has_none():
    label = _statements(GOOD_HEAD + "watch landing: Ball.x reaches 0 m\n")[0]
    assert label.head.text == "landing" and label.rest.target is not None
    reading = _statements(GOOD_HEAD + "watch Ball.x reaches 0 m\n")[0]
    assert reading.head.text == "Ball" and reading.rest.target is None


def test_place_4_an_ask_label_has_its_equals_sign_and_an_expression_has_none():
    assert _statements(GOOD_HEAD + "ask v = Ball.v\n")[0].body.name is not None
    assert _statements(GOOD_HEAD + "ask Ball.v\n")[0].body.name is None


def test_place_5_a_named_argument_has_its_equals_sign_and_a_positional_one_has_none():
    value = _statements(GOOD_HEAD + "let f = polar(speed = 20 m/s, 45 deg)\n")[0].value
    arguments = _node_primary(value).arguments.items
    assert arguments[0].name.text == "speed" and arguments[1].name is None


def test_place_6_a_name_followed_by_a_parenthesis_is_a_call_and_alone_a_name():
    assert _node_primary(_statements(GOOD_HEAD + "let f = polar(1 m)\n")[0].value).arguments is not None
    assert _node_primary(_statements(GOOD_HEAD + "let f = polar\n")[0].value).arguments is None


def test_place_7_a_number_takes_a_unit_or_an_uncertainty_or_ends():
    unit = _node_primary(_statements(GOOD_HEAD + "let x = 1 m\n")[0].value)
    assert unit.unit is not None and unit.uncertainty is None
    unc = _node_primary(_statements(GOOD_HEAD + "let x = 1 m +- 0.1 m\n")[0].value)
    assert unc.uncertainty is not None and unc.uncertainty.plus_minus is not None
    bare = _node_primary(_statements(GOOD_HEAD + "let x = 1\n")[0].value)
    assert bare.unit is None and bare.uncertainty is None


def test_place_8_a_slash_before_a_unit_is_part_of_the_unit_and_before_a_number_a_division():
    unit = _node_primary(_statements(GOOD_HEAD + "let v = 1 m/s\n")[0].value)
    assert unit.unit.below is not None
    division = _statements(GOOD_HEAD + "let q = 1 m / (2)\n")[0].value
    assert len(division.first.rest) == 1 and division.first.rest[0][0].kind is K.SLASH
    assert division.rest == ()


def test_place_9_an_expression_extends_as_far_as_it_can():
    let = _statements(GOOD_HEAD + "let x = 1 m + 2 m * 3\n")[0]
    assert len(let.value.rest) == 1


def test_place_10_in_a_phrase_a_name_is_a_word_or_begins_an_expression():
    word = _statements(GOOD_HEAD + "clock register 0.1 s\n")[0].phrase.items[0]
    assert word.word is not None and word.expression is None
    expr = _statements(GOOD_HEAD + "force Ball.x\n")[0].phrase.items[0]
    assert expr.expression is not None and expr.word is None


def test_place_11_a_sweep_takes_a_list_or_a_range_by_its_next_word():
    assert _statements(GOOD_HEAD + "sweep n over 1, 2\n")[0].end is None
    assert _statements(GOOD_HEAD + "sweep n over 1 to 2 by 1\n")[0].end is not None


def test_place_12_each_or_a_primary_after_at():
    each = _node_postfix(_statements(GOOD_HEAD + "let y = Ball.y at each top\n")[0].value)
    assert each.sample.moment.event.text == "top"
    primary = _node_postfix(_statements(GOOD_HEAD + "let y = Ball.y at 1 s\n")[0].value)
    assert primary.sample.moment.primary is not None


def test_place_13_a_condition_is_one_of_four_forms_and_nothing_else():
    for text, keyword in [("reaches 0 m", "reaches"), ("meets Ground", "meets"), ("max", "max"), ("min", "min")]:
        watch = _statements(GOOD_HEAD + f"watch landing: Ball.x {text}\n")[0]
        assert watch.rest.condition.keyword.text == keyword
    assert _codes(GOOD_HEAD + "watch landing: Ball.x sometimes\n") == ["E200"]


# ---- the errors: E200 to E204, E210, E216, E215 and E218 at their spans -----------------------------------------------


def test_E200_names_the_rule_and_the_token_where_it_fails():
    error = _only_error(GOOD_HEAD + "let = 1 m\n")
    assert error.code == "E200"
    assert error.message.startswith("in let, expected one of") and error.message.endswith("found =.")
    assert _at(error) == (3, 5, 5)


def test_E201_refuses_a_tier_before_the_header_at_the_tier_at():
    error = _only_error('language 1\ntier 0\nscene "Example"\n')
    assert error.code == "E201"
    assert _at(error) == (2, 1, 4)
    assert error.message == 'a scene file opens with its header, scene "title", after the version line; found tier.'
    assert error.help == "move the scene line to line 2"


def test_E202_refuses_a_stop_in_a_part_at_the_stop_at():
    error = _only_error('language 1\npart "The Earth"\nstop at 1 day\n')
    assert error.code == "E202"
    assert _at(error) == (3, 1, 4)
    assert error.help == "remove the stop line from the part"


def test_E203_refuses_a_label_not_followed_by_a_colon_at_the_next_word():
    text = GOOD_HEAD + "body Ball\n  x 20 m\n  a -9.8 m/s^2\nwatch landing Ball.x reaches 0 m\nstop when landing\n"
    error = _only_error(text)
    assert error.code == "E203"
    assert _at(error) == (6, 15, 18)
    assert error.message == "in a watch, a label is followed by a colon; found Ball after the label landing."


def test_E204_refuses_a_value_after_against_at_the_value_at():
    error = _only_error(GOOD_HEAD + 'evidence "Newton": Moon.a.x at 0 s against 0.0027 m/s^2\n')
    assert error.code == "E204"
    assert error.message == "evidence sets a prediction against a dataset record; found a value."
    assert _at(error) == (3, 44, 55)


def test_E210_marks_the_bracket_that_is_not_closed_on_its_line():
    error = _only_error(GOOD_HEAD + "let x = (1 m\n")
    assert error.code == "E210"
    assert _at(error) == (3, 9, 9)


def test_E216_marks_the_second_value_of_two_in_a_row():
    error = _only_error(GOOD_HEAD + 'body Ball 1 m "Cue"\n')
    assert error.code == "E216"
    assert _at(error) == (3, 15, 19)


def test_E216_is_not_reported_when_a_word_or_a_comma_separates_the_values():
    assert _run(GOOD_HEAD + 'body Ball 1 m, "Cue"\n').errors == ()
    assert _run(GOOD_HEAD + 'body Ball 1 m speed "Cue"\n').errors == ()


def test_E215_marks_the_number_after_a_quantity_in_a_phrase():
    error = _only_error(GOOD_HEAD + "clock register 0.1 s 23\n")
    assert error.code == "E215"
    assert _at(error) == (3, 22, 23)


def test_E218_refuses_a_unit_after_a_grouping_of_one_expression_through_the_unit():
    error = _only_error(GOOD_HEAD + "let halfway = (gap) s\n")
    assert error.code == "E218"
    assert _at(error) == (3, 21, 21)
    assert error.message.endswith("follows a grouping.")


def test_E218_is_not_reported_after_a_grouping_of_two_values_or_a_name_times_a_unit():
    assert _run(GOOD_HEAD + "let v = (3, 4) m\n").errors == ()
    assert _run(GOOD_HEAD + "let halfway = gap * 1 s\n").errors == ()


def test_E215_help_names_the_word_the_statement_expects_after_the_value():
    error = _only_error(GOOD_HEAD + "param x = 1 m 2 m in [1 m, 3 m]\n")
    assert error.code == "E215"
    assert error.help == "separate the values with the word in, or write 1 1/s"


def test_a_clean_program_has_no_errors_and_a_tree():
    result = _run(GOOD_HEAD + "tier 0\n")
    assert result.errors == () and result.tree is not None
    assert P.parse(GOOD_HEAD + "tier 0\n").body.statements[0].alternative.label.text == "0"


# ---- the accepted and the corpus programs parse with no error (B11's check) ------------------------------------------


NO_VERSION = (
    "wrong under the spec: the program states no version (L1, G2: `language 1` is its first line), so E101; "
    "the parser is not bent to it. With the line added, the program parses (checked when B11 landed)."
)


def _programs(roots):
    """Every corpus program. A program whose first line is no version line is an expected failure (strict: it turns
    to a failure of the test once its version line is written)."""
    found = []
    for root in roots:
        if root.exists():
            for path in sorted(root.rglob("*.scene")):
                if path.read_text(encoding="utf-8").lstrip().startswith("language"):
                    found.append(path)
                else:
                    found.append(pytest.param(path, marks=pytest.mark.xfail(strict=True, reason=NO_VERSION)))
    return found


def _accepted_params():
    return [
        path
        for path in sorted(ACCEPTED.iterdir())
    ]


@pytest.mark.parametrize("path", _accepted_params(), ids=lambda p: p.name)
def test_every_accepted_program_parses_with_no_error(path):
    result = _run(path.read_text(encoding="utf-8"), path.name)
    assert result.errors == (), [(e.code, e.message) for e in result.errors]


@pytest.mark.parametrize("path", _programs(CORPUS_ROOTS), ids=lambda p: str(p.relative_to(ROOT)))
def test_every_corpus_program_parses_with_no_error(path):
    result = _run(path.read_text(encoding="utf-8"), path.name)
    assert result.errors == (), [(e.code, e.message) for e in result.errors]


# ---- the recovery (E4, E5; build sprint B12) -------------------------------------------------------------------------
#
# C2 is the two-faults program of E401d. Its two faults are type faults (E401, the checker's), so the parser reads
# both lines with no syntax error and the checker reports both. The parser's own two-fault case is C2 with a syntax
# fault on each of its two lines; both are reported once, in order, at their spans.

C2 = 'language 1\nscene "Example"\nbody B\n  mass 2 s\n  x 3 kg\n'
C2_SYNTAX = 'language 1\nscene "Example"\nbody B\n  mass 2 kg )\n  x 3 m )\n'


def _body_constructs(result):
    body = result.tree.body if result.tree is not None else None
    return [] if body is None else [s.alternative for s in body.statements]


def test_C2_parses_with_no_syntax_error_so_the_checker_sees_both_properties():
    result = _run(C2, "c2.scene")
    assert result.errors == ()
    block = _body_constructs(result)[0].block
    assert [c.word.text for c in block.constructs] == ["mass", "x"]


def test_C2_with_a_syntax_fault_on_each_line_gives_both_errors_in_order_at_their_spans():
    result = _run(C2_SYNTAX, "c2.scene")
    assert [(e.code, e.primary.line, e.primary.first, e.primary.last) for e in result.errors] == [
        ("E200", 4, 13, 13),
        ("E200", 5, 9, 9),
    ]


def test_a_broken_property_inside_a_block_skips_its_line_and_keeps_the_block():
    text = 'language 1\nscene "x"\nbody Ball\n  mass 2 kg )\n  x 3 m\n  v 1 m/s\n'
    result = _run(text, "t.scene")
    assert [e.code for e in result.errors] == ["E200"]
    block = _body_constructs(result)[0].block
    assert [c.word.text for c in block.constructs] == ["x", "v"]


def test_a_broken_property_does_not_end_the_block_at_its_dedent_early():
    text = 'language 1\nscene "x"\nbody Ball\n  x 3 m )\n  v 1 m/s\nlet y = 2 m\n'
    result = _run(text, "t.scene")
    assert [e.code for e in result.errors] == ["E200"]
    assert [type(s.alternative).__name__ for s in result.tree.body.statements] == ["Construct", "Let"]
    assert [c.word.text for c in _body_constructs(result)[0].block.constructs] == ["v"]


def test_a_statement_left_out_by_an_error_still_declares_its_name():
    result = _run('language 1\nscene "x"\nlet x 3 m\n', "t.scene")
    assert [e.code for e in result.errors] == ["E200"]
    assert [t.text for t in result.declared] == ["x"]


def test_a_construct_left_out_by_an_error_declares_the_name_it_read():
    result = _run('language 1\nscene "x"\nbody Ball )\n', "t.scene")
    assert [e.code for e in result.errors] == ["E200"]
    assert [t.text for t in result.declared] == ["Ball"]


def test_a_statement_that_fails_before_its_name_declares_nothing():
    result = _run('language 1\nscene "x"\nlet = 3 m\n', "t.scene")
    assert [e.code for e in result.errors] == ["E200"]
    assert result.declared == ()


def test_an_error_inside_an_expression_does_not_stop_the_next_statement():
    result = _run('language 1\nscene "x"\nlet a = 2 m +\nlet b = 2 m\n', "t.scene")
    assert [e.code for e in result.errors] == ["E200"]
    assert [type(s.alternative).__name__ for s in result.tree.body.statements] == ["Let"]
    assert result.tree.body.statements[0].alternative.name.text == "b"


def test_an_unexpected_indent_is_reported_once_and_its_block_is_skipped():
    text = 'language 1\nscene "x"\nlet a = 1 m\n  let b = 2 m\n  let c = 3 m\nlet d = 4 m\n'
    result = _run(text, "t.scene")
    assert [e.code for e in result.errors] == ["E200"]
    assert result.errors[0].primary.line == 4
    assert [s.alternative.name.text for s in result.tree.body.statements] == ["a", "d"]


def test_an_over_indented_line_after_a_broken_property_is_skipped_with_it_and_the_block_keeps_its_end():
    text = 'language 1\nscene "x"\nbody Ball\n  x 3 m )\n      v 1 m/s\n  w 2 m\nlet y = 2 m\n'
    result = _run(text, "t.scene")
    assert [e.code for e in result.errors] == ["E200"]
    assert [type(s.alternative).__name__ for s in result.tree.body.statements] == ["Construct", "Let"]
    assert [c.word.text for c in _body_constructs(result)[0].block.constructs] == ["w"]


def test_every_error_is_reported_once_at_one_span():
    text = 'language 1\nscene "x"\nbody B\n  mass 2 kg )\n  x 3 m ) (\nlet q = (1 m\n'
    result = _run(text, "t.scene")
    spans = [(e.primary.line, e.primary.first, e.primary.last) for e in result.errors]
    assert len(spans) == len(set(spans))


# The fuzz: over the accepted programs, one line cut, one token deleted and one indentation changed, from a fixed seed.
# No input makes the parser raise or loop, and no error is reported twice at one span.

FUZZ_SEED = 20261201
FUZZ_CASES = 300


@functools.lru_cache(maxsize=None)
def _fuzz_mutants():
    import random

    rng = random.Random(FUZZ_SEED)
    sources = [p.read_text(encoding="utf-8") for p in sorted(ACCEPTED.iterdir())]
    mutants = []
    for index in range(FUZZ_CASES):
        text = sources[rng.randrange(len(sources))]
        lines = text.split("\n")
        kind = index % 3
        k = rng.randrange(len(lines))
        if kind == 0:  # one line cut at a random column
            cut = rng.randrange(len(lines[k]) + 1)
            lines[k] = lines[k][:cut]
        elif kind == 1:  # one token deleted from a line
            words = lines[k].split(" ")
            if len(words) > 1:
                del words[rng.randrange(len(words))]
            lines[k] = " ".join(words)
        else:  # one indentation changed by two spaces, or removed
            if lines[k].startswith("  ") and rng.random() < 0.5:
                lines[k] = lines[k][2:]
            else:
                lines[k] = "  " + lines[k]
        mutants.append("\n".join(lines))
    return mutants


@pytest.mark.parametrize("index", range(FUZZ_CASES))
def test_fuzzed_programs_never_raise_and_report_each_error_once(index):
    text = _fuzz_mutants()[index]
    result = _run(text, "fuzz.scene")
    spans = [(e.primary.line, e.primary.first, e.primary.last) for e in result.errors]
    assert len(spans) == len(set(spans)), [(e.code, e.message) for e in result.errors]


def test_a_broken_header_is_reported_once_and_the_statements_after_it_are_read():
    result = _run('language 1\nscene "x" )\nlet a = 1 m\nlet b = (2 m\nlet q = 3 m\n', "t.scene")
    assert [e.code for e in result.errors] == ["E200", "E210"]
    assert [s.alternative.name.text for s in result.tree.body.statements] == ["a", "q"]
