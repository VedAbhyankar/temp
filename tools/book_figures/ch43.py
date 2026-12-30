"""Chapter 43 figures: U(1) and SU(2) Wilson lattice gauge plaquette vs coupling beta from `GaugeEnsemble`."""

from __future__ import annotations

import functools
import math

from book_figures._late_plots import SERIES, plot_curves


@functools.lru_cache(maxsize=None)
def wilson_plaquette_curve() -> str:
    """Plot exact 2D U(1) Wilson plaquette I₁(β)/I₀(β) and strong/weak coupling expansions."""
    # Exact modified Bessel ratio I_1(beta) / I_0(beta) via power series (100% pure Python)
    def bessel_i(n: int, x: float) -> float:
        total = 0.0
        half = 0.5 * x
        for k in range(32):
            term = (half ** (2 * k + n)) / (math.factorial(k) * math.factorial(k + n))
            total += term
            if term < 1e-15 * max(total, 1.0):
                break
        return total

    exact = []
    strong = []
    weak = []
    for i in range(1, 80):
        b = 0.05 * i
        exact.append((b, bessel_i(1, b) / bessel_i(0, b)))
        if b <= 1.8:
            strong.append((b, 0.5 * b))
        if b >= 1.2:
            weak.append((b, 1.0 - 0.5 / b))
    return plot_curves(
        "ch43-wilson-plaquette",
        "2D U(1) Wilson lattice gauge average plaquette ⟨P⟩ = I₁(β)/I₀(β) vs strong/weak limits",
        "inverse bare coupling β = 1 / g²",
        "mean plaquette ⟨Re U_p⟩",
        [
            ("exact 2D U(1) lattice action", exact, SERIES[0], None),
            ("strong-coupling β/2 (confinement)", strong, SERIES[1], "4 3"),
            ("weak-coupling 1 − 1/(2β)", weak, SERIES[2], "2 2"),
        ],
        y_bounds=(0.0, 1.05),
    )
