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

TURBULENCE_MODELS = ("laminar", "smagorinsky_les", "k_epsilon", "k_omega_sst")

KAPPA_VON_KARMAN = 0.41
LOG_LAW_B = 5.2
VAN_DRIEST_A_PLUS = 26.0

K_EPS_C_MU = 0.09
K_EPS_C_1E = 1.44
K_EPS_C_2E = 1.92
K_EPS_SIGMA_K = 1.0
K_EPS_SIGMA_E = 1.3

SST_BETA_STAR = 0.09
SST_A1 = 0.31
SST_SIGMA_K1 = 0.85
SST_SIGMA_K2 = 1.0
SST_SIGMA_W1 = 0.5
SST_SIGMA_W2 = 0.856
SST_BETA1 = 0.075
SST_BETA2 = 0.0828
SST_GAMMA1 = SST_BETA1 / SST_BETA_STAR - SST_SIGMA_W1 * (KAPPA_VON_KARMAN ** 2) / math.sqrt(SST_BETA_STAR)
SST_GAMMA2 = SST_BETA2 / SST_BETA_STAR - SST_SIGMA_W2 * (KAPPA_VON_KARMAN ** 2) / math.sqrt(SST_BETA_STAR)

_K_FLOOR = 1e-12
_EPS_FLOOR = 1e-12
_OMEGA_FLOOR = 1e-6
_CD_KW_FLOOR = 1e-10


def _log_law_crossover(kappa: float = KAPPA_VON_KARMAN, b_const: float = LOG_LAW_B) -> float:
    """Return the y+ intersection of u+ = y+ and u+ = (1/kappa) ln(y+) + B."""
    yp = 11.0
    inv_k = 1.0 / kappa
    for _ in range(25):
        f = inv_k * math.log(yp) + b_const - yp
        df = inv_k / yp - 1.0
        step = f / df
        yp -= step
        if abs(step) <= 1e-14 * yp:
            break
    return yp


LOG_LAW_YP_CRIT = _log_law_crossover()


def launder_spalding_yplus(
    u_tan_abs: float,
    y_wall: float,
    nu: float,
    *,
    kappa: float = KAPPA_VON_KARMAN,
    b_const: float = LOG_LAW_B,
) -> tuple[float, float, float]:
    """Solve Launder-Spalding law of the wall u+ = (1/kappa) ln(y+) + B via Newton iteration.

    Returns (y_plus, u_tau, u_plus) for tangential speed |u_t| at wall distance y_wall.
    """
    if u_tan_abs <= 1e-15 or y_wall <= 0.0 or nu <= 0.0:
        return (0.0, 0.0, 0.0)
    re_y = u_tan_abs * y_wall / nu
    yp_crit = LOG_LAW_YP_CRIT if (kappa == KAPPA_VON_KARMAN and b_const == LOG_LAW_B) else _log_law_crossover(kappa, b_const)
    if re_y <= yp_crit * yp_crit:
        yp = math.sqrt(re_y)
        return (yp, yp * nu / y_wall, yp)
    inv_k = 1.0 / kappa
    yp = max(yp_crit, 0.5 * math.sqrt(re_y))
    for _ in range(30):
        u_plus = inv_k * math.log(yp) + b_const
        g = yp * u_plus - re_y
        dg = u_plus + inv_k
        step = g / dg
        yp = max(0.5 * yp_crit, yp - step)
        if abs(step) <= 1e-13 * max(1.0, yp):
            break
    u_plus = inv_k * math.log(yp) + b_const
    u_tau = yp * nu / y_wall
    return (yp, u_tau, u_plus)


def van_driest_damping(y_plus: float, a_plus: float = VAN_DRIEST_A_PLUS) -> float:
    """Return Van Driest near-wall damping factor 1 - exp(-y+ / A+)."""
    if y_plus <= 0.0 or a_plus <= 0.0:
        return 0.0
    return 1.0 - math.exp(-y_plus / a_plus)


def sst_blending(
    k_val: float,
    omega_val: float,
    d_wall: float,
    nu: float,
    grad_k_dot_grad_w: float,
) -> tuple[float, float, float]:
    """Compute Menter k-omega SST blending functions (F1, F2, CD_kw)."""
    k_s = max(k_val, _K_FLOOR)
    w_s = max(omega_val, _OMEGA_FLOOR)
    d_s = max(d_wall, 1e-12)
    cd_kw = max(2.0 * SST_SIGMA_W2 * grad_k_dot_grad_w / w_s, _CD_KW_FLOOR)
    sqrt_k = math.sqrt(k_s)
    t1 = sqrt_k / (SST_BETA_STAR * w_s * d_s)
    t2 = 500.0 * nu / (d_s * d_s * w_s)
    t3 = 4.0 * SST_SIGMA_W2 * k_s / (cd_kw * d_s * d_s)
    arg1 = min(max(t1, t2), t3)
    a1_sq = arg1 * arg1
    f1 = math.tanh(a1_sq * a1_sq)
    arg2 = max(2.0 * t1, t2)
    f2 = math.tanh(arg2 * arg2)
    return (f1, f2, cd_kw)


def sst_eddy_viscosity(k_val: float, omega_val: float, strain_mag: float, f2: float) -> float:
    """Compute Menter k-omega SST eddy viscosity with Bradshaw limiter a1 = 0.31."""
    k_s = max(k_val, 0.0)
    w_s = max(omega_val, _OMEGA_FLOOR)
    denom = max(SST_A1 * w_s, strain_mag * f2)
    return (SST_A1 * k_s / denom) if denom > 0.0 else 0.0


def _py_apply_neg_laplacian(
    boundary: int,
    nx: int,
    ny: int,
    inv_dx2: float,
    inv_dy2: float,
    x: list[float],
    solid: list[bool] | None = None,
) -> list[float]:
    """Apply the symmetric positive semi-definite -Laplacian operator on cell centers."""
    out = [0.0] * (nx * ny)
    diag_both = 2.0 * (inv_dx2 + inv_dy2)
    nx_m1 = nx - 1
    ny_m1 = ny - 1
    if solid is not None:
        is_per = boundary == _BOUNDARY_PERIODIC
        for j in range(ny):
            row = j * nx
            jm = (j - 1) % ny if is_per else j - 1
            jp = (j + 1) % ny if is_per else j + 1
            has_jm_b = is_per or j > 0
            has_jp_b = is_per or j < ny_m1
            for i in range(nx):
                k = row + i
                if solid[k]:
                    out[k] = x[k]
                    continue
                c = x[k]
                acc = 0.0
                if is_per or i > 0:
                    im = (i - 1) % nx if is_per else i - 1
                    km = row + im
                    if not solid[km]:
                        acc += (c - x[km]) * inv_dx2
                if is_per or i < nx_m1:
                    ip = (i + 1) % nx if is_per else i + 1
                    kp = row + ip
                    if not solid[kp]:
                        acc += (c - x[kp]) * inv_dx2
                if has_jm_b:
                    kd = jm * nx + i
                    if not solid[kd]:
                        acc += (c - x[kd]) * inv_dy2
                if has_jp_b:
                    ku = jp * nx + i
                    if not solid[ku]:
                        acc += (c - x[ku]) * inv_dy2
                out[k] = acc
        return out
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
    solid: list[bool] | None = None,
) -> list[float]:
    """Pure-Python Jacobi-preconditioned Conjugate Gradient Poisson solver."""
    n = nx * ny
    inv_n = 1.0 / n
    inv_dx2 = 1.0 / (dx * dx)
    inv_dy2 = 1.0 / (dy * dy)
    is_periodic = boundary == _BOUNDARY_PERIODIC

    if solid is not None:
        fluid_indices = [k for k in range(n) if not solid[k]]
        n_fluid = len(fluid_indices)
        p = [0.0] * n
        if n_fluid == 0:
            return p
        mean_b = sum(rhs[k] for k in fluid_indices) / n_fluid
        b = [0.0] * n
        for k in fluid_indices:
            b[k] = rhs[k] - mean_b
        b_inf = max((abs(b[k]) for k in fluid_indices), default=0.0)
        if b_inf == 0.0:
            return p
        nx_m1 = nx - 1
        ny_m1 = ny - 1
        inv_diag = [0.0] * n
        for j in range(ny):
            row = j * nx
            jm = (j - 1) % ny if is_periodic else j - 1
            jp = (j + 1) % ny if is_periodic else j + 1
            has_jm_b = is_periodic or j > 0
            has_jp_b = is_periodic or j < ny_m1
            for i in range(nx):
                k = row + i
                if solid[k]:
                    inv_diag[k] = 1.0
                    continue
                diag = 0.0
                if is_periodic or i > 0:
                    im = (i - 1) % nx if is_periodic else i - 1
                    if not solid[row + im]:
                        diag += inv_dx2
                if is_periodic or i < nx_m1:
                    ip = (i + 1) % nx if is_periodic else i + 1
                    if not solid[row + ip]:
                        diag += inv_dx2
                if has_jm_b and not solid[jm * nx + i]:
                    diag += inv_dy2
                if has_jp_b and not solid[jp * nx + i]:
                    diag += inv_dy2
                inv_diag[k] = (1.0 / diag) if diag > 0.0 else 0.0

        r = list(b)
        z = [0.0] * n
        for k in fluid_indices:
            z[k] = inv_diag[k] * r[k]
        z_mean = sum(z[k] for k in fluid_indices) / n_fluid
        for k in fluid_indices:
            z[k] -= z_mean
        d = list(z)
        rz = sum(r[k] * z[k] for k in fluid_indices)

        res_target = tol * (1.0 + b_inf)
        div_target = (tol / scale_div) if scale_div > 0.0 else tol
        if div_target < res_target:
            res_target = div_target

        for _ in range(max_iter):
            if max((abs(r[k]) for k in fluid_indices), default=0.0) <= res_target:
                break
            ad = _py_apply_neg_laplacian(boundary, nx, ny, inv_dx2, inv_dy2, d, solid=solid)
            dad = sum(d[k] * ad[k] for k in fluid_indices)
            if dad <= 0.0:
                break
            alpha = rz / dad
            for k in fluid_indices:
                p[k] += alpha * d[k]
                r[k] -= alpha * ad[k]
            for k in fluid_indices:
                z[k] = inv_diag[k] * r[k]
            z_mean = sum(z[k] for k in fluid_indices) / n_fluid
            for k in fluid_indices:
                z[k] -= z_mean
            rz_new = sum(r[k] * z[k] for k in fluid_indices)
            if rz == 0.0:
                break
            beta = rz_new / rz
            for k in fluid_indices:
                d[k] = z[k] + beta * d[k]
            rz = rz_new

        p_mean = sum(p[k] for k in fluid_indices) / n_fluid
        for k in fluid_indices:
            p[k] -= p_mean
        return p

    mean_b = sum(rhs) * inv_n
    b = [val - mean_b for val in rhs]
    b_inf = max(map(abs, b), default=0.0)
    p = [0.0] * n
    if b_inf == 0.0:
        return p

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


def _py_cell_strain_mag(
    boundary: int,
    nx: int,
    ny: int,
    dx: float,
    dy: float,
    lid_u: float,
    u_c: list[float],
    v_c: list[float],
) -> list[float]:
    """Compute cell-centered strain-rate magnitude |S| = sqrt(2 S_ij S_ij)."""
    inv_2dx = 0.5 / dx
    inv_2dy = 0.5 / dy
    s_mag = [0.0] * (nx * ny)
    if boundary == _BOUNDARY_PERIODIC:
        for j in range(ny):
            row = j * nx
            row_m = ((j - 1) % ny) * nx
            row_p = ((j + 1) % ny) * nx
            for i in range(nx):
                im = (i - 1) % nx
                ip = (i + 1) % nx
                dudx = (u_c[row + ip] - u_c[row + im]) * inv_2dx
                dudy = (u_c[row_p + i] - u_c[row_m + i]) * inv_2dy
                dvdx = (v_c[row + ip] - v_c[row + im]) * inv_2dx
                dvdy = (v_c[row_p + i] - v_c[row_m + i]) * inv_2dy
                shr = dudy + dvdx
                s_mag[row + i] = math.sqrt(2.0 * (dudx * dudx + dvdy * dvdy) + shr * shr)
    else:
        for j in range(ny):
            row = j * nx
            for i in range(nx):
                k = row + i
                ul = u_c[k - 1] if i > 0 else -u_c[k]
                ur = u_c[k + 1] if i + 1 < nx else -u_c[k]
                ud = u_c[k - nx] if j > 0 else -u_c[k]
                uu = u_c[k + nx] if j + 1 < ny else (2.0 * lid_u - u_c[k])
                vl = v_c[k - 1] if i > 0 else -v_c[k]
                vr = v_c[k + 1] if i + 1 < nx else -v_c[k]
                vd = v_c[k - nx] if j > 0 else -v_c[k]
                vu = v_c[k + nx] if j + 1 < ny else -v_c[k]
                dudx = (ur - ul) * inv_2dx
                dudy = (uu - ud) * inv_2dy
                dvdx = (vr - vl) * inv_2dx
                dvdy = (vu - vd) * inv_2dy
                shr = dudy + dvdx
                s_mag[k] = math.sqrt(2.0 * (dudx * dudx + dvdy * dvdy) + shr * shr)
    return s_mag


def _py_compute_rhs_eddy(
    boundary: int,
    nx: int,
    ny: int,
    dx: float,
    dy: float,
    nu: float,
    lid_u: float,
    uf: array.array,
    vf: array.array,
    nu_t: list[float],
    fx_u: array.array | None,
    fy_v: array.array | None,
    nu_w_bottom: list[float] | None = None,
    nu_w_top: list[float] | None = None,
    nu_w_left: list[float] | None = None,
    nu_w_right: list[float] | None = None,
) -> tuple[list[float], list[float]]:
    """Compute convective, conservative variable-viscosity diffusive, and forcing accelerations."""
    inv_dx = 1.0 / dx
    inv_dy = 1.0 / dy
    inv_dx2 = inv_dx * inv_dx
    inv_dy2 = inv_dy * inv_dy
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
                nu_e = nu + nu_t[row + i]
                nu_w = nu + nu_t[row + im]
                nu_n = nu + 0.25 * (nu_t[row + im] + nu_t[row + i] + nu_t[row_p + im] + nu_t[row_p + i])
                nu_s = nu + 0.25 * (nu_t[row_m + im] + nu_t[row_m + i] + nu_t[row + im] + nu_t[row + i])
                diff = (
                    (nu_e * (uf[row + ip] - uc) - nu_w * (uc - uf[row + im])) * inv_dx2
                    + (nu_n * (uf[row_p + i] - uc) - nu_s * (uc - uf[row_m + i])) * inv_dy2
                )
                ru[row + i] = conv + diff + (fx_u[row + i] if fx_u is not None else 0.0)

                vc = vf[row + i]
                v_n = 0.5 * (vc + vf[row_p + i])
                v_s = 0.5 * (vf[row_m + i] + vc)
                v_e = 0.5 * (vc + vf[row + ip])
                v_w = 0.5 * (vf[row + im] + vc)
                u_e = 0.5 * (uf[row_m + ip] + uf[row + ip])
                u_w = 0.5 * (uf[row_m + i] + uf[row + i])
                conv_v = -((u_e * v_e - u_w * v_w) * inv_dx + (v_n * v_n - v_s * v_s) * inv_dy)
                nv_n = nu + nu_t[row + i]
                nv_s = nu + nu_t[row_m + i]
                nv_e = nu + 0.25 * (nu_t[row_m + i] + nu_t[row_m + ip] + nu_t[row + i] + nu_t[row + ip])
                nv_w = nu + 0.25 * (nu_t[row_m + im] + nu_t[row_m + i] + nu_t[row + im] + nu_t[row + i])
                diff_v = (
                    (nv_e * (vf[row + ip] - vc) - nv_w * (vc - vf[row + im])) * inv_dx2
                    + (nv_n * (vf[row_p + i] - vc) - nv_s * (vc - vf[row_m + i])) * inv_dy2
                )
                rv[row + i] = conv_v + diff_v + (fy_v[row + i] if fy_v is not None else 0.0)
    else:
        u_stride = nx + 1
        for j in range(ny):
            urow = j * u_stride
            row = j * nx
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
                nu_e = nu + nu_t[row + i]
                nu_w = nu + nu_t[row + i - 1]
                if j + 1 < ny:
                    nu_n = nu + 0.25 * (
                        nu_t[row + i - 1] + nu_t[row + i] + nu_t[row + nx + i - 1] + nu_t[row + nx + i]
                    )
                else:
                    nu_n = nu_w_top[i] if nu_w_top is not None else (nu + 0.5 * (nu_t[row + i - 1] + nu_t[row + i]))
                if j > 0:
                    nu_s = nu + 0.25 * (
                        nu_t[row - nx + i - 1] + nu_t[row - nx + i] + nu_t[row + i - 1] + nu_t[row + i]
                    )
                else:
                    nu_s = nu_w_bottom[i] if nu_w_bottom is not None else (nu + 0.5 * (nu_t[row + i - 1] + nu_t[row + i]))
                diff = (
                    (nu_e * (u_right - uc) - nu_w * (uc - u_left)) * inv_dx2
                    + (nu_n * (u_up - uc) - nu_s * (uc - u_down)) * inv_dy2
                )
                ru[urow + i] = conv + diff + (fx_u[urow + i] if fx_u is not None else 0.0)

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
                nv_n = nu + nu_t[vrow + i]
                nv_s = nu + nu_t[vrow - nx + i]
                if i + 1 < nx:
                    nv_e = nu + 0.25 * (
                        nu_t[vrow - nx + i] + nu_t[vrow - nx + i + 1] + nu_t[vrow + i] + nu_t[vrow + i + 1]
                    )
                else:
                    nv_e = nu_w_right[j] if nu_w_right is not None else (nu + 0.5 * (nu_t[vrow - nx + i] + nu_t[vrow + i]))
                if i > 0:
                    nv_w = nu + 0.25 * (
                        nu_t[vrow - nx + i - 1] + nu_t[vrow - nx + i] + nu_t[vrow + i - 1] + nu_t[vrow + i]
                    )
                else:
                    nv_w = nu_w_left[j] if nu_w_left is not None else (nu + 0.5 * (nu_t[vrow - nx + i] + nu_t[vrow + i]))
                diff_v = (
                    (nv_e * (v_right - vc) - nv_w * (vc - v_left)) * inv_dx2
                    + (nv_n * (v_up - vc) - nv_s * (vc - v_down)) * inv_dy2
                )
                rv[vrow + i] = conv_v + diff_v + (fy_v[vrow + i] if fy_v is not None else 0.0)

    return ru, rv


def _py_scalar_adv_diff(
    boundary: int,
    nx: int,
    ny: int,
    dx: float,
    dy: float,
    uf: array.array,
    vf: array.array,
    phi: list[float],
    gamma_diff: list[float],
) -> list[float]:
    """Compute conservative upwind advection plus central diffusion tendency for a cell scalar."""
    inv_dx = 1.0 / dx
    inv_dy = 1.0 / dy
    inv_dx2 = inv_dx * inv_dx
    inv_dy2 = inv_dy * inv_dy
    out = [0.0] * (nx * ny)
    if boundary == _BOUNDARY_PERIODIC:
        for j in range(ny):
            row = j * nx
            row_m = ((j - 1) % ny) * nx
            row_p = ((j + 1) % ny) * nx
            for i in range(nx):
                im = (i - 1) % nx
                ip = (i + 1) % nx
                k = row + i
                pc = phi[k]
                pl = phi[row + im]
                pr = phi[row + ip]
                pd = phi[row_m + i]
                pu = phi[row_p + i]
                uw = uf[k]
                ue = uf[row + ip]
                vs = vf[k]
                vn = vf[row_p + i]
                fe = ue * (pc if ue >= 0.0 else pr)
                fw = uw * (pl if uw >= 0.0 else pc)
                fn = vn * (pc if vn >= 0.0 else pu)
                fs = vs * (pd if vs >= 0.0 else pc)
                adv = -((fe - fw) * inv_dx + (fn - fs) * inv_dy)
                gc = gamma_diff[k]
                ge = 0.5 * (gc + gamma_diff[row + ip])
                gw = 0.5 * (gc + gamma_diff[row + im])
                gn = 0.5 * (gc + gamma_diff[row_p + i])
                gs = 0.5 * (gc + gamma_diff[row_m + i])
                diff = (ge * (pr - pc) - gw * (pc - pl)) * inv_dx2 + (gn * (pu - pc) - gs * (pc - pd)) * inv_dy2
                out[k] = adv + diff
    else:
        u_stride = nx + 1
        for j in range(ny):
            row = j * nx
            urow = j * u_stride
            for i in range(nx):
                k = row + i
                pc = phi[k]
                uw = uf[urow + i]
                ue = uf[urow + i + 1]
                vs = vf[row + i]
                vn = vf[(j + 1) * nx + i]
                if i > 0:
                    pl = phi[k - 1]
                    gw = 0.5 * (gamma_diff[k] + gamma_diff[k - 1])
                    fw = uw * (pl if uw >= 0.0 else pc)
                    dw = gw * (pc - pl) * inv_dx2
                else:
                    fw = 0.0
                    dw = 0.0
                if i + 1 < nx:
                    pr = phi[k + 1]
                    ge = 0.5 * (gamma_diff[k] + gamma_diff[k + 1])
                    fe = ue * (pc if ue >= 0.0 else pr)
                    de = ge * (pr - pc) * inv_dx2
                else:
                    fe = 0.0
                    de = 0.0
                if j > 0:
                    pd = phi[k - nx]
                    gs = 0.5 * (gamma_diff[k] + gamma_diff[k - nx])
                    fs = vs * (pd if vs >= 0.0 else pc)
                    ds = gs * (pc - pd) * inv_dy2
                else:
                    fs = 0.0
                    ds = 0.0
                if j + 1 < ny:
                    pu = phi[k + nx]
                    gn = 0.5 * (gamma_diff[k] + gamma_diff[k + nx])
                    fn = vn * (pc if vn >= 0.0 else pu)
                    dn = gn * (pu - pc) * inv_dy2
                else:
                    fn = 0.0
                    dn = 0.0
                out[k] = -((fe - fw) * inv_dx + (fn - fs) * inv_dy) + (de - dw + dn - ds)
    return out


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
    solid: list[bool] | None = None,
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
                k = row + i
                if solid is not None and solid[k]:
                    rhs[k] = 0.0
                    continue
                ip = (i + 1) % nx
                div = (uf[row + ip] - uf[k]) * inv_dx + (vf[row_p + i] - vf[k]) * inv_dy
                rhs[k] = -rho_over_dt * div
        p = _py_cg_poisson(boundary, nx, ny, dx, dy, dt_over_rho, tol, max_iter, rhs, solid=solid)
        for j in range(ny):
            jm = (j - 1) % ny
            row = j * nx
            row_m = jm * nx
            for i in range(nx):
                k = row + i
                im = (i - 1) % nx
                if solid is None or (not solid[k] and not solid[row + im]):
                    uf[k] -= dt_over_rho * (p[k] - p[row + im]) * inv_dx
                else:
                    uf[k] = 0.0
                if solid is None or (not solid[k] and not solid[row_m + i]):
                    vf[k] -= dt_over_rho * (p[k] - p[row_m + i]) * inv_dy
                else:
                    vf[k] = 0.0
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
            k = row + i
            if solid is not None and solid[k]:
                rhs[k] = 0.0
                continue
            div = (uf[urow + i + 1] - uf[urow + i]) * inv_dx + (vf[(j + 1) * nx + i] - vf[k]) * inv_dy
            rhs[k] = -rho_over_dt * div
    p = _py_cg_poisson(boundary, nx, ny, dx, dy, dt_over_rho, tol, max_iter, rhs, solid=solid)
    for j in range(ny):
        urow = j * u_stride
        row = j * nx
        for i in range(1, nx):
            k = row + i
            if solid is None or (not solid[k] and not solid[k - 1]):
                uf[urow + i] -= dt_over_rho * (p[k] - p[k - 1]) * inv_dx
            else:
                uf[urow + i] = 0.0
    for j in range(1, ny):
        row = j * nx
        for i in range(nx):
            k = row + i
            if solid is None or (not solid[k] and not solid[k - nx]):
                vf[k] -= dt_over_rho * (p[k] - p[k - nx]) * inv_dy
            else:
                vf[k] = 0.0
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
        turbulence_model: str = "laminar",
        wall_function: bool = True,
        k_init: float | list[float] | None = None,
        eps_init: float | list[float] | None = None,
        omega_init: float | list[float] | None = None,
        turbulence_intensity: float = 0.05,
        eddy_viscosity_ratio: float = 10.0,
        van_driest_a_plus: float = VAN_DRIEST_A_PLUS,
        max_eddy_viscosity_ratio: float = 1e4,
    ):
        if nx < 4 or ny < 4:
            raise FieldWorldError("A10.30", f"fluid grid requires at least 4 cells per axis (got {nx} x {ny})")
        if Lx <= 0.0 or Ly <= 0.0 or nu <= 0.0 or rho <= 0.0:
            raise FieldWorldError("A10.30", "domain extents, viscosity nu, and density rho must be positive")
        if boundary not in ("periodic", "cavity", "walls", "channel"):
            raise FieldWorldError("A10.30", f"unknown boundary mode {boundary!r}")
        if turbulence_model not in TURBULENCE_MODELS:
            raise FieldWorldError("A10.30", f"unknown turbulence model {turbulence_model!r}")
        if backend not in ("auto", "python"):
            raise ValueError(f"backend must be 'auto' or 'python' (got {backend!r})")

        self.nx = int(nx)
        self.ny = int(ny)
        self.Lx = float(Lx)
        self.Ly = float(Ly)
        self.dx = self.Lx / self.nx
        self.dy = self.Ly / self.ny
        self.nu = float(nu)
        self.turbulence_model = turbulence_model
        self.wall_function = bool(wall_function)
        self.van_driest_a_plus = max(1e-6, float(van_driest_a_plus))
        self.max_eddy_viscosity_ratio = max(1.0, float(max_eddy_viscosity_ratio))
        if turbulence_model == "smagorinsky_les" and smagorinsky_cs <= 0.0:
            self.smagorinsky_cs = 0.17
        else:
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

        # Turbulence state arrays (zeroed for laminar mode).
        self.nu_t: list[float] = [0.0] * n_p
        self.k_field: list[float] = [0.0] * n_p
        self.eps_field: list[float] = [0.0] * n_p
        self.omega_field: list[float] = [0.0] * n_p
        self.sst_f1: list[float] = [0.0] * n_p
        self.sst_f2: list[float] = [0.0] * n_p
        self._nu_w_bottom: list[float] = [self.nu] * (self.nx + 1)
        self._nu_w_top: list[float] = [self.nu] * (self.nx + 1)
        self._nu_w_left: list[float] = [self.nu] * (self.ny + 1)
        self._nu_w_right: list[float] = [self.nu] * (self.ny + 1)
        self.wall_shear_stress: dict[str, list[float]] = {
            "left": [0.0] * self.ny,
            "right": [0.0] * self.ny,
            "bottom": [0.0] * self.nx,
            "top": [0.0] * self.nx,
        }
        self._wall_dist: list[float] = self.wall_distance()
        self._init_turbulence_fields(
            k_init=k_init,
            eps_init=eps_init,
            omega_init=omega_init,
            turbulence_intensity=turbulence_intensity,
            eddy_viscosity_ratio=eddy_viscosity_ratio,
        )

    def _init_turbulence_fields(
        self,
        *,
        k_init: float | list[float] | None,
        eps_init: float | list[float] | None,
        omega_init: float | list[float] | None,
        turbulence_intensity: float,
        eddy_viscosity_ratio: float,
    ) -> None:
        """Initialize k, eps, omega, and nu_t buffers for the selected turbulence model."""
        n_p = self.nx * self.ny
        if self.turbulence_model == "laminar":
            return
        if self.turbulence_model == "smagorinsky_les":
            self._update_wall_shear_and_viscosity()
            self._update_smagorinsky_nu_t()
            return

        u_ref = max(
            abs(self.lid_velocity),
            max((math.hypot(self.u[k], self.v[k]) for k in range(n_p)), default=0.0),
            1e-3,
        )
        ti = max(1e-4, float(turbulence_intensity))
        k_def = max(_K_FLOOR, 1.5 * (ti * u_ref) ** 2)
        ratio = max(1e-3, float(eddy_viscosity_ratio))
        eps_def = max(_EPS_FLOOR, K_EPS_C_MU * k_def * k_def / (ratio * self.nu))
        omega_def = max(_OMEGA_FLOOR, k_def / (ratio * self.nu))

        if k_init is None:
            self.k_field = [k_def] * n_p
        elif isinstance(k_init, (int, float)):
            self.k_field = [max(_K_FLOOR, float(k_init))] * n_p
        else:
            if len(k_init) != n_p:
                raise ValueError(f"k_init length {len(k_init)} differs from expected {n_p}")
            self.k_field = [max(_K_FLOOR, float(val)) for val in k_init]

        if self.turbulence_model == "k_epsilon":
            if eps_init is None:
                self.eps_field = [eps_def] * n_p
            elif isinstance(eps_init, (int, float)):
                self.eps_field = [max(_EPS_FLOOR, float(eps_init))] * n_p
            else:
                if len(eps_init) != n_p:
                    raise ValueError(f"eps_init length {len(eps_init)} differs from expected {n_p}")
                self.eps_field = [max(_EPS_FLOOR, float(val)) for val in eps_init]
            for k in range(n_p):
                self.omega_field[k] = self.eps_field[k] / (SST_BETA_STAR * self.k_field[k])
        elif self.turbulence_model == "k_omega_sst":
            if omega_init is None:
                self.omega_field = [omega_def] * n_p
            elif isinstance(omega_init, (int, float)):
                self.omega_field = [max(_OMEGA_FLOOR, float(omega_init))] * n_p
            else:
                if len(omega_init) != n_p:
                    raise ValueError(f"omega_init length {len(omega_init)} differs from expected {n_p}")
                self.omega_field = [max(_OMEGA_FLOOR, float(val)) for val in omega_init]
            for k in range(n_p):
                self.eps_field[k] = SST_BETA_STAR * self.k_field[k] * self.omega_field[k]

        self._update_wall_shear_and_viscosity()
        self._refresh_rans_nu_t()

    def wall_distance(self) -> list[float]:
        """Return nearest distance from each cell center to a solid wall or domain boundary."""
        nx, ny = self.nx, self.ny
        dx, dy = self.dx, self.dy
        Lx, Ly = self.Lx, self.Ly
        out = [0.0] * (nx * ny)
        solid_pts: list[tuple[float, float]] = []
        if self.solid is not None:
            for j in range(ny):
                yc = (j + 0.5) * dy
                row = j * nx
                for i in range(nx):
                    if self.solid[row + i]:
                        solid_pts.append(((i + 0.5) * dx, yc))
        for j in range(ny):
            yc = (j + 0.5) * dy
            row = j * nx
            for i in range(nx):
                xc = (i + 0.5) * dx
                if self._bcode == _BOUNDARY_WALLS:
                    d = min(xc, Lx - xc, yc, Ly - yc)
                else:
                    d = max(Lx, Ly)
                if solid_pts:
                    for sx, sy in solid_pts:
                        ds = math.hypot(xc - sx, yc - sy)
                        if ds < d:
                            d = ds
                out[row + i] = max(d, 1e-12)
        return out

    def _update_wall_shear_and_viscosity(self) -> None:
        """Compute wall shear stress tau_w and effective wall viscosities along domain walls."""
        nx, ny = self.nx, self.ny
        dx, dy = self.dx, self.dy
        nu, rho = self.nu, self.rho
        use_wf = self.wall_function and self.turbulence_model in ("k_epsilon", "k_omega_sst", "smagorinsky_les")
        tau_left = self.wall_shear_stress["left"]
        tau_right = self.wall_shear_stress["right"]
        tau_bottom = self.wall_shear_stress["bottom"]
        tau_top = self.wall_shear_stress["top"]
        if self._bcode != _BOUNDARY_WALLS:
            for i in range(nx):
                tau_bottom[i] = 0.0
                tau_top[i] = 0.0
                self._nu_w_bottom[i] = nu
                self._nu_w_top[i] = nu
            self._nu_w_bottom[nx] = nu
            self._nu_w_top[nx] = nu
            for j in range(ny):
                tau_left[j] = 0.0
                tau_right[j] = 0.0
                self._nu_w_left[j] = nu
                self._nu_w_right[j] = nu
            self._nu_w_left[ny] = nu
            self._nu_w_right[ny] = nu
            return

        yw_y = 0.5 * dy
        yw_x = 0.5 * dx
        u_stride = nx + 1
        nu_cap = nu * self.max_eddy_viscosity_ratio

        def _wall_eval(u_rel: float, y_w: float) -> tuple[float, float]:
            ua = abs(u_rel)
            if ua <= 1e-15:
                return (0.0, nu)
            if use_wf:
                _, u_tau, _ = launder_spalding_yplus(ua, y_w, nu)
                tau_mag = rho * u_tau * u_tau
                nu_eff = min(nu_cap, max(nu, (u_tau * u_tau) * y_w / ua))
            else:
                tau_mag = rho * nu * ua / y_w
                nu_eff = nu
            tau_signed = tau_mag if u_rel >= 0.0 else -tau_mag
            return (tau_signed, nu_eff)

        for i in range(nx):
            tau_b, _ = _wall_eval(self.u[i], yw_y)
            tau_t, _ = _wall_eval(self.lid_velocity - self.u[(ny - 1) * nx + i], yw_y)
            tau_bottom[i] = tau_b
            tau_top[i] = tau_t
        for i in range(1, nx):
            _, nu_b = _wall_eval(self._uf[i], yw_y)
            _, nu_t_w = _wall_eval(self.lid_velocity - self._uf[(ny - 1) * u_stride + i], yw_y)
            self._nu_w_bottom[i] = nu_b
            self._nu_w_top[i] = nu_t_w
        self._nu_w_bottom[0] = nu
        self._nu_w_bottom[nx] = nu
        self._nu_w_top[0] = nu
        self._nu_w_top[nx] = nu

        for j in range(ny):
            tau_l, _ = _wall_eval(self.v[j * nx], yw_x)
            tau_r, _ = _wall_eval(self.v[j * nx + nx - 1], yw_x)
            tau_left[j] = tau_l
            tau_right[j] = tau_r
        for j in range(1, ny):
            _, nu_l = _wall_eval(self._vf[j * nx], yw_x)
            _, nu_r = _wall_eval(self._vf[j * nx + nx - 1], yw_x)
            self._nu_w_left[j] = nu_l
            self._nu_w_right[j] = nu_r
        self._nu_w_left[0] = nu
        self._nu_w_left[ny] = nu
        self._nu_w_right[0] = nu
        self._nu_w_right[ny] = nu

    def _update_smagorinsky_nu_t(self) -> None:
        """Compute cell-centered Smagorinsky LES eddy viscosity with Van Driest wall damping."""
        nx, ny = self.nx, self.ny
        s_mag = _py_cell_strain_mag(self._bcode, nx, ny, self.dx, self.dy, self.lid_velocity, self.u, self.v)
        cs_delta = self.smagorinsky_cs * math.sqrt(self.dx * self.dy)
        nu_cap = self.nu * self.max_eddy_viscosity_ratio
        if self._bcode == _BOUNDARY_PERIODIC and self.solid is None:
            cs_h2 = cs_delta * cs_delta
            for k in range(nx * ny):
                self.nu_t[k] = min(nu_cap, max(0.0, cs_h2 * s_mag[k]))
            return

        tau_b = self.wall_shear_stress["bottom"]
        tau_t = self.wall_shear_stress["top"]
        tau_l = self.wall_shear_stress["left"]
        tau_r = self.wall_shear_stress["right"]
        inv_nu = 1.0 / self.nu
        inv_rho = 1.0 / self.rho
        for j in range(ny):
            row = j * nx
            for i in range(nx):
                k = row + i
                d_w = self._wall_dist[k]
                if self._bcode == _BOUNDARY_WALLS:
                    dists = (
                        ((j + 0.5) * self.dy, abs(tau_b[i])),
                        (self.Ly - (j + 0.5) * self.dy, abs(tau_t[i])),
                        ((i + 0.5) * self.dx, abs(tau_l[j])),
                        (self.Lx - (i + 0.5) * self.dx, abs(tau_r[j])),
                    )
                    tau_near = min(dists, key=lambda pair: pair[0])[1]
                    u_tau = math.sqrt(tau_near * inv_rho)
                else:
                    u_tau = math.sqrt(max(0.0, self.nu * s_mag[k]))
                y_plus = d_w * u_tau * inv_nu
                damp = van_driest_damping(y_plus, self.van_driest_a_plus)
                l_s = cs_delta * damp
                self.nu_t[k] = min(nu_cap, max(0.0, l_s * l_s * s_mag[k]))

    def _refresh_rans_nu_t(self) -> None:
        """Update nu_t (and SST F1/F2) from current k, eps, omega, and velocity strain rate."""
        nx, ny = self.nx, self.ny
        n_p = nx * ny
        nu_cap = self.nu * self.max_eddy_viscosity_ratio
        if self.turbulence_model == "k_epsilon":
            for k in range(n_p):
                kv = max(self.k_field[k], _K_FLOOR)
                ev = max(self.eps_field[k], _EPS_FLOOR)
                self.k_field[k] = kv
                self.eps_field[k] = ev
                self.nu_t[k] = min(nu_cap, max(0.0, K_EPS_C_MU * kv * kv / ev))
                self.omega_field[k] = ev / (SST_BETA_STAR * kv)
            return

        if self.turbulence_model == "k_omega_sst":
            s_mag = _py_cell_strain_mag(self._bcode, nx, ny, self.dx, self.dy, self.lid_velocity, self.u, self.v)
            inv_2dx = 0.5 / self.dx
            inv_2dy = 0.5 / self.dy
            for j in range(ny):
                row = j * nx
                row_m = ((j - 1) % ny) * nx
                row_p = ((j + 1) % ny) * nx
                for i in range(nx):
                    k = row + i
                    kv = max(self.k_field[k], _K_FLOOR)
                    wv = max(self.omega_field[k], _OMEGA_FLOOR)
                    self.k_field[k] = kv
                    self.omega_field[k] = wv
                    if self._bcode == _BOUNDARY_PERIODIC:
                        im = (i - 1) % nx
                        ip = (i + 1) % nx
                        dkdx = (self.k_field[row + ip] - self.k_field[row + im]) * inv_2dx
                        dkdy = (self.k_field[row_p + i] - self.k_field[row_m + i]) * inv_2dy
                        dwdx = (self.omega_field[row + ip] - self.omega_field[row + im]) * inv_2dx
                        dwdy = (self.omega_field[row_p + i] - self.omega_field[row_m + i]) * inv_2dy
                    else:
                        if 0 < i < nx - 1:
                            dkdx = (self.k_field[k + 1] - self.k_field[k - 1]) * inv_2dx
                            dwdx = (self.omega_field[k + 1] - self.omega_field[k - 1]) * inv_2dx
                        elif i == 0:
                            dkdx = (self.k_field[k + 1] - self.k_field[k]) / self.dx
                            dwdx = (self.omega_field[k + 1] - self.omega_field[k]) / self.dx
                        else:
                            dkdx = (self.k_field[k] - self.k_field[k - 1]) / self.dx
                            dwdx = (self.omega_field[k] - self.omega_field[k - 1]) / self.dx
                        if 0 < j < ny - 1:
                            dkdy = (self.k_field[k + nx] - self.k_field[k - nx]) * inv_2dy
                            dwdy = (self.omega_field[k + nx] - self.omega_field[k - nx]) * inv_2dy
                        elif j == 0:
                            dkdy = (self.k_field[k + nx] - self.k_field[k]) / self.dy
                            dwdy = (self.omega_field[k + nx] - self.omega_field[k]) / self.dy
                        else:
                            dkdy = (self.k_field[k] - self.k_field[k - nx]) / self.dy
                            dwdy = (self.omega_field[k] - self.omega_field[k - nx]) / self.dy
                    grad_dot = dkdx * dwdx + dkdy * dwdy
                    f1, f2, _ = sst_blending(kv, wv, self._wall_dist[k], self.nu, grad_dot)
                    self.sst_f1[k] = f1
                    self.sst_f2[k] = f2
                    nu_t_val = sst_eddy_viscosity(kv, wv, s_mag[k], f2)
                    self.nu_t[k] = min(nu_cap, max(0.0, nu_t_val))
                    self.eps_field[k] = SST_BETA_STAR * kv * wv

    def _step_k_epsilon(self, dt: float) -> None:
        """Advance standard k-epsilon equations with Patankar semi-implicit sink and wall functions."""
        nx, ny = self.nx, self.ny
        n_p = nx * ny
        nu = self.nu
        s_mag = _py_cell_strain_mag(self._bcode, nx, ny, self.dx, self.dy, self.lid_velocity, self.u, self.v)
        gamma_k = [nu + self.nu_t[k] / K_EPS_SIGMA_K for k in range(n_p)]
        gamma_e = [nu + self.nu_t[k] / K_EPS_SIGMA_E for k in range(n_p)]
        tend_k = _py_scalar_adv_diff(self._bcode, nx, ny, self.dx, self.dy, self._uf, self._vf, self.k_field, gamma_k)
        tend_e = _py_scalar_adv_diff(self._bcode, nx, ny, self.dx, self.dy, self._uf, self._vf, self.eps_field, gamma_e)

        k_new = [0.0] * n_p
        e_new = [0.0] * n_p
        for k in range(n_p):
            kv = max(self.k_field[k], _K_FLOOR)
            ev = max(self.eps_field[k], _EPS_FLOOR)
            p_k = min(self.nu_t[k] * s_mag[k] * s_mag[k], 10.0 * ev)
            num_k = kv + dt * (tend_k[k] + p_k)
            den_k = 1.0 + dt * (ev / kv)
            k_val = max(_K_FLOOR, num_k / den_k) if den_k > 0.0 else _K_FLOOR
            num_e = ev + dt * (tend_e[k] + K_EPS_C_1E * (ev / kv) * p_k)
            den_e = 1.0 + dt * (K_EPS_C_2E * ev / kv)
            e_val = max(_EPS_FLOOR, num_e / den_e) if den_e > 0.0 else _EPS_FLOOR
            k_new[k] = k_val
            e_new[k] = e_val

        if self._bcode == _BOUNDARY_WALLS and self.wall_function:
            inv_rho = 1.0 / self.rho
            yw_y = 0.5 * self.dy
            yw_x = 0.5 * self.dx
            sqrt_cmu = math.sqrt(K_EPS_C_MU)
            tau_b = self.wall_shear_stress["bottom"]
            tau_t = self.wall_shear_stress["top"]
            tau_l = self.wall_shear_stress["left"]
            tau_r = self.wall_shear_stress["right"]
            for j in range(ny):
                row = j * nx
                for i in range(nx):
                    is_wall = (j == 0) or (j == ny - 1) or (i == 0) or (i == nx - 1)
                    if not is_wall:
                        continue
                    k = row + i
                    best_d = 1e30
                    tau_w = 0.0
                    if j == 0 and yw_y < best_d:
                        best_d = yw_y
                        tau_w = abs(tau_b[i])
                    if j == ny - 1 and yw_y < best_d:
                        best_d = yw_y
                        tau_w = abs(tau_t[i])
                    if i == 0 and yw_x < best_d:
                        best_d = yw_x
                        tau_w = abs(tau_l[j])
                    if i == nx - 1 and yw_x < best_d:
                        best_d = yw_x
                        tau_w = abs(tau_r[j])
                    u_tau = math.sqrt(tau_w * inv_rho)
                    y_plus = best_d * u_tau / nu
                    if y_plus > LOG_LAW_YP_CRIT:
                        e_wall = max(_EPS_FLOOR, (u_tau ** 3) / (KAPPA_VON_KARMAN * best_d))
                        k_wall = max(_K_FLOOR, (u_tau * u_tau) / sqrt_cmu)
                        e_new[k] = e_wall
                        k_new[k] = max(k_new[k], 0.5 * (k_new[k] + k_wall))
                    else:
                        e_new[k] = max(_EPS_FLOOR, 2.0 * nu * k_new[k] / (best_d * best_d))

        self.k_field = k_new
        self.eps_field = e_new

    def _step_k_omega_sst(self, dt: float) -> None:
        """Advance Menter k-omega SST equations with F1/F2 blending and Bradshaw limiter."""
        nx, ny = self.nx, self.ny
        n_p = nx * ny
        nu = self.nu
        s_mag = _py_cell_strain_mag(self._bcode, nx, ny, self.dx, self.dy, self.lid_velocity, self.u, self.v)
        inv_2dx = 0.5 / self.dx
        inv_2dy = 0.5 / self.dy

        f1_arr = [0.0] * n_p
        grad_dot_arr = [0.0] * n_p
        gamma_k = [0.0] * n_p
        gamma_w = [0.0] * n_p
        for j in range(ny):
            row = j * nx
            row_m = ((j - 1) % ny) * nx
            row_p = ((j + 1) % ny) * nx
            for i in range(nx):
                k = row + i
                kv = max(self.k_field[k], _K_FLOOR)
                wv = max(self.omega_field[k], _OMEGA_FLOOR)
                if self._bcode == _BOUNDARY_PERIODIC:
                    im = (i - 1) % nx
                    ip = (i + 1) % nx
                    dkdx = (self.k_field[row + ip] - self.k_field[row + im]) * inv_2dx
                    dkdy = (self.k_field[row_p + i] - self.k_field[row_m + i]) * inv_2dy
                    dwdx = (self.omega_field[row + ip] - self.omega_field[row + im]) * inv_2dx
                    dwdy = (self.omega_field[row_p + i] - self.omega_field[row_m + i]) * inv_2dy
                else:
                    if 0 < i < nx - 1:
                        dkdx = (self.k_field[k + 1] - self.k_field[k - 1]) * inv_2dx
                        dwdx = (self.omega_field[k + 1] - self.omega_field[k - 1]) * inv_2dx
                    elif i == 0:
                        dkdx = (self.k_field[k + 1] - self.k_field[k]) / self.dx
                        dwdx = (self.omega_field[k + 1] - self.omega_field[k]) / self.dx
                    else:
                        dkdx = (self.k_field[k] - self.k_field[k - 1]) / self.dx
                        dwdx = (self.omega_field[k] - self.omega_field[k - 1]) / self.dx
                    if 0 < j < ny - 1:
                        dkdy = (self.k_field[k + nx] - self.k_field[k - nx]) * inv_2dy
                        dwdy = (self.omega_field[k + nx] - self.omega_field[k - nx]) * inv_2dy
                    elif j == 0:
                        dkdy = (self.k_field[k + nx] - self.k_field[k]) / self.dy
                        dwdy = (self.omega_field[k + nx] - self.omega_field[k]) / self.dy
                    else:
                        dkdy = (self.k_field[k] - self.k_field[k - nx]) / self.dy
                        dwdy = (self.omega_field[k] - self.omega_field[k - nx]) / self.dy
                gd = dkdx * dwdx + dkdy * dwdy
                f1, _, _ = sst_blending(kv, wv, self._wall_dist[k], nu, gd)
                f1_arr[k] = f1
                grad_dot_arr[k] = gd
                sigma_k = f1 * SST_SIGMA_K1 + (1.0 - f1) * SST_SIGMA_K2
                sigma_w = f1 * SST_SIGMA_W1 + (1.0 - f1) * SST_SIGMA_W2
                gamma_k[k] = nu + sigma_k * self.nu_t[k]
                gamma_w[k] = nu + sigma_w * self.nu_t[k]

        tend_k = _py_scalar_adv_diff(self._bcode, nx, ny, self.dx, self.dy, self._uf, self._vf, self.k_field, gamma_k)
        tend_w = _py_scalar_adv_diff(self._bcode, nx, ny, self.dx, self.dy, self._uf, self._vf, self.omega_field, gamma_w)

        k_new = [0.0] * n_p
        w_new = [0.0] * n_p
        for k in range(n_p):
            kv = max(self.k_field[k], _K_FLOOR)
            wv = max(self.omega_field[k], _OMEGA_FLOOR)
            f1 = f1_arr[k]
            beta = f1 * SST_BETA1 + (1.0 - f1) * SST_BETA2
            gam = f1 * SST_GAMMA1 + (1.0 - f1) * SST_GAMMA2
            s2 = s_mag[k] * s_mag[k]
            p_k = min(self.nu_t[k] * s2, 10.0 * SST_BETA_STAR * kv * wv)
            num_k = kv + dt * (tend_k[k] + p_k)
            den_k = 1.0 + dt * (SST_BETA_STAR * wv)
            k_val = max(_K_FLOOR, num_k / den_k) if den_k > 0.0 else _K_FLOOR
            nu_t_s = max(self.nu_t[k], 1e-15)
            prod_w = gam * (p_k / nu_t_s)
            cross_w = 2.0 * (1.0 - f1) * SST_SIGMA_W2 * grad_dot_arr[k] / wv
            if cross_w >= 0.0:
                num_w = wv + dt * (tend_w[k] + prod_w + cross_w)
                den_w = 1.0 + dt * (beta * wv)
            else:
                num_w = wv + dt * (tend_w[k] + prod_w)
                den_w = 1.0 + dt * (beta * wv - cross_w / wv)
            w_val = max(_OMEGA_FLOOR, num_w / den_w) if den_w > 0.0 else _OMEGA_FLOOR
            k_new[k] = k_val
            w_new[k] = w_val

        if self._bcode == _BOUNDARY_WALLS:
            inv_rho = 1.0 / self.rho
            yw_y = 0.5 * self.dy
            yw_x = 0.5 * self.dx
            sqrt_bs = math.sqrt(SST_BETA_STAR)
            tau_b = self.wall_shear_stress["bottom"]
            tau_t = self.wall_shear_stress["top"]
            tau_l = self.wall_shear_stress["left"]
            tau_r = self.wall_shear_stress["right"]
            for j in range(ny):
                row = j * nx
                for i in range(nx):
                    is_wall = (j == 0) or (j == ny - 1) or (i == 0) or (i == nx - 1)
                    if not is_wall:
                        continue
                    k = row + i
                    best_d = 1e30
                    tau_w = 0.0
                    if j == 0 and yw_y < best_d:
                        best_d = yw_y
                        tau_w = abs(tau_b[i])
                    if j == ny - 1 and yw_y < best_d:
                        best_d = yw_y
                        tau_w = abs(tau_t[i])
                    if i == 0 and yw_x < best_d:
                        best_d = yw_x
                        tau_w = abs(tau_l[j])
                    if i == nx - 1 and yw_x < best_d:
                        best_d = yw_x
                        tau_w = abs(tau_r[j])
                    w_vis = 6.0 * nu / (SST_BETA1 * best_d * best_d)
                    if self.wall_function:
                        u_tau = math.sqrt(tau_w * inv_rho)
                        w_log = u_tau / (sqrt_bs * KAPPA_VON_KARMAN * best_d)
                        w_new[k] = max(_OMEGA_FLOOR, math.hypot(w_vis, w_log))
                    else:
                        w_new[k] = max(_OMEGA_FLOOR, w_vis)

        self.k_field = k_new
        self.omega_field = w_new

    def apply_sdf(self, sdf, z_slice: float = 0.0) -> int:
        """Rasterize a CSG/SDF obstacle as a no-slip solid cell mask and return solid cell count."""
        from simulation.solvers.geometry import voxelize_sdf_2d

        mask = voxelize_sdf_2d(sdf, self.nx, self.ny, self.Lx, self.Ly, z_slice=z_slice)
        self.solid = mask
        self._enforce_solid_faces(self._uf, self._vf)
        self._sync_cell_arrays()
        self._wall_dist = self.wall_distance()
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
        nu_eff = self.nu
        if self.turbulence_model != "laminar" and self.nu_t:
            nu_eff = self.nu + max(self.nu_t)
        visc = nu_eff * dt * (1.0 / (self.dx * self.dx) + 1.0 / (self.dy * self.dy))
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

        use_eddy = self.turbulence_model != "laminar"
        if use_eddy:
            ru1, rv1 = _py_compute_rhs_eddy(
                self._bcode, self.nx, self.ny, self.dx, self.dy, self.nu, self.lid_velocity,
                self._uf, self._vf, self.nu_t, fx0, fy0,
                self._nu_w_bottom, self._nu_w_top, self._nu_w_left, self._nu_w_right,
            )
        else:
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
            self.poisson_tol, self.max_cg_iter, u1, v1, solid=self.solid,
        )
        if self.solid is not None:
            self._enforce_solid_faces(u1, v1)

        if use_eddy:
            ru2, rv2 = _py_compute_rhs_eddy(
                self._bcode, self.nx, self.ny, self.dx, self.dy, self.nu, self.lid_velocity,
                u1, v1, self.nu_t, fx1, fy1,
                self._nu_w_bottom, self._nu_w_top, self._nu_w_left, self._nu_w_right,
            )
        else:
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
            self.poisson_tol, self.max_cg_iter, self._uf, self._vf, solid=self.solid,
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

        if use_eddy:
            self._sync_cell_arrays()
            self._update_wall_shear_and_viscosity()
            if self.turbulence_model == "smagorinsky_les":
                self._update_smagorinsky_nu_t()
            elif self.turbulence_model == "k_epsilon":
                self._step_k_epsilon(dt)
                self._refresh_rans_nu_t()
            elif self.turbulence_model == "k_omega_sst":
                self._step_k_omega_sst(dt)
                self._refresh_rans_nu_t()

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
