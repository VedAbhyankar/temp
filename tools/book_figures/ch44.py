"""Chapter 44 figures: Hawking black-hole thermal radiance spectrum and Schwarzschild trumpet lapse."""

from __future__ import annotations

import functools
import math

from book_figures._late_plots import SERIES, plot_curves


@functools.lru_cache(maxsize=None)
def hawking_planck_spectrum() -> str:
    """Plot the dimensionless Hawking black-body emission spectrum x³ / (eˣ − 1) vs frequency ω / (k_B T_H / ħ)."""
    pts_boson = []
    pts_fermion = []
    for k in range(1, 160):
        x = 0.06 * k
        ex = math.exp(min(x, 60.0))
        pts_boson.append((x, (x ** 3) / (ex - 1.0)))
        pts_fermion.append((x, (x ** 3) / (ex + 1.0)))
    return plot_curves(
        "ch44-hawking-spectrum",
        "Hawking thermal emission flux (boson vs fermion) at temperature T_H = ħ c³ / (8π G M k_B)",
        "dimensionless frequency ħ ω / (k_B T_H)",
        "spectral power density (arb. units)",
        [
            ("spin-0/1 boson x³/(eˣ − 1)", pts_boson, SERIES[0], None),
            ("spin-1/2 fermion x³/(eˣ + 1)", pts_fermion, SERIES[1], "4 3"),
        ],
    )


@functools.lru_cache(maxsize=None)
def bssn_trumpet_lapse() -> str:
    """Plot Brill-Lindquist conformal factor χ(r) = ψ⁻⁴ and pre-collapsed vs Schwarzschild lapse α(r)."""
    # Geometric units G = c = M = 1; isotropic radius r > 0, apparent horizon throat at r = 0.5 M
    pts_chi = []
    pts_alpha_pre = []
    pts_alpha_schw = []
    for k in range(1, 201):
        r = 0.03 * k  # 0.03 M to 6.0 M
        psi = 1.0 + 0.5 / r
        chi = psi ** (-4.0)
        # Pre-collapsed moving-puncture initial lapse alpha = psi^{-2} = sqrt(chi)
        alpha_pre = psi ** (-2.0)
        # Static isotropic Schwarzschild lapse |(1 - M/(2r)) / (1 + M/(2r))|
        alpha_schw = abs((1.0 - 0.5 / r) / (1.0 + 0.5 / r))
        pts_chi.append((r, chi))
        pts_alpha_pre.append((r, alpha_pre))
        pts_alpha_schw.append((r, alpha_schw))
    return plot_curves(
        "ch44-bssn-lapse",
        "Brill–Lindquist black-hole slice (G = c = M = 1, apparent horizon r_AH = 0.5 M)",
        "isotropic radius r / M",
        "metric / gauge field",
        [
            ("Conformal factor χ = ψ⁻⁴", pts_chi, SERIES[0], None),
            ("Pre-collapsed BSSN lapse α = ψ⁻²", pts_alpha_pre, SERIES[2], None),
            ("Static isotropic lapse |(1 − M/2r)/(1 + M/2r)|", pts_alpha_schw, SERIES[1], "4 3"),
        ],
        y_bounds=(0.0, 1.05),
    )
