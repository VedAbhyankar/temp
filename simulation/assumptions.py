"""Every assumption the simulation layer makes, with where it is enforced and
checked, in the engine's form (engine/tier0_kinematics_scalar/assumptions.py).
Each enforcing piece of code cites its id; tests/test_simulation_scene.py fails
the build if any named code or test is missing or the citation is not there.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_SCENE = "simulation.scene.Scene"
_TESTS = "tests/test_simulation_scene.py::"

ASSUMPTIONS = (
    Assumption(
        "S0.1",
        "One clock per scene",
        "A scene has one clock; each step advances it once and moves every body by the same "
        "time step at once, so every reading in the scene is taken at the same moment (the "
        "spec's A4, held by the scene).",
        [f"{_SCENE}.step", f"{_SCENE}.time"],
        [f"{_TESTS}test_two_bodies_in_one_scene_share_one_clock"],
    ),
    Assumption(
        "S0.2",
        "Bodies never act on one another",
        "Each body steps on its own particle and no body's step reads another body: a body "
        "moves the same alone or in company (the spec's A7, held by the scene).",
        [f"{_SCENE}.step"],
        [f"{_TESTS}test_a_body_moves_the_same_alone_or_in_company"],
    ),
    Assumption(
        "S0.3",
        "Every run starts at t = 0",
        "A scene starts at t = 0, and Reset returns it there, every body at its start, every "
        "record cleared.",
        [f"{_SCENE}.reset"],
        [f"{_TESTS}test_reset_returns_the_scene_to_its_start"],
    ),
    Assumption(
        "S0.4",
        "Edits at the start set the start",
        "An edit of a body's position, velocity or acceleration at the start sets its start; "
        "an edit later changes its motion from that moment on, and Reset discards it.",
        [f"{_SCENE}._edit"],
        [f"{_TESTS}test_an_edit_at_the_start_sets_the_start_and_a_later_edit_lasts_until_reset"],
    ),
    Assumption(
        "S0.5",
        "Scheduled changes land on a step",
        "A scheduled change of acceleration takes effect at the first step boundary whose "
        "time range reaches its moment, since acceleration holds through each step (T0.11); "
        "a moment already passed cannot be scheduled.",
        [f"{_SCENE}.schedule_acceleration", f"{_SCENE}._apply_due_changes"],
        [
            f"{_TESTS}test_a_scheduled_change_takes_effect_at_the_first_step_whose_time_reaches_it",
            f"{_TESTS}test_a_rocket_burns_for_10s_then_coasts_up_to_3040_8m_and_back_down"
            "_at_55_3195s",
        ],
    ),
    Assumption(
        "S0.6",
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
        "S0.7",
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
        "S0.8",
        "Every step is checked",
        "After every step every body's simulated ranges must overlap the calculator's; if they "
        "do not, an error bound was broken, and the step raises ValidationError.",
        [f"{_SCENE}._validate"],
        [f"{_TESTS}test_every_step_checks_every_body_against_the_calculator"],
    ),
    Assumption(
        "S0.9",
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
        "S0.10",
        "Nothing stops a body",
        "At Tier 0 bodies pass through every place and through one another: the ground at "
        "x = 0 is a place, not a floor, and two bodies may be at one place at once.",
        [f"{_SCENE}.step"],
        [f"{_TESTS}test_bodies_pass_through_the_ground_and_through_each_other"],
    ),
    Assumption(
        "S0.11",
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
        "S0.12",
        "A run has a limit",
        "run() steps to the scene's stop and never forever: at its time limit, or after "
        "RUN_STEP_LIMIT steps, it stops and says the stop was not reached.",
        [f"{_SCENE}.run"],
        [f"{_TESTS}test_a_watch_never_answered_runs_to_the_limit_and_says_so"],
    ),
    Assumption(
        "S0.13",
        "Names and colours are not physics",
        "A body's id, name and colour are authoring facts: they change nothing in its motion.",
        ["simulation.scene.SceneObject", f"{_SCENE}.set_name", f"{_SCENE}.set_color"],
        [f"{_TESTS}test_names_and_colours_change_nothing_physical"],
    ),
    Assumption(
        "S0.14",
        "A step size is a surely positive time",
        "The scene's step size is a time and surely positive, as every time step is (T0.13).",
        [f"{_SCENE}._checked_step_size"],
        [f"{_TESTS}test_the_scene_refuses_wrong_dimensions_and_a_step_that_is_not_forward"],
    ),
    Assumption(
        "S0.15",
        "A jump is no motion",
        "Moving a body by hand, an edit of its position or velocity mid-run, is no motion: its "
        "watches start over from that moment, so the jump crosses nothing and no window "
        "reaches back across it.",
        [f"{_SCENE}._refresh_watches"],
        [f"{_TESTS}test_moving_a_body_by_hand_across_a_watched_place_is_no_crossing"],
    ),
    Assumption(
        "S0.16",
        "What depends on a body leaves with it",
        "Removing a body removes every watch, scheduled change and stop that depends on it.",
        [f"{_SCENE}.remove_object"],
        [f"{_TESTS}test_removing_a_body_removes_what_depends_on_it"],
    ),
    Assumption(
        "S0.17",
        "Events pair in order",
        "The k-th event the simulation notices for a watch is checked against the k-th moment "
        "the calculator reaches for it.",
        [f"{_SCENE}._run_ahead"],
        [f"{_TESTS}test_a_ball_thrown_up_at_14_7m_per_s_turns_at_1_5s_and_is_back_at_3s"],
    ),
)
