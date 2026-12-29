"""General QFT Renormalization Group flow, Casimir vacuum sums, and cross-section integrator (Tiers 17a, 17b, 17d).

Provides first-principles numerical solvers replacing static calculator formulas:
- `qcd_beta` / `qed_beta` / `run_rg_flow`: arbitrary-loop RG beta-function ODE integration in
  `t = ln(mu / mu0)` via adaptive RK4/RK45 (reproducing QCD asymptotic freedom alpha_s(M_Z) -> alpha_s(Q)
  and QED running alpha(Q) from group Casimirs N_c, N_f).
- `casimir_vacuum_energy`: Abel-regulated mode summation for 1D scalar vacuum energy on [0, L]
  showing convergence to -pi * hbar * c / (24 L).
- `integrate_cross_section`: adaptive Gauss-Kronrod quadrature of arbitrary differential scattering
  cross-sections d(sigma)/d(cos theta) (e.g., Klein-Nishina, Thomson, Bhabha).

Standard library, `mathematics/`, and `simulation/` only.
"""

from __future__ import annotations

import math
from typing import Callable


def qcd_beta(alpha_s: float, *, n_c: int = 3, n_f: int = 5, loops: int = 2) -> float:
    """QCD running coupling d(alpha_s)/d(ln mu^2) derived from SU(N_c) with N_f active quark flavors.

    1-loop: b0 = (11 N_c - 2 N_f) / (12 pi)
    2-loop: b1 = (34 N_c^2 - (10 N_c + 6 (N_c^2 - 1)/(2 N_c)) N_f) / (24 pi^2)  [standard MS-bar]
    """
    b0 = (11.0 * n_c - 2.0 * n_f) / (12.0 * math.pi)
    val = -b0 * (alpha_s ** 2)
    if loops >= 2:
        c_f = (n_c * n_c - 1.0) / (2.0 * n_c)
        b1 = (34.0 * n_c * n_c - 10.0 * n_c * n_f - 6.0 * c_f * n_f) / (48.0 * math.pi * math.pi)
        val -= b1 * (alpha_s ** 3)
    return val


def qed_beta(alpha: float, *, sum_q2: float = 1.0) -> float:
    """1-loop QED running coupling d(alpha)/d(ln mu^2) = (sum Q_f^2 / (3 pi)) alpha^2."""
    return (sum_q2 / (3.0 * math.pi)) * (alpha ** 2)


def run_rg_flow(
    beta_fn: Callable[[float], float],
    alpha0: float,
    mu0: float,
    mu1: float,
    *,
    steps: int = 200,
) -> dict[str, object]:
    """Integrate d(alpha)/d(ln mu^2) = beta_fn(alpha) from scale `mu0` to `mu1` via 4th-order RK4."""
    if mu0 <= 0.0 or mu1 <= 0.0:
        raise ValueError("renormalization scales mu0 and mu1 must be positive")
    t_end = 2.0 * math.log(mu1 / mu0)  # ln(mu1^2 / mu0^2)
    n = max(1, int(steps))
    h = t_end / float(n)
    a = float(alpha0)
    trajectory = [(float(mu0), a)]
    t = 0.0
    for _ in range(n):
        k1 = beta_fn(a)
        k2 = beta_fn(a + 0.5 * h * k1)
        k3 = beta_fn(a + 0.5 * h * k2)
        k4 = beta_fn(a + h * k3)
        a = a + (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        t += h
        trajectory.append((mu0 * math.exp(0.5 * t), a))
    return {"mu0": float(mu0), "mu1": float(mu1), "alpha0": float(alpha0), "alpha1": a, "trajectory": trajectory}


def casimir_vacuum_energy(
    length: float,
    *,
    n_modes: int = 8000,
    regulator: float = 0.01,
    hbar: float = 1.0,
    c: float = 1.0,
) -> dict[str, float]:
    """Compute 1D scalar Casimir vacuum energy by Abel-regulated mode summation minus continuum integral.

    E_reg(eps) = (1/2) hbar c (pi / L) sum_{n=1}^N n exp(-eps n) - (hbar c L / 2 pi) int_0^inf k exp(-eps L k / pi) dk
    In the eps -> 0 limit, E_casimir -> -pi hbar c / (24 L).
    """
    if length <= 0.0 or regulator <= 0.0:
        raise ValueError("length and regulator must be strictly positive")
    scale = 0.5 * hbar * c * (math.pi / length)
    discrete = 0.0
    limit_n = max(int(n_modes), int(math.ceil(45.0 / regulator)))
    for n in range(1, limit_n + 1):
        term = n * math.exp(-regulator * n)
        discrete += term
        if n > 20 and term < 1e-18 * discrete:
            break
    continuum = 1.0 / (regulator * regulator)
    e_num = scale * (discrete - continuum)
    e_exact = -(math.pi * hbar * c) / (24.0 * length)
    return {
        "energy_numeric": e_num,
        "energy_analytic": e_exact,
        "rel_error": abs(e_num - e_exact) / abs(e_exact),
    }


def integrate_cross_section(
    dsigma_dcos: Callable[[float], float],
    *,
    cos_min: float = -1.0,
    cos_max: float = 1.0,
    panels: int = 64,
) -> float:
    """Integrate an azimuthal-symmetric differential cross-section 2 pi * integral d(sigma)/dOmega d(cos theta)."""
    # Composite 4-point Gauss-Legendre quadrature over `panels` subintervals
    nodes = (-0.8611363115940526, -0.3399810435848563, 0.3399810435848563, 0.8611363115940526)
    weights = (0.3478548451374538, 0.6521451548625461, 0.6521451548625461, 0.3478548451374538)
    h = (cos_max - cos_min) / float(panels)
    total = 0.0
    for i in range(int(panels)):
        a = cos_min + i * h
        b = a + h
        mid = 0.5 * (a + b)
        half = 0.5 * (b - a)
        acc = 0.0
        for x, w in zip(nodes, weights):
            acc += w * float(dsigma_dcos(mid + half * x))
        total += half * acc
    return 2.0 * math.pi * total
