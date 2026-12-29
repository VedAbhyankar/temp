"""exp, log, atan, powers, and the sine and cosine of any angle, each with a proven range (A11.10).

Each is summed from a series in the engine's own interval arithmetic on an argument reduced
to where the series converges fast, and widened by a bound on everything the series leaves
out and by the argument's own range. Each takes a dual number as well (A5.18): its value is
the function of the dual's base, its slope the derivative times the dual's slope, at every
level of a nested dual.

- exp x = (exp(x / 2^s))^(2^s), with |x / 2^s| <= 1/2; the tail after a term is at most
  twice the next term.
- log x = e ln 2 + 2 atanh u, u = (m - 1)/(m + 1), x = m 2^e with m in [1/sqrt 2, sqrt 2);
  the tail is at most the next term over 1 - u^2.
- atan x by its alternating series on |x| <= tan(pi/8), reduced by atan x = pi/2 - atan(1/x)
  and atan x = pi/4 + atan((x - 1)/(x + 1)); the tail is at most the next term.

Derivation: docs/notes/tier_notes/tier11a.md, "Functions with proven ranges".
"""

TIER = (11, "a")  # the tier that introduced this module

import math

from mathematics.core.quantity import DIMENSIONLESS, IndeterminateError, Quantity, require
from mathematics.special import angles, functions
from mathematics.special.angles import PI
from mathematics.analysis.calculus import Dual

_ONE = Quantity(1.0)
_SMALL = 1e-18  # a series stops once its next term is below this share of its sum
_TAN_PI_8 = 0.41421356237309503  # tan(pi/8) rounded up: atan's series is summed below it


def _bound(quantity):
    """A quantity's largest size, as an exact quantity: |value| + radius, rounded up."""
    return Quantity(abs(quantity).upper)


def exp(x):
    """e^x, its range holding e^x for every x the argument allows (A11.10)."""
    if isinstance(x, Dual):  # d e^u = e^u du
        value = exp(x.base)
        return Dual.of(value, value * x.slope, x.tag)
    require(x, DIMENSIONLESS, "an exponent")
    if x.lower < -700.0:  # A9.5: a large negative exponent is no error (rule 5.7)
        return functions.exp(x)
    if x.value > 709.0 or x.radius >= 0.5:
        raise OverflowError(f"e^{x} lies beyond binary64 or is too wide to bound (A11.10)")
    halvings, r = 0, x.value
    while abs(r) > 0.5:
        r, halvings = r * 0.5, halvings + 1  # exact: a halving is a change of exponent
    small = Quantity(r)
    total, term, n = _ONE, _ONE, 0
    while True:
        n += 1
        term = term * small / float(n)
        if _bound(term).value < _SMALL * total.value:
            break
        total = total + term
    total = total.widened_by(2.0 * _bound(term))  # A11.10: the tail is below twice its head
    for _ in range(halvings):
        total = total * total
    if x.radius:  # A11.10: |e^(x + d) - e^x| <= e^x |d| / (1 - |d|)
        spread = Quantity(x.radius)
        total = total.widened_by(_bound(total) * spread / (1.0 - spread))
    return total


def _log_series(u):
    """2 atanh u = 2 (u + u^3/3 + u^5/5 + ...), for |u| <= 0.18 (A11.10)."""
    square, power, total, n = u * u, u, u, 1
    while True:
        power, n = power * square, n + 2
        term = power / float(n)
        if _bound(term).value < _SMALL * max(abs(total.value), 1e-300):
            break
        total = total + term
    tail = _bound(term) / (1.0 - _bound(square))  # A11.10: a geometric bound on the rest
    return 2.0 * total.widened_by(tail)


LN2 = _log_series(_ONE / 3.0)  # ln 2 = 2 atanh(1/3)


def log(x):
    """The natural logarithm of a number surely above zero (A11.10)."""
    if isinstance(x, Dual):  # d ln u = du / u
        return Dual.of(log(x.base), x.slope / x.base, x.tag)
    require(x, DIMENSIONLESS, "a logarithm's argument")
    if x.lower <= 0.0:  # A11.10, A0.11
        raise IndeterminateError(f"a logarithm needs a number surely above zero, not {x!r}")
    m, e = math.frexp(x.value)
    if m < 0.7071067811865476:
        m, e = 2.0 * m, e - 1
    mantissa = Quantity(m)
    found = _log_series((mantissa - 1.0) / (mantissa + 1.0)) + LN2 * float(e)
    if x.radius:  # A11.10: |ln(x + d) - ln x| <= |d| / (x - |d|)
        found = found.widened_by(Quantity(x.radius) / Quantity(x.lower))
    return found


def power(x, p):
    """x^p = e^(p ln x), for x surely above zero and any real p (A11.10)."""
    return exp(log(x) * p)


def _atan_term(power_, n, negative):
    """(-1)^j y^n / n, n = 2j + 1, from a range `power_` that holds y^n (A11.10).

    Proof. n is an odd whole number below 2^53, so float(n) is n exactly. Tier 0's division
    returns a range holding every a/n for a in power_'s range: q = fl(a/n) is exact only when
    q n gives a back with no rounding error, and otherwise it is widened by half an ulp of q
    (A0.8). The range therefore holds y^n/n. Negation never rounds, so -range holds -y^n/n.
    The form power_ * (1/n) used before (D2 of the Tier 11a audit) multiplied by fl(1/n) as if
    it were exact; for n = 3, fl(1/3) = 1/3 - 1/(3 2^54), and the term was off by that share.
    """
    term = power_ / float(n)  # A11.10: 1/n's rounding counted by the division (A0.8)
    return -term if negative else term


def _atan_series(y):
    """atan y = y - y^3/3 + y^5/5 - ..., for |y| <= tan(pi/8) (A11.10).

    Each term is a range holding (-1)^j y^n/n (`_atan_term`), and each sum counts its rounding
    (A0.8), so the partial sum's range holds the exact partial sum. The terms alternate in
    sign and fall in size (|y| < 1), so the rest after the first term left out lies between 0
    and that term: widening by the term's largest size holds atan y.
    """
    square, power_, total, n, negative = y * y, y, y, 1, False
    while True:
        power_, n = power_ * square, n + 2
        negative = not negative
        term = _atan_term(power_, n, negative)
        if _bound(term).value < _SMALL * max(abs(total.value), 1e-300):
            break
        total = total + term
    return total.widened_by(_bound(term))  # A11.10: an alternating series' tail


def _atan_unit(y):
    """atan y for 0 <= y <= 1."""
    if y.value <= _TAN_PI_8:
        return _atan_series(y)
    return PI / 4.0 + _atan_series((y - 1.0) / (y + 1.0))


def atan(x):
    """The angle in (-pi/2, pi/2) whose tangent is x, in radians (A11.10)."""
    if isinstance(x, Dual):  # d atan u = du / (1 + u^2)
        return Dual.of(atan(x.base), x.slope / (1.0 + x.base * x.base), x.tag)
    require(x, DIMENSIONLESS, "a tangent")
    size = Quantity(abs(x.value))
    found = _atan_unit(size) if size.value <= 1.0 else PI / 2.0 - _atan_unit(_ONE / size)
    found = found if x.value >= 0.0 else -found
    return found.widened_by(Quantity(x.radius)) if x.radius else found  # |d atan| <= |d|


def atan2(y, x):
    """The angle of the point (x, y) from the x axis, in (-pi, pi] (A11.10)."""
    if x.lower > 0.0:
        return atan(y / x)
    if x.upper < 0.0:
        turn = atan(y / x)
        if y.lower >= 0.0:  # A11.10: y is wholly non-negative
            return turn + PI
        if y.upper < 0.0:  # A11.10: y is wholly negative
            return turn - PI
        raise IndeterminateError(  # A11.10: y's range holds 0 and reaches below it
            f"atan2({y}, {x}): y's range crosses the negative x axis, where the angle jumps by 2 pi")
    if y.lower > 0.0:
        return PI / 2.0 - atan(x / y)
    if y.upper < 0.0:
        return -PI / 2.0 - atan(x / y)
    raise IndeterminateError(  # A0.11: the box holds the origin, which has no angle
        f"the point ({x}, {y}) may be the origin, which has no angle")


def asin(s):
    """The angle in [-pi/2, pi/2] whose sine is s, |s| surely below 1 (A11.10)."""
    from mathematics.analysis.calculus import sqrt

    return atan(s / sqrt(1.0 - s * s))


def sin(angle):
    """The sine of any angle in radians, reduced by whole turns first (A1.9), with a dual's slope."""
    if isinstance(angle, Dual):
        return Dual.of(sin(angle.base), cos(angle.base) * angle.slope, angle.tag)
    return angles.sin(angles.reduced(angle))


def cos(angle):
    """The cosine of any angle in radians, reduced by whole turns first (A1.9), with a dual's slope."""
    if isinstance(angle, Dual):
        return Dual.of(cos(angle.base), -sin(angle.base) * angle.slope, angle.tag)
    return angles.cos(angles.reduced(angle))
