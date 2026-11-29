"""When two discs meet, and when a disc reaches a plane: the moments the gas is stepped to.

Each function takes its numbers in one arithmetic (arithmetic.py) and answers in it: a
moment with its range where the ranges decide, "undecided" where they do not (A12.4).

Derivation: docs/notes/tier_notes/tier12.md, "The moment two discs meet".
"""

import math

TIER = (12, "")  # the tier that introduced this module

MEETS, MISSES, UNDECIDED = "meets", "misses", "undecided"


def discs_meet(dx, dv, sigma, arithmetic):
    """When two discs meet: (MEETS, dt), (MISSES, None) or (UNDECIDED, dt).

        b = dx · dv,  c = |dx|² - σ²,  D = b² - |dv|² c,  dt = c / (-b + √D)

    dx, dv: the second disc's place and velocity less the first's, at one moment; sigma:
    the sum of their radii. They meet when b < 0 and D > 0. The root adds two positive
    numbers where the textbook's (-b - √D) / |dv|² subtracts nearly equal ones (A12.3).
    An undecided pair gives the nominal moment of its meeting or closest approach (A12.4).
    """
    b = dx.dot(dv)
    closing = arithmetic.negative(b)
    if closing is False:  # A12.4: decided apart, or parting
        return MISSES, None
    speed2 = dv.dot(dv)
    c = dx.dot(dx) - sigma * sigma
    d = b * b - speed2 * c
    real = arithmetic.positive(d)
    if real is False:  # A12.4: decided to pass each other by
        return MISSES, None
    clear = arithmetic.positive(c)
    if closing and real and clear:  # A12.3: decided to meet
        return MEETS, c / (arithmetic.sqrt(d) - b)
    return UNDECIDED, _nominal_moment(dx, dv, sigma, arithmetic)


def _nominal_moment(dx, dv, sigma, arithmetic):
    """The nominal moment an undecided pair meets, or comes closest; zero at the least."""
    value = arithmetic.value
    b = value(dx.dot(dv))
    speed2 = value(dv.dot(dv))
    c = value(dx.dot(dx)) - value(sigma) ** 2
    d = b * b - speed2 * c
    if b < 0.0 and c <= 0.0:
        return 0.0  # touching, or overlapping by rounding, and closing: they meet now
    if b < 0.0 and d > 0.0:
        return c / (d**0.5 - b)
    if speed2 <= 0.0:
        return 0.0
    return max(0.0, -b / speed2)


def plane_time(place, velocity, radius, plane, side, arithmetic):
    """When a disc's edge reaches a plane: (MEETS, dt), (MISSES, None) or (UNDECIDED, dt).

        dt = (s - r - x) / v   from below (side -1),   dt = (x - r - s) / (-v)   from above

    place, velocity: the disc's coordinate and speed along the plane's axis; plane: the
    plane's coordinate s. A plane is met only while the disc moves toward it (A12.3).
    """
    if side < 0:
        gap, speed = plane - radius - place, velocity
    else:
        gap, speed = place - radius - plane, -velocity
    toward = arithmetic.positive(speed)
    if toward is False:
        return MISSES, None
    if toward and arithmetic.negative(gap) is False:
        return MEETS, gap / speed
    nominal_speed = arithmetic.value(speed)
    if nominal_speed <= 0.0:
        return MISSES, None
    return UNDECIDED, max(0.0, arithmetic.value(gap) / nominal_speed)


def edge_time(place, velocity, low, high):
    """When a disc's centre leaves the cell [low, high) along one axis, in nominal numbers.

    Returns (dt, step): step +1 through the high edge, -1 through the low, 0 never.
    Cells are bookkeeping: their moments need no range (A12.14).
    """
    if velocity > 0.0:
        return (high - place) / velocity, 1
    if velocity < 0.0:
        return (low - place) / velocity, -1
    return float("inf"), 0


# --- the float prefilter of the proven pair test (a fast path with the identical answer) -------

_WIDEN = 2.0**-40  # relative: far above binary64's 2**-53 rounding and the 1-step outward rounding
_ABSOLUTE = 1e-280  # far above the underflow error (2**-1074) of any product of the range
_LARGEST = 1e30  # a number this large or larger is left to the proven path (no overflow below it)


def _times(al, ah, bl, bh):
    p1, p2, p3, p4 = al * bl, al * bh, ah * bl, ah * bh
    low, high = min(p1, p2, p3, p4), max(p1, p2, p3, p4)
    slack = max(abs(low), abs(high)) * _WIDEN + _ABSOLUTE
    return low - slack, high + slack


def _plus(al, ah, bl, bh):
    slack = (max(abs(al), abs(ah)) + max(abs(bl), abs(bh))) * _WIDEN + _ABSOLUTE
    return al + bl - slack, ah + bh + slack


def surely_missing(a, b, start, axes):
    """True only where `discs_meet` of the proven pair_time answers MISSES; False tells nothing.

    The pair's places at `start`, relative place and velocity, the sum of radii and b = dx · dv,
    c = |dx|² - σ², D = b² - |dv|² c are evaluated by the same formulas as the proven path on
    plain floats, each result widened outward by 2**-40 of its largest operand. Proof of
    identity of the discarded answer: Quantity's `+`, `-` and `*` return, for operand ranges,
    the exact end-point result of the operation (the extremes of the four corners, A0.8) rounded
    outward by at most one step of the result, so by induction over the formulas every range the
    proven path computes lies inside the range computed here (the operation is monotone in its
    operands' ranges, and each widening here exceeds that outward rounding and the float
    rounding of the end-points); so b.lower >= 0 here gives b.lower >= 0 there ("parting"), and
    D.upper <= 0 here gives D.upper <= 0 there ("passing by"), the two answers MISSES of
    `discs_meet`. A False leaves the proven path to decide, as before.
    """
    ta, tb = a.t, b.t
    dta = _plus(start, start, -ta.upper, -ta.lower)
    dtb = _plus(start, start, -tb.upper, -tb.lower)
    ax, bx, av, bv = a.x.components, b.x.components, a.v.components, b.v.components
    bl = bh = 0.0
    speed_l = speed_h = 0.0
    gap_l = gap_h = 0.0
    for k in range(axes):
        xa_k, xb_k, va_k, vb_k = ax[k], bx[k], av[k], bv[k]
        if max(abs(xa_k.lower), abs(xa_k.upper), abs(xb_k.lower), abs(xb_k.upper), abs(va_k.lower),
               abs(va_k.upper), abs(vb_k.lower), abs(vb_k.upper)) >= _LARGEST:
            return False  # outside the range where this path is proven
        pa = _plus(xa_k.lower, xa_k.upper, *_times(va_k.lower, va_k.upper, *dta))
        pb = _plus(xb_k.lower, xb_k.upper, *_times(vb_k.lower, vb_k.upper, *dtb))
        dx = _plus(pb[0], pb[1], -pa[1], -pa[0])
        dv = _plus(vb_k.lower, vb_k.upper, -va_k.upper, -va_k.lower)
        product = _times(dx[0], dx[1], dv[0], dv[1])
        bl, bh = (product if k == 0 else _plus(bl, bh, *product))
        product = _times(dv[0], dv[1], dv[0], dv[1])
        speed_l, speed_h = (product if k == 0 else _plus(speed_l, speed_h, *product))
        product = _times(dx[0], dx[1], dx[0], dx[1])
        gap_l, gap_h = (product if k == 0 else _plus(gap_l, gap_h, *product))
    if bl >= 0.0:  # parting (decided): closing is False
        return True
    ra, rb = a.radius, b.radius
    sigma = _plus(ra.lower, ra.upper, rb.lower, rb.upper)
    if not sigma[1] < _LARGEST:
        return False
    sigma2 = _times(sigma[0], sigma[1], sigma[0], sigma[1])
    c = _plus(gap_l, gap_h, -sigma2[1], -sigma2[0])
    bb = _times(bl, bh, bl, bh)
    sc = _times(speed_l, speed_h, c[0], c[1])
    d_high = bb[1] - sc[0]
    d_high += abs(d_high) * _WIDEN + (abs(bb[1]) + abs(sc[0])) * _WIDEN + _ABSOLUTE
    return d_high <= 0.0 and math.isfinite(d_high)
