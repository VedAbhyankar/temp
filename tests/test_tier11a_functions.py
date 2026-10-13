"""Tier 11a: elementary functions with proven ranges (functions.py)."""

import pytest
from decimal import Decimal, getcontext

from engine.tier0_kinematics_scalar.quantity import Quantity, IndeterminateError
from engine.tier11a_charge import functions
from tests.rigor_helpers import holds

# Set decimal precision high for exact computations
getcontext().prec = 100


def test_atan2_refuses_across_the_cut():
    """atan2(Quantity(-1e-12, radius=1e-10), Quantity(-1.0)) should raise IndeterminateError.

    The range [-1e-12 - 1e-10, -1e-12 + 1e-10] crosses y = 0, so atan2 cannot
    determine a single angle near the negative x axis.
    """
    y = Quantity(-1e-12, radius=1e-10)
    x = Quantity(-1.0)
    with pytest.raises(IndeterminateError):
        functions.atan2(y, x)


def test_atan2_at_negative_x_axis_positive_half():
    """atan2(Quantity(0.0), Quantity(-1.0)) should hold π."""
    y = Quantity(0.0)
    x = Quantity(-1.0)
    result = functions.atan2(y, x)
    # atan2(0, -1) should return π
    pi_str = "3.1415926535897932384626433832795028841971693993751058209749445923078164062862089986280348253421170679821480865132823066470938446095505822317253594081284811174502841027019385211055596446229489549303819"
    assert holds(result, pi_str), f"Expected atan2(0, -1) to hold π, got {result}"


def test_atan2_negative_x_positive_y():
    """atan2(Quantity(1e-3), Quantity(-1.0)) should hold π - atan(1e-3)."""
    y = Quantity(1e-3)
    x = Quantity(-1.0)
    result = functions.atan2(y, x)

    # Compute π - atan(1e-3) using the engine's functions
    atan_val = functions.atan(Quantity(1e-3))
    expected = functions.PI - atan_val

    # Check that result's range holds the expected value
    assert holds(result, str(Decimal(expected.value))), f"Expected atan2(1e-3, -1.0) to be close to {expected}, got {result}"


def test_atan2_negative_x_negative_y():
    """atan2(Quantity(-1e-3), Quantity(-1.0)) should hold -π + atan(1e-3)."""
    y = Quantity(-1e-3)
    x = Quantity(-1.0)
    result = functions.atan2(y, x)

    # Compute -π + atan(1e-3) using the engine's functions
    atan_val = functions.atan(Quantity(1e-3))
    expected = -functions.PI + atan_val

    # Check that result's range holds the expected value
    assert holds(result, str(Decimal(expected.value))), f"Expected atan2(-1e-3, -1.0) to be close to {expected}, got {result}"
