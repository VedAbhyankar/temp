"""The simulation layer's assumptions of Tier 3, as a registry of its own (consolidation item 111).

Moved from simulation/epistemic/assumptions.py with its entries unchanged; simulation/epistemic/registry.py discovers this module.
"""

from physics.assumptions.tier0 import Assumption

_SCENE = "simulation.scene.Scene"
_READ = "simulation.observables.readings"
_ENERGY = "tests/test_simulation_energy.py::"

ASSUMPTIONS = (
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
        ["simulation.mixins.history.HistoryMixin.bath_warming",
         "simulation.mixins.history.HistoryMixin.set_heat_bath"],
        [
            "tests/test_tier3_heat.py::test_a_weight_falling_through_drag_warms_the_bath_by_the"
            "_heat_the_drag_made"
        ],
    ),
)

TIER = 3
LAYER = "simulation"
