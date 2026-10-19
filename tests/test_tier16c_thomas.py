"""Tier 16c: Thomas precession as the limit of the Wigner rotation over an infinitesimal step (thomas.py)."""

import math

import pytest

from engine.tier16c_thomas.thomas import C_SI, thomas_factor, thomas_rate, thomas_rate_small_speed
from engine.tier16c_thomas.wigner import wigner_angle_perpendicular


def test_the_thomas_factor_at_rest_is_one_half_and_at_point_six_c_is_twenty_five_over_thirty_six():
    assert thomas_factor(0.0) == pytest.approx(0.5, rel=1e-15)
    assert thomas_factor(0.6 * C_SI) == pytest.approx(25.0 / 36.0, rel=1e-12)  # gamma = 5/4


def test_the_thomas_rate_at_small_speed_is_half_a_cross_v_over_c_squared():
    a, v = (0.0, 9.8, 0.0), (3.0e3, 0.0, 0.0)
    exact = thomas_rate(a, v)
    small = thomas_rate_small_speed(a, v)
    for x, y in zip(exact, small):
        assert x == pytest.approx(y, rel=1e-6, abs=1e-30)


def test_the_thomas_rate_is_the_limit_of_the_wigner_angle_per_unit_time():
    # The body moves at beta = v/c; over dt its rest-frame velocity changes by gamma a dt (perpendicular a), so the
    # Wigner angle of the two boosts divided by dt is the Thomas rate's magnitude (module docstring, steps 1 to 3).
    a, v, dt = 9.8, 2.0e7, 1.0e-9
    beta = v / C_SI
    gamma = 1.0 / math.sqrt(1.0 - beta * beta)
    epsilon = gamma * a * dt / C_SI
    theta = wigner_angle_perpendicular((beta, 0.0, 0.0), (0.0, epsilon, 0.0))
    rate_from_limit = theta / dt
    rate_formula = math.hypot(*thomas_rate((0.0, a, 0.0), (v, 0.0, 0.0)))
    assert rate_from_limit == pytest.approx(rate_formula, rel=1e-6)

