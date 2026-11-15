"""Tier 15c's assumptions A15c.1 to A15c.4 (physics/assumptions/tier15c.py): each check is refused
by name, and the registry names the four in order."""

import pytest

from physics.assumptions import tier15c as assumptions
from physics.relativity.general import shapiro

GM = shapiro.GM_SUN
C = shapiro.C_SPEED
R_SUN = shapiro.R_SUN
AU = shapiro.AU
B, R_E, R_P = 1.6 * R_SUN, AU, 6.0 * AU


def test_a_static_spherical_mass_must_have_a_positive_gm():
    with pytest.raises(ValueError, match=r"A15c\.1"):
        shapiro._rs(0.0, C)


def test_a_ray_below_capture_is_refused_by_the_exact_field():
    rs = 2.0 * GM / (C * C)
    with pytest.raises(ValueError, match=r"A15c\.2"):
        shapiro.turning_bracket(GM, 2.0 * rs, C)  # 2 r_s < (3√3/2) r_s ≈ 2.598 r_s


def test_the_closed_form_refuses_a_nonpositive_baseline_or_impact_parameter():
    with pytest.raises(ValueError, match=r"A15c\.3"):
        shapiro.closed_form_round_trip(GM, R_E, R_P, 0.0, C)


def test_an_endpoint_inside_the_impact_parameter_is_refused():
    with pytest.raises(ValueError, match=r"A15c\.4"):
        shapiro.leg_light_distance(GM, B, 0.5 * B, C, intervals=4)


def test_the_registry_names_seven_assumptions_in_order():
    ids = [a.id for a in assumptions.ASSUMPTIONS]
    assert ids == ["A15c.1", "A15c.2", "A15c.3", "A15c.4", "A15c.5", "A15c.6", "A15c.7"]
