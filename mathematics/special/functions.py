"""exp and log, each with a range proven to hold the exact value (A9.5).

exp reduces its argument by whole multiples of ln 2, x = n ln 2 + r with |r| <= ln 2 / 2,
sums e^r from its Taylor series, bounds what it leaves out, and scales by 2^n exactly.
log writes x = m 2^e with m within a factor sqrt 2 of 1 and sums 2 atanh((m - 1)/(m + 1)).
A damped swing's envelope e^(-gamma t), a self-excited one's e^(sigma t) and the decay of a
chain driven above its highest note need them.

Derivation: docs/notes/tier_notes/tier9.md, "exp and log with proven ranges".
"""

TIER = (9, "")  # the tier that introduced this module

import math

from mathematics.core.quantity import DIMENSIONLESS, Quantity, require
from mathematics.core.quantity import sqrt as quantity_sqrt

# ln 2 = 0.693147180559945309417..., held within one ulp of the float nearest it.
LN2 = Quantity(0.6931471805599453, DIMENSIONLESS, math.ulp(0.6931471805599453))
LN2_HI = 6.93147180369123816490e-01  # A9.5: 0x1.62e42fee00000p-1, 32 significant bits (exact n·LN2_HI)
LN2_TAIL = Quantity(1.90821492927058770002e-10, DIMENSIONLESS, 2e-26)  # A9.5: ln 2 − LN2_HI − this, ≤ 1.2e-26
NEGLIGIBLE_TERM = 1e-20  # a series stops at the first term below this
LARGEST_EXPONENT = 700.0  # e^700 is 1e304, near the top of binary64
VANISHING_EXPONENT = -745.0  # e^-745 = 2.8e-324, below 2^-1074 = 4.9e-324, binary64's smallest number above 0
_SQRT_HALF = math.sqrt(0.5)
_SMALLEST = math.ulp(0.0)


def exp(x):
    """e^x, its range holding e^y for every y the range of x allows (A9.5).

        e^x = 2^n e^r,  r = x - n ln 2,  e^r = sum r^k / k!

    The tail after the first term left out, t, is at most |t| / (1 - |r|).

    A large negative x is no error (specification rule 5.7): e^x is positive and, for x <= -745,
    below 2^-1074, so the range [0, 2^-1074] holds it. A range of x that reaches below -700 takes the
    ends of e^x, which rises with x. An x above 700 is refused."""
    require(x, DIMENSIONLESS, "an exponent")
    if x.upper > LARGEST_EXPONENT:  # A9.5: beyond binary64's reach
        raise OverflowError(f"e^{x} lies beyond the range of binary64 (A9.5)")
    if x.upper <= VANISHING_EXPONENT:  # A9.5: 0 < e^x <= e^-745 < 2^-1074
        return Quantity.from_ends(0.0, 0.0, _SMALLEST)
    if x.lower < -LARGEST_EXPONENT and x.radius:  # A9.5: e^x rises with x, so its ends hold it
        top = exp(Quantity(x.upper)).upper
        foot = exp(Quantity(x.lower)).lower if x.lower > -LARGEST_EXPONENT - 45.0 else 0.0
        middle = min(max(exp(Quantity(x.value)).value, foot), top)
        return Quantity.from_ends(middle, foot, top)
    turns = round(x.value / LN2.value)
    # A9.5, Cody-Waite: ln 2 = LN2_HI + LN2_TAIL + eps with |eps| <= 1.2e-26 (Decimal at 60 digits
    # gives ln 2 - LN2_HI - LN2_TAIL = 1.16e-26). LN2_HI's 32 significant bits (21 trailing zeros) make n LN2_HI exact
    # for |n| < 2^20, so the reduction's radius comes from LN2_TAIL alone, which is below ln 2's ulp.
    if abs(turns) <= 2:  # one ln 2 suffices: the single product's radius is the smaller here
        r = x - LN2 * turns if turns else x  # A9.5: ln 2's range counted n times
    else:
        r = x - LN2_HI * turns - LN2_TAIL * turns  # A9.5: the two-part reduction, for |n| >= 3
    middle = Quantity(r.value)
    term, total, k = Quantity(1.0), Quantity(1.0), 0
    while True:
        k += 1
        term = term * middle / float(k)
        if abs(term).upper < NEGLIGIBLE_TERM:
            break
        total = total + term
    shrink_lo = math.nextafter(1.0 - abs(r.value), -math.inf)
    if shrink_lo <= 0.0:
        shrink_lo = math.nextafter(0.0, math.inf)
    tail = math.nextafter(abs(term).upper / shrink_lo, math.inf)  # A9.5: outward-rounded tail
    if r.radius > 0.0:  # A9.5: rho = 0 spreads nothing, e^0 - 1 = 0
        e_mid_hi = math.nextafter(total.upper + tail, math.inf)
        rel_hi = math.nextafter(r.radius * exp(Quantity(r.radius)).upper, math.inf)
        spread = math.nextafter(e_mid_hi * rel_hi, math.inf)  # A9.5
    else:
        spread = 0.0
    pad = math.nextafter(tail + spread, math.inf)
    found = _scaled(total.widened_by(Quantity(pad)), turns)
    if found.lower < 0.0:  # A9.5: e^x is positive; among the subnormals the counted rounding reaches past 0
        return Quantity.from_ends(max(found.value, 0.0), 0.0, found.upper)
    return found


def rational_power(x, p, q):
    """x^(p/q), p/q in lowest terms with q > 0, of a quantity x >= 0, its range holding v^(p/q) for every v the
    range of x allows (specification rule 5.3). The unit of x to the p/q must be a unit: m^2 to 3/2 is m^3, and m
    to 3/2 is refused.

    q = 1: products. q = 2: the proven square root, then products. Else, on the number x in its unit,
    x^(p/q) = e^((p/q) ln x), with x^(p/q) = 0 at x = 0 for p > 0."""
    if q == 1:
        return x**p
    if q == 2:
        return quantity_sqrt(x) ** p
    dimension = x.dimension.raised(p, q)
    if x.lower < 0.0:  # A0.11
        raise ValueError(f"{x!r} may be negative: it has no power {p}/{q}")
    if x.upper == 0.0:
        if p < 0:
            raise ZeroDivisionError("0 to a negative power")
        return Quantity(0.0, dimension)

    def at(v):
        number = Quantity.from_ends(v, v, v)
        return exp(Quantity(float(p)) / Quantity(float(q)) * log(number))

    if x.lower > 0.0:
        middle, ends = at(x.value), (at(x.lower), at(x.upper))  # x^r is monotone in x
        low, high = min(e.lower for e in ends), max(e.upper for e in ends)
        return Quantity.from_ends(min(max(middle.value, low), high), low, high, dimension)
    if p < 0:
        raise ZeroDivisionError(f"{x!r} may be 0: it has no negative power")
    top = at(x.upper).upper
    middle = at(x.value).value if x.value > 0.0 else 0.0
    return Quantity.from_ends(min(max(middle, 0.0), top), 0.0, top, dimension)


def log(x):
    """ln x, its range holding ln y for every y the range of x allows, x surely positive (A9.5).

        ln x = e ln 2 + 2 atanh(s),  s = (m - 1) / (m + 1),  x = m 2^e

    The tail after the first term left out, t, is at most |t| / (1 - s^2)."""
    require(x, DIMENSIONLESS, "a number to take the logarithm of")
    if x.lower <= 0.0:  # A9.5: the logarithm of zero or less is not a number
        raise ValueError(f"{x!r} is not surely positive: it has no logarithm (A9.5)")
    m, e = math.frexp(x.value)
    if m < _SQRT_HALF:
        m, e = 2.0 * m, e - 1
    s = (Quantity(m) - 1.0) / (Quantity(m) + 1.0)
    middle, square = Quantity(s.value), Quantity(s.value) * Quantity(s.value)
    power, total, j = middle, middle, 0
    while True:
        j += 1
        power = power * square
        term = power / float(2 * j + 1)
        if abs(term).upper < NEGLIGIBLE_TERM:
            break
        total = total + term
    shrink = math.nextafter(1.0 - square.upper, -math.inf)
    tail = math.nextafter(abs(term).upper / shrink, math.inf)  # A9.5: outward-rounded tail
    slope = math.nextafter(math.nextafter(2.0 * s.radius, math.inf) / shrink, math.inf)
    pad = math.nextafter(math.nextafter(2.0 * tail, math.inf) + slope, math.inf)
    found = (2.0 * total).widened_by(Quantity(pad))
    if e:
        found = found + LN2 * e
    if x.radius:
        x_lo = x.lower if x.lower > 0.0 else math.nextafter(0.0, math.inf)
        extra = math.nextafter(x.radius / x_lo, math.inf)
        return found.widened_by(Quantity(extra))
    return found


def _scaled(found, turns):
    """`found` times 2^turns, exactly where the result is a normal number."""
    value, radius = math.ldexp(found.value, turns), math.ldexp(found.radius, turns)
    if abs(value) < 2.0**-1000:  # subnormal: ldexp may round, and the rounding is counted
        radius = radius + 2.0 * _SMALLEST
    return Quantity(value, DIMENSIONLESS, math.nextafter(radius, math.inf))
