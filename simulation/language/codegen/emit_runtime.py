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
    """Outward-rounded interval enclosure of x^2 over [lo, hi] (A0.7)."""
    if lo >= 0.0:
        return nx(lo * lo, NI), nx(hi * hi, PI_)
    if hi <= 0.0:
        return nx(hi * hi, NI), nx(lo * lo, PI_)
    return 0.0, nx(max(lo * lo, hi * hi), PI_)


def isqrt(lo, hi):
    """Outward-rounded interval enclosure of sqrt(x) over [lo, hi], refusing intervals below zero (A0.7)."""
    if lo < 0.0:
        if hi < 0.0:
            raise ArithmeticError(f"the square root of [{lo!r}, {hi!r}], below zero")
        lo = 0.0
    return max(0.0, nx(math.sqrt(lo), NI)), nx(math.sqrt(hi), PI_)


def _mul(al, ah, bl, bh):
    _nx = nx
    if al >= 0.0 and bl >= 0.0:
        return _nx(al * bl, NI), _nx(ah * bh, PI_)
    if ah <= 0.0 and bh <= 0.0:
        return _nx(ah * bh, NI), _nx(al * bl, PI_)
    a, b, c, d = al * bl, al * bh, ah * bl, ah * bh
    return _nx(min(a, b, c, d), NI), _nx(max(a, b, c, d), PI_)


SIN_TERMS, COS_TERMS = 8, 9  # sin to degree 17, cos to degree 18
_SIN_DENOMS = tuple(float((2 * n) * (2 * n + 1)) for n in range(SIN_TERMS, 0, -1))
_COS_DENOMS = tuple(float((2 * n - 1) * (2 * n)) for n in range(COS_TERMS, 0, -1))
# Proven upper bounds on 1 / 19! and 1 / 20! (rounded up twice to absorb any float division rounding)
_SIN_INV_FACT_HI = nx(nx(1.0 / math.factorial(2 * SIN_TERMS + 3), PI_), PI_)
_COS_INV_FACT_HI = nx(nx(1.0 / math.factorial(2 * COS_TERMS + 2), PI_), PI_)


def _series(rl, rh, sine):
    """sin r or cos r for |r| <= 1, by Horner's rule in intervals and Lagrange's tail."""
    _nx = nx
    _ni, _pi = NI, PI_
    if rl >= 0.0:
        sl, sh = _nx(rl * rl, _ni), _nx(rh * rh, _pi)
        m = rh
    elif rh <= 0.0:
        sl, sh = _nx(rh * rh, _ni), _nx(rl * rl, _pi)
        m = -rl
    else:
        m = -rl if -rl > rh else rh
        sl, sh = 0.0, _nx(m * m, _pi)
    al = ah = 1.0
    denoms = _SIN_DENOMS if sine else _COS_DENOMS
    for d in denoms:
        # For |r| <= 1, sl >= 0 and al >= 0 throughout the Horner chain (1 - 1/6 > 0).
        if al >= 0.0:
            pl = _nx(_nx(sl * al, _ni) / d, _ni)
            ph = _nx(_nx(sh * ah, _pi) / d, _pi)
        else:
            pl, ph = _mul(sl, sh, al, ah)
            pl, ph = _nx(pl / d, _ni), _nx(ph / d, _pi)
        al, ah = _nx(1.0 - ph, _ni), _nx(1.0 - pl, _pi)
    if sine:
        if rl >= 0.0 and al >= 0.0:
            al, ah = _nx(rl * al, _ni), _nx(rh * ah, _pi)
        elif rh <= 0.0 and al >= 0.0:
            al, ah = _nx(rl * ah, _ni), _nx(rh * al, _pi)
        else:
            al, ah = _mul(rl, rh, al, ah)
    # Lagrange tail bound: |m|^degree / degree! <= (m^2)^k * (m if sine else 1) / degree!
    # Since m <= 1, squaring sh <= 1 monotonically upper-bounds m^degree in 4 multiplications.
    p2 = sh  # >= m^2
    p4 = _nx(p2 * p2, _pi)
    p8 = _nx(p4 * p4, _pi)
    p16 = _nx(p8 * p8, _pi)
    if sine:
        p19 = _nx(_nx(p16 * p2, _pi) * m, _pi)
        tail = _nx(p19 * _SIN_INV_FACT_HI, _pi)
    else:
        p20 = _nx(p16 * p4, _pi)
        tail = _nx(p20 * _COS_INV_FACT_HI, _pi)
    return _nx(al - tail, _ni), _nx(ah + tail, _pi)


def _at(x, sine):
    """An enclosure of sin x or cos x at the float x."""
    _nx = nx
    k = round(x / PI2_LO)
    if k >= 0:
        kl, kh = _nx(k * PI2_LO, NI), _nx(k * PI2_HI, PI_)
    else:
        kl, kh = _nx(k * PI2_HI, NI), _nx(k * PI2_LO, PI_)
    rl, rh = _nx(x - kh, NI), _nx(x - kl, PI_)
    if (rl < -1.0) or (rh > 1.0):
        return -1.0, 1.0
    quadrant = (k + (0 if sine else 1)) & 3  # cos x = sin(x + pi/2)
    if quadrant == 0:
        return _series(rl, rh, True)
    if quadrant == 1:
        return _series(rl, rh, False)
    lo, hi = _series(rl, rh, quadrant == 2)
    return -hi, -lo


def _extremes(lo, hi, top, bottom):
    """Whether [lo, hi] may hold m pi/2 with m mod 4 == top (a maximum) or == bottom (a minimum)."""
    if lo >= 0.0:
        k_lo = int(lo / PI2_HI)
        k_hi = int(hi / PI2_LO)
        if k_lo == k_hi and (k_lo + 1) * PI2_LO > hi and k_lo * PI2_HI < lo:
            return False, False
    elif hi <= 0.0:
        k_lo = math.floor(lo / PI2_LO)
        k_hi = math.floor(hi / PI2_HI)
        if k_lo == k_hi and (k_lo + 1) * PI2_HI > hi and k_lo * PI2_LO < lo:
            return False, False
    first = math.floor(min(lo / PI2_LO, lo / PI2_HI)) - 1
    last = math.ceil(max(hi / PI2_LO, hi / PI2_HI)) + 1
    has_top = has_bottom = False
    _nx = nx
    for m in range(first, last + 1):
        r = m & 3
        if r != top and r != bottom:
            continue
        a, b = m * PI2_LO, m * PI2_HI
        if a <= b:
            el, eh = _nx(a, NI), _nx(b, PI_)
        else:
            el, eh = _nx(b, NI), _nx(a, PI_)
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
    """Outward-rounded interval enclosure of sin(x) over [lo, hi] via reduced Horner series (A0.7)."""
    return _trig(lo, hi, True)


def icos(lo, hi):
    """Outward-rounded interval enclosure of cos(x) over [lo, hi] via reduced Horner series (A0.7)."""
    return _trig(lo, hi, False)


def iexp(lo, hi):
    """Outward-rounded interval enclosure of exp([lo, hi]) with a 2-ulp libm safety margin."""
    a = max(0.0, nx(nx(math.exp(lo), NI), NI))
    b = nx(nx(math.exp(hi), PI_), PI_)
    return a, b


def ilog(lo, hi):
    """Outward-rounded interval enclosure of ln([lo, hi]) with a 2-ulp libm safety margin."""
    if lo <= 0.0:
        raise ArithmeticError(f"the logarithm of [{lo!r}, {hi!r}], at or below zero")
    return nx(nx(math.log(lo), NI), NI), nx(nx(math.log(hi), PI_), PI_)


def itan(lo, hi):
    """Outward-rounded interval enclosure of tan([lo, hi]) = sin([lo, hi]) / cos([lo, hi])."""
    sl, sh = isin(lo, hi)
    cl, ch = icos(lo, hi)
    if cl <= 0.0 <= ch:
        raise ZeroDivisionError(f"tan over [{lo!r}, {hi!r}] crosses a pole where cos reaches 0")
    a, b, c, d = sl / cl, sl / ch, sh / cl, sh / ch
    return nx(min(a, b, c, d), NI), nx(max(a, b, c, d), PI_)


def iatan(lo, hi):
    """Outward-rounded interval enclosure of atan([lo, hi]) with a 2-ulp libm safety margin."""
    return nx(nx(math.atan(lo), NI), NI), nx(nx(math.atan(hi), PI_), PI_)


def iatan2(yl, yh, xl, xh):
    """Outward-rounded interval enclosure of atan2([yl, yh], [xl, xh]) across all quadrants."""
    if xl <= 0.0 <= xh and yl <= 0.0 <= yh:
        raise ArithmeticError("atan2 over a box containing the origin (0, 0)")
    if xl > 0.0 or yl > 0.0 or yh < 0.0:
        corners = (math.atan2(yl, xl), math.atan2(yl, xh), math.atan2(yh, xl), math.atan2(yh, xh))
        return nx(nx(min(corners), NI), NI), nx(nx(max(corners), PI_), PI_)
    # Box crosses the negative x-axis branch cut (-pi, pi]: enclose the full angular range.
    pi_hi = nx(nx(math.pi, PI_), PI_)
    return -pi_hi, pi_hi


def isinh(lo, hi):
    """Outward-rounded interval enclosure of sinh([lo, hi]) with a 2-ulp libm safety margin."""
    return nx(nx(math.sinh(lo), NI), NI), nx(nx(math.sinh(hi), PI_), PI_)


def icosh(lo, hi):
    """Outward-rounded interval enclosure of cosh([lo, hi]) with a 2-ulp libm safety margin."""
    if lo >= 0.0:
        return max(1.0, nx(nx(math.cosh(lo), NI), NI)), nx(nx(math.cosh(hi), PI_), PI_)
    if hi <= 0.0:
        return max(1.0, nx(nx(math.cosh(hi), NI), NI)), nx(nx(math.cosh(lo), PI_), PI_)
    top = max(-lo, hi)
    return 1.0, nx(nx(math.cosh(top), PI_), PI_)


def itanh(lo, hi):
    """Outward-rounded interval enclosure of tanh([lo, hi]) with a 2-ulp libm safety margin."""
    a = max(-1.0, nx(nx(math.tanh(lo), NI), NI))
    b = min(1.0, nx(nx(math.tanh(hi), PI_), PI_))
    return a, b


def ilsolve(n, a_flat, b_flat):
    """Verified outward-rounded enclosure of x solving A x = b for all A in [a_flat] and b in [b_flat].

    Uses Rump's preconditioned Neumann bound: with float R approx mid(A)^-1 and x_tilde = R mid(b),
    let [E] = I - R [A] and [z] = R ([b] - [A] x_tilde). When e = ||[E]||_inf < 1, every A in [A]
    is nonsingular and every exact solution satisfies x_i in x_tilde_i + [z_i] + [-d, +d] with
    d = e / (1 - e) * ||[z]||_inf.
    """
    am = [[_mid(a_flat[2 * (i * n + j)], a_flat[2 * (i * n + j) + 1]) for j in range(n)] for i in range(n)]
    bm = [_mid(b_flat[2 * i], b_flat[2 * i + 1]) for i in range(n)]
    r_inv = float_inverse(am)
    xt = [sum(r_inv[i][j] * bm[j] for j in range(n)) for i in range(n)]

    # Residual [res] = [b] - [A] * xt
    res = []
    for i in range(n):
        lo, hi = b_flat[2 * i], b_flat[2 * i + 1]
        for j in range(n):
            pl, ph = _ipoint(a_flat[2 * (i * n + j)], a_flat[2 * (i * n + j) + 1], xt[j])
            lo, hi = nx(lo - ph, NI), nx(hi - pl, PI_)
        res.append((lo, hi))

    # Preconditioned residual [z] = R * [res]
    z = []
    z_norm = 0.0
    for i in range(n):
        lo = hi = 0.0
        for j in range(n):
            pl, ph = _ipoint(res[j][0], res[j][1], r_inv[i][j])
            lo, hi = nx(lo + pl, NI), nx(hi + ph, PI_)
        z.append((lo, hi))
        z_norm = max(z_norm, abs(lo), abs(hi))

    # Defect norm e = ||I - R [A]||_inf rounded upward
    e = 0.0
    for i in range(n):
        row = 0.0
        for j in range(n):
            el = eh = 1.0 if i == j else 0.0
            for k in range(n):
                pl, ph = _ipoint(a_flat[2 * (k * n + j)], a_flat[2 * (k * n + j) + 1], r_inv[i][k])
                el, eh = nx(el - ph, NI), nx(eh - pl, PI_)
            row = nx(row + max(abs(el), abs(eh)), PI_)
        e = max(e, row)
    if not e < 1.0:
        raise ArithmeticError(f"interval linear solve could not prove nonsingularity (||I - R A||_inf = {e:.3g})")
    denom = nx(1.0 - e, NI)
    if denom <= 0.0:
        raise ArithmeticError("interval linear solve contraction denominator reached zero")
    delta = nx(nx(e / denom, PI_) * z_norm, PI_)
    out = []
    for i in range(n):
        lo = nx(nx(xt[i] + z[i][0], NI) - delta, NI)
        hi = nx(nx(xt[i] + z[i][1], PI_) + delta, PI_)
        out.extend((lo, hi))
    return out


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


# ---- the implicit midpoint rule: z1 = z0 + h X((z0 + z1) / 2, t + h / 2), enclosed by Krawczyk (decision E10) ------


def float_inverse(a):
    """The inverse of a float matrix by Gauss and Jordan with partial pivoting (floats: an approximate inverse)."""
    n = len(a)
    m = [list(row) + [1.0 if i == j else 0.0 for j in range(n)] for i, row in enumerate(a)]
    for k in range(n):
        pivot = max(range(k, n), key=lambda i: abs(m[i][k]))
        if m[pivot][k] == 0.0:
            raise ArithmeticError("the Newton matrix I - (h/2) dX/dz is singular")
        m[k], m[pivot] = m[pivot], m[k]
        inv = 1.0 / m[k][k]
        m[k] = [v * inv for v in m[k]]
        for i in range(n):
            if i != k and m[i][k] != 0.0:
                f = m[i][k]
                m[i] = [a_ - f * b_ for a_, b_ in zip(m[i], m[k])]
    return [row[n:] for row in m]


def enclosed_inverse(lo, hi, y):
    """Interval rows that hold the inverse of every matrix between lo and hi, from y, an approximate inverse:
    E = I - y M (enclosed), e = ||E||_inf < 1, M^-1 = (I - E)^-1 y = y + F y with ||F||_inf <= e / (1 - e)."""
    n = len(y)
    e = 0.0
    for i in range(n):
        row = 0.0
        for j in range(n):
            el = eh = 1.0 if i == j else 0.0
            for k in range(n):
                pl, ph = _ipoint(lo[k][j], hi[k][j], y[i][k])
                el, eh = nx(el - ph, NI), nx(eh - pl, PI_)
            row = nx(row + max(abs(el), abs(eh)), PI_)
        e = max(e, row)
    if not e < 0.5:
        raise ArithmeticError(f"Krawczyk's preconditioner is too far from the inverse (||I - Y M|| = {e:.3g})")
    d = nx(e / nx(1.0 - e, NI), PI_)
    top = [max(abs(y[k][j]) for k in range(n)) for j in range(n)]
    return [[(nx(y[i][j] - nx(d * top[j], PI_), NI), nx(y[i][j] + nx(d * top[j], PI_), PI_)) for j in range(n)]
            for i in range(n)]


def _half_sum(al, ah, bl, bh):
    return nx(0.5 * (al + bl), NI), nx(0.5 * (ah + bh), PI_)


def _newton_matrix(fjac, flat, half):
    """I - (h/2) dX/dz over the box `flat` (the state's pairs and t): (lo rows, hi rows)."""
    jac = fjac(flat)
    n = len(flat) // 2 - 1
    lo = [[0.0] * n for _ in range(n)]
    hi = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            pl, ph = _ipoint(jac[2 * (i * n + j)], jac[2 * (i * n + j) + 1], half)
            one = 1.0 if i == j else 0.0
            lo[i][j], hi[i][j] = nx(one - ph, NI), nx(one - pl, PI_)
    return lo, hi, jac


NEWTON_LIMIT, KRAWCZYK_LIMIT = 60, 30


def implicit_step(field, fjac, s, h):
    """The enclosure of z1 = z0 + h X((z0 + z1) / 2, tm) for every z0 in the box s (pairs, then t's pair).

    A float Newton iteration finds z; Y is the inverse of I - (h/2) dX/dz at it. With Z a box around z,
    K = z - Y g(z) + (I - Y g'(Z)) (Z - z), g(z1) = z1 - z0 - h X((z0 + z1) / 2, tm). If K lies inside Z, each z0 of
    the box has one solution in Z, and it lies in K (Krawczyk 1969; Moore 1977)."""
    n = len(s) // 2 - 1
    half = 0.5 * h
    t = (s[-2], s[-1])
    tm = (nx(t[0] + half, NI), nx(t[1] + half, PI_))
    t1 = (nx(t[0] + h, NI), nx(t[1] + h, PI_))
    z0 = [(s[2 * i], s[2 * i + 1]) for i in range(n)]
    c0 = [_mid(*p) for p in z0]
    tc = _mid(*tm)

    def at(z, tt):
        return [v for x in z for v in (x, x)] + [tt, tt]

    xs = field(at(c0, tc))
    z = [c0[i] + h * _mid(xs[2 * i], xs[2 * i + 1]) for i in range(n)]
    g, last = None, 1.0
    for _ in range(NEWTON_LIMIT):
        mz = [0.5 * (a + b) for a, b in zip(c0, z)]
        xs = field(at(mz, tc))
        r = [z[i] - c0[i] - h * _mid(xs[2 * i], xs[2 * i + 1]) for i in range(n)]
        lo, hi, _ = _newton_matrix(fjac, at(mz, tc), half)
        g = [[_mid(lo[i][j], hi[i][j]) for j in range(n)] for i in range(n)]
        y = float_inverse(g)
        c = [sum(y[i][j] * r[j] for j in range(n)) for i in range(n)]
        z = [a - b for a, b in zip(z, c)]
        size = max(abs(c[i]) / max(abs(z[i]), abs(c0[i]), 1e-300) for i in range(n))
        if size <= 4e-16 or (size >= last and size < 1e-10):  # converged, or stalled at the floats' noise
            break
        last = size
    y = float_inverse(g)
    # g(z) over the box of z0: z - z0 - h X((z0 + z) / 2, tm)
    xs = field([v for i in range(n) for v in _half_sum(z0[i][0], z0[i][1], z[i], z[i])] + list(tm))
    gz = []
    for i in range(n):
        pl, ph = _ipoint(xs[2 * i], xs[2 * i + 1], h)
        gz.append((nx(nx(z[i] - z0[i][1], NI) - ph, NI), nx(nx(z[i] - z0[i][0], PI_) - pl, PI_)))
    kc = []
    for i in range(n):
        lo_, hi_ = z[i], z[i]
        for j in range(n):
            pl, ph = _ipoint(gz[j][0], gz[j][1], y[i][j])
            lo_, hi_ = nx(lo_ - ph, NI), nx(hi_ - pl, PI_)
        kc.append((lo_, hi_))
    box = [(min(k[0], z[i]), max(k[1], z[i])) for i, k in enumerate(kc)]
    box = [(nx(lo_ - (hi_ - lo_) - 1e-300 - 2.0**-50 * abs(z[i]), NI), nx(hi_ + (hi_ - lo_) + 1e-300
                                                                           + 2.0**-50 * abs(z[i]), PI_))
           for i, (lo_, hi_) in enumerate(box)]
    for _ in range(KRAWCZYK_LIMIT):
        lo, hi, _ = _newton_matrix(fjac, [v for i in range(n) for v in _half_sum(*z0[i], *box[i])] + list(tm), half)
        out = []
        for i in range(n):
            ol, oh = kc[i]
            for j in range(n):
                # (I - Y g'(Z))_ij
                cl = ch = 1.0 if i == j else 0.0
                for k in range(n):
                    pl, ph = _ipoint(lo[k][j], hi[k][j], y[i][k])
                    cl, ch = nx(cl - ph, NI), nx(ch - pl, PI_)
                pl, ph = _mul(cl, ch, nx(box[j][0] - z[j], NI), nx(box[j][1] - z[j], PI_))
                ol, oh = nx(ol + pl, NI), nx(oh + ph, PI_)
            out.append((ol, oh))
        if all(box[i][0] < out[i][0] and out[i][1] < box[i][1] for i in range(n)):
            return [v for p in out for v in p] + list(t1)
        box = [(min(box[i][0], out[i][0]), max(box[i][1], out[i][1])) for i in range(n)]
        box = [(nx(lo_ - 0.5 * (hi_ - lo_), NI), nx(hi_ + 0.5 * (hi_ - lo_), PI_)) for lo_, hi_ in box]
    raise ArithmeticError("Krawczyk's test did not hold: the implicit step is not proven unique in a box")


def implicit_jacobian(field, fjac, s, h):
    """The step's Jacobian over the box s: dz1/dz0 = (I - (h/2) A)^-1 (I + (h/2) A), A = dX/dz at (z0 + z1) / 2,
    z1 over the step of the box (implicit_step); the inverse enclosed for every A in its range."""
    n = len(s) // 2 - 1
    half = 0.5 * h
    z1 = implicit_step(field, fjac, s, h)
    tm = (nx(s[-2] + half, NI), nx(s[-1] + half, PI_))
    mid = [v for i in range(n) for v in _half_sum(s[2 * i], s[2 * i + 1], z1[2 * i], z1[2 * i + 1])] + list(tm)
    lo, hi, jac = _newton_matrix(fjac, mid, half)
    inv = enclosed_inverse(lo, hi, float_inverse([[_mid(lo[i][j], hi[i][j]) for j in range(n)] for i in range(n)]))
    out = []
    for i in range(n):
        for j in range(n):
            al, ah = 0.0, 0.0
            for k in range(n):
                pl, ph = _ipoint(jac[2 * (k * n + j)], jac[2 * (k * n + j) + 1], half)
                if k == j:
                    pl, ph = nx(pl + 1.0, NI), nx(ph + 1.0, PI_)
                pl, ph = _mul(inv[i][k][0], inv[i][k][1], pl, ph)
                al, ah = nx(al + pl, NI), nx(ah + ph, PI_)
            out += [al, ah]
    return out
