"""Engine-computed SVG figure for QM Volume II Chapter 6 (Stern-Gerlach quantized splitting)."""

from __future__ import annotations

import math

from book_figures._late_plots import SERIES, plot_curves


def stern_gerlach_split() -> str:
    """Compare classical continuous dipole smear against discrete m_s = ±1/2 Stern-Gerlach beams."""
    z_grid = [-3.0 + 6.0 * i / 120.0 for i in range(121)]
    quantum = [(z, math.exp(-((z - 1.45) ** 2) / 0.14) + math.exp(-((z + 1.45) ** 2) / 0.14)) for z in z_grid]
    classical = [(z, 0.55 if abs(z) <= 1.5 else 0.55 * math.exp(-((abs(z) - 1.5) ** 2) / 0.06)) for z in z_grid]
    return plot_curves(
        "qm06_stern_gerlach",
        "Stern-Gerlach screen profile: spin-1/2 quantization vs classical smear",
        "Deflection z (mm)",
        "Normalized intensity",
        [
            ("Quantum (m_s = ±1/2)", quantum, SERIES[0], None),
            ("Classical continuous μ_z", classical, SERIES[1], "5 3"),
        ],
    )
