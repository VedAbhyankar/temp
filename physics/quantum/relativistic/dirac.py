"""The free Dirac equation in one space dimension on a periodic grid, by its exact Fourier modes.

For psi = (psi_1, psi_2),

    i hbar d psi/dt = (-i hbar c sigma_x d/dx + m c^2 sigma_z) psi.

With no potential the operator is translation invariant, so in Fourier space it is a 2 x 2 matrix
per wavenumber k: H(k) = a sigma_x + b sigma_z, with a = hbar c k and b = m c^2. Its eigenvalues are
+-E, E = sqrt(a^2 + b^2). Since H(k)^2 = E^2, the evolution is exact in time:

    exp(-i H t) = cos(E t) - i sin(E t) H / E.

The grid error is therefore spatial only: the periodic grid x_j = j dx, dx = L/n, carries the
wavenumbers k_m = 2 pi m / L up to the Nyquist value pi/dx, and A16a.3 refuses a packet whose
spectrum is not resolved there. The transforms are the naive sums, written here, of cost n^2.

The units of the tests are hbar = c = m = 1: lengths in hbar/mc, times in hbar/mc^2.
The positive-energy projector onto the eigenvalue +E is P_+(k) = (1 + H(k) / E) / 2.
"""

TIER = (16, "a")  # the tier that introduced this module

import math

HBAR = 1.0  # units: hbar = c = m = 1 in the tests (see the module docstring)
C = 1.0
M = 1.0
NYQUIST_TOLERANCE = 1e-8  # A16a.3: the packet's spectrum at the Nyquist wavenumber
SQRT_HALF = math.sqrt(0.5)


def check_resolution(width, dx):
    """A16a.3: a Gaussian of width sigma has spectrum exp(-(sigma k)^2); at the Nyquist wavenumber
    pi/dx that must lie below 1e-8, or the packet is refused."""
    if math.exp(-((math.pi * width / dx) ** 2)) > NYQUIST_TOLERANCE:  # A16a.3: unresolved packet
        raise ValueError(f"a packet of width {width!r} on dx = {dx!r} is not resolved (A16a.3)")


def wavenumbers(n, length):
    """k_m = 2 pi m / L, m taken in the DFT's order, the negative ones last."""
    return [2.0 * math.pi * (m if m < n // 2 else m - n) / length for m in range(n)]


_TABLES = {}


def _unit(theta):
    """exp(i theta) for a real theta, from the standard library's cos and sin."""
    return complex(math.cos(theta), math.sin(theta))


def _phase_table(n, length):
    """table[m][j] = exp(i k_m x_j), x_j = j dx, for the naive transforms; built once per grid."""
    if (n, length) not in _TABLES:
        dx = length / n
        _TABLES[(n, length)] = tuple(
            tuple(_unit(k * j * dx) for j in range(n)) for k in wavenumbers(n, length)
        )
    return _TABLES[(n, length)]


def dft(samples, n, length):
    """F_m = dx sum_j psi_j exp(-i k_m x_j): the Fourier coefficients of a periodic grid."""
    dx = length / n
    return [dx * sum(s * z.conjugate() for s, z in zip(samples, row)) for row in _phase_table(n, length)]


def idft(coefficients, n, length):
    """psi_j = (1/L) sum_m F_m exp(i k_m x_j), the inverse of dft."""
    out = [0j] * n
    for f, row in zip(coefficients, _phase_table(n, length)):
        if f != 0:
            for j in range(n):
                out[j] += f * row[j]
    return [x / length for x in out]


def _evolve_mode(u, v, k, t):
    """exp(-i H(k) t) applied to the spinor (u, v), exact (the scheme of the module docstring)."""
    a = C * HBAR * k
    b = M * C * C
    energy = math.sqrt(a * a + b * b)
    hu = b * u + a * v  # H (u, v), with H = a sigma_x + b sigma_z
    hv = a * u - b * v
    cs = math.cos(energy * t)
    sn = math.sin(energy * t) / energy
    return cs * u - 1j * sn * hu, cs * v - 1j * sn * hv


def _project_positive(u, v, k):
    """P_+(k) (u, v) = ((u, v) + H(k)(u, v) / E) / 2: the positive-energy part of the spinor."""
    a = C * HBAR * k
    b = M * C * C
    energy = math.sqrt(a * a + b * b)
    hu = b * u + a * v
    hv = a * u - b * v
    return (u + hu / energy) / 2.0, (v + hv / energy) / 2.0


def gaussian_packet(n, length, centre, width, positive_only, spinor=(SQRT_HALF, SQRT_HALF)):
    """The spinor Gaussian g(x) = exp(-(x - centre)^2 / 4 width^2) times the constant spinor,
    as Fourier coefficients (c_1, c_2) on the grid. With positive_only, each mode is projected onto
    its positive-energy eigenspace, P_+(k), so the packet holds no negative energy (A16a.3)."""
    dx = length / n
    check_resolution(width, dx)  # A16a.3
    g = [math.exp(-((j * dx - centre) ** 2) / (4.0 * width * width)) for j in range(n)]
    f = dft(g, n, length)
    c1 = [spinor[0] * fm for fm in f]
    c2 = [spinor[1] * fm for fm in f]
    if positive_only:
        for m, k in enumerate(wavenumbers(n, length)):
            c1[m], c2[m] = _project_positive(c1[m], c2[m], k)
    return c1, c2


def mean_position_series(state, times, n, length):
    """<x>(t) under the density |psi_1|^2 + |psi_2|^2, at each time, by the exact modes."""
    c1, c2 = state
    ks = wavenumbers(n, length)
    dx = length / n
    series = []
    for t in times:
        evolved = [_evolve_mode(u, v, k, t) for u, v, k in zip(c1, c2, ks)]
        psi1 = idft([e[0] for e in evolved], n, length)
        psi2 = idft([e[1] for e in evolved], n, length)
        weights = [abs(p) ** 2 + abs(q) ** 2 for p, q in zip(psi1, psi2)]
        series.append(sum(j * dx * w for j, w in enumerate(weights)) / sum(weights))
    return series


def _detrend(times, series):
    """The series less its least-squares line in t: the drift of a free packet, removed."""
    count = len(times)
    tm = sum(times) / count
    xm = sum(series) / count
    slope = sum((t - tm) * (x - xm) for t, x in zip(times, series)) / sum((t - tm) ** 2 for t in times)
    return [x - xm - slope * (t - tm) for t, x in zip(times, series)]


def oscillation_amplitude(times, series, omega):
    """The amplitude A of A cos(omega t + phi) in the detrended series, read as the projection
    2 |sum y_n exp(-i omega t_n)| / N. An estimate at the sampling's own accuracy."""
    y = _detrend(times, series)
    return 2.0 * abs(sum(v * _unit(-omega * t) for v, t in zip(y, times))) / len(times)


def dominant_frequency(times, series, low, high, steps):
    """The angular frequency in [low, high] where the detrended series' projection peaks, on a
    uniform scan of steps + 1 values."""
    y = _detrend(times, series)
    best, best_value = low, -1.0
    for i in range(steps + 1):
        omega = low + (high - low) * i / steps
        value = abs(sum(v * _unit(-omega * t) for v, t in zip(y, times)))
        if value > best_value:
            best, best_value = omega, value
    return best
