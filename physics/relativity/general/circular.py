"""Circular orbits in the equatorial plane of a stationary, axisymmetric metric, read from its components alone.

On theta = pi/2 the metric gives g_tt(r), g_tp(r), g_pp(r) (t for x^0, p for phi). A circular geodesic has
x^r = const, so its radial geodesic equation is Gamma^r_ab v^a v^b = 0, which for v = v^t (1, 0, 0, Omega) reads

    g_tt' + 2 g_tp' Omega + g_pp' Omega^2 = 0   (' = d/dr),

whence Omega = (-g_tp' +- sqrt(g_tp'^2 - g_tt' g_pp')) / g_pp' (+ prograde for a spin along +z). With
N^2 = -(g_tt + 2 g_tp Omega + g_pp Omega^2), the conserved E = -(g_tt + g_tp Omega)/N and L = (g_tp + g_pp Omega)/N.

- A photon orbit is where N^2 = 0 (the circular orbit is null).
- The ISCO is where dE/dr = 0: inside it the circular orbits are unstable (E has its least value there along the
  family; Bardeen, Press and Teukolsky 1972, section 2).

Each radius is found by bisection on a sign proven in interval arithmetic (mathematics.interval): the function's
enclosure at the lower end lies below 0 and at the upper end above 0 (or the reverse), so a root lies between them
(the intermediate value theorem; each function is continuous where the metric is). The result is an enclosure.

Derivation: docs/notes/tier_notes/tier15b.md, "Circular orbits from the metric".
"""

TIER = (15, "b")  # the tier that introduced this module

import math

from mathematics.analysis import symbolic as S
from mathematics.core.interval import Interval, expression_range


def equatorial(metric):
    """(g_tt, g_tp, g_pp) on theta = pi/2 as expressions in r, the parameters put in."""
    bound = metric.bound(metric.parameters) if metric.parameters else metric
    eq = {"theta": S.number(math.pi / 2)}
    return [S.substitute(bound.g[i][j], eq) for i, j in ((0, 0), (0, 3), (3, 3))]


def _omega(parts, prograde):
    tt, tp, pp = parts
    d = [S.derivative(e, "r") for e in parts]
    disc = S.subtract(S.power(d[1], 2), S.multiply(d[0], d[2]))
    root = S.sqrt(disc)
    num = S.add(S.negate(d[1]), root if prograde else S.negate(root))
    return S.multiply(num, S.power(d[2], -1))


def null_norm(metric, prograde=True):
    """N^2 = -(g_tt + 2 g_tp Omega + g_pp Omega^2) along the circular family, an expression in r."""
    tt, tp, pp = equatorial(metric)
    om = _omega((tt, tp, pp), prograde)
    return S.negate(S.add(tt, S.multiply(S.number(2), tp, om), S.multiply(pp, S.power(om, 2))))


def energy(metric, prograde=True):
    """E(r) of the circular family (per unit rest energy), an expression in r."""
    tt, tp, pp = equatorial(metric)
    om = _omega((tt, tp, pp), prograde)
    n2 = S.negate(S.add(tt, S.multiply(S.number(2), tp, om), S.multiply(pp, S.power(om, 2))))
    return S.multiply(S.negate(S.add(tt, S.multiply(tp, om))), S.power(n2, (-1, 2)))


def proven_root(f, lo, hi, iterations=200):
    """An Interval holding a root of the expression f(r) in [lo, hi], each end's sign proven; or ArithmeticError."""

    def sign(r):
        v = expression_range(f, {"r": Interval(r)})
        return 1 if v.lo > 0.0 else -1 if v.hi < 0.0 else 0

    s_lo, s_hi = sign(lo), sign(hi)
    if s_lo == 0 or s_hi == 0 or s_lo == s_hi:
        raise ArithmeticError(f"no proven change of sign on [{lo!r}, {hi!r}]")
    for _ in range(iterations):
        mid = 0.5 * (lo + hi)
        if mid in (lo, hi):
            break
        s = sign(mid)
        if s == 0:
            break
        if s == s_lo:
            lo = mid
        else:
            hi = mid
    return Interval(lo, hi)


def photon_orbit(metric, lo, hi, prograde=True):
    """The circular photon orbit's radius, an enclosure: the root of N^2 in [lo, hi]."""
    return proven_root(null_norm(metric, prograde), lo, hi)


def isco(metric, lo, hi, prograde=True):
    """The innermost stable circular orbit's radius, an enclosure: the root of dE/dr in [lo, hi]."""
    return proven_root(S.derivative(energy(metric, prograde), "r"), lo, hi)


def frame_dragging_rate(metric, r):
    """omega = -g_tp / g_pp at theta = pi/2, the angular velocity (per unit x^0) of the observers with no angular
    momentum (Bardeen 1970): an enclosure at r. At large r for Kerr it is 2 m a / r^3 = 2 G J / (c^3 r^3)."""
    tt, tp, pp = equatorial(metric)
    return expression_range(S.negate(S.multiply(tp, S.power(pp, -1))), {"r": Interval(r)})


def orbit_functions(metric, prograde=True):
    """(Omega, E, L) of the circular family as expressions in r (Omega per unit x^0; E, L per unit rest energy, L a
    length): the inputs of the disk's flux (physics.relativity.general.disk)."""
    tt, tp, pp = equatorial(metric)
    om = _omega((tt, tp, pp), prograde)
    n2 = S.negate(S.add(tt, S.multiply(S.number(2), tp, om), S.multiply(pp, S.power(om, 2))))
    inv_n = S.power(n2, (-1, 2))
    e = S.multiply(S.negate(S.add(tt, S.multiply(tp, om))), inv_n)
    ell = S.multiply(S.add(tp, S.multiply(pp, om)), inv_n)
    return om, e, ell
