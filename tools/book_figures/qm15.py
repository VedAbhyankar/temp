"""Engine-computed SVG figure for QM Volume II Chapter 15 (Dirac relativistic spinor packet)."""

from __future__ import annotations

from book_figures._late_plots import SERIES, plot_curves
from simulation.solvers.dirac import DiracWave1D


def dirac_spinor_density() -> str:
    """Evolve a 1+1D Dirac spinor packet with our pure-Python DiracWave1D solver."""
    sol = DiracWave1D.gaussian_packet(n=64, length=16.0, x0=-2.0, k0=1.2, sigma=1.1, mass=1.0)
    xs = [(-8.0 + (i + 0.5) * 16.0 / 64) for i in range(64)]
    d0 = [(xs[i], abs(sol.psi1[i]) ** 2 + abs(sol.psi2[i]) ** 2) for i in range(64)]
    for _ in range(18):
        sol.step(0.04)
    d1 = [(xs[i], abs(sol.psi1[i]) ** 2 + abs(sol.psi2[i]) ** 2) for i in range(64)]
    return plot_curves(
        "qm15_dirac",
        "1+1D Dirac spinor wavepacket probability density (pure Python)",
        "Coordinate x",
        "ρ(x) = |ψ₁|² + |ψ₂|²",
        [
            ("t = 0.0 (initial spinor)", d0, SERIES[0], "4 3"),
            ("t = 0.72 (propagated)", d1, SERIES[1], None),
        ],
    )
