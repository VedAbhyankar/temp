"""Tier 17a, slice 24: K_1 by its integral representation, against its own step, the large-x asymptotic
series and its small-x pole (engine/tier17a_fields/bessel.py, A17a.2).
"""

import math

import pytest

from engine.tier17a_fields.bessel import k1, k1_asymptotic


@pytest.mark.parametrize("x", [1e-3, 0.3, 2.0, 10.0])
def test_k1_does_not_depend_on_its_step_beyond_the_trapezoid_estimate(x):
    coarse = k1(x)
    fine = k1(x, step=0.05)
    assert abs(coarse - fine) <= 1e-13 * abs(fine)


def test_k1_at_large_x_agrees_with_its_asymptotic_series_to_the_order_of_the_next_term():
    # the next term of the series is about 0.1025 / x^3 = 3.8e-6 relative at x = 30
    x = 30.0
    assert abs(k1(x) / k1_asymptotic(x) - 1.0) < 1e-5


@pytest.mark.parametrize("x", [100.0, 200.0, 400.0])
def test_k1_at_large_x_keeps_its_accuracy_where_a_fixed_step_would_lose_it(x):
    # at a fixed step 0.1 the relative error was 2e-9 at x = 100 and 1e-2 at x = 400 (review); with the step shrunk
    # above x = 28, K_1 agrees with the asymptotic series to its next term, 0.1025 / x^3 (1e-7 at x = 100)
    assert abs(k1(x) / k1_asymptotic(x) - 1.0) < 0.2 / x**3


def test_x_times_k1_goes_to_one_as_x_goes_to_zero():
    # K_1(x) = 1/x + (x/2)(ln(x/2) + gamma - 1/2) + ..., so x K_1 - 1 is about 5e-8 at x = 1e-4
    x = 1e-4
    assert abs(x * k1(x) - 1.0) < 1e-6


def test_k1_is_decreasing_and_positive_for_large_x():
    values = [k1(x) for x in (1.0, 2.0, 4.0, 8.0)]
    assert all(v > 0.0 for v in values)
    assert all(a > b for a, b in zip(values, values[1:]))
    assert math.isfinite(k1(700.0)) and k1(800.0) == 0.0


def test_k1_at_zero_or_below_is_refused_by_assumption_a17a_2():
    for x in (0.0, -1.0):
        with pytest.raises(ValueError, match="A17a.2"):
            k1(x)
