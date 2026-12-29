"""Compiled C99 unitary Crank-Nicolson Schrodinger solvers in 1D and 2D.

Evolves the time-dependent Schrodinger equation i hbar d psi/dt = H psi with
H = -(hbar^2 / 2m) laplacian + V:

- 1D (`QuantumWave1D`): exact Thomas tridiagonal complex linear solver in O(N) per step for
  Dirichlet zero walls, and Sherman-Morrison cyclic tridiagonal solver in O(N) per step for
  periodic boundary conditions.
- 2D (`QuantumWave2D`): symmetric alternating-direction implicit (ADI) Cayley Crank-Nicolson
  splitting C_x(dt/2) C_y(dt) C_x(dt/2) in O(Nx * Ny) per step, preserving unitarity to
  binary64 rounding for arbitrary potentials V(x, y).

Both classes compile C99 kernels via `simulation.solvers.codegen.build_float_library` and keep
matching pure-Python reference implementations.
"""

from __future__ import annotations

import array
import ctypes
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
from simulation.solvers.codegen import build_float_library

MOMENTUM = KILOGRAM * METRE_PER_SECOND
METRE_SQUARED = METRE * METRE

_BC_DIRICHLET = 0
_BC_PERIODIC = 1

_C99_SOURCE = r"""
#include <math.h>

static void c_inv(double ar, double ai, double *or_, double *oi) {
    double mag2 = ar * ar + ai * ai;
    *or_ = ar / mag2;
    *oi = -ai / mag2;
}

static void thomas_factor_imag_off(
    int n, double off_i, const double *diag_i,
    double *inv_piv_r, double *inv_piv_i,
    double *up_r, double *up_i
) {
    /* Diagonal entries are 1 + i * diag_i[j]; off-diagonal entries are i * off_i. */
    double pr = 1.0;
    double pi = diag_i[0];
    double ipr, ipi;
    c_inv(pr, pi, &ipr, &ipi);
    inv_piv_r[0] = ipr;
    inv_piv_i[0] = ipi;
    if (n > 1) {
        /* (0 + i * off_i) * (ipr + i * ipi) = (-off_i * ipi) + i * (off_i * ipr) */
        up_r[0] = -off_i * ipi;
        up_i[0] = off_i * ipr;
    } else {
        up_r[0] = 0.0;
        up_i[0] = 0.0;
    }
    for (int j = 1; j < n; ++j) {
        /* pivot = (1 + i * diag_i[j]) - (i * off_i) * (up_r[j-1] + i * up_i[j-1]) */
        double lr = -off_i * up_i[j - 1];
        double li = off_i * up_r[j - 1];
        pr = 1.0 - lr;
        pi = diag_i[j] - li;
        c_inv(pr, pi, &ipr, &ipi);
        inv_piv_r[j] = ipr;
        inv_piv_i[j] = ipi;
        if (j + 1 < n) {
            up_r[j] = -off_i * ipi;
            up_i[j] = off_i * ipr;
        } else {
            up_r[j] = 0.0;
            up_i[j] = 0.0;
        }
    }
}

static void thomas_solve_factored(
    int n, double off_i,
    const double *inv_piv_r, const double *inv_piv_i,
    const double *up_r, const double *up_i,
    const double *rhs_r, const double *rhs_i,
    double *gr, double *gi,
    double *xr, double *xi
) {
    double rr = rhs_r[0];
    double ri = rhs_i[0];
    double ipr = inv_piv_r[0];
    double ipi = inv_piv_i[0];
    double prev_r = rr * ipr - ri * ipi;
    double prev_i = rr * ipi + ri * ipr;
    gr[0] = prev_r;
    gi[0] = prev_i;

    for (int j = 1; j < n; ++j) {
        /* rhs - (i * off_i) * prev */
        double tr = rhs_r[j] + off_i * prev_i;
        double ti = rhs_i[j] - off_i * prev_r;
        ipr = inv_piv_r[j];
        ipi = inv_piv_i[j];
        prev_r = tr * ipr - ti * ipi;
        prev_i = tr * ipi + ti * ipr;
        gr[j] = prev_r;
        gi[j] = prev_i;
    }

    double next_r = gr[n - 1];
    double next_i = gi[n - 1];
    xr[n - 1] = next_r;
    xi[n - 1] = next_i;
    for (int j = n - 2; j >= 0; --j) {
        double ur = up_r[j];
        double ui = up_i[j];
        double nr = gr[j] - (ur * next_r - ui * next_i);
        double ni = gi[j] - (ur * next_i + ui * next_r);
        next_r = nr;
        next_i = ni;
        xr[j] = next_r;
        xi[j] = next_i;
    }
}

void cn_1d_steps(
    int boundary, int n, int steps,
    double dx, double dt, double mass, double hbar,
    const double *V, double *psi_r, double *psi_i, double *work
) {
    if (steps <= 0 || dt == 0.0) return;

    double kinetic = (hbar * hbar) / (2.0 * mass * dx * dx);
    double tau = dt / (2.0 * hbar);
    double off_i = -tau * kinetic;

    double *diag_i = work;
    double *inv_piv_r = diag_i + n;
    double *inv_piv_i = inv_piv_r + n;
    double *up_r = inv_piv_i + n;
    double *up_i = up_r + n;
    double *rhs_r = up_i + n;
    double *rhs_i = rhs_r + n;
    double *gr = rhs_i + n;
    double *gi = gr + n;
    double *qr = gi + n;
    double *qi = qr + n;
    double *ur_vec = qi + n;
    double *ui_vec = ur_vec + n;
    double *orig_diag_i = ui_vec + n;

    for (int j = 0; j < n; ++j) {
        double d = tau * (2.0 * kinetic + V[j]);
        orig_diag_i[j] = d;
        diag_i[j] = d;
    }

    double inv_denom_r = 0.0;
    double inv_denom_i = 0.0;
    if (boundary == 1) {
        /* Sherman-Morrison: A = A_tilde + u v^T with u = (1, 0, ..., -1)^T, v = (-alpha, 0, ..., alpha)^T. */
        diag_i[0] += off_i;
        diag_i[n - 1] += off_i;
    }
    thomas_factor_imag_off(n, off_i, diag_i, inv_piv_r, inv_piv_i, up_r, up_i);

    if (boundary == 1) {
        for (int j = 0; j < n; ++j) {
            ur_vec[j] = 0.0;
            ui_vec[j] = 0.0;
        }
        ur_vec[0] = 1.0;
        ur_vec[n - 1] = -1.0;
        thomas_solve_factored(n, off_i, inv_piv_r, inv_piv_i, up_r, up_i,
                              ur_vec, ui_vec, gr, gi, qr, qi);
        /* denom = 1 + (i * off_i) * (q[n-1] - q[0]) */
        double dq_r = qr[n - 1] - qr[0];
        double dq_i = qi[n - 1] - qi[0];
        double denom_r = 1.0 - off_i * dq_i;
        double denom_i = off_i * dq_r;
        c_inv(denom_r, denom_i, &inv_denom_r, &inv_denom_i);
    }

    for (int s = 0; s < steps; ++s) {
        for (int j = 0; j < n; ++j) {
            double di = orig_diag_i[j];
            double pr = psi_r[j];
            double pi = psi_i[j];
            /* (1 - i * di) * (pr + i * pi) = (pr + di * pi) + i * (pi - di * pr) */
            double rr = pr + di * pi;
            double ri = pi - di * pr;
            double sum_r = 0.0;
            double sum_i = 0.0;
            if (j > 0) {
                sum_r += psi_r[j - 1];
                sum_i += psi_i[j - 1];
            } else if (boundary == 1) {
                sum_r += psi_r[n - 1];
                sum_i += psi_i[n - 1];
            }
            if (j + 1 < n) {
                sum_r += psi_r[j + 1];
                sum_i += psi_i[j + 1];
            } else if (boundary == 1) {
                sum_r += psi_r[0];
                sum_i += psi_i[0];
            }
            /* - (i * off_i) * (sum_r + i * sum_i) = (off_i * sum_i) + i * (-off_i * sum_r) */
            rhs_r[j] = rr + off_i * sum_i;
            rhs_i[j] = ri - off_i * sum_r;
        }

        thomas_solve_factored(n, off_i, inv_piv_r, inv_piv_i, up_r, up_i,
                              rhs_r, rhs_i, gr, gi, psi_r, psi_i);

        if (boundary == 1) {
            /* num = (i * off_i) * (y[n-1] - y[0]) */
            double dy_r = psi_r[n - 1] - psi_r[0];
            double dy_i = psi_i[n - 1] - psi_i[0];
            double num_r = -off_i * dy_i;
            double num_i = off_i * dy_r;
            double fac_r = num_r * inv_denom_r - num_i * inv_denom_i;
            double fac_i = num_r * inv_denom_i + num_i * inv_denom_r;
            for (int j = 0; j < n; ++j) {
                psi_r[j] -= (fac_r * qr[j] - fac_i * qi[j]);
                psi_i[j] -= (fac_r * qi[j] + fac_i * qr[j]);
            }
        }
    }
}

static void cn_line_sweep(
    int boundary, int n, int stride, int offset,
    double off_i, const double *orig_diag_i,
    const double *inv_piv_r, const double *inv_piv_i,
    const double *up_r, const double *up_i,
    const double *qr, const double *qi,
    double inv_denom_r, double inv_denom_i,
    double *psi_r, double *psi_i,
    double *line_r, double *line_i,
    double *rhs_r, double *rhs_i,
    double *gr, double *gi,
    double *out_r, double *out_i
) {
    for (int k = 0; k < n; ++k) {
        int idx = offset + k * stride;
        line_r[k] = psi_r[idx];
        line_i[k] = psi_i[idx];
    }
    for (int k = 0; k < n; ++k) {
        double di = orig_diag_i[k];
        double pr = line_r[k];
        double pi = line_i[k];
        double rr = pr + di * pi;
        double ri = pi - di * pr;
        double sum_r = 0.0;
        double sum_i = 0.0;
        if (k > 0) {
            sum_r += line_r[k - 1];
            sum_i += line_i[k - 1];
        } else if (boundary == 1) {
            sum_r += line_r[n - 1];
            sum_i += line_i[n - 1];
        }
        if (k + 1 < n) {
            sum_r += line_r[k + 1];
            sum_i += line_i[k + 1];
        } else if (boundary == 1) {
            sum_r += line_r[0];
            sum_i += line_i[0];
        }
        rhs_r[k] = rr + off_i * sum_i;
        rhs_i[k] = ri - off_i * sum_r;
    }

    thomas_solve_factored(n, off_i, inv_piv_r, inv_piv_i, up_r, up_i,
                          rhs_r, rhs_i, gr, gi, out_r, out_i);

    if (boundary == 1) {
        double dy_r = out_r[n - 1] - out_r[0];
        double dy_i = out_i[n - 1] - out_i[0];
        double num_r = -off_i * dy_i;
        double num_i = off_i * dy_r;
        double fac_r = num_r * inv_denom_r - num_i * inv_denom_i;
        double fac_i = num_r * inv_denom_i + num_i * inv_denom_r;
        for (int k = 0; k < n; ++k) {
            out_r[k] -= (fac_r * qr[k] - fac_i * qi[k]);
            out_i[k] -= (fac_r * qi[k] + fac_i * qr[k]);
        }
    }

    for (int k = 0; k < n; ++k) {
        int idx = offset + k * stride;
        psi_r[idx] = out_r[k];
        psi_i[idx] = out_i[k];
    }
}

void cn_2d_adi_steps(
    int boundary, int nx, int ny, int steps,
    double dx, double dy, double dt, double mass, double hbar,
    const double *V, double *psi_r, double *psi_i, double *work
) {
    if (steps <= 0 || dt == 0.0) return;

    int n_tot = nx * ny;
    int n_max = (nx > ny) ? nx : ny;
    double kx = (hbar * hbar) / (2.0 * mass * dx * dx);
    double ky = (hbar * hbar) / (2.0 * mass * dy * dy);
    double tau_x = (0.5 * dt) / (2.0 * hbar);
    double tau_y = dt / (2.0 * hbar);
    double off_x = -tau_x * kx;
    double off_y = -tau_y * ky;

    /* Workspace layout: precomputed x-row factors (7 * n_tot + 2 * ny),
       y-col factors (7 * n_tot + 2 * nx), and line scratch (11 * n_max). */
    double *ptr = work;
    double *x_orig = ptr; ptr += n_tot;
    double *x_ipr  = ptr; ptr += n_tot;
    double *x_ipi  = ptr; ptr += n_tot;
    double *x_upr  = ptr; ptr += n_tot;
    double *x_upi  = ptr; ptr += n_tot;
    double *x_qr   = ptr; ptr += n_tot;
    double *x_qi   = ptr; ptr += n_tot;
    double *x_idr  = ptr; ptr += ny;
    double *x_idi  = ptr; ptr += ny;

    double *y_orig = ptr; ptr += n_tot;
    double *y_ipr  = ptr; ptr += n_tot;
    double *y_ipi  = ptr; ptr += n_tot;
    double *y_upr  = ptr; ptr += n_tot;
    double *y_upi  = ptr; ptr += n_tot;
    double *y_qr   = ptr; ptr += n_tot;
    double *y_qi   = ptr; ptr += n_tot;
    double *y_idr  = ptr; ptr += nx;
    double *y_idi  = ptr; ptr += nx;

    double *diag_tmp = ptr; ptr += n_max;
    double *line_r   = ptr; ptr += n_max;
    double *line_i   = ptr; ptr += n_max;
    double *rhs_r    = ptr; ptr += n_max;
    double *rhs_i    = ptr; ptr += n_max;
    double *gr       = ptr; ptr += n_max;
    double *gi       = ptr; ptr += n_max;
    double *out_r    = ptr; ptr += n_max;
    double *out_i    = ptr; ptr += n_max;
    double *ur_vec   = ptr; ptr += n_max;
    double *ui_vec   = ptr; ptr += n_max;

    /* Factor every x-row once for C_x(dt/2). */
    for (int j = 0; j < ny; ++j) {
        int base = j * nx;
        for (int i = 0; i < nx; ++i) {
            double d = tau_x * (2.0 * kx + 0.5 * V[base + i]);
            x_orig[base + i] = d;
            diag_tmp[i] = d;
        }
        if (boundary == 1) {
            diag_tmp[0] += off_x;
            diag_tmp[nx - 1] += off_x;
        }
        thomas_factor_imag_off(nx, off_x, diag_tmp, x_ipr + base, x_ipi + base, x_upr + base, x_upi + base);
        if (boundary == 1) {
            for (int i = 0; i < nx; ++i) {
                ur_vec[i] = 0.0;
                ui_vec[i] = 0.0;
            }
            ur_vec[0] = 1.0;
            ur_vec[nx - 1] = -1.0;
            thomas_solve_factored(nx, off_x, x_ipr + base, x_ipi + base, x_upr + base, x_upi + base,
                                  ur_vec, ui_vec, gr, gi, x_qr + base, x_qi + base);
            double dq_r = x_qr[base + nx - 1] - x_qr[base];
            double dq_i = x_qi[base + nx - 1] - x_qi[base];
            c_inv(1.0 - off_x * dq_i, off_x * dq_r, &x_idr[j], &x_idi[j]);
        } else {
            x_idr[j] = 0.0;
            x_idi[j] = 0.0;
        }
    }

    /* Factor every y-column once for C_y(dt). */
    for (int i = 0; i < nx; ++i) {
        int base = i * ny;
        for (int j = 0; j < ny; ++j) {
            double d = tau_y * (2.0 * ky + 0.5 * V[j * nx + i]);
            y_orig[base + j] = d;
            diag_tmp[j] = d;
        }
        if (boundary == 1) {
            diag_tmp[0] += off_y;
            diag_tmp[ny - 1] += off_y;
        }
        thomas_factor_imag_off(ny, off_y, diag_tmp, y_ipr + base, y_ipi + base, y_upr + base, y_upi + base);
        if (boundary == 1) {
            for (int j = 0; j < ny; ++j) {
                ur_vec[j] = 0.0;
                ui_vec[j] = 0.0;
            }
            ur_vec[0] = 1.0;
            ur_vec[ny - 1] = -1.0;
            thomas_solve_factored(ny, off_y, y_ipr + base, y_ipi + base, y_upr + base, y_upi + base,
                                  ur_vec, ui_vec, gr, gi, y_qr + base, y_qi + base);
            double dq_r = y_qr[base + ny - 1] - y_qr[base];
            double dq_i = y_qi[base + ny - 1] - y_qi[base];
            c_inv(1.0 - off_y * dq_i, off_y * dq_r, &y_idr[i], &y_idi[i]);
        } else {
            y_idr[i] = 0.0;
            y_idi[i] = 0.0;
        }
    }

    for (int s = 0; s < steps; ++s) {
        /* Sweep 1: C_x(dt/2) */
        for (int j = 0; j < ny; ++j) {
            int base = j * nx;
            cn_line_sweep(boundary, nx, 1, base, off_x, x_orig + base,
                          x_ipr + base, x_ipi + base, x_upr + base, x_upi + base,
                          x_qr + base, x_qi + base, x_idr[j], x_idi[j],
                          psi_r, psi_i, line_r, line_i, rhs_r, rhs_i, gr, gi, out_r, out_i);
        }
        /* Sweep 2: C_y(dt) */
        for (int i = 0; i < nx; ++i) {
            int base = i * ny;
            cn_line_sweep(boundary, ny, nx, i, off_y, y_orig + base,
                          y_ipr + base, y_ipi + base, y_upr + base, y_upi + base,
                          y_qr + base, y_qi + base, y_idr[i], y_idi[i],
                          psi_r, psi_i, line_r, line_i, rhs_r, rhs_i, gr, gi, out_r, out_i);
        }
        /* Sweep 3: C_x(dt/2) */
        for (int j = 0; j < ny; ++j) {
            int base = j * nx;
            cn_line_sweep(boundary, nx, 1, base, off_x, x_orig + base,
                          x_ipr + base, x_ipi + base, x_upr + base, x_upi + base,
                          x_qr + base, x_qi + base, x_idr[j], x_idi[j],
                          psi_r, psi_i, line_r, line_i, rhs_r, rhs_i, gr, gi, out_r, out_i);
        }
    }
}
"""

_LIB_CACHE: ctypes.CDLL | None = None
_LIB_TRIED = False


def _load_c99_library() -> ctypes.CDLL | None:
    """Compile and bind the C99 Crank-Nicolson kernels once per process."""
    global _LIB_CACHE, _LIB_TRIED
    if _LIB_TRIED:
        return _LIB_CACHE
    _LIB_TRIED = True
    try:
        lib = build_float_library(_C99_SOURCE)
        c_int = ctypes.c_int
        c_dbl = ctypes.c_double
        p_dbl = ctypes.POINTER(c_dbl)
        lib.cn_1d_steps.argtypes = [
            c_int, c_int, c_int, c_dbl, c_dbl, c_dbl, c_dbl, p_dbl, p_dbl, p_dbl, p_dbl
        ]
        lib.cn_1d_steps.restype = None
        lib.cn_2d_adi_steps.argtypes = [
            c_int, c_int, c_int, c_int, c_dbl, c_dbl, c_dbl, c_dbl, c_dbl, p_dbl, p_dbl, p_dbl, p_dbl
        ]
        lib.cn_2d_adi_steps.restype = None
        _LIB_CACHE = lib
    except RuntimeError:
        _LIB_CACHE = None
    return _LIB_CACHE


def _buf(arr: array.array):
    """Return a ctypes double array view over an array.array('d')."""
    return (ctypes.c_double * len(arr)).from_buffer(arr)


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
    """1D unitary Crank-Nicolson Schrodinger solver with C99 Thomas / Sherman-Morrison kernel."""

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
        backend: str = "auto",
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
        if backend not in ("auto", "c99", "python"):
            raise ValueError(f"backend must be 'auto', 'c99', or 'python' (got {backend!r})")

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
        self._work = array.array("d", [0.0] * (14 * n))

        lib = None if backend == "python" else _load_c99_library()
        if backend == "c99" and lib is None:
            raise RuntimeError("C99 compiler unavailable for QuantumWave1D")
        self._lib = lib
        self.backend = "c99" if lib is not None else "python"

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

        if self._lib is not None:
            self._lib.cn_1d_steps(
                self._bcode,
                self.nx,
                int(steps),
                self.dx,
                dt,
                self.mass,
                self.hbar,
                _buf(self._v),
                _buf(self._re),
                _buf(self._im),
                _buf(self._work),
            )
        else:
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
    """2D unitary ADI Crank-Nicolson Schrodinger solver with compiled C99 line sweeps."""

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
        backend: str = "auto",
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
        if backend not in ("auto", "c99", "python"):
            raise ValueError(f"backend must be 'auto', 'c99', or 'python' (got {backend!r})")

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
        n_max = max(self.nx, self.ny)
        work_len = 14 * n_tot + 2 * (self.nx + self.ny) + 11 * n_max
        self._work = array.array("d", [0.0] * work_len)

        lib = None if backend == "python" else _load_c99_library()
        if backend == "c99" and lib is None:
            raise RuntimeError("C99 compiler unavailable for QuantumWave2D")
        self._lib = lib
        self.backend = "c99" if lib is not None else "python"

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

        if self._lib is not None:
            self._lib.cn_2d_adi_steps(
                self._bcode,
                self.nx,
                self.ny,
                int(steps),
                self.dx,
                self.dy,
                dt,
                self.mass,
                self.hbar,
                _buf(self._v),
                _buf(self._re),
                _buf(self._im),
                _buf(self._work),
            )
        else:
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
    backend: str = "auto",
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
    backend: str = "auto",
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
