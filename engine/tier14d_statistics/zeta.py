"""The Riemann zeta function at s = 3/2 and s = 3, with a proven enclosure (Euler 1737; the integral test of Maclaurin
1742 and Cauchy 1831).

zeta(s) = sum_{n >= 1} n^(-s). For a decreasing f, the integral test gives

    integral_{N+1}^inf f  <=  sum_{n > N} f(n)  <=  integral_N^inf f,

and for f(x) = x^(-s) with s > 1, integral_N^inf x^(-s) dx = N^(1-s) / (s-1). So with the partial sum S_N = sum_{n<=N},

    zeta(s) in [ S_N + L_N , S_N + U_N ],   L_N = (N+1)^(1-s) / (s-1),   U_N = N^(1-s) / (s-1).

Rounding. The partial sum is computed in binary64, where each operation is correctly rounded (IEEE 754): its
relative error is at most u = 2^-53. Only integer and half-integer s are accepted, so each term n^(-s) is one
exact integer power, a square root and one division, every one correctly rounded, so each term has relative
error at most 3u. The N additions add at most (N - 1) u relative to the partial sum (every term is positive, so
the relative errors accumulate without cancellation). The enclosure therefore carries the relative bound
d = (N + 3) u (1 + 1e-2) on S_N. The tails are computed from one square root or one integer power, one division and
one product, so each has relative error at most 4u; both bounds are widened by 4u relative, outward.

The rounding model used here, that sqrt and division are correctly rounded, is IEEE 754's; the tests check the
enclosure against the standard values of zeta(3/2) and zeta(3).
"""

import math

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Quantity

_U = 2.0**-53  # the binary64 unit roundoff u

# The number of terms behind the default enclosures. zeta(3/2) to a width near 3e-8 at 1e5 terms, zeta(3) to a width
# near 1e-9 at 1e3 terms; the widths are printed by the tests, not taken from this comment.
ZETA_THREE_HALVES_TERMS = 100000
ZETA_THREE_TERMS = 1000


def _inverse_power(x, twice_exponent):
    """x^(-e) for a positive integer x and e = twice_exponent / 2 a non-negative integer or half-integer, as a float with
    relative error at most 3u: an exact integer power, a square root and one division, each correctly rounded."""
    whole, half = divmod(twice_exponent, 2)
    denominator = x**whole  # exact in Python's integers
    if half:
        return 1.0 / (float(denominator) * math.sqrt(x))
    return 1.0 / float(denominator)


def zeta_enclosure(s, terms=ZETA_THREE_HALVES_TERMS):
    """zeta(s) for s = 3/2, 2, 5/2 or 3 (any integer or half-integer above 1), as a Quantity whose range is proven by the
    integral test and the rounding bound above. A value of s that is not an integer or half-integer above 1 is refused."""
    twice = round(2 * s)
    if twice != 2 * s or twice < 3:
        raise ValueError(f"zeta_enclosure needs s an integer or half-integer above 1; got {s}")
    if terms**3 >= 2**53:  # the integer powers below stay exact in binary64 only under this bound
        raise ValueError(f"at most {(2**53) ** (1 / 3):.0f} terms keep the integer powers exact; got {terms}")
    partial = 0.0
    for n in range(1, terms + 1):
        partial += _inverse_power(n, twice)
    rounding = (terms + 3) * _U * 1.01  # the bound d on the partial sum's relative error
    e = twice - 2  # 2(s - 1)
    tail_low = _inverse_power(terms + 1, e) * (2.0 / e)  # (N+1)^(1-s) / (s-1)
    tail_high = _inverse_power(terms, e) * (2.0 / e)  # N^(1-s) / (s-1)
    low = (partial * (1.0 - rounding) + tail_low) * (1.0 - 4 * _U)
    high = (partial * (1.0 + rounding) + tail_high) * (1.0 + 4 * _U)
    value = partial + 0.5 * (tail_low + tail_high)
    return Quantity.from_ends(value, low, high, DIMENSIONLESS)


def zeta_three_halves(terms=ZETA_THREE_HALVES_TERMS):
    """zeta(3/2), the phase-space density at which a gas of bosons in a box condenses (Tier 14d, A14d.3)."""
    return zeta_enclosure(1.5, terms)


def zeta_three(terms=ZETA_THREE_TERMS):
    """zeta(3), the number of atoms per (kT / hbar omega)^3 that the excited states of a harmonic trap hold (A14d.3)."""
    return zeta_enclosure(3.0, terms)
