"""The free Klein-Gordon equation in one dimension on a grid, by a leapfrog scheme.

For a field psi(x, t), with c the speed of light and omega_C = m c^2 / hbar the Compton frequency
(Klein 1926; Gordon 1926):

    (1/c^2) d^2 psi/dt^2 - d^2 psi/dx^2 + (m c / hbar)^2 psi = 0,

so d^2 psi/dt^2 = c^2 d^2 psi/dx^2 - omega_C^2 psi. A plane wave exp(i (k x - omega t)) has the
relativistic dispersion omega^2 = c^2 k^2 + omega_C^2, and the group velocity d omega/dk = c^2 k /
omega, below c for every k. The field is complex (A16a.2).

The leapfrog step, with grid spacing dx, time step dt and s = c dt / dx:

    psi^{n+1}_j = 2 psi^n_j - psi^{n-1}_j + dt^2 (c^2 (psi_{j+1} - 2 psi_j + psi_{j-1}) / dx^2
                  - omega_C^2 psi^n_j).

Its plane waves obey sin^2(omega_h dt / 2) = s^2 sin^2(k dx / 2) + (omega_C dt / 2)^2, which gives
the lattice group velocity in closed form (lattice_group_velocity). The step is stable when
s^2 + (omega_C dt / 2)^2 <= 1 (A16a.1).
"""

TIER = (16, "a")  # the tier that introduced this module

import math

from physics.electromagnetism.charge.units import SPEED_OF_LIGHT
from physics.quantum.waves.constants import ELECTRON_MASS, HBAR

C = SPEED_OF_LIGHT.value  # m/s, exact (A11.2)
M_E = ELECTRON_MASS.value  # kg, CODATA 2022's midpoint (Tier 0's record, read by physics/electromagnetism/charge/units.py)
HBAR_J = HBAR.value  # J s, exact (A14a.4)


def compton_frequency(mass=M_E):
    """omega_C = m c^2 / hbar, rad/s: the frequency of a particle at rest."""
    return mass * C * C / HBAR_J


def frequency(k, mass=M_E):
    """omega(k) = sqrt((c k)^2 + omega_C^2), rad/s: the relativistic dispersion."""
    w = compton_frequency(mass)
    return math.sqrt((C * k) ** 2 + w * w)


def group_velocity(k, mass=M_E):
    """d omega / dk = c^2 k / omega, m/s: below c for every k."""
    return C * C * k / frequency(k, mass)


def check_stability(dx, dt, mass=M_E):
    """s = c dt / dx, checked against the leapfrog's stability bound (A16a.1).

    The step is refused when (c dt/dx)^2 + (omega_C dt / 2)^2 > 1; the bound implies c dt <= dx.
    """
    if not (dx > 0.0 and dt > 0.0):
        raise ValueError(f"a grid step and a time step are positive, not {dx!r}, {dt!r}")
    s = C * dt / dx
    total = s * s + (compton_frequency(mass) * dt / 2.0) ** 2
    if total > 1.0:  # A16a.1: the leapfrog step is stable only inside this bound
        raise ValueError(f"dt = {dt!r} s breaks A16a.1: (c dt/dx)^2 + (omega_C dt/2)^2 = {total!r}")
    return s


def lattice_frequency(k, dx, dt, mass=M_E):
    """omega_h(k) of the grid, rad/s: (2/dt) arcsin(sqrt(s^2 sin^2(k dx/2) + (omega_C dt/2)^2)),
    the scheme's own dispersion (A16a.1)."""
    s = check_stability(dx, dt, mass)
    half = compton_frequency(mass) * dt / 2.0
    arg = s * s * math.sin(k * dx / 2.0) ** 2 + half * half
    return 2.0 * math.asin(math.sqrt(arg)) / dt


def lattice_group_velocity(k, dx, dt, mass=M_E):
    """d omega_h / dk = c^2 (dt/dx) sin(k dx) / sin(omega_h dt), m/s, from the scheme's dispersion
    (A16a.1). It equals c^2 k / omega up to the grid's error."""
    check_stability(dx, dt, mass)
    w_h = lattice_frequency(k, dx, dt, mass)
    return C * C * (dt / dx) * math.sin(k * dx) / math.sin(w_h * dt)


def gaussian_packet(xs, x0, sigma, k0, mass=M_E):
    """A packet moving right: envelope g = exp(-(x - x0)^2 / 4 sigma^2) on the carrier exp(i k0 x),
    and its initial rate psi_t = (-i omega(k0) g - v g') exp(i k0 x), v = c^2 k0 / omega(k0).

    The second term moves the envelope at the group velocity, correct to first order in the
    envelope's width (A16a.2). Returns (psi, psi_t) as lists over the points xs.
    """
    w0 = frequency(k0, mass)
    v = group_velocity(k0, mass)
    psi, rate = [], []
    for x in xs:
        g = math.exp(-((x - x0) ** 2) / (4.0 * sigma * sigma))
        dg = -(x - x0) / (2.0 * sigma * sigma) * g
        carrier = complex(math.cos(k0 * x), math.sin(k0 * x))
        psi.append(g * carrier)
        rate.append((-1j * w0 * g - v * dg) * carrier)  # A16a.2: the envelope moves at v
    return psi, rate


def evolve(psi, rate, dx, dt, steps, mass=M_E):
    """Yield (k, psi_k) for k = 0 .. steps by the leapfrog step (A16a.1).

    The start is the second-order Taylor step back: psi(-dt) = psi - dt psi_t + dt^2/2 psi_tt,
    with psi_tt = c^2 laplacian(psi) - omega_C^2 psi and the walls psi = 0 beyond the end points.
    """
    check_stability(dx, dt, mass)
    c2 = C * C
    w2 = compton_frequency(mass) ** 2
    n = len(psi)

    def acceleration(u):
        out = []
        for j in range(n):
            left = u[j - 1] if j > 0 else 0.0
            right = u[j + 1] if j < n - 1 else 0.0
            out.append(c2 * (right - 2.0 * u[j] + left) / (dx * dx) - w2 * u[j])
        return out

    acc = acceleration(psi)
    prev = [p - dt * r + 0.5 * dt * dt * a for p, r, a in zip(psi, rate, acc)]
    cur = list(psi)
    yield 0, cur
    for k in range(1, steps + 1):
        acc = acceleration(cur)
        nxt = [2.0 * c_ - p_ + dt * dt * a for c_, p_, a in zip(cur, prev, acc)]
        prev, cur = cur, nxt
        yield k, cur


def centroid(xs, psi):
    """<x> under |psi|^2, m: the sum of x |psi|^2 over the sum of |psi|^2."""
    weights = [abs(p) ** 2 for p in psi]
    return sum(x * w for x, w in zip(xs, weights)) / sum(weights)


def envelope_error_estimate(k0, sigma):
    """An estimate, labelled as such: the second-order error of the initial rate, of order
    (dk/k0)^2 with dk = 1/(2 sigma). No bound is claimed (A16a.2)."""
    return (1.0 / (2.0 * sigma * k0)) ** 2
