"""Every assumption Tier 18b's engine adds (the classic estimate of Big Bang nucleosynthesis), with where it is
enforced and checked: A18b.1 to A18b.7, on the lines of nucleosynthesis.py that name them.
"""

from physics.assumptions.tier0 import Assumption

ASSUMPTIONS = (
    Assumption(
        "A18b.1",
        "Radiation through the e+ e- annihilation: g_rho(T) and g_s(T) from the pairs' integrals, T_nu a constant, the age by entropy",
        "From 10 MeV to the deuterium bottleneck the energy density is the photons', the electron-positron pairs' at the "
        "photon temperature T (their Fermi-Dirac integrals with the electron's mass, zero chemical potential), and three "
        "neutrino species decoupled before the annihilation, with T_nu a constant (instantaneous decoupling). The pairs' "
        "entropy goes to the photons, a T g_s(T)^(1/3) constant with g_s = 2 + (45/(2 pi^2)) s_e/T^3, so T_nu/T = "
        "(g_s/(11/2))^(1/3) runs from 1 to (4/11)^(1/3) and g_rho from 10.75 to 3.363 (tested in both limits). H = sqrt(8 pi^3 "
        "g_rho/90) T^2/M_Pl, M_Pl = 1.22089e19 GeV from the exact SI constants and Newton's G (Tier 5), and the age is "
        "t(T) = t(T0) + int (1/H)(1 + (1/3) d ln g_s/d ln T) d ln T from T0 = 10 MeV, t(T0) = 1/(2H(T0)). At T_D = 0.0824 MeV "
        "it is 186.0 s; the radiation era's g_* = 10.75 throughout gives 108.8 s. The model errors, labelled: instantaneous "
        "decoupling (N_eff = 3 here against the 3.044 of the full treatment, to read), and the muons and the pairs' mass "
        "above 10 MeV in t(T0), below 1e-5 s. The passage from discrete to continuous: the bath's modes are summed as an "
        "integral over momentum, the mode spacing hc/L in a Hubble length L = c/H against T being 3e-21 at 1 MeV (a "
        "labelled order, the Euler-Maclaurin remainder far below it); the quadratures and the steps are A18b.6's margins. "
        "The check refuses a non-positive temperature and an age asked above 10 MeV.",
        ["physics.cosmology.nucleosynthesis.nucleosynthesis.pair_moments", "physics.cosmology.nucleosynthesis.nucleosynthesis.energy_degrees", "physics.cosmology.nucleosynthesis.nucleosynthesis.entropy_slope", "physics.cosmology.nucleosynthesis.nucleosynthesis.age_s",
         "physics.cosmology.nucleosynthesis.nucleosynthesis.expansion_rate_per_s", "physics.cosmology.nucleosynthesis.nucleosynthesis.time_s"],
        ["tests/test_tier18b_nucleosynthesis.py::test_the_pairs_degrees_of_freedom_run_from_ten_and_three_quarters_to_three_point_three_six",
         "tests/test_tier18b_nucleosynthesis.py::test_the_massless_pair_moments_are_seven_eighths_of_the_photons_per_degree",
         "tests/test_tier18b_nucleosynthesis.py::test_the_age_is_the_radiation_era_form_above_the_annihilation_and_longer_below_it",
         "tests/test_tier18b_nucleosynthesis.py::test_a18b_1_refuses_an_age_above_the_start_of_its_integral",
         "tests/test_tier18b_nucleosynthesis.py::test_the_radiation_era_expansion_rate_at_one_mev_is_about_0_68_per_second"],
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
        "check. The phase-space factor is 1.6917 with the point-charge Fermi function; the 1.6887 quoted as standard, and the "
        "attribution of the 0.2 per cent to the finite nuclear size, are to read (Wilkinson 1982; Czarnecki et al. 2018). The massless limit reproduces (7 pi / 60) (1 + 3 g_A^2) G_F^2 V_ud^2 T^5 per channel. "
        "Not included, labelled: nucleon recoil, weak magnetism, the thermal Coulomb effects. The freeze-out is where the "
        "total rate meets H(T) of A18b.1, in the bracket [0.1, 5] MeV (below 0.06 MeV the free decay alone overtakes H). The "
        "check refuses a non-positive Q, mass or temperature, and a bracket without the crossing.",
        ["physics.cosmology.nucleosynthesis.nucleosynthesis.coupling_gev_minus_four",
         "physics.cosmology.nucleosynthesis.nucleosynthesis.neutron_phase_space_factor",
         "physics.cosmology.nucleosynthesis.nucleosynthesis.thermal_destruction_mev5",
         "physics.cosmology.nucleosynthesis.nucleosynthesis.weak_rate_per_s",
         "physics.cosmology.nucleosynthesis.nucleosynthesis.freeze_out_temperature_mev"],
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
        ["physics.cosmology.nucleosynthesis.nucleosynthesis.baryon_to_photon_eta"],
        ["tests/test_tier18b_nucleosynthesis.py::test_the_deuterium_temperature_is_where_the_photons_above_its_binding_equal_the_baryons",
         "tests/test_tier18b_nucleosynthesis.py::test_a18b_3_refuses_a_baryon_density_that_is_not_above_zero"],
    ),
    Assumption(
        "A18b.4",
        "The deuterium bottleneck: T_D where the photons above B_D equal the baryons, e^-x (x^2 + 2x + 2) = 2 zeta(3) eta",
        "Deuterium survives the photons when the photons above its binding B_D = 2.224566 MeV (CODATA 2022) are no more "
        "than the baryons: the count of photons above B_D per baryon is (1/pi^2) T^3 e^-x (x^2 + 2x + 2) over (2 zeta(3)/pi^2) "
        "eta T^3, with x = B_D/T_D; setting it to one gives the equation solved by bisection. The criterion ignores the "
        "reaction rates, so the model error is the difference between this T_D and the network's; not computed here. The "
        "check refuses an eta outside (0, 1).",
        ["physics.cosmology.nucleosynthesis.nucleosynthesis.deuterium_temperature_mev"],
        ["tests/test_tier18b_nucleosynthesis.py::test_the_deuterium_temperature_is_where_the_photons_above_its_binding_equal_the_baryons"],
    ),
    Assumption(
        "A18b.5",
        "All surviving neutrons are bound into He-4 at T_D: Y_p = 2 X_n, in the sudden estimate with n/p decayed by tau_n = 879.4 s",
        "At T_D every surviving neutron is bound into He-4 (two neutrons and two protons), so Y_p = 2 X_n = 2 (n/p)/(1 + n/p). "
        "In the sudden estimate n/p = exp(-Q/T_f) decays freely with tau_n = 879.4 +- 0.6 s (PDG 2024 BBN review, read in its "
        "text) from t_f = 1.645 s to t_D = 186.0 s: Y_p = 0.2146. The network's BBN value, Y_p = 0.2470 +- 0.0002 (Aver, Olive "
        "and Skillman 2015, abstract read), lies 0.0324 above it: that gap is the sudden estimate's model error, carried beside "
        "it. No line can check it: the binding of every neutron is the model's statement, and its error is the gap to the "
        "network.",
        ["physics.cosmology.nucleosynthesis.nucleosynthesis.helium_mass_fraction_from_freeze_out", "physics.cosmology.nucleosynthesis.nucleosynthesis.neutron_proton_ratio_at_deuterium"],
        ["tests/test_tier18b_nucleosynthesis.py::test_the_sudden_estimate_with_the_age_through_the_annihilation_lies_well_below_the_network"],
    ),
    Assumption(
        "A18b.6",
        "The ranges: g_A, |V_ud|, G_F and alpha carry their records' ranges (three standard uncertainties) through a monotone chain",
        "Each input's range is its record's (records.py: three standard uncertainties either side). K = G_F^2 V_ud^2 (1 + 3 g_A^2)/(2 pi^3) "
        "rises with each input, and T_f falls as K rises (the ratio Gamma/H crosses one once in the bracket [0.1, 5] MeV). "
        "n/p at freeze-out and at T_D, t_f, and Y_p are then monotone along K: d ln(n/p)/dT_f = Q/T_f^2 + (dt/dT)/tau_n is "
        "positive over the bracket (tested), and the rate equation's X_n falls as K rises (tested). eta = 273.9 Omega_b h^2 "
        "x 10^-10 carries Planck's 0.02237 +- 0.00015 at 3 sigma, and enters through T_D alone: a larger eta raises T_D and "
        "shortens t_D. So the corners (K low, eta high) and (K high, eta low) bound each output. alpha enters the phase space only, through the Fermi function, which rises with alpha. "
        "The widths are proven given these monotonicity facts, with a labelled numerical margin: 1e-5 relative for the thermal "
        "integrals (their square-root end point gives a 2000-panel error of about 2e-6, tested against 4000 panels), 1e-5 for "
        "the age, 4e-4 for the rate equation (its 400-panel thermal integrals; tested against 800), 1e-9 "
        "for the phase space and the bisections. The lifetime's box range, 913.06 +- 5.73 s, is the linear sum of the three "
        "inputs' widths; the quadrature of their standard uncertainties is 1.44 s.",
        ["physics.cosmology.nucleosynthesis.nucleosynthesis.estimate_ranges",
         "physics.cosmology.nucleosynthesis.nucleosynthesis._range",
         "physics.cosmology.nucleosynthesis.nucleosynthesis.neutron_proton_ratio_at_deuterium"],
        ["tests/test_tier18b_ranges.py::test_the_ranges_bracket_each_nominal_value_and_carry_a_width",
         "tests/test_tier18b_ranges.py::test_every_output_is_monotone_along_each_input_so_the_corners_bound_it",
         "tests/test_tier18b_ranges.py::test_the_simpson_error_at_two_thousand_panels_lies_inside_the_thermal_margin",
         "tests/test_tier18b_ranges.py::test_a18b_6_refuses_a_nominal_value_outside_its_corners",
         "tests/test_tier18b_ranges.py::test_the_monotone_chain_has_positive_slope_in_the_freeze_out_temperature_over_the_bracket"],
    ),
    Assumption(
        "A18b.7",
        "The rate equation for X_n from 3 MeV to T_D: the weak rates of A18b.2 at the photon temperature, the age of A18b.1",
        "dX_n/dt = -lambda_np X_n + lambda_pn (1 - X_n), lambda_np = K S(T)/hbar (the two captures and the decay with the "
        "bath's Pauli factors), lambda_pn = e^(-Q/T) lambda_np, integrated by RK4 in ln T from X_n = 1/(1 + e^(Q/T)) at 3 MeV, "
        "where Gamma/H = 68, to T_D. It gives X_n = 0.2165 at T_f (the equilibrium value there is 0.1291) and 0.13228 at T_D: "
        "Y_p = 0.2646. Model errors, labelled: the neutrinos' Fermi factors are taken at T, not T_nu (T_nu/T = 0.987 at T_f); "
        "the radiative correction of the rates, whose effect, estimated by scaling K to the measured lifetime 879.4 s, is "
        "-0.0066 in Y_p (tested); the bottleneck's criterion (A18b.4). The network's 0.2470 +- 0.0002 (Aver, Olive and Skillman "
        "2015) lies 0.0176 below: that gap is the model error carried beside it, and against the measured 0.2449 +- 0.0040 "
        "the separation is 1.09 of the combined standard uncertainty, an agreement that tests little while the model error "
        "is four times the measured sigma. The check refuses a start where Gamma/H is below 30, out of equilibrium.",
        ["physics.cosmology.nucleosynthesis.nucleosynthesis.neutron_fraction_history"],
        ["tests/test_tier18b_nucleosynthesis.py::test_the_rate_equation_follows_the_neutrons_through_the_freeze_out_to_the_bottleneck",
         "tests/test_tier18b_nucleosynthesis.py::test_the_rate_equation_s_neutron_fraction_falls_as_the_coupling_rises",
         "tests/test_tier18b_nucleosynthesis.py::test_the_helium_fraction_beside_aver_2015_and_the_network_with_the_model_error",
         "tests/test_tier18b_nucleosynthesis.py::test_the_radiative_correction_s_effect_estimated_from_the_measured_lifetime",
         "tests/test_tier18b_nucleosynthesis.py::test_a18b_7_refuses_a_start_out_of_equilibrium"],
    ),
)

TIER = "18b"  # the tier that first makes these assumptions (item 111: discovered by simulation/epistemic/registry.py)
LAYER = "engine"
