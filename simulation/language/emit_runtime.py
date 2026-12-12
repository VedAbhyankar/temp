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


# ---- Lohner's method: the state as a box in turning axes (decision E9) -----------------------------------------------


def _mid(lo, hi):
    m = 0.5 * lo + 0.5 * hi
    return min(max(m, lo), hi)


def _iadd(al, ah, bl, bh):
    return nx(al + bl, NI), nx(ah + bh, PI_)


def _ipoint(al, ah, c):
    """[al, ah] times the float c."""
    if c >= 0.0:
        return nx(al * c, NI), nx(ah * c, PI_)
    return nx(ah * c, NI), nx(al * c, PI_)


LOST, FLOOR = 1000.0, 2.0**-40


def lost_bound(lo, hi):
    """The widest the frame's hull may be beside the plain box [lo, hi] before the frame is begun again: LOST times
    the box's width, plus FLOOR of its size (a box of width 0 at the start does not end the frame)."""
    return LOST * (hi - lo) + FLOOR * (abs(lo) + abs(hi))


def householder_q(m, n):
    """An orthogonal Q (rows of floats) with m = Q R, by Householder's reflections. Q need not be exact: the run
    encloses Q's inverse (`inverse_enclosure`)."""
    r = [row[:] for row in m]
    q = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for k in range(n - 1):
        x = [r[i][k] for i in range(k, n)]
        norm = math.sqrt(sum(v * v for v in x))
        if norm == 0.0:
            continue
        x[0] += norm if x[0] >= 0.0 else -norm
        vn = math.sqrt(sum(v * v for v in x))
        if vn == 0.0:
            continue
        v = [c / vn for c in x]
        for j in range(n):
            d = sum(v[i] * r[k + i][j] for i in range(n - k))
            for i in range(n - k):
                r[k + i][j] -= 2.0 * v[i] * d
        for i in range(n):
            d = sum(q[i][k + j] * v[j] for j in range(n - k))
            for j in range(n - k):
                q[i][k + j] -= 2.0 * d * v[j]
    return q


def inverse_enclosure(q, n):
    """Interval rows that hold the exact inverse of the float matrix q. With C = q^T and E = I - C q (enclosed),
    e = ||E||_inf < 1 gives (C q)^-1 = I + F, ||F||_inf <= e / (1 - e), so q^-1 = C + F C, and each entry of F C is
    at most e / (1 - e) times the largest |C_kj| of its column."""
    c = [[q[j][i] for j in range(n)] for i in range(n)]
    e = 0.0
    for i in range(n):
        row = 0.0
        for j in range(n):
            lo = hi = 1.0 if i == j else 0.0
            for k in range(n):
                p = c[i][k] * q[k][j]
                lo, hi = nx(lo - nx(p, PI_), NI), nx(hi - nx(p, NI), PI_)
            row = nx(row + max(abs(lo), abs(hi)), PI_)
        e = max(e, row)
    if e >= 0.5:
        raise ArithmeticError("the turned axes lost their right angles (||I - Q^T Q|| >= 1/2)")
    d = nx(e / nx(1.0 - e, NI), PI_)
    top = [max(abs(c[k][j]) for k in range(n)) for j in range(n)]
    return [[(nx(c[i][j] - nx(d * top[j], PI_), NI), nx(c[i][j] + nx(d * top[j], PI_), PI_)) for j in range(n)]
            for i in range(n)]


class Lohner:
    """The set {x + A r : r in the box} of the coordinates (A a float matrix, r intervals), stepped by
    x' = mid(m), A' = Q of mid(J A) (columns by their reach), r' = [A'^-1] (J A) r + [A'^-1] (m - x'):
    m encloses the step of the point x, J the step's Jacobian over the set's hull (R. J. Lohner, 1988).
    `growth` adds ln |J u| for a unit tangent u carried by mid(J): over a run it is the largest Lyapunov exponent
    times the run's time."""

    def __init__(self, flat, n):
        self.n = n
        self.x = [_mid(flat[2 * i], flat[2 * i + 1]) for i in range(n)]
        self.a = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
        self.r = [(nx(flat[2 * i] - self.x[i], NI), nx(flat[2 * i + 1] - self.x[i], PI_)) for i in range(n)]
        self.u = [1.0 / math.sqrt(n)] * n
        self.growth, self.lost = 0.0, 0.0  # lost: the time the frame was first begun again (0: never)

    def restart(self, flat):
        """Begin the frame again from a box (flat (lo, hi) pairs): the axes I, the tangent kept."""
        n = self.n
        self.x = [_mid(flat[2 * i], flat[2 * i + 1]) for i in range(n)]
        self.a = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
        self.r = [(nx(flat[2 * i] - self.x[i], NI), nx(flat[2 * i + 1] - self.x[i], PI_)) for i in range(n)]

    def point(self):
        return [v for x in self.x for v in (x, x)]

    def hull(self):
        out = []
        for i in range(self.n):
            lo = hi = self.x[i]
            for j in range(self.n):
                pl, ph = _ipoint(self.r[j][0], self.r[j][1], self.a[i][j])
                lo, hi = nx(lo + pl, NI), nx(hi + ph, PI_)
            out += [lo, hi]
        return out

    def advance(self, m, jac):
        """m: the point's step, flat (lo, hi) pairs; jac: the Jacobian over the hull, row-major flat pairs."""
        n, a, r = self.n, self.a, self.r
        x = [_mid(m[2 * i], m[2 * i + 1]) for i in range(n)]
        z = [(nx(m[2 * i] - x[i], NI), nx(m[2 * i + 1] - x[i], PI_)) for i in range(n)]
        jl = [[jac[2 * (i * n + k)] for k in range(n)] for i in range(n)]
        jh = [[jac[2 * (i * n + k) + 1] for k in range(n)] for i in range(n)]
        b = []
        for i in range(n):
            row = []
            for j in range(n):
                lo = hi = 0.0
                for k in range(n):
                    pl, ph = _ipoint(jl[i][k], jh[i][k], a[k][j])
                    lo, hi = nx(lo + pl, NI), nx(hi + ph, PI_)
                row.append((lo, hi))
            b.append(row)
        bm = [[_mid(*b[i][j]) for j in range(n)] for i in range(n)]
        reach = [math.sqrt(sum(bm[i][j] ** 2 for i in range(n))) * max(abs(r[j][0]), abs(r[j][1])) for j in range(n)]
        order = sorted(range(n), key=lambda j: -reach[j])
        q = householder_q([[bm[i][j] for j in order] for i in range(n)], n)
        cinv = inverse_enclosure(q, n)
        new = []
        for i in range(n):
            lo, hi = 0.0, 0.0
            for j in range(n):
                cl, ch = 0.0, 0.0
                for k in range(n):
                    pl, ph = _mul(cinv[i][k][0], cinv[i][k][1], b[k][j][0], b[k][j][1])
                    cl, ch = nx(cl + pl, NI), nx(ch + ph, PI_)
                pl, ph = _mul(cl, ch, r[j][0], r[j][1])
                lo, hi = nx(lo + pl, NI), nx(hi + ph, PI_)
                pl, ph = _mul(cinv[i][j][0], cinv[i][j][1], z[j][0], z[j][1])
                lo, hi = nx(lo + pl, NI), nx(hi + ph, PI_)
            new.append((lo, hi))
        w = [sum(_mid(jl[i][k], jh[i][k]) * self.u[k] for k in range(n)) for i in range(n)]
        size = math.sqrt(sum(v * v for v in w))
        if size > 0.0 and self.lost == 0.0:
            self.growth += math.log(size)
            self.u = [v / size for v in w]
        self.x, self.a, self.r = x, q, new
