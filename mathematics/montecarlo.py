"""The statistics of a correlated run: means, their standard errors, and the jackknife.

A Markov chain's successive samples are correlated, so n samples hold fewer than n
independent ones. The integrated autocorrelation time tau counts the samples per
independent one, and the standard error of the mean is sqrt(2 tau var / n) (A12.62).
Every sum is math.fsum's, correctly rounded, so the rounding of a mean is half an ulp
and far below any statistical error. Nothing here is a proof: an estimate carries its
standard error, and a verdict reads it in standard deviations (A0.40).

Derivation: docs/notes/tier_notes/tier12.md, "The error of a Monte Carlo average".
"""

TIER = (12, "")  # the tier that introduced this module

import math

WINDOW_FACTOR = 6.0  # Sokal's window: the sum stops at the first lag W >= 6 tau(W)


class Estimate:
    """A statistic of a run: its mean, its standard error, the integrated autocorrelation
    time in samples, and the number of samples."""

    __slots__ = ("mean", "error", "time", "count")

    def __init__(self, mean, error, time, count):
        self.mean, self.error, self.time, self.count = mean, error, time, count

    def __repr__(self):
        return f"Estimate({self.mean:.6g} ± {self.error:.2g}, tau {self.time:.3g}, n {self.count})"


def mean(values):
    """The mean, its sum correctly rounded."""
    return math.fsum(values) / len(values)


def variance(values, centre=None):
    """The variance about `centre` (the mean when None), sum over n - 1."""
    if centre is None:
        centre = mean(values)
    return math.fsum((v - centre) ** 2 for v in values) / (len(values) - 1)


def autocorrelation(values, lag, centre, spread):
    """The normalized autocorrelation at `lag`, rho(lag) = C(lag)/C(0)."""
    count = len(values) - lag
    if count <= 0 or spread == 0.0:
        return 0.0
    total = math.fsum((values[i] - centre) * (values[i + lag] - centre) for i in range(count))
    return total / count / spread


def integrated_time(values):
    """The integrated autocorrelation time, tau = 1/2 + sum of rho(t) for t = 1 to W (A12.62).

    W is the first lag with W >= 6 tau(W) (A. D. Sokal, "Monte Carlo methods in statistical
    mechanics", Cargese lectures, 1996, section 3); 1/2 for uncorrelated samples."""
    n = len(values)
    if n < 2:
        return 0.5
    centre = mean(values)
    spread = math.fsum((v - centre) ** 2 for v in values) / n
    if spread == 0.0:
        return 0.5
    tau = 0.5
    for lag in range(1, n // 2):
        tau += autocorrelation(values, lag, centre, spread)
        if lag >= WINDOW_FACTOR * tau:  # A12.62: the window closes here
            break
    return max(tau, 0.5)


def estimate(values):
    """The mean of a correlated run with its standard error (A12.62).

    error = sqrt(2 tau var / n)
    """
    n = len(values)
    if n < 2:
        raise ValueError("a standard error needs at least two samples")
    centre = mean(values)
    tau = integrated_time(values)
    error = math.sqrt(2.0 * tau * variance(values, centre) / n)
    return Estimate(centre, error, tau, n)


def block_means(values, count):
    """The means of `count` equal blocks of the run, the remainder at the start dropped."""
    size = len(values) // count
    if size < 1:
        raise ValueError(f"{len(values)} samples cannot fill {count} blocks")
    start = len(values) - size * count
    return [mean(values[start + k * size : start + (k + 1) * size]) for k in range(count)]


def jackknife(columns, statistic, blocks=20):
    """A function of several means, with its standard error by the jackknife over blocks.

    columns: aligned series (such as m, m^2 and m^4 of each sample); statistic: a function
    of their means, statistic(mean_1, mean_2, ...). Each block left out in turn gives an
    estimate; their spread, times (b - 1)/b, is the variance (B. Efron, 1982). Blocks
    longer than the correlation time make them nearly independent (A12.62)."""
    by_block = [block_means(column, blocks) for column in columns]
    whole = [mean(means) for means in by_block]
    value = statistic(*whole)
    left_out = []
    for k in range(blocks):
        partial = [(whole_mean * blocks - means[k]) / (blocks - 1) for whole_mean, means in
                   zip(whole, by_block)]  # fmt: skip
        left_out.append(statistic(*partial))
    centre = mean(left_out)
    spread = math.fsum((v - centre) ** 2 for v in left_out) * (blocks - 1) / blocks
    return Estimate(value, math.sqrt(spread), float("nan"), len(columns[0]))


def separation(found, prediction_low, prediction_high):
    """How many standard errors an estimate lies from the nearest value a prediction's range
    allows; 0 where the range reaches the estimate's mean."""
    if prediction_low <= found.mean <= prediction_high:
        return 0.0
    gap = (
        prediction_low - found.mean if found.mean < prediction_low else found.mean - prediction_high
    )
    return math.inf if found.error == 0.0 else gap / found.error
