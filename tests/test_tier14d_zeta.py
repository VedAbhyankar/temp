"""Tier 14d, slice 7: the Riemann zeta function at 3/2 and 3 with a proven enclosure (zeta.py).

The standard values are the printed ones of Sprague's and Zucker's tables; zeta(2) = pi^2 / 6 is exact.
"""

import math

import pytest

from engine.tier14d_statistics.zeta import zeta_enclosure, zeta_three, zeta_three_halves

ZETA_THREE_HALVES = 2.612375348685488
ZETA_THREE = 1.2020569031595942
ZETA_TWO = math.pi**2 / 6


def test_the_enclosure_of_zeta_three_halves_contains_its_standard_value():
    z = zeta_three_halves()
    assert z.lower <= ZETA_THREE_HALVES <= z.upper
    assert abs(z.value - ZETA_THREE_HALVES) < 1e-7


def test_the_enclosure_of_zeta_three_halves_is_narrower_than_a_few_times_its_tail():
    z = zeta_three_halves()
    assert z.upper - z.lower < 1e-7  # the tail's width is about N^(-3/2) = 3.2e-8 at 1e5 terms


def test_the_enclosure_of_zeta_three_contains_its_standard_value_at_one_part_in_1e9():
    z = zeta_three()
    assert z.lower <= ZETA_THREE <= z.upper
    assert z.upper - z.lower < 1e-8


def test_the_enclosure_of_zeta_two_contains_pi_squared_over_six():
    z = zeta_enclosure(2.0, terms=2000)
    assert z.lower <= ZETA_TWO <= z.upper


def test_zeta_is_refused_for_an_exponent_that_is_not_an_integer_or_half_integer_above_one():
    with pytest.raises(ValueError, match="integer or half-integer above 1"):
        zeta_enclosure(2.3)
    with pytest.raises(ValueError, match="integer or half-integer above 1"):
        zeta_enclosure(1.0)


def test_zeta_is_refused_when_the_terms_would_leave_the_integer_powers_inexact():
    with pytest.raises(ValueError, match="integer powers exact"):
        zeta_enclosure(3.0, terms=2_000_000)
