"""Chapter 35 figures: semi-empirical nuclear binding energy per nucleon curve B(A, Z)/A."""

from __future__ import annotations

import functools

from book_figures._late_plots import SERIES, plot_curves


@functools.lru_cache(maxsize=None)
def binding_energy_curve() -> str:
    """Plot the Bethe-Weizsacker valley-of-stability binding energy per nucleon B/A across A = 4..240."""
    a_v, a_s, a_c, a_a = 15.75, 17.8, 0.711, 23.7
    pts = []
    for a_num in range(4, 241, 2):
        # Valley of stability Z*(A) minimizing M(A, Z)
        z_star = a_num / (2.0 + 0.0157 * (a_num ** (2.0 / 3.0)))
        b_tot = (
            a_v * a_num
            - a_s * (a_num ** (2.0 / 3.0))
            - a_c * z_star * (z_star - 1.0) / (a_num ** (1.0 / 3.0))
            - a_a * ((a_num - 2.0 * z_star) ** 2) / a_num
        )
        pts.append((float(a_num), b_tot / a_num))
    # Highlight benchmark nuclei (He-4, C-12, O-16, Fe-56, U-238)
    bench = [(4.0, 7.074), (12.0, 7.680), (16.0, 7.976), (56.0, 8.790), (238.0, 7.570)]
    return plot_curves(
        "ch35-binding-energy",
        "Nuclear binding energy per nucleon B/A along the valley of stability",
        "mass number A",
        "B / A (MeV)",
        [("Bethe–Weizsäcker liquid drop", pts, SERIES[0], None)],
        points_overlay=[("AME benchmarks (⁴He, ¹²C, ¹⁶O, ⁵⁶Fe, ²³⁸U)", bench, SERIES[1])],
    )
