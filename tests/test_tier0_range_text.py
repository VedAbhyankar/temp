"""Tier 0's text for a range that holds zero: a range wider than its midpoint is written as the
bound it proves, |x| ≤ r, so that a loose range cannot pass as a zero (owner note 42)."""

import pytest

from engine.tier0_kinematics_scalar.quantity import METRE, Quantity
from engine.tier1_vectors.vector import Vector2
from range_checks import assert_zero_within


def test_the_owner_example_is_written_as_its_bound():
    x = Quantity(1.38778e-17, METRE, 1.2e-05)
    assert format(x) == "|x| ≤ 1.3e-05 m"
    assert str(x) == "|x| ≤ 1.3e-05 m"


def test_a_range_holding_zero_with_a_zero_midpoint_is_written_as_its_bound():
    assert str(Quantity(0.0, METRE, 1e-05)) == "|x| ≤ 1.1e-05 m"
    assert str(Quantity(-1.0e-17, METRE, 1.2e-05)) == "|x| ≤ 1.3e-05 m"


def test_a_range_without_zero_is_written_as_before():
    assert str(Quantity(2.0, METRE, 0.5)) == "2 ± 0.5 m"
    assert str(Quantity(-3.0, METRE, 0.5)) == "-3 ± 0.5 m"


def test_a_range_touching_zero_keeps_its_midpoint():
    # the midpoint is as large as the half-width: the range is [0, 2], and hides nothing
    assert str(Quantity(1.0, METRE, 1.0)) == "1 ± 1 m"


def test_an_exact_zero_is_written_as_zero():
    assert str(Quantity(0.0, METRE)) == "0 m"


def test_a_vector_writes_each_component_with_its_own_range():
    v = Vector2(Quantity(1.0, METRE, 0.0), Quantity(1.38778e-17, METRE, 1.2e-05))
    assert str(v) == "(1, |x| ≤ 1.3e-05) m"


def test_a_vector_with_no_hidden_zero_keeps_its_shared_spread():
    v = Vector2(Quantity(1.0, METRE, 0.5), Quantity(2.0, METRE, 0.25))
    assert str(v) == "(1, 2) ± 0.5 m"


def test_a_zero_asserted_with_a_loose_bound_fails_against_the_scale():
    # a value of 1.4e-17 m is zero to 1e-12 m of a 0.022 T field; the owner's bound of 1.2e-5 m
    # is not within a millionth of that scale, so the assertion must refuse it
    value = Quantity(1.38778e-17, METRE, 1.2e-05).value
    assert_zero_within(value, 1e-12, 0.022, 1e-6)
    with pytest.raises(AssertionError, match="1.2e-05"):
        assert_zero_within(value, 1.2e-05, 0.022, 1e-6)
