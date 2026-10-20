"""Tier 15a's engine assumptions, the ones the weak-field clock brings, in Tier 0's form.

The assumptions of Tiers 0 to 13b still hold; the weak field adds these four.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier15a_clocks_in_gravity"
_METRIC = "tests/test_tier15a_metric.py::"
_CLOCKS = "tests/test_tier15a_clocks.py::"

ASSUMPTIONS = (
    Assumption(
        "A15a.1",
        "The weak field: Φ/c^2 inside (-1/2, 1/2)",
        "The metric holds where the potential's ratio Φ/c^2 lies inside (-1/2, 1/2), so that "
        "1 + 2Φ/c^2 is positive; outside that range the metric's square root has no value.",
        [
            f"{_PKG}.metric.weak_field_ratio",
            f"{_PKG}.metric.metric_components",
            f"{_PKG}.schwarzschild.schwarzschild_rate",
        ],
        [
            f"{_METRIC}test_the_weak_field_refuses_a_potential_at_half_c_squared",
            f"{_METRIC}test_the_flat_metric_is_tier_13b_at_zero_potential",
        ],
    ),
    Assumption(
        "A15a.2",
        "The source is a fixed mass at the origin",
        "The potential is Φ = -G M / r of a mass at rest at the origin, with G M from Tier 5 and r "
        "above zero; the field is static, so nothing in the metric depends on time.",
        [f"{_PKG}.metric.newtonian_potential"],
        [
            f"{_METRIC}test_the_potential_of_the_earth_matches_tier_5_rise",
            f"{_METRIC}test_a_potential_at_zero_distance_is_refused",
        ],
    ),
    Assumption(
        "A15a.3",
        "The first-order expansion, with its truncation bound",
        "The rate 1 + Φ/c^2 and the redshift 1 + (Φ_2 - Φ_1)/c^2 stand for the exact square roots, "
        "and the difference is at most the bound the engine states beside each value.",
        [
            f"{_PKG}.clocks.rate_truncation",
            f"{_PKG}.clocks.clock_rate_shift",
            f"{_PKG}.clocks.clock_rate_ratio",
            f"{_PKG}.clocks.clock_rate_ratio_bound",
        ],
        [
            f"{_CLOCKS}test_the_first_order_rate_lies_within_its_bound",
            f"{_CLOCKS}test_the_first_order_ratio_lies_within_its_bound",
        ],
    ),
    Assumption(
        "A15a.4",
        "The path integral's truncation is proven from a curvature bound, or else estimated",
        "The proper time along a path is Simpson's rule on an even count of panels. Given a bound M "
        "on the integrand's second derivative, the truncation is at most (2/9)(t1 - t0) h^2 M, "
        "proven from the midpoint and trapezoid errors; without one, it is estimated as the "
        "difference of the sums on the fine and coarse grids over 15, an estimate and not a bound.",
        [f"{_PKG}.clocks.proper_time_along"],
        [
            f"{_CLOCKS}test_the_path_integral_refuses_an_odd_count_of_panels",
            f"{_CLOCKS}test_a_circular_orbit_clock_runs_at_one_rate_with_a_zero_estimate",
            f"{_CLOCKS}test_a_falling_clock_lies_within_the_proven_bound_of_its_path_integral",
        ],
    ),
    Assumption(
        "A15a.5",
        "A clock in the planet's weak field advances by the excess rate, with the step's declared error",
        "In a relativistic scene, each body's clock advances by sqrt(1 + 2 Φ/c^2 - v^2/c^2) - 1/γ beyond Tier 13b's, "
        "by the trapezoid rule over each step, with the declared error h^3/12 times the bound on the excess's second "
        "derivative (clocks.excess_curvature), on |Φ|/c^2 <= 10^-2 and v^2/c^2 <= 0.1, refused outside. The bound "
        "holds for the planet's pull and the given acceleration alone; it is taken at the step's two ends, a labelled "
        "estimate of its largest value inside the step.",
        [f"{_PKG}.clocks.rate_excess", f"{_PKG}.clocks.trapezoid_error"],
        [
            "tests/test_tier15a_scene.py::test_held_clocks_in_a_relativistic_scene_differ_by_the_weak_field_shift",
            "tests/test_tier15a_scene.py::test_a_massive_body_falls_with_the_planets_pull_in_a_relativistic_scene",
        ],
    ),
)

TIER = "15a"  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
