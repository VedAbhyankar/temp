"""Tier 5 - the tides: the Moon's and the Sun's pull at a point of the Earth less their pull at
its centre, its leading term 2 G M r / d^3 along the line and -G M r / d^3 across it within a
proven remainder, and Newton's equilibrium tide, 0.535 m from the Moon and 0.246 m from the Sun
(A5.41, A5.42)."""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, agrees, decimal
from engine.tier1_vectors.angles import degrees
from engine.tier1_vectors.vector import Vector2
from engine.tier5_gravitation import tides
from engine.tier5_gravitation.units import EARTH_GM, EARTH_RADIUS, MOON_GM, SUN_GM

ZERO = 0.0 * METRE
CENTRE = Vector2(ZERO, ZERO)
MOON_D = decimal("384400000", METRE)
SUN_D = decimal("149597870700", METRE)


def _within(exact, leading, bound):
    """Each axis of exact - leading lies within the bound, ranges included."""
    for axis in range(2):
        gap = exact[axis] - leading[axis]
        assert abs(gap).lower <= bound.upper


@pytest.mark.parametrize("gm, d", [(MOON_GM, MOON_D), (SUN_GM, SUN_D)])
def test_the_tide_is_two_pulls_apart_and_its_leading_term_agrees_within_the_bound(gm, d):
    source = Vector2(d, ZERO)
    bound = tides.remainder_bound(gm, d, EARTH_RADIUS)
    under = Vector2(EARTH_RADIUS, ZERO)
    across = Vector2(ZERO, EARTH_RADIUS)
    for point in (under, Vector2(-EARTH_RADIUS, ZERO), across):
        exact = tides.tidal_acceleration(gm, source, CENTRE, point)
        _within(exact, tides.leading_term(gm, source, CENTRE, point), bound)
    # Along the line 2 G M r / d^3 toward the source; across it G M r / d^3 inward.
    along = tides.leading_term(gm, source, CENTRE, under)[0]
    inward = tides.leading_term(gm, source, CENTRE, across)[1]
    assert agrees(along, 2.0 * gm * EARTH_RADIUS / (d * d * d))
    assert agrees(inward, -(gm * EARTH_RADIUS) / (d * d * d))
    # The Moon's: 1.1278e-6 m/s^2 exact under it, 1.0999e-6 leading, 2.92e-8 the bound.
    if gm is MOON_GM:
        assert 1.127e-6 < tides.tidal_acceleration(gm, source, CENTRE, under)[0].value < 1.128e-6
        assert 2.92e-8 < bound.value < 2.93e-8


def test_under_an_inverse_cube_the_leading_term_is_three_to_one_and_agrees_within_the_bound():
    source = Vector2(MOON_D, ZERO)
    bound = tides.remainder_bound(MOON_GM, MOON_D, EARTH_RADIUS, power=3)
    under, across = Vector2(EARTH_RADIUS, ZERO), Vector2(ZERO, EARTH_RADIUS)
    for point in (under, across):
        exact = tides.tidal_acceleration(MOON_GM, source, CENTRE, point, power=3)
        _within(exact, tides.leading_term(MOON_GM, source, CENTRE, point, power=3), bound)
    along = tides.leading_term(MOON_GM, source, CENTRE, under, power=3)[0]
    inward = tides.leading_term(MOON_GM, source, CENTRE, across, power=3)[1]
    assert agrees(along / inward, decimal("-3", DIMENSIONLESS))


def test_a_point_as_far_out_as_the_source_is_refused():
    source = Vector2(EARTH_RADIUS, ZERO)
    with pytest.raises(ValueError):
        tides.tidal_acceleration(MOON_GM, source, CENTRE, Vector2(ZERO, EARTH_RADIUS))
    with pytest.raises(ValueError):
        tides.remainder_bound(MOON_GM, EARTH_RADIUS, EARTH_RADIUS)
    with pytest.raises(ValueError):
        tides.equilibrium_range(MOON_GM, EARTH_RADIUS, EARTH_GM, EARTH_RADIUS)


def test_newtons_equilibrium_tide_is_0_535_m_from_the_moon_and_0_246_m_from_the_sun():
    moon = tides.equilibrium_range(MOON_GM, MOON_D, EARTH_GM, EARTH_RADIUS)
    sun = tides.equilibrium_range(SUN_GM, SUN_D, EARTH_GM, EARTH_RADIUS)
    assert 0.5351 < moon.lower and moon.upper < 0.5352
    assert 0.2457 < sun.lower and sun.upper < 0.2458
    assert 0.4592 < (sun / moon).lower and (sun / moon).upper < 0.4593
    # The general law's (3/2)(M/M_E) R^4 / d^3, from the potential's first term.
    r4 = EARTH_RADIUS * EARTH_RADIUS * EARTH_RADIUS * EARTH_RADIUS
    assert agrees(moon, 1.5 * (MOON_GM / EARTH_GM) * r4 / (MOON_D * MOON_D * MOON_D))
    # Newton's force to move the sea, over gravity: the Sun's 1 to 1.296e7, his 12868200.
    ratio = 1.0 / tides.newtons_force(SUN_GM, SUN_D, EARTH_GM, EARTH_RADIUS)
    assert 1.2961e7 < ratio.value < 1.2962e7


def test_spring_and_neap_ranges_are_the_sum_and_difference():
    moon = tides.equilibrium_range(MOON_GM, MOON_D, EARTH_GM, EARTH_RADIUS)
    sun = tides.equilibrium_range(SUN_GM, SUN_D, EARTH_GM, EARTH_RADIUS)
    one, none = decimal("1", DIMENSIONLESS), decimal("0", DIMENSIONLESS)
    spring = tides.combined_range(moon, sun, one)
    neap = tides.combined_range(moon, sun, none)
    assert agrees(spring, moon + sun) and agrees(neap, moon - sun)
    assert 2.698 < (spring / neap).lower and (spring / neap).upper < 2.699


def test_the_range_at_a_latitude_is_cos_squared_of_the_equators():
    moon = tides.equilibrium_range(MOON_GM, MOON_D, EARTH_GM, EARTH_RADIUS)
    eastport = tides.local_range(moon, degrees(decimal("44.90461", DIMENSIONLESS)))
    assert 0.2684 < eastport.lower and eastport.upper < 0.2686
    assert agrees(tides.local_range(moon, decimal("0", DIMENSIONLESS)), moon)
    with pytest.raises(ValueError):
        tides.local_range(moon, decimal("1.6", DIMENSIONLESS))


def _hansen(e, n=4096):
    """X(e) by the trapezoid rule over the true anomaly f, exact to rounding for a periodic
    smooth integrand: (1 / 2 pi) the integral of (a / d)^3 cos(2 f - 2 M) dM, with
    dM = (d / a)^2 df / sqrt(1 - e^2) and a / d = (1 + e cos f) / (1 - e^2)."""
    total = 0.0
    root = math.sqrt(1.0 - e * e)
    for k in range(n):
        f = 2.0 * math.pi * k / n
        big_e = 2.0 * math.atan(math.sqrt((1.0 - e) / (1.0 + e)) * math.tan(f / 2.0))
        mean = big_e - e * math.sin(big_e)
        total += (1.0 + e * math.cos(f)) / (1.0 - e * e) * math.cos(2.0 * f - 2.0 * mean)
    return total / (n * root)


@pytest.mark.parametrize("e", ["0.0549", "0.0167", "0.09"])
def test_the_main_lines_series_in_e_holds_hansens_coefficient(e):
    found = tides.main_line(decimal(e, DIMENSIONLESS))
    assert found.lower <= _hansen(float(e)) <= found.upper


def test_s2_over_m2_of_the_equilibrium_constituents_is_0_464():
    # A5.42: each constituent at its mean distance, times its main line's share; the Moon's
    # orbit tilted 5.145 degrees to the ecliptic, e 0.0549, the Earth's e 0.0167.
    moon = tides.equilibrium_range(MOON_GM, MOON_D, EARTH_GM, EARTH_RADIUS)
    sun = tides.equilibrium_range(SUN_GM, SUN_D, EARTH_GM, EARTH_RADIUS)
    m2 = moon * tides.main_line(decimal("0.0549", DIMENSIONLESS),
                                degrees(decimal("5.145", DIMENSIONLESS)))  # fmt: skip
    s2 = sun * tides.main_line(decimal("0.0167", DIMENSIONLESS))
    assert 0.4642 < (s2 / m2).lower and (s2 / m2).upper < 0.4643
    with pytest.raises(ValueError):
        tides.main_line(decimal("0.2", DIMENSIONLESS))  # A5.42: the series is for small e
