"""The modified Bessel functions of the first kind, I_n(x) for an integer order n and x >= 0, by
their power series, as ranges (Tier 0's Quantity, A0.8). Slice 20 (17c.3); assumption A17c.4.

The series. With h = x/2 and m = |n|,

    I_n(x) = sum_{k >= 0} h^(2k+m) / (k! (k+m)!),

the term-by-term expansion of Bessel's integral I_n(x) = (1/pi) integral_0^pi e^(x cos t) cos(n t) dt
(the power series of e^(x cos t) integrated against cos(n t)). I_(-n) = I_n for integer n. For x >= 0
every term is positive.

The cut. Let t_0 = h^m / m! and t_(k+1) = r_k t_k with r_k = h^2 / ((k+1)(k+1+m)). The ratios r_k
decrease in k. Once r_k <= 1/2 and t_k is below 2^-60 times the sum S_k through t_k, every later term
is at most t_k (1/2 + 1/4 + ...) <= t_k, so the exact value lies in [S_k, S_k + t_k]. The range returned
is that interval: each term and sum is a Quantity, so every end is rounded outward (A0.8).

Bound on the tail of the orders. For n >= 0, (k+n)! >= k! n! gives I_n(x) <= h^n e^(h^2) / n!, the sum
of the k-series being e^(h^2). This bound is used by u1_lattice's truncated sums.

Derivation: docs/notes/tier_notes/tier17c.md, "The gauge slice".
"""

TIER = (17, "c")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, Quantity

TOLERANCE = 2.0**-60  # A17c.4: the series is cut where the next term is below this share of the sum


def _order(order):
    if isinstance(order, bool) or not isinstance(order, int):  # A17c.4: the order is an integer
        raise TypeError(f"a Bessel order is an integer, not {order!r}")
    return abs(order)


def _argument(x):
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError(f"a Bessel argument is a real number, not {x!r}")
    if x < 0:  # A17c.4: the power series is taken for x >= 0, where its terms are positive
        raise ValueError(f"the power series of I_n is taken for x >= 0, not {x}")
    return float(x)


def bessel_i(order, x):
    """I_n(x) as a dimensionless Quantity whose range holds the exact value (A17c.4).

    Proof. Each term is a Quantity: t_0 = h^m / m! by repeated products and quotients, and each
    t_(k+1) = r_k t_k with r_k = h^2 / ((k+1)(k+1+m)), so each range holds the exact term (A0.8).
    At the cut k, with r_k <= 1/2 and t_k <= 2^-60 S_k, the exact tail after t_k is at most t_k,
    because the ratios from k on are at most 1/2 and decrease. The exact sum therefore lies in
    [S_k.lower, S_k.upper + t_k.upper], which is the range returned; its nominal value is S_k's."""
    m = _order(order)
    x = _argument(x)
    half = Quantity(x / 2.0)  # x / 2 is exact in binary64
    square = half * half
    term = Quantity(1.0)
    for j in range(1, m + 1):
        term = term * half / Quantity(float(j))
    total = term
    k = 0
    while True:
        ratio = square / Quantity(float((k + 1) * (k + 1 + m)))
        if ratio.upper <= 0.5 and term.upper <= TOLERANCE * total.lower:
            return total + Quantity.from_ends(0.0, 0.0, term.upper, DIMENSIONLESS)
        term = term * ratio
        total = total + term
        k += 1
