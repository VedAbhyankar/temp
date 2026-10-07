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
_INDUCED = "engine.tier11b_induction.induced_field"
_MOTIONAL = "engine.tier11b_induction.motional"
_EDDY = "engine.tier11b_induction.eddy"
_QUASI = "engine.tier11b_induction.quasi_static"
_ENERGY = "engine.tier11b_induction.field_energy"
_TRANSFORMER = "engine.tier11b_induction.transformer"
_FIELD_TESTS = "tests/test_tier11b_induced_field.py::"
_MOTION_TESTS = "tests/test_tier11b_motional.py::"
_BRAKES = "tests/test_tier11b_brakes_and_machines.py::"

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
        "through it, whether the ring moves or the source does; along a sliding or spinning "
        "conductor it is the integral of (v x B) . dl over its moving material.",
        [f"{_RING}.faraday_emf", f"{_PAIR}.AxialRun.emf", f"{_MOTIONAL}.motional_emf"],
        [
            f"{_TRIGGER}test_a_magnet_pushed_into_a_copper_ring_drives_a_current",
            f"{_MOTION_TESTS}test_the_motional_emf_round_the_bar_is_b_l_v_in_a_plane_and_in_space",
            f"{_MOTION_TESTS}test_faradays_disc_gives_a_quarter_volt_by_the_closed_form_and_along"
            "_a_radius",
        ],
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
        [
            f"{_FLUX}.self_inductance_of_ring",
            f"{_RING}.Ring",
            f"{_RING}.Ring.keep_flux",
            f"{_ENERGY}.perfect_ring_push",
            f"{_MOTIONAL}.BarOnRails",
        ],
        [
            f"{_TRIGGER}test_the_trigger_ring_has_its_resistance_inductance_and_time_constant",
            f"{_BRAKES}test_a_perfect_ring_pushes_a_magnet_at_most_7_877_mn_at_1_89_cm",
        ],
    ),
    Assumption(
        "A11.23",
        "Mutual inductance of coaxial rings",
        "Two coaxial rings couple through Maxwell's mutual inductance, symmetric in the two, "
        "computed through K and E with proven ranges; coincident circles are refused. A "
        "matrix of inductances is checked symmetric and positive definite with ranges.",
        [
            f"{_FLUX}.mutual_inductance_of_rings",
            f"{_NETWORK}.check_positive_definite",
            f"{_TRANSFORMER}.Transformer",
        ],
        [
            f"{_TRIGGER}test_maxwells_mutual_inductance_is_symmetric_and_gives_faradays_ring_in"
            "_air",
            f"{_CIRCUITS}test_an_inductance_matrix_that_may_not_be_positive_definite_is_refused",
            f"{_CIRCUITS}test_faradays_ring_gives_equal_and_opposite_pulses_at_make_and_break",
            f"{_BRAKES}test_a_transformer_with_no_losses_tends_to_k_times_the_turns_ratio",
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
        "A11.25",
        "The induced electric field",
        "A changing B makes an electric field E = -dA/dt (the Coulomb gauge) whose curl is "
        "-dB/dt and whose lines close on themselves: it does work round a closed loop, so it "
        "is the gradient of no potential; 11a's static E, curl-free, is its limit when nothing "
        "changes. A long solenoid's field is uniform inside and zero outside.",
        [
            f"{_INDUCED}.SolenoidRamp",
            f"{_INDUCED}.SolenoidRamp.electric_at",
            f"{_INDUCED}.ring_potential_per_ampere",
            f"{_INDUCED}.circulation",
        ],
        [
            f"{_FIELD_TESTS}test_the_induced_fields_curl_is_minus_db_dt_inside_and_zero_outside",
            f"{_FIELD_TESTS}test_a_carried_magnets_field_obeys_faradays_law_at_every_place",
            f"{_FIELD_TESTS}test_round_a_circle_the_induced_field_does_work_so_it_has_no_potential",
        ],
    ),
    Assumption(
        "A11.26",
        "The quasi-static limit",
        "Every field is the field of the sources' present state, as if it reached every place "
        "at once; this holds while l/(c T) is small, l the scene's size and T the shortest time "
        "over which a source changes. The ratio is read and flagged above the tolerance, a "
        "part in a thousand unless the scene sets another; 11c relaxes it. Re-opened there: "
        "for a source in uniform motion epsilon is v/c and B's relative error is proven within "
        "a bound of the source's kind (A11.48): epsilon^2 / (1 - epsilon^2) for a point charge, "
        "(gamma - 1)(1 + 6 gamma) for a point magnet, 1 - gamma^-3 for a ring on its axis. For "
        "a ring off its axis, and for a source that changes in place, the error is estimated, "
        "of order epsilon^2, and labelled so. A carried magnet's E leaves out its electric "
        "dipole v x m / c^2, whose work round every closed loop is zero. A ratio not surely "
        "below 1, or a source of no named kind, is refused.",
        [f"{_QUASI}.quasi_static_ratio", f"{_QUASI}.flagged", f"{_QUASI}.field_error"],
        [
            f"{_BRAKES}test_the_triggers_quasi_static_ratio_is_3_3e_9",
            f"{_BRAKES}test_a_magnet_passing_at_v_has_ratio_v_over_c_and_a_bound_proven_for_its_kind",
            f"{_BRAKES}test_a_carried_magnets_e_leaves_out_its_electric_dipole_and_no_emf_changes",
        ],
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
    Assumption(
        "A11.29",
        "Eddy currents as rings",
        "A conductor symmetric about the axis a magnet moves along carries its eddy currents in "
        "coaxial rings, a stack refined until two refinements agree; each ring carries its EMF "
        "over its resistance while the magnetic Reynolds number mu0 sigma w v / 2 is small, and "
        "a magnet off the axis is refused.",
        [
            f"{_EDDY}.TubeOfRings",
            f"{_EDDY}.TubeOfRings.drag_coefficient",
            f"{_EDDY}.drag_coefficient_of_wall",
            f"{_EDDY}.magnetic_reynolds_number",
        ],
        [
            f"{_BRAKES}test_the_ring_stack_agrees_with_the_walls_closed_form_and_leaves_the_thin"
            "_tube",
            f"{_BRAKES}test_a_magnet_off_the_axis_is_refused",
        ],
    ),
)
