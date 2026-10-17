"""Tier 15a: a clock's rate at rest, the first-order redshift and their bounds, the exact Schwarzschild
rate beside the weak field, and the proper time along a path with its estimated truncation."""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, SECOND, Quantity, decimal
from engine.tier1_vectors.vector import Vector2
from engine.tier5_gravitation.units import EARTH_GM, EARTH_RADIUS
from engine.tier13b_relativity.spacetime import C
from engine.tier15a_clocks_in_gravity import clocks, metric
from engine.tier15a_clocks_in_gravity.schwarzschild import schwarzschild_rate

POUND_REBKA_BOTH_WAYS, POUND_REBKA_SIGMA = 5.13e-15, 0.51e-15  # PRL 4, 337 (1960), both ways
HARVARD_TOWER = decimal("22.5", METRE)


def _potential(fraction):
    """A potential Φ = fraction × c^2, a plain weak-field value for the bound tests."""
    return Quantity(fraction * C.value * C.value, metric.POTENTIAL)


def test_the_first_order_rate_lies_within_its_bound():
    """A15a.3: |√(1 + 2u) - (1 + u)| <= (u^2/2)(1 - 2|u|)^(-3/2) at the Earth's surface and at u = -0.1."""
    for fraction in (-0.1, -6.96e-10):
        phi = _potential(fraction)
        exact = clocks.rate_at_rest(phi).value
        first = 1.0 + fraction
        bound = clocks.rate_truncation(phi)
        assert abs(exact - first) <= bound
    surface = metric.newtonian_potential(EARTH_GM, EARTH_RADIUS)
    assert abs(clocks.rate_at_rest(surface).value - (1.0 + surface.value / (C.value ** 2))) <= (
        clocks.rate_truncation(surface)
    )


def test_the_first_order_ratio_lies_within_its_bound():
    """A15a.3: the exact ratio of two clocks differs from 1 + Δu by at most the stated bound."""
    phi_1, phi_2 = _potential(-0.1), _potential(-0.05)
    rate_1 = math.sqrt(1.0 + 2.0 * -0.1)  # 0.894427
    rate_2 = math.sqrt(1.0 + 2.0 * -0.05)  # 0.948683
    exact = rate_2 / rate_1
    first = clocks.clock_rate_ratio(phi_1, phi_2).value
    assert abs(exact - first) <= clocks.clock_rate_ratio_bound(phi_1, phi_2)


def test_the_pound_rebka_shift_agrees_with_the_measurement_at_the_harvard_tower():
    """A15a.2, A15a.3: (Φ_top - Φ_bottom)/c^2 = G M (1/R - 1/(R + h))/c^2 ~ g h / c^2 = 2.46 × 10^-15."""
    bottom = metric.newtonian_potential(EARTH_GM, EARTH_RADIUS)
    top = metric.newtonian_potential(EARTH_GM, EARTH_RADIUS + HARVARD_TOWER)
    shift = clocks.clock_rate_shift(bottom, top).value
    assert abs(shift - 2.46e-15) < 0.01e-15  # the printed prediction, to two figures
    assert abs(2.0 * shift - POUND_REBKA_BOTH_WAYS) < 3 * POUND_REBKA_SIGMA  # within 3σ (A0.40)


def test_the_path_integral_refuses_an_odd_count_of_panels():
    """A15a.4: Simpson's rule needs an even count of panels; an odd count is refused."""
    still = lambda t: (Vector2(EARTH_RADIUS, 0.0 * METRE), Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND))
    with pytest.raises(ValueError, match="A15a.4"):
        clocks.proper_time_along(EARTH_GM, still, 0.0 * SECOND, decimal("1", SECOND), panels=3)


def test_a_circular_orbit_clock_runs_at_one_rate_with_a_zero_estimate():
    """A15a.4: along a circular orbit the integrand is constant, so Simpson's sum is exact: the
    proper time is the rate times the time, and the estimate of the truncation is zero to rounding."""
    radius = decimal("2.656175e7", METRE)
    speed = (EARTH_GM / radius).value ** 0.5
    orbit = lambda t: (
        Vector2(radius, 0.0 * METRE),
        Vector2(0.0 * METRE_PER_SECOND, decimal(repr(speed), METRE_PER_SECOND)),
    )
    day = decimal("86400", SECOND)
    tau = clocks.proper_time_along(EARTH_GM, orbit, 0.0 * SECOND, day, panels=64)
    phi = metric.newtonian_potential(EARTH_GM, radius)
    expected = clocks.rate_at_rest(phi).value * 86400.0 * (1.0 - speed * speed / (2.0 * C.value ** 2))
    assert abs(tau.value - expected) < 1e-9  # within a nanosecond of the day
    assert tau.upper - tau.lower < 1e-9  # the range is the rounding alone, a fraction of a nanosecond


def test_a_falling_clock_lies_within_the_proven_bound_of_its_path_integral():
    """A15a.4: a clock rising straight up at 8 km/s for 800 s. With g = (1 + 2u) - (1 - 2u) β^2 and
    u = -k/r, k = G M/c^2, the integrand's second derivative is g''/(2√g) - g'^2/(4 g^(3/2)), with
    |g'| <= 2(1 + β^2) k v/R^2 and |g''| <= 4(1 + β^2) k v^2/R^3 on r >= R. That bound M, given to
    the path integral, makes its range proven; 4 panels' range holds 2048 panels' range."""
    v, span = 8000.0, 800.0
    k = EARTH_GM.upper / C.value ** 2
    beta_squared = v * v / C.value ** 2
    radius = EARTH_RADIUS.value
    g_min = 1.0 - beta_squared - 2.0 * (1.0 + beta_squared) * k / radius
    g_1 = 2.0 * (1.0 + beta_squared) * k * v / radius ** 2
    g_2 = 4.0 * (1.0 + beta_squared) * k * v * v / radius ** 3
    bound = 1.01 * (g_2 / (2.0 * g_min ** 0.5) + g_1 * g_1 / (4.0 * g_min ** 1.5))
    curvature = Quantity(bound, clocks.CURVATURE)
    speed = decimal("8000", METRE_PER_SECOND)
    rising = lambda t: (Vector2(EARTH_RADIUS + speed * t, 0.0 * METRE), Vector2(speed, 0.0 * METRE_PER_SECOND))
    end = decimal("800", SECOND)
    coarse = clocks.proper_time_along(EARTH_GM, rising, 0.0 * SECOND, end, panels=4, curvature=curvature)
    fine = clocks.proper_time_along(EARTH_GM, rising, 0.0 * SECOND, end, panels=2048, curvature=curvature)
    assert coarse.lower <= fine.lower and fine.upper <= coarse.upper
    assert (2.0 / 9.0) * span * 200.0 ** 2 * bound <= coarse.radius  # the bound is in the range


def test_the_exact_schwarzschild_rate_equals_the_weak_field_rate_to_the_bound():
    """A15a.1, A15a.3: √(1 - r_s/r) and √(1 + 2Φ/c^2) are one function of r for Φ = -G M / r."""
    for radius in (EARTH_RADIUS, EARTH_RADIUS * 1.5):
        exact = schwarzschild_rate(EARTH_GM, radius).value
        weak = clocks.rate_at_rest(metric.newtonian_potential(EARTH_GM, radius)).value
        assert abs(exact - weak) <= 1e-15
