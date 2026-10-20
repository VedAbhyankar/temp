"""The modified Bessel functions of the first kind, I_n(x) for an integer order n and x >= 0, by their
power series with a bounded tail, as ranges (Tier 0's Quantity, A0.8). Slice 20, 17c.3.

The series. With h = x/2 and m = |n|,

    I_n(x) = sum_{k >= 0} h^(2k+m) / (k! (k+m)!),

which is the expansion of Bessel's integral I_n(x) = (1/pi) integral_0^pi e^(x cos t) cos(n t) dt
(the power series of e^(x cos t) in t, integrated term by term); I_{-n} = I_n for an integer n.
The terms are positive for x >= 0, so the sum is the series of positive terms.

The tail. Let t_k be the k-th term, t_0 = h^m/m!, and r_k = h^2 / ((k+1)(k+1+m)) the ratio of the
next term to this one, so t_(k+1) = r_k t_k. The ratios decrease in k. Once r_k <= 1/2 for the
index k, every later term is at most t_k times 1/2, 1/4, ..., so the tail after t_k is at most t_k.
The series is cut there, and the range is [S, S + t_k] with S the sum through t_k, widened by
Quantity's outward rounding of every product and sum.

The cut is also taken once t_k is below 2^-60 of the sum, so the range is 2^-60 relative wide
at most, beyond the rounding. Every bound used by the exact formulas of u1_exact.py is proved
here: I_n(x) <= h^n e^(h^2) / n! (since (k+n)! >= k! n!), and the sum of the tails from order M
is at most 2 e^(h^2) h^M / M! once M + 1 >= 2h (the ratio h/(n+1) of the factorial series is at
most 1/2).

Derivation: docs/tier_notes/tier17c.md, "The gauge slice".
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Quantity
from engine.tier12_thermodynamics.exponential import exp as _exp

TOLERANCE = 2.0**-60  # the relative width at which the series is cut (A17c.4)


def _check_order(order):
    if isinstance(order, bool) or not isinstance(order, int):  # A17c.4: the order is an integer
        raise TypeError(f"a Bessel order is an integer, not {order!r}")


def _check_argument(x):
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError(f"a Bessel argument is a real number, not {x!r}")
    if x < 0:  # A17c.4: the series is taken for x >= 0, where its terms are positive
        raise ValueError(f"the power series of I_n is taken for x >= 0, not {x}")
    return float(x)


def bessel_i(order, x):
    """I_n(x) as a dimensionless Quantity whose range holds the exact value (A17c.4).

    Proof: S_K = sum of the terms t_0..t_K, each t_(k+1) = r_k t_k computed as a Quantity, so
    each term's range holds the exact term (A0.8). Once r_k <= 1/2 and t_k < 2^-60 S, the exact
    tail after t_k is at most t_k (the ratios from k on are at most 1/2), so the exact sum lies
    in [S.lower, S.upper + t_k.upper]. The returned range is that interval, with the nominal
    value S.value."""
    _check_order(order)
    x = _check_argument(x)
    m = abs(order)
    half = Quantity(x / 2.0)  # x / 2 is exact in binary64
    square = half * half
    term = Quantity(1.0)
    for j in range(1, m + 1):
        term = term * half / Quantity(float(j))  # h^m / m!, each step a range
    total = term
    k = 0
    while True:
        ratio = square / Quantity(float((k + 1) * (k + 1 + m)))  # the next term over this one
        if ratio.upper <= 0.5 and term.upper <= TOLERANCE * total.lower:  # the tail is <= t_k
            return total + Quantity.from_ends(0.0, 0.0, term.upper, DIMENSIONLESS)
        term = term * ratio
        total = total + term
        k += 1


def factorial_series_tail(h, first):
    """An upper bound, as a Quantity, for sum_{n >= first} h^n / n! with its range: 2 e^(h^2) h^first /
    first! when first + 1 >= 2h, the series' ratio h/(n+1) being at most 1/2 from there on.

    Proof: for n >= first the ratio of consecutive terms is h/(n+1) <= 1/2, so the sum is at
    most 2 h^first / first!; and e^(h^2) >= 1 bounds the rest of the square (its range is the upper
    end of the exponential's, A12.61)."""
    if first + 1 < 2.0 * h:  # the bound is proved only past the ratio 1/2
        raise ValueError(f"the tail bound needs first + 1 >= 2h, not {first} with h = {h}")
    value = Quantity(2.0) * _exp(Quantity(h * h))
    for n in range(1, first + 1):
        value = value * Quantity(h) / Quantity(float(n))
    return value
