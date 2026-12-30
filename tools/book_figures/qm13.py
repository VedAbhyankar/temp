"""Engine-computed SVG figure for QM Volume II Chapter 13 (Canonical commutator & matrix mechanics)."""

from __future__ import annotations

from book_figures._late_plots import SERIES, plot_curves
from simulation.solvers.eigen_solver import EigenSolver1D


def anharmonic_spectrum() -> str:
    """Compare harmonic (equal spacing) vs quartic anharmonic eigenvalues from EigenSolver1D."""
    h_vals, _ = EigenSolver1D(-5.5, 5.5, 100, lambda x: 0.5 * x * x).solve(n_states=7)
    a_vals, _ = EigenSolver1D(-5.5, 5.5, 100, lambda x: 0.5 * x * x + 0.35 * x**4).solve(n_states=7)
    h_pts = [(float(n), h_vals[n]) for n in range(min(7, len(h_vals)))]
    a_pts = [(float(n), a_vals[n]) for n in range(min(7, len(a_vals)))]
    return plot_curves(
        "qm13_matrix_levels",
        "Discrete energy eigenvalues: harmonic vs anharmonic (matrix mechanics)",
        "Quantum number n",
        "Eigenenergy E_n",
        [
            ("Anharmonic (λ = 0.35)", a_pts, SERIES[0], None),
            ("Harmonic (E_n = n + 1/2)", h_pts, SERIES[1], "4 3"),
        ],
        points_overlay=[("Anharmonic", a_pts, SERIES[0]), ("Harmonic", h_pts, SERIES[1])],
    )
