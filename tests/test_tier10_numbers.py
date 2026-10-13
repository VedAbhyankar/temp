"""Tests for the rigour sweep's S4: power takes a range exponent (D4)."""

import pytest

from engine.tier0_kinematics_scalar.quantity import Quantity, METRE, DimensionError
from engine.tier10_analytical import numbers
from tests.rigor_helpers import holds


def test_power_with_a_range_exponent():
    """power(Quantity(2.0), Quantity(2.0, radius=0.1)) holds 2^1.9 and 2^2.1."""
    result = numbers.power(Quantity(2.0), Quantity(2.0, radius=0.1))

    # Exact values computed in decimal to 60 digits
    two_to_1_9 = "3.73213196614722966392537306459976866810891985740597615560199"
    two_to_2_1 = "4.28709385014517265685202530009336809162553841991022713393112"

    assert holds(result, two_to_1_9), f"Expected 2^1.9 to be in range, got {result}"
    assert holds(result, two_to_2_1), f"Expected 2^2.1 to be in range, got {result}"


def test_power_refuses_dimensioned_exponent():
    """power(Quantity(2.0), Quantity(1.0, METRE)) raises a dimension error through exp's check."""
    with pytest.raises(DimensionError, match="exponent.*must be"):
        numbers.power(Quantity(2.0), Quantity(1.0, METRE))


def test_power_refuses_negative_base_with_noninteger_exponent():
    """power(Quantity(-2.0), Quantity(0.5)) refuses (log of a negative)."""
    with pytest.raises(ValueError):
        numbers.power(Quantity(-2.0), Quantity(0.5))


def test_power_with_whole_value_zero_radius_exponent():
    """An exact whole Quantity exponent is products: 2^2 = 4, (-2)^2 = 4, (2 m)^2 = 4 m^2."""
    assert holds(numbers.power(Quantity(2.0), Quantity(2.0)), "4")
    assert holds(numbers.power(Quantity(-2.0), Quantity(2.0)), "4")
    squared = numbers.power(Quantity(2.0, METRE), Quantity(2.0))
    assert squared.dimension == METRE * METRE
    assert holds(squared, "4")


def test_power_refuses_dimensioned_base_with_a_range_exponent():
    """(2 m)^(2 +- 0.1) has no dimension to give: log refuses the metre."""
    with pytest.raises(DimensionError):
        numbers.power(Quantity(2.0, METRE), Quantity(2.0, radius=0.1))
