"""The simulation's assumptions for Tier 11b's induction in a scene, in the engine's form; their
ids follow the engine's A11.19 to A11.29 (engine/tier11b_induction/assumptions.py)."""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_MIXIN = "simulation.induction.InductionMixin"
_SYSTEM = "simulation.induction.Induction"
_TESTS = "tests/test_tier11b_scene.py::"

TIER11B_SIMULATION = (
    Assumption(
        "A11.30",
        "Induction in a scene",
        "Rings, coils, magnets carried by bodies, ramped solenoids, bars on rails and copper "
        "tubes are named and held by one system, advanced after each step of the bodies; each "
        "change starts a new stretch. The currents at a step's end push the bodies through the "
        "next step, a force named induction, and a ring alone takes the exact step with its "
        "EMF's rate estimated from the step's two ends.",
        [
            f"{_MIXIN}.add_ring",
            f"{_MIXIN}.ramp_solenoid",
            f"{_SYSTEM}.advance_to",
            f"{_SYSTEM}._step_alone",
            f"{_SYSTEM}.changed",
        ],
        [
            f"{_TESTS}test_the_trigger_runs_in_the_scene_and_its_current_follows_emf_over_r",
            f"{_TESTS}test_faradays_ring_in_the_scene_pulses_at_make_and_at_break",
        ],
    ),
    Assumption(
        "A11.31",
        "The induction's energy account",
        "The work the sources do and the work the bodies do against the induction pushes "
        "equal the Joule heat plus the gain of (1/2) sum L_ij I_i I_j and (1/2) q^2/C; the "
        "push on a magnet and the push on the ring that makes it are equal and opposite. The "
        "account is read as kept while its gap is below a hundredth of every energy it moves, "
        "the field's own included, or its range holds zero. Where every pushed body has a mass "
        "and no law is bent, the scene's energy law is promised with these rows added to the "
        "bodies' energy (Tier 3's account re-opened), kept to one step's work, the lag between "
        "an EMF and its push, plus that share; momentum is withheld, since rings, rails and "
        "tubes push from outside the bodies.",
        [
            f"{_SYSTEM}.ledger",
            f"{_SYSTEM}._push",
            f"{_SYSTEM}.magnetic_energy",
            f"{_SYSTEM}.booked",
            "simulation.scene.Scene.laws",
            "simulation.scene.Scene._induction_kept",
            "simulation.readings._induction_rows",
        ],
        [
            f"{_TESTS}test_the_trigger_runs_in_the_scene_and_its_current_follows_emf_over_r",
            f"{_TESTS}test_the_bar_on_rails_in_the_scene_follows_its_closed_form",
            f"{_TESTS}test_the_scenes_energy_law_counts_the_heat_and_withholds_a_carried_magnet",
            "tests/test_tier11b_presets.py::test_the_lc_circuit_passes_its_energy_to_the_coil_and_"
            "back_with_its_account_kept",
        ],
    ),
    Assumption(
        "A11.32",
        "What ifs are flagged",
        "Induction switched off, Lenz's law reversed and a ring's inductance ignored are what "
        "ifs; each is named in every reading of the induction, with the assumption it bends. "
        "Lenz's law reversed is a bend of A11.21, scene.bend('A11.21', -1), which the Laws "
        "table names as it withdraws energy (A0.43).",
        [
            f"{_SYSTEM}.what_ifs",
            f"{_MIXIN}.set_lenz_sign",
            "simulation.induction._lenz_sign",
            f"{_MIXIN}.set_inductance_what_if",
        ],
        [
            f"{_TESTS}test_with_lenz_reversed_the_account_breaks_and_the_reading_says_so",
            f"{_TESTS}test_lenz_reversed_is_a_bend_of_a11_21_that_withdraws_energy_and_unbends",
        ],
    ),
)
