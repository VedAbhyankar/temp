"""The simulation layer's assumptions of Tier 5, as a registry of its own (consolidation item 111).

Moved from simulation/epistemic/assumptions.py with its entries unchanged; simulation/epistemic/registry.py discovers this module.
"""

from physics.assumptions.tier0 import Assumption

_SCENE = "simulation.scene.Scene"
_ORBIT = "tests/test_simulation_gravitation.py::"

ASSUMPTIONS = (
    Assumption(
        "A5.7",
        "An integrator is chosen before a run",
        "Every body with a mass is stepped by the scene's integrator, chosen before a run: "
        "explicit Euler, Tier 0's and the default, symplectic Euler, or velocity Verlet, the "
        "engine's World stepping them together.",
        [f"{_SCENE}.set_integrator", f"{_SCENE}._step_once", f"{_SCENE}.world", f"{_SCENE}._own_world"],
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
            "simulation.observables.readings.system_energy",
            "simulation.observables.readings.system",
            "simulation.observables.readings.system_history",
            f"{_SCENE}.total_momentum",
        ],
        [
            f"{_ORBIT}test_a_moon_circling_a_planet_keeps_the_systems_momentum_and_energy",
            f"{_ORBIT}test_explicit_euler_in_orbit_gains_energy_every_turn",
            f"{_ORBIT}test_the_system_reading_holds_its_momentum_and_energy_beside_their_start",
        ],
    ),
)

TIER = 5
LAYER = "simulation"
