"""Engine-computed SVG figure for QM Volume II Chapter 9 (Einstein A/B emission & relativistic Dirac wave)."""

from __future__ import annotations

from book_figures._late_plots import SERIES, plot_curves
from simulation.solvers.lindblad import qubit_lindblad


def einstein_ab_population() -> str:
    """Evolve a driven two-level atom under spontaneous emission (Einstein A) and driving (B)."""
    sol = qubit_lindblad(omega=2.0, drive=1.4, gamma_relax=0.35, gamma_dephase=0.05, theta0=0.1)
    ts, sz, pur = [], [], []
    for _ in range(180):
        _, _, bz = sol.bloch()
        ts.append(sol.t)
        sz.append((sol.t, bz))
        pur.append((sol.t, sol.purity()))
        sol.step(0.05)
    return plot_curves(
        "qm09_einstein_ab",
        "Driven two-level atom (Einstein A/B balance via GKSL Lindblad)",
        "Time t",
        "Bloch z / Purity",
        [
            ("Inversion ⟨σ_z⟩(t)", sz, SERIES[0], None),
            ("Purity Tr(ρ²)(t)", pur, SERIES[1], "5 3"),
        ],
    )
