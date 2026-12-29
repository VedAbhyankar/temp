"""Tier 14a's engine assumptions, the ones the waves of matter bring, in Tier 0's form.

A14a.1 to A14a.4 are the spec's A6 relaxed for matter (decision 15 of docs/project/plans/decisions.md):
space stays continuous, and the grid's numerical error is declared. The Tiers 0 to 13b
assumptions still hold, each within the bound its own module declares.
"""

from physics.assumptions.tier0 import Assumption

_PKG = "physics.quantum.waves"
_RUNS = "tests/test_tier14a_presets.py::"
_GRID = "tests/test_tier14a_grid.py::"
_EVOLUTION = "tests/test_tier14a_schrodinger.py::"
_TRIGGER = "tests/test_tier11c_classical_atom.py::"
_DIFFRACTION = "tests/test_tier14a_diffraction.py::"
_DISC = "tests/test_tier14a_complex_disc.py::"
_LINEAR = "tests/test_tier14a_linear_algebra.py::"
_OPERATORS = "tests/test_tier14a_operators.py::"
_SOLVE = "tests/test_tier14a_solve.py::"
_SPECTRUM = "tests/test_tier14a_spectrum.py::"
_FFT = "tests/test_tier14a_fft.py::"
_WAVE_SCENE = "tests/test_tier14a_wave_scene.py::"
_PLANE = "tests/test_tier14a_plane.py::"
_LATTICE = "tests/test_tier14a_lattice.py::"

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
            "mathematics.analysis.grid_errors.norm_budget",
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
            "mathematics.geometry.complex_disc.reciprocal",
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
            "mathematics.geometry.complex_vector._same_length",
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
            "mathematics.linalg.operators.apply",
            "mathematics.linalg.operators._same_size",
        ],
        [
            f"{_OPERATORS}test_an_operator_applied_to_a_state_of_another_size_is_refused_naming_a_14a_9",
            f"{_OPERATORS}test_random_products_of_enclosed_matrices_hold_the_exact_products_of_their_points",
        ],
    ),
    Assumption(
        "A14a.10",
        "A spectrum is taken for a Hermitian operator, by exact inertia",
        "The eigenvalues of an operator are enclosed only where its centre is Hermitian, a_ij = "
        "conj(a_ji) exactly; the count of eigenvalues below a shift is the number of negative "
        "pivots of the exact LDL^dagger factorisation, and a pivot that is exactly zero moves the "
        "shift, while a range that holds the sign of no pivot is refused (A0.11).",
        [
            "mathematics.linalg.spectrum._check_hermitian_centre",
            "mathematics.linalg.spectrum._negative_pivots",
        ],
        [
            f"{_SPECTRUM}test_a_non_hermitian_centre_is_refused_naming_a_14a_10",
            f"{_SPECTRUM}test_the_tridiagonal_toeplitz_spectrum_encloses_two_minus_two_cos_k_pi_over_n_plus_one",
        ],
    ),
    Assumption(
        "A14a.11",
        "The evolution's exponent is dimensionless",
        "The exponent -i time a / scale of exp(-i time a / hbar) is refused unless a's dimension "
        "times time's over scale's is dimensionless: a unit of energy with a time over hbar is "
        "dimensionless, a time alone is not.",
        [
            "mathematics.linalg.spectrum._time_factor",
        ],
        [
            f"{_SPECTRUM}test_a_time_whose_exponent_is_not_dimensionless_is_refused_naming_a_14a_11",
            f"{_SPECTRUM}test_evolution_of_sigma_z_encloses_the_closed_form_and_declares_its_error",
        ],
    ),
    Assumption(
        "A14a.12",
        "A transform's length is a power of two",
        "The radix-2 transform of fft and dft_direct takes n values with n a power of two, the butterflies pairing halves of each block; any other length is refused.",
        [
            "mathematics.spectral.fft._check_length",
        ],
        [
            f"{_FFT}test_a_transform_of_a_length_that_is_not_a_power_of_two_is_refused_naming_a_14a_12",
        ],
    ),
)

ASSUMPTIONS = ASSUMPTIONS + (
    Assumption(
        "A14a.13",
        "The Scene's wave function steps on the scene's clock, whole steps only",
        "A wave function in the Scene takes the Crank-Nicolson steps due by the scene's time, each of the step its "
        "wave was given. A step is taken whole: the scene's time between two steps is the lag the reading shows.",
        [
            "simulation.mixins.wave_function.WaveFunction.advance_to",
        ],
        [
            f"{_WAVE_SCENE}test_a_scene_takes_only_the_whole_steps_due_on_its_clock",
            f"{_WAVE_SCENE}test_a_packet_in_the_scene_is_stepped_on_the_clock_and_keeps_its_norm",
        ],
    ),
    Assumption(
        "A14a.14",
        "The momentum view is the grid's discrete transform, held below the Nyquist momentum",
        "The momentum distribution of a wave on a grid of spacing dx is the radix-2 transform of its points: index k is "
        "the momentum 2 pi hbar k' / (n dx), with k' signed and |p| below pi hbar / dx. Its mean and spread are binary64 "
        "numbers, a labelled estimate: the float transform's error bound (fft_error_bound) is not yet carried on the reading.",
        [
            "simulation.mixins.wave_function.momentum_view",
        ],
        [
            f"{_WAVE_SCENE}test_the_packet_reads_its_mean_momentum_through_the_fft_and_its_mean_place_at_the_centre",
        ],
    ),
    Assumption(
        "A14a.15",
        "A named potential is sampled at the grid's points, and its edges are refused unless they are in order",
        "The Scene offers five named potentials: free, box, step, barrier and harmonic, each with its named parameters. "
        "Each is sampled at the points, so an edge moves by at most half a spacing, carried as the model error of the "
        "potential. A box or barrier whose low edge lies above its high edge is refused.",
        [
            "simulation.mixins.wave_function.potential_values",
            "simulation.mixins.wave_function.sampling_error",
        ],
        [
            f"{_WAVE_SCENE}test_a_named_potential_is_refused_unless_its_parameters_are_its_own_and_in_order",
        ],
    ),
    Assumption(
        "A14a.16",
        "The grid's equation is the discrete one: its dispersion, its barrier and its packet, each computed on the grid",
        "A plane wave on the grid has the energy (hbar^2 / m h^2)(1 - cos kh), not hbar^2 k^2 / 2m: the relative gap is "
        "(kh)^2 / 12 to leading order, the criterion being kh. The barrier's transmission for this equation is found "
        "exactly by the recursion of its sites, and the packet's average over the momenta is the discrete closed form "
        "that a run on the grid must match to its time step's error.",
        [
            "physics.quantum.waves.lattice.lattice_transmission",
            "physics.quantum.waves.lattice._lattice_sites",
            "physics.quantum.waves.lattice.lattice_packet_width",
        ],
        [
            f"{_LATTICE}test_the_lattice_energy_departs_from_the_continuum_by_kh_squared_over_twelve",
            f"{_LATTICE}test_an_empty_lattice_transmits_every_wave_and_the_recursion_is_exact_there",
            f"{_LATTICE}test_a_thin_lattice_barrier_tends_to_the_continuum_barrier",
            f"{_LATTICE}test_the_packet_width_from_the_lattice_dispersion_reduces_to_the_closed_form_as_the_spacing_goes_to_zero",
            f"{_LATTICE}test_at_the_grid_spacing_the_lattice_width_departs_from_the_closed_form_by_a_small_measured_amount",
            f"{_LATTICE}test_the_packet_average_over_the_lattice_is_a_transmission_between_zero_and_one",
        ],
    ),
    Assumption(
        "A14a.17",
        "A plane grid has one spacing on both axes, derived from the packet, and psi = 0 on the table's frame",
        "A wave plane holds a particle on a table of two sides. Its spacing is the least of a wavelength over the "
        "points a wavelength (6 at least, 10 where not given) and a quarter of the packet's width, so the grid's "
        "dispersion departs from the continuum's by (k h)^2 / 12 at most; each side holds a whole number of spacings, "
        "and psi = 0 one spacing beyond the last points, on the frame.",
        [
            f"{_PKG}.plane.PlaneGrid.__init__",
            "simulation.mixins.wave_plane.WavePlane._grid",
            "simulation.mixins.wave_plane.WavePlaneMixin.add_wave_plane",
        ],
        [
            f"{_PLANE}test_a_plane_grid_is_refused_below_six_points_a_wavelength_and_derives_its_spacing",
        ],
    ),
    Assumption(
        "A14a.18",
        "The split Crank-Nicolson step keeps the norm to rounding and <H> within 2 % of <T>",
        "The plane step alternates Crank-Nicolson factors along x and along y, each unitary, so the norm is kept to the "
        "counted rounding budget. The factors do not commute where V varies along both axes, so <H> is kept to "
        "O(dt^2) only: a reading whose <H> has moved by more than 2 % of the starting <T> is refused. The default "
        "step is 0.1 hbar / E.",
        [
            f"{_PKG}.plane.Stepper.__init__",
            "simulation.mixins.wave_plane.WavePlane.reading",
            "simulation.mixins.wave_plane.WavePlaneMixin.add_wave_plane",
        ],
        [
            f"{_PLANE}test_the_split_step_keeps_the_norm_and_spreads_a_free_packet_as_the_closed_form",
            f"{_PLANE}test_the_run_does_not_depend_on_how_often_it_is_read",
        ],
    ),
    Assumption(
        "A14a.19",
        "The rectangular barrier's closed form is for an energy between zero and the barrier's height",
        "The transmission of a plane wave through a rectangular barrier, [1 + V0^2 sinh^2(kappa d) / (4 E (V0 - E))]^-1, "
        "is used for 0 < E < V0 only, and for a packet it is a labelled estimate at the packet's mean energy.",
        [
            f"{_PKG}.plane.barrier_transmission",
        ],
        [
            f"{_PLANE}test_the_barrier_closed_form_is_refused_above_the_barrier_and_falls_with_thickness",
        ],
    ),
    Assumption(
        "A14a.20",
        "A world's own hbar is chosen before a run",
        "A what-if world may bend Planck's reduced constant (A14a.4 holds otherwise). The value is above zero and set "
        "before any wave plane has started; the wave planes, the packets' wavelengths and the tree's classical-limit "
        "parameter read it.",
        [
            "simulation.mixins.wave_plane.WavePlaneMixin.set_hbar",
        ],
        [
            f"{_PLANE}test_hbar_is_bent_before_a_run_and_refused_once_a_plane_has_started",
        ],
    ),
    Assumption(
        "A14a.21",
        "A program that names a share hands a packet below it to Newton by its means",
        "The grid steps the wave at every hbar unless the program names a share: the opt-in hand-off. A wave plane reads "
        "the tree's classical-limit parameter hbar t / (m L^2) for its horizon t and extent L, and reports it. With a "
        "share named, at or above it the grid steps the wave; below it the ball takes the "
        "packet's <r> and <p> (Ehrenfest), the spread is dropped with the parameter as the coupling's model error, and "
        "Newton moves the ball, turned back at each wall taller than its kinetic energy.",
        [
            "simulation.mixins.wave_plane.WavePlane.add_wall",
            f"{_PKG}.plane.newton_flight",
        ],
        [
            f"{_PLANE}test_below_a_named_share_the_packet_is_handed_to_newton_by_its_means_and_bounces",
        ],
    ),
)

TIER = "14a"  # the tier that first makes these assumptions (item 111: discovered by simulation/epistemic/registry.py)
LAYER = "engine"
