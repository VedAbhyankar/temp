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
        "non-positive temperature. The model error is the neglect of the non-relativistic electron-positron pairs below "
        "about 0.5 MeV, which lowers g_* as the pairs annihilate; not computed here.",
        ["engine.tier18a_cosmology.nucleosynthesis.expansion_rate_per_s",
         "engine.tier18a_cosmology.nucleosynthesis.time_s"],
        ["tests/test_tier18b_nucleosynthesis.py::test_the_radiation_era_expansion_rate_at_one_mev_is_about_0_68_per_second"],
    ),
    Assumption(
        "A18b.2",
        "The weak rate is Gamma = C G_F^2 T^5 with C = 1 as the standard form's order of magnitude; Q = m_n - m_p (CODATA 2022)",
        "The n <-> p rate is taken as C G_F^2 T^5 with the Fermi constant G_F = 1.1663785e-5 GeV^-2 (PDG 2026, Tier 17d) and the "
        "prefactor C = 1 (a labelled order of magnitude; a read value). Freeze-out is where Gamma = H, and n/p = "
        "exp(-Q/T_f) with Q = 1.29333251 MeV (CODATA 2022, read from NIST). The prefactor is the estimate's largest model "
        "error: C = 8.7 gives n/p = 1/6 at 0.722 MeV, where Y_p = 0.257; at C = 1, T_f = 1.485 MeV and Y_p = 0.540. The "
        "full rate's C is to read (Kolb and Turner, Dodelson; not read here).",
        ["engine.tier18a_cosmology.nucleosynthesis.weak_rate_per_s",
         "engine.tier18a_cosmology.nucleosynthesis.freeze_out_temperature_mev",
         "engine.tier18a_cosmology.nucleosynthesis.neutron_proton_ratio_at_freeze_out"],
        ["tests/test_tier18b_nucleosynthesis.py::test_the_freeze_out_temperature_is_where_the_weak_rate_equals_the_expansion",
         "tests/test_tier18b_nucleosynthesis.py::test_the_standard_form_with_unit_prefactor_overshoots_the_helium_fraction"],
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
        "reaction rates, so the model error is the difference between this T_D and the network's; not computed here; the "
        "check refuses an eta outside (0, 1).",
        ["engine.tier18a_cosmology.nucleosynthesis.deuterium_temperature_mev"],
        ["tests/test_tier18b_nucleosynthesis.py::test_the_deuterium_temperature_is_where_the_photons_above_its_binding_equal_the_baryons"],
    ),
    Assumption(
        "A18b.5",
        "All surviving neutrons are bound into He-4 at T_D: Y_p = 2(n/p)/(1 + n/p), with n/p decayed by tau_n = 879.4 s",
        "The neutrons free-decay with the lifetime tau_n = 879.4 +- 0.6 s (PDG 2024 BBN review, read in its text) from freeze-out "
        "to T_D, and at T_D every surviving neutron is bound into He-4 (two neutrons and two protons, the helium mass "
        "fraction Y_p = 2 (n/p)/(1 + n/p)). The network's value, Y_p = 0.2470 +- 0.0002 from the Planck baryon density (Aver, "
        "Olive and Skillman 2015, abstract read), differs from the classic estimate at n/p = 1/6 by 0.010: that difference is "
        "the estimate's model error here, carried beside it (the next slice builds the network).",
        ["engine.tier18a_cosmology.nucleosynthesis.helium_mass_fraction_from_freeze_out"],
        ["tests/test_tier18b_nucleosynthesis.py::test_the_classic_freeze_out_at_one_sixth_gives_the_helium_fraction_near_the_bbn_value"],
    ),
)

TIER = "18a"  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
