"""Chapter 42 figures: open quantum GKSL Lindblad decoherence, purity, and entropy from `LindbladSolver`."""

from __future__ import annotations

import functools
import math

from book_figures._late_plots import SERIES, plot_curves
from simulation.solvers.lindblad import qubit_lindblad


@functools.lru_cache(maxsize=None)
def lindblad_decoherence() -> str:
    """Evolve a driven damped qubit under GKSL master equation and plot purity, entropy, and sz."""
    sol = qubit_lindblad(omega=2.0, drive=0.6, gamma_relax=0.25, gamma_dephase=0.15)
    pur, ent, szs = [], [], []
    dt = 0.05
    for k in range(120):
        t = k * dt
        pur.append((t, sol.purity()))
        ent.append((t, sol.entropy()))
        szs.append((t, sol.bloch()[2]))
        sol.step(dt, steps=1)
    return plot_curves(
        "ch42-lindblad-decoherence",
        "Open quantum qubit under GKSL Lindblad dynamics: purity, von Neumann entropy, and ⟨σ_z⟩",
        "time t",
        "dimensionless observable",
        [
            ("purity Tr(ρ²)", pur, SERIES[0], None),
            ("entropy S(ρ) (nats)", ent, SERIES[1], None),
            ("Bloch ⟨σ_z⟩", szs, SERIES[2], "4 3"),
        ],
    )
