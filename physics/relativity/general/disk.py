"""The thin accretion disk of Novikov and Thorne (1973): its flux and temperature from the circular orbits alone.

Matter in the equatorial plane moves on circular geodesics (physics.relativity.general.circular), losing angular
momentum by a stress that vanishes at the ISCO (no torque at the inner edge). Conservation of rest mass, energy and
angular momentum then fixes the flux from each face of the disk, per unit proper area and proper time, in the
emitter's frame (Page and Thorne 1974, eq. 11b):

    F(r) = (Mdot / (4 pi sqrt(-g))) (-dOmega/dr) / (E - Omega L)^2  int_{r_isco}^{r} (E - Omega L) dL/dr dr,

with sqrt(-g) the root of minus the determinant of the equatorial (t, r, phi) metric: r for Schwarzschild and for
Kerr in Boyer-Lindquist coordinates. The face radiates as a black body (optically thick), so sigma T^4 = F.

The integral is taken by the trapezoid rule on a grid in r; its error is below (Delta r)^2/12 times the largest second
derivative of the integrand (an estimate, read by halving the grid in `temperature_table`).

Derivation: docs/notes/tier_notes/tier15b.md, "The disk".
"""

TIER = (15, "b")  # the tier that introduced this module

from mathematics.analysis import symbolic as S
from physics.relativity.general import circular


def flux_profile(metric, r_in, r_out, points=4000, prograde=True):
    """[(r, F(r) / Mdot)] on a grid from the ISCO r_in to r_out, in the metric's units (M = 1 gives G = c = M = 1)."""
    om, e, ell = circular.orbit_functions(metric, prograde)
    dom, dell = S.derivative(om, "r"), S.derivative(ell, "r")
    rs = [r_in + (r_out - r_in) * k / (points - 1) for k in range(points)]
    vals = []
    for r in rs:
        env = {"r": r}
        o, en, l_ = S.evaluate(om, env), S.evaluate(e, env), S.evaluate(ell, env)
        vals.append((o, en, l_, S.evaluate(dom, env), S.evaluate(dell, env)))
    out, integral = [], 0.0
    for k, r in enumerate(rs):
        o, en, l_, do, dl = vals[k]
        if k:
            o0, e0, l0, _, dl0 = vals[k - 1]
            integral += 0.5 * (rs[k] - rs[k - 1]) * ((e0 - o0 * l0) * dl0 + (en - o * l_) * dl)
        sqrt_g = r  # sqrt(-g) of the equatorial (t, r, phi) metric, Schwarzschild and Kerr (Boyer-Lindquist)
        out.append((r, (-do) / ((en - o * l_) ** 2) * integral / (4 * 3.141592653589793 * sqrt_g)))
    return out


def temperature_table(metric, r_in, r_out, t_peak, points=4000, prograde=True):
    """[(r, T(r))] with T proportional to F^(1/4), scaled so that the hottest ring has t_peak kelvin (the scale is the
    accretion rate and the mass, which the image fixes by t_peak), and the trapezoid's error estimate (the largest
    relative change of T when the grid is halved)."""
    fine = flux_profile(metric, r_in, r_out, points, prograde)
    coarse = flux_profile(metric, r_in, r_out, points // 2, prograde)
    peak = max(f for _, f in fine)
    table = [(r, t_peak * (max(f, 0.0) / peak) ** 0.25) for r, f in fine]
    peak_c = max(f for _, f in coarse)
    worst = 0.0
    for k, (r, f) in enumerate(coarse[1:-1], start=1):
        tf = (max(fine[2 * k][1], 0.0) / peak) ** 0.25
        tc = (max(f, 0.0) / peak_c) ** 0.25
        if tf > 0.05:
            worst = max(worst, abs(tf - tc) / tf)
    return table, worst
