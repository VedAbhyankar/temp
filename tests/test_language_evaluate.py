"""Build sprint B15b of docs/project/plans/language_spec.md (section 12.2): the expressions (S10 to S19, E405, E406).

Every expression is evaluated once, in one walk, and gets its type and its value: the type by types.py, the value by
mathematics.quantity, mathematics.vector and mathematics.angles. Calls go through the `by` column of the function
table (S17), on the arguments' exact values (Q8). The expressions are read by the lexer and B10's parse_expression,
the production reader of section 2.5; each test's program states its version on line 1 and the expression stands on
line 2 (E101).
"""

from __future__ import annotations

import dataclasses
import math
import functools
from fractions import Fraction

import pytest

from mathematics.core.quantity import Dimension, Quantity
from mathematics.geometry.vector import Vector
from simulation.language.frontend import errors, lexer, syntax, tables
from simulation.language.checker import evaluate, expressions, types

FILE = "scene.scene"
TABLE = tables.load().units
LENGTH = types.QuantityType(Dimension(length=1), 0)
TIME = types.QuantityType(Dimension(time=1), 0)
SPEED = types.QuantityType(Dimension(length=1, time=-1), 0)
NUMBER_TYPE = types.QuantityType(Dimension(), 0)
ANGLE = types.QuantityType(Dimension(), 1)


def expr_nodes(src: str) -> syntax.Expr:
    """The tree of the expression written as src: the lexer's tokens read by B10's parse_expression (section 2.5)."""
    lexed = lexer.lex(src, FILE)
    assert not lexed.errors, lexed.errors
    start = next(i for i, token in enumerate(lexed.tokens) if token.span.start_line == 1)
    parsed = expressions.parse_expression(lexed.tokens, start, file=FILE, trivia=lexed.trivia)
    assert parsed.node is not None and not parsed.errors, parsed
    assert lexed.tokens[parsed.end].kind in (syntax.TokenKind.NEWLINE, syntax.TokenKind.EOF), src
    return parsed.node


def ev(src: str, env=None):
    """The Outcome of the expression written as src, in one walk."""
    sources = {FILE: [src]}
    return evaluate.expression(expr_nodes(src), file=FILE, sources=sources, env=env)


def quantity_of(outcome) -> Quantity:
    assert isinstance(outcome.value, Quantity), outcome
    return outcome.value


def contains(quantity: Quantity, exact: Fraction) -> bool:
    """Whether the exact value lies in the range of the quantity (A0.8): the enclosure holds it."""
    return Fraction(quantity.lower) <= exact <= Fraction(quantity.upper)


def exact_value(outcome, value, dimension=Dimension()) -> None:
    """The range of the outcome is the one point of value: the arithmetic is exact there."""
    q = quantity_of(outcome)
    assert q.lower == q.upper == value
    assert q.dimension == dimension


def single_error(outcome, code: str) -> errors.Error:
    assert outcome.type is types.ERROR, outcome
    assert len(outcome.errors) == 1, outcome.errors
    error = outcome.errors[0]
    assert error.code == code
    return error


# ---- the walk and its types: operators on exact values ---------------------------------------------------------------


def test_addition_and_subtraction_keep_the_type_and_the_exact_value():
    assert ev("2 m + 3 m").type == LENGTH
    exact_value(ev("2 m + 3 m"), 5.0, Dimension(length=1))
    exact_value(ev("5 m - 2 m"), 3.0, Dimension(length=1))


def test_multiplication_multiplies_the_dimensions_and_the_values():
    out = ev("2 m * 3 s")
    assert out.type == types.QuantityType(Dimension(length=1, time=1), 0)
    exact_value(out, 6.0, Dimension(length=1, time=1))


def test_division_divides_the_dimensions_and_the_values():
    out = ev("6 m / 3 s")
    assert out.type == SPEED
    exact_value(out, 2.0, Dimension(length=1, time=-1))


def test_power_with_a_positive_and_a_negative_integer():
    exact_value(ev("(2 m)^2"), 4.0, Dimension(length=2))
    out = ev("(2 m)^-1")
    assert out.type == types.QuantityType(Dimension(length=-1), 0)
    exact_value(out, 0.5, Dimension(length=-1))


def test_precedence_and_the_minus_of_mathematics():
    exact_value(ev("2 + 3 * 4"), 14.0)
    exact_value(ev("-2^2"), -4.0)  # -2^2 is -4 (G11, probe V8)
    exact_value(ev("-(2 m)"), -2.0, Dimension(length=1))


def test_an_angle_is_a_kind_of_its_own_in_the_type():
    out = ev("3 rad/s * 0.3 m / 1 rad")
    assert out.type == SPEED
    q = quantity_of(out)
    assert contains(q, Fraction(9, 10))  # v = omega r, the spec's wheel: 0.9 m/s


# ---- vectors (S13) and the engine's vector operations (S19) -----------------------------------------------------------


def test_a_vector_literal_is_a_vector_of_its_components():
    out = ev("(3, 4) m")
    assert out.type == types.VectorType(2, Dimension(length=1), 0)
    assert isinstance(out.value, Vector)
    assert [c.value for c in out.value] == [3.0, 4.0]
    assert out.value.dimension == Dimension(length=1)  # the unit's dimension reaches every component
    assert all(c.dimension == Dimension(length=1) for c in out.value)


def test_the_spec_wheel_is_accepted_with_its_dimension_and_its_zero_component():
    # S13's example: v = omega r, the radian read as one by the division `/ 1 rad`.
    env = {"omega": ev("3 rad/s"), "r": ev("0.3 m")}
    out = ev("(omega * r / 1 rad, 0 m/s)", env=env)
    assert out.type == types.VectorType(2, Dimension(length=1, time=-1), 0)
    assert out.value.dimension == Dimension(length=1, time=-1)
    assert contains(out.value[0], Fraction(9, 10))
    assert out.value[1].value == 0.0
    assert single_error(ev("(omega * r, 0 m/s)", env=env), "E403").code == "E403"


def test_norm_of_a_vector_is_its_length_and_a_scalar_times_a_vector_stays_a_vector():
    out = ev("norm((3, 4) m)")
    assert out.type == LENGTH
    q = quantity_of(out)
    assert contains(q, Fraction(5)) and q.upper - q.lower < 1e-12
    scaled = ev("3 * (1, 2) m")
    assert scaled.type == types.VectorType(2, Dimension(length=1), 0)
    assert [c.value for c in scaled.value] == [3.0, 6.0]
    divided = ev("(2, 4) m / 2 s")
    assert divided.type == types.VectorType(2, Dimension(length=1, time=-1), 0)
    assert [c.value for c in divided.value] == [1.0, 2.0]


def test_vector_addition_is_axis_by_axis_and_dot_and_cross_give_the_products():
    assert ev("(1, 2) m + (3, 4) m").type == types.VectorType(2, Dimension(length=1), 0)
    out = ev("dot((1, 2) m, (3, 4) m)")
    assert out.type == types.QuantityType(Dimension(length=2), 0)
    exact_value(out, 11.0, Dimension(length=2))
    crossed = ev("cross((1, 0, 0) m, (0, 1, 0) m)")
    assert crossed.type == types.VectorType(3, Dimension(length=2), 0)
    assert [c.value for c in crossed.value] == [0.0, 0.0, 1.0]


def test_a_vector_with_components_of_two_types_is_E403_at_the_vector():
    src = "(3 rad/s * 0.3 m, 0 m/s)"
    error = single_error(ev(src), "E403")
    assert error.primary.first == 1 and error.primary.last == len(src)


def test_a_product_of_two_vectors_is_E404_at_its_operator():
    src = "(3, 4) m * (3, 4) m"
    error = single_error(ev(src), "E404")
    assert error.primary.first == src.index("*") + 1 == error.primary.last


def test_a_sum_of_two_vectors_of_different_n_is_E410():
    src = "(1, 2) m + (1, 2, 3) m"
    error = single_error(ev(src), "E410")
    assert error.primary.first == src.index("+") + 1
    assert error.message == "the vectors have 2 and 3 components"


def test_a_sum_of_two_dimensions_is_E409_at_its_operator():
    src = "1 m + 1 s"
    error = single_error(ev(src), "E409")
    assert error.primary.first == src.index("+") + 1


# ---- functions (S17) on exact values ------------------------------------------------------------------------------------


def test_sqrt_halves_the_exponents_and_is_exact_on_squares():
    out = ev("sqrt(4 m^2)")
    assert out.type == LENGTH
    exact_value(out, 2.0, Dimension(length=1))


def test_the_trigonometric_functions_take_an_angle_and_hold_the_exact_values():
    s = ev("sin(45 deg)")
    assert s.type == NUMBER_TYPE
    assert contains(quantity_of(s), Fraction("0.70710678118654752440084436"))  # sin(pi/4) = sqrt(2)/2
    exact_value(ev("cos(0 rad)"), 1.0)
    exact_value(ev("sin(0 rad)"), 0.0)
    assert ev("tan(45 deg)").type == NUMBER_TYPE


def test_exp_and_log_take_a_number_with_no_unit():
    exact_value(ev("exp(0)"), 1.0)
    exact_value(ev("log(1)"), 0.0)


def test_polar_and_its_named_arguments_give_a_two_axis_vector():
    out = ev("polar(20 m/s, 45 deg)")
    assert out.type == types.VectorType(2, Dimension(length=1, time=-1), 0)
    named = ev("polar(r = 20 m/s, theta = 45 deg)")
    assert named.type == out.type
    assert contains(out.value[0], Fraction("14.14213562373095048801688"))  # 20 cos 45 deg = 10 sqrt(2)
    assert contains(named.value[1], Fraction("14.14213562373095048801688"))
    length = ev("norm(polar(20 m/s, 45 deg))")
    assert contains(quantity_of(length), Fraction(20))


def test_surface_pull_takes_a_planet_and_gives_the_pull_at_its_surface():
    out = ev("surface_pull(earth)")
    assert out.type == types.QuantityType(Dimension(length=1, time=-2), 0)
    assert 9.7 < quantity_of(out).value < 9.9


def test_an_argument_of_the_wrong_type_is_E405_at_the_argument():
    src = "20 m/s * sin(0.785)"
    error = single_error(ev(src), "E405")
    assert error.primary.first == src.index("0.785") + 1
    assert error.primary.last == src.index("0.785") + len("0.785")
    assert error.message == "sin takes an angle, and 0.785 is a number with no unit"


def test_sqrt_of_a_length_is_E405_naming_the_exponents():
    src = "sqrt(2 m)"
    error = single_error(ev(src), "E405")
    assert error.message == "sqrt takes a quantity whose exponents are all even, and 2 m is a length"


def test_a_vector_where_a_planet_is_wanted_is_E405():
    error = single_error(ev("surface_pull(2 m)"), "E405")
    assert error.message == "surface_pull takes a planet, and 2 m is a length"


def test_cross_takes_three_components_and_dot_of_two_counts_must_agree():
    out = ev("cross((1, 2) m, (3, 4) m)")  # each argument has two components: each is refused
    assert [error.code for error in out.errors] == ["E405", "E405"]
    assert out.errors[0].message == (
        "cross takes a vector of 3 components, and (1, 2) m is a vector of 2 components in m"
    )
    error = single_error(ev("dot((1, 2) m, (1, 2, 3) m)"), "E410")
    assert error.primary.first == len("dot((1, 2) m, ") + 1


# ---- E406: the engine's arithmetic refuses an operation ----------------------------------------------------------------


def test_a_division_by_a_range_holding_zero_is_E406_at_the_whole_division():
    gap = ev("2 m - 2 m +- 1 mm")
    accepted = ev("1 m / (gap + 1 m)", env={"gap": gap})  # the gap is 0 m +- 1 mm: the ratio is 1 within 1e-3
    assert accepted.type == NUMBER_TYPE
    assert contains(quantity_of(accepted), Fraction(1))
    src = "1 m / gap"
    error = single_error(ev(src, env={"gap": gap}), "E406")
    assert error.primary.first == 1 and error.primary.last == len(src)
    assert error.message.startswith("the engine's arithmetic refuses this expression: ")
    assert "may be zero" in error.message


def test_a_division_by_exactly_zero_is_E406():
    src = "1 m / (0 m)"
    error = single_error(ev(src), "E406")
    assert error.primary.first == 1 and error.primary.last == len(src)


def test_a_square_root_of_a_range_below_zero_is_E406():
    src = "sqrt(0 m^2 - 4 m^2)"
    error = single_error(ev(src), "E406")
    assert error.primary.first == 1 and error.primary.last == len(src)


# ---- ranges carried through (A0.8, outward rounding) -------------------------------------------------------------------


def test_a_range_is_carried_through_the_operations_with_outward_rounding():
    out = ev("2 m +- 0.1 m")
    q = quantity_of(out)
    assert contains(q, Fraction(19, 10)) and contains(q, Fraction(21, 10))
    tripled = quantity_of(ev("3 * (2 m +- 0.1 m)"))
    assert contains(tripled, Fraction(57, 10)) and contains(tripled, Fraction(63, 10))
    assert tripled.upper - tripled.lower < 0.6 + 1e-12
    summed = quantity_of(ev("0.1 m + 0.2 m"))
    assert contains(summed, Fraction(3, 10))  # 0.1 and 0.2 are not exact in binary64: the range holds 0.3


def test_the_spec_example_of_a_gap_is_accepted_with_its_range():
    gap = ev("2 m - 2 m +- 1 mm")
    q = quantity_of(gap)
    assert contains(q, Fraction(0)) and contains(q, Fraction(1, 1000)) and contains(q, Fraction(-1, 1000))


# ---- one walk, one report (S10: an error absorbs) ------------------------------------------------------------------------


def test_a_fault_in_an_operand_is_reported_once():
    out = ev("(1 m + 1 s) * 2 m")
    assert out.type is types.ERROR
    assert [error.code for error in out.errors] == ["E409"]


def test_two_faults_in_two_operands_are_both_reported():
    out = ev("(1 m + 1 s) + (2 m + 2 s)")
    assert [error.code for error in out.errors] == ["E409", "E409"]


def test_the_error_of_a_fault_is_reported_at_its_own_operator_span():
    src = "(1 m + 1 s) * 2 m"
    error = ev(src).errors[0]
    assert error.primary.first == src.index("+") + 1 == error.primary.last


# ---- what the sprint leaves to other sprints: Undecided -----------------------------------------------------


def test_a_name_not_in_scope_is_undecided_until_name_resolution_is_built():
    with pytest.raises(types.Undecided):
        ev("x + 1 m")


def test_a_reading_is_undecided_because_it_needs_a_run():
    # The reader has no readings: the tree of `2 m` gets a reading tail `.v` by hand (Ball.v needs a run).
    postfix = expr_nodes("2 m").first.first.operand.base
    tail = syntax.ReadingTail(steps=(syntax.Token(kind=syntax.TokenKind.NAME, text="v", span=postfix.span),),
                              comments=(), span=postfix.span)
    read = dataclasses.replace(postfix, reading=tail)
    power = syntax.Power(base=read, exponent=None, comments=(), span=postfix.span)
    unary = syntax.Unary(minus=None, operand=power, comments=(), span=postfix.span)
    term = syntax.Term(first=unary, rest=(), comments=(), span=postfix.span)
    tree = syntax.Expr(first=term, rest=(), comments=(), span=postfix.span)
    with pytest.raises(types.Undecided):
        evaluate.expression(tree, file=FILE, sources={FILE: ["2 m"]})


def test_angle_is_the_engines_angle_between_two_vectors():
    # The function table's `by` for angle is mathematics.trigonometric.angle (Tier 11d, on main since fd2faa97).
    q = quantity_of(ev("angle((1, 0) m, (0, 1) m)"))
    assert q.lower <= math.pi / 2 <= q.upper
    assert q.upper - q.lower < 1e-12


def test_the_exactly_form_is_read_as_a_value_with_no_width():
    out = ev("3 m (exactly)")
    q = quantity_of(out)
    assert q.lower == q.upper == 3.0
    assert out.type == LENGTH


@functools.lru_cache(maxsize=None)
def _functions_table() -> dict:
    return tables.load().functions


def test_every_row_of_the_function_table_has_a_rule_the_walk_can_give_a_type():
    # The table's arguments and the names the walk knows agree: a row the walk lacks would fail here.
    rules = {"polar", "sqrt", "sin", "cos", "tan", "exp", "log", "norm", "dot", "cross", "angle", "surface_pull", "uniform_field_model_error", "turning_model_error", "hull", "riccioli_drag_shift", "pi", "atan2", "value_at_min", "value_at_max"}
    assert set(_functions_table()) == rules
    assert [a.name for a in _functions_table()["dot"].args] == ["u", "w"]


def test_pi_written_bare_is_a_number_whose_range_holds_pi():
    out = ev("pi * 0.25 rad")
    assert not out.errors and out.type == ANGLE
    assert quantity_of(out).lower <= math.pi / 4 <= quantity_of(out).upper
