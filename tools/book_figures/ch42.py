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


@functools.lru_cache(maxsize=None)
def bloch_t1_t2_spiral() -> str:
    """Compare transverse coherence |s_⊥(t)| under T₁ spontaneous decay vs pure T_φ dephasing."""
    sol_t1 = qubit_lindblad(omega=0.0, drive=0.0, gamma_relax=0.5, gamma_dephase=0.0)
    sol_both = qubit_lindblad(omega=0.0, drive=0.0, gamma_relax=0.5, gamma_dephase=0.5)
    # Prepare |+> state (sx = 1, sy = 0, sz = 0)
    for sol in (sol_t1, sol_both):
        sol.rho = [[0.5 + 0j, 0.5 + 0j], [0.5 + 0j, 0.5 + 0j]]
    c_t1, c_both, z_t1 = [], [], []
    dt = 0.05
    for k in range(140):
        t = k * dt
        bx1, by1, bz1 = sol_t1.bloch()
        bx2, by2, _ = sol_both.bloch()
        c_t1.append((t, math.hypot(bx1, by1)))
        c_both.append((t, math.hypot(bx2, by2)))
        z_t1.append((t, 0.5 * (bz1 + 1.0)))
        sol_t1.step(dt, steps=1)
        sol_both.step(dt, steps=1)
    return plot_curves(
        "ch42-bloch-t1-t2",
        "Qubit transverse coherence |s_⊥(t)| and excited population p_1(t) from |+⟩ (γ₁ = 0.5)",
        "time t",
        "amplitude",
        [
            ("Coherence |s_⊥|, γ_φ = 0 (rate γ₁/2, T₂ = 2 T₁)", c_t1, SERIES[0], None),
            ("Coherence |s_⊥|, γ_φ = 0.5 (rate γ₁/2 + γ_φ)", c_both, SERIES[1], "4 3"),
            ("Excited population ½(⟨σ_z⟩ + 1) (rate γ₁)", z_t1, SERIES[2], "2 2"),
        ],
    )
