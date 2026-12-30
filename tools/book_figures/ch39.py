"""Chapter 39 figures: ideal MHD Alfven wave (`MHD1D`) and kinetic Landau damping (`VlasovPoisson1D`)."""

from __future__ import annotations

import functools
import math

from book_figures._late_plots import SERIES, plot_curves
from simulation.solvers.plasma import MHD1D, VlasovPoisson1D


@functools.lru_cache(maxsize=None)
def vlasov_landau_damping() -> str:
    """Evolve 1D1V Vlasov-Poisson Landau damping and plot electrostatic energy decay log(E_elec(t))."""
    vp = VlasovPoisson1D(nx=24, nv=24, lx=4.0 * math.pi)
    pts = []
    dt = 0.1
    for k in range(55):
        ee = max(vp.electric_energy(), 1e-12)
        pts.append((k * dt, math.log10(ee)))
        vp.step(dt, steps=1)
    return plot_curves(
        "ch39-landau-damping",
        "Collisionless Landau damping of electrostatic energy in 1D1V Vlasov–Poisson",
        "plasma time ωₚ t",
        "log₁₀(electrostatic energy)",
        [("Vlasov–Poisson log₁₀ E_elec(t)", pts, SERIES[0], None)],
    )


@functools.lru_cache(maxsize=None)
def mhd_brio_wu_shock() -> str:
    """Solve the 1D Brio-Wu MHD Riemann shock tube with conservative Rusanov `MHD1D`."""
    mhd = MHD1D(cells=80, length=1.0, gamma=2.0, bx=0.75, boundary="open")
    mhd.set_brio_wu()
    mhd.step(0.002, steps=45)
    xs = [(i + 0.5) * mhd.dx for i in range(mhd.n)]
    rho_pts = list(zip(xs, list(mhd.rho)))
    by_pts = list(zip(xs, list(mhd.by)))
    return plot_curves(
        "ch39-brio-wu",
        "1D Brio–Wu magnetohydrodynamic shock tube (density ρ and transverse Bᵧ)",
        "position x",
        "field value",
        [
            ("density ρ(x)", rho_pts, SERIES[0], None),
            ("transverse Bᵧ(x)", by_pts, SERIES[1], "4 3"),
        ],
    )
