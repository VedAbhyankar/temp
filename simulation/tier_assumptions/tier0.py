"""The simulation layer's assumptions of Tier 0, as a registry of its own (consolidation item 111).

Moved from simulation/assumptions.py with its entries unchanged; simulation/registry.py discovers this module.
"""

from physics.assumptions.tier0 import Assumption, NoBend

_SCENE = "simulation.scene.Scene"
_TESTS = "tests/test_simulation_scene.py::"

ASSUMPTIONS = (
    Assumption(
        "A0.22",
        "One clock per scene",
        "A scene has one clock; each step advances it once and moves every body by the same step, so every reading is taken at one moment. Long text: docs/notes/tier_notes/tier0.md, A0.22.",
        [f"{_SCENE}._step_once", f"{_SCENE}.time"],
        [f"{_TESTS}test_two_bodies_in_one_scene_share_one_clock"],
        kind="idealisation",
        limit="Margin v/c of the fastest body. Past it, clocks at speed v run apart by about (v/c)^2/2 of the elapsed time (Einstein 1905, section 4), as A0.1.",
        bend=NoBend("the scene's clock is A0.1's: one clock is a model, and no switch on the scene gives each body its own"),
        lift="held",
        shown_by=("none yet",),
        book="docs/book/src/01-numbers.md",
    ),
    Assumption(
        "A0.23",
        "Bodies never act on one another",
        "Each body steps on its own particle and no body's step reads another: a body moves the same alone or in company. Long text: docs/notes/tier_notes/tier0.md, A0.23.",
        [f"{_SCENE}._step_once"],
        [f"{_TESTS}test_a_body_moves_the_same_alone_or_in_company"],
        kind="idealisation",
        limit="Margin G m_other / (r^2 |a|), the mutual acceleration over the body's own. Past 1 % a neighbour's pull changes the motion by that fraction (Newton 1687, Book III; G from CODATA 2018, relative uncertainty 2.2e-5).",
        bend=NoBend("mutual action is a later force law (universal gravitation), added by its tier, not a value here"),
        lift="held",
        shown_by=("none yet",),
        book="none yet",
    ),
    Assumption(
        "A0.24",
        "Every run starts at t = 0",
        "A scene starts at t = 0; Reset returns it there, every body at its start, every record cleared. Long text: docs/notes/tier_notes/tier0.md, A0.24.",
        [f"{_SCENE}.reset"],
        [f"{_TESTS}test_reset_returns_the_scene_to_its_start"],
        kind="convention",
        bend=NoBend("the start time is a labelling choice: a run from another time is the same law with the origin shifted"),
        lift="held",
        shown_by=("none yet",),
        book="none yet",
    ),
    Assumption(
        "A0.25",
        "Edits at the start set the start",
        "An edit of a body's position, velocity or acceleration before the run sets its start; an edit mid-run changes its motion from then on, and Reset discards it. Long text: docs/notes/tier_notes/tier0.md, A0.25.",
        [f"{_SCENE}._edit"],
        [f"{_TESTS}test_an_edit_at_the_start_sets_the_start_and_a_later_edit_lasts_until_reset"],
        kind="convention",
        bend=NoBend("editing is the scene's authoring: it defines the start, and has no physical value to bend"),
        lift="held",
        shown_by=("none yet",),
        book="none yet",
    ),
    Assumption(
        "A0.26",
        "Scheduled changes add to the acceleration",
        "Accelerations superpose: a scheduled change adds its acceleration from its moment to its end, and takes effect at the first step boundary that reaches it. Long text: docs/notes/tier_notes/tier0.md, A0.26.",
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
        kind="law",
        limit="Margin dt over the change's duration. Past it the change lands up to one step late, an error of up to |change in a| dt in velocity (Hairer, Norsett and Wanner 1993, II.1).",
        bend=NoBend("superposition is the law of added forces (Newton 1687, Book I); a non-additive universe is an alternate law, not yet registered"),
        lift="held",
        shown_by=("none yet",),
        book="none yet",
    ),
    Assumption(
        "A0.27",
        "Events are noticed at a step's end",
        "The simulation notices an event at the end of the step whose nominal values cross it; starting exactly at the watched value is no event. Long text: docs/notes/tier_notes/tier0.md, A0.27.",
        [f"{_SCENE}._watch_step", "mathematics.quantity.nominally_below"],
        [
            f"{_TESTS}test_a_ball_dropped_in_a_scene_lands_where_the_calculator_says",
            f"{_TESTS}test_a_ball_thrown_up_at_14_7m_per_s_turns_at_1_5s_and_is_back_at_3s",
        ],
        kind="numerical",
        limit="Margin dt over the event's time scale. Past it the event is noticed up to one step late, an error of at most dt in its time; the nominal comparison is a labelled estimate.",
        bend=NoBend("the noticing step is the method; a finer notice is the run-ahead window of A0.28, not a value here"),
        lift="held",
        shown_by=("none yet",),
        book="docs/book/src/02-falling.md",
    ),
    Assumption(
        "A0.28",
        "Every event has a proven window",
        "An event lies after the last boundary at which the watched difference was surely on its starting side and before the first at which it was surely on the other. Long text: docs/notes/tier_notes/tier0.md, A0.28.",
        [f"{_SCENE}._finish", f"{_SCENE}._run_ahead"],
        [
            f"{_TESTS}test_a_ball_dropped_in_a_scene_lands_where_the_calculator_says",
            f"{_TESTS}test_a_police_car_catches_a_speeder_passing_at_30m_per_s_after_20s_600m_on",
        ],
        kind="numerical",
        limit="Margin the window's width against dt, the step. Past it the moment is bracketed only to the window's width, one step dt, and a copy of the scene runs ahead to find the second boundary.",
        bend=NoBend("a proven window is the proof of the event time; a wider window only weakens the claim"),
        lift="held",
        shown_by=("none yet",),
        book="docs/book/src/02-falling.md",
    ),
    Assumption(
        "A0.29",
        "Every step is checked",
        "After every step each body's simulated ranges must overlap the calculator's; if they do not, an error bound was broken and the step raises ValidationError. Long text: docs/notes/tier_notes/tier0.md, A0.29.",
        [f"{_SCENE}._validate"],
        [f"{_TESTS}test_every_step_checks_every_body_against_the_calculator"],
        kind="numerical",
        limit="Margin the overlap of the ranges in units of the body's radius. Past it the step's error exceeds the declared bound 0.5 |a| dt^2 (A0.16), and the step is refused.",
        bend=NoBend("the check is the proof that the bounds hold; bending it would let a broken bound pass unseen"),
        lift="held",
        shown_by=("EULER_ERROR_GROWS",),
        book="none yet",
    ),
    Assumption(
        "A0.30",
        "An event is validated by its window",
        "An event is validated when its window holds the calculator's moment and the watched ranges hold the calculator's states; otherwise refuted or undetermined. Long text: docs/notes/tier_notes/tier0.md, A0.30.",
        [f"{_SCENE}._verdict"],
        [
            f"{_TESTS}test_a_ball_thrown_up_at_14_7m_per_s_turns_at_1_5s_and_is_back_at_3s",
            f"{_TESTS}test_a_car_braking_from_30m_per_s_at_6m_per_s2_stops_after_5s_and_75m",
        ],
        kind="numerical",
        limit="Margin the window's width against the event's moment, the ratio dt/t. Past it a validation rests on a window wider than the step; the verdict is undetermined where the window is missing.",
        bend=NoBend("the verdict rule reads a window; the window's width is A0.28's, and that is not a value here"),
        lift="held",
        shown_by=("none yet",),
        book="docs/book/src/02-falling.md",
    ),
    Assumption(
        "A0.31",
        "Nothing stops a body",
        "At Tier 0 bodies pass through every place and through one another: the ground at x = 0 stops no body, and two bodies may share one place. Long text: docs/notes/tier_notes/tier0.md, A0.31.",
        [f"{_SCENE}._step_once"],
        [f"{_TESTS}test_bodies_pass_through_the_ground_and_through_each_other"],
        kind="scope",
        limit="Margin the depth a body lies below the ground, x < 0, read from the run. Past zero the body is through the ground; the error is that depth, which the engine reports and does not bound (contacts come with Tier 7).",
        bend=NoBend("passing through is Tier 0's scope; a stop is a contact law added with contacts in Tier 7, not a setting here"),
        lift="held",
        shown_by=("ONE_MEETING_ON_THREE_WORLDS", "PULLED_TOGETHER",),
        book="none yet",
    ),
    Assumption(
        "A0.32",
        "The calculator follows the same history",
        "The calculator's closed-form motion starts from the body's start and takes each edit and acceleration change at the moment the simulation does. Long text: docs/notes/tier_notes/tier0.md, A0.32.",
        [f"{_SCENE}._begin_phase", f"{_SCENE}._edit"],
        [
            f"{_TESTS}test_an_edit_at_the_start_sets_the_start_and_a_later_edit_lasts_until_reset",
            f"{_TESTS}test_a_rocket_burns_for_10s_then_coasts_up_to_3040_8m_and_back_down"
            "_at_55_3195s",
        ],
        kind="convention",
        bend=NoBend("following the same history is what makes the reference a reference; a calculator with its own history would check nothing"),
        lift="held",
        shown_by=("SIDEWAYS_BURN",),
        book="none yet",
    ),
    Assumption(
        "A0.33",
        "A run has a limit",
        "run() steps to the scene's stop, a finite one: at its time limit, or after RUN_STEP_LIMIT steps, it stops and says the stop was not reached. Long text: docs/notes/tier_notes/tier0.md, A0.33.",
        [f"{_SCENE}.run"],
        [
            f"{_TESTS}test_a_watch_never_answered_runs_to_the_limit_and_says_so",
            f"{_TESTS}test_a_stop_at_or_before_now_is_never_reached_and_run_takes_no_step",
        ],
        kind="numerical",
        limit="Margin the steps taken against RUN_STEP_LIMIT. Past it the run stops unreached, and the error is the time not stepped, which run() reports.",
        bend=NoBend("the step budget is the scene's own, not a physical law; a larger budget is a setting"),
        lift="held",
        shown_by=("none yet",),
        book="none yet",
    ),
    Assumption(
        "A0.34",
        "Names and colours are not physics",
        "A body's id, name and colour are authoring facts: they change nothing in its motion. Long text: docs/notes/tier_notes/tier0.md, A0.34.",
        ["simulation.scene.SceneObject", f"{_SCENE}.set_name", f"{_SCENE}.set_color"],
        [f"{_TESTS}test_names_and_colours_change_nothing_physical"],
        kind="convention",
        bend=NoBend("a name is a label; no value of it moves a body"),
        lift="held",
        shown_by=("none yet",),
        book="none yet",
    ),
    Assumption(
        "A0.35",
        "A step size is a surely positive time",
        "The scene's step size is a time and surely positive, as every time step is (A0.17). Long text: docs/notes/tier_notes/tier0.md, A0.35.",
        [f"{_SCENE}._checked_step_size"],
        [f"{_TESTS}test_the_scene_refuses_wrong_dimensions_and_a_step_that_is_not_forward"],
        kind="numerical",
        limit="Margin the step size over zero, in seconds. Past zero the step is refused (A0.17); the Euler error 0.5 |a| dt^2 per step (A0.16) grows as the step does.",
        bend=NoBend("a step size is the scene's setting; its sign is A0.17's, which is the one that bends"),
        lift="held",
        shown_by=("none yet",),
        book="none yet",
    ),
    Assumption(
        "A0.36",
        "A jump is no motion",
        "Moving a body by hand mid-run is no motion: its watches start over from that moment, so a jump crosses nothing and no window reaches back over it. Long text: docs/notes/tier_notes/tier0.md, A0.36.",
        [f"{_SCENE}._refresh_watches"],
        [f"{_TESTS}test_moving_a_body_by_hand_across_a_watched_place_is_no_crossing"],
        kind="convention",
        bend=NoBend("a jump's meaning is the watch's restart, a choice of the scene's bookkeeping"),
        lift="held",
        shown_by=("none yet",),
        book="none yet",
    ),
    Assumption(
        "A0.37",
        "What depends on a body leaves with it",
        "Removing a body removes every watch, scheduled change and stop that depends on it. Long text: docs/notes/tier_notes/tier0.md, A0.37.",
        [f"{_SCENE}.remove_object"],
        [f"{_TESTS}test_removing_a_body_removes_what_depends_on_it"],
        kind="convention",
        bend=NoBend("dependence is bookkeeping; it has no physical value to bend"),
        lift="held",
        shown_by=("none yet",),
        book="none yet",
    ),
    Assumption(
        "A0.38",
        "Events pair in order",
        "The k-th event noticed for a watch is checked against the k-th moment the calculator reaches for it. Long text: docs/notes/tier_notes/tier0.md, A0.38.",
        [f"{_SCENE}._run_ahead"],
        [f"{_TESTS}test_a_ball_thrown_up_at_14_7m_per_s_turns_at_1_5s_and_is_back_at_3s"],
        kind="convention",
        bend=NoBend("the pairing is an ordering choice, with no physical value"),
        lift="held",
        shown_by=("none yet",),
        book="none yet",
    ),
    Assumption(
        "A0.39",
        "A refusal names the assumptions it enforces",
        "When the scene refuses a call or a step fails its check, the ids behind it are read from the code that raised it and shown beside the reason. Long text: docs/notes/tier_notes/tier0.md, A0.39.",
        ["simulation.readings.assumptions_behind"],
        [
            f"{_TESTS}test_a_refusal_names_the_assumption_whose_enforcer_refused_it",
            f"{_TESTS}test_a_refusal_raised_by_enforce_is_read_as_the_id_it_carries",
        ],
        kind="invariant",
        bend=NoBend("the names are how a refusal is read; bending them would hide which assumption refused"),
        lift="held",
        shown_by=("none yet",),
        book="none yet",
    ),
    Assumption(
        "A0.40",
        "Measured figures keep their uncertainty",
        "A measured figure enters with the standard uncertainty its source states; a theory agrees within 3 sigma, disagrees beyond 5 sigma, and is in tension between. Long text: docs/notes/tier_notes/tier0.md, A0.40.",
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
        kind="numerical",
        limit="Margin the z-score |prediction - measured| / sigma: 3 sigma agrees, 5 sigma disagrees (docs/guides/data.md). Past 5 sigma the verdict is disagreement, with the sigma as the error (JCGM 100:2008, sections 4.2 and 4.3).",
        bend=NoBend("the thresholds are the project's statistical rule, the same in every universe; a bend would move the verdict, not the physics"),
        lift="held",
        shown_by=("PATRIOT_CLOCK", "HAMMER_AND_FEATHER", "NEWTONS_PENDULUM_COLLISIONS", "HALLEYS_COMET_RETURNS", "KEPLER_THIRD_LAW", "GALILEAN_MOONS", "NEWTONS_MOON_TEST", "SCHIEHALLION", "NEWTONS_MOUNTAIN", "NEWTONS_PENDULUMS", "LEONARDOS_QUARTER", "OERSTEDS_NEEDLE", "MILLENNIUM_BRIDGE_CROWD", "TACOMA_TWIST", "COPPER_PIPE_BRAKE", "COPPER_PIPE_STACKS", "FOUCAULT_SPEED_OF_LIGHT_1862", "BLACK_BODY_FIRAS", "SUN_BENDS_LIGHT", "SHAPIRO_DELAY_CASSINI", "HYDROGEN_FINE_STRUCTURE", "HYDROGEN_RESIDUAL_BUDGET", "LAMB_SHIFT_RESIDUAL", "AGE_OF_THE_UNIVERSE", "HUBBLE_TENSION",),
        book="none yet",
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
