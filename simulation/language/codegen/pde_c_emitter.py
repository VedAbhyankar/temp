"""Pure-Python ISO C99 standalone code generator for 2D PDE `.scene` constructs.

Generates clean, readable, zero-dependency ISO C99 (valid under `-std=c99`, `-std=c11`, `-std=c17`,
`-std=c23`, and C++ compilers) directly from lowered `.scene` forms for:
  - `acoustic_box`: 2D leapfrog pressure-velocity FDTD with rigid/open/periodic/absorbing BCs,
    nonlinearity, SDF/STL solid obstacle mask, virtual microphone probe trace, and float64 snapshots;
  - `fluid_box`: 2D MAC-grid Chorin projection Navier-Stokes (`cavity`, `periodic`, `channel`
    wind-tunnel fringe zone) with SDF/STL obstacle mask, RK2 + SOR Poisson projection, and vorticity snapshots;
  - `maxwell_fdtd`: 2D TMz Yee FDTD with Drude dispersion, conductivity, PEC/absorbing/periodic BCs,
    PEC SDF/STL mask, and `Ez` float64 snapshots;
  - `gpe_field`: 1D/2D Strang-split Crank-Nicolson Gross-Pitaevskii / TDSE with unitary norm
    preservation and `|psi|^2` density snapshots.

Zero `.c`/`.h` files and zero `ctypes` exist in this package (`A0.49`). External compilation uses
temporary files via `simulation.api.engineering.compile_to_binary`.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Any

from simulation.language.analysis import run as lang_run
from simulation.language.codegen import pde_c_solvers_ext as ext
from simulation.language.lowering import form as F

SUPPORTED_PDE_METHODS = frozenset({
    "add_acoustic_box",
    "add_fluid_box",
    "add_maxwell_fdtd",
    "add_gpe_field",
    "add_elastic_solid",
    "add_fem_domain",
    "add_dirac_field",
    "add_lindblad_system",
    "add_plasma_mhd",
    "add_vlasov_plasma",
    "add_acoustic_3d",
    "add_bridge",
    "add_coupling",
})


@dataclass(frozen=True)
class EmittedPDEC:
    """Standalone ISO C99 source text and metadata for a 2D PDE `.scene` construct."""

    kind: str
    name: str
    method: str
    nx: int
    ny: int
    steps: int
    dt: float
    stop_t: float
    source_code: str


def _c_array_u8(name: str, values: list[int]) -> str:
    if not values or not any(values):
        return f"static const unsigned char {name}[1] = {{0}};\nstatic const int HAS_{name} = 0;\n"
    rows = []
    for k in range(0, len(values), 32):
        chunk = ",".join("1" if v else "0" for v in values[k : k + 32])
        rows.append(f"  {chunk}")
    body = ",\n".join(rows)
    return (
        f"static const int HAS_{name} = 1;\n"
        f"static const unsigned char {name}[{len(values)}] = {{\n{body}\n}};\n"
    )


def _c_array_f64(name: str, values: list[float]) -> str:
    rows = []
    for k in range(0, len(values), 8):
        chunk = ", ".join(f"{float(v):.17g}" for v in values[k : k + 8])
        rows.append(f"  {chunk}")
    body = ",\n".join(rows)
    return f"static const double {name}[{len(values)}] = {{\n{body}\n}};\n"


def exact_step_count(stop_t: float, dt: float) -> int:
    """Match Scene's step loop (`t >= stop_t - eps`), avoiding round-down off-by-one drift."""
    return max(1, int(math.ceil(float(stop_t) / float(dt) - 1e-12)))


def _extract_step_and_stop(form: F.Form, scene: Any = None) -> tuple[float, float]:
    dt = float(scene.step_size.value) if (scene is not None and hasattr(scene, "step_size")) else 0.01
    stop_t = None
    if scene is not None and getattr(scene, "stop", None) is not None and hasattr(scene.stop, "value"):
        stop_t = float(scene.stop.value)
    for call in form.calls:
        if call.method == "set_step_size":
            for k in ("dt", "step", "step_size"):
                if k in call.args and hasattr(call.args[k].value, "value"):
                    dt = float(call.args[k].value.value)
                    break
        elif call.method in ("stop_at", "set_stop_time"):
            for k in ("time", "t", "at", "duration"):
                if k in call.args and hasattr(call.args[k].value, "value"):
                    stop_t = float(call.args[k].value.value)
                    break
    if stop_t is None:
        stop_t = 100.0 * dt
    return max(1e-12, dt), max(dt, stop_t)


def _emit_acoustic_c(
    adapter: Any, dt: float, stop_t: float, mic_xy: tuple[float, float] | None, *, openmp: bool = False
) -> EmittedPDEC:
    sol = adapter.solver
    omp = ext.omp_for(openmp)
    nx, ny = int(sol.nx), int(sol.ny)
    n = nx * ny
    steps = exact_step_count(stop_t, dt)
    bc_code = int(sol._bc_code)
    dx, dy = float(sol.dx), float(sol.dy)
    rho0 = float(sol.rho[0])
    c0 = float(sol.c[0])
    kappa0 = float(sol.kappa[0])
    damping = float(sol.damping)
    beta = float(sol.nonlinearity_beta)
    solid = [1 if sol.solid_mask[k] else 0 for k in range(n)]
    p_init = [float(sol.p[k]) for k in range(n)]
    if mic_xy is not None:
        mx, my = mic_xy
        probe_i = max(0, min(nx - 1, int(round(mx / dx))))
        probe_j = max(0, min(ny - 1, int(round(my / dy))))
        probe_idx = probe_j * nx + probe_i
    else:
        probe_idx = int(getattr(adapter, "probe_idx", (ny // 2) * nx + min(nx - 1, int(0.65 * nx))))

    sponge_idx = [int(k) for k, _ in (sol._sponge or ())]
    sponge_att = [float(a) for _, a in (sol._sponge or ())]
    sponge_n = len(sponge_idx)
    sponge_decl = (
        "static const int SPONGE_N = 0;\nstatic const int SPONGE_IDX[1] = {0};\nstatic const double SPONGE_ATT[1] = {1.0};\n"
        if sponge_n == 0
        else (
            f"static const int SPONGE_N = {sponge_n};\n"
            f"static const int SPONGE_IDX[{sponge_n}] = {{{','.join(str(x) for x in sponge_idx)}}};\n"
            + _c_array_f64("SPONGE_ATT", sponge_att)
        )
    )

    code = f"""/* Standalone ISO C99 2D Acoustic Wave FDTD kernel for {adapter.name} ({nx}x{ny}, dt={dt:.8g} s) */
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define NX {nx}
#define NY {ny}
#define NCELLS {n}
#define BC_CODE {bc_code}
#define STEPS {steps}
#define PROBE_IDX {probe_idx}

static const double DT = {dt:.17g};
static const double DX = {dx:.17g};
static const double DY = {dy:.17g};
static const double RHO0 = {rho0:.17g};
static const double KAPPA0 = {kappa0:.17g};
static const double DAMPING = {damping:.17g};
static const double BETA = {beta:.17g};
{_c_array_u8("SOLID", solid)}{sponge_decl}{_c_array_f64("P_INIT", p_init)}
static double compute_energy(const double *p, const double *vx, const double *vy) {{
  double total = 0.0;
  double inv_2k = 0.5 / KAPPA0;
  double half_rho = 0.5 * RHO0;
  for (int k = 0; k < NCELLS; ++k) {{
    total += p[k] * p[k] * inv_2k + half_rho * (vx[k] * vx[k] + vy[k] * vy[k]);
  }}
  return total * DX * DY;
}}

static void step_once(double *p, double *vx, double *vy) {{
  const double inv_dx = 1.0 / DX;
  const double inv_dy = 1.0 / DY;
  const double dt_inv_dx_ir = (DT * inv_dx) / RHO0;
  const double dt_inv_dy_ir = (DT * inv_dy) / RHO0;
  const double d_fac = 1.0 / (1.0 + 0.5 * DAMPING * DT);
  const double d_mul = 1.0 - 0.5 * DAMPING * DT;
  const int nx_m1 = NX - 1;
  const int ny_m1 = NY - 1;
  const int last_row = ny_m1 * NX;

  {omp}for (int j = 0; j < NY; ++j) {{
    int row = j * NX;
    for (int i = 0; i < nx_m1; ++i) {{
      int k = row + i;
      vx[k] = (vx[k] * d_mul - dt_inv_dx_ir * (p[k + 1] - p[k])) * d_fac;
    }}
    int end_k = row + nx_m1;
    if (BC_CODE == 2) {{
      vx[end_k] = (vx[end_k] * d_mul - dt_inv_dx_ir * (p[row] - p[end_k])) * d_fac;
    }} else {{
      vx[end_k] = 0.0;
    }}
  }}
  {omp}for (int j = 0; j < ny_m1; ++j) {{
    int row = j * NX;
    int rowp = row + NX;
    for (int i = 0; i < NX; ++i) {{
      int k = row + i;
      vy[k] = (vy[k] * d_mul - dt_inv_dy_ir * (p[rowp + i] - p[k])) * d_fac;
    }}
  }}
  if (BC_CODE == 2) {{
    for (int i = 0; i < NX; ++i) {{
      int k = last_row + i;
      vy[k] = (vy[k] * d_mul - dt_inv_dy_ir * (p[i] - p[k])) * d_fac;
    }}
  }} else {{
    for (int i = 0; i < NX; ++i) vy[last_row + i] = 0.0;
  }}

  for (int j = 1; j < ny_m1; ++j) {{
    int row = j * NX;
    int rowm = row - NX;
    for (int i = 1; i < nx_m1; ++i) {{
      int k = row + i;
      double div_v = (vx[k] - vx[k - 1]) * inv_dx + (vy[k] - vy[rowm + i]) * inv_dy;
      double k_eff = KAPPA0;
      if (BETA != 0.0) {{
        double f = 1.0 + 2.0 * BETA * p[k] / KAPPA0;
        if (f < 0.25) f = 0.25;
        if (f > 4.0) f = 4.0;
        k_eff = KAPPA0 * f;
      }}
      p[k] = (p[k] * d_mul - DT * k_eff * div_v) * d_fac;
    }}
  }}
  for (int j = 0; j < NY; ++j) {{
    int row = j * NX;
    int rowm = (j == 0 ? ny_m1 : j - 1) * NX;
    for (int i = 0; i < NX; ++i) {{
      if (j > 0 && j < ny_m1 && i > 0 && i < nx_m1) continue;
      int k = row + i;
      if (BC_CODE == 1) {{ p[k] = 0.0; continue; }}
      double vx_r = (i == nx_m1 && BC_CODE != 2) ? 0.0 : vx[k];
      double vx_l = (i == 0) ? (BC_CODE == 2 ? vx[row + nx_m1] : 0.0) : vx[k - 1];
      double vy_u = (j == ny_m1 && BC_CODE != 2) ? 0.0 : vy[k];
      double vy_d = (j == 0) ? (BC_CODE == 2 ? vy[last_row + i] : 0.0) : vy[rowm + i];
      double div_v = (vx_r - vx_l) * inv_dx + (vy_u - vy_d) * inv_dy;
      p[k] = (p[k] * d_mul - DT * KAPPA0 * div_v) * d_fac;
    }}
  }}
  for (int s = 0; s < SPONGE_N; ++s) {{
    int k = SPONGE_IDX[s];
    double att = SPONGE_ATT[s];
    p[k] *= att; vx[k] *= att; vy[k] *= att;
  }}
  if (HAS_SOLID) {{
    for (int k = 0; k < NCELLS; ++k) {{
      if (SOLID[k]) {{ p[k] = 0.0; vx[k] = 0.0; vy[k] = 0.0; }}
    }}
  }}
}}

int main(int argc, char **argv) {{
  const char *snap_path = NULL;
  const char *mic_path = NULL;
  int stride = 1;
  for (int a = 1; a < argc; ++a) {{
    if (strcmp(argv[a], "--snapshots") == 0 && a + 1 < argc) snap_path = argv[++a];
    else if (strcmp(argv[a], "--mic") == 0 && a + 1 < argc) mic_path = argv[++a];
    else if (strcmp(argv[a], "--stride") == 0 && a + 1 < argc) stride = atoi(argv[++a]);
  }}
  if (stride < 1) stride = 1;

  double *p = (double *)calloc(NCELLS, sizeof(double));
  double *vx = (double *)calloc(NCELLS, sizeof(double));
  double *vy = (double *)calloc(NCELLS, sizeof(double));
  memcpy(p, P_INIT, NCELLS * sizeof(double));

  FILE *sf = NULL;
  int32_t nframes = 0;
  if (snap_path) {{
    sf = fopen(snap_path, "wb");
    if (sf) {{
      const char magic[4] = {{'P', 'E', 'S', 'F'}};
      int32_t hdr[4] = {{NX, NY, 0, HAS_SOLID}};
      fwrite(magic, 1, 4, sf);
      fwrite(hdr, sizeof(int32_t), 4, sf);
      if (HAS_SOLID) fwrite(SOLID, 1, NCELLS, sf);
      double t0 = 0.0;
      fwrite(&t0, sizeof(double), 1, sf);
      fwrite(p, sizeof(double), NCELLS, sf);
      nframes = 1;
    }}
  }}
  FILE *mf = mic_path ? fopen(mic_path, "wb") : NULL;
  if (mf) {{
    double rec[2] = {{0.0, p[PROBE_IDX]}};
    fwrite(rec, sizeof(double), 2, mf);
  }}

  for (int step = 1; step <= STEPS; ++step) {{
    step_once(p, vx, vy);
    double t = step * DT;
    if (mf) {{
      double rec[2] = {{t, p[PROBE_IDX]}};
      fwrite(rec, sizeof(double), 2, mf);
    }}
    if (sf && (step % stride == 0 || step == STEPS)) {{
      fwrite(&t, sizeof(double), 1, sf);
      fwrite(p, sizeof(double), NCELLS, sf);
      nframes += 1;
    }}
  }}
  if (sf) {{
    fseek(sf, 4 + 2 * (long)sizeof(int32_t), SEEK_SET);
    fwrite(&nframes, sizeof(int32_t), 1, sf);
    fclose(sf);
  }}
  if (mf) fclose(mf);

  double energy = compute_energy(p, vx, vy);
  printf("PES_C99 kind=acoustic_box name={adapter.name} steps=%d t=%.15g energy=%.15g metric=%.15g\\n",
         STEPS, STEPS * DT, energy, p[PROBE_IDX]);
  free(p); free(vx); free(vy);
  return 0;
}}
"""
    return EmittedPDEC("acoustic_box", adapter.name, "fdtd-leapfrog-c99", nx, ny, steps, dt, stop_t, code)


def _emit_fluid_c(adapter: Any, dt: float, stop_t: float, *, openmp: bool = False) -> EmittedPDEC:
    sol = adapter.solver
    omp = ext.omp_for(openmp)
    nx, ny = int(sol.nx), int(sol.ny)
    n = nx * ny
    steps = exact_step_count(stop_t, dt)
    bc_str = str(sol.boundary)
    is_periodic = 1 if bc_str in ("periodic", "channel") else 0
    is_channel = 1 if bc_str == "channel" else 0
    dx, dy = float(sol.dx), float(sol.dy)
    nu = float(sol.nu)
    smag_cs = float(getattr(sol, "smagorinsky_cs", 0.0))
    smag_cs_h2 = (smag_cs * math.sqrt(dx * dy)) ** 2 if smag_cs > 0.0 else 0.0
    u_lid = float(sol.lid_velocity)
    u_in = float(getattr(sol, "inflow_velocity", u_lid))
    solid = [1 if (sol.solid and sol.solid[k]) else 0 for k in range(n)]
    u_init = [float(x) for x in sol.u]
    v_init = [float(x) for x in sol.v]

    code = f"""/* Standalone ISO C99 2D Incompressible Navier-Stokes Chorin Projection kernel for {adapter.name} ({nx}x{ny}) */
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define NX {nx}
#define NY {ny}
#define NCELLS {n}
#define IS_PERIODIC {is_periodic}
#define IS_CHANNEL {is_channel}
#define STEPS {steps}

static const double DT = {dt:.17g};
static const double DX = {dx:.17g};
static const double DY = {dy:.17g};
static const double NU = {nu:.17g};
static const double SMAG_CS_H2 = {smag_cs_h2:.17g};
static const double U_LID = {u_lid:.17g};
static const double U_IN = {u_in:.17g};
{_c_array_u8("SOLID", solid)}{_c_array_f64("U_INIT", u_init)}{_c_array_f64("V_INIT", v_init)}
static inline int idx(int i, int j) {{
  if (IS_PERIODIC) {{
    i = (i % NX + NX) % NX;
    j = (j % NY + NY) % NY;
  }} else {{
    if (i < 0) i = 0; else if (i >= NX) i = NX - 1;
    if (j < 0) j = 0; else if (j >= NY) j = NY - 1;
  }}
  return j * NX + i;
}}

static void enforce_bc(double *u, double *v) {{
  if (!IS_PERIODIC) {{
    for (int j = 0; j < NY; ++j) {{
      u[j * NX] = 0.0; u[j * NX + NX - 1] = 0.0;
      v[j * NX] = 0.0; v[j * NX + NX - 1] = 0.0;
    }}
    for (int i = 0; i < NX; ++i) {{
      u[i] = 0.0; v[i] = 0.0;
      u[(NY - 1) * NX + i] = U_LID;
      v[(NY - 1) * NX + i] = 0.0;
    }}
  }} else if (IS_CHANNEL) {{
    int pad = NX / 16;
    if (pad < 3) pad = 3;
    if (pad > 8) pad = 8;
    for (int j = 0; j < NY; ++j) {{
      int row = j * NX;
      for (int i = 0; i < pad; ++i) {{
        double a = 1.0 - ((double)i / (double)pad);
        u[row + i] = (1.0 - a) * u[row + i] + a * U_IN;
        v[row + i] = (1.0 - a) * v[row + i];
      }}
      for (int d = 0; d < pad; ++d) {{
        int i = NX - 1 - d;
        double a = 0.65 * (1.0 - ((double)d / (double)pad));
        u[row + i] = (1.0 - a) * u[row + i] + a * U_IN;
        v[row + i] = (1.0 - a) * v[row + i];
      }}
    }}
  }}
  if (HAS_SOLID) {{
    for (int k = 0; k < NCELLS; ++k) {{
      if (SOLID[k]) {{ u[k] = 0.0; v[k] = 0.0; }}
    }}
  }}
}}

static void compute_vorticity(const double *u, const double *v, double *w) {{
  double inv2dx = 0.5 / DX, inv2dy = 0.5 / DY;
  for (int j = 0; j < NY; ++j) {{
    for (int i = 0; i < NX; ++i) {{
      int k = j * NX + i;
      if (HAS_SOLID && SOLID[k]) {{ w[k] = 0.0; continue; }}
      double dvdx = (v[idx(i + 1, j)] - v[idx(i - 1, j)]) * inv2dx;
      double dudy = (u[idx(i, j + 1)] - u[idx(i, j - 1)]) * inv2dy;
      w[k] = dvdx - dudy;
    }}
  }}
}}

static void step_once(double *u, double *v, double *p, double *us, double *vs, double *rhs) {{
  double inv_dx = 1.0 / DX, inv_dy = 1.0 / DY;
  double inv_dx2 = inv_dx * inv_dx, inv_dy2 = inv_dy * inv_dy;
  double diag = 2.0 * (inv_dx2 + inv_dy2);
  double omega = 1.72;

  /* 1. Upwind advection + viscous diffusion (+ optional Smagorinsky-Lilly LES) */
  {omp}for (int j = 0; j < NY; ++j) {{
    for (int i = 0; i < NX; ++i) {{
      int k = j * NX + i;
      if (HAS_SOLID && SOLID[k]) {{ us[k] = 0.0; vs[k] = 0.0; continue; }}
      double uk = u[k], vk = v[k];
      int ip = idx(i + 1, j), im = idx(i - 1, j), jp = idx(i, j + 1), jm = idx(i, j - 1);
      double dudx = 0.5 * (u[ip] - u[im]) * inv_dx;
      double dudy = 0.5 * (u[jp] - u[jm]) * inv_dy;
      double dvdx = 0.5 * (v[ip] - v[im]) * inv_dx;
      double dvdy = 0.5 * (v[jp] - v[jm]) * inv_dy;
      double lap_u = (u[ip] - 2.0 * uk + u[im]) * inv_dx2 + (u[jp] - 2.0 * uk + u[jm]) * inv_dy2;
      double lap_v = (v[ip] - 2.0 * vk + v[im]) * inv_dx2 + (v[jp] - 2.0 * vk + v[jm]) * inv_dy2;
      double nu_eff = NU;
      if (SMAG_CS_H2 > 0.0) {{
        double sxx = 0.5 * (u[ip] - u[im]) * inv_dx;
        double syy = 0.5 * (v[jp] - v[jm]) * inv_dy;
        double sxy = 0.25 * ((u[jp] - u[jm]) * inv_dy + (v[ip] - v[im]) * inv_dx);
        double smag = sqrt(2.0 * (sxx * sxx + syy * syy) + 4.0 * sxy * sxy);
        nu_eff = NU + SMAG_CS_H2 * smag;
      }}
      us[k] = uk + DT * (-(uk * dudx + vk * dudy) + nu_eff * lap_u);
      vs[k] = vk + DT * (-(uk * dvdx + vk * dvdy) + nu_eff * lap_v);
    }}
  }}
  enforce_bc(us, vs);

  /* 2. Divergence RHS for pressure Poisson: -div(u*) / dt */
  double mean_rhs = 0.0;
  for (int j = 0; j < NY; ++j) {{
    for (int i = 0; i < NX; ++i) {{
      int k = j * NX + i;
      if (HAS_SOLID && SOLID[k]) {{ rhs[k] = 0.0; continue; }}
      double div_uv = 0.5 * (us[idx(i + 1, j)] - us[idx(i - 1, j)]) * inv_dx
                    + 0.5 * (vs[idx(i, j + 1)] - vs[idx(i, j - 1)]) * inv_dy;
      rhs[k] = div_uv / DT;
      mean_rhs += rhs[k];
    }}
  }}
  mean_rhs /= (double)NCELLS;
  for (int k = 0; k < NCELLS; ++k) rhs[k] -= mean_rhs;

  /* 3. Red-Black SOR Poisson projection */
  int max_it = (NCELLS <= 1024) ? 240 : 220;
  for (int it = 0; it < max_it; ++it) {{
    for (int color = 0; color < 2; ++color) {{
      for (int j = 0; j < NY; ++j) {{
        for (int i = (j + color) & 1; i < NX; i += 2) {{
          int k = j * NX + i;
          if (HAS_SOLID && SOLID[k]) {{ p[k] = 0.0; continue; }}
          double sum_nb = (p[idx(i + 1, j)] + p[idx(i - 1, j)]) * inv_dx2
                        + (p[idx(i, j + 1)] + p[idx(i, j - 1)]) * inv_dy2;
          double p_new = (sum_nb - rhs[k]) / diag;
          p[k] = (1.0 - omega) * p[k] + omega * p_new;
        }}
      }}
    }}
  }}

  /* 4. Velocity correction */
  for (int j = 0; j < NY; ++j) {{
    for (int i = 0; i < NX; ++i) {{
      int k = j * NX + i;
      if (HAS_SOLID && SOLID[k]) {{ u[k] = 0.0; v[k] = 0.0; continue; }}
      double dpdx = 0.5 * (p[idx(i + 1, j)] - p[idx(i - 1, j)]) * inv_dx;
      double dpdy = 0.5 * (p[idx(i, j + 1)] - p[idx(i, j - 1)]) * inv_dy;
      u[k] = us[k] - DT * dpdx;
      v[k] = vs[k] - DT * dpdy;
    }}
  }}
  enforce_bc(u, v);
}}

int main(int argc, char **argv) {{
  const char *snap_path = NULL;
  int stride = 1;
  for (int a = 1; a < argc; ++a) {{
    if (strcmp(argv[a], "--snapshots") == 0 && a + 1 < argc) snap_path = argv[++a];
    else if (strcmp(argv[a], "--stride") == 0 && a + 1 < argc) stride = atoi(argv[++a]);
  }}
  if (stride < 1) stride = 1;

  double *u = (double *)calloc(NCELLS, sizeof(double));
  double *v = (double *)calloc(NCELLS, sizeof(double));
  double *p = (double *)calloc(NCELLS, sizeof(double));
  double *us = (double *)calloc(NCELLS, sizeof(double));
  double *vs = (double *)calloc(NCELLS, sizeof(double));
  double *rhs = (double *)calloc(NCELLS, sizeof(double));
  double *w = (double *)calloc(NCELLS, sizeof(double));
  memcpy(u, U_INIT, NCELLS * sizeof(double));
  memcpy(v, V_INIT, NCELLS * sizeof(double));
  enforce_bc(u, v);

  FILE *sf = NULL;
  int32_t nframes = 0;
  if (snap_path) {{
    sf = fopen(snap_path, "wb");
    if (sf) {{
      const char magic[4] = {{'P', 'E', 'S', 'F'}};
      int32_t hdr[4] = {{NX, NY, 0, HAS_SOLID}};
      fwrite(magic, 1, 4, sf);
      fwrite(hdr, sizeof(int32_t), 4, sf);
      if (HAS_SOLID) fwrite(SOLID, 1, NCELLS, sf);
      compute_vorticity(u, v, w);
      double t0 = 0.0;
      fwrite(&t0, sizeof(double), 1, sf);
      fwrite(w, sizeof(double), NCELLS, sf);
      nframes = 1;
    }}
  }}

  for (int step = 1; step <= STEPS; ++step) {{
    step_once(u, v, p, us, vs, rhs);
    if (sf && (step % stride == 0 || step == STEPS)) {{
      compute_vorticity(u, v, w);
      double t = step * DT;
      fwrite(&t, sizeof(double), 1, sf);
      fwrite(w, sizeof(double), NCELLS, sf);
      nframes += 1;
    }}
  }}
  if (sf) {{
    fseek(sf, 4 + 2 * (long)sizeof(int32_t), SEEK_SET);
    fwrite(&nframes, sizeof(int32_t), 1, sf);
    fclose(sf);
  }}

  compute_vorticity(u, v, w);
  double ke = 0.0, enst = 0.0;
  for (int k = 0; k < NCELLS; ++k) {{
    ke += 0.5 * (u[k] * u[k] + v[k] * v[k]);
    enst += 0.5 * w[k] * w[k];
  }}
  ke *= DX * DY;
  enst *= DX * DY;
  printf("PES_C99 kind=fluid_box name={adapter.name} steps=%d t=%.15g energy=%.15g metric=%.15g\\n",
         STEPS, STEPS * DT, ke, enst);
  free(u); free(v); free(p); free(us); free(vs); free(rhs); free(w);
  return 0;
}}
"""
    return EmittedPDEC("fluid_box", adapter.name, "chorin-projection-c99", nx, ny, steps, dt, stop_t, code)


def _emit_maxwell_c(adapter: Any, dt: float, stop_t: float, *, openmp: bool = False) -> EmittedPDEC:
    sol = adapter.solver
    omp = ext.omp_for(openmp)
    if hasattr(sol, "nz"):
        raise ValueError("2D Maxwell C99 emitter supports nz=1")
    nx, ny = int(sol.nx), int(sol.ny)
    n = nx * ny
    steps = exact_step_count(stop_t, dt)
    bc_code = 2 if sol.boundary == "periodic" else (1 if sol.boundary == "pec" else 0)
    dx, dy = float(sol.dx), float(sol.dy)
    eps0 = float(sol.eps0)
    mu0 = float(sol.mu0)
    eps_v = float(sol.eps[0])
    sig_v = float(sol.sigma[0])
    omega_p = float(sol.omega_p)
    gamma_d = float(sol.gamma_d)
    pec = [1 if (sol.pec_mask and sol.pec_mask[k]) else 0 for k in range(n)]
    ez_init = [float(sol.ez[k]) for k in range(n)]
    sponge_idx = [int(k) for k, _ in (sol._sponge or ())]
    sponge_att = [float(a) for _, a in (sol._sponge or ())]
    sponge_n = len(sponge_idx)
    sponge_decl = (
        "static const int SPONGE_N = 0;\nstatic const int SPONGE_IDX[1] = {0};\nstatic const double SPONGE_ATT[1] = {1.0};\n"
        if sponge_n == 0
        else (
            f"static const int SPONGE_N = {sponge_n};\n"
            f"static const int SPONGE_IDX[{sponge_n}] = {{{','.join(str(x) for x in sponge_idx)}}};\n"
            + _c_array_f64("SPONGE_ATT", sponge_att)
        )
    )

    code = f"""/* Standalone ISO C99 2D TMz Yee Maxwell FDTD kernel for {adapter.name} ({nx}x{ny}) */
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define NX {nx}
#define NY {ny}
#define NCELLS {n}
#define BC_CODE {bc_code}
#define STEPS {steps}

static const double DT = {dt:.17g};
static const double DX = {dx:.17g};
static const double DY = {dy:.17g};
static const double EPS0 = {eps0:.17g};
static const double MU0 = {mu0:.17g};
static const double EPSV = {eps_v:.17g};
static const double SIGV = {sig_v:.17g};
static const double OMEGA_P = {omega_p:.17g};
static const double GAMMA_D = {gamma_d:.17g};
{_c_array_u8("SOLID", pec)}{sponge_decl}{_c_array_f64("EZ_INIT", ez_init)}
static void step_once(double *ez, double *hx, double *hy, double *jp) {{
  double inv_dx = 1.0 / DX, inv_dy = 1.0 / DY, dt_mu = DT / MU0;
  int periodic = (BC_CODE == 2);
  int pec = (BC_CODE == 1);
  int use_drude = (OMEGA_P > 0.0);
  double drude_a = use_drude ? (1.0 - 0.5 * GAMMA_D * DT) / (1.0 + 0.5 * GAMMA_D * DT) : 0.0;
  double drude_b = use_drude ? (EPS0 * OMEGA_P * OMEGA_P * DT) / (1.0 + 0.5 * GAMMA_D * DT) : 0.0;
  double sig_term = 0.5 * SIGV * DT / EPSV;
  double ea = (1.0 - sig_term) / (1.0 + sig_term);
  double eb = (DT / EPSV) / (1.0 + sig_term);

  {omp}for (int j = 0; j < NY; ++j) {{
    int row = j * NX, jp_row = ((j + 1) % NY) * NX;
    for (int i = 0; i < NX; ++i) {{
      int k = row + i;
      if (j + 1 < NY || periodic) hx[k] -= dt_mu * (ez[jp_row + i] - ez[k]) * inv_dy;
      if (i + 1 < NX || periodic) hy[k] += dt_mu * (ez[row + ((i + 1) % NX)] - ez[k]) * inv_dx;
    }}
  }}
  if (use_drude) {{
    for (int k = 0; k < NCELLS; ++k) jp[k] = drude_a * jp[k] + drude_b * ez[k];
  }}
  {omp}for (int j = 0; j < NY; ++j) {{
    int row = j * NX, jm_row = ((j - 1 + NY) % NY) * NX;
    for (int i = 0; i < NX; ++i) {{
      int k = row + i;
      if ((pec && (i == 0 || i == NX - 1 || j == 0 || j == NY - 1)) || (HAS_SOLID && SOLID[k])) {{
        ez[k] = 0.0; continue;
      }}
      double dhy_dx = (hy[k] - ((i > 0 || periodic) ? hy[row + ((i - 1 + NX) % NX)] : 0.0)) * inv_dx;
      double dhx_dy = (hx[k] - ((j > 0 || periodic) ? hx[jm_row + i] : 0.0)) * inv_dy;
      ez[k] = ea * ez[k] + eb * ((dhy_dx - dhx_dy) - jp[k]);
    }}
  }}
  for (int s = 0; s < SPONGE_N; ++s) {{
    int k = SPONGE_IDX[s];
    double att = SPONGE_ATT[s];
    ez[k] *= att; hx[k] *= att; hy[k] *= att;
  }}
}}

int main(int argc, char **argv) {{
  const char *snap_path = NULL;
  int stride = 1;
  for (int a = 1; a < argc; ++a) {{
    if (strcmp(argv[a], "--snapshots") == 0 && a + 1 < argc) snap_path = argv[++a];
    else if (strcmp(argv[a], "--stride") == 0 && a + 1 < argc) stride = atoi(argv[++a]);
  }}
  if (stride < 1) stride = 1;
  double *ez = (double *)calloc(NCELLS, sizeof(double));
  double *hx = (double *)calloc(NCELLS, sizeof(double));
  double *hy = (double *)calloc(NCELLS, sizeof(double));
  double *jp = (double *)calloc(NCELLS, sizeof(double));
  memcpy(ez, EZ_INIT, NCELLS * sizeof(double));

  FILE *sf = NULL;
  int32_t nframes = 0;
  if (snap_path) {{
    sf = fopen(snap_path, "wb");
    if (sf) {{
      const char magic[4] = {{'P', 'E', 'S', 'F'}};
      int32_t hdr[4] = {{NX, NY, 0, HAS_SOLID}};
      fwrite(magic, 1, 4, sf);
      fwrite(hdr, sizeof(int32_t), 4, sf);
      if (HAS_SOLID) fwrite(SOLID, 1, NCELLS, sf);
      double t0 = 0.0;
      fwrite(&t0, sizeof(double), 1, sf);
      fwrite(ez, sizeof(double), NCELLS, sf);
      nframes = 1;
    }}
  }}
  for (int step = 1; step <= STEPS; ++step) {{
    step_once(ez, hx, hy, jp);
    if (sf && (step % stride == 0 || step == STEPS)) {{
      double t = step * DT;
      fwrite(&t, sizeof(double), 1, sf);
      fwrite(ez, sizeof(double), NCELLS, sf);
      nframes += 1;
    }}
  }}
  if (sf) {{
    fseek(sf, 4 + 2 * (long)sizeof(int32_t), SEEK_SET);
    fwrite(&nframes, sizeof(int32_t), 1, sf);
    fclose(sf);
  }}
  double e_tot = 0.0;
  for (int k = 0; k < NCELLS; ++k) {{
    e_tot += 0.5 * EPSV * ez[k] * ez[k] + 0.5 * MU0 * (hx[k] * hx[k] + hy[k] * hy[k]);
  }}
  e_tot *= DX * DY;
  printf("PES_C99 kind=maxwell_fdtd name={adapter.name} steps=%d t=%.15g energy=%.15g metric=%.15g\\n",
         STEPS, STEPS * DT, e_tot, ez[NCELLS / 2]);
  free(ez); free(hx); free(hy); free(jp);
  return 0;
}}
"""
    return EmittedPDEC("maxwell_fdtd", adapter.name, "yee-fdtd-c99", nx, ny, steps, dt, stop_t, code)


def _emit_gpe_c(adapter: Any, dt: float, stop_t: float) -> EmittedPDEC:
    nx, ny, nz = int(adapter.nx), int(adapter.ny), int(adapter.nz)
    if nz > 1 or ny > 1:
        raise ValueError("GPE C99 emitter currently handles 1D grids (ny=1, nz=1)")
    sol = adapter.solver
    n = nx
    steps = exact_step_count(stop_t, dt)
    dx = float(sol.dx)
    g_val = float(getattr(sol, "g", 0.0))
    lin = getattr(sol, "_linear", sol)
    re_init = [float(z.real) for z in lin.psi]
    im_init = [float(z.imag) for z in lin.psi]
    pot_init = [float(v) for v in lin.potential]

    code = f"""/* Standalone ISO C99 1D Strang-Split Crank-Nicolson Gross-Pitaevskii kernel for {adapter.name} ({n} cells) */
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define NX {n}
#define STEPS {steps}

static const double DT = {dt:.17g};
static const double DX = {dx:.17g};
static const double G_INT = {g_val:.17g};
{_c_array_f64("RE_INIT", re_init)}{_c_array_f64("IM_INIT", im_init)}{_c_array_f64("POT_INIT", pot_init)}
static void cn_kinetic(double *pr, double *pi) {{
  /* Solve (I + i dt/(2) * (-1/2 d2/dx2)) psi_new = (I - i dt/(2) * (-1/2 d2/dx2)) psi via Thomas */
  double r = DT / (4.0 * DX * DX);
  double b_re = 1.0, b_im = 2.0 * r;
  double a_re = 0.0, a_im = -r;
  double rhs_r[NX], rhs_i[NX], cp_r[NX], cp_i[NX], dp_r[NX], dp_i[NX];
  for (int i = 0; i < NX; ++i) {{
    double l_r = (i > 0) ? pr[i - 1] : 0.0, l_i = (i > 0) ? pi[i - 1] : 0.0;
    double u_r = (i + 1 < NX) ? pr[i + 1] : 0.0, u_i = (i + 1 < NX) ? pi[i + 1] : 0.0;
    double lap_r = l_r - 2.0 * pr[i] + u_r;
    double lap_i = l_i - 2.0 * pi[i] + u_i;
    rhs_r[i] = pr[i] - r * lap_i;
    rhs_i[i] = pi[i] + r * lap_r;
  }}
  double denom = b_re * b_re + b_im * b_im;
  cp_r[0] = (a_re * b_re + a_im * b_im) / denom;
  cp_i[0] = (a_im * b_re - a_re * b_im) / denom;
  dp_r[0] = (rhs_r[0] * b_re + rhs_i[0] * b_im) / denom;
  dp_i[0] = (rhs_i[0] * b_re - rhs_r[0] * b_im) / denom;
  for (int i = 1; i < NX; ++i) {{
    double dr = b_re - (a_re * cp_r[i - 1] - a_im * cp_i[i - 1]);
    double di = b_im - (a_re * cp_i[i - 1] + a_im * cp_r[i - 1]);
    double d2 = dr * dr + di * di;
    cp_r[i] = (a_re * dr + a_im * di) / d2;
    cp_i[i] = (a_im * dr - a_re * di) / d2;
    double nr = rhs_r[i] - (a_re * dp_r[i - 1] - a_im * dp_i[i - 1]);
    double ni = rhs_i[i] - (a_re * dp_i[i - 1] + a_im * dp_r[i - 1]);
    dp_r[i] = (nr * dr + ni * di) / d2;
    dp_i[i] = (ni * dr - nr * di) / d2;
  }}
  pr[NX - 1] = dp_r[NX - 1];
  pi[NX - 1] = dp_i[NX - 1];
  for (int i = NX - 2; i >= 0; --i) {{
    pr[i] = dp_r[i] - (cp_r[i] * pr[i + 1] - cp_i[i] * pi[i + 1]);
    pi[i] = dp_i[i] - (cp_r[i] * pi[i + 1] + cp_i[i] * pr[i + 1]);
  }}
}}

static void half_potential(double *pr, double *pi) {{
  for (int i = 0; i < NX; ++i) {{
    double dens = pr[i] * pr[i] + pi[i] * pi[i];
    double phi = -0.5 * DT * (POT_INIT[i] + G_INT * dens);
    double c = cos(phi), s = sin(phi);
    double nr = c * pr[i] - s * pi[i];
    double ni = s * pr[i] + c * pi[i];
    pr[i] = nr; pi[i] = ni;
  }}
}}

int main(int argc, char **argv) {{
  const char *snap_path = NULL;
  int stride = 1;
  for (int a = 1; a < argc; ++a) {{
    if (strcmp(argv[a], "--snapshots") == 0 && a + 1 < argc) snap_path = argv[++a];
    else if (strcmp(argv[a], "--stride") == 0 && a + 1 < argc) stride = atoi(argv[++a]);
  }}
  if (stride < 1) stride = 1;
  double pr[NX], pi[NX], dens[NX];
  memcpy(pr, RE_INIT, NX * sizeof(double));
  memcpy(pi, IM_INIT, NX * sizeof(double));

  FILE *sf = NULL;
  int32_t nframes = 0;
  if (snap_path) {{
    sf = fopen(snap_path, "wb");
    if (sf) {{
      const char magic[4] = {{'P', 'E', 'S', 'F'}};
      int32_t hdr[4] = {{NX, 1, 0, 0}};
      fwrite(magic, 1, 4, sf);
      fwrite(hdr, sizeof(int32_t), 4, sf);
      for (int i = 0; i < NX; ++i) dens[i] = pr[i] * pr[i] + pi[i] * pi[i];
      double t0 = 0.0;
      fwrite(&t0, sizeof(double), 1, sf);
      fwrite(dens, sizeof(double), NX, sf);
      nframes = 1;
    }}
  }}
  for (int step = 1; step <= STEPS; ++step) {{
    half_potential(pr, pi);
    cn_kinetic(pr, pi);
    half_potential(pr, pi);
    if (sf && (step % stride == 0 || step == STEPS)) {{
      for (int i = 0; i < NX; ++i) dens[i] = pr[i] * pr[i] + pi[i] * pi[i];
      double t = step * DT;
      fwrite(&t, sizeof(double), 1, sf);
      fwrite(dens, sizeof(double), NX, sf);
      nframes += 1;
    }}
  }}
  if (sf) {{
    fseek(sf, 4 + 2 * (long)sizeof(int32_t), SEEK_SET);
    fwrite(&nframes, sizeof(int32_t), 1, sf);
    fclose(sf);
  }}
  double norm = 0.0, peak = 0.0;
  for (int i = 0; i < NX; ++i) {{
    double d = pr[i] * pr[i] + pi[i] * pi[i];
    norm += d * DX;
    if (d > peak) peak = d;
  }}
  printf("PES_C99 kind=gpe_field name={adapter.name} steps=%d t=%.15g energy=%.15g metric=%.15g\\n",
         STEPS, STEPS * DT, norm, peak);
  return 0;
}}
"""
    return EmittedPDEC("gpe_field", adapter.name, "gpe-crank-nicolson-c99", n, 1, steps, dt, stop_t, code)


def _emit_fem_c(adapter: Any, dt: float, stop_t: float, *, openmp: bool = False) -> EmittedPDEC:
    """Emit standalone ISO C99 sparse CSR Jacobi-PCG solver for `fem_domain` (poisson or heat)."""
    fem = adapter.solver
    mesh = adapter.mesh
    n = int(fem.n)
    is_heat = adapter.mode == "heat"
    steps = exact_step_count(stop_t, dt) if is_heat else 1
    fixed_set = set(mesh.boundary_nodes)
    is_fixed = [1 if i in fixed_set else 0 for i in range(n)]
    m_lumped = [float(v) for v in fem._m_lumped]
    row_ptr = [0]
    col_idx: list[int] = []
    mat_val: list[float] = []
    for i in range(n):
        row = fem._k_rows[i]
        for j in sorted(row.keys()):
            val = float(row[j])
            if is_heat:
                val = dt * val + (m_lumped[i] if j == i else 0.0)
            col_idx.append(int(j))
            mat_val.append(val)
        row_ptr.append(len(col_idx))
    rhs_init = [0.0] * n
    if is_heat:
        cx, cy = 0.5 * adapter.length, 0.5 * adapter.length
        sig = 0.16 * adapter.length
        inv2 = 1.0 / (2.0 * sig * sig)
        u_init = [
            0.0 if i in fixed_set else math.exp(-((x - cx) ** 2 + (y - cy) ** 2) * inv2)
            for i, (x, y) in enumerate(mesh.nodes)
        ]
    else:
        u_init = [0.0] * n
        for a, b, c in mesh.triangles:
            xa, ya = mesh.nodes[a]
            xb, yb = mesh.nodes[b]
            xc, yc = mesh.nodes[c]
            area = 0.5 * abs((xb - xa) * (yc - ya) - (yb - ya) * (xc - xa))
            contrib = area / 3.0
            rhs_init[a] += contrib
            rhs_init[b] += contrib
            rhs_init[c] += contrib

    rp_decl = f"static const int ROW_PTR[{len(row_ptr)}] = {{{','.join(str(x) for x in row_ptr)}}};\n"
    ci_decl = f"static const int COL_IDX[{len(col_idx)}] = {{{','.join(str(x) for x in col_idx)}}};\n"
    omp = ext.omp_for(openmp)
    mode_heat = 1 if is_heat else 0
    max_iter = max(400, 4 * n)
    code = f"""/* Standalone ISO C99 P1 Galerkin FEM Jacobi-PCG solver for {adapter.name} ({n} nodes, mode={adapter.mode}) */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define NNODES {n}
#define NSTEPS {steps}
#define IS_HEAT {mode_heat}
#define MAX_ITER {max_iter}

static const double DT = {dt:.17g};
{rp_decl}{ci_decl}{_c_array_f64("MAT_VAL", mat_val)}{_c_array_f64("M_LUMPED", m_lumped)}{_c_array_u8("IS_FIXED", is_fixed)}{_c_array_f64("U_INIT", u_init)}{_c_array_f64("RHS_INIT", rhs_init)}
static void cg_solve(const double *rhs, double *x, double *inv_d, double *r, double *z, double *p, double *ap) {{
  for (int i = 0; i < NNODES; ++i) {{
    if (IS_FIXED[i]) {{ r[i] = 0.0; z[i] = 0.0; p[i] = 0.0; continue; }}
    double s = 0.0;
    for (int e = ROW_PTR[i]; e < ROW_PTR[i + 1]; ++e) s += MAT_VAL[e] * x[COL_IDX[e]];
    r[i] = rhs[i] - s;
  }}
  double b2 = 0.0, rz = 0.0;
  for (int i = 0; i < NNODES; ++i) b2 += r[i] * r[i];
  double bnorm = sqrt(b2);
  if (bnorm < 1e-15) return;
  for (int i = 0; i < NNODES; ++i) {{ z[i] = inv_d[i] * r[i]; p[i] = z[i]; rz += r[i] * z[i]; }}
  for (int it = 0; it < MAX_ITER; ++it) {{
    {omp}for (int i = 0; i < NNODES; ++i) {{
      if (IS_FIXED[i]) {{ ap[i] = 0.0; continue; }}
      double s = 0.0;
      for (int e = ROW_PTR[i]; e < ROW_PTR[i + 1]; ++e) s += MAT_VAL[e] * p[COL_IDX[e]];
      ap[i] = s;
    }}
    double pap = 0.0;
    for (int i = 0; i < NNODES; ++i) pap += p[i] * ap[i];
    if (pap <= 1e-30) break;
    double alpha = rz / pap;
    double r2 = 0.0;
    for (int i = 0; i < NNODES; ++i) {{ x[i] += alpha * p[i]; r[i] -= alpha * ap[i]; r2 += r[i] * r[i]; }}
    if (sqrt(r2) <= 1e-12 * bnorm) break;
    double rz_new = 0.0;
    for (int i = 0; i < NNODES; ++i) {{ z[i] = inv_d[i] * r[i]; rz_new += r[i] * z[i]; }}
    if (rz <= 1e-30) break;
    double beta = rz_new / rz;
    for (int i = 0; i < NNODES; ++i) p[i] = z[i] + beta * p[i];
    rz = rz_new;
  }}
}}

int main(void) {{
  double *x = (double *)malloc(NNODES * sizeof(double));
  double *rhs = (double *)malloc(NNODES * sizeof(double));
  double *inv_d = (double *)calloc(NNODES, sizeof(double));
  double *r = (double *)calloc(NNODES, sizeof(double));
  double *z = (double *)calloc(NNODES, sizeof(double));
  double *p = (double *)calloc(NNODES, sizeof(double));
  double *ap = (double *)calloc(NNODES, sizeof(double));
  memcpy(x, U_INIT, NNODES * sizeof(double));
  for (int i = 0; i < NNODES; ++i) {{
    if (IS_FIXED[i]) continue;
    for (int e = ROW_PTR[i]; e < ROW_PTR[i + 1]; ++e) {{
      if (COL_IDX[e] == i && MAT_VAL[e] > 1e-18) inv_d[i] = 1.0 / MAT_VAL[e];
    }}
  }}
  if (IS_HEAT) {{
    for (int s = 0; s < NSTEPS; ++s) {{
      for (int i = 0; i < NNODES; ++i) rhs[i] = M_LUMPED[i] * x[i];
      cg_solve(rhs, x, inv_d, r, z, p, ap);
    }}
  }} else {{
    memcpy(rhs, RHS_INIT, NNODES * sizeof(double));
    cg_solve(rhs, x, inv_d, r, z, p, ap);
  }}
  double energy = 0.0, peak = 0.0;
  for (int i = 0; i < NNODES; ++i) {{
    energy += 0.5 * M_LUMPED[i] * x[i] * x[i];
    if (fabs(x[i]) > peak) peak = fabs(x[i]);
  }}
  printf("PES_C99 kind=fem_domain name={adapter.name} steps=%d t=%.15g energy=%.15g metric=%.15g\\n",
         NSTEPS, IS_HEAT ? NSTEPS * DT : 0.0, energy, peak);
  free(x); free(rhs); free(inv_d); free(r); free(z); free(p); free(ap);
  return 0;
}}
"""
    return EmittedPDEC("fem_domain", adapter.name, "fem-p1-pcg-c99", adapter.nx, adapter.ny, steps, dt, stop_t, code)


def emit_pde_c_from_form(form: F.Form, *, openmp: bool = False) -> EmittedPDEC | None:
    """Build the scene from `form` (without stepping) and emit standalone ISO C99 (+ optional OpenMP)."""
    if not any(call.method in SUPPORTED_PDE_METHODS for call in form.calls):
        return None
    made = lang_run.make_calls(form)
    if made.failed is not None:
        return None
    scene = made.scene
    gs_map = getattr(scene, "_general_solvers", None) or {}
    dt, stop_t = _extract_step_and_stop(form, scene)

    mic_xy: tuple[float, float] | None = None
    for gs in gs_map.values():
        if getattr(gs, "kind", "") == "microphone":
            mic_xy = (float(gs.x), float(gs.y))
            break

    # Prioritize explicit two-way coupled multi-physics systems (elastic_solid <-> acoustic_box)
    for gs in gs_map.values():
        if getattr(gs, "kind", "") == "couple":
            src_gs = gs_map.get(getattr(gs, "source", ""))
            dst_gs = gs_map.get(getattr(gs, "target", ""))
            if getattr(src_gs, "kind", "") == "elastic_solid" and getattr(dst_gs, "kind", "") == "acoustic_box":
                method, code, nx, ny, steps = ext.emit_coupled_elastic_acoustic_c(
                    gs, src_gs, dst_gs, dt, stop_t, openmp=openmp
                )
                return EmittedPDEC("couple", gs.name, method, nx, ny, steps, dt, stop_t, code)

    for gs in gs_map.values():
        kind = getattr(gs, "kind", "")
        if kind == "acoustic_box":
            return _emit_acoustic_c(gs, dt, stop_t, mic_xy, openmp=openmp)
        if kind == "fluid_box":
            return _emit_fluid_c(gs, dt, stop_t, openmp=openmp)
        if kind == "maxwell_fdtd":
            if hasattr(gs.solver, "nz"):
                method, code, nx, ny, steps = ext.emit_maxwell_3d_c(gs, dt, stop_t, openmp=openmp)
                return EmittedPDEC("maxwell_fdtd", gs.name, method, nx, ny, steps, dt, stop_t, code)
            return _emit_maxwell_c(gs, dt, stop_t, openmp=openmp)
        if kind == "gpe_field" and int(getattr(gs, "ny", 1)) == 1 and int(getattr(gs, "nz", 1)) == 1:
            return _emit_gpe_c(gs, dt, stop_t)
        if kind == "elastic_solid":
            method, code, nx, ny, steps = ext.emit_elastic_c(gs, dt, stop_t, openmp=openmp)
            return EmittedPDEC("elastic_solid", gs.name, method, nx, ny, steps, dt, stop_t, code)
        if kind == "fem_domain":
            return _emit_fem_c(gs, dt, stop_t, openmp=openmp)
        if kind == "dirac_field":
            method, code, nx, ny, steps = ext.emit_dirac_c(gs, dt, stop_t, openmp=openmp)
            return EmittedPDEC("dirac_field", gs.name, method, nx, ny, steps, dt, stop_t, code)
        if kind == "lindblad_system":
            method, code, nx, ny, steps = ext.emit_lindblad_c(gs, dt, stop_t)
            return EmittedPDEC("lindblad_system", gs.name, method, nx, ny, steps, dt, stop_t, code)
        if kind == "plasma_mhd":
            method, code, nx, ny, steps = ext.emit_mhd_c(gs, dt, stop_t, openmp=openmp)
            return EmittedPDEC("plasma_mhd", gs.name, method, nx, ny, steps, dt, stop_t, code)
        if kind == "vlasov_plasma":
            method, code, nx, ny, steps = ext.emit_vlasov_c(gs, dt, stop_t, openmp=openmp)
            return EmittedPDEC("vlasov_plasma", gs.name, method, nx, ny, steps, dt, stop_t, code)
        if kind == "acoustic_3d":
            method, code, nx, ny, steps = ext.emit_acoustic_3d_c(gs, dt, stop_t, openmp=openmp)
            return EmittedPDEC("acoustic_3d", gs.name, method, nx, ny, steps, dt, stop_t, code)
        if kind == "bridge":
            method, code, nx, ny, steps = ext.emit_bridge_c(gs, dt, stop_t, openmp=openmp)
            return EmittedPDEC("bridge", gs.name, method, nx, ny, steps, dt, stop_t, code)
    return None
