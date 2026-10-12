"""Tier 15c: the Shapiro delay, one test. The integrated coordinate-time excess of a radar round trip past
the Sun (engine/tier15c_light/shapiro.py) matches the closed form within the declared error.

The closed form is the per-leg analytic form r_s [ln((R + sqrt(R² − b²))/b) + 1/2], summed over the two legs;
the integral is the 15c null geodesic's coordinate time against the flat straight line. Their residual is
under 0.1 m a leg at 1 AU, 6 × 10⁻¹⁰ s a round trip, declared as 1 × 10⁻⁹ s.
"""

import math

from engine.tier15c_light import shapiro

GM = shapiro.GM_SUN
C = shapiro.C_SPEED
R_SUN = shapiro.R_SUN
AU = shapiro.AU


def test_the_integrated_shapiro_delay_matches_the_closed_form_within_the_declared_error():
    """At superior conjunction, Earth at 1 AU, a probe at 6 AU, the ray grazing at 1.6 R_sun: the round-trip
    integral equals the closed form (1 + γ = 2)(2GM/c³)(ln(4 r_E r_P/b²) + 1), with γ = 1, to 1 × 10⁻⁹ s."""
    b, r_e, r_p = 1.6 * R_SUN, AU, 6.0 * AU
    integrated = shapiro.integrated_round_trip(GM, r_e, r_p, b, C)
    closed = 2.0 * (2.0 * GM / C ** 3) * (math.log(4.0 * r_e * r_p / (b * b)) + 1.0)
    assert abs(integrated - closed) < shapiro.DECLARED_ROUND_TRIP_ERROR
    assert abs(integrated - shapiro.analytic_round_trip(GM, r_e, r_p, b, C)) < shapiro.DECLARED_ROUND_TRIP_ERROR
    # The first-order log alone is off by the constant 2 r_s/c, a convention (docs/tier_notes/tier15c.md).
    first_order = shapiro.closed_form_round_trip(GM, r_e, r_p, b, C)
    constant = shapiro.schwarzschild_constant_round_trip(GM, C)
    assert abs((integrated - first_order) - constant) < shapiro.DECLARED_ROUND_TRIP_ERROR
    assert abs(constant - 2.0 * 2.0 * GM / C ** 3) < 1e-12  # 2 r_s / c = 4GM/c³ × ... = 1.97 × 10⁻⁵ s
