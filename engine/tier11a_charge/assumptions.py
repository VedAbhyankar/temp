"""Every assumption Tier 11a's engine adds, stated, with where it is enforced and checked, in
Tier 0's form. A11.15 to A11.18, the Scene's, are registered with the Scene's support. A11.81,
the sign of Coulomb's law, was split from A11.3 when its universes became bends (A0.43)."""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier11a_charge"
_C = "tests/test_tier11a_coulomb.py::"
_L = "tests/test_tier11a_lorentz.py::"
_M = "tests/test_tier11a_magnetic.py::"
_B = "tests/test_tier11a_bends.py::"


def _a(number, title, statement, enforced, checked):
    return Assumption(
        f"A11.{number}", title, statement, [f"{_PKG}.{name}" for name in enforced], checked
    )


ASSUMPTIONS = (
    _a(1, "Charge is a property of a body",
       "A body carries a charge in coulombs, any real value, held by the interaction or the "
       "world it belongs to; one charge for each member, and no step changes the total. A "
       "scene's universe may bend it so that a charge leaks away (A0.43).",
       ["coulomb.ElectricInteraction", "coulomb.ElectricInteraction._ordered",
        "charged_world.Charge"],
       [f"{_C}test_the_interaction_keeps_its_charges_and_refuses_a_member_without_one"]),
    _a(2, "The constants of electromagnetism are written once",
       "The ampere is a base dimension. e and c are exact (SI 2019); mu0 is CODATA 2018's with "
       "three standard uncertainties; epsilon0 = 1/(mu0 c^2) and k = (mu0/4 pi) c^2.",
       ["units"],
       [f"{_C}test_the_constants_are_written_once_so_that_epsilon0_mu0_c_squared_is_one"]),
    _a(3, "Coulomb's law",
       "Two charges push or pull along the line between them with k q1 q2 / r^2, equal and "
       "opposite; in a flat scene the inverse square of space (A5.20). A scene's universe may "
       "bend the exponent to 2 + delta, delta within -0.5 and 1 (A0.43).",
       ["coulomb.coulomb_force", "coulomb.Law", "coulomb.checked_excess"],
       [f"{_C}test_like_charges_push_apart_and_unlike_pull_with_the_same_force",
        f"{_C}test_two_charged_pith_balls_on_threads_hang_apart",
        f"{_B}test_coulombs_exponent_bends_within_its_range_and_only_before_a_run"]),
    _a(4, "Fields superpose",
       "The field of several sources is the sum of their fields, electric and magnetic.",
       ["electrostatics.field_of", "electrostatics.potential_of", "magnetic.field_of",
        "magnetic.vector_potential_of"],
       [f"{_C}test_the_two_formulations_agree_and_the_field_has_no_curl_or_divergence_off_the_charges"]),
    _a(5, "A static E is the negative gradient of a potential",
       "E = -grad phi by dual numbers, so its curl agrees with zero; the force law and the "
       "potential give the same forces in Euclidean space.",
       ["electrostatics.Source.field_at", "coulomb.ElectricInteraction.field_at",
        "coulomb.ElectricInteraction._pair_force"],
       [f"{_C}test_the_two_formulations_agree_and_the_field_has_no_curl_or_divergence_off_the_charges"]),
    _a(6, "The Lorentz force",
       "A charge feels q(E + v x B); the magnetic part is at right angles to v and does no work. "
       "A scene's universe may bend it to give the magnetic force a share along v (A0.43).",
       ["lorentz.magnetic_part", "lorentz.lorentz_force", "lorentz.magnetic_power"],
       [f"{_L}test_the_lorentz_force_turns_a_proton_one_way_and_an_electron_the_other",
        f"{_L}test_two_particles_leaving_one_place_in_opposite_directions_curve_to_opposite_sides"]),
    _a(7, "In a flat scene B lies across the plane",
       "E and every velocity lie in the plane and B is the number B_z across it; a magnet in the "
       "plane, a loop out of it and a vector B in a flat scene are refused.",
       ["lorentz.magnetic_part", "magnetic.PointDipole", "magnetic.Loop"],
       [f"{_M}test_a_flat_scene_refuses_a_magnet_in_its_plane_and_a_field_along_it"]),
    _a(8, "Fields are those of the sources where they are now",
       "Every field is computed from its sources' present places and velocities, at once: A5.1 "
       "carried to electromagnetism, relaxed at Tier 11c. Re-opened there, each bound proven "
       "for a source in uniform motion at beta = v/c (A11.48): a point charge's present field "
       "errs by at most beta^2 / (1 - beta^2) of itself, read as the slow charge's bound; a "
       "point magnet's B by at most (gamma - 1)(1 + 6 gamma), near 3.5 beta^2; a loop's B on "
       "its axis, the loop moving along it, by at most 1 - gamma^-3. Off its axis a loop's "
       "error is estimated, of order beta^2. A source not surely slower than light is "
       "refused. An accelerating source adds a share of size a r / c^2, estimated.",
       ["magnetic.SlowCharge", "magnetic.present_field_bound", "magnetic.present_dipole_bound",
        "magnetic.ring_axis_bound", "charged_world.ChargedWorld.electric_at"],
       [f"{_M}test_magnetic_forces_between_two_moving_charges_are_no_equal_and_opposite_pair",
        f"{_M}test_the_present_field_of_bohrs_electron_errs_by_at_most_5_3_parts_in_10_5",
        f"{_M}test_the_present_field_at_half_light_lies_within_its_bound_of_heavisides",
        f"{_M}test_a_magnet_at_a_tenth_of_light_errs_past_a_charges_bound_and_within_its_own",
        f"{_M}test_a_ring_moving_along_its_axis_errs_there_within_1_minus_gamma_to_the_minus_3"]),
    _a(9, "B from currents by Biot-Savart",
       "B of a current is the Biot-Savart sum; its lines close, div B = 0, and B = curl A; a "
       "place within a wire's radius or on a loop is refused. A scene's universe may bend it "
       "to hold a magnetic pole, whose lines do not close (A0.43).",
       ["magnetic.WireSegment._geometry", "magnetic.Loop.field_at", "magnetic.WireSegment"],
       [f"{_M}test_a_long_wires_field_times_the_distance_is_constant",
        f"{_M}test_b_is_the_curl_of_a_and_has_no_divergence_in_space_and_in_a_plane"]),
    _a(10, "Functions with proven ranges",
       "exp, log, atan and powers are summed from series with their tails bounded; K and E by "
       "the arithmetic-geometric mean, bracketed, with the remainder of E's sum bounded; for an "
       "m whose range is wider than 1e-13, by their values at its two ends, since K rises and E "
       "falls on [0, 1).",
       ["elliptic.k_integral", "elliptic.e_integral", "elliptic._by_its_ends", "functions.exp",
        "functions.log", "functions.atan"],
       [f"{_M}test_k_and_e_and_the_series_functions_hold_their_exact_values",
        f"{_M}test_a_loops_field_at_a_ranged_place_holds_the_field_at_every_place_in_the_range"]),
    _a(11, "A magnet is a point dipole",
       "A magnet's field is a point dipole's; it feels the force grad(m . B) and the torque m x B.",
       ["dipole.force_on_dipole", "dipole.torque_on_dipole", "dipole.dipole_energy",
        "magnetic.PointDipole"],
       [f"{_M}test_two_coaxial_magnets_pull_with_three_mu0_m1_m2_over_two_pi_z_to_the_fourth",
        f"{_M}test_orsteds_needle_turns_to_45_degrees_where_the_wires_field_meets_the_earths"]),
    _a(12, "Charges are stepped by Boris",
       "A charge's velocity is turned by 2 atan(Omega dt / 2) a step; in a uniform B its orbit "
       "is known in closed form, so its phase and radius errors are proven.",
       ["lorentz.boris_velocity", "lorentz.boris_orbit", "lorentz.boris_angle"],
       [f"{_L}test_a_cyclotron_orbit_lies_within_borises_proven_errors",
        f"{_L}test_in_crossed_fields_an_electron_and_a_proton_drift_together_at_e_over_b"]),
    _a(13, "Magnetic forces between moving charges are no equal and opposite pair",
       "Two moving charges' magnetic forces on each other are neither equal, opposite nor "
       "along the line between them, so mechanical momentum is promised only where no charge "
       "moves in another's magnetic field.",
       ["charged_world"],
       [f"{_M}test_magnetic_forces_between_two_moving_charges_are_no_equal_and_opposite_pair"]),
    _a(14, "Charges are slow",
       "Each charge's speed over c is read, and Newton's mechanics holds for it to a share "
       "1 - 1/gamma of its period, declared beside the integrator's error.",
       ["charged_world.ChargedWorld.betas"],
       [f"{_L}test_each_charges_speed_is_read_against_light"]),
    _a(81, "Like charges repel",
       "Two charges of one sign push apart and two of opposite signs pull together: the force "
       "on each along the line from the other is +k q1 q2 / r^2, so that the energy of a cloud "
       "of one sign is positive and matter of one sign does not clump. A scene's universe may "
       "bend it so that like charges attract (A0.43).",
       ["coulomb.Law"],
       [f"{_C}test_like_charges_push_apart_and_unlike_pull_with_the_same_force",
        f"{_B}test_like_charges_attract_only_in_a_universe_that_bends_a11_81"]),
)  # fmt: skip
