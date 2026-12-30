"""Pure-Python 2D incompressible Navier-Stokes Chorin projection solver.

Evolves the incompressible Navier-Stokes equations on a uniform Cartesian MAC staggered grid
over [0, Lx] x [0, Ly] with kinematic viscosity nu > 0 and density rho > 0:

    du/dt + (u . grad) u = -(1 / rho) grad p + nu laplacian(u) + f
    div(u) = 0

Supports periodic and no-slip wall / lid-driven cavity boundary modes. Time advancement uses
two-stage Heun (SSP-RK2) with exact discrete Hodge pressure projection at each stage via a
pure-Python Jacobi-preconditioned Conjugate Gradient Poisson solver.
"""

from __future__ import annotations

import array
import math
from operator import mul
from typing import Callable

from simulation.solvers.field_grid import FieldWorldError

_BOUNDARY_PERIODIC = 0
_BOUNDARY_WALLS = 1


def _py_apply_neg_laplacian(
    boundary: int, nx: int, ny: int, inv_dx2: float, inv_dy2: float, x: list[float]
) -> list[float]:
    """Apply the symmetric positive semi-definite -Laplacian operator on cell centers."""
    out = [0.0] * (nx * ny)
    diag_both = 2.0 * (inv_dx2 + inv_dy2)
    nx_m1 = nx - 1
    ny_m1 = ny - 1
    if boundary == _BOUNDARY_PERIODIC:
        for j in range(ny):
            row = j * nx
            row_m = (ny_m1 if j == 0 else j - 1) * nx
            row_p = (0 if j == ny_m1 else j + 1) * nx
            # Left edge i = 0
            out[row] = (
                diag_both * x[row]
                - (x[row + nx_m1] + x[row + 1]) * inv_dx2
                - (x[row_m] + x[row_p]) * inv_dy2
            )
            # Interior i = 1 .. nx - 2 (zero branches)
            for i in range(1, nx_m1):
                k = row + i
                out[k] = (
                    diag_both * x[k]
                    - (x[k - 1] + x[k + 1]) * inv_dx2
                    - (x[row_m + i] + x[row_p + i]) * inv_dy2
                )
            # Right edge i = nx - 1
            k = row + nx_m1
            out[k] = (
                diag_both * x[k]
                - (x[k - 1] + x[row]) * inv_dx2
                - (x[row_m + nx_m1] + x[row_p + nx_m1]) * inv_dy2
            )
    else:
        for j in range(ny):
            row = j * nx
            has_jm = j > 0
            has_jp = j < ny_m1
            if has_jm and has_jp:
                row_m = row - nx
                row_p = row + nx
                out[row] = (x[row] - x[row + 1]) * inv_dx2 + (2.0 * x[row] - x[row_m] - x[row_p]) * inv_dy2
                for i in range(1, nx_m1):
                    k = row + i
                    out[k] = (
                        diag_both * x[k]
                        - (x[k - 1] + x[k + 1]) * inv_dx2
                        - (x[row_m + i] + x[row_p + i]) * inv_dy2
                    )
                k = row + nx_m1
                out[k] = (x[k] - x[k - 1]) * inv_dx2 + (2.0 * x[k] - x[row_m + nx_m1] - x[row_p + nx_m1]) * inv_dy2
            else:
                for i in range(nx):
                    k = row + i
                    c = x[k]
                    acc = 0.0
                    if i > 0:
                        acc += (c - x[k - 1]) * inv_dx2
                    if i < nx_m1:
                        acc += (c - x[k + 1]) * inv_dx2
                    if has_jm:
                        acc += (c - x[k - nx]) * inv_dy2
                    if has_jp:
                        acc += (c - x[k + nx]) * inv_dy2
                    out[k] = acc
    return out


def _py_cg_poisson(
    boundary: int,
    nx: int,
    ny: int,
    dx: float,
    dy: float,
    scale_div: float,
    tol: float,
    max_iter: int,
    rhs: list[float],
) -> list[float]:
    """Pure-Python Jacobi-preconditioned Conjugate Gradient Poisson solver."""
    n = nx * ny
    inv_n = 1.0 / n
    inv_dx2 = 1.0 / (dx * dx)
    inv_dy2 = 1.0 / (dy * dy)

    mean_b = sum(rhs) * inv_n
    b = [val - mean_b for val in rhs]
    b_inf = max(map(abs, b), default=0.0)
    p = [0.0] * n
    if b_inf == 0.0:
        return p

    is_periodic = boundary == _BOUNDARY_PERIODIC
    if is_periodic:
        inv_d_scalar = 1.0 / (2.0 * (inv_dx2 + inv_dy2))
        inv_diag = None
    else:
        inv_d_scalar = 0.0
        inv_diag = [0.0] * n
        nx_m1 = nx - 1
        ny_m1 = ny - 1
        for j in range(ny):
            row = j * nx
            dy_term = (inv_dy2 if j > 0 else 0.0) + (inv_dy2 if j < ny_m1 else 0.0)
            for i in range(nx):
                diag = dy_term + (inv_dx2 if i > 0 else 0.0) + (inv_dx2 if i < nx_m1 else 0.0)
                inv_diag[row + i] = (1.0 / diag) if diag > 0.0 else 0.0

    r = list(b)
    if is_periodic:
        z = [inv_d_scalar * rk for rk in r]
    else:
        z = list(map(mul, inv_diag, r))
    z_mean = sum(z) * inv_n
    z = [val - z_mean for val in z]
    d = list(z)
    rz = sum(map(mul, r, z))

    res_target = tol * (1.0 + b_inf)
    div_target = (tol / scale_div) if scale_div > 0.0 else tol
    if div_target < res_target:
        res_target = div_target

    for _ in range(max_iter):
        if max(map(abs, r)) <= res_target:
            break
        ad = _py_apply_neg_laplacian(boundary, nx, ny, inv_dx2, inv_dy2, d)
        dad = sum(map(mul, d, ad))
        if dad <= 0.0:
            break
        alpha = rz / dad
        for k in range(n):
            p[k] += alpha * d[k]
            r[k] -= alpha * ad[k]
        if is_periodic:
            z_mean = sum(r) * inv_n * inv_d_scalar
            z = [inv_d_scalar * rk - z_mean for rk in r]
        else:
            z = list(map(mul, inv_diag, r))
            z_mean = sum(z) * inv_n
            z = [val - z_mean for val in z]
        rz_new = sum(map(mul, r, z))
        if rz == 0.0:
            break
        beta = rz_new / rz
        d = [zk + beta * dk for zk, dk in zip(z, d)]
        rz = rz_new

    if is_periodic:
        mean_p = sum(p) * inv_n
        return [val - mean_p for val in p]
    p0 = p[0]
    return [val - p0 for val in p]


def _py_compute_rhs(
    boundary: int,
    nx: int,
    ny: int,
    dx: float,
    dy: float,
    nu: float,
    lid_u: float,
    uf: array.array,
    vf: array.array,
    fx_u: array.array | None,
    fy_v: array.array | None,
    smagorinsky_cs: float = 0.0,
) -> tuple[list[float], list[float]]:
    """Compute convective plus viscous (with optional Smagorinsky-Lilly LES) plus forcing accelerations."""
    inv_dx = 1.0 / dx
    inv_dy = 1.0 / dy
    inv_dx2 = inv_dx * inv_dx
    inv_dy2 = inv_dy * inv_dy
    cs_h2 = (smagorinsky_cs * math.sqrt(dx * dy)) ** 2 if smagorinsky_cs > 0.0 else 0.0
    ru = [0.0] * len(uf)
    rv = [0.0] * len(vf)

    if boundary == _BOUNDARY_PERIODIC:
        for j in range(ny):
            jm = (j - 1) % ny
            jp = (j + 1) % ny
            row = j * nx
            row_m = jm * nx
            row_p = jp * nx
            for i in range(nx):
                im = (i - 1) % nx
                ip = (i + 1) % nx
                uc = uf[row + i]
                ue = 0.5 * (uc + uf[row + ip])
                uw = 0.5 * (uf[row + im] + uc)
                un = 0.5 * (uc + uf[row_p + i])
                us = 0.5 * (uf[row_m + i] + uc)
                vn = 0.5 * (vf[row_p + im] + vf[row_p + i])
                vs = 0.5 * (vf[row + im] + vf[row + i])
                conv = -((ue * ue - uw * uw) * inv_dx + (un * vn - us * vs) * inv_dy)
                lap = (
                    (uf[row + ip] - 2.0 * uc + uf[row + im]) * inv_dx2
                    + (uf[row_p + i] - 2.0 * uc + uf[row_m + i]) * inv_dy2
                )
                nu_u = nu
                if cs_h2 > 0.0:
                    dudx = 0.5 * (uf[row + ip] - uf[row + im]) * inv_dx
                    dudy = 0.5 * (uf[row_p + i] - uf[row_m + i]) * inv_dy
                    dvdy = (vn - vs) * inv_dy
                    dvdx = (0.5 * (vf[row_p + i] + vf[row + i]) - 0.5 * (vf[row_p + im] + vf[row + im])) * inv_dx
                    sxy = 0.5 * (dudy + dvdx)
                    s_mag = math.sqrt(2.0 * (dudx * dudx + dvdy * dvdy) + 4.0 * sxy * sxy)
                    nu_u = nu + cs_h2 * s_mag
                ru[row + i] = conv + nu_u * lap + (fx_u[row + i] if fx_u is not None else 0.0)

                vc = vf[row + i]
                v_n = 0.5 * (vc + vf[row_p + i])
                v_s = 0.5 * (vf[row_m + i] + vc)
                v_e = 0.5 * (vc + vf[row + ip])
                v_w = 0.5 * (vf[row + im] + vc)
                u_e = 0.5 * (uf[row_m + ip] + uf[row + ip])
                u_w = 0.5 * (uf[row_m + i] + uf[row + i])
                conv_v = -((u_e * v_e - u_w * v_w) * inv_dx + (v_n * v_n - v_s * v_s) * inv_dy)
                lap_v = (
                    (vf[row + ip] - 2.0 * vc + vf[row + im]) * inv_dx2
                    + (vf[row_p + i] - 2.0 * vc + vf[row_m + i]) * inv_dy2
                )
                nu_v = nu
                if cs_h2 > 0.0:
                    dvdx = 0.5 * (vf[row + ip] - vf[row + im]) * inv_dx
                    dvdy = 0.5 * (vf[row_p + i] - vf[row_m + i]) * inv_dy
                    dudx = (u_e - u_w) * inv_dx
                    dudy = (0.5 * (uf[row + ip] + uf[row + i]) - 0.5 * (uf[row_m + ip] + uf[row_m + i])) * inv_dy
                    sxy = 0.5 * (dudy + dvdx)
                    s_mag = math.sqrt(2.0 * (dudx * dudx + dvdy * dvdy) + 4.0 * sxy * sxy)
                    nu_v = nu + cs_h2 * s_mag
                rv[row + i] = conv_v + nu_v * lap_v + (fy_v[row + i] if fy_v is not None else 0.0)
    else:
        u_stride = nx + 1
        for j in range(ny):
            urow = j * u_stride
            for i in range(1, nx):
                uc = uf[urow + i]
                u_left = uf[urow + i - 1]
                u_right = uf[urow + i + 1]
                u_down = uf[urow - u_stride + i] if j > 0 else -uc
                u_up = uf[urow + u_stride + i] if j + 1 < ny else (2.0 * lid_u - uc)
                ue = 0.5 * (uc + u_right)
                uw = 0.5 * (u_left + uc)
                un = 0.5 * (uc + u_up) if j + 1 < ny else lid_u
                us = 0.5 * (u_down + uc) if j > 0 else 0.0
                vn = 0.5 * (vf[(j + 1) * nx + i - 1] + vf[(j + 1) * nx + i])
                vs = 0.5 * (vf[j * nx + i - 1] + vf[j * nx + i])
                conv = -((ue * ue - uw * uw) * inv_dx + (un * vn - us * vs) * inv_dy)
                lap = (
                    (u_right - 2.0 * uc + u_left) * inv_dx2
                    + (u_up - 2.0 * uc + u_down) * inv_dy2
                )
                nu_u = nu
                if cs_h2 > 0.0:
                    dudx = 0.5 * (u_right - u_left) * inv_dx
                    dudy = 0.5 * (u_up - u_down) * inv_dy
                    dvdy = (vn - vs) * inv_dy
                    dvdx = (0.5 * (vf[(j + 1) * nx + i] + vf[j * nx + i]) - 0.5 * (vf[(j + 1) * nx + i - 1] + vf[j * nx + i - 1])) * inv_dx
                    sxy = 0.5 * (dudy + dvdx)
                    s_mag = math.sqrt(2.0 * (dudx * dudx + dvdy * dvdy) + 4.0 * sxy * sxy)
                    nu_u = nu + cs_h2 * s_mag
                ru[urow + i] = conv + nu_u * lap + (fx_u[urow + i] if fx_u is not None else 0.0)

        for j in range(1, ny):
            vrow = j * nx
            for i in range(nx):
                vc = vf[vrow + i]
                v_down = vf[vrow - nx + i]
                v_up = vf[vrow + nx + i]
                v_left = vf[vrow + i - 1] if i > 0 else -vc
                v_right = vf[vrow + i + 1] if i + 1 < nx else -vc
                v_n = 0.5 * (vc + v_up)
                v_s = 0.5 * (v_down + vc)
                v_e = 0.5 * (vc + v_right) if i + 1 < nx else 0.0
                v_w = 0.5 * (v_left + vc) if i > 0 else 0.0
                u_e = 0.5 * (uf[(j - 1) * u_stride + i + 1] + uf[j * u_stride + i + 1])
                u_w = 0.5 * (uf[(j - 1) * u_stride + i] + uf[j * u_stride + i])
                conv_v = -((u_e * v_e - u_w * v_w) * inv_dx + (v_n * v_n - v_s * v_s) * inv_dy)
                lap_v = (
                    (v_right - 2.0 * vc + v_left) * inv_dx2
                    + (v_up - 2.0 * vc + v_down) * inv_dy2
                )
                nu_v = nu
                if cs_h2 > 0.0:
                    dvdx = 0.5 * (v_right - v_left) * inv_dx
                    dvdy = 0.5 * (v_up - v_down) * inv_dy
                    dudx = (u_e - u_w) * inv_dx
                    dudy = (0.5 * (uf[j * u_stride + i + 1] + uf[j * u_stride + i]) - 0.5 * (uf[(j - 1) * u_stride + i + 1] + uf[(j - 1) * u_stride + i])) * inv_dy
                    sxy = 0.5 * (dudy + dvdx)
                    s_mag = math.sqrt(2.0 * (dudx * dudx + dvdy * dvdy) + 4.0 * sxy * sxy)
                    nu_v = nu + cs_h2 * s_mag
                rv[vrow + i] = conv_v + nu_v * lap_v + (fy_v[vrow + i] if fy_v is not None else 0.0)

    return ru, rv


def _py_project(
    boundary: int,
    nx: int,
    ny: int,
    dx: float,
    dy: float,
    dt: float,
    rho: float,
    tol: float,
    max_iter: int,
    uf: array.array,
    vf: array.array,
) -> list[float]:
    """Project staggered face velocities onto the discrete divergence-free subspace."""
    inv_dx = 1.0 / dx
    inv_dy = 1.0 / dy
    rho_over_dt = rho / dt
    dt_over_rho = dt / rho
    rhs = [0.0] * (nx * ny)

    if boundary == _BOUNDARY_PERIODIC:
        for j in range(ny):
            jp = (j + 1) % ny
            row = j * nx
            row_p = jp * nx
            for i in range(nx):
                ip = (i + 1) % nx
                div = (uf[row + ip] - uf[row + i]) * inv_dx + (vf[row_p + i] - vf[row + i]) * inv_dy
                rhs[row + i] = -rho_over_dt * div
        p = _py_cg_poisson(boundary, nx, ny, dx, dy, dt_over_rho, tol, max_iter, rhs)
        for j in range(ny):
            jm = (j - 1) % ny
            row = j * nx
            row_m = jm * nx
            for i in range(nx):
                im = (i - 1) % nx
                uf[row + i] -= dt_over_rho * (p[row + i] - p[row + im]) * inv_dx
                vf[row + i] -= dt_over_rho * (p[row + i] - p[row_m + i]) * inv_dy
        return p

    u_stride = nx + 1
    for j in range(ny):
        uf[j * u_stride] = 0.0
        uf[j * u_stride + nx] = 0.0
    for i in range(nx):
        vf[i] = 0.0
        vf[ny * nx + i] = 0.0
    for j in range(ny):
        urow = j * u_stride
        row = j * nx
        for i in range(nx):
            div = (uf[urow + i + 1] - uf[urow + i]) * inv_dx + (vf[(j + 1) * nx + i] - vf[row + i]) * inv_dy
            rhs[row + i] = -rho_over_dt * div
    p = _py_cg_poisson(boundary, nx, ny, dx, dy, dt_over_rho, tol, max_iter, rhs)
    for j in range(ny):
        urow = j * u_stride
        row = j * nx
        for i in range(1, nx):
            uf[urow + i] -= dt_over_rho * (p[row + i] - p[row + i - 1]) * inv_dx
    for j in range(1, ny):
        row = j * nx
        for i in range(nx):
            vf[row + i] -= dt_over_rho * (p[row + i] - p[row - nx + i]) * inv_dy
    return p


class FluidProjection2D:
    """Pure-Python 2D incompressible Navier-Stokes solver using RK2 Chorin projection on a MAC grid.

    boundary: "periodic", "cavity", or "walls".
    u, v, p: cell-centered flat row-major arrays of length nx * ny.
    u_face, v_face: staggered face velocity arrays matching the exact finite-volume divergence.
    """

    def __init__(
        self,
        nx: int,
        ny: int,
        Lx: float = 1.0,
        Ly: float = 1.0,
        *,
        nu: float = 0.01,
        rho: float = 1.0,
        boundary: str = "periodic",
        lid_velocity: float = 0.0,
        u: list[float] | None = None,
        v: list[float] | None = None,
        u_face: list[float] | None = None,
        v_face: list[float] | None = None,
        forcing: Callable[[float, float, float], tuple[float, float]] | tuple | None = None,
        poisson_tol: float = 1e-13,
        max_cg_iter: int | None = None,
        backend: str = "python",
        smagorinsky_cs: float = 0.0,
    ):
        if nx < 4 or ny < 4:
            raise FieldWorldError("A10.30", f"fluid grid requires at least 4 cells per axis (got {nx} x {ny})")
        if Lx <= 0.0 or Ly <= 0.0 or nu <= 0.0 or rho <= 0.0:
            raise FieldWorldError("A10.30", "domain extents, viscosity nu, and density rho must be positive")
        if boundary not in ("periodic", "cavity", "walls", "channel"):
            raise FieldWorldError("A10.30", f"unknown boundary mode {boundary!r}")
        if backend not in ("auto", "python"):
            raise ValueError(f"backend must be 'auto' or 'python' (got {backend!r})")

        self.nx = int(nx)
        self.ny = int(ny)
        self.Lx = float(Lx)
        self.Ly = float(Ly)
        self.dx = self.Lx / self.nx
        self.dy = self.Ly / self.ny
        self.nu = float(nu)
        self.smagorinsky_cs = max(0.0, float(smagorinsky_cs))
        self.rho = float(rho)
        self.boundary = boundary
        self._bcode = _BOUNDARY_PERIODIC if boundary in ("periodic", "channel") else _BOUNDARY_WALLS
        self.lid_velocity = float(lid_velocity)
        self.inflow_velocity = float(lid_velocity) if boundary == "channel" else 0.0
        self.forcing = forcing
        self.poisson_tol = float(poisson_tol)
        self.max_cg_iter = int(max_cg_iter) if max_cg_iter is not None else max(2000, 10 * self.nx * self.ny)
        self.t = 0.0
        self.steps = 0

        n_p = self.nx * self.ny
        n_u = n_p if self._bcode == _BOUNDARY_PERIODIC else (self.nx + 1) * self.ny
        n_v = n_p if self._bcode == _BOUNDARY_PERIODIC else self.nx * (self.ny + 1)

        self._uf = array.array("d", [0.0] * n_u)
        self._vf = array.array("d", [0.0] * n_v)
        self._p = array.array("d", [0.0] * n_p)

        if u_face is not None:
            if len(u_face) != n_u:
                raise ValueError(f"u_face length {len(u_face)} differs from expected {n_u}")
            for k, val in enumerate(u_face):
                self._uf[k] = float(val)
        elif u is not None:
            self._init_u_from_cells(u)

        if v_face is not None:
            if len(v_face) != n_v:
                raise ValueError(f"v_face length {len(v_face)} differs from expected {n_v}")
            for k, val in enumerate(v_face):
                self._vf[k] = float(val)
        elif v is not None:
            self._init_v_from_cells(v)

        if self._bcode == _BOUNDARY_WALLS:
            u_stride = self.nx + 1
            for j in range(self.ny):
                self._uf[j * u_stride] = 0.0
                self._uf[j * u_stride + self.nx] = 0.0
            for i in range(self.nx):
                self._vf[i] = 0.0
                self._vf[self.ny * self.nx + i] = 0.0

        self._fx0 = array.array("d", [0.0] * n_u)
        self._fy0 = array.array("d", [0.0] * n_v)
        self._fx1 = array.array("d", [0.0] * n_u)
        self._fy1 = array.array("d", [0.0] * n_v)
        self.backend = "python"
        self.solid: list[bool] | None = None

        self.u: list[float] = [0.0] * n_p
        self.v: list[float] = [0.0] * n_p
        self.p: list[float] = [0.0] * n_p
        self._sync_cell_arrays()

    def apply_sdf(self, sdf, z_slice: float = 0.0) -> int:
        """Rasterize a CSG/SDF obstacle as a no-slip solid cell mask and return solid cell count."""
        from simulation.solvers.geometry import voxelize_sdf_2d

        mask = voxelize_sdf_2d(sdf, self.nx, self.ny, self.Lx, self.Ly, z_slice=z_slice)
        self.solid = mask
        self._enforce_solid_faces(self._uf, self._vf)
        self._sync_cell_arrays()
        return sum(1 for flag in mask if flag)

    def _enforce_channel_fringe(self, uf: array.array, vf: array.array) -> None:
        """Relax inflow/outflow fringe columns toward uniform freestream `(inflow_velocity, 0)`."""
        nx, ny = self.nx, self.ny
        u_inf = self.inflow_velocity
        pad = max(2, min(5, nx // 16))
        for j in range(ny):
            row = j * nx
            for i in range(pad):
                alpha = 1.0 - (i / float(pad))
                uf[row + i] = (1.0 - alpha) * uf[row + i] + alpha * u_inf
                vf[row + i] = (1.0 - alpha) * vf[row + i]
            for d in range(pad):
                i = nx - 1 - d
                alpha = 0.65 * (1.0 - (d / float(pad)))
                uf[row + i] = (1.0 - alpha) * uf[row + i] + alpha * u_inf
                vf[row + i] = (1.0 - alpha) * vf[row + i]

    def _enforce_solid_faces(self, uf: array.array, vf: array.array) -> None:
        """Zero staggered face velocities bordering any solid cell (immersed-boundary no-slip)."""
        mask = self.solid
        if mask is None:
            return
        nx, ny = self.nx, self.ny
        if self._bcode == _BOUNDARY_PERIODIC:
            for j in range(ny):
                row = j * nx
                row_m = ((j - 1) % ny) * nx
                for i in range(nx):
                    k = row + i
                    if mask[k]:
                        uf[k] = 0.0
                        uf[row + ((i + 1) % nx)] = 0.0
                        vf[k] = 0.0
                        vf[((j + 1) % ny) * nx + i] = 0.0
                    else:
                        if mask[row + ((i - 1) % nx)]:
                            uf[k] = 0.0
                        if mask[row_m + i]:
                            vf[k] = 0.0
        else:
            u_stride = nx + 1
            for j in range(ny):
                row = j * nx
                urow = j * u_stride
                for i in range(nx):
                    if mask[row + i]:
                        uf[urow + i] = 0.0
                        uf[urow + i + 1] = 0.0
                        vf[row + i] = 0.0
                        vf[row + nx + i] = 0.0

    def _init_u_from_cells(self, u: list[float]) -> None:
        if len(u) != self.nx * self.ny:
            raise ValueError(f"u length {len(u)} differs from expected {self.nx * self.ny}")
        if self._bcode == _BOUNDARY_PERIODIC:
            for j in range(self.ny):
                row = j * self.nx
                for i in range(self.nx):
                    im = (i - 1) % self.nx
                    self._uf[row + i] = 0.5 * (float(u[row + im]) + float(u[row + i]))
        else:
            u_stride = self.nx + 1
            for j in range(self.ny):
                row = j * self.nx
                urow = j * u_stride
                for i in range(1, self.nx):
                    self._uf[urow + i] = 0.5 * (float(u[row + i - 1]) + float(u[row + i]))

    def _init_v_from_cells(self, v: list[float]) -> None:
        if len(v) != self.nx * self.ny:
            raise ValueError(f"v length {len(v)} differs from expected {self.nx * self.ny}")
        if self._bcode == _BOUNDARY_PERIODIC:
            for j in range(self.ny):
                jm = (j - 1) % self.ny
                row = j * self.nx
                row_m = jm * self.nx
                for i in range(self.nx):
                    self._vf[row + i] = 0.5 * (float(v[row_m + i]) + float(v[row + i]))
        else:
            for j in range(1, self.ny):
                row = j * self.nx
                for i in range(self.nx):
                    self._vf[row + i] = 0.5 * (float(v[row - self.nx + i]) + float(v[row + i]))

    def _sync_cell_arrays(self) -> None:
        """Populate cell-centered u, v, p flat row-major lists from staggered face buffers."""
        nx, ny = self.nx, self.ny
        uf, vf = self._uf, self._vf
        u_out = self.u
        v_out = self.v
        if self._bcode == _BOUNDARY_PERIODIC:
            for j in range(ny):
                row = j * nx
                row_p = ((j + 1) % ny) * nx
                for i in range(nx):
                    ip = (i + 1) % nx
                    u_out[row + i] = 0.5 * (uf[row + i] + uf[row + ip])
                    v_out[row + i] = 0.5 * (vf[row + i] + vf[row_p + i])
        else:
            u_stride = nx + 1
            for j in range(ny):
                row = j * nx
                urow = j * u_stride
                for i in range(nx):
                    u_out[row + i] = 0.5 * (uf[urow + i] + uf[urow + i + 1])
                    v_out[row + i] = 0.5 * (vf[row + i] + vf[row + nx + i])
        self.p[:] = self._p
        if self.solid is not None:
            for k, is_solid in enumerate(self.solid):
                if is_solid:
                    u_out[k] = 0.0
                    v_out[k] = 0.0

    @property
    def u_face(self) -> list[float]:
        """Staggered x-face velocity values."""
        return list(self._uf)

    @property
    def v_face(self) -> list[float]:
        """Staggered y-face velocity values."""
        return list(self._vf)

    def cell_coords(self) -> list[tuple[float, float]]:
        """Return (x, y) coordinates of every cell center in row-major order."""
        return [
            ((i + 0.5) * self.dx, (j + 0.5) * self.dy)
            for j in range(self.ny)
            for i in range(self.nx)
        ]

    def u_face_coords(self) -> list[tuple[float, float]]:
        """Return (x, y) coordinates of staggered u faces matching u_face."""
        n_cols = self.nx if self._bcode == _BOUNDARY_PERIODIC else (self.nx + 1)
        return [
            (i * self.dx, (j + 0.5) * self.dy)
            for j in range(self.ny)
            for i in range(n_cols)
        ]

    def v_face_coords(self) -> list[tuple[float, float]]:
        """Return (x, y) coordinates of staggered v faces matching v_face."""
        n_rows = self.ny if self._bcode == _BOUNDARY_PERIODIC else (self.ny + 1)
        return [
            ((i + 0.5) * self.dx, j * self.dy)
            for j in range(n_rows)
            for i in range(self.nx)
        ]

    def _fill_forcing(self, forcing, t: float, fx_u: array.array, fy_v: array.array) -> bool:
        """Sample forcing callback or static arrays onto staggered face buffers."""
        if forcing is None:
            return False
        if callable(forcing):
            if self._bcode == _BOUNDARY_PERIODIC:
                for j in range(self.ny):
                    y_u = (j + 0.5) * self.dy
                    y_v = j * self.dy
                    row = j * self.nx
                    for i in range(self.nx):
                        fx_u[row + i] = float(forcing(i * self.dx, y_u, t)[0])
                        fy_v[row + i] = float(forcing((i + 0.5) * self.dx, y_v, t)[1])
            else:
                u_stride = self.nx + 1
                for j in range(self.ny):
                    y_u = (j + 0.5) * self.dy
                    urow = j * u_stride
                    fx_u[urow] = 0.0
                    fx_u[urow + self.nx] = 0.0
                    for i in range(1, self.nx):
                        fx_u[urow + i] = float(forcing(i * self.dx, y_u, t)[0])
                for i in range(self.nx):
                    fy_v[i] = 0.0
                    fy_v[self.ny * self.nx + i] = 0.0
                for j in range(1, self.ny):
                    y_v = j * self.dy
                    vrow = j * self.nx
                    for i in range(self.nx):
                        fy_v[vrow + i] = float(forcing((i + 0.5) * self.dx, y_v, t)[1])
            return True

        fx_in, fy_in = forcing
        if isinstance(fx_in, (int, float)):
            val_x = float(fx_in)
            for k in range(len(fx_u)):
                fx_u[k] = val_x
        elif len(fx_in) == len(fx_u):
            for k, val in enumerate(fx_in):
                fx_u[k] = float(val)
        elif len(fx_in) == self.nx * self.ny:
            if self._bcode == _BOUNDARY_PERIODIC:
                for j in range(self.ny):
                    row = j * self.nx
                    for i in range(self.nx):
                        im = (i - 1) % self.nx
                        fx_u[row + i] = 0.5 * (float(fx_in[row + im]) + float(fx_in[row + i]))
            else:
                u_stride = self.nx + 1
                for j in range(self.ny):
                    row = j * self.nx
                    urow = j * u_stride
                    fx_u[urow] = 0.0
                    fx_u[urow + self.nx] = 0.0
                    for i in range(1, self.nx):
                        fx_u[urow + i] = 0.5 * (float(fx_in[row + i - 1]) + float(fx_in[row + i]))
        else:
            raise ValueError("forcing fx size matches neither cell count nor u-face count")

        if isinstance(fy_in, (int, float)):
            val_y = float(fy_in)
            for k in range(len(fy_v)):
                fy_v[k] = val_y
        elif len(fy_in) == len(fy_v):
            for k, val in enumerate(fy_in):
                fy_v[k] = float(val)
        elif len(fy_in) == self.nx * self.ny:
            if self._bcode == _BOUNDARY_PERIODIC:
                for j in range(self.ny):
                    jm = (j - 1) % self.ny
                    row = j * self.nx
                    row_m = jm * self.nx
                    for i in range(self.nx):
                        fy_v[row + i] = 0.5 * (float(fy_in[row_m + i]) + float(fy_in[row + i]))
            else:
                for i in range(self.nx):
                    fy_v[i] = 0.0
                    fy_v[self.ny * self.nx + i] = 0.0
                for j in range(1, self.ny):
                    row = j * self.nx
                    for i in range(self.nx):
                        fy_v[row + i] = 0.5 * (float(fy_in[row - self.nx + i]) + float(fy_in[row + i]))
        else:
            raise ValueError("forcing fy size matches neither cell count nor v-face count")
        return True

    def _check_stability(self, dt: float) -> None:
        """Refuse time steps exceeding explicit RK2 advective CFL or viscous limits (A10.38)."""
        if not math.isfinite(dt) or dt <= 0.0:  # A10.38
            raise FieldWorldError("A10.38", f"time step dt must be finite and positive (got {dt!r})")
        u_max = max((abs(val) for val in self._uf), default=0.0)
        if self._bcode == _BOUNDARY_WALLS:
            u_max = max(u_max, abs(self.lid_velocity))
        v_max = max((abs(val) for val in self._vf), default=0.0)
        cfl = dt * (u_max / self.dx + v_max / self.dy)
        visc = self.nu * dt * (1.0 / (self.dx * self.dx) + 1.0 / (self.dy * self.dy))
        if cfl > 0.9 or visc > 0.48 or (cfl + 2.0 * visc) > 1.05:  # A10.38
            raise FieldWorldError(
                "A10.38",
                f"step dt = {dt:.6g} s exceeds RK2 stability limit "
                f"(CFL = {cfl:.4g}, viscous number = {visc:.4g})",
            )

    def _step_python_once(self, dt: float, has_forcing: bool) -> None:
        """Single pure-Python RK2 Chorin projection step."""
        fx0 = self._fx0 if has_forcing else None
        fy0 = self._fy0 if has_forcing else None
        fx1 = self._fx1 if has_forcing else None
        fy1 = self._fy1 if has_forcing else None

        ru1, rv1 = _py_compute_rhs(
            self._bcode, self.nx, self.ny, self.dx, self.dy, self.nu, self.lid_velocity,
            self._uf, self._vf, fx0, fy0, self.smagorinsky_cs,
        )
        u1 = array.array("d", (self._uf[k] + dt * ru1[k] for k in range(len(self._uf))))
        v1 = array.array("d", (self._vf[k] + dt * rv1[k] for k in range(len(self._vf))))
        if self.solid is not None:
            self._enforce_solid_faces(u1, v1)
        p1 = _py_project(
            self._bcode, self.nx, self.ny, self.dx, self.dy, dt, self.rho,
            self.poisson_tol, self.max_cg_iter, u1, v1,
        )
        if self.solid is not None:
            self._enforce_solid_faces(u1, v1)

        ru2, rv2 = _py_compute_rhs(
            self._bcode, self.nx, self.ny, self.dx, self.dy, self.nu, self.lid_velocity,
            u1, v1, fx1, fy1, self.smagorinsky_cs,
        )
        for k in range(len(self._uf)):
            self._uf[k] = 0.5 * (self._uf[k] + u1[k] + dt * ru2[k])
        for k in range(len(self._vf)):
            self._vf[k] = 0.5 * (self._vf[k] + v1[k] + dt * rv2[k])
        if self.solid is not None:
            self._enforce_solid_faces(self._uf, self._vf)
        p2 = _py_project(
            self._bcode, self.nx, self.ny, self.dx, self.dy, dt, self.rho,
            self.poisson_tol, self.max_cg_iter, self._uf, self._vf,
        )
        if self.solid is not None:
            self._enforce_solid_faces(self._uf, self._vf)
        if self.boundary == "channel":
            self._enforce_channel_fringe(self._uf, self._vf)
        for k in range(len(self._p)):
            val = 0.5 * p1[k] + p2[k]
            if not math.isfinite(val):  # A10.38
                raise FieldWorldError("A10.38", f"non-finite pressure at t = {self.t + dt:.6g} s")
            self._p[k] = val

    def step(self, dt: float, steps: int = 1, forcing=None) -> None:
        """Advance the flow by `steps` uniform RK2 projection steps of length `dt` (A10.38)."""
        if steps < 0:
            raise ValueError(f"steps must be nonnegative (got {steps!r})")
        if steps == 0:
            return
        dt = float(dt)
        active_forcing = self.forcing if forcing is None else forcing
        time_varying = callable(active_forcing)

        has_static_f = False
        if not time_varying:
            has_static_f = self._fill_forcing(active_forcing, self.t, self._fx0, self._fy0)
            if has_static_f:
                self._fx1[:] = self._fx0
                self._fy1[:] = self._fy0

        for _ in range(steps):
            self._check_stability(dt)
            if time_varying:
                has_f = self._fill_forcing(active_forcing, self.t, self._fx0, self._fy0)
                if has_f:
                    self._fill_forcing(active_forcing, self.t + dt, self._fx1, self._fy1)
            else:
                has_f = has_static_f
            self._step_python_once(dt, has_f)
            self.t += dt
            self.steps += 1
        self._sync_cell_arrays()

    def advance(self, t_end: float, dt: float, forcing=None) -> None:
        """Advance the simulation from self.t to t_end using steps of at most dt (A10.38)."""
        t_end = float(t_end)
        dt = float(dt)
        if t_end < self.t - 1e-15:
            raise ValueError(f"t_end = {t_end!r} precedes current time {self.t!r}")
        remaining = t_end - self.t
        if remaining <= 1e-15:
            return
        self._check_stability(dt)
        n_full = int(math.floor(remaining / dt + 1e-12))
        if n_full > 0:
            self.step(dt, steps=n_full, forcing=forcing)
        rem = t_end - self.t
        if rem > 1e-13 * max(1.0, abs(t_end)):
            self.step(rem, steps=1, forcing=forcing)

    def max_divergence(self) -> float:
        """Return the exact discrete infinity norm ||div u||_inf over all cells."""
        nx, ny = self.nx, self.ny
        inv_dx = 1.0 / self.dx
        inv_dy = 1.0 / self.dy
        uf, vf = self._uf, self._vf
        peak = 0.0
        if self._bcode == _BOUNDARY_PERIODIC:
            for j in range(ny):
                row = j * nx
                row_p = ((j + 1) % ny) * nx
                for i in range(nx):
                    ip = (i + 1) % nx
                    d = abs((uf[row + ip] - uf[row + i]) * inv_dx + (vf[row_p + i] - vf[row + i]) * inv_dy)
                    if d > peak:
                        peak = d
        else:
            u_stride = nx + 1
            for j in range(ny):
                urow = j * u_stride
                row = j * nx
                for i in range(nx):
                    d = abs(
                        (uf[urow + i + 1] - uf[urow + i]) * inv_dx
                        + (vf[row + nx + i] - vf[row + i]) * inv_dy
                    )
                    if d > peak:
                        peak = d
        return peak

    def kinetic_energy(self) -> float:
        """Return total kinetic energy 0.5 * rho * integral (u^2 + v^2) dA on the MAC grid."""
        u_sq = math.fsum(val * val for val in self._uf)
        v_sq = math.fsum(val * val for val in self._vf)
        return 0.5 * self.rho * self.dx * self.dy * (u_sq + v_sq)

    def vorticity(self) -> list[float]:
        """Return cell-centered vorticity omega = dv/dx - du/dy as a flat row-major list."""
        nx, ny = self.nx, self.ny
        inv_2dx = 0.5 / self.dx
        inv_2dy = 0.5 / self.dy
        u_c, v_c = self.u, self.v
        omega = [0.0] * (nx * ny)
        if self._bcode == _BOUNDARY_PERIODIC:
            for j in range(ny):
                row = j * nx
                row_m = ((j - 1) % ny) * nx
                row_p = ((j + 1) % ny) * nx
                for i in range(nx):
                    im = (i - 1) % nx
                    ip = (i + 1) % nx
                    dv_dx = (v_c[row + ip] - v_c[row + im]) * inv_2dx
                    du_dy = (u_c[row_p + i] - u_c[row_m + i]) * inv_2dy
                    omega[row + i] = dv_dx - du_dy
        else:
            for j in range(ny):
                row = j * nx
                for i in range(nx):
                    v_left = v_c[row + i - 1] if i > 0 else -v_c[row + i]
                    v_right = v_c[row + i + 1] if i + 1 < nx else -v_c[row + i]
                    u_down = u_c[row - nx + i] if j > 0 else -u_c[row + i]
                    u_up = u_c[row + nx + i] if j + 1 < ny else (2.0 * self.lid_velocity - u_c[row + i])
                    omega[row + i] = (v_right - v_left) * inv_2dx - (u_up - u_down) * inv_2dy
        return omega

    def enstrophy(self) -> float:
        """Return total enstrophy 0.5 * integral omega^2 dA."""
        omega = self.vorticity()
        return 0.5 * self.dx * self.dy * math.fsum(w * w for w in omega)

    def pressure_field(self) -> list[float]:
        """Return a copy of the cell-centered pressure field."""
        return list(self.p)

    def wall_velocities(self) -> dict[str, tuple[list[float], list[float]]]:
        """Return exact (u, v) velocities on the four boundary walls in wall/cavity mode."""
        if self._bcode != _BOUNDARY_WALLS:
            raise ValueError("wall_velocities applies to wall/cavity boundary modes")
        nx, ny = self.nx, self.ny
        u_stride = nx + 1
        left_u = [self._uf[j * u_stride] for j in range(ny)]
        left_v = [0.5 * (self._vf[j * nx] + (-self._vf[j * nx])) for j in range(ny + 1)]
        right_u = [self._uf[j * u_stride + nx] for j in range(ny)]
        right_v = [0.5 * (self._vf[j * nx + nx - 1] + (-self._vf[j * nx + nx - 1])) for j in range(ny + 1)]
        bottom_u = [0.5 * (self._uf[i] + (-self._uf[i])) for i in range(u_stride)]
        bottom_v = [self._vf[i] for i in range(nx)]
        top_u = [
            0.5 * (self._uf[(ny - 1) * u_stride + i] + (2.0 * self.lid_velocity - self._uf[(ny - 1) * u_stride + i]))
            for i in range(u_stride)
        ]
        top_v = [self._vf[ny * nx + i] for i in range(nx)]
        return {
            "left": (left_u, left_v),
            "right": (right_u, right_v),
            "bottom": (bottom_u, bottom_v),
            "top": (top_u, top_v),
        }

    @classmethod
    def taylor_green(
        cls,
        nx: int,
        ny: int,
        *,
        L: float = 2.0 * math.pi,
        nu: float = 0.05,
        u0: float = 1.0,
        rho: float = 1.0,
        backend: str = "python",
    ) -> FluidProjection2D:
        """Build a periodic 2D Taylor-Green vortex on [0, L] x [0, L]."""
        dx = L / nx
        dy = L / ny
        k = 2.0 * math.pi / L
        u_face = [
            u0 * math.cos(k * (i * dx)) * math.sin(k * ((j + 0.5) * dy))
            for j in range(ny)
            for i in range(nx)
        ]
        v_face = [
            -u0 * math.sin(k * ((i + 0.5) * dx)) * math.cos(k * (j * dy))
            for j in range(ny)
            for i in range(nx)
        ]
        return cls(
            nx,
            ny,
            Lx=L,
            Ly=L,
            nu=nu,
            rho=rho,
            boundary="periodic",
            u_face=u_face,
            v_face=v_face,
            backend=backend,
        )

    @classmethod
    def lid_cavity(
        cls,
        nx: int,
        ny: int,
        *,
        L: float = 1.0,
        nu: float = 0.01,
        u_lid: float = 1.0,
        rho: float = 1.0,
        backend: str = "python",
    ) -> FluidProjection2D:
        """Build a 2D lid-driven cavity on [0, L] x [0, L] starting from rest."""
        return cls(
            nx,
            ny,
            Lx=L,
            Ly=L,
            nu=nu,
            rho=rho,
            boundary="cavity",
            lid_velocity=u_lid,
            backend=backend,
        )


def taylor_green(
    nx: int,
    ny: int,
    *,
    L: float = 2.0 * math.pi,
    nu: float = 0.05,
    u0: float = 1.0,
    rho: float = 1.0,
    backend: str = "python",
) -> FluidProjection2D:
    """Create a periodic 2D Taylor-Green vortex FluidProjection2D instance."""
    return FluidProjection2D.taylor_green(nx, ny, L=L, nu=nu, u0=u0, rho=rho, backend=backend)


def lid_cavity(
    nx: int,
    ny: int,
    *,
    L: float = 1.0,
    nu: float = 0.01,
    u_lid: float = 1.0,
    rho: float = 1.0,
    backend: str = "python",
) -> FluidProjection2D:
    """Create a 2D lid-driven cavity FluidProjection2D instance."""
    return FluidProjection2D.lid_cavity(nx, ny, L=L, nu=nu, u_lid=u_lid, rho=rho, backend=backend)
