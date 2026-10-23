"""Tier 17b's engine assumptions: the scope of the QED series for the electron's anomaly.

The assumptions of Tiers 0 to 13b still hold, each within the bounds its own module declares.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier17b_qed"
_ANOMALY = "tests/test_tier17b_anomaly.py::"
_RUNNING = "tests/test_tier17b_running.py::"

ASSUMPTIONS = (
    Assumption(
        "A17b.1",
        "The QED series is mass-independent and stops at its known order",
        "The electron's anomaly is the sum over n of A_n (alpha/pi)^n with A1 = 1/2 and the "
        "known A2 and A3, and nothing else: no hadronic or weak term, and no order beyond "
        "alpha^3 (a higher order is refused).",
        [f"{_PKG}.anomaly.qed_anomaly"],
        [f"{_ANOMALY}test_orders_beyond_the_known_coefficients_are_refused_by_assumption_a17b_1"],
    ),
    Assumption(
        "A17b.2",
        "Bethe's sum over the intermediate states is taken as an integral up to a cutoff K above the average "
        "excitation energy",
        "The sum over the atomic states n and the integral over the photon energy k up to K (Bethe 1947, eq. (1)) "
        "pass from a discrete sum to a continuum, and the logarithm is taken constant in n (the average excitation "
        "energy <E> of the state). The criterion is K / <E> > 1: the cutoff must exceed the average excitation energy, "
        "and K = m c^2 is the value Bethe takes and does not derive. The model error is the cutoff's sensitivity, the "
        "prefactor times ln 2 for a factor 2 in K, an order-of-magnitude estimate, labelled as one.",
        [f"{_PKG}.bethe.check_cutoff", f"{_PKG}.bethe.bethe_shift_mhz"],
        [
            f"{_ANOMALY.replace('test_tier17b_anomaly', 'test_tier17b_bethe')}"
            "test_a_cutoff_below_the_average_excitation_is_refused_by_assumption_a17b_2",
            f"{_ANOMALY.replace('test_tier17b_anomaly', 'test_tier17b_bethe')}"
            "test_the_logarithm_is_the_cutoff_over_the_average_excitation_energy",
        ],
    ),
    Assumption(
        "A17b.3",
        "The running of alpha is the one-loop lepton vacuum polarisation in its Q >> m form, below the hadrons",
        "1 / alpha(Q) = 1 / alpha - sum over the leptons of (1 / 3 pi) [ln(Q^2 / m^2) - 5/3], the constant -5/3 "
        "included: the passage from the massive integral to its asymptotic form (criterion m / Q, model error the "
        "O(m^2 / Q^2 ln) term, computed by the exact integral). The hadrons are outside, and their share is the "
        "difference from the record of alpha(m_Z) (labelled: the schemes differ). Refused below a lepton's mass.",
        [f"{_PKG}.running.h_asymptotic", f"{_PKG}.running.inverse_alpha_asymptotic"],
        [
            f"{_RUNNING}test_the_running_is_refused_below_a_lepton_mass",
            f"{_RUNNING}test_the_exact_one_loop_integral_agrees_with_the_asymptotic_form_at_the_z_mass",
            f"{_RUNNING}test_the_constant_minus_five_thirds_is_the_difference_between_the_two_leading_forms",
        ],
    ),
    Assumption(
        "A17b.4",
        "Electron scattering is taken at lowest order: Born for the spin factor, massless for Bhabha",
        "Mott's cross section is Rutherford's times 1 - beta^2 sin^2(theta/2), the lowest order in Z alpha, with "
        "the first omitted term's order Z alpha carried as its model error, refused where Z alpha reaches 1. Bhabha's "
        "tree formula is massless, with m^2 / min(s, |t|, |u|) carried as its model error, refused where that ratio "
        "reaches 1. Each refusal is the breakdown of its expansion (docs/guides/data.md); loops are outside.",
        [f"{_PKG}.scattering.born_check", f"{_PKG}.scattering.check_massless"],
        [
            f"{_RUNNING}test_mott_is_refused_beyond_the_born_bound",
            f"{_RUNNING}test_bhabha_is_refused_outside_the_massless_region",
            f"{_RUNNING}test_bhabha_at_small_angles_is_the_rutherford_limit_for_massless_electrons",
            f"{_RUNNING}test_the_model_errors_of_mott_and_bhabha_are_their_expansion_ratios",
        ],
    ),
)

TIER = "17b"  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
