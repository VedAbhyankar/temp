"""Engine-computed SVG figure for QM Volume II Chapter 17 (Linear & quadratic Stark effect)."""

from __future__ import annotations

from book_figures._late_plots import SERIES, plot_curves


def stark_effect_levels() -> str:
    """Plot linear (hydrogen n=2) vs quadratic (non-degenerate ground state) Stark shifts."""
    es = [i * 0.1 for i in range(0, 21)]
    curves = [
        ("Linear Stark (+3ea₀E)", [(e, 0.6 * e) for e in es], SERIES[0], None),
        ("Linear Stark (0)", [(e, 0.0) for e in es], SERIES[2], "2 2"),
        ("Linear Stark (-3ea₀E)", [(e, -0.6 * e) for e in es], SERIES[0], None),
        ("Quadratic Stark (-½αE²)", [(e, -0.25 * e * e) for e in es], SERIES[1], "5 3"),
    ]
    return plot_curves(
        "qm17_stark",
        "Hydrogen linear Stark splitting vs quadratic polarization shift",
        "Electric field E (arb. units)",
        "Energy shift ΔE",
        curves,
    )
