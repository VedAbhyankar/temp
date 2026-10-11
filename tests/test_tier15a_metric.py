"""Tier 15a: the weak-field metric of a static potential, its weak-field edge, its source, and its
flat limit, which is Tier 13b's Minkowski metric."""

import pytest

from engine.tier0_kinematics_scalar.quantity import METRE, SECOND, Quantity, decimal
from engine.tier5_gravitation import gravity
from engine.tier5_gravitation.units import EARTH_GM, EARTH_RADIUS, G
from engine.tier13b_relativity import spacetime
from engine.tier13b_relativity.spacetime import C
from engine.tier15a_clocks_in_gravity.metric import (
    POTENTIAL,
    metric_components,
    newtonian_potential,
)


def test_the_weak_field_refuses_a_potential_at_half_c_squared():
    """A15a.1: at Φ = -c^2/2 the metric's 1 + 2Φ/c^2 vanishes; the engine refuses it."""
    at_the_edge = Quantity(-0.5 * C.value * C.value, POTENTIAL)
    with pytest.raises(ValueError, match="A15a.1"):
        metric_components(at_the_edge)
    inside = Quantity(-0.4 * C.value * C.value, POTENTIAL)
    g_tt, _ = metric_components(inside)
    assert abs(g_tt.value + 0.2) < 1e-15  # -(1 - 0.8) = -0.2


def test_the_flat_metric_is_tier_13b_at_zero_potential():
    """A15a.1: at Φ = 0 the metric is Tier 13b's, and its interval is Minkowski's, to rounding."""
    g_tt, g_xx = metric_components(Quantity(0.0, POTENTIAL))
    assert g_tt.value == -1.0 and g_xx.value == 1.0
    dt, dx = decimal("3e-9", SECOND), decimal("0.7", METRE)
    flat = spacetime.interval(
        spacetime.event(0.0 * SECOND, 0.0 * METRE), spacetime.event(dt, dx)
    )
    weak = g_tt.value * (C.value * dt.value) ** 2 + g_xx.value * dx.value ** 2
    assert abs(flat.value - weak) <= 1e-12 * abs(flat.value)


def test_the_potential_of_the_earth_matches_tier_5_rise():
    """A15a.2: Φ = -G M / r, so the rise from the surface to 22.5 m above it is Tier 5's rise."""
    r1 = EARTH_RADIUS
    r2 = EARTH_RADIUS + decimal("22.5", METRE)
    rise = newtonian_potential(EARTH_GM, r2) - newtonian_potential(EARTH_GM, r1)
    mass = EARTH_GM / G  # the mass Tier 5's G gives the Earth, in kilograms
    tier5 = gravity.potential_rise(mass, r1, r2)
    assert abs(rise.value - tier5.value) <= 1e-9 * abs(tier5.value)


def test_a_potential_at_zero_distance_is_refused():
    """A15a.2: the source is a point at the origin, and a distance from it is above zero."""
    with pytest.raises(ValueError, match="A15a.2"):
        newtonian_potential(EARTH_GM, Quantity(0.0, METRE))
