"""Tier 1's engine assumptions, the ones vectors bring, in Tier 0's registry form.

Tier 0's assumptions still hold. A1.1 to A1.3 are the spec's Foundational Assumptions
Registry, and A1.4 onward are Tier 1's own.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_VECTOR = "engine.tier1_vectors.vector"
_ANGLES = "engine.tier1_vectors.angles"
_PARTICLE = "engine.tier1_vectors.particle.Particle"
_CALCULATOR = "engine.tier1_vectors.closed_form"
_MATH = "tests/test_tier1_vectors.py::"
_MOTION = "tests/test_tier1_projectile.py::"

ASSUMPTIONS = (
    Assumption(
        "A1.1",
        "Space is a vector space (spec A1)",
        "Positions, velocities and accelerations are vectors: two of a kind add, any one "
        "scales by a number or a quantity, and the result is again a vector of that kind; "
        "two kinds of vector, such as a vector of space and Tier 13b's vector of spacetime, "
        "never combine.",
        [f"{_VECTOR}.Vector.__add__", f"{_VECTOR}.Vector.__mul__", f"{_VECTOR}.Vector._match"],
        [
            f"{_MATH}test_vectors_add_subtract_and_scale_axis_by_axis",
            f"{_MATH}test_a_vectors_operations_keep_its_kind_and_two_kinds_never_combine",
        ],
    ),
    Assumption(
        "A1.2",
        "The number of axes is stated (spec A2)",
        "Every vector states its number of axes, two or three, the choice of the scenario; "
        "vectors with different numbers never combine, and a particle's position, velocity "
        "and acceleration share one number.",
        [f"{_VECTOR}.Vector._match", f"{_VECTOR}.Vector.axes", f"{_PARTICLE}.__init__"],
        [
            f"{_MATH}test_a_flat_vector_and_a_solid_one_cannot_be_combined",
            f"{_MOTION}test_the_same_throw_in_three_axes_with_nothing_sideways_lands_as_in_two",
            f"{_MOTION}test_a_particle_holds_vectors_of_its_roles_and_of_one_number_of_axes",
        ],
    ),
    Assumption(
        "A1.3",
        "Lengths are measured by the scene's metric, Euclidean by default (spec A3)",
        "A vector's Euclidean length is the square root of the sum of its squared components "
        "(Pythagoras), nonnegative, so where rounding lets a sum of squares reach below zero "
        "its range starts at exactly zero. Distance is a property of space, chosen per scene: "
        "Euclidean, manhattan (the sum of the components' sizes) or chebyshev (the largest); "
        "the dot product stays Euclidean whatever the metric. The metric measures space "
        "within one frame, at one moment of that frame; the interval between two events, "
        "which every frame agrees on, is Tier 13b's Minkowski product of 4-vectors (A13.2).",
        [
            f"{_VECTOR}.Vector.magnitude",
            "engine.tier1_vectors.metric.Metric.length",
            "engine.tier1_vectors.metric.largest",
        ],  # fmt: skip
        [
            "tests/test_tier1_assumptions.py::"
            "test_the_metric_measures_space_within_one_frame_and_spacetimes_interval_is_tier_13bs",
            f"{_MATH}test_a_walk_3m_east_and_4m_north_ends_5m_away",
            f"{_MATH}test_the_metric_of_space_is_a_choice_and_the_same_walk_has_three_lengths",
            f"{_MATH}test_a_length_holds_the_exact_length_of_five_hundred_vectors",
            f"{_MOTION}test_a_body_at_rest_has_speed_zero_within_a_range_that_never_goes"
            "_below_zero",
        ],
    ),
    Assumption(
        "A1.4",
        "One dimension per vector",
        "A vector's components are quantities of one dimension: a position's are all lengths.",
        [f"{_VECTOR}.Vector.__init__"],
        [f"{_MATH}test_a_vector_holds_one_kind_of_quantity"],
    ),
    Assumption(
        "A1.5",
        "The axes are independent",
        "Each component of a particle's position moves under its own components of velocity "
        "and acceleration and nothing else, exactly as a Tier 0 particle on that axis would "
        "(Galileo: the horizontal and vertical motions of a projectile do not interfere).",
        [f"{_PARTICLE}.step", _CALCULATOR],
        [
            f"{_MOTION}test_two_balls_with_the_same_upward_speed_land_together_whatever_their"
            "_speed_along",
            f"{_MOTION}test_each_axis_moves_bit_for_bit_as_a_tier_0_particle_on_that_axis",
        ],
    ),
    Assumption(
        "A1.6",
        "Products of vectors only when needed",
        "A vector has no normalize and no angle between two vectors: each waits for the tier "
        "that needs it. Two vectors multiply by the dot product, which entered at Tier 3, whose "
        "work needs it, and two flat vectors by the cross product, which entered at Tier 6, "
        "whose torque needs it, and two vectors in space by the cross product in space, a "
        "vector, which entered at Tier 11a, whose Lorentz force needs it (each a logged "
        "re-opening of Tier 1).",
        [
            f"{_VECTOR}.Vector",
            f"{_VECTOR}.Vector.__mul__",
            f"{_VECTOR}.Vector.dot",
            f"{_VECTOR}.Vector.cross",
        ],
        [
            f"{_MATH}test_a_vector_has_no_normalize_or_angle_yet",
            f"{_MATH}test_the_dot_product_of_two_vectors_sums_their_products_axis_by_axis",
            f"{_MATH}test_the_cross_product_of_two_flat_vectors_is_their_signed_area",
            f"{_MATH}test_the_cross_product_in_space_is_the_vector_at_right_angles_to_both",
        ],
    ),
    Assumption(
        "A1.7",
        "Euler's error, axis by axis",
        "Forward Euler declares its truncation on each axis separately, 0.5*|a_i|*dt**2 a "
        "step in that component's range; the velocity's components carry rounding alone.",
        [f"{_PARTICLE}.step"],
        [f"{_MOTION}test_every_step_holds_the_exact_motion_on_every_axis"],
    ),
    Assumption(
        "A1.8",
        "Sines and cosines with proven ranges",
        "sin and cos are summed from their series in Quantity arithmetic; the first term left "
        "out bounds the rest, and an uncertain angle widens the result by its own range. pi "
        "is math.pi within half an ulp.",
        [_ANGLES, f"{_ANGLES}.sin", f"{_ANGLES}.cos"],
        [
            f"{_MATH}test_sine_and_cosine_hold_their_exact_values_at_two_hundred_angles",
            f"{_MATH}test_pi_lies_within_its_range",
            f"{_MATH}test_sines_and_cosines_of_the_textbook_angles_hold_their_exact_values",
        ],
    ),
    Assumption(
        "A1.9",
        "Angles are plain numbers, in radians",
        "An angle is dimensionless and in radians; degrees convert by pi/180; the series refuse "
        "angles beyond 8 rad, and reduced() brings any angle into (-pi, pi] by whole turns "
        "first, 2 pi's range counted once a turn.",
        [f"{_ANGLES}.degrees", f"{_ANGLES}.reduced", _ANGLES],
        [
            f"{_MATH}test_an_angle_must_be_a_plain_number_and_not_too_large",
            f"{_MATH}test_an_oscillators_phase_of_10_rad_is_reduced_by_whole_turns_and_its"
            "_cosine_holds_its_exact_value",
        ],
    ),
    Assumption(
        "A1.10",
        "y is up",
        "x runs along the level ground and y up; in three axes z runs across, and an azimuth "
        "turns from x toward z.",
        [f"{_ANGLES}.spherical"],
        [f"{_MATH}test_a_kick_at_30_degrees_up_and_90_degrees_round_is_along_the_third_axis"],
    ),
    Assumption(
        "A1.11",
        "Vectors never change and are never compared with ==",
        "A vector, once made, never changes; two agree when every axis's ranges overlap.",
        [f"{_VECTOR}.Vector.__setattr__", f"{_VECTOR}.Vector.__eq__", f"{_VECTOR}.agrees"],
        [f"{_MATH}test_vectors_are_never_compared_with_equals_and_never_change"],
    ),
    Assumption(
        "A1.12",
        "Telemetry only grows",
        "Each quantity a body reports is registered once, by the tier that computes it, and "
        "never replaced or removed; a body reports every quantity registered for its kind.",
        [
            "engine.tier1_vectors.telemetry.TelemetryRegistry.register",
            f"{_PARTICLE}.telemetry",
        ],
        [
            f"{_MOTION}test_a_particle_reports_its_position_velocity_acceleration_and_speed",
            f"{_MOTION}test_the_telemetry_registry_only_grows",
        ],
    ),
    Assumption(
        "A1.13",
        "Velocities add",
        "The velocity of one body seen from another is the difference of their velocities, "
        "with no limit on its size: Galilean relative motion.",
        [f"{_CALCULATOR}.relative_velocity"],
        [
            f"{_MOTION}test_a_boat_crossing_a_100m_river_at_4m_per_s_in_a_3m_per_s_current_lands"
            "_75m_down",
            f"{_MOTION}test_rain_falling_at_8m_per_s_slants_at_10m_per_s_seen_from_a_car_doing_6",
        ],
    ),
)
