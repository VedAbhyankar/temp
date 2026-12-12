"""The run-time of the emitted Python step (docs/project/plans/action_language.md, section 9): intervals as pairs of
floats (lo, hi), each operation rounded outward by one step of math.nextafter.

IEEE 754 rounds + - * / and sqrt correctly to the nearest float, so the exact result lies within half a step of the
float; one step down and one step up enclose it. sin and cos are not correctly rounded in any libm, so they are
proven here: the argument less k pi/2 (pi/2 enclosed by two floats, checked against pi worked in integers at import),
then the Taylor series to degree 17 or 18 in interval arithmetic, with Lagrange's bound on the tail, |f^(m)| <= 1.
Standard library alone.
"""

from __future__ import annotations

import math

nx = math.nextafter
NI, PI_ = -math.inf, math.inf
PI2_LO = math.pi / 2  # the float below pi/2 (pi's float lies below pi; halving is exact)
PI2_HI = nx(PI2_LO, PI_)


def _machin_pi(digits):
    """pi * 10^digits, floored, by Machin's formula pi = 16 atan(1/5) - 4 atan(1/239) in integers (each atan term
    floored, so the result lies within a few units of the last place; 10 guard digits absorb them)."""
    scale = 10 ** (digits + 10)

    def arctan_inverse(x):
        total, term, n, sign = 0, scale // x, 1, 1
        while term:
            total += sign * (term // n)
            term //= x * x
            n += 2
            sign = -sign
        return total

    return (16 * arctan_inverse(5) - 4 * arctan_inverse(239)) // 10 ** 10


def _check_half_pi():
    """PI2_LO < pi/2 < PI2_HI, checked exactly: each float is a rational p/2^k, pi floored to 40 digits +- 1e-39."""
    digits = 40
    pi_scaled = _machin_pi(digits)  # within 1 of pi 10^40 after the guard digits
    for bound, below in ((PI2_LO, True), (PI2_HI, False)):
        p, q = bound.as_integer_ratio()
        twice = 2 * p * 10 ** digits  # 2 bound 10^40 q, against pi 10^40 q
        if below and not twice < (pi_scaled - 2) * q:  # the float's 2 bound must lie under pi
            raise ArithmeticError("pi/2's lower float is not below pi/2")
        if not below and not twice > (pi_scaled + 2) * q:
            raise ArithmeticError("pi/2's upper float is not above pi/2")


_check_half_pi()


def isqr(lo, hi):
    if lo >= 0.0:
        return nx(lo * lo, NI), nx(hi * hi, PI_)
    if hi <= 0.0:
        return nx(hi * hi, NI), nx(lo * lo, PI_)
    return 0.0, nx(max(lo * lo, hi * hi), PI_)


def isqrt(lo, hi):
    if lo < 0.0:
        if hi < 0.0:
            raise ArithmeticError(f"the square root of [{lo!r}, {hi!r}], below zero")
        lo = 0.0
    return max(0.0, nx(math.sqrt(lo), NI)), nx(math.sqrt(hi), PI_)


def _mul(al, ah, bl, bh):
    a, b, c, d = al * bl, al * bh, ah * bl, ah * bh
    return nx(min(a, b, c, d), NI), nx(max(a, b, c, d), PI_)


SIN_TERMS, COS_TERMS = 8, 9  # sin to degree 17, cos to degree 18


def _series(rl, rh, sine):
    """sin r or cos r for |r| <= 1, by Horner's rule in intervals and Lagrange's tail."""
    sl, sh = isqr(rl, rh)
    al, ah = 1.0, 1.0
    terms = SIN_TERMS if sine else COS_TERMS
    for n in range(terms, 0, -1):
        d = float((2 * n) * (2 * n + 1)) if sine else float((2 * n - 1) * (2 * n))
        pl, ph = _mul(sl, sh, al, ah)
        pl, ph = nx(pl / d, NI), nx(ph / d, PI_)
        al, ah = nx(1.0 - ph, NI), nx(1.0 - pl, PI_)
    if sine:
        al, ah = _mul(rl, rh, al, ah)
    m = max(abs(rl), abs(rh))
    degree = 2 * terms + 3 if sine else 2 * terms + 2
    tail = 1.0
    for k in range(1, degree + 1):  # m^degree / degree!, rounded up at each step
        tail = nx(nx(tail * m, PI_) / k, PI_)
    return nx(al - tail, NI), nx(ah + tail, PI_)


def _at(x, sine):
    """An enclosure of sin x or cos x at the float x."""
    k = round(x / PI2_LO)
    if k >= 0:
        kl, kh = nx(k * PI2_LO, NI), nx(k * PI2_HI, PI_)
    else:
        kl, kh = nx(k * PI2_HI, NI), nx(k * PI2_LO, PI_)
    rl, rh = nx(x - kh, NI), nx(x - kl, PI_)
    if max(abs(rl), abs(rh)) > 1.0:
        return -1.0, 1.0
    quadrant = (k + (0 if sine else 1)) % 4  # cos x = sin(x + pi/2)
    if quadrant == 0:
        return _series(rl, rh, True)
    if quadrant == 1:
        return _series(rl, rh, False)
    lo, hi = _series(rl, rh, quadrant == 2)
    return -hi, -lo


def _extremes(lo, hi, top, bottom):
    """Whether [lo, hi] may hold m pi/2 with m mod 4 == top (a maximum) or == bottom (a minimum)."""
    first = math.floor(min(lo / PI2_LO, lo / PI2_HI)) - 1
    last = math.ceil(max(hi / PI2_LO, hi / PI2_HI)) + 1
    has_top = has_bottom = False
    for m in range(first, last + 1):
        r = m % 4
        if r != top and r != bottom:
            continue
        a, b = m * PI2_LO, m * PI2_HI
        el, eh = nx(min(a, b), NI), nx(max(a, b), PI_)
        if el <= hi and eh >= lo:
            if r == top:
                has_top = True
            else:
                has_bottom = True
    return has_top, has_bottom


def _trig(lo, hi, sine):
    if hi - lo >= 6.0:
        return -1.0, 1.0
    al, ah = _at(lo, sine)
    if lo == hi:
        return max(al, -1.0), min(ah, 1.0)
    bl, bh = _at(hi, sine)
    out_lo, out_hi = min(al, bl), max(ah, bh)
    top, bottom = _extremes(lo, hi, 1 if sine else 0, 3 if sine else 2)
    if top:
        out_hi = 1.0
    if bottom:
        out_lo = -1.0
    return max(out_lo, -1.0), min(out_hi, 1.0)


def isin(lo, hi):
    return _trig(lo, hi, True)


def icos(lo, hi):
    return _trig(lo, hi, False)
