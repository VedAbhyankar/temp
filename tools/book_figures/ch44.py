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
