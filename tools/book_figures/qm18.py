"""Engine-computed SVG figure for QM Volume II Chapter 18 (Electron spin decoherence & g=2 anomaly)."""

from __future__ import annotations

from book_figures._late_plots import SERIES, plot_curves
from simulation.solvers.lindblad import qubit_lindblad


def spin_decoherence() -> str:
    """Plot coherent Larmor oscillation, T1 relaxation, and purity decay for a g=2 spin-1/2 electron."""
    sol = qubit_lindblad(omega=3.2, drive=1.0, gamma_relax=0.18, gamma_dephase=0.25, theta0=1.57)
    sz, sx, pur = [], [], []
    for _ in range(160):
        bx, _, bz = sol.bloch()
        sx.append((sol.t, bx))
        sz.append((sol.t, bz))
        pur.append((sol.t, sol.purity()))
        sol.step(0.05)
    return plot_curves(
        "qm18_spin",
        "Electron spin-1/2 GKSL dynamics: precession, T₁ & T₂ decay",
        "Time t",
        "Bloch component / Purity",
        [
            ("Coherence ⟨σ_x⟩(t)", sx, SERIES[0], None),
            ("Inversion ⟨σ_z⟩(t)", sz, SERIES[1], "5 3"),
            ("Purity Tr(ρ²)(t)", pur, SERIES[2], "2 2"),
        ],
    )
