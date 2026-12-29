"""Tier 1's engine assumptions, the ones vectors bring, in Tier 0's registry form.

Tier 0's assumptions still hold. A1.1 to A1.3 are the spec's Foundational Assumptions
Registry, and A1.4 onward are Tier 1's own.
"""

from physics.assumptions.tier0 import Assumption, NoBend

_VECTOR = "mathematics.geometry.vector"
_ANGLES = "mathematics.special.angles"
_PARTICLE = "physics.kinematics.vector_particle.Particle"
_CALCULATOR = "physics.kinematics.vector_closed_form"
_MATH = "tests/test_tier1_vectors.py::"
_MOTION = "tests/test_tier1_projectile.py::"
_PATH = "physics.kinematics.curvilinear"
_CURVE = "tests/test_tier1_curvilinear.py::"
_MATRIX = "mathematics.linalg.matrix.Matrix"
_MATRIX_TESTS = "tests/test_tier1_matrix.py::"

# Tier 1's assumptions that the scene enforces as well as the engine: their scene-side
# enforcers and tests are named here, so that each id has one entry (HANDOVER section 7).
_SCENE = "simulation.scene.Scene"
_PLANE = "tests/test_simulation_plane.py::"

ASSUMPTIONS = (
    Assumption(
        "A1.1",
        "Space is a vector space (spec A1)",
        "Positions, velocities and accelerations are vectors: two of a kind add, a vector scales by a number or a quantity, and two kinds never combine. Long text: docs/notes/tier_notes/tier1.md, A1.1.",
        [f"{_VECTOR}.Vector.__add__", f"{_VECTOR}.Vector.__mul__", f"{_VECTOR}.Vector._match"],
        [
            f"{_MATH}test_vectors_add_subtract_and_scale_axis_by_axis",
            f"{_MATH}test_a_vectors_operations_keep_its_kind_and_two_kinds_never_combine",
        ],
        kind="idealisation",
        limit="Margin: the curvature of space, zero in every scene of this tier. A vector carried round a loop of size L in curved space changes by about (L/R)^2 of itself, R the radius of curvature (Einstein 1916; general relativity, Tier 15b).",
        bend=NoBend("the vector space is the frame this tier is built on; a bent space is the curved space of Tier 15b, a different theory"),
        lift="held",
        shown_by=("none yet", ),
        book="docs/book/src/03-space.md",
    ),
    Assumption(
        "A1.2",
        "The number of axes is stated (spec A2)",
        "A vector states its number of axes, two or three in this universe, and vectors of different numbers never combine; a particle's position, velocity and acceleration share one number. Long text: docs/notes/tier_notes/tier1.md, A1.2.",
        [f"{_VECTOR}.Vector._match", f"{_VECTOR}.Vector.axes", f"{_PARTICLE}.__init__"],
        [
            f"{_MATH}test_a_flat_vector_and_a_solid_one_cannot_be_combined",
            f"{_MOTION}test_the_same_throw_in_three_axes_with_nothing_sideways_lands_as_in_two",
            f"{_MOTION}test_a_particle_holds_vectors_of_its_roles_and_of_one_number_of_axes",
        ],
        kind="scope",
        limit="Margin: none in value, the number is an integer checked exactly at each call. Four axes change gravitation to fall as 1/r^3 (Gauss's law), the bend that A1.14 holds.",
        bend=NoBend("the number of axes is bent by A1.14, which names that bend; this record bends nothing"),
        lift="held",
        shown_by=("KICK_TO_THE_SIDE", ),
        book="docs/book/src/03-space.md",
    ),
    Assumption(
        "A1.3",
        "Lengths: the scene's metric (spec A3)",
        "Distance is a property of space, chosen per scene: Euclidean, manhattan or chebyshev, measuring space within one frame at one moment; the interval between events is Tier 13b's (A13.2). Long text: docs/notes/tier_notes/tier1.md, A1.3.",
        [
            f"{_VECTOR}.Vector.magnitude",
            "mathematics.geometry.metric.Metric.length",
            "mathematics.geometry.metric.largest",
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
        kind="idealisation",
        limit="Margin: none within a flat frame; the metric's own spread is the error of the choice. A walk 3 m east and 4 m north is 5 m Euclidean, 7 m manhattan and 4 m chebyshev, a spread of 40 percent (Euclid, Elements Book I, Proposition 47).",
        bend="A1.3",
        lift="held",
        shown_by=("MANHATTAN_SPEEDS", "NOETHER_WITH_A_BENT_LAW", "NORMS_AROUND_THE_CIRCLE", "TAXICAB_CIRCLE", "TWO_NORMS_AT_ONCE", "YBC_7289_DIAGONAL", ),
        book="docs/book/src/03-space.md",
    ),
    Assumption(
        "A1.4",
        "One dimension per vector",
        "A vector's components are quantities of one dimension: a position's are all lengths. Long text: docs/notes/tier_notes/tier1.md, A1.4.",
        [f"{_VECTOR}.Vector.__init__"],
        [f"{_MATH}test_a_vector_holds_one_kind_of_quantity"],
        kind="invariant",
        bend=NoBend("dimensions are checked in every mode and no bend sets one (A0.5)"),
        lift="held",
        shown_by=("none yet", ),
        book="docs/book/src/03-space.md",
    ),
    Assumption(
        "A1.5",
        "The axes are independent",
        "Each component of a particle's position moves under its own velocity and acceleration only, as a Tier 0 particle on that axis would (Galileo's independence of the horizontal and vertical motions). Long text: docs/notes/tier_notes/tier1.md, A1.5.",
        [f"{_PARTICLE}.step", _CALCULATOR],
        [
            f"{_MOTION}test_two_balls_with_the_same_upward_speed_land_together_whatever_their"
            "_speed_along",
            f"{_MOTION}test_each_axis_moves_bit_for_bit_as_a_tier_0_particle_on_that_axis",
            "tests/test_stop01_bends.py::test_coupled_axes_shorten_the_range_by_the_closed_forms_amount_and_ours_is_unchanged",
        ],
        kind="law",
        limit="Margin: the coupling k over the motion's own rate, k T with T the period. Past k T of order one the closed form of the coupled motion replaces the parabola (Galileo 1638, Fourth Day, on projectiles).",
        bend="A1.5",
        lift="held",
        shown_by=("SAME_UPWARD_SPEED", "A_WORLD_WHERE_THE_AXES_TALK", "WIND_ON_LIGHT_AND_HEAVY", "AIR_PREVIEW", ),
        book="docs/book/src/03-space.md",
    ),
    Assumption(
        "A1.6",
        "Products of vectors only when needed",
        "A vector has no normalise or angle yet; two vectors multiply by the dot product (Tier 3), the flat cross product (Tier 6), or the cross product in space (Tier 11a), when each tier needs it. Long text: docs/notes/tier_notes/tier1.md, A1.6.",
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
        kind="scope",
        limit="Margin: none to measure; each operation is absent before its tier, so the call fails at once, giving no value.",
        bend=NoBend("the product rules are fixed by what each tier needs, and no bend sets one"),
        lift="held",
        shown_by=("PASSING_SHIPS", "SLANTED_ACCELERATION", ),
        book="none yet",
    ),
    Assumption(
        "A1.7",
        "Euler's error, axis by axis",
        "Forward Euler declares its truncation on each axis separately: 0.5 |a_i| dt^2 a step in that component's range; the velocity's components carry rounding alone. Long text: docs/notes/tier_notes/tier1.md, A1.7.",
        [f"{_PARTICLE}.step"],
        [f"{_MOTION}test_every_step_holds_the_exact_motion_on_every_axis"],
        kind="numerical",
        limit="Margin: dt over the period T of the motion; the truncation on axis i is 0.5 |a_i| dt^2 a step, a fraction (dt/T)^2 of that axis's motion (Hairer, Norsett and Wanner 1993, II.1).",
        bend=NoBend("the step size is the caller's choice, and the error it carries is declared at each step, not bent"),
        lift="held",
        shown_by=("MUNCHHAUSEN", "STACKED_BALL_DROP", "VERTICAL_THROW_APEX", ),
        book="docs/book/src/03-space.md",
    ),
    Assumption(
        "A1.8",
        "Sines and cosines with proven ranges",
        "sin and cos are summed from their series as quantities; the first term left out bounds the rest, and an uncertain angle widens the result by its own range; pi is math.pi to half an ulp. Long text: docs/notes/tier_notes/tier1.md, A1.8.",
        [_ANGLES, f"{_ANGLES}.sin", f"{_ANGLES}.cos"],
        [
            f"{_MATH}test_sine_and_cosine_hold_their_exact_values_at_two_hundred_angles",
            f"{_MATH}test_pi_lies_within_its_range",
            f"{_MATH}test_sines_and_cosines_of_the_textbook_angles_hold_their_exact_values",
        ],
        kind="numerical",
        limit="Margin: the angle's size over 8 rad, where the series are refused. The error is the first omitted term, at most |x|^(n+1)/(n+1)! (Taylor's theorem with Lagrange's remainder).",
        bend=NoBend("sines and cosines are the same functions in every universe; their ranges are proven, not bent"),
        lift="held",
        shown_by=("none yet", ),
        book="docs/book/src/03-space.md, docs/book/src/appendix-b-numerical-methods-a-compendium.md",
    ),
    Assumption(
        "A1.9",
        "Angles are plain numbers, in radians",
        "An angle is dimensionless and in radians; degrees convert by pi/180; the series refuse angles beyond 8 rad, and reduced() brings any angle into (-pi, pi] by whole turns first. Long text: docs/notes/tier_notes/tier1.md, A1.9.",
        [f"{_ANGLES}.degrees", f"{_ANGLES}.reduced", _ANGLES],
        [
            f"{_MATH}test_an_angle_must_be_a_plain_number_and_not_too_large",
            f"{_MATH}test_an_oscillators_phase_of_10_rad_is_reduced_by_whole_turns_and_its"
            "_cosine_holds_its_exact_value",
        ],
        kind="convention",
        bend=NoBend("the unit of an angle is a choice with no physical content, so there is no value to bend"),
        lift="held",
        shown_by=("none yet", ),
        book="docs/book/src/03-space.md, docs/book/src/appendix-b-numerical-methods-a-compendium.md",
    ),
    Assumption(
        "A1.10",
        "y is up",
        "x runs along the level ground and y up; in three axes z runs across, and an azimuth turns from x toward z. Long text: docs/notes/tier_notes/tier1.md, A1.10.",
        [f"{_ANGLES}.spherical"],
        [f"{_MATH}test_a_kick_at_30_degrees_up_and_90_degrees_round_is_along_the_third_axis"],
        kind="convention",
        bend=NoBend("the orientation of the axes is a convention with no physical content, and the sandbox states it"),
        lift="held",
        shown_by=("none yet", ),
        book="none yet",
    ),
    Assumption(
        "A1.11",
        "Vectors never change; equality is overlap",
        "A vector, once made, never changes; two agree when every axis's ranges overlap, and == is not used to compare them. Long text: docs/notes/tier_notes/tier1.md, A1.11.",
        [f"{_VECTOR}.Vector.__setattr__", f"{_VECTOR}.Vector.__eq__", f"{_VECTOR}.agrees"],
        [f"{_MATH}test_vectors_are_never_compared_with_equals_and_never_change"],
        kind="invariant",
        bend=NoBend("an invariant of the value type, held in every mode, with no value to set"),
        lift="held",
        shown_by=("none yet", ),
        book="none yet",
    ),
    Assumption(
        "A1.12",
        "Telemetry only grows",
        "Each quantity a body reports is registered once, by the tier that computes it, and never replaced or removed; a body reports every quantity registered for its kind. Long text: docs/notes/tier_notes/tier1.md, A1.12.",
        [
            "physics.kinematics.telemetry.TelemetryRegistry.register",
            f"{_PARTICLE}.telemetry",
        ],
        [
            f"{_MOTION}test_a_particle_reports_its_position_velocity_acceleration_and_speed",
            f"{_MOTION}test_the_telemetry_registry_only_grows",
        ],
        kind="invariant",
        bend=NoBend("the registry only grows in every mode, as the bends do (A0.43); a bend would falsify the record of a run"),
        lift="held",
        shown_by=("none yet", ),
        book="none yet",
    ),
    Assumption(
        "A1.13",
        "Velocities add",
        "The velocity of one body seen from another is their difference (Galilean relative motion); a speed that may reach c is refused, since Einstein's addition is then needed. Long text: docs/notes/tier_notes/tier1.md, A1.13.",
        [f"{_CALCULATOR}.relative_velocity", "physics.kinematics.galilean.galilean_model_error"],
        [
            "tests/test_tier1_galilean.py::test_the_first_omitted_term_of_the_train_and_the_throw_is_uv_over_c_squared_of_the_sum",
            "tests/test_tier1_galilean.py::test_a_speed_that_may_reach_c_is_refused_by_the_check_of_a_1_13",
            f"{_MOTION}test_a_boat_crossing_a_100m_river_at_4m_per_s_in_a_3m_per_s_current_lands"
            "_75m_down",
            f"{_MOTION}test_rain_falling_at_8m_per_s_slants_at_10m_per_s_seen_from_a_car_doing_6",
        ],
        kind="idealisation",
        limit="Margin: the speeds over c. The first omitted term of the composition is |u + v| |u| |v| / c^2, the model error the calculator reports (Einstein 1905, on the addition of velocities).",
        bend="A1.13",
        lift="held",
        shown_by=("CROSSING_STRAIGHT_OVER", "DECK_SPEED_SWEEP", "GALILEOS_SHIP_CABIN", "RAIN_AND_CAR", "RIVER_CROSSING", "SPEEDS_THAT_DO_NOT_ADD", ),
        book="none yet",
    ),
    Assumption(
        "A1.20",
        "A path is prescribed in closed form",
        "A prescribed path gives its place r(t), its velocity v = dr/dt and its acceleration a = dv/dt as closed forms, each derivative worked by hand, so each value carries a proven range. Long text: docs/notes/tier_notes/tier1.md, A1.20.",
        [f"{_PATH}.Path.state"],
        [
            f"{_CURVE}test_a_path_refuses_vectors_of_the_wrong_kind",
            f"{_CURVE}test_a_steady_circle_needs_an_acceleration_that_turns_with_the_body",
        ],
        kind="idealisation",
        limit="Margin: none against a cause. Each value's error is its proven range, and a path that is not the motion of a force has no cause checked.",
        bend=NoBend("a prescribed path is the scene's input, and no bend sets a law of motion for it"),
        lift="held",
        shown_by=("HANDEDNESS_SWEEP", ),
        book="none yet",
    ),
    Assumption(
        "A1.21",
        "The tangent needs a moving body",
        "The unit tangent T = v/|v| exists where the speed's range lies wholly above zero; at a stop, such as a cycloid's cusp, T, N and the radius of curvature are refused. Long text: docs/notes/tier_notes/tier1.md, A1.21.",
        [f"{_PATH}.intrinsic"],
        [f"{_CURVE}test_a_point_on_a_rolling_wheel_stops_at_the_ground_and_t_is_refused_there"],
        kind="scope",
        limit="Margin: the speed's range over zero. Where that range holds zero the direction is undefined and the call is refused, with no value given.",
        bend=NoBend("a direction at a stop is undefined, so no bend supplies a value"),
        lift="held",
        shown_by=("CYCLOID_CUSP", "CYCLOID_EVOLUTE", "VERTICAL_THROW_APEX", "WHEEL_SPUN_UP", ),
        book="docs/book/src/03-space.md",
    ),
    Assumption(
        "A1.22",
        "The normal needs a turning path",
        "The unit normal N and the radius of curvature exist where the normal part of the acceleration lies wholly above zero; on a straight stretch only the curvature is reported. Long text: docs/notes/tier_notes/tier1.md, A1.22.",
        [f"{_PATH}.intrinsic"],
        [
            f"{_CURVE}test_an_s_bend_changes_the_sign_of_its_curvature_and_n_is_refused_where"
            "_it_is_straight",
            f"{_CURVE}test_the_two_parts_add_back_to_the_acceleration_and_t_and_n_are_a_right"
            "_angled_pair",
        ],
        kind="scope",
        limit="Margin: the normal part of the acceleration over zero. At an inflection or on a straight stretch the radius is unbounded and N has no direction, so the call is refused.",
        bend=NoBend("a direction where the path does not turn is undefined, so no bend supplies one"),
        lift="held",
        shown_by=("S_BEND", ),
        book="docs/book/src/03-space.md",
    ),
    Assumption(
        "A1.23",
        "Polar split: in a plane, off the pole",
        "The radial and transverse parts of the acceleration are taken about a pole in a plane of two axes, where the distance from the pole lies wholly above zero. Long text: docs/notes/tier_notes/tier1.md, A1.23.",
        [f"{_PATH}.polar_split", f"{_PATH}._meet"],
        [
            f"{_CURVE}test_the_direct_polar_forms_are_no_wider_on_the_circle_of_g1",
            f"{_CURVE}test_the_polar_split_is_refused_in_space_and_at_the_pole",
            f"{_CURVE}test_the_polar_split_of_a_circle_is_minus_r_theta_dot_squared_and_r"
            "_theta_double_dot",
        ],
        kind="scope",
        limit="Margin: the distance from the pole over zero. At the pole the split is undefined, and in three axes it is refused, so the call fails, giving no value.",
        bend=NoBend("the polar split is a choice of coordinates, refused where undefined, with no value to bend"),
        lift="held",
        shown_by=("none yet", ),
        book="none yet",
    ),
    Assumption(
        "A1.24",
        "Finite differences declare their truncation",
        "A velocity from samples h apart is widened on each axis by M3 h^2/6, an acceleration by M4 h^2/12, where M3 and M4 bound the third and fourth derivatives (Taylor's theorem with Lagrange's remainder). Long text: docs/notes/tier_notes/tier1.md, A1.24.",
        [f"{_PATH}.sampled_velocity", f"{_PATH}.sampled_acceleration"],
        [
            f"{_CURVE}test_central_differences_hold_the_exact_velocity_and_acceleration"
            "_within_their_ranges",
            f"{_CURVE}test_the_truncation_is_needed_and_the_range_is_narrowest_at_a_middle"
            "_spacing",
        ],
        kind="numerical",
        limit="Margin: the step h over the scale of the motion. The truncation is M3 h^2/6 for a velocity and M4 h^2/12 for an acceleration, a fraction (h/T)^2 with T the period (Taylor 1715; Lagrange's form of the remainder).",
        bend=NoBend("the sampling step is the caller's choice, and its truncation is declared, not bent"),
        lift="held",
        shown_by=("none yet", ),
        book="none yet",
    ),
    Assumption(
        "A1.14",
        "A scene states its number of axes",
        "A scene has one, two or three axes, chosen while it holds no body; a plane becomes space only when every z is exactly zero, and A0.43 bends the most axes to four. Long text: docs/notes/tier_notes/tier1.md, A1.14.",
        [
            f"{_SCENE}._checked_axes",
            "mathematics.analysis.calculus.curl",
            f"{_SCENE}.set_axes",
            f"{_SCENE}._change_dimension",
            "simulation.scene._with_axes",
            f"{_SCENE}._checked",
            f"{_SCENE}.add_object",
        ],
        [
            f"{_PLANE}test_a_scene_states_its_number_of_axes_and_refuses_any_other",
            "tests/test_universes_batch2.py::test_in_four_axes_gravitation_falls_as_1_over_r_cubed"
            "_and_a_slow_orbit_spirals_in",
            "tests/test_universes_batch2.py::test_four_axes_are_refused_in_ours_and_keep_gausss_power",
            f"{_PLANE}test_an_empty_scene_takes_its_number_of_axes_and_a_line_embeds_in_a_plane_and_back",
            f"{_PLANE}test_a_plane_becomes_space_with_every_body_in_z_0_and_back_only_when"
            "_all_stay_there",
        ],
        kind="scope",
        limit="Margin: none in value, the number is an integer checked exactly, and a z off zero is refused at the change, naming the body. Four axes make gravitation fall as 1/r^3 (Gauss's law).",
        bend="A1.14",
        lift="held",
        shown_by=("FOUR_AXES_ORBITS", "MOON_LIBRATION", "POINSOT_CONSTRUCTION", "PRECESSION_OF_THE_EQUINOXES", "TENNIS_RACKET_FLIP", "TOUTATIS_TUMBLES", ),
        book="none yet",
    ),
    Assumption(
        "A1.26",
        "A vector's length is Euclid's norm",
        "Every length the scene reads of a vector is Euclid's norm, √(v · v), unchanged by rotation; a bend may change it to manhattan or chebyshev, leaving the dot and cross products Euclid's. Long text: docs/notes/tier_notes/tier1.md, A1.26.",
        [
            f"{_SCENE}.set_norm",
            f"{_SCENE}._norm_refuses",
            "simulation.epistemic.bends._norm_admits",
            "simulation.epistemic.bends._norm_withholds",
            "simulation.observables.readings.figure",
            "simulation.observables.readings._snapshot",
            "physics.energy.energy.kinetic",
        ],
        [
            "tests/test_simulation_norm.py::test_the_norm_is_a_scene_choice_apart_from_the_metric",
            "tests/test_simulation_norm.py::test_a_turning_body_keeps_its_euclidean_speed_and"
            "_changes_its_manhattan_speed",
            "tests/test_simulation_norm.py::test_a_bent_norm_is_refused_where_a_part_reads"
            "_euclids_alone",
        ],
        kind="law",
        limit="Margin: the direction of the velocity. At 45 degrees the manhattan speed of (1, 1) is 2 against Euclid's 1.414, a 41 percent difference, so the work F · v dt no longer adds to the kinetic energy.",
        bend="A1.26",
        lift="held",
        shown_by=("MANHATTAN_SPEEDS", "NORMS_AROUND_THE_CIRCLE", "TAXICAB_CIRCLE", "TWO_NORMS_AT_ONCE", ),
        book="none yet",
    ),
    Assumption(
        "A1.27",
        "Coordinate frames are right-handed",
        "The frames the scene reads are right-handed, x × y = z; a bend may make them left-handed, reversing every cross product the scene reads, at the start only (A0.43). Long text: docs/notes/tier_notes/tier1.md, A1.27.",
        [
            "mathematics.geometry.handedness.product",
            "mathematics.geometry.handedness.handedness",
            "mathematics.geometry.handedness.reflect",
            f"{_SCENE}.cross",
            f"{_SCENE}.handedness",
            "simulation.observables.handedness.turning",
            "simulation.observables.handedness.triad",
            "simulation.observables.orbit_readings.kepler_state",
            "simulation.epistemic.bends._hand_admits",
            f"{_SCENE}._hand_refuses",
        ],
        [
            "tests/test_tier1_handedness.py::test_the_right_hand_rule_gives_x_cross_y_along_z_and_a"
            "_left_frame_reverses_it",
            "tests/test_tier1_handedness.py::test_a_reflected_frame_is_left_handed_and_its_cross"
            "_products_reverse",
            "tests/test_simulation_handedness.py::test_the_frame_is_right_handed_and_a_bend_makes_it_left"
            "_handed",
            "tests/test_simulation_handedness.py::test_a_wheels_turning_points_down_its_axle_and_a_bend"
            "_flips_it",
            "tests/test_simulation_handedness.py::test_a_helix_and_its_mirror_image_have_opposite_triads",
            "tests/test_simulation_handedness.py::test_an_orbits_eccentricity_holds_and_its_angular"
            "_momentum_flips",
            "tests/test_simulation_handedness.py::test_a_bend_is_refused_where_the_engine_takes_the"
            "_right_handed_product",
            "tests/test_simulation_handedness.py::test_a_bent_scene_refuses_the_parts_the_bend_does"
            "_not_reach",
            "tests/test_simulation_handedness.py::test_the_systems_angular_momentum_flips_in_a_left"
            "_handed_plane",
        ],
        kind="convention",
        bend="A1.27",
        lift="held",
        shown_by=("FLAT_CROSS_PRODUCT", "HANDEDNESS_SWEEP", "LEFT_HANDED_WORLD", "RIGHT_HAND_WHEEL", ),
        book="docs/book/src/03-space.md",
    ),
    Assumption(
        "A1.28",
        "A direction needs a vector away from zero",
        "The unit vector is the vector divided by its length, and a direction is taken only where every range keeps the vector away from zero; elsewhere it is refused as indeterminate. Long text: docs/notes/tier_notes/tier1.md, A1.28.",
        [
            "mathematics.geometry.metric._euclidean_direction",
            "mathematics.geometry.metric.Metric.direction",
        ],
        [
            f"{_MATH}test_the_euclidean_direction_is_its_exact_hull_and_a_vector_near_zero_has_none",
        ],
        kind="numerical",
        limit="Margin: the length's range over zero. Where it holds zero the direction is refused; inside the margin each component's range is exact over the box's corners (Moore 1966, interval analysis).",
        bend=NoBend("the direction at zero is undefined, so no bend supplies a value for it"),
        lift="held",
        shown_by=("none yet", ),
        book="none yet",
    ),
    Assumption(
        "A1.29",
        "A matrix: a rectangle of one dimension",
        "A matrix's rows have one length and its entries are quantities of one dimension; it acts on a vector of its number of columns, and two add only of one shape and one dimension. Long text: docs/notes/tier_notes/tier1.md, A1.29.",
        [
            f"{_MATRIX}.__init__",
            f"{_MATRIX}.apply",
            f"{_MATRIX}._zip",
            f"{_MATRIX}.__mul__",
            f"{_MATRIX}.compose",
            f"{_MATRIX}.transpose",
        ],
        [
            f"{_MATRIX_TESTS}test_the_reflection_I_minus_two_n_outer_n_holds_the_exact_mirror_image_of_a_vector",
            f"{_MATRIX_TESTS}test_the_outer_product_entries_are_products_with_the_product_dimension",
            f"{_MATRIX_TESTS}test_the_identity_acts_as_the_identity_and_a_matrix_refuses_what_is_not_a_rectangle",
            f"{_MATRIX_TESTS}test_the_transpose_exchanges_rows_and_columns_and_the_adjoint_law_holds_on_exact_entries",
            f"{_MATRIX_TESTS}test_the_product_of_two_matrices_is_exact_and_multiplies_the_determinants_and_the_action",
        ],
        kind="invariant",
        bend=NoBend("the shape and dimension rules are held in every mode, as the vector's are (A1.4)"),
        lift="held",
        shown_by=("none yet", ),
        book="none yet",
    ),
    Assumption(
        "A1.30",
        "A determinant is taken of a square matrix",
        "The determinant is taken of a square matrix, by the Leibniz sum of signed products, one entry from each row and column; its range's ends lie at corners, since it is linear in each entry. Long text: docs/notes/tier_notes/tier1.md, A1.30.",
        [f"{_MATRIX}.determinant", f"{_MATRIX}.determinant_hull"],
        [
            f"{_MATRIX_TESTS}test_the_determinant_of_the_columns_is_their_triple_product_on_every_corner_of_the_box",
            f"{_MATRIX_TESTS}test_the_determinant_follows_its_law_for_small_matrices_and_refuses_what_is_not_square",
            f"{_MATRIX_TESTS}test_the_determinant_range_is_within_rounding_of_the_exact_hull_over_the_box",
        ],
        kind="numerical",
        limit="Margin: the entries' ranges over the box. The determinant's range is exact over the corners, up to the outward rounding of A0.8 (Moore 1966, interval analysis).",
        bend=NoBend("the determinant is a function of the entries, with no physical value to bend"),
        lift="held",
        shown_by=("none yet", ),
        book="none yet",
    ),
    Assumption(
        "A1.31",
        "Cholesky only where pivots are surely positive",
        "Cholesky's method factors a shifted matrix only when it is square and symmetric and every pivot's range lies wholly above zero; a pivot reaching zero refuses it, with no proof of definiteness. Long text: docs/notes/tier_notes/tier1.md, A1.31.",
        [
            f"{_MATRIX}.cholesky_shifted",
            f"{_MATRIX}.least_eigenvalue_bound",
            f"{_MATRIX}.ldl_shifted",
            "mathematics.linalg.matrix._agreed",
        ],
        [
            f"{_MATRIX_TESTS}test_a_shift_below_the_least_eigenvalue_is_a_proven_bound_and_one_above_it_is_refused",
            f"{_MATRIX_TESTS}test_a_diagonal_matrix_has_its_least_entry_as_the_bound_and_a_non_symmetric_one_is_refused",
            f"{_MATRIX_TESTS}test_a_per_kilogram_matrix_has_a_proven_bound_on_its_least_eigenvalue_without_a_root",
            f"{_MATRIX_TESTS}test_the_ldl_pivots_multiply_to_the_exact_determinant_of_the_shifted_matrix",
        ],
        kind="numerical",
        limit="Margin: the least pivot's range over zero. A pivot reaching zero refuses the factorisation, so no bound is given where definiteness is unproven (Benoît 1924, the method of Cholesky; Golub and Van Loan 2013, ch. 4).",
        bend=NoBend("the factorisation is a proof with a refusal, and no bend sets a value of it"),
        lift="held",
        shown_by=("none yet", ),
        book="none yet",
    ),
    Assumption(
        "A1.32",
        "A polygon of kicks models a circle",
        "A body kicked toward the centre at n equal intervals moves on a polygon inscribed in the circle; its greatest gap from the circle, R(1 - cos(ωΔt/2)), lies within the model error R(ωΔt)²/8. Long text: docs/notes/tier_notes/tier1.md, A1.32.",
        [
            "physics.kinematics.polygon.polygon_gap",
            "physics.kinematics.polygon.polygon_model_error",
            "physics.kinematics.polygon.polygon_path",
        ],
        [
            "tests/test_tier1_polygon.py::test_each_gap_lies_within_its_model_error_and_the_gap_falls_as_one_over_n_squared",
            "tests/test_tier1_polygon.py::test_the_triangles_from_the_centre_to_the_sides_all_have_one_area",
        ],
        kind="idealisation",
        limit="Margin: ωΔt = 2π/n, the angle turned between kicks. The gap is R(ωΔt)²/8 to first order, so the polygon models the circle while ωΔt is small (Archimedes, Measurement of a Circle).",
        bend=NoBend("the kick interval is the scene's choice of step, and its model error is declared, not bent"),
        lift="held",
        shown_by=("none yet", ),
        book="none yet",
    ),
)

TIER = 1  # the tier that first makes these assumptions (item 111: discovered by simulation/epistemic/registry.py)
LAYER = "engine"
