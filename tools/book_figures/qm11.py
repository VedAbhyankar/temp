"""Engine-computed SVG figure for QM Volume II Chapter 11 (Zero-point energy vs classical thermal energy)."""

from __future__ import annotations

import math

from book_figures._late_plots import SERIES, plot_curves


def zero_point_energy() -> str:
    """Compare Planck oscillator mean energy with and without zero-point term hν/2."""
    with_zpe, without_zpe, classical = [], [], []
    for i in range(1, 120):
        t_star = 0.04 * i  # kT / (h*nu)
        x = 1.0 / t_star
        n_bar = 1.0 / (math.exp(min(x, 80.0)) - 1.0) if x < 80.0 else 0.0
        with_zpe.append((t_star, n_bar + 0.5))
        without_zpe.append((t_star, n_bar))
        classical.append((t_star, t_star))
    return plot_curves(
        "qm11_zpe",
        "Mean oscillator energy: zero-point floor (hν/2) as T → 0",
        "Dimensionless temperature k_B T / hν",
        "⟨E⟩ / hν",
        [
            ("Planck 2nd theory (with hν/2)", with_zpe, SERIES[0], None),
            ("Planck 1st theory (no ZPE)", without_zpe, SERIES[1], "5 3"),
            ("Classical equipartition k_B T", classical, SERIES[2], "2 2"),
        ],
    )
