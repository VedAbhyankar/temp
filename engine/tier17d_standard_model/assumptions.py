"""Tier 17d's engine assumptions, in Tier 0's form: each states where it is enforced and checked.

The enforcing code cites the id on the line of its check, and tests/test_tier17d_widths.py and
tests/test_tier17d_wmass.py check the functions it names.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier17d_standard_model"
_WIDTHS = "tests/test_tier17d_widths.py::"
_WMASS = "tests/test_tier17d_wmass.py::"
_OSC = "tests/test_tier17d_oscillation.py::"
_MIX = "tests/test_tier17d_mixing.py::"

ASSUMPTIONS = (
    Assumption(
        "A17d.1",
        "The Z's widths and the W mass are tree level, with the QCD factor on quarks",
        "A Z decays to a fermion pair through its tree-level couplings g_V = T3 − 2Q sin²θ_W and "
        "g_A = T3, with the width N_c G_F m_Z³ (g_V² + g_A²)/(6√2 π) times the phase space and "
        "helicity factor √(1 − 4x)[(1 + 2x) g_V² + (1 − 4x) g_A²]/(g_V² + g_A²), x = m²/m_Z², of the "
        "final fermion. A quark pair takes the first-order QCD factor (1 + α_s/π) and no other "
        "correction. The W mass is the tree relation m_W²(1 − m_W²/m_Z²) = πα/(√2 G_F), α at m_Z. "
        "The electroweak radiative corrections (Δr) and the second order of QCD are left out: the "
        "total and the W mass are compared with measurement, and each gap in σ is what they "
        "account for.",
        [
            f"{_PKG}.widths.neutrino_width",
            f"{_PKG}.widths.partial_width",
            f"{_PKG}.widths.partial_widths",
            f"{_PKG}.widths.neutrino_lepton_ratio",
            f"{_PKG}.wmass.tree_w_mass",
        ],
        [
            f"{_WIDTHS}test_the_neutrino_width_is_g_f_m_z_cubed_over_twelve_root_two_pi",
            f"{_WIDTHS}test_a_quarks_width_carries_its_colours_and_the_qcd_factor",
            f"{_WIDTHS}test_the_bottom_quarks_width_takes_the_phase_space_factor",
            f"{_WIDTHS}test_the_total_sums_the_species_lighter_than_half_the_z",
            "tests/test_tier17d_neutrinos.py::test_the_ratio_to_a_charged_lepton_counts_three_kinds",
            f"{_WMASS}test_the_tree_w_mass_solves_the_tree_relation",
        ],
    ),
    Assumption(
        "A17d.8",
        "Vacuum oscillation between two mass states of one momentum, ultra-relativistic: P = sin²2θ sin²(K Δm² L/E)",
        "A flavour state is the superposition of two mass states, |ν_a⟩ = cos θ |ν_1⟩ + sin θ |ν_2⟩, with energies "
        "E_i = sqrt(p²c² + m_i²c⁴) ≈ pc + m_i²c⁴/(2pc): the terms of order (m/E)² are dropped (for m ~ 0.05 eV and E = 4 MeV, "
        "1.6 × 10⁻¹⁶). The probability is sin²2θ sin²Δ with Δ = Δm² c⁴ L/(4ħcE) = K Δm²[eV²] L[km]/E[GeV], K = 10⁻⁶/(4ħc[eV·m]) = "
        "1.266933 from the exact SI values (the literature's 1.267 is this to four figures). The check refuses a non-positive "
        "path or energy. The model error is the (m/E)² term above, and the matter term of A17d.10.",
        [f"{_PKG}.oscillation.phase_constant", f"{_PKG}.oscillation.mixing_phase",
         f"{_PKG}.oscillation.two_flavour_probability"],
        [f"{_OSC}test_the_phase_constant_is_1_267_from_hbar_and_c_and_not_written_in",
         f"{_OSC}test_the_closed_form_is_the_direct_superposition_of_the_two_mass_states",
         f"{_OSC}test_a_massless_neutrino_does_not_change_flavour_in_flight"],
    ),
    Assumption(
        "A17d.9",
        "Two flavours at a point: the far hall's survival is evaluated at (L, E), without the spectrum or the solar term",
        "The far hall's survival is the two-flavour probability at one baseline and one energy, with the Daya Bay range of "
        "sin²2θ₁₃ and the labelled baseline and energy widths (1.65 ± 0.05 km, 4 ± 1 MeV). The three-flavour survival adds "
        "the solar term cos⁴θ₁₃ sin²2θ₁₂ sin²Δ₂₁ (Δm²₂₁, θ₁₂ from the PDG, to read; of order 10⁻³ at this baseline, an estimate). "
        "The reactor spectrum's average over E is also omitted: both are the model error of the point value, stated not "
        "computed; the observed ratio R = 0.940 is a flux average (Daya Bay abstract, read).",
        [f"{_PKG}.oscillation.survival_probability", f"{_PKG}.oscillation.daya_bay_far_hall_survival"],
        [f"{_OSC}test_the_far_hall_survival_is_bracketed_by_its_ranges_and_near_0_91_at_the_atmospheric_splitting",
         f"{_OSC}test_the_survival_at_the_far_hall_is_monotone_in_the_mass_splitting_over_the_band"],
    ),
    Assumption(
        "A17d.10",
        "The inputs: Daya Bay's rate-only sin²2θ₁₃ in a three-neutrino framework, and vacuum propagation",
        "sin²2θ₁₃ = 0.092 ± 0.016 (stat) ± 0.005 (syst) is the abstract's rate-only fit in a three-neutrino framework (Daya Bay 2012, "
        "read from arXiv:1203.1669); the two uncertainties combine in quadrature, and its range is three of them either side. "
        "The propagation is in vacuum: no matter potential enters, which is the reactor baseline's negligible effect and "
        "the solar case's large one, computed nowhere here. The check is the Daya Bay figure's own record.",
        [f"{_PKG}.oscillation.DAYA_BAY_SIN2_2THETA13_RANGE"],
        [f"{_OSC}test_the_daya_bay_figure_is_the_abstracts_with_its_quadrature_sigma"],
    ),
    Assumption(
        "A17d.11",
        "The CKM matrix is unitary at tree level: the standard parametrisation as an operator, its first row against unity",
        "The three-generation CKM matrix V = [standard parametrisation of three angles and one phase] is an M2 operator "
        "of complex discs; V†V holds the identity in every entry to the discs' proven radius (16 binary64 roundings each, "
        "labelled). The first row's sum |V_ud|² + |V_us|² + |V_ub|² of the PDG's measured elements is compared with one in "
        "σ, the σ propagated linearly from the elements' σ (their correlations are not in the PDG's table: labelled). "
        "No new quark is assumed: the check is the unitarity of the three-generation matrix, and a deficit in σ is the "
        "measured tension with it (PDG 2024, section 12.4: 0.9984 ± 0.0007 from the same elements, a 2.3 σ tension).",
        [f"{_PKG}.ckm.ckm_operator", f"{_PKG}.ckm.unitarity_bound", f"{_PKG}.ckm.first_row_sum",
         f"{_PKG}.ckm.first_row_deficit_in_sigma"],
        [f"{_MIX}test_the_ckm_matrix_is_unitary_as_an_operator_identity_to_its_proven_bound",
         f"{_MIX}test_the_first_row_sum_of_the_pdg_elements_is_one_minus_a_deficit_in_sigma"],
    ),
    Assumption(
        "A17d.12",
        "The baryon octet's Gell-Mann–Okubo relation holds to first order in SU(3) breaking, its residual and model error labelled",
        "2(m_N + m_Ξ) = 3 m_Λ + m_Σ, with each multiplet's isospin average and the PDG 2024 masses read from the printed "
        "table. The residual is measured with the members' σ; its model error is the second order of the breaking, "
        "ε² M with ε = m_s/Λ_χ (m_s from the PDG, Λ_χ = 1.2 GeV, a labelled order-of-magnitude estimate with no σ) "
        "and M the half-sum's average. A residual inside one model error is consistent with the relation at this order; "
        "the isospin averages assume the members' measurements are independent.",
        [f"{_PKG}.octet.isospin_average", f"{_PKG}.octet.gmo_residual"],
        [f"{_MIX}test_the_gell_mann_okubo_relation_holds_to_its_residual_and_model_error"],
    ),
    Assumption(
        "A17d.13",
        "One-loop α_s through the quark thresholds at the MS-bar masses, with the two-loop difference as its model error",
        "dα_s/d ln μ² = −β0 α_s²/(4π) with β0 = 11 − (2/3) n_f, n_f set by the thresholds m_c(m_c), m_b(m_b) and the top "
        "quark's direct mass (PDG 2024), the coupling continuous at each (leading-order matching: the O(α_s) matching term "
        "is the first omitted correction, carried as stated). The model error is the two-loop solution minus the one-loop "
        "solution at the same scale, the first omitted term of the expansion; the two-loop integration is a fourth-order "
        "Runge–Kutta in ln μ² with its step fixed by the segment (its error below 10⁻¹² is labelled). The input α_s(m_Z) "
        "and its σ are the PDG 2024 world average, read.",
        [f"{_PKG}.running.n_f", f"{_PKG}.running.alpha_one_loop", f"{_PKG}.running.alpha_s"],
        [f"{_MIX}test_one_loop_alpha_s_at_m_tau_and_at_ten_gev_with_the_two_loop_model_error"],
    ),
)

TIER = "17d"  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
