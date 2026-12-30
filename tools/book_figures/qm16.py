"""Engine-computed SVG figure for QM Volume II Chapter 16 (Normal vs anomalous Zeeman splitting)."""

from __future__ import annotations

from book_figures._late_plots import SERIES, plot_curves


def zeeman_splitting() -> str:
    """Plot Zeeman energy shifts ΔE / (μ_B B) = g_J m_J for singlet (g=1) vs Na D2 doublet."""
    bs = [i * 0.1 for i in range(0, 21)]
    curves = [
        ("Normal (g=1, m=+1)", [(b, b) for b in bs], SERIES[0], None),
        ("Normal (g=1, m=0)", [(b, 0.0) for b in bs], SERIES[2], "2 2"),
        ("Normal (g=1, m=-1)", [(b, -b) for b in bs], SERIES[0], None),
        ("Anomalous ²P₃/₂ (g=4/3, m=+3/2)", [(b, 2.0 * b) for b in bs], SERIES[1], "5 3"),
        ("Anomalous ²P₃/₂ (g=4/3, m=-3/2)", [(b, -2.0 * b) for b in bs], SERIES[1], "5 3"),
    ]
    return plot_curves(
        "qm16_zeeman",
        "Normal (g_J = 1) vs anomalous Zeeman splitting (g_J = 4/3)",
        "Magnetic field ratio μ_B B",
        "Level shift ΔE",
        curves,
    )
