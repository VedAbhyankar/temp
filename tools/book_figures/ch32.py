"""Chapter 32 figures: unitary wavepacket tunneling and harmonic eigenfunctions from `QuantumWave1D` & `EigenSolver1D`."""

from __future__ import annotations

import functools
import math

from book_figures._late_plots import SERIES, plot_curves
from simulation.solvers.eigen_solver import EigenSolver1D
from simulation.solvers.quantum import gaussian_packet_1d


@functools.lru_cache(maxsize=None)
def barrier_tunneling() -> str:
    """Evolve a 1D Gaussian wavepacket against a potential barrier with unitary Crank-Nicolson."""
    v0 = 2.5
    wf = gaussian_packet_1d(
        nx=160, x_min=-10.0, x_max=10.0, x0=-3.5, sigma0=0.9, p0=2.2,
        potential=lambda x: v0 if 0.0 <= x <= 1.2 else 0.0,
        mass=1.0, hbar=1.0,
    )
    xs = wf.grid_x()
    d0 = list(zip(xs, wf.probability_density()))
    wf.step(0.04, steps=65)
    d1 = list(zip(xs, wf.probability_density()))
    bar = [(x, 0.25 if 0.0 <= x <= 1.2 else 0.0) for x in xs]
    return plot_curves(
        "ch32-barrier-tunneling",
        "Unitary Crank–Nicolson tunneling through a finite square barrier",
        "position x (natural units)",
        "probability density |ψ(x)|²",
        [
            ("|ψ(x, 0)|²", d0, SERIES[6], "4 3"),
            ("|ψ(x, T)|² (reflected + transmitted)", d1, SERIES[0], None),
            ("barrier V(x) (scaled)", bar, SERIES[1], "2 2"),
        ],
    )


@functools.lru_cache(maxsize=None)
def harmonic_eigenfunctions() -> str:
    """Compute the lowest three quantum harmonic oscillator states directly with `EigenSolver1D`."""
    sol = EigenSolver1D(-5.0, 5.0, 140, lambda x: 0.5 * x * x)
    evals, vecs = sol.solve(n_states=3)
    xs = [sol.x_min + i * sol.dx for i in range(len(vecs[0]))]
    c0 = [(x, evals[0] + 1.2 * v) for x, v in zip(xs, vecs[0])]
    c1 = [(x, evals[1] + 1.2 * v) for x, v in zip(xs, vecs[1])]
    c2 = [(x, evals[2] + 1.2 * v) for x, v in zip(xs, vecs[2])]
    return plot_curves(
        "ch32-harmonic-eigenfunctions",
        "Sturm–Liouville harmonic oscillator eigenstates ψ₀, ψ₁, ψ₂ offset by Eₙ",
        "x / x₀",
        "energy Eₙ / ħω and shifted ψₙ(x)",
        [
            (f"n = 0 (E = {evals[0]:.3f})", c0, SERIES[0], None),
            (f"n = 1 (E = {evals[1]:.3f})", c1, SERIES[1], None),
            (f"n = 2 (E = {evals[2]:.3f})", c2, SERIES[2], None),
        ],
    )


@functools.lru_cache(maxsize=None)
def barrier_transmission_resonances() -> str:
    """Plot exact 1D square-barrier transmission T(E/V0) vs WKB below V0 and resonant peaks above V0."""
    # Dimensionless barrier strength beta = a * sqrt(2 m V0) / hbar
    def exact_t(eps: float, beta: float) -> float:
        if eps <= 1e-6:
            return 0.0
        if abs(eps - 1.0) < 1e-6:
            return 1.0 / (1.0 + 0.25 * beta * beta)
        if eps < 1.0:
            ka = beta * math.sqrt(1.0 - eps)
            sh = math.sinh(min(ka, 50.0))
            return 1.0 / (1.0 + (sh * sh) / (4.0 * eps * (1.0 - eps)))
        qa = beta * math.sqrt(eps - 1.0)
        sn = math.sin(qa)
        return 1.0 / (1.0 + (sn * sn) / (4.0 * eps * (eps - 1.0)))

    pts_b3, pts_b5, pts_wkb = [], [], []
    for i in range(1, 220):
        eps = 3.0 * i / 219.0
        pts_b3.append((eps, exact_t(eps, 3.5)))
        pts_b5.append((eps, exact_t(eps, 6.0)))
        if eps < 0.995:
            pts_wkb.append((eps, math.exp(-2.0 * 3.5 * math.sqrt(1.0 - eps))))
    return plot_curves(
        "ch32-barrier-resonances",
        "1D square barrier transmission T(E/V₀): tunneling (E < V₀) and Ramsauer peaks (E > V₀)",
        "incident energy ratio E / V₀",
        "transmission probability T(E)",
        [
            ("Exact T(E), κ₀ a = 3.5", pts_b3, SERIES[0], None),
            ("Exact T(E), κ₀ a = 6.0", pts_b5, SERIES[2], "4 3"),
            ("WKB exp(−2 κ a), κ₀ a = 3.5", pts_wkb, SERIES[1], "2 2"),
        ],
        x_bounds=(0.0, 3.0),
        y_bounds=(0.0, 1.05),
    )
