"""Pure-Python unitary Crank-Nicolson Schrodinger solvers in 1D and 2D.

Evolves the time-dependent Schrodinger equation i hbar d psi/dt = H psi with
H = -(hbar^2 / 2m) laplacian + V:

- 1D (`QuantumWave1D`): exact Thomas tridiagonal complex linear solver in O(N) per step for
  Dirichlet zero walls, and Sherman-Morrison cyclic tridiagonal solver in O(N) per step for
  periodic boundary conditions.
- 2D (`QuantumWave2D`): symmetric alternating-direction implicit (ADI) Cayley Crank-Nicolson
  splitting C_x(dt/2) C_y(dt) C_x(dt/2) in O(Nx * Ny) per step, preserving unitarity to
  binary64 rounding for arbitrary potentials V(x, y).
"""

from __future__ import annotations

import array
import math
from typing import Callable, Sequence

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    UNIT_ROUNDOFF,
    Quantity,
    sqrt as q_sqrt,
)
from mathematics.core.units_dynamics import KILOGRAM
from mathematics.core.units_energy import JOULE
from physics.quantum.waves.constants import ELECTRON_MASS, HBAR

MOMENTUM = KILOGRAM * METRE_PER_SECOND
METRE_SQUARED = METRE * METRE

_BC_DIRICHLET = 0
_BC_PERIODIC = 1


def _as_float(value: float | Quantity) -> float:
    """Extract a binary64 float from a Quantity or numeric scalar."""
    if isinstance(value, Quantity):
        return float(value.value)
    return float(value)


def _py_thomas_factor(off: complex, diag: list[complex]) -> tuple[list[complex], list[complex]]:
    """Compute Thomas pivots and scaled upper band for a complex tridiagonal matrix."""
    n = len(diag)
    inv_piv = [0j] * n
    upper = [0j] * n
    piv = 1.0 / diag[0]
    inv_piv[0] = piv
    upper[0] = off * piv if n > 1 else 0j
    for j in range(1, n):
        piv = 1.0 / (diag[j] - off * upper[j - 1])
        inv_piv[j] = piv
        upper[j] = off * piv if j + 1 < n else 0j
    return inv_piv, upper


def _py_thomas_solve(
    off: complex, inv_piv: list[complex], upper: list[complex], rhs: list[complex]
) -> list[complex]:
    """Solve a tridiagonal complex linear system using hoisted Thomas factors."""
    n = len(rhs)
    g = [0j] * n
    prev = rhs[0] * inv_piv[0]
    g[0] = prev
    for j in range(1, n):
        prev = (rhs[j] - off * prev) * inv_piv[j]
        g[j] = prev
    x = [0j] * n
    nxt = g[n - 1]
    x[n - 1] = nxt
    for j in range(n - 2, -1, -1):
        nxt = g[j] - upper[j] * nxt
        x[j] = nxt
    return x


def _py_cn_line_factors(
    boundary: int, n: int, kinetic: float, tau: float, v_line: Sequence[float]
):
    """Build hoisted Crank-Nicolson factors along one line for Dirichlet or periodic BCs."""
    off_i = -tau * kinetic
    off = complex(0.0, off_i)
    orig_diag_i = [tau * (2.0 * kinetic + v) for v in v_line]
    diag = [complex(1.0, d) for d in orig_diag_i]
    if boundary == _BC_PERIODIC:
        diag[0] = complex(1.0, orig_diag_i[0] + off_i)
        diag[n - 1] = complex(1.0, orig_diag_i[n - 1] + off_i)
    inv_piv, upper = _py_thomas_factor(off, diag)
    q_vec = None
    inv_denom = 0j
    if boundary == _BC_PERIODIC:
        u_vec = [0j] * n
        u_vec[0] = 1.0 + 0j
        u_vec[n - 1] = -1.0 + 0j
        q_vec = _py_thomas_solve(off, inv_piv, upper, u_vec)
        denom = 1.0 + off * (q_vec[n - 1] - q_vec[0])
        inv_denom = 1.0 / denom
    return off, orig_diag_i, inv_piv, upper, q_vec, inv_denom


def _py_cn_line_apply(
    boundary: int,
    off: complex,
    orig_diag_i: list[float],
    inv_piv: list[complex],
    upper: list[complex],
    q_vec: list[complex] | None,
    inv_denom: complex,
    line: list[complex],
) -> list[complex]:
    """Apply one unitary Crank-Nicolson factor to a complex 1D slice."""
    n = len(line)
    rhs = [0j] * n
    for j in range(n):
        left = line[j - 1] if j > 0 else (line[n - 1] if boundary == _BC_PERIODIC else 0j)
        right = line[j + 1] if j + 1 < n else (line[0] if boundary == _BC_PERIODIC else 0j)
        rhs[j] = complex(1.0, -orig_diag_i[j]) * line[j] - off * (left + right)
    sol = _py_thomas_solve(off, inv_piv, upper, rhs)
    if boundary == _BC_PERIODIC and q_vec is not None:
        factor = (off * (sol[n - 1] - sol[0])) * inv_denom
        sol = [sol[j] - factor * q_vec[j] for j in range(n)]
    return sol


def _norm_quantity(raw_norm: float, n_points: int, steps: int) -> Quantity:
    """Return an outward-rounded Quantity bounding integral |psi|^2 dV with rounding radius."""
    scale = max(1.0, raw_norm)
    radius = (2.0 * n_points + 32.0 + 4.0 * max(0, steps)) * UNIT_ROUNDOFF * scale
    return Quantity(raw_norm, DIMENSIONLESS, radius=radius)


def _observable_radius(magnitude: float, n_points: int, steps: int) -> float:
    """Conservative binary64 rounding radius for a grid expectation value."""
    return (4.0 * n_points + 64.0 + 8.0 * max(0, steps)) * UNIT_ROUNDOFF * max(1.0, magnitude)


class QuantumWave1D:
    """1D pure-Python unitary Crank-Nicolson Schrodinger solver (Thomas / Sherman-Morrison)."""

    def __init__(
        self,
        x0: float,
        dx: float,
        psi: Sequence[complex],
        potential: Sequence[float] | None = None,
        *,
        mass: float | Quantity = ELECTRON_MASS,
        hbar: float | Quantity = HBAR,
        boundary: str = "dirichlet",
        backend: str = "python",
    ):
        n = len(psi)
        if n < 3:
            raise ValueError(f"1D quantum grid needs at least 3 points (got {n})")
        if dx <= 0.0 or not math.isfinite(dx):
            raise ValueError(f"grid spacing dx must be positive and finite (got {dx!r})")
        mass_f = _as_float(mass)
        hbar_f = _as_float(hbar)
        if mass_f <= 0.0 or hbar_f <= 0.0:
            raise ValueError("mass and hbar must be positive")
        if boundary in ("dirichlet", "fixed"):
            bcode = _BC_DIRICHLET
            bname = "dirichlet"
        elif boundary == "periodic":
            bcode = _BC_PERIODIC
            bname = "periodic"
        else:
            raise ValueError(f"unknown boundary {boundary!r}")
        if backend not in ("auto", "python"):
            raise ValueError(f"backend must be 'auto' or 'python' (got {backend!r})")

        v_list = [0.0] * n if potential is None else [float(v) for v in potential]
        if len(v_list) != n:
            raise ValueError(f"potential length {len(v_list)} differs from grid size {n}")

        self.x0 = float(x0)
        self.dx = float(dx)
        self.nx = n
        self.mass = mass_f
        self.hbar = hbar_f
        self.boundary = bname
        self._bcode = bcode
        self.t = 0.0
        self.steps = 0

        self._v = array.array("d", v_list)
        self._re = array.array("d", (complex(z).real for z in psi))
        self._im = array.array("d", (complex(z).imag for z in psi))
        self.backend = "python"

    def grid_x(self) -> list[float]:
        """Return x coordinates of all grid points."""
        return [self.x0 + j * self.dx for j in range(self.nx)]

    @property
    def psi(self) -> list[complex]:
        """Current wave function amplitudes as a list of complex values."""
        return [complex(r, i) for r, i in zip(self._re, self._im)]

    @property
    def potential(self) -> list[float]:
        """Potential energy values V(x_j) at every grid point."""
        return list(self._v)

    def step(self, dt: float, steps: int = 1) -> None:
        """Advance psi by `steps` unitary Crank-Nicolson steps of duration `dt`."""
        if steps < 0:
            raise ValueError(f"steps must be nonnegative (got {steps!r})")
        dt = float(dt)
        if not math.isfinite(dt):
            raise ValueError(f"dt must be finite (got {dt!r})")
        if steps == 0 or dt == 0.0:
            return

        kinetic = (self.hbar * self.hbar) / (2.0 * self.mass * self.dx * self.dx)
        tau = dt / (2.0 * self.hbar)
        factors = _py_cn_line_factors(self._bcode, self.nx, kinetic, tau, self._v)
        line = [complex(r, i) for r, i in zip(self._re, self._im)]
        for _ in range(steps):
            line = _py_cn_line_apply(self._bcode, *factors, line)
        for j, z in enumerate(line):
            self._re[j] = z.real
            self._im[j] = z.imag

        self.t += steps * dt
        self.steps += steps

    def probability_density(self) -> list[float]:
        """Return |psi(x_j)|^2 at every grid point."""
        return [r * r + i * i for r, i in zip(self._re, self._im)]

    def _raw_norm(self) -> float:
        return math.fsum(r * r + i * i for r, i in zip(self._re, self._im)) * self.dx

    def norm(self) -> Quantity:
        """Return outward-rounded Quantity bounding integral |psi(x)|^2 dx."""
        return _norm_quantity(self._raw_norm(), self.nx, self.steps)

    def expectation_x(self) -> Quantity:
        """Return <x> = integral x |psi|^2 dx / norm as a Quantity in metres."""
        norm_val = self._raw_norm()
        num = math.fsum(
            (self.x0 + j * self.dx) * (self._re[j] * self._re[j] + self._im[j] * self._im[j])
            for j in range(self.nx)
        ) * self.dx
        val = num / norm_val
        scale = max(abs(val), abs(self.x0), abs(self.x0 + self.nx * self.dx))
        return Quantity(val, METRE, radius=_observable_radius(scale, self.nx, self.steps))

    def variance_x(self) -> Quantity:
        """Return Var(x) = <(x - <x>)^2> as a Quantity in square metres."""
        norm_val = self._raw_norm()
        mean_x = self.expectation_x().value
        var_num = math.fsum(
            ((self.x0 + j * self.dx - mean_x) ** 2)
            * (self._re[j] * self._re[j] + self._im[j] * self._im[j])
            for j in range(self.nx)
        ) * self.dx
        val = max(0.0, var_num / norm_val)
        return Quantity(val, METRE_SQUARED, radius=_observable_radius(val, self.nx, self.steps))

    def spread_x(self) -> Quantity:
        """Return position standard deviation sqrt(Var(x)) as a Quantity in metres."""
        return q_sqrt(self.variance_x())

    def expectation_p(self) -> Quantity:
        """Return <p> = Re integral psi* (-i hbar d/dx) psi dx / norm as a Quantity."""
        norm_val = self._raw_norm()
        n = self.nx
        re, im = self._re, self._im
        terms = []
        for j in range(n):
            if j > 0:
                lr, li = re[j - 1], im[j - 1]
            elif self._bcode == _BC_PERIODIC:
                lr, li = re[n - 1], im[n - 1]
            else:
                lr, li = 0.0, 0.0
            if j + 1 < n:
                rr, ri = re[j + 1], im[j + 1]
            elif self._bcode == _BC_PERIODIC:
                rr, ri = re[0], im[0]
            else:
                rr, ri = 0.0, 0.0
            dr = rr - lr
            di = ri - li
            # Re( (re - i im) * (-i hbar) * (dr + i di) ) = hbar * (re * di - im * dr)
            terms.append(re[j] * di - im[j] * dr)
        val = (self.hbar * 0.5 * math.fsum(terms)) / norm_val
        scale = max(abs(val), self.hbar / self.dx)
        return Quantity(val, MOMENTUM, radius=_observable_radius(scale, self.nx, self.steps))

    def expectation_energy(self) -> Quantity:
        """Return discrete Hamiltonian expectation <H> = <T> + <V> as a Quantity in joules."""
        norm_val = self._raw_norm()
        n = self.nx
        re, im = self._re, self._im
        diff_sq = []
        if self._bcode == _BC_DIRICHLET:
            diff_sq.append(re[0] * re[0] + im[0] * im[0])
            for j in range(n - 1):
                dr = re[j + 1] - re[j]
                di = im[j + 1] - im[j]
                diff_sq.append(dr * dr + di * di)
            diff_sq.append(re[n - 1] * re[n - 1] + im[n - 1] * im[n - 1])
        else:
            for j in range(n):
                jn = (j + 1) % n
                dr = re[jn] - re[j]
                di = im[jn] - im[j]
                diff_sq.append(dr * dr + di * di)
        kinetic = (self.hbar * self.hbar / (2.0 * self.mass * self.dx)) * math.fsum(diff_sq)
        pot = self.dx * math.fsum(
            self._v[j] * (re[j] * re[j] + im[j] * im[j]) for j in range(n)
        )
        val = (kinetic + pot) / norm_val
        scale = max(abs(val), abs(kinetic / norm_val), abs(pot / norm_val))
        return Quantity(val, JOULE, radius=_observable_radius(scale, self.nx, self.steps))


class QuantumWave2D:
    """2D pure-Python unitary Peaceman-Rachford ADI Crank-Nicolson Schrodinger solver."""

    def __init__(
        self,
        x0: float,
        y0: float,
        dx: float,
        dy: float,
        nx: int,
        ny: int,
        psi: Sequence[complex],
        potential: Sequence[float] | None = None,
        *,
        mass: float | Quantity = ELECTRON_MASS,
        hbar: float | Quantity = HBAR,
        boundary: str = "dirichlet",
        backend: str = "python",
    ):
        if nx < 3 or ny < 3:
            raise ValueError(f"2D quantum grid needs at least 3 points per axis (got {nx} x {ny})")
        if dx <= 0.0 or dy <= 0.0 or not (math.isfinite(dx) and math.isfinite(dy)):
            raise ValueError(f"grid spacings dx, dy must be positive and finite (got {dx!r}, {dy!r})")
        n_tot = nx * ny
        if len(psi) != n_tot:
            raise ValueError(f"psi length {len(psi)} differs from nx * ny = {n_tot}")
        mass_f = _as_float(mass)
        hbar_f = _as_float(hbar)
        if mass_f <= 0.0 or hbar_f <= 0.0:
            raise ValueError("mass and hbar must be positive")
        if boundary in ("dirichlet", "fixed"):
            bcode = _BC_DIRICHLET
            bname = "dirichlet"
        elif boundary == "periodic":
            bcode = _BC_PERIODIC
            bname = "periodic"
        else:
            raise ValueError(f"unknown boundary {boundary!r}")
        if backend not in ("auto", "python"):
            raise ValueError(f"backend must be 'auto' or 'python' (got {backend!r})")

        v_list = [0.0] * n_tot if potential is None else [float(v) for v in potential]
        if len(v_list) != n_tot:
            raise ValueError(f"potential length {len(v_list)} differs from nx * ny = {n_tot}")

        self.x0 = float(x0)
        self.y0 = float(y0)
        self.dx = float(dx)
        self.dy = float(dy)
        self.nx = int(nx)
        self.ny = int(ny)
        self.mass = mass_f
        self.hbar = hbar_f
        self.boundary = bname
        self._bcode = bcode
        self.t = 0.0
        self.steps = 0

        self._v = array.array("d", v_list)
        self._re = array.array("d", (complex(z).real for z in psi))
        self._im = array.array("d", (complex(z).imag for z in psi))
        self.backend = "python"

    def grid_x(self) -> list[float]:
        """Return x coordinates along the first axis."""
        return [self.x0 + i * self.dx for i in range(self.nx)]

    def grid_y(self) -> list[float]:
        """Return y coordinates along the second axis."""
        return [self.y0 + j * self.dy for j in range(self.ny)]

    @property
    def psi(self) -> list[complex]:
        """Current 2D wave function amplitudes in row-major order."""
        return [complex(r, i) for r, i in zip(self._re, self._im)]

    @property
    def potential(self) -> list[float]:
        """Potential energy values V(x_i, y_j) in row-major order."""
        return list(self._v)

    def step(self, dt: float, steps: int = 1) -> None:
        """Advance psi by `steps` symmetric unitary ADI Crank-Nicolson steps of duration `dt`."""
        if steps < 0:
            raise ValueError(f"steps must be nonnegative (got {steps!r})")
        dt = float(dt)
        if not math.isfinite(dt):
            raise ValueError(f"dt must be finite (got {dt!r})")
        if steps == 0 or dt == 0.0:
            return

        nx, ny = self.nx, self.ny
        kx = (self.hbar * self.hbar) / (2.0 * self.mass * self.dx * self.dx)
        ky = (self.hbar * self.hbar) / (2.0 * self.mass * self.dy * self.dy)
        tau_x = (0.5 * dt) / (2.0 * self.hbar)
        tau_y = dt / (2.0 * self.hbar)
        x_factors = [
            _py_cn_line_factors(
                self._bcode, nx, kx, tau_x, [0.5 * self._v[j * nx + i] for i in range(nx)]
            )
            for j in range(ny)
        ]
        y_factors = [
            _py_cn_line_factors(
                self._bcode, ny, ky, tau_y, [0.5 * self._v[j * nx + i] for j in range(ny)]
            )
            for i in range(nx)
        ]
        grid = [complex(r, i) for r, i in zip(self._re, self._im)]
        for _ in range(steps):
            for j in range(ny):
                base = j * nx
                row = _py_cn_line_apply(self._bcode, *x_factors[j], grid[base : base + nx])
                grid[base : base + nx] = row
            for i in range(nx):
                col = [grid[j * nx + i] for j in range(ny)]
                col = _py_cn_line_apply(self._bcode, *y_factors[i], col)
                for j in range(ny):
                    grid[j * nx + i] = col[j]
            for j in range(ny):
                base = j * nx
                row = _py_cn_line_apply(self._bcode, *x_factors[j], grid[base : base + nx])
                grid[base : base + nx] = row
        for k, z in enumerate(grid):
            self._re[k] = z.real
            self._im[k] = z.imag

        self.t += steps * dt
        self.steps += steps

    def probability_density(self) -> list[float]:
        """Return |psi(x_i, y_j)|^2 in row-major order."""
        return [r * r + i * i for r, i in zip(self._re, self._im)]

    def _raw_norm(self) -> float:
        return math.fsum(r * r + i * i for r, i in zip(self._re, self._im)) * self.dx * self.dy

    def norm(self) -> Quantity:
        """Return outward-rounded Quantity bounding integral |psi(x, y)|^2 dx dy."""
        return _norm_quantity(self._raw_norm(), self.nx * self.ny, self.steps)

    def expectation_x(self) -> Quantity:
        """Return <x> as a Quantity in metres."""
        norm_val = self._raw_norm()
        nx, ny = self.nx, self.ny
        dA = self.dx * self.dy
        num = math.fsum(
            (self.x0 + i * self.dx)
            * (self._re[j * nx + i] ** 2 + self._im[j * nx + i] ** 2)
            for j in range(ny)
            for i in range(nx)
        ) * dA
        val = num / norm_val
        scale = max(abs(val), abs(self.x0), abs(self.x0 + nx * self.dx))
        return Quantity(val, METRE, radius=_observable_radius(scale, nx * ny, self.steps))

    def expectation_y(self) -> Quantity:
        """Return <y> as a Quantity in metres."""
        norm_val = self._raw_norm()
        nx, ny = self.nx, self.ny
        dA = self.dx * self.dy
        num = math.fsum(
            (self.y0 + j * self.dy)
            * (self._re[j * nx + i] ** 2 + self._im[j * nx + i] ** 2)
            for j in range(ny)
            for i in range(nx)
        ) * dA
        val = num / norm_val
        scale = max(abs(val), abs(self.y0), abs(self.y0 + ny * self.dy))
        return Quantity(val, METRE, radius=_observable_radius(scale, nx * ny, self.steps))

    def variance_x(self) -> Quantity:
        """Return Var(x) = <(x - <x>)^2> as a Quantity in square metres."""
        norm_val = self._raw_norm()
        nx, ny = self.nx, self.ny
        mean_x = self.expectation_x().value
        dA = self.dx * self.dy
        var_num = math.fsum(
            ((self.x0 + i * self.dx - mean_x) ** 2)
            * (self._re[j * nx + i] ** 2 + self._im[j * nx + i] ** 2)
            for j in range(ny)
            for i in range(nx)
        ) * dA
        val = max(0.0, var_num / norm_val)
        return Quantity(val, METRE_SQUARED, radius=_observable_radius(val, nx * ny, self.steps))

    def variance_y(self) -> Quantity:
        """Return Var(y) = <(y - <y>)^2> as a Quantity in square metres."""
        norm_val = self._raw_norm()
        nx, ny = self.nx, self.ny
        mean_y = self.expectation_y().value
        dA = self.dx * self.dy
        var_num = math.fsum(
            ((self.y0 + j * self.dy - mean_y) ** 2)
            * (self._re[j * nx + i] ** 2 + self._im[j * nx + i] ** 2)
            for j in range(ny)
            for i in range(nx)
        ) * dA
        val = max(0.0, var_num / norm_val)
        return Quantity(val, METRE_SQUARED, radius=_observable_radius(val, nx * ny, self.steps))

    def spread_x(self) -> Quantity:
        """Return x standard deviation sqrt(Var(x)) as a Quantity in metres."""
        return q_sqrt(self.variance_x())

    def spread_y(self) -> Quantity:
        """Return y standard deviation sqrt(Var(y)) as a Quantity in metres."""
        return q_sqrt(self.variance_y())

    def expectation_px(self) -> Quantity:
        """Return <p_x> as a Quantity in kg m/s."""
        norm_val = self._raw_norm()
        nx, ny = self.nx, self.ny
        re, im = self._re, self._im
        terms = []
        for j in range(ny):
            row = j * nx
            for i in range(nx):
                if i > 0:
                    lr, li = re[row + i - 1], im[row + i - 1]
                elif self._bcode == _BC_PERIODIC:
                    lr, li = re[row + nx - 1], im[row + nx - 1]
                else:
                    lr, li = 0.0, 0.0
                if i + 1 < nx:
                    rr, ri = re[row + i + 1], im[row + i + 1]
                elif self._bcode == _BC_PERIODIC:
                    rr, ri = re[row], im[row]
                else:
                    rr, ri = 0.0, 0.0
                terms.append(re[row + i] * (ri - li) - im[row + i] * (rr - lr))
        val = (self.hbar * 0.5 * self.dy * math.fsum(terms)) / norm_val
        scale = max(abs(val), self.hbar / self.dx)
        return Quantity(val, MOMENTUM, radius=_observable_radius(scale, nx * ny, self.steps))

    def expectation_py(self) -> Quantity:
        """Return <p_y> as a Quantity in kg m/s."""
        norm_val = self._raw_norm()
        nx, ny = self.nx, self.ny
        re, im = self._re, self._im
        terms = []
        for j in range(ny):
            row = j * nx
            for i in range(nx):
                if j > 0:
                    dr_p, di_p = re[(j - 1) * nx + i], im[(j - 1) * nx + i]
                elif self._bcode == _BC_PERIODIC:
                    dr_p, di_p = re[(ny - 1) * nx + i], im[(ny - 1) * nx + i]
                else:
                    dr_p, di_p = 0.0, 0.0
                if j + 1 < ny:
                    ur, ui = re[(j + 1) * nx + i], im[(j + 1) * nx + i]
                elif self._bcode == _BC_PERIODIC:
                    ur, ui = re[i], im[i]
                else:
                    ur, ui = 0.0, 0.0
                terms.append(re[row + i] * (ui - di_p) - im[row + i] * (ur - dr_p))
        val = (self.hbar * 0.5 * self.dx * math.fsum(terms)) / norm_val
        scale = max(abs(val), self.hbar / self.dy)
        return Quantity(val, MOMENTUM, radius=_observable_radius(scale, nx * ny, self.steps))

    def expectation_p(self) -> Quantity:
        """Return <p_x> as a Quantity in kg m/s."""
        return self.expectation_px()

    def expectation_energy(self) -> Quantity:
        """Return discrete 2D Hamiltonian expectation <H> = <T_x> + <T_y> + <V> in joules."""
        norm_val = self._raw_norm()
        nx, ny = self.nx, self.ny
        re, im = self._re, self._im
        x_terms = []
        for j in range(ny):
            row = j * nx
            if self._bcode == _BC_DIRICHLET:
                x_terms.append(re[row] ** 2 + im[row] ** 2)
                for i in range(nx - 1):
                    dr = re[row + i + 1] - re[row + i]
                    di = im[row + i + 1] - im[row + i]
                    x_terms.append(dr * dr + di * di)
                x_terms.append(re[row + nx - 1] ** 2 + im[row + nx - 1] ** 2)
            else:
                for i in range(nx):
                    ip = (i + 1) % nx
                    dr = re[row + ip] - re[row + i]
                    di = im[row + ip] - im[row + i]
                    x_terms.append(dr * dr + di * di)
        y_terms = []
        for i in range(nx):
            if self._bcode == _BC_DIRICHLET:
                y_terms.append(re[i] ** 2 + im[i] ** 2)
                for j in range(ny - 1):
                    dr = re[(j + 1) * nx + i] - re[j * nx + i]
                    di = im[(j + 1) * nx + i] - im[j * nx + i]
                    y_terms.append(dr * dr + di * di)
                y_terms.append(re[(ny - 1) * nx + i] ** 2 + im[(ny - 1) * nx + i] ** 2)
            else:
                for j in range(ny):
                    jp = (j + 1) % ny
                    dr = re[jp * nx + i] - re[j * nx + i]
                    di = im[jp * nx + i] - im[j * nx + i]
                    y_terms.append(dr * dr + di * di)
        pref = self.hbar * self.hbar / (2.0 * self.mass)
        tx = pref * (self.dy / self.dx) * math.fsum(x_terms)
        ty = pref * (self.dx / self.dy) * math.fsum(y_terms)
        pot = (self.dx * self.dy) * math.fsum(
            self._v[k] * (re[k] * re[k] + im[k] * im[k]) for k in range(nx * ny)
        )
        val = (tx + ty + pot) / norm_val
        scale = max(abs(val), abs((tx + ty) / norm_val), abs(pot / norm_val))
        return Quantity(val, JOULE, radius=_observable_radius(scale, nx * ny, self.steps))


def gaussian_packet_1d(
    nx: int,
    x_min: float,
    x_max: float,
    *,
    x0: float = 0.0,
    sigma0: float = 1.0,
    p0: float = 0.0,
    potential: Callable[[float], float] | Sequence[float] | None = None,
    mass: float | Quantity = ELECTRON_MASS,
    hbar: float | Quantity = HBAR,
    boundary: str = "dirichlet",
    backend: str = "python",
) -> QuantumWave1D:
    """Build a unit-norm 1D Gaussian wavepacket with initial center x0, width sigma0, and momentum p0."""
    if nx < 3 or x_max <= x_min or sigma0 <= 0.0:
        raise ValueError("nx >= 3, x_max > x_min, and sigma0 > 0 are required")
    hbar_f = _as_float(hbar)
    if boundary == "periodic":
        dx = (x_max - x_min) / nx
        xs = [x_min + j * dx for j in range(nx)]
    else:
        dx = (x_max - x_min) / (nx + 1)
        xs = [x_min + (j + 1) * dx for j in range(nx)]

    inv_4s2 = 1.0 / (4.0 * sigma0 * sigma0)
    raw = []
    for x in xs:
        env = math.exp(-((x - x0) ** 2) * inv_4s2)
        phase = p0 * (x - x0) / hbar_f
        raw.append(complex(env * math.cos(phase), env * math.sin(phase)))
    raw_norm = math.fsum(z.real * z.real + z.imag * z.imag for z in raw) * dx
    scale = 1.0 / math.sqrt(raw_norm)
    psi = [z * scale for z in raw]

    if potential is None:
        v_arr = [0.0] * nx
    elif callable(potential):
        v_arr = [float(potential(x)) for x in xs]
    else:
        v_arr = [float(v) for v in potential]

    return QuantumWave1D(
        xs[0], dx, psi, v_arr, mass=mass, hbar=hbar, boundary=boundary, backend=backend
    )


def gaussian_packet_2d(
    nx: int,
    ny: int,
    x_min: float,
    x_max: float,
    y_min: float,
    y_max: float,
    *,
    x0: float = 0.0,
    y0: float = 0.0,
    sigma_x: float = 1.0,
    sigma_y: float | None = None,
    px0: float = 0.0,
    py0: float = 0.0,
    potential: Callable[[float, float], float] | Sequence[float] | None = None,
    mass: float | Quantity = ELECTRON_MASS,
    hbar: float | Quantity = HBAR,
    boundary: str = "dirichlet",
    backend: str = "python",
) -> QuantumWave2D:
    """Build a unit-norm 2D Gaussian wavepacket on [x_min, x_max] x [y_min, y_max]."""
    sy = sigma_x if sigma_y is None else sigma_y
    if nx < 3 or ny < 3 or x_max <= x_min or y_max <= y_min or sigma_x <= 0.0 or sy <= 0.0:
        raise ValueError("grid sizes >= 3, positive spans, and positive widths are required")
    hbar_f = _as_float(hbar)
    if boundary == "periodic":
        dx = (x_max - x_min) / nx
        dy = (y_max - y_min) / ny
        xs = [x_min + i * dx for i in range(nx)]
        ys = [y_min + j * dy for j in range(ny)]
    else:
        dx = (x_max - x_min) / (nx + 1)
        dy = (y_max - y_min) / (ny + 1)
        xs = [x_min + (i + 1) * dx for i in range(nx)]
        ys = [y_min + (j + 1) * dy for j in range(ny)]

    inv_4sx2 = 1.0 / (4.0 * sigma_x * sigma_x)
    inv_4sy2 = 1.0 / (4.0 * sy * sy)
    raw = []
    for y in ys:
        ey = math.exp(-((y - y0) ** 2) * inv_4sy2)
        for x in xs:
            env = ey * math.exp(-((x - x0) ** 2) * inv_4sx2)
            phase = (px0 * (x - x0) + py0 * (y - y0)) / hbar_f
            raw.append(complex(env * math.cos(phase), env * math.sin(phase)))
    raw_norm = math.fsum(z.real * z.real + z.imag * z.imag for z in raw) * dx * dy
    scale = 1.0 / math.sqrt(raw_norm)
    psi = [z * scale for z in raw]

    if potential is None:
        v_arr = [0.0] * (nx * ny)
    elif callable(potential):
        v_arr = [float(potential(x, y)) for y in ys for x in xs]
    else:
        v_arr = [float(v) for v in potential]

    return QuantumWave2D(
        xs[0], ys[0], dx, dy, nx, ny, psi, v_arr, mass=mass, hbar=hbar, boundary=boundary, backend=backend
    )


class GrossPitaevskii1D:
    """1D pure-Python split-step Crank-Nicolson Gross-Pitaevskii (nonlinear Schrodinger) solver.

    Evolves i hbar d psi / dt = (-(hbar^2 / 2m) d^2/dx^2 + V(x) + g |psi|^2) psi via symmetric
    Strang splitting: half nonlinear phase rotation -> full unitary Crank-Nicolson step -> half
    nonlinear phase rotation, preserving exact L^2 norm to binary64 precision.
    """

    def __init__(
        self,
        x0: float,
        dx: float,
        psi: Sequence[complex],
        potential: Sequence[float] | None = None,
        *,
        g: float = 1.0,
        mass: float | Quantity = 1.0,
        hbar: float | Quantity = 1.0,
        boundary: str = "periodic",
    ):
        self.g = float(g)
        self.hbar = _as_float(hbar)
        self.mass = _as_float(mass)
        self._linear = QuantumWave1D(
            x0, dx, psi, potential, mass=self.mass, hbar=self.hbar, boundary=boundary
        )
        self.dx = self._linear.dx
        self.n = len(psi)
        self.t = 0.0
        self.steps = 0

    def _nonlinear_half(self, dt: float) -> None:
        if self.g == 0.0:
            return
        coef = -0.5 * dt * self.g / self.hbar
        re, im = self._linear._re, self._linear._im
        for i in range(self.n):
            r, m = re[i], im[i]
            ang = coef * (r * r + m * m)
            c, s = math.cos(ang), math.sin(ang)
            re[i] = r * c - m * s
            im[i] = r * s + m * c

    def step(self, dt: float, steps: int = 1) -> None:
        for _ in range(int(steps)):
            self._nonlinear_half(dt)
            self._linear.step(dt, 1)
            self._nonlinear_half(dt)
            self.t += dt
            self.steps += 1

    def norm(self) -> Quantity:
        return self._linear.norm()

    def expectation_x(self) -> Quantity:
        return self._linear.expectation_x()

    def energy(self) -> float:
        e_lin = float(self._linear.expectation_energy().value)
        re, im = self._linear._re, self._linear._im
        e_int = 0.5 * self.g * self.dx * math.fsum((re[i] * re[i] + im[i] * im[i]) ** 2 for i in range(self.n))
        return e_lin + e_int

    def density(self) -> list[float]:
        return [self._linear._re[i] ** 2 + self._linear._im[i] ** 2 for i in range(self.n)]


class GrossPitaevskii2D:
    """2D pure-Python split-step ADI Crank-Nicolson Gross-Pitaevskii BEC solver."""

    def __init__(
        self,
        x0: float,
        y0: float,
        dx: float,
        dy: float,
        nx: int,
        ny: int,
        psi: Sequence[complex],
        potential: Sequence[float] | None = None,
        *,
        g: float = 1.0,
        mass: float | Quantity = 1.0,
        hbar: float | Quantity = 1.0,
        boundary: str = "periodic",
    ):
        self.g = float(g)
        self.hbar = _as_float(hbar)
        self.mass = _as_float(mass)
        self._linear = QuantumWave2D(
            x0, y0, dx, dy, nx, ny, psi, potential, mass=self.mass, hbar=self.hbar, boundary=boundary
        )
        self.nx, self.ny = nx, ny
        self.dx, self.dy = dx, dy
        self.t = 0.0
        self.steps = 0

    def _nonlinear_half(self, dt: float) -> None:
        if self.g == 0.0:
            return
        coef = -0.5 * dt * self.g / self.hbar
        re, im = self._linear._re, self._linear._im
        for k in range(self.nx * self.ny):
            r, m = re[k], im[k]
            ang = coef * (r * r + m * m)
            c, s = math.cos(ang), math.sin(ang)
            re[k] = r * c - m * s
            im[k] = r * s + m * c

    def step(self, dt: float, steps: int = 1) -> None:
        for _ in range(int(steps)):
            self._nonlinear_half(dt)
            self._linear.step(dt, 1)
            self._nonlinear_half(dt)
            self.t += dt
            self.steps += 1

    def norm(self) -> Quantity:
        return self._linear.norm()

    def energy(self) -> float:
        e_lin = float(self._linear.expectation_energy().value)
        re, im = self._linear._re, self._linear._im
        e_int = 0.5 * self.g * self.dx * self.dy * math.fsum(
            (re[k] * re[k] + im[k] * im[k]) ** 2 for k in range(self.nx * self.ny)
        )
        return e_lin + e_int

    def density(self) -> list[float]:
        return [self._linear._re[k] ** 2 + self._linear._im[k] ** 2 for k in range(self.nx * self.ny)]


class QuantumWave3D:
    """3D pure-Python symmetric ADI Crank-Nicolson Schrodinger solver (unitary to binary64)."""

    def __init__(
        self,
        nx: int,
        ny: int,
        nz: int,
        dx: float,
        dy: float,
        dz: float,
        psi: Sequence[complex],
        potential: Sequence[float] | None = None,
        *,
        mass: float | Quantity = 1.0,
        hbar: float | Quantity = 1.0,
        boundary: str = "dirichlet",
    ):
        n = nx * ny * nz
        if nx < 3 or ny < 3 or nz < 3 or len(psi) != n:
            raise ValueError("QuantumWave3D requires nx, ny, nz >= 3 and len(psi) == nx*ny*nz")
        self.nx, self.ny, self.nz = int(nx), int(ny), int(nz)
        self.dx, self.dy, self.dz = float(dx), float(dy), float(dz)
        self.mass = _as_float(mass)
        self.hbar = _as_float(hbar)
        self._bcode = _BC_PERIODIC if boundary == "periodic" else _BC_DIRICHLET
        self._re = array.array("d", (complex(z).real for z in psi))
        self._im = array.array("d", (complex(z).imag for z in psi))
        self._v = array.array("d", [0.0] * n if potential is None else (float(v) for v in potential))
        self.t = 0.0
        self.steps = 0

    def _idx(self, i: int, j: int, k: int) -> int:
        return (k * self.ny + j) * self.nx + i

    def norm(self) -> Quantity:
        raw = math.fsum(self._re[m] ** 2 + self._im[m] ** 2 for m in range(self.nx * self.ny * self.nz)) * self.dx * self.dy * self.dz
        return _norm_quantity(raw, self.nx * self.ny * self.nz, self.steps)

    def midplane_density(self) -> list[float]:
        kz = self.nz // 2
        off = kz * self.ny * self.nx
        return [self._re[off + m] ** 2 + self._im[off + m] ** 2 for m in range(self.ny * self.nx)]

    def step(self, dt: float, steps: int = 1) -> None:
        nx, ny, nz = self.nx, self.ny, self.nz
        kx = self.hbar * self.hbar / (2.0 * self.mass * self.dx * self.dx)
        ky = self.hbar * self.hbar / (2.0 * self.mass * self.dy * self.dy)
        kz = self.hbar * self.hbar / (2.0 * self.mass * self.dz * self.dz)
        tau_half = dt / (4.0 * self.hbar)
        tau_full = dt / (2.0 * self.hbar)
        zero_x = [0.0] * nx
        zero_y = [0.0] * ny
        zero_z = [0.0] * nz
        fx = _py_cn_line_factors(self._bcode, nx, kx, tau_half, zero_x)
        fy = _py_cn_line_factors(self._bcode, ny, ky, tau_half, zero_y)
        fz = _py_cn_line_factors(self._bcode, nz, kz, tau_full, zero_z)
        re, im, v_arr = self._re, self._im, self._v
        for _ in range(int(steps)):
            # Half potential phase
            c_pot = -0.5 * dt / self.hbar
            for idx in range(nx * ny * nz):
                ang = c_pot * v_arr[idx]
                c, s = math.cos(ang), math.sin(ang)
                r, m = re[idx], im[idx]
                re[idx], im[idx] = r * c - m * s, r * s + m * c
            # X half sweep
            for k in range(nz):
                for j in range(ny):
                    off = (k * ny + j) * nx
                    line = [complex(re[off + i], im[off + i]) for i in range(nx)]
                    sol = _py_cn_line_apply(self._bcode, *fx, line)
                    for i, z in enumerate(sol):
                        re[off + i], im[off + i] = z.real, z.imag
            # Y half sweep
            for k in range(nz):
                koff = k * ny * nx
                for i in range(nx):
                    line = [complex(re[koff + j * nx + i], im[koff + j * nx + i]) for j in range(ny)]
                    sol = _py_cn_line_apply(self._bcode, *fy, line)
                    for j, z in enumerate(sol):
                        re[koff + j * nx + i], im[koff + j * nx + i] = z.real, z.imag
            # Z full sweep
            plane = nx * ny
            for j in range(ny):
                for i in range(nx):
                    ij = j * nx + i
                    line = [complex(re[k * plane + ij], im[k * plane + ij]) for k in range(nz)]
                    sol = _py_cn_line_apply(self._bcode, *fz, line)
                    for k, z in enumerate(sol):
                        re[k * plane + ij], im[k * plane + ij] = z.real, z.imag
            # Y half sweep
            for k in range(nz):
                koff = k * ny * nx
                for i in range(nx):
                    line = [complex(re[koff + j * nx + i], im[koff + j * nx + i]) for j in range(ny)]
                    sol = _py_cn_line_apply(self._bcode, *fy, line)
                    for j, z in enumerate(sol):
                        re[koff + j * nx + i], im[koff + j * nx + i] = z.real, z.imag
            # X half sweep
            for k in range(nz):
                for j in range(ny):
                    off = (k * ny + j) * nx
                    line = [complex(re[off + i], im[off + i]) for i in range(nx)]
                    sol = _py_cn_line_apply(self._bcode, *fx, line)
                    for i, z in enumerate(sol):
                        re[off + i], im[off + i] = z.real, z.imag
            # Half potential phase
            for idx in range(nx * ny * nz):
                ang = c_pot * v_arr[idx]
                c, s = math.cos(ang), math.sin(ang)
                r, m = re[idx], im[idx]
                re[idx], im[idx] = r * c - m * s, r * s + m * c
            self.t += dt
            self.steps += 1
