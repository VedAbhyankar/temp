"""Every assumption Tier 18a's engine adds, with where it is enforced and checked.

A18.1 is the homogeneous, isotropic, flat-unless-stated universe of the Friedmann equation. Its check
sits in friedmann.densities() and friedmann.hubble(), on the lines that name the id.
"""

from physics.assumptions.tier0 import Assumption

_FRIEDMANN = "physics.cosmology.expansion.friedmann"
_TESTS = "tests/test_tier18a_cosmology.py::"

ASSUMPTIONS = (
    Assumption(
        "A18.1",
        "The universe is homogeneous and isotropic (FLRW), flat unless stated",
        "On the largest scales the matter and radiation are spread evenly and look the same in every "
        "direction (Friedmann 1922; Lemaitre 1927), so one scale factor describes the expansion. Unless "
        "curvature is stated the space is flat, and the four densities sum to one at z = 0; the matter and "
        "radiation densities are not negative, and H(z)^2 stays positive over the redshifts computed.",
        [f"{_FRIEDMANN}.densities", f"{_FRIEDMANN}.hubble", "physics.cosmology.expansion.expansion.hubble_at"],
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
        ["physics.cosmology.expansion.fit.marginal_chi2"],
        ["tests/test_tier18a_supernovae.py::test_the_marginal_chi_square_ignores_a_common_offset"],
    ),
)

TIER = "18a"  # the tier that first makes these assumptions (item 111: discovered by simulation/epistemic/registry.py)
LAYER = "engine"
