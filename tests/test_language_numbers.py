"""The new compiler's number printer (language_spec.md section 8.2): K3's shortest decimals for a range's
three numbers, and K4's coherent units. The reader here is the one section 8.2 describes: the value by
rounding to nearest, the lower end L rounded down and the upper end U rounded up, each by one rounding
from the exact decimal. It is written with Fraction and math.nextafter, not with the printer's own code."""

import math
import random
import struct
import sys
from decimal import ROUND_CEILING, ROUND_FLOOR, Context, Decimal
from fractions import Fraction

import pytest

from mathematics.quantity import Dimension
from simulation.language_next.numbers import coherent_unit, print_range

MAX = sys.float_info.max


def _directed(q, up):
    """q rounded up (up) or down to a binary64 number, exactly: the smallest one at or above q, or the
    largest one at or below q. Overflow goes to the largest finite number downwards and to infinity upwards."""
    if q > Fraction(MAX):
        return math.inf if up else MAX
    if q < -Fraction(MAX):
        return -MAX if up else -math.inf
    f = float(q)  # nearest; finite because |q| <= MAX
    if up and Fraction(f) < q:
        f = math.nextafter(f, math.inf)
    if not up and Fraction(f) > q:
        f = math.nextafter(f, -math.inf)
    return f


def read_range(text):
    """(lower, value, upper) read from the printed text, as section 8.2 reads them."""
    if " (" not in text:
        value = float(text)
        return value, value, value
    value_text, rest = text.split(" (")
    if rest == "exactly)":
        value = float(value_text)
        return value, value, value
    lower_text, upper_text = rest[:-1].split(" to ")
    value = float(value_text)
    lower = _end(lower_text, up=False)
    upper = _end(upper_text, up=True)
    return lower, value, upper


def _end(text, up):
    q = Fraction(text)
    if q == 0:
        return float(text)  # a signed zero keeps the sign the text gives
    return _directed(q, up)


def _bits(x):
    return struct.unpack("<Q", struct.pack("<d", x))[0]


def _significant_digits(text):
    return len(Decimal(text).normalize().as_tuple().digits)


SPECIAL = (
    0.0, -0.0, 5e-324, -5e-324, 1e-323, 2.2250738585072014e-308, -2.2250738585072014e-308,
    2.225073858507201e-308, MAX, -MAX, 1.0, -1.0, 0.1, 0.3, 1e22, 1e16, 1e-5, 2.0 ** -1074 * 3,
)


def _random_binary64(rng):
    roll = rng.random()
    if roll < 0.2:
        base = rng.choice(SPECIAL)
        step = rng.choice((0, 0, 1, -1))  # a neighbour of a special number, sometimes
        neighbour = math.nextafter(base, math.inf if step > 0 else -math.inf)
        return neighbour if step and math.isfinite(neighbour) else base
    if roll < 0.3:  # subnormals with random sign
        x = struct.unpack("<d", struct.pack("<Q", rng.getrandbits(52) | (rng.getrandbits(1) << 63)))[0]
        return x
    while True:
        x = struct.unpack("<d", struct.pack("<Q", rng.getrandbits(64)))[0]
        if math.isfinite(x):
            return x


def _random_ranges(count, seed):
    rng = random.Random(seed)
    for _ in range(count):
        if rng.random() < 0.15:
            x = _random_binary64(rng)
            yield x, x, x  # the value alone
        else:
            lower, value, upper = sorted((_random_binary64(rng) for _ in range(3)))
            yield lower, value, upper


# --- K3: the example, the value alone, and the form -------------------------------------------------


def test_sum_of_tenth_and_fifth_prints_the_example_of_section_8_2():
    value = 0.1 + 0.2
    lower = math.nextafter(math.nextafter(value, -math.inf), -math.inf)  # repr 0.29999999999999993
    upper = math.nextafter(value, math.inf)  # repr 0.3000000000000001
    assert repr(lower) == "0.29999999999999993"
    assert repr(upper) == "0.3000000000000001"
    assert print_range(lower, value, upper) == "0.30000000000000004 (0.29999999999999994 to 0.30000000000000009)"


def test_the_example_reads_back_to_the_same_three_numbers():
    value = 0.1 + 0.2
    lower = math.nextafter(math.nextafter(value, -math.inf), -math.inf)
    upper = math.nextafter(value, math.inf)
    assert read_range(print_range(lower, value, upper)) == (lower, value, upper)


def test_an_exact_value_alone_prints_as_repr_with_nothing_after():
    assert print_range(0.5, 0.5, 0.5) == "0.5"
    assert print_range(3.0, 3.0, 3.0) == "3.0"
    assert print_range(1e22, 1e22, 1e22) == "1e+22"


def test_an_inexact_value_alone_prints_exactly_with_no_width():
    # 0.1 is not exact in binary64: "(exactly)" follows, not the ends form (which would print L above U)
    assert print_range(0.1, 0.1, 0.1) == "0.1 (exactly)"
    assert read_range("0.1 (exactly)") == (0.1, 0.1, 0.1)


def test_a_range_that_does_not_hold_the_value_is_refused():
    with pytest.raises(ValueError):
        print_range(0.3, 0.1, 0.2)


def test_non_finite_numbers_are_refused():
    with pytest.raises(ValueError):
        print_range(0.0, math.inf, math.inf)


def test_signed_zeros_keep_their_sign_in_the_ends():
    assert print_range(-0.0, 0.0, 0.0) == "0.0 (-0.0 to 0.0)"
    assert print_range(0.0, 0.0, 0.0) == "0.0"
    assert print_range(-0.0, -0.0, -0.0) == "-0.0"
    back = read_range(print_range(-0.0, 0.0, 0.0))
    assert _bits(back[0]) == _bits(-0.0) and _bits(back[2]) == _bits(0.0)


def test_the_smallest_subnormal_and_the_largest_finite_number_print_and_read_back():
    for x in (5e-324, -5e-324, MAX, -MAX):
        text = print_range(x, x, x)
        assert read_range(text) == (x, x, x), text
    assert print_range(MAX, MAX, MAX) == "1.7976931348623157e+308 (exactly)"
    # a range ending at the largest finite number: its upper end is read up to MAX by directed rounding
    text = print_range(1.0, 2.0, MAX)
    assert text.endswith(" to 1.7976931348623157e+308)"), text
    assert read_range(text) == (1.0, 2.0, MAX)


def test_the_ends_of_a_negative_range_are_the_mirror_of_a_positive_one():
    positive = print_range(0.29999999999999993, 0.30000000000000004, 0.30000000000000009)
    negative = print_range(-0.30000000000000009, -0.30000000000000004, -0.29999999999999993)
    assert positive == "0.30000000000000004 (0.29999999999999994 to 0.30000000000000009)"
    assert negative == "-0.30000000000000004 (-0.30000000000000009 to -0.29999999999999994)"


# --- K3 at scale: 10 000 random ranges read back bit for bit ----------------------------------------


def test_ten_thousand_random_binary64_ranges_read_back_bit_for_bit():
    count = 0
    signed_zero_ends = 0
    subnormal_numbers = 0
    largest = 0
    for lower, value, upper in _random_ranges(10_000, seed=20261201):
        text = print_range(lower, value, upper)
        back = read_range(text)
        assert tuple(_bits(x) for x in back) == (_bits(lower), _bits(value), _bits(upper)), text
        count += 1
        signed_zero_ends += (lower == 0 and _bits(lower) != 0) or (upper == 0 and _bits(upper) != 0)
        subnormal_numbers += any(x != 0 and abs(x) < sys.float_info.min for x in (lower, value, upper))
        largest += any(abs(x) == MAX for x in (lower, value, upper))
    assert count == 10_000
    # the random set really holds what the specification names: both signs of zero, subnormals, the largest finite numbers
    assert signed_zero_ends > 0 and subnormal_numbers > 0 and largest > 0


def test_the_printed_ends_have_no_shorter_decimal_inside_their_interval():
    """An independent check of minimality: the decimal module rounds each end's interval to one digit fewer,
    and that decimal must lie outside the interval (the search itself is not used here)."""
    checked = 0
    for lower, value, upper in _random_ranges(2_000, seed=7):
        text = print_range(lower, value, upper)
        if " (" not in text or text.endswith("(exactly)"):
            continue
        ends = text[text.index("(") + 1: -1].split(" to ")
        for end, side in zip(ends, ("lower", "upper")):
            if Fraction(end) == 0:
                continue
            digits = _significant_digits(end)
            if digits < 2:
                continue
            context = Context(prec=digits - 1)
            if side == "lower":
                # the decimals that read down to lower lie in [lower, next(lower))
                shorter = Context(prec=digits - 1, rounding=ROUND_CEILING).plus(Decimal(lower))
                interval_top = math.nextafter(lower, math.inf)
                if not math.isinf(interval_top) and Fraction(shorter) < Fraction(interval_top) and Fraction(shorter) >= Fraction(lower):
                    pytest.fail(f"{end} for {lower!r} is not shortest: {shorter} lies in its interval")
            else:
                shorter = Context(prec=digits - 1, rounding=ROUND_FLOOR).plus(Decimal(upper))
                interval_bottom = math.nextafter(upper, -math.inf)
                if Fraction(shorter) > Fraction(interval_bottom) and Fraction(shorter) <= Fraction(upper):
                    pytest.fail(f"{end} for {upper!r} is not shortest: {shorter} lies in its interval")
            checked += 1
    assert checked > 100


# --- K4: coherent units -----------------------------------------------------------------------------


def test_one_unit_below_the_bar_gives_a_slash():
    assert coherent_unit(Dimension(length=1, time=-2)) == "m/s^2"
    assert coherent_unit(Dimension(length=1, time=-1)) == "m/s"


def test_several_units_below_the_bar_give_a_slash_and_a_parenthesised_product():
    assert coherent_unit(Dimension(mass=1, length=-1, time=-2)) == "kg/(m s^2)"
    assert coherent_unit(Dimension(mass=1, length=1, time=-1, current=-1)) == "kg m/(s A)"


def test_only_units_below_the_bar_give_a_reciprocal_with_a_parenthesised_product():
    assert coherent_unit(Dimension(length=-1, time=-1)) == "1/(m s)"
    assert coherent_unit(Dimension(time=-1)) == "1/s"


def test_units_above_the_bar_join_with_spaces_in_base_order():
    assert coherent_unit(Dimension(mass=1, length=1, time=-1)) == "kg m/s"
    assert coherent_unit(Dimension(length=2, temperature=1)) == "m^2 K"


def test_the_named_units_print_by_name():
    assert coherent_unit(Dimension(mass=1, length=1, time=-2)) == "N"
    assert coherent_unit(Dimension(mass=1, length=2, time=-2)) == "J"
    assert coherent_unit(Dimension(mass=1, length=2, time=-3)) == "W"
    assert coherent_unit(Dimension(time=1, current=1)) == "C"
    assert coherent_unit(Dimension(mass=1, length=2, time=-3, current=-1)) == "V"
    assert coherent_unit(Dimension(mass=1, time=-2, current=-1)) == "T"


def test_an_angle_prints_in_radians_and_a_dimensionless_value_has_no_unit():
    assert coherent_unit(Dimension(), angle=True) == "rad"
    assert coherent_unit(Dimension()) == ""
