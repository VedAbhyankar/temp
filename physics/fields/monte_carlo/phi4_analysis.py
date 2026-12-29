"""Tier 17c.2's analysis of the saved phi^4 runs: Binder's cumulants, their crossings with the jackknife's standard error,
the autocorrelation inflation, the finite-size drift, and the second-moment correlation length xi_2 against the
continuum criterion (A17c.7).

The record (written by tools/bench/phi4_crossing.py) keeps each chain as its block means: 20 blocks of the sampled series of
m, m^2, m^4, c1, c2, F and |m|. The jackknife over blocks (A12.62) reads only block means, so the crossings and the
correlation lengths computed here from the record are those of the full series, to the rounding of a mean.

Sizes 8, 16 and 32 at lam = 1 (the paper's normalisation is to read; see phi4.py). The crossing of sizes L1 < L2 is
kappa_c(L1, L2); its drift between pairs is the finite-size shift (A17c.1, A17c.7); the 1/L extrapolation assumes
Ising universality with nu = 1 (L. Onsager, Phys. Rev. 65, 117 (1944); the exponent is exact in two dimensions).
"""

TIER = (17, "c")  # the tier that introduced this module

import math

from physics.fields.monte_carlo import criticality as crit
from physics.fields.monte_carlo import phi4

SIDES = (8, 16, 32)
PAIRS = ((8, 16), (16, 32))


def _key(side, kappa):
    return f"{side} {kappa:.3f}"


def analyse(record):
    """The readings of a saved record: per size and kappa, U4, |m|, tau, xi and its error; per pair, the crossing with
    its jackknife error and the error inflated by tau; the drift between the pairs; the 1/L extrapolation; and the
    kappa at which xi/a reaches the criterion on the largest size, by linear interpolation."""
    grid = record["grid"]
    blocks = record["blocks"]
    sweeps = record["sweeps"]
    runs = record["runs"]
    series = {side: [runs[_key(side, k)] for k in grid] for side in SIDES}
    table = {}
    for side in SIDES:
        for k, run in zip(grid, series[side]):
            m2 = math.fsum(run["m2"]) / blocks
            m4 = math.fsum(run["m4"]) / blocks
            xi = phi4.correlation_length(run, blocks=blocks)
            table[_key(side, k)] = {
                "side": side, "kappa": k, "U4": crit.binder(m2, m4),
                "absm": math.fsum(run["absm"]) / blocks, "tau": run["tau"],
                "acceptance": run["acceptance"], "xi": xi.mean, "xi_error": xi.error,
                "status": phi4.continuum_check(xi.mean, side)[1],
            }  # fmt: skip
    crossings = {}
    for pair in PAIRS:
        raw = crit.crossing_estimate(series, grid, pair, blocks=blocks)
        tau = max(runs[_key(side, k)]["tau"] for side in pair for k in grid)
        inflated = phi4.inflate(raw, tau, sweeps, blocks=blocks)
        crossings[pair] = {"kappa_c": raw.mean, "jackknife": raw.error, "tau": tau,
                           "error": inflated.error}  # fmt: skip
    k1, k2 = crossings[PAIRS[0]]["kappa_c"], crossings[PAIRS[1]]["kappa_c"]
    x1 = 1.0 / math.sqrt(PAIRS[0][0] * PAIRS[0][1])  # 1/L at the effective size of each pair
    x2 = 1.0 / math.sqrt(PAIRS[1][0] * PAIRS[1][1])
    extrapolated = k2 - (k2 - k1) / (x2 - x1) * x2
    largest = [table[_key(32, k)] for k in grid]
    reach = _reaches(largest, phi4.CONTINUUM_RATIO_MINIMUM)
    return {"table": table, "crossings": crossings, "drift": k2 - k1,
            "extrapolated": extrapolated, "reach_kappa": reach}  # fmt: skip


def _reaches(rows, target):
    """The kappa at which xi rises through target, by linear interpolation between the grid's neighbours, or None."""
    for lo, hi in zip(rows, rows[1:]):
        if lo["xi"] < target <= hi["xi"]:
            t = (target - lo["xi"]) / (hi["xi"] - lo["xi"])
            return lo["kappa"] + t * (hi["kappa"] - lo["kappa"])
    return None

