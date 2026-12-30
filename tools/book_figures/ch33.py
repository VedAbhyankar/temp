"""Chapter 33 figures: hydrogen radial densities from `radial_bound_states` and Helium Hartree-Fock."""

from __future__ import annotations

import functools

from book_figures._late_plots import SERIES, plot_curves
from simulation.solvers.eigen_solver import radial_bound_states


@functools.lru_cache(maxsize=None)
def hydrogen_radial_densities() -> str:
    """Compute hydrogen 1s, 2s, and 2p radial probability densities P(r) = |u(r)|² numerically."""
    rs, evals_s, vecs_s = radial_bound_states(lambda r: -1.0 / max(r, 1e-6), r_max=22.0, n_grid=180, l=0, n_states=2)
    _, evals_p, vecs_p = radial_bound_states(lambda r: -1.0 / max(r, 1e-6), r_max=22.0, n_grid=180, l=1, n_states=1)
    p1s = [(r, u * u) for r, u in zip(rs, vecs_s[0])]
    p2s = [(r, u * u) for r, u in zip(rs, vecs_s[1])]
    p2p = [(r, u * u) for r, u in zip(rs, vecs_p[0])]
    return plot_curves(
        "ch33-hydrogen-radial",
        "Hydrogen radial probability densities |uₙₗ(r)|² from numerical Sturm–Liouville",
        "radius r / a₀",
        "radial density Pₙₗ(r) (a₀⁻¹)",
        [
            (f"1s (E = {evals_s[0]:.3f} Ha)", p1s, SERIES[0], None),
            (f"2s (E = {evals_s[1]:.3f} Ha)", p2s, SERIES[1], None),
            (f"2p (E = {evals_p[0]:.3f} Ha)", p2p, SERIES[2], "4 3"),
        ],
        x_bounds=(0.0, 16.0),
    )
