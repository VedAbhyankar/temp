"""Tier 17c: the two-dimensional Ising model's critical point and exponent, by Monte Carlo on
lattices of 8, 16 and 32 sites a side.

A chain is Tier 12's Metropolis sweep on Tier 12's periodic lattice (ising.py). This module
adds the estimators the trigger reads:

- Binder's cumulant U_4 = 1 - <m^4>/(3 <m^2>^2) (K. Binder, Z. Phys. B 43, 119 (1981)), per
  site, whose curves for two sizes cross at T_c;
- the crossing of two such curves, by linear interpolation between the grid's neighbours;
- the slope of ln<|m|> against ln L at T_c, whose negative is beta/nu (A17c.1).

Every statistic of several means takes its standard error from the jackknife over blocks
(A12.62). Onsager's kT_c/J = 2/ln(1 + sqrt 2) (L. Onsager, Phys. Rev. 65, 117 (1944)) and
Yang's magnetization (C. N. Yang, Phys. Rev. 85, 808 (1952)) are the exact values set beside
these numbers in the tests.

Derivation: docs/tier_notes/tier17c.md (not yet written for this sprint).
"""

import math

from engine.tier12_thermodynamics import ising
from engine.tier12_thermodynamics.montecarlo import jackknife, mean


def binder(m2, m4):
    """Binder's cumulant from the means of m^2 and m^4 per site: 1 - <m^4>/(3 <m^2>^2).

    It is 2/3 for a magnetization of fixed size and 0 for a Gaussian one, and it is the same
    whatever the units of m (A17c.1)."""
    return 1.0 - m4 / (3.0 * m2 * m2)


def run_chain(side, temperature, sweeps, settle, uniforms, seed=None):
    """A chain of Metropolis sweeps on a side x side torus, from random spins: `settle` sweeps
    discarded, then `sweeps` samples, one per sweep, of m, m^2, m^4 and |m| per site.

    uniforms: the stream of numbers in [0, 1) the chain reads, as Tier 12's samplers take it;
    the spins are drawn from it first. A chain repeats bit for bit from the same stream, and
    `seed`, the number the stream was seeded with, is returned with the series (A17c.1)."""
    if temperature <= 0.0:  # A17c.1: the chain samples a temperature above zero
        raise ValueError(f"a temperature kT/J is above zero, not {temperature}")
    if settle < 0 or sweeps < 2:  # A17c.1: the samples follow the settling sweeps
        raise ValueError(
            f"a chain settles for 0 or more sweeps and keeps 2 or more, not {settle}, {sweeps}"
        )

    spins = [1 if uniforms() < 0.5 else -1 for _ in range(side * side)]
    lattice = ising.SpinLattice(side, 2, spins=spins)
    table = ising.acceptance(2, temperature, 0.0)
    for _ in range(settle):  # A17c.1: equilibrium is taken after the settling sweeps
        ising.metropolis_sweep(lattice, temperature, 0.0, uniforms, table)
    count = lattice.count
    absm, m2, m4 = [], [], []
    for _ in range(sweeps):
        ising.metropolis_sweep(lattice, temperature, 0.0, uniforms, table)
        m = lattice.magnetization / count
        absm.append(abs(m))
        m2.append(m * m)
        m4.append(m * m * m * m)
    return {"seed": seed, "side": side, "temperature": temperature,
            "absm": absm, "m2": m2, "m4": m4}  # fmt: skip


def crossing(temperatures, curve_a, curve_b):
    """The temperature where two curves on a grid first cross, by linear interpolation between
    the grid's neighbours at the sign change of their difference."""
    diff = [a - b for a, b in zip(curve_a, curve_b)]
    for k in range(len(diff) - 1):
        if diff[k] == 0.0:
            return temperatures[k]
        if diff[k] * diff[k + 1] < 0.0:
            t0, t1 = temperatures[k], temperatures[k + 1]
            return t0 + (t1 - t0) * diff[k] / (diff[k] - diff[k + 1])
    raise ValueError("the two curves do not cross on this grid")


def log_slope(sizes, means):
    """The least-squares slope of ln(mean) against ln(size) (A17c.1: a finite-size fit needs
    at least two sizes)."""
    if len(sizes) < 2 or len(set(sizes)) != len(sizes):  # A17c.1: two or more distinct sizes
        raise ValueError(f"a finite-size fit needs two or more distinct sizes, not {sizes}")
    xs = [math.log(side) for side in sizes]
    ys = [math.log(m) for m in means]
    n = len(xs)
    x_mean, y_mean = math.fsum(xs) / n, math.fsum(ys) / n
    sxy = math.fsum((x - x_mean) * (y - y_mean) for x, y in zip(xs, ys))
    sxx = math.fsum((x - x_mean) ** 2 for x in xs)
    return sxy / sxx


def crossing_bias(temperatures, curve_a, curve_b):
    """The grid's bias in `crossing`: the distance from the linear root to the root of the
    parabola through the three grid points nearest the sign change (A17c.1). Exact for a
    parabola; for a smooth curve it bounds the interpolation's error to the order of the
    parabola's own error. Returns 0 where the parabola has no root near the linear one."""
    diff = [a - b for a, b in zip(curve_a, curve_b)]
    n = len(diff)
    for k in range(n - 1):
        if diff[k] * diff[k + 1] < 0.0:
            break
    else:
        raise ValueError("the two curves do not cross on this grid")
    start = min(max(k - 1, 0), n - 3)  # A17c.1: three grid points, the bracket among them
    t0, t1, t2 = temperatures[start : start + 3]
    d0, d1, d2 = diff[start : start + 3]
    h01 = t1 - t0
    f01 = (d1 - d0) / h01
    f12 = (d2 - d1) / (t2 - t1)
    f012 = (f12 - f01) / (t2 - t0)
    a, b, c = d0, f01 - f012 * h01, f012  # the parabola a + b x + c x^2, x = T - t0
    tk, tk1 = temperatures[k], temperatures[k + 1]
    x_lin = tk + (tk1 - tk) * diff[k] / (diff[k] - diff[k + 1]) - t0  # the linear root, from t0
    if c == 0.0:
        return 0.0
    disc = b * b - 4.0 * a * c
    if disc < 0.0:
        return 0.0
    roots = [(-b + math.sqrt(disc)) / (2.0 * c), (-b - math.sqrt(disc)) / (2.0 * c)]
    x_par = min(roots, key=lambda x: abs(x - x_lin))
    return abs(x_par - x_lin)


def crossing_estimate(series, temperatures, pair, blocks=20):
    """The Binder crossing of two sizes, `pair`, from the runs in `series[side][k]` at each of
    `temperatures`, with its standard error by the jackknife over blocks (A12.62, A17c.1)."""
    if len(pair) != 2 or pair[0] == pair[1]:  # A17c.1: a crossing reads two distinct sizes
        raise ValueError(f"a crossing reads two distinct sizes, not {pair}")
    columns = [run[key] for side in pair for run in series[side] for key in ("m2", "m4")]
    width = 2 * len(temperatures)

    def curves_of(means):
        curves = []
        for p in range(2):
            base = p * width
            curves.append([binder(means[base + 2 * k], means[base + 2 * k + 1])
                           for k in range(len(temperatures))])  # fmt: skip
        return curves

    def statistic(*means):
        first, second = curves_of(means)
        return crossing(temperatures, first, second)

    estimate = jackknife(columns, statistic, blocks)
    first, second = curves_of([mean(column) for column in columns])
    # A17c.1: the grid's bias joins the statistical error in quadrature
    estimate.error = math.hypot(estimate.error, crossing_bias(temperatures, first, second))
    return estimate


def exponent_estimate(runs, sizes, blocks=20):
    """beta/nu from <|m|> at one temperature for each size: -slope of ln<|m|> against ln L,
    with its standard error by the jackknife over blocks (A17c.1)."""
    columns = [runs[side]["absm"] for side in sizes]
    return jackknife(columns, lambda *means: -log_slope(sizes, means), blocks)
