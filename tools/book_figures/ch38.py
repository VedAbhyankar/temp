"""Chapter 38 figures: 2D continuum elastodynamics P/S wave separation from `ElasticSolid2D`."""

from __future__ import annotations

import functools
import math

from book_figures._late_plots import SERIES, plot_curves
from simulation.solvers.elasticity import ElasticSolid2D


@functools.lru_cache(maxsize=None)
def seismic_ps_separation() -> str:
    """Propagate an explosive+shear pulse in `ElasticSolid2D` and compare radial P- and S-wave profiles."""
    sol = ElasticSolid2D(nx=28, ny=28, lx=1.0, ly=1.0, density=2700.0, lame_lambda=5.0e10, lame_mu=2.6e10, boundary="periodic")
    sol.set_gaussian_stress(amplitude=1.0e6, shear_ratio=0.45)
    sol.step(4.0e-6, steps=16)
    mid_j = sol.ny // 2
    xs = [i * sol.dx for i in range(sol.nx)]
    vx_line = [(xs[i], sol.vx[mid_j * sol.nx + i]) for i in range(sol.nx)]
    vy_line = [(xs[i], sol.vy[mid_j * sol.nx + i]) for i in range(sol.nx)]
    return plot_curves(
        "ch38-seismic-ps",
        f"2D Navier–Cauchy granite slab: longitudinal P (c_P={sol.c_p:.0f} m/s) vs shear S (c_S={sol.c_s:.0f} m/s)",
        "x position across midplane (m)",
        "particle velocity (m/s)",
        [
            ("vₓ (compressional P-wave front)", vx_line, SERIES[0], None),
            ("vᵧ (transverse S-wave front)", vy_line, SERIES[1], "4 3"),
        ],
    )
