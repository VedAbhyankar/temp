"""Every assumption Tier 18a's engine adds, with where it is enforced and checked.

A18.1 is the homogeneous, isotropic, flat-unless-stated universe of the Friedmann equation. Its check
sits in friedmann.densities() and friedmann.hubble(), on the lines that name the id.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_FRIEDMANN = "engine.tier18a_cosmology.friedmann"
_RECOMB = "engine.tier18c_recombination.recombination"
_RTEST = "tests/test_tier18c_recombination.py::"
_OPTICAL = "engine.tier18c_recombination.optical_depth"
_OTEST = "tests/test_tier18c_optical_depth.py::"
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
        "A18.3",
        "Hydrogen is the only species Saha's equation tracks: X = 1 - Y_p, with Y_p = 0.2449 +- 0.0040",
        "The recombination of hydrogen (Tier 18c) takes the hydrogen nuclei as n_H = X rho_b / m_p with X the hydrogen "
        "mass fraction, X = 1 - Y_p, and Y_p = 0.2449 +- 0.0040 (Aver, Olive and Skillman 2015): a labelled estimate, "
        "not a record. Helium's own ionisation is left out, and helium recombines earlier. The check refuses a "
        "hydrogen fraction outside (0, 1], on its line.",
        [f"{_RECOMB}.hydrogen_density"],
        [f"{_RTEST}test_a18_3_refuses_a_hydrogen_fraction_outside_zero_one"],
    ),
    Assumption(
        "A18.4",
        "Hydrogen is in ionisation equilibrium at T = T0 (1 + z), with no Lyman-alpha re-excitation",
        "The free-electron fraction is the root of Saha's equation (S) at the photon temperature (Tier 18c, (R)): no "
        "Lyman-alpha photon re-excites the atoms and no two-photon decay is counted. That is the breakdown slice 9 "
        "shows against Planck's z_*, and Peebles's three-level atom is its next slice. The check refuses a bracket with "
        "no half-ionisation, where the equilibrium has no solution to enclose.",
        [f"{_RECOMB}.redshift_half_ionised"],
        [
            f"{_RTEST}test_saha_puts_half_ionisation_well_above_the_planck_redshift_at_planck_inputs",
            f"{_RTEST}test_a18_4_refuses_a_bracket_with_no_half_ionisation",
        ],
    ),
    Assumption(
        "A18.5",
        "The redshift of half-ionisation is monotone in Omega_b h^2, T0 and Y_p, so its range is the corner union",
        "x_e at fixed z rises as Omega_b h^2 falls, as T0 rises and as Y_p rises (each raises a = S(T)/n_H), and a higher "
        "curve crosses x_e = 1/2 at a higher redshift. So the least and greatest redshifts of half-ionisation lie at two "
        "corners of the 3 sigma box, and the range is taken there. The check is the bracket's own sign change at each "
        "corner (A18.4); the monotonicity is checked on a 3 x 3 x 3 grid of the box.",
        [f"{_RECOMB}.half_ionised_range"],
        [f"{_RTEST}test_the_half_ionisation_range_is_the_corner_union_and_contains_the_centre"],
    ),
    Assumption(
        "A18.6",
        "The optical depth is Thomson scattering by hydrogen's free electrons in flat LambdaCDM with Omega_Lambda >= 0",
        "tau(z) = integral of n_e sigma_T c / ((1 + z) H) dz, with n_e = x_e n_H from Saha's equilibrium (A18.4), the "
        "electrons of hydrogen alone (helium's are left out), sigma_T = 8 pi r_e^2 / 3, and H(z) of flat LambdaCDM with "
        "radiation, H_0 and Omega_m over their 3 sigma boxes (Planck 2018 Table 2): tau falls as H rises, so two corners bound "
        "the range. The redshift where tau = 1 is a labelled estimate of last scattering. The check refuses a bracket with no sign change and an Omega_Lambda below "
        "zero, on its line.",
        [f"{_OPTICAL}.optical_depth", f"{_OPTICAL}.redshift_tau_one", f"{_OPTICAL}._check_flat"],
        [f"{_OTEST}test_a18_6_refuses_a_bracket_without_tau_one_and_an_open_lambda"],
    ),
)

TIER = "18a"  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
