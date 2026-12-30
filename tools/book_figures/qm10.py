"""Engine-computed SVG figure for QM Volume II Chapter 10 (Classical vs quantum optical dispersion)."""

from __future__ import annotations

from book_figures._late_plots import SERIES, plot_curves


def anomalous_dispersion() -> str:
    """Plot Lorentz/Ladenburg dispersive refractive index n(ω) - 1 and absorption across resonance."""
    disp, abs_c = [], []
    w0 = 1.0
    gam = 0.08
    for i in range(180):
        w = 0.55 + i * 0.005
        d = (w0 * w0 - w * w) ** 2 + (gam * w) ** 2
        n_shift = 0.08 * (w0 * w0 - w * w) / d
        kappa = 0.08 * (gam * w) / d
        disp.append((w, max(-0.8, min(0.8, n_shift))))
        abs_c.append((w, min(1.0, kappa)))
    return plot_curves(
        "qm10_dispersion",
        "Lorentz / Ladenburg dispersion across resonance ω₀",
        "Frequency ratio ω / ω₀",
        "Susceptibility (re & im)",
        [
            ("Refractive shift Re χ(ω)", disp, SERIES[0], None),
            ("Absorption Im χ(ω)", abs_c, SERIES[1], "4 3"),
        ],
    )
