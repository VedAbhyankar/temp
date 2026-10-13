"""exp and log, each with a range proven to hold the exact value (A9.5).

exp reduces its argument by whole multiples of ln 2, x = n ln 2 + r with |r| <= ln 2 / 2,
sums e^r from its Taylor series, bounds what it leaves out, and scales by 2^n exactly.
log writes x = m 2^e with m within a factor sqrt 2 of 1 and sums 2 atanh((m - 1)/(m + 1)).
A damped swing's envelope e^(-gamma t), a self-excited one's e^(sigma t) and the decay of a
chain driven above its highest note need them.

Derivation: docs/tier_notes/tier9.md, "exp and log with proven ranges".
"""

import math

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Quantity, require

# ln 2 = 0.693147180559945309417..., held within one ulp of the float nearest it.
LN2 = Quantity(0.6931471805599453, DIMENSIONLESS, math.ulp(0.6931471805599453))
NEGLIGIBLE_TERM = 1e-20  # a series stops at the first term below this
LARGEST_EXPONENT = 700.0  # e^700 is 1e304, near the top of binary64
_SQRT_HALF = math.sqrt(0.5)
_SMALLEST = math.ulp(0.0)


def exp(x):
    """e^x, its range holding e^y for every y the range of x allows (A9.5).

        e^x = 2^n e^r,  r = x - n ln 2,  e^r = sum r^k / k!

    The tail after the first term left out, t, is at most |t| / (1 - |r|)."""
    require(x, DIMENSIONLESS, "an exponent")
    if abs(x.value) + x.radius > LARGEST_EXPONENT:  # A9.5: beyond binary64's reach
        raise OverflowError(f"e^{x} lies beyond the range of binary64 (A9.5)")
    turns = round(x.value / LN2.value)
    r = x - LN2 * turns if turns else x  # A9.5: ln 2's range counted n times
    middle = Quantity(r.value)
    term, total, k = Quantity(1.0), Quantity(1.0), 0
    while True:
        k += 1
        term = term * middle / float(k)
        if abs(term).upper < NEGLIGIBLE_TERM:
            break
        total = total + term
    tail = abs(term).upper / (1.0 - abs(r.value))  # A9.5: everything the series left out
    # A9.5: e^ρ − 1 ≤ ρ·U where U ≥ e^ρ (mean value theorem)
    # For ρ ≥ 0, e^ρ − 1 = ρ e^ξ for some ξ ∈ [0, ρ], so e^ρ − 1 ≤ ρ e^ρ ≤ ρ U.
    # The spread of e^r over r's range is at most e^(r_mid)(e^ρ − 1) ≤ total.upper · ρ · U.
    # The product ρ·U is rounded to nearest and enters widened_by, whose _up covers one rounding.
    if r.radius > 0.0:
        spread = total.upper * (r.radius * exp(Quantity(r.radius)).upper)
    else:
        spread = 0.0
    found = total.widened_by(Quantity(tail + spread))
    return _scaled(found, turns)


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
    shrink = 1.0 - square.upper
    tail = abs(term).upper / shrink  # A9.5: everything the series left out
    slope = 2.0 * s.radius / shrink  # how far 2 atanh moves over the range of s
    found = (2.0 * total).widened_by(Quantity(2.0 * tail + slope))
    if e:
        found = found + LN2 * e
    return found.widened_by(Quantity(x.radius / x.lower)) if x.radius else found


def _scaled(found, turns):
    """`found` times 2^turns, exactly where the result is a normal number."""
    value, radius = math.ldexp(found.value, turns), math.ldexp(found.radius, turns)
    if abs(value) < 2.0**-1000:  # subnormal: ldexp may round, and the rounding is counted
        radius = radius + 2.0 * _SMALLEST
    return Quantity(value, DIMENSIONLESS, math.nextafter(radius, math.inf))
