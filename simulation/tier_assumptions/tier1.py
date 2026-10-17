"""The simulation layer's assumptions of Tier 1, as a registry of its own (consolidation item 111).

Moved from simulation/assumptions.py with its entries unchanged; simulation/registry.py discovers this module.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_SCENE = "simulation.scene.Scene"
_READINGS = "simulation.readings"
_PLANE = "tests/test_simulation_plane.py::"

ASSUMPTIONS = (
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
)

TIER = 1
LAYER = "simulation"
