"""The simulation layer's assumptions of Tier 1, as a registry of its own (consolidation item 111).

Moved from simulation/epistemic/assumptions.py with its entries unchanged; simulation/epistemic/registry.py discovers this module.
"""

from physics.assumptions.tier0 import Assumption, NoBend

_SCENE = "simulation.scene.Scene"
_READINGS = "simulation.observables.readings"
_PLANE = "tests/test_simulation_plane.py::"

ASSUMPTIONS = (
    Assumption(
        "A1.15",
        "A watch names its axis",
        "In two or three axes a watch asks about one named axis: when a component reaches a value, or when two bodies line up along it; on a line no axis is named. Long text: docs/notes/tier_notes/tier1.md, A1.15.",
        [f"{_SCENE}._watched_axis", f"{_SCENE}._difference", f"{_SCENE}._roots_from_phases"],
        [
            f"{_PLANE}test_a_scene_states_its_number_of_axes_and_refuses_any_other",
            f"{_PLANE}test_the_dart_aimed_at_the_falling_monkey_hits_it_5_1m_up_after_1s",
            f"{_PLANE}test_watch_labels_name_the_axis",
        ],
        kind="convention",
        bend=NoBend("which axis a watch names is a choice of the question asked, with no physical content to bend"),
        lift="held",
        shown_by=("none yet", ),
        book="none yet",
    ),
    Assumption(
        "A1.16",
        "Every step checks every axis",
        "After every step each body's position and velocity agree with the calculator's on every axis, or the step fails; an axis that drifts out of range is never hidden by the others. Long text: docs/notes/tier_notes/tier1.md, A1.16.",
        [f"{_SCENE}._validate"],
        [
            f"{_PLANE}test_every_step_checks_every_axis_against_the_calculator",
            f"{_PLANE}test_edits_and_scheduled_changes_in_a_flat_scene_are_followed_by_the"
            "_calculator",
        ],
        kind="numerical",
        limit="Margin: the step's error on each axis against the calculator's range there; the step fails once those ranges stop overlapping (Hairer, Norsett and Wanner 1993, II.1).",
        bend=NoBend("a failed step is a refusal, and the check has no value to bend"),
        lift="held",
        shown_by=("none yet", ),
        book="none yet",
    ),
    Assumption(
        "A1.17",
        "An event's window holds every axis",
        "The state window of an event holds each axis of position and velocity over the event's proven time window, each axis's hull widened by |a_i| dt^2/8 between boundaries. Long text: docs/notes/tier_notes/tier1.md, A1.17.",
        [f"{_SCENE}._state_windows"],
        [
            f"{_PLANE}test_a_ball_launched_at_45_degrees_tops_out_at_10_2m_and_lands_40_8m_away",
            f"{_PLANE}test_a_kick_turned_30_degrees_round_lands_40_8m_away_in_a_solid_scene",
        ],
        kind="numerical",
        limit="Margin: |a_i| dt^2 / 8 on axis i, against the length the event reads; a fraction (dt/T)^2 of the motion with T its period (Hairer, Norsett and Wanner 1993, II.1).",
        bend=NoBend("the window is a proof read from the step, so it has no value to set"),
        lift="held",
        shown_by=("none yet", ),
        book="none yet",
    ),
    Assumption(
        "A1.18",
        "A vector reads axis by axis",
        "Whatever leaves the simulation gives a vector component by component, each with its own range, and its length besides; a run writes a column per axis. Long text: docs/notes/tier_notes/tier1.md, A1.18.",
        [f"{_READINGS}.figure", f"{_READINGS}.history_csv", "simulation.scene.Trace"],
        [
            f"{_PLANE}test_a_snapshot_of_a_flat_scene_reads_each_body_axis_by_axis_with_its"
            "_telemetry",
            f"{_PLANE}test_a_flat_run_writes_out_as_csv_with_a_column_per_axis",
        ],
        kind="invariant",
        bend=NoBend("the output form is held in every mode, with no value to set"),
        lift="held",
        shown_by=("none yet", ),
        book="none yet",
    ),
    Assumption(
        "A1.19",
        "Relative motion is read from the engine",
        "One body's motion seen from another is the engine's Galilean subtraction (A1.13), worked out by the engine alone and read by the simulation; a line scene, Tier 0's, has none. Long text: docs/notes/tier_notes/tier1.md, A1.19.",
        [f"{_READINGS}.relative"],
        [f"{_PLANE}test_a_boat_seen_from_a_float_drifting_with_the_current_moves_straight_across"],
        kind="invariant",
        bend=NoBend("the subtraction is the engine's own arithmetic, bent only through A1.13"),
        lift="held",
        shown_by=("none yet", ),
        book="none yet",
    ),
    Assumption(
        "A1.25",
        "A path is read at the scene's clock",
        "A body on a prescribed path is placed by the engine's closed form at the scene's time; no integrator steps it, so it carries no declared step error. Long text: docs/notes/tier_notes/tier1.md, A1.25.",
        ["simulation.mixins.prescribed.PrescribedMixin.add_path", "simulation.mixins.prescribed.rows"],
        [
            "tests/test_simulation_paths.py::test_a_path_is_read_at_the_scenes_clock_and_split",
            "tests/test_simulation_paths.py::test_a_path_needs_a_plane_or_a_solid_scene_of_its"
            "_own_axes",
        ],
        kind="idealisation",
        limit="Margin: none against a step. The closed form holds to its proven range, and a path bent by a force would need an integrator with its own error (A0.16).",
        bend=NoBend("a prescribed path is the scene's input, with no law to bend"),
        lift="held",
        shown_by=("none yet", ),
        book="none yet",
    ),
)

TIER = 1
LAYER = "simulation"
