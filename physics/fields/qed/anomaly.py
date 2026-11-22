"""The electron's anomaly a_e = (g - 2)/2, as the QED series in alpha/pi (Tier 17b).

a_e = sum over n of A_n (alpha/pi)^n, with A1 = 1/2 (Schwinger 1948, Phys. Rev. 73, 416).
A2 = 197/144 + pi^2/12 - (pi^2/2) ln 2 + (3/4) zeta(3) (Petermann 1958, Nucl. Phys. 5, 677;
Sommerfield 1957, Phys. Rev. 107, 328), computed here. A3 = 1.181 241 456... is the decimal
printed by Laporta and Remiddi (1996, Phys. Lett. B 379, 283); its closed form is long and is
not reproduced here. Dirac's theory gives g = 2 exactly, so its anomaly is zero.

The series holds only its mass-independent terms (A17b.1): no hadronic or weak term is added,
and an order without a known coefficient is refused.
"""

TIER = (17, "b")  # the tier that introduced this module

import math

from physics.fields.qed.constants import QED_TERMS

# Dirac's theory as given: g = 2 exactly, so a_e = 0.
DIRAC_ANOMALY = 0.0

_A1 = 0.5
# The printed decimal of A3 (Laporta and Remiddi 1996), read from its record; no closed form is used here.
_A3 = QED_TERMS["A3"].value.value


def zeta3(terms=25):
    """zeta(3) from the series (5/2) sum_{n>=1} (-1)^(n+1) / (n^3 C(2n, n)), and the error bound.

    The terms decrease in size and alternate in sign, so the error after `terms` terms is below
    the first term left out; that bound is returned with the value.
    """
    total = sum((-1) ** (n + 1) / (n**3 * math.comb(2 * n, n)) for n in range(1, terms + 1))
    first_omitted = 1.0 / ((terms + 1) ** 3 * math.comb(2 * (terms + 1), terms + 1))
    return 2.5 * total, 2.5 * first_omitted


def petermann_sommerfield_a2():
    """A2 = 197/144 + pi^2/12 - (pi^2/2) ln 2 + (3/4) zeta(3), from its closed form."""
    z3, _ = zeta3()
    return 197 / 144 + math.pi**2 / 12 - (math.pi**2 / 2) * math.log(2) + 0.75 * z3


# The coefficients A_n of (alpha/pi)^n, for the orders the series is known to.
COEFFICIENTS = {1: _A1, 2: petermann_sommerfield_a2(), 3: _A3}


def _check_order(order):
    if order not in COEFFICIENTS:  # A17b.1
        raise ValueError(
            f"A17b.1: the QED series is known to order 3 here; order {order} needs a coefficient "
            "not in this tier, and no hadronic or weak term is added"
        )


def qed_anomaly(alpha, order):
    """a_e to the given order in alpha, from the mass-independent QED terms (A17b.1)."""
    if not 0.0 < alpha < 1.0:  # A17b.1
        raise ValueError(f"A17b.1: alpha must lie in (0, 1), not {alpha}")
    _check_order(order)
    x = alpha / math.pi
    return sum(COEFFICIENTS[n] * x**n for n in range(1, order + 1))


def qed_anomaly_slope(alpha, order):
    """d a_e / d alpha to the given order: the sum of n A_n alpha^(n-1) / pi^n (A17b.1)."""
    if not 0.0 < alpha < 1.0:  # A17b.1
        raise ValueError(f"A17b.1: alpha must lie in (0, 1), not {alpha}")
    _check_order(order)
    return sum(n * COEFFICIENTS[n] * alpha ** (n - 1) / math.pi**n for n in range(1, order + 1))


def qed_anomaly_uncertainty(alpha, alpha_uncertainty, order):
    """The standard uncertainty the series inherits from alpha's: |d a_e / d alpha| delta alpha."""
    return abs(qed_anomaly_slope(alpha, order)) * alpha_uncertainty
