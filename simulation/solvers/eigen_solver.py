"""General 1D and radial pure-Python quantum bound-state eigensolver and Helium Hartree-Fock SCF (Tier 14b).

Computes discrete bound-state eigenvalues and normalized eigenfunctions of the stationary
Schrodinger equation on an arbitrary finite grid with arbitrary potential V(x) or V(r):

    -(hbar^2 / 2 m) u''(r) + [V(r) + hbar^2 l (l + 1) / (2 m r^2)] u(r) = E u(r)

Uses exact symmetric tridiagonal Sturm-sequence eigenvalue counting with bisection plus inverse
iteration for eigenvectors in pure Python with zero external dependencies. Also provides a
self-consistent radial Hartree-Fock solver for two-electron Helium-like ions (Z >= 2).
"""

from __future__ import annotations

import math
from typing import Callable, Sequence


def _sturm_py(diag: Sequence[float], off2: Sequence[float], lam: float) -> int:
    count = 0
    d = diag[0] - lam
    if d < 0.0:
        count += 1
    for i in range(1, len(diag)):
        if abs(d) < 1e-300:
            d = -1e-300 if d < 0.0 else 1e-300
        d = (diag[i] - lam) - off2[i - 1] / d
        if d < 0.0:
            count += 1
    return count


def _tridiag_eigenvector(diag: Sequence[float], off: Sequence[float], lam: float) -> list[float]:
    """Compute normalized eigenvector of symmetric tridiagonal matrix near `lam` via inverse iteration."""
    n = len(diag)
    v = [math.sin(0.37 * (i + 1) + 0.13) for i in range(n)]
    norm = math.sqrt(sum(x * x for x in v)) or 1.0
    v = [x / norm for x in v]
    shift = lam + 1e-12 * max(1.0, abs(lam))

    # Thomas solve for (T - shift I) y = v (3 iterations reach machine precision)
    for _ in range(3):
        c_prime = [0.0] * n
        d_prime = [0.0] * n
        b0 = diag[0] - shift
        if abs(b0) < 1e-15:
            b0 = 1e-15
        c_prime[0] = off[0] / b0 if n > 1 else 0.0
        d_prime[0] = v[0] / b0
        for i in range(1, n):
            denom = (diag[i] - shift) - off[i - 1] * c_prime[i - 1]
            if abs(denom) < 1e-15:
                denom = 1e-15
            c_prime[i] = (off[i] / denom) if i < n - 1 else 0.0
            d_prime[i] = (v[i] - off[i - 1] * d_prime[i - 1]) / denom
        y = [0.0] * n
        y[n - 1] = d_prime[n - 1]
        for i in range(n - 2, -1, -1):
            y[i] = d_prime[i] - c_prime[i] * y[i + 1]
        ynorm = math.sqrt(sum(x * x for x in y)) or 1.0
        v = [x / ynorm for x in y]
    return v


def tridiagonal_lowest(
    diag: Sequence[float],
    off: Sequence[float],
    n_states: int = 5,
    *,
    tol: float = 1e-12,
    backend: str = "python",
) -> tuple[list[float], list[list[float]], str]:
    """Compute the lowest `n_states` eigenvalues and eigenvectors of a real symmetric tridiagonal matrix."""
    n = len(diag)
    if n < 2 or len(off) != n - 1:
        raise ValueError("tridiagonal_lowest needs len(diag) >= 2 and len(off) == len(diag) - 1")
    if backend not in ("auto", "python"):
        raise ValueError(f"backend must be 'auto' or 'python' (got {backend!r})")
    k_states = min(int(n_states), n)
    off2_list = [o * o for o in off]

    # Gershgorin bounds
    lo_all = min(
        diag[i] - (abs(off[i - 1]) if i > 0 else 0.0) - (abs(off[i]) if i < n - 1 else 0.0)
        for i in range(n)
    ) - 1.0
    hi_all = max(
        diag[i] + (abs(off[i - 1]) if i > 0 else 0.0) + (abs(off[i]) if i < n - 1 else 0.0)
        for i in range(n)
    ) + 1.0

    energies: list[float] = []
    vectors: list[list[float]] = []
    for k in range(1, k_states + 1):
        lo = energies[-1] if energies else lo_all
        hi = hi_all
        for _ in range(90):
            mid = 0.5 * (lo + hi)
            if _sturm_py(diag, off2_list, mid) >= k:
                hi = mid
            else:
                lo = mid
            if hi - lo <= tol * max(1.0, abs(mid)):
                break
        lam = 0.5 * (lo + hi)
        energies.append(lam)
        vectors.append(_tridiag_eigenvector(diag, off, lam))
    return energies, vectors, "python"


class EigenSolver1D:
    """General 1D pure-Python stationary Schrodinger eigensolver on [x_min, x_max] with Dirichlet boundaries."""

    def __init__(
        self,
        x_min: float,
        x_max: float,
        n_grid: int,
        potential: Callable[[float], float],
        *,
        mass: float = 1.0,
        hbar: float = 1.0,
        backend: str = "python",
    ):
        if n_grid < 8 or x_max <= x_min:
            raise ValueError("EigenSolver1D needs n_grid >= 8 and x_max > x_min")
        if backend not in ("auto", "python"):
            raise ValueError(f"backend must be 'auto' or 'python' (got {backend!r})")
        self.x_min = float(x_min)
        self.x_max = float(x_max)
        self.n_grid = int(n_grid)
        self.dx = (self.x_max - self.x_min) / float(self.n_grid + 1)
        self.xs = [self.x_min + (i + 1) * self.dx for i in range(self.n_grid)]
        self.mass = float(mass)
        self.hbar = float(hbar)
        self.potential = potential
        self.backend = "python"

    def solve(self, n_states: int = 5) -> tuple[list[float], list[list[float]]]:
        """Return (energies, normalized_wavefunctions) for the lowest `n_states` bound states."""
        kin = (self.hbar * self.hbar) / (2.0 * self.mass * self.dx * self.dx)
        diag = [2.0 * kin + float(self.potential(x)) for x in self.xs]
        off = [-kin] * (self.n_grid - 1)
        energies, vecs, used = tridiagonal_lowest(diag, off, n_states=n_states, backend=self.backend)
        self.backend = used
        inv_sqrt_dx = 1.0 / math.sqrt(self.dx)
        psis = [[c * inv_sqrt_dx for c in v] for v in vecs]
        return energies, psis


def radial_bound_states(
    potential: Callable[[float], float],
    r_max: float,
    n_grid: int = 400,
    *,
    l: int = 0,
    mass: float = 1.0,
    hbar: float = 1.0,
    n_states: int = 4,
    backend: str = "python",
) -> tuple[list[float], list[float], list[list[float]]]:
    """Solve radial Schrodinger u(r) = r R(r) on (0, r_max) with centrifugal term l(l+1)/(2 m r^2).

    Returns (radii, energies, radial_u_states).
    """
    eff_v = lambda r: float(potential(r)) + (hbar * hbar * l * (l + 1)) / (2.0 * mass * r * r)
    solver = EigenSolver1D(0.0, r_max, n_grid, eff_v, mass=mass, hbar=hbar, backend=backend)
    energies, states = solver.solve(n_states=n_states)
    return solver.xs, energies, states


def helium_hartree_fock(
    z: float = 2.0,
    *,
    r_max: float = 12.0,
    n_grid: int = 300,
    max_iter: int = 30,
    tol: float = 1e-7,
) -> dict[str, float]:
    """Self-consistent radial Hartree-Fock ground state for a 2-electron atom (atomic units hbar=m=e=1).

    Computes the 1s orbital eigenvalue epsilon_1s, Hartree electron-electron repulsion integral J_1s1s,
    and total ground-state energy E_HF = 2 * epsilon_1s - J_1s1s (exact HF limit for Helium: -2.8617 Ha).
    """
    dr = r_max / float(n_grid + 1)
    rs = [(i + 1) * dr for i in range(n_grid)]
    v_hartree = [0.0] * n_grid
    eps = 0.0
    j_int = 0.0
    e_total = 0.0

    for it in range(1, max_iter + 1):
        kin = 0.5 / (dr * dr)
        diag = [2.0 * kin - z / rs[i] + v_hartree[i] for i in range(n_grid)]
        off = [-kin] * (n_grid - 1)
        evals, evecs, _ = tridiagonal_lowest(diag, off, n_states=1)
        eps = evals[0]
        u = evecs[0]  # sum u_i^2 = 1
        # Exact discrete spherical Poisson integral for V_H(r) = integral |u(r')|^2 / max(r, r') dr'
        prob = [c * c for c in u]
        prefix_q = [0.0] * n_grid
        acc = 0.0
        for i in range(n_grid):
            acc += prob[i]
            prefix_q[i] = acc
        suffix_invr = [0.0] * (n_grid + 1)
        for i in range(n_grid - 1, -1, -1):
            suffix_invr[i] = suffix_invr[i + 1] + prob[i] / rs[i]
        new_vh = [prefix_q[i] / rs[i] + suffix_invr[i + 1] for i in range(n_grid)]
        j_int = sum(prob[i] * new_vh[i] for i in range(n_grid))
        e_new = 2.0 * eps - j_int
        if it > 1 and abs(e_new - e_total) < tol:
            e_total = e_new
            break
        e_total = e_new
        # Linear mixing for smooth SCF convergence
        v_hartree = [0.5 * old + 0.5 * new for old, new in zip(v_hartree, new_vh)]
    return {
        "z": float(z),
        "epsilon_1s_ha": float(eps),
        "hartree_j_ha": float(j_int),
        "total_energy_ha": float(e_total),
        "iterations": it,
    }
