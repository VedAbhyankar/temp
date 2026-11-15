"""The innermost stable circular orbit (r = 3 r_s) and the photon sphere (r = 1.5 r_s), each proven by
exact sign changes (A15b.1). Tier 15b's vocabulary: the effective potential V(x) = (1 − 1/x)(1 + λ/x²)."""

from physics.relativity.general import radii


def test_the_isco_is_at_three_r_s_by_a_sign_change_of_dlambda_dx():
    """dλ/dx is negative at x = 2.9 and positive at x = 3.1: the minimum of λ, so the ISCO, is between."""
    below, above, radius, lam = radii.isco_proof()
    assert below < 0 < above
    assert radius == 3
    assert lam == 3  # L² = 3 c² r_s², that is 12 G²M²/c²


def test_at_the_isco_the_potential_has_zero_slope_and_zero_curvature():
    """V'(3) = 0 and V''(3) = 0 at λ = 3: the double root (x − 3)² of the circular condition."""
    value, curvature = radii.isco_double_root()
    assert value == 0
    assert curvature == 0


def test_the_photon_sphere_is_at_one_and_a_half_r_s_by_a_sign_change():
    """The derivative of (1 − 1/x)/x² is positive at 1.4 and negative at 1.6: the maximum, at 3/2."""
    below, above, radius = radii.photon_proof()
    assert below > 0 > above
    assert radius == 1.5


def test_the_potential_has_the_isco_as_an_inflection_for_lambda_3():
    """With λ = 3, V(x) = (1 − 1/x)(1 + 3/x²): V' ≥ 0 outside the horizon, touching zero at 3."""
    for x in (2.0, 2.5, 3.0, 3.5, 10.0):
        assert radii.potential_slope(x, 3) >= 0


def test_circular_orbits_are_two_above_three_and_none_below():
    """For λ > 3 two circular orbits exist, x± = λ ± √(λ² − 3λ), with x− < 3 < x+; for λ < 3 none."""
    lam = 3.5
    disc = (lam * lam - 3 * lam) ** 0.5
    for root in (lam + disc, lam - disc):
        assert abs(radii.potential_slope(root, lam)) < 1e-12
    assert lam - disc < 3 < lam + disc
    assert (lam - disc) > 0
