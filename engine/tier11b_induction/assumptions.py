"""Tier 11b's engine assumptions, the ones induction brings, in Tier 0's registry form.

Tier 11a's assumptions still hold; A11.25 qualifies its static E, whose curl is zero.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_FLUX = "engine.tier11b_induction.flux"
_RING = "engine.tier11b_induction.ring"
_PAIR = "engine.tier11b_induction.magnet_and_ring"
_NETWORK = "engine.tier11b_induction.network"
_CIRCUIT = "engine.tier11b_induction.circuit"
_TRIGGER = "tests/test_tier11b_magnet_into_a_ring.py::"
_CIRCUITS = "tests/test_tier11b_circuits.py::"

ASSUMPTIONS = (
    Assumption(
        "A11.19",
        "Flux through a ring",
        "The flux through a ring is the integral of B . dA over a surface it bounds, which by "
        "Stokes's theorem is the integral of A . dl round its own circle; a point dipole on "
        "the axis gives mu0 p a^2 / (2 (a^2 + z^2)^(3/2)).",
        [f"{_FLUX}.dipole_flux_on_axis", f"{_FLUX}.flux_through_ring"],
        [
            f"{_TRIGGER}test_the_flux_of_a_dipole_on_the_axis_by_the_closed_form_and_round_the"
            "_ring_agree"
        ],
    ),
    Assumption(
        "A11.20",
        "Faraday's law",
        "The EMF round a ring of fixed shape is -dPhi/dt, the rate of change of the flux "
        "through it, whether the ring moves or the source does.",
        [f"{_RING}.faraday_emf", f"{_PAIR}.AxialRun.emf"],
        [f"{_TRIGGER}test_a_magnet_pushed_into_a_copper_ring_drives_a_current"],
    ),
    Assumption(
        "A11.21",
        "Lenz's law",
        "The induced EMF opposes the change of flux that drives it, the sign fixed by the "
        "conservation of energy; a universe with the sign reversed is a what if, in which a "
        "ring's own current runs away as e^(t/tau).",
        [f"{_RING}.faraday_emf", f"{_RING}.Ring", f"{_RING}.Ring.step"],
        [
            f"{_TRIGGER}test_lenz_law_has_one_of_two_signs",
            f"{_TRIGGER}test_with_lenz_law_reversed_a_ring_makes_energy_from_nothing",
        ],
    ),
    Assumption(
        "A11.22",
        "A ring's resistance and self-inductance",
        "A ring has a resistance, its resistivity times its length over its section, and a "
        "self-inductance by the thin-ring formula for b/a at most 0.1, its next term declared; "
        "its current is a state, L dI/dt + R I = EMF; with no resistance it keeps its flux.",
        [f"{_FLUX}.self_inductance_of_ring", f"{_RING}.Ring", f"{_RING}.Ring.keep_flux"],
        [f"{_TRIGGER}test_the_trigger_ring_has_its_resistance_inductance_and_time_constant"],
    ),
    Assumption(
        "A11.23",
        "Mutual inductance of coaxial rings",
        "Two coaxial rings couple through Maxwell's mutual inductance, symmetric in the two, "
        "computed through K and E with proven ranges; coincident circles are refused. A "
        "matrix of inductances is checked symmetric and positive definite with ranges.",
        [f"{_FLUX}.mutual_inductance_of_rings", f"{_NETWORK}.check_positive_definite"],
        [
            f"{_TRIGGER}test_maxwells_mutual_inductance_is_symmetric_and_gives_faradays_ring_in"
            "_air",
            f"{_CIRCUITS}test_an_inductance_matrix_that_may_not_be_positive_definite_is_refused",
            f"{_CIRCUITS}test_faradays_ring_gives_equal_and_opposite_pulses_at_make_and_break",
        ],
    ),
    Assumption(
        "A11.24",
        "A ring's exact step",
        "A ring's step is exact for an EMF held through the step; the EMF's change within it "
        "moves the current by at most max|dEMF/dt| min(h^2/(2L), h/R), declared in its range.",
        [f"{_RING}.Ring.step", f"{_PAIR}.AxialRun.step"],
        [f"{_TRIGGER}test_the_lag_behind_emf_over_r_is_tau_times_the_emfs_rate"],
    ),
    Assumption(
        "A11.27",
        "Joule heat is booked",
        "A ring's Joule heat, the integral of R I^2, and the work its EMF does are booked each "
        "step; the work is the heat plus the change of (1/2) L I^2.",
        [f"{_RING}.Ring.step"],
        [f"{_TRIGGER}test_a_free_magnet_loses_the_energy_the_ring_turns_to_heat_and_field"],
    ),
    Assumption(
        "A11.28",
        "A circuit is a damped oscillator",
        "A capacitor is a lumped C and a coil a lumped L; round each loop the EMFs add to zero "
        "(Kirchhoff), and a series loop is Tier 9's damped oscillator with L for the mass, R "
        "for the damping and 1/C for the stiffness. A run of coupled loops is carried at its "
        "elements' nominal values by the implicit midpoint rule, its error estimated at half "
        "the step.",
        [f"{_CIRCUIT}.series_rlc", f"{_CIRCUIT}.rlc", f"{_NETWORK}.CoupledCircuits.step"],
        [
            f"{_CIRCUITS}test_the_lc_slosh_runs_at_5_03292_khz_and_keeps_its_energy",
            f"{_CIRCUITS}test_the_rlc_loop_is_tier_9s_damped_oscillator_with_q_3_1623",
            f"{_CIRCUITS}test_a_driven_loops_resonance_is_tier_9s_with_the_elements_renamed",
        ],
    ),
)
