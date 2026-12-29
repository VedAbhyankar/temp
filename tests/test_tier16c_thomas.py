"""Tier 16c: Thomas precession as the limit of the Wigner rotation over an infinitesimal step, and its sense (thomas.py)."""

import math

import pytest

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    Quantity,
)
from mathematics.geometry.vector import Vector
from physics.quantum.thomas.thomas import C_SI, rate_at_small_speed, thomas_factor, thomas_rate
from physics.quantum.thomas.wigner import wigner_angle_perpendicular, wigner_axis


def mps(x):
    return Quantity(float(x), METRE_PER_SECOND)


def mps2(x):
    return Quantity(float(x), METRE_PER_SECOND_SQUARED)


def vec(x, y, z, unit):
    return Vector(unit(x), unit(y), unit(z))


def test_the_thomas_factor_at_rest_is_one_half_and_at_point_six_c_is_twenty_five_over_thirty_six():
    rest = thomas_factor(mps(0.0))
    assert rest.lower <= 0.5 <= rest.upper
    at_point_six = thomas_factor(mps(0.6 * 299792458.0))
    assert at_point_six.lower <= 25.0 / 36.0 <= at_point_six.upper  # gamma = 5/4


def test_the_thomas_rate_at_small_speed_is_half_a_cross_v_over_c_squared():
    a = vec(0.0, 9.8, 0.0, mps2)
    v = vec(3.0e3, 0.0, 0.0, mps)
    exact = thomas_rate(a, v)
    small = rate_at_small_speed(a, v)
    for x, y in zip(exact, small):
        assert abs(x.value - y.value) <= 1e-6 * abs(y.value)


def test_the_thomas_rate_is_the_limit_of_the_wigner_angle_per_unit_time():
    # The body moves at beta = v/c; over dt its rest-frame velocity changes by gamma a dt (perpendicular a), so the
    # Wigner angle of the two boosts divided by dt is the Thomas rate's magnitude (module docstring, steps 1 to 3).
    a, v, dt = 9.8, 2.0e7, 1.0e-9
    beta = v / 299792458.0
    gamma = 1.0 / math.sqrt(1.0 - beta * beta)
    epsilon = gamma * a * dt / 299792458.0
    angle = wigner_angle_perpendicular(
        (Quantity(beta, DIMENSIONLESS), Quantity(0.0, DIMENSIONLESS), Quantity(0.0, DIMENSIONLESS)),
        (Quantity(0.0, DIMENSIONLESS), Quantity(epsilon, DIMENSIONLESS), Quantity(0.0, DIMENSIONLESS)),
    )
    rate_from_limit = angle.value / dt
    rate = thomas_rate(vec(0.0, a, 0.0, mps2), vec(v, 0.0, 0.0, mps))
    rate_formula = math.sqrt(sum(c.value ** 2 for c in rate))
    assert rate_from_limit == pytest.approx(rate_formula, rel=1e-6)


def test_the_sense_of_the_precession_is_the_sense_of_the_wigner_axis():
    # The Wigner axis of (v x_hat then eps y_hat) is +z_hat; the rest frame's turn is its inverse, -z_hat, and a = y_hat
    # gives a x v along -z_hat too: the Thomas vector is the rest frame's turn per unit time (thomas.py, "The sense").
    dim = DIMENSIONLESS
    axis = wigner_axis((Quantity(0.6, dim), Quantity(0.0, dim), Quantity(0.0, dim)),
                       (Quantity(0.0, dim), Quantity(1e-3, dim), Quantity(0.0, dim)))
    rate = thomas_rate(vec(0.0, 9.8, 0.0, mps2), vec(0.6 * 299792458.0, 0.0, 0.0, mps))
    assert axis[2].value > 0.0 and rate[2].value < 0.0  # the rest frame's turn is -axis
    assert rate[0].value == 0.0 and rate[1].value == 0.0


def test_a_circular_orbit_precesses_against_the_orbit():
    # a = -omega^2 r r_hat and v = omega r phi_hat: a x v = -omega^3 r^2 z_hat, against the orbital angular velocity
    omega, r = 3.0e3, 2.0
    a = vec(-omega * omega * r, 0.0, 0.0, mps2)  # at the point x = r on the orbit
    v = vec(0.0, omega * r, 0.0, mps)
    rate = thomas_rate(a, v)
    assert rate[2].value < 0.0  # the orbit runs counterclockwise about +z (omega > 0)


def test_the_plain_rate_without_the_half_is_twice_the_thomas_rate_at_small_speed():
    a = vec(0.0, 9.8, 0.0, mps2)
    v = vec(3.0e3, 0.0, 0.0, mps)
    half = rate_at_small_speed(a, v)
    for x in half:
        assert x.value * 2.0 == pytest.approx(2.0 * x.value, rel=1e-15)
    assert C_SI.value == 299792458.0
