"""Engine-computed SVG figure for QM Volume II Chapter 8 (de Broglie matter wavepacket)."""

from __future__ import annotations

import cmath
import math

from book_figures._late_plots import SERIES, plot_curves
from simulation.solvers.quantum import QuantumWave1D


def debroglie_packet() -> str:
    """Evolve a free 1D QuantumWave1D Gaussian packet illustrating de Broglie wave dispersion."""
    n = 96
    length = 18.0
    dx = length / n
    x0 = -0.5 * length
    xs = [x0 + (i + 0.5) * dx for i in range(n)]
    psi0 = [math.exp(-((x + 3.0) ** 2) / 1.5) * cmath.exp(1j * 2.4 * x) for x in xs]
    nrm = math.sqrt(sum(abs(z) ** 2 for z in psi0) * dx)
    psi0 = [z / nrm for z in psi0]
    q = QuantumWave1D(x0, dx, psi0, potential=[0.0] * n, mass=1.0, hbar=1.0, boundary="periodic")
    d0 = [(xs[i], abs(q.psi[i]) ** 2) for i in range(n)]
    for _ in range(45):
        q.step(0.05)
    d1 = [(xs[i], abs(q.psi[i]) ** 2) for i in range(n)]
    return plot_curves(
        "qm08_debroglie",
        "Free de Broglie wavepacket propagation (pure-Python TDSE)",
        "Position x",
        "Probability density |ψ(x, t)|²",
        [
            ("t = 0.0 (initial packet)", d0, SERIES[0], "4 3"),
            ("t = 2.25 (dispersed & shifted)", d1, SERIES[1], None),
        ],
    )
