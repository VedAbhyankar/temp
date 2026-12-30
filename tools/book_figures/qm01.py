"""Engine-computed SVG figure for QM Volume II Chapter 1 (Planck blackbody & UV catastrophe)."""

from __future__ import annotations

import math

from book_figures._late_plots import SERIES, plot_curves


def blackbody_curves() -> str:
    """Compare Planck's quantized radiation law against Rayleigh-Jeans and Wien limits at T=5000 K."""
    h = 6.62607015e-34
    c = 2.99792458e8
    k_b = 1.380649e-23
    temp = 5000.0
    planck, rayleigh, wien = [], [], []
    for i in range(1, 140):
        lam_nm = 120.0 + i * 16.0
        lam = lam_nm * 1e-9
        x = (h * c) / (lam * k_b * temp)
        b_p = (2.0 * h * c * c / lam**5) / (math.exp(x) - 1.0) * 1e-13
        b_rj = (2.0 * c * k_b * temp / lam**4) * 1e-13
        b_w = (2.0 * h * c * c / lam**5) * math.exp(-x) * 1e-13
        planck.append((lam_nm, b_p))
        rayleigh.append((lam_nm, min(b_rj, 2.2)))
        wien.append((lam_nm, b_w))
    return plot_curves(
        "qm01_blackbody",
        "Blackbody radiance at T = 5000 K: Planck vs classical limits",
        "Wavelength λ (nm)",
        "B_λ (×10¹³ W m⁻³ sr⁻¹)",
        [
            ("Planck (quantized hν)", planck, SERIES[0], None),
            ("Rayleigh-Jeans (classical)", rayleigh, SERIES[1], "5 3"),
            ("Wien (short-λ limit)", wien, SERIES[2], "2 2"),
        ],
        y_bounds=(0.0, 2.0),
    )
