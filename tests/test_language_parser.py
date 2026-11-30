"""Build sprint B10 of docs/project/plans/language_spec.md (section 12.2): the expressions and units of sections 2.5 and
2.6 (the expressions part of tests/test_language_parser.py; the statements part comes with B11).

The check: every expression written in the accepted examples parses to the end of its text; the precedence of G11
(`-2^2` is -4, `(2 m)^-1`); vectors of G12; calls of G13 with named arguments; readings and samples of G14; records;
the uncertainty's forms with `(exactly)`; the unit's slash at LL(3) (place 8 of section 2.10); and E214, E215, E217 and
E218 at their spans.
"""

from __future__ import annotations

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
