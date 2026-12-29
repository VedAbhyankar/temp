"""Statistics read from a run: means and their standard errors, and verdicts at 3 and 5 sigma.

A reading averaged over a run is a statistic: a mean with a standard error (A12.6). The
errors come from block averages, the blocks doubled until the estimate stops growing
(Flyvbjerg and Petersen). A distribution is tested by chi-squared, whose tail has a closed
form for an even number of degrees of freedom; a verdict reads the tail as A0.40's 3 and
5 sigma do (A12.7).

Derivation: docs/notes/tier_notes/tier12.md, "Statistics, and what a verdict means".
"""

TIER = (12, "")  # the tier that introduced this module

import math

# The two-sided tails of a normal distribution beyond 3 and 5 sigma (A0.40, A12.7):
# erfc(3/sqrt 2) and erfc(5/sqrt 2).
AGREES = math.erfc(3.0 / math.sqrt(2.0))  # 2.6998e-3
DISAGREES = math.erfc(5.0 / math.sqrt(2.0))  # 5.7330e-7
VERDICTS = ("agrees", "in tension", "disagrees")
MIN_BLOCKS = 8  # a block average uses at least this many blocks


class Estimate:
    """A statistic: its mean, its standard error, how many samples, labelled (A12.6).

    value, error: plain numbers in SI units of `dimension`."""

    __slots__ = ("value", "error", "dimension", "samples", "label")

    def __init__(self, value, error, dimension, samples, label="statistical"):
        self.value, self.error, self.dimension = value, error, dimension
        self.samples, self.label = samples, label

    def __repr__(self):
        return f"Estimate({self.value:.6g} ± {self.error:.2g} {self.dimension}, statistical)"


def mean(values):
    """The arithmetic mean."""
    values = list(values)
    if not values:
        raise ValueError("a mean needs at least one value")
    return math.fsum(values) / len(values)


def standard_error(values):
    """The standard error of the mean of independent values: s / √n."""
    values = list(values)
    n = len(values)
    if n < 2:
        raise ValueError("a standard error needs at least two values")
    m = mean(values)
    spread = math.fsum((v - m) ** 2 for v in values) / (n - 1)
    return math.sqrt(spread / n)


def block_average(values):
    """The mean of a correlated series and its standard error, by Flyvbjerg and Petersen (A12.6).

    The series is halved into blocks of doubling length; at each length the block means'
    standard error is taken; the largest of them, with at least MIN_BLOCKS blocks, is the
    plateau where blocks outlast the correlation time. Returns (mean, error, levels), levels
    [(block length, error)] at each doubling.
    """
    blocks = list(values)
    if len(blocks) < MIN_BLOCKS:  # A12.6: too few to estimate a correlated error
        raise ValueError(f"a block average needs at least {MIN_BLOCKS} values")
    centre = mean(blocks)
    levels, length = [], 1
    while len(blocks) >= MIN_BLOCKS:
        levels.append((length, standard_error(blocks)))
        if len(blocks) % 2:
            blocks = blocks[:-1]
        blocks = [0.5 * (a + b) for a, b in zip(blocks[::2], blocks[1::2])]
        length *= 2
    return centre, max(error for _, error in levels), levels


def verdict(tail):
    """A statistical verdict from a tail probability, as A0.40's 3 and 5 sigma (A12.7)."""
    if tail >= AGREES:  # A12.7: within 3 sigma
        return "agrees"
    if tail < DISAGREES:  # A12.7: beyond 5 sigma
        return "disagrees"
    return "in tension"


def verdict_of_separation(sigmas):
    """The verdict for an estimate `sigmas` standard errors from its prediction (A12.7)."""
    return verdict(math.erfc(abs(sigmas) / math.sqrt(2.0)))


def chi_squared(observed, expected):
    """Σ (O - E)² / E over the bins, each expected count at least five (A12.8)."""
    if len(observed) != len(expected):
        raise ValueError("as many expected counts as observed ones")
    if min(expected) < 5.0:  # A12.8: below five the statistic's distribution is not chi-squared
        raise ValueError("every bin needs at least five expected counts (A12.8)")
    return math.fsum((o - e) ** 2 / e for o, e in zip(observed, expected))


def chi_squared_tail(statistic, degrees):
    """The probability of a chi-squared at least `statistic`, for an even number of degrees.

        Q = e^(-χ²/2) Σ_(j < k) (χ²/2)^j / j!,   k = degrees / 2

    A finite sum, exact in its form (A12.8)."""
    if degrees <= 0 or degrees % 2:  # A12.8: the closed form needs an even count
        raise ValueError(f"the closed form needs an even number of degrees, not {degrees}")
    half = 0.5 * statistic
    term, total = 1.0, 1.0
    for j in range(1, degrees // 2):
        term *= half / j
        total += term
    return math.exp(-half) * total


def critical_value(degrees, tail):
    """The chi-squared whose tail is `tail`, found by bisection on the closed form."""
    low, high = 0.0, 10.0 * degrees + 100.0
    for _ in range(200):
        middle = 0.5 * (low + high)
        if chi_squared_tail(middle, degrees) > tail:
            low = middle
        else:
            high = middle
    return 0.5 * (low + high)


def histogram(values, edges):
    """How many values fall in each bin [edges[i], edges[i + 1]); the last bin holds its top."""
    counts = [0] * (len(edges) - 1)
    for v in values:
        if edges[0] <= v <= edges[-1]:
            k = _bin(v, edges)
            counts[k] += 1
    return counts


def _bin(v, edges):
    low, high = 0, len(edges) - 1
    while high - low > 1:
        middle = (low + high) // 2
        if v < edges[middle]:
            high = middle
        else:
            low = middle
    return low


def line_fit(xs, ys):
    """The least-squares line y = a + b x: (a, b, the standard error of b, residuals)."""
    n = len(xs)
    mx, my = mean(xs), mean(ys)
    sxx = math.fsum((x - mx) ** 2 for x in xs)
    sxy = math.fsum((x - mx) * (y - my) for x, y in zip(xs, ys))
    slope = sxy / sxx
    intercept = my - slope * mx
    residuals = [y - intercept - slope * x for x, y in zip(xs, ys)]
    spread = math.fsum(r * r for r in residuals) / (n - 2) if n > 2 else 0.0
    return intercept, slope, math.sqrt(spread / sxx), residuals
