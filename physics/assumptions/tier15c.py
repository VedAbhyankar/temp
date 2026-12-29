"""Tier 15c's engine assumptions: the static spherical mass, the field the code integrates, the path
the delay runs along, and the observers at rest. Tiers 0 to 15b's still hold; these four are the
light's own (docs/notes/tier_notes/tier15c.md).
"""

from physics.assumptions.tier0 import Assumption

_PKG = "physics.relativity.general"
_SHAPIRO = "tests/test_tier15c_shapiro.py::"
_ASSUME = "tests/test_tier15c_assumptions.py::"
_LENS = "tests/test_tier15c_lens.py::"

ASSUMPTIONS = (
    Assumption(
        "A15c.1",
        "The Sun is a static, spherical mass",
        "The delay is taken in the field of one static, spherical mass of gravitational parameter GM above "
        "zero: the Sun's, with no rotation, no quadrupole and no motion of the mass itself.",
        [f"{_PKG}.shapiro._rs"],
        [f"{_ASSUME}test_a_static_spherical_mass_must_have_a_positive_gm"],
    ),
    Assumption(
        "A15c.2",
        "The field is Schwarzschild's, exact, with a turning point above capture",
        "The ray follows the exact Schwarzschild null geodesic (its turning point r0 solves r0³ − b² r0 + b² r_s "
        "= 0); the first-order closed form is a limit of it. The exact field has a turning point only for "
        "b above (3√3/2) r_s; below it the ray is captured and no delay is defined.",
        [f"{_PKG}.shapiro.turning_bracket", f"{_PKG}.shapiro.turning_radius"],
        [f"{_ASSUME}test_a_ray_below_capture_is_refused_by_the_exact_field",
         f"{_SHAPIRO}test_the_turning_point_is_the_root_for_every_impact_parameter_above_capture"],
    ),
    Assumption(
        "A15c.3",
        "The first-order delay is the chord's, with its constant stated",
        "The closed form (1 + γ)(2GM/c³) ln(4 r_E r_P / b²) is the delay against the isotropic chord between "
        "the endpoints, with no constant; against the areal straight lines it differs by 2 r_s / c, stated and "
        "not hidden in the path. Its omitted second-order term is carried as its own labelled size.",
        [f"{_PKG}.shapiro.closed_form_round_trip", f"{_PKG}.shapiro.schwarzschild_constant_round_trip"],
        [f"{_ASSUME}test_the_closed_form_refuses_a_nonpositive_baseline_or_impact_parameter",
         f"{_SHAPIRO}test_the_integrated_delay_is_the_first_order_log_plus_the_enhanced_term_with_no_constant"],
    ),
    Assumption(
        "A15c.4",
        "The observers are at rest, beyond the closest approach",
        "Each endpoint is a static observer, at rest in the Schwarzschild coordinates, at an areal radius r "
        "beyond the ray's closest approach b; the delay is coordinate time, with no velocity term. An endpoint "
        "inside b, where the ray does not reach it, is refused.",
        [f"{_PKG}.shapiro._simpson_from_turning_point"],
        [f"{_ASSUME}test_an_endpoint_inside_the_impact_parameter_is_refused"],
    ),
    Assumption(
        "A15c.5",
        "The thin lens: a point mass deflects the ray in one plane between the observer and the source",
        "The lens is a point mass deflecting in one plane. The ray's bending is the first-order deflection 4GM/(c² b) at its "
        "impact parameter b = D_l theta, and the thin-lens equation beta = theta - (D_ls/D_s) alpha follows, with "
        "theta_E² = (D_ls/D_s) delta(D_l). The check refuses a lens that is not between the observer and the source, and a "
        "non-positive GM or distance. The model error is the first omitted term of the bending, the second-order term "
        "(15π/4)(GM/(c² b))², relative (15π/16) GM/(c² b) = 1.4 x 10^-8 at b = D_l theta_E for the Sun at 1 kpc (tested). "
        "The extent of a real lens, which the point mass omits, is not bounded here.",
        [f"{_PKG}.lens.einstein_radius", f"{_PKG}.lens.einstein_radius_range"],
        [f"{_LENS}test_a_lens_between_the_observer_and_the_source_is_required",
         f"{_LENS}test_the_closed_form_einstein_radius_satisfies_the_lens_condition_with_tier_15c_deflection",
         f"{_LENS}test_the_first_omitted_term_of_the_bending_at_the_ring_is_below_two_e_minus_eight"],
    ),
    Assumption(
        "A15c.6",
        "The distances are Euclidean: D_ls = D_s - D_l, with the lens-source distance an input",
        "The lens-source distance is D_ls = D_s - D_l, the flat relation, taken as an input's own range, so that a curved relation "
        "would appear as a wider proven range. The model error is the first Hubble-flow term of a cosmological "
        "distance, of order H0 D/c: about 5 x 10^-7 for D = 2 kpc at H0 = 70 km/s/Mpc (a labelled value, absent from the records); "
        "the local curvature of the Galaxy's frame is of order (D/R)², smaller still. Not computed here.",
        [f"{_PKG}.lens.einstein_radius_range_example"],
        [f"{_LENS}test_the_einstein_radius_of_the_sun_at_one_kiloparsec_halfway_to_a_source_is_about_two_milliarcseconds"],
    ),
    Assumption(
        "A15c.7",
        "The angles are small: the image angles are the lens equation's roots, and sin theta is theta",
        "The angles from the lens axis are small, so the impact parameter is b = D_l theta and sin theta = theta. The images "
        "are the roots theta_± = theta_E (u ± sqrt(u² + 4))/2 of the quadratic, and the magnifications are the point lens's, exact "
        "within the thin lens. The first omitted term of sin theta is theta²/6 relative: 1.6 x 10^-17 at theta_E = 9.8 x 10^-9 "
        "rad (the Sun at 1 kpc). The model error of the magnification is the thin lens's own, A15c.5.",
        [f"{_PKG}.lens.image_angles", f"{_PKG}.lens.magnifications"],
        [f"{_LENS}test_the_magnifications_of_the_images_at_u_one_half_and_their_total",
         f"{_LENS}test_the_ranges_of_the_einstein_radius_and_the_images_bracket_their_nominal_values"],
    ),
)

TIER = "15c"  # the tier that first makes these assumptions (item 111: discovered by simulation/epistemic/registry.py)
LAYER = "engine"
