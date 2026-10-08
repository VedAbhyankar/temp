"""Every assumption Tier 11c's engine adds, stated, with where it is enforced and checked,
in Tier 0's form. The assumptions of the tiers before it still hold, A5.1's instantaneous
action now gravitation's alone."""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier11c_fields_that_move"
_GRID = "tests/test_tier11c_fields_that_move.py::"
_RETARDED = "tests/test_tier11c_retarded.py::"
_DISPERSION = "tests/test_tier11c_dispersion.py::"
_POYNTING = "tests/test_tier11c_poynting.py::"
_LAYER = "tests/test_tier11c_layer.py::"

ASSUMPTIONS = (
    Assumption(
        "A11.33",
        "Maxwell's equations with the displacement current",
        "The field obeys Faraday's law, curl E = -dB/dt, and Ampere-Maxwell's, curl B = mu0 J "
        "+ mu0 eps0 dE/dt, the second term forced by charge conservation. On the grid a current "
        "enters as the kick (dt / eps0) J; mu0 is CODATA 2018's, its three standard "
        "uncertainties carried as a share of every kick, and eps0 = 1 / (mu0 c^2). A scene may "
        "bend it (A0.43): the displacement current removed, so that nothing travels and only "
        "the instantaneous formulation holds, Faraday's law switched off, or both.",
        [f"{_PKG}.yee.YeeGrid.half_step", f"{_PKG}.yee.YeeGrid.current_kicks",
         f"{_PKG}.grid_rounding.GridRounding.injected",
         "simulation.fields_that_move.FieldSpace.set_laws",
         "simulation.fields_that_move.FieldSpace.set_formulation",
         "simulation.fields_that_move._maxwell_changed"],  # fmt: skip
        [f"{_GRID}test_a_sheet_one_metre_away_feels_nothing_before_light_could_reach_it",
         "tests/test_tier11c_bends.py::test_without_the_displacement_current_the_watcher_feels_"
         "the_start_at_once"],  # fmt: skip
    ),
    Assumption(
        "A11.34",
        "Electromagnetic influence travels at c",
        "A change of a charge or a current is felt elsewhere only when light could have carried "
        "it there: the retarded field reads the source where it was a light-time ago, and the "
        "grid moves a change one cell in no less than ds / c. A5.1's instantaneous action is "
        "relaxed for electromagnetism and kept for gravitation, where its size is read as a "
        "crossing ratio (A11.52).",
        ["engine.tier11c_fields_that_move.retarded._g",
         "engine.tier11c_fields_that_move.yee.YeeGrid.__init__"],  # fmt: skip
        [f"{_GRID}test_a_sheet_one_metre_away_feels_nothing_before_light_could_reach_it",
         f"{_RETARDED}test_a_charge_one_metre_away_feels_nothing_before_light_could_reach_it"],  # fmt: skip
    ),
    Assumption(
        "A11.35",
        "E and B on staggered places and times",
        "On the Yee grid E sits on the edges of each cell and B on its faces, B half a step "
        "apart from E in time; they are stepped by alternating half-steps, Faraday's moving c B "
        "by S times the curl of E and Ampere-Maxwell's moving E by S times the curl of c B. A "
        "half-step of the law just taken is refused.",
        [f"{_PKG}.yee.YeeGrid.half_step", f"{_PKG}.yee.YeeGrid.time"],
        [f"{_GRID}test_the_two_laws_alternate_half_a_step_apart"],
    ),
    Assumption(
        "A11.36",
        "The Courant condition",
        "The Courant number S = c dt / ds is surely at most 1 / sqrt(d) on d axes, judged on "
        "the exact value of the float given, or on the whole range of a quantity given; a "
        "longer step lets some wave grow without bound and is refused, and so is a range that "
        "straddles the limit. Every float at or below the limit is accepted, the largest "
        "included, and the grid's rounding bound is worked out from the exact 1 - S^2 d.",
        [f"{_PKG}.yee.checked_courant", f"{_PKG}.yee.YeeGrid.__init__",
         f"{_PKG}.yee.courant_limit", f"{_PKG}.grid_rounding.courant_bounds"],  # fmt: skip
        [f"{_GRID}test_a_step_past_the_courant_limit_is_refused_on_one_two_and_three_axes",
         f"{_GRID}test_courant_limit_returns_the_float_the_grid_accepts_at_its_edge",
         f"{_GRID}test_the_largest_float_under_the_courant_limit_is_accepted_on_a_plane_and_in_"
         "space",
         f"{_GRID}test_one_ulp_past_the_courant_limit_is_refused_on_a_plane_and_in_space",
         f"{_GRID}test_a_courant_number_with_a_range_is_accepted_only_when_wholly_under_the_"
         "limit"],  # fmt: skip
    ),
    Assumption(
        "A11.37",
        "A line at S = 1 is exact on its nodes",
        "On a line at S = 1 in vacuum the scheme is the discrete d'Alembert solution: a sheet "
        "of current between two nodes gives each node -K(t - r/c) / (2 eps0 c) to rounding, "
        "and an error made once spreads to values no larger than itself.",
        [f"{_PKG}.grid_rounding.GridRounding.radius"],
        [f"{_GRID}test_a_sheet_one_metre_away_feels_nothing_before_light_could_reach_it"],
    ),
    Assumption(
        "A11.38",
        "What the dispersion relation proves",
        "Each plane wave's phase error is exact, from sin(omega dt / 2) = S sigma. A proven "
        "bound on a field's error is claimed only for a Gaussian released from rest on a "
        "periodic grid in vacuum, its painted floats taken within 8 units of the last place "
        "of the Gaussian; every other run's truncation is estimated by refinement, half the "
        "cell and half the step, the gap times 4/3, the observed order checked.",
        [f"{_PKG}.dispersion.asin", f"{_PKG}.dispersion.exp_negative_upper",
         f"{_PKG}.dispersion.pulse_error_bound", f"{_PKG}.refinement.estimate",
         f"{_PKG}.yee.YeeGrid.start_at_rest"],  # fmt: skip
        [f"{_DISPERSION}test_a_gaussian_pulse_stays_within_its_proven_bound_on_a_line_and_a_plane",
         f"{_DISPERSION}test_the_phase_error_of_each_plane_wave_matches_the_table",
         f"{_DISPERSION}test_a_pulse_from_a_source_converges_at_second_order"],  # fmt: skip
    ),
    Assumption(
        "A11.39",
        "The grid's rounding, bounded through its energy",
        "The grid holds floats. Each half-step's rounding is bounded from the largest value "
        "it reads, and carried without growth beyond kappa = sqrt((1 + S sqrt d)/(1 - S sqrt "
        "d)) by the discrete energy, which the scheme keeps in vacuum and between walls and "
        "an absorbing layer's electric and magnetic losses only lower; one radius holds every "
        "value's accumulated rounding.",
        [f"{_PKG}.grid_rounding.GridRounding.injected", f"{_PKG}.grid_rounding.gamma",
         f"{_PKG}.yee.YeeGrid._absorbing_layer"],  # fmt: skip
        [f"{_GRID}test_the_rounding_radius_holds_every_value_against_exact_arithmetic",
         f"{_GRID}test_the_discrete_energy_is_kept_on_a_plane_and_in_space",
         f"{_LAYER}test_the_matched_layer_never_raises_the_discrete_energy"],  # fmt: skip
    ),
    Assumption(
        "A11.41",
        "Boundaries: periodic, conducting or absorbing",
        "Each axis wraps, ends on a conducting wall where tangential E is zero, or ends in an "
        "absorbing layer whose reflection is measured and declared. The layer damps E and c B "
        "alike, graded as (depth / layer)^3, a magnetic loss matched to the electric one so "
        "that its impedance is free space's. Measured by sending a Gaussian pulse at it and "
        "counting the energy that flows back into the interior: the default layer (12 cells, "
        "loss 0.5, S = 0.5) returns 2.213e-10 of a 4-cell pulse's energy on a line; on a "
        "plane, E across it, estimates, 0.3385% of a 3-cell pulse's (0.30% to 0.34% as the "
        "interior grows from 24 to 72 cells) and 0.7640% of an 8-cell pulse's; each to within "
        "1e-8 of the share from rounding. A layer returning more than 1% is shown failing. The "
        "electric loss alone, the layer before, returned 35.32% on a line and 32.90% on a "
        "plane.",
        [f"{_PKG}.yee.YeeGrid.live", f"{_PKG}.yee.YeeGrid._absorbing_layer",
         f"{_PKG}.yee.YeeGrid.__init__", f"{_PKG}.layer_reflection.within_target",
         f"{_PKG}.layer_reflection.measure_reflection",
         "simulation.fields_that_move.FieldSpace.layer_reading"],  # fmt: skip
        [f"{_GRID}test_a_pulse_between_conducting_walls_comes_back_inverted",
         f"{_LAYER}test_an_electric_loss_alone_returns_a_third_of_a_short_pulse",
         f"{_LAYER}test_the_matched_layer_returns_almost_nothing_on_a_line",
         f"{_LAYER}test_on_a_plane_the_matched_layer_returns_below_one_percent",
         f"{_LAYER}test_the_scene_reads_its_layers_reflection_with_a_pulse_of_its_own_width"],  # fmt: skip
    ),
    Assumption(
        "A11.42",
        "A flat grid holds one polarization",
        "A line or a plane holds fields constant across it: its charges and currents are "
        "sheets or lines. In the plane, E in the plane goes with B across it, or E across it "
        "with B in it; in space every component is held.",
        [f"{_PKG}.yee.YeeGrid.__init__", f"{_PKG}.yee.YeeGrid.paint_swirl"],
        [f"{_GRID}test_a_painted_swirl_keeps_gauss_law_on_a_plane_and_in_space"],
    ),
    Assumption(
        "A11.43",
        "A retarded field from the charge's own past",
        "The field of a point charge at x and t is Lienard and Wiechert's, from the charge's "
        "place, velocity and acceleration at the retarded time t_r, the root of c (t - t_r) = "
        "|x - r(t_r)|. Below c the root is unique; it is bracketed by bisection and each end's "
        "sign proven with ranges. A charge whose speed may reach c is refused. The charge is a "
        "point: its field is undefined at its own place, where R = 0, and a reading there, or "
        "where the range of R^2 reaches 0, is refused; charges at one place superpose, their "
        "field elsewhere that of their sum, and the force between them is refused.",
        [f"{_PKG}.retarded.retarded_time", f"{_PKG}.retarded.Path.check",
         f"{_PKG}.retarded.lienard_wiechert", f"{_PKG}.retarded._apart",
         f"{_PKG}.retarded.heaviside_field",
         "simulation.fields_that_move.FieldSpace._field_from",
         "simulation.fields_that_move.FieldSpace.forces"],  # fmt: skip
        [f"{_RETARDED}test_the_retarded_time_is_proven_and_unique_below_light",
         f"{_RETARDED}test_a_charge_one_metre_away_feels_nothing_before_light_could_reach_it",
         f"{_RETARDED}test_two_charges_at_one_place_give_the_field_of_their_sum",
         f"{_RETARDED}test_a_field_asked_at_a_charges_own_place_is_refused"],  # fmt: skip
    ),
    Assumption(
        "A11.44",
        "The field holds energy and momentum",
        "The field holds the energy density u = (eps0 / 2)(E^2 + c^2 B^2), carried at the rate "
        "S = E x B / mu0, and the momentum density g = eps0 E x B = S / c^2. Poynting's theorem, "
        "dU/dt = -integral of J . E less the flux out, is kept on the grid as an account of the "
        "staggered energy, exact in exact arithmetic and held within a proven bound from the "
        "grid's rounding; an absorbing edge's losses only drink energy, the layer counting "
        "what it drank, alpha (F' + F)^2 a place and a half-step, so that the account closes "
        "on both sides; with Faraday's law or the "
        "displacement current switched off the theorem is not claimed.",
        [f"{_PKG}.field_momentum.EnergyAccount.__init__", f"{_PKG}.yee.Absorbed",
         f"{_PKG}.field_momentum.EnergyAccount.step",
         f"{_PKG}.field_momentum.EnergyAccount.reading"],  # fmt: skip
        [f"{_POYNTING}test_an_antenna_between_walls_gives_the_field_exactly_the_work_its_driver_does",
         f"{_POYNTING}test_an_absorbing_edge_drinks_what_the_antenna_radiates",
         f"{_POYNTING}test_a_current_left_out_of_the_account_breaks_it",
         f"{_LAYER}test_poyntings_account_closes_with_the_energy_the_layer_counts_it_drank"],  # fmt: skip
    ),
    Assumption(
        "A11.46",
        "No radiation reaction",
        "A charge's own field does not act on it: the energy it radiates is shown as radiated "
        "and not taken from its motion. The share it would lose per radian of a motion at "
        "angular frequency omega is tau0 omega, tau0 = q^2 / (6 pi eps0 m c^3), 6.2664e-24 s "
        "for an electron.",
        [
            f"{_PKG}.radiation.radiation_reaction_fraction",
            f"{_PKG}.radiation.radiation_reaction_time",
        ],
        [f"{_RETARDED}test_an_electrons_radiation_reaction_time_is_six_yoctoseconds"],
    ),
    Assumption(
        "A11.48",
        "The instantaneous field is a limit",
        "Coulomb's field from a charge's present place is the retarded field's limit as c grows "
        "without bound. For a charge in uniform motion it errs by at most beta^2 / (1 - beta^2) "
        "of the field, Heaviside's field lying between 1 - beta^2 and gamma times Coulomb's; "
        "with acceleration the error is estimated. Any source in uniform motion carries its "
        "rest fields by Lorentz's transformation, and a source not slower than light is refused; "
        "a point magnet's B so carried lies within (gamma - 1)(1 + 6 gamma) of the present "
        "dipole's (11a's A11.8).",
        [
            f"{_PKG}.retarded.coulomb_field",
            f"{_PKG}.retarded.heaviside_field",
            f"{_PKG}.retarded.boosted_floats",
            f"{_PKG}.retarded.moving_dipole_floats",
        ],
        [
            f"{_RETARDED}test_heavisides_field_points_to_where_the_charge_is_now",
            f"{_RETARDED}test_a_rest_field_carried_by_lorentzs_transformation_is_the_retarded_field",
        ],
    ),
    Assumption(
        "A11.88",
        "A closed box keeps the carriers' energy plus the field's",
        "Charge carriers on one node of a grid between conducting walls move along their own "
        "sheet (or line), so their charge stays put, under the field at that node, their own "
        "field included: a sheet's own field is finite, and it is the sheet's radiation "
        "reaction, which A11.46 leaves out for point charges. Their motion is Newton's, mu dv/dt "
        "= q E, solved with Ampere-Maxwell's half-step at the step's midpoint, so the carriers' "
        "energy mu v^2 / 2 and the field's grid energy, computed apart, have a sum kept exactly "
        "in exact arithmetic and within a proven bound from rounding. The box needs conducting "
        "walls on every axis, a node holding E along the carriers' motion, and a positive mass.",
        [f"{_PKG}.cavity.ChargedSheetInCavity.__init__",
         f"{_PKG}.cavity.ChargedSheetInCavity.step",
         f"{_PKG}.cavity.ChargedSheetInCavity.reading"],  # fmt: skip
        ["tests/test_tier3_energy.py::"
         "test_electrons_and_their_field_in_a_closed_box_keep_their_summed_energy",
         "tests/test_tier3_energy.py::"
         "test_a_push_that_reads_e_and_v_at_different_times_breaks_the_boxs_sum",
         f"{_POYNTING}test_a_line_of_electrons_in_a_closed_square_keeps_its_summed_energy",
         f"{_POYNTING}test_a_box_needs_walls_carriers_moving_along_their_sheet_and_a_live_node",
         f"{_POYNTING}test_the_boxs_exact_ratios_agree_with_pythons_fractions"],  # fmt: skip
    ),
)
