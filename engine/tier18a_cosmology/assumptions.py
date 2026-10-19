"""Every assumption Tier 18a's engine adds, with where it is enforced and checked.

A18.1 is the homogeneous, isotropic, flat-unless-stated universe of the Friedmann equation. Its check
sits in friedmann.densities() and friedmann.hubble(), on the lines that name the id.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_FRIEDMANN = "engine.tier18a_cosmology.friedmann"
_TESTS = "tests/test_tier18a_cosmology.py::"

ASSUMPTIONS = (
    Assumption(
        "A18.1",
        "The universe is homogeneous and isotropic (FLRW), flat unless stated",
        "On the largest scales the matter and radiation are spread evenly and look the same in every "
        "direction (Friedmann 1922; Lemaitre 1927), so one scale factor describes the expansion. Unless "
        "curvature is stated the space is flat, and the four densities sum to one at z = 0; the matter and "
        "radiation densities are not negative, and H(z)^2 stays positive over the redshifts computed.",
        [f"{_FRIEDMANN}.densities", f"{_FRIEDMANN}.hubble", "engine.tier18a_cosmology.expansion.hubble_at"],
        [
            f"{_TESTS}test_flat_lcdm_and_einstein_de_sitter_distances_differ_at_z_half_and_one",
            f"{_TESTS}test_hubble_rate_at_z_zero_is_h0_and_grows_with_redshift",
        ],
    ),
    Assumption(
        "A18.2",
        "The supernova distance errors are diagonal",
        "Each supernova's distance modulus has its own standard uncertainty, independent of the others. The "
        "release's full covariance matrix, with its correlated systematic errors, is not used by the fit; a fit "
        "that uses it would have different widths and a different best value. The table's 1 590 rows above z = 0.01 "
        "hold 1 473 distinct supernovae: the 117 repeats, one supernova seen by two surveys, count as independent.",
        ["engine.tier18a_cosmology.fit.marginal_chi2"],
        ["tests/test_tier18a_supernovae.py::test_the_marginal_chi_square_ignores_a_common_offset"],
    ),
    Assumption(
        "A18b.1",
        "The radiation era: H = sqrt(8 pi^3 g_* / 90) T^2 / M_Pl with g_* = 10.75, and t = 1/(2H)",
        "Between the freeze-out and the deuterium bottleneck the energy density is radiation alone, with g_* = 10.75 (photons, "
        "electrons and positrons, and three neutrino species, the count of the standard model at about 1 MeV). H then "
        "follows from the Friedmann equation with rho = (pi^2/30) g_* T^4 and the Planck mass M_Pl = 1.22089e19 GeV, "
        "which is derived from the exact SI constants and Newton's G (Tier 5). The age is t = 1/(2H). The check refuses a "
        "non-positive temperature. The model error is the change of g_* as the electron-positron pairs annihilate near "
        "0.5 MeV: at freeze-out the pairs are still present, so the change is labelled; it is computed nowhere here.",
        ["engine.tier18a_cosmology.nucleosynthesis.expansion_rate_per_s",
         "engine.tier18a_cosmology.nucleosynthesis.time_s"],
        ["tests/test_tier18b_nucleosynthesis.py::test_the_radiation_era_expansion_rate_at_one_mev_is_about_0_68_per_second"],
    ),
    Assumption(
        "A18b.2",
        "The n <-> p rate is Fermi's, K T^5 S(q) (1 + e^-q), with K = G_F^2 V_ud^2 (1 + 3 g_A^2) / (2 pi^3) and the electron mass kept",
        "The weak rate follows from the V-A matrix element of the neutron decay, dGamma = K E p (Q - E)^2 F(E) dE, with the "
        "Fermi function F. The thermal rate sums three processes (n + nu_e -> p + e-, n + e+ -> p + nu-bar and the decay with "
        "Pauli factors) and the reverse follows by detailed balance. Its inputs: G_F = 1.1663785e-5 GeV^-2 (PDG 2026, Tier 17d), "
        "g_A = 1.2755 +- 0.0011 (Czarnecki et al. 2018, abstract read) and |V_ud| = 0.97367 +- 0.00032 (PDG 2024 CKM review, "
        "eq. 12.7, read). The same K with the neutron phase space gives tau_n = 913 s, 3.8 per cent above the measured "
        "879.4 +- 0.6 s: the omitted radiative correction, about +3.9 per cent (to read), is the model error of the lifetime "
        "check. The phase-space factor is 1.6917 with the point-charge Fermi function, against the standard 1.6887 (0.2 per cent, "
        "the finite nuclear size). The massless limit reproduces (7 pi / 60) (1 + 3 g_A^2) G_F^2 V_ud^2 T^5 per channel. "
        "Not included, labelled: nucleon recoil, weak magnetism, the thermal Coulomb effects. The check refuses a "
        "non-positive Q, mass or temperature.",
        ["engine.tier18a_cosmology.nucleosynthesis.coupling_gev_minus_four",
         "engine.tier18a_cosmology.nucleosynthesis.neutron_phase_space_factor",
         "engine.tier18a_cosmology.nucleosynthesis.thermal_destruction_mev5",
         "engine.tier18a_cosmology.nucleosynthesis.weak_rate_per_s",
         "engine.tier18a_cosmology.nucleosynthesis.freeze_out_temperature_mev"],
        [
            "tests/test_tier18b_nucleosynthesis.py::test_the_phase_space_factor_of_neutron_decay_is_the_standard_1_6887",
            "tests/test_tier18b_nucleosynthesis.py::test_the_neutron_lifetime_from_the_same_matrix_element_is_about_four_per_cent_long",
            "tests/test_tier18b_nucleosynthesis.py::test_the_single_channel_at_zero_q_is_seven_pi_over_sixty_times_the_couplings",
            "tests/test_tier18b_nucleosynthesis.py::test_the_freeze_out_temperature_is_where_the_weak_rate_equals_the_expansion",
            "tests/test_tier18b_nucleosynthesis.py::test_the_freeze_out_temperature_is_near_seven_tenths_of_an_mev",
        ],
    ),
    Assumption(
        "A18b.3",
        "eta = 273.9 Omega_b h^2 x 10^-10: the baryon-to-photon ratio from the Planck baryon density",
        "The conversion 273.9 Omega_b h^2 = eta_10 is the PDG 2024 BBN review's (read in its text), with Omega_b h^2 = 0.02237 "
        "+- 0.00015 from Planck's TT, TE, EE + lowE + lensing data (the same review, citing the CMB review): eta_10 = 6.12 +- "
        "0.04. The check refuses a non-positive baryon density.",
        ["engine.tier18a_cosmology.nucleosynthesis.baryon_to_photon_eta"],
        ["tests/test_tier18b_nucleosynthesis.py::test_the_deuterium_temperature_is_where_the_photons_above_its_binding_equal_the_baryons"],
    ),
    Assumption(
        "A18b.4",
        "The deuterium bottleneck: T_D where the photons above B_D equal the baryons, e^-x (x^2 + 2x + 2) = 2 zeta(3) eta",
        "Deuterium survives the photons when the photons above its binding B_D = 2.224566 MeV (CODATA 2022) are no more "
        "than the baryons: the count of photons above B_D per baryon is (1/pi^2) T^3 e^-x (x^2 + 2x + 2) over (2 zeta(3)/pi^2) "
        "eta T^3, with x = B_D/T_D; setting it to one gives the equation solved by bisection. The criterion ignores the "
        "reaction rates, so the model error is the difference between this T_D and the network's; not computed here. The "
        "check refuses an eta outside (0, 1).",
        ["engine.tier18a_cosmology.nucleosynthesis.deuterium_temperature_mev"],
        ["tests/test_tier18b_nucleosynthesis.py::test_the_deuterium_temperature_is_where_the_photons_above_its_binding_equal_the_baryons"],
    ),
    Assumption(
        "A18b.5",
        "All surviving neutrons are bound into He-4 at T_D: Y_p = 2(n/p)/(1 + n/p), with n/p decayed by tau_n = 879.4 s",
        "The neutrons free-decay with the lifetime tau_n = 879.4 +- 0.6 s (PDG 2024 BBN review, read in its text) from freeze-out "
        "to T_D, and at T_D every surviving neutron is bound into He-4 (two neutrons and two protons, the helium mass "
        "fraction Y_p = 2 (n/p)/(1 + n/p)). The estimate gives Y_p = 0.2350; the network's BBN value, Y_p = 0.2470 +- 0.0002 "
        "(Aver, Olive and Skillman 2015, abstract read), differs by 0.0120. That difference is the estimate's model error, "
        "carried beside it; the measured Y_p = 0.2449 +- 0.0040 (the same abstract) lies 0.0099 from the estimate, 0.8 of the "
        "combined standard uncertainty. The check is in the tests.",
        ["engine.tier18a_cosmology.nucleosynthesis.helium_mass_fraction_from_freeze_out"],
        ["tests/test_tier18b_nucleosynthesis.py::test_the_helium_fraction_of_the_classic_estimate_lies_below_the_network_by_the_model_error"],
    ),
    Assumption(
        "A18b.6",
        "The ranges: g_A, |V_ud|, G_F and alpha carry their records' ranges (three standard uncertainties) through a monotone chain",
        "Each input's range is its record's (records.py: three standard uncertainties either side). K = G_F^2 V_ud^2 (1 + 3 g_A^2)/(2 pi^3) "
        "rises with each input, and T_f falls as K rises (the ratio Gamma/H crosses one once in the bracket [0.05, 5] MeV). "
        "n/p at freeze-out and at T_D, t_f, and Y_p are then monotone along K: d ln(n/p)/dT_f = Q/T_f^2 - 2 t_f/(tau_n T_f) is "
        "positive over the bracket (tested), so the two corners of the input box bound each output. t_D depends on eta alone and "
        "has no width from these inputs. alpha enters the phase space only, through the Fermi function, which rises with alpha. "
        "The widths are proven given these monotonicity facts, with a labelled numerical margin: 1e-5 relative for the thermal "
        "integrals (their square-root end point gives a 2000-panel error of about 2e-6, tested against 4000 panels), 1e-9 "
        "for the phase space and the bisections. The lifetime's box range, 913.06 +- 5.73 s, is the linear sum of the three "
        "inputs' widths; the quadrature of their standard uncertainties is 1.44 s.",
        ["engine.tier18a_cosmology.nucleosynthesis.estimate_ranges",
         "engine.tier18a_cosmology.nucleosynthesis.neutron_proton_ratio_at_deuterium"],
        ["tests/test_tier18b_ranges.py::test_the_ranges_bracket_each_nominal_value_and_carry_a_width",
         "tests/test_tier18b_ranges.py::test_every_output_is_monotone_along_each_input_so_the_corners_bound_it",
         "tests/test_tier18b_ranges.py::test_the_simpson_error_at_two_thousand_panels_lies_inside_the_thermal_margin",
         "tests/test_tier18b_ranges.py::test_the_monotone_chain_has_positive_slope_in_the_freeze_out_temperature_over_the_bracket"],
    ),
)

TIER = "18a"  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
