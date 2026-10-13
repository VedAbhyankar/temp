"""Tier 13b's functions: exp, log, sinh, cosh, tanh, asinh and atanh, each a range that
holds the exact value for every argument its input allows (A13.5).

Rapidities add where velocities along one line do not: 0.5 c on 0.5 c is
tanh(2 atanh 0.5) c = 0.8 c, and ten boosts of 0.5 c, each from the last frame, give
tanh(10 atanh 0.5) c = 0.999966 c, where Galileo's sum says 5 c.
"""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    IndeterminateError,
    Quantity,
    decimal,
)
from engine.tier13b_relativity import functions

GRID = [-40.0, -3.1, -0.7, -0.5, -0.31, -1e-9, 0.0, 1e-12, 0.2, 0.49, 0.51, 1.3, 9.0, 120.0]
PAIRS = (
    (functions.exp, math.exp),
    (functions.sinh, math.sinh),
    (functions.cosh, math.cosh),
    (functions.tanh, math.tanh),
    (functions.asinh, math.asinh),
)


def test_half_the_speed_of_light_on_half_composes_to_four_fifths_through_rapidities():
    half = decimal("0.5", DIMENSIONLESS)
    w = functions.tanh(2.0 * functions.atanh(half))
    assert w.lower <= 0.8 <= w.upper and w.radius < 1e-14
    ten = functions.tanh(10.0 * functions.atanh(half))
    assert abs(ten.value - 0.999966130397968) < 1e-14 and ten.upper < 1.0


def test_each_functions_range_holds_the_value_at_every_argument_of_a_grid():
    for ours, reference in PAIRS:
        for x in GRID:
            for radius in (0.0, 1e-9):
                found = ours(Quantity(x, DIMENSIONLESS, radius))
                for nearby in (x - radius, x, x + radius):
                    exact = reference(nearby)
                    assert found.lower <= exact <= found.upper, (ours.__name__, x, radius)
                assert found.radius <= 1e-12 * max(1.0, abs(found.value)) + 3e-9 * max(
                    1.0, abs(found.value)
                )


def test_log_and_atanh_hold_their_values_and_refuse_where_they_are_infinite():
    for x in (1e-300, 3.7e-5, 0.5, 1.0, 2.0, 10.0, 1e10):
        found = functions.log(Quantity(x))
        assert found.lower <= math.log(x) <= found.upper
    for x in (0.0, 0.1, -0.5, 0.6, 0.99, 0.999966):
        found = functions.atanh(Quantity(x))
        assert found.lower <= math.atanh(x) <= found.upper
    with pytest.raises(IndeterminateError, match="reaches"):
        functions.atanh(Quantity(0.9999, DIMENSIONLESS, 0.001))  # A13.5: a range reaching 1
    with pytest.raises(IndeterminateError):
        functions.log(Quantity(1e-3, DIMENSIONLESS, 2e-3))
    with pytest.raises(OverflowError):
        functions.exp(Quantity(701.0))


def test_ln_two_is_summed_from_atanh_of_a_third_and_holds_ln_two():
    assert functions.LN2.lower <= math.log(2.0) <= functions.LN2.upper
    assert functions.LN2.radius < 1e-15


def test_exp_uses_no_libm():
    """exp proves its slope and floor without calling math.exp (S6, D5)."""
    from decimal import Decimal as PyDecimal

    # Patch math.exp on the functions module to raise, ensuring exp doesn't call it
    original_exp = functions.math.exp

    def raising_exp(x):
        raise RuntimeError(f"math.exp({x}) called; exp must prove its slope without libm")

    try:
        functions.math.exp = raising_exp

        # Test exp with a radius: slope must use exp_upper without calling math.exp
        result_with_radius = functions.exp(Quantity(3.0, DIMENSIONLESS, 0.1))
        # e^2.9 and e^3.1 must lie within the range (exact references by decimal at 60 digits)
        exp_2_9 = float(PyDecimal(2.9).exp())
        exp_3_1 = float(PyDecimal(3.1).exp())
        assert result_with_radius.lower <= exp_2_9 <= result_with_radius.upper, \
            f"Range {result_with_radius} does not hold e^2.9 = {exp_2_9}"
        assert result_with_radius.lower <= exp_3_1 <= result_with_radius.upper, \
            f"Range {result_with_radius} does not hold e^3.1 = {exp_3_1}"

        # Test exp near the underflow edge: floor must use exp_upper without calling math.exp
        result_negative = functions.exp(Quantity(-800.0, DIMENSIONLESS))
        # e^-800 is a tiny positive number (exact reference by decimal at 60 digits)
        expected_exp_neg800 = float(PyDecimal(-800).exp())
        assert result_negative.lower <= expected_exp_neg800 <= result_negative.upper, \
            f"Range {result_negative} does not hold e^-800 = {expected_exp_neg800}"

    finally:
        functions.math.exp = original_exp
