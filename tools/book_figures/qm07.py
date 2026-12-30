"""Engine-computed SVG figure for QM Volume II Chapter 7 (Wave-particle duality & photon interference)."""

from __future__ import annotations

import math

from book_figures._late_plots import SERIES, plot_curves


def two_slit_interference() -> str:
    """Compare double-slit wave interference intensity against incoherent sum of single slits."""
    coh, inc = [], []
    for i in range(201):
        u = -8.0 + 16.0 * i / 200.0
        env = (math.sin(0.35 * u) / (0.35 * u)) ** 2 if abs(u) > 1e-6 else 1.0
        coh.append((u, env * (math.cos(1.8 * u) ** 2)))
        inc.append((u, 0.5 * env))
    return plot_curves(
        "qm07_interference",
        "Wave-particle duality: coherent interference vs incoherent sum",
        "Screen coordinate k·d·sin(θ)",
        "Normalized intensity",
        [
            ("Coherent two-slit |ψ₁ + ψ₂|²", coh, SERIES[0], None),
            ("Classical sum |ψ₁|² + |ψ₂|²", inc, SERIES[1], "5 3"),
        ],
    )
