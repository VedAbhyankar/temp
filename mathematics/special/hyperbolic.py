"""exp, log and the hyperbolic functions, each with a proven range (A13.5).

Every function sums a Taylor series at its argument's nominal value, adds a proven bound on
the terms left out, and widens the result by the argument's radius times a bound on its
slope over the argument's range. Large arguments are first reduced so that the series
converges fast: exp by whole multiples of ln 2, log by powers of two.

Tier 9's exp and log were not on main when Tier 13b was built; this module sums its own.
Derivation: docs/notes/tier_notes/tier13b.md, "Functions with proven ranges".
"""

TIER = (13, "b")  # the tier that introduced this module

import math

from mathematics.core.quantity import DIMENSIONLESS, IndeterminateError, Quantity, require, sqrt

NEGLIGIBLE_TERM = 1e-22  # a series stops at the first term whose size lies below this
LARGEST_EXPONENT = 700.0  # e^700 is near binary64's largest number


def _series_sum(first, ratio, limit):
    """Σ t_k with t_0 = first and t_(k+1) = t_k ratio(k), and the size of the first term left out.

    The sum stops at the first term below NEGLIGIBLE_TERM, or after `limit` terms."""
    total, term, k = first, first, 0
    while True:
        term = term * ratio(k)
        k += 1
        if abs(term).upper < NEGLIGIBLE_TERM or k >= limit:
            return total, abs(term).upper, k
        total = total + term


def _widen(value, bound):
    """`value` with its range grown by a plain nonnegative bound."""
    return value.widened_by(Quantity(bound, value.dimension))


def _argument_spread(value, x, slope):
    """A function's value at x's nominal point, widened by x's radius times `slope()`.

    slope: a function giving an upper bound on |f'| over x's whole range, a plain number;
    called only when x has a radius."""
    if not x.radius:
        return value
    return _widen(value, math.nextafter(x.radius * slope() * (1.0 + 2.0**-50), math.inf))


def _exp_series(r):
    """e^r for an exact |r| <= 0.36, by its series; the tail after t_n is at most 2 |t_n|."""
    total, left_out, _ = _series_sum(Quantity(1.0), lambda k: r / float(k + 1), 200)
    return _widen(total, 2.0 * left_out)  # |r|/(n+1) <= 1/2, a geometric tail


def _atanh_series(z):
    """atanh z for an exact |z| <= 1/2: Σ z^(2k+1)/(2k+1); tail <= |t|/(1 - z^2), t the first left out."""
    z2 = z * z
    total, power, k = z, z, 0
    while True:
        power = power * z2
        k += 1
        term = power / float(2 * k + 1)
        if abs(term).upper < NEGLIGIBLE_TERM or k > 400:
            break
        total = total + term
    return _widen(total, abs(term).upper / (1.0 - z2.upper) * (1.0 + 2.0**-50))


LN2 = 2.0 * _atanh_series(Quantity(1.0) / 3.0)  # ln 2 = 2 atanh(1/3)
# 1/3's own radius, carried by atanh's slope 1/(1 - z^2) <= 9/8, doubled: ln 2's range holds it.
LN2 = _widen(LN2, 2.0 * (Quantity(1.0) / 3.0).radius * 9.0 / 8.0 * (1.0 + 2.0**-50))


def exp(x):
    """e^x, its range holding e^x' for every x' in x's range (A13.5).

        e^x = 2^k e^r,  r = x - k ln 2,  |r| <= ln 2 / 2

    An argument above 700 is refused: e^x would leave binary64's range (A0.2)."""
    require(x, DIMENSIONLESS, "an exponent")
    if x.upper > LARGEST_EXPONENT:  # A13.5, A0.2
        raise OverflowError(f"e^{x} lies beyond binary64's largest number")
    if x.upper < -LARGEST_EXPONENT:  # below e^-700: the range from zero to e^-700 holds it
        # A13.5, A0.2: every e^x lies in [0, e^-700], within [0, U] for U = exp_upper(-700) proven
        # at or above e^-700. Midpoint U/2 and radius U/2 make that range; U is normal, so 0.5 U is exact.
        tiny = exp_upper(-LARGEST_EXPONENT) * 0.5  # A13.5, A0.2
        return Quantity(tiny, DIMENSIONLESS, tiny)
    k = round(x.value / LN2.value)
    r = Quantity(x.value) - LN2 * float(k) if k else Quantity(x.value)
    centre = _exp_series(Quantity(r.value)) * 2.0**k
    # Over r's range the slope of 2^k e^r is 2^k e^ξ <= 2^k e^(|r_mid| + rho). The sum is rounded once,
    # so the next float up lies at or above it. That point is below 0.36, where the series at an exact
    # point bounds e^reach with no reduction and no slope, so nothing recurses and libm is not called.
    # The bound lies in [1, 1.44], so the product by 2^k is exact for k >= -1022 or overflows to inf;
    # for k below -1022, x.value lies below -708 with x.radius above 8, and the spread over x by
    # x.radius e^(x.upper) exceeds e^(x.upper) many times over, covering a rounding of 2^-1074.
    reach = math.nextafter(abs(r.value) + r.radius, math.inf)
    if reach > 0.36:  # A13.5: the series bounds its own tail for an exact argument up to 0.36
        raise ArithmeticError(f"e^{x}: the reduced argument reaches {reach}, beyond 0.36 (A13.5)")
    centre = _argument_spread(centre, r, lambda: _exp_series(Quantity(reach)).upper * 2.0**k)  # A13.5
    return _argument_spread(centre, x, lambda: exp_upper(x.upper))


def exp_upper(x):
    """A number at or above e^x for a plain x, from exp's own range."""
    return exp(Quantity(x)).upper if x <= LARGEST_EXPONENT else math.inf


def log(x):
    """The natural logarithm of x, a range above zero (A13.5).

        ln x = e ln 2 + 2 atanh((m - 1)/(m + 1)),  x = m 2^e,  m within [1/√2, √2)

    A range reaching zero or below is refused (A0.11)."""
    require(x, DIMENSIONLESS, "a logarithm's argument")
    if x.upper <= 0.0:
        raise ValueError(f"{x!r} has no real logarithm")
    if x.lower <= 0.0:  # A13.5, A0.11
        raise IndeterminateError(f"{x!r} may be zero or below within its range")
    m, e = math.frexp(x.value)  # x = m 2^e exactly, m within [1/2, 1)
    if m < math.sqrt(0.5):
        m, e = 2.0 * m, e - 1
    ratio = (Quantity(m) - 1.0) / (Quantity(m) + 1.0)
    centre = 2.0 * _atanh_series(Quantity(ratio.value))
    centre = _argument_spread(centre, ratio, lambda: 2.0 / (1.0 - 0.18**2))  # |ratio| < 0.172
    if e:
        centre = centre + LN2 * float(e)
    return _argument_spread(centre, x, lambda: 1.0 / math.nextafter(x.lower, 0.0))


def sinh(x):
    """The hyperbolic sine, with a proven range (A13.5).

    sinh x = Σ x^(2k+1)/(2k+1)!  for |x| <= 1/2,  (e^x - e^-x)/2 beyond"""
    require(x, DIMENSIONLESS, "an argument of sinh")
    reach = abs(x.value) + x.radius
    if abs(x.value) <= 0.5:
        exact = Quantity(x.value)
        x2 = exact * exact
        total, left_out, _ = _series_sum(
            exact, lambda k: x2 / float((2 * k + 2) * (2 * k + 3)), 200
        )
        centre = _widen(total, 2.0 * left_out)
    else:  # odd: worked at |x|, where e^|x| is large and its reciprocal small
        grown = exp(Quantity(abs(x.value)))
        centre = 0.5 * (grown - 1.0 / grown)
        centre = centre if x.value > 0.0 else -centre
    return _argument_spread(centre, x, lambda: cosh_upper(reach))


def cosh(x):
    """The hyperbolic cosine, (e^x + e^-x)/2, with a proven range at least 1 (A13.5)."""
    require(x, DIMENSIONLESS, "an argument of cosh")
    reach = abs(x.value) + x.radius
    if abs(x.value) <= 0.5:
        exact = Quantity(x.value)
        x2 = exact * exact
        total, left_out, _ = _series_sum(
            Quantity(1.0), lambda k: x2 / float((2 * k + 1) * (2 * k + 2)), 200
        )
        centre = _widen(total, 2.0 * left_out)
    else:  # even: worked at |x|
        grown = exp(Quantity(abs(x.value)))
        centre = 0.5 * (grown + 1.0 / grown)
    return _argument_spread(centre, x, lambda: cosh_upper(reach))  # |sinh| <= cosh


def cosh_upper(x):
    """A number at or above cosh x for a plain x >= 0: (e^x + 1)/2."""
    return 0.5 * (exp_upper(x) + 1.0) * (1.0 + 2.0**-50)


def tanh(x):
    """The hyperbolic tangent, a range within (-1, 1) up to rounding (A13.5).

    tanh x = sinh x / cosh x  for |x| <= 1/2,  sign(x) (1 - e^-2|x|)/(1 + e^-2|x|) beyond"""
    require(x, DIMENSIONLESS, "an argument of tanh")
    exact = Quantity(x.value)
    if abs(x.value) <= 0.5:
        centre = sinh(exact) / cosh(exact)
    else:
        shrink = exp(Quantity(-2.0 * abs(x.value)))
        centre = (1.0 - shrink) / (1.0 + shrink)
        centre = centre if x.value > 0.0 else -centre
    return _argument_spread(centre, x, lambda: 1.0)  # tanh' = 1/cosh^2 <= 1


def asinh(x):
    """The inverse hyperbolic sine, with a proven range (A13.5).

    asinh x = Σ (-1)^k (2k)!/(4^k (k!)^2 (2k+1)) x^(2k+1)  for |x| <= 1/2,
    sign(x) ln(|x| + √(x^2 + 1))  beyond"""
    require(x, DIMENSIONLESS, "an argument of asinh")
    if abs(x.value) <= 0.5:
        exact = Quantity(x.value)
        x2 = exact * exact
        total, power, k = exact, exact, 0
        while True:  # an alternating series of falling terms: the first left out bounds the tail
            power = (
                -power * x2 * float((2 * k + 1) * (2 * k + 1)) / float((2 * k + 2) * (2 * k + 3))
            )
            k += 1
            if abs(power).upper < NEGLIGIBLE_TERM:
                break
            total = total + power
        centre = _widen(total, abs(power).upper)
    else:
        size = Quantity(abs(x.value))
        centre = log(size + sqrt(size * size + 1.0))
        centre = centre if x.value > 0.0 else -centre
    return _argument_spread(centre, x, lambda: 1.0)  # asinh' = 1/√(1 + x^2) <= 1


def atanh(x):
    """The inverse hyperbolic tangent, for a range within (-1, 1) (A13.5).

        atanh x = Σ x^(2k+1)/(2k+1)  for |x| <= 1/2,  ½ ln((1 + x)/(1 - x)) beyond

    A range reaching ±1 is refused: there the rapidity is infinite (A13.4)."""
    require(x, DIMENSIONLESS, "an argument of atanh")
    reach = abs(x.value) + x.radius
    if reach >= 1.0:  # A13.5, A13.4
        raise IndeterminateError(f"atanh of {x!r}: its range reaches ±1")
    if abs(x.value) <= 0.5:
        centre = _atanh_series(Quantity(x.value))
    else:
        exact = Quantity(x.value)
        centre = 0.5 * log((1.0 + exact) / (1.0 - exact))
    return _argument_spread(
        centre, x, lambda: 1.0 / ((1.0 - reach) * (1.0 + reach)) * (1.0 + 2.0**-48)
    )
