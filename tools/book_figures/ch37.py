"""Chapter 37 figures: Friedmann scale factor a(t) across matter, radiation, and Lambda-CDM cosmologies."""

from __future__ import annotations

import functools
import math

from book_figures._late_plots import SERIES, plot_curves


def _integrate_friedmann(omega_m: float, omega_r: float, omega_l: float, dt: float = 0.005, steps: int = 400):
    a = 1.0e-3
    pts = [(0.0, a)]
    t = 0.0
    for _ in range(steps):
        def h_of(av: float) -> float:
            av = max(av, 1.0e-6)
            return math.sqrt(omega_r / (av ** 4) + omega_m / (av ** 3) + omega_l)
        k1 = a * h_of(a)
        k2 = (a + 0.5 * dt * k1) * h_of(a + 0.5 * dt * k1)
        k3 = (a + 0.5 * dt * k2) * h_of(a + 0.5 * dt * k2)
        k4 = (a + dt * k3) * h_of(a + dt * k3)
        a += (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        t += dt
        pts.append((t, a))
        if a > 2.2:
            break
    return pts


@functools.lru_cache(maxsize=None)
def friedmann_scale_factors() -> str:
    """Compare numerical RK4 Friedmann expansion a(H₀ t) for EdS matter, radiation, and Planck Lambda-CDM."""
    lcdm = _integrate_friedmann(0.315, 9.2e-5, 0.685, dt=0.005, steps=340)
    eds = _integrate_friedmann(1.0, 0.0, 0.0, dt=0.005, steps=340)
    rad = _integrate_friedmann(0.0, 1.0, 0.0, dt=0.005, steps=340)
    return plot_curves(
        "ch37-friedmann-expansion",
        "Friedmann scale factor a(H₀ t): Planck ΛCDM vs Einstein–de Sitter and radiation",
        "cosmic time H₀ t",
        "scale factor a(t)",
        [
            ("Planck ΛCDM (Ωₘ=0.315, Ω_Λ=0.685)", lcdm, SERIES[0], None),
            ("Einstein–de Sitter (Ωₘ=1)", eds, SERIES[1], "4 3"),
            ("radiation-dominated (Ωᵣ=1)", rad, SERIES[2], "2 2"),
        ],
        x_bounds=(0.0, 1.6),
        y_bounds=(0.0, 2.0),
    )
