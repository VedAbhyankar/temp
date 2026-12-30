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


def _integrate_lane_emden(n_idx: float, dxi: float = 0.01, xi_max: float = 7.2) -> list[tuple[float, float]]:
    """Integrate (1/xi^2) d/dxi (xi^2 theta') + theta^n = 0 from xi = 0 using RK4."""
    xi = 1.0e-4
    th = 1.0 - (xi * xi) / 6.0
    dth = -xi / 3.0
    pts = [(0.0, 1.0), (xi, th)]
    while xi < xi_max and th > 0.0:
        def f_rhs(x: float, y: float, yp: float) -> tuple[float, float]:
            if y <= 0.0:
                return yp, -2.0 * yp / max(x, 1e-8)
            return yp, -(y ** n_idx) - 2.0 * yp / max(x, 1e-8)

        k1_y, k1_p = f_rhs(xi, th, dth)
        k2_y, k2_p = f_rhs(xi + 0.5 * dxi, th + 0.5 * dxi * k1_y, dth + 0.5 * dxi * k1_p)
        k3_y, k3_p = f_rhs(xi + 0.5 * dxi, th + 0.5 * dxi * k2_y, dth + 0.5 * dxi * k2_p)
        k4_y, k4_p = f_rhs(xi + dxi, th + dxi * k3_y, dth + dxi * k3_p)
        th_next = th + (dxi / 6.0) * (k1_y + 2.0 * k2_y + 2.0 * k3_y + k4_y)
        dth_next = dth + (dxi / 6.0) * (k1_p + 2.0 * k2_p + 2.0 * k3_p + k4_p)
        xi_next = xi + dxi
        if th_next <= 0.0:
            # Linear interpolation to exact zero crossing
            frac = th / max(th - th_next, 1e-12)
            pts.append((xi + frac * dxi, 0.0))
            break
        xi, th, dth = xi_next, th_next, dth_next
        pts.append((xi, th))
    return pts


@functools.lru_cache(maxsize=None)
def lane_emden_polytropes() -> str:
    """Plot RK4 Lane-Emden stellar polytrope profiles theta(xi) for n = 0, 1, 1.5, and 3."""
    c0 = _integrate_lane_emden(0.0)
    c1 = _integrate_lane_emden(1.0)
    c15 = _integrate_lane_emden(1.5)
    c3 = _integrate_lane_emden(3.0)
    return plot_curves(
        "ch37-lane-emden",
        "Lane–Emden stellar polytropes θ(ξ) for n = 0, 1, 1.5 (white dwarf), and 3 (Chandrasekhar)",
        "dimensionless radius ξ = r / α",
        "polytropic density variable θ(ξ)",
        [
            ("n = 0 (uniform sphere, ξ₁ = √6 = 2.449)", c0, SERIES[6], "4 3"),
            ("n = 1 (sin ξ / ξ, ξ₁ = π = 3.142)", c1, SERIES[2], "2 2"),
            ("n = 1.5 (non-rel. degenerate, ξ₁ = 3.654)", c15, SERIES[0], None),
            ("n = 3 (relativistic limit, ξ₁ = 6.897)", c3, SERIES[1], None),
        ],
        x_bounds=(0.0, 7.2),
        y_bounds=(0.0, 1.05),
    )
