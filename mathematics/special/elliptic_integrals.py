"""The complete elliptic integrals K(m) and E(m), by Gauss's arithmetic-geometric mean (A11.10).

    K(m) = integral from 0 to pi/2 of dt / sqrt(1 - m sin^2 t)
    E(m) = integral from 0 to pi/2 of sqrt(1 - m sin^2 t) dt,      0 <= m < 1

Start from a0 = 1, b0 = sqrt(1 - m), c0 = sqrt m, and step a' = (a + b)/2, b' = sqrt(a b),
c' = (a - b)/2. The a's fall and the b's rise to one limit M, so M lies between the last b
and the last a: a proven bracket. Then K = pi / (2 M) and E = K (1 - sum of 2^(n-1) c_n^2)
(Abramowitz and Stegun 17.6). Since c' = c^2 / (4 a'), the terms of the sum shrink
quadratically, and everything after the last term summed is at most twice the next.

A dual number's slope follows from K and E themselves:
dK/dm = (E - (1 - m) K) / (2 m (1 - m)) and dE/dm = (E - K) / (2 m); near m = 0, where those
quotients lose their digits, from the series K = (pi/2) sum c_n m^n and
E = (pi/2) sum c_n m^n / (1 - 2n), c_n = ((2n)! / (2^(2n) n!^2))^2, whose tails are bounded.

Derivation: docs/notes/tier_notes/tier11a.md, "A loop's field: K and E".
"""

TIER = (11, "a")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, Quantity, between, require
from mathematics.special.angles import PI
from mathematics.analysis.calculus import Dual, sqrt

_SMALL_M = 0.01  # below it the slopes come from the series
_TINY = 1e-12  # the AGM stops once c is below this: the next c is below 1e-24 (A11.10)
_WIDE = 1e-13  # a range of m wider than this is taken by its ends: the AGM's c keeps that width


def _by_its_ends(function, m):
    """The range of a function of m that rises or falls through [m.lower, m.upper] (A11.10).

    K rises and E falls on [0, 1), so each lies between its values at the two ends. Each end is a
    point, whose AGM closes; a wide range would hold c above the stop for ever, since a - b of
    two ranges as wide as m's is as wide as they are."""
    return between(
        function(Quantity(m.lower, m.dimension)), function(Quantity(m.upper, m.dimension))
    )


def _check(m):
    require(m, DIMENSIONLESS, "an elliptic parameter m")
    if m.lower < 0.0 or m.upper >= 1.0:  # A11.10: K and E are taken for 0 <= m < 1
        raise ValueError(f"the elliptic parameter m lies in [0, 1), not {m!r}")


def _agm(m):
    """(M, S): the AGM's bracket on its limit M, and the sum of 2^(n-1) c_n^2 with its tail."""
    a, b, c = Quantity(1.0), sqrt(1.0 - m), sqrt(m)
    floor = b.lower  # every a and b after the start lies at or above b0
    total, weight = c * c * 0.5, 0.5
    for _ in range(40):
        a, b, c = (a + b) * 0.5, sqrt(a * b), (a - b) * 0.5
        weight *= 2.0
        total = total + c * c * weight
        if abs(c).upper < _TINY:
            following = abs(c).upper ** 2 / (4.0 * floor)  # A11.10: c' = c^2 / (4 a')
            tail = Quantity(4.0 * weight * following * following)  # twice the next term
            return between(b, a), total.widened_by(tail)
    raise ArithmeticError(f"the AGM did not converge for m = {m!r}")


def k_integral(m):
    """K(m), the complete elliptic integral of the first kind (A11.10)."""
    if isinstance(m, Dual):
        return Dual.of(k_integral(m.base), _k_slope(m.base) * m.slope, m.tag)
    _check(m)
    if m.radius > _WIDE:  # A11.10: monotone, so bounded by its ends
        return _by_its_ends(k_integral, m)
    limit, _ = _agm(m)
    return PI / (2.0 * limit)


def e_integral(m):
    """E(m), the complete elliptic integral of the second kind (A11.10)."""
    if isinstance(m, Dual):
        return Dual.of(e_integral(m.base), _e_slope(m.base) * m.slope, m.tag)
    _check(m)
    if m.radius > _WIDE:  # A11.10: monotone, so bounded by its ends
        return _by_its_ends(e_integral, m)
    limit, total = _agm(m)
    return PI / (2.0 * limit) * (1.0 - total)


def _coefficients(count):
    """c_n = ((2n)! / (2^(2n) n!^2))^2 for n = 0 .. count - 1, as exact quotients."""
    found, ratio = [], 1.0
    for n in range(count):
        found.append(ratio * ratio)
        ratio = ratio * (2 * n + 1) / (2 * n + 2)
    return found


_TERMS = 14  # at m < 0.01 the slope series' tail is below 15 * 0.01^13 / 0.98
_C = _coefficients(_TERMS + 1)


def _series_slope(m, second_kind):
    """dK/dm or dE/dm from the series, for m < 0.01, its tail bounded (A11.10)."""
    total, power = None, Quantity(1.0)
    for n in range(1, _TERMS):
        weight = n * _C[n] / (1 - 2 * n) if second_kind else n * _C[n]
        term = power * weight
        total = term if total is None else total + term
        power = power * m
    # The rest: each |n c_n m^(n-1)| <= n m^(n-1), summed from n = _TERMS, below this.
    size = abs(m).upper
    tail = Quantity(_TERMS * size ** (_TERMS - 1) / (1.0 - size) ** 2)
    return PI / 2.0 * total.widened_by(tail)


def _k_slope(m):
    """dK/dm (A11.10)."""
    if abs(m).upper < _SMALL_M:
        return _series_slope(m, second_kind=False)
    k, e = k_integral(m), e_integral(m)
    return (e - (1.0 - m) * k) / (2.0 * m * (1.0 - m))


def _e_slope(m):
    """dE/dm (A11.10)."""
    if abs(m).upper < _SMALL_M:
        return _series_slope(m, second_kind=True)
    return (e_integral(m) - k_integral(m)) / (2.0 * m)
