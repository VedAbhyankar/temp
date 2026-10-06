"""Every assumption Tier 11c's engine adds, stated, with where it is enforced and checked,
in Tier 0's form. The assumptions of the tiers before it still hold, A5.1's instantaneous
action now gravitation's alone."""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier11c_fields_that_move"
_GRID = "tests/test_tier11c_fields_that_move.py::"
_DISPERSION = "tests/test_tier11c_dispersion.py::"

ASSUMPTIONS = (
    Assumption(
        "A11.33",
        "Maxwell's equations with the displacement current",
        "The field obeys Faraday's law, curl E = -dB/dt, and Ampere-Maxwell's, curl B = mu0 J "
        "+ mu0 eps0 dE/dt, the second term forced by charge conservation. On the grid a current "
        "enters as the kick (dt / eps0) J; mu0 is CODATA 2018's, its three standard "
        "uncertainties carried as a share of every kick, and eps0 = 1 / (mu0 c^2).",
        [f"{_PKG}.yee.YeeGrid.half_step", f"{_PKG}.yee.YeeGrid.current_kicks",
         f"{_PKG}.grid_rounding.GridRounding.injected"],  # fmt: skip
        [f"{_GRID}test_a_sheet_one_metre_away_feels_nothing_before_light_could_reach_it"],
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
        "the exact value of the float given; a longer step lets some wave grow without bound "
        "and is refused.",
        [f"{_PKG}.yee.YeeGrid.__init__"],
        [f"{_GRID}test_a_step_past_the_courant_limit_is_refused_on_one_two_and_three_axes"],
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
        "an electric loss only lowers; one radius holds every value's accumulated rounding.",
        [f"{_PKG}.grid_rounding.GridRounding.injected", f"{_PKG}.grid_rounding.gamma",
         f"{_PKG}.yee.YeeGrid._absorbing_layer"],  # fmt: skip
        [f"{_GRID}test_the_rounding_radius_holds_every_value_against_exact_arithmetic",
         f"{_GRID}test_the_discrete_energy_is_kept_on_a_plane_and_in_space"],  # fmt: skip
    ),
    Assumption(
        "A11.41",
        "Boundaries: periodic, conducting or absorbing",
        "Each axis wraps, ends on a conducting wall where tangential E is zero, or ends in an "
        "absorbing layer of graded electric loss whose reflection is measured and declared, "
        "never assumed.",
        [f"{_PKG}.yee.YeeGrid.live", f"{_PKG}.yee.YeeGrid._absorbing_layer",
         f"{_PKG}.yee.YeeGrid.__init__"],  # fmt: skip
        [f"{_GRID}test_a_pulse_between_conducting_walls_comes_back_inverted"],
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
)
