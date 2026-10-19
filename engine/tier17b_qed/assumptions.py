"""Tier 17b's engine assumptions: the scope of the QED series for the electron's anomaly.

The assumptions of Tiers 0 to 13b still hold, each within the bounds its own module declares.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier17b_qed"
_ANOMALY = "tests/test_tier17b_anomaly.py::"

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
)

TIER = "17b"  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
