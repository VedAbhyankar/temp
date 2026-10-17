"""The simulation layer's assumptions of Tier 0, as a registry of its own (consolidation item 111).

Moved from simulation/assumptions.py with its entries unchanged; simulation/registry.py discovers this module.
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
        "starting exactly at the watched value is no event. The nominal comparison is a "
        "labelled estimate, named nominally_below, which proves nothing (owner's item 76).",
        [f"{_SCENE}._watch_step", "engine.tier0_kinematics_scalar.quantity.nominally_below"],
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
        [
            f"{_TESTS}test_a_refusal_names_the_assumption_whose_enforcer_refused_it",
            f"{_TESTS}test_a_refusal_raised_by_enforce_is_read_as_the_id_it_carries",
        ],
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
        "allowed when some value it allows lies below the bound, else excluded. A truncated "
        "theory carries its model error m beside its numerical range, a labelled standard "
        "uncertainty (the first omitted term, a sourced estimate, or a fit's residual), and a "
        "comparison combines it with the measured sigma in quadrature, sqrt(sigma^2 + m^2).",
        [
            "simulation.data.measured",
            "simulation.data.compare",
            "simulation.data.Measurement.range",
            "simulation.readings.evidence",
            "simulation.data.scatter_estimated",
            "simulation.data.upper_limit",
            "simulation.data.ModelError",
            "simulation.scene.Scene.carry_model_error",
            "simulation.readings.model_errors",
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
            "tests/test_simulation_data.py::test_a_model_error_combines_with_sigma_in_quadrature"
            "_before_the_verdict",
            "tests/test_simulation_data.py::test_a_scene_that_carries_a_model_error_reads_one_row"
            "_and_run_preset_prints_it",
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

TIER = 0
LAYER = "simulation"
