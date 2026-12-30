"""Chapter 45 figures: Lambda-CDM density parameters Omega_r(z), Omega_m(z), Omega_Lambda(z) vs redshift."""

from __future__ import annotations

import functools
import math

from book_figures._late_plots import SERIES, plot_curves


@functools.lru_cache(maxsize=None)
def cosmic_energy_budget() -> str:
    """Plot radiation, matter, and dark-energy fractional densities from z = 10⁵ to today (z = 0)."""
    om0, or0, ol0 = 0.315, 9.2e-5, 0.685
    pts_r, pts_m, pts_l = [], [], []
    for k in range(121):
        # log10(1 + z) from 0 to 5
        u = 5.0 * k / 120.0
        zp1 = 10.0 ** u
        er = or0 * (zp1 ** 4)
        em = om0 * (zp1 ** 3)
        el = ol0
        tot = er + em + el
        pts_r.append((u, er / tot))
        pts_m.append((u, em / tot))
        pts_l.append((u, el / tot))
    return plot_curves(
        "ch45-cosmic-budget",
        "Cosmic energy budget Ωᵢ(z) from radiation era (z = 10⁵) to dark-energy dominance (z = 0)",
        "log₁₀(1 + z)",
        "fractional density Ωᵢ(z)",
        [
            ("radiation Ωᵣ(z)", pts_r, SERIES[1], None),
            ("matter Ωₘ(z)", pts_m, SERIES[0], None),
            ("dark energy Ω_Λ(z)", pts_l, SERIES[2], "4 3"),
        ],
        y_bounds=(0.0, 1.05),
    )
