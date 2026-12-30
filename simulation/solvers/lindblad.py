"""Pure-Python Lindblad (GKSL) open quantum system master-equation solver.

Evolves the density matrix rho(t) of an arbitrary d-dimensional open quantum system under the
Gorini-Kossakowski-Sudarshan-Lindblad master equation:

    d rho / dt = -(i / hbar) [H, rho] + sum_k gamma_k (L_k rho L_k^dag - 1/2 {L_k^dag L_k, rho})

via 4th-order Runge-Kutta with Hermiticity projection and trace check (`Tr(rho) = 1`, `A14a.1`),
exposing exact purity `Tr(rho^2)`, von Neumann entropy `S(rho) = -Tr(rho ln rho)`, observable
expectations `Tr(O rho)`, and Bloch vector `(sx, sy, sz)` for 2-level qubits.

Standard library, `mathematics/`, `physics/`, and `simulation/` only (`A0.49`, zero numpy/scipy).
"""

from __future__ import annotations

import math
from typing import Sequence

from simulation.solvers.field_grid import FieldWorldError
from simulation.solvers.state import WorldState


def _mat_mul(a: list[list[complex]], b: list[list[complex]]) -> list[list[complex]]:
    n = len(a)
    out = [[0j] * n for _ in range(n)]
    for i in range(n):
        ai = a[i]
        oi = out[i]
        for k in range(n):
            aik = ai[k]
            if aik == 0j:
                continue
            bk = b[k]
            for j in range(n):
                oi[j] += aik * bk[j]
    return out


def _mat_dag(a: list[list[complex]]) -> list[list[complex]]:
    n = len(a)
    return [[a[j][i].conjugate() for j in range(n)] for i in range(n)]


def _mat_add(a: list[list[complex]], b: list[list[complex]], scale: float = 1.0) -> list[list[complex]]:
    n = len(a)
    return [[a[i][j] + scale * b[i][j] for j in range(n)] for i in range(n)]


def _hermitian_eigenvalues(mat: list[list[complex]]) -> list[float]:
    """Jacobi eigenvalues of a small Hermitian matrix via real 2N x 2N block embedding."""
    n = len(mat)
    if n == 1:
        return [float(mat[0][0].real)]
    if n == 2:
        a = mat[0][0].real
        d = mat[1][1].real
        b2 = mat[0][1].real ** 2 + mat[0][1].imag ** 2
        tr = a + d
        disc = math.sqrt(max(0.0, (a - d) * (a - d) + 4.0 * b2))
        return [0.5 * (tr - disc), 0.5 * (tr + disc)]
    # Real symmetric 2n x 2n representation [[Re A, -Im A], [Im A, Re A]] has doubled spectrum
    m = 2 * n
    s = [[0.0] * m for _ in range(m)]
    for i in range(n):
        for j in range(n):
            re = float(mat[i][j].real)
            im = float(mat[i][j].imag)
            s[i][j] = re
            s[i + n][j + n] = re
            s[i][j + n] = -im
            s[i + n][j] = im
    for _ in range(60 * m):
        p, q, best = 0, 1, 0.0
        for i in range(m):
            for j in range(i + 1, m):
                val = abs(s[i][j])
                if val > best:
                    best, p, q = val, i, j
        if best < 1e-13:
            break
        diff = s[q][q] - s[p][p]
        theta = 0.25 * math.pi if abs(diff) < 1e-15 else 0.5 * math.atan2(2.0 * s[p][q], diff)
        c, sn = math.cos(theta), math.sin(theta)
        for k in range(m):
            if k != p and k != q:
                skp, skq = s[k][p], s[k][q]
                s[k][p] = s[p][k] = c * skp - sn * skq
                s[k][q] = s[q][k] = sn * skp + c * skq
        spp, sqq, spq = s[p][p], s[q][q], s[p][q]
        s[p][p] = c * c * spp - 2.0 * sn * c * spq + sn * sn * sqq
        s[q][q] = sn * sn * spp + 2.0 * sn * c * spq + c * c * sqq
        s[p][q] = s[q][p] = 0.0
    eigs = sorted(s[i][i] for i in range(m))
    return [0.5 * (eigs[2 * i] + eigs[2 * i + 1]) for i in range(n)]


class LindbladSolver:
    """General d-level GKSL Lindblad master-equation solver."""

    def __init__(
        self,
        hamiltonian: Sequence[Sequence[complex]],
        rho0: Sequence[Sequence[complex]],
        jump_ops: Sequence[tuple[float, Sequence[Sequence[complex]]]] = (),
        *,
        hbar: float = 1.0,
    ):
        n = len(hamiltonian)
        if n < 2 or len(rho0) != n:
            raise FieldWorldError("A14a.1", "LindbladSolver requires matching d x d matrices with d >= 2")
        self.dim = n
        self.hbar = float(hbar)
        if self.hbar <= 0.0:
            raise FieldWorldError("A14a.1", "hbar must be strictly positive")
        self.h = [[complex(x) for x in row] for row in hamiltonian]
        self.rho = [[complex(x) for x in row] for row in rho0]
        tr = sum(self.rho[i][i].real for i in range(n))
        if tr <= 0.0:
            raise FieldWorldError("A14a.1", "initial density matrix must have positive trace")
        self.rho = [[self.rho[i][j] / tr for j in range(n)] for i in range(n)]
        self.jumps: list[tuple[float, list[list[complex]], list[list[complex]], list[list[complex]]]] = []
        for rate, op in jump_ops:
            g = max(0.0, float(rate))
            l_mat = [[complex(x) for x in row] for row in op]
            l_dag = _mat_dag(l_mat)
            l_dag_l = _mat_mul(l_dag, l_mat)
            self.jumps.append((g, l_mat, l_dag, l_dag_l))
        self.t = 0.0
        self.steps = 0

    def rhs(self, rho: list[list[complex]]) -> list[list[complex]]:
        """Evaluate the GKSL superoperator L[rho]."""
        n = self.dim
        hr = _mat_mul(self.h, rho)
        rh = _mat_mul(rho, self.h)
        coef = complex(0.0, -1.0 / self.hbar)
        drho = [[coef * (hr[i][j] - rh[i][j]) for j in range(n)] for i in range(n)]
        for gamma, l_mat, l_dag, l_dag_l in self.jumps:
            if gamma == 0.0:
                continue
            jump = _mat_mul(_mat_mul(l_mat, rho), l_dag)
            anti_l = _mat_mul(l_dag_l, rho)
            anti_r = _mat_mul(rho, l_dag_l)
            for i in range(n):
                for j in range(n):
                    drho[i][j] += gamma * (jump[i][j] - 0.5 * (anti_l[i][j] + anti_r[i][j]))
        return drho

    def step(self, dt: float, steps: int = 1) -> None:
        """Advance `steps` RK4 steps of size `dt`, preserving Hermiticity and unit trace."""
        if dt <= 0.0:
            raise FieldWorldError("A14a.1", f"dt must be positive, got {dt}")
        n = self.dim
        for _ in range(int(steps)):
            r = self.rho
            k1 = self.rhs(r)
            k2 = self.rhs(_mat_add(r, k1, 0.5 * dt))
            k3 = self.rhs(_mat_add(r, k2, 0.5 * dt))
            k4 = self.rhs(_mat_add(r, k3, dt))
            nxt = [
                [r[i][j] + (dt / 6.0) * (k1[i][j] + 2.0 * k2[i][j] + 2.0 * k3[i][j] + k4[i][j]) for j in range(n)]
                for i in range(n)
            ]
            # Symmetrize Hermitian part and normalize trace
            nxt = [[0.5 * (nxt[i][j] + nxt[j][i].conjugate()) for j in range(n)] for i in range(n)]
            tr = sum(nxt[i][i].real for i in range(n))
            if abs(tr - 1.0) > 1e-3:
                raise FieldWorldError("A14a.1", f"Lindblad trace drifted to {tr:.6g} (reduce dt)")
            self.rho = [[nxt[i][j] / tr for j in range(n)] for i in range(n)]
            self.t += dt
            self.steps += 1

    def trace(self) -> float:
        return float(sum(self.rho[i][i].real for i in range(self.dim)))

    def purity(self) -> float:
        """Return Tr(rho^2) in [1/d, 1]."""
        r2 = _mat_mul(self.rho, self.rho)
        return float(sum(r2[i][i].real for i in range(self.dim)))

    def entropy(self) -> float:
        """Return von Neumann entropy S(rho) = -Tr(rho ln rho) in nats."""
        eigs = _hermitian_eigenvalues(self.rho)
        total = 0.0
        for lam in eigs:
            if lam > 1e-15:
                total -= lam * math.log(lam)
        return float(max(0.0, total))

    def energy(self) -> float:
        """Return expectation value <H> = Tr(H rho)."""
        hr = _mat_mul(self.h, self.rho)
        return float(sum(hr[i][i].real for i in range(self.dim)))

    def bloch(self) -> tuple[float, float, float]:
        """Return Bloch vector (sx, sy, sz) for a 2-level system (or top-left 2x2 subspace)."""
        r = self.rho
        sx = 2.0 * r[0][1].real
        sy = 2.0 * r[1][0].imag
        sz = r[0][0].real - r[1][1].real
        return float(sx), float(sy), float(sz)

    def population(self, level: int = 0) -> float:
        return float(self.rho[level][level].real)


def qubit_lindblad(
    omega: float = 1.0,
    drive: float = 0.0,
    gamma_relax: float = 0.1,
    gamma_dephase: float = 0.05,
    *,
    theta0: float = 0.5 * math.pi,
    phi0: float = 0.0,
) -> LindbladSolver:
    """Build a driven damped qubit (T1 relaxation + T2 pure dephasing) starting at Bloch angles (theta0, phi0)."""
    h = [[0.5 * omega, 0.5 * drive], [0.5 * drive, -0.5 * omega]]
    c = math.cos(0.5 * theta0)
    s = math.sin(0.5 * theta0) * complex(math.cos(phi0), math.sin(phi0))
    rho0 = [[c * c, c * s.conjugate()], [s * c, s * s.conjugate()]]
    sigma_minus = [[0.0, 0.0], [1.0, 0.0]]
    sigma_z = [[1.0, 0.0], [0.0, -1.0]]
    jumps = []
    if gamma_relax > 0.0:
        jumps.append((gamma_relax, sigma_minus))
    if gamma_dephase > 0.0:
        jumps.append((0.5 * gamma_dephase, sigma_z))
    return LindbladSolver(h, rho0, jumps)


class LindbladTerm:
    """`WorldRunner` term adapter wrapping `LindbladSolver`."""

    kind = "equation"

    def __init__(self, name: str, solver: LindbladSolver):
        self.name = name
        self.solver = solver

    def install(self, state: WorldState) -> None:
        self._sync(state)

    def step(self, state: WorldState, dt: float) -> None:
        self.solver.step(dt, 1)
        self._sync(state)

    advance = step

    def energy(self, state: WorldState) -> float:
        _ = state
        return float(self.solver.energy())

    def _sync(self, state: WorldState) -> None:
        sx, sy, sz = self.solver.bloch()
        state.scalars[f"{self.name}.sx"] = sx
        state.scalars[f"{self.name}.sy"] = sy
        state.scalars[f"{self.name}.sz"] = sz
        state.scalars[f"{self.name}.purity"] = self.solver.purity()
        state.scalars[f"{self.name}.entropy"] = self.solver.entropy()
