"""The electron's anomaly a_e = (g - 2)/2, as the QED series in alpha/pi (Tier 17b).

a_e = sum over n of A_n (alpha/pi)^n, with A1 = 1/2 (Schwinger 1948, Phys. Rev. 73, 416),
A2 = -0.328 478 965 579... (Petermann 1958, Nucl. Phys. 5, 677; Sommerfield 1957, Phys. Rev.
107, 328) and A3 = 1.181 241 456... (Laporta and Remiddi 1996, Phys. Lett. B 379, 283).
Dirac's theory gives g = 2 exactly, so its anomaly is zero.

The series holds only its mass-independent terms (A17b.1): no hadronic or weak term is added,
and an order without a known coefficient is refused.
"""

import math

# Dirac's theory as given: g = 2 exactly, so a_e = 0.
DIRAC_ANOMALY = 0.0

# The coefficients A_n of (alpha/pi)^n, for the orders the series is known to.
COEFFICIENTS = {1: 0.5, 2: -0.328478965579, 3: 1.181241456}


def qed_anomaly(alpha, order):
    """a_e to the given order in alpha, from the mass-independent QED terms (A17b.1)."""
    if not 0.0 < alpha < 1.0:  # A17b.1
        raise ValueError(f"A17b.1: alpha must lie in (0, 1), not {alpha}")
    if order not in COEFFICIENTS:  # A17b.1
        raise ValueError(
            f"A17b.1: the QED series is known to order 3 here; order {order} needs a coefficient "
            "not in this tier, and no hadronic or weak term is added"
        )
    x = alpha / math.pi
    return sum(COEFFICIENTS[n] * x**n for n in range(1, order + 1))
