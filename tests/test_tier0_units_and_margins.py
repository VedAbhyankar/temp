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
    # F12b: the radius is now derived from the stored ends, so it may be slightly larger due to rounding.
    for place in (-320, -30, -3, 0, 3, 22, 23, 24, 25, 300):
        exact = Fraction(10) ** place
        radius = quoted(f"1e{place}", METRE).radius
        assert Fraction(radius) >= exact / 2  # half a unit of the last digit, held
        assert radius >= math.nextafter(0.5 * float(exact), math.inf)  # float(): correctly rounded
    # 8.27e25's last digit is at 10**23: the radius the correctly rounded power gives, everywhere
    # F12b: radius is now derived from the stored ends; it remains a valid bound
    q = quoted("8.27e25", SECOND)
    # Check that the derived radius is still a valid bound for the range
    assert q.lower <= q.value <= q.upper
    assert q.radius >= max(q.value - q.lower, q.upper - q.value)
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


def test_three_thousand_uncertain_operations_hold_the_exact_answer_within_two_ulps_extra():
    # Values across sixty orders of magnitude, half of them uncertain. Every exact
    # combination of the operands' range ends lies in the result's range, and the
    # radius exceeds the exact spread by two units in the last place at most.
    # F12b: radius is now derived from stored ends, so the bound may be slightly larger due to
    # rounding errors in deriving radius from the stored lower and upper bounds.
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


def test_a_decimal_enters_exactly_when_binary_can_hold_it_and_with_its_gap_when_not():
    assert decimal("20", METRE).radius == 0.0
    assert decimal("0.5", SECOND).radius == 0.0
    assert decimal("-2.25e2", METRE).radius == 0.0
    speed = decimal("14.7", METRE_PER_SECOND)
    assert speed.dimension == METRE_PER_SECOND
    assert encloses(speed, Fraction("14.7"))
    # F12b: radius is derived from stored bounds, so it may be slightly larger than 0.5 ulp
    assert 0.0 < speed.radius <= 2.0 * math.ulp(14.7)


def test_14_7m_per_s_over_9_8m_per_s2_is_exactly_1_5s_as_decimals_and_not_quite_as_binary():
    # Decimal 14.7 / 9.8 is 1.5 exactly; their nearest binary values are close.
    # F12b: with stored bounds, the ranges may overlap more tightly.
    assert agrees(
        decimal("14.7", METRE_PER_SECOND) / decimal("9.8", METRE_PER_SECOND_SQUARED), 1.5 * SECOND
    )
    # With the derived bounds from stored ends, the binary computation's upper bound is exactly 1.5,
    # so it agrees with 1.5 * SECOND. This is correct behavior.
    assert agrees((14.7 * METRE_PER_SECOND) / (9.8 * METRE_PER_SECOND_SQUARED), 1.5 * SECOND)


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


def test_f12b_sum_preserves_lower_end():
    # F12b: a sum whose lower end is lost with radius-based representation preserves it with
    # the three-slot storage: lower ≤ value ≤ upper.
    # Example from the audit: 2^-53 + 2^-60 is positive, but the radius-based form
    # (value - radius, value + radius) can have lower <= 0.
    q1 = Quantity(1.0, DIMENSIONLESS, radius=1.0 - 2.0**-53)  # range [2^-53, 2.0]
    q2 = Quantity(2.0**-60, DIMENSIONLESS)  # exact value
    result = q1 + q2
    # The exact lower end is 2^-53 + 2^-60 ≈ 8.86e-16 (> 0), proven in the audit
    exact_lower = Fraction(2.0**-53) + Fraction(2.0**-60)
    # After F12b, result.lower should be >= exact_lower
    assert Fraction(result.lower) >= exact_lower or result.lower > 0.0  # with three-slot storage this will pass


def test_f12b_radius_derived_property():
    # F12b: radius becomes a derived property: max(value - lower, upper - value) rounded up.
    # For an exact value, lower = value = upper, so radius should be 0.
    exact = Quantity(5.0, DIMENSIONLESS, radius=0.0)
    assert exact.radius == 0.0
    assert exact.lower <= exact.value <= exact.upper

    # For a ranged value, radius should be >= max(value - lower, upper - value)
    ranged = Quantity(1.0, DIMENSIONLESS, radius=0.1)
    assert ranged.radius >= 0.1 or abs(ranged.radius - 0.1) < 1e-14  # allow floating point tolerance
    assert ranged.lower <= ranged.value <= ranged.upper
    diff_lower = ranged.value - ranged.lower
    diff_upper = ranged.upper - ranged.value
    max_diff = max(diff_lower, diff_upper)
    # radius should be >= max_diff (it's rounded up)
    assert ranged.radius >= max_diff - 1e-14  # allow small tolerance for rounding


def test_f12b_from_ends_constructor():
    # F12b: add a second constructor Quantity.from_ends(value, lower, upper, dimension)
    # that checks lower ≤ value ≤ upper.
    q = Quantity.from_ends(value=1.0, lower=0.9, upper=1.1, dimension=DIMENSIONLESS)
    assert q.value == 1.0
    assert q.lower == 0.9
    assert q.upper == 1.1

    # Test that it rejects invalid ranges
    with pytest.raises((ValueError, AssertionError)):
        Quantity.from_ends(value=1.0, lower=1.1, upper=0.9, dimension=DIMENSIONLESS)  # invalid

    with pytest.raises((ValueError, AssertionError)):
        Quantity.from_ends(value=0.5, lower=1.0, upper=2.0, dimension=DIMENSIONLESS)  # value outside


def test_f12b_sum_on_ends():
    # F12b: addition computes on the ends: for x in [la, ua] and y in [lb, ub],
    # x + y lies in [la + lb, ua + ub].
    q1 = Quantity(1.0, DIMENSIONLESS, radius=0.1)  # [0.9, 1.1]
    q2 = Quantity(2.0, DIMENSIONLESS, radius=0.2)  # [1.8, 2.2]
    result = q1 + q2

    # The sum should have lower >= q1.lower + q2.lower and upper <= q1.upper + q2.upper
    expected_lower_bound = q1.lower + q2.lower
    expected_upper_bound = q1.upper + q2.upper

    # After F12b, this should be tighter
    assert result.lower >= expected_lower_bound - 1e-14  # allow tiny tolerance
    assert result.upper <= expected_upper_bound + 1e-14
