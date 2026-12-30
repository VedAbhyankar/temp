"""Chapter 34 figures: Larmor spin precession from `PauliSpinSolver` and CHSH Bell inequality curve."""

from __future__ import annotations

import functools
import math

from book_figures._late_plots import SERIES, plot_curves
from simulation.solvers.dirac import PauliSpinSolver


@functools.lru_cache(maxsize=None)
def larmor_spin_precession() -> str:
    """Evolve a spin-1/2 state in a uniform B_z field using `PauliSpinSolver`."""
    sol = PauliSpinSolver(chi=(1.0 / math.sqrt(2.0), 1.0 / math.sqrt(2.0)), gamma=1.0)
    b_fn = lambda _t: (0.0, 0.0, 2.0)
    sxs, sys_ = [], []
    dt = 0.04
    for k in range(160):
        t = k * dt
        sx, sy, _sz = sol.bloch_vector()
        sxs.append((t, sx))
        sys_.append((t, sy))
        sol.step(dt, b_field=b_fn)
    return plot_curves(
        "ch34-larmor-precession",
        "Exact unitary Larmor spin precession ⟨σₓ⟩ and ⟨σᵧ⟩ in B_z = 2",
        "time t",
        "Bloch expectation ⟨σᵢ⟩",
        [
            ("⟨σₓ(t)⟩", sxs, SERIES[0], None),
            ("⟨σᵧ(t)⟩", sys_, SERIES[1], "4 3"),
        ],
    )


@functools.lru_cache(maxsize=None)
def chsh_bell_curve() -> str:
    """Plot the quantum singlet CHSH correlator S(θ) against the Bell classical bound |S| ≤ 2."""
    pts_q = []
    pts_cl = []
    for k in range(181):
        deg = k
        th = math.radians(deg)
        # S(theta) = |3 cos(theta) - cos(3 theta)| for coplanar angles 0, theta, 2 theta, 3 theta
        s_val = abs(3.0 * math.cos(th) - math.cos(3.0 * th))
        pts_q.append((float(deg), s_val))
        pts_cl.append((float(deg), 2.0))
    return plot_curves(
        "ch34-chsh-bell",
        "Singlet CHSH correlation S(θ) violating the classical Bell bound |S| ≤ 2 (peak 2√2)",
        "analyzer step angle θ (deg)",
        "CHSH parameter |S(θ)|",
        [
            ("quantum singlet |S(θ)|", pts_q, SERIES[0], None),
            ("local hidden-variable bound S = 2", pts_cl, SERIES[1], "4 3"),
        ],
    )
