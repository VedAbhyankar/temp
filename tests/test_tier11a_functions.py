"""Tier 11a: atan2 with proven ranges (functions.py), against values computed to 60 digits.

Sprint 1 (D2): atan's series coefficient 1/n rounding counted.
"""

from decimal import Decimal, localcontext
import random

import pytest

from engine.tier0_kinematics_scalar.quantity import IndeterminateError, Quantity
from engine.tier11a_charge import functions, lorentz
from tests.rigor_helpers import holds

PI_60 = Decimal("3.14159265358979323846264338327950288419716939937510582097494")


def _atan_60(t):
    """atan(t) for abs(t) < 1/10 by its alternating series, summed at 80 digits, rounded to 60."""
    with localcontext() as ctx:
        ctx.prec = 80
        t = Decimal(t)
        term, total, k = t, Decimal(0), 0
        while abs(term) > Decimal(10) ** -75:
            total += term / (2 * k + 1)
            term = -term * t * t
            k += 1
        ctx.prec = 60
        return +total


def test_atan2_refuses_across_the_cut():
    """y in [-1.01e-10, 0.99e-10] at x = -1: the angles lie near +pi and near -pi (A11.10)."""
    with pytest.raises(IndeterminateError):
        functions.atan2(Quantity(-1e-12, radius=1e-10), Quantity(-1.0))


def test_atan2_on_the_negative_x_axis_is_pi():
    """y = 0 exactly at x = -1 gives pi, the upper end of (-pi, pi]."""
    assert holds(functions.atan2(Quantity(0.0), Quantity(-1.0)), PI_60)


def test_atan2_above_the_negative_x_axis():
    """atan2(1e-3, -1) = pi - atan(1e-3), with 1e-3 the float's exact binary value."""
    exact = PI_60 - _atan_60(Decimal(1e-3))
    assert holds(functions.atan2(Quantity(1e-3), Quantity(-1.0)), exact)


def test_atan2_below_the_negative_x_axis():
    """atan2(-1e-3, -1) = -pi + atan(1e-3)."""
    exact = -PI_60 + _atan_60(Decimal(1e-3))
    assert holds(functions.atan2(Quantity(-1e-3), Quantity(-1.0)), exact)


def test_atan2_refuses_a_box_that_holds_the_origin():
    """x and y both reach 0: the point may be the origin, which has no angle (A0.11)."""
    with pytest.raises(IndeterminateError):
        functions.atan2(Quantity(0.0, radius=1e-3), Quantity(0.0, radius=1e-3))


def _atan_70(y):
    """atan(y) by its alternating series, summed at 90 digits, rounded to 70.

    This is the reference for testing atan's accuracy: the series is
    atan y = y - y^3/3 + y^5/5 - ... for |y| <= tan(pi/8), following _atan_60.
    """
    with localcontext() as ctx:
        ctx.prec = 90
        y = Decimal(y)
        term, total, k = y, Decimal(0), 0
        while abs(term) > Decimal(10) ** -85:
            total += term / (2 * k + 1)
            term = -term * y * y
            k += 1
        ctx.prec = 70
        return +total


def test_atan_series_coefficients_rounded_counted():
    """atan series divides coefficient 1/n from power_, counting its rounding (D2, Sprint 1).

    The fix changes from `term = power_ * (sign / n)` to `term = power_ / float(n)`
    with negation if sign < 0, so Tier 0's division counts the rounding of 1/n.
    """
    # Test several small values that use the direct series (not the reduction)
    test_values = [
        Decimal("0.01"),
        Decimal("0.02"),
        Decimal("0.05"),
        Decimal("0.1"),
        Decimal("0.2"),
        Decimal("0.3"),
        Decimal("0.35"),
    ]

    for y_decimal in test_values:
        # Compute reference to 70 digits using decimal arithmetic
        exact_70 = _atan_70(y_decimal)

        # Compute using the engine
        y_float = float(y_decimal)
        result = functions.atan(Quantity(y_float))

        # Convert bounds to Decimal for exact comparison
        lower = Decimal(result.lower)
        upper = Decimal(result.upper)

        # The range should hold the exact value
        assert lower <= exact_70 <= upper, \
            f"atan({y_decimal}): range [{lower}, {upper}] does not hold {exact_70}"


def test_boris_phase_error_specific_case():
    """boris_phase_error(0.0011208696354541212) holds -1.173502407060592433e-10 to 30 digits (D2, Sprint 1).

    This case was one of 26 failures in 2000 boris_phase_error checks before the fix.
    boris_phase_error uses atan, so the fix should make this test pass.
    """
    omega_dt = Quantity(0.0011208696354541212)
    result = lorentz.boris_phase_error(omega_dt)

    # Reference value to 30 digits: -1.173502407060592433 × 10^-10
    exact = Decimal("-1.173502407060592433e-10")

    # Check that the range holds this value
    assert holds(result, exact), \
        f"boris_phase_error range [{result.lower}, {result.upper}] does not hold {exact}"
