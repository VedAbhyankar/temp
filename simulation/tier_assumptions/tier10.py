"""The simulation layer's assumptions of Tier 10, as a registry of its own (consolidation item 111).

Moved from simulation/epistemic/assumptions.py with its entries unchanged; simulation/epistemic/registry.py discovers this module.
"""

from physics.assumptions.tier0 import Assumption

_SCENE = "simulation.scene.Scene"
_SYSTEMS = "simulation.mechanics.lagrangian_systems.Systems"
_GENERAL = "tests/test_simulation_systems.py::"

ASSUMPTIONS = (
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
        [f"{_SYSTEMS}.symmetries", "simulation.observables.readings.symmetries"],
        [f"{_GENERAL}test_a_pendulum_keeps_its_energy_in_a_band_and_the_noether_table_says_why"],
    ),
    Assumption(
        "A10.19",
        "A cloud of states is stepped together and its area read with its estimate",
        "A phase cloud is a loop of states about a system's start, each stepped by the "
        "system's integrator; its area is the loop integral of p dq, with Richardson's "
        "estimate from every other point.",
        [f"{_SCENE}.add_phase_cloud", "physics.analytical.cloud.PhaseCloud.area"],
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

TIER = 10
LAYER = "simulation"
