"""Chapter 36 figures: QCD asymptotic freedom running coupling from `qft_rg` and 1+1D Dirac Klein tunneling."""

from __future__ import annotations

import functools
import math

from book_figures._late_plots import SERIES, plot_curves
from simulation.solvers.dirac import DiracWave1D
from simulation.solvers.qft_rg import qcd_beta, run_rg_flow


@functools.lru_cache(maxsize=None)
def qcd_running_coupling() -> str:
    """Integrate the 2-loop QCD beta function from 2 GeV to 1000 GeV using `qft_rg.run_rg_flow`."""
    res = run_rg_flow(lambda a: qcd_beta(a, n_c=3, n_f=5, loops=2), 0.1180, 91.1876, 1000.0, steps=120)
    res_dn = run_rg_flow(lambda a: qcd_beta(a, n_c=3, n_f=4, loops=2), 0.1180, 91.1876, 2.5, steps=120)
    traj = sorted(list(res_dn["trajectory"]) + list(res["trajectory"]), key=lambda p: p[0])
    pts = [(math.log10(mu), a) for mu, a in traj if mu > 0.0]
    return plot_curves(
        "ch36-qcd-running",
        "QCD asymptotic freedom: 2-loop running coupling αₛ(μ) from `qft_rg`",
        "log₁₀(μ / GeV)",
        "strong coupling αₛ(μ)",
        [("2-loop QCD RG flow", pts, SERIES[0], None)],
        points_overlay=[("M_Z benchmark (91.2 GeV, 0.1180)", [(math.log10(91.1876), 0.1180)], SERIES[1])],
    )


@functools.lru_cache(maxsize=None)
def dirac_klein_packet() -> str:
    """Evolve a 1+1D relativistic Dirac spinor against a supercritical step V₀ > 2 m c²."""
    cells, length, mass = 128, 12.0, 1.0
    dx = length / cells
    x0, sig, k0 = 3.6, 0.9, 2.5
    e0 = math.hypot(mass, k0)
    ratio = k0 / (e0 + mass)
    up, dn = [], []
    for i in range(cells):
        x = (i + 0.5) * dx
        env = math.exp(-((x - x0) ** 2) / (2.0 * sig * sig))
        ph = complex(math.cos(k0 * x), math.sin(k0 * x))
        up.append(env * ph)
        dn.append(env * ratio * ph)
    nrm = math.sqrt(sum(abs(a) ** 2 + abs(b) ** 2 for a, b in zip(up, dn)) * dx)
    up = [a / nrm for a in up]
    dn = [b / nrm for b in dn]
    sol = DiracWave1D(cells, length, up, dn, potential=lambda x: 4.5 if x >= 6.5 else 0.0, mass=mass)
    xs = [(i + 0.5) * dx for i in range(cells)]
    p0 = [(x, abs(a) ** 2 + abs(b) ** 2) for x, a, b in zip(xs, sol.psi1, sol.psi2)]
    sol.step(0.03, steps=110)
    p1 = [(x, abs(a) ** 2 + abs(b) ** 2) for x, a, b in zip(xs, sol.psi1, sol.psi2)]
    return plot_curves(
        "ch36-dirac-klein",
        "1+1D Dirac spinor Klein transmission across supercritical step V₀ = 4.5 m c²",
        "position x (ħ / mc)",
        "spinor density ψ†ψ",
        [
            ("t = 0", p0, SERIES[6], "4 3"),
            ("t = 3.3 (Dirac FDTD)", p1, SERIES[0], None),
        ],
    )
