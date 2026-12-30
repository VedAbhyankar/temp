"""Engine-computed SVG figure for QM Volume II Chapter 2 (Photoelectric threshold & Compton shift)."""

from __future__ import annotations

import math

from book_figures._late_plots import SERIES, plot_curves


def compton_shift() -> str:
    """Plot Compton wavelength shift Δλ(θ) = (h / m_e c)(1 - cos θ) alongside Thomson classical Δλ = 0."""
    lam_c_pm = 2.42631023867  # pm
    compton = []
    thomson = []
    for deg in range(0, 181, 3):
        th = math.radians(deg)
        compton.append((float(deg), lam_c_pm * (1.0 - math.cos(th))))
        thomson.append((float(deg), 0.0))
    return plot_curves(
        "qm02_compton",
        "Compton wavelength shift Δλ(θ) vs classical Thomson scattering",
        "Scattering angle θ (deg)",
        "Δλ (pm)",
        [
            ("Compton quantum recoil", compton, SERIES[0], None),
            ("Thomson classical (Δλ = 0)", thomson, SERIES[1], "4 3"),
        ],
    )
