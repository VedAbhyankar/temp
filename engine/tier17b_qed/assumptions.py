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
)

TIER = "17b"  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
