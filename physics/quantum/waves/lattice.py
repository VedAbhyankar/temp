"""The grid's own equation, exactly (A14a.16): the lattice dispersion of the grid's Laplacian, the transmission of a barrier
for the discrete Schrodinger equation by its exact recursion, and the packet averages of both over the momentum
distribution of a Gaussian packet.

The grid's Laplacian gives a plane wave exp(i k x_j) the energy E(k) = (hbar^2 / m h^2)(1 - cos kh); the continuum's energy is
hbar^2 k^2 / 2m. The relative gap is 1 - 2(1 - cos kh)/(kh)^2 = (kh)^2/12 + O((kh)^4): the criterion is kh, the wave
number times the spacing. A barrier of n sites of height V0 is the sites j = 0 .. n-1, and its transmission at energy E is
found by running the equation backwards from the free wave on the right, which is exact in exact arithmetic up to the
float rounding of the recursion.

Derivation: docs/notes/tier_notes/tier14a.md, "The grid's own equation (A14a.16)".
"""

TIER = (14, "a")  # the tier that introduced this module

import math

from mathematics.core.enforcement import PRECONDITION, enforce
from physics.quantum.waves.constants import HBAR


def lattice_energy(k, spacing, mass):
    """E(k) = (hbar^2 / m h^2)(1 - cos k h), J: the energy of a plane wave of wave number k on the grid (A14a.16)."""
    return HBAR.value * HBAR.value / (mass * spacing * spacing) * (1.0 - math.cos(k * spacing))


def continuum_energy(k, mass):
    """hbar^2 k^2 / 2m, J: the continuum's energy at the wave number k."""
    return HBAR.value * HBAR.value * k * k / (2.0 * mass)


def dispersion_gap(k, spacing):
    """1 - E_lattice / E_continuum at the wave number k: (kh)^2 / 12 to leading order, the passage's relative error (A14a.16).

    The criterion is kh; the mass cancels, so the gap depends on the wave number only."""
    x = k * spacing
    if x == 0.0:
        return 0.0
    return 1.0 - 2.0 * (1.0 - math.cos(x)) / (x * x)


def _lattice_sites(sites):
    enforce("A14a.16", isinstance(sites, int) and sites >= 0,
            f"a barrier has a whole number of sites, not {sites!r} (A14a.16)", ValueError, lift=PRECONDITION)
    return sites


def lattice_transmission(k, height, sites, spacing, mass):
    """The transmitted share of a plane wave of wave number k, for the discrete equation on the grid (A14a.16).

    The barrier is the sites 0 .. sites-1 at height V0 (J) and the rest free. The discrete equation at a site j reads
    -t (psi_{j+1} + psi_{j-1}) + (V_j + 2t) psi_j = E psi_j with t = hbar^2 / (2 m h^2). Run backwards from the free outgoing
    wave z^j (z = e^{ikh}) on the right, the equation gives psi_{-1} and psi_0; the left solution a z^j + b z^(-j) then has
    the incident amplitude a = (psi_0 z - psi_{-1}) / (z - 1/z), and the transmitted amplitude is 1, so T = 1 / |a|^2 (the
    two free sides carry the same wave number, so the flux ratio is the amplitude ratio). Valid above and below the barrier.
    """
    n = _lattice_sites(sites)
    if n == 0:
        return 1.0
    hop = HBAR.value * HBAR.value / (2.0 * mass * spacing * spacing)  # t, J
    energy = lattice_energy(k, spacing, mass)
    z = complex(math.cos(k * spacing), math.sin(k * spacing))  # e^(i k h), the free wave's factor per site
    next_value, value = z ** (n + 1), z**n  # psi_{j+1}, psi_j at the first site on the right
    for _ in range(n):  # the barrier's sites from the right to the left
        previous = ((height + 2.0 * hop - energy) / hop) * value - next_value  # psi_{j-1} from the equation at site j
        next_value, value = value, previous
    psi0, psi_minus = next_value, value  # psi_0 and psi_{-1}
    a = (psi0 * z - psi_minus) / (z - 1.0 / z)
    return 1.0 / abs(a) ** 2


def _trapezoid(function, low, high, intervals):
    """The trapezoid rule on intervals steps, with its error estimated as the difference from twice as many (A0.40)."""
    def rule(count):
        step = (high - low) / count
        total = 0.0
        for i in range(count + 1):
            total += function(low + i * step) * (0.5 if i in (0, count) else 1.0)
        return total * step

    coarse, fine = rule(intervals), rule(2 * intervals)
    return fine, abs(fine - coarse)


def lattice_packet_transmission(k0, sigma0, height, sites, spacing, mass, intervals):
    """The lattice transmission averaged over the packet's momentum distribution |phi(k)|^2 proportional to
    exp(-2 sigma0^2 (k - k0)^2), over k0 +- 6 sigma_k with sigma_k = 1 / (2 sigma0) (A14a.16).

    Returns (the average, the quadrature's error estimate, binary64), the weight beyond 6 sigma_k as in wave_runs."""
    sigma_k = 1.0 / (2.0 * sigma0)
    weight = lambda k: math.exp(-2.0 * sigma0 * sigma0 * (k - k0) ** 2)  # noqa: E731
    numerator, error_n = _trapezoid(
        lambda k: weight(k) * lattice_transmission(k, height, sites, spacing, mass),
        k0 - 6.0 * sigma_k, k0 + 6.0 * sigma_k, intervals,
    )
    denominator, error_d = _trapezoid(weight, k0 - 6.0 * sigma_k, k0 + 6.0 * sigma_k, intervals)
    tail = math.erfc(6.0 / math.sqrt(2.0))
    return numerator / denominator, error_n / denominator + abs(numerator / denominator) * error_d / denominator + tail


def lattice_packet_width(sigma0, t, spacing, mass, intervals):
    """sigma(t) of a packet at rest, from E(k) on the grid (A14a.16): width^2 = <x^2> with
    <x^2> = int |d/dk psi^|^2 dk / int |psi^|^2 dk, psi^ = phi(k) exp(-i E(k) t / hbar), phi = exp(-sigma0^2 k^2).

    The derivative gives |d/dk psi^|^2 = phi^2 [(2 sigma0^2 k)^2 + (E'(k) t / hbar)^2] with E'(k) = hbar^2 sin(kh) / (m h).
    Returns (width, the quadrature's error estimate), both in metres. The continuum is E' = hbar^2 k / m, which returns the
    closed form sigma0 sqrt(1 + (hbar t / 2 m sigma0^2)^2)."""
    sigma_k = 1.0 / (2.0 * sigma0)
    slope_scale = HBAR.value * HBAR.value / (mass * spacing)

    def density(k):
        return math.exp(-2.0 * sigma0 * sigma0 * k * k)

    def moment(k):
        group = slope_scale * math.sin(k * spacing) / HBAR.value * t if spacing > 0.0 else HBAR.value * k * t / mass
        return density(k) * ((2.0 * sigma0 * sigma0 * k) ** 2 + group * group)

    low, high = -6.0 * sigma_k, 6.0 * sigma_k
    numerator, error_n = _trapezoid(moment, low, high, intervals)
    denominator, error_d = _trapezoid(density, low, high, intervals)
    width_squared = numerator / denominator
    error = 0.5 * (error_n / numerator + error_d / denominator) * math.sqrt(width_squared)
    return math.sqrt(width_squared), error
