"""Pure-Python 3D incompressible Navier-Stokes Chorin projection solver.

Evolves the 3D incompressible Navier-Stokes equations on a uniform Cartesian MAC staggered grid
over [0, Lx] x [0, Ly] x [0, Lz] with kinematic viscosity nu > 0 and density rho > 0:

    du/dt + (u . grad) u = -(1 / rho) grad p + div((nu + nu_t) (grad u + grad u^T)) + f
    div(u) = 0

Supports periodic, lid-driven cavity, and parabolic-inflow channel boundary modes, an arbitrary
3D solid obstacle mask, PCG and Red-Black Gauss-Seidel pressure Poisson projection, Smagorinsky
LES with Van Driest wall damping, Menter k-omega SST turbulence modeling with log-law wall shear,
vorticity magnitude, Q-criterion, and ParaView XML (.vtu) export.
"""

from __future__ import annotations

import array
from collections import deque
import math
from pathlib import Path
from typing import Callable

from simulation.solvers.field_grid import FieldWorldError
from simulation.solvers.fluid_projection import (
    KAPPA_VON_KARMAN,
    LOG_LAW_B,
    SST_A1,
    SST_BETA1,
    SST_BETA2,
    SST_BETA_STAR,
    SST_GAMMA1,
    SST_GAMMA2,
    SST_SIGMA_K1,
    SST_SIGMA_K2,
    SST_SIGMA_W1,
    SST_SIGMA_W2,
    VAN_DRIEST_A_PLUS,
    launder_spalding_yplus,
    sst_blending,
    sst_eddy_viscosity,
    van_driest_damping,
)

TIER = (10, "")

_BOUNDARY_PERIODIC = 0
_BOUNDARY_CAVITY = 1
_BOUNDARY_CHANNEL = 2

TURBULENCE_MODELS_3D = ("laminar", "smagorinsky_les", "k_omega_sst")

_K_FLOOR = 1e-12
_OMEGA_FLOOR = 1e-6
_CD_KW_FLOOR = 1e-10


def _apply_neg_laplacian_3d(
    bcode: int,
    nx: int,
    ny: int,
    nz: int,
    inv_dx2: float,
    inv_dy2: float,
    inv_dz2: float,
    solid: list[int] | None,
    x: list[float],
) -> list[float]:
    """Apply the symmetric positive (semi-)definite 3D -Laplacian operator on cell centers."""
    n = nx * ny * nz
    out = [0.0] * n
    nx_m1 = nx - 1
    ny_m1 = ny - 1
    nz_m1 = nz - 1
    sxy = nx * ny
    diag_all = 2.0 * (inv_dx2 + inv_dy2 + inv_dz2)
    has_solid = solid is not None

    if bcode == _BOUNDARY_PERIODIC and not has_solid:
        for k in range(nz):
            km = nz_m1 if k == 0 else k - 1
            kp = 0 if k == nz_m1 else k + 1
            base_k = k * sxy
            base_km = km * sxy
            base_kp = kp * sxy
            for j in range(ny):
                jm = ny_m1 if j == 0 else j - 1
                jp = 0 if j == ny_m1 else j + 1
                row = base_k + j * nx
                row_jm = base_k + jm * nx
                row_jp = base_k + jp * nx
                row_km = base_km + j * nx
                row_kp = base_kp + j * nx
                for i in range(nx):
                    im = nx_m1 if i == 0 else i - 1
                    ip = 0 if i == nx_m1 else i + 1
                    idx = row + i
                    out[idx] = (
                        diag_all * x[idx]
                        - (x[row + im] + x[row + ip]) * inv_dx2
                        - (x[row_jm + i] + x[row_jp + i]) * inv_dy2
                        - (x[row_km + i] + x[row_kp + i]) * inv_dz2
                    )
        return out

    is_channel = bcode == _BOUNDARY_CHANNEL
    is_periodic = bcode == _BOUNDARY_PERIODIC
    for k in range(nz):
        base_k = k * sxy
        for j in range(ny):
            row = base_k + j * nx
            for i in range(nx):
                idx = row + i
                if has_solid and solid[idx]:
                    out[idx] = 0.0
                    continue
                c = x[idx]
                acc = 0.0
                if is_periodic:
                    im = nx_m1 if i == 0 else i - 1
                    ip = 0 if i == nx_m1 else i + 1
                    jm = ny_m1 if j == 0 else j - 1
                    jp = 0 if j == ny_m1 else j + 1
                    km = nz_m1 if k == 0 else k - 1
                    kp = 0 if k == nz_m1 else k + 1
                    nidx = row + im
                    if not (has_solid and solid[nidx]):
                        acc += (c - x[nidx]) * inv_dx2
                    nidx = row + ip
                    if not (has_solid and solid[nidx]):
                        acc += (c - x[nidx]) * inv_dx2
                    nidx = base_k + jm * nx + i
                    if not (has_solid and solid[nidx]):
                        acc += (c - x[nidx]) * inv_dy2
                    nidx = base_k + jp * nx + i
                    if not (has_solid and solid[nidx]):
                        acc += (c - x[nidx]) * inv_dy2
                    nidx = km * sxy + j * nx + i
                    if not (has_solid and solid[nidx]):
                        acc += (c - x[nidx]) * inv_dz2
                    nidx = kp * sxy + j * nx + i
                    if not (has_solid and solid[nidx]):
                        acc += (c - x[nidx]) * inv_dz2
                else:
                    if i > 0:
                        nidx = idx - 1
                        if not (has_solid and solid[nidx]):
                            acc += (c - x[nidx]) * inv_dx2
                    if i < nx_m1:
                        nidx = idx + 1
                        if not (has_solid and solid[nidx]):
                            acc += (c - x[nidx]) * inv_dx2
                    elif is_channel:
                        # Dirichlet p_ghost = 0 at outlet x = Lx + dx/2.
                        acc += c * inv_dx2
                    if j > 0:
                        nidx = idx - nx
                        if not (has_solid and solid[nidx]):
                            acc += (c - x[nidx]) * inv_dy2
                    if j < ny_m1:
                        nidx = idx + nx
                        if not (has_solid and solid[nidx]):
                            acc += (c - x[nidx]) * inv_dy2
                    if k > 0:
                        nidx = idx - sxy
                        if not (has_solid and solid[nidx]):
                            acc += (c - x[nidx]) * inv_dz2
                    if k < nz_m1:
                        nidx = idx + sxy
                        if not (has_solid and solid[nidx]):
                            acc += (c - x[nidx]) * inv_dz2
                out[idx] = acc
    return out


def _build_inv_diag_3d(
    bcode: int,
    nx: int,
    ny: int,
    nz: int,
    inv_dx2: float,
    inv_dy2: float,
    inv_dz2: float,
    solid: list[int] | None,
) -> list[float]:
    """Compute inverse diagonal entries of the 3D discrete -Laplacian operator."""
    n = nx * ny * nz
    inv_diag = [0.0] * n
    nx_m1 = nx - 1
    ny_m1 = ny - 1
    nz_m1 = nz - 1
    sxy = nx * ny
    has_solid = solid is not None
    is_channel = bcode == _BOUNDARY_CHANNEL
    is_periodic = bcode == _BOUNDARY_PERIODIC
    for k in range(nz):
        base_k = k * sxy
        for j in range(ny):
            row = base_k + j * nx
            for i in range(nx):
                idx = row + i
                if has_solid and solid[idx]:
                    inv_diag[idx] = 0.0
                    continue
                d = 0.0
                if is_periodic:
                    im = nx_m1 if i == 0 else i - 1
                    ip = 0 if i == nx_m1 else i + 1
                    jm = ny_m1 if j == 0 else j - 1
                    jp = 0 if j == ny_m1 else j + 1
                    km = nz_m1 if k == 0 else k - 1
                    kp = 0 if k == nz_m1 else k + 1
                    if not (has_solid and solid[row + im]):
                        d += inv_dx2
                    if not (has_solid and solid[row + ip]):
                        d += inv_dx2
                    if not (has_solid and solid[base_k + jm * nx + i]):
                        d += inv_dy2
                    if not (has_solid and solid[base_k + jp * nx + i]):
                        d += inv_dy2
                    if not (has_solid and solid[km * sxy + j * nx + i]):
                        d += inv_dz2
                    if not (has_solid and solid[kp * sxy + j * nx + i]):
                        d += inv_dz2
                else:
                    if i > 0 and not (has_solid and solid[idx - 1]):
                        d += inv_dx2
                    if i < nx_m1:
                        if not (has_solid and solid[idx + 1]):
                            d += inv_dx2
                    elif is_channel:
                        d += inv_dx2
                    if j > 0 and not (has_solid and solid[idx - nx]):
                        d += inv_dy2
                    if j < ny_m1 and not (has_solid and solid[idx + nx]):
                        d += inv_dy2
                    if k > 0 and not (has_solid and solid[idx - sxy]):
                        d += inv_dz2
                    if k < nz_m1 and not (has_solid and solid[idx + sxy]):
                        d += inv_dz2
                inv_diag[idx] = (1.0 / d) if d > 0.0 else 0.0
    return inv_diag


def _solve_poisson_pcg_3d(
    bcode: int,
    nx: int,
    ny: int,
    nz: int,
    dx: float,
    dy: float,
    dz: float,
    tol: float,
    max_iter: int,
    solid: list[int] | None,
    rhs: list[float],
) -> list[float]:
    """Solve 3D -Laplacian(p) = rhs via Jacobi-preconditioned Conjugate Gradient."""
    n = nx * ny * nz
    inv_dx2 = 1.0 / (dx * dx)
    inv_dy2 = 1.0 / (dy * dy)
    inv_dz2 = 1.0 / (dz * dz)
    has_solid = solid is not None
    subtract_mean = bcode != _BOUNDARY_CHANNEL

    b = [0.0] * n
    if subtract_mean:
        sum_b = 0.0
        count = 0
        for idx in range(n):
            if has_solid and solid[idx]:
                continue
            sum_b += rhs[idx]
            count += 1
        mean_b = (sum_b / count) if count > 0 else 0.0
        for idx in range(n):
            b[idx] = 0.0 if (has_solid and solid[idx]) else (rhs[idx] - mean_b)
    else:
        for idx in range(n):
            b[idx] = 0.0 if (has_solid and solid[idx]) else rhs[idx]

    b_norm = math.sqrt(sum(v * v for v in b))
    p = [0.0] * n
    if b_norm == 0.0:
        return p

    inv_diag = _build_inv_diag_3d(bcode, nx, ny, nz, inv_dx2, inv_dy2, inv_dz2, solid)
    r = list(b)
    z = [r[idx] * inv_diag[idx] for idx in range(n)]
    d = list(z)
    rz = sum(r[idx] * z[idx] for idx in range(n))
    target = tol * b_norm

    for _ in range(max_iter):
        ad = _apply_neg_laplacian_3d(bcode, nx, ny, nz, inv_dx2, inv_dy2, inv_dz2, solid, d)
        dad = sum(d[idx] * ad[idx] for idx in range(n))
        if abs(dad) <= 1e-30:
            break
        alpha = rz / dad
        r_sq = 0.0
        for idx in range(n):
            p[idx] += alpha * d[idx]
            ri = r[idx] - alpha * ad[idx]
            r[idx] = ri
            r_sq += ri * ri
        if math.sqrt(r_sq) <= target:
            break
        rz_new = 0.0
        for idx in range(n):
            zi = r[idx] * inv_diag[idx]
            z[idx] = zi
            rz_new += r[idx] * zi
        if abs(rz) <= 1e-30:
            break
        beta = rz_new / rz
        for idx in range(n):
            d[idx] = z[idx] + beta * d[idx]
        rz = rz_new

    if subtract_mean:
        sum_p = 0.0
        count = 0
        for idx in range(n):
            if has_solid and solid[idx]:
                continue
            sum_p += p[idx]
            count += 1
        mean_p = (sum_p / count) if count > 0 else 0.0
        for idx in range(n):
            p[idx] = 0.0 if (has_solid and solid[idx]) else (p[idx] - mean_p)
    return p


def _solve_poisson_rbgs_3d(
    bcode: int,
    nx: int,
    ny: int,
    nz: int,
    dx: float,
    dy: float,
    dz: float,
    tol: float,
    max_iter: int,
    solid: list[int] | None,
    rhs: list[float],
    omega: float = 1.65,
) -> list[float]:
    """Solve 3D -Laplacian(p) = rhs via Red-Black Gauss-Seidel with SOR."""
    n = nx * ny * nz
    inv_dx2 = 1.0 / (dx * dx)
    inv_dy2 = 1.0 / (dy * dy)
    inv_dz2 = 1.0 / (dz * dz)
    sxy = nx * ny
    nx_m1 = nx - 1
    ny_m1 = ny - 1
    nz_m1 = nz - 1
    has_solid = solid is not None
    subtract_mean = bcode != _BOUNDARY_CHANNEL
    is_channel = bcode == _BOUNDARY_CHANNEL
    is_periodic = bcode == _BOUNDARY_PERIODIC

    b = [0.0] * n
    if subtract_mean:
        sum_b = 0.0
        count = 0
        for idx in range(n):
            if has_solid and solid[idx]:
                continue
            sum_b += rhs[idx]
            count += 1
        mean_b = (sum_b / count) if count > 0 else 0.0
        for idx in range(n):
            b[idx] = 0.0 if (has_solid and solid[idx]) else (rhs[idx] - mean_b)
    else:
        for idx in range(n):
            b[idx] = 0.0 if (has_solid and solid[idx]) else rhs[idx]

    b_norm = math.sqrt(sum(v * v for v in b))
    p = [0.0] * n
    if b_norm == 0.0:
        return p

    inv_diag = _build_inv_diag_3d(bcode, nx, ny, nz, inv_dx2, inv_dy2, inv_dz2, solid)
    target = tol * b_norm

    for it in range(max_iter):
        for color in (0, 1):
            for k in range(nz):
                base_k = k * sxy
                km = nz_m1 if k == 0 else k - 1
                kp = 0 if k == nz_m1 else k + 1
                for j in range(ny):
                    row = base_k + j * nx
                    jm = ny_m1 if j == 0 else j - 1
                    jp = 0 if j == ny_m1 else j + 1
                    i_start = (color - j - k) & 1
                    for i in range(i_start, nx, 2):
                        idx = row + i
                        idg = inv_diag[idx]
                        if idg == 0.0:
                            continue
                        nb = 0.0
                        if is_periodic:
                            im = nx_m1 if i == 0 else i - 1
                            ip = 0 if i == nx_m1 else i + 1
                            nidx = row + im
                            if not (has_solid and solid[nidx]):
                                nb += p[nidx] * inv_dx2
                            nidx = row + ip
                            if not (has_solid and solid[nidx]):
                                nb += p[nidx] * inv_dx2
                            nidx = base_k + jm * nx + i
                            if not (has_solid and solid[nidx]):
                                nb += p[nidx] * inv_dy2
                            nidx = base_k + jp * nx + i
                            if not (has_solid and solid[nidx]):
                                nb += p[nidx] * inv_dy2
                            nidx = km * sxy + j * nx + i
                            if not (has_solid and solid[nidx]):
                                nb += p[nidx] * inv_dz2
                            nidx = kp * sxy + j * nx + i
                            if not (has_solid and solid[nidx]):
                                nb += p[nidx] * inv_dz2
                        else:
                            if i > 0 and not (has_solid and solid[idx - 1]):
                                nb += p[idx - 1] * inv_dx2
                            if i < nx_m1:
                                if not (has_solid and solid[idx + 1]):
                                    nb += p[idx + 1] * inv_dx2
                            elif is_channel:
                                pass
                            if j > 0 and not (has_solid and solid[idx - nx]):
                                nb += p[idx - nx] * inv_dy2
                            if j < ny_m1 and not (has_solid and solid[idx + nx]):
                                nb += p[idx + nx] * inv_dy2
                            if k > 0 and not (has_solid and solid[idx - sxy]):
                                nb += p[idx - sxy] * inv_dz2
                            if k < nz_m1 and not (has_solid and solid[idx + sxy]):
                                nb += p[idx + sxy] * inv_dz2
                        p_gs = (b[idx] + nb) * idg
                        p[idx] = p[idx] + omega * (p_gs - p[idx])
        if (it & 7) == 7 or it == max_iter - 1:
            ap = _apply_neg_laplacian_3d(bcode, nx, ny, nz, inv_dx2, inv_dy2, inv_dz2, solid, p)
            r_sq = 0.0
            for idx in range(n):
                if has_solid and solid[idx]:
                    continue
                ri = b[idx] - ap[idx]
                r_sq += ri * ri
            if math.sqrt(r_sq) <= target:
                break

    if subtract_mean:
        sum_p = 0.0
        count = 0
        for idx in range(n):
            if has_solid and solid[idx]:
                continue
            sum_p += p[idx]
            count += 1
        mean_p = (sum_p / count) if count > 0 else 0.0
        for idx in range(n):
            p[idx] = 0.0 if (has_solid and solid[idx]) else (p[idx] - mean_p)
    return p


class FluidProjection3D:
    """Pure-Python 3D incompressible Navier-Stokes solver on a staggered MAC grid.

    boundary: "cavity", "periodic", or "channel" (3D parabolic inflow at x = 0, outflow at x = Lx).
    turbulence_model: "laminar", "smagorinsky_les", or "k_omega_sst".
    poisson_solver: "pcg" (Jacobi-preconditioned CG) or "rbgs" (Red-Black Gauss-Seidel SOR).
    """

    def __init__(
        self,
        nx: int,
        ny: int,
        nz: int,
        Lx: float = 1.0,
        Ly: float = 1.0,
        Lz: float = 1.0,
        *,
        nu: float = 0.01,
        rho: float = 1.0,
        boundary: str = "cavity",
        lid_velocity: float = 0.0,
        inflow_velocity: float | None = None,
        turbulence_model: str = "laminar",
        poisson_solver: str = "pcg",
        wall_function: bool = True,
        smagorinsky_cs: float = 0.0,
        van_driest_a_plus: float = VAN_DRIEST_A_PLUS,
        max_eddy_viscosity_ratio: float = 1e4,
        k_init: float | list[float] | None = None,
        omega_init: float | list[float] | None = None,
        turbulence_intensity: float = 0.05,
        eddy_viscosity_ratio: float = 10.0,
        u: list[float] | None = None,
        v: list[float] | None = None,
        w: list[float] | None = None,
        u_face: list[float] | None = None,
        v_face: list[float] | None = None,
        w_face: list[float] | None = None,
        solid: list[bool] | list[int] | None = None,
        forcing: Callable[[float, float, float, float], tuple[float, float, float]] | None = None,
        poisson_tol: float = 1e-11,
        max_poisson_iter: int | None = None,
        rbgs_omega: float = 1.65,
    ):
        if nx < 4 or ny < 4 or nz < 4:  # A10.30
            raise FieldWorldError(
                "A10.30", f"3D fluid grid requires at least 4 cells per axis (got {nx}x{ny}x{nz})"
            )
        if Lx <= 0.0 or Ly <= 0.0 or Lz <= 0.0 or nu <= 0.0 or rho <= 0.0:  # A10.30
            raise FieldWorldError(
                "A10.30", "domain extents, viscosity nu, and density rho must be positive"
            )
        if boundary not in ("periodic", "cavity", "channel"):  # A10.30
            raise FieldWorldError("A10.30", f"unknown boundary mode {boundary!r}")
        if turbulence_model not in TURBULENCE_MODELS_3D:  # A10.30
            raise FieldWorldError("A10.30", f"unknown turbulence model {turbulence_model!r}")
        if poisson_solver not in ("pcg", "rbgs"):  # A10.30
            raise FieldWorldError("A10.30", f"unknown poisson solver {poisson_solver!r}")

        self.nx = int(nx)
        self.ny = int(ny)
        self.nz = int(nz)
        self.Lx = float(Lx)
        self.Ly = float(Ly)
        self.Lz = float(Lz)
        self.dx = self.Lx / self.nx
        self.dy = self.Ly / self.ny
        self.dz = self.Lz / self.nz
        self.nu = float(nu)
        self.rho = float(rho)
        self.boundary = boundary
        if boundary == "periodic":
            self._bcode = _BOUNDARY_PERIODIC
        elif boundary == "cavity":
            self._bcode = _BOUNDARY_CAVITY
        else:
            self._bcode = _BOUNDARY_CHANNEL
        self.lid_velocity = float(lid_velocity)
        if inflow_velocity is not None:
            self.inflow_velocity = float(inflow_velocity)
        elif boundary == "channel":
            self.inflow_velocity = float(lid_velocity) if lid_velocity != 0.0 else 1.0
        else:
            self.inflow_velocity = 0.0

        self.turbulence_model = turbulence_model
        self.poisson_solver = poisson_solver
        self.wall_function = bool(wall_function)
        self.van_driest_a_plus = max(1e-6, float(van_driest_a_plus))
        self.max_eddy_viscosity_ratio = max(1.0, float(max_eddy_viscosity_ratio))
        if turbulence_model == "smagorinsky_les" and smagorinsky_cs <= 0.0:
            self.smagorinsky_cs = 0.17
        else:
            self.smagorinsky_cs = max(0.0, float(smagorinsky_cs))
        self.forcing = forcing
        self.poisson_tol = float(poisson_tol)
        n_p = self.nx * self.ny * self.nz
        self.max_poisson_iter = (
            int(max_poisson_iter) if max_poisson_iter is not None else max(1500, 6 * n_p)
        )
        self.rbgs_omega = float(rbgs_omega)
        self.t = 0.0
        self.steps = 0

        if self._bcode == _BOUNDARY_PERIODIC:
            n_u = n_v = n_w = n_p
            self._us = self.nx
            self._vs = self.ny
            self._ws = self.nz
        else:
            self._us = self.nx + 1
            self._vs = self.ny + 1
            self._ws = self.nz + 1
            n_u = self._us * self.ny * self.nz
            n_v = self.nx * self._vs * self.nz
            n_w = self.nx * self.ny * self._ws

        self._uf = array.array("d", [0.0] * n_u)
        self._vf = array.array("d", [0.0] * n_v)
        self._wf = array.array("d", [0.0] * n_w)
        self._p = array.array("d", [0.0] * n_p)

        self.solid: list[int] | None = None
        if solid is not None:
            self.set_solid(solid)

        if u_face is not None:
            if len(u_face) != n_u:
                raise ValueError(f"u_face length {len(u_face)} differs from expected {n_u}")
            for idx, val in enumerate(u_face):
                self._uf[idx] = float(val)
        elif u is not None:
            self._init_u_from_cells(u)
        elif self._bcode == _BOUNDARY_CHANNEL:
            self._init_channel_inflow()

        if v_face is not None:
            if len(v_face) != n_v:
                raise ValueError(f"v_face length {len(v_face)} differs from expected {n_v}")
            for idx, val in enumerate(v_face):
                self._vf[idx] = float(val)
        elif v is not None:
            self._init_v_from_cells(v)

        if w_face is not None:
            if len(w_face) != n_w:
                raise ValueError(f"w_face length {len(w_face)} differs from expected {n_w}")
            for idx, val in enumerate(w_face):
                self._wf[idx] = float(val)
        elif w is not None:
            self._init_w_from_cells(w)

        self._enforce_boundary_faces(self._uf, self._vf, self._wf)
        if self.solid is not None:
            self._enforce_solid_faces(self._uf, self._vf, self._wf)

        self.u: list[float] = [0.0] * n_p
        self.v: list[float] = [0.0] * n_p
        self.w: list[float] = [0.0] * n_p
        self.p: list[float] = [0.0] * n_p
        self._sync_cell_arrays()

        self.nu_t: list[float] = [0.0] * n_p
        self.k_field: list[float] = [0.0] * n_p
        self.omega_field: list[float] = [0.0] * n_p
        self.sst_f1: list[float] = [0.0] * n_p
        self.sst_f2: list[float] = [0.0] * n_p
        self.wall_shear_stress: dict[str, list[float]] = {
            "bottom": [0.0] * (self.nx * self.nz),
            "top": [0.0] * (self.nx * self.nz),
            "left": [0.0] * (self.ny * self.nz),
            "right": [0.0] * (self.ny * self.nz),
            "back": [0.0] * (self.nx * self.ny),
            "front": [0.0] * (self.nx * self.ny),
        }
        self._wall_dist: list[float] = self.wall_distance()
        self._init_turbulence_fields(
            k_init=k_init,
            omega_init=omega_init,
            turbulence_intensity=turbulence_intensity,
            eddy_viscosity_ratio=eddy_viscosity_ratio,
        )

    def _cell_idx(self, i: int, j: int, k: int) -> int:
        return (k * self.ny + j) * self.nx + i

    def _u_idx(self, i: int, j: int, k: int) -> int:
        return (k * self.ny + j) * self._us + i

    def _v_idx(self, i: int, j: int, k: int) -> int:
        return (k * self._vs + j) * self.nx + i

    def _w_idx(self, i: int, j: int, k: int) -> int:
        return (k * self.ny + j) * self.nx + i

    def _inflow_u_at(self, j: int, k: int) -> float:
        """3D rectangular-duct parabolic inflow profile peaking at inflow_velocity."""
        yc = (j + 0.5) * self.dy / self.Ly
        zc = (k + 0.5) * self.dz / self.Lz
        return 16.0 * self.inflow_velocity * yc * (1.0 - yc) * zc * (1.0 - zc)

    def _init_channel_inflow(self) -> None:
        """Seed channel x-velocity with the parabolic duct profile."""
        for k in range(self.nz):
            for j in range(self.ny):
                prof = self._inflow_u_at(j, k)
                base = (k * self.ny + j) * self._us
                for i in range(self._us):
                    self._uf[base + i] = prof

    def set_solid(self, mask: list[bool] | list[int]) -> None:
        """Assign a 3D cell-centered solid obstacle mask (length nx * ny * nz)."""
        n_p = self.nx * self.ny * self.nz
        if len(mask) != n_p:
            raise ValueError(f"solid mask length {len(mask)} differs from cell count {n_p}")
        self.solid = [1 if flag else 0 for flag in mask]
        if hasattr(self, "_uf"):
            self._enforce_solid_faces(self._uf, self._vf, self._wf)
            self._sync_cell_arrays()
        if hasattr(self, "wall_shear_stress"):
            self._wall_dist = self.wall_distance()

    def apply_sdf(self, sdf: Callable[[float, float, float], float]) -> int:
        """Mark cells with sdf(x, y, z) <= 0 as solid obstacles and return solid cell count."""
        mask = [0] * (self.nx * self.ny * self.nz)
        count = 0
        for k in range(self.nz):
            zc = (k + 0.5) * self.dz
            for j in range(self.ny):
                yc = (j + 0.5) * self.dy
                for i in range(self.nx):
                    xc = (i + 0.5) * self.dx
                    if sdf(xc, yc, zc) <= 0.0:
                        mask[self._cell_idx(i, j, k)] = 1
                        count += 1
        self.set_solid(mask)
        return count

    def wall_distance(self) -> list[float]:
        """Compute approximate distance from every cell center to the nearest wall or solid."""
        nx, ny, nz = self.nx, self.ny, self.nz
        n = nx * ny * nz
        sxy = nx * ny
        has_solid = self.solid is not None
        if self._bcode == _BOUNDARY_PERIODIC and not has_solid:
            return [max(self.Lx, self.Ly, self.Lz)] * n

        dist = [math.inf] * n
        if self._bcode != _BOUNDARY_PERIODIC:
            for k in range(nz):
                zc = (k + 0.5) * self.dz
                dz_w = min(zc, self.Lz - zc)
                for j in range(ny):
                    yc = (j + 0.5) * self.dy
                    dy_w = min(yc, self.Ly - yc)
                    for i in range(nx):
                        idx = k * sxy + j * nx + i
                        if has_solid and self.solid[idx]:
                            dist[idx] = 0.0
                            continue
                        if self._bcode == _BOUNDARY_CAVITY:
                            xc = (i + 0.5) * self.dx
                            dx_w = min(xc, self.Lx - xc)
                            dist[idx] = max(1e-12, min(dx_w, dy_w, dz_w))
                        else:
                            dist[idx] = max(1e-12, min(dy_w, dz_w))

        if has_solid:
            q: deque[tuple[int, int, int]] = deque()
            for k in range(nz):
                for j in range(ny):
                    for i in range(nx):
                        idx = k * sxy + j * nx + i
                        if self.solid[idx]:
                            dist[idx] = 0.0
                            q.append((i, j, k))
            h_min = min(self.dx, self.dy, self.dz)
            steps = (
                (-1, 0, 0, self.dx),
                (1, 0, 0, self.dx),
                (0, -1, 0, self.dy),
                (0, 1, 0, self.dy),
                (0, 0, -1, self.dz),
                (0, 0, 1, self.dz),
            )
            while q:
                ci, cj, ck = q.popleft()
                base_d = dist[ck * sxy + cj * nx + ci]
                for di, dj, dk, step_d in steps:
                    ni, nj, nk = ci + di, cj + dj, ck + dk
                    if self._bcode == _BOUNDARY_PERIODIC:
                        ni = (nx - 1) if ni < 0 else (0 if ni >= nx else ni)
                        nj = (ny - 1) if nj < 0 else (0 if nj >= ny else nj)
                        nk = (nz - 1) if nk < 0 else (0 if nk >= nz else nk)
                    elif ni < 0 or ni >= nx or nj < 0 or nj >= ny or nk < 0 or nk >= nz:
                        continue
                    nidx = nk * sxy + nj * nx + ni
                    cand = (0.5 * step_d) if base_d == 0.0 else (base_d + step_d)
                    if cand < dist[nidx]:
                        dist[nidx] = cand
                        q.append((ni, nj, nk))
            for idx in range(n):
                if not self.solid[idx]:
                    dist[idx] = max(1e-12, min(dist[idx], max(self.Lx, self.Ly, self.Lz)))
                else:
                    dist[idx] = max(1e-12, 0.0 * h_min)
        return dist

    def _init_turbulence_fields(
        self,
        *,
        k_init: float | list[float] | None,
        omega_init: float | list[float] | None,
        turbulence_intensity: float,
        eddy_viscosity_ratio: float,
    ) -> None:
        """Initialize k, omega, and nu_t fields for the active turbulence model."""
        if self.turbulence_model == "laminar":
            return
        n = self.nx * self.ny * self.nz
        if self.turbulence_model == "smagorinsky_les":
            self._update_wall_shear_and_viscosity()
            self._update_smagorinsky_nu_t()
            return
        u_ref = max(abs(self.lid_velocity), abs(self.inflow_velocity), 1.0)
        ti = max(1e-4, float(turbulence_intensity))
        ratio = max(0.1, float(eddy_viscosity_ratio))
        k_def = max(_K_FLOOR, 1.5 * (ti * u_ref) ** 2)
        w_def = max(_OMEGA_FLOOR, k_def / (ratio * self.nu))
        if isinstance(k_init, list):
            self.k_field = [max(_K_FLOOR, float(v)) for v in k_init]
        else:
            val = k_def if k_init is None else max(_K_FLOOR, float(k_init))
            self.k_field = [val] * n
        if isinstance(omega_init, list):
            self.omega_field = [max(_OMEGA_FLOOR, float(v)) for v in omega_init]
        else:
            val = w_def if omega_init is None else max(_OMEGA_FLOOR, float(omega_init))
            self.omega_field = [val] * n
        if self.solid is not None:
            for idx in range(n):
                if self.solid[idx]:
                    self.k_field[idx] = _K_FLOOR
                    self.omega_field[idx] = _OMEGA_FLOOR
        self._update_wall_shear_and_viscosity()
        self._refresh_sst_nu_t()

    def _init_u_from_cells(self, u: list[float]) -> None:
        nx, ny, nz = self.nx, self.ny, self.nz
        for k in range(nz):
            for j in range(ny):
                for i in range(self._us):
                    if self._bcode == _BOUNDARY_PERIODIC:
                        im = (nx - 1) if i == 0 else (i - 1)
                        self._uf[self._u_idx(i, j, k)] = 0.5 * (
                            float(u[self._cell_idx(im, j, k)]) + float(u[self._cell_idx(i, j, k)])
                        )
                    elif i == 0:
                        self._uf[self._u_idx(0, j, k)] = (
                            self._inflow_u_at(j, k) if self._bcode == _BOUNDARY_CHANNEL else 0.0
                        )
                    elif i == nx:
                        self._uf[self._u_idx(nx, j, k)] = (
                            float(u[self._cell_idx(nx - 1, j, k)])
                            if self._bcode == _BOUNDARY_CHANNEL
                            else 0.0
                        )
                    else:
                        self._uf[self._u_idx(i, j, k)] = 0.5 * (
                            float(u[self._cell_idx(i - 1, j, k)]) + float(u[self._cell_idx(i, j, k)])
                        )

    def _init_v_from_cells(self, v: list[float]) -> None:
        nx, ny, nz = self.nx, self.ny, self.nz
        for k in range(nz):
            for j in range(self._vs):
                for i in range(nx):
                    if self._bcode == _BOUNDARY_PERIODIC:
                        jm = (ny - 1) if j == 0 else (j - 1)
                        self._vf[self._v_idx(i, j, k)] = 0.5 * (
                            float(v[self._cell_idx(i, jm, k)]) + float(v[self._cell_idx(i, j, k)])
                        )
                    elif j == 0 or j == ny:
                        self._vf[self._v_idx(i, j, k)] = 0.0
                    else:
                        self._vf[self._v_idx(i, j, k)] = 0.5 * (
                            float(v[self._cell_idx(i, j - 1, k)]) + float(v[self._cell_idx(i, j, k)])
                        )

    def _init_w_from_cells(self, w: list[float]) -> None:
        nx, ny, nz = self.nx, self.ny, self.nz
        for k in range(self._ws):
            for j in range(ny):
                for i in range(nx):
                    if self._bcode == _BOUNDARY_PERIODIC:
                        km = (nz - 1) if k == 0 else (k - 1)
                        self._wf[self._w_idx(i, j, k)] = 0.5 * (
                            float(w[self._cell_idx(i, j, km)]) + float(w[self._cell_idx(i, j, k)])
                        )
                    elif k == 0 or k == nz:
                        self._wf[self._w_idx(i, j, k)] = 0.0
                    else:
                        self._wf[self._w_idx(i, j, k)] = 0.5 * (
                            float(w[self._cell_idx(i, j, k - 1)]) + float(w[self._cell_idx(i, j, k)])
                        )

    def _enforce_boundary_faces(
        self, uf: array.array, vf: array.array, wf: array.array
    ) -> None:
        """Enforce normal boundary values on staggered face arrays."""
        if self._bcode == _BOUNDARY_PERIODIC:
            return
        nx, ny, nz = self.nx, self.ny, self.nz
        us = self._us
        vs = self._vs
        for k in range(nz):
            for j in range(ny):
                base = (k * ny + j) * us
                if self._bcode == _BOUNDARY_CHANNEL:
                    uf[base] = self._inflow_u_at(j, k)
                else:
                    uf[base] = 0.0
                    uf[base + nx] = 0.0
        for k in range(nz):
            base_k = k * vs * nx
            for i in range(nx):
                vf[base_k + i] = 0.0
                vf[base_k + ny * nx + i] = 0.0
        sxy = nx * ny
        for j in range(ny):
            row = j * nx
            for i in range(nx):
                wf[row + i] = 0.0
                wf[nz * sxy + row + i] = 0.0

    def _enforce_solid_faces(
        self, uf: array.array, vf: array.array, wf: array.array
    ) -> None:
        """Zero all staggered faces adjacent to any solid obstacle cell."""
        if self.solid is None:
            return
        nx, ny, nz = self.nx, self.ny, self.nz
        us = self._us
        vs = self._vs
        sxy = nx * ny
        is_periodic = self._bcode == _BOUNDARY_PERIODIC
        for k in range(nz):
            for j in range(ny):
                for i in range(nx):
                    if not self.solid[k * sxy + j * nx + i]:
                        continue
                    uf[(k * ny + j) * us + i] = 0.0
                    ip = (0 if i == nx - 1 else i + 1) if is_periodic else (i + 1)
                    uf[(k * ny + j) * us + ip] = 0.0
                    vf[(k * vs + j) * nx + i] = 0.0
                    jp = (0 if j == ny - 1 else j + 1) if is_periodic else (j + 1)
                    vf[(k * vs + jp) * nx + i] = 0.0
                    wf[(k * ny + j) * nx + i] = 0.0
                    kp = (0 if k == nz - 1 else k + 1) if is_periodic else (k + 1)
                    wf[(kp * ny + j) * nx + i] = 0.0

    def _sync_cell_arrays(self) -> None:
        """Average staggered face velocities and copy pressure into cell-centered lists."""
        nx, ny, nz = self.nx, self.ny, self.nz
        us = self._us
        vs = self._vs
        sxy = nx * ny
        is_periodic = self._bcode == _BOUNDARY_PERIODIC
        has_solid = self.solid is not None
        for k in range(nz):
            kp = (0 if k == nz - 1 else k + 1) if is_periodic else (k + 1)
            for j in range(ny):
                jp = (0 if j == ny - 1 else j + 1) if is_periodic else (j + 1)
                for i in range(nx):
                    idx = k * sxy + j * nx + i
                    if has_solid and self.solid[idx]:
                        self.u[idx] = 0.0
                        self.v[idx] = 0.0
                        self.w[idx] = 0.0
                        self.p[idx] = 0.0
                        continue
                    ip = (0 if i == nx - 1 else i + 1) if is_periodic else (i + 1)
                    u_b = (k * ny + j) * us
                    self.u[idx] = 0.5 * (self._uf[u_b + i] + self._uf[u_b + ip])
                    self.v[idx] = 0.5 * (
                        self._vf[(k * vs + j) * nx + i] + self._vf[(k * vs + jp) * nx + i]
                    )
                    self.w[idx] = 0.5 * (
                        self._wf[(k * ny + j) * nx + i] + self._wf[(kp * ny + j) * nx + i]
                    )
                    self.p[idx] = self._p[idx]

    @property
    def u_face(self) -> list[float]:
        """Copy of staggered x-face velocity buffer."""
        return list(self._uf)

    @property
    def v_face(self) -> list[float]:
        """Copy of staggered y-face velocity buffer."""
        return list(self._vf)

    @property
    def w_face(self) -> list[float]:
        """Copy of staggered z-face velocity buffer."""
        return list(self._wf)

    def _u_at_ext(self, uf: array.array, i: int, j: int, k: int) -> float:
        """Sample x-velocity with domain boundary conditions (ghosts for walls/channel)."""
        nx, ny, nz = self.nx, self.ny, self.nz
        if self._bcode == _BOUNDARY_PERIODIC:
            ii = (nx - 1) if i < 0 else (0 if i >= nx else i)
            jj = (ny - 1) if j < 0 else (0 if j >= ny else j)
            kk = (nz - 1) if k < 0 else (0 if k >= nz else k)
            return uf[(kk * ny + jj) * nx + ii]
        ii = 0 if i < 0 else (nx if i > nx else i)
        if j < 0:
            return -uf[(max(0, min(nz - 1, k)) * ny) * self._us + ii]
        if j >= ny:
            u_top = self.lid_velocity if self._bcode == _BOUNDARY_CAVITY else 0.0
            return 2.0 * u_top - uf[(max(0, min(nz - 1, k)) * ny + (ny - 1)) * self._us + ii]
        if k < 0:
            return -uf[j * self._us + ii]
        if k >= nz:
            return -uf[((nz - 1) * ny + j) * self._us + ii]
        return uf[(k * ny + j) * self._us + ii]

    def _v_at_ext(self, vf: array.array, i: int, j: int, k: int) -> float:
        """Sample y-velocity with domain boundary conditions."""
        nx, ny, nz = self.nx, self.ny, self.nz
        if self._bcode == _BOUNDARY_PERIODIC:
            ii = (nx - 1) if i < 0 else (0 if i >= nx else i)
            jj = (ny - 1) if j < 0 else (0 if j >= ny else j)
            kk = (nz - 1) if k < 0 else (0 if k >= nz else k)
            return vf[(kk * ny + jj) * nx + ii]
        jj = 0 if j < 0 else (ny if j > ny else j)
        kk = 0 if k < 0 else (nz - 1 if k >= nz else k)
        if i < 0:
            return -vf[(kk * self._vs + jj) * nx]
        if i >= nx:
            if self._bcode == _BOUNDARY_CHANNEL:
                return vf[(kk * self._vs + jj) * nx + (nx - 1)]
            return -vf[(kk * self._vs + jj) * nx + (nx - 1)]
        if k < 0:
            return -vf[jj * nx + i]
        if k >= nz:
            return -vf[((nz - 1) * self._vs + jj) * nx + i]
        return vf[(k * self._vs + jj) * nx + i]

    def _w_at_ext(self, wf: array.array, i: int, j: int, k: int) -> float:
        """Sample z-velocity with domain boundary conditions."""
        nx, ny, nz = self.nx, self.ny, self.nz
        if self._bcode == _BOUNDARY_PERIODIC:
            ii = (nx - 1) if i < 0 else (0 if i >= nx else i)
            jj = (ny - 1) if j < 0 else (0 if j >= ny else j)
            kk = (nz - 1) if k < 0 else (0 if k >= nz else k)
            return wf[(kk * ny + jj) * nx + ii]
        kk = 0 if k < 0 else (nz if k > nz else k)
        jj = 0 if j < 0 else (ny - 1 if j >= ny else j)
        if i < 0:
            return -wf[(kk * ny + jj) * nx]
        if i >= nx:
            if self._bcode == _BOUNDARY_CHANNEL:
                return wf[(kk * ny + jj) * nx + (nx - 1)]
            return -wf[(kk * ny + jj) * nx + (nx - 1)]
        if j < 0:
            return -wf[(kk * ny) * nx + i]
        if j >= ny:
            return -wf[(kk * ny + (ny - 1)) * nx + i]
        return wf[(kk * ny + j) * nx + i]

    def _cell_prim_vel(self, i: int, j: int, k: int) -> tuple[float, float, float]:
        """Return cell-centered velocity with ghost reflection on no-slip walls."""
        nx, ny, nz = self.nx, self.ny, self.nz
        sxy = nx * ny
        if self._bcode == _BOUNDARY_PERIODIC:
            ii = (nx - 1) if i < 0 else (0 if i >= nx else i)
            jj = (ny - 1) if j < 0 else (0 if j >= ny else j)
            kk = (nz - 1) if k < 0 else (0 if k >= nz else k)
            idx = kk * sxy + jj * nx + ii
            return (self.u[idx], self.v[idx], self.w[idx])
        sgn_u = 1.0
        sgn_v = 1.0
        sgn_w = 1.0
        u_lid_shift = 0.0
        ii, jj, kk = i, j, k
        if ii < 0:
            ii = 0
            if self._bcode == _BOUNDARY_CHANNEL:
                return (2.0 * self._inflow_u_at(max(0, min(ny - 1, jj)), max(0, min(nz - 1, kk))) - self.u[max(0, min(nz - 1, kk)) * sxy + max(0, min(ny - 1, jj)) * nx], -self.v[max(0, min(nz - 1, kk)) * sxy + max(0, min(ny - 1, jj)) * nx], -self.w[max(0, min(nz - 1, kk)) * sxy + max(0, min(ny - 1, jj)) * nx])
            sgn_u = sgn_v = sgn_w = -1.0
        elif ii >= nx:
            ii = nx - 1
            if self._bcode == _BOUNDARY_CHANNEL:
                jj_c = max(0, min(ny - 1, jj))
                kk_c = max(0, min(nz - 1, kk))
                idx = kk_c * sxy + jj_c * nx + ii
                return (self.u[idx], self.v[idx], self.w[idx])
            sgn_u = sgn_v = sgn_w = -1.0
        if jj < 0:
            jj = 0
            sgn_u = sgn_v = sgn_w = -1.0
        elif jj >= ny:
            jj = ny - 1
            u_lid_shift = 2.0 * self.lid_velocity if self._bcode == _BOUNDARY_CAVITY else 0.0
            sgn_u = sgn_v = sgn_w = -1.0
        if kk < 0:
            kk = 0
            sgn_u = sgn_v = sgn_w = -1.0
        elif kk >= nz:
            kk = nz - 1
            sgn_u = sgn_v = sgn_w = -1.0
        idx = kk * sxy + jj * nx + ii
        return (u_lid_shift + sgn_u * self.u[idx], sgn_v * self.v[idx], sgn_w * self.w[idx])

    def _compute_rhs_3d(
        self,
        uf: array.array,
        vf: array.array,
        wf: array.array,
        t: float,
    ) -> tuple[array.array, array.array, array.array]:
        """Compute explicit advection + diffusion (+ forcing) RHS on staggered 3D faces."""
        nx, ny, nz = self.nx, self.ny, self.nz
        dx, dy, dz = self.dx, self.dy, self.dz
        inv_dx = 1.0 / dx
        inv_dy = 1.0 / dy
        inv_dz = 1.0 / dz
        inv_dx2 = inv_dx * inv_dx
        inv_dy2 = inv_dy * inv_dy
        inv_dz2 = inv_dz * inv_dz
        nu = self.nu
        use_eddy = self.turbulence_model != "laminar"
        nu_t = self.nu_t
        sxy = nx * ny
        nx_m1 = nx - 1
        ny_m1 = ny - 1
        nz_m1 = nz - 1
        is_periodic = self._bcode == _BOUNDARY_PERIODIC
        is_channel = self._bcode == _BOUNDARY_CHANNEL
        has_solid = self.solid is not None
        solid = self.solid
        us = self._us
        vs = self._vs
        forcing = self.forcing

        def _nut_c(ci: int, cj: int, ck: int) -> float:
            if not use_eddy:
                return 0.0
            if is_periodic:
                ii = nx_m1 if ci < 0 else (0 if ci >= nx else ci)
                jj = ny_m1 if cj < 0 else (0 if cj >= ny else cj)
                kk = nz_m1 if ck < 0 else (0 if ck >= nz else ck)
                return nu_t[kk * sxy + jj * nx + ii]
            ii = 0 if ci < 0 else (nx_m1 if ci >= nx else ci)
            jj = 0 if cj < 0 else (ny_m1 if cj >= ny else cj)
            kk = 0 if ck < 0 else (nz_m1 if ck >= nz else ck)
            idx = kk * sxy + jj * nx + ii
            if has_solid and solid[idx]:
                return 0.0
            return nu_t[idx]

        ru = array.array("d", [0.0] * len(uf))
        rv = array.array("d", [0.0] * len(vf))
        rw = array.array("d", [0.0] * len(wf))

        # u-momentum faces
        i_lo = 0 if is_periodic else 1
        i_hi = nx if is_periodic else (nx + 1 if is_channel else nx)
        for k in range(nz):
            for j in range(ny):
                for i in range(i_lo, i_hi):
                    if has_solid:
                        il = (nx_m1 if i == 0 else i - 1) if is_periodic else (i - 1)
                        ir = i if i < nx else (0 if is_periodic else nx_m1)
                        if solid[k * sxy + j * nx + il] or (
                            i < nx and solid[k * sxy + j * nx + ir]
                        ):
                            continue
                    uidx = (k * ny + j) * us + i
                    uc = uf[uidx]
                    if is_channel and i == nx:
                        # Convective outflow du/dt + max(u, 0) du/dx = 0
                        um = uf[uidx - 1]
                        ru[uidx] = -max(uc, 0.0) * (uc - um) * inv_dx
                        continue
                    ul = self._u_at_ext(uf, i - 1, j, k)
                    ur = self._u_at_ext(uf, i + 1, j, k)
                    ud = self._u_at_ext(uf, i, j - 1, k)
                    uu = self._u_at_ext(uf, i, j + 1, k)
                    ub = self._u_at_ext(uf, i, j, k - 1)
                    uf_p = self._u_at_ext(uf, i, j, k + 1)

                    im_c = (nx_m1 if i == 0 else i - 1) if is_periodic else (i - 1)
                    ir_c = i if i < nx else 0
                    vc = 0.25 * (
                        self._v_at_ext(vf, im_c, j, k)
                        + self._v_at_ext(vf, ir_c, j, k)
                        + self._v_at_ext(vf, im_c, j + 1, k)
                        + self._v_at_ext(vf, ir_c, j + 1, k)
                    )
                    wc = 0.25 * (
                        self._w_at_ext(wf, im_c, j, k)
                        + self._w_at_ext(wf, ir_c, j, k)
                        + self._w_at_ext(wf, im_c, j, k + 1)
                        + self._w_at_ext(wf, ir_c, j, k + 1)
                    )
                    du_dx = (ur - ul) * (0.5 * inv_dx)
                    du_dy = (uu - ud) * (0.5 * inv_dy)
                    du_dz = (uf_p - ub) * (0.5 * inv_dz)
                    adv = -(uc * du_dx + vc * du_dy + wc * du_dz)

                    if use_eddy:
                        nu_e = nu + _nut_c(ir_c, j, k)
                        nu_w = nu + _nut_c(im_c, j, k)
                        nu_n = nu + 0.25 * (
                            _nut_c(im_c, j, k)
                            + _nut_c(ir_c, j, k)
                            + _nut_c(im_c, j + 1, k)
                            + _nut_c(ir_c, j + 1, k)
                        )
                        nu_s = nu + 0.25 * (
                            _nut_c(im_c, j, k)
                            + _nut_c(ir_c, j, k)
                            + _nut_c(im_c, j - 1, k)
                            + _nut_c(ir_c, j - 1, k)
                        )
                        nu_f = nu + 0.25 * (
                            _nut_c(im_c, j, k)
                            + _nut_c(ir_c, j, k)
                            + _nut_c(im_c, j, k + 1)
                            + _nut_c(ir_c, j, k + 1)
                        )
                        nu_b = nu + 0.25 * (
                            _nut_c(im_c, j, k)
                            + _nut_c(ir_c, j, k)
                            + _nut_c(im_c, j, k - 1)
                            + _nut_c(ir_c, j, k - 1)
                        )
                        diff = (
                            (nu_e * (ur - uc) - nu_w * (uc - ul)) * inv_dx2
                            + (nu_n * (uu - uc) - nu_s * (uc - ud)) * inv_dy2
                            + (nu_f * (uf_p - uc) - nu_b * (uc - ub)) * inv_dz2
                        )
                    else:
                        diff = nu * (
                            (ur - 2.0 * uc + ul) * inv_dx2
                            + (uu - 2.0 * uc + ud) * inv_dy2
                            + (uf_p - 2.0 * uc + ub) * inv_dz2
                        )
                    fx = 0.0
                    if forcing is not None:
                        fx = float(forcing(i * dx, (j + 0.5) * dy, (k + 0.5) * dz, t)[0])
                    ru[uidx] = adv + diff + fx

        # v-momentum faces
        j_lo = 0 if is_periodic else 1
        j_hi = ny
        for k in range(nz):
            for j in range(j_lo, j_hi):
                for i in range(nx):
                    if has_solid:
                        jd = (ny_m1 if j == 0 else j - 1) if is_periodic else (j - 1)
                        if solid[k * sxy + jd * nx + i] or solid[k * sxy + j * nx + i]:
                            continue
                    vidx = (k * vs + j) * nx + i
                    vc = vf[vidx]
                    vl = self._v_at_ext(vf, i - 1, j, k)
                    vr = self._v_at_ext(vf, i + 1, j, k)
                    vd = self._v_at_ext(vf, i, j - 1, k)
                    vu = self._v_at_ext(vf, i, j + 1, k)
                    vb = self._v_at_ext(vf, i, j, k - 1)
                    vf_p = self._v_at_ext(vf, i, j, k + 1)

                    jm_c = (ny_m1 if j == 0 else j - 1) if is_periodic else (j - 1)
                    uc = 0.25 * (
                        self._u_at_ext(uf, i, jm_c, k)
                        + self._u_at_ext(uf, i + 1, jm_c, k)
                        + self._u_at_ext(uf, i, j, k)
                        + self._u_at_ext(uf, i + 1, j, k)
                    )
                    wc = 0.25 * (
                        self._w_at_ext(wf, i, jm_c, k)
                        + self._w_at_ext(wf, i, j, k)
                        + self._w_at_ext(wf, i, jm_c, k + 1)
                        + self._w_at_ext(wf, i, j, k + 1)
                    )
                    dv_dx = (vr - vl) * (0.5 * inv_dx)
                    dv_dy = (vu - vd) * (0.5 * inv_dy)
                    dv_dz = (vf_p - vb) * (0.5 * inv_dz)
                    adv = -(uc * dv_dx + vc * dv_dy + wc * dv_dz)

                    if use_eddy:
                        nu_n = nu + _nut_c(i, j, k)
                        nu_s = nu + _nut_c(i, jm_c, k)
                        nu_e = nu + 0.25 * (
                            _nut_c(i, jm_c, k)
                            + _nut_c(i, j, k)
                            + _nut_c(i + 1, jm_c, k)
                            + _nut_c(i + 1, j, k)
                        )
                        nu_w = nu + 0.25 * (
                            _nut_c(i, jm_c, k)
                            + _nut_c(i, j, k)
                            + _nut_c(i - 1, jm_c, k)
                            + _nut_c(i - 1, j, k)
                        )
                        nu_f = nu + 0.25 * (
                            _nut_c(i, jm_c, k)
                            + _nut_c(i, j, k)
                            + _nut_c(i, jm_c, k + 1)
                            + _nut_c(i, j, k + 1)
                        )
                        nu_b = nu + 0.25 * (
                            _nut_c(i, jm_c, k)
                            + _nut_c(i, j, k)
                            + _nut_c(i, jm_c, k - 1)
                            + _nut_c(i, j, k - 1)
                        )
                        diff = (
                            (nu_e * (vr - vc) - nu_w * (vc - vl)) * inv_dx2
                            + (nu_n * (vu - vc) - nu_s * (vc - vd)) * inv_dy2
                            + (nu_f * (vf_p - vc) - nu_b * (vc - vb)) * inv_dz2
                        )
                    else:
                        diff = nu * (
                            (vr - 2.0 * vc + vl) * inv_dx2
                            + (vu - 2.0 * vc + vd) * inv_dy2
                            + (vf_p - 2.0 * vc + vb) * inv_dz2
                        )
                    fy = 0.0
                    if forcing is not None:
                        fy = float(forcing((i + 0.5) * dx, j * dy, (k + 0.5) * dz, t)[1])
                    rv[vidx] = adv + diff + fy

        # w-momentum faces
        k_lo = 0 if is_periodic else 1
        k_hi = nz
        for k in range(k_lo, k_hi):
            for j in range(ny):
                for i in range(nx):
                    if has_solid:
                        kb = (nz_m1 if k == 0 else k - 1) if is_periodic else (k - 1)
                        if solid[kb * sxy + j * nx + i] or solid[k * sxy + j * nx + i]:
                            continue
                    widx = (k * ny + j) * nx + i
                    wc = wf[widx]
                    wl = self._w_at_ext(wf, i - 1, j, k)
                    wr = self._w_at_ext(wf, i + 1, j, k)
                    wd = self._w_at_ext(wf, i, j - 1, k)
                    wu = self._w_at_ext(wf, i, j + 1, k)
                    wb = self._w_at_ext(wf, i, j, k - 1)
                    wf_p = self._w_at_ext(wf, i, j, k + 1)

                    km_c = (nz_m1 if k == 0 else k - 1) if is_periodic else (k - 1)
                    uc = 0.25 * (
                        self._u_at_ext(uf, i, j, km_c)
                        + self._u_at_ext(uf, i + 1, j, km_c)
                        + self._u_at_ext(uf, i, j, k)
                        + self._u_at_ext(uf, i + 1, j, k)
                    )
                    vc = 0.25 * (
                        self._v_at_ext(vf, i, j, km_c)
                        + self._v_at_ext(vf, i, j + 1, km_c)
                        + self._v_at_ext(vf, i, j, k)
                        + self._v_at_ext(vf, i, j + 1, k)
                    )
                    dw_dx = (wr - wl) * (0.5 * inv_dx)
                    dw_dy = (wu - wd) * (0.5 * inv_dy)
                    dw_dz = (wf_p - wb) * (0.5 * inv_dz)
                    adv = -(uc * dw_dx + vc * dw_dy + wc * dw_dz)

                    if use_eddy:
                        nu_f = nu + _nut_c(i, j, k)
                        nu_b = nu + _nut_c(i, j, km_c)
                        nu_e = nu + 0.25 * (
                            _nut_c(i, j, km_c)
                            + _nut_c(i, j, k)
                            + _nut_c(i + 1, j, km_c)
                            + _nut_c(i + 1, j, k)
                        )
                        nu_w = nu + 0.25 * (
                            _nut_c(i, j, km_c)
                            + _nut_c(i, j, k)
                            + _nut_c(i - 1, j, km_c)
                            + _nut_c(i - 1, j, k)
                        )
                        nu_n = nu + 0.25 * (
                            _nut_c(i, j, km_c)
                            + _nut_c(i, j, k)
                            + _nut_c(i, j + 1, km_c)
                            + _nut_c(i, j + 1, k)
                        )
                        nu_s = nu + 0.25 * (
                            _nut_c(i, j, km_c)
                            + _nut_c(i, j, k)
                            + _nut_c(i, j - 1, km_c)
                            + _nut_c(i, j - 1, k)
                        )
                        diff = (
                            (nu_e * (wr - wc) - nu_w * (wc - wl)) * inv_dx2
                            + (nu_n * (wu - wc) - nu_s * (wc - wd)) * inv_dy2
                            + (nu_f * (wf_p - wc) - nu_b * (wc - wb)) * inv_dz2
                        )
                    else:
                        diff = nu * (
                            (wr - 2.0 * wc + wl) * inv_dx2
                            + (wu - 2.0 * wc + wd) * inv_dy2
                            + (wf_p - 2.0 * wc + wb) * inv_dz2
                        )
                    fz = 0.0
                    if forcing is not None:
                        fz = float(forcing((i + 0.5) * dx, (j + 0.5) * dy, k * dz, t)[2])
                    rw[widx] = adv + diff + fz

        return (ru, rv, rw)

    def _project_3d(
        self,
        dt: float,
        uf: array.array,
        vf: array.array,
        wf: array.array,
    ) -> list[float]:
        """Project staggered 3D face velocity onto the divergence-free subspace."""
        nx, ny, nz = self.nx, self.ny, self.nz
        dx, dy, dz = self.dx, self.dy, self.dz
        inv_dx = 1.0 / dx
        inv_dy = 1.0 / dy
        inv_dz = 1.0 / dz
        scale = -self.rho / dt
        sxy = nx * ny
        us = self._us
        vs = self._vs
        is_periodic = self._bcode == _BOUNDARY_PERIODIC
        is_channel = self._bcode == _BOUNDARY_CHANNEL
        has_solid = self.solid is not None
        solid = self.solid

        rhs = [0.0] * (nx * ny * nz)
        for k in range(nz):
            kp = (0 if k == nz - 1 else k + 1) if is_periodic else (k + 1)
            for j in range(ny):
                jp = (0 if j == ny - 1 else j + 1) if is_periodic else (j + 1)
                for i in range(nx):
                    idx = k * sxy + j * nx + i
                    if has_solid and solid[idx]:
                        continue
                    ip = (0 if i == nx - 1 else i + 1) if is_periodic else (i + 1)
                    ub = (k * ny + j) * us
                    div = (
                        (uf[ub + ip] - uf[ub + i]) * inv_dx
                        + (vf[(k * vs + jp) * nx + i] - vf[(k * vs + j) * nx + i]) * inv_dy
                        + (wf[(kp * ny + j) * nx + i] - wf[(k * ny + j) * nx + i]) * inv_dz
                    )
                    rhs[idx] = scale * div

        if self.poisson_solver == "rbgs":
            p = _solve_poisson_rbgs_3d(
                self._bcode, nx, ny, nz, dx, dy, dz,
                self.poisson_tol, self.max_poisson_iter, solid, rhs, self.rbgs_omega,
            )
        else:
            p = _solve_poisson_pcg_3d(
                self._bcode, nx, ny, nz, dx, dy, dz,
                self.poisson_tol, self.max_poisson_iter, solid, rhs,
            )

        c_x = dt / (self.rho * dx)
        c_y = dt / (self.rho * dy)
        c_z = dt / (self.rho * dz)
        nx_m1 = nx - 1
        ny_m1 = ny - 1
        nz_m1 = nz - 1

        # Update u faces
        i_lo = 0 if is_periodic else 1
        i_hi = nx if is_periodic else (nx + 1 if is_channel else nx)
        for k in range(nz):
            for j in range(ny):
                for i in range(i_lo, i_hi):
                    il = (nx_m1 if i == 0 else i - 1) if is_periodic else (i - 1)
                    if is_channel and i == nx:
                        if has_solid and solid[k * sxy + j * nx + il]:
                            continue
                        uf[(k * ny + j) * us + nx] -= c_x * (0.0 - p[k * sxy + j * nx + il])
                        continue
                    ir = i
                    if has_solid and (
                        solid[k * sxy + j * nx + il] or solid[k * sxy + j * nx + ir]
                    ):
                        continue
                    uf[(k * ny + j) * us + i] -= c_x * (
                        p[k * sxy + j * nx + ir] - p[k * sxy + j * nx + il]
                    )

        # Update v faces
        j_lo = 0 if is_periodic else 1
        for k in range(nz):
            for j in range(j_lo, ny):
                jd = (ny_m1 if j == 0 else j - 1) if is_periodic else (j - 1)
                for i in range(nx):
                    if has_solid and (
                        solid[k * sxy + jd * nx + i] or solid[k * sxy + j * nx + i]
                    ):
                        continue
                    vf[(k * vs + j) * nx + i] -= c_y * (
                        p[k * sxy + j * nx + i] - p[k * sxy + jd * nx + i]
                    )

        # Update w faces
        k_lo = 0 if is_periodic else 1
        for k in range(k_lo, nz):
            kb = (nz_m1 if k == 0 else k - 1) if is_periodic else (k - 1)
            for j in range(ny):
                for i in range(nx):
                    if has_solid and (
                        solid[kb * sxy + j * nx + i] or solid[k * sxy + j * nx + i]
                    ):
                        continue
                    wf[(k * ny + j) * nx + i] -= c_z * (
                        p[k * sxy + j * nx + i] - p[kb * sxy + j * nx + i]
                    )

        return p

    def _velocity_gradients(self) -> tuple[
        list[float], list[float], list[float],
        list[float], list[float], list[float],
        list[float], list[float], list[float],
    ]:
        """Compute cell-centered velocity gradient tensor components (d_i u_j)."""
        nx, ny, nz = self.nx, self.ny, self.nz
        n = nx * ny * nz
        inv_2dx = 0.5 / self.dx
        inv_2dy = 0.5 / self.dy
        inv_2dz = 0.5 / self.dz
        ux = [0.0] * n
        uy = [0.0] * n
        uz = [0.0] * n
        vx = [0.0] * n
        vy = [0.0] * n
        vz = [0.0] * n
        wx = [0.0] * n
        wy = [0.0] * n
        wz = [0.0] * n
        sxy = nx * ny
        has_solid = self.solid is not None
        for k in range(nz):
            for j in range(ny):
                for i in range(nx):
                    idx = k * sxy + j * nx + i
                    if has_solid and self.solid[idx]:
                        continue
                    um = self._cell_prim_vel(i - 1, j, k)
                    up = self._cell_prim_vel(i + 1, j, k)
                    vm = self._cell_prim_vel(i, j - 1, k)
                    vp = self._cell_prim_vel(i, j + 1, k)
                    wm = self._cell_prim_vel(i, j, k - 1)
                    wp = self._cell_prim_vel(i, j, k + 1)
                    ux[idx] = (up[0] - um[0]) * inv_2dx
                    vx[idx] = (up[1] - um[1]) * inv_2dx
                    wx[idx] = (up[2] - um[2]) * inv_2dx
                    uy[idx] = (vp[0] - vm[0]) * inv_2dy
                    vy[idx] = (vp[1] - vm[1]) * inv_2dy
                    wy[idx] = (vp[2] - vm[2]) * inv_2dy
                    uz[idx] = (wp[0] - wm[0]) * inv_2dz
                    vz[idx] = (wp[1] - wm[1]) * inv_2dz
                    wz[idx] = (wp[2] - wm[2]) * inv_2dz
        return (ux, uy, uz, vx, vy, vz, wx, wy, wz)

    def strain_rate_magnitude(self) -> list[float]:
        """Return cell-centered strain-rate magnitude |S| = sqrt(2 S_ij S_ij)."""
        ux, uy, uz, vx, vy, vz, wx, wy, wz = self._velocity_gradients()
        n = self.nx * self.ny * self.nz
        out = [0.0] * n
        for idx in range(n):
            s_xx = ux[idx]
            s_yy = vy[idx]
            s_zz = wz[idx]
            s_xy = 0.5 * (uy[idx] + vx[idx])
            s_xz = 0.5 * (uz[idx] + wx[idx])
            s_yz = 0.5 * (vz[idx] + wy[idx])
            out[idx] = math.sqrt(
                2.0 * (s_xx * s_xx + s_yy * s_yy + s_zz * s_zz)
                + 4.0 * (s_xy * s_xy + s_xz * s_xz + s_yz * s_yz)
            )
        return out

    def vorticity(self) -> tuple[list[float], list[float], list[float]]:
        """Return cell-centered vorticity vector (omega_x, omega_y, omega_z)."""
        _, uy, uz, vx, _, vz, wx, wy, _ = self._velocity_gradients()
        n = self.nx * self.ny * self.nz
        ox = [wy[i] - vz[i] for i in range(n)]
        oy = [uz[i] - wx[i] for i in range(n)]
        oz = [vx[i] - uy[i] for i in range(n)]
        return (ox, oy, oz)

    def vorticity_magnitude(self) -> list[float]:
        """Return cell-centered vorticity magnitude ||curl(u)||."""
        ox, oy, oz = self.vorticity()
        return [
            math.sqrt(ox[i] * ox[i] + oy[i] * oy[i] + oz[i] * oz[i])
            for i in range(len(ox))
        ]

    def q_criterion(self) -> list[float]:
        """Return cell-centered Q-criterion = 0.5 * (||Omega||^2 - ||S||^2)."""
        ux, uy, uz, vx, vy, vz, wx, wy, wz = self._velocity_gradients()
        n = self.nx * self.ny * self.nz
        out = [0.0] * n
        for idx in range(n):
            s_xx = ux[idx]
            s_yy = vy[idx]
            s_zz = wz[idx]
            s_xy = 0.5 * (uy[idx] + vx[idx])
            s_xz = 0.5 * (uz[idx] + wx[idx])
            s_yz = 0.5 * (vz[idx] + wy[idx])
            s_sq = (
                s_xx * s_xx + s_yy * s_yy + s_zz * s_zz
                + 2.0 * (s_xy * s_xy + s_xz * s_xz + s_yz * s_yz)
            )
            o_xy = 0.5 * (uy[idx] - vx[idx])
            o_xz = 0.5 * (uz[idx] - wx[idx])
            o_yz = 0.5 * (vz[idx] - wy[idx])
            o_sq = 2.0 * (o_xy * o_xy + o_xz * o_xz + o_yz * o_yz)
            out[idx] = 0.5 * (o_sq - s_sq)
        return out

    def _update_wall_shear_and_viscosity(self) -> None:
        """Compute log-law wall shear stress on all 6 domain walls."""
        nx, ny, nz = self.nx, self.ny, self.nz
        nu, rho = self.nu, self.rho
        sxy = nx * ny
        tau_bot = self.wall_shear_stress["bottom"]
        tau_top = self.wall_shear_stress["top"]
        tau_left = self.wall_shear_stress["left"]
        tau_right = self.wall_shear_stress["right"]
        tau_back = self.wall_shear_stress["back"]
        tau_front = self.wall_shear_stress["front"]
        if self._bcode == _BOUNDARY_PERIODIC:
            for m in range(len(tau_bot)):
                tau_bot[m] = tau_top[m] = 0.0
            for m in range(len(tau_left)):
                tau_left[m] = tau_right[m] = 0.0
            for m in range(len(tau_back)):
                tau_back[m] = tau_front[m] = 0.0
            return

        use_wf = self.wall_function and self.turbulence_model != "laminar"

        def _eval_tau(u_tan: float, y_w: float) -> float:
            if u_tan <= 1e-15:
                return 0.0
            if use_wf:
                _, u_tau, _ = launder_spalding_yplus(u_tan, y_w, nu)
                return rho * u_tau * u_tau
            return rho * nu * u_tan / y_w

        yw_y = 0.5 * self.dy
        yw_x = 0.5 * self.dx
        yw_z = 0.5 * self.dz
        u_lid = self.lid_velocity if self._bcode == _BOUNDARY_CAVITY else 0.0

        for k in range(nz):
            for i in range(nx):
                ib = k * sxy + i
                it = k * sxy + (ny - 1) * nx + i
                ub = math.hypot(self.u[ib], self.w[ib])
                ut = math.hypot(u_lid - self.u[it], self.w[it])
                tau_bot[k * nx + i] = _eval_tau(ub, yw_y)
                tau_top[k * nx + i] = _eval_tau(ut, yw_y)
        for k in range(nz):
            for j in range(ny):
                il = k * sxy + j * nx
                ir = il + (nx - 1)
                if self._bcode == _BOUNDARY_CAVITY:
                    tau_left[k * ny + j] = _eval_tau(math.hypot(self.v[il], self.w[il]), yw_x)
                    tau_right[k * ny + j] = _eval_tau(math.hypot(self.v[ir], self.w[ir]), yw_x)
                else:
                    tau_left[k * ny + j] = 0.0
                    tau_right[k * ny + j] = 0.0
        for j in range(ny):
            for i in range(nx):
                ik0 = j * nx + i
                ik1 = (nz - 1) * sxy + j * nx + i
                tau_back[j * nx + i] = _eval_tau(math.hypot(self.u[ik0], self.v[ik0]), yw_z)
                tau_front[j * nx + i] = _eval_tau(math.hypot(self.u[ik1], self.v[ik1]), yw_z)

    def _update_smagorinsky_nu_t(self) -> None:
        """Compute 3D Smagorinsky LES eddy viscosity with Van Driest wall damping."""
        nx, ny, nz = self.nx, self.ny, self.nz
        s_mag = self.strain_rate_magnitude()
        delta = (self.dx * self.dy * self.dz) ** (1.0 / 3.0)
        cs_delta = self.smagorinsky_cs * delta
        nu_cap = self.nu * self.max_eddy_viscosity_ratio
        sxy = nx * ny
        has_solid = self.solid is not None
        if self._bcode == _BOUNDARY_PERIODIC and not has_solid:
            c2 = cs_delta * cs_delta
            for idx in range(nx * ny * nz):
                self.nu_t[idx] = min(nu_cap, max(0.0, c2 * s_mag[idx]))
            return

        tau_bot = self.wall_shear_stress["bottom"]
        tau_top = self.wall_shear_stress["top"]
        tau_left = self.wall_shear_stress["left"]
        tau_right = self.wall_shear_stress["right"]
        tau_back = self.wall_shear_stress["back"]
        tau_front = self.wall_shear_stress["front"]
        inv_nu = 1.0 / self.nu
        inv_rho = 1.0 / self.rho
        for k in range(nz):
            zc = (k + 0.5) * self.dz
            for j in range(ny):
                yc = (j + 0.5) * self.dy
                for i in range(nx):
                    idx = k * sxy + j * nx + i
                    if has_solid and self.solid[idx]:
                        self.nu_t[idx] = 0.0
                        continue
                    d_w = self._wall_dist[idx]
                    if self._bcode == _BOUNDARY_PERIODIC:
                        u_tau = math.sqrt(max(0.0, self.nu * s_mag[idx]))
                    else:
                        xc = (i + 0.5) * self.dx
                        pairs = [
                            (yc, tau_bot[k * nx + i]),
                            (self.Ly - yc, tau_top[k * nx + i]),
                            (zc, tau_back[j * nx + i]),
                            (self.Lz - zc, tau_front[j * nx + i]),
                        ]
                        if self._bcode == _BOUNDARY_CAVITY:
                            pairs.append((xc, tau_left[k * ny + j]))
                            pairs.append((self.Lx - xc, tau_right[k * ny + j]))
                        tau_near = min(pairs, key=lambda pair: pair[0])[1]
                        u_tau = math.sqrt(max(0.0, tau_near * inv_rho))
                        if u_tau <= 1e-15:
                            u_tau = math.sqrt(max(0.0, self.nu * s_mag[idx]))
                    y_plus = d_w * u_tau * inv_nu
                    damp = van_driest_damping(y_plus, self.van_driest_a_plus)
                    l_s = cs_delta * damp
                    self.nu_t[idx] = min(nu_cap, max(0.0, l_s * l_s * s_mag[idx]))

    def _refresh_sst_nu_t(self) -> None:
        """Update nu_t and Menter SST blending functions F1, F2 in 3D."""
        nx, ny, nz = self.nx, self.ny, self.nz
        s_mag = self.strain_rate_magnitude()
        inv_2dx = 0.5 / self.dx
        inv_2dy = 0.5 / self.dy
        inv_2dz = 0.5 / self.dz
        sxy = nx * ny
        nx_m1 = nx - 1
        ny_m1 = ny - 1
        nz_m1 = nz - 1
        is_periodic = self._bcode == _BOUNDARY_PERIODIC
        has_solid = self.solid is not None
        nu_cap = self.nu * self.max_eddy_viscosity_ratio

        for k in range(nz):
            km = (nz_m1 if k == 0 else k - 1) if is_periodic else max(0, k - 1)
            kp = (0 if k == nz_m1 else k + 1) if is_periodic else min(nz_m1, k + 1)
            for j in range(ny):
                jm = (ny_m1 if j == 0 else j - 1) if is_periodic else max(0, j - 1)
                jp = (0 if j == ny_m1 else j + 1) if is_periodic else min(ny_m1, j + 1)
                for i in range(nx):
                    idx = k * sxy + j * nx + i
                    if has_solid and self.solid[idx]:
                        self.nu_t[idx] = 0.0
                        self.sst_f1[idx] = 1.0
                        self.sst_f2[idx] = 1.0
                        continue
                    im = (nx_m1 if i == 0 else i - 1) if is_periodic else max(0, i - 1)
                    ip = (0 if i == nx_m1 else i + 1) if is_periodic else min(nx_m1, i + 1)
                    gkx = (self.k_field[k * sxy + j * nx + ip] - self.k_field[k * sxy + j * nx + im]) * inv_2dx
                    gky = (self.k_field[k * sxy + jp * nx + i] - self.k_field[k * sxy + jm * nx + i]) * inv_2dy
                    gkz = (self.k_field[kp * sxy + j * nx + i] - self.k_field[km * sxy + j * nx + i]) * inv_2dz
                    gwx = (self.omega_field[k * sxy + j * nx + ip] - self.omega_field[k * sxy + j * nx + im]) * inv_2dx
                    gwy = (self.omega_field[k * sxy + jp * nx + i] - self.omega_field[k * sxy + jm * nx + i]) * inv_2dy
                    gwz = (self.omega_field[kp * sxy + j * nx + i] - self.omega_field[km * sxy + j * nx + i]) * inv_2dz
                    gkgw = gkx * gwx + gky * gwy + gkz * gwz
                    f1, f2, _ = sst_blending(
                        self.k_field[idx], self.omega_field[idx], self._wall_dist[idx], self.nu, gkgw
                    )
                    self.sst_f1[idx] = f1
                    self.sst_f2[idx] = f2
                    nut = sst_eddy_viscosity(self.k_field[idx], self.omega_field[idx], s_mag[idx], f2)
                    self.nu_t[idx] = min(nu_cap, max(0.0, nut))

    def _scalar_adv_diff_3d(
        self,
        phi: list[float],
        sigma: list[float],
        bc_wall: float | None,
    ) -> list[float]:
        """Compute 3D upwind advection + variable-diffusivity Laplacian for scalar transport."""
        nx, ny, nz = self.nx, self.ny, self.nz
        n = nx * ny * nz
        inv_dx = 1.0 / self.dx
        inv_dy = 1.0 / self.dy
        inv_dz = 1.0 / self.dz
        inv_dx2 = inv_dx * inv_dx
        inv_dy2 = inv_dy * inv_dy
        inv_dz2 = inv_dz * inv_dz
        sxy = nx * ny
        nx_m1 = nx - 1
        ny_m1 = ny - 1
        nz_m1 = nz - 1
        is_periodic = self._bcode == _BOUNDARY_PERIODIC
        is_channel = self._bcode == _BOUNDARY_CHANNEL
        has_solid = self.solid is not None
        out = [0.0] * n
        nu = self.nu

        for k in range(nz):
            km = (nz_m1 if k == 0 else k - 1) if is_periodic else (k - 1)
            kp = (0 if k == nz_m1 else k + 1) if is_periodic else (k + 1)
            for j in range(ny):
                jm = (ny_m1 if j == 0 else j - 1) if is_periodic else (j - 1)
                jp = (0 if j == ny_m1 else j + 1) if is_periodic else (j + 1)
                for i in range(nx):
                    idx = k * sxy + j * nx + i
                    if has_solid and self.solid[idx]:
                        continue
                    im = (nx_m1 if i == 0 else i - 1) if is_periodic else (i - 1)
                    ip = (0 if i == nx_m1 else i + 1) if is_periodic else (i + 1)
                    pc = phi[idx]
                    sc = nu + sigma[idx] * self.nu_t[idx]

                    def _nb(ni: int, nj: int, nk: int, is_outflow: bool = False) -> tuple[float, float]:
                        if not is_periodic:
                            if ni < 0 or ni >= nx or nj < 0 or nj >= ny or nk < 0 or nk >= nz:
                                if is_outflow:
                                    return (pc, sc)
                                if bc_wall is not None:
                                    return (bc_wall, sc)
                                return (pc, sc)
                        nidx = nk * sxy + nj * nx + ni
                        if has_solid and self.solid[nidx]:
                            return (bc_wall if bc_wall is not None else pc, sc)
                        return (phi[nidx], nu + sigma[nidx] * self.nu_t[nidx])

                    pl, sl = _nb(im, j, k, False)
                    pr, sr = _nb(ip, j, k, is_channel and i == nx_m1)
                    pd, sd = _nb(i, jm, k, False)
                    pu, su = _nb(i, jp, k, False)
                    pb, sb = _nb(i, j, km, False)
                    pf, sf = _nb(i, j, kp, False)

                    uc = self.u[idx]
                    vc = self.v[idx]
                    wc = self.w[idx]
                    adv_x = uc * ((pc - pl) if uc >= 0.0 else (pr - pc)) * inv_dx
                    adv_y = vc * ((pc - pd) if vc >= 0.0 else (pu - pc)) * inv_dy
                    adv_z = wc * ((pc - pb) if wc >= 0.0 else (pf - pc)) * inv_dz

                    diff = (
                        (0.5 * (sc + sr) * (pr - pc) - 0.5 * (sc + sl) * (pc - pl)) * inv_dx2
                        + (0.5 * (sc + su) * (pu - pc) - 0.5 * (sc + sd) * (pc - pd)) * inv_dy2
                        + (0.5 * (sc + sf) * (pf - pc) - 0.5 * (sc + sb) * (pc - pb)) * inv_dz2
                    )
                    out[idx] = diff - (adv_x + adv_y + adv_z)
        return out

    def _step_k_omega_sst(self, dt: float) -> None:
        """Advance Menter k-omega SST turbulence transport equations by one step dt."""
        nx, ny, nz = self.nx, self.ny, self.nz
        n = nx * ny * nz
        s_mag = self.strain_rate_magnitude()
        sxy = nx * ny
        nx_m1 = nx - 1
        ny_m1 = ny - 1
        nz_m1 = nz - 1
        is_periodic = self._bcode == _BOUNDARY_PERIODIC
        has_solid = self.solid is not None
        inv_2dx = 0.5 / self.dx
        inv_2dy = 0.5 / self.dy
        inv_2dz = 0.5 / self.dz

        sig_k = [self.sst_f1[i] * SST_SIGMA_K1 + (1.0 - self.sst_f1[i]) * SST_SIGMA_K2 for i in range(n)]
        sig_w = [self.sst_f1[i] * SST_SIGMA_W1 + (1.0 - self.sst_f1[i]) * SST_SIGMA_W2 for i in range(n)]
        ad_k = self._scalar_adv_diff_3d(self.k_field, sig_k, 0.0)
        ad_w = self._scalar_adv_diff_3d(self.omega_field, sig_w, None)

        k_new = list(self.k_field)
        w_new = list(self.omega_field)
        for k in range(nz):
            km = (nz_m1 if k == 0 else k - 1) if is_periodic else max(0, k - 1)
            kp = (0 if k == nz_m1 else k + 1) if is_periodic else min(nz_m1, k + 1)
            for j in range(ny):
                jm = (ny_m1 if j == 0 else j - 1) if is_periodic else max(0, j - 1)
                jp = (0 if j == ny_m1 else j + 1) if is_periodic else min(ny_m1, j + 1)
                for i in range(nx):
                    idx = k * sxy + j * nx + i
                    if has_solid and self.solid[idx]:
                        continue
                    im = (nx_m1 if i == 0 else i - 1) if is_periodic else max(0, i - 1)
                    ip = (0 if i == nx_m1 else i + 1) if is_periodic else min(nx_m1, i + 1)
                    f1 = self.sst_f1[idx]
                    kv = max(_K_FLOOR, self.k_field[idx])
                    wv = max(_OMEGA_FLOOR, self.omega_field[idx])
                    sm = s_mag[idx]
                    nut = self.nu_t[idx]
                    prod_k = min(nut * sm * sm, 10.0 * SST_BETA_STAR * kv * wv)
                    diss_k = SST_BETA_STAR * wv
                    k_n = (kv + dt * (ad_k[idx] + prod_k)) / (1.0 + dt * diss_k)

                    gamma_sst = f1 * SST_GAMMA1 + (1.0 - f1) * SST_GAMMA2
                    beta_sst = f1 * SST_BETA1 + (1.0 - f1) * SST_BETA2
                    gkx = (self.k_field[k * sxy + j * nx + ip] - self.k_field[k * sxy + j * nx + im]) * inv_2dx
                    gky = (self.k_field[k * sxy + jp * nx + i] - self.k_field[k * sxy + jm * nx + i]) * inv_2dy
                    gkz = (self.k_field[kp * sxy + j * nx + i] - self.k_field[km * sxy + j * nx + i]) * inv_2dz
                    gwx = (self.omega_field[k * sxy + j * nx + ip] - self.omega_field[k * sxy + j * nx + im]) * inv_2dx
                    gwy = (self.omega_field[k * sxy + jp * nx + i] - self.omega_field[k * sxy + jm * nx + i]) * inv_2dy
                    gwz = (self.omega_field[kp * sxy + j * nx + i] - self.omega_field[km * sxy + j * nx + i]) * inv_2dz
                    cd_kw = 2.0 * (1.0 - f1) * SST_SIGMA_W2 * (gkx * gwx + gky * gwy + gkz * gwz) / wv
                    prod_w = (gamma_sst / max(nut, 1e-16)) * prod_k if nut > 1e-16 else gamma_sst * sm * sm
                    w_n = (wv + dt * (ad_w[idx] + prod_w + max(0.0, cd_kw))) / (1.0 + dt * beta_sst * wv)
                    k_new[idx] = max(_K_FLOOR, min(1e6, k_n))
                    w_new[idx] = max(_OMEGA_FLOOR, min(1e8, w_n))

        self.k_field = k_new
        self.omega_field = w_new

    def _step_once(self, dt: float) -> None:
        """Advance one two-stage Heun (SSP-RK2) Chorin projection step."""
        ru1, rv1, rw1 = self._compute_rhs_3d(self._uf, self._vf, self._wf, self.t)
        u1 = array.array("d", (self._uf[m] + dt * ru1[m] for m in range(len(self._uf))))
        v1 = array.array("d", (self._vf[m] + dt * rv1[m] for m in range(len(self._vf))))
        w1 = array.array("d", (self._wf[m] + dt * rw1[m] for m in range(len(self._wf))))
        self._enforce_boundary_faces(u1, v1, w1)
        if self.solid is not None:
            self._enforce_solid_faces(u1, v1, w1)
        p1 = self._project_3d(dt, u1, v1, w1)
        self._enforce_boundary_faces(u1, v1, w1)
        if self.solid is not None:
            self._enforce_solid_faces(u1, v1, w1)

        ru2, rv2, rw2 = self._compute_rhs_3d(u1, v1, w1, self.t + dt)
        for m in range(len(self._uf)):
            self._uf[m] = 0.5 * (self._uf[m] + u1[m] + dt * ru2[m])
        for m in range(len(self._vf)):
            self._vf[m] = 0.5 * (self._vf[m] + v1[m] + dt * rv2[m])
        for m in range(len(self._wf)):
            self._wf[m] = 0.5 * (self._wf[m] + w1[m] + dt * rw2[m])
        self._enforce_boundary_faces(self._uf, self._vf, self._wf)
        if self.solid is not None:
            self._enforce_solid_faces(self._uf, self._vf, self._wf)
        p2 = self._project_3d(dt, self._uf, self._vf, self._wf)
        self._enforce_boundary_faces(self._uf, self._vf, self._wf)
        if self.solid is not None:
            self._enforce_solid_faces(self._uf, self._vf, self._wf)

        for m in range(len(self._p)):
            val = 0.5 * (p1[m] + p2[m])
            if not math.isfinite(val):  # A10.38
                raise FieldWorldError("A10.38", f"non-finite pressure at t = {self.t + dt:.6g} s")
            self._p[m] = val
        self._sync_cell_arrays()

        if self.turbulence_model != "laminar":
            self._update_wall_shear_and_viscosity()
            if self.turbulence_model == "smagorinsky_les":
                self._update_smagorinsky_nu_t()
            elif self.turbulence_model == "k_omega_sst":
                self._step_k_omega_sst(dt)
                self._refresh_sst_nu_t()

    def _check_stability(self, dt: float) -> None:
        if not math.isfinite(dt) or dt <= 0.0:  # A10.38
            raise FieldWorldError("A10.38", f"time step dt must be finite and positive (got {dt!r})")
        u_max = max((abs(v) for v in self._uf), default=0.0)
        if self._bcode == _BOUNDARY_CAVITY:
            u_max = max(u_max, abs(self.lid_velocity))
        v_max = max((abs(v) for v in self._vf), default=0.0)
        w_max = max((abs(v) for v in self._wf), default=0.0)
        cfl = dt * (u_max / self.dx + v_max / self.dy + w_max / self.dz)
        nu_eff = self.nu + (max(self.nu_t) if self.turbulence_model != "laminar" and self.nu_t else 0.0)
        visc = nu_eff * dt * (
            1.0 / (self.dx * self.dx) + 1.0 / (self.dy * self.dy) + 1.0 / (self.dz * self.dz)
        )
        if cfl > 0.95 or visc > 0.49:  # A10.38
            raise FieldWorldError(
                "A10.38",
                f"step dt = {dt:.6g} s exceeds 3D RK2 stability limit "
                f"(CFL = {cfl:.4g}, viscous number = {visc:.4g})",
            )

    def step(self, dt: float, steps: int = 1) -> None:
        """Advance the 3D incompressible flow by `steps` RK2 projection steps."""
        if steps < 0:
            raise ValueError(f"steps must be nonnegative (got {steps!r})")
        dt = float(dt)
        for _ in range(int(steps)):
            self._check_stability(dt)
            self._step_once(dt)
            self.t += dt
            self.steps += 1

    def divergence(self) -> list[float]:
        """Return discrete cell-centered divergence div(u) on the staggered MAC grid."""
        nx, ny, nz = self.nx, self.ny, self.nz
        inv_dx = 1.0 / self.dx
        inv_dy = 1.0 / self.dy
        inv_dz = 1.0 / self.dz
        us = self._us
        vs = self._vs
        sxy = nx * ny
        is_periodic = self._bcode == _BOUNDARY_PERIODIC
        has_solid = self.solid is not None
        out = [0.0] * (nx * ny * nz)
        for k in range(nz):
            kp = (0 if k == nz - 1 else k + 1) if is_periodic else (k + 1)
            for j in range(ny):
                jp = (0 if j == ny - 1 else j + 1) if is_periodic else (j + 1)
                for i in range(nx):
                    idx = k * sxy + j * nx + i
                    if has_solid and self.solid[idx]:
                        continue
                    ip = (0 if i == nx - 1 else i + 1) if is_periodic else (i + 1)
                    ub = (k * ny + j) * us
                    out[idx] = (
                        (self._uf[ub + ip] - self._uf[ub + i]) * inv_dx
                        + (self._vf[(k * vs + jp) * nx + i] - self._vf[(k * vs + j) * nx + i]) * inv_dy
                        + (self._wf[(kp * ny + j) * nx + i] - self._wf[(k * ny + j) * nx + i]) * inv_dz
                    )
        return out

    def max_divergence(self) -> float:
        """Return maximum absolute discrete divergence across all fluid cells."""
        return max((abs(v) for v in self.divergence()), default=0.0)

    def kinetic_energy(self) -> float:
        """Return total kinetic energy 0.5 * rho * integral(|u|^2 dV) on cell centers."""
        dv = self.dx * self.dy * self.dz
        s = 0.0
        for i in range(len(self.u)):
            s += self.u[i] * self.u[i] + self.v[i] * self.v[i] + self.w[i] * self.w[i]
        return 0.5 * self.rho * dv * s

    def boundary_flux(self) -> tuple[float, float]:
        """Return (inlet_flux, outlet_flux) across x = 0 and x = Lx planes."""
        if self._bcode == _BOUNDARY_PERIODIC:
            return (0.0, 0.0)
        area = self.dy * self.dz
        q_in = 0.0
        q_out = 0.0
        for k in range(self.nz):
            for j in range(self.ny):
                base = (k * self.ny + j) * self._us
                q_in += self._uf[base] * area
                q_out += self._uf[base + self.nx] * area
        return (q_in, q_out)

    def to_vtu(self, path: str | Path) -> Path:
        """Export the 3D grid and flow diagnostics to ParaView XML .vtu (VTK_HEXAHEDRON)."""
        from simulation.solvers._mesh_io import VTK_HEXAHEDRON, export_vtu_mesh

        nx, ny, nz = self.nx, self.ny, self.nz
        pnx = nx + 1
        pny = ny + 1
        vertices = [
            (i * self.dx, j * self.dy, k * self.dz)
            for k in range(nz + 1)
            for j in range(pny)
            for i in range(pnx)
        ]

        def _pid(i: int, j: int, k: int) -> int:
            return (k * pny + j) * pnx + i

        cells = []
        for k in range(nz):
            for j in range(ny):
                for i in range(nx):
                    cells.append(
                        (
                            _pid(i, j, k),
                            _pid(i + 1, j, k),
                            _pid(i + 1, j + 1, k),
                            _pid(i, j + 1, k),
                            _pid(i, j, k + 1),
                            _pid(i + 1, j, k + 1),
                            _pid(i + 1, j + 1, k + 1),
                            _pid(i, j + 1, k + 1),
                        )
                    )

        n = nx * ny * nz
        cell_data: dict[str, list] = {
            "velocity": [(self.u[i], self.v[i], self.w[i]) for i in range(n)],
            "pressure": list(self.p),
            "vorticity_magnitude": self.vorticity_magnitude(),
            "q_criterion": self.q_criterion(),
            "nu_t": list(self.nu_t),
            "solid": [float(self.solid[i]) for i in range(n)] if self.solid is not None else [0.0] * n,
        }
        if self.turbulence_model == "k_omega_sst":
            cell_data["k"] = list(self.k_field)
            cell_data["omega"] = list(self.omega_field)
            cell_data["sst_f1"] = list(self.sst_f1)
            cell_data["sst_f2"] = list(self.sst_f2)

        return export_vtu_mesh(
            vertices,
            cells,
            [VTK_HEXAHEDRON] * n,
            None,
            cell_data,
            path,
        )
