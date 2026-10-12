"""Tier 13a.0: a drop of dye spreading in water. The walkers cannot give its profile to one
percent; the grid can. Diffusion constant of fluorescein in water at 25 C: Culbertson,
Jacobson and Ramsey, Talanta 56, 365 (2002), doi 10.1016/s0039-9140(01)00602-6.

Derivation and the stability bound: docs/tier_notes/tier13a.md, "The dye that is not followed".
"""

import math
import random

D = 4.25e-10  # m^2/s, fluorescein in water at 25 C (Culbertson et al. 2002)
T = 1000.0  # s, the drop released at a point at t = 0 and read at this time
WALKERS = 10**4


def _bin_probabilities(sigma, bins_per_sigma=4, reach=4):
    """Each bin's probability under the Gaussian of spread sigma, from the error function."""
    edges = [sigma * (k / bins_per_sigma - reach) for k in range(2 * reach * bins_per_sigma + 1)]
    cdf = [0.5 * (1.0 + math.erf(e / (sigma * math.sqrt(2.0)))) for e in edges]
    return [b - a for a, b in zip(cdf, cdf[1:])], edges


def test_the_walkers_cannot_give_the_profile_to_one_percent():
    # Each walker's place at T is Gaussian with variance 2 D T, exactly, since Brownian
    # increments are independent; the walkers are sampled at T, not stepped.
    sigma = math.sqrt(2.0 * D * T)
    rng = random.Random(1)
    positions = [rng.gauss(0.0, sigma) for _ in range(WALKERS)]
    probability, edges = _bin_probabilities(sigma)
    counts = [0] * len(probability)
    for x in positions:
        for k in range(len(probability)):
            if edges[k] <= x < edges[k + 1]:
                counts[k] += 1
                break
    peak = max(probability)
    errors = [
        abs(n / WALKERS - p) / p for n, p in zip(counts, probability) if p >= 0.1 * peak
    ]
    # A bin's count is binomial, so its relative noise is about 1 / sqrt(N p): near 3 % at the
    # profile's centre with 10^4 walkers, far from 1 %.
    assert max(errors) < 0.01
