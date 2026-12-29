"""Build sprint B14 of docs/project/plans/language_spec.md (section 12.2): the types of units and quantities (L12, L13,
S10 to S13). `km/h` scales by 5/18 exactly; `deg/s` is Q(s^-1, angle 1) and `1/s` is Q(s^-1, angle 0); `J/(kg K)`;
the operations of S11 and S13, with E403, E404, E409 and E410 decided as values.

The units are written as syntax trees here by unit_node, a helper that builds the nodes of section 2.6 by hand for
the forms this sprint checks: the parser (B10, B11) is not built yet, so the helper is test scaffolding only.
"""

from __future__ import annotations

import re
from fractions import Fraction

import pytest

from mathematics.core.quantity import Dimension
from simulation.language.frontend import errors, syntax, tables
from simulation.language.checker import types, units
from simulation.language.checker.types import ERROR, QuantityType, VectorType, Undecided

TABLE = tables.load().units
SPAN = syntax.Span(1, 1, 1, 1)
ERR_SPAN = errors.Span("rim.scene", 4, 5, 22)


def _token(kind, text):
    return syntax.Token(kind=kind, text=text, span=SPAN)


def _power_node(text):
    """`m`, `deg^2` or `s^-1`: a unit power of section 2.6."""
    name, caret, exponent = text.partition("^")
    if not caret:
        return syntax.UnitPower(symbol=_token(syntax.TokenKind.UNIT, name), exponent=None, comments=(), span=SPAN)
    minus = None
    if exponent.startswith("-"):
        minus = _token(syntax.TokenKind.MINUS, "-")
        exponent = exponent[1:]
    value = _token(syntax.TokenKind.NUMBER, exponent)
    return syntax.UnitPower(
        symbol=_token(syntax.TokenKind.UNIT, name),
        exponent=syntax.Exponent(minus=minus, value=value, comments=(), span=SPAN),
        comments=(),
        span=SPAN,
    )


def _product_node(text):
    powers = tuple(_power_node(word) for word in text.split())
    return syntax.UnitProduct(powers=powers, comments=(), span=SPAN)


def unit_node(text):
    """The syntax.Unit of a written unit: `km/h`, `1/s`, `J/(kg K)`, `deg^2`, `rad/s`."""
    if text.startswith("1/"):
        below = text[2:]
        return syntax.Unit(
            product=None,
            one=_token(syntax.TokenKind.NUMBER, "1"),
            below=_below_node(below),
            comments=(),
            span=SPAN,
        )
    head, slash, below = text.partition("/")
    return syntax.Unit(
        product=_product_node(head),
        one=None,
        below=_below_node(below) if slash else None,
        comments=(),
        span=SPAN,
    )


def _below_node(text):
    if text.startswith("("):
        group = tuple(_power_node(word) for word in text.strip("()").split())
        return syntax.UnitBelow(power=None, group=group, comments=(), span=SPAN)
    return syntax.UnitBelow(power=_power_node(text), group=(), comments=(), span=SPAN)


def unit_type(text):
    return types.unit_type(unit_node(text), TABLE)


def quantity(text):
    return unit_type(text)[0]


def dim(**exponents):
    return Dimension(**exponents)


# ---- the units: L12 and L13 -------------------------------------------------------------------------------------


def test_km_per_h_scales_by_five_eighteenths_exactly():
    qtype, scale = unit_type("km/h")
    assert qtype == QuantityType(dim(length=1, time=-1), 0)
    assert scale.exact == Fraction(5, 18)
    assert isinstance(scale.exact, Fraction)
    assert scale.named == ()


def test_deg_per_s_is_an_angular_speed_with_angle_one():
    qtype, scale = unit_type("deg/s")
    assert qtype == QuantityType(dim(time=-1), 1)
    assert qtype.text() == "rad/s"
    assert scale.exact == 1
    assert scale.named == (("deg", 1),)


def test_one_per_s_is_a_rate_with_angle_zero():
    qtype, scale = unit_type("1/s")
    assert qtype == QuantityType(dim(time=-1), 0)
    assert qtype.text() == "1/s"
    assert scale.exact == 1 and scale.named == ()


def test_deg_per_s_and_one_per_s_are_different_types():
    assert quantity("deg/s") != quantity("1/s")


def test_joule_per_kilogram_kelvin():
    qtype, scale = unit_type("J/(kg K)")
    assert qtype == QuantityType(dim(length=2, time=-2, temperature=-1), 0)
    assert qtype.text() == "m^2/(s^2 K)"
    assert scale.exact == 1 and scale.named == ()


def test_ev_scale_is_the_exact_fraction_of_the_table():
    _, scale = unit_type("eV")
    assert scale.exact == Fraction(1602176634, 10**28)


def test_dalton_enters_as_a_named_factor_not_a_float():
    qtype, scale = unit_type("Da")
    assert qtype == QuantityType(dim(mass=1), 0)
    assert scale.exact == 1
    assert scale.named == (("Da", 1),)


def test_degree_squared_has_angle_two_and_the_named_factor_squared():
    qtype, scale = unit_type("deg^2")
    assert qtype == QuantityType(Dimension(), 2)
    assert scale.named == (("deg", 2),)


def test_radian_is_a_kind_of_its_own():
    assert quantity("rad") == QuantityType(Dimension(), 1)
    assert quantity("rad") != QuantityType(Dimension(), 0)
    assert quantity("rad").text() == "rad"


def test_a_unit_over_itself_cancels_to_the_dimensionless_type():
    qtype, scale = unit_type("m/m")
    assert qtype == QuantityType(Dimension(), 0)
    assert qtype.text() == "1"
    assert scale.exact == 1 and scale.named == ()


def test_mph_scale_is_the_exact_fraction_from_the_table():
    _, scale = unit_type("mph")
    assert scale.exact == Fraction(1397, 3125)


def test_every_exact_row_of_version_one_has_a_fraction_scale():
    for row in TABLE.values():
        if row.kind == "exact":
            assert isinstance(row.scale, Fraction), row.name


def test_scale_powers_and_products_stay_exact():
    km = units.scale_of(TABLE["km"])
    assert (km ** -2).exact == Fraction(1, 10**6)
    assert (km * km).exact == 10**6


def test_rows_read_their_dimension_in_mass_length_time_current_temperature_order():
    assert units.dimension_of(TABLE["V"]) == Dimension(length=2, time=-3, mass=1, current=-1)
    assert units.dimension_of(TABLE["K"]) == Dimension(temperature=1)


def test_a_unit_outside_the_table_is_refused():
    with pytest.raises(KeyError):
        unit_type("furlong")


def test_the_text_of_a_type_puts_the_radian_after_the_base_units():
    assert quantity("m rad/s").text() == "m rad/s"


# ---- the operations of S11 ---------------------------------------------------------------------------------------


def test_adding_two_quantities_of_one_type_gives_that_type():
    m = quantity("m")
    assert types.add(m, m, span=ERR_SPAN) == m


def test_adding_metres_and_seconds_is_e409_with_both_units_named():
    error = types.add(quantity("m"), quantity("s"), span=ERR_SPAN)
    assert isinstance(error, errors.Error)
    assert error.code == "E409"
    assert error.message == "the two sides differ in type: m and s"
    assert error.help == "one type for both; / 1 rad where an angle is read as a number"
    assert error.primary == ERR_SPAN
    assert error.phase == "types"


def test_a_sum_that_differs_in_angle_alone_is_e409():
    assert types.add(quantity("rad"), QuantityType(Dimension(), 0), span=ERR_SPAN).code == "E409"


def test_a_product_adds_dimensions_and_angles():
    product = types.multiply(quantity("deg/s"), quantity("m"), span=ERR_SPAN)
    assert product == QuantityType(dim(length=1, time=-1), 1)
    assert product.text() == "m rad/s"


def test_a_quotient_subtracts_angles_and_dimensions():
    quotient = types.divide(quantity("m"), quantity("s"), span=ERR_SPAN)
    assert quotient == QuantityType(dim(length=1, time=-1), 0)


def test_a_power_multiplies_the_dimension_and_the_angle():
    assert types.power(quantity("m"), 2, span=ERR_SPAN) == QuantityType(dim(length=2), 0)
    assert types.power(quantity("rad/s"), -1, span=ERR_SPAN) == QuantityType(dim(time=1), -1)


def test_negation_keeps_the_type():
    assert types.negate(quantity("m")) == quantity("m")


def test_the_error_type_absorbs_every_operation_with_no_report():
    m = quantity("m")
    assert types.add(ERROR, m, span=ERR_SPAN) is ERROR
    assert types.multiply(m, ERROR, span=ERR_SPAN) is ERROR
    assert types.divide(ERROR, m, span=ERR_SPAN) is ERROR
    assert types.power(ERROR, 2, span=ERR_SPAN) is ERROR
    assert types.negate(ERROR) is ERROR


# ---- the operations of S13 -------------------------------------------------------------------------------------


def test_a_vector_literal_with_one_unit_has_that_unit_for_every_component():
    m = quantity("m")
    assert types.vector([m, m], span=ERR_SPAN) == VectorType(2, dim(length=1), 0)


def test_the_rim_example_accepted_when_the_radian_is_divided_out():
    omega = quantity("rad/s")
    r = quantity("m")
    speed = types.divide(types.multiply(omega, r, span=ERR_SPAN), quantity("rad"), span=ERR_SPAN)
    assert speed == QuantityType(dim(length=1, time=-1), 0)
    v = types.vector([speed, quantity("m/s")], span=ERR_SPAN)
    assert v == VectorType(2, dim(length=1, time=-1), 0)


def test_the_rim_example_refused_is_e403_with_the_table_message():
    omega_r = types.multiply(quantity("rad/s"), quantity("m"), span=ERR_SPAN)
    error = types.vector([omega_r, quantity("m/s")], span=ERR_SPAN)
    assert isinstance(error, errors.Error)
    assert error.code == "E403"
    assert error.message == "the components of this vector differ in type"
    assert error.help == "one type for every component; / 1 rad where an angle is read as a number"
    assert error.primary == ERR_SPAN


def test_a_vector_times_a_vector_is_e404():
    p = VectorType(2, dim(length=1), 0)
    error = types.multiply(p, p, span=ERR_SPAN)
    assert isinstance(error, errors.Error)
    assert error.code == "E404"
    assert error.message == "this product of vectors has no single meaning."
    assert error.help == "write the dot product, the cross product or the norm instead."


def test_a_quantity_over_a_vector_is_e404():
    p = VectorType(2, dim(length=1), 0)
    assert types.divide(quantity("s"), p, span=ERR_SPAN).code == "E404"


def test_a_vector_over_a_vector_is_e404():
    p = VectorType(2, dim(length=1), 0)
    assert types.divide(p, p, span=ERR_SPAN).code == "E404"


def test_a_vector_power_is_e404():
    p = VectorType(2, dim(length=1), 0)
    assert types.power(p, 2, span=ERR_SPAN).code == "E404"


def test_a_quantity_times_a_vector_is_a_vector_and_so_is_the_reverse():
    p = VectorType(2, dim(length=1), 0)
    s = quantity("s")
    assert types.multiply(s, p, span=ERR_SPAN) == VectorType(2, dim(length=1, time=1), 0)
    assert types.multiply(p, s, span=ERR_SPAN) == VectorType(2, dim(length=1, time=1), 0)


def test_a_vector_over_a_quantity_subtracts_its_angle_and_dimension():
    v = VectorType(3, dim(length=1), 0)
    assert types.divide(v, quantity("s"), span=ERR_SPAN) == VectorType(3, dim(length=1, time=-1), 0)


def test_a_sum_of_vectors_of_different_n_is_e410_with_both_counts():
    error = types.add(VectorType(2, dim(length=1), 0), VectorType(3, dim(length=1), 0), span=ERR_SPAN)
    assert isinstance(error, errors.Error)
    assert error.code == "E410"
    assert error.message == "the vectors have 2 and 3 components"
    assert error.help == "vectors of the scene's axes"


def test_a_sum_of_vectors_of_one_type_gives_that_type():
    v = VectorType(2, dim(length=1), 0)
    assert types.add(v, v, span=ERR_SPAN) == v


def test_a_vector_literal_with_an_error_component_is_error():
    assert types.vector([ERROR, quantity("m")], span=ERR_SPAN) is ERROR


def test_a_vector_literal_needs_two_components():
    with pytest.raises(ValueError):
        types.vector([quantity("m")], span=ERR_SPAN)


# ---- the table's messages that the codes bind ----------------------------------------------------------------


def test_the_e409_and_e410_messages_are_the_table_templates():
    assert errors.CODES["E409"]["message"] == "the two sides differ in type: U and U'"
    assert errors.CODES["E410"]["message"] == "the vectors have N and N' components"


def test_every_refused_record_names_a_code_of_the_table():
    refused = [
        types.add(quantity("m"), quantity("s"), span=ERR_SPAN),
        types.add(VectorType(2, dim(length=1), 0), VectorType(3, dim(length=1), 0), span=ERR_SPAN),
        types.multiply(VectorType(2, dim(length=1), 0), VectorType(2, dim(length=1), 0), span=ERR_SPAN),
        types.vector([quantity("m/s"), quantity("m")], span=ERR_SPAN),
    ]
    assert [e.code for e in refused] == ["E409", "E410", "E404", "E403"]
    for error in refused:
        assert error.code in errors.CODES
        assert error.phase == "types"


def test_the_undecided_cases_name_their_lines():
    assert types.add(quantity("m"), VectorType(2, dim(length=1), 0), span=ERR_SPAN).code == "E409"
    speed = VectorType(2, dim(length=1, time=-1), 0)
    assert types.add(VectorType(2, dim(length=1), 0), speed, span=ERR_SPAN).code == "E409"
    with pytest.raises(Undecided):
        types.vector([quantity("m"), 3], span=ERR_SPAN)
