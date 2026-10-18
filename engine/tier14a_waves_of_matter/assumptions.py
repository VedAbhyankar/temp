"""Tier 14a's engine assumptions, the ones the waves of matter bring, in Tier 0's form.

A14a.1 to A14a.4 are the spec's A6 relaxed for matter (decision 15 of docs/plans/decisions.md):
space stays continuous, and the grid's numerical error is declared. The Tiers 0 to 13b
assumptions still hold, each within the bound its own module declares.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier14a_waves_of_matter"
_RUNS = "tests/test_tier14a_presets.py::"
_GRID = "tests/test_tier14a_grid.py::"
_EVOLUTION = "tests/test_tier14a_schrodinger.py::"
_TRIGGER = "tests/test_tier11c_classical_atom.py::"
_DIFFRACTION = "tests/test_tier14a_diffraction.py::"
_DISC = "tests/test_tier14a_complex_disc.py::"
_LINEAR = "tests/test_tier14a_linear_algebra.py::"
_OPERATORS = "tests/test_tier14a_operators.py::"
_SOLVE = "tests/test_tier14a_solve.py::"

ASSUMPTIONS = (
    Assumption(
        "A14a.1",
        "A particle is a wave function of norm one on a grid",
        "A particle is a complex wave function psi at the points of a uniform grid, whose "
        "probability density |psi|^2 integrates to one, to the counted rounding budget.",
        [
            f"{_PKG}.observables.require_unit_norm",
            f"{_PKG}.observables.norm_squared",
        ],
        [
            f"{_EVOLUTION}test_a_wave_function_of_norm_two_is_refused",
            f"{_EVOLUTION}test_the_norm_is_kept_to_the_counted_budget_over_two_thousand_steps",
        ],
    ),
    Assumption(
        "A14a.2",
        "The evolution is Schrödinger's, by Crank-Nicolson steps",
        "Each step solves (1 + i dt H / 2 hbar) psi' = (1 - i dt H / 2 hbar) psi by the Thomas "
        "algorithm. The step is unitary in exact arithmetic, so its norm drifts by rounding "
        "alone; a step whose drift exceeds the counted budget (2n + 96) u, an estimate from the "
        "count of operations, is refused.",
        [
            f"{_PKG}.schrodinger",
            f"{_PKG}.schrodinger.solve_shifted",
            f"{_PKG}.errors.norm_budget",
        ],
        [
            f"{_SOLVE}test_the_float_solve_with_its_residual_bound_encloses_the_exact_rational_step",
            f"{_SOLVE}test_the_solve_refuses_a_matrix_that_is_not_i_plus_i_times_a_real_symmetric_one",
            f"{_EVOLUTION}test_the_thomas_solve_matches_gaussian_elimination_on_a_random_system",
            f"{_EVOLUTION}test_explicit_euler_breaks_the_budget_in_its_first_step",
        ],
    ),
    Assumption(
        "A14a.3",
        "The boundary is a wall: psi = 0 one spacing beyond the end points",
        "The wave function is zero at the two walls, one grid spacing beyond the first and the "
        "last point, so the Laplacian at the end points takes psi = 0 there.",
        [
            f"{_PKG}.grid",
        ],
        [
            f"{_GRID}test_a_sine_on_the_grid_is_an_eigenvector_of_the_laplacian_to_second_order",
            f"{_RUNS}test_the_box_levels_agree_with_n_squared_pi_squared_hbar_squared_over_2_m_L_squared",
        ],
    ),
    Assumption(
        "A14a.4",
        "hbar is the exact SI value",
        "Planck's constant is h = 6.62607015 x 10^-34 J s, exact by the SI of 2019, and hbar = h / 2 pi, "
        "exact in the same way; the electron's mass is CODATA 2018's, with three standard uncertainties.",
        [
            f"{_PKG}.constants",
        ],
        [
            f"{_GRID}test_planck_constant_and_hbar_carry_no_range",
        ],
    ),
    Assumption(
        "A14a.5",
        "A beam has de Broglie's wavelength, h over its momentum",
        "A particle of kinetic energy E below c has the wavelength lambda = h / sqrt(2 m E); the "
        "relativistic momentum shortens lambda by at most E / (4 m c^2) of itself.",
        [
            f"{_PKG}.diffraction.momentum",
            f"{_PKG}.diffraction.relativistic_correction",
            f"{_PKG}.diffraction.wavelength",
        ],
        [
            f"{_DIFFRACTION}test_the_de_broglie_wavelength_of_54_ev_electrons_is_1_67_angstrom",
            f"{_DIFFRACTION}test_the_relativistic_correction_stays_below_e_over_four_m_c_squared",
        ],
    ),
    Assumption(
        "A14a.7",
        "A complex quotient's divisor excludes 0",
        "A divisor disc w = (c, r) is refused unless |c|^2 - r^2 > 0, so that every point of w is "
        "nonzero and its reciprocal disc has the centre conj(c)/R and the radius r/R, R = |c|^2 - r^2. "
        "A range of R that holds 0 is refused as undecided (A0.11).",
        [
            f"{_PKG}.complex_disc.reciprocal",
        ],
        [
            f"{_DISC}test_a_divisor_disc_that_holds_zero_or_touches_it_is_refused_naming_a_14a_7",
            f"{_DISC}test_a_divisor_whose_range_straddles_zero_is_undecided_and_refused",
        ],
    ),
    Assumption(
        "A14a.8",
        "A state is a vector of discs, and states of one space are added",
        "A state of the grid is a tuple of complex discs, each component a disc of one dimension; "
        "its inner product, norm and sums hold the exact values of every state the discs enclose. "
        "Two states add only when they have the same number of components.",
        [
            f"{_PKG}.complex_vector._same_length",
        ],
        [
            f"{_LINEAR}test_states_of_different_lengths_or_dimensions_are_not_added",
            f"{_LINEAR}test_the_norm_range_holds_the_norm_of_every_state_the_components_enclose",
        ],
    ),
    Assumption(
        "A14a.9",
        "An operator acts on states of its own size",
        "An operator is a square matrix of discs; it acts on a state of the same number of "
        "components, and two operators multiply only when their sizes agree.",
        [
            f"{_PKG}.operators.apply",
            f"{_PKG}.operators._same_size",
        ],
        [
            f"{_OPERATORS}test_an_operator_applied_to_a_state_of_another_size_is_refused_naming_a_14a_9",
            f"{_OPERATORS}test_random_products_of_enclosed_matrices_hold_the_exact_products_of_their_points",
        ],
    ),
)

TIER = "14a"  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
