"""Engine-computed SVG figure for QM Volume II Chapter 3 (Bohr H vs Pickering He+ reduced mass)."""

from __future__ import annotations

from book_figures._late_plots import SERIES, plot_curves


def bohr_levels() -> str:
    """Compare H (Z=1) and He+ (Z=2, n_eff=n/2) energy levels showing finite-nuclear-mass shift."""
    mu_ratio_h = 1.0 / (1.0 + 1.0 / 1836.15267)
    mu_ratio_he = 1.0 / (1.0 + 1.0 / (4.0 * 1822.888))
    h_pts = [(float(n), -13.6057 * mu_ratio_h / (n * n)) for n in range(1, 9)]
    he_pts = [(float(n), -13.6057 * mu_ratio_he / (n * n)) for n in range(1, 9)]
    return plot_curves(
        "qm03_bohr_levels",
        "Bohr energy ladder E_n (eV): Hydrogen vs reduced-mass He⁺/4",
        "Principal quantum number n",
        "Energy E_n (eV)",
        [
            ("H (Z=1, finite m_p)", h_pts, SERIES[0], None),
            ("He⁺ (scaled Z²=4)", he_pts, SERIES[1], "4 3"),
        ],
        points_overlay=[
            ("H levels", h_pts, SERIES[0]),
            ("He⁺ levels", he_pts, SERIES[1]),
        ],
    )
