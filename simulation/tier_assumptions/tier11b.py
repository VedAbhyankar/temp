"""The simulation layer's assumptions of Tier 11, as a registry of its own (consolidation item 111).

Moved from simulation/epistemic/induction_assumptions.py with its entries unchanged; simulation/epistemic/registry.py discovers this module.
"""

from physics.assumptions.tier0 import Assumption

_MIXIN = "simulation.mixins.induction.InductionMixin"
_SYSTEM = "simulation.mixins.induction.Induction"
_TESTS = "tests/test_tier11b_scene.py::"

ASSUMPTIONS = (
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
        "account is read as kept while its gap is below a hundredth of its largest row, an "
        "estimate of the one-step lag between the EMF and the push.",
        [f"{_SYSTEM}.ledger", f"{_SYSTEM}._push", f"{_SYSTEM}.magnetic_energy"],
        [
            f"{_TESTS}test_the_trigger_runs_in_the_scene_and_its_current_follows_emf_over_r",
            f"{_TESTS}test_the_bar_on_rails_in_the_scene_follows_its_closed_form",
        ],
    ),
    Assumption(
        "A11.32",
        "What ifs are flagged",
        "Induction switched off, Lenz's law reversed and a ring's inductance ignored are what "
        "ifs; each is named in every reading of the induction, with the assumption it bends.",
        [f"{_SYSTEM}.what_ifs", f"{_MIXIN}.set_lenz_sign", f"{_MIXIN}.set_inductance_what_if"],
        [f"{_TESTS}test_with_lenz_reversed_the_account_breaks_and_the_reading_says_so"],
    ),
)

TIER = 11
LAYER = "simulation"
