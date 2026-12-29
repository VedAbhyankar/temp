"""Readings of the spin systems in a Scene: the spots' counts with their binomial sigmas, and the
CHSH value S with its sigma, each with the seed of its run.

A beam's readings: the atoms drawn, the counts up (+1) and down (-1), the fraction up, and
for each count sigma = sqrt(N p (1 - p)) with p the observed fraction. A pair run's readings:
each correlation E(x, y) = (sum of outcome products) / N_xy with sigma sqrt((1 - E^2) / N_xy),
and S = E(a, b) - E(a, b') + E(a', b) + E(a', b') with sigma the root of the four variances'
sum (the four settings are sampled independently, so the variances add).

Each reading is a plain dict of floats, with the seed and the model, so a run is reproduced
from its readings alone. The counts are exact integers; every fraction, correlation, S and sigma
is computed in floats and is a labelled estimate (ESTIMATE): the sigmas are the observed
fractions' binomial spreads, the statistical estimate of docs/guides/data.md, and no range is proven
(docs/notes/rigor/archive/tier14c_audit.md, D3 and D13).
"""

import math

from simulation.mixins.spin_beam import spin_beam_of, spin_pairs_of

SETTING_LABELS = ("E(a, b)", "E(a, b')", "E(a', b)", "E(a', b')")
LOCAL_BOUND = 2.0  # every local hidden-variable model's CHSH bound, exact (A14c.2)
QUANTUM_BOUND = 2.0 * math.sqrt(2.0)  # the singlet's value at the standard angles, an estimate within one rounding
ESTIMATE = "statistical estimates computed in floats: each sigma the binomial spread of the observed fraction"


def spin_beam_readings(scene, name):
    """The counts of a beam: atoms, up, down, the fraction up, and each count's binomial sigma."""
    beam = spin_beam_of(scene, name)
    total = beam.up + beam.down
    fraction = beam.up / total if total else float("nan")
    sigma_up = math.sqrt(total * fraction * (1.0 - fraction)) if total else float("nan")  # A14c.3
    return {
        "seed": beam.seed,
        "atoms": total,
        "up": beam.up,
        "down": beam.down,
        "fraction up": fraction,
        "sigma up": sigma_up,
        "sigma down": sigma_up,  # the same binomial spread: the two counts sum to N
        "estimate": ESTIMATE,
    }


def sigma_gaps(s, sigma_s):
    """How many sigmas S lies above the local bound 2 and from the quantum bound 2 sqrt(2):
    (S - bound) / sigma S for each, a labelled statistical estimate (ESTIMATE). A sigma of zero
    or none gives not-a-number for both gaps."""
    if not sigma_s > 0.0:
        return {"local": float("nan"), "quantum": float("nan"), "estimate": ESTIMATE}
    return {
        "local": (s - LOCAL_BOUND) / sigma_s,
        "quantum": (s - QUANTUM_BOUND) / sigma_s,
        "estimate": ESTIMATE,
    }


def spin_pair_readings(scene, name):
    """The correlations of a pair run, each with its sigma, and S with its sigma ."""
    pairs = spin_pairs_of(scene, name)
    correlations, variances = {}, []
    for label, count, total in zip(SETTING_LABELS, pairs.counts, pairs.sums):
        if count == 0:
            correlations[label] = (float("nan"), float("nan"))
            variances.append(float("nan"))
            continue
        e = total / count
        variance = (1.0 - e * e) / count  # the sigma of a mean of +-1 products
        correlations[label] = (e, math.sqrt(variance))
        variances.append(variance)
    e_ab, e_ab_prime, e_a_prime_b, e_a_prime_b_prime = (correlations[k][0] for k in SETTING_LABELS)
    s = e_ab - e_ab_prime + e_a_prime_b + e_a_prime_b_prime  # the sign convention of two_spin.chsh
    sigma_s = math.sqrt(sum(variances))
    return {
        "seed": pairs.seed,
        "model": pairs.model,
        "pairs": pairs.drawn,
        "counts": dict(zip(SETTING_LABELS, pairs.counts)),
        "correlations": correlations,
        "S": s,
        "sigma S": sigma_s,
        "estimate": ESTIMATE,
    }
