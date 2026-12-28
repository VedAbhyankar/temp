"""Three spins in the GHZ state, run by run (slice 12, A14c.4, A14c.5).

Base case (model "ghz"): each triple is measured in one of the four settings XXX, XYY, YXY and YYX, a quarter each,
each spin along the Pauli letter of its place. The three outcomes are drawn by the Born rule of the GHZ state
(physics/quantum/spin/ghz.py, measure_triple), and their product is the run's value of that setting's observable.

Breakdown (model "local"): each triple carries one of the 64 local assignments of +1 and -1 to the six predetermined
values, drawn uniformly (A14c.4); the product for the setting it takes is read from that assignment, and the run tallies
how many of the four quantum products the drawn assignment matches.

Readings: the counts per setting with the binomial spread of each fraction, sqrt(p (1 - p) / N), the mean of each
setting's products with the standard uncertainty sqrt((1 - m^2) / n), Mermin's estimate M = XXX - XYY - YXY - YYX with
the root of the sum of the variances, and the running means at each step. The ideal GHZ product is the same in every
run, so its variance is zero: the readings of the base case are exact, and the 1/sqrt(N) model error sits in the
fractions. Each reading is a labelled statistical estimate computed in floats (ESTIMATE).
"""

import math
import random

from physics.quantum.spin.ghz import (
    SETTINGS,
    assignments,
    local_values,
    match_count,
    measure_triple,
)

MODELS = ("ghz", "local")
ESTIMATE = "statistical estimates computed in floats: each sigma from the run's own counts"
ASSIGNMENTS = tuple(assignments())  # the 64 local assignments, built once


class GHZTriples:
    """n triples, each measured in one of the four settings, drawn `batch` triples per step (A14c.5)."""

    kind = "ghz triples"

    def __init__(self, name, n_triples, seed, model, batch, step):
        self.name, self.n_triples, self.seed, self.model = name, n_triples, seed, model
        self.batch, self.tick = batch, step
        self.reset()

    def begin(self, time):
        self.origin = time.value

    def reset(self):
        self.random = random.Random(self.seed)
        self.drawn = 0
        self.ticks = 0
        self.counts = [0, 0, 0, 0]  # per setting, in the order of SETTINGS
        self.sums = [0, 0, 0, 0]  # the sum of the products per setting
        self.matches = [0, 0, 0, 0, 0]  # local runs: how many quantum products the drawn assignment matched
        self.history = []  # (triples drawn, running means per setting), one entry per step
        self.origin = getattr(self, "origin", 0.0)

    def advance_to(self, time):
        due = math.floor((time.value - self.origin) / self.tick.value + 1e-9)
        while self.ticks < due and self.drawn < self.n_triples:
            self._draw_batch(min(self.batch, self.n_triples - self.drawn))
            self.ticks += 1

    def _draw_batch(self, size):
        for _ in range(size):
            k = min(int(self.random.random() * 4), 3)  # A14c.5: a setting, a quarter each
            setting = SETTINGS[k]
            if self.model == "ghz":
                outcome = measure_triple(setting, self.random.random())
                product = outcome[0] * outcome[1] * outcome[2]
            else:
                x, y = ASSIGNMENTS[min(int(self.random.random() * 64), 63)]  # A14c.4: one of 64, uniform
                product = local_values(x, y)[setting]
                self.matches[match_count(x, y)] += 1
            self.counts[k] += 1
            self.sums[k] += product
        self.drawn += size
        means = tuple(self.sums[i] / self.counts[i] if self.counts[i] else float("nan") for i in range(4))
        self.history.append((self.drawn, means))


def ghz_triples_of(scene, name):
    """The triples `name` of the scene; ValueError if the system is not a triple run."""
    system = scene.system(name)
    if not isinstance(system, GHZTriples):
        raise ValueError(f"the system {name!r} is not a GHZ triple run")
    return system


def ghz_triple_readings(scene, name):
    """The counts, the means with their sigmas, Mermin's M with its sigma, the running means and the tally."""
    system = ghz_triples_of(scene, name)
    counts, means, variances, fractions = {}, {}, [], {}
    total = system.drawn
    for label, count, sum_ in zip(SETTINGS, system.counts, system.sums):
        counts[label] = count
        fraction = count / total if total else float("nan")
        fractions[label] = (fraction, math.sqrt(fraction * (1.0 - fraction) / total)) if total else (float("nan"),) * 2
        if count == 0:
            means[label] = (float("nan"), float("nan"))
            variances.append(float("nan"))
            continue
        mean = sum_ / count
        variance = (1.0 - mean * mean) / count  # the sigma of a mean of +-1 products
        means[label] = (mean, math.sqrt(variance))
        variances.append(variance)
    m_xxx, m_xyy, m_yxy, m_yyx = (means[label][0] for label in SETTINGS)
    return {
        "seed": system.seed,
        "model": system.model,
        "triples": total,
        "counts": counts,
        "fractions": fractions,
        "means": means,
        "M": m_xxx - m_xyy - m_yxy - m_yyx,
        "sigma M": math.sqrt(sum(variances)),
        "match counts": dict(enumerate(system.matches)) if system.model == "local" else None,
        "history": list(system.history),
        "estimate": ESTIMATE,
    }


class GHZMixin:
    """The Scene's call for three-spin runs."""

    def add_ghz_triples(self, name, n_triples, seed, model="ghz", batch=100):
        """`n_triples` triples `name`: measured in one of the four settings (model "ghz"), or each carrying a local
        assignment (model "local", A14c.4), `batch` triples per step (A14c.5)."""
        if not isinstance(n_triples, int) or isinstance(n_triples, bool) or n_triples < 1:
            raise ValueError(f"a run's triples are a positive whole number, not {n_triples!r}")
        if not isinstance(batch, int) or isinstance(batch, bool) or batch < 1:
            raise ValueError(f"a run's batch is a positive whole number, not {batch!r}")
        if model not in MODELS:  # A14c.4
            raise ValueError(f"a model of {MODELS}, not {model!r} (A14c.4)")
        return self.add_system(GHZTriples(name, n_triples, seed, model, batch, self.step_size))

