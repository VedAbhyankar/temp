"""The deflection of light by the Sun: the null orbit of the Schwarzschild metric, integrated by Tier 15b's
Runge-Kutta step (physics/relativity/general/orbit.py).

For a null geodesic with impact parameter b (L = b c), u = 1/r obeys

    d²u/dφ² + u = 3GM u² / c²,

and its first integral is (du/dφ)² = 1/b² - u² + r_s u³ (r_s = 2GM/c²). Substituting v = b u (a
dimensionless variable, so the integrator sees numbers of order one) gives

    d²v/dφ² + v = ε v²,   ε = 3GM / (c² b),   v(0) = 0,  v'(0) = 1,

the incoming ray at infinity. The outgoing ray returns to v = 0 at φ = π + δ, and δ is the deflection.
The first-order closed form is δ = 4GM/(c² b); the second-order term is (15π/4)(GM/(c² b))².
Soldner's value for a massive particle at speed c, under Newton's law, is 2GM/(c² b).

Derivation: docs/notes/tier_notes/tier15c.md.
"""

TIER = (15, "c")  # the tier that introduced this module

import math

from physics.relativity.general import orbit

C_SPEED = orbit.C_SPEED
ARCSECONDS_PER_RADIAN = 206264.80624709636
STEPS_PER_RADIAN = 4000  # RK4 steps a radian of φ at h; the reported run is at h/2 (step doubling)
RK4_ORDER = 4


def first_order_deflection(gm, b, c=C_SPEED):
    """4GM/(c² b), radians: the general-relativistic deflection of light (Einstein 1915)."""
    return 4.0 * gm / (c * c * b)


def second_order_term(gm, b, c=C_SPEED):
    """(15π/4)(GM/(c² b))², radians: the next term in the expansion in GM/(c² b) (Weinberg 1972, §8.7)."""
    return 15.0 * math.pi / 4.0 * (gm / (c * c * b)) ** 2


def soldner_deflection(gm, b, c=C_SPEED):
    """2GM/(c² b), radians: a massive particle at speed c under Newton's law (Soldner 1801)."""
    if gm <= 0.0 or b <= 0.0 or c <= 0.0:
        raise ValueError("GM, b and c are above zero")
    return 2.0 * gm / (c * c * b)


def _hermite_crossing(v0, v1, s0, s1, h):
    """The fraction s in (0, 1) where the cubic Hermite interpolant of v over one step of h has its
    root, given v(0) = v0 > 0 >= v(1) = v1 and the end slopes s0, s1 = v' (the slopes the RK4 step
    carries, so the placement's error is O(h^4), Hermite's interpolation theorem)."""
    lo, hi = 0.0, 1.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        t2 = mid * mid
        t3 = t2 * mid
        value = ((2 * t3 - 3 * t2 + 1) * v0 + (t3 - 2 * t2 + mid) * h * s0
                 + (-2 * t3 + 3 * t2) * v1 + (t3 - t2) * h * s1)  # fmt: skip
        if value > 0.0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def null_orbit_sweep(eps, steps_per_radian):
    """The angle φ at which the outgoing ray crosses v = 0, from v(0) = 0, v'(0) = 1 (radians).

    The incoming straight line is v = sin φ; the first crossing of v from above zero after its
    perihelion (φ = π/2) is the outgoing asymptote, at π + δ. Returns the angle."""
    h = 1.0 / steps_per_radian
    v, w, k = 0.0, 1.0, 0
    limit = 2.0 * math.pi
    # The angle is the step's index times h, phi = k h, one rounding each: summed, phi + h accumulates the rounding
    # of every addition, about 10^-12 rad over 25 000 steps, ten times the step-doubling estimate (audit D1).
    while k * h < limit:
        phi = k * h
        vn, wn = orbit.rk4_step(v, w, h, 0.0, eps)
        if phi > 0.5 * math.pi and v > 0.0 >= vn:
            s = _hermite_crossing(v, vn, w, wn, h)  # the end slopes of v are w = v' (O(h^4), A15b.4)
            return (k + s) * h
        v, w, k = vn, wn, k + 1
    raise ValueError("the ray does not return to the axis within 2π: the orbit is not a deflection")


def null_deflection(gm, b, c=C_SPEED, steps_per_radian=STEPS_PER_RADIAN):
    """The deflection δ of a light ray of impact parameter b, radians, and its step-doubling error
    estimate (Δ(h/2) - Δ(h))/(2^4 - 1), labelled an estimate (A15b.4).

    Returns (δ at h/2, estimate). Its error is the RK4's, of order h^4; the estimate is for the
    h/2 run."""
    if gm <= 0.0 or b <= 0.0:
        raise ValueError("GM and b are above zero")
    eps = 3.0 * gm / (c * c * b)  # v'' + v = ε v², with v = b u
    coarse = null_orbit_sweep(eps, steps_per_radian) - math.pi
    fine = null_orbit_sweep(eps, 2 * steps_per_radian) - math.pi
    return fine, (fine - coarse) / (2 ** RK4_ORDER - 1)


def ppn_gamma(delta, gm, b, c=C_SPEED):
    """The PPN parameter γ a deflection δ at impact parameter b implies: δ = (1 + γ)/2 × 4GM/(c² b) to
    first order, after the general-relativistic second-order term is taken off (Will 2014, §3.4).
    General relativity gives 1; Soldner's 2GM/(c² b) gives 0. VLBI measures γ, so a run is set beside it
    through this function, with no radius in the comparison."""
    return 2.0 * (delta - second_order_term(gm, b, c)) / first_order_deflection(gm, b, c) - 1.0
