"""Every assumption the simulation layer makes, with where it is enforced and
checked, in the engine's form (engine/tier0_kinematics_scalar/assumptions.py).
Each enforcing piece of code cites its id; tests/test_simulation_scene.py (for
Tier 0's, ASSUMPTIONS), tests/test_simulation_plane.py (for Tier 1's,
TIER1_ASSUMPTIONS) and tests/test_simulation_dynamics.py (for Tier 2's,
TIER2_ASSUMPTIONS), tests/test_simulation_energy.py (for Tier 3's,
TIER3_ASSUMPTIONS), tests/test_simulation_collisions.py (for Tier 4's,
TIER4_ASSUMPTIONS) and tests/test_simulation_gravitation.py (for Tier 5's,
TIER5_ASSUMPTIONS) fail the build if any named code or test is missing or the
citation is not there.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_SCENE = "simulation.scene.Scene"
_TESTS = "tests/test_simulation_scene.py::"

ASSUMPTIONS = (
    Assumption(
        "A0.22",
        "One clock per scene",
        "A scene has one clock; each step advances it once and moves every body by the same "
        "time step at once, so every reading in the scene is taken at the same moment (the "
        "spec's A0.1, held by the scene).",
        [f"{_SCENE}.step", f"{_SCENE}.time"],
        [f"{_TESTS}test_two_bodies_in_one_scene_share_one_clock"],
    ),
    Assumption(
        "A0.23",
        "Bodies never act on one another",
        "Each body steps on its own particle and no body's step reads another body: a body "
        "moves the same alone or in company (the spec's A0.3, held by the scene).",
        [f"{_SCENE}.step"],
        [f"{_TESTS}test_a_body_moves_the_same_alone_or_in_company"],
    ),
    Assumption(
        "A0.24",
        "Every run starts at t = 0",
        "A scene starts at t = 0, and Reset returns it there, every body at its start, every "
        "record cleared.",
        [f"{_SCENE}.reset"],
        [f"{_TESTS}test_reset_returns_the_scene_to_its_start"],
    ),
    Assumption(
        "A0.25",
        "Edits at the start set the start",
        "An edit of a body's position, velocity or acceleration at the start sets its start; "
        "an edit later changes its motion from that moment on, and Reset discards it.",
        [f"{_SCENE}._edit"],
        [f"{_TESTS}test_an_edit_at_the_start_sets_the_start_and_a_later_edit_lasts_until_reset"],
    ),
    Assumption(
        "A0.26",
        "Scheduled changes add to the acceleration and land on a step",
        "A body's acceleration is its given acceleration plus the sum of its scheduled changes "
        "in force: a change adds its acceleration from its moment, until its end if one is "
        "given, on top of what the body already has. Each change takes effect at the first "
        "step boundary whose time range reaches its moment or its end, since acceleration holds "
        "through each step (A0.15); a moment already passed cannot be scheduled. Re-opened in "
        "Tier 0 (re-opening 12): a change once replaced the acceleration.",
        [
            f"{_SCENE}.schedule_acceleration",
            f"{_SCENE}._apply_acceleration",
            f"{_SCENE}._total_acceleration",
            f"{_SCENE}._apply_due_changes",
        ],
        [
            f"{_TESTS}test_a_scheduled_change_takes_effect_at_the_first_step_whose_time_reaches_it",
            f"{_TESTS}test_a_rocket_burns_for_10s_then_coasts_up_to_3040_8m_and_back_down"
            "_at_55_3195s",
            "tests/test_tier0_superposed_changes.py::"
            "test_a_change_of_6_added_at_3_s_acts_on_top_of_minus_9_8_m_per_s2",
            "tests/test_tier0_superposed_changes.py::"
            "test_a_change_with_an_end_adds_only_until_its_end",
            "tests/test_tier0_superposed_changes.py::test_a_reset_undoes_an_edit_of_the_given"
            "_acceleration_and_the_change_adds_to_the_start",
            "tests/test_tier0_superposed_changes.py::"
            "test_a_change_made_in_this_run_is_not_removed_until_a_reset",
        ],
    ),
    Assumption(
        "A0.27",
        "Events are noticed at a step's end",
        "The simulation notices an event at the end of the step whose nominal values cross it; "
        "starting exactly at the watched value is no event.",
        [f"{_SCENE}._watch_step"],
        [
            f"{_TESTS}test_a_ball_dropped_in_a_scene_lands_where_the_calculator_says",
            f"{_TESTS}test_a_ball_thrown_up_at_14_7m_per_s_turns_at_1_5s_and_is_back_at_3s",
        ],
    ),
    Assumption(
        "A0.28",
        "Every event has a proven window",
        "An event lies after the last boundary at which the watched difference was surely on "
        "the side it came from and before the first at which it was surely on the other; a "
        "copy of the scene runs ahead to find the second, and the scene itself does not move.",
        [f"{_SCENE}._finish", f"{_SCENE}._run_ahead"],
        [
            f"{_TESTS}test_a_ball_dropped_in_a_scene_lands_where_the_calculator_says",
            f"{_TESTS}test_a_police_car_catches_a_speeder_passing_at_30m_per_s_after_20s_600m_on",
        ],
    ),
    Assumption(
        "A0.29",
        "Every step is checked",
        "After every step every body's simulated ranges must overlap the calculator's; if they "
        "do not, an error bound was broken, and the step raises ValidationError.",
        [f"{_SCENE}._validate"],
        [f"{_TESTS}test_every_step_checks_every_body_against_the_calculator"],
    ),
    Assumption(
        "A0.30",
        "An event is validated by its window",
        "An event is validated when its window holds the calculator's moment and every "
        "watched body's ranges over the window hold the calculator's states; it is refuted "
        "when they do not, and undetermined when the window or the moment is missing.",
        [f"{_SCENE}._verdict"],
        [
            f"{_TESTS}test_a_ball_thrown_up_at_14_7m_per_s_turns_at_1_5s_and_is_back_at_3s",
            f"{_TESTS}test_a_car_braking_from_30m_per_s_at_6m_per_s2_stops_after_5s_and_75m",
        ],
    ),
    Assumption(
        "A0.31",
        "Nothing stops a body",
        "At Tier 0 bodies pass through every place and through one another: the ground at "
        "x = 0 is a place that stops no body, and two bodies may be at one place at once.",
        [f"{_SCENE}.step"],
        [f"{_TESTS}test_bodies_pass_through_the_ground_and_through_each_other"],
    ),
    Assumption(
        "A0.32",
        "The calculator follows the same history",
        "The calculator's motion for a body starts from the body's start and takes every edit "
        "and every change of acceleration at the moment the simulation does, in closed form.",
        [f"{_SCENE}._begin_phase", f"{_SCENE}._edit"],
        [
            f"{_TESTS}test_an_edit_at_the_start_sets_the_start_and_a_later_edit_lasts_until_reset",
            f"{_TESTS}test_a_rocket_burns_for_10s_then_coasts_up_to_3040_8m_and_back_down"
            "_at_55_3195s",
        ],
    ),
    Assumption(
        "A0.33",
        "A run has a limit",
        "run() steps to the scene's stop, a finite one: at its time limit, or after "
        "RUN_STEP_LIMIT steps, it stops and says the stop was not reached. A stopping time "
        "at or before now is never reached: run() takes no step and says the stop was not reached.",
        [f"{_SCENE}.run"],
        [
            f"{_TESTS}test_a_watch_never_answered_runs_to_the_limit_and_says_so",
            f"{_TESTS}test_a_stop_at_or_before_now_is_never_reached_and_run_takes_no_step",
        ],
    ),
    Assumption(
        "A0.34",
        "Names and colours are not physics",
        "A body's id, name and colour are authoring facts: they change nothing in its motion.",
        ["simulation.scene.SceneObject", f"{_SCENE}.set_name", f"{_SCENE}.set_color"],
        [f"{_TESTS}test_names_and_colours_change_nothing_physical"],
    ),
    Assumption(
        "A0.35",
        "A step size is a surely positive time",
        "The scene's step size is a time and surely positive, as every time step is (A0.17).",
        [f"{_SCENE}._checked_step_size"],
        [f"{_TESTS}test_the_scene_refuses_wrong_dimensions_and_a_step_that_is_not_forward"],
    ),
    Assumption(
        "A0.36",
        "A jump is no motion",
        "Moving a body by hand, an edit of its position or velocity mid-run, is no motion: its "
        "watches start over from that moment, so the jump crosses nothing and no window "
        "reaches back across it.",
        [f"{_SCENE}._refresh_watches"],
        [f"{_TESTS}test_moving_a_body_by_hand_across_a_watched_place_is_no_crossing"],
    ),
    Assumption(
        "A0.37",
        "What depends on a body leaves with it",
        "Removing a body removes every watch, scheduled change and stop that depends on it.",
        [f"{_SCENE}.remove_object"],
        [f"{_TESTS}test_removing_a_body_removes_what_depends_on_it"],
    ),
    Assumption(
        "A0.38",
        "Events pair in order",
        "The k-th event the simulation notices for a watch is checked against the k-th moment "
        "the calculator reaches for it.",
        [f"{_SCENE}._run_ahead"],
        [f"{_TESTS}test_a_ball_thrown_up_at_14_7m_per_s_turns_at_1_5s_and_is_back_at_3s"],
    ),
    Assumption(
        "A0.39",
        "A refusal names the assumptions it enforces",
        "When the scene refuses a call or a step fails its check, the assumptions behind it "
        "are read from the code that raised it, which cites them: the ids on the line nearest "
        "above the raise, kept to those the registry names that function as enforcing; where "
        "nothing is cited there, from the failures that caused it, and then from the innermost "
        "registered enforcer the failure passed through. The sandbox names them beside the "
        "reason and flags them in the Assumptions panel, with the moment.",
        ["simulation.readings.assumptions_behind"],
        [f"{_TESTS}test_a_refusal_names_the_assumption_whose_enforcer_refused_it"],
    ),
    Assumption(
        "A0.40",
        "Measured figures keep their uncertainty; comparisons with them are statistical",
        "A measured figure enters with its source and the standard uncertainty sigma its "
        "source states, one standard deviation; a probable error, as older sources give, is "
        "converted, sigma = PE / 0.6745, and a stated maximum a, the bound a source gives its "
        "error, is read as a rectangular distribution, sigma = a / sqrt(3) (JCGM 100:2008, "
        "section 4.3.7). Its range spans 3 sigma either side. A theory's "
        "prediction, a proven range, agrees with it when some value the prediction allows lies "
        "within 3 sigma, disagrees when every value lies beyond 5 sigma, and is in tension "
        "between. Each verdict is statistical: a measurement proves no range. A figure printed "
        "without an uncertainty takes its sigma from the scatter of its table about a model, "
        "labelled so (it cannot test that model), or else is a statement, and every comparison "
        "with it is undecided. A measured bound is an upper limit, and a prediction beside it is "
        "allowed when some value it allows lies below the bound, else excluded.",
        [
            "simulation.data.measured",
            "simulation.data.compare",
            "simulation.data.Measurement.range",
            "simulation.readings.evidence",
            "simulation.data.scatter_estimated",
            "simulation.data.upper_limit",
        ],
        [
            "tests/test_simulation_data.py::test_a_measured_constant_keeps_its_source_and_its"
            "_range_spans_three_standard_uncertainties",
            "tests/test_simulation_data.py::test_a_prediction_agrees_within_three_sigma_disagrees"
            "_beyond_five_and_is_in_tension_between",
            "tests/test_simulation_data.py::test_an_older_sources_probable_error_becomes_a"
            "_standard_uncertainty",
            "tests/test_simulation_data.py::test_a_stated_maximum_becomes_a_standard_uncertainty"
            "_by_the_rectangular_rule",
            "tests/test_simulation_data.py::test_a_prediction_beside_an_upper_limit_is_allowed"
            "_or_excluded",
            "tests/test_simulation_data.py::test_a_table_printed_without_uncertainties_takes"
            "_sigma_from_its_scatter_labelled",
            "tests/test_simulation_data.py::test_a_figure_printed_without_an_uncertainty_decides"
            "_nothing",
        ],
    ),
    Assumption(
        "A0.43",
        "A scene's universe: an assumption bent is bent where it is enforced",
        "A scene may bend an assumption its tier registers as bendable: our universe's rule, "
        "the parameter that bends it and its allowed range are registered with it. The bend "
        "is a value of that parameter within its allowed range, chosen before a run or at any "
        "moment as its registration says, and refused otherwise, as is a bend that would leave "
        "outside its rule something the scene already holds. The code that enforces the "
        "assumption reads the scene's rule on the line of its check, and a refusal there names "
        "the assumption and the bend. A conservation law a bend withdraws is no longer promised, "
        "and the Laws table names the bend. Our universe's value unbends it.",
        [
            "simulation.universe.register_bend",
            "simulation.universe.bend_of",
            "simulation.universe.Universe.checked",
            f"{_SCENE}.bend",
            f"{_SCENE}.laws",
            f"{_SCENE}.law_bends",
        ],
        [
            "tests/test_simulation_universe.py::test_a_bend_is_registered_once_and_a_scene_bends"
            "_only_what_is_registered",
            "tests/test_simulation_universe.py::test_a_bend_lies_within_its_allowed_range_and_is"
            "_chosen_before_a_run",
            "tests/test_simulation_universe.py::test_a_bent_check_names_the_assumption_and_the"
            "_bend_when_it_refuses",
            "tests/test_simulation_universe.py::test_a_law_a_bend_withdraws_is_not_promised_and"
            "_names_the_bend",
        ],
    ),
    Assumption(
        "A0.46",
        "A clock register counts whole ticks",
        "A scene may keep its time as an embedded computer did: a count of ticks times the tick "
        "as a register holds it (A0.44). The scene's clock stays exact; the register's time and "
        "its lag behind the clock, n times the tick less its cut, are readings. The count is "
        "the time over the tick, and a time that is no whole number of ticks is refused.",
        [
            "simulation.history.HistoryMixin.register_ticks",
            "simulation.history.HistoryMixin.register_time",
            "simulation.history.HistoryMixin.register_lag",
        ],
        [
            "tests/test_tier0_history.py::test_the_patriot_clock_after_100_hours_lags_0_3433_seconds",
            "tests/test_tier0_history.py::test_a_register_refuses_a_time_that_is_no_whole_number"
            "_of_ticks",
        ],
    ),
    Assumption(
        "A0.47",
        "A body on a rate law moves by its law alone",
        "A body whose velocity is k x lives on a line and is stepped with the rest, on the one "
        "clock, and checked each step against x0 e^(k t). It takes no given velocity or "
        "acceleration, scheduled or set, and no watch: its law gives both, and its calculator "
        "has no closed-form roots.",
        [
            "simulation.history.HistoryMixin.add_rate_object",
            "simulation.history.HistoryMixin._refuse_rate_body",
            f"{_SCENE}._phase",
        ],
        [
            "tests/test_tier0_history.py::test_a_scene_runs_sagredos_rule_and_checks_it_against"
            "_the_exponential",
        ],
    ),
)

_READINGS = "simulation.readings"
_PLANE = "tests/test_simulation_plane.py::"

TIER1_ASSUMPTIONS = (
    Assumption(
        "A1.14",
        "A scene states its number of axes",
        "A scene has one axis, two or three, chosen freely while it holds no body. With "
        "bodies, before a run, a plane becomes space, every vector it holds given a z of "
        "exactly zero, so every body stays in the plane z = 0; and space becomes a plane "
        "only when every vector's z is exactly zero and no watch asks along z, or the change "
        "is refused, naming what lies out of the plane. A line's bodies keep their one axis, "
        "and a rigid body its two. On a line the values are quantities and the bodies Tier "
        "0's Particle1D; in two or three axes the values are vectors of exactly that many "
        "axes and the bodies Tier 1's Particle. A scene's universe may bend the most axes to "
        "four (A0.43), chosen while the scene holds no body and no field: gravitation there "
        "falls as 1 / r^3 by Gauss's law, and the laws' check takes the exterior derivative's "
        "parts in place of the curl.",
        [
            f"{_SCENE}._checked_axes",
            "engine.tier5_gravitation.calculus.curl",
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
            f"{_PLANE}test_an_empty_scene_takes_its_number_of_axes_and_a_line_keeps_its_own",
            f"{_PLANE}test_a_plane_becomes_space_with_every_body_in_z_0_and_back_only_when"
            "_all_stay_there",
        ],
    ),
    Assumption(
        "A1.15",
        "A watch names its axis",
        "In two or three axes a watch asks about one named axis: when a component of position "
        "or velocity reaches a value, or when two bodies line up along it. The simulation's "
        "crossing and the calculator's moments are both found on that axis, the calculator's "
        "by Tier 0's closed form on its components; on a line no axis is named.",
        [f"{_SCENE}._watched_axis", f"{_SCENE}._difference", f"{_SCENE}._roots_from_phases"],
        [
            f"{_PLANE}test_a_scene_states_its_number_of_axes_and_refuses_any_other",
            f"{_PLANE}test_the_dart_aimed_at_the_falling_monkey_hits_it_5_1m_up_after_1s",
            f"{_PLANE}test_watch_labels_name_the_axis",
        ],
    ),
    Assumption(
        "A1.16",
        "Every step checks every axis",
        "After every step each body's position and velocity agree with the calculator's on "
        "every axis, or the step fails: an axis that drifts out of its range is never hidden "
        "by the others.",
        [f"{_SCENE}._validate"],
        [
            f"{_PLANE}test_every_step_checks_every_axis_against_the_calculator",
            f"{_PLANE}test_edits_and_scheduled_changes_in_a_flat_scene_are_followed_by_the"
            "_calculator",
        ],
    ),
    Assumption(
        "A1.17",
        "An event's window holds every axis",
        "The state window of an event holds each axis of position and velocity over the "
        "event's proven time window: each axis's hull of its recorded ranges, the position's "
        "widened by that axis's own bulge between boundaries, |a_i|*dt**2/8.",
        [f"{_SCENE}._state_windows"],
        [
            f"{_PLANE}test_a_ball_launched_at_45_degrees_tops_out_at_10_2m_and_lands_40_8m_away",
            f"{_PLANE}test_a_kick_turned_30_degrees_round_lands_40_8m_away_in_a_solid_scene",
        ],
    ),
    Assumption(
        "A1.18",
        "A vector reads axis by axis",
        "Whatever leaves the simulation gives a vector component by component, each with its "
        "own range, and its length besides; a run records and writes out a column per axis.",
        [f"{_READINGS}.figure", f"{_READINGS}.history_csv", "simulation.scene.Trace"],
        [
            f"{_PLANE}test_a_snapshot_of_a_flat_scene_reads_each_body_axis_by_axis_with_its"
            "_telemetry",
            f"{_PLANE}test_a_flat_run_writes_out_as_csv_with_a_column_per_axis",
        ],
    ),
    Assumption(
        "A1.19",
        "Relative motion is read from the engine",
        "One body's motion seen from another is the engine's Galilean subtraction of their "
        "velocities and positions (A1.13), read by the simulation, and worked out by the engine alone; a "
        "line scene, Tier 0's, has none.",
        [f"{_READINGS}.relative"],
        [f"{_PLANE}test_a_boat_seen_from_a_float_drifting_with_the_current_moves_straight_across"],
    ),
    Assumption(
        "A1.25",
        "A prescribed path is read at the scene's clock",
        "A body on a prescribed path is placed by the engine's closed form at the scene's time; "
        "no integrator steps it, so it carries no declared error, and the readings split its "
        "acceleration along T and N and about its pole, in a scene of two or three axes.",
        ["simulation.prescribed.PrescribedMixin.add_path", "simulation.prescribed.rows"],
        [
            "tests/test_simulation_paths.py::test_a_path_is_read_at_the_scenes_clock_and_split",
            "tests/test_simulation_paths.py::test_a_path_needs_a_plane_or_a_solid_scene_of_its"
            "_own_axes",
        ],
    ),
    Assumption(
        "A1.26",
        "A vector's length is Euclid's norm",
        "Every length the scene reads of a vector, a speed, a force's size, the kinetic energy "
        "½ m |v|², is Euclid's, √(v · v): the norm that comes from the dot product, and the one "
        "a rotation leaves unchanged. Distances between places are A1.3's metric, a rule of "
        "its own. A bend may change the norm to manhattan or chebyshev (the max norm), at any "
        "moment (A0.43); the dot product and the cross product, and with them every force, "
        "every motion and the bound on a planet's turning left out, stay Euclid's, so the "
        "work F · v dt no longer adds up to the kinetic energy and energy is withdrawn where a "
        "velocity turns. Rigid and static bodies, charges, Einstein's mechanics and the "
        "systems read their speeds by Euclid's norm alone, and refuse a bent one.",
        [
            f"{_SCENE}.set_norm",
            f"{_SCENE}._norm_refuses",
            "simulation.bends._norm_admits",
            "simulation.bends._norm_withholds",
            f"{_READINGS}.figure",
            f"{_READINGS}.snapshot",
            "engine.tier3_energy.energy.kinetic",
        ],
        [
            "tests/test_simulation_norm.py::test_the_norm_is_a_scene_choice_apart_from_the_metric",
            "tests/test_simulation_norm.py::test_a_turning_body_keeps_its_euclidean_speed_and"
            "_changes_its_manhattan_speed",
            "tests/test_simulation_norm.py::test_a_bent_norm_is_refused_where_a_part_reads"
            "_euclids_alone",
        ],
    ),
    Assumption(
        "A1.27",
        "Coordinate frames are right-handed",
        "The frames the scene reads are right-handed: x × y = z, and the cross product a × b "
        "is the vector at right angles to both, turning a toward b by the right hand, whose "
        "sign is fixed by the engine's Vector.cross (A1.6). The triple product e1 · (e2 × e3) "
        "of a right-handed frame is +1, and a reflection turns it to -1. A bend may make the "
        "frames left-handed, every cross product the scene reads through Scene.cross then "
        "changing sign, at the start only (A0.43). The readings of a direction, the wheel's ω = "
        "r × v / r², a helix's triad and the orbit's angular momentum h, change sign with it; "
        "a product of two cross products, the eccentricity vector e, and every measured length "
        "and angle do not. The engine's own products (the Lorentz force, a torque, a contact) "
        "stay right-handed, so a scene holding charges, magnetic sources, fields that move or "
        "rigid bodies refuses the bend, and a bent scene refuses each of them when it is added.",
        [
            "engine.tier1_vectors.handedness.product",
            "engine.tier1_vectors.handedness.handedness",
            "engine.tier1_vectors.handedness.reflect",
            f"{_SCENE}.cross",
            f"{_SCENE}.handedness",
            "simulation.handedness.turning",
            "simulation.handedness.triad",
            "simulation.orbit_readings.kepler_state",
            "simulation.bends._hand_admits",
            f"{_SCENE}._hand_refuses",
        ],
        [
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
    ),
)

_DYNAMICS = "tests/test_simulation_dynamics.py::"

TIER2_ASSUMPTIONS = (
    Assumption(
        "A2.11",
        "A body with a mass is moved by its forces",
        "A body with a mass is Tier 2's particle: each step every force on it, its weight and "
        "its named forces, is applied to it for that step alone, and it is never given an "
        "acceleration, by an edit or a schedule.",
        [
            f"{_SCENE}.step",
            f"{_SCENE}.set_acceleration",
            f"{_SCENE}.schedule_acceleration",
        ],
        [
            f"{_DYNAMICS}test_the_same_200N_push_for_2s_speeds_a_20kg_cart_to_20m_per_s_and_a"
            "_1000kg_car_to_0_4",
            f"{_DYNAMICS}test_a_body_with_a_mass_is_never_told_its_acceleration_and_its_mass_is"
            "_chosen_before_a_run",
        ],
    ),
    Assumption(
        "A2.12",
        "A force lasts until it is changed",
        "A body's named force acts from the moment it is set, by hand or by a schedule, until "
        "it is changed or ended; set at the start it is part of the start, and Reset brings "
        "back the forces the body started with.",
        [
            f"{_SCENE}.set_force",
            f"{_SCENE}.schedule_force",
            f"{_SCENE}._apply_due_changes",
            f"{_SCENE}.reset",
        ],
        [
            f"{_DYNAMICS}test_reset_brings_back_the_start_forces_and_a_later_force_lasts_until"
            "_reset",
            f"{_DYNAMICS}test_the_same_200N_push_for_2s_speeds_a_20kg_cart_to_20m_per_s_and_a"
            "_1000kg_car_to_0_4",
        ],
    ),
    Assumption(
        "A2.13",
        "The calculator follows a = F / m",
        "For a body with a mass, each stretch of the calculator's motion has the acceleration "
        "its forces give, F / m, the forces summed from zero in the order the particle adds "
        "them, weight first; each change of a force begins a new stretch.",
        [f"{_SCENE}._forces_on", f"{_SCENE}._net_force", f"{_SCENE}._acceleration"],
        [
            f"{_DYNAMICS}test_a_1kg_block_under_5N_reaches_10m_per_s_and_10m_after_2s",
            f"{_DYNAMICS}test_balanced_forces_leave_a_puck_at_its_velocity_and_forces_add_as"
            "_vectors",
        ],
    ),
    Assumption(
        "A2.14",
        "One uniform field per scene",
        "A scene has at most one uniform field g, a field of its environment, set, changed or "
        "taken away at any moment; every body with a mass registered to it weighs m g in it, "
        "and a body without a mass is not pulled: its acceleration is given.",
        [f"{_SCENE}.set_gravity", f"{_SCENE}._forces_on", f"{_SCENE}.weight"],
        [
            f"{_DYNAMICS}test_a_2kg_and_a_10kg_ball_dropped_together_from_20m_land_together_at"
            "_2_0203s",
            f"{_DYNAMICS}test_a_body_with_a_mass_is_never_told_its_acceleration_and_its_mass_is"
            "_chosen_before_a_run",
        ],
    ),
    Assumption(
        "A2.15",
        "A push between two bodies is a pair",
        "A push between two bodies is set, scheduled and ended as a pair: the force on one and "
        "its opposite on the other, under one name (Newton's third law, A2.18); with the third "
        "law turned off, the force on the first alone (A2.19).",
        [f"{_SCENE}.set_force_pair", f"{_SCENE}.schedule_force_pair"],
        [f"{_DYNAMICS}test_two_skaters_pushing_apart_feel_one_push_equal_and_opposite"],
    ),
    Assumption(
        "A2.16",
        "A mass is chosen before a run",
        "A body's mass may be chosen at the start; during a run only a rocket's engine "
        "changes it (the spec's A2.1, held by the scene, re-opened at A4.15).",
        [f"{_SCENE}.set_mass"],
        [
            f"{_DYNAMICS}test_a_body_with_a_mass_is_never_told_its_acceleration_and_its_mass_is"
            "_chosen_before_a_run"
        ],
    ),
    Assumption(
        "A2.17",
        "A mass needs vectors",
        "Bodies with a mass, their forces and the field are vectors: they live in scenes of two "
        "or three axes; Tier 0's line has none.",
        [f"{_SCENE}.add_body", f"{_SCENE}.set_gravity"],
        [f"{_DYNAMICS}test_masses_and_forces_are_refused_where_they_do_not_belong"],
    ),
    Assumption(
        "A2.18",
        "The third law: every interaction is a pair",
        "Every interaction between two bodies is a pair at one instant: the push the first "
        "gives the second and the push the second gives the first are equal and opposite, "
        "F_12 = -F_21, and so are their integrals over an instant, a collision's or a contact "
        "point's impulses. A push between two bodies, gravitation's pulls between two members, "
        "a collision and a contact point are each made as such a pair, one end the other's "
        "reaction, and one end of a push set as a pair is never changed alone. After every "
        "step each pair's sum must hold zero within its ranges, or the step fails naming the "
        "pair. Gravitation's pulls, a collision's impulses and a contact point's lie along one "
        "line; a push between two bodies may point anywhere, so it keeps the total momentum "
        "and may turn the pair about the origin. The law holds where action is instantaneous "
        "(the spec's A5): a contact, and Newton's gravitation, which acts at once across any "
        "distance. Between moving charges it fails (Tier 11a, A11.13): a charge moving at v makes "
        "a magnetic field (mu0 / 4 pi) q v x r / r^3, and the magnetic forces two moving charges "
        "give each other are unequal and off the line between them. Where a charge moves in "
        "another's magnetic field the scene withholds momentum and angular momentum (A11.17), "
        "and the forces are made as no pair; Tier 11c finds the missing momentum in the field.",
        [
            f"{_SCENE}.set_force_pair",
            f"{_SCENE}.schedule_force_pair",
            f"{_SCENE}.interactions",
            f"{_SCENE}.laws",
            "simulation.interactions.Pairs.register",
            "simulation.interactions.refuse_one_end",
            "simulation.interactions.interactions",
            "simulation.interactions.promises",
            "simulation.scene.Collision",
            "engine.tier2_dynamics.pairs.reaction",
            "engine.tier2_dynamics.pairs.balanced",
            "engine.tier4_momentum.collisions.elastic",
            "engine.tier4_momentum.collisions.stuck",
            "engine.tier5_gravitation.fields.Gravitation.pair_force",
            "engine.tier5_gravitation.fields.Gravitation.forces",
            "engine.tier7_collision.solver.apply_impulse",
            "simulation.charges.Charges.withheld",
        ],
        [
            f"{_DYNAMICS}test_two_skaters_pushing_apart_feel_one_push_equal_and_opposite",
            f"{_DYNAMICS}test_every_interaction_is_a_pair_whose_sum_holds_zero_at_every_step",
            f"{_DYNAMICS}test_a_pair_that_does_not_sum_to_zero_fails_the_step_naming_the_third"
            "_law",
            f"{_DYNAMICS}test_a_push_set_as_a_pair_keeps_momentum_and_one_end_is_never_set_alone",
            "tests/test_tier2_dynamics.py::test_a_push_returns_its_reaction_and_a_pair_sums_to"
            "_zero_within_its_ranges",
            "tests/test_simulation_charges.py::test_two_moving_charges_feel_magnetic_forces_that"
            "_are_no_pair",
        ],
    ),
    Assumption(
        "A2.19",
        "The third law may be turned off",
        "A scene may turn Newton's third law off for pushes between two bodies, before a run: "
        "a push set as a pair then acts on its first body alone, its reaction never made, a "
        "scheduled reaction included. Collisions, contacts and gravitation keep their pairs; "
        "the bend of A4.3 reaches a collision's and a contact point's. "
        "The step's check applies the bent law: a push carries no reaction on its second body, "
        "or the step fails. The environment no longer promises momentum, energy or angular "
        "momentum for the pair, and the Laws table says why: the two bodies' total momentum "
        "changes by the push's impulse. The switch is a bend of the scene's universe (A0.43): "
        'set_third_law(on) is bend("A2.19", on), and the Universe panel shows it.',
        [
            f"{_SCENE}.set_third_law",
            f"{_SCENE}.third_law",
            f"{_SCENE}.remake_reactions",
            "simulation.bends._third_law_withholds",
            f"{_SCENE}.set_force_pair",
            f"{_SCENE}.laws",
            f"{_SCENE}._apply_due_changes",
            "simulation.interactions.reaction_of",
            "simulation.interactions.check",
            "simulation.interactions.promises",
        ],
        [
            f"{_DYNAMICS}test_with_the_third_law_off_a_push_acts_on_the_first_alone_and"
            "_momentum_is_not_promised",
            f"{_DYNAMICS}test_with_the_third_law_off_a_reaction_found_fails_the_step",
            "tests/test_simulation_universe.py::test_the_third_law_is_a_bend_of_a2_19_and_its"
            "_scene_call_the_same",
        ],
    ),
    Assumption(
        "A2.20",
        "A frame that accelerates is read from the scene's own",
        "The scene steps in its own frame, inertial (A2.10). It may be read from a frame riding "
        "a body with a mass: its origin at the body's centre X, its axes parallel to the "
        "scene's. There a body reads x' = x - X, v' = v - V and a' = a - A, and the first two "
        "laws hold once the frame force -m A is counted on every body. After every step, with "
        "the frame's forces counted, each body's a' less the forces counted over its mass must "
        "hold zero within its ranges, or the step fails. Uncounted, the readings show the laws "
        "failing wherever A is not zero.",
        [
            f"{_SCENE}.set_frame",
            f"{_SCENE}.set_fictitious_forces",
            f"{_SCENE}.frame_view",
            f"{_SCENE}.step",
            "simulation.frames.observe",
            "simulation.frames.check",
            "simulation.readings.frame",
            "engine.tier2_dynamics.frames.seen",
            "engine.tier2_dynamics.frames.frame_force",
            "engine.tier2_dynamics.frames.unexplained",
            "engine.tier2_dynamics.frames.holds",
        ],
        [
            f"{_DYNAMICS}test_in_a_falling_elevator_the_laws_hold_once_the_frame_force_is_counted",
            f"{_DYNAMICS}test_a_frame_force_left_out_of_the_count_fails_the_step",
        ],
    ),
    Assumption(
        "A2.21",
        "Inertia is the same in every direction",
        "A body's inertia is one number, its mass, whichever way it is pushed, so a net force "
        "gives an acceleration along itself. A scene's universe may bend that (A0.43): the "
        "mass is then the tensor m (1 + δ ŷŷ), δ above -0.5 and at most 1, and a = M⁻¹ F; the "
        "World steps every body with a mass, and a line, rigid bodies, springs, charges, "
        "collisions, relativity and Aristotle's law are refused. Drever's 1961 nuclear "
        "precession bounds δ below 5e-23.",
        [
            "engine.tier2_dynamics.closed_form.acceleration",
            "engine.tier2_dynamics.closed_form.checked_anisotropy",
            f"{_SCENE}.step",
        ],
        [
            "tests/test_universes_batch2.py::test_with_inertia_heavier_along_y_a_push_at_45"
            "_degrees_accelerates_at_33_7_degrees",
        ],
    ),
)

_READ = "simulation.readings"
_ENERGY = "tests/test_simulation_energy.py::"

TIER3_ASSUMPTIONS = (
    Assumption(
        "A3.8",
        "Potential energy is zero at the scene's origin",
        "A body's potential energy in the scene's field is measured from the scene's origin, "
        "where a ground at y = 0 would be: only its changes are physical, and the origin is the "
        "one reference every reading shares.",
        [f"{_SCENE}.field_potential", f"{_READ}.energy"],
        [
            f"{_ENERGY}test_a_body_without_a_mass_has_no_energy_and_a_snapshot_reads_each_bodys",
            f"{_ENERGY}test_a_2kg_ball_dropped_from_20m_keeps_392J_in_range_while_its_nominal"
            "_energy_climbs",
        ],
    ),
    Assumption(
        "A3.9",
        "Energy is read after each step, and nothing in a step uses it",
        "The scene never consults an energy: the readings work energies out with Tier 3's "
        "functions from the scene's states after its steps, and reading them changes nothing in "
        "the run.",
        [f"{_READ}.energy", f"{_READ}.energy_history", f"{_READ}.power"],
        [
            f"{_ENERGY}test_reading_the_energy_changes_nothing_in_the_run",
            f"{_ENERGY}test_the_power_of_each_force_is_force_dot_velocity_now",
        ],
    ),
    Assumption(
        "A3.10",
        "Work is counted stretch by stretch",
        "Each named force and the weight do work F . d over every stretch of the calculator's "
        "motion in which they are constant, d the body's simulated displacement over the steps "
        "that stretch drove; a body moved by hand jumps at one moment, with no displacement and "
        "no work.",
        [f"{_READ}.work_done", f"{_SCENE}._phase", "simulation.scene.Phase"],
        [
            f"{_ENERGY}test_a_1kg_block_pushed_by_5N_for_2s_has_50J_of_work_done_on_it_and"
            "_gains_50J",
            f"{_ENERGY}test_a_model_rockets_thrust_and_weight_together_do_the_work_its_kinetic"
            "_energy_shows",
            f"{_ENERGY}test_a_jump_by_hand_does_no_work_and_a_velocity_set_by_hand_starts_the"
            "_account_over",
        ],
    ),
    Assumption(
        "A3.11",
        "A velocity set by hand is no work",
        "Setting a body's velocity by hand changes its kinetic energy with no force: the "
        "work-energy account starts over from that moment.",
        [f"{_READ}.work_done"],
        [
            f"{_ENERGY}test_a_jump_by_hand_does_no_work_and_a_velocity_set_by_hand_starts_the"
            "_account_over"
        ],
    ),
    Assumption(
        "A3.13",
        "A scene's dissipated heat warms its bath",
        "A scene may hold one closed bath of a given heat capacity: the heat its dashpots, drag "
        "and meetings make (A9.18) all goes into it, and its rise is that heat over the capacity "
        "(A3.12). A scene without a bath has no rise to read (re-opening 1).",
        ["simulation.history.HistoryMixin.bath_warming",
         "simulation.history.HistoryMixin.set_heat_bath"],
        [
            "tests/test_tier3_heat.py::test_a_weight_falling_through_drag_warms_the_bath_by_the"
            "_heat_the_drag_made"
        ],
    ),
)

_COLLIDE = "tests/test_simulation_collisions.py::"
_ROCKETS = "tests/test_tier4_rocket.py::"

TIER4_ASSUMPTIONS = (
    Assumption(
        "A4.8",
        "Radii and collisions are chosen before a run",
        "A body with a mass may have a radius, a length; the scene's bodies pass through each "
        "other, collide elastically or stick, as chosen; both are chosen before a run.",
        [f"{_SCENE}.set_collisions", f"{_SCENE}.set_radius", f"{_SCENE}.add_body"],
        [f"{_COLLIDE}test_collisions_are_chosen_before_a_run_and_a_radius_is_a_length"],
    ),
    Assumption(
        "A4.9",
        "Contacts are resolved at the end of a step",
        "After each step every pair of bodies with a radius that touch while closing collides "
        "there and then, pair after pair, by Tier 4's closed form; the true moment of contact "
        "lies within that step. The calculator starts a new stretch for each body from its new "
        "velocity, and every step is still checked against it.",
        [f"{_SCENE}._collide", f"{_SCENE}._begin_phase"],
        [
            f"{_COLLIDE}test_a_billiard_ball_at_2m_per_s_stops_and_the_struck_one_leaves_at_2",
            f"{_COLLIDE}test_equal_balls_meeting_off_centre_leave_at_right_angles",
        ],
    ),
    Assumption(
        "A4.10",
        "Every contact is checked",
        "Each contact is logged with its bodies' velocities, total momentum and total kinetic "
        "energy before and after; the momentum must be kept, and the kinetic energy too if the "
        "collision is elastic, or the step fails. Where a bend of A4.3 sets the reaction, the "
        "first body's impulse must be minus the reaction times the second's, and an elastic "
        "collision's closing speed must reverse whole (A0.43).",
        [
            f"{_SCENE}._collide",
            "simulation.scene.Collision",
            "simulation.scene._reverses",
            "simulation.readings.collision_rows",
        ],
        [
            f"{_COLLIDE}test_2kg_at_3m_per_s_sticking_to_1kg_at_rest_go_on_together_at_2_losing"
            "_3_of_9_J",
            f"{_COLLIDE}test_an_isolated_scenes_total_momentum_never_changes",
        ],
    ),
    Assumption(
        "A4.11",
        "A collision's velocity is no motion for a watch",
        "The velocity a collision sets is set in an instant: a watch starts over from it, as "
        "from an edit by hand, and the work account starts over too.",
        [f"{_SCENE}._collide", "simulation.readings.work_done"],
        [
            f"{_COLLIDE}test_a_collision_starts_the_work_account_over_and_a_snapshot_reads"
            "_contacts_and_momentum"
        ],
    ),
    Assumption(
        "A4.12",
        "A scene that does not collide lets bodies pass",
        "Unless the scene collides its bodies, they pass through each other as at the tiers "
        "before, whatever their radii.",
        [f"{_SCENE}.set_collisions", f"{_SCENE}._collide"],
        [f"{_COLLIDE}test_a_scene_that_does_not_collide_lets_bodies_pass_through_each_other"],
    ),
    Assumption(
        "A4.15",
        "A rocket's mass changes during a run, by its engine alone",
        "A rocket is a body with stages chosen before a run, each a dry mass, a propellant, a "
        "mass flow and an exhaust speed, burning in turn along a thrust direction of length 1. "
        "The stage burning throws out one parcel a step, mdot h, the last the propellant left, "
        "so a burn ends on a step; the body carries T = (dm / h) c d for that step and is "
        "lighter by dm after it, and a spent stage drops its dry mass. No other mass changes "
        "during a run (A2.1). The momentum of the exhaust and the dropped stages is booked "
        "with the system's; their energy and angular momentum are not, and the laws withdraw "
        "those two while a rocket has stages.",
        [
            f"{_SCENE}.set_mass",
            f"{_SCENE}.add_stage",
            f"{_SCENE}._burn_rockets",
            f"{_SCENE}._reset_rockets",
            f"{_SCENE}.rockets_withheld",
            "simulation.rockets._unit",
        ],
        [
            f"{_ROCKETS}test_a_rockets_stepped_gain_closes_on_tsiolkovskys_as_the_step_shrinks",
            f"{_ROCKETS}test_a_mass_changes_during_a_run_only_by_an_engine",
            f"{_ROCKETS}test_two_stages_drop_their_dry_masses_and_keep_the_systems_momentum",
        ],
    ),
    Assumption(
        "A4.16",
        "The collision law: the vector momentum is kept",
        "A collision's impulses are a pair, equal and opposite, so the vector momentum is kept "
        "(A4.3, A4.10). A scene may bend the law (A0.43): Descartes's seven rules of impact "
        "(Principia philosophiae, 1644, Part II, arts. 46 to 52) decide a collision along the "
        "line of centres, with the quantity of motion, size times speed, kept and the vector "
        "momentum not; a body's motion across that line is kept. Two bodies of unequal sizes "
        "head on at unequal speeds have no rule, and the run refuses them. Our universe keeps "
        "the pair.",
        [
            f"{_SCENE}._collide",
            "simulation.scene._descartes_after",
            "simulation.bends._law_admits",
            "simulation.bends._law_withholds",
            "simulation.interactions._collisions",
            "simulation.interactions.check",
            "engine.tier4_momentum.descartes.collide",
        ],
        [
            "tests/test_tier4_descartes.py::test_each_rule_is_the_collision_a_scene_gives_on_a_line",
            "tests/test_tier4_descartes.py::test_the_scene_keeps_the_quantity_of_motion_and_loses_the_vector_momentum",
            "tests/test_tier4_descartes.py::test_an_oblique_head_on_collision_acts_along_the_line_of_centres_and_keeps_the_transverse",
            "tests/test_tier4_descartes.py::test_the_bend_is_admitted_in_two_axes_and_refused_with_shapes",
            "tests/test_tier4_descartes.py::test_two_bodies_meeting_at_unequal_speeds_head_on_are_refused_by_the_run",
            "tests/test_viz_universe.py::test_descartes_rules_of_impact_are_chosen_and_undone_from_the_universe_panel",
        ],
    ),
)

_ORBIT = "tests/test_simulation_gravitation.py::"

TIER5_ASSUMPTIONS = (
    Assumption(
        "A5.7",
        "An integrator is chosen before a run",
        "Every body with a mass is stepped by the scene's integrator, chosen before a run: "
        "explicit Euler, Tier 0's and the default, symplectic Euler, or velocity Verlet, the "
        "engine's World stepping them together.",
        [f"{_SCENE}.set_integrator", f"{_SCENE}.step", f"{_SCENE}.world", f"{_SCENE}._own_world"],
        [
            f"{_ORBIT}test_the_integrator_is_chosen_before_a_run_and_gravitation_at_any_moment",
            f"{_ORBIT}test_a_copy_of_a_scene_under_gravitation_steps_on_its_own_forces",
            f"{_ORBIT}test_a_ball_falling_100s_under_verlet_keeps_its_energy_and_passes_every"
            "_check",
        ],
    ),
    Assumption(
        "A5.8",
        "Gravitation between bodies is a field of the environment",
        "The bodies with a mass registered to it pull one another by Newton's gravitation, "
        "turned on or off at any moment; the scene's field and their named forces act beside it. "
        "Each pull is read as a force on the body, and the net force on it includes them.",
        [
            f"{_SCENE}.set_gravitation",
            f"{_SCENE}._law",
            f"{_SCENE}._acceleration",
            f"{_SCENE}.pulls",
            f"{_SCENE}.net_force",
        ],
        [
            f"{_ORBIT}test_a_moon_circling_a_planet_keeps_the_systems_momentum_and_energy",
            f"{_ORBIT}test_each_pull_is_a_force_on_the_body_and_the_net_force_includes_them",
        ],
    ),
    Assumption(
        "A5.9",
        "Under gravitation there is no calculator",
        "Bodies pulling one another have no closed-form motion: they are not checked against a "
        "calculator, their events are undetermined, and their ranges are the World's: its "
        "truncation estimated (A5.6), its inputs' ranges and its rounding proven (A5.23 to "
        "A5.25). The acceleration read for such a body is the one the World's next step applies, "
        "taken at the bodies' nominal places.",
        [
            f"{_SCENE}._calculated",
            f"{_SCENE}._validate",
            f"{_SCENE}._calculator_roots",
            f"{_SCENE}._run_ahead",
            f"{_SCENE}._acceleration",
            f"{_SCENE}.reading",
            f"{_SCENE}.calculator_state",
        ],
        [f"{_ORBIT}test_under_gravitation_there_is_no_calculator_and_events_are_undetermined"],
    ),
    Assumption(
        "A5.10",
        "The system's momentum and energy are read instead",
        "Where nothing checks each body, the whole system's total momentum and mechanical "
        "energy, kinetic plus the field's and every pair's potential, are read after each step: "
        "diagnostics, and no step uses them.",
        [
            "simulation.readings.system_energy",
            "simulation.readings.system",
            "simulation.readings.system_history",
            f"{_SCENE}.total_momentum",
        ],
        [
            f"{_ORBIT}test_a_moon_circling_a_planet_keeps_the_systems_momentum_and_energy",
            f"{_ORBIT}test_explicit_euler_in_orbit_gains_energy_every_turn",
            f"{_ORBIT}test_the_system_reading_holds_its_momentum_and_energy_beside_their_start",
        ],
    ),
)

_TURN = "tests/test_simulation_rotation.py::"

TIER6_ASSUMPTIONS = (
    Assumption(
        "A6.9",
        "A rigid body is a body with a mass and a shape, in a plane",
        "A scene of two axes may hold rigid bodies: bodies with a mass, a shape, an angle and a "
        "spin. A new mass keeps the shape, and the moment of inertia follows it; a reset brings "
        "back the start angle, spin and torques.",
        [f"{_SCENE}.add_rigid_body", f"{_SCENE}.set_mass", f"{_SCENE}.reset"],
        [f"{_TURN}test_a_wheel_turned_by_a_motor_is_checked_every_step_and_reset_to_its_start"],
    ),
    Assumption(
        "A6.10",
        "Torques by name",
        "A rigid body's named torques act from when they are set until changed or ended, each "
        "step, beside its forces; their sum over the moment of inertia turns it.",
        [f"{_SCENE}.set_torque", f"{_SCENE}.torques", f"{_SCENE}.step"],
        [f"{_TURN}test_a_wheel_turned_by_a_motor_is_checked_every_step_and_reset_to_its_start"],
    ),
    Assumption(
        "A6.11",
        "The turning is checked every step",
        "A rigid body's angle and spin have a calculator of their own, in closed form under the "
        "torques in force, begun again at every change of torque and every edit by hand; after "
        "every step the simulated angle and spin must agree with it, or the step fails. Under "
        "the World a rigid body turns by the scene's integrator.",
        [
            f"{_SCENE}._spin",
            f"{_SCENE}._set_spin",
            f"{_SCENE}._validate",
            f"{_SCENE}.step",
            "simulation.scene.Spin",
        ],  # fmt: skip
        [
            f"{_TURN}test_a_wheel_turned_by_a_motor_is_checked_every_step_and_reset_to_its_start",
            f"{_TURN}test_under_velocity_verlet_the_turning_is_exact_under_a_constant_torque",
        ],
    ),
    Assumption(
        "A6.12",
        "The turning is read",
        "A rigid body's angle, spin, angular acceleration, moment of inertia, torques, angular "
        "momentum and rotational energy are read beside the calculator's angle and spin.",
        [f"{_SCENE}.turning_of", "simulation.readings.turning"],
        [f"{_TURN}test_a_snapshot_reads_a_rigid_bodys_turning"],
    ),
    Assumption(
        "A6.13",
        "A frame that turns with a rigid body",
        "Tier 6 re-opened: a frame riding a rigid body may turn with it, its axes at the body's "
        "angle θ, turning at ω with α the body's named torques over its moment of inertia. A "
        "body reads x' = Rᵀ (x - X), and its acceleration there by the product rule. The first "
        "two laws hold there once four forces are counted: the frame force -m Rᵀ A, the "
        "centrifugal m ω² x', the Coriolis -2 m ω k × v' and the Euler -m α k × x'. After every "
        "step, counted, the two computations must agree within their ranges, or the step "
        "fails. Only in a plane (A6.5).",
        [
            f"{_SCENE}.set_frame",
            "simulation.frames.observe",
            "simulation.frames.check",
            "simulation.frames._spin",
            "engine.tier6_rotation.frames.seen",
            "engine.tier6_rotation.frames.motion",
            "engine.tier6_rotation.frames.forces",
        ],
        [
            f"{_TURN}test_read_from_a_merry_go_round_a_free_ball_curves_until_its_four_forces"
            "_are_counted",
            f"{_TURN}test_a_turning_force_left_out_of_the_count_fails_the_step",
        ],
    ),
    Assumption(
        "A6.21",
        "A body turning in three axes is a system on the scene's clock",
        "Tier 6 re-opened: a scene may hold bodies turning in three axes about centres that "
        "stay put, each stepped in sub-steps of its own to the scene's time and reset with the "
        "scene. Point masses on circular orbits about its centre turn it by their gradient "
        "(A6.19). A free body is checked after every step: its angular momentum in space and its "
        "energy must agree with their start, or the step fails. Each is watched for a flip, a "
        "tumble, a swing or the turning of its pole.",
        [f"{_SCENE}.add_body_in_space", "simulation.bodies_in_space.BodyInSpace",
         "simulation.bodies_in_space.BodyInSpace.advance_to",
         "simulation.bodies_in_space.BodyInSpace.check",
         "simulation.bodies_in_space.BodyInSpace.reset",
         "simulation.bodies_in_space.Orbiter"],  # fmt: skip
        ["tests/test_tier6_space.py::test_the_racket_preset_flips_at_the_calculators_half_period"
         "_and_keeps_its_angular_momentum"],  # fmt: skip
    ),
)

_ENV = "tests/test_simulation_environment.py::"

TIER5_ENVIRONMENT_ASSUMPTIONS = (
    Assumption(
        "A5.14",
        "The metric is the scene's, chosen before a run",
        "A scene chooses the metric of its space before a run: Euclidean, manhattan or "
        "chebyshev, a metric other than Euclid's a bend of A1.3 (A0.43). Every distance a field "
        "or a collision measures is measured by it; vectors, the dot product, kinetic energy and "
        "work stay as they are.",
        [f"{_SCENE}.set_metric", f"{_SCENE}._touching"],
        [
            f"{_ENV}test_the_metric_is_chosen_before_a_run_and_measures_where_bodies_touch",
        ],
    ),
    Assumption(
        "A5.15",
        "Fields are the environment's, with members, changed at any moment",
        "The scene's uniform field and its gravitation are fields of its environment, each with "
        "the set of bodies registered to it and a formulation; a body with a mass is registered "
        "to every field when it is made, and may be taken out or put back. A field may be turned "
        "on or off, re-formulated or changed at any moment, by hand or scheduled for a moment "
        "ahead, as a force is: each member's calculator then starts a new stretch and the World "
        "is made afresh. A reset turns each scheduled field back as it began.",
        [
            f"{_SCENE}.set_field_on",
            f"{_SCENE}.remove_field",
            f"{_SCENE}.set_formulation",
            f"{_SCENE}.register",
            f"{_SCENE}.unregister",
            f"{_SCENE}._fields_changed",
            f"{_SCENE}._law",
            f"{_SCENE}._potential_energy",
            f"{_SCENE}.set_gravity",
            f"{_SCENE}.schedule_field",
            f"{_SCENE}._apply_due_changes",
        ],
        [
            f"{_ENV}test_a_field_acts_on_its_members_alone_and_turns_on_and_off_mid_run",
            f"{_ENV}test_a_field_scheduled_off_lets_the_ball_coast_and_a_reset_turns_it_back_on",
        ],
    ),
    Assumption(
        "A5.16",
        "The laws are checked, and a broken promise is flagged",
        "After every step the system's energy, momentum and angular momentum are set beside "
        "their totals when the present stretch began: the start of the run, or the moment the "
        "environment last changed or a body was set by hand. A law whose total disagrees at any "
        "step, within the ranges, is not kept from that moment on, though the total come back. "
        "Each is set against what the environment promises: kept; changing, as the environment "
        "allows; or BROKEN, where a promised law fails, the flag that the run and the "
        "environment disagree.",
        [
            "simulation.readings.laws",
            f"{_SCENE}.laws",
            f"{_SCENE}._check_laws",
            f"{_SCENE}._laws_restart",
            f"{_SCENE}._system_totals",
        ],
        [
            f"{_ENV}test_in_taxicab_space_each_formulation_keeps_what_it_promises_and_the_laws_say_so",
            f"{_ENV}test_a_law_broken_at_one_step_stays_broken_though_its_total_comes_back",
            f"{_ENV}test_a_field_scheduled_off_lets_the_ball_coast_and_a_reset_turns_it_back_on",
        ],
    ),
    Assumption(
        "A5.17",
        "A law undefined at a place is flagged, and the step refused",
        "Where the environment's law has no value, as a potential's gradient has none where the "
        "metric has a kink (the taxicab distance wherever a component of the separation is zero), "
        "the pull is read as undefined, with the reason, and a step that needs it is refused "
        "with that reason, as a step that breaks a range is.",
        [f"{_SCENE}.undefined_pulls", f"{_SCENE}.pulls", f"{_SCENE}.step"],
        [f"{_ENV}test_a_taxicab_potential_on_an_axis_is_flagged_and_the_step_refused"],
    ),
    Assumption(
        "A5.22",
        "A watched law warns at once",
        "Any of the three conservation laws may be watched, at any moment. While one is, a "
        "setting under which the environment does not promise it (a uniform field for momentum, "
        "a non-Euclidean metric, bodies that stick) is a warning with the environment's reason, "
        "and so is the first step of a stretch at which the run does not keep it, with the "
        "moment. The sandbox pops each warning up once, pauses a run that breaks a watched law, "
        "and keeps the laws watched from scene to scene.",
        [f"{_SCENE}.set_law_check", f"{_SCENE}.law_checks", "simulation.readings.law_warnings"],
        [
            f"{_ENV}test_a_watched_law_warns_of_a_setting_that_does_not_promise_it_and_of_the"
            "_step_that_breaks_it",
        ],
    ),
    Assumption(
        "A5.26",
        "The scene's measured numbers are the World's inputs",
        "The scene's law of motion names the numbers its accelerations are made of: every "
        "acting field's (G, a planet's G M), the uniform field's g and each named force. It "
        "takes from the World a stand-in for any of them, so that the World carries each one's "
        "range through the run (A5.23).",
        [f"{_SCENE}._law", f"{_SCENE}._forces_on"],
        [
            f"{_ENV}test_the_world_takes_the_planets_g_m_and_a_named_force_as_its_inputs",
        ],
    ),
    Assumption(
        "A5.27",
        "A scene may stand on a planet, its real pull the background",
        "No pull in nature is uniform. A scene may stand on the Earth or the Moon: a sphere of "
        "geocentric constant G M and mean radius R, fixed, its centre straight below the origin "
        "at depth R, so that y is the height above the ground beneath the origin. Its pull on a "
        "body with a mass registered to it is Newton's, G M / r^2 toward the centre, r by the "
        "scene's metric: 9.82022 m/s^2 at the Earth's ground, falling as the body rises and "
        "tilting toward the centre as it moves along. Its potential is zero at that ground, "
        "phi = G M (r - R) / (r R), and a body's potential energy m phi. G M is taken as "
        "measured, the Earth's to two parts in a billion (IERS 2010), far better than G times M; the "
        "sphere is a model, exact by choice. Centred (set_planet(..., centred=True), re-opened "
        "for orbits), the planet's centre is the origin instead, its potential -G M / r zero far "
        "away, and its field may hold J2 (A5.46). The planet does not turn unless A5.30 or "
        "A5.45 turns it. "
        "Still, its turning, at its sidereal rate Omega, 7.292115e-5 rad/s for the Earth "
        "(IERS 2010) and 2.6617e-6 rad/s for the Moon, would add to a body's acceleration at "
        "most Omega^2 r, the centrifugal pull at its distance r from the centre, 0.0339 m/s^2 "
        "at the Earth's ground, and 2 Omega |v|, the Coriolis pull, 1.458e-4 m/s^2 for each m/s "
        "of its speed. That bound is named beside every run on a still planet and kept out of "
        "the ranges, which are the model's.",
        [
            "engine.tier5_gravitation.fields.PlanetField",
            "engine.tier5_gravitation.fields.PlanetField.potential_at",
            "engine.tier5_gravitation.fields.PlanetField.field_at",
            f"{_SCENE}.set_planet",
            f"{_SCENE}.field_potential",
            f"{_SCENE}._g_on",
            f"{_SCENE}.turning_left_out",
        ],
        [
            "tests/test_tier5_planet.py::test_the_earths_pull_is_g_m_over_r_squared_toward_its"
            "_centre_and_falls_with_height",
            f"{_ENV}test_a_ball_on_the_earth_falls_in_its_real_pull_and_the_closed_form_holds_it"
            "_within_its_bound",
            f"{_ENV}test_the_planet_does_not_turn_and_what_its_turning_would_add_is_bounded",
        ],
    ),
    Assumption(
        "A5.28",
        "A closed form follows a body in a planet's pull, its error bounded",
        "A body in a planet's pull keeps its calculator: a closed form whose constant "
        "acceleration is the pull where the stretch began. What that leaves out is bounded each "
        "step by the pull's variation over a region holding every place the body can reach in "
        "the step (the span of its ranges at the step's two ends, widened on each axis by "
        "|a_i| dt^2), worked in the engine's arithmetic: the stretch's error in velocity grows by "
        "the variation times dt, in position by that error times dt and half the variation times "
        "dt^2, and every position, velocity and moment the calculator gives is widened by it. A "
        "body stepped by forward Euler, its weight taken where the step began, has its own "
        "ranges widened by the variation within the step. A moment where the error cannot be "
        "turned into a time, at a turning point, is undetermined.",
        [
            "engine.tier5_gravitation.fields.PlanetField.variation",
            f"{_SCENE}._bound_planet_model",
            f"{_SCENE}._root_widened",
            f"{_SCENE}._calculated",
            "simulation.scene.Phase",
        ],
        [
            "tests/test_tier5_planet.py::test_the_pulls_variation_over_a_region_bounds_how_far_it"
            "_strays_from_one_place",
            f"{_ENV}test_a_ball_on_the_earth_falls_in_its_real_pull_and_the_closed_form_holds_it"
            "_within_its_bound",
        ],
    ),
    Assumption(
        "A5.30",
        "A planet may turn, when the scene makes it turn",
        "A scene's planet turns only when set_planet asks it to, at its sidereal rate (the "
        "Earth's 7.292115e-5 rad/s, IERS 2010), the origin at a chosen latitude, the plumb line's, "
        "as a place is stated (A10.12). The scene's frame "
        "stays inertial (A2.10): the turning reaches the systems named in the ground's turning "
        "coordinates, Foucault's pendulum and the eastward fall, whose Coriolis and centrifugal "
        "terms come from L (A10.12), and they take the scene's planet, rate and latitude. A body "
        "of the World under a turning planet's pull is refused at the step, since its step holds "
        "neither term, unless the planet is centred: that scene is inertial about the planet's "
        "centre and its bodies need neither term (A5.45). On a still planet every ground preset "
        "names the turning's largest effects as its limit (A5.27).",
        [f"{_SCENE}.set_planet", f"{_SCENE}.step", f"{_SCENE}.add_lagrangian_system"],
        [
            "tests/test_simulation_systems.py::test_a_turning_planet_turns_foucaults_plane_and_"
            "refuses_a_body_of_the_world",
        ],
    ),
    Assumption(
        "A5.31",
        "Halley's comet as Clairaut made it: one element chosen to meet the return before",
        "The comet starts at Halley's perihelion of 1682 on his elements of 1705 (Synopsis, "
        "p. 7), all but the semi-major axis. That axis is chosen so that the long run backward "
        "among the planets passes perihelion within 0.01 days of Halley's perihelion of 1607 "
        "(the same table): the planets' pull over the revolution before is counted once, as "
        "Clairaut counted it. The run backward is the run with every velocity reversed, since "
        "Newton's law and velocity Verlet are both symmetric in time. The shoot takes Kepler's "
        "slope for its first correction and secant steps after; a shoot that has not met 1607 "
        "after six runs is refused. Each step h and h/2 has its own shoot; the two returns' "
        "difference is the estimate (A5.29). Halley printed no uncertainty for the other four "
        "elements: the trace moves each by his error of 1682 (against SAO/1682) and by his "
        "error of 1607 (against SAO/1607), shoots again, and takes the 1607 moves in "
        "quadrature as the prediction's sigma, an estimate.",
        [
            "simulation.predictions.previous_perihelion",
            "simulation.predictions.clairaut_shoot",
            "simulation.predictions.compute_halley_trace",
        ],
        [
            "tests/test_tier5_predictions.py::test_clairauts_orbit_meets_1607_and_its_return_"
            "comes_nearer_than_the_76_year_ellipse",
            "tests/test_tier5_predictions.py::test_halleys_errors_of_1682_carry_the_miss_and_"
            "those_of_1607_give_its_sigma",
        ],
    ),
    Assumption(
        "A5.44",
        "A phase patch is carried by its body's springs alone, along one axis",
        "A patch of starting states differs from its body's start along one axis only, place "
        "and momentum; each state is carried by the springs' force on the body there, the "
        "other end of each spring its anchor or the other body held at its start. Every other "
        "force, a named force, a field's pull, another body's, a dashpot's, a drag, a drive, "
        "a contact spring, is left out of the patch's map. Where the scene has one at the "
        "start, or the body starts moving off the axis, the patch is flagged as outside A5.44 "
        "with what is left out, and drawn still. The patch is a reading: the scene's run is "
        "stepped as before.",
        ["simulation.phase_patch.spring_force", "simulation.phase_patch.left_out"],
        [
            "tests/test_tier5_phase_patch.py::test_a_force_besides_the_springs_flags_the_patch_"
            "and_it_is_drawn_still",
            "tests/test_tier5_phase_patch.py::test_euler_grows_the_area_by_one_plus_h_squared_"
            "omega_squared_a_step",
        ],
    ),
    Assumption(
        "A5.51",
        "A body's orbit about another is read as the two bodies alone, bound by its energy's sign",
        "The orbit of a body about a primary is read from their relative place r and velocity "
        "v as if the two were alone: mu = G (M + m), the angular momentum per unit reduced mass "
        "h = r x v, the eccentricity vector e = (v x h) / mu - r / |r| and the energy per unit "
        "reduced mass eps = v.v / 2 - mu / |r|, each a Quantity with its range. The orbit is "
        "bound where the whole range of eps lies below zero, unbound where it lies at or above "
        "zero, and undecided where it straddles zero: no verdict is given that the range does "
        "not prove. Where a third body pulls or a drag or a tide acts, these are the osculating "
        "readings, the conic the two bodies alone would follow from that instant, and they "
        "change; with the two bodies alone they are constant, which the run's readings test.",
        ["simulation.orbit_readings.kepler_state"],
        [
            "tests/test_tier5_capture.py::test_a_flyby_keeps_its_energy_and_its_conic_and_leaves",
            "tests/test_tier5_capture.py::test_the_verdict_is_given_only_where_the_range_proves_it",
        ],
    ),
)

_CONTACT = "simulation.contacts"
_TOUCH = "tests/test_simulation_contacts.py::"

TIER7_ASSUMPTIONS = (
    Assumption(
        "A7.12",
        "A static body in a scene",
        "A scene of two axes may hold static bodies: a shape with an outline, a place and an "
        "angle, with no mass. A static body stands outside the system and stays where it is: a "
        "velocity, an acceleration or a scheduled one is refused. It keeps its start on a reset, "
        "and may be moved by hand. Its scene keeps its two axes.",
        [
            f"{_SCENE}.add_static_body",
            f"{_SCENE}.schedule_acceleration",
            f"{_SCENE}._change_dimension",
        ],
        [f"{_TOUCH}test_a_static_floor_never_moves_lies_in_a_plane_and_keeps_its_start"],
    ),
    Assumption(
        "A7.13",
        "Contact is a way bodies meet, chosen before a run",
        "In contact mode every static body and every rigid body whose shape has an outline (a "
        "disc, or a box with a height) meets the others at its contact points; a body with no "
        "shape, a rod and a dumbbell pass through, as at the tiers before. Tier 4's closed "
        "forms, elastic and stick, stay the way points meet. The mode is chosen before a run.",
        [f"{_SCENE}.set_collisions", f"{_SCENE}._collide", f"{_CONTACT}.takes_part"],
        [f"{_TOUCH}test_contact_is_chosen_before_a_run_and_points_rods_and_dumbbells_pass_through"],
    ),
    Assumption(
        "A7.14",
        "Restitution: the scene's, and a pair's own",
        "Every pair meets with the scene's coefficient of restitution, 1 until one is chosen, or "
        "with its own; each is a plain number within 0 and 1, or within the range a bend of A7.6 "
        "gives (A0.43), or a law of the normal impact speed (A7.23), checked by the engine (A7.6), "
        "and chosen before a run.",
        [
            f"{_SCENE}.set_restitution",
            f"{_SCENE}.set_pair_restitution",
            f"{_CONTACT}.Contacts.restitution_of",
            f"{_CONTACT}.Contacts.set_restitution",
            f"{_CONTACT}.Contacts.set_pair",
        ],
        [f"{_TOUCH}test_restitution_is_checked_chosen_before_a_run_and_a_pair_may_have_its_own"],
    ),
    Assumption(
        "A7.15",
        "Contacts are resolved after each step",
        "After each step is checked, every pair of shapes that touch is found by the broad and "
        "the narrow phase and solved together with the others of its island by the engine's "
        "sequential impulses; the result is applied. Each body a contact touched begins a new "
        "stretch of its calculator and of its turning calculator from the velocity and spin the "
        "contact set, and its watches and its work account start over (A4.11).",
        [
            f"{_CONTACT}.resolve",
            f"{_SCENE}.begin_after_contact",
            f"{_SCENE}._begin_phase",
            f"{_SCENE}.step",
        ],
        [
            f"{_TOUCH}test_a_ball_dropped_on_a_floor_on_the_earth_rises_to_e_squared_of_its_height",
            f"{_TOUCH}test_after_a_contact_each_calculator_begins_again_and_a_watch_starts_over",
        ],
    ),
    Assumption(
        "A7.16",
        "Which contacts can be proven",
        "A pair is fresh when it was surely apart at the end of the step before and neither body "
        "was touched by a contact or moved by hand since: the contact began within the step. "
        "Only a fresh pair's single point carries a proven range (A7.9, A7.10); every other "
        "contact's range is estimated.",
        [
            f"{_CONTACT}.resolve",
            f"{_CONTACT}.Contacts.forget",
            f"{_SCENE}._edit",
            f"{_SCENE}._set_spin",
        ],
        [f"{_TOUCH}test_a_balls_first_strike_is_fresh_and_a_body_moved_by_hand_is_not"],
    ),
    Assumption(
        "A7.17",
        "Every contact is logged and checked",
        "Each island solved at a step is logged: its bodies, its pairs and their restitution, "
        "each point's place, normal, depth and impulse, whether its ranges are proven, and its "
        "moving bodies' momentum, angular momentum about the origin and kinetic energy before "
        "and after. An island of moving bodies alone must keep its momentum and angular "
        "momentum, and its kinetic energy where every pair has e = 1, or the step fails; a "
        "static body's push changes the first two legitimately. Where a scene's universe bends "
        "A4.3 (A0.43) and two moving bodies touch, no law is promised, and the island's "
        "momentum must change by (1 - λ) Σ j n, the impulses' imbalance, or the step fails.",
        [f"{_CONTACT}.Contact", f"{_CONTACT}._checked", "simulation.readings.contact_rows"],
        [
            f"{_TOUCH}test_two_discs_meeting_off_centre_keep_the_islands_momentum_angular"
            "_momentum_and_energy",
            "tests/test_simulation_universe.py::test_a4_3_bent_reaches_tier_7s_contact_points"
            "_between_moving_shapes_and_not_a_static_floor",
        ],
    ),
    Assumption(
        "A7.18",
        "The laws contacts keep",
        "Where a pair with e below 1 can meet, the environment no longer promises energy: each "
        "such contact loses kinetic energy. Where a static body can push, it no longer promises "
        "momentum or angular momentum: the static body stands outside the system.",
        [f"{_SCENE}.laws", f"{_CONTACT}.withheld"],
        [
            f"{_TOUCH}test_the_laws_withdraw_energy_below_e_1_and_momentum_where_a_static_body"
            "_pushes"
        ],
    ),
    Assumption(
        "A7.19",
        "A contact the step cannot resolve fails it",
        "The step fails, naming the reason, where a body's ranges have grown too wide to place "
        "its outline, where the ranges leave two discs no line between their centres, or where a "
        "touched body is pulled by gravitation between bodies, which bounds no acceleration "
        "through the step.",
        [f"{_CONTACT}._outline", f"{_CONTACT}._manifold", f"{_CONTACT}._rates"],
        [f"{_TOUCH}test_a_contact_whose_ranges_cannot_place_it_fails_the_step_and_says_why"],
    ),
    Assumption(
        "A7.20",
        "The lag's acceleration through the step",
        "A body's acceleration through the step a contact was found in bounds the lag (A7.10): "
        "its named forces and a uniform field hold through a step; a planet's pull is widened by "
        "its variation over every place the step can reach, as A5.28 bounds it; its angular "
        "acceleration is its torques' over its moment of inertia.",
        [f"{_CONTACT}._rates", f"{_SCENE}.planet_variation"],
        [f"{_TOUCH}test_in_a_planets_pull_the_lags_acceleration_holds_the_pull_along_the_step"],
    ),
    Assumption(
        "A7.21",
        "A rigid body moves as one, the limit of a finite speed of sound",
        "A contact's impulse changes the whole body's velocity and spin at once, in the step "
        "the contact is found, its far side included: the body is rigid, the limit of a "
        "material in which sound travels infinitely fast. Re-opened at Tier 9: a body given a "
        "material (Scene.set_material) has the bar speed c from the dataset, a crossing time "
        "tau = L / c over its longest chord L, and each contact's record carries tau, tau over "
        "the step and the band Delta v tau within which a uniform bar's points keep to the "
        "rigid motion after the blow (A9.14), an estimate for a disc or a box. A body with no "
        "material is flagged rigid by assumption. A push that crosses at its finite speed is "
        "simulated by a body built as a chain of masses (Scene.add_chain, Tier 9).",
        [f"{_CONTACT}.resolve", f"{_CONTACT}._crossings"],
        [
            f"{_TOUCH}test_a_push_at_one_corner_moves_the_far_corner_in_the_same_step",
            "tests/test_tier9_rigid_limit.py::test_a_ball_of_steel_records_its_crossing_and_one"
            "_with_no_material_is_flagged",
        ],
    ),
    Assumption(
        "A7.22",
        "The bounce rows' drag: a smooth sphere the size of the largest, lightest regulation ball",
        "Allen and Allen name no mass or size for their basketball or tennis ball, and no drag. "
        "The drag bound that widens the bounce rows' prediction (decisions 9) takes each ball as "
        "a smooth sphere of the largest size and least mass its rules allow (FIBA size 7, ITF "
        "type 3; BALL_LIMITS), with the greatest drag coefficient of Morrison's smooth-sphere "
        "correlation over the drop's Reynolds numbers, in the densest room air. Its limit: a ball "
        "outside the rules (a size 6 basketball has 2.2 percent more cross-section per mass, a "
        "lightweight size 5 33 percent), a ball's seams, grooves and felt, which raise its drag "
        "coefficient above a smooth sphere's, the correlation's own scatter about Schlichting's "
        "data, spin and wind are not held. A greater drag lowers the bound and the separations "
        "it gives; the rows' verdicts are statistical and rest on this assumption.",
        ["simulation.presets.bounce_drag._ball", "simulation.presets.bounce_drag.drag_terms"],
        [
            "tests/test_evidence_data.py::test_the_drag_bound_takes_the_largest_lightest_regula"
            "tion_ball_and_more_drag_lowers_it",
        ],
    ),
)

_SYSTEMS = "simulation.lagrangian_systems.Systems"
_GENERAL = "tests/test_simulation_systems.py::"

TIER10_ASSUMPTIONS = (
    Assumption(
        "A10.17",
        "A system lives in a scene by name, on the scene's clock",
        "A system in generalized coordinates is added by its catalogue kind and parameters, "
        "drawn by the places of its masses, and stepped on the scene's one clock by its own "
        "integrator, in equal substeps no longer than its chosen dt; a shadow run at half the "
        "substep gives Richardson's estimate of each coordinate's truncation.",
        [f"{_SCENE}.add_lagrangian_system", f"{_SYSTEMS}.step"],
        [f"{_GENERAL}test_a_pendulum_keeps_its_energy_in_a_band_and_the_noether_table_says_why"],
    ),
    Assumption(
        "A10.18",
        "A system's laws come from its Lagrangian's symmetries",
        "Each symmetry of a system's L is judged promised, evidence or broken at its start "
        "(A10.6); each Noether quantity is read against its start, and a promise not kept is "
        "flagged in the Noether table.",
        [f"{_SYSTEMS}.symmetries", "simulation.readings.symmetries"],
        [f"{_GENERAL}test_a_pendulum_keeps_its_energy_in_a_band_and_the_noether_table_says_why"],
    ),
    Assumption(
        "A10.19",
        "A cloud of states is stepped together and its area read with its estimate",
        "A phase cloud is a loop of states about a system's start, each stepped by the "
        "system's integrator; its area is the loop integral of p dq, with Richardson's "
        "estimate from every other point.",
        [f"{_SCENE}.add_phase_cloud", "engine.tier10_analytical.cloud.PhaseCloud.area"],
        [f"{_GENERAL}test_a_cloud_of_pendulum_states_keeps_its_area_under_verlet"],
    ),
    Assumption(
        "A10.20",
        "A twin starts a set offset away, and the pair's separation is read every step",
        "A twin is a copy of a system started a set offset away in one coordinate, with the "
        "same integrator; the separation of the two phase states is read at every step.",
        [f"{_SCENE}.add_twin", f"{_SYSTEMS}.twin_rows"],
        [f"{_GENERAL}test_twin_double_pendulums_start_a_billionth_apart_and_stay_close_for_a"
         "_second"],  # fmt: skip
    ),
    Assumption(
        "A10.21",
        "A system's start is typed or dragged, and the run begins again from it",
        "A new start for a system is checked against its coordinates' dimensions and restarts "
        "its run, its twins moved with it.",
        [f"{_SCENE}.set_system_start", f"{_SYSTEMS}.set_start"],
        [f"{_GENERAL}test_verlet_is_refused_the_double_pendulum_and_a_reset_brings_every_system"
         "_back"],  # fmt: skip
    ),
)
_CHARGES = "simulation.charges.Charges"
_CHARGED = "tests/test_simulation_charges.py::"

TIER11A_ASSUMPTIONS = (
    Assumption(
        "A11.15",
        "Charges and sources are named and changed at any moment",
        "A body's charge, and every source of E or B (a uniform field, a fixed charge, a shell, "
        "a wire, a loop, a magnet), is set, added or removed at any moment, each source by its "
        "name; each change begins a new stretch for the laws and starts the Boris step afresh "
        "from the bodies as they are. A charged body is stepped by Boris apart from Tier 5's "
        "World, as Tier 9's springs hold theirs; a body with a charge and a spring, or with a "
        "charge in gravitation between bodies, is refused.",
        [
            f"{_SCENE}.set_charge",
            f"{_SCENE}.add_wire",
            f"{_SCENE}.add_loop",
            f"{_SCENE}.add_magnet",
            f"{_CHARGES}.add_source",
            f"{_CHARGES}.changed",
            f"{_CHARGES}._refuse",
        ],
        [
            f"{_CHARGED}test_a_proton_across_one_tesla_runs_the_cyclotron_circle_within_borises_"
            "errors",
            f"{_CHARGED}test_a_source_added_mid_run_begins_a_new_stretch_and_a_charge_on_a_spring"
            "_is_refused",
        ],
    ),
    Assumption(
        "A11.16",
        "The field layers are readings, and field lines are drawing",
        "The sandbox's layers sample E, phi, B and A at the centres of a grid: a grid of at most "
        "16 cells a side keeps each sample's range, a finer one keeps the middles alone, for "
        "drawing, and each sample says which. Field lines and equipotentials are traced from "
        "nominal samples by fixed steps, the midpoint rule along the field and marching squares "
        "across phi: drawing, with no physics claimed of them. The sandbox draws them over the "
        "view as simulation.charge_drawing returns them, a layer's lines cut short at a time "
        "budget and said to be, and the viz package paints and computes nothing.",
        [
            "simulation.charge_readings.field_layers",
            "simulation.charge_readings.field_line",
            "simulation.charge_readings.equipotentials",
            "simulation.charge_drawing.drawing",
        ],
        [
            f"{_CHARGED}test_the_layers_keep_ranges_on_a_coarse_grid_and_lines_leave_plus_for_minus",
            "tests/test_viz_charges.py::test_the_drawing_in_space_traces_closed_lines_of_b_round_"
            "a_wire",
        ],
    ),
    Assumption(
        "A11.17",
        "The laws the charges promise",
        "Energy is promised where the fields are static and every magnetic force is at right "
        "angles to its charge's velocity, so that it does no work (A5.13); a magnetic force with "
        "a share along v (A11.6 bent), or a charge that leaks (A11.1 bent), withholds it, the "
        "Laws table naming the bend. Momentum and angular momentum are "
        "promised where every force is an equal and opposite pair along a line: a fixed source "
        "pushes from outside, and the magnetic forces between moving charges are no such pair "
        "(A11.13), so either withholds them.",
        [f"{_SCENE}.laws", f"{_CHARGES}.withheld"],
        [
            f"{_CHARGED}test_a_proton_across_one_tesla_runs_the_cyclotron_circle_within_borises_"
            "errors",
            f"{_CHARGED}test_two_like_charges_part_keeping_momentum_and_energy",
            "tests/test_tier11a_current_presets.py::test_the_systems_energy_holds_the_charges_"
            "pair_energy_where_only_charges_act",
        ],
    ),
    Assumption(
        "A11.18",
        "A what if is a bend, flagged in every reading",
        "A law bent from ours is a bend of the assumption that states it, chosen with scene.bend "
        "(A0.43) and named in every reading of the charges: Coulomb's exponent 2 + delta "
        "(A11.3), like charges that attract (A11.81), a magnetic force with a share along v "
        "(A11.6), a charge that leaks away (A11.1), a magnetic pole (A11.9). The Scene's "
        "set_coulomb_exponent, set_like_charges_attract and set_lorentz_what_if are those bends "
        "by name; set_leak and add_monopole are refused in our universe.",
        [
            f"{_SCENE}.set_coulomb_exponent",
            f"{_SCENE}.set_like_charges_attract",
            f"{_SCENE}.set_lorentz_what_if",
            f"{_SCENE}.set_leak",
            f"{_SCENE}.add_monopole",
            f"{_CHARGES}.what_ifs",
            "simulation.charges.Monopole",
            "simulation.charges._law_changed",
        ],
        [
            f"{_CHARGED}test_a_magnetic_force_along_v_does_work_and_is_flagged",
            "tests/test_tier11a_bends.py::test_a_leak_and_a_pole_are_refused_in_our_universe_and_"
            "allowed_in_one_that_bends_them",
        ],
    ),
    Assumption(
        "A11.88",
        "A drop in a gas feels Stokes's drag with Cunningham's slip",
        "A charged drop of radius a moving slowly through a gas of viscosity eta feels "
        "-6 pi eta a v / (1 + A l / a): Stokes's law, which holds where the drop's Reynolds "
        "number is small, with Cunningham's slip term A l / a for a mean free path l not small "
        "beside a (Millikan 1913 measured A = 0.874). Within a step the push is constant, so the "
        "drop relaxes to its terminal velocity exactly, by exp(-zeta dt / m); the step's "
        "velocity at its end is run forward. The slip term is zero or more; a drop with a drag "
        "is refused where a magnetic field acts, since Boris's turn has no drag; the drag "
        "withholds energy, turned into the gas's heat.",
        [
            f"{_SCENE}.set_stokes_drag",
            f"{_CHARGES}.set_stokes_drag",
            f"{_CHARGES}._turn",
            f"{_CHARGES}._refuse",
            f"{_CHARGES}.withheld",
        ],
        [
            "tests/test_tier11a_history.py::test_a_charged_drop_falls_at_stokess_speed_with_"
            "cunninghams_slip",
            "tests/test_tier11a_history.py::test_stokess_drag_is_refused_where_a_magnetic_field_"
            "acts_or_with_a_slip_below_zero",
        ],
    ),
    Assumption(
        "A11.89",
        "Two equal balls that touch share their charge equally",
        "Two equal conducting balls brought into contact and parted carry half their total "
        "charge each, by symmetry; the total is kept (A11.1). Both must carry a charge, zero "
        "allowed. Balls of unequal size share in proportion to their capacitances, which this "
        "scene does not compute.",
        [f"{_SCENE}.share_charge", f"{_CHARGES}.share"],
        [
            "tests/test_tier11a_history.py::test_two_equal_balls_that_touch_share_their_charge_"
            "and_keep_the_total"
        ],
    ),
)


_REL = "simulation.relativity"
_RSCENE = "tests/test_tier13b_scene.py::"
_FINITE = "tests/test_tier13b_finite_propagation.py::"

TIER13B_ASSUMPTIONS = (
    Assumption(
        "A13.14",
        "No rigid body in a relativistic scene: it is the limit of infinite sound speed",
        "A rigid body moves its far side in the step it is pushed, the limit of infinite sound "
        "speed (A7.21) and a signal faster than light; a relativistic scene refuses it and "
        "names Tier 9's chain at its sound speed a sqrt(k/m) as the body it stands for.",
        [f"{_REL}.Relativity.refusals", f"{_SCENE}.add_rigid_body"],
        [f"{_FINITE}test_a_rigid_body_is_refused_as_the_limit_of_infinite_sound_and_pointed_to_"
         "the_chain",
         "tests/test_tier13b_barn_and_pole.py::test_a_rigid_pole_is_refused_and_its_rear_cannot"
         "_learn_of_the_stop_before_light_could_tell_it"],
    ),  # fmt: skip
    Assumption(
        "A13.15",
        "No spring at once in a relativistic scene",
        "A massless spring or dashpot pushes both its ends at once across its length; a "
        "relativistic scene refuses it, and a chain or slinky made of them, and names the chain "
        "whose push crosses at a sqrt(k/m), in a Newtonian scene where that is far below c.",
        [f"{_REL}.Relativity.refusals", f"{_SCENE}._refuse_at_once", f"{_SCENE}.add_spring",
         f"{_SCENE}.add_chain"],
        [f"{_FINITE}test_a_spring_is_refused_in_a_relativistic_scene_and_pointed_to_the_chain"],
    ),  # fmt: skip
    Assumption(
        "A13.16",
        "No gravitation at once in a relativistic scene",
        "Newton's pull acts at once (A5.1); a relativistic scene refuses gravitation between "
        "bodies, a planet's pull and a uniform field, and names gravity at light's speed "
        "(A13.30) in their place.",
        [f"{_REL}.Relativity.refusals", f"{_SCENE}.set_gravitation", f"{_SCENE}.set_planet",
         f"{_SCENE}.set_gravity"],
        [f"{_FINITE}test_newtons_gravitation_at_once_is_refused_and_gravity_at_light_speed_"
         "offered",
         f"{_RSCENE}test_relativity_is_chosen_before_a_run_and_refuses_a_planets_pull"],
    ),  # fmt: skip
    Assumption(
        "A13.19",
        "Newton's or Einstein's mechanics, chosen before a run",
        "A scene's mechanics is chosen before a run; a Newtonian scene's readings declare each "
        "body's model error and the moment it passed the scene's model tolerance.",
        [f"{_SCENE}.set_relativity", f"{_REL}.newtonian_domain"],
        [f"{_RSCENE}test_newtons_electron_is_flagged_outside_his_domain_at_four_and_a_half_hundredths_of_c",
         f"{_RSCENE}test_relativity_is_chosen_before_a_run_and_refuses_a_planets_pull"],
    ),  # fmt: skip
    Assumption(
        "A13.20",
        "The scene's clock is its frame's; each body keeps its own",
        "A step is a slice of the scene's coordinate time; each body's proper time is read, "
        "watched, recorded and checked against its calculator every step.",
        [f"{_SCENE}.proper_time", f"{_SCENE}.watch_proper_time", f"{_REL}.RelativisticPhase.proper_time"],
        [f"{_RSCENE}test_a_muon_clock_watch_fires_at_gamma_times_its_mean_life"],
    ),  # fmt: skip
    Assumption(
        "A13.21",
        "An event is read in any inertial frame",
        "A named event (t, x) is carried to the chosen frame by Lorentz's transformation; a "
        "body at rest is read on an observer's line of simultaneity, refused when it moves.",
        [f"{_SCENE}.events", f"{_REL}.Relativity.event", f"{_REL}.simultaneous_reading"],
        [f"{_RSCENE}test_a_flash_runs_at_c_and_a_simultaneous_pair_on_a_train_is_ordered_by_the_frame",
         "tests/test_tier13b_twins.py::test_each_twin_reads_the_other_and_a_moving_clock_is_refused"],
    ),  # fmt: skip
    Assumption(
        "A13.22",
        "A pair's order is kept in every frame when it is surely timelike",
        "A surely spacelike pair's order depends on the frame; a pair its ranges cannot decide "
        "is undecided.",
        [f"{_SCENE}.order"],
        [f"{_RSCENE}test_a_flash_runs_at_c_and_a_simultaneous_pair_on_a_train_is_ordered_by_the_frame"],
    ),  # fmt: skip
    Assumption(
        "A13.25",
        "A what-if speed of light",
        "A scene may set its own speed of light before a run, surely above zero; every reading "
        "of the scene then uses it.",
        [f"{_SCENE}.set_speed_of_light", f"{_REL}.checked_speed_of_light"],
        [f"{_RSCENE}test_a_slower_light_makes_a_cyclist_shorter_and_her_watch_slow"],
    ),
    Assumption(
        "A13.27",
        "A body without a mass keeps a given proper acceleration",
        "In a relativistic scene a body without a mass reads its given acceleration as its "
        "proper acceleration, what an accelerometer it carries shows.",
        [f"{_SCENE}.add_object", "engine.tier13b_relativity.dynamics.RelativisticParticle.apply_force"],
        [f"{_RSCENE}test_a_slower_light_makes_a_cyclist_shorter_and_her_watch_slow"],
    ),  # fmt: skip
    Assumption(
        "A13.29",
        "A clock's rate is set by its speed alone",
        "In a relativistic scene a clock runs at dτ/dt = 1/γ; its height in a planet's "
        "potential, which makes it faster by G M (1/r_ref - 1/r)/c^2, is left out and declared "
        "by gravity_left_out, valid while G M/(r c^2) is small.",
        [f"{_REL}.gravity_left_out", f"{_REL}.RelativisticPhase.proper_time"],
        ["tests/test_tier13b_presets.py::test_a_gps_clock_falls_seven_microseconds_a_day_behind"
         "_and_its_height_is_named_as_left_out"],
    ),  # fmt: skip
    Assumption(
        "A13.30",
        "Gravity's change travels at c, a what if of its direction",
        "In a relativistic scene with gravity at light's speed each body is pulled by G M m/r^2 "
        "toward each other body's retarded place, the moment found by bisection as a proven "
        "range; before the start each body moved uniformly at its start velocity. For a source "
        "at rest before and after a move it agrees with general relativity's weak field once "
        "the news has passed; for one in uniform motion it keeps an aberration of order v/c "
        "that general relativity cancels.",
        [f"{_SCENE}.set_gravity_at_light_speed", f"{_REL}._world_place",
         "engine.tier13b_relativity.gravity.retarded_moment",
         "engine.tier13b_relativity.gravity.retarded_pull"],
        [f"{_FINITE}test_the_earth_feels_the_suns_move_499_seconds_later_and_not_before",
         f"{_FINITE}test_the_retarded_moment_is_a_light_delay_and_its_range_holds_it",
         f"{_FINITE}test_newtons_gravitation_at_once_is_refused_and_gravity_at_light_speed_"
         "offered"],
    ),  # fmt: skip
)


_MOVING = "simulation.fields_that_move"
_MOVE = "tests/test_simulation_fields_that_move.py::"

TIER11C_ASSUMPTIONS = (
    Assumption(
        "A11.49",
        "The field's formulation, chosen at any moment",
        "The electromagnetic field is held on Yee grids stepped on the scene's clock, each "
        "taking every whole step of its own that fits before the scene's time, or computed "
        "from the driven charges, retarded from their past or instantaneous from their present "
        "places. A grid is rebuilt from the calls that made it when the scene starts again.",
        [
            f"{_MOVING}.FieldSpace.set_formulation",
            f"{_MOVING}.FieldSpace.advance",
            f"{_MOVING}.FieldSpace.field_at",
        ],
        [
            f"{_MOVE}test_the_grids_catch_up_with_the_scenes_clock_and_start_again_on_reset",
            f"{_MOVE}test_a_driven_charges_field_is_retarded_or_instantaneous_by_the_scenes_choice",
        ],
    ),
    Assumption(
        "A11.50",
        "A painted disturbance keeps Gauss's law",
        "Any component of c B may be painted, and E across the grid; E along the grid's own "
        "axes only as a swirl, the discrete curl of a potential, whose divergence is zero. A "
        "bump of E along an axis would hold a charge no one placed, and is refused.",
        [f"{_MOVING}.FieldSpace.paint", "engine.tier11c_fields_that_move.yee.YeeGrid.paint_swirl"],
        [f"{_MOVE}test_a_bump_of_e_along_the_grids_axes_is_refused_and_a_swirl_is_kept"],
    ),
    Assumption(
        "A11.51",
        "A what if is flagged in every reading",
        "Light slowed (mu0 kept as measured, eps0 = 1 / (mu0 c^2)), Faraday's law switched off, "
        "or the displacement current removed, so that nothing travels and only the "
        "instantaneous formulation holds: each bends a law of our universe, and every reading "
        "of the scene's fields names it.",
        [
            f"{_MOVING}.FieldSpace.what_ifs",
            f"{_MOVING}.FieldSpace.set_speed",
            f"{_MOVING}.FieldSpace.set_formulation",
            "engine.tier11c_fields_that_move.yee.YeeGrid.__init__",
        ],
        [
            f"{_MOVE}test_each_what_if_is_flagged_in_the_readings",
            f"{_MOVE}test_slow_light_reaches_five_metres_at_half_a_second",
        ],
    ),
    Assumption(
        "A11.52",
        "Every interaction acting at once declares its crossing ratio",
        "Each interaction the scene computes at once, gravitation (A5.1) and Coulomb's push "
        "between charges (A11.8), reads its crossing ratio, light's time across the bodies' "
        "largest separation over the least time in which a pair's separation changes; a "
        "source held still reads zero. Past the scene's model tolerance the row is flagged "
        "with the assumption it rests on. Beside it, the bound on Coulomb's field (A11.48) or "
        "gravitation's post-Newtonian sizes, labelled estimates.",
        ["simulation.propagation._row"],
        [
            "tests/test_tier11c_propagation.py::"
            "test_a_charge_at_a_tenth_of_light_flags_coulombs_instantaneous_push",
            "tests/test_tier11c_propagation.py::"
            "test_the_earth_and_sun_cross_in_a_ten_thousandth_of_their_time_and_keep_a5_1",
        ],
    ),
    Assumption(
        "A11.45",
        "Momentum is promised counting the field's",
        "Between moving charges the pushes need not be equal and opposite, and the bodies' "
        "momentum alone is not kept; the field's interaction momentum, eps0 times the integral "
        "of E1 x B2 + E2 x B1, changes at minus the forces' sum, and the account holds when it "
        "does within three times its quadrature's estimated error and the sum's range. An "
        "instantaneous field holds no momentum, and its pushes pair exactly.",
        [f"{_MOVING}.FieldSpace.momentum_account"],
        [
            "tests/test_tier11c_third_law.py::"
            "test_the_preset_reads_the_failure_and_the_field_paying_for_it",
            "tests/test_tier11c_third_law.py::"
            "test_an_instantaneous_field_keeps_the_third_law_and_holds_no_momentum",
        ],
    ),
    Assumption(
        "A11.53",
        "A driven charge's driver is outside",
        "A driven charge moves as its path says; the field's push on it is read and not obeyed, "
        "and its driver supplies the opposite push from outside the system, booked beside the "
        "field's momentum so that the account closes.",
        [f"{_MOVING}.FieldSpace.forces", f"{_MOVING}.FieldSpace.momentum_account"],
        [
            "tests/test_tier11c_third_law.py::"
            "test_the_preset_reads_the_failure_and_the_field_paying_for_it"
        ],
    ),
)

_OSC = "simulation.oscillation"
_SPRUNG = "tests/test_tier9_scene.py::"

TIER9_ASSUMPTIONS = (
    Assumption(
        "A9.17",
        "Springs, dashpots and drives are named and change at any moment",
        "A spring, a dashpot, drag or a drive acts on point bodies with a mass, by name; each is "
        "added or taken away at any moment, and each change starts a new stretch for the laws "
        "and for every closed form, from the bodies' state then. The bodies they hold are "
        "stepped together by Tier 9's world, apart from Tier 5's, which alone steps "
        "gravitation between bodies: a held body in such a pull is refused.",
        [f"{_SCENE}._held_body", f"{_SCENE}._springs_changed", f"{_OSC}.Oscillation.step"],
        [f"{_SPRUNG}test_a_spring_on_a_body_with_a_shape_is_refused_and_says_why"],
    ),
    Assumption(
        "A9.18",
        "The springs' energy account",
        "A spring between two bodies is internal: it promises momentum and angular momentum, "
        "and energy unless a dashpot, drag or a drive acts. The springs' stored energy joins "
        "the potential energy; the heat the dashpots, drag and meetings make is summed by the "
        "trapezoid over each step, the drives' work beside it, and the mechanical energy now, "
        "with that heat added and that work taken away, is checked against the start.",
        [f"{_SCENE}.potential_energy", f"{_OSC}.Oscillation.step", "simulation.readings._ledger"],
        [f"{_SPRUNG}test_the_dashpots_heat_balances_the_energy_the_block_lost"],
    ),
    Assumption(
        "A9.19",
        "A string's energy is read",
        "A string's energy, the kinetic sum of mu ds u'^2 / 2 and the stretch sum of "
        "T (Delta u)^2 / (2 ds), is read each step beside its rounding radius, its largest "
        "slope and, where the step is exact, its gap from d'Alembert's solution.",
        ["simulation.readings.strings"],
        [f"{_SPRUNG}test_a_strings_reading_gives_its_energy_and_its_gap_from_dalembert"],
    ),
    Assumption(
        "A9.20",
        "A body's material gives its speed of sound",
        "A body with a shape may be given a material, a row of the sound dataset: its bar "
        "speed c, its crossing time tau = L / c over its longest chord, and after each blow "
        "the band Delta v tau of the rigid limit (A9.14) in its contacts' records. A point has "
        "no length to cross and is refused; a body with no material is rigid by assumption, "
        "and flagged.",
        [f"{_SCENE}.set_material", "simulation.rigidity.blow", "simulation.readings.rigidity"],
        [
            "tests/test_tier9_rigid_limit.py::test_a_ball_of_steel_records_its_crossing_and_one"
            "_with_no_material_is_flagged"
        ],
    ),
    Assumption(
        "A9.21",
        "A parameter is measured, with its source, or labelled chosen",
        "A material is a row of the sound dataset, with its source and its uncertainty, or "
        "it is refused; every spring's reading names where its parameters come from, "
        '"chosen" or the dataset row.',
        [f"{_SCENE}.set_material", "simulation.readings.springs"],
        [f"{_SPRUNG}test_the_springs_reading_gives_stretch_tension_and_energy"],
    ),
    Assumption(
        "A9.22",
        "A wave's arrival is a watch",
        "When a push arrives at a body is the moment the body first passes its place now "
        "moved by a stated displacement, along a stated axis: a position watch, found within "
        "the window of the step it falls in (A0.27).",
        [f"{_SCENE}.watch_arrival"],
        [f"{_SPRUNG}test_a_waves_arrival_is_found_within_the_step_it_falls_in"],
    ),
    Assumption(
        "A9.24",
        "A harmonic closed form only where the law is linear",
        "A body's harmonic closed form is made only where its law is linear, so that no "
        "finite swing is checked against a linear formula: a body on a spring with a cubic "
        "term has none, its period depending on its swing (A9.23), and a body that swings "
        "off one line, a pendulum's bob, has none either. Where a preset or a lesson sets a "
        "finite swing beside a linear formula, it gives the amplitude's correction, exact by "
        "the arithmetic-geometric mean (A9.23). The planned widening of a harmonic stretch by "
        "its amplitude correction is not built, since no stretch needs it.",
        ["simulation.oscillator._find_line"],
        [f"{_SPRUNG}test_a_block_on_a_cubic_spring_has_no_harmonic_closed_form"],
    ),
    Assumption(
        "A9.25",
        "A body on springs alone on a line keeps to the oscillator's closed form",
        "A body held by springs, dashpots and drives to fixed points along one line carries "
        "the damped, driven oscillator's closed form (A9.15), begun afresh at every change; "
        "every step its place and velocity must overlap the closed form's within their "
        "ranges, or the step is reported as failed. Past an anchor the line's law ends, and the "
        "form with it.",
        [f"{_OSC}.Oscillation.check", f"{_SCENE}.reading"],
        [f"{_SPRUNG}test_a_block_on_a_spring_in_the_earths_pull_follows_its_closed_form"],
    ),
    Assumption(
        "A9.26",
        "A speed of sound below the speed of light",
        "A chain's speed of sound, a sqrt(k/m), is surely below the speed of light, "
        "c = 299792458 m/s exactly, or the chain is refused: in our universe no push crosses "
        "a body faster than light (special relativity, Tier 13b). A scene may bend it (A0.43) "
        "to allow any speed, and a push then outruns light.",
        [f"{_OSC}.add_chain", f"{_OSC}._sound_admit"],
        [
            "tests/test_tier9_universes.py::test_a_chain_whose_sound_outruns_light_is_refused"
            "_in_our_universe_and_runs_in_one_that_bends_a9_26"
        ],
    ),
    Assumption(
        "A9.28",
        "A drag outside its regime is flagged, and the run goes on",
        "Each step, a body under quadratic air drag whose Reynolds number lies outside its "
        "drag's regime (A9.27) is flagged, the span from the step's start to the last step "
        "outside it kept with the Reynolds numbers met and the reason; the run keeps the "
        "constant C_d it was given and goes on. The Scene's reading gives the drag, the "
        "Reynolds number, the terminal speed sqrt(W / kappa) in the pull acting now and, for a "
        "body that started at rest, the closed form of its fall over every value the pull took.",
        [f"{_OSC}.Oscillation.note_regimes", "simulation.scene.Scene.air_drag_reading"],
        [
            "tests/test_tier9_air_drag.py::test_a_drop_from_rest_is_flagged_below_re_ten_cubed"
            "_and_keeps_running",
            "tests/test_tier9_air_drag.py::test_a_globe_dropped_in_still_air_reaches_root_two_m"
            "_g_over_rho_c_d_a",
        ],
    ),
)
