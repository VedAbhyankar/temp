"""Tier 14b's engine assumptions, the ones the atom brings, in Tier 0's form.

A14b.1 is the non-relativistic electron, A14b.2 the point, infinitely heavy proton of the radial
solve (the reduced mass applied after it), A14b.3 the absence of spin and fine structure (Tier
16), A14b.4 the truncation of the bound state at the outer boundary. Each is enforced on the line
of its check, which cites its id.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier14b_atom"
_ATOM = "tests/test_tier14b_atom.py::"
_BALMER = "tests/test_tier14b_balmer.py::"
_ASSUMPTIONS = "tests/test_tier14b_assumptions.py::"
_LEVELS = "tests/test_tier14b_l_levels.py::"
_SERIES = "tests/test_tier14b_series.py::"
_ORB = "tests/test_tier14b_orbitals.py::"
_HELIUM = "tests/test_tier14b_helium.py::"

ASSUMPTIONS = (
    Assumption(
        "A14b.1",
        "The electron is non-relativistic",
        "The radial equation is Schrodinger's: the kinetic energy is p^2 / 2m, the electron's speed "
        "v / c = alpha / n stays below 1 per cent. The relativistic correction to a level is of "
        "order (v / c)^2 of it (5 alpha^2 / 16 of the n = 2, j = 1/2 level, 0.456 cm^-1), far "
        "above the run's numerical error; it is part of the fine structure that A14b.3 bounds.",
        [
            f"{_PKG}.radial.require_non_relativistic",
        ],
        [
            f"{_ASSUMPTIONS}test_a_level_faster_than_one_per_cent_of_light_is_refused",
            f"{_ATOM}test_level_one_is_minus_half_a_hartree",
        ],
    ),
    Assumption(
        "A14b.2",
        "The proton is a point at the origin, infinitely heavy in the radial solve",
        "The radial equation holds the nucleus at the origin with no size and no recoil. The "
        "finite mass enters after the solve, as the reduced mass mu / m_e = 1 / (1 + m_e / m_p) "
        "scaling every level and every wavenumber.",
        [
            f"{_PKG}.balmer.vacuum_wavenumber",
        ],
        [
            f"{_ASSUMPTIONS}test_the_reduced_mass_scales_the_rydberg_and_is_needed_to_meet_nist",
            f"{_BALMER}test_the_balmer_lines_match_nist_within_the_fine_structure",
        ],
    ),
    Assumption(
        "A14b.3",
        "No spin and no fine structure: the Schrodinger levels are the whole of the lines",
        "The levels carry no spin-orbit or relativistic splitting, which is of order alpha^2 "
        "times the level; the Balmer residuals against NIST are read as that splitting, and "
        "must lie within the bound the fine structure allows. Spin and the Dirac levels belong "
        "to Tier 16.",
        [
            f"{_PKG}.balmer.within_fine_structure",
        ],
        [
            f"{_BALMER}test_the_balmer_lines_match_nist_within_the_fine_structure",
        ],
    ),
    Assumption(
        "A14b.4",
        "The bound state is truncated at the outer boundary, whose tail is negligible",
        "The grid stops at r_max = max(60, 10 n^2) bohr, and the bound state is taken to vanish "
        "there. The probability density beyond falls as exp(-2 kappa r), kappa = sqrt(-2 eps); "
        "its value at r_max, exp(-2 kappa r_max), is refused above 1e-9.",
        [
            f"{_PKG}.radial.check_boundary",
        ],
        [
            f"{_ASSUMPTIONS}test_a_boundary_too_near_for_its_level_is_refused",
            f"{_ATOM}test_the_ground_state_keeps_a_finite_radius",
        ],
    ),
    Assumption(
        "A14b.5",
        "The radial equation for any l: Frobenius start, Numerov step, and the level by node counting",
        "Re-opening of Tier 14b (2026-10-19, for l > 0): u'' = [l(l+1)/r^2 - 2/r - 2 eps] u, u(0) = 0, from the Frobenius "
        "series at r = h and 2h (c1 = -1/(l+1), c2 = (-2 c1 - 2 eps)/(4 l + 6)), stepped by Numerov's method. The level "
        "with n - l - 1 nodes is where the node count rises by one (Sturm), bisected to 1e-12 hartree; its labelled error "
        "is the larger of the step difference h against h/2 and the wall's exp(-kappa r_max). The box is 25 n bohr. The "
        "l = 0 solver of radial.py is unchanged.",
        [
            f"{_PKG}.radial_l.eigenvalue",
            f"{_PKG}.radial_l.outward",
            f"{_PKG}.radial_l.nodes",
            f"{_PKG}.radial_l._check_level",
        ],
        [
            f"{_LEVELS}test_the_run_gives_the_coulomb_level_for_every_l_below_n",
        ],
    ),
    Assumption(
        "A14b.6",
        "The dipole transitions are allowed only for Delta l = +-1",
        "A transition between (n, l) and (n', l') is allowed when |l - l'| = 1 (the dipole operator's one unit of angular "
        "momentum; Bethe and Salpeter 1957, the dipole selection rules of hydrogen). The spin enters no pair: the fine-structure components of Tier 16 "
        "split the allowed pairs and add none.",
        [f"{_PKG}.selection.allowed_pairs", f"{_PKG}.selection.forbidden_pairs"],
        [
            f"{_LEVELS}test_the_3_to_2_lines_are_the_delta_l_plus_or_minus_one_transitions_only",
            f"{_LEVELS}test_the_selection_rule_keeps_three_of_the_six_pairs_for_the_alpha_line",
        ],
    ),
    Assumption(
        "A14b.7",
        "The Schrodinger line's model error is the first omitted term, Dirac's alpha^2 shift, a labelled estimate",
        "The Schrodinger line of a shell pair is one wavenumber R_M (1/n_l^2 - 1/n_u^2). Its first omitted term in "
        "alpha^2 is the Dirac shift of Tier 16, sized here from Dirac's energy formula only to state the model error: "
        "for the Lyman-alpha centre it is 1.247 cm^-1 (0.00184 nm); for each H-alpha component it is the difference of "
        "its Dirac position (its n = 3 and n = 2 levels) from the Schrodinger line, 0.001 to 0.017 nm. It is a labelled "
        "estimate and no measurement; no comparison is made with Tier 16's own levels. The tier does not import Tier 16.",
        [
            f"{_PKG}.series.dirac_level_shift",
            f"{_PKG}.series.lyman_alpha_centre_shift_cm",
            f"{_PKG}.series.centre_model_error_cm",
            f"{_PKG}.series.dirac_component_model_error_nm",
        ],
        [
            f"{_SERIES}test_with_the_first_omitted_term_the_lyman_alpha_comparison_agrees",
            f"{_SERIES}test_the_first_omitted_term_is_the_dirac_shift_of_the_centre_by_its_formula",
            "tests/test_tier14b_series_presets.py::test_bare_the_halpha_components_disagree_and_with_the_first_omitted_term_they_agree",
        ],
    ),
    Assumption(
        "A14b.8",
        "The spherical harmonics: Condon-Shortley phase, polar angle in [0, pi], integer |m| <= l",
        "Y_lm = N_lm P_l^m(cos theta) e^{i m phi} with the Condon-Shortley phase (-1)^m, the associated Legendre functions "
        "by their recurrence in x = cos theta, where sin theta >= 0 on [0, pi] so (1 - x^2)^(m/2) = sin^m theta. The "
        "normalisation makes int |Y|^2 dOmega = 1, and the addition theorem bounds |Y_lm| by sqrt((2l+1)/4pi). The ladder "
        "operators act on the m index with hbar = 1; the real orbitals are the combinations of +m and -m with the phase "
        "removed. Refused: non-integer or |m| > l indices, and polar angles outside [0, pi].",
        [
            f"{_PKG}.angular.spherical_harmonic",
            f"{_PKG}.angular.ladder",
            f"{_PKG}.angular.real_harmonic",
        ],
        [
            f"{_ORB}test_the_harmonics_match_their_closed_forms",
            f"{_ORB}test_the_ladder_operators_satisfy_their_identities_with_hbar_one",
            f"{_ORB}test_a_polar_angle_outside_zero_to_pi_is_refused",
            f"{_ORB}test_the_real_orbitals_match_their_closed_forms",
            f"{_ORB}test_the_2p_z_harmonic_holds_zero_on_the_plane_by_its_enclosure",
        ],
    ),
    Assumption(
        "A14b.9",
        "The sphere's integrals are quadratures: Gauss-Legendre in cos theta, uniform steps in phi",
        "The orthonormality of the harmonics is an integral over the sphere, replaced by a product rule: Gauss-Legendre "
        "with n_theta nodes in x = cos theta (exact for polynomials of degree 2 n_theta - 1), and n_phi equal steps in phi "
        "(exact for trigonometric polynomials of degree below n_phi). Criterion: for l <= 3 the integrand's x-degree is at "
        "most 6 and its phi-frequency at most 6, so n_theta = 4 and n_phi = 8 are exact in exact arithmetic. The rule's "
        "float error is carried as a bound (sphere_gram); its measured worst distance from delta_ab is the reported figure.",
        [
            f"{_PKG}.angular.gauss_legendre",
            f"{_PKG}.angular.sphere_quadrature",
            f"{_PKG}.angular.sphere_gram",
        ],
        [
            f"{_ORB}test_gauss_legendre_is_exact_to_degree_2n_minus_1",
            f"{_ORB}test_the_harmonics_are_orthonormal_for_l_up_to_3_by_quadrature_with_its_error_stated",
            f"{_ORB}test_the_addition_theorem_holds_by_the_enclosures_for_l_up_to_3",
        ],
    ),
    Assumption(
        "A14b.10",
        "The radial grid: linear interpolation, Simpson's rule for the norm, the origin's power law",
        "The eigenfunction is the outward and inward Numerov solutions matched at 2 n^2 bohr, normalised by Simpson's rule "
        "on the grid (its error estimated by the difference from the trapezoid sum); R(r) between grid points is the linear "
        "interpolant of u / r, and below the first point R(r) = R(h) (r/h)^l, the leading power of the series. The "
        "estimate of the grid's integral is labelled; its size for 2p is 1.1e-14 and <r> is 5 a0 to 8e-12 bohr.",
        [
            f"{_PKG}.orbital.eigenfunction",
            f"{_PKG}.orbital.Orbital.radial",
            f"{_PKG}.orbital.Orbital.mean_radius",
        ],
        [
            f"{_ORB}test_the_radial_function_is_normalised_and_the_2p_mean_radius_is_5_a0_within_its_richardson_estimate",
            f"{_ORB}test_the_full_2p_psi_is_normalised_by_the_product_rule_within_the_rounding_bound",
            f"{_ORB}test_the_2p_mean_radius_from_the_full_psi_agrees_with_5_a0_within_the_richardson_estimate",
        ],
    ),
    Assumption(
        "A14b.11",
        "The orbital integrals are quadratures: the sphere's product rule, Simpson's rule on the grid, a Richardson estimate",
        "The norm and <r> of psi are sums: the sphere's product rule (A14b.9), exact in exact arithmetic for l <= 3, and "
        "Simpson's rule on the grid. Simpson's error is h^4 in the asymptotic range, so the error of the coarse value at h is "
        "estimated by 16/15 of its difference from the value at h/2 (simpson_error); the rounding of the sums is bounded by "
        "gamma_n = n u / (1 - n u), u = 2^-53 (Higham's bound). Criterion: at least 100 grid points per bohr (h = 0.005 bohr "
        "gives 200), and the checks against the exact values agree within the estimate. Measured: the 1s mean radius is "
        "8.355e-9 a0 from 3/2 a0 at h, against the estimate 8.354e-9 a0; the 2p mean radius's estimate is 2.9e-11 a0.",
        [
            f"{_PKG}.orbital.simpson_error",
            f"{_PKG}.orbital.product_quadrature",
        ],
        [
            f"{_ORB}test_the_richardson_estimate_bounds_the_1s_error_at_the_working_step",
            f"{_ORB}test_the_full_2p_psi_is_normalised_by_the_product_rule_within_the_rounding_bound",
            f"{_ORB}test_the_2p_mean_radius_from_the_full_psi_agrees_with_5_a0_within_the_richardson_estimate",
        ],
    ),
    Assumption(
        "A14b.12",
        "H2+ by two 1s orbitals of exponent 1: the LCAO's integrals in closed form, its minimum by golden section",
        "The trial state is the gerade combination of the two 1s orbitals of exponent 1, with the closed forms S = e^-R(1 + R "
        "+ R^2/3), J = 1/R - e^-2R(1 + 1/R), K = (1 + R)e^-R (derived in elliptic coordinates in h2plus.py, checked by quadrature), "
        "and E(R) = (H_aa + H_ab)/(1 + S) + 1/R. The minimum is by golden-section search with width 1e-9 bohr. Its model error "
        "is the gap to the calculated exact values of Wind (1965), as quoted by the course notes of web.ua.es: the separation "
        "2.4928 a0 against 1.9975 a0 (+24.8 per cent), and the dissociation energy 0.06483 hartree = 1.764 eV against 0.1021 "
        "hartree = 2.778 eV (-36.5 per cent). The gap is the single-exponent basis's error; a variable exponent is the first "
        "omitted freedom and its size is not computed here.",
        [
            f"{_PKG}.h2plus.overlap",
            f"{_PKG}.h2plus.coulomb",
            f"{_PKG}.h2plus.exchange",
            f"{_PKG}.h2plus.minimum",
        ],
        [
            "tests/test_tier14b_h2plus.py::test_the_overlap_is_the_elliptic_integral_within_its_richardson_estimate",
            "tests/test_tier14b_h2plus.py::test_the_trigger_two_protons_bind_an_electron_below_the_atoms_minus_one_half",
            "tests/test_tier14b_h2plus.py::test_the_lcao_minimum_is_a_minimum_and_the_variational_bound_holds",
            "tests/test_tier14b_h2plus.py::test_the_lcao_figures_are_the_engine_s_and_the_gaps_to_the_calculated_values_are_the_model_error",
        ],
    ),
    Assumption(
        "A14b.13",
        "Helium's trial state is the product of two 1s orbitals of one exponent, with a point nucleus; the omitted correlation is the model error",
        "The energy E(zeta) = zeta^2 - 2 Z zeta + (5/8) zeta is the expectation of the non-relativistic Hamiltonian in the product "
        "of two hydrogenic 1s orbitals of exponent zeta, with the nucleus of charge Z fixed at the origin. The product carries no "
        "correlation between the electrons beyond the common exponent, so the energy lies above the exact ground state by the "
        "correlation energy and by the variational gap of the single exponent: the model error, which the notes carry beside the "
        "number. The minimum is at zeta = Z - 5/16 = 27/16 and E = -(27/16)^2 = -2.8477 hartree (about -77.49 eV), against "
        "-2.75 hartree at zeta = Z; the measured total binding energy is not yet recorded (NIST ASD unread, 2026-10-20).",
        [
            f"{_PKG}.helium.energy",
            f"{_PKG}.helium.energy_minimum",
        ],
        [
            f"{_HELIUM}test_the_three_terms_are_the_kinetic_nuclear_and_repulsion_energies",
            f"{_HELIUM}test_the_minimum_is_at_zeta_equal_z_minus_five_sixteenths",
            f"{_HELIUM}test_the_first_order_estimate_at_zeta_equal_z_is_minus_two_point_seven_five_hartree",
            f"{_HELIUM}test_the_minimum_in_electron_volts_is_minus_77_point_49_with_its_rounding_range",
            f"{_HELIUM}test_the_variational_estimate_is_the_rayleigh_quotient_and_its_minimum_is_least",
        ],
    ),
    Assumption(
        "A14b.14",
        "The exponent and the nuclear charge are positive numbers",
        "A non-positive exponent makes the 1s product non-normalisable and the nuclear charge's sign reverses the attraction; each "
        "is refused on the line of its check, with the id, and the refusal is tested.",
        [
            f"{_PKG}.helium._check_zeta",
            f"{_PKG}.helium._check_charge",
        ],
        [
            f"{_HELIUM}test_the_quadrature_refuses_a_nonpositive_exponent",
        ],
    ),
    Assumption(
        "A14b.15",
        "The repulsion integral is a quadrature: the tail beyond x = 60 is dropped, and the error is a conservative Richardson bound",
        "<1/r_12> is the double radial integral 2 int g(r) Q(r) dr, evaluated by Simpson sums: the outer one over [0, 60 / (2 zeta)] "
        "in 400 intervals and the inner one for the enclosed charge in 200. The tail beyond x = 60 is below e^-60 times a "
        "polynomial, negligible at binary64. The error is the Richardson estimate of the outer sum at the coarse step 2h against h, "
        "plus the inner sum's change from 200 to 100 intervals (A14b.11): a labelled, conservative bound, which the test holds the "
        "value to 5/8 zeta within.",
        [
            f"{_PKG}.helium.repulsion_quadrature",
        ],
        [
            f"{_HELIUM}test_the_repulsion_is_five_eighths_zeta_by_quadrature_within_its_estimate",
        ],
    ),
)

TIER = "14b"  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
