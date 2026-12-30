"""Chapter 41 figures: 2D Ising Monte Carlo magnetization bridge (`LatticeFieldBridge`) vs Onsager exact solution."""

from __future__ import annotations

import functools
import math

from book_figures._late_plots import SERIES, plot_curves
from simulation.solvers.bridges import LatticeFieldBridge


@functools.lru_cache(maxsize=None)
def ising_phase_transition() -> str:
    """Compare 2D Metropolis lattice magnetization against Onsager's exact thermodynamic limit."""
    exact = []
    for k in range(120):
        beta = 0.25 + 0.45 * k / 119.0
        sh = math.sinh(2.0 * beta)
        m_ex = (1.0 - sh ** -4) ** 0.125 if sh > 1.0 else 0.0
        exact.append((beta, m_ex))
    mc_pts = []
    for beta in (0.30, 0.36, 0.41, 0.44, 0.48, 0.54, 0.62):
        br = LatticeFieldBridge(size=10, beta=beta, sweeps=120, seed=17)
        mc_pts.append((beta, br.mean_magnetization()))
    return plot_curves(
        "ch41-ising-transition",
        "2D Ising spontaneous magnetization: Onsager exact curve vs 10×10 Metropolis bridge",
        "inverse temperature β = J / (k_B T)",
        "order parameter ⟨|M|⟩",
        [("Onsager thermodynamic limit", exact, SERIES[0], None)],
        points_overlay=[("10×10 Metropolis LatticeFieldBridge", mc_pts, SERIES[1])],
    )
