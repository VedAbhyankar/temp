"""The Klein step: a Dirac packet of positive energy on a sharp potential step in one dimension
(Klein 1929). The potential is V = V0 for x > x_s and 0 for x < x_s. Units hbar = c = m = 1, as in
dirac.py, so energies are in mc^2 and momenta in mc.

For an incident energy E > 1 and V0 > E + 1, the transmitted wave has the local energy E - V0 < -1,
and its group velocity points to the right. The transmitted current is then non-zero. With
p = sqrt(E^2 - 1), q = sqrt((E - V0)^2 - 1), the spinor is continuous at the step, and the two
continuity conditions give r (reflected amplitude) and t (transmitted amplitude):

    -p r + q t = -p,     (E - 1) r - (E - V0 - 1) t = -(E - 1).

Their solution gives |r|^2 = R = ((1 - kappa)/(1 + kappa))^2 with

    kappa = sqrt((E + 1)(V0 - E + 1) / ((E - 1)(V0 - E - 1))),

and the transmitted flux share T = 1 - R. kappa grows without bound as V0 falls to the threshold
E + 1, where R tends to 1, and tends to sqrt((E + 1)/(E - 1)) as V0 grows, where R stays below 1
(A16a.4).

The time evolution splits the step from the free Dirac equation. Half a step of the potential
phase, the free step exact in each Fourier mode (dirac.py), and half a step of the phase again.
"""

TIER = (16, "a")  # the tier that introduced this module

import math

from physics.quantum.relativistic import dirac as d


def check_klein_regime(energy, height):
    """A16a.4: a sharp step in one space dimension, with an incident wave of positive energy above
    mc^2 and a step above the Klein threshold V0 > E + mc^2. The formula is refused outside it."""
    if not energy > 1.0:  # A16a.4: an incident positive-energy wave, E > mc^2
        raise ValueError(f"the incident energy {energy!r} is not above mc^2 (A16a.4)")
    if not height > energy + 1.0:  # A16a.4: the Klein regime, V0 > E + mc^2
        raise ValueError(f"the step {height!r} is below the Klein threshold E + mc^2 (A16a.4)")


def kappa(energy, height):
    """kappa = sqrt((E + 1)(V0 - E + 1) / ((E - 1)(V0 - E - 1))), dimensionless (A16a.4)."""
    check_klein_regime(energy, height)
    num = (energy + 1.0) * (height - energy + 1.0)
    den = (energy - 1.0) * (height - energy - 1.0)
    return math.sqrt(num / den)


def reflection(energy, height):
    """R = ((1 - kappa)/(1 + kappa))^2, the probability flux reflected (Klein 1929; A16a.4)."""
    k = kappa(energy, height)
    return ((1.0 - k) / (1.0 + k)) ** 2


def matching(energy, height):
    """(r, t) from the continuity of the spinor at the step, by Cramer's rule on the 2 x 2 system
    of the module docstring, with p = sqrt(E^2 - 1) and q = sqrt((E - V0)^2 - 1) (A16a.4)."""
    check_klein_regime(energy, height)
    p = math.sqrt(energy * energy - 1.0)
    local = energy - height
    q = math.sqrt(local * local - 1.0)
    det = p * (local - 1.0) - q * (energy - 1.0)
    r = (p * (local - 1.0) + q * (energy - 1.0)) / det
    t = 2.0 * p * (energy - 1.0) / det
    return r, t


def transmitted_flux_share(energy, height):
    """T = t^2 q (1 - (E - V0)) / (p (E - 1)): the transmitted current over the incident one, from the
    matching amplitudes (the current of a spinor is its sigma_x expectation, A16a.4)."""
    _, t = matching(energy, height)
    p = math.sqrt(energy * energy - 1.0)
    local = energy - height
    q = math.sqrt(local * local - 1.0)
    return t * t * q * (1.0 - local) / (p * (energy - 1.0))


def carrier_packet(n, length, centre, width, momentum):
    """The positive-energy Dirac packet with carrier wavenumber momentum (hbar = 1): the spinor
    (1,1)/sqrt2 times exp(-(x - centre)^2 / 4 width^2) exp(i momentum x), each Fourier mode projected
    onto P_+ (A16a.3). Returns the Fourier coefficients (c_1, c_2) of the periodic grid."""
    dx = length / n
    d.check_resolution(width, dx)  # A16a.3
    samples = [
        math.exp(-((j * dx - centre) ** 2) / (4.0 * width * width)) * d._unit(momentum * j * dx)
        for j in range(n)
    ]
    f = d.dft(samples, n, length)
    c1 = [d.SQRT_HALF * fm for fm in f]
    c2 = [d.SQRT_HALF * fm for fm in f]
    for m, k in enumerate(d.wavenumbers(n, length)):
        c1[m], c2[m] = d._project_positive(c1[m], c2[m], k)
    return c1, c2


def packet_reflection(n, length, centre, width, momentum, height):
    """The reflection of the packet predicted by the formula: R averaged over the modes of the
    incident positive-energy packet, with weights |c_1|^2 + |c_2|^2 of the modes with k > 0 (A16a.4)."""
    c1, c2 = carrier_packet(n, length, centre, width, momentum)
    modes = [(m, k) for m, k in enumerate(d.wavenumbers(n, length)) if k > 0.0]
    weights = {m: abs(c1[m]) ** 2 + abs(c2[m]) ** 2 for m, _ in modes}
    peak = max(weights.values())
    total = 0.0
    weighted = 0.0
    for m, k in modes:
        w = weights[m]
        if w < 1e-14 * peak:  # the Gaussian's spectral tails carry no weight; the others are checked
            continue
        energy = math.sqrt(1.0 + k * k)
        total += w
        weighted += w * reflection(energy, height)  # A16a.4: refuses a mode above the threshold
    return weighted / total


def scatter(n, length, centre, width, momentum, step_at, height, dt, steps):
    """The packet after steps of dt on the step at step_at: (R, T), the shares of the norm left and
    right of the step. Each step is the potential's half phase, the free Dirac step exact in each
    mode (dirac._evolve_mode), and the potential's half phase again (A16a.4)."""
    c1, c2 = carrier_packet(n, length, centre, width, momentum)
    dx = length / n
    xs = [j * dx for j in range(n)]
    psi1 = d.idft(c1, n, length)
    psi2 = d.idft(c2, n, length)
    pot = [height if x > step_at else 0.0 for x in xs]  # A16a.4: a sharp step at a grid point
    phase = [complex(math.cos(v * dt / 2.0), -math.sin(v * dt / 2.0)) for v in pot]
    ks = d.wavenumbers(n, length)

    def half_phase(a, b):
        return [z * ph for z, ph in zip(a, phase)], [z * ph for z, ph in zip(b, phase)]

    for _ in range(steps):
        psi1, psi2 = half_phase(psi1, psi2)
        f1 = d.dft(psi1, n, length)
        f2 = d.dft(psi2, n, length)
        g1, g2 = [], []
        for u, v, k in zip(f1, f2, ks):
            a, b = d._evolve_mode(u, v, k, dt)
            g1.append(a)
            g2.append(b)
        psi1 = d.idft(g1, n, length)
        psi2 = d.idft(g2, n, length)
        psi1, psi2 = half_phase(psi1, psi2)
    weights = [abs(a) ** 2 + abs(b) ** 2 for a, b in zip(psi1, psi2)]
    total = sum(weights)
    left = sum(w for x, w in zip(xs, weights) if x < step_at)
    right = sum(w for x, w in zip(xs, weights) if x > step_at)
    return left / total, right / total
