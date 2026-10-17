"""Tier 0: the arithmetic every number in the engine goes through.

A length and a time cannot be added: 20 m + 2 s is refused. 100 m in 10 s is a speed of
10 m/s, and the square root of an area is a length. A computer rounds, and 0.1 + 0.2 comes
out as 0.30000000000000004, so every result carries a radius wide enough to hold the exact
answer. A divisor that may be zero is refused. A phenomenon is reproduced when its range
overlaps the reference's, and a figure quoted as "2.02 s" stands for 2.015 s to 2.025 s.
Each range is checked against exact rationals (fractions.Fraction), which only tests use.
"""

import copy
import math
import pickle
import random
from fractions import Fraction

import pytest

from engine.tier0_kinematics_scalar import closed_form
from engine.tier0_kinematics_scalar import quantity as quantity_module
from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    Dimension,
    METRE,
    SECOND,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    UNIT_ROUNDOFF,
    DimensionError,
    IndeterminateError,
    Quantity,
    agrees,
    between,
    nominally_below,
    decimal,
    quoted,
    require,
    sqrt,
    written_range,
    rounded_up,
)


def encloses(quantity, exact):
    """The exact rational `exact` lies within the quantity's error range."""
    return abs(Fraction(quantity.value) - exact) <= Fraction(quantity.radius)


def test_a_length_and_a_time_cannot_be_added():
    with pytest.raises(DimensionError):
        20.0 * METRE + 2.0 * SECOND
    with pytest.raises(DimensionError):
        20.0 * METRE - 2.0 * SECOND
    with pytest.raises(DimensionError):
        20.0 * METRE < 2.0 * SECOND


def test_a_length_is_no_plain_number():
    with pytest.raises(DimensionError):
        20.0 * METRE + 1.0
    with pytest.raises(DimensionError):
        float(20.0 * METRE)
    assert float((20.0 * METRE) / (4.0 * METRE)) == 5.0  # a ratio of lengths is a plain number


def test_100m_in_10s_is_a_speed_of_10m_per_s():
    speed = (100.0 * METRE) / (10.0 * SECOND)

    assert speed.dimension == METRE_PER_SECOND
    assert str(speed.dimension) == "m/s"
    assert agrees(speed, 10.0 * METRE_PER_SECOND)
    assert speed.radius == 0.0  # 100 / 10 is exact in binary: nothing was rounded


def test_a_speed_gained_over_a_time_is_an_acceleration():
    acceleration = (20.0 * METRE_PER_SECOND) / (10.0 * SECOND)

    assert acceleration.dimension == METRE_PER_SECOND_SQUARED
    assert str(acceleration.dimension) == "m/s^2"
    assert str((9.8 * METRE_PER_SECOND_SQUARED * (2.0 * SECOND) ** 2).dimension) == "m"
    assert str(DIMENSIONLESS) == "1"


def test_the_square_root_of_an_area_is_a_length_and_a_length_has_none():
    side = sqrt(16.0 * METRE**2)

    assert side.dimension == METRE
    assert agrees(side, 4.0 * METRE)
    with pytest.raises(DimensionError):
        sqrt(16.0 * METRE)


def test_no_two_physical_quantities_are_compared_with_equals():
    with pytest.raises(TypeError):
        _ = 2.0 * SECOND == 2.0 * SECOND
    with pytest.raises(TypeError):
        _ = 2.0 * SECOND != 3.0 * SECOND
    with pytest.raises(TypeError):
        bool(2.0 * SECOND)


def test_a_quantity_cannot_be_changed_once_made():
    length = 20.0 * METRE
    with pytest.raises(AttributeError):
        length.value = 21.0


def test_0_1s_plus_0_2s_keeps_its_rounding_error_inside_its_radius():
    total = 0.1 * SECOND + 0.2 * SECOND

    assert total.value == 0.30000000000000004  # what the hardware gives
    assert encloses(total, Fraction(0.1) + Fraction(0.2))
    assert 0.0 < total.radius <= 1e-16


def test_ten_thousand_additions_of_0_1s_count_every_rounding():
    total = 0.0 * SECOND
    for _ in range(10_000):
        total = total + 0.1 * SECOND

    assert encloses(total, 10_000 * Fraction(0.1))
    # The hardware's own error here is 1.59e-10 s; the radius holds it, and is
    # no looser than the textbook worst case, n * u * |sum|.
    assert abs(Fraction(total.value) - 10_000 * Fraction(0.1)) > Fraction(1.5e-10)
    assert total.radius <= 10_000 * UNIT_ROUNDOFF * 1000.0


@pytest.mark.parametrize(
    "a, b",
    [(1.0, 3.0), (9.8, 2.0203050891044216), (-19.8, 0.001), (1e-3, 7.0), (123456.789, -0.000321)],
)
def test_products_and_quotients_keep_the_exact_answer_inside_their_radius(a, b):
    x, y = a * METRE, b * SECOND

    assert encloses(x * y, Fraction(a) * Fraction(b))
    assert encloses(x / y, Fraction(a) / Fraction(b))
    assert encloses(y / x, Fraction(b) / Fraction(a))
    assert encloses(x - x * 3.0, Fraction(a) - 3 * Fraction(a))


def test_a_square_root_keeps_the_exact_answer_inside_its_radius():
    root = sqrt(2.0 * METRE**2)

    assert Fraction(root.value - root.radius) ** 2 <= 2 <= Fraction(root.value + root.radius) ** 2


def test_exact_arithmetic_stays_exact():
    assert (20.0 * METRE * 1.0).radius == 0.0
    assert (2.0 * SECOND + 2.0 * SECOND).radius == 0.0
    assert (0.5 * (4.0 * SECOND) * (4.0 * SECOND)).radius == 0.0
    assert sqrt(16.0 * METRE**2).radius == 0.0


def test_uncertain_inputs_spread_through_a_product():
    # 2 +- 0.1 m times 3 +- 0.2 s can be anything from 1.9*2.8 to 2.1*3.2 m s.
    product = Quantity(2.0, METRE, radius=0.1) * Quantity(3.0, SECOND, radius=0.2)

    widest = 2 * Fraction(0.2) + 3 * Fraction(0.1) + Fraction(0.1) * Fraction(0.2)
    assert Fraction(product.radius) >= widest
    assert product.radius < 0.72 + 1e-12


def test_dividing_by_something_that_may_be_zero_is_refused():
    with pytest.raises(ZeroDivisionError):
        (1.0 * METRE) / (0.0 * SECOND)
    with pytest.raises(IndeterminateError):
        (1.0 * METRE) / Quantity(0.05, SECOND, radius=0.1)


def test_the_square_root_of_something_that_may_be_negative_is_refused():
    with pytest.raises(ValueError):
        sqrt(-4.0 * METRE**2)
    with pytest.raises(IndeterminateError):
        sqrt(Quantity(0.01, METRE**2, radius=0.1))


def test_space_and_time_hold_no_infinite_or_undefined_values():
    with pytest.raises(ValueError):
        Quantity(math.inf, METRE)
    with pytest.raises(ValueError):
        Quantity(math.nan, SECOND)
    with pytest.raises(OverflowError):
        Quantity(1e308, METRE) * 10.0


def test_an_error_range_cannot_be_negative():
    with pytest.raises(ValueError):
        Quantity(1.0, METRE, radius=-0.1)


def test_a_figure_quoted_to_three_digits_stands_for_half_a_unit_either_side_of_its_last():
    landing = quoted("2.02", SECOND)

    assert landing.dimension == SECOND
    assert Fraction(landing.value - landing.radius) <= Fraction("2.015")
    assert Fraction(landing.value + landing.radius) >= Fraction("2.025")
    assert landing.radius < 0.005 + 1e-15
    assert math.isclose(quoted("-19.8", METRE_PER_SECOND).radius, 0.05, rel_tol=1e-12)
    assert math.isclose(quoted("20", METRE).radius, 0.5, rel_tol=1e-12)
    assert math.isclose(quoted("1.5e3", METRE).radius, 50.0, rel_tol=1e-12)


def test_a_quoted_half_unit_is_the_same_on_every_machine():
    # The half unit of a figure's last digit comes from 10**place correctly rounded, made from
    # the exact integer or ratio. A platform's pow() need not round correctly: Linux's C library
    # gives 10.0**23 one ulp above the nearest number, and the radius moved with the machine.
    for place in (-320, -30, -3, 0, 3, 22, 23, 24, 25, 300):
        exact = Fraction(10) ** place
        radius = quoted(f"1e{place}", METRE).radius
        assert Fraction(radius) >= exact / 2  # half a unit of the last digit, held
        assert radius >= math.nextafter(0.5 * float(exact), math.inf)  # float(): correctly rounded
    # 8.27e25's last digit is at 10**23: the radius the correctly rounded power gives, everywhere.
    # Its ends lie on the value's grid, 2**34 apart (F12b, A0.8), so the derived radius is the
    # half unit 0x1.52d02c7e14efdp+75 carried up to that grid, the same on every machine
    assert quoted("8.27e25", SECOND).radius.hex() == "0x1.52d02c7e15000p+75"
    with pytest.raises(OverflowError, match="beyond binary64"):
        quoted("1e400", METRE)


def test_a_phenomenon_is_validated_when_its_error_range_overlaps_the_references():
    calculator = 2.0203050891044216 * SECOND

    assert agrees(Quantity(2.0205, SECOND, radius=0.0005), calculator)
    assert not agrees(2.1 * SECOND, calculator)
    assert agrees(quoted("2.02", SECOND), calculator)
    with pytest.raises(DimensionError):
        agrees(2.02 * METRE, calculator)


def test_the_engine_runs_on_binary64_rounding_to_nearest():
    # Every error bound in quantity.py is proven for this arithmetic alone.
    assert UNIT_ROUNDOFF == 2.0**-53
    assert 1.0 + UNIT_ROUNDOFF == 1.0 and 1.0 + 2 * UNIT_ROUNDOFF > 1.0


def test_three_thousand_uncertain_operations_hold_the_exact_answer_within_five_ulps_extra():
    # Values across sixty orders of magnitude, half of them uncertain. Every exact
    # combination of the operands' range ends lies in the result's range. The radius exceeds
    # the exact spread over the operands' value ± radius by five units in the last place of the
    # largest of the result's value and ends, U, at most (F12b, A0.8): the midpoint-radius
    # formula's own two ulps of the value, one step of U as each end is rounded outward onto
    # the grid, and one step of the radius, at most 2U, as it is derived from the ends.
    rng = random.Random(20261005)

    def draw():
        value = rng.choice([-1, 1]) * 10.0 ** rng.uniform(-30, 30) * rng.random()
        radius = 0.0 if rng.random() < 0.4 else abs(value) * 10.0 ** rng.uniform(-17, -1)
        return value, radius

    for _ in range(3000):
        (a, ra), (b, rb) = draw(), draw()
        x, y = Quantity(a, METRE, radius=ra), Quantity(b, METRE, radius=rb)
        cases = [
            (x + y, lambda p, q: p + q),
            (x - y, lambda p, q: p - q),
            (x * y, lambda p, q: p * q),
        ]
        if abs(b) > rb:
            cases.append((x / y, lambda p, q: p / q))
        for result, exact in cases:
            ends = [
                exact(p, q)
                for p in (Fraction(a) - Fraction(ra), Fraction(a) + Fraction(ra))
                for q in (Fraction(b) - Fraction(rb), Fraction(b) + Fraction(rb))
            ]
            assert all(encloses(result, end) for end in ends)
            assert all(Fraction(result.lower) <= end <= Fraction(result.upper) for end in ends)
            centre = exact(Fraction(a), Fraction(b))
            read = [  # the box the arithmetic reads: each operand's value ± its derived radius
                exact(p, q)
                for p in (Fraction(a) - Fraction(x.radius), Fraction(a) + Fraction(x.radius))
                for q in (Fraction(b) - Fraction(y.radius), Fraction(b) + Fraction(y.radius))
            ]
            spread = max(abs(end - centre) for end in read)
            unit = max(math.ulp(result.value), math.ulp(result.lower), math.ulp(result.upper))
            allowance = (
                spread * (1 + Fraction(1, 2**40))
                + 5 * Fraction(unit)
                + Fraction(2.0**-1070)
            )
            assert Fraction(result.radius) <= allowance


def test_a_decimal_enters_exactly_when_binary_can_hold_it_and_with_its_gap_when_not():
    assert decimal("20", METRE).radius == 0.0
    assert decimal("0.5", SECOND).radius == 0.0
    assert decimal("-2.25e2", METRE).radius == 0.0
    speed = decimal("14.7", METRE_PER_SECOND)
    assert speed.dimension == METRE_PER_SECOND
    assert encloses(speed, Fraction("14.7"))
    # 14.7 lies within half an ulp of its binary value; the ends lie on the grid, one ulp either
    # side, so the radius derived from them is one ulp (F12b, A0.8)
    assert speed.lower < 14.7 < speed.upper
    assert 0.0 < speed.radius <= math.ulp(14.7)


def test_14_7m_per_s_over_9_8m_per_s2_is_exactly_1_5s_as_decimals_and_not_quite_as_binary():
    # Decimal 14.7 / 9.8 is 1.5 exactly; their nearest binary values are not in that ratio.
    assert agrees(
        decimal("14.7", METRE_PER_SECOND) / decimal("9.8", METRE_PER_SECOND_SQUARED), 1.5 * SECOND
    )
    binary = (14.7 * METRE_PER_SECOND) / (9.8 * METRE_PER_SECOND_SQUARED)
    assert Fraction(14.7) / Fraction(9.8) != Fraction(3, 2)
    assert encloses(binary, Fraction(14.7) / Fraction(9.8))
    assert binary.value == math.nextafter(1.5, 0.0)
    # The exact ratio lies 1.8e-16 below 1.5, within one grid step; the ends lie on binary64's
    # grid (F12b, A0.8), so the range reaches 1.5 and no longer tells the two apart.
    assert binary.upper == 1.5


def test_a_moment_known_only_to_lie_between_two_others():
    window = between(2.02 * SECOND, 2.022 * SECOND)

    assert window.dimension == SECOND
    assert window.lower <= 2.02 and window.upper >= 2.022
    assert window.radius < 0.001 + 1e-15
    assert agrees(window, 2.0203 * SECOND)
    assert not agrees(window, 2.03 * SECOND)
    with pytest.raises(DimensionError):
        between(2.02 * SECOND, 2.0 * METRE)


def test_a_quantity_is_required_to_have_the_dimension_its_role_needs():
    assert agrees(require(20.0 * METRE, METRE, "a height"), 20.0 * METRE)
    with pytest.raises(DimensionError, match="a height"):
        require(20.0 * SECOND, METRE, "a height")
    with pytest.raises(TypeError, match="a height"):
        require(20.0, METRE, "a height")


def test_a_quantity_copies_as_itself_and_survives_pickling():
    # A0.12: a quantity never changes, so a copy of one is the same quantity.
    speed = decimal("14.7", METRE_PER_SECOND)
    assert copy.copy(speed) is speed and copy.deepcopy(speed) is speed
    assert copy.deepcopy(METRE_PER_SECOND) is METRE_PER_SECOND
    restored = pickle.loads(pickle.dumps(speed))
    assert (restored.value, restored.radius) == (speed.value, speed.radius)
    assert restored.dimension == METRE_PER_SECOND


def test_a_quantity_less_itself_is_exactly_zero():
    # A0.20: whatever its range, a quantity is one number, and less itself it is zero.
    fall = decimal("-9.8", METRE_PER_SECOND_SQUARED)
    difference = fall - fall
    assert difference.value == 0.0 and difference.radius == 0.0
    assert difference.dimension == METRE_PER_SECOND_SQUARED
    # Two different quantities with the same value and range may stand for different numbers.
    a, b = Quantity(1.0, METRE, radius=0.1), Quantity(1.0, METRE, radius=0.1)
    assert (a - b).radius >= 0.2


def test_the_same_decimal_written_twice_is_one_number():
    # A0.20: decimal("-9.8") stands for exactly -9.8 each time it is written, so
    # it is the same quantity, and two bodies falling at it fall at one rate.
    assert decimal("-9.8", METRE_PER_SECOND_SQUARED) is decimal("-9.80", METRE_PER_SECOND_SQUARED)
    first, second = decimal("-9.8", METRE_PER_SECOND_SQUARED), decimal(
        "-9.8", METRE_PER_SECOND_SQUARED
    )
    assert (first - second).radius == 0.0
    # A different decimal that binary64 cannot tell apart is still a different number.
    near, far = decimal("0.1", SECOND), decimal("0.10000000000000000001", SECOND)
    assert near.value == far.value and near is not far
    assert (near - far).radius > 0.0
    assert decimal("-9.8", METRE) is not decimal("-9.8", SECOND)


def test_results_too_small_for_a_normal_number_still_hold_the_exact_answer():
    # Below 2**-1022 binary64 numbers are subnormal, and half an ulp of one rounds to
    # zero; a rounded result must still get a range, the smallest there is, 2**-1074.
    tiny = Quantity(1e-310, METRE)
    assert encloses(tiny / 3.0, Fraction(1e-310) / 3)
    assert encloses(Quantity(1e-200, METRE) * 1e-120, Fraction(1e-200) * Fraction(1e-120))
    vanished = Quantity(1e-200, METRE) * 1e-200  # rounds to zero, but is not zero
    assert vanished.value == 0.0 and encloses(vanished, Fraction(1e-200) * Fraction(1e-200))
    assert encloses(decimal("1e-320", METRE), Fraction("1e-320"))
    assert encloses(decimal("3e-324", METRE), Fraction("3e-324"))
    root = sqrt(Quantity(3e-320, METRE * METRE))
    assert Fraction(root.lower) ** 2 <= Fraction(3e-320) <= Fraction(root.upper) ** 2
    assert (Quantity(1e-310, METRE) + Quantity(2e-310, METRE)).radius == 0.0  # sums are exact


def test_the_written_range_holds_the_computed_range():
    """The text of a range holds the computed range in exact rationals (A0.8, F2)."""
    def parse_written_range(text):
        """Parse 'v ± r' or '|x| ≤ b' from written_range output into (lower, upper) as Fractions."""
        if " ± " in text:
            parts = text.split(" ± ")
            midpoint_str = parts[0].strip()
            radius_str = parts[1].strip()
            midpoint = Fraction(midpoint_str)
            radius = Fraction(radius_str)
            return midpoint - radius, midpoint + radius
        elif "|x| ≤" in text:
            bound_str = text.split("≤")[1].strip()
            bound = Fraction(bound_str)
            return -bound, bound
        else:
            # No radius, exact value
            midpoint = Fraction(text.strip())
            return midpoint, midpoint

    # Test case 1: Quantity(1.23456789, radius=1e-9)
    q1 = Quantity(1.23456789, radius=1e-9)
    text1 = str(q1)
    lower1, upper1 = parse_written_range(text1)
    assert lower1 <= Fraction(q1.value) - Fraction(q1.radius), f"text '{text1}' excludes lower end"
    assert upper1 >= Fraction(q1.value) + Fraction(q1.radius), f"text '{text1}' excludes upper end"

    # Test case 2: Quantity(1.23456, radius=1e-5) with format spec ".3f"
    q2 = Quantity(1.23456, radius=1e-5)
    text2 = format(q2, ".3f")
    lower2, upper2 = parse_written_range(text2)
    assert lower2 <= Fraction(q2.value) - Fraction(q2.radius), f"text '{text2}' excludes lower end"
    assert upper2 >= Fraction(q2.value) + Fraction(q2.radius), f"text '{text2}' excludes upper end"

    # Test case 3: written_range directly with small value and large radius
    text3 = written_range(2.0**-60, 1.5)
    lower3, upper3 = parse_written_range(text3)
    assert lower3 <= Fraction(2.0**-60) - Fraction("1.5"), f"text '{text3}' excludes lower end"
    assert upper3 >= Fraction(2.0**-60) + Fraction("1.5"), f"text '{text3}' excludes upper end"

    # Test case 4: rounded_up(0.1)
    written = f"{rounded_up(0.1):.2g}"  # binary64(0.1) lies above the decimal 0.1
    assert Fraction(written) >= Fraction(0.1), f"'{written}' stands for less than binary64(0.1)"


@pytest.mark.parametrize("text", ["1e", "1E", "+-1", "--1", "-+1", "1e+-2", "1e--2", "²", "1e²"])
def test_malformed_decimal_text_is_refused_even_when_its_number_is_known(text):
    decimal("1", METRE), decimal("1", SECOND), decimal("0.01", METRE)  # numbers already known
    with pytest.raises(ValueError):
        decimal(text, METRE)
    with pytest.raises(ValueError):
        quoted(text, METRE)


def test_a_push_of_200_newtons_is_200_kilogram_metres_per_second_squared():
    # Re-opened at Tier 2: the units algebra gains its third base dimension, mass. A
    # newton is a kg m/s^2, and a force over a mass is an acceleration.
    kilogram = Dimension(mass=1)
    newton = Dimension(mass=1, length=1, time=-2)
    assert str(kilogram) == "kg" and str(newton) == "kg m/s^2"
    assert newton == kilogram * METRE_PER_SECOND_SQUARED
    assert newton / kilogram == METRE_PER_SECOND_SQUARED
    push, cart = decimal("200", newton), decimal("20", kilogram)
    assert agrees(push / cart, 10.0 * METRE_PER_SECOND_SQUARED)
    with pytest.raises(DimensionError):
        cart + 1.0 * METRE  # a mass and a length cannot be added
    with pytest.raises(DimensionError):
        kilogram.root()  # kg has no square root among dimensions
    assert (kilogram * kilogram).root() == kilogram
    assert str(newton * METRE) == "kg m^2/s^2" and str(DIMENSIONLESS / kilogram) == "1/kg"
    assert copy.deepcopy(newton) is newton and pickle.loads(pickle.dumps(newton)) == newton
    assert Dimension(1, -1) == METRE_PER_SECOND  # length and time stay first, by position


def test_a_joule_per_kelvin_times_300_kelvins_is_300_joules():
    # Re-opened at Tier 12: the units algebra gains its fifth base dimension, temperature, in
    # kelvins (A0.42). A temperature and an energy cannot be added; a constant in joules per
    # kelvin, as Boltzmann's is, turns the one into the other.
    kelvin = Dimension(temperature=1)
    joule = Dimension(mass=1, length=2, time=-2)
    assert str(kelvin) == "K" and str(joule / kelvin) == "kg m^2/s^2 K"
    assert (joule / kelvin) * kelvin == joule and kelvin != DIMENSIONLESS
    per_kelvin = decimal("2", joule / kelvin)
    assert agrees(per_kelvin * decimal("300", kelvin), decimal("600", joule))
    with pytest.raises(DimensionError):
        decimal("300", kelvin) + decimal("1", joule)
    with pytest.raises(DimensionError):
        kelvin.root()
    assert (kelvin * kelvin).root() == kelvin and kelvin**-1 == DIMENSIONLESS / kelvin
    assert copy.deepcopy(kelvin) is kelvin and pickle.loads(pickle.dumps(kelvin)) == kelvin
    assert "temperature=1" in repr(kelvin)


def test_a_coulomb_passing_in_a_second_is_a_current_of_one_ampere():
    # Re-opened at Tier 11: the units algebra gains current, in amperes (A0.41). A coulomb is
    # an A s; a volt is a W/A, kg m^2/(s^3 A); a tesla a kg/(s^2 A).
    ampere = Dimension(current=1)
    coulomb = ampere * SECOND
    volt = Dimension(mass=1, length=2, time=-3, current=-1)
    assert str(ampere) == "A" and str(coulomb) == "s A" and str(volt) == "kg m^2/s^3 A"
    flowed = decimal("3", coulomb) / (decimal("3", SECOND))
    assert flowed.dimension == ampere and agrees(flowed, decimal("1", ampere))
    assert volt * ampere == Dimension(mass=1, length=2, time=-3)  # a watt
    with pytest.raises(DimensionError):
        decimal("1", coulomb) + decimal("1", SECOND)  # a charge and a time cannot be added
    assert (ampere * ampere).root() == ampere and str(DIMENSIONLESS / ampere) == "1/A"
    assert pickle.loads(pickle.dumps(volt)) == volt and copy.deepcopy(volt) is volt
    assert Dimension(mass=1) != Dimension(current=1) != Dimension(temperature=1)
    assert "current=1" in repr(ampere)


def test_a_discriminant_that_may_be_negative_is_refused():
    # F3 of rigor sweep: when the discriminant's range holds zero and reaches below it,
    # the body may never reach x, and the calculator cannot decide. A0.11 names this.
    # Example: x0 = 0 m, v0 = 1 ± 0.01 m/s, a = -1 m/s², x = 0.5 m.
    # For v0 = 0.99 m/s, the top of the flight is 0.490 m, and the body never reaches 0.5 m.
    with pytest.raises(IndeterminateError, match="A0.11"):
        closed_form.times_at_position(
            x0=Quantity(0.0, METRE),
            v0=Quantity(1.0, METRE_PER_SECOND, radius=0.01),
            a=Quantity(-1.0, METRE_PER_SECOND_SQUARED),
            x=Quantity(0.5, METRE)
        )


def test_a_positive_discriminant_still_returns_both_roots():
    # A discriminant surely above zero gives both roots, each a range holding its exact value.
    # x0 = 0 m, v0 = 2 m/s, a = -2 m/s², x = 0 m: 2t - t² = 0 at t = 0 s and t = 2 s.
    times = closed_form.times_at_position(
        x0=Quantity(0.0, METRE),
        v0=Quantity(2.0, METRE_PER_SECOND),
        a=Quantity(-2.0, METRE_PER_SECOND_SQUARED),
        x=Quantity(0.0, METRE)
    )
    assert len(times) == 2
    assert encloses(times[0], Fraction(0))
    assert encloses(times[1], Fraction(2))


def test_quotient_spread_at_extreme_scales():
    # F1: the quotient's range holds a/b for every a and b in their ranges, at extreme scales.
    # Q1: subnormal product rounding (1.25, 0) / (2.0**-449, 5e-324)
    q1 = Quantity(1.25, METRE) / Quantity(2.0**-449, METRE, radius=5e-324)
    assert encloses(q1, Fraction(1.25) / Fraction(2.0**-449))
    assert encloses(q1, Fraction(1.25) / (Fraction(2.0**-449) - Fraction(5e-324)))
    assert encloses(q1, Fraction(1.25) / (Fraction(2.0**-449) + Fraction(5e-324)))

    # Q2: denominator underflow (1.0, 0) / (1e-200, 0.5e-200)
    q2 = Quantity(1.0, METRE) / Quantity(1e-200, METRE, radius=0.5e-200)
    assert encloses(q2, Fraction(1.0) / Fraction(1e-200))
    assert encloses(q2, Fraction(1.0) / (Fraction(1e-200) - Fraction(0.5e-200)))
    assert encloses(q2, Fraction(1.0) / (Fraction(1e-200) + Fraction(0.5e-200)))

    # Q3: numerator overflow (1e300, 0) / (1e20, 1e10)
    q3 = Quantity(1e300, METRE) / Quantity(1e20, METRE, radius=1e10)
    assert encloses(q3, Fraction(1e300) / Fraction(1e20))
    assert encloses(q3, Fraction(1e300) / (Fraction(1e20) - Fraction(1e10)))
    assert encloses(q3, Fraction(1e300) / (Fraction(1e20) + Fraction(1e10)))

    # Scaled test: (2.0**-60, 0) / (2.0**-1073, 2.0**-1074)
    q4 = Quantity(2.0**-60, METRE) / Quantity(2.0**-1073, METRE, radius=2.0**-1074)
    assert encloses(q4, Fraction(2.0**-60) / Fraction(2.0**-1073))
    assert encloses(q4, Fraction(2.0**-60) / (Fraction(2.0**-1073) - Fraction(2.0**-1074)))
    assert encloses(q4, Fraction(2.0**-60) / (Fraction(2.0**-1073) + Fraction(2.0**-1074)))


# F12b (owner's item 75): a quantity stores its nominal value and both proven ends (A0.8)


def _box(rng):
    """A random value and its ends, from subnormals to near the top of binary64."""
    scale = rng.choice([2.0**-1074, 1e-310, 1e-300, 1e-30, 1.0, 1e30, 1e300, 1e307])
    a, b, c = sorted(rng.choice([-1, 1]) * scale * rng.random() * 2.0 for _ in range(3))
    return Quantity.from_ends(b, a, c, METRE)


def test_a_sum_and_a_difference_have_the_nearest_binary_ends_outward():
    # x + y lies in [la + lb, ua + ub]; the stored ends are those exact sums rounded outward to the
    # nearest binary64 number, no further (TwoSum, A0.8), and the value is the sum rounded once.
    rng = random.Random(20261015)
    for _ in range(4000):
        x, y = _box(rng), _box(rng)
        for result, low, high, value in (
            (x + y, Fraction(x.lower) + Fraction(y.lower), Fraction(x.upper) + Fraction(y.upper), x.value + y.value),
            (x - y, Fraction(x.lower) - Fraction(y.upper), Fraction(x.upper) - Fraction(y.lower), x.value - y.value),
        ):
            if abs(low) > Fraction(1.7e308) or abs(high) > Fraction(1.7e308):
                continue  # within a step of the top of binary64; overflow is refused below
            assert result.value == value  # A0.4: the nominal value bit for bit as before
            assert Fraction(result.lower) <= low < Fraction(math.nextafter(result.lower, math.inf))
            assert Fraction(math.nextafter(result.upper, -math.inf)) < high <= Fraction(result.upper)
            assert result.lower <= result.value <= result.upper
    with pytest.raises(OverflowError, match="A0.2"):
        Quantity.from_ends(1.7e308, 1.7e308, 1.7e308) + Quantity.from_ends(1.7e308, 1.7e308, 1.7e308)


def test_a_sum_s_ends_are_at_least_as_tight_as_the_midpoint_and_radius_ones():
    rng = random.Random(20261016)
    for _ in range(2000):
        x = Quantity(rng.uniform(-1e3, 1e3), METRE, radius=rng.choice([0.0, 1e-17, 1e-9, 1.0]))
        y = Quantity(rng.uniform(-1e3, 1e3), METRE, radius=rng.choice([0.0, 1e-17, 1e-9, 1.0]))
        s = x.value + y.value
        e = (Fraction(x.value) + Fraction(y.value)) - Fraction(s)
        before = Quantity(s, METRE, radius=quantity_module._up(abs(float(e)) + x.radius + y.radius))
        assert before.lower <= (x + y).lower and (x + y).upper <= before.upper


def test_a_one_signed_range_keeps_its_lower_end_through_a_sum():
    # The midpoint and radius would round 1 - (1 - 1e-300) to 1 and lose the end; the ends keep it.
    tiny = Quantity.from_ends(1.0, 1e-300, 2.0)
    total = tiny + tiny
    assert total.lower == 2e-300 and total.upper == 4.0 and total.value == 2.0
    assert (-total).upper == -2e-300 and (total - tiny).lower == 1e-300 - 2.0


def test_negation_and_abs_read_the_ends():
    rng = random.Random(20261017)
    for _ in range(2000):
        x = _box(rng)
        n = -x
        assert (n.value, n.lower, n.upper) == (-x.value, -x.upper, -x.lower)
        m = abs(x)
        assert m.value == abs(x.value) and m.lower <= m.value <= m.upper
        assert m.lower == (0.0 if x.lower <= 0.0 <= x.upper else min(abs(x.lower), abs(x.upper)))
        assert m.upper == max(abs(x.lower), abs(x.upper))


def test_the_radius_is_a_valid_bound_from_the_ends_and_at_most_one_step_above_it():
    rng = random.Random(20261018)
    for _ in range(4000):
        x = _box(rng)
        need = max(Fraction(x.value) - Fraction(x.lower), Fraction(x.upper) - Fraction(x.value))
        assert need <= Fraction(x.radius) <= need + Fraction(math.ulp(x.radius))


def test_a_quantity_from_its_ends_is_refused_when_its_value_lies_outside_them():
    assert Quantity.from_ends(2.0, 1.0, 3.0, METRE).radius == 1.0
    with pytest.raises(ValueError, match="A0.8"):
        Quantity.from_ends(4.0, 1.0, 3.0, METRE)
    with pytest.raises(ValueError, match="A0.8"):
        Quantity.from_ends(2.0, 3.0, 1.0, METRE)
    with pytest.raises(ValueError, match="A0.2"):
        Quantity.from_ends(2.0, 1.0, math.inf, METRE)
    # an end past binary64 is refused where the ends are made, so no stored end is infinite
    with pytest.raises(OverflowError, match="A0.2"):
        Quantity(1e308, METRE, radius=1e308)
    with pytest.raises(OverflowError, match="A0.2"):
        Quantity(-1.79e308, METRE, radius=1e307)


def test_a_pickled_quantity_keeps_its_value_and_both_ends_bit_for_bit():
    rng = random.Random(20261019)
    for _ in range(500):
        x = _box(rng)
        back = pickle.loads(pickle.dumps(x))
        assert (back.value, back.lower, back.upper, back.dimension) == (x.value, x.lower, x.upper, x.dimension)


# F12c (owner's item 75): × and ÷ take their ends from the corners of the stored ends (A0.8)


def test_a_product_of_two_one_signed_ranges_keeps_the_exact_lower_end():
    # The exact lower end is (2**-53)**2 = 2**-106 > 0; the midpoint and radius form loses it.
    a = Quantity(1.0, radius=1.0 - 2.0**-53)
    product = a * a
    assert product.value == 1.0
    assert product.lower == 2.0**-106 and product.lower > 0.0
    assert product.lower <= product.value <= product.upper
    # A unit changes no number: times or over a Dimension, the stored ends are kept (A0.8)
    for scaled in (product * METRE, product / SECOND):
        assert (scaled.value, scaled.lower, scaled.upper) == (product.value, product.lower, product.upper)
    with pytest.raises(IndeterminateError, match="A0.11"):
        Quantity(1.0) / Quantity(0.0, radius=1.0)


def _float_in_scale(rng):
    """A random binary64 number: subnormal, huge or ordinary, of either sign."""
    kind = rng.random()
    if kind < 0.2:
        x = rng.randrange(1, 2**52) * 2.0**-1074  # subnormal
    elif kind < 0.3:
        x = rng.uniform(1.0, 2.0) * 2.0 ** rng.randint(900, 1022)  # huge
    else:
        x = rng.uniform(1.0, 2.0) * 2.0 ** rng.randint(-300, 300)
    return rng.choice([-1.0, 1.0]) * x


def _random_box(rng):
    """A range from two random binary64 ends; sometimes one end is zero, sometimes it straddles zero."""
    x, y = _float_in_scale(rng), _float_in_scale(rng)
    lower, upper = min(x, y), max(x, y)
    if rng.random() < 0.1 and upper >= 0.0:
        lower = 0.0
    value = min(max(lower / 2 + upper / 2, lower), upper)
    return Quantity.from_ends(value, lower, upper, DIMENSIONLESS)


def test_a_product_and_a_quotient_hold_every_exact_corner_within_their_ends():
    # x * y and x / y are monotone in each operand on the box, so their extremes are at the corners
    # (A0.8); the nominal value is the float operation, bit for bit (A0.4).
    rng = random.Random(20261020)
    products = quotients = 0
    for _ in range(2000):
        x, y = _random_box(rng), _random_box(rng)
        try:
            product = x * y
        except OverflowError:  # past binary64: refused (A0.2)
            product = None
        if product is not None:
            products += 1
            assert product.value == x.value * y.value
            assert product.lower <= product.value <= product.upper
            exacts = [Fraction(p) * Fraction(q) for p in (x.lower, x.upper) for q in (y.lower, y.upper)]
            exacts.append(Fraction(x.value) * Fraction(y.value))
            assert all(Fraction(product.lower) <= e <= Fraction(product.upper) for e in exacts)
        if y.lower <= 0.0 <= y.upper:  # a divisor whose range holds zero is refused (A0.11)
            with pytest.raises((IndeterminateError, ZeroDivisionError)):
                x / y
            continue
        try:
            quotient = x / y
        except OverflowError:
            continue
        quotients += 1
        assert quotient.value == x.value / y.value
        assert quotient.lower <= quotient.value <= quotient.upper
        exacts = [Fraction(p) / Fraction(q) for p in (x.lower, x.upper) for q in (y.lower, y.upper)]
        exacts.append(Fraction(x.value) / Fraction(y.value))
        assert all(Fraction(quotient.lower) <= e <= Fraction(quotient.upper) for e in exacts)
    assert products > 1500 and quotients > 300


# --- F12d: the square root, the hull and the written range from the stored ends ----------


def test_the_root_of_a_range_nearly_down_to_zero_stays_at_or_above_zero():
    """Built from value ± radius, the root of 1 ± (1 − 2^-53) m^2 came out near −2.2e-15 m (A0.8)."""
    wide = Quantity(1.0, METRE**2, radius=1.0 - 2.0**-53)
    root = sqrt(wide)
    assert root.lower >= 0.0
    assert Fraction(root.lower) ** 2 <= Fraction(wide.lower)  # the root of the lower end, rounded down
    assert Fraction(root.upper) ** 2 >= Fraction(wide.upper)
    # Q45: the root of [1, 9] m² with nominal 1 was [−7, 9] m; from the ends it is [1, 3] m
    q45 = sqrt(Quantity.from_ends(1.0, 1.0, 9.0, METRE**2))
    assert (q45.lower, q45.value, q45.upper) == (1.0, 1.0, 3.0)
    # a range that may be negative is still refused (A0.11), as is one surely negative
    with pytest.raises(IndeterminateError, match="A0.11"):
        sqrt(Quantity(2.0, METRE**2, radius=2.5))  # [-0.5, 4.5] m^2
    with pytest.raises(ValueError):
        sqrt(Quantity(-2.0, METRE**2, radius=1.0))


def test_the_hull_of_two_ranges_keeps_their_stored_ends_exactly():
    low_end = 2.0**-106  # a lower end far below u times the upper end: value ∓ radius would lose it
    a = Quantity.from_ends(1.0, low_end, 2.0, SECOND)
    b = Quantity.from_ends(3.0, 2.5, 4.0, SECOND)
    window = between(a, b)
    assert window.lower == low_end and window.upper == 4.0
    assert window.lower <= window.value <= window.upper
    assert between(b, a).lower == low_end and between(b, a).upper == 4.0


def test_widening_moves_each_stored_end_outward_by_the_bound():
    x = Quantity.from_ends(1.0, 2.0**-106, 2.0, METRE)
    wide = x.widened_by(Quantity(0.25, METRE))
    assert wide.value == 1.0
    assert Fraction(wide.lower) <= Fraction(2.0**-106) - Fraction(0.25)
    assert Fraction(wide.upper) >= Fraction(2.0) + Fraction(0.25)
    assert wide.upper == 2.25  # exact: no step outward where the sum is exact
    assert x.widened_by(Quantity(2.0**-106, METRE)).lower <= 0.0


def _random_nonnegative_box(rng):
    """A nonnegative box [lower, upper] with a nominal value inside it, ends of any scale."""
    lower = 0.0 if rng.random() < 0.05 else 10.0 ** rng.uniform(-30.0, 30.0)
    upper = lower + 10.0 ** rng.uniform(-30.0, 30.0) * (1.0 if rng.random() < 0.9 else 0.0)
    value = min(max(rng.uniform(lower, upper), lower), upper)
    return value, lower, upper


def test_the_root_holds_the_exact_root_of_each_end_of_two_thousand_random_nonnegative_boxes():
    rng = random.Random(20261015)
    for _ in range(2000):
        value, lower, upper = _random_nonnegative_box(rng)
        q = Quantity.from_ends(value, lower, upper, METRE**2)
        root = sqrt(q)
        assert root.value == math.sqrt(value)  # the nominal value is the correctly rounded root
        assert root.lower <= root.value <= root.upper
        # the exact root of each end lies in the stored range: lower² ≤ l and u ≤ upper²
        assert Fraction(root.lower) ** 2 <= Fraction(lower)
        assert Fraction(root.upper) ** 2 >= Fraction(upper)
        # and the range is tight: within one step of the correctly rounded root of each end
        assert root.lower in (math.sqrt(lower), math.nextafter(math.sqrt(lower), -math.inf))
        assert root.upper in (math.sqrt(upper), math.nextafter(math.sqrt(upper), math.inf))


def _decimal_step(text):
    """The unit of the last of the two significant digits of a written decimal, as a Fraction."""
    from decimal import Decimal

    return Fraction(10) ** (Decimal(text).adjusted() - 1)


def test_the_written_text_of_five_hundred_random_ranges_holds_the_stored_ends_and_no_more():
    rng = random.Random(77)
    for _ in range(500):
        scale = 10.0 ** rng.uniform(-8.0, 8.0)
        value = rng.choice([-1.0, 1.0]) * scale * rng.uniform(0.2, 5.0)
        low = value - scale * 10.0 ** rng.uniform(-6.0, 0.5) * rng.random()
        high = value + scale * 10.0 ** rng.uniform(-6.0, 0.5) * rng.random()
        if rng.random() < 0.3:
            low = value  # an asymmetric range, as a product or a root makes
        q = Quantity.from_ends(value, low, high, METRE)
        text = str(q)[: -len(" m")]
        lower, upper = Fraction(q.lower), Fraction(q.upper)
        if " ± " in text:
            middle, radius = (Fraction(part) for part in text.split(" ± "))
            assert middle - radius <= lower and upper <= middle + radius, text
            need = max(middle - lower, upper - middle)
            assert radius - _decimal_step(text.split(" ± ")[1]) < need, f"{text} is looser than {q.lower}..{q.upper}"
        elif "|x| ≤" in text:
            bound = Fraction(text.split("≤")[1])
            assert -bound <= lower and upper <= bound, text
            assert bound - _decimal_step(text.split("≤")[1].strip()) < max(abs(lower), abs(upper)), text
        else:
            assert Fraction(text) == lower == upper


# --- F6: the load check proves gradual underflow (A0.7) ----------------------------------


def test_the_load_check_is_a_named_function_that_holds_the_three_underflow_clauses():
    import inspect

    assert quantity_module._arithmetic_is_binary64() is True
    source = inspect.getsource(quantity_module._arithmetic_is_binary64)
    # a pure Python test cannot set the MXCSR bits, so the clauses are read from the source
    for clause in ("subnormal = normal * half", '"0x0.8000000000000p-1022"',
                   "subnormal * two == normal", 'math.ulp(0.0).hex() == "0x0.0000000000001p-1022"'):
        assert clause in source
    assert "A0.7" in source
    # review of F6: no subnormal was computed when the module was compiled; an operation on
    # literals is folded then, and its comparison at import would test nothing
    import dis

    code = quantity_module._arithmetic_is_binary64.__code__
    folded = [c for c in code.co_consts if isinstance(c, float) and 0.0 < abs(c) < 2.0**-1022]
    assert folded == []
    assert sum(i.opname == "BINARY_OP" for i in dis.get_instructions(code)) >= 10


# --- F9: arguments of the wrong kind are refused by name (A0.10, A0.5) ---------------------


def test_the_functions_of_quantities_refuse_a_bare_number_by_name():
    q = Quantity(4.0, METRE**2)
    for call in (
        lambda: sqrt(4.0),
        lambda: agrees(q, 4.0),
        lambda: agrees(4.0, q),
        lambda: between(q, 4.0),
        lambda: between(4.0, q),
        lambda: Quantity(1.0, METRE).widened_by(0.5),
    ):
        with pytest.raises(TypeError, match="A0.10"):
            call()


def test_a_unit_over_a_quantity_and_the_plus_of_a_quantity():
    half_metre = METRE / Quantity(2.0)
    assert half_metre.value == 0.5 and half_metre.dimension == Dimension(length=1)
    per_second = METRE / Quantity(4.0, SECOND)  # a unit over a ranged, dimensioned quantity
    assert per_second.dimension == Dimension(length=1, time=-1) and per_second.value == 0.25
    x = Quantity(3.0, METRE, radius=0.5)
    assert (+x) is x
    with pytest.raises(IndeterminateError, match="A0.11"):
        METRE / Quantity(0.0, radius=1.0)  # 1 / q carries q's refusals



# --- F8: inputs mean what they say, at the edges (A0.2, A0.10, A0.20) ----------------------


def test_a_decimal_beyond_binary64_is_refused_naming_a0_2():
    for text in ("1e400", "-1e400", "2e308"):
        with pytest.raises(OverflowError, match="A0.2"):
            decimal(text, METRE)
        with pytest.raises(OverflowError, match="A0.2"):
            quoted(text, METRE)


def test_a_decimal_far_below_the_least_subnormal_costs_nothing_and_holds_its_gap():
    import time

    start = time.perf_counter()
    x = decimal("1e-999999999", METRE)
    q = quoted("1e-999999999", METRE)
    assert time.perf_counter() - start < 1.0
    assert x.value == 0.0 and x.radius == math.ulp(0.0)  # the least subnormal, 2^-1074
    assert x.lower <= 0.0 <= x.upper and q.lower <= 0.0 <= q.upper
    assert x.upper > 0.0  # the nonzero decimal lies inside the range above zero
    # review of F8: a zero at any place is the real 0, exact, with no power of ten computed
    start = time.perf_counter()
    for text in ("0e-999999999", "0e999999999", "-0.0e-999999999"):
        zero = decimal(text, METRE)
        assert zero.value == 0.0 and zero.lower == zero.upper == 0.0
    assert quoted("0e-999999999", METRE).lower < 0.0 < quoted("0e-999999999", METRE).upper
    assert time.perf_counter() - start < 1.0


def test_the_zero_of_minus_zero_and_zero_is_one_number_in_either_order():
    quantity_module._DECIMALS.clear()
    a = decimal("-0", METRE)
    b = decimal("0", METRE)
    quantity_module._DECIMALS.clear()
    c = decimal("0", METRE)
    d = decimal("-0.0", METRE)
    for x in (a, b, c, d):
        assert x.value == 0.0 and math.copysign(1.0, x.value) == 1.0
        assert x.radius == 0.0
    assert math.copysign(1.0, quoted("-0", METRE).value) == 1.0


def test_an_integer_enters_exactly_or_is_refused_and_an_integer_radius_is_rounded_outward():
    assert Quantity(2**60).value == 2**60
    assert Quantity(-(2**53) - 0, METRE).value == -(2**53)
    # an integer binary64 cannot hold is a range holding it, its nominal value the nearest float (A0.10)
    for n in (2**53 + 1, 2**53 + 3, -(2**60) - 1, 3**40, 10**300 + 7):
        q = Quantity(n)
        assert q.value == float(n) and q.lower <= q.value <= q.upper
        assert Fraction(q.lower) <= n <= Fraction(q.upper), n
        assert Fraction(q.upper) - Fraction(q.lower) <= Fraction(2 * math.ulp(q.value))
        ranged = Quantity(n, METRE, radius=3)
        assert Fraction(ranged.lower) <= n - 3 and n + 3 <= Fraction(ranged.upper)
    assert Quantity(2**53).lower == Quantity(2**53).upper == 2.0**53  # exact: no range
    with pytest.raises(OverflowError, match="A0.2"):
        Quantity(10**400)
    wide = Quantity(0.0, radius=2**53 + 1)
    assert wide.radius >= 2**53 + 1 and Fraction(wide.upper) >= 2**53 + 1
    assert Quantity(0.0, radius=2**53).radius == 2**53  # exact: no step outward
    with pytest.raises(OverflowError, match="A0.2"):
        Quantity(0.0, radius=10**400)


# --- F4: a number leaves a quantity only when exact (A0.48) ------------------------------


def test_a_ranged_quantity_has_no_single_number_and_an_exact_one_has_its_value():
    with pytest.raises(TypeError, match="A0.48"):
        float(Quantity(0.5, radius=0.1))
    with pytest.raises(TypeError, match="A0.48"):
        math.sin(Quantity(0.5, radius=0.1))
    assert float(Quantity(0.5)) == 0.5
    assert math.sin(Quantity(0.5)) == math.sin(0.5)
    assert float(Quantity.from_ends(1.0, 1.0, 1.0)) == 1.0
    # a range of one stored end below the value is a range, however narrow
    with pytest.raises(TypeError, match="A0.48"):
        float(Quantity.from_ends(1.0, math.nextafter(1.0, 0.0), 1.0))
    # a dimensioned quantity is still refused by its dimension first (A0.5)
    with pytest.raises(DimensionError):
        float(Quantity(0.5, METRE))


# --- F5: comparisons decided by the ranges (A0.11, A0.27; owner's item 76) -------------------


def test_a_comparison_is_true_when_every_member_stands_in_it_and_refused_when_the_ranges_cannot_decide():
    assert (Quantity(1.0, radius=0.1) < Quantity(1.5)) is True
    assert (Quantity(1.0, radius=0.1) > Quantity(1.5)) is False
    with pytest.raises(IndeterminateError, match="A0.11"):
        Quantity(1.0, radius=1.0) < Quantity(1.5)
    with pytest.raises(IndeterminateError, match="A0.11"):
        Quantity(1.0, radius=0.6) >= Quantity(1.5)
    # exact quantities are decided as numbers are, ties included
    assert (Quantity(1.0) <= Quantity(1.0)) is True and (Quantity(1.0) < Quantity(1.0)) is False
    assert (Quantity(2.0) >= 2) is True and (1 < Quantity(2.0)) is True
    # a plain number is dimensionless; the refusal keeps the operand it names
    with pytest.raises(TypeError, match="'a'"):
        Quantity(1.0) < "a"
    with pytest.raises(DimensionError):
        Quantity(1.0, METRE) < Quantity(1.0, SECOND)
    # the nominal comparison is a named, labelled estimate (A0.27)
    assert nominally_below(Quantity(1.0, radius=1.0), Quantity(1.5)) is True
    assert nominally_below(Quantity(1.0, radius=1.0), Quantity(1.0)) is False
    assert nominally_below(Quantity(1.0, radius=1.0), Quantity(1.0, radius=3.0)) is False


def test_the_four_comparisons_agree_with_the_exact_members_of_five_hundred_random_boxes():
    rng = random.Random(7606)
    relations = {
        "<": (lambda a, b: a < b, lambda x, y: x < y),
        "<=": (lambda a, b: a <= b, lambda x, y: x <= y),
        ">": (lambda a, b: a > b, lambda x, y: x > y),
        ">=": (lambda a, b: a >= b, lambda x, y: x >= y),
    }
    decided = refused = 0
    for _ in range(500):
        points = [rng.choice([0.0, 1.0, 2.0, 3.0, 4.0, 5.0]) + rng.choice([0.0, 0.5]) for _ in range(4)]
        # two boxes on a small grid, so ties, touches, overlaps and containment all occur
        a = Quantity.from_ends(min(points[:2]), min(points[:2]), max(points[:2]), METRE)
        b = Quantity.from_ends(min(points[2:]), min(points[2:]), max(points[2:]), METRE)
        for compare_quantities, holds in relations.values():
            # the relation is monotone in each operand, so its extremes on the boxes are at the corners
            members = [holds(Fraction(x), Fraction(y)) for x in (a.lower, a.upper) for y in (b.lower, b.upper)]
            try:
                answer = compare_quantities(a, b)
            except IndeterminateError:
                refused += 1
                assert any(members) and not all(members)
                continue
            decided += 1
            assert answer is all(members)
    assert decided > 400 and refused > 20


# --- item 109: a zero's sign -------------------------------------------------------------------


def test_every_zero_a_quantity_holds_is_plus_zero_and_no_reading_prints_minus_zero():
    from engine.tier1_vectors.vector import Vector2

    def sign(x):
        return math.copysign(1.0, x)

    # minus one times a zero component: the vector, the quantity and the written text
    flipped = -1 * Vector2(0.0 * METRE, 5.0 * METRE)
    zero = flipped.components[0]
    assert (zero.value, zero.lower, zero.upper) == (0.0, 0.0, 0.0)
    assert sign(zero.value) == sign(zero.lower) == sign(zero.upper) == 1.0
    assert str(flipped) == "(0, -5) m" and "-0," not in str(flipped) and not str(flipped).startswith("(-0")
    assert flipped.components[1].value == -5.0
    # every way a quantity is made: the constructor, from_ends, the operations
    made = [
        Quantity(-0.0),
        Quantity(-0.0, METRE, radius=0.0),
        Quantity.from_ends(-0.0, -0.0, -0.0),
        Quantity.from_ends(0.0, -0.0, 1.0),
        -Quantity(0.0, METRE),
        -1 * Quantity(0.0, METRE),
        Quantity(0.0, METRE) * -3.0,
        Quantity(-0.0, METRE) - Quantity(0.0, METRE),
        abs(Quantity(-0.0, METRE)),
        Quantity(0.0, METRE) / Quantity(-2.0, METRE),
    ]
    for q in made:
        assert sign(q.value) == sign(q.lower) == sign(q.upper) == 1.0, q
        assert "-0" not in str(q).replace("-0.", "").replace("e-0", ""), str(q)
    assert str(Quantity(-0.0, METRE)) == "0 m" and format(-1 * Quantity(0.0), ".3f") == "0.000"
    # a nonzero value is untouched, bit for bit
    for x in (5e-324, -5e-324, 1.0, -2.5, 1e300):
        assert Quantity(x).value == x and sign(Quantity(x).value) == sign(x)
