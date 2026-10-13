"""Tier 11a: atan2 with proven ranges (functions.py), against values computed to 60 digits."""

from decimal import Decimal, localcontext

import pytest

from engine.tier0_kinematics_scalar.quantity import IndeterminateError, Quantity
from engine.tier11a_charge import functions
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
