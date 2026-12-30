"""Chapter 31 figures: 2D elastodynamics P/S waves, discrete-continuum lattice dispersion, and parabolic acoustic focusing."""

from __future__ import annotations

import functools
import math

from book_figures._late_plots import SERIES, plot_curves
from simulation.solvers.acoustics import AcousticWave2D
from simulation.solvers.elasticity import ElasticSolid2D
from simulation.solvers.geometry import ParabolicDishSDF


@functools.lru_cache(maxsize=None)
def seismic_ps_separation() -> str:
    """Propagate an explosive+shear pulse in `ElasticSolid2D` and compare radial P- and S-wave profiles."""
    sol = ElasticSolid2D(
        nx=28,
        ny=28,
        lx=1.0,
        ly=1.0,
        density=2700.0,
        lame_lambda=5.0e10,
        lame_mu=2.6e10,
        boundary="periodic",
    )
    sol.set_gaussian_stress(amplitude=1.0e6, shear_ratio=0.45)
    sol.step(4.0e-6, steps=16)
    mid_j = sol.ny // 2
    xs = [i * sol.dx for i in range(sol.nx)]
    vx_line = [(xs[i], sol.vx[mid_j * sol.nx + i]) for i in range(sol.nx)]
    vy_line = [(xs[i], sol.vy[mid_j * sol.nx + i]) for i in range(sol.nx)]
    return plot_curves(
        "ch38-seismic-ps",
        f"2D Navier–Cauchy granite slab: longitudinal P (c_P={sol.c_p:.0f} m/s) vs shear S (c_S={sol.c_s:.0f} m/s)",
        "x position across midplane (m)",
        "particle velocity (m/s)",
        [
            ("vₓ (compressional P-wave front)", vx_line, SERIES[0], None),
            ("vᵧ (transverse S-wave front)", vy_line, SERIES[1], "4 3"),
        ],
    )


@functools.lru_cache(maxsize=None)
def discrete_continuum_dispersion() -> str:
    """Compare discrete 1D harmonic-lattice dispersion ω(k) and group velocity v_g(k) against the continuum wave limit."""
    n = 140
    pts_cont = []
    pts_lat = []
    pts_vg = []
    for i in range(n + 1):
        ka = math.pi * i / n
        w_cont = ka
        w_lat = 2.0 * math.sin(0.5 * ka)
        vg = math.cos(0.5 * ka)
        pts_cont.append((ka / math.pi, w_cont))
        pts_lat.append((ka / math.pi, w_lat))
        pts_vg.append((ka / math.pi, vg))
    return plot_curves(
        "ch38-discrete-continuum",
        "1D harmonic chain vs continuum wave PDE across the first Brillouin zone (k a ∈ [0, π])",
        "reduced wavenumber k a / π",
        "dimensionless frequency ω / ω₀  or  v_g / c_s",
        [
            ("Continuum wave PDE ω = c_s k", pts_cont, SERIES[6], "4 3"),
            ("Discrete lattice ω = 2 ω₀ sin(k a / 2)", pts_lat, SERIES[0], None),
            ("Lattice group velocity v_g / c_s = cos(k a / 2)", pts_vg, SERIES[1], "2 2"),
        ],
    )


@functools.lru_cache(maxsize=None)
def parabolic_acoustic_caustic() -> str:
    """Simulate a 2D acoustic pulse reflecting off a curved parabolic SDF dish onto a focal vs off-axis microphone."""
    nx, ny = 56, 56
    sol = AcousticWave2D(nx=nx, ny=ny, lx=1.0, ly=1.0, sound_speed=343.0, boundary="absorbing", damping=0.4)
    dish = ParabolicDishSDF(vx=0.18, vy=0.50, focal_length=0.26, aperture=0.66, thickness=0.04, angle_deg=0.0)
    sol.apply_sdf(dish)
    # Place Gaussian source in front of the dish opening so waves reflect to the focus (0.44, 0.50)
    sx, sy, sigma = 0.72, 0.50, 0.055
    for j in range(ny):
        y = j * sol.dy
        for i in range(nx):
            x = i * sol.dx
            r2 = (x - sx) ** 2 + (y - sy) ** 2
            sol.p[j * nx + i] = 2.0 * math.exp(-0.5 * r2 / (sigma * sigma))
    sol.add_probe("focus", 0.44, 0.50)
    sol.add_probe("off_axis", 0.44, 0.74)
    dt = 2.5e-5
    steps = 110
    sol.step(dt, steps=steps)
    ts_foc, ps_foc = sol.probe_history("focus")
    ts_off, ps_off = sol.probe_history("off_axis")
    pts_foc = [(t * 1e3, p) for t, p in zip(ts_foc, ps_foc)]
    pts_off = [(t * 1e3, p) for t, p in zip(ts_off, ps_off)]
    return plot_curves(
        "ch38-parabolic-caustic",
        "2D FDTD acoustic focusing by a curved parabolic SDF dish (f = 0.26 m, c = 343 m/s)",
        "time t (ms)",
        "microphone pressure p (Pa)",
        [
            ("Focal microphone (x = 0.44, y = 0.50 m)", pts_foc, SERIES[0], None),
            ("Off-axis microphone (x = 0.44, y = 0.74 m)", pts_off, SERIES[1], "4 3"),
        ],
    )
