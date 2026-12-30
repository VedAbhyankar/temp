"""Engine-computed SVG figure for QM Volume II Chapter 4 (Franck-Hertz finite-well levels & correspondence)."""

from __future__ import annotations

from book_figures._late_plots import SERIES, plot_curves
from simulation.solvers.eigen_solver import EigenSolver1D


def franck_hertz_modes() -> str:
    """Solve 1D harmonic oscillator eigenstates numerically using the pure-Python EigenSolver1D."""
    sol = EigenSolver1D(-6.0, 6.0, 120, lambda x: 0.5 * x * x)
    vals, vecs = sol.solve(n_states=4)
    dx = 12.0 / 121.0
    xs = [-6.0 + (i + 1) * dx for i in range(len(vecs[0]))]
    curves = []
    for idx in range(min(3, len(vals))):
        e_val = vals[idx]
        pts = [(xs[i], e_val + 0.65 * vecs[idx][i]) for i in range(0, len(xs), 2)]
        curves.append((f"n={idx} (E={e_val:.2f})", pts, SERIES[idx], None))
    return plot_curves(
        "qm04_franck_hertz",
        "Pure-Python EigenSolver1D: discrete bound states & wavefunctions",
        "Coordinate x",
        "Energy E_n + ψ_n(x)",
        curves,
    )
