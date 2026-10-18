"""Tier 15c's engine assumptions: the static spherical mass, the field the code integrates, the path
the delay runs along, and the observers at rest. Tiers 0 to 15b's still hold; these four are the
light's own (docs/tier_notes/tier15c.md).
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier15c_light"
_SHAPIRO = "tests/test_tier15c_shapiro.py::"
_ASSUME = "tests/test_tier15c_assumptions.py::"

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
)

TIER = "15c"  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
