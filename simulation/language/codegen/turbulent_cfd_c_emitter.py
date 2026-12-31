"""Pure-Python ISO C99 code generators for turbulent RANS/LES and compressible reacting CFD.

Emits standalone zero-dependency ISO C99 sources (`-std=c99 -Wall -Wextra` with zero warnings)
matching `FluidProjection2D`, `CompressibleReacting1D`, and `CompressibleReacting2D` step for step.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class EmittedC99:
    """Container holding emitted ISO C99 source text and kernel metadata."""

    name: str
    solver_kind: str
    source_code: str
    nx: int
    ny: int
    steps: int


def _c_array_f64(name: str, values: list[float]) -> str:
    """Format a Python float list as a static const C99 double array with 17-digit precision."""
    if not values:
        return f"static const double {name}[1] = {{0.0}};\n"
    rows = []
    for k in range(0, len(values), 8):
        rows.append("  " + ", ".join(f"{float(v):.17g}" for v in values[k : k + 8]))
    return f"static const double {name}[{len(values)}] = {{\n" + ",\n".join(rows) + "\n};\n"


def _c_i32_arr(name: str, values: list[int]) -> str:
    """Format a Python int list as a static const C99 int array."""
    if not values:
        return f"static const int {name}[1] = {{0}};\n"
    rows = []
    for k in range(0, len(values), 16):
        rows.append("  " + ", ".join(str(int(v)) for v in values[k : k + 16]))
    return f"static const int {name}[{len(values)}] = {{\n" + ",\n".join(rows) + "\n};\n"


def _emit_parabolic_channel_c(
    solver: Any,
    dt: float,
    steps: int,
    *,
    name: str,
    u_inlet: float,
    nu: float,
) -> EmittedC99:
    """Emit standalone ISO C99 staggered-MAC channel solver with parabolic inflow and solid mask."""
    from simulation.solvers.fluid_projection import (
        K_EPS_C_1E,
        K_EPS_C_2E,
        K_EPS_C_MU,
        K_EPS_SIGMA_E,
        K_EPS_SIGMA_K,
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
    )

    nx, ny = int(solver.nx), int(solver.ny)
    n_p = nx * ny
    n_u = (nx + 1) * ny
    n_v = nx * (ny + 1)
    ly = float(solver.Ly)
    dx = float(solver.dx)
    dy = float(solver.dy)
    model_map = {"laminar": 0, "smagorinsky_les": 1, "k_epsilon": 2, "k_omega_sst": 3}
    tcode = model_map[solver.turbulence_model]
    wf_flag = 1 if solver.wall_function else 0

    solid_raw = getattr(solver, "solid", None)
    solid_mask = [1 if flag else 0 for flag in solid_raw] if solid_raw is not None else [0] * n_p
    has_solid = 1 if any(solid_mask) else 0

    # Build staggered wall-mode initial face arrays from solver cell or face arrays.
    u_init = [0.0] * n_u
    v_init = [0.0] * n_v
    if int(solver._bcode) == 1 and len(solver.u_face) == n_u and len(solver.v_face) == n_v:
        u_init[:] = [float(val) for val in solver.u_face]
        v_init[:] = [float(val) for val in solver.v_face]
    else:
        u_c = list(solver.u)
        v_c = list(solver.v)
        us = nx + 1
        for j in range(ny):
            yc = (j + 0.5) * dy
            u_prof = 4.0 * u_inlet * yc * (ly - yc) / (ly * ly)
            u_init[j * us] = u_prof
            for i in range(1, nx):
                u_init[j * us + i] = 0.5 * (u_c[j * nx + i - 1] + u_c[j * nx + i])
            u_init[j * us + nx] = u_init[j * us + nx - 1]
        for j in range(1, ny):
            for i in range(nx):
                v_init[j * nx + i] = 0.5 * (v_c[(j - 1) * nx + i] + v_c[j * nx + i])
    # Ensure parabolic inflow profile at x = 0 and no-slip on solid faces.
    us = nx + 1
    for j in range(ny):
        yc = (j + 0.5) * dy
        u_init[j * us] = 4.0 * u_inlet * yc * (ly - yc) / (ly * ly)
    if has_solid:
        for j in range(ny):
            for i in range(nx):
                if solid_mask[j * nx + i]:
                    u_init[j * us + i] = 0.0
                    u_init[j * us + i + 1] = 0.0
                    v_init[j * nx + i] = 0.0
                    v_init[(j + 1) * nx + i] = 0.0

    arrays = "".join(
        [
            _c_array_f64("UF_INIT", u_init),
            _c_array_f64("VF_INIT", v_init),
            _c_array_f64("P_INIT", list(solver.p)),
            _c_array_f64("NUT_INIT", list(solver.nu_t)),
            _c_array_f64("K_INIT", list(solver.k_field)),
            _c_array_f64("EPS_INIT", list(solver.eps_field)),
            _c_array_f64("OMEGA_INIT", list(solver.omega_field)),
            _c_array_f64("WALL_DIST", list(solver._wall_dist)),
            _c_i32_arr("SOLID_MASK", solid_mask),
        ]
    )

    code = f"""/* Standalone ISO C99 parabolic-inflow channel kernel for {name} ({nx}x{ny}) */
#define _POSIX_C_SOURCE 199309L
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#define NX {nx}
#define NY {ny}
#define NP {n_p}
#define NU_FACE {n_u}
#define NV_FACE {n_v}
#define TCODE {tcode}
#define USE_WF {wf_flag}
#define HAS_SOLID {has_solid}
#define STEPS {int(steps)}
#define MAX_CG_ITER {int(solver.max_cg_iter)}

static const double DT = {float(dt):.17g};
static const double LY = {ly:.17g};
static const double DX = {dx:.17g};
static const double DY = {dy:.17g};
static const double NU = {float(nu):.17g};
static const double RHO = {float(solver.rho):.17g};
static const double INFLOW_U = {float(u_inlet):.17g};
static const double POISSON_TOL = {float(solver.poisson_tol):.17g};
static const double SMAG_CS = {float(solver.smagorinsky_cs):.17g};
static const double VD_A_PLUS = {float(solver.van_driest_a_plus):.17g};
static const double MAX_NUT_RATIO = {float(solver.max_eddy_viscosity_ratio):.17g};

static const double KE_CMU = {K_EPS_C_MU:.17g};
static const double KE_C1E = {K_EPS_C_1E:.17g};
static const double KE_C2E = {K_EPS_C_2E:.17g};
static const double KE_SIGK = {K_EPS_SIGMA_K:.17g};
static const double KE_SIGE = {K_EPS_SIGMA_E:.17g};
static const double SST_BS = {SST_BETA_STAR:.17g};
static const double SST_A1 = {SST_A1:.17g};
static const double SST_SK1 = {SST_SIGMA_K1:.17g};
static const double SST_SK2 = {SST_SIGMA_K2:.17g};
static const double SST_SW1 = {SST_SIGMA_W1:.17g};
static const double SST_SW2 = {SST_SIGMA_W2:.17g};
static const double SST_B1 = {SST_BETA1:.17g};
static const double SST_B2 = {SST_BETA2:.17g};
static const double SST_G1 = {SST_GAMMA1:.17g};
static const double SST_G2 = {SST_GAMMA2:.17g};
static const double K_FLOOR = 1e-12;
static const double EPS_FLOOR = 1e-12;
static const double OMEGA_FLOOR = 1e-6;
static const double CD_KW_FLOOR = 1e-10;

{arrays}
static double wall_time_ms(void) {{
  struct timespec ts;
  clock_gettime(CLOCK_MONOTONIC, &ts);
  return 1000.0 * (double)ts.tv_sec + 1e-6 * (double)ts.tv_nsec;
}}

static double inflow_u_at(int j) {{
  double yc = ((double)j + 0.5) * DY;
  return 4.0 * INFLOW_U * yc * (LY - yc) / (LY * LY);
}}

static int is_solid_cell(int i, int j) {{
  if (!HAS_SOLID) return 0;
  if (i < 0 || i >= NX || j < 0 || j >= NY) return 0;
  return SOLID_MASK[j * NX + i];
}}

static void enforce_channel_and_solid_faces(double *uf, double *vf) {{
  int us = NX + 1;
  for (int j = 0; j < NY; ++j) {{
    uf[j * us] = inflow_u_at(j);
    uf[j * us + NX] = uf[j * us + NX - 1];
  }}
  for (int i = 0; i < NX; ++i) {{
    vf[i] = 0.0;
    vf[NY * NX + i] = 0.0;
  }}
  if (HAS_SOLID) {{
    for (int j = 0; j < NY; ++j) {{
      int urow = j * us;
      int row = j * NX;
      for (int i = 0; i < NX; ++i) {{
        if (SOLID_MASK[row + i]) {{
          uf[urow + i] = 0.0;
          uf[urow + i + 1] = 0.0;
          vf[row + i] = 0.0;
          vf[row + NX + i] = 0.0;
        }}
      }}
    }}
  }}
}}

static double van_driest(double y_plus) {{
  if (y_plus <= 0.0 || VD_A_PLUS <= 0.0) return 0.0;
  return 1.0 - exp(-y_plus / VD_A_PLUS);
}}

static void sst_blend(double kv, double wv, double d_w, double grad_dot, double *f1_out, double *f2_out) {{
  double k_s = kv > K_FLOOR ? kv : K_FLOOR;
  double w_s = wv > OMEGA_FLOOR ? wv : OMEGA_FLOOR;
  double d_s = d_w > 1e-12 ? d_w : 1e-12;
  double cd_kw = 2.0 * SST_SW2 * grad_dot / w_s;
  if (cd_kw < CD_KW_FLOOR) cd_kw = CD_KW_FLOOR;
  double sk = sqrt(k_s);
  double t1 = sk / (SST_BS * w_s * d_s);
  double t2 = 500.0 * NU / (d_s * d_s * w_s);
  double t3 = 4.0 * SST_SW2 * k_s / (cd_kw * d_s * d_s);
  double m1 = t1 > t2 ? t1 : t2;
  double arg1 = m1 < t3 ? m1 : t3;
  double a2 = arg1 * arg1;
  *f1_out = tanh(a2 * a2);
  double arg2 = (2.0 * t1) > t2 ? (2.0 * t1) : t2;
  *f2_out = tanh(arg2 * arg2);
}}

static void sync_cells(const double *uf, const double *vf, double *uc, double *vc) {{
  int us = NX + 1;
  for (int j = 0; j < NY; ++j) {{
    int row = j * NX;
    int urow = j * us;
    for (int i = 0; i < NX; ++i) {{
      if (HAS_SOLID && SOLID_MASK[row + i]) {{
        uc[row + i] = 0.0;
        vc[row + i] = 0.0;
      }} else {{
        uc[row + i] = 0.5 * (uf[urow + i] + uf[urow + i + 1]);
        vc[row + i] = 0.5 * (vf[row + i] + vf[row + NX + i]);
      }}
    }}
  }}
}}

static void cell_strain_mag(const double *uc, const double *vc, double *smag) {{
  double inv_2dx = 0.5 / DX, inv_2dy = 0.5 / DY;
  for (int j = 0; j < NY; ++j) {{
    int row = j * NX;
    double u_in = inflow_u_at(j);
    for (int i = 0; i < NX; ++i) {{
      int k = row + i;
      if (HAS_SOLID && SOLID_MASK[k]) {{ smag[k] = 0.0; continue; }}
      double ul = i > 0 ? (is_solid_cell(i - 1, j) ? -uc[k] : uc[k - 1]) : (2.0 * u_in - uc[k]);
      double ur = i + 1 < NX ? (is_solid_cell(i + 1, j) ? -uc[k] : uc[k + 1]) : uc[k];
      double ud = j > 0 ? (is_solid_cell(i, j - 1) ? -uc[k] : uc[k - NX]) : -uc[k];
      double uu = j + 1 < NY ? (is_solid_cell(i, j + 1) ? -uc[k] : uc[k + NX]) : -uc[k];
      double vl = i > 0 ? (is_solid_cell(i - 1, j) ? -vc[k] : vc[k - 1]) : -vc[k];
      double vr = i + 1 < NX ? (is_solid_cell(i + 1, j) ? -vc[k] : vc[k + 1]) : vc[k];
      double vd = j > 0 ? (is_solid_cell(i, j - 1) ? -vc[k] : vc[k - NX]) : -vc[k];
      double vu = j + 1 < NY ? (is_solid_cell(i, j + 1) ? -vc[k] : vc[k + NX]) : -vc[k];
      double dudx = (ur - ul) * inv_2dx;
      double dudy = (uu - ud) * inv_2dy;
      double dvdx = (vr - vl) * inv_2dx;
      double dvdy = (vu - vd) * inv_2dy;
      double shr = dudy + dvdx;
      smag[k] = sqrt(2.0 * (dudx * dudx + dvdy * dvdy) + shr * shr);
    }}
  }}
}}

/* Channel SPD -Laplacian: Neumann on inlet, top/bottom walls, and solid faces; Dirichlet p=0 at outflow. */
static void apply_neg_lap_channel(const double *x, double *out, double inv_dx2, double inv_dy2) {{
  for (int j = 0; j < NY; ++j) {{
    int row = j * NX;
    for (int i = 0; i < NX; ++i) {{
      int k = row + i;
      if (HAS_SOLID && SOLID_MASK[k]) {{ out[k] = 0.0; continue; }}
      double c = x[k];
      double acc = 0.0;
      if (i > 0 && !is_solid_cell(i - 1, j)) acc += (c - x[k - 1]) * inv_dx2;
      if (i + 1 < NX) {{
        if (!is_solid_cell(i + 1, j)) acc += (c - x[k + 1]) * inv_dx2;
      }} else {{
        acc += 2.0 * c * inv_dx2;
      }}
      if (j > 0 && !is_solid_cell(i, j - 1)) acc += (c - x[k - NX]) * inv_dy2;
      if (j + 1 < NY && !is_solid_cell(i, j + 1)) acc += (c - x[k + NX]) * inv_dy2;
      out[k] = acc;
    }}
  }}
}}

static void cg_poisson_channel(double scale_div, const double *rhs, double *p,
                               double *b, double *r, double *z, double *d, double *ad, double *inv_diag) {{
  double inv_dx2 = 1.0 / (DX * DX), inv_dy2 = 1.0 / (DY * DY);
  double b_inf = 0.0;
  for (int j = 0; j < NY; ++j) {{
    int row = j * NX;
    for (int i = 0; i < NX; ++i) {{
      int k = row + i;
      if (HAS_SOLID && SOLID_MASK[k]) {{
        p[k] = 0.0;
        b[k] = 0.0;
        inv_diag[k] = 0.0;
        r[k] = 0.0;
        z[k] = 0.0;
        d[k] = 0.0;
        continue;
      }}
      double dg = 0.0;
      if (i > 0 && !is_solid_cell(i - 1, j)) dg += inv_dx2;
      if (i + 1 < NX) {{
        if (!is_solid_cell(i + 1, j)) dg += inv_dx2;
      }} else {{
        dg += 2.0 * inv_dx2;
      }}
      if (j > 0 && !is_solid_cell(i, j - 1)) dg += inv_dy2;
      if (j + 1 < NY && !is_solid_cell(i, j + 1)) dg += inv_dy2;
      inv_diag[k] = dg > 0.0 ? 1.0 / dg : 0.0;
      b[k] = rhs[k];
      double ab = fabs(b[k]);
      if (ab > b_inf) b_inf = ab;
    }}
  }}
  if (b_inf == 0.0) {{
    for (int k = 0; k < NP; ++k) p[k] = 0.0;
    return;
  }}

  /* Warm-start residual r = b - A*p using previous pressure iterate. */
  apply_neg_lap_channel(p, ad, inv_dx2, inv_dy2);
  double rz = 0.0;
  for (int k = 0; k < NP; ++k) {{
    if (HAS_SOLID && SOLID_MASK[k]) {{ r[k] = 0.0; z[k] = 0.0; d[k] = 0.0; continue; }}
    r[k] = b[k] - ad[k];
    z[k] = inv_diag[k] * r[k];
    d[k] = z[k];
    rz += r[k] * z[k];
  }}
  double res_target = POISSON_TOL * (1.0 + b_inf);
  double div_target = scale_div > 0.0 ? (POISSON_TOL / scale_div) : POISSON_TOL;
  if (div_target < res_target) res_target = div_target;

  for (int it = 0; it < MAX_CG_ITER; ++it) {{
    double rmax = 0.0;
    for (int k = 0; k < NP; ++k) {{
      double ar = fabs(r[k]);
      if (ar > rmax) rmax = ar;
    }}
    if (rmax <= res_target) break;
    apply_neg_lap_channel(d, ad, inv_dx2, inv_dy2);
    double dad = 0.0;
    for (int k = 0; k < NP; ++k) dad += d[k] * ad[k];
    if (dad <= 0.0) break;
    double alpha = rz / dad;
    double rz_new = 0.0;
    for (int k = 0; k < NP; ++k) {{
      p[k] += alpha * d[k];
      r[k] -= alpha * ad[k];
      z[k] = inv_diag[k] * r[k];
      rz_new += r[k] * z[k];
    }}
    if (rz == 0.0) break;
    double beta = rz_new / rz;
    for (int k = 0; k < NP; ++k) d[k] = z[k] + beta * d[k];
    rz = rz_new;
  }}
}}

static void project_uv_channel(double *uf, double *vf, double *p, double *rhs,
                               double *b, double *r, double *z, double *d, double *ad, double *inv_diag) {{
  int us = NX + 1;
  double inv_dx = 1.0 / DX, inv_dy = 1.0 / DY;
  double rho_dt = RHO / DT, dt_rho = DT / RHO;
  enforce_channel_and_solid_faces(uf, vf);
  for (int j = 0; j < NY; ++j) {{
    int urow = j * us, row = j * NX;
    for (int i = 0; i < NX; ++i) {{
      int k = row + i;
      if (HAS_SOLID && SOLID_MASK[k]) {{ rhs[k] = 0.0; continue; }}
      double div = (uf[urow + i + 1] - uf[urow + i]) * inv_dx
                 + (vf[(j + 1) * NX + i] - vf[row + i]) * inv_dy;
      rhs[k] = -rho_dt * div;
    }}
  }}
  cg_poisson_channel(dt_rho, rhs, p, b, r, z, d, ad, inv_diag);
  for (int j = 0; j < NY; ++j) {{
    int urow = j * us, row = j * NX;
    for (int i = 1; i < NX; ++i) {{
      if (is_solid_cell(i - 1, j) || is_solid_cell(i, j)) uf[urow + i] = 0.0;
      else uf[urow + i] -= dt_rho * (p[row + i] - p[row + i - 1]) * inv_dx;
    }}
    /* Open outflow face at x = LX with p_ghost = 0 at distance DX/2. */
    if (is_solid_cell(NX - 1, j)) uf[urow + NX] = 0.0;
    else uf[urow + NX] -= dt_rho * (0.0 - p[row + NX - 1]) * (2.0 * inv_dx);
  }}
  for (int j = 1; j < NY; ++j) {{
    int row = j * NX;
    for (int i = 0; i < NX; ++i) {{
      if (is_solid_cell(i, j - 1) || is_solid_cell(i, j)) vf[row + i] = 0.0;
      else vf[row + i] -= dt_rho * (p[row + i] - p[row - NX + i]) * inv_dy;
    }}
  }}
}}

static void compute_rhs_channel(const double *uf, const double *vf, const double *nu_t,
                                double *ru, double *rv) {{
  int us = NX + 1;
  double inv_dx = 1.0 / DX, inv_dy = 1.0 / DY;
  double inv_dx2 = inv_dx * inv_dx, inv_dy2 = inv_dy * inv_dy;
  for (int k = 0; k < NU_FACE; ++k) ru[k] = 0.0;
  for (int k = 0; k < NV_FACE; ++k) rv[k] = 0.0;

  for (int j = 0; j < NY; ++j) {{
    int urow = j * us, row = j * NX;
    for (int i = 1; i < NX; ++i) {{
      if (is_solid_cell(i - 1, j) || is_solid_cell(i, j)) continue;
      double uc = uf[urow + i];
      double ul = uf[urow + i - 1];
      double ur = uf[urow + i + 1];
      int s_d = (j > 0) ? (is_solid_cell(i - 1, j - 1) || is_solid_cell(i, j - 1)) : 1;
      int s_u = (j + 1 < NY) ? (is_solid_cell(i - 1, j + 1) || is_solid_cell(i, j + 1)) : 1;
      double ud = s_d ? -uc : uf[urow - us + i];
      double uu = s_u ? -uc : uf[urow + us + i];
      double ue = 0.5 * (uc + ur), uw = 0.5 * (ul + uc);
      double un = s_u ? 0.0 : 0.5 * (uc + uu);
      double u_s = s_d ? 0.0 : 0.5 * (ud + uc);
      double vn = 0.5 * (vf[(j + 1) * NX + i - 1] + vf[(j + 1) * NX + i]);
      double vs = 0.5 * (vf[j * NX + i - 1] + vf[j * NX + i]);
      double conv = -((ue * ue - uw * uw) * inv_dx + (un * vn - u_s * vs) * inv_dy);
      if (TCODE == 0) {{
        ru[urow + i] = conv + NU * ((ur - 2.0 * uc + ul) * inv_dx2 + (uu - 2.0 * uc + ud) * inv_dy2);
      }} else {{
        double ne = NU + nu_t[row + i];
        double nw = NU + nu_t[row + i - 1];
        double nn = s_u ? (NU + 0.5 * (nu_t[row + i - 1] + nu_t[row + i]))
                        : (NU + 0.25 * (nu_t[row + i - 1] + nu_t[row + i] + nu_t[row + NX + i - 1] + nu_t[row + NX + i]));
        double ns = s_d ? (NU + 0.5 * (nu_t[row + i - 1] + nu_t[row + i]))
                        : (NU + 0.25 * (nu_t[row - NX + i - 1] + nu_t[row - NX + i] + nu_t[row + i - 1] + nu_t[row + i]));
        ru[urow + i] = conv + (ne * (ur - uc) - nw * (uc - ul)) * inv_dx2
                            + (nn * (uu - uc) - ns * (uc - ud)) * inv_dy2;
      }}
    }}
  }}
  for (int j = 1; j < NY; ++j) {{
    int vrow = j * NX;
    for (int i = 0; i < NX; ++i) {{
      if (is_solid_cell(i, j - 1) || is_solid_cell(i, j)) continue;
      double vc = vf[vrow + i];
      double vd = vf[vrow - NX + i], vu = vf[vrow + NX + i];
      int s_l = (i > 0) ? (is_solid_cell(i - 1, j - 1) || is_solid_cell(i - 1, j)) : 1;
      int s_r = (i + 1 < NX) ? (is_solid_cell(i + 1, j - 1) || is_solid_cell(i + 1, j)) : 0;
      double vl = s_l ? -vc : vf[vrow + i - 1];
      double vr = (i + 1 < NX) ? (s_r ? -vc : vf[vrow + i + 1]) : vc;
      double v_n = 0.5 * (vc + vu), v_s = 0.5 * (vd + vc);
      double v_w = s_l ? 0.0 : 0.5 * (vl + vc);
      double v_e = (i + 1 < NX) ? (s_r ? 0.0 : 0.5 * (vc + vr)) : vc;
      double u_e = 0.5 * (uf[(j - 1) * us + i + 1] + uf[j * us + i + 1]);
      double u_w = 0.5 * (uf[(j - 1) * us + i] + uf[j * us + i]);
      double conv_v = -((u_e * v_e - u_w * v_w) * inv_dx + (v_n * v_n - v_s * v_s) * inv_dy);
      if (TCODE == 0) {{
        rv[vrow + i] = conv_v + NU * ((vr - 2.0 * vc + vl) * inv_dx2 + (vu - 2.0 * vc + vd) * inv_dy2);
      }} else {{
        double vn_n = NU + nu_t[vrow + i];
        double vn_s = NU + nu_t[vrow - NX + i];
        double vn_w = s_l ? (NU + 0.5 * (nu_t[vrow - NX + i] + nu_t[vrow + i]))
                          : (NU + 0.25 * (nu_t[vrow - NX + i - 1] + nu_t[vrow - NX + i] + nu_t[vrow + i - 1] + nu_t[vrow + i]));
        double vn_e = (i + 1 < NX && !s_r)
                          ? (NU + 0.25 * (nu_t[vrow - NX + i] + nu_t[vrow - NX + i + 1] + nu_t[vrow + i] + nu_t[vrow + i + 1]))
                          : (NU + 0.5 * (nu_t[vrow - NX + i] + nu_t[vrow + i]));
        rv[vrow + i] = conv_v + (vn_e * (vr - vc) - vn_w * (vc - vl)) * inv_dx2
                              + (vn_n * (vu - vc) - vn_s * (vc - vd)) * inv_dy2;
      }}
    }}
  }}
}}

static void scalar_adv_diff_channel(const double *uf, const double *vf, const double *phi,
                                    const double *gamma_d, double *out) {{
  int us = NX + 1;
  double inv_dx = 1.0 / DX, inv_dy = 1.0 / DY;
  double inv_dx2 = inv_dx * inv_dx, inv_dy2 = inv_dy * inv_dy;
  for (int j = 0; j < NY; ++j) {{
    int row = j * NX, urow = j * us;
    for (int i = 0; i < NX; ++i) {{
      int k = row + i;
      if (HAS_SOLID && SOLID_MASK[k]) {{ out[k] = 0.0; continue; }}
      double pc = phi[k];
      double uw = uf[urow + i], ue = uf[urow + i + 1];
      double vs = vf[row + i], vn = vf[(j + 1) * NX + i];
      double fw = 0.0, dw = 0.0, fe = 0.0, de = 0.0, fs = 0.0, ds = 0.0, fn = 0.0, dn = 0.0;
      if (i > 0 && !is_solid_cell(i - 1, j)) {{
        double pl = phi[k - 1], gw = 0.5 * (gamma_d[k] + gamma_d[k - 1]);
        fw = uw * (uw >= 0.0 ? pl : pc);
        dw = gw * (pc - pl) * inv_dx2;
      }}
      if (i + 1 < NX && !is_solid_cell(i + 1, j)) {{
        double pr = phi[k + 1], ge = 0.5 * (gamma_d[k] + gamma_d[k + 1]);
        fe = ue * (ue >= 0.0 ? pc : pr);
        de = ge * (pr - pc) * inv_dx2;
      }}
      if (j > 0 && !is_solid_cell(i, j - 1)) {{
        double pd = phi[k - NX], gs = 0.5 * (gamma_d[k] + gamma_d[k - NX]);
        fs = vs * (vs >= 0.0 ? pd : pc);
        ds = gs * (pc - pd) * inv_dy2;
      }}
      if (j + 1 < NY && !is_solid_cell(i, j + 1)) {{
        double pu = phi[k + NX], gn = 0.5 * (gamma_d[k] + gamma_d[k + NX]);
        fn = vn * (vn >= 0.0 ? pc : pu);
        dn = gn * (pu - pc) * inv_dy2;
      }}
      out[k] = -((fe - fw) * inv_dx + (fn - fs) * inv_dy) + (de - dw + dn - ds);
    }}
  }}
}}

static void update_smagorinsky_nut_channel(const double *uc, const double *vc, double *nu_t, double *smag) {{
  cell_strain_mag(uc, vc, smag);
  double cs_d = SMAG_CS * sqrt(DX * DY);
  double nu_cap = NU * MAX_NUT_RATIO;
  double inv_nu = 1.0 / NU;
  for (int k = 0; k < NP; ++k) {{
    if (HAS_SOLID && SOLID_MASK[k]) {{ nu_t[k] = 0.0; continue; }}
    double utau = sqrt(NU * smag[k] > 0.0 ? NU * smag[k] : 0.0);
    double damp = van_driest(WALL_DIST[k] * utau * inv_nu);
    double ls = cs_d * damp;
    double nt = ls * ls * smag[k];
    if (nt < 0.0) nt = 0.0;
    if (nt > nu_cap) nt = nu_cap;
    nu_t[k] = nt;
  }}
}}

static void refresh_rans_nut_channel(const double *uc, const double *vc, double *kf, double *ef, double *wf, double *nu_t, double *smag) {{
  double nu_cap = NU * MAX_NUT_RATIO;
  if (TCODE == 2) {{
    for (int k = 0; k < NP; ++k) {{
      if (HAS_SOLID && SOLID_MASK[k]) {{ nu_t[k] = 0.0; continue; }}
      double kv = kf[k] > K_FLOOR ? kf[k] : K_FLOOR;
      double ev = ef[k] > EPS_FLOOR ? ef[k] : EPS_FLOOR;
      kf[k] = kv; ef[k] = ev;
      double nt = KE_CMU * kv * kv / ev;
      if (nt < 0.0) nt = 0.0;
      if (nt > nu_cap) nt = nu_cap;
      nu_t[k] = nt;
      wf[k] = ev / (SST_BS * kv);
    }}
    return;
  }}
  cell_strain_mag(uc, vc, smag);
  double inv_2dx = 0.5 / DX, inv_2dy = 0.5 / DY;
  for (int j = 0; j < NY; ++j) {{
    int row = j * NX;
    for (int i = 0; i < NX; ++i) {{
      int k = row + i;
      if (HAS_SOLID && SOLID_MASK[k]) {{ nu_t[k] = 0.0; continue; }}
      double kv = kf[k] > K_FLOOR ? kf[k] : K_FLOOR;
      double wv = wf[k] > OMEGA_FLOOR ? wf[k] : OMEGA_FLOOR;
      kf[k] = kv; wf[k] = wv;
      double dkdx = (i > 0 && i + 1 < NX) ? (kf[k + 1] - kf[k - 1]) * inv_2dx : 0.0;
      double dwdx = (i > 0 && i + 1 < NX) ? (wf[k + 1] - wf[k - 1]) * inv_2dx : 0.0;
      double dkdy = (j > 0 && j + 1 < NY) ? (kf[k + NX] - kf[k - NX]) * inv_2dy : 0.0;
      double dwdy = (j > 0 && j + 1 < NY) ? (wf[k + NX] - wf[k - NX]) * inv_2dy : 0.0;
      double f1, f2;
      sst_blend(kv, wv, WALL_DIST[k], dkdx * dwdx + dkdy * dwdy, &f1, &f2);
      double den = SST_A1 * wv;
      double sf2 = smag[k] * f2;
      if (sf2 > den) den = sf2;
      double nt = den > 0.0 ? (SST_A1 * kv / den) : 0.0;
      if (nt < 0.0) nt = 0.0;
      if (nt > nu_cap) nt = nu_cap;
      nu_t[k] = nt;
      ef[k] = SST_BS * kv * wv;
    }}
  }}
}}

int main(int argc, char **argv) {{
  int dump = 0;
  int probe_every = 0;
  int probe_i = (NX * 3) / 11;
  int probe_j = NY / 2;
  if (probe_i < 1) probe_i = 1;
  if (probe_i >= NX - 1) probe_i = NX - 2;
  for (int a = 1; a < argc; ++a) {{
    if (strcmp(argv[a], "--dump") == 0) dump = 1;
    else if (strcmp(argv[a], "--probe") == 0 && a + 1 < argc) {{
      probe_every = atoi(argv[++a]);
      if (a + 2 < argc && argv[a + 1][0] != '-') {{
        probe_i = atoi(argv[++a]);
        probe_j = atoi(argv[++a]);
      }}
    }}
  }}
  (void)USE_WF;

  double *uf = (double *)calloc(NU_FACE, sizeof(double));
  double *vf = (double *)calloc(NV_FACE, sizeof(double));
  double *u1 = (double *)calloc(NU_FACE, sizeof(double));
  double *v1 = (double *)calloc(NV_FACE, sizeof(double));
  double *ru1 = (double *)calloc(NU_FACE, sizeof(double));
  double *rv1 = (double *)calloc(NV_FACE, sizeof(double));
  double *ru2 = (double *)calloc(NU_FACE, sizeof(double));
  double *rv2 = (double *)calloc(NV_FACE, sizeof(double));
  double *p = (double *)calloc(NP, sizeof(double));
  double *p1 = (double *)calloc(NP, sizeof(double));
  double *p2 = (double *)calloc(NP, sizeof(double));
  double *uc = (double *)calloc(NP, sizeof(double));
  double *vc = (double *)calloc(NP, sizeof(double));
  double *nu_t = (double *)calloc(NP, sizeof(double));
  double *kf = (double *)calloc(NP, sizeof(double));
  double *ef = (double *)calloc(NP, sizeof(double));
  double *wf = (double *)calloc(NP, sizeof(double));
  double *smag = (double *)calloc(NP, sizeof(double));
  double *rhs = (double *)calloc(NP, sizeof(double));
  double *b = (double *)calloc(NP, sizeof(double));
  double *r = (double *)calloc(NP, sizeof(double));
  double *z = (double *)calloc(NP, sizeof(double));
  double *d = (double *)calloc(NP, sizeof(double));
  double *ad = (double *)calloc(NP, sizeof(double));
  double *inv_diag = (double *)calloc(NP, sizeof(double));
  double *gk = (double *)calloc(NP, sizeof(double));
  double *ge = (double *)calloc(NP, sizeof(double));
  double *tk = (double *)calloc(NP, sizeof(double));
  double *te = (double *)calloc(NP, sizeof(double));
  double *kn = (double *)calloc(NP, sizeof(double));
  double *en = (double *)calloc(NP, sizeof(double));
  double *f1_a = (double *)calloc(NP, sizeof(double));
  double *gd_a = (double *)calloc(NP, sizeof(double));
  if (!uf || !vf || !u1 || !v1 || !ru1 || !rv1 || !ru2 || !rv2 || !p || !p1 || !p2 ||
      !uc || !vc || !nu_t || !kf || !ef || !wf || !smag || !rhs || !b || !r || !z ||
      !d || !ad || !inv_diag || !gk || !ge || !tk || !te || !kn || !en || !f1_a || !gd_a) {{
    fprintf(stderr, "allocation failed\\n");
    return 1;
  }}

  memcpy(uf, UF_INIT, NU_FACE * sizeof(double));
  memcpy(vf, VF_INIT, NV_FACE * sizeof(double));
  memcpy(p, P_INIT, NP * sizeof(double));
  memcpy(nu_t, NUT_INIT, NP * sizeof(double));
  memcpy(kf, K_INIT, NP * sizeof(double));
  memcpy(ef, EPS_INIT, NP * sizeof(double));
  memcpy(wf, OMEGA_INIT, NP * sizeof(double));
  enforce_channel_and_solid_faces(uf, vf);
  sync_cells(uf, vf, uc, vc);

  double t0 = wall_time_ms();
  for (int st = 0; st < STEPS; ++st) {{
    compute_rhs_channel(uf, vf, nu_t, ru1, rv1);
    for (int k = 0; k < NU_FACE; ++k) u1[k] = uf[k] + DT * ru1[k];
    for (int k = 0; k < NV_FACE; ++k) v1[k] = vf[k] + DT * rv1[k];
    project_uv_channel(u1, v1, p1, rhs, b, r, z, d, ad, inv_diag);

    compute_rhs_channel(u1, v1, nu_t, ru2, rv2);
    for (int k = 0; k < NU_FACE; ++k) uf[k] = 0.5 * (uf[k] + u1[k] + DT * ru2[k]);
    for (int k = 0; k < NV_FACE; ++k) vf[k] = 0.5 * (vf[k] + v1[k] + DT * rv2[k]);
    project_uv_channel(uf, vf, p2, rhs, b, r, z, d, ad, inv_diag);
    for (int k = 0; k < NP; ++k) p[k] = 0.5 * p1[k] + p2[k];

    if (TCODE != 0) {{
      sync_cells(uf, vf, uc, vc);
      if (TCODE == 1) {{
        update_smagorinsky_nut_channel(uc, vc, nu_t, smag);
      }} else if (TCODE == 2) {{
        cell_strain_mag(uc, vc, smag);
        for (int k = 0; k < NP; ++k) {{
          gk[k] = NU + nu_t[k] / KE_SIGK;
          ge[k] = NU + nu_t[k] / KE_SIGE;
        }}
        scalar_adv_diff_channel(uf, vf, kf, gk, tk);
        scalar_adv_diff_channel(uf, vf, ef, ge, te);
        for (int k = 0; k < NP; ++k) {{
          if (HAS_SOLID && SOLID_MASK[k]) {{ kn[k] = K_FLOOR; en[k] = EPS_FLOOR; continue; }}
          double kv = kf[k] > K_FLOOR ? kf[k] : K_FLOOR;
          double ev = ef[k] > EPS_FLOOR ? ef[k] : EPS_FLOOR;
          double pk = nu_t[k] * smag[k] * smag[k];
          if (pk > 10.0 * ev) pk = 10.0 * ev;
          double kval = (kv + DT * (tk[k] + pk)) / (1.0 + DT * (ev / kv));
          double eval = (ev + DT * (te[k] + KE_C1E * (ev / kv) * pk)) / (1.0 + DT * (KE_C2E * ev / kv));
          kn[k] = kval > K_FLOOR ? kval : K_FLOOR;
          en[k] = eval > EPS_FLOOR ? eval : EPS_FLOOR;
        }}
        memcpy(kf, kn, NP * sizeof(double));
        memcpy(ef, en, NP * sizeof(double));
        refresh_rans_nut_channel(uc, vc, kf, ef, wf, nu_t, smag);
      }} else if (TCODE == 3) {{
        cell_strain_mag(uc, vc, smag);
        double inv_2dx = 0.5 / DX, inv_2dy = 0.5 / DY;
        for (int j = 0; j < NY; ++j) {{
          int row = j * NX;
          for (int i = 0; i < NX; ++i) {{
            int k = row + i;
            if (HAS_SOLID && SOLID_MASK[k]) {{ f1_a[k] = 1.0; gd_a[k] = 0.0; gk[k] = NU; ge[k] = NU; continue; }}
            double kv = kf[k] > K_FLOOR ? kf[k] : K_FLOOR;
            double wv = wf[k] > OMEGA_FLOOR ? wf[k] : OMEGA_FLOOR;
            double dkdx = (i > 0 && i + 1 < NX) ? (kf[k + 1] - kf[k - 1]) * inv_2dx : 0.0;
            double dwdx = (i > 0 && i + 1 < NX) ? (wf[k + 1] - wf[k - 1]) * inv_2dx : 0.0;
            double dkdy = (j > 0 && j + 1 < NY) ? (kf[k + NX] - kf[k - NX]) * inv_2dy : 0.0;
            double dwdy = (j > 0 && j + 1 < NY) ? (wf[k + NX] - wf[k - NX]) * inv_2dy : 0.0;
            double gd = dkdx * dwdx + dkdy * dwdy;
            double f1, f2;
            sst_blend(kv, wv, WALL_DIST[k], gd, &f1, &f2);
            f1_a[k] = f1; gd_a[k] = gd;
            gk[k] = NU + (f1 * SST_SK1 + (1.0 - f1) * SST_SK2) * nu_t[k];
            ge[k] = NU + (f1 * SST_SW1 + (1.0 - f1) * SST_SW2) * nu_t[k];
          }}
        }}
        scalar_adv_diff_channel(uf, vf, kf, gk, tk);
        scalar_adv_diff_channel(uf, vf, wf, ge, te);
        for (int k = 0; k < NP; ++k) {{
          if (HAS_SOLID && SOLID_MASK[k]) {{ kn[k] = K_FLOOR; en[k] = OMEGA_FLOOR; continue; }}
          double kv = kf[k] > K_FLOOR ? kf[k] : K_FLOOR;
          double wv = wf[k] > OMEGA_FLOOR ? wf[k] : OMEGA_FLOOR;
          double f1 = f1_a[k];
          double beta = f1 * SST_B1 + (1.0 - f1) * SST_B2;
          double gam = f1 * SST_G1 + (1.0 - f1) * SST_G2;
          double pk = nu_t[k] * smag[k] * smag[k];
          double pk_lim = 10.0 * SST_BS * kv * wv;
          if (pk > pk_lim) pk = pk_lim;
          double kval = (kv + DT * (tk[k] + pk)) / (1.0 + DT * (SST_BS * wv));
          double nts = nu_t[k] > 1e-15 ? nu_t[k] : 1e-15;
          double pw = gam * (pk / nts);
          double cw = 2.0 * (1.0 - f1) * SST_SW2 * gd_a[k] / wv;
          double wval = (cw >= 0.0)
              ? (wv + DT * (te[k] + pw + cw)) / (1.0 + DT * (beta * wv))
              : (wv + DT * (te[k] + pw)) / (1.0 + DT * (beta * wv - cw / wv));
          kn[k] = kval > K_FLOOR ? kval : K_FLOOR;
          en[k] = wval > OMEGA_FLOOR ? wval : OMEGA_FLOOR;
        }}
        memcpy(kf, kn, NP * sizeof(double));
        memcpy(wf, en, NP * sizeof(double));
        refresh_rans_nut_channel(uc, vc, kf, ef, wf, nu_t, smag);
      }}
    }}

    if (probe_every > 0 && ((st + 1) % probe_every) == 0) {{
      int us = NX + 1;
      int pk = probe_j * NX + probe_i;
      double up = 0.5 * (uf[probe_j * us + probe_i] + uf[probe_j * us + probe_i + 1]);
      double vp = 0.5 * (vf[pk] + vf[pk + NX]);
      printf("PROBE %.6f %.12g %.12g\\n", (double)(st + 1) * DT, up, vp);
    }}
  }}
  double elapsed_ms = wall_time_ms() - t0;
  sync_cells(uf, vf, uc, vc);
  printf("ELAPSED_MS=%.6f\\n", elapsed_ms);
  if (dump) {{
    printf("U"); for (int k = 0; k < NP; ++k) printf(" %.17g", uc[k]); printf("\\n");
    printf("V"); for (int k = 0; k < NP; ++k) printf(" %.17g", vc[k]); printf("\\n");
    printf("P"); for (int k = 0; k < NP; ++k) printf(" %.17g", p[k]); printf("\\n");
    printf("NUT"); for (int k = 0; k < NP; ++k) printf(" %.17g", nu_t[k]); printf("\\n");
    printf("K"); for (int k = 0; k < NP; ++k) printf(" %.17g", kf[k]); printf("\\n");
    printf("EPS"); for (int k = 0; k < NP; ++k) printf(" %.17g", ef[k]); printf("\\n");
    printf("OMEGA"); for (int k = 0; k < NP; ++k) printf(" %.17g", wf[k]); printf("\\n");
  }}
  free(uf); free(vf); free(u1); free(v1); free(ru1); free(rv1); free(ru2); free(rv2);
  free(p); free(p1); free(p2); free(uc); free(vc); free(nu_t); free(kf); free(ef); free(wf);
  free(smag); free(rhs); free(b); free(r); free(z); free(d); free(ad); free(inv_diag);
  free(gk); free(ge); free(tk); free(te); free(kn); free(en); free(f1_a); free(gd_a);
  return 0;
}}
"""
    return EmittedC99(
        name=name,
        solver_kind=f"fluid_{solver.turbulence_model}_channel_parabolic",
        source_code=code,
        nx=nx,
        ny=ny,
        steps=int(steps),
    )


def emit_turbulent_fluid_c(
    solver: Any,
    dt: float,
    steps: int,
    *,
    name: str = "TurbulentFluid",
    inflow_profile: str | None = None,
    u_inlet: float | None = None,
    nu: float | None = None,
) -> EmittedC99:
    """Emit standalone ISO C99 for `FluidProjection2D` with laminar, LES, k-epsilon, or k-omega SST."""
    if inflow_profile not in (None, "uniform", "parabolic"):
        raise ValueError(f"inflow_profile must be None, 'uniform', or 'parabolic' (got {inflow_profile!r})")
    nu_val = float(solver.nu if nu is None else nu)
    base_inflow = float(solver.inflow_velocity)
    if base_inflow == 0.0 and inflow_profile is not None:
        base_inflow = float(solver.lid_velocity)
    u_inlet_val = float(base_inflow if u_inlet is None else u_inlet)
    if inflow_profile == "parabolic":
        return _emit_parabolic_channel_c(
            solver,
            dt,
            steps,
            name=name,
            u_inlet=u_inlet_val,
            nu=nu_val,
        )

    from simulation.solvers.fluid_projection import (
        K_EPS_C_1E,
        K_EPS_C_2E,
        K_EPS_C_MU,
        K_EPS_SIGMA_E,
        K_EPS_SIGMA_K,
        KAPPA_VON_KARMAN,
        LOG_LAW_B,
        LOG_LAW_YP_CRIT,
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
    )

    nx, ny = int(solver.nx), int(solver.ny)
    n_p = nx * ny
    bcode = int(solver._bcode)
    n_u = n_p if bcode == 0 else (nx + 1) * ny
    n_v = n_p if bcode == 0 else nx * (ny + 1)
    model_map = {"laminar": 0, "smagorinsky_les": 1, "k_epsilon": 2, "k_omega_sst": 3}
    tcode = model_map[solver.turbulence_model]
    is_channel = 1 if (solver.boundary == "channel" or inflow_profile == "uniform") else 0
    wf_flag = 1 if solver.wall_function else 0
    solid_raw = getattr(solver, "solid", None)
    solid_mask = [1 if flag else 0 for flag in solid_raw] if solid_raw is not None else [0] * n_p
    has_solid = 1 if solid_raw is not None else 0

    arrays = "".join(
        [
            _c_array_f64("UF_INIT", list(solver.u_face)),
            _c_array_f64("VF_INIT", list(solver.v_face)),
            _c_array_f64("P_INIT", list(solver.p)),
            _c_array_f64("NUT_INIT", list(solver.nu_t)),
            _c_array_f64("K_INIT", list(solver.k_field)),
            _c_array_f64("EPS_INIT", list(solver.eps_field)),
            _c_array_f64("OMEGA_INIT", list(solver.omega_field)),
            _c_array_f64("WALL_DIST", list(solver._wall_dist)),
            _c_i32_arr("SOLID_MASK", solid_mask),
        ]
    )

    code = f"""/* Standalone ISO C99 turbulent fluid projection kernel for {name} ({nx}x{ny}) */
#define _POSIX_C_SOURCE 199309L
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#define NX {nx}
#define NY {ny}
#define NP {n_p}
#define NU_FACE {n_u}
#define NV_FACE {n_v}
#define BCODE {bcode}
#define TCODE {tcode}
#define IS_CHANNEL {is_channel}
#define USE_WF {wf_flag}
#define HAS_SOLID {has_solid}
#define STEPS {int(steps)}
#define MAX_CG_ITER {int(solver.max_cg_iter)}

static const double DT = {float(dt):.17g};
static const double LX = {float(solver.Lx):.17g};
static const double LY = {float(solver.Ly):.17g};
static const double DX = {float(solver.dx):.17g};
static const double DY = {float(solver.dy):.17g};
static const double NU = {nu_val:.17g};
static const double RHO = {float(solver.rho):.17g};
static const double LID_U = {float(solver.lid_velocity):.17g};
static const double INFLOW_U = {u_inlet_val:.17g};
static const double POISSON_TOL = {float(solver.poisson_tol):.17g};
static const double SMAG_CS = {float(solver.smagorinsky_cs):.17g};
static const double VD_A_PLUS = {float(solver.van_driest_a_plus):.17g};
static const double MAX_NUT_RATIO = {float(solver.max_eddy_viscosity_ratio):.17g};

static const double KAPPA = {KAPPA_VON_KARMAN:.17g};
static const double LOG_B = {LOG_LAW_B:.17g};
static const double YP_CRIT = {LOG_LAW_YP_CRIT:.17g};
static const double KE_CMU = {K_EPS_C_MU:.17g};
static const double KE_C1E = {K_EPS_C_1E:.17g};
static const double KE_C2E = {K_EPS_C_2E:.17g};
static const double KE_SIGK = {K_EPS_SIGMA_K:.17g};
static const double KE_SIGE = {K_EPS_SIGMA_E:.17g};
static const double SST_BS = {SST_BETA_STAR:.17g};
static const double SST_A1 = {SST_A1:.17g};
static const double SST_SK1 = {SST_SIGMA_K1:.17g};
static const double SST_SK2 = {SST_SIGMA_K2:.17g};
static const double SST_SW1 = {SST_SIGMA_W1:.17g};
static const double SST_SW2 = {SST_SIGMA_W2:.17g};
static const double SST_B1 = {SST_BETA1:.17g};
static const double SST_B2 = {SST_BETA2:.17g};
static const double SST_G1 = {SST_GAMMA1:.17g};
static const double SST_G2 = {SST_GAMMA2:.17g};
static const double K_FLOOR = 1e-12;
static const double EPS_FLOOR = 1e-12;
static const double OMEGA_FLOOR = 1e-6;
static const double CD_KW_FLOOR = 1e-10;

{arrays}
static double wall_time_ms(void) {{
  struct timespec ts;
  clock_gettime(CLOCK_MONOTONIC, &ts);
  return 1000.0 * (double)ts.tv_sec + 1e-6 * (double)ts.tv_nsec;
}}

static double launder_spalding_utau(double u_abs, double y_w) {{
  if (u_abs <= 1e-15 || y_w <= 0.0 || NU <= 0.0) return 0.0;
  double re_y = u_abs * y_w / NU;
  if (re_y <= YP_CRIT * YP_CRIT) {{
    return sqrt(re_y) * NU / y_w;
  }}
  double inv_k = 1.0 / KAPPA;
  double yp = 0.5 * sqrt(re_y);
  if (yp < YP_CRIT) yp = YP_CRIT;
  for (int it = 0; it < 30; ++it) {{
    double u_plus = inv_k * log(yp) + LOG_B;
    double g = yp * u_plus - re_y;
    double dg = u_plus + inv_k;
    double step = g / dg;
    yp -= step;
    if (yp < 0.5 * YP_CRIT) yp = 0.5 * YP_CRIT;
    double scale = fabs(yp) > 1.0 ? fabs(yp) : 1.0;
    if (fabs(step) <= 1e-13 * scale) break;
  }}
  return yp * NU / y_w;
}}

static double van_driest(double y_plus) {{
  if (y_plus <= 0.0 || VD_A_PLUS <= 0.0) return 0.0;
  return 1.0 - exp(-y_plus / VD_A_PLUS);
}}

static void sst_blend(double kv, double wv, double d_w, double grad_dot, double *f1_out, double *f2_out) {{
  double k_s = kv > K_FLOOR ? kv : K_FLOOR;
  double w_s = wv > OMEGA_FLOOR ? wv : OMEGA_FLOOR;
  double d_s = d_w > 1e-12 ? d_w : 1e-12;
  double cd_kw = 2.0 * SST_SW2 * grad_dot / w_s;
  if (cd_kw < CD_KW_FLOOR) cd_kw = CD_KW_FLOOR;
  double sk = sqrt(k_s);
  double t1 = sk / (SST_BS * w_s * d_s);
  double t2 = 500.0 * NU / (d_s * d_s * w_s);
  double t3 = 4.0 * SST_SW2 * k_s / (cd_kw * d_s * d_s);
  double m1 = t1 > t2 ? t1 : t2;
  double arg1 = m1 < t3 ? m1 : t3;
  double a2 = arg1 * arg1;
  *f1_out = tanh(a2 * a2);
  double arg2 = (2.0 * t1) > t2 ? (2.0 * t1) : t2;
  *f2_out = tanh(arg2 * arg2);
}}

static void sync_cells(const double *uf, const double *vf, double *uc, double *vc) {{
  if (BCODE == 0) {{
    for (int j = 0; j < NY; ++j) {{
      int row = j * NX;
      int row_p = ((j + 1) % NY) * NX;
      for (int i = 0; i < NX; ++i) {{
        int ip = (i + 1) % NX;
        uc[row + i] = 0.5 * (uf[row + i] + uf[row + ip]);
        vc[row + i] = 0.5 * (vf[row + i] + vf[row_p + i]);
      }}
    }}
  }} else {{
    int us = NX + 1;
    for (int j = 0; j < NY; ++j) {{
      int row = j * NX;
      int urow = j * us;
      for (int i = 0; i < NX; ++i) {{
        uc[row + i] = 0.5 * (uf[urow + i] + uf[urow + i + 1]);
        vc[row + i] = 0.5 * (vf[row + i] + vf[row + NX + i]);
      }}
    }}
  }}
  if (HAS_SOLID) {{
    for (int k = 0; k < NP; ++k) {{
      if (SOLID_MASK[k]) {{
        uc[k] = 0.0;
        vc[k] = 0.0;
      }}
    }}
  }}
}}

static void enforce_solid_faces(double *uf, double *vf) {{
  if (!HAS_SOLID) return;
  if (BCODE == 0) {{
    for (int j = 0; j < NY; ++j) {{
      int row = j * NX;
      int rm = ((j == 0) ? (NY - 1) : (j - 1)) * NX;
      int rp = ((j + 1 == NY) ? 0 : (j + 1)) * NX;
      for (int i = 0; i < NX; ++i) {{
        int k = row + i;
        if (SOLID_MASK[k]) {{
          uf[k] = 0.0;
          uf[row + ((i + 1 == NX) ? 0 : (i + 1))] = 0.0;
          vf[k] = 0.0;
          vf[rp + i] = 0.0;
        }} else {{
          if (SOLID_MASK[row + ((i == 0) ? (NX - 1) : (i - 1))]) uf[k] = 0.0;
          if (SOLID_MASK[rm + i]) vf[k] = 0.0;
        }}
      }}
    }}
  }} else {{
    int us = NX + 1;
    for (int j = 0; j < NY; ++j) {{
      int row = j * NX;
      int urow = j * us;
      for (int i = 0; i < NX; ++i) {{
        if (SOLID_MASK[row + i]) {{
          uf[urow + i] = 0.0;
          uf[urow + i + 1] = 0.0;
          vf[row + i] = 0.0;
          vf[row + NX + i] = 0.0;
        }}
      }}
    }}
  }}
}}

static void cell_strain_mag(const double *uc, const double *vc, double *smag) {{
  double inv_2dx = 0.5 / DX;
  double inv_2dy = 0.5 / DY;
  if (BCODE == 0) {{
    for (int j = 0; j < NY; ++j) {{
      int row = j * NX;
      int rm = ((j - 1 + NY) % NY) * NX;
      int rp = ((j + 1) % NY) * NX;
      for (int i = 0; i < NX; ++i) {{
        int im = (i - 1 + NX) % NX;
        int ip = (i + 1) % NX;
        double dudx = (uc[row + ip] - uc[row + im]) * inv_2dx;
        double dudy = (uc[rp + i] - uc[rm + i]) * inv_2dy;
        double dvdx = (vc[row + ip] - vc[row + im]) * inv_2dx;
        double dvdy = (vc[rp + i] - vc[rm + i]) * inv_2dy;
        double shr = dudy + dvdx;
        smag[row + i] = sqrt(2.0 * (dudx * dudx + dvdy * dvdy) + shr * shr);
      }}
    }}
  }} else {{
    for (int j = 0; j < NY; ++j) {{
      int row = j * NX;
      for (int i = 0; i < NX; ++i) {{
        int k = row + i;
        double ul = i > 0 ? uc[k - 1] : -uc[k];
        double ur = i + 1 < NX ? uc[k + 1] : -uc[k];
        double ud = j > 0 ? uc[k - NX] : -uc[k];
        double uu = j + 1 < NY ? uc[k + NX] : (2.0 * LID_U - uc[k]);
        double vl = i > 0 ? vc[k - 1] : -vc[k];
        double vr = i + 1 < NX ? vc[k + 1] : -vc[k];
        double vd = j > 0 ? vc[k - NX] : -vc[k];
        double vu = j + 1 < NY ? vc[k + NX] : -vc[k];
        double dudx = (ur - ul) * inv_2dx;
        double dudy = (uu - ud) * inv_2dy;
        double dvdx = (vr - vl) * inv_2dx;
        double dvdy = (vu - vd) * inv_2dy;
        double shr = dudy + dvdx;
        smag[k] = sqrt(2.0 * (dudx * dudx + dvdy * dvdy) + shr * shr);
      }}
    }}
  }}
}}

static void apply_neg_lap(const double *x, double *out, double inv_dx2, double inv_dy2) {{
  double diag = 2.0 * (inv_dx2 + inv_dy2);
  if (BCODE == 0) {{
    for (int j = 0; j < NY; ++j) {{
      int row = j * NX;
      int rm = ((j == 0) ? (NY - 1) : (j - 1)) * NX;
      int rp = ((j == NY - 1) ? 0 : (j + 1)) * NX;
      out[row] = diag * x[row] - (x[row + NX - 1] + x[row + 1]) * inv_dx2 - (x[rm] + x[rp]) * inv_dy2;
      for (int i = 1; i < NX - 1; ++i) {{
        int k = row + i;
        out[k] = diag * x[k] - (x[k - 1] + x[k + 1]) * inv_dx2 - (x[rm + i] + x[rp + i]) * inv_dy2;
      }}
      int k = row + NX - 1;
      out[k] = diag * x[k] - (x[k - 1] + x[row]) * inv_dx2 - (x[rm + NX - 1] + x[rp + NX - 1]) * inv_dy2;
    }}
  }} else {{
    for (int j = 0; j < NY; ++j) {{
      int row = j * NX;
      int hjm = j > 0;
      int hjp = j < NY - 1;
      if (hjm && hjp) {{
        int rm = row - NX;
        int rp = row + NX;
        out[row] = (x[row] - x[row + 1]) * inv_dx2 + (2.0 * x[row] - x[rm] - x[rp]) * inv_dy2;
        for (int i = 1; i < NX - 1; ++i) {{
          int k = row + i;
          out[k] = diag * x[k] - (x[k - 1] + x[k + 1]) * inv_dx2 - (x[rm + i] + x[rp + i]) * inv_dy2;
        }}
        int k = row + NX - 1;
        out[k] = (x[k] - x[k - 1]) * inv_dx2 + (2.0 * x[k] - x[rm + NX - 1] - x[rp + NX - 1]) * inv_dy2;
      }} else {{
        for (int i = 0; i < NX; ++i) {{
          int k = row + i;
          double c = x[k], acc = 0.0;
          if (i > 0) acc += (c - x[k - 1]) * inv_dx2;
          if (i < NX - 1) acc += (c - x[k + 1]) * inv_dx2;
          if (hjm) acc += (c - x[k - NX]) * inv_dy2;
          if (hjp) acc += (c - x[k + NX]) * inv_dy2;
          out[k] = acc;
        }}
      }}
    }}
  }}
}}

static void cg_poisson(double scale_div, const double *rhs, double *p,
                       double *b, double *r, double *z, double *d, double *ad, double *inv_diag) {{
  double inv_n = 1.0 / (double)NP;
  double inv_dx2 = 1.0 / (DX * DX);
  double inv_dy2 = 1.0 / (DY * DY);
  double sum_rhs = 0.0;
  for (int k = 0; k < NP; ++k) sum_rhs += rhs[k];
  double mean_b = sum_rhs * inv_n;
  double b_inf = 0.0;
  for (int k = 0; k < NP; ++k) {{
    b[k] = rhs[k] - mean_b;
    p[k] = 0.0;
    double ab = fabs(b[k]);
    if (ab > b_inf) b_inf = ab;
  }}
  if (b_inf == 0.0) return;

  double inv_d_sc = 1.0 / (2.0 * (inv_dx2 + inv_dy2));
  if (BCODE != 0) {{
    for (int j = 0; j < NY; ++j) {{
      double dyt = (j > 0 ? inv_dy2 : 0.0) + (j < NY - 1 ? inv_dy2 : 0.0);
      for (int i = 0; i < NX; ++i) {{
        double dg = dyt + (i > 0 ? inv_dx2 : 0.0) + (i < NX - 1 ? inv_dx2 : 0.0);
        inv_diag[j * NX + i] = dg > 0.0 ? 1.0 / dg : 0.0;
      }}
    }}
  }}
  double zsum = 0.0;
  for (int k = 0; k < NP; ++k) {{
    r[k] = b[k];
    z[k] = (BCODE == 0 ? inv_d_sc : inv_diag[k]) * r[k];
    zsum += z[k];
  }}
  double zmean = zsum * inv_n;
  double rz = 0.0;
  for (int k = 0; k < NP; ++k) {{
    z[k] -= zmean;
    d[k] = z[k];
    rz += r[k] * z[k];
  }}
  double res_target = POISSON_TOL * (1.0 + b_inf);
  double div_target = scale_div > 0.0 ? (POISSON_TOL / scale_div) : POISSON_TOL;
  if (div_target < res_target) res_target = div_target;

  for (int it = 0; it < MAX_CG_ITER; ++it) {{
    double rmax = 0.0;
    for (int k = 0; k < NP; ++k) {{
      double ar = fabs(r[k]);
      if (ar > rmax) rmax = ar;
    }}
    if (rmax <= res_target) break;
    apply_neg_lap(d, ad, inv_dx2, inv_dy2);
    double dad = 0.0;
    for (int k = 0; k < NP; ++k) dad += d[k] * ad[k];
    if (dad <= 0.0) break;
    double alpha = rz / dad;
    zsum = 0.0;
    for (int k = 0; k < NP; ++k) {{
      p[k] += alpha * d[k];
      r[k] -= alpha * ad[k];
      z[k] = (BCODE == 0 ? inv_d_sc : inv_diag[k]) * r[k];
      zsum += z[k];
    }}
    zmean = zsum * inv_n;
    double rz_new = 0.0;
    for (int k = 0; k < NP; ++k) {{
      z[k] -= zmean;
      rz_new += r[k] * z[k];
    }}
    if (rz == 0.0) break;
    double beta = rz_new / rz;
    for (int k = 0; k < NP; ++k) d[k] = z[k] + beta * d[k];
    rz = rz_new;
  }}
  if (BCODE == 0) {{
    double psum = 0.0;
    for (int k = 0; k < NP; ++k) psum += p[k];
    double pmean = psum * inv_n;
    for (int k = 0; k < NP; ++k) p[k] -= pmean;
  }} else {{
    double p0 = p[0];
    for (int k = 0; k < NP; ++k) p[k] -= p0;
  }}
}}

static void project_uv(double *uf, double *vf, double *p, double *rhs,
                       double *b, double *r, double *z, double *d, double *ad, double *inv_diag) {{
  double inv_dx = 1.0 / DX, inv_dy = 1.0 / DY;
  double rho_dt = RHO / DT, dt_rho = DT / RHO;
  if (BCODE == 0) {{
    for (int j = 0; j < NY; ++j) {{
      int row = j * NX, rp = ((j + 1) % NY) * NX;
      for (int i = 0; i < NX; ++i) {{
        int ip = (i + 1) % NX;
        double div = (uf[row + ip] - uf[row + i]) * inv_dx + (vf[rp + i] - vf[row + i]) * inv_dy;
        rhs[row + i] = -rho_dt * div;
      }}
    }}
    cg_poisson(dt_rho, rhs, p, b, r, z, d, ad, inv_diag);
    for (int j = 0; j < NY; ++j) {{
      int row = j * NX, rm = ((j - 1 + NY) % NY) * NX;
      for (int i = 0; i < NX; ++i) {{
        int im = (i - 1 + NX) % NX;
        uf[row + i] -= dt_rho * (p[row + i] - p[row + im]) * inv_dx;
        vf[row + i] -= dt_rho * (p[row + i] - p[rm + i]) * inv_dy;
      }}
    }}
  }} else {{
    int us = NX + 1;
    for (int j = 0; j < NY; ++j) {{ uf[j * us] = 0.0; uf[j * us + NX] = 0.0; }}
    for (int i = 0; i < NX; ++i) {{ vf[i] = 0.0; vf[NY * NX + i] = 0.0; }}
    for (int j = 0; j < NY; ++j) {{
      int urow = j * us, row = j * NX;
      for (int i = 0; i < NX; ++i) {{
        double div = (uf[urow + i + 1] - uf[urow + i]) * inv_dx + (vf[(j + 1) * NX + i] - vf[row + i]) * inv_dy;
        rhs[row + i] = -rho_dt * div;
      }}
    }}
    cg_poisson(dt_rho, rhs, p, b, r, z, d, ad, inv_diag);
    for (int j = 0; j < NY; ++j) {{
      int urow = j * us, row = j * NX;
      for (int i = 1; i < NX; ++i) uf[urow + i] -= dt_rho * (p[row + i] - p[row + i - 1]) * inv_dx;
    }}
    for (int j = 1; j < NY; ++j) {{
      int row = j * NX;
      for (int i = 0; i < NX; ++i) vf[row + i] -= dt_rho * (p[row + i] - p[row - NX + i]) * inv_dy;
    }}
  }}
}}

static void compute_rhs(const double *uf, const double *vf, const double *nu_t,
                        const double *nwb, const double *nwt, const double *nwl, const double *nwr,
                        double *ru, double *rv) {{
  double inv_dx = 1.0 / DX, inv_dy = 1.0 / DY;
  double inv_dx2 = inv_dx * inv_dx, inv_dy2 = inv_dy * inv_dy;
  for (int k = 0; k < NU_FACE; ++k) ru[k] = 0.0;
  for (int k = 0; k < NV_FACE; ++k) rv[k] = 0.0;
  if (BCODE == 0) {{
    double cs_h2 = (TCODE == 0 && SMAG_CS > 0.0) ? (SMAG_CS * sqrt(DX * DY)) * (SMAG_CS * sqrt(DX * DY)) : 0.0;
    for (int j = 0; j < NY; ++j) {{
      int jm = (j == 0) ? (NY - 1) : (j - 1), jp = (j + 1 == NY) ? 0 : (j + 1);
      int row = j * NX, rm = jm * NX, rp = jp * NX;
      for (int i = 0; i < NX; ++i) {{
        int im = (i == 0) ? (NX - 1) : (i - 1), ip = (i + 1 == NX) ? 0 : (i + 1);
        double uc = uf[row + i];
        double ue = 0.5 * (uc + uf[row + ip]);
        double uw = 0.5 * (uf[row + im] + uc);
        double un = 0.5 * (uc + uf[rp + i]);
        double us = 0.5 * (uf[rm + i] + uc);
        double vn = 0.5 * (vf[rp + im] + vf[rp + i]);
        double vs = 0.5 * (vf[row + im] + vf[row + i]);
        double conv = -((ue * ue - uw * uw) * inv_dx + (un * vn - us * vs) * inv_dy);
        if (TCODE == 0) {{
          double lap = (uf[row + ip] - 2.0 * uc + uf[row + im]) * inv_dx2 + (uf[rp + i] - 2.0 * uc + uf[rm + i]) * inv_dy2;
          double nu_u = NU;
          if (cs_h2 > 0.0) {{
            double dudx = 0.5 * (uf[row + ip] - uf[row + im]) * inv_dx;
            double dudy = 0.5 * (uf[rp + i] - uf[rm + i]) * inv_dy;
            double dvdy = (vn - vs) * inv_dy;
            double dvdx = (0.5 * (vf[rp + i] + vf[row + i]) - 0.5 * (vf[rp + im] + vf[row + im])) * inv_dx;
            double sxy = 0.5 * (dudy + dvdx);
            nu_u = NU + cs_h2 * sqrt(2.0 * (dudx * dudx + dvdy * dvdy) + 4.0 * sxy * sxy);
          }}
          ru[row + i] = conv + nu_u * lap;
        }} else {{
          double ne = NU + nu_t[row + i];
          double nw = NU + nu_t[row + im];
          double nn = NU + 0.25 * (nu_t[row + im] + nu_t[row + i] + nu_t[rp + im] + nu_t[rp + i]);
          double ns = NU + 0.25 * (nu_t[rm + im] + nu_t[rm + i] + nu_t[row + im] + nu_t[row + i]);
          ru[row + i] = conv + (ne * (uf[row + ip] - uc) - nw * (uc - uf[row + im])) * inv_dx2
                             + (nn * (uf[rp + i] - uc) - ns * (uc - uf[rm + i])) * inv_dy2;
        }}
        double vc = vf[row + i];
        double v_n = 0.5 * (vc + vf[rp + i]);
        double v_s = 0.5 * (vf[rm + i] + vc);
        double v_e = 0.5 * (vc + vf[row + ip]);
        double v_w = 0.5 * (vf[row + im] + vc);
        double u_e = 0.5 * (uf[rm + ip] + uf[row + ip]);
        double u_w = 0.5 * (uf[rm + i] + uf[row + i]);
        double conv_v = -((u_e * v_e - u_w * v_w) * inv_dx + (v_n * v_n - v_s * v_s) * inv_dy);
        if (TCODE == 0) {{
          double lap_v = (vf[row + ip] - 2.0 * vc + vf[row + im]) * inv_dx2 + (vf[rp + i] - 2.0 * vc + vf[rm + i]) * inv_dy2;
          double nu_v = NU;
          if (cs_h2 > 0.0) {{
            double dvdx = 0.5 * (vf[row + ip] - vf[row + im]) * inv_dx;
            double dvdy = 0.5 * (vf[rp + i] - vf[rm + i]) * inv_dy;
            double dudx = (u_e - u_w) * inv_dx;
            double dudy = (0.5 * (uf[row + ip] + uf[row + i]) - 0.5 * (uf[rm + ip] + uf[rm + i])) * inv_dy;
            double sxy = 0.5 * (dudy + dvdx);
            nu_v = NU + cs_h2 * sqrt(2.0 * (dudx * dudx + dvdy * dvdy) + 4.0 * sxy * sxy);
          }}
          rv[row + i] = conv_v + nu_v * lap_v;
        }} else {{
          double vn_n = NU + nu_t[row + i];
          double vn_s = NU + nu_t[rm + i];
          double vn_e = NU + 0.25 * (nu_t[rm + i] + nu_t[rm + ip] + nu_t[row + i] + nu_t[row + ip]);
          double vn_w = NU + 0.25 * (nu_t[rm + im] + nu_t[rm + i] + nu_t[row + im] + nu_t[row + i]);
          rv[row + i] = conv_v + (vn_e * (vf[row + ip] - vc) - vn_w * (vc - vf[row + im])) * inv_dx2
                               + (vn_n * (vf[rp + i] - vc) - vn_s * (vc - vf[rm + i])) * inv_dy2;
        }}
      }}
    }}
  }} else {{
    int us = NX + 1;
    for (int j = 0; j < NY; ++j) {{
      int urow = j * us, row = j * NX;
      for (int i = 1; i < NX; ++i) {{
        double uc = uf[urow + i];
        double ul = uf[urow + i - 1], ur = uf[urow + i + 1];
        double ud = j > 0 ? uf[urow - us + i] : -uc;
        double uu = j + 1 < NY ? uf[urow + us + i] : (2.0 * LID_U - uc);
        double ue = 0.5 * (uc + ur), uw = 0.5 * (ul + uc);
        double un = j + 1 < NY ? 0.5 * (uc + uu) : LID_U;
        double u_s = j > 0 ? 0.5 * (ud + uc) : 0.0;
        double vn = 0.5 * (vf[(j + 1) * NX + i - 1] + vf[(j + 1) * NX + i]);
        double vs = 0.5 * (vf[j * NX + i - 1] + vf[j * NX + i]);
        double conv = -((ue * ue - uw * uw) * inv_dx + (un * vn - u_s * vs) * inv_dy);
        if (TCODE == 0) {{
          double lap = (ur - 2.0 * uc + ul) * inv_dx2 + (uu - 2.0 * uc + ud) * inv_dy2;
          ru[urow + i] = conv + NU * lap;
        }} else {{
          double ne = NU + nu_t[row + i];
          double nw = NU + nu_t[row + i - 1];
          double nn = j + 1 < NY ? (NU + 0.25 * (nu_t[row + i - 1] + nu_t[row + i] + nu_t[row + NX + i - 1] + nu_t[row + NX + i])) : nwt[i];
          double ns = j > 0 ? (NU + 0.25 * (nu_t[row - NX + i - 1] + nu_t[row - NX + i] + nu_t[row + i - 1] + nu_t[row + i])) : nwb[i];
          ru[urow + i] = conv + (ne * (ur - uc) - nw * (uc - ul)) * inv_dx2 + (nn * (uu - uc) - ns * (uc - ud)) * inv_dy2;
        }}
      }}
    }}
    for (int j = 1; j < NY; ++j) {{
      int vrow = j * NX;
      for (int i = 0; i < NX; ++i) {{
        double vc = vf[vrow + i];
        double vd = vf[vrow - NX + i], vu = vf[vrow + NX + i];
        double vl = i > 0 ? vf[vrow + i - 1] : -vc;
        double vr = i + 1 < NX ? vf[vrow + i + 1] : -vc;
        double v_n = 0.5 * (vc + vu), v_s = 0.5 * (vd + vc);
        double v_e = i + 1 < NX ? 0.5 * (vc + vr) : 0.0;
        double v_w = i > 0 ? 0.5 * (vl + vc) : 0.0;
        double u_e = 0.5 * (uf[(j - 1) * us + i + 1] + uf[j * us + i + 1]);
        double u_w = 0.5 * (uf[(j - 1) * us + i] + uf[j * us + i]);
        double conv_v = -((u_e * v_e - u_w * v_w) * inv_dx + (v_n * v_n - v_s * v_s) * inv_dy);
        if (TCODE == 0) {{
          double lap_v = (vr - 2.0 * vc + vl) * inv_dx2 + (vu - 2.0 * vc + vd) * inv_dy2;
          rv[vrow + i] = conv_v + NU * lap_v;
        }} else {{
          double vn_n = NU + nu_t[vrow + i];
          double vn_s = NU + nu_t[vrow - NX + i];
          double vn_e = i + 1 < NX ? (NU + 0.25 * (nu_t[vrow - NX + i] + nu_t[vrow - NX + i + 1] + nu_t[vrow + i] + nu_t[vrow + i + 1])) : nwr[j];
          double vn_w = i > 0 ? (NU + 0.25 * (nu_t[vrow - NX + i - 1] + nu_t[vrow - NX + i] + nu_t[vrow + i - 1] + nu_t[vrow + i])) : nwl[j];
          rv[vrow + i] = conv_v + (vn_e * (vr - vc) - vn_w * (vc - vl)) * inv_dx2 + (vn_n * (vu - vc) - vn_s * (vc - vd)) * inv_dy2;
        }}
      }}
    }}
  }}
}}

static void update_wall_shear(const double *uf, const double *vf, const double *uc, const double *vc,
                              double *tb, double *tt, double *tl, double *tr,
                              double *nwb, double *nwt, double *nwl, double *nwr) {{
  if (BCODE != 1) {{
    for (int i = 0; i < NX; ++i) {{ tb[i] = 0.0; tt[i] = 0.0; nwb[i] = NU; nwt[i] = NU; }}
    nwb[NX] = NU; nwt[NX] = NU;
    for (int j = 0; j < NY; ++j) {{ tl[j] = 0.0; tr[j] = 0.0; nwl[j] = NU; nwr[j] = NU; }}
    nwl[NY] = NU; nwr[NY] = NU;
    return;
  }}
  double yw_y = 0.5 * DY, yw_x = 0.5 * DX, nu_cap = NU * MAX_NUT_RATIO;
  int us = NX + 1;
  for (int i = 0; i < NX; ++i) {{
    double ur_b = uc[i], ua_b = fabs(ur_b);
    if (ua_b <= 1e-15) tb[i] = 0.0;
    else {{
      double tm = USE_WF ? (RHO * launder_spalding_utau(ua_b, yw_y) * launder_spalding_utau(ua_b, yw_y)) : (RHO * NU * ua_b / yw_y);
      tb[i] = ur_b >= 0.0 ? tm : -tm;
    }}
    double ur_t = LID_U - uc[(NY - 1) * NX + i], ua_t = fabs(ur_t);
    if (ua_t <= 1e-15) tt[i] = 0.0;
    else {{
      double tm = USE_WF ? (RHO * launder_spalding_utau(ua_t, yw_y) * launder_spalding_utau(ua_t, yw_y)) : (RHO * NU * ua_t / yw_y);
      tt[i] = ur_t >= 0.0 ? tm : -tm;
    }}
  }}
  nwb[0] = nwb[NX] = nwt[0] = nwt[NX] = NU;
  for (int i = 1; i < NX; ++i) {{
    double ua_b = fabs(uf[i]);
    if (USE_WF && ua_b > 1e-15) {{
      double ut = launder_spalding_utau(ua_b, yw_y);
      double ne = ut * ut * yw_y / ua_b;
      if (ne < NU) ne = NU;
      if (ne > nu_cap) ne = nu_cap;
      nwb[i] = ne;
    }} else nwb[i] = NU;
    double ua_t = fabs(LID_U - uf[(NY - 1) * us + i]);
    if (USE_WF && ua_t > 1e-15) {{
      double ut = launder_spalding_utau(ua_t, yw_y);
      double ne = ut * ut * yw_y / ua_t;
      if (ne < NU) ne = NU;
      if (ne > nu_cap) ne = nu_cap;
      nwt[i] = ne;
    }} else nwt[i] = NU;
  }}
  for (int j = 0; j < NY; ++j) {{
    double ur_l = vc[j * NX], ua_l = fabs(ur_l);
    if (ua_l <= 1e-15) tl[j] = 0.0;
    else {{
      double ut = USE_WF ? launder_spalding_utau(ua_l, yw_x) : 0.0;
      double tm = USE_WF ? (RHO * ut * ut) : (RHO * NU * ua_l / yw_x);
      tl[j] = ur_l >= 0.0 ? tm : -tm;
    }}
    double ur_r = vc[j * NX + NX - 1], ua_r = fabs(ur_r);
    if (ua_r <= 1e-15) tr[j] = 0.0;
    else {{
      double ut = USE_WF ? launder_spalding_utau(ua_r, yw_x) : 0.0;
      double tm = USE_WF ? (RHO * ut * ut) : (RHO * NU * ua_r / yw_x);
      tr[j] = ur_r >= 0.0 ? tm : -tm;
    }}
  }}
  nwl[0] = nwl[NY] = nwr[0] = nwr[NY] = NU;
  for (int j = 1; j < NY; ++j) {{
    double ua_l = fabs(vf[j * NX]);
    if (USE_WF && ua_l > 1e-15) {{
      double ut = launder_spalding_utau(ua_l, yw_x);
      double ne = ut * ut * yw_x / ua_l;
      if (ne < NU) ne = NU;
      if (ne > nu_cap) ne = nu_cap;
      nwl[j] = ne;
    }} else nwl[j] = NU;
    double ua_r = fabs(vf[j * NX + NX - 1]);
    if (USE_WF && ua_r > 1e-15) {{
      double ut = launder_spalding_utau(ua_r, yw_x);
      double ne = ut * ut * yw_x / ua_r;
      if (ne < NU) ne = NU;
      if (ne > nu_cap) ne = nu_cap;
      nwr[j] = ne;
    }} else nwr[j] = NU;
  }}
}}

static void scalar_adv_diff(const double *uf, const double *vf, const double *phi,
                            const double *gamma_d, double *out) {{
  double inv_dx = 1.0 / DX, inv_dy = 1.0 / DY;
  double inv_dx2 = inv_dx * inv_dx, inv_dy2 = inv_dy * inv_dy;
  if (BCODE == 0) {{
    for (int j = 0; j < NY; ++j) {{
      int row = j * NX, rm = ((j - 1 + NY) % NY) * NX, rp = ((j + 1) % NY) * NX;
      for (int i = 0; i < NX; ++i) {{
        int im = (i - 1 + NX) % NX, ip = (i + 1) % NX;
        int k = row + i;
        double pc = phi[k], pl = phi[row + im], pr = phi[row + ip], pd = phi[rm + i], pu = phi[rp + i];
        double uw = uf[k], ue = uf[row + ip], vs = vf[k], vn = vf[rp + i];
        double fe = ue * (ue >= 0.0 ? pc : pr);
        double fw = uw * (uw >= 0.0 ? pl : pc);
        double fn = vn * (vn >= 0.0 ? pc : pu);
        double fs = vs * (vs >= 0.0 ? pd : pc);
        double gc = gamma_d[k];
        double ge = 0.5 * (gc + gamma_d[row + ip]);
        double gw = 0.5 * (gc + gamma_d[row + im]);
        double gn = 0.5 * (gc + gamma_d[rp + i]);
        double gs = 0.5 * (gc + gamma_d[rm + i]);
        out[k] = -((fe - fw) * inv_dx + (fn - fs) * inv_dy)
               + (ge * (pr - pc) - gw * (pc - pl)) * inv_dx2
               + (gn * (pu - pc) - gs * (pc - pd)) * inv_dy2;
      }}
    }}
  }} else {{
    int us = NX + 1;
    for (int j = 0; j < NY; ++j) {{
      int row = j * NX, urow = j * us;
      for (int i = 0; i < NX; ++i) {{
        int k = row + i;
        double pc = phi[k];
        double uw = uf[urow + i], ue = uf[urow + i + 1];
        double vs = vf[row + i], vn = vf[(j + 1) * NX + i];
        double fw = 0.0, dw = 0.0, fe = 0.0, de = 0.0, fs = 0.0, ds = 0.0, fn = 0.0, dn = 0.0;
        if (i > 0) {{
          double pl = phi[k - 1], gw = 0.5 * (gamma_d[k] + gamma_d[k - 1]);
          fw = uw * (uw >= 0.0 ? pl : pc);
          dw = gw * (pc - pl) * inv_dx2;
        }}
        if (i + 1 < NX) {{
          double pr = phi[k + 1], ge = 0.5 * (gamma_d[k] + gamma_d[k + 1]);
          fe = ue * (ue >= 0.0 ? pc : pr);
          de = ge * (pr - pc) * inv_dx2;
        }}
        if (j > 0) {{
          double pd = phi[k - NX], gs = 0.5 * (gamma_d[k] + gamma_d[k - NX]);
          fs = vs * (vs >= 0.0 ? pd : pc);
          ds = gs * (pc - pd) * inv_dy2;
        }}
        if (j + 1 < NY) {{
          double pu = phi[k + NX], gn = 0.5 * (gamma_d[k] + gamma_d[k + NX]);
          fn = vn * (vn >= 0.0 ? pc : pu);
          dn = gn * (pu - pc) * inv_dy2;
        }}
        out[k] = -((fe - fw) * inv_dx + (fn - fs) * inv_dy) + (de - dw + dn - ds);
      }}
    }}
  }}
}}

static void refresh_rans_nut(const double *uc, const double *vc, double *kf, double *ef, double *wf, double *nu_t, double *smag) {{
  double nu_cap = NU * MAX_NUT_RATIO;
  if (TCODE == 2) {{
    for (int k = 0; k < NP; ++k) {{
      double kv = kf[k] > K_FLOOR ? kf[k] : K_FLOOR;
      double ev = ef[k] > EPS_FLOOR ? ef[k] : EPS_FLOOR;
      kf[k] = kv; ef[k] = ev;
      double nt = KE_CMU * kv * kv / ev;
      if (nt < 0.0) nt = 0.0;
      if (nt > nu_cap) nt = nu_cap;
      nu_t[k] = nt;
      wf[k] = ev / (SST_BS * kv);
    }}
    return;
  }}
  cell_strain_mag(uc, vc, smag);
  double inv_2dx = 0.5 / DX, inv_2dy = 0.5 / DY;
  for (int j = 0; j < NY; ++j) {{
    int row = j * NX, rm = ((j - 1 + NY) % NY) * NX, rp = ((j + 1) % NY) * NX;
    for (int i = 0; i < NX; ++i) {{
      int k = row + i;
      double kv = kf[k] > K_FLOOR ? kf[k] : K_FLOOR;
      double wv = wf[k] > OMEGA_FLOOR ? wf[k] : OMEGA_FLOOR;
      kf[k] = kv; wf[k] = wv;
      double dkdx, dkdy, dwdx, dwdy;
      if (BCODE == 0) {{
        int im = (i - 1 + NX) % NX, ip = (i + 1) % NX;
        dkdx = (kf[row + ip] - kf[row + im]) * inv_2dx;
        dkdy = (kf[rp + i] - kf[rm + i]) * inv_2dy;
        dwdx = (wf[row + ip] - wf[row + im]) * inv_2dx;
        dwdy = (wf[rp + i] - wf[rm + i]) * inv_2dy;
      }} else {{
        if (i > 0 && i < NX - 1) {{ dkdx = (kf[k + 1] - kf[k - 1]) * inv_2dx; dwdx = (wf[k + 1] - wf[k - 1]) * inv_2dx; }}
        else if (i == 0) {{ dkdx = (kf[k + 1] - kf[k]) / DX; dwdx = (wf[k + 1] - wf[k]) / DX; }}
        else {{ dkdx = (kf[k] - kf[k - 1]) / DX; dwdx = (wf[k] - wf[k - 1]) / DX; }}
        if (j > 0 && j < NY - 1) {{ dkdy = (kf[k + NX] - kf[k - NX]) * inv_2dy; dwdy = (wf[k + NX] - wf[k - NX]) * inv_2dy; }}
        else if (j == 0) {{ dkdy = (kf[k + NX] - kf[k]) / DY; dwdy = (wf[k + NX] - wf[k]) / DY; }}
        else {{ dkdy = (kf[k] - kf[k - NX]) / DY; dwdy = (wf[k] - wf[k - NX]) / DY; }}
      }}
      double f1, f2;
      sst_blend(kv, wv, WALL_DIST[k], dkdx * dwdx + dkdy * dwdy, &f1, &f2);
      double den = SST_A1 * wv;
      double sf2 = smag[k] * f2;
      if (sf2 > den) den = sf2;
      double nt = den > 0.0 ? (SST_A1 * kv / den) : 0.0;
      if (nt < 0.0) nt = 0.0;
      if (nt > nu_cap) nt = nu_cap;
      nu_t[k] = nt;
      ef[k] = SST_BS * kv * wv;
    }}
  }}
}}

static void update_smagorinsky_nut(const double *uc, const double *vc,
                                   const double *tb, const double *tt, const double *tl, const double *tr,
                                   double *nu_t, double *smag) {{
  cell_strain_mag(uc, vc, smag);
  double cs_d = SMAG_CS * sqrt(DX * DY);
  double nu_cap = NU * MAX_NUT_RATIO;
  if (BCODE == 0 && !HAS_SOLID) {{
    double c2 = cs_d * cs_d;
    for (int k = 0; k < NP; ++k) {{
      double nt = c2 * smag[k];
      if (nt < 0.0) nt = 0.0;
      if (nt > nu_cap) nt = nu_cap;
      nu_t[k] = nt;
    }}
    return;
  }}
  double inv_nu = 1.0 / NU, inv_rho = 1.0 / RHO;
  for (int j = 0; j < NY; ++j) {{
    int row = j * NX;
    for (int i = 0; i < NX; ++i) {{
      int k = row + i;
      double utau;
      if (BCODE == 1) {{
        double db = (j + 0.5) * DY, dtp = LY - db, dl = (i + 0.5) * DX, dr = LX - dl;
        double dmin = db, tnear = fabs(tb[i]);
        if (dtp < dmin) {{ dmin = dtp; tnear = fabs(tt[i]); }}
        if (dl < dmin) {{ dmin = dl; tnear = fabs(tl[j]); }}
        if (dr < dmin) {{ dmin = dr; tnear = fabs(tr[j]); }}
        utau = sqrt(tnear * inv_rho);
      }} else {{
        double ns = NU * smag[k];
        utau = sqrt(ns > 0.0 ? ns : 0.0);
      }}
      double damp = van_driest(WALL_DIST[k] * utau * inv_nu);
      double ls = cs_d * damp;
      double nt = ls * ls * smag[k];
      if (nt < 0.0) nt = 0.0;
      if (nt > nu_cap) nt = nu_cap;
      nu_t[k] = nt;
    }}
  }}
}}

static void enforce_channel_fringe(double *uf, double *vf) {{
  int pad = NX / 16;
  if (pad < 2) pad = 2;
  if (pad > 5) pad = 5;
  for (int j = 0; j < NY; ++j) {{
    int row = j * NX;
    for (int i = 0; i < pad; ++i) {{
      double a = 1.0 - (double)i / (double)pad;
      uf[row + i] = (1.0 - a) * uf[row + i] + a * INFLOW_U;
      vf[row + i] = (1.0 - a) * vf[row + i];
    }}
    for (int d = 0; d < pad; ++d) {{
      int i = NX - 1 - d;
      double a = 0.65 * (1.0 - (double)d / (double)pad);
      uf[row + i] = (1.0 - a) * uf[row + i] + a * INFLOW_U;
      vf[row + i] = (1.0 - a) * vf[row + i];
    }}
  }}
}}

int main(int argc, char **argv) {{
  int dump = (argc > 1 && strcmp(argv[1], "--dump") == 0);
  double uf[NU_FACE], vf[NV_FACE], u1[NU_FACE], v1[NV_FACE], ru1[NU_FACE], rv1[NV_FACE], ru2[NU_FACE], rv2[NV_FACE];
  double p[NP], p1[NP], p2[NP], uc[NP], vc[NP], nu_t[NP], kf[NP], ef[NP], wf[NP], smag[NP];
  double rhs[NP], b[NP], r[NP], z[NP], d[NP], ad[NP], inv_diag[NP];
  double gk[NP], ge[NP], tk[NP], te[NP], f1_a[NP], gd_a[NP], kn[NP], en[NP];
  double tb[NX], tt[NX], tl[NY], tr[NY], nwb[NX + 1], nwt[NX + 1], nwl[NY + 1], nwr[NY + 1];

  memcpy(uf, UF_INIT, sizeof(uf));
  memcpy(vf, VF_INIT, sizeof(vf));
  memcpy(p, P_INIT, sizeof(p));
  memcpy(nu_t, NUT_INIT, sizeof(nu_t));
  memcpy(kf, K_INIT, sizeof(kf));
  memcpy(ef, EPS_INIT, sizeof(ef));
  memcpy(wf, OMEGA_INIT, sizeof(wf));
  sync_cells(uf, vf, uc, vc);
  update_wall_shear(uf, vf, uc, vc, tb, tt, tl, tr, nwb, nwt, nwl, nwr);

  double t0 = wall_time_ms();
  for (int st = 0; st < STEPS; ++st) {{
    compute_rhs(uf, vf, nu_t, nwb, nwt, nwl, nwr, ru1, rv1);
    for (int k = 0; k < NU_FACE; ++k) u1[k] = uf[k] + DT * ru1[k];
    for (int k = 0; k < NV_FACE; ++k) v1[k] = vf[k] + DT * rv1[k];
    if (HAS_SOLID) enforce_solid_faces(u1, v1);
    project_uv(u1, v1, p1, rhs, b, r, z, d, ad, inv_diag);
    if (HAS_SOLID) enforce_solid_faces(u1, v1);

    compute_rhs(u1, v1, nu_t, nwb, nwt, nwl, nwr, ru2, rv2);
    for (int k = 0; k < NU_FACE; ++k) uf[k] = 0.5 * (uf[k] + u1[k] + DT * ru2[k]);
    for (int k = 0; k < NV_FACE; ++k) vf[k] = 0.5 * (vf[k] + v1[k] + DT * rv2[k]);
    if (HAS_SOLID) enforce_solid_faces(uf, vf);
    project_uv(uf, vf, p2, rhs, b, r, z, d, ad, inv_diag);
    if (HAS_SOLID) enforce_solid_faces(uf, vf);
    if (IS_CHANNEL) enforce_channel_fringe(uf, vf);
    for (int k = 0; k < NP; ++k) p[k] = 0.5 * p1[k] + p2[k];

    if (TCODE != 0) {{
      sync_cells(uf, vf, uc, vc);
      update_wall_shear(uf, vf, uc, vc, tb, tt, tl, tr, nwb, nwt, nwl, nwr);
      if (TCODE == 1) {{
        update_smagorinsky_nut(uc, vc, tb, tt, tl, tr, nu_t, smag);
      }} else if (TCODE == 2) {{
        cell_strain_mag(uc, vc, smag);
        for (int k = 0; k < NP; ++k) {{
          gk[k] = NU + nu_t[k] / KE_SIGK;
          ge[k] = NU + nu_t[k] / KE_SIGE;
        }}
        scalar_adv_diff(uf, vf, kf, gk, tk);
        scalar_adv_diff(uf, vf, ef, ge, te);
        for (int k = 0; k < NP; ++k) {{
          double kv = kf[k] > K_FLOOR ? kf[k] : K_FLOOR;
          double ev = ef[k] > EPS_FLOOR ? ef[k] : EPS_FLOOR;
          double pk = nu_t[k] * smag[k] * smag[k];
          if (pk > 10.0 * ev) pk = 10.0 * ev;
          double kval = (kv + DT * (tk[k] + pk)) / (1.0 + DT * (ev / kv));
          double eval = (ev + DT * (te[k] + KE_C1E * (ev / kv) * pk)) / (1.0 + DT * (KE_C2E * ev / kv));
          kn[k] = kval > K_FLOOR ? kval : K_FLOOR;
          en[k] = eval > EPS_FLOOR ? eval : EPS_FLOOR;
        }}
        if (BCODE == 1 && USE_WF) {{
          double inv_rho = 1.0 / RHO, yw_y = 0.5 * DY, yw_x = 0.5 * DX, scmu = sqrt(KE_CMU);
          for (int j = 0; j < NY; ++j) {{
            for (int i = 0; i < NX; ++i) {{
              if (j != 0 && j != NY - 1 && i != 0 && i != NX - 1) continue;
              int k = j * NX + i;
              double bd = 1e30, tw = 0.0;
              if (j == 0 && yw_y < bd) {{ bd = yw_y; tw = fabs(tb[i]); }}
              if (j == NY - 1 && yw_y < bd) {{ bd = yw_y; tw = fabs(tt[i]); }}
              if (i == 0 && yw_x < bd) {{ bd = yw_x; tw = fabs(tl[j]); }}
              if (i == NX - 1 && yw_x < bd) {{ bd = yw_x; tw = fabs(tr[j]); }}
              double utau = sqrt(tw * inv_rho);
              if (bd * utau / NU > YP_CRIT) {{
                double ew = (utau * utau * utau) / (KAPPA * bd);
                double kw = (utau * utau) / scmu;
                en[k] = ew > EPS_FLOOR ? ew : EPS_FLOOR;
                double km = 0.5 * (kn[k] + (kw > K_FLOOR ? kw : K_FLOOR));
                if (km > kn[k]) kn[k] = km;
              }} else {{
                double ew = 2.0 * NU * kn[k] / (bd * bd);
                en[k] = ew > EPS_FLOOR ? ew : EPS_FLOOR;
              }}
            }}
          }}
        }}
        memcpy(kf, kn, sizeof(kn));
        memcpy(ef, en, sizeof(en));
        refresh_rans_nut(uc, vc, kf, ef, wf, nu_t, smag);
      }} else if (TCODE == 3) {{
        cell_strain_mag(uc, vc, smag);
        double inv_2dx = 0.5 / DX, inv_2dy = 0.5 / DY;
        for (int j = 0; j < NY; ++j) {{
          int row = j * NX, rm = ((j - 1 + NY) % NY) * NX, rp = ((j + 1) % NY) * NX;
          for (int i = 0; i < NX; ++i) {{
            int k = row + i;
            double kv = kf[k] > K_FLOOR ? kf[k] : K_FLOOR;
            double wv = wf[k] > OMEGA_FLOOR ? wf[k] : OMEGA_FLOOR;
            double dkdx, dkdy, dwdx, dwdy;
            if (BCODE == 0) {{
              int im = (i - 1 + NX) % NX, ip = (i + 1) % NX;
              dkdx = (kf[row + ip] - kf[row + im]) * inv_2dx;
              dkdy = (kf[rp + i] - kf[rm + i]) * inv_2dy;
              dwdx = (wf[row + ip] - wf[row + im]) * inv_2dx;
              dwdy = (wf[rp + i] - wf[rm + i]) * inv_2dy;
            }} else {{
              if (i > 0 && i < NX - 1) {{ dkdx = (kf[k + 1] - kf[k - 1]) * inv_2dx; dwdx = (wf[k + 1] - wf[k - 1]) * inv_2dx; }}
              else if (i == 0) {{ dkdx = (kf[k + 1] - kf[k]) / DX; dwdx = (wf[k + 1] - wf[k]) / DX; }}
              else {{ dkdx = (kf[k] - kf[k - 1]) / DX; dwdx = (wf[k] - wf[k - 1]) / DX; }}
              if (j > 0 && j < NY - 1) {{ dkdy = (kf[k + NX] - kf[k - NX]) * inv_2dy; dwdy = (wf[k + NX] - wf[k - NX]) * inv_2dy; }}
              else if (j == 0) {{ dkdy = (kf[k + NX] - kf[k]) / DY; dwdy = (wf[k + NX] - wf[k]) / DY; }}
              else {{ dkdy = (kf[k] - kf[k - NX]) / DY; dwdy = (wf[k] - wf[k - NX]) / DY; }}
            }}
            double gd = dkdx * dwdx + dkdy * dwdy;
            double f1, f2;
            sst_blend(kv, wv, WALL_DIST[k], gd, &f1, &f2);
            f1_a[k] = f1; gd_a[k] = gd;
            gk[k] = NU + (f1 * SST_SK1 + (1.0 - f1) * SST_SK2) * nu_t[k];
            ge[k] = NU + (f1 * SST_SW1 + (1.0 - f1) * SST_SW2) * nu_t[k];
          }}
        }}
        scalar_adv_diff(uf, vf, kf, gk, tk);
        scalar_adv_diff(uf, vf, wf, ge, te);
        for (int k = 0; k < NP; ++k) {{
          double kv = kf[k] > K_FLOOR ? kf[k] : K_FLOOR;
          double wv = wf[k] > OMEGA_FLOOR ? wf[k] : OMEGA_FLOOR;
          double f1 = f1_a[k];
          double beta = f1 * SST_B1 + (1.0 - f1) * SST_B2;
          double gam = f1 * SST_G1 + (1.0 - f1) * SST_G2;
          double pk = nu_t[k] * smag[k] * smag[k];
          double pk_lim = 10.0 * SST_BS * kv * wv;
          if (pk > pk_lim) pk = pk_lim;
          double kval = (kv + DT * (tk[k] + pk)) / (1.0 + DT * (SST_BS * wv));
          double nts = nu_t[k] > 1e-15 ? nu_t[k] : 1e-15;
          double pw = gam * (pk / nts);
          double cw = 2.0 * (1.0 - f1) * SST_SW2 * gd_a[k] / wv;
          double wval;
          if (cw >= 0.0) wval = (wv + DT * (te[k] + pw + cw)) / (1.0 + DT * (beta * wv));
          else wval = (wv + DT * (te[k] + pw)) / (1.0 + DT * (beta * wv - cw / wv));
          kn[k] = kval > K_FLOOR ? kval : K_FLOOR;
          en[k] = wval > OMEGA_FLOOR ? wval : OMEGA_FLOOR;
        }}
        if (BCODE == 1) {{
          double inv_rho = 1.0 / RHO, yw_y = 0.5 * DY, yw_x = 0.5 * DX, sbs = sqrt(SST_BS);
          for (int j = 0; j < NY; ++j) {{
            for (int i = 0; i < NX; ++i) {{
              if (j != 0 && j != NY - 1 && i != 0 && i != NX - 1) continue;
              int k = j * NX + i;
              double bd = 1e30, tw = 0.0;
              if (j == 0 && yw_y < bd) {{ bd = yw_y; tw = fabs(tb[i]); }}
              if (j == NY - 1 && yw_y < bd) {{ bd = yw_y; tw = fabs(tt[i]); }}
              if (i == 0 && yw_x < bd) {{ bd = yw_x; tw = fabs(tl[j]); }}
              if (i == NX - 1 && yw_x < bd) {{ bd = yw_x; tw = fabs(tr[j]); }}
              double wvis = 6.0 * NU / (SST_B1 * bd * bd);
              if (USE_WF) {{
                double wlog = sqrt(tw * inv_rho) / (sbs * KAPPA * bd);
                double wv_w = hypot(wvis, wlog);
                en[k] = wv_w > OMEGA_FLOOR ? wv_w : OMEGA_FLOOR;
              }} else en[k] = wvis > OMEGA_FLOOR ? wvis : OMEGA_FLOOR;
            }}
          }}
        }}
        memcpy(kf, kn, sizeof(kn));
        memcpy(wf, en, sizeof(en));
        refresh_rans_nut(uc, vc, kf, ef, wf, nu_t, smag);
      }}
    }}
  }}
  double elapsed_ms = wall_time_ms() - t0;
  sync_cells(uf, vf, uc, vc);
  printf("ELAPSED_MS=%.6f\\n", elapsed_ms);
  if (dump) {{
    printf("U"); for (int k = 0; k < NP; ++k) printf(" %.17g", uc[k]); printf("\\n");
    printf("V"); for (int k = 0; k < NP; ++k) printf(" %.17g", vc[k]); printf("\\n");
    printf("P"); for (int k = 0; k < NP; ++k) printf(" %.17g", p[k]); printf("\\n");
    printf("NUT"); for (int k = 0; k < NP; ++k) printf(" %.17g", nu_t[k]); printf("\\n");
    printf("K"); for (int k = 0; k < NP; ++k) printf(" %.17g", kf[k]); printf("\\n");
    printf("EPS"); for (int k = 0; k < NP; ++k) printf(" %.17g", ef[k]); printf("\\n");
    printf("OMEGA"); for (int k = 0; k < NP; ++k) printf(" %.17g", wf[k]); printf("\\n");
  }}
  return 0;
}}
"""
    return EmittedC99(
        name=name,
        solver_kind=f"fluid_{solver.turbulence_model}",
        source_code=code,
        nx=nx,
        ny=ny,
        steps=int(steps),
    )


def emit_compressible_reacting_1d_c(
    solver: Any,
    dt: float,
    steps: int,
    *,
    name: str = "Reacting1D",
) -> EmittedC99:
    """Emit standalone ISO C99 for `CompressibleReacting1D`."""
    nx = int(solver.nx)
    bc_map = {"transmissive": 0, "reflective": 1, "periodic": 2}
    bc_code = bc_map[solver.boundary]
    visc_flag = 1 if solver.viscous else 0
    arrays = "".join(
        [
            _c_array_f64("RHO_INIT", list(solver.rho)),
            _c_array_f64("RU_INIT", list(solver.rho_u)),
            _c_array_f64("E_INIT", list(solver.energy)),
            _c_array_f64("RY_INIT", list(solver.rho_y)),
        ]
    )

    code = f"""/* Standalone ISO C99 1D compressible reacting HLLC + MUSCL-Hancock kernel for {name} */
#define _POSIX_C_SOURCE 199309L
#include <math.h>
#include <stdio.h>
#include <string.h>
#include <time.h>

#define NX {nx}
#define BC_CODE {bc_code}
#define VISCOUS {visc_flag}
#define STEPS {int(steps)}

static const double DT = {float(dt):.17g};
static const double DX = {float(solver.dx):.17g};
static const double GAMMA = {float(solver.gamma):.17g};
static const double R_GAS = {float(solver.r_gas):.17g};
static const double Q_HEAT = {float(solver.q_heat):.17g};
static const double PRE_EXP = {float(solver.pre_exp):.17g};
static const double ACT_E = {float(solver.act_energy):.17g};
static const double T_IGN = {float(solver.t_ign):.17g};
static const double MU0 = {float(solver.mu0):.17g};
static const double T_REF_S = {float(solver.t_ref_suth):.17g};
static const double S_SUTH = {float(solver.s_suth):.17g};
static const double PRANDTL = {float(solver.prandtl):.17g};
static const double SCHMIDT = {float(solver.schmidt):.17g};
static const double RHO_FLOOR = 1e-12;
static const double P_FLOOR = 1e-12;
static const double T_FLOOR = 1e-9;

{arrays}
static double wall_time_ms(void) {{
  struct timespec ts;
  clock_gettime(CLOCK_MONOTONIC, &ts);
  return 1000.0 * (double)ts.tv_sec + 1e-6 * (double)ts.tv_nsec;
}}

static double clamp01(double v) {{ return v < 0.0 ? 0.0 : (v > 1.0 ? 1.0 : v); }}

static double sutherland(double temp) {{
  double ts = temp > T_FLOOR ? temp : T_FLOOR;
  double ratio = ts / T_REF_S;
  return MU0 * (ratio * sqrt(ratio)) * ((T_REF_S + S_SUTH) / (ts + S_SUTH));
}}

static double van_leer(double dl, double dr) {{
  double p = dl * dr;
  if (p <= 0.0) return 0.0;
  double d = dl + dr;
  return d == 0.0 ? 0.0 : (2.0 * p) / d;
}}

static double press_1d(double r, double ru, double e, double ry) {{
  double u = ru / r, y = ry / r;
  return (GAMMA - 1.0) * (e - 0.5 * r * u * u - r * Q_HEAT * (1.0 - y));
}}

static void ghost_1d(int idx, int *ci, double *su) {{
  if (idx >= 0 && idx < NX) {{ *ci = idx; *su = 1.0; return; }}
  if (BC_CODE == 2) {{ *ci = ((idx % NX) + NX) % NX; *su = 1.0; return; }}
  if (BC_CODE == 1) {{
    *ci = idx < 0 ? (-1 - idx) : (2 * NX - 1 - idx);
    *su = -1.0;
    return;
  }}
  *ci = idx < 0 ? 0 : (NX - 1);
  *su = 1.0;
}}

static void prim_at(const double *rho, const double *ru, const double *en, const double *ry, int idx, double q[4]) {{
  int ci; double su;
  ghost_1d(idx, &ci, &su);
  double r = rho[ci] > RHO_FLOOR ? rho[ci] : RHO_FLOOR;
  double u = su * (ru[ci] / r);
  double y = clamp01(ry[ci] / r);
  double p = press_1d(r, ru[ci], en[ci], ry[ci]);
  q[0] = r; q[1] = u; q[2] = p > P_FLOOR ? p : P_FLOOR; q[3] = y;
}}

static void hllc_1d(const double ql[4], const double qr[4], double f[4]) {{
  double rl = ql[0] > RHO_FLOOR ? ql[0] : RHO_FLOOR;
  double rr = qr[0] > RHO_FLOOR ? qr[0] : RHO_FLOOR;
  double ul = ql[1], ur = qr[1];
  double pl = ql[2] > P_FLOOR ? ql[2] : P_FLOOR;
  double pr = qr[2] > P_FLOOR ? qr[2] : P_FLOOR;
  double yl = ql[3], yr = qr[3];
  double gm1 = GAMMA - 1.0, gp1_2g = (GAMMA + 1.0) / (2.0 * GAMMA);
  double al = sqrt(GAMMA * pl / rl), ar = sqrt(GAMMA * pr / rr);
  double el = pl / gm1 + 0.5 * rl * ul * ul + rl * Q_HEAT * (1.0 - yl);
  double er = pr / gm1 + 0.5 * rr * ur * ur + rr * Q_HEAT * (1.0 - yr);
  double pvrs = 0.5 * (pl + pr) - 0.5 * (ur - ul) * 0.5 * (rl + rr) * 0.5 * (al + ar);
  double ps = pvrs > 0.0 ? pvrs : 0.0;
  double flq = ps <= pl ? 1.0 : sqrt(1.0 + gp1_2g * (ps / pl - 1.0));
  double frq = ps <= pr ? 1.0 : sqrt(1.0 + gp1_2g * (ps / pr - 1.0));
  double sl = ul - al * flq, sr = ur + ar * frq;
  if (sl >= 0.0) {{
    f[0] = rl * ul; f[1] = rl * ul * ul + pl; f[2] = (el + pl) * ul; f[3] = rl * yl * ul; return;
  }}
  if (sr <= 0.0) {{
    f[0] = rr * ur; f[1] = rr * ur * ur + pr; f[2] = (er + pr) * ur; f[3] = rr * yr * ur; return;
  }}
  double ml = rl * (sl - ul), mr = rr * (sr - ur), den = ml - mr;
  double ss = fabs(den) > 1e-30 ? (pr - pl + ul * ml - ur * mr) / den : 0.5 * (ul + ur);
  if (ss >= 0.0) {{
    double fac = fabs(sl - ss) > 1e-30 ? ml / (sl - ss) : rl;
    double us2 = fac * (el / rl + (ss - ul) * (ss + pl / ml));
    f[0] = rl * ul + sl * (fac - rl);
    f[1] = rl * ul * ul + pl + sl * (fac * ss - rl * ul);
    f[2] = (el + pl) * ul + sl * (us2 - el);
    f[3] = rl * yl * ul + sl * (fac * yl - rl * yl);
  }} else {{
    double fac = fabs(sr - ss) > 1e-30 ? mr / (sr - ss) : rr;
    double us2 = fac * (er / rr + (ss - ur) * (ss + pr / mr));
    f[0] = rr * ur + sr * (fac - rr);
    f[1] = rr * ur * ur + pr + sr * (fac * ss - rr * ur);
    f[2] = (er + pr) * ur + sr * (us2 - er);
    f[3] = rr * yr * ur + sr * (fac * yr - rr * yr);
  }}
}}

static double react_k(double temp) {{
  if (temp < T_IGN) return 0.0;
  double arg = -ACT_E / (R_GAS * temp);
  return arg < -700.0 ? 0.0 : PRE_EXP * exp(arg);
}}

static double react_cell(double r, double e_kin, double e_tot, double y0, double dt_r) {{
  if (PRE_EXP <= 0.0 || dt_r <= 0.0 || y0 >= 1.0) return clamp01(y0);
  double y = clamp01(y0);
  double cv = R_GAS / (GAMMA - 1.0), rcv = r * cv, eb = e_tot - e_kin, dtdy = Q_HEAT / cv;
  double t_loc = 0.0;
  for (int st = 0; st < 256; ++st) {{
    double rem = dt_r - t_loc;
    if (rem <= 1e-15 * dt_r || y >= 1.0) break;
    double temp = (eb - r * Q_HEAT * (1.0 - y)) / rcv;
    if (temp < T_FLOOR) temp = T_FLOOR;
    double kr = react_k(temp);
    if (kr <= 0.0) break;
    double h = rem;
    double hk = 0.15 / kr;
    if (hk < h) h = hk;
    double dtr = kr * (1.0 - y) * dtdy;
    if (dtr > 0.0) {{
      double ht = 0.15 * temp / dtr;
      if (ht < h) h = ht;
    }}
    if (h < rem / 256.0) {{
      y = clamp01(1.0 - (1.0 - y) * exp(-kr * rem));
      break;
    }}
    double t1 = (eb - r * Q_HEAT * (1.0 - y)) / rcv; if (t1 < T_FLOOR) t1 = T_FLOOR;
    double k1 = (1.0 - y) * react_k(t1);
    double y2 = clamp01(y + 0.5 * h * k1);
    double t2 = (eb - r * Q_HEAT * (1.0 - y2)) / rcv; if (t2 < T_FLOOR) t2 = T_FLOOR;
    double k2 = y2 >= 1.0 ? 0.0 : (1.0 - y2) * react_k(t2);
    double y3 = clamp01(y + 0.5 * h * k2);
    double t3 = (eb - r * Q_HEAT * (1.0 - y3)) / rcv; if (t3 < T_FLOOR) t3 = T_FLOOR;
    double k3 = y3 >= 1.0 ? 0.0 : (1.0 - y3) * react_k(t3);
    double y4 = clamp01(y + h * k3);
    double t4 = (eb - r * Q_HEAT * (1.0 - y4)) / rcv; if (t4 < T_FLOOR) t4 = T_FLOOR;
    double k4 = y4 >= 1.0 ? 0.0 : (1.0 - y4) * react_k(t4);
    y = clamp01(y + (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4));
    t_loc += h;
  }}
  return y;
}}

static void react_all(double *rho, double *ru, double *en, double *ry, double dt_r) {{
  if (PRE_EXP <= 0.0 || dt_r <= 0.0) return;
  for (int i = 0; i < NX; ++i) {{
    double r = rho[i];
    double e_kin = 0.5 * ru[i] * ru[i] / r;
    ry[i] = r * react_cell(r, e_kin, en[i], ry[i] / r, dt_r);
  }}
}}

int main(int argc, char **argv) {{
  int dump = (argc > 1 && strcmp(argv[1], "--dump") == 0);
  double rho[NX], ru[NX], en[NX], ry[NX];
  double ulp[NX + 2][4], urp[NX + 2][4], flx[NX + 1][4];
  memcpy(rho, RHO_INIT, sizeof(rho));
  memcpy(ru, RU_INIT, sizeof(ru));
  memcpy(en, E_INIT, sizeof(en));
  memcpy(ry, RY_INIT, sizeof(ry));
  double dtdx = DT / DX, hdtdx = 0.5 * dtdx, gm1 = GAMMA - 1.0, cp = GAMMA * R_GAS / gm1, inv_dx = 1.0 / DX;

  double t0 = wall_time_ms();
  for (int st = 0; st < STEPS; ++st) {{
    react_all(rho, ru, en, ry, 0.5 * DT);
    for (int idx = 0; idx < NX + 2; ++idx) {{
      int gi = idx - 1;
      double qm[4], qc[4], qp[4];
      prim_at(rho, ru, en, ry, gi - 1, qm);
      prim_at(rho, ru, en, ry, gi, qc);
      prim_at(rho, ru, en, ry, gi + 1, qp);
      double dr = van_leer(qc[0] - qm[0], qp[0] - qc[0]);
      double du = van_leer(qc[1] - qm[1], qp[1] - qc[1]);
      double dp = van_leer(qc[2] - qm[2], qp[2] - qc[2]);
      double dy = van_leer(qc[3] - qm[3], qp[3] - qc[3]);
      double rl = qc[0] - 0.5 * dr, rr = qc[0] + 0.5 * dr;
      double ul = qc[1] - 0.5 * du, ur = qc[1] + 0.5 * du;
      double pl = qc[2] - 0.5 * dp, pr = qc[2] + 0.5 * dp;
      double yl = qc[3] - 0.5 * dy, yr = qc[3] + 0.5 * dy;
      if (rl <= RHO_FLOOR || rr <= RHO_FLOOR || pl <= P_FLOOR || pr <= P_FLOOR) {{
        rl = rr = qc[0]; ul = ur = qc[1]; pl = pr = qc[2]; yl = yr = qc[3];
      }} else {{
        yl = clamp01(yl); yr = clamp01(yr);
      }}
      double el = pl / gm1 + 0.5 * rl * ul * ul + rl * Q_HEAT * (1.0 - yl);
      double er = pr / gm1 + 0.5 * rr * ur * ur + rr * Q_HEAT * (1.0 - yr);
      double df0 = rr * ur - rl * ul;
      double df1 = (rr * ur * ur + pr) - (rl * ul * ul + pl);
      double df2 = (er + pr) * ur - (el + pl) * ul;
      double df3 = rr * yr * ur - rl * yl * ul;
      double ul0 = rl - hdtdx * df0, ul1 = rl * ul - hdtdx * df1, ul2 = el - hdtdx * df2, ul3 = rl * yl - hdtdx * df3;
      double ur0 = rr - hdtdx * df0, ur1 = rr * ur - hdtdx * df1, ur2 = er - hdtdx * df2, ur3 = rr * yr - hdtdx * df3;
      double plh = press_1d(ul0 > RHO_FLOOR ? ul0 : RHO_FLOOR, ul1, ul2, ul3);
      double prh = press_1d(ur0 > RHO_FLOOR ? ur0 : RHO_FLOOR, ur1, ur2, ur3);
      if (ul0 > RHO_FLOOR && ur0 > RHO_FLOOR && plh > P_FLOOR && prh > P_FLOOR) {{
        ulp[idx][0] = ul0; ulp[idx][1] = ul1 / ul0; ulp[idx][2] = plh; ulp[idx][3] = clamp01(ul3 / ul0);
        urp[idx][0] = ur0; urp[idx][1] = ur1 / ur0; urp[idx][2] = prh; urp[idx][3] = clamp01(ur3 / ur0);
      }} else {{
        ulp[idx][0] = rl; ulp[idx][1] = ul; ulp[idx][2] = pl; ulp[idx][3] = yl;
        urp[idx][0] = rr; urp[idx][1] = ur; urp[idx][2] = pr; urp[idx][3] = yr;
      }}
    }}
    for (int fi = 0; fi < NX + 1; ++fi) {{
      hllc_1d(urp[fi], ulp[fi + 1], flx[fi]);
      if (VISCOUS) {{
        double ql[4], qr[4];
        prim_at(rho, ru, en, ry, fi - 1, ql);
        prim_at(rho, ru, en, ry, fi, qr);
        double tl = ql[2] / (ql[0] * R_GAS), tr = qr[2] / (qr[0] * R_GAS);
        double muf = sutherland(0.5 * (tl + tr));
        double kf = muf * cp / PRANDTL;
        double uf = 0.5 * (ql[1] + qr[1]);
        double tau = (4.0 / 3.0) * muf * (qr[1] - ql[1]) * inv_dx;
        double qc = -kf * (tr - tl) * inv_dx;
        double jy = -(muf / SCHMIDT) * (qr[3] - ql[3]) * inv_dx;
        flx[fi][1] -= tau;
        flx[fi][2] -= (uf * tau - qc);
        flx[fi][3] += jy;
      }}
    }}
    for (int i = 0; i < NX; ++i) {{
      double rn = rho[i] - dtdx * (flx[i + 1][0] - flx[i][0]);
      if (rn < RHO_FLOOR) rn = RHO_FLOOR;
      double run = ru[i] - dtdx * (flx[i + 1][1] - flx[i][1]);
      double enn = en[i] - dtdx * (flx[i + 1][2] - flx[i][2]);
      double ryn = ry[i] - dtdx * (flx[i + 1][3] - flx[i][3]);
      if (ryn < 0.0) ryn = 0.0;
      if (ryn > rn) ryn = rn;
      if (press_1d(rn, run, enn, ryn) < P_FLOOR) {{
        enn = P_FLOOR / gm1 + 0.5 * run * run / rn + rn * Q_HEAT * (1.0 - ryn / rn);
      }}
      rho[i] = rn; ru[i] = run; en[i] = enn; ry[i] = ryn;
    }}
    react_all(rho, ru, en, ry, 0.5 * DT);
  }}
  double elapsed_ms = wall_time_ms() - t0;
  printf("ELAPSED_MS=%.6f\\n", elapsed_ms);
  if (dump) {{
    printf("RHO"); for (int i = 0; i < NX; ++i) printf(" %.17g", rho[i]); printf("\\n");
    printf("RU"); for (int i = 0; i < NX; ++i) printf(" %.17g", ru[i]); printf("\\n");
    printf("E"); for (int i = 0; i < NX; ++i) printf(" %.17g", en[i]); printf("\\n");
    printf("RY"); for (int i = 0; i < NX; ++i) printf(" %.17g", ry[i]); printf("\\n");
  }}
  return 0;
}}
"""
    return EmittedC99(
        name=name,
        solver_kind="compressible_reacting_1d",
        source_code=code,
        nx=nx,
        ny=1,
        steps=int(steps),
    )


def emit_compressible_reacting_2d_c(
    solver: Any,
    dt: float,
    steps: int,
    *,
    name: str = "Reacting2D",
) -> EmittedC99:
    """Emit standalone ISO C99 for `CompressibleReacting2D`."""
    nx, ny = int(solver.nx), int(solver.ny)
    n = nx * ny
    bc_map = {"transmissive": 0, "reflective": 1, "periodic": 2}
    bc_code = bc_map[solver.boundary]
    visc_flag = 1 if solver.viscous else 0
    arrays = "".join(
        [
            _c_array_f64("RHO_INIT", list(solver.rho)),
            _c_array_f64("RU_INIT", list(solver.rho_u)),
            _c_array_f64("RV_INIT", list(solver.rho_v)),
            _c_array_f64("E_INIT", list(solver.energy)),
            _c_array_f64("RY_INIT", list(solver.rho_y)),
        ]
    )

    code = f"""/* Standalone ISO C99 2D unsplit compressible reacting HLLC + MUSCL-Hancock kernel for {name} */
#define _POSIX_C_SOURCE 199309L
#include <math.h>
#include <stdio.h>
#include <string.h>
#include <time.h>

#define NX {nx}
#define NY {ny}
#define NCELLS {n}
#define SX (NX + 2)
#define SY (NY + 2)
#define BC_CODE {bc_code}
#define VISCOUS {visc_flag}
#define STEPS {int(steps)}

static const double DT = {float(dt):.17g};
static const double DX = {float(solver.dx):.17g};
static const double DY = {float(solver.dy):.17g};
static const double GAMMA = {float(solver.gamma):.17g};
static const double R_GAS = {float(solver.r_gas):.17g};
static const double Q_HEAT = {float(solver.q_heat):.17g};
static const double PRE_EXP = {float(solver.pre_exp):.17g};
static const double ACT_E = {float(solver.act_energy):.17g};
static const double T_IGN = {float(solver.t_ign):.17g};
static const double MU0 = {float(solver.mu0):.17g};
static const double T_REF_S = {float(solver.t_ref_suth):.17g};
static const double S_SUTH = {float(solver.s_suth):.17g};
static const double PRANDTL = {float(solver.prandtl):.17g};
static const double SCHMIDT = {float(solver.schmidt):.17g};
static const double RHO_FLOOR = 1e-12;
static const double P_FLOOR = 1e-12;
static const double T_FLOOR = 1e-9;

{arrays}
static double wall_time_ms(void) {{
  struct timespec ts;
  clock_gettime(CLOCK_MONOTONIC, &ts);
  return 1000.0 * (double)ts.tv_sec + 1e-6 * (double)ts.tv_nsec;
}}

static double clamp01(double v) {{ return v < 0.0 ? 0.0 : (v > 1.0 ? 1.0 : v); }}

static double sutherland(double temp) {{
  double ts = temp > T_FLOOR ? temp : T_FLOOR;
  double ratio = ts / T_REF_S;
  return MU0 * (ratio * sqrt(ratio)) * ((T_REF_S + S_SUTH) / (ts + S_SUTH));
}}

static double van_leer(double dl, double dr) {{
  double p = dl * dr;
  if (p <= 0.0) return 0.0;
  double d = dl + dr;
  return d == 0.0 ? 0.0 : (2.0 * p) / d;
}}

static double press_2d(double r, double ru, double rv, double e, double ry) {{
  double ir = 1.0 / r, u = ru * ir, v = rv * ir, y = ry * ir;
  return (GAMMA - 1.0) * (e - 0.5 * r * (u * u + v * v) - r * Q_HEAT * (1.0 - y));
}}

static void ghost_idx(int idx, int n, int *ci, double *sg) {{
  if (idx >= 0 && idx < n) {{ *ci = idx; *sg = 1.0; return; }}
  if (BC_CODE == 2) {{ *ci = ((idx % n) + n) % n; *sg = 1.0; return; }}
  if (BC_CODE == 1) {{ *ci = idx < 0 ? (-1 - idx) : (2 * n - 1 - idx); *sg = -1.0; return; }}
  *ci = idx < 0 ? 0 : (n - 1);
  *sg = 1.0;
}}

static void prim_at(const double *rho, const double *ru, const double *rv, const double *en, const double *ry,
                    int i, int j, double q[5]) {{
  int ci, cj; double su, sv;
  ghost_idx(i, NX, &ci, &su);
  ghost_idx(j, NY, &cj, &sv);
  int k = cj * NX + ci;
  double r = rho[k] > RHO_FLOOR ? rho[k] : RHO_FLOOR;
  double u = su * (ru[k] / r), v = sv * (rv[k] / r), y = clamp01(ry[k] / r);
  double p = press_2d(r, ru[k], rv[k], en[k], ry[k]);
  q[0] = r; q[1] = u; q[2] = v; q[3] = p > P_FLOOR ? p : P_FLOOR; q[4] = y;
}}

static void hllc_2d(const double ql[5], const double qr[5], int swap_uv, double f[5]) {{
  double rl = ql[0] > RHO_FLOOR ? ql[0] : RHO_FLOOR;
  double rr = qr[0] > RHO_FLOOR ? qr[0] : RHO_FLOOR;
  double unl = swap_uv ? ql[2] : ql[1], utl = swap_uv ? ql[1] : ql[2];
  double unr = swap_uv ? qr[2] : qr[1], utr = swap_uv ? qr[1] : qr[2];
  double pl = ql[3] > P_FLOOR ? ql[3] : P_FLOOR;
  double pr = qr[3] > P_FLOOR ? qr[3] : P_FLOOR;
  double yl = ql[4], yr = qr[4];
  double gm1 = GAMMA - 1.0, gp1_2g = (GAMMA + 1.0) / (2.0 * GAMMA);
  double al = sqrt(GAMMA * pl / rl), ar = sqrt(GAMMA * pr / rr);
  double el = pl / gm1 + rl * 0.5 * (unl * unl + utl * utl) + rl * Q_HEAT * (1.0 - yl);
  double er = pr / gm1 + rr * 0.5 * (unr * unr + utr * utr) + rr * Q_HEAT * (1.0 - yr);
  double pvrs = 0.5 * (pl + pr) - 0.5 * (unr - unl) * 0.5 * (rl + rr) * 0.5 * (al + ar);
  double ps = pvrs > 0.0 ? pvrs : 0.0;
  double flq = ps <= pl ? 1.0 : sqrt(1.0 + gp1_2g * (ps / pl - 1.0));
  double frq = ps <= pr ? 1.0 : sqrt(1.0 + gp1_2g * (ps / pr - 1.0));
  double sl = unl - al * flq, sr = unr + ar * frq;
  double f0, fn, ft, f3, f4;
  if (sl >= 0.0) {{
    f0 = rl * unl; fn = rl * unl * unl + pl; ft = rl * unl * utl; f3 = (el + pl) * unl; f4 = rl * yl * unl;
  }} else if (sr <= 0.0) {{
    f0 = rr * unr; fn = rr * unr * unr + pr; ft = rr * unr * utr; f3 = (er + pr) * unr; f4 = rr * yr * unr;
  }} else {{
    double ml = rl * (sl - unl), mr = rr * (sr - unr), den = ml - mr;
    double ss = fabs(den) > 1e-30 ? (pr - pl + unl * ml - unr * mr) / den : 0.5 * (unl + unr);
    if (ss >= 0.0) {{
      double fac = fabs(sl - ss) > 1e-30 ? ml / (sl - ss) : rl;
      double us3 = fac * (el / rl + (ss - unl) * (ss + pl / ml));
      f0 = rl * unl + sl * (fac - rl);
      fn = rl * unl * unl + pl + sl * (fac * ss - rl * unl);
      ft = rl * unl * utl + sl * (fac * utl - rl * utl);
      f3 = (el + pl) * unl + sl * (us3 - el);
      f4 = rl * yl * unl + sl * (fac * yl - rl * yl);
    }} else {{
      double fac = fabs(sr - ss) > 1e-30 ? mr / (sr - ss) : rr;
      double us3 = fac * (er / rr + (ss - unr) * (ss + pr / mr));
      f0 = rr * unr + sr * (fac - rr);
      fn = rr * unr * unr + pr + sr * (fac * ss - rr * unr);
      ft = rr * unr * utr + sr * (fac * utr - rr * utr);
      f3 = (er + pr) * unr + sr * (us3 - er);
      f4 = rr * yr * unr + sr * (fac * yr - rr * yr);
    }}
  }}
  f[0] = f0; f[1] = swap_uv ? ft : fn; f[2] = swap_uv ? fn : ft; f[3] = f3; f[4] = f4;
}}

static double react_k(double temp) {{
  if (temp < T_IGN) return 0.0;
  double arg = -ACT_E / (R_GAS * temp);
  return arg < -700.0 ? 0.0 : PRE_EXP * exp(arg);
}}

static double react_cell(double r, double e_kin, double e_tot, double y0, double dt_r) {{
  if (PRE_EXP <= 0.0 || dt_r <= 0.0 || y0 >= 1.0) return clamp01(y0);
  double y = clamp01(y0);
  double cv = R_GAS / (GAMMA - 1.0), rcv = r * cv, eb = e_tot - e_kin, dtdy = Q_HEAT / cv;
  double t_loc = 0.0;
  for (int st = 0; st < 256; ++st) {{
    double rem = dt_r - t_loc;
    if (rem <= 1e-15 * dt_r || y >= 1.0) break;
    double temp = (eb - r * Q_HEAT * (1.0 - y)) / rcv;
    if (temp < T_FLOOR) temp = T_FLOOR;
    double kr = react_k(temp);
    if (kr <= 0.0) break;
    double h = rem;
    double hk = 0.15 / kr;
    if (hk < h) h = hk;
    double dtr = kr * (1.0 - y) * dtdy;
    if (dtr > 0.0) {{
      double ht = 0.15 * temp / dtr;
      if (ht < h) h = ht;
    }}
    if (h < rem / 256.0) {{
      y = clamp01(1.0 - (1.0 - y) * exp(-kr * rem));
      break;
    }}
    double t1 = (eb - r * Q_HEAT * (1.0 - y)) / rcv; if (t1 < T_FLOOR) t1 = T_FLOOR;
    double k1 = (1.0 - y) * react_k(t1);
    double y2 = clamp01(y + 0.5 * h * k1);
    double t2 = (eb - r * Q_HEAT * (1.0 - y2)) / rcv; if (t2 < T_FLOOR) t2 = T_FLOOR;
    double k2 = y2 >= 1.0 ? 0.0 : (1.0 - y2) * react_k(t2);
    double y3 = clamp01(y + 0.5 * h * k2);
    double t3 = (eb - r * Q_HEAT * (1.0 - y3)) / rcv; if (t3 < T_FLOOR) t3 = T_FLOOR;
    double k3 = y3 >= 1.0 ? 0.0 : (1.0 - y3) * react_k(t3);
    double y4 = clamp01(y + h * k3);
    double t4 = (eb - r * Q_HEAT * (1.0 - y4)) / rcv; if (t4 < T_FLOOR) t4 = T_FLOOR;
    double k4 = y4 >= 1.0 ? 0.0 : (1.0 - y4) * react_k(t4);
    y = clamp01(y + (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4));
    t_loc += h;
  }}
  return y;
}}

static void react_all(double *rho, double *ru, double *rv, double *en, double *ry, double dt_r) {{
  if (PRE_EXP <= 0.0 || dt_r <= 0.0) return;
  for (int k = 0; k < NCELLS; ++k) {{
    double r = rho[k];
    double e_kin = 0.5 * (ru[k] * ru[k] + rv[k] * rv[k]) / r;
    ry[k] = r * react_cell(r, e_kin, en[k], ry[k] / r, dt_r);
  }}
}}

static void pred_state(const double q[5], double du0, double du1, double du2, double du3, double du4, double out[5]) {{
  double gm1 = GAMMA - 1.0;
  double e = q[3] / gm1 + 0.5 * q[0] * (q[1] * q[1] + q[2] * q[2]) + q[0] * Q_HEAT * (1.0 - q[4]);
  double rp = q[0] - du0;
  if (rp <= RHO_FLOOR) {{ memcpy(out, q, 5 * sizeof(double)); return; }}
  double rup = q[0] * q[1] - du1, rvp = q[0] * q[2] - du2, ep = e - du3, ryp = q[0] * q[4] - du4;
  double pp = press_2d(rp, rup, rvp, ep, ryp);
  if (pp <= P_FLOOR) {{ memcpy(out, q, 5 * sizeof(double)); return; }}
  double ir = 1.0 / rp;
  out[0] = rp; out[1] = rup * ir; out[2] = rvp * ir; out[3] = pp; out[4] = clamp01(ryp * ir);
}}

int main(int argc, char **argv) {{
  int dump = (argc > 1 && strcmp(argv[1], "--dump") == 0);
  double rho[NCELLS], ru[NCELLS], rv[NCELLS], en[NCELLS], ry[NCELLS];
  double drho[NCELLS], dru[NCELLS], drv[NCELLS], de[NCELLS], dry[NCELLS];
  static double qwh[SX * SY][5], qeh[SX * SY][5], qsh[SX * SY][5], qnh[SX * SY][5];
  memcpy(rho, RHO_INIT, sizeof(rho));
  memcpy(ru, RU_INIT, sizeof(ru));
  memcpy(rv, RV_INIT, sizeof(rv));
  memcpy(en, E_INIT, sizeof(en));
  memcpy(ry, RY_INIT, sizeof(ry));

  double dtdx = DT / DX, dtdy = DT / DY, hx = 0.5 * dtdx, hy = 0.5 * dtdy;
  double gm1 = GAMMA - 1.0, cp = GAMMA * R_GAS / gm1;
  double inv_dx = 1.0 / DX, inv_dy = 1.0 / DY, inv_2dx = 0.5 * inv_dx, inv_2dy = 0.5 * inv_dy;

  double t0 = wall_time_ms();
  for (int st = 0; st < STEPS; ++st) {{
    react_all(rho, ru, rv, en, ry, 0.5 * DT);
    for (int ej = 0; ej < SY; ++ej) {{
      int j = ej - 1, erow = ej * SX;
      for (int ei = 0; ei < SX; ++ei) {{
        int i = ei - 1, idx = erow + ei;
        double qc[5], ql[5], qr[5], qd[5], qu[5], qw[5], qe[5], qs[5], qn[5];
        prim_at(rho, ru, rv, en, ry, i, j, qc);
        prim_at(rho, ru, rv, en, ry, i - 1, j, ql);
        prim_at(rho, ru, rv, en, ry, i + 1, j, qr);
        prim_at(rho, ru, rv, en, ry, i, j - 1, qd);
        prim_at(rho, ru, rv, en, ry, i, j + 1, qu);
        for (int c = 0; c < 5; ++c) {{
          double sx_v = van_leer(qc[c] - ql[c], qr[c] - qc[c]);
          double sy_v = van_leer(qc[c] - qd[c], qu[c] - qc[c]);
          qw[c] = qc[c] - 0.5 * sx_v; qe[c] = qc[c] + 0.5 * sx_v;
          qs[c] = qc[c] - 0.5 * sy_v; qn[c] = qc[c] + 0.5 * sy_v;
        }}
        qw[4] = clamp01(qw[4]); qe[4] = clamp01(qe[4]);
        qs[4] = clamp01(qs[4]); qn[4] = clamp01(qn[4]);
        if (qw[0] <= RHO_FLOOR || qe[0] <= RHO_FLOOR || qw[3] <= P_FLOOR || qe[3] <= P_FLOOR) {{
          memcpy(qw, qc, sizeof(qc)); memcpy(qe, qc, sizeof(qc));
        }}
        if (qs[0] <= RHO_FLOOR || qn[0] <= RHO_FLOOR || qs[3] <= P_FLOOR || qn[3] <= P_FLOOR) {{
          memcpy(qs, qc, sizeof(qc)); memcpy(qn, qc, sizeof(qc));
        }}
        double ew = qw[3] / gm1 + 0.5 * qw[0] * (qw[1] * qw[1] + qw[2] * qw[2]) + qw[0] * Q_HEAT * (1.0 - qw[4]);
        double ee = qe[3] / gm1 + 0.5 * qe[0] * (qe[1] * qe[1] + qe[2] * qe[2]) + qe[0] * Q_HEAT * (1.0 - qe[4]);
        double es = qs[3] / gm1 + 0.5 * qs[0] * (qs[1] * qs[1] + qs[2] * qs[2]) + qs[0] * Q_HEAT * (1.0 - qs[4]);
        double enn = qn[3] / gm1 + 0.5 * qn[0] * (qn[1] * qn[1] + qn[2] * qn[2]) + qn[0] * Q_HEAT * (1.0 - qn[4]);
        double du0 = hx * (qe[0] * qe[1] - qw[0] * qw[1]) + hy * (qn[0] * qn[2] - qs[0] * qs[2]);
        double du1 = hx * ((qe[0] * qe[1] * qe[1] + qe[3]) - (qw[0] * qw[1] * qw[1] + qw[3]))
                   + hy * (qn[0] * qn[1] * qn[2] - qs[0] * qs[1] * qs[2]);
        double du2 = hx * (qe[0] * qe[1] * qe[2] - qw[0] * qw[1] * qw[2])
                   + hy * ((qn[0] * qn[2] * qn[2] + qn[3]) - (qs[0] * qs[2] * qs[2] + qs[3]));
        double du3 = hx * ((ee + qe[3]) * qe[1] - (ew + qw[3]) * qw[1])
                   + hy * ((enn + qn[3]) * qn[2] - (es + qs[3]) * qs[2]);
        double du4 = hx * (qe[0] * qe[4] * qe[1] - qw[0] * qw[4] * qw[1])
                   + hy * (qn[0] * qn[4] * qn[2] - qs[0] * qs[4] * qs[2]);
        pred_state(qw, du0, du1, du2, du3, du4, qwh[idx]);
        pred_state(qe, du0, du1, du2, du3, du4, qeh[idx]);
        pred_state(qs, du0, du1, du2, du3, du4, qsh[idx]);
        pred_state(qn, du0, du1, du2, du3, du4, qnh[idx]);
      }}
    }}
    memset(drho, 0, sizeof(drho)); memset(dru, 0, sizeof(dru)); memset(drv, 0, sizeof(drv));
    memset(de, 0, sizeof(de)); memset(dry, 0, sizeof(dry));
    for (int j = 0; j < NY; ++j) {{
      int erow = (j + 1) * SX, row = j * NX;
      for (int fi = 0; fi < NX + 1; ++fi) {{
        double f[5];
        hllc_2d(qeh[erow + fi], qwh[erow + fi + 1], 0, f);
        if (VISCOUS) {{
          double pl[5], pr[5], ulu[5], uld[5], uru[5], urd[5];
          prim_at(rho, ru, rv, en, ry, fi - 1, j, pl);
          prim_at(rho, ru, rv, en, ry, fi, j, pr);
          prim_at(rho, ru, rv, en, ry, fi - 1, j + 1, ulu);
          prim_at(rho, ru, rv, en, ry, fi - 1, j - 1, uld);
          prim_at(rho, ru, rv, en, ry, fi, j + 1, uru);
          prim_at(rho, ru, rv, en, ry, fi, j - 1, urd);
          double tl = pl[3] / (pl[0] * R_GAS), tr = pr[3] / (pr[0] * R_GAS);
          double muf = sutherland(0.5 * (tl + tr));
          double dudx = (pr[1] - pl[1]) * inv_dx, dvdx = (pr[2] - pl[2]) * inv_dx;
          double dudy = 0.5 * ((ulu[1] - uld[1]) + (uru[1] - urd[1])) * inv_2dy;
          double dvdy = 0.5 * ((ulu[2] - uld[2]) + (uru[2] - urd[2])) * inv_2dy;
          double txx = muf * (2.0 * dudx - (2.0 / 3.0) * (dudx + dvdy));
          double txy = muf * (dudy + dvdx);
          double qx = -(muf * cp / PRANDTL) * (tr - tl) * inv_dx;
          double jx = -(muf / SCHMIDT) * (pr[4] - pl[4]) * inv_dx;
          f[1] -= txx; f[2] -= txy; f[3] -= (0.5 * (pl[1] + pr[1]) * txx + 0.5 * (pl[2] + pr[2]) * txy - qx); f[4] += jx;
        }}
        if (fi > 0) {{
          int kl = row + fi - 1;
          drho[kl] -= dtdx * f[0]; dru[kl] -= dtdx * f[1]; drv[kl] -= dtdx * f[2]; de[kl] -= dtdx * f[3]; dry[kl] -= dtdx * f[4];
        }}
        if (fi < NX) {{
          int kr = row + fi;
          drho[kr] += dtdx * f[0]; dru[kr] += dtdx * f[1]; drv[kr] += dtdx * f[2]; de[kr] += dtdx * f[3]; dry[kr] += dtdx * f[4];
        }}
      }}
    }}
    for (int fj = 0; fj < NY + 1; ++fj) {{
      for (int i = 0; i < NX; ++i) {{
        double f[5];
        hllc_2d(qnh[fj * SX + i + 1], qsh[(fj + 1) * SX + i + 1], 1, f);
        if (VISCOUS) {{
          double pd[5], pu[5], udr[5], udl[5], uur[5], uul[5];
          prim_at(rho, ru, rv, en, ry, i, fj - 1, pd);
          prim_at(rho, ru, rv, en, ry, i, fj, pu);
          prim_at(rho, ru, rv, en, ry, i + 1, fj - 1, udr);
          prim_at(rho, ru, rv, en, ry, i - 1, fj - 1, udl);
          prim_at(rho, ru, rv, en, ry, i + 1, fj, uur);
          prim_at(rho, ru, rv, en, ry, i - 1, fj, uul);
          double td = pd[3] / (pd[0] * R_GAS), tu = pu[3] / (pu[0] * R_GAS);
          double muf = sutherland(0.5 * (td + tu));
          double dudy = (pu[1] - pd[1]) * inv_dy, dvdy = (pu[2] - pd[2]) * inv_dy;
          double dudx = 0.5 * ((udr[1] - udl[1]) + (uur[1] - uul[1])) * inv_2dx;
          double dvdx = 0.5 * ((udr[2] - udl[2]) + (uur[2] - uul[2])) * inv_2dx;
          double tyy = muf * (2.0 * dvdy - (2.0 / 3.0) * (dudx + dvdy));
          double txy = muf * (dudy + dvdx);
          double qy = -(muf * cp / PRANDTL) * (tu - td) * inv_dy;
          double jy = -(muf / SCHMIDT) * (pu[4] - pd[4]) * inv_dy;
          f[1] -= txy; f[2] -= tyy; f[3] -= (0.5 * (pd[1] + pu[1]) * txy + 0.5 * (pd[2] + pu[2]) * tyy - qy); f[4] += jy;
        }}
        if (fj > 0) {{
          int kd = (fj - 1) * NX + i;
          drho[kd] -= dtdy * f[0]; dru[kd] -= dtdy * f[1]; drv[kd] -= dtdy * f[2]; de[kd] -= dtdy * f[3]; dry[kd] -= dtdy * f[4];
        }}
        if (fj < NY) {{
          int ku = fj * NX + i;
          drho[ku] += dtdy * f[0]; dru[ku] += dtdy * f[1]; drv[ku] += dtdy * f[2]; de[ku] += dtdy * f[3]; dry[ku] += dtdy * f[4];
        }}
      }}
    }}
    for (int k = 0; k < NCELLS; ++k) {{
      double rn = rho[k] + drho[k]; if (rn < RHO_FLOOR) rn = RHO_FLOOR;
      double run = ru[k] + dru[k], rvn = rv[k] + drv[k], enn = en[k] + de[k], ryn = ry[k] + dry[k];
      if (ryn < 0.0) ryn = 0.0;
      if (ryn > rn) ryn = rn;
      if (press_2d(rn, run, rvn, enn, ryn) < P_FLOOR) {{
        double ir = 1.0 / rn;
        enn = P_FLOOR / gm1 + 0.5 * (run * run + rvn * rvn) * ir + rn * Q_HEAT * (1.0 - ryn * ir);
      }}
      rho[k] = rn; ru[k] = run; rv[k] = rvn; en[k] = enn; ry[k] = ryn;
    }}
    react_all(rho, ru, rv, en, ry, 0.5 * DT);
  }}
  double elapsed_ms = wall_time_ms() - t0;
  printf("ELAPSED_MS=%.6f\\n", elapsed_ms);
  if (dump) {{
    printf("RHO"); for (int k = 0; k < NCELLS; ++k) printf(" %.17g", rho[k]); printf("\\n");
    printf("RU"); for (int k = 0; k < NCELLS; ++k) printf(" %.17g", ru[k]); printf("\\n");
    printf("RV"); for (int k = 0; k < NCELLS; ++k) printf(" %.17g", rv[k]); printf("\\n");
    printf("E"); for (int k = 0; k < NCELLS; ++k) printf(" %.17g", en[k]); printf("\\n");
    printf("RY"); for (int k = 0; k < NCELLS; ++k) printf(" %.17g", ry[k]); printf("\\n");
  }}
  return 0;
}}
"""
    return EmittedC99(
        name=name,
        solver_kind="compressible_reacting_2d",
        source_code=code,
        nx=nx,
        ny=ny,
        steps=int(steps),
    )
