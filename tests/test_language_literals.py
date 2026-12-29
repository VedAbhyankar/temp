"""Build sprint B15a of docs/project/plans/language_spec.md (section 12.2): the literals (L13, L14, L15, K3, S19).

The scale of a written unit is applied once to the number's text: a power of ten shifts the decimal point with no
rounding, another rational multiplies by the engine's arithmetic (10 km/h is (10 x 5) / 18, the check of probe V15
with radius 4.44e-16 m/s), an enclosure such as deg multiplies by its proven factor (45 deg (quoted) has radius
0.008726646259971648 rad, L15). `+-` and `(quoted)` widen the value's range outward in the written unit. The ends
form `V (L to U)` and `V (exactly)` are read as K3 gives them, and the printer's output reads back to the same three
numbers. E107 is on the scaled value, E402 on the radius's type, E424 on the ends.

The syntax trees are built by literal_nodes, a helper of this file that lays out the literal of one line by hand:
the parser (B10, B11) is not built yet. The grammar's `(exactly)` has no field in syntax.Uncertainty (B5), so its
reading is tested on the value directly (exactly_literal); see the report of the sprint.
"""

from __future__ import annotations

import math
import random
import re
import sys
from fractions import Fraction

import pytest

from mathematics.core.quantity import Dimension, Quantity
from simulation.language.frontend import errors, numbers, syntax, tables
from simulation.language.checker import evaluate, types

FILE = "scene.scene"
LINE = 3
TABLE = tables.load().units
MAX = sys.float_info.max
LEAST = 2.0**-1074

_TOKEN = re.compile(r"[0-9.]+(?:[eE][+-]?[0-9]+)?|\+-|[A-Za-z_][A-Za-z0-9_]*|\^|/|\(|\)")
_WORDS = ("quoted", "to", "exactly")


def _span(first, last):
    return syntax.Span(LINE, first, LINE, last)


def _token(kind, text, first):
    return syntax.Token(kind=kind, text=text, span=_span(first, first + len(text) - 1))


def literal_nodes(src, col=11):
    """The number, unit and uncertainty of a literal written as src (`45 deg (quoted)`, `2 m +- 1 mm`,
    `0.5 m (0.1 to 0.2)`), placed from column col of line LINE. Only the forms this sprint checks are read."""
    found = [(m.group(0), m.start()) for m in _TOKEN.finditer(src)]
    i = 0

    def first_col(k):
        return col + found[k][1]

    def end_col(k):
        return col + found[k][1] + len(found[k][0]) - 1

    number_text, _ = found[0]
    number = _token(syntax.TokenKind.NUMBER, number_text, first_col(0))
    i = 1

    def read_unit(i):
        """A unit of the words after i, and the index after it. Returns (None, i) when none stands."""
        if i >= len(found) or found[i][0] in ("+-", "(", ")") or found[i][0] in _WORDS:
            return None, i
        start = i
        above, below = [], []
        target = above
        while i < len(found) and found[i][0] not in ("+-", "(", ")") and found[i][0] not in _WORDS:
            text = found[i][0]
            if text == "/":
                target = below
                i += 1
                continue
            if text == "^":
                exponent_text = found[i + 1][0]
                minus = None
                exponent = syntax.Exponent(
                    minus=minus,
                    value=_token(syntax.TokenKind.NUMBER, exponent_text, first_col(i + 1)),
                    comments=(),
                    span=_span(first_col(i + 1), end_col(i + 1)),
                )
                target[-1] = (target[-1][0], exponent, target[-1][2], target[-1][3])
                i += 2
                continue
            symbol = _token(syntax.TokenKind.UNIT, text, first_col(i))
            target.append((text, None, symbol, first_col(i)))
            i += 1
        last = end_col(i - 1)

        def power(entry):
            _, exponent, symbol, first = entry
            return syntax.UnitPower(
                symbol=symbol,
                exponent=exponent,
                comments=(),
                span=_span(first, end_col(i - 1) if exponent is None else exponent.span.end_col),
            )

        product = None
        if above:
            product = syntax.UnitProduct(
                powers=tuple(power(e) for e in above),
                comments=(),
                span=_span(above[0][3], above[-1][3]),
            )
        below_node = None
        if below:
            if len(below) == 1:
                below_node = syntax.UnitBelow(power=power(below[0]), group=(), comments=(), span=_span(below[0][3], last))
            else:
                raise ValueError("this helper reads one power below a slash")
        unit = syntax.Unit(product=product, one=None, below=below_node, comments=(), span=_span(first_col(start), last))
        return unit, i

    unit, i = read_unit(i)
    uncertainty = None
    if i < len(found) and found[i][0] == "+-":
        plus = _token(syntax.TokenKind.PLUS_MINUS, "+-", first_col(i))
        radius = _token(syntax.TokenKind.NUMBER, found[i + 1][0], first_col(i + 1))
        radius_unit, j = read_unit(i + 2)
        last = end_col(j - 1)
        uncertainty = syntax.Uncertainty(
            plus_minus=plus, number=radius, unit=radius_unit, quoted=None, low=None, high=None,
            comments=(), span=_span(first_col(i), last),
        )
    elif i < len(found) and found[i][0] == "(":
        close = found[-1]
        if found[i + 1][0] == "quoted":
            quoted = _token(syntax.TokenKind.KEYWORD, "quoted", first_col(i + 1))
            uncertainty = syntax.Uncertainty(
                plus_minus=None, number=None, unit=None, quoted=quoted, low=None, high=None,
                comments=(), span=_span(first_col(i), end_col(i + 2)),
            )
        else:
            low = _token(syntax.TokenKind.NUMBER, found[i + 1][0], first_col(i + 1))
            high = _token(syntax.TokenKind.NUMBER, found[i + 3][0], first_col(i + 3))
            uncertainty = syntax.Uncertainty(
                plus_minus=None, number=None, unit=None, quoted=None, low=low, high=high,
                comments=(), span=_span(first_col(i), end_col(i + 4)),
            )
        assert close[0] == ")"
    return number, unit, uncertainty


def _si(text, col=11):
    """The SI quantity of a written literal, or the error record it gets."""
    number, unit, uncertainty = literal_nodes(text, col)
    return evaluate.literal(number, unit, uncertainty, file=FILE, table=TABLE)


def _value(text):
    result = _si(text)
    assert isinstance(result, evaluate.Literal), result
    return result


def _error(text, col=11):
    result = _si(text, col)
    assert isinstance(result, errors.Error), result
    return result


# ---- L13: the scale of a written unit ----------------------------------------------------------------------------

def test_omega_of_the_accepted_wheel_is_its_rate_in_radians_per_second():
    # L13's accepted example: omega 90 deg/s is 1.5707963267948966 rad/s with its range.
    lit = _value("90 deg/s")
    assert lit.quantity.value == 1.5707963267948966
    assert lit.quantity.lower < lit.quantity.value < lit.quantity.upper
    assert lit.type == types.QuantityType(Dimension(time=-1), 1)


def test_one_degree_per_second_is_pi_over_180_radians_per_second():
    # L13: 1 deg/s is pi/180 rad/s, an angular speed (the fix of F3).
    lit = _value("1 deg/s")
    assert lit.quantity.lower <= math.pi / 180 <= lit.quantity.upper
    assert lit.type == types.QuantityType(Dimension(time=-1), 1)


def test_one_square_degree_is_pi_over_180_squared_radians_squared():
    # L13: 1 deg^2 is (pi/180)^2 rad^2, an angle squared (probe V6).
    lit = _value("1 deg^2")
    assert lit.quantity.lower <= (math.pi / 180) ** 2 <= lit.quantity.upper
    assert lit.type == types.QuantityType(Dimension(), 2)


def test_ten_kilometres_per_hour_is_the_engines_five_eighteenths_with_its_rounding():
    # L13 and probe V15: 10 km/h is 2.7777777777777777 m/s with radius 4.4 x 10^-16 m/s (one step of binary64).
    lit = _value("10 km/h")
    assert lit.quantity.value == 2.7777777777777777
    assert lit.quantity.radius == pytest.approx(4.44e-16, rel=0.01)
    assert lit.type == types.QuantityType(Dimension(length=1, time=-1), 0)


def test_a_power_of_ten_shifts_the_decimal_point_and_adds_no_rounding():
    # L13: 2.5 km is 2500 m exactly; the shifted decimal has no radius of its own.
    lit = _value("2.5 km")
    assert lit.quantity.value == 2500.0
    assert lit.quantity.radius == 0.0
    lit = _value("5 ms")
    assert lit.quantity.lower <= 0.005 <= lit.quantity.upper


def test_a_scale_of_zero_is_zero_in_every_unit():
    lit = _value("0 deg")
    assert lit.quantity.value == 0.0 and lit.quantity.lower == 0.0 and lit.quantity.upper == 0.0


# ---- L14: binary64's range (E107) ---------------------------------------------------------------------------------

def test_a_value_within_binary64_is_accepted():
    # L14's accepted example: let far = 1e300 m.
    lit = _value("1e300 m")
    assert lit.quantity.value == 1e300


def test_1e400_metres_is_beyond_binary64_and_refused_with_its_span():
    # The golden E107 example: far.scene:3:11-17.
    error = _error("1e400 m")
    assert error.code == "E107"
    assert (error.primary.line, error.primary.first, error.primary.last) == (3, 11, 17)
    assert "1e400 m" in error.message


def test_a_scaled_value_beyond_binary64_is_refused_on_the_scaled_value():
    # E107 is on the scaled value: 1e306 km is 1e309 m.
    assert _value("1e305 km").quantity.value == 1e308
    assert _error("1e306 km").code == "E107"


def test_a_nonzero_value_below_the_least_subnormal_is_refused():
    assert _error("1e-400 m").code == "E107"
    assert _value("0e-400 m").quantity.value == 0.0


# ---- L15: the uncertainty ------------------------------------------------------------------------------------------

def test_45_degrees_quoted_has_radius_half_a_degree_in_radians():
    # L15's accepted example: let swing = 45 deg (quoted) has radius 0.5 deg = 0.008726646259971648 rad.
    lit = _value("45 deg (quoted)")
    assert lit.radius.value == 0.008726646259971648
    assert lit.quantity.value == 0.7853981633974483
    assert lit.quantity.lower < lit.quantity.value < lit.quantity.upper


def test_a_quoted_figure_has_half_a_unit_in_its_last_place():
    # 2.02 s (quoted): the last place is 10^-2 s, so the radius is 0.005 s.
    lit = _value("2.02 s (quoted)")
    assert lit.radius.value == 0.005
    assert lit.quantity.lower <= 2.015 and lit.quantity.upper >= 2.025


def test_plus_minus_takes_the_value_unit_where_the_radius_states_none():
    # S19's accepted example: 2 m - 2 m +- 1 mm. The radius 1 mm is in the unit of the value where it has none.
    lit = _value("2 m +- 1 mm")
    assert lit.quantity.lower < 2.0 < lit.quantity.upper
    assert abs(lit.quantity.lower - 1.999) < 1e-12 and abs(lit.quantity.upper - 2.001) < 1e-12
    assert lit.radius.value == 0.001
    lit = _value("2 m +- 1")
    assert lit.radius.value == 1.0


def test_a_radius_of_another_dimension_is_refused_with_its_span():
    # The golden E402 example: mass.scene:3:12-27, `let mass = 0.17 kg +- 0.5 m`.
    error = _error("0.17 kg +- 0.5 m", col=12)
    assert error.code == "E402"
    assert (error.primary.line, error.primary.first, error.primary.last) == (3, 12, 27)
    assert "m" in error.message and "kg" in error.message


def test_a_radius_with_the_value_dimension_is_accepted_in_its_own_unit():
    lit = _value("0.17 kg +- 0.5 g")
    assert lit.radius.value == 0.0005


# ---- K3: the ends form and (exactly) ----------------------------------------------------------------------------------

def test_the_ends_form_reads_the_value_nearest_and_the_ends_outward():
    # K3's example: the printed ends read back to the binary64 ends 0.29999999999999993 and 0.3000000000000001.
    lit = _value("0.30000000000000004 (0.29999999999999994 to 0.30000000000000009)")
    assert lit.quantity.value == 0.30000000000000004
    assert lit.quantity.lower == 0.29999999999999993
    assert lit.quantity.upper == 0.3000000000000001


def test_the_ends_form_outside_the_value_is_refused_with_its_span():
    # E424: 0.5 is outside 0.1 to 0.2.
    error = _error("0.5 m (0.1 to 0.2)")
    assert error.code == "E424"
    assert "0.5" in error.message and "0.1" in error.message and "0.2" in error.message


def test_the_ends_form_in_a_written_unit_scales_each_end_exactly():
    # Each end is the exact decimal times 5/18, rounded once in its direction: the check of L13 for the ends.
    lit = _value("10 km/h (9 to 11)")
    assert lit.quantity.lower <= 10 * 5 / 18 <= lit.quantity.upper
    assert lit.quantity.lower < lit.quantity.value < lit.quantity.upper


def test_the_printed_ends_read_back_to_the_same_three_numbers_on_the_sample():
    # K3's example, printed by numbers.print_range, read back bit for bit.
    text = numbers.print_range(0.29999999999999993, 0.30000000000000004, 0.3000000000000001)
    assert text == "0.30000000000000004 (0.29999999999999994 to 0.30000000000000009)"
    assert evaluate.read_printed(text) == (0.29999999999999993, 0.30000000000000004, 0.3000000000000001)


def _random_triples(count, seed):
    rng = random.Random(seed)
    for _ in range(count):
        value = rng.uniform(-1e3, 1e3) * 10.0 ** rng.randint(-300, 300)
        if value == 0.0:
            continue
        lower = value - abs(value) * rng.random() * 1e-12
        upper = value + abs(value) * rng.random() * 1e-12
        yield lower, value, upper


def test_printing_then_reading_gives_the_same_three_numbers_on_random_ranges():
    # The row's check on the ends form: 2000 random ranges (seed fixed), each read back bit for bit.
    for lower, value, upper in _random_triples(2000, seed=15):
        text = numbers.print_range(lower, value, upper)
        assert evaluate.read_printed(text) == (lower, value, upper), text


def test_exactly_reads_as_the_one_binary64_number_with_no_width():
    # K3: 0.1 (exactly) reads back as the binary64 number nearest 0.1, with no width.
    number, unit, _ = literal_nodes("0.1")
    lit = evaluate.exactly(number, unit, file=FILE, table=TABLE)
    assert lit.quantity.value == 0.1
    assert lit.quantity.lower == lit.quantity.upper == 0.1


def test_printing_exactly_reads_back_bit_for_bit():
    text = numbers.print_range(0.1, 0.1, 0.1)
    assert text == "0.1 (exactly)"
    assert evaluate.read_printed(text) == (0.1, 0.1, 0.1)


def test_a_written_unit_is_refused_as_undecided_for_exactly():
    # The specification gives no reading of (exactly) with a scale that is not a power of ten (K3, L13): the
    # sprint stops there and reports it.
    with pytest.raises(types.Undecided):
        number, unit, _ = literal_nodes("10 km/h")
        evaluate.exactly(number, unit, file=FILE, table=TABLE)


def test_an_enclosure_unit_in_the_ends_form_is_undecided():
    # The ends form takes exact decimals rounded once; an enclosure (deg) has no exact decimal (K3, L13).
    with pytest.raises(types.Undecided):
        _si("45 deg (40 to 50)")


def test_a_measured_unit_waits_for_the_records_of_b15c():
    # Da enters as its 3 sigma range from simulation/datasets (D13), which is B15c.
    with pytest.raises(types.Undecided):
        _si("1 Da")
