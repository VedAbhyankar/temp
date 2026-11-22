"""Tier 15c: the Shapiro delay (physics/relativity/general/shapiro.py).

At superior conjunction, Earth at 1 AU, a probe at 6 AU, the ray grazing at 1.6 R_sun: the integrated round trip,
against the chord between the endpoints in isotropic coordinates, is the first-order closed form
(1 + γ)(2GM/c³) ln(4 r_E r_P/b²) plus the enhanced second-order term, within the declared 3 × 10⁻¹⁰ s; against the
areal straight lines it is larger by 2 r_s/c to first order. The metric's γ is 1, set beside Cassini.
"""

import math

from physics.relativity.general import shapiro

GM = shapiro.GM_SUN
C = shapiro.C_SPEED
R_SUN = shapiro.R_SUN
AU = shapiro.AU
B, R_E, R_P = 1.6 * R_SUN, AU, 6.0 * AU


def test_the_integrated_delay_is_the_first_order_log_plus_the_enhanced_term_with_no_constant():
    integrated = shapiro.integrated_round_trip(GM, R_E, R_P, B, C)
    first = shapiro.closed_form_round_trip(GM, R_E, R_P, B, C)
    enhanced = shapiro.second_order_round_trip(GM, R_E, R_P, B, C)
    assert abs(integrated - first - enhanced) < shapiro.DECLARED_ROUND_TRIP_ERROR
    assert 255.73e-6 < integrated < 255.74e-6  # 255.736 μs


def test_the_areal_baseline_adds_two_r_s_over_c():
    areal = shapiro.areal_round_trip(GM, R_E, R_P, B, C)
    analytic = 2.0 * (shapiro.analytic_leg_excess(GM, B, R_E, C) + shapiro.analytic_leg_excess(GM, B, R_P, C)) / C
    assert abs(areal - analytic) < 1e-9  # the areal legs against Weinberg's first-order form, 6 × 10⁻¹⁰ s
    first = shapiro.closed_form_round_trip(GM, R_E, R_P, B, C)
    constant = shapiro.schwarzschild_constant_round_trip(GM, C)
    assert abs(constant - 4.0 * GM / C ** 3) < 1e-15  # 2 r_s/c = 1.97 × 10⁻⁵ s
    assert abs(areal - first - constant) < 1e-9


def test_the_metric_gamma_is_one_and_cassini_agrees_within_one_sigma():
    for rho in (R_SUN, AU, 1e3 * AU):
        x = 2.0 * GM / (C * C * rho)
        assert 0.0 < shapiro.metric_gamma(GM, rho, C) - 1.0 < 0.375 * x * (1.0 + x)  # γ = 1 + (3/8) r_s/ρ + ...
    evidence = shapiro.cassini_evidence()
    assert evidence["gamma_minus_one"] == 0.0
    assert math.isclose(evidence["sigma_vs_cassini"], -2.1 / 2.3)


def test_the_turning_point_is_the_root_for_every_impact_parameter_above_capture():
    """D3 (tier15c_audit): the bisection started on [b - r_s, b], which holds the root only for
    b of about 2.8 r_s or more; just above capture (b = 3√3/2 r_s ≈ 2.598 r_s) the root lies
    below b - r_s and the bisection returned b - r_s. The root r0 solves b = r0/sqrt(1 - r_s/r0),
    so it is checked by substitution, and its bracket must hold it (A15b.1)."""
    rs = 2.0 * GM / (C * C)
    for b_over_rs in (2.61, 2.7, 2.8, 3.0, 10.0):
        b = b_over_rs * rs
        lo, hi = shapiro.turning_bracket(GM, b, C)
        root = shapiro.turning_radius(GM, b, C)
        assert lo <= root <= hi
        assert hi - lo < 1e-9 * b  # the bracket's width is the range
        back = root / math.sqrt(1.0 - rs / root)
        assert abs(back - b) / b < 1e-12, (b_over_rs, back / rs)
