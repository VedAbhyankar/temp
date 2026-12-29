"""The distributions of speeds a gas is tested against, each as its cumulative share.

- Maxwell and Boltzmann's, in N axes: P(v < V) = P(N/2, x), x = m V² / 2kT, P the
  regularized lower incomplete gamma function; in a plane 1 - e^(-x).
- The finite gas's own, every state of energy E equally likely (A12.9): one disc's
  speed has the cumulative I_u(N/2, N(n - 1)/2), u = m V² / 2E, I the regularized
  incomplete beta function; in a plane 1 - (1 - u)^(n - 1).
- The flux through a pinhole, ∝ v^N e^(-x), and behind a selector whose window grows
  as v, ∝ v^(N+1) e^(-x): P((N+1)/2, x) and P((N+2)/2, x), and their densities (A12.39).

The expected counts these give are the inputs of a statistical test, nominal numbers.
Derivation: docs/notes/tier_notes/tier12.md, "Why Maxwell and Boltzmann".
"""

TIER = (12, "")  # the tier that introduced this module

import math

from mathematics.spectral import statistics


def lower_gamma(s, x):
    """The regularized lower incomplete gamma P(s, x) for s a whole or half-whole number.

    P(1, x) = 1 - e^(-x),  P(1/2, x) = erf(√x),  P(s + 1, x) = P(s, x) - x^s e^(-x) / Γ(s + 1)
    """
    if x <= 0.0:
        return 0.0
    if abs(2.0 * s - round(2.0 * s)) > 1e-12 or s <= 0.0:
        raise ValueError(f"P(s, x) is summed here for whole and half-whole s, not {s}")
    if abs(s - round(s)) < 1e-12:
        value, a = 1.0 - math.exp(-x), 1.0
    else:
        value, a = math.erf(math.sqrt(x)), 0.5
    while a < s - 1e-12:
        value -= math.exp(a * math.log(x) - x - math.lgamma(a + 1.0))
        a += 1.0
    return min(max(value, 0.0), 1.0)


def incomplete_beta(a, b, u):
    """The regularized incomplete beta I_u(a, b), by its continued fraction (Lentz)."""
    if u <= 0.0:
        return 0.0
    if u >= 1.0:
        return 1.0
    if u > (a + 1.0) / (a + b + 2.0):
        return 1.0 - incomplete_beta(b, a, 1.0 - u)
    front = math.exp(
        math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(u)
        + b * math.log(1.0 - u)
    ) / a  # fmt: skip
    tiny = 1e-300
    c, d = 1.0, 1.0 - (a + b) * u / (a + 1.0)
    d = 1.0 / (d if abs(d) > tiny else tiny)
    f = d
    for m in range(1, 1000):
        for numerator in (
            m * (b - m) * u / ((a + 2 * m - 1) * (a + 2 * m)),
            -(a + m) * (a + b + m) * u / ((a + 2 * m) * (a + 2 * m + 1)),
        ):
            d = 1.0 + numerator * d
            d = 1.0 / (d if abs(d) > tiny else tiny)
            c = 1.0 + numerator / c
            c = c if abs(c) > tiny else tiny
            f *= c * d
        if abs(c * d - 1.0) < 1e-15:
            break
    return front * f


def maxwell_boltzmann(axes, mass, temperature, boltzmann):
    """The cumulative share of speeds below V in a gas at `temperature` (A12.9).

    Plain numbers in SI units; returns a function of V."""
    scale = mass / (2.0 * boltzmann * temperature)
    return lambda speed: lower_gamma(0.5 * axes, scale * speed * speed)


def shell_marginal(axes, count, mass, energy):
    """The cumulative share of one disc's speeds below V when `count` discs share the
    kinetic energy `energy` exactly, every such state alike (A12.9)."""
    a, b = 0.5 * axes, 0.5 * axes * (count - 1)
    return lambda speed: incomplete_beta(a, b, min(1.0, 0.5 * mass * speed * speed / energy))


def effusion(axes, mass, temperature, boltzmann, selector=False):
    """The cumulative share of speeds below V among discs leaving through a pinhole, and,
    with `selector`, behind a selector whose window grows as v."""
    scale = mass / (2.0 * boltzmann * temperature)
    s = 0.5 * (axes + (2 if selector else 1))
    return lambda speed: lower_gamma(s, scale * speed * speed)


def effusion_density(axes, mass, temperature, boltzmann, selector=False):
    """The density of speeds among discs leaving through an opening, per unit speed
    (A12.39): d/dV of effusion's cumulative, 2 a^s v^(2s-1) e^(-a v²) / Γ(s), with
    a = m / 2kT and s = (N + 1) / 2, and s + 1/2 behind a selector whose window grows as v;
    ∝ v^N e^(-x), and ∝ v^(N+1) e^(-x) behind the selector. Plain numbers in SI units;
    returns a function of v."""
    a = mass / (2.0 * boltzmann * temperature)
    s = 0.5 * (axes + (2 if selector else 1))
    return lambda speed: (
        2.0 * math.exp(s * math.log(a) + (2.0 * s - 1.0) * math.log(speed) - a * speed * speed
                       - math.lgamma(s)) if speed > 0.0 else 0.0
    )  # fmt: skip


def knudsen(free_path, opening):
    """The free path over the opening's width. An opening wider than the free path makes a
    jet, whose atoms have met each other on the way: the flux of the oven's own atoms
    needs an opening narrower than the free path, a ratio above 1 (A12.39)."""
    if opening >= free_path:  # A12.39: effusion needs the opening narrower than the free path
        raise ValueError(
            f"an opening of {opening:.3g} m is no narrower than the free path {free_path:.3g} m "
            "(A12.39)"
        )
    return free_path / opening


def bin_probabilities(cumulative, edges):
    """The share in each bin [edges[i], edges[i + 1]) of a cumulative distribution."""
    values = [cumulative(e) for e in edges]
    return [high - low for low, high in zip(values, values[1:])]


def equal_bins(cumulative, count, top):
    """Edges of `count` bins of equal expected share below the speed `top`, and the top."""
    total = cumulative(top)
    edges = [0.0]
    for k in range(1, count):
        target = total * k / count
        low, high = edges[-1], top
        for _ in range(80):
            middle = 0.5 * (low + high)
            if cumulative(middle) < target:
                low = middle
            else:
                high = middle
        edges.append(0.5 * (low + high))
    edges.append(top)
    return edges


def most_probable_speed(axes, mass, temperature, boltzmann, extra=0):
    """The speed at the density's peak, √((N - 1 + extra) k T / m); extra = 1 for the flux
    through a pinhole and 2 behind a selector."""
    return math.sqrt((axes - 1 + extra) * boltzmann * temperature / mass)


def speed_test(speeds, cumulative, bins=21):
    """Speeds set against a distribution by the chi-squared test (A12.8).

    The bins share the distribution equally, the last one open above, so each expects
    n / bins. Returns (counts, expected, chi-squared, degrees, tail); bins: an odd count,
    so that the degrees, bins - 1, are even."""
    if bins % 2 == 0:  # A12.8: the tail's closed form needs an even number of degrees
        raise ValueError(f"an odd number of bins, so the degrees are even, not {bins}")
    top = 1.0
    while cumulative(top) < 1.0 - 1e-12:
        top *= 2.0
    edges = equal_bins(cumulative, bins, top)[:-1] + [math.inf]
    counts = statistics.histogram(speeds, edges)
    shares = bin_probabilities(cumulative, edges[:-1] + [top])
    expected = [len(speeds) * share for share in shares]
    found = statistics.chi_squared(counts, expected)
    return counts, expected, found, bins - 1, statistics.chi_squared_tail(found, bins - 1)
