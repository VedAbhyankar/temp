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

SUPPORTED_PDE_METHODS = frozenset(
    {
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
    }
)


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


def _c_array_u8(name: str, values: list[int], *, emit_has: bool = True) -> str:
    has_decl = (
        f"static const int HAS_{name} = {1 if (values and any(values)) else 0};\n"
        if emit_has
        else ""
    )
    if not values or not any(values):
        return f"static const unsigned char {name}[1] = {{0}};\n{has_decl}"
    rows = []
    for k in range(0, len(values), 32):
        chunk = ",".join("1" if v else "0" for v in values[k : k + 32])
        rows.append(f"  {chunk}")
    body = ",\n".join(rows)
    return f"{has_decl}static const unsigned char {name}[{len(values)}] = {{\n{body}\n}};\n"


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
    dt = (
        float(scene.step_size.value)
        if (scene is not None and hasattr(scene, "step_size"))
        else 0.01
    )
    stop_t = None
    if (
        scene is not None
        and getattr(scene, "stop", None) is not None
        and hasattr(scene.stop, "value")
    ):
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
    adapter: Any,
    dt: float,
    stop_t: float,
    mic_xy: tuple[float, float] | None,
    *,
    openmp: bool = False,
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
    return EmittedPDEC(
        "acoustic_box", adapter.name, "fdtd-leapfrog-c99", nx, ny, steps, dt, stop_t, code
    )


def _emit_fluid_c(adapter: Any, dt: float, stop_t: float, *, openmp: bool = False) -> EmittedPDEC:
    """Emit standalone ISO C99 exact staggered MAC RK2 + Jacobi-PCG Navier-Stokes solver."""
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
    rho = float(getattr(sol, "rho", 1.0))
    smag_cs = float(getattr(sol, "smagorinsky_cs", 0.0))
    smag_cs_h2 = (smag_cs * math.sqrt(dx * dy)) ** 2 if smag_cs > 0.0 else 0.0
    u_lid = float(sol.lid_velocity)
    u_in = float(getattr(sol, "inflow_velocity", u_lid))
    tol = float(getattr(sol, "poisson_tol", 1e-13))
    max_cg = int(getattr(sol, "max_cg_iter", 2000))
    solid = [1 if (sol.solid and sol.solid[k]) else 0 for k in range(n)]
    uf_init = [float(x) for x in sol._uf]
    vf_init = [float(x) for x in sol._vf]
    nu_len = len(uf_init)
    nv_len = len(vf_init)

    mg_levels: list[tuple[int, int]] = [(nx, ny)]
    lx_mg, ly_mg = nx, ny
    while lx_mg >= 8 and ly_mg >= 8 and lx_mg % 2 == 0 and ly_mg % 2 == 0 and len(mg_levels) < 10:
        lx_mg //= 2
        ly_mg //= 2
        mg_levels.append((lx_mg, ly_mg))
    use_mg = len(mg_levels) >= 2
    coarse_nx, coarse_ny = mg_levels[-1]
    coarse_needs_pcg = use_mg and (
        coarse_nx > 8 or coarse_ny > 8 or (coarse_nx % 2 != 0) or (coarse_ny % 2 != 0)
    )
    mg_nlevels = len(mg_levels)
    is_iso = 1 if abs(dx - dy) <= 1e-15 * max(dx, dy) else 0
    method_name = "staggered-mac-rk2-mgpcg-c99" if use_mg else "staggered-mac-rk2-pcg-c99"

    if use_mg:
        coarse_pcg_block = ""
        coarse_solve_block = """    for (int s = 0; s < MG_COARSE_SWEEPS; ++s) {
      mg_rbgs_color(nx, ny, idx2, idy2, idi, inv_d, u, f, 0);
      mg_rbgs_color(nx, ny, idx2, idy2, idi, inv_d, u, f, 1);
    }
    for (int s = 0; s < MG_COARSE_SWEEPS; ++s) {
      mg_rbgs_color(nx, ny, idx2, idy2, idi, inv_d, u, f, 1);
      mg_rbgs_color(nx, ny, idx2, idy2, idi, inv_d, u, f, 0);
    }
    double m = 0.0;
    for (int k = 0; k < n; ++k) m += u[k];
    m /= (double)n;
    for (int k = 0; k < n; ++k) u[k] -= m;"""
        if coarse_needs_pcg:
            coarse_pcg_block = """static void mg_coarse_pcg(MgState *mg, const MgLevel *lv, double *u, const double *f) {
  int nx = lv->nx, ny = lv->ny, n = lv->n;
  double inv_n = 1.0 / (double)n;
  double idx2 = lv->inv_dx2, idy2 = lv->inv_dy2, idi = lv->inv_diag_int;
  double *b = mg->cb, *r = mg->cr, *z = mg->cz, *d = mg->cd, *ad = mg->cad;
  const double *inv_d = lv->inv_d;
  double mean_f = 0.0;
  for (int k = 0; k < n; ++k) mean_f += f[k];
  mean_f *= inv_n;
  double f_inf = 0.0;
  for (int k = 0; k < n; ++k) {
    b[k] = f[k] - mean_f;
    u[k] = 0.0;
    double af = fabs(b[k]);
    if (af > f_inf) f_inf = af;
  }
  if (f_inf == 0.0) return;
  double zm = 0.0;
  for (int k = 0; k < n; ++k) {
    r[k] = b[k];
    z[k] = IS_PERIODIC ? (idi * r[k]) : (inv_d[k] * r[k]);
    zm += z[k];
  }
  zm *= inv_n;
  double rz = 0.0;
  for (int k = 0; k < n; ++k) {
    z[k] -= zm;
    d[k] = z[k];
    rz += r[k] * z[k];
  }
  double target = 1e-12 * (1.0 + f_inf);
  int max_it = 4 * (nx + ny) + 32;
  for (int it = 0; it < max_it; ++it) {
    double r_inf = 0.0;
    for (int k = 0; k < n; ++k) {
      double ar = fabs(r[k]);
      if (ar > r_inf) r_inf = ar;
    }
    if (r_inf <= target) break;
    double diag_both = 2.0 * (idx2 + idy2);
    int nx_m1 = nx - 1, ny_m1 = ny - 1;
    (void)diag_both;
    for (int j = 0; j < ny; ++j) {
      int row = j * nx;
#if IS_PERIODIC
      int row_m = (j == 0 ? ny_m1 : j - 1) * nx;
      int row_p = (j == ny_m1 ? 0 : j + 1) * nx;
      ad[row] = diag_both * d[row] - (d[row + nx_m1] + d[row + 1]) * idx2 - (d[row_m] + d[row_p]) * idy2;
      for (int i = 1; i < nx_m1; ++i) {
        int k = row + i;
        ad[k] = diag_both * d[k] - (d[k - 1] + d[k + 1]) * idx2 - (d[row_m + i] + d[row_p + i]) * idy2;
      }
      int ke = row + nx_m1;
      ad[ke] = diag_both * d[ke] - (d[ke - 1] + d[row]) * idx2 - (d[row_m + nx_m1] + d[row_p + nx_m1]) * idy2;
#else
      for (int i = 0; i < nx; ++i) {
        int k = row + i;
        double c = d[k], acc = 0.0;
        if (i > 0) acc += (c - d[k - 1]) * idx2;
        if (i < nx_m1) acc += (c - d[k + 1]) * idx2;
        if (j > 0) acc += (c - d[k - nx]) * idy2;
        if (j < ny_m1) acc += (c - d[k + nx]) * idy2;
        ad[k] = acc;
      }
#endif
    }
    double dad = 0.0;
    for (int k = 0; k < n; ++k) dad += d[k] * ad[k];
    if (dad <= 0.0) break;
    double alpha = rz / dad;
    zm = 0.0;
    for (int k = 0; k < n; ++k) {
      u[k] += alpha * d[k];
      r[k] -= alpha * ad[k];
      z[k] = IS_PERIODIC ? (idi * r[k]) : (inv_d[k] * r[k]);
      zm += z[k];
    }
    zm *= inv_n;
    double rz_new = 0.0;
    for (int k = 0; k < n; ++k) {
      z[k] -= zm;
      rz_new += r[k] * z[k];
    }
    if (rz == 0.0) break;
    double beta = rz_new / rz;
    for (int k = 0; k < n; ++k) d[k] = z[k] + beta * d[k];
    rz = rz_new;
  }
  double mu = 0.0;
  for (int k = 0; k < n; ++k) mu += u[k];
  mu *= inv_n;
  for (int k = 0; k < n; ++k) u[k] -= mu;
}
"""
            coarse_solve_block = "    mg_coarse_pcg(mg, &mg->lv[lv], u, f);"

        mg_coarse_fields = "  double *cb, *cr, *cz, *cd, *cad;\n" if coarse_needs_pcg else ""
        mg_coarse_alloc = (
            """  {
    size_t cn = (size_t)mg->lv[MG_LEVELS - 1].n;
    mg->cb = (double *)calloc(cn, sizeof(double));
    mg->cr = (double *)calloc(cn, sizeof(double));
    mg->cz = (double *)calloc(cn, sizeof(double));
    mg->cd = (double *)calloc(cn, sizeof(double));
    mg->cad = (double *)calloc(cn, sizeof(double));
  }
"""
            if coarse_needs_pcg
            else ""
        )
        mg_coarse_free = (
            "  free(mg->cb); free(mg->cr); free(mg->cz); free(mg->cd); free(mg->cad);\n"
            if coarse_needs_pcg
            else ""
        )

        poisson_block = f"""#define MG_LEVELS {mg_nlevels}
#define MG_NU 2
#define MG_COARSE_SWEEPS 4
#define MG_ISO {is_iso}

typedef struct {{
  int nx, ny, n;
  double inv_dx2, inv_dy2, inv_diag_int;
  double *u, *f, *res, *inv_d;
}} MgLevel;

typedef struct {{
  MgLevel lv[MG_LEVELS];
  double *p_hist[2];
  double *p_old[2];
  int hist_cnt[2];
{mg_coarse_fields}}} MgState;

static void mg_init(MgState *mg) {{
  int lx = NX, ly = NY;
  double idx2 = 1.0 / (DX * DX), idy2 = 1.0 / (DY * DY);
  for (int lv = 0; lv < MG_LEVELS; ++lv) {{
    mg->lv[lv].nx = lx;
    mg->lv[lv].ny = ly;
    mg->lv[lv].n = lx * ly;
    mg->lv[lv].inv_dx2 = idx2;
    mg->lv[lv].inv_dy2 = idy2;
    mg->lv[lv].inv_diag_int = 1.0 / (2.0 * (idx2 + idy2));
    mg->lv[lv].res = (double *)calloc((size_t)mg->lv[lv].n, sizeof(double));
    if (lv > 0) {{
      mg->lv[lv].u = (double *)calloc((size_t)mg->lv[lv].n, sizeof(double));
      mg->lv[lv].f = (double *)calloc((size_t)mg->lv[lv].n, sizeof(double));
    }} else {{
      mg->lv[lv].u = NULL;
      mg->lv[lv].f = NULL;
    }}
#if !IS_PERIODIC
    mg->lv[lv].inv_d = (double *)calloc((size_t)mg->lv[lv].n, sizeof(double));
    for (int j = 0; j < ly; ++j) {{
      double dyt = (j > 0 ? idy2 : 0.0) + (j < ly - 1 ? idy2 : 0.0);
      for (int i = 0; i < lx; ++i) {{
        double dg = dyt + (i > 0 ? idx2 : 0.0) + (i < lx - 1 ? idx2 : 0.0);
        mg->lv[lv].inv_d[j * lx + i] = (dg > 0.0) ? (1.0 / dg) : 0.0;
      }}
    }}
#else
    mg->lv[lv].inv_d = NULL;
#endif
    lx /= 2;
    ly /= 2;
    idx2 *= 0.25;
    idy2 *= 0.25;
  }}
  for (int s = 0; s < 2; ++s) {{
    mg->p_hist[s] = (double *)calloc((size_t)NCELLS, sizeof(double));
    mg->p_old[s] = (double *)calloc((size_t)NCELLS, sizeof(double));
    mg->hist_cnt[s] = 0;
  }}
{mg_coarse_alloc}}}

static void mg_free(MgState *mg) {{
  for (int lv = 0; lv < MG_LEVELS; ++lv) {{
    free(mg->lv[lv].res);
    free(mg->lv[lv].u);
    free(mg->lv[lv].f);
    free(mg->lv[lv].inv_d);
  }}
  for (int s = 0; s < 2; ++s) {{
    free(mg->p_hist[s]);
    free(mg->p_old[s]);
  }}
{mg_coarse_free}}}

static void mg_rbgs_color(int nx, int ny, double inv_dx2, double inv_dy2,
                          double inv_diag_int, const double * restrict inv_d,
                          double * restrict u, const double * restrict f, int color) {{
  int nx_m1 = nx - 1, ny_m1 = ny - 1;
#if MG_ISO && !IS_PERIODIC
  (void)inv_dy2;
  double ih2 = inv_dx2;
  for (int j = 1; j < ny_m1; ++j) {{
    int row = j * nx, row_m = row - nx, row_p = row + nx;
    if ((j & 1) == color) {{
      int k = row;
      u[k] = (f[k] + (u[k + 1] + u[row_m] + u[row_p]) * ih2) * inv_d[k];
    }}
    int i0 = 1 + ((1 + j + color) & 1);
    for (int i = i0; i < nx_m1; i += 2) {{
      int k = row + i;
      u[k] = (f[k] + (u[k - 1] + u[k + 1] + u[row_m + i] + u[row_p + i]) * ih2) * inv_diag_int;
    }}
    if (((nx_m1 + j) & 1) == color) {{
      int k = row + nx_m1;
      u[k] = (f[k] + (u[k - 1] + u[row_m + nx_m1] + u[row_p + nx_m1]) * ih2) * inv_d[k];
    }}
  }}
  for (int pass = 0; pass < 2; ++pass) {{
    int j = (pass == 0) ? 0 : ny_m1;
    int row = j * nx;
    int i0 = (j + color) & 1;
    for (int i = i0; i < nx; i += 2) {{
      int k = row + i;
      double s = 0.0;
      if (i > 0) s += u[k - 1];
      if (i < nx_m1) s += u[k + 1];
      if (j > 0) s += u[k - nx];
      if (j < ny_m1) s += u[k + nx];
      u[k] = (f[k] + s * ih2) * inv_d[k];
    }}
  }}
#elif IS_PERIODIC
  (void)inv_d;
  for (int j = 0; j < ny; ++j) {{
    int row = j * nx;
    int row_m = (j == 0 ? ny_m1 : j - 1) * nx;
    int row_p = (j == ny_m1 ? 0 : j + 1) * nx;
    if ((j & 1) == color) {{
      int k = row;
      u[k] = (f[k] + (u[row + nx_m1] + u[k + 1]) * inv_dx2 + (u[row_m] + u[row_p]) * inv_dy2) * inv_diag_int;
    }}
    int i0 = 1 + ((1 + j + color) & 1);
    for (int i = i0; i < nx_m1; i += 2) {{
      int k = row + i;
      u[k] = (f[k] + (u[k - 1] + u[k + 1]) * inv_dx2 + (u[row_m + i] + u[row_p + i]) * inv_dy2) * inv_diag_int;
    }}
    if (((nx_m1 + j) & 1) == color) {{
      int k = row + nx_m1;
      u[k] = (f[k] + (u[k - 1] + u[row]) * inv_dx2 + (u[row_m + nx_m1] + u[row_p + nx_m1]) * inv_dy2) * inv_diag_int;
    }}
  }}
#else
  for (int j = 1; j < ny_m1; ++j) {{
    int row = j * nx, row_m = row - nx, row_p = row + nx;
    if ((j & 1) == color) {{
      int k = row;
      u[k] = (f[k] + u[k + 1] * inv_dx2 + (u[row_m] + u[row_p]) * inv_dy2) * inv_d[k];
    }}
    int i0 = 1 + ((1 + j + color) & 1);
    for (int i = i0; i < nx_m1; i += 2) {{
      int k = row + i;
      u[k] = (f[k] + (u[k - 1] + u[k + 1]) * inv_dx2 + (u[row_m + i] + u[row_p + i]) * inv_dy2) * inv_diag_int;
    }}
    if (((nx_m1 + j) & 1) == color) {{
      int k = row + nx_m1;
      u[k] = (f[k] + u[k - 1] * inv_dx2 + (u[row_m + nx_m1] + u[row_p + nx_m1]) * inv_dy2) * inv_d[k];
    }}
  }}
  for (int pass = 0; pass < 2; ++pass) {{
    int j = (pass == 0) ? 0 : ny_m1;
    int row = j * nx;
    int i0 = (j + color) & 1;
    for (int i = i0; i < nx; i += 2) {{
      int k = row + i;
      double acc = f[k];
      if (i > 0) acc += u[k - 1] * inv_dx2;
      if (i < nx_m1) acc += u[k + 1] * inv_dx2;
      if (j > 0) acc += u[k - nx] * inv_dy2;
      if (j < ny_m1) acc += u[k + nx] * inv_dy2;
      u[k] = acc * inv_d[k];
    }}
  }}
#endif
}}

static void mg_residual(int nx, int ny, double inv_dx2, double inv_dy2,
                        const double * restrict u, const double * restrict f, double * restrict res) {{
  int nx_m1 = nx - 1, ny_m1 = ny - 1;
#if MG_ISO && !IS_PERIODIC
  (void)inv_dy2;
  double ih2 = inv_dx2;
  for (int j = 0; j < ny; ++j) {{
    int row = j * nx;
    if (j > 0 && j < ny_m1) {{
      int row_m = row - nx, row_p = row + nx;
      res[row] = f[row] - (3.0 * u[row] - u[row + 1] - u[row_m] - u[row_p]) * ih2;
      for (int i = 1; i < nx_m1; ++i) {{
        int k = row + i;
        res[k] = f[k] - (4.0 * u[k] - u[k - 1] - u[k + 1] - u[row_m + i] - u[row_p + i]) * ih2;
      }}
      int ke = row + nx_m1;
      res[ke] = f[ke] - (3.0 * u[ke] - u[ke - 1] - u[row_m + nx_m1] - u[row_p + nx_m1]) * ih2;
    }} else {{
      for (int i = 0; i < nx; ++i) {{
        int k = row + i;
        double c = u[k], acc = 0.0;
        if (i > 0) acc += c - u[k - 1];
        if (i < nx_m1) acc += c - u[k + 1];
        if (j > 0) acc += c - u[k - nx];
        if (j < ny_m1) acc += c - u[k + nx];
        res[k] = f[k] - acc * ih2;
      }}
    }}
  }}
#elif IS_PERIODIC
  double diag_both = 2.0 * (inv_dx2 + inv_dy2);
  for (int j = 0; j < ny; ++j) {{
    int row = j * nx;
    int row_m = (j == 0 ? ny_m1 : j - 1) * nx;
    int row_p = (j == ny_m1 ? 0 : j + 1) * nx;
    res[row] = f[row] - (diag_both * u[row] - (u[row + nx_m1] + u[row + 1]) * inv_dx2 - (u[row_m] + u[row_p]) * inv_dy2);
    for (int i = 1; i < nx_m1; ++i) {{
      int k = row + i;
      res[k] = f[k] - (diag_both * u[k] - (u[k - 1] + u[k + 1]) * inv_dx2 - (u[row_m + i] + u[row_p + i]) * inv_dy2);
    }}
    int ke = row + nx_m1;
    res[ke] = f[ke] - (diag_both * u[ke] - (u[ke - 1] + u[row]) * inv_dx2 - (u[row_m + nx_m1] + u[row_p + nx_m1]) * inv_dy2);
  }}
#else
  double diag_both = 2.0 * (inv_dx2 + inv_dy2);
  for (int j = 0; j < ny; ++j) {{
    int row = j * nx;
    if (j > 0 && j < ny_m1) {{
      int row_m = row - nx, row_p = row + nx;
      res[row] = f[row] - ((u[row] - u[row + 1]) * inv_dx2 + (2.0 * u[row] - u[row_m] - u[row_p]) * inv_dy2);
      for (int i = 1; i < nx_m1; ++i) {{
        int k = row + i;
        res[k] = f[k] - (diag_both * u[k] - (u[k - 1] + u[k + 1]) * inv_dx2 - (u[row_m + i] + u[row_p + i]) * inv_dy2);
      }}
      int ke = row + nx_m1;
      res[ke] = f[ke] - ((u[ke] - u[ke - 1]) * inv_dx2 + (2.0 * u[ke] - u[row_m + nx_m1] - u[row_p + nx_m1]) * inv_dy2);
    }} else {{
      for (int i = 0; i < nx; ++i) {{
        int k = row + i;
        double c = u[k], acc = 0.0;
        if (i > 0) acc += (c - u[k - 1]) * inv_dx2;
        if (i < nx_m1) acc += (c - u[k + 1]) * inv_dx2;
        if (j > 0) acc += (c - u[k - nx]) * inv_dy2;
        if (j < ny_m1) acc += (c - u[k + nx]) * inv_dy2;
        res[k] = f[k] - acc;
      }}
    }}
  }}
#endif
}}

static void mg_restrict(int fnx, int fny, const double * restrict rf, int cnx, int cny, double * restrict rc) {{
  for (int J = 0; J < cny; ++J) {{
    int j0 = 2 * J, j1 = j0 + 1;
    int jm = (j0 == 0) ? (IS_PERIODIC ? fny - 1 : 0) : (j0 - 1);
    int jp = (j1 + 1 == fny) ? (IS_PERIODIC ? 0 : fny - 1) : (j1 + 1);
    const double *rm = rf + jm * fnx, *r0 = rf + j0 * fnx, *r1 = rf + j1 * fnx, *rp = rf + jp * fnx;
    double *out = rc + J * cnx;
    for (int I = 0; I < cnx; ++I) {{
      int i0 = 2 * I, i1 = i0 + 1;
      int im = (i0 == 0) ? (IS_PERIODIC ? fnx - 1 : 0) : (i0 - 1);
      int ip = (i1 + 1 == fnx) ? (IS_PERIODIC ? 0 : fnx - 1) : (i1 + 1);
      double sxm = 0.125 * (rm[im] + rm[ip]) + 0.375 * (rm[i0] + rm[i1]);
      double sx0 = 0.125 * (r0[im] + r0[ip]) + 0.375 * (r0[i0] + r0[i1]);
      double sx1 = 0.125 * (r1[im] + r1[ip]) + 0.375 * (r1[i0] + r1[i1]);
      double sxp = 0.125 * (rp[im] + rp[ip]) + 0.375 * (rp[i0] + rp[i1]);
      out[I] = 0.125 * (sxm + sxp) + 0.375 * (sx0 + sx1);
    }}
  }}
}}

static void mg_prolong_add(int cnx, int cny, const double * restrict ec, int fnx, double * restrict uf) {{
  for (int J = 0; J < cny; ++J) {{
    int Jm = (J == 0) ? (IS_PERIODIC ? cny - 1 : 0) : (J - 1);
    int Jp = (J + 1 == cny) ? (IS_PERIODIC ? 0 : cny - 1) : (J + 1);
    const double *em = ec + Jm * cnx, *e0 = ec + J * cnx, *ep = ec + Jp * cnx;
    double *u0 = uf + (2 * J) * fnx, *u1 = uf + (2 * J + 1) * fnx;
    for (int I = 0; I < cnx; ++I) {{
      int Im = (I == 0) ? (IS_PERIODIC ? cnx - 1 : 0) : (I - 1);
      int Ip = (I + 1 == cnx) ? (IS_PERIODIC ? 0 : cnx - 1) : (I + 1);
      double c = e0[I], cl = e0[Im], cr = e0[Ip], cd = em[I], cu = ep[I];
      double cdl = em[Im], cdr = em[Ip], cul = ep[Im], cur = ep[Ip];
      u0[2 * I]     += (9.0 * c + 3.0 * (cl + cd) + cdl) * 0.0625;
      u0[2 * I + 1] += (9.0 * c + 3.0 * (cr + cd) + cdr) * 0.0625;
      u1[2 * I]     += (9.0 * c + 3.0 * (cl + cu) + cul) * 0.0625;
      u1[2 * I + 1] += (9.0 * c + 3.0 * (cr + cu) + cur) * 0.0625;
    }}
  }}
}}

{coarse_pcg_block}static void mg_vcycle(MgState *mg, int lv, double *u, const double *f) {{
  int nx = mg->lv[lv].nx, ny = mg->lv[lv].ny, n = mg->lv[lv].n;
  double idx2 = mg->lv[lv].inv_dx2, idy2 = mg->lv[lv].inv_dy2, idi = mg->lv[lv].inv_diag_int;
  const double *inv_d = mg->lv[lv].inv_d;
  memset(u, 0, (size_t)n * sizeof(double));
  if (lv == MG_LEVELS - 1) {{
{coarse_solve_block}
    return;
  }}
  for (int s = 0; s < MG_NU; ++s) {{
    mg_rbgs_color(nx, ny, idx2, idy2, idi, inv_d, u, f, 0);
    mg_rbgs_color(nx, ny, idx2, idy2, idi, inv_d, u, f, 1);
  }}
  mg_residual(nx, ny, idx2, idy2, u, f, mg->lv[lv].res);
  int cnx = mg->lv[lv + 1].nx, cny = mg->lv[lv + 1].ny, cn = mg->lv[lv + 1].n;
  mg_restrict(nx, ny, mg->lv[lv].res, cnx, cny, mg->lv[lv + 1].f);
  double mc = 0.0;
  for (int k = 0; k < cn; ++k) mc += mg->lv[lv + 1].f[k];
  mc /= (double)cn;
  for (int k = 0; k < cn; ++k) mg->lv[lv + 1].f[k] -= mc;
  mg_vcycle(mg, lv + 1, mg->lv[lv + 1].u, mg->lv[lv + 1].f);
  mg_prolong_add(cnx, cny, mg->lv[lv + 1].u, nx, u);
  for (int s = 0; s < MG_NU; ++s) {{
    mg_rbgs_color(nx, ny, idx2, idy2, idi, inv_d, u, f, 1);
    mg_rbgs_color(nx, ny, idx2, idy2, idi, inv_d, u, f, 0);
  }}
}}

static void cg_poisson(double scale_div, const double *rhs, double *p,
                       double *b, double *r, double *z, double *d, double *ad,
                       const double *inv_diag, MgState *mg, int stage) {{
  (void)inv_diag;
  double inv_n = 1.0 / (double)NCELLS;
  double inv_dx2 = 1.0 / (DX * DX), inv_dy2 = 1.0 / (DY * DY);
  double mean_b = 0.0;
  for (int k = 0; k < NCELLS; ++k) mean_b += rhs[k];
  mean_b *= inv_n;
  double b_inf = 0.0;
  for (int k = 0; k < NCELLS; ++k) {{
    b[k] = rhs[k] - mean_b;
    double ab = fabs(b[k]);
    if (ab > b_inf) b_inf = ab;
  }}
  if (b_inf == 0.0) {{
    memset(p, 0, (size_t)NCELLS * sizeof(double));
    return;
  }}
  double res_target = TOL * (1.0 + b_inf);
  double div_target = (scale_div > 0.0) ? (TOL / scale_div) : TOL;
  if (div_target < res_target) res_target = div_target;

  if (mg->hist_cnt[stage] >= 2) {{
    const double *ph = mg->p_hist[stage];
    const double *po = mg->p_old[stage];
    for (int k = 0; k < NCELLS; ++k) p[k] = 2.0 * ph[k] - po[k];
  }}
  mg_residual(NX, NY, inv_dx2, inv_dy2, p, b, r);
  double r_inf0 = 0.0;
  for (int k = 0; k < NCELLS; ++k) {{
    double ar = fabs(r[k]);
    if (ar > r_inf0) r_inf0 = ar;
  }}
  if (r_inf0 > res_target) {{
    mg_vcycle(mg, 0, z, r);
    double z_mean = 0.0;
    for (int k = 0; k < NCELLS; ++k) z_mean += z[k];
    z_mean *= inv_n;
    double rz = 0.0;
    for (int k = 0; k < NCELLS; ++k) {{
      z[k] -= z_mean;
      d[k] = z[k];
      rz += r[k] * z[k];
    }}
    for (int it = 0; it < MAX_CG; ++it) {{
      apply_neg_lap(inv_dx2, inv_dy2, d, ad);
      double dad = 0.0;
      for (int k = 0; k < NCELLS; ++k) dad += d[k] * ad[k];
      if (dad <= 0.0) break;
      double alpha = rz / dad;
      double r_inf = 0.0;
      for (int k = 0; k < NCELLS; ++k) {{
        p[k] += alpha * d[k];
        r[k] -= alpha * ad[k];
        double ar = fabs(r[k]);
        if (ar > r_inf) r_inf = ar;
      }}
      if (r_inf <= res_target) {{
        mg_residual(NX, NY, inv_dx2, inv_dy2, p, b, r);
        double true_inf = 0.0;
        for (int k = 0; k < NCELLS; ++k) {{
          double ar = fabs(r[k]);
          if (ar > true_inf) true_inf = ar;
        }}
        if (true_inf <= res_target) break;
      }}
      mg_vcycle(mg, 0, z, r);
      double zm = 0.0;
      for (int k = 0; k < NCELLS; ++k) zm += z[k];
      zm *= inv_n;
      double rz_new = 0.0;
      for (int k = 0; k < NCELLS; ++k) {{
        z[k] -= zm;
        rz_new += r[k] * z[k];
      }}
      if (rz == 0.0) break;
      double beta = rz_new / rz;
      for (int k = 0; k < NCELLS; ++k) d[k] = z[k] + beta * d[k];
      rz = rz_new;
    }}
  }}
  if (IS_PERIODIC) {{
    double mp = 0.0;
    for (int k = 0; k < NCELLS; ++k) mp += p[k];
    mp *= inv_n;
    for (int k = 0; k < NCELLS; ++k) p[k] -= mp;
  }} else {{
    double p0 = p[0];
    for (int k = 0; k < NCELLS; ++k) p[k] -= p0;
  }}
  memcpy(mg->p_old[stage], mg->p_hist[stage], (size_t)NCELLS * sizeof(double));
  memcpy(mg->p_hist[stage], p, (size_t)NCELLS * sizeof(double));
  if (mg->hist_cnt[stage] < 2) mg->hist_cnt[stage]++;
}}"""
        mg_decl_main = "  MgState mg;\n  mg_init(&mg);\n"
        mg_free_main = "  mg_free(&mg);\n"
        mg_param_sig = ", MgState *mg, int stage"
        mg_arg_call_0 = ", &mg, 0"
        mg_arg_call_1 = ", &mg, 1"
        mg_pass = ", mg, stage"
    else:
        poisson_block = """static void cg_poisson(double scale_div, const double *rhs, double *p,
                       double *b, double *r, double *z, double *d, double *ad, const double *inv_diag) {
  double inv_n = 1.0 / (double)NCELLS;
  double inv_dx2 = 1.0 / (DX * DX), inv_dy2 = 1.0 / (DY * DY);
  double mean_b = 0.0;
  for (int k = 0; k < NCELLS; ++k) mean_b += rhs[k];
  mean_b *= inv_n;
  double b_inf = 0.0;
  for (int k = 0; k < NCELLS; ++k) {
    b[k] = rhs[k] - mean_b;
    p[k] = 0.0;
    double ab = fabs(b[k]);
    if (ab > b_inf) b_inf = ab;
  }
  if (b_inf == 0.0) return;
  double inv_d_scalar = 1.0 / (2.0 * (inv_dx2 + inv_dy2));
  double z_mean = 0.0;
  for (int k = 0; k < NCELLS; ++k) {
    r[k] = b[k];
    z[k] = IS_PERIODIC ? (inv_d_scalar * r[k]) : (inv_diag[k] * r[k]);
    z_mean += z[k];
  }
  z_mean *= inv_n;
  double rz = 0.0;
  for (int k = 0; k < NCELLS; ++k) {
    z[k] -= z_mean;
    d[k] = z[k];
    rz += r[k] * z[k];
  }
  double res_target = TOL * (1.0 + b_inf);
  double div_target = (scale_div > 0.0) ? (TOL / scale_div) : TOL;
  if (div_target < res_target) res_target = div_target;

  for (int it = 0; it < MAX_CG; ++it) {
    double r_inf = 0.0;
    for (int k = 0; k < NCELLS; ++k) {
      double ar = fabs(r[k]);
      if (ar > r_inf) r_inf = ar;
    }
    if (r_inf <= res_target) break;
    apply_neg_lap(inv_dx2, inv_dy2, d, ad);
    double dad = 0.0;
    for (int k = 0; k < NCELLS; ++k) dad += d[k] * ad[k];
    if (dad <= 0.0) break;
    double alpha = rz / dad;
    double zm = 0.0;
    for (int k = 0; k < NCELLS; ++k) {
      p[k] += alpha * d[k];
      r[k] -= alpha * ad[k];
      z[k] = IS_PERIODIC ? (inv_d_scalar * r[k]) : (inv_diag[k] * r[k]);
      zm += z[k];
    }
    zm *= inv_n;
    double rz_new = 0.0;
    for (int k = 0; k < NCELLS; ++k) {
      z[k] -= zm;
      rz_new += r[k] * z[k];
    }
    if (rz == 0.0) break;
    double beta = rz_new / rz;
    for (int k = 0; k < NCELLS; ++k) d[k] = z[k] + beta * d[k];
    rz = rz_new;
  }
  if (IS_PERIODIC) {
    double mp = 0.0;
    for (int k = 0; k < NCELLS; ++k) mp += p[k];
    mp *= inv_n;
    for (int k = 0; k < NCELLS; ++k) p[k] -= mp;
  } else {
    double p0 = p[0];
    for (int k = 0; k < NCELLS; ++k) p[k] -= p0;
  }
}"""
        mg_decl_main = ""
        mg_free_main = ""
        mg_param_sig = ""
        mg_arg_call_0 = ""
        mg_arg_call_1 = ""
        mg_pass = ""

    code = f"""/* Standalone ISO C99 2D Staggered-MAC RK2 + Jacobi-PCG Navier-Stokes kernel for {adapter.name} ({nx}x{ny}) */
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define NX {nx}
#define NY {ny}
#define NCELLS {n}
#define NU_LEN {nu_len}
#define NV_LEN {nv_len}
#define U_STRIDE {(nx if is_periodic else nx + 1)}
#define IS_PERIODIC {is_periodic}
#define IS_CHANNEL {is_channel}
#define STEPS {steps}
#define MAX_CG {max_cg}

static const double DT = {dt:.17g};
static const double DX = {dx:.17g};
static const double DY = {dy:.17g};
static const double NU = {nu:.17g};
static const double RHO = {rho:.17g};
static const double TOL = {tol:.17g};
static const double SMAG_CS_H2 = {smag_cs_h2:.17g};
static const double U_LID = {u_lid:.17g};
static const double U_IN = {u_in:.17g};
{_c_array_u8("SOLID", solid)}{_c_array_f64("UF_INIT", uf_init)}{_c_array_f64("VF_INIT", vf_init)}
static void enforce_solid_faces(double *uf, double *vf) {{
  if (!HAS_SOLID) return;
  if (IS_PERIODIC) {{
    for (int j = 0; j < NY; ++j) {{
      int row = j * NX;
      int row_m = ((j - 1 + NY) % NY) * NX;
      for (int i = 0; i < NX; ++i) {{
        int k = row + i;
        if (SOLID[k]) {{
          uf[k] = 0.0;
          uf[row + ((i + 1) % NX)] = 0.0;
          vf[k] = 0.0;
          vf[((j + 1) % NY) * NX + i] = 0.0;
        }} else {{
          if (SOLID[row + ((i - 1 + NX) % NX)]) uf[k] = 0.0;
          if (SOLID[row_m + i]) vf[k] = 0.0;
        }}
      }}
    }}
  }} else {{
    for (int j = 0; j < NY; ++j) {{
      int row = j * NX;
      int urow = j * U_STRIDE;
      for (int i = 0; i < NX; ++i) {{
        if (SOLID[row + i]) {{
          uf[urow + i] = 0.0;
          uf[urow + i + 1] = 0.0;
          vf[row + i] = 0.0;
          vf[row + NX + i] = 0.0;
        }}
      }}
    }}
  }}
}}

static void enforce_channel_fringe(double *uf, double *vf) {{
  if (!IS_CHANNEL) return;
  int pad = NX / 16;
  if (pad < 2) pad = 2;
  if (pad > 5) pad = 5;
  for (int j = 0; j < NY; ++j) {{
    int row = j * NX;
    for (int i = 0; i < pad; ++i) {{
      double a = 1.0 - ((double)i / (double)pad);
      uf[row + i] = (1.0 - a) * uf[row + i] + a * U_IN;
      vf[row + i] = (1.0 - a) * vf[row + i];
    }}
    for (int d = 0; d < pad; ++d) {{
      int i = NX - 1 - d;
      double a = 0.65 * (1.0 - ((double)d / (double)pad));
      uf[row + i] = (1.0 - a) * uf[row + i] + a * U_IN;
      vf[row + i] = (1.0 - a) * vf[row + i];
    }}
  }}
}}

static void apply_neg_lap(double inv_dx2, double inv_dy2, const double *x, double *out) {{
  double diag_both = 2.0 * (inv_dx2 + inv_dy2);
  int nx_m1 = NX - 1, ny_m1 = NY - 1;
  if (IS_PERIODIC) {{
    {omp}for (int j = 0; j < NY; ++j) {{
      int row = j * NX;
      int row_m = (j == 0 ? ny_m1 : j - 1) * NX;
      int row_p = (j == ny_m1 ? 0 : j + 1) * NX;
      out[row] = diag_both * x[row] - (x[row + nx_m1] + x[row + 1]) * inv_dx2 - (x[row_m] + x[row_p]) * inv_dy2;
      for (int i = 1; i < nx_m1; ++i) {{
        int k = row + i;
        out[k] = diag_both * x[k] - (x[k - 1] + x[k + 1]) * inv_dx2 - (x[row_m + i] + x[row_p + i]) * inv_dy2;
      }}
      int ke = row + nx_m1;
      out[ke] = diag_both * x[ke] - (x[ke - 1] + x[row]) * inv_dx2 - (x[row_m + nx_m1] + x[row_p + nx_m1]) * inv_dy2;
    }}
  }} else {{
    {omp}for (int j = 0; j < NY; ++j) {{
      int row = j * NX;
      if (j > 0 && j < ny_m1) {{
        int row_m = row - NX, row_p = row + NX;
        out[row] = (x[row] - x[row + 1]) * inv_dx2 + (2.0 * x[row] - x[row_m] - x[row_p]) * inv_dy2;
        for (int i = 1; i < nx_m1; ++i) {{
          int k = row + i;
          out[k] = diag_both * x[k] - (x[k - 1] + x[k + 1]) * inv_dx2 - (x[row_m + i] + x[row_p + i]) * inv_dy2;
        }}
        int ke = row + nx_m1;
        out[ke] = (x[ke] - x[ke - 1]) * inv_dx2 + (2.0 * x[ke] - x[row_m + nx_m1] - x[row_p + nx_m1]) * inv_dy2;
      }} else {{
        for (int i = 0; i < NX; ++i) {{
          int k = row + i;
          double c = x[k], acc = 0.0;
          if (i > 0) acc += (c - x[k - 1]) * inv_dx2;
          if (i < nx_m1) acc += (c - x[k + 1]) * inv_dx2;
          if (j > 0) acc += (c - x[k - NX]) * inv_dy2;
          if (j < ny_m1) acc += (c - x[k + NX]) * inv_dy2;
          out[k] = acc;
        }}
      }}
    }}
  }}
}}

{poisson_block}

static void compute_periodic_cell(int i, int im, int ip, int row, int row_m, int row_p,
                                  double inv_dx, double inv_dy, double inv_dx2, double inv_dy2,
                                  const double *uf, const double *vf, double *ru, double *rv) {{
  double uc = uf[row + i];
  double ue = 0.5 * (uc + uf[row + ip]), uw = 0.5 * (uf[row + im] + uc);
  double un = 0.5 * (uc + uf[row_p + i]), us = 0.5 * (uf[row_m + i] + uc);
  double vn = 0.5 * (vf[row_p + im] + vf[row_p + i]), vs = 0.5 * (vf[row + im] + vf[row + i]);
  double conv = -((ue * ue - uw * uw) * inv_dx + (un * vn - us * vs) * inv_dy);
  double lap = (uf[row + ip] - 2.0 * uc + uf[row + im]) * inv_dx2 + (uf[row_p + i] - 2.0 * uc + uf[row_m + i]) * inv_dy2;
  double nu_u = NU;
  if (SMAG_CS_H2 > 0.0) {{
    double dudx = 0.5 * (uf[row + ip] - uf[row + im]) * inv_dx;
    double dudy = 0.5 * (uf[row_p + i] - uf[row_m + i]) * inv_dy;
    double dvdy = (vn - vs) * inv_dy;
    double dvdx = (0.5 * (vf[row_p + i] + vf[row + i]) - 0.5 * (vf[row_p + im] + vf[row + im])) * inv_dx;
    double sxy = 0.5 * (dudy + dvdx);
    nu_u = NU + SMAG_CS_H2 * sqrt(2.0 * (dudx * dudx + dvdy * dvdy) + 4.0 * sxy * sxy);
  }}
  ru[row + i] = conv + nu_u * lap;

  double vc = vf[row + i];
  double v_n = 0.5 * (vc + vf[row_p + i]), v_s = 0.5 * (vf[row_m + i] + vc);
  double v_e = 0.5 * (vc + vf[row + ip]), v_w = 0.5 * (vf[row + im] + vc);
  double u_e = 0.5 * (uf[row_m + ip] + uf[row + ip]), u_w = 0.5 * (uf[row_m + i] + uf[row + i]);
  double conv_v = -((u_e * v_e - u_w * v_w) * inv_dx + (v_n * v_n - v_s * v_s) * inv_dy);
  double lap_v = (vf[row + ip] - 2.0 * vc + vf[row + im]) * inv_dx2 + (vf[row_p + i] - 2.0 * vc + vf[row_m + i]) * inv_dy2;
  double nu_v = NU;
  if (SMAG_CS_H2 > 0.0) {{
    double dvdx = 0.5 * (vf[row + ip] - vf[row + im]) * inv_dx;
    double dvdy = 0.5 * (vf[row_p + i] - vf[row_m + i]) * inv_dy;
    double dudx = (u_e - u_w) * inv_dx;
    double dudy = (0.5 * (uf[row + ip] + uf[row + i]) - 0.5 * (uf[row_m + ip] + uf[row_m + i])) * inv_dy;
    double sxy = 0.5 * (dudy + dvdx);
    nu_v = NU + SMAG_CS_H2 * sqrt(2.0 * (dudx * dudx + dvdy * dvdy) + 4.0 * sxy * sxy);
  }}
  rv[row + i] = conv_v + nu_v * lap_v;
}}

static void compute_rhs(const double *uf, const double *vf, double *ru, double *rv) {{
  double inv_dx = 1.0 / DX, inv_dy = 1.0 / DY;
  double inv_dx2 = inv_dx * inv_dx, inv_dy2 = inv_dy * inv_dy;
  memset(ru, 0, (size_t)NU_LEN * sizeof(double));
  memset(rv, 0, (size_t)NV_LEN * sizeof(double));
  if (IS_PERIODIC) {{
    int nx_m1 = NX - 1, ny_m1 = NY - 1;
    {omp}for (int j = 0; j < NY; ++j) {{
      int jm = (j == 0 ? ny_m1 : j - 1), jp = (j == ny_m1 ? 0 : j + 1);
      int row = j * NX, row_m = jm * NX, row_p = jp * NX;
      compute_periodic_cell(0, nx_m1, 1, row, row_m, row_p, inv_dx, inv_dy, inv_dx2, inv_dy2, uf, vf, ru, rv);
      for (int i = 1; i < nx_m1; ++i) {{
        compute_periodic_cell(i, i - 1, i + 1, row, row_m, row_p, inv_dx, inv_dy, inv_dx2, inv_dy2, uf, vf, ru, rv);
      }}
      compute_periodic_cell(nx_m1, nx_m1 - 1, 0, row, row_m, row_p, inv_dx, inv_dy, inv_dx2, inv_dy2, uf, vf, ru, rv);
    }}
  }} else {{
    {omp}for (int j = 0; j < NY; ++j) {{
      int urow = j * U_STRIDE;
      for (int i = 1; i < NX; ++i) {{
        double uc = uf[urow + i];
        double u_l = uf[urow + i - 1], u_r = uf[urow + i + 1];
        double u_d = (j > 0) ? uf[urow - U_STRIDE + i] : -uc;
        double u_u = (j + 1 < NY) ? uf[urow + U_STRIDE + i] : (2.0 * U_LID - uc);
        double ue = 0.5 * (uc + u_r), uw = 0.5 * (u_l + uc);
        double un = (j + 1 < NY) ? 0.5 * (uc + u_u) : U_LID;
        double us = (j > 0) ? 0.5 * (u_d + uc) : 0.0;
        double vn = 0.5 * (vf[(j + 1) * NX + i - 1] + vf[(j + 1) * NX + i]);
        double vs = 0.5 * (vf[j * NX + i - 1] + vf[j * NX + i]);
        double conv = -((ue * ue - uw * uw) * inv_dx + (un * vn - us * vs) * inv_dy);
        double lap = (u_r - 2.0 * uc + u_l) * inv_dx2 + (u_u - 2.0 * uc + u_d) * inv_dy2;
        double nu_u = NU;
        if (SMAG_CS_H2 > 0.0) {{
          double dudx = 0.5 * (u_r - u_l) * inv_dx;
          double dudy = 0.5 * (u_u - u_d) * inv_dy;
          double dvdy = (vn - vs) * inv_dy;
          double dvdx = (0.5 * (vf[(j + 1) * NX + i] + vf[j * NX + i]) - 0.5 * (vf[(j + 1) * NX + i - 1] + vf[j * NX + i - 1])) * inv_dx;
          double sxy = 0.5 * (dudy + dvdx);
          nu_u = NU + SMAG_CS_H2 * sqrt(2.0 * (dudx * dudx + dvdy * dvdy) + 4.0 * sxy * sxy);
        }}
        ru[urow + i] = conv + nu_u * lap;
      }}
    }}
    {omp}for (int j = 1; j < NY; ++j) {{
      int vrow = j * NX;
      for (int i = 0; i < NX; ++i) {{
        double vc = vf[vrow + i];
        double v_d = vf[vrow - NX + i], v_u = vf[vrow + NX + i];
        double v_l = (i > 0) ? vf[vrow + i - 1] : -vc;
        double v_r = (i + 1 < NX) ? vf[vrow + i + 1] : -vc;
        double v_n = 0.5 * (vc + v_u), v_s = 0.5 * (v_d + vc);
        double v_e = (i + 1 < NX) ? 0.5 * (vc + v_r) : 0.0;
        double v_w = (i > 0) ? 0.5 * (v_l + vc) : 0.0;
        double u_e = 0.5 * (uf[(j - 1) * U_STRIDE + i + 1] + uf[j * U_STRIDE + i + 1]);
        double u_w = 0.5 * (uf[(j - 1) * U_STRIDE + i] + uf[j * U_STRIDE + i]);
        double conv_v = -((u_e * v_e - u_w * v_w) * inv_dx + (v_n * v_n - v_s * v_s) * inv_dy);
        double lap_v = (v_r - 2.0 * vc + v_l) * inv_dx2 + (v_u - 2.0 * vc + v_d) * inv_dy2;
        double nu_v = NU;
        if (SMAG_CS_H2 > 0.0) {{
          double dvdx = 0.5 * (v_r - v_l) * inv_dx;
          double dvdy = 0.5 * (v_u - v_d) * inv_dy;
          double dudx = (u_e - u_w) * inv_dx;
          double dudy = (0.5 * (uf[j * U_STRIDE + i + 1] + uf[j * U_STRIDE + i]) - 0.5 * (uf[(j - 1) * U_STRIDE + i + 1] + uf[(j - 1) * U_STRIDE + i])) * inv_dy;
          double sxy = 0.5 * (dudy + dvdx);
          nu_v = NU + SMAG_CS_H2 * sqrt(2.0 * (dudx * dudx + dvdy * dvdy) + 4.0 * sxy * sxy);
        }}
        rv[vrow + i] = conv_v + nu_v * lap_v;
      }}
    }}
  }}
}}

static void project(double *uf, double *vf, double *p, double *rhs,
                    double *b, double *r, double *z, double *d, double *ad,
                    const double *inv_diag{mg_param_sig}) {{
  double inv_dx = 1.0 / DX, inv_dy = 1.0 / DY;
  double rho_over_dt = RHO / DT, dt_over_rho = DT / RHO;
  if (IS_PERIODIC) {{
    for (int j = 0; j < NY; ++j) {{
      int jp = (j + 1) % NY, row = j * NX, row_p = jp * NX;
      for (int i = 0; i < NX; ++i) {{
        int ip = (i + 1) % NX;
        double div = (uf[row + ip] - uf[row + i]) * inv_dx + (vf[row_p + i] - vf[row + i]) * inv_dy;
        rhs[row + i] = -rho_over_dt * div;
      }}
    }}
    cg_poisson(dt_over_rho, rhs, p, b, r, z, d, ad, inv_diag{mg_pass});
    for (int j = 0; j < NY; ++j) {{
      int jm = (j - 1 + NY) % NY, row = j * NX, row_m = jm * NX;
      for (int i = 0; i < NX; ++i) {{
        int im = (i - 1 + NX) % NX;
        uf[row + i] -= dt_over_rho * (p[row + i] - p[row + im]) * inv_dx;
        vf[row + i] -= dt_over_rho * (p[row + i] - p[row_m + i]) * inv_dy;
      }}
    }}
  }} else {{
    for (int j = 0; j < NY; ++j) {{ uf[j * U_STRIDE] = 0.0; uf[j * U_STRIDE + NX] = 0.0; }}
    for (int i = 0; i < NX; ++i) {{ vf[i] = 0.0; vf[NY * NX + i] = 0.0; }}
    for (int j = 0; j < NY; ++j) {{
      int urow = j * U_STRIDE, row = j * NX;
      for (int i = 0; i < NX; ++i) {{
        double div = (uf[urow + i + 1] - uf[urow + i]) * inv_dx + (vf[(j + 1) * NX + i] - vf[row + i]) * inv_dy;
        rhs[row + i] = -rho_over_dt * div;
      }}
    }}
    cg_poisson(dt_over_rho, rhs, p, b, r, z, d, ad, inv_diag{mg_pass});
    for (int j = 0; j < NY; ++j) {{
      int urow = j * U_STRIDE, row = j * NX;
      for (int i = 1; i < NX; ++i) uf[urow + i] -= dt_over_rho * (p[row + i] - p[row + i - 1]) * inv_dx;
    }}
    for (int j = 1; j < NY; ++j) {{
      int row = j * NX;
      for (int i = 0; i < NX; ++i) vf[row + i] -= dt_over_rho * (p[row + i] - p[row - NX + i]) * inv_dy;
    }}
  }}
}}

static void compute_vorticity(const double *uf, const double *vf, double *uc, double *vc, double *w) {{
  for (int j = 0; j < NY; ++j) {{
    int row = j * NX;
    if (IS_PERIODIC) {{
      int row_p = ((j + 1) % NY) * NX;
      for (int i = 0; i < NX; ++i) {{
        uc[row + i] = 0.5 * (uf[row + i] + uf[row + ((i + 1) % NX)]);
        vc[row + i] = 0.5 * (vf[row + i] + vf[row_p + i]);
      }}
    }} else {{
      int urow = j * U_STRIDE;
      for (int i = 0; i < NX; ++i) {{
        uc[row + i] = 0.5 * (uf[urow + i] + uf[urow + i + 1]);
        vc[row + i] = 0.5 * (vf[row + i] + vf[row + NX + i]);
      }}
    }}
  }}
  if (HAS_SOLID) {{
    for (int k = 0; k < NCELLS; ++k) if (SOLID[k]) {{ uc[k] = 0.0; vc[k] = 0.0; }}
  }}
  double inv2dx = 0.5 / DX, inv2dy = 0.5 / DY;
  if (IS_PERIODIC) {{
    int nx_m1 = NX - 1, ny_m1 = NY - 1;
    for (int j = 0; j < NY; ++j) {{
      int row = j * NX;
      int row_m = (j == 0 ? ny_m1 : j - 1) * NX;
      int row_p = (j == ny_m1 ? 0 : j + 1) * NX;
      for (int i = 0; i < NX; ++i) {{
        int im = (i == 0 ? nx_m1 : i - 1);
        int ip = (i == nx_m1 ? 0 : i + 1);
        w[row + i] = (vc[row + ip] - vc[row + im]) * inv2dx - (uc[row_p + i] - uc[row_m + i]) * inv2dy;
      }}
    }}
  }} else {{
    for (int j = 0; j < NY; ++j) {{
      int row = j * NX;
      for (int i = 0; i < NX; ++i) {{
        int k = row + i;
        double vl = (i > 0) ? vc[k - 1] : -vc[k];
        double vr = (i + 1 < NX) ? vc[k + 1] : -vc[k];
        double ud = (j > 0) ? uc[k - NX] : -uc[k];
        double uu = (j + 1 < NY) ? uc[k + NX] : (2.0 * U_LID - uc[k]);
        w[k] = (vr - vl) * inv2dx - (uu - ud) * inv2dy;
      }}
    }}
  }}
}}

int main(int argc, char **argv) {{
  const char *snap_path = NULL;
  int stride = 1, dump_ghia = 0;
  for (int a = 1; a < argc; ++a) {{
    if (strcmp(argv[a], "--snapshots") == 0 && a + 1 < argc) snap_path = argv[++a];
    else if (strcmp(argv[a], "--stride") == 0 && a + 1 < argc) stride = atoi(argv[++a]);
    else if (strcmp(argv[a], "--ghia") == 0) dump_ghia = 1;
  }}
  if (stride < 1) stride = 1;

  double *uf = (double *)malloc((size_t)NU_LEN * sizeof(double));
  double *vf = (double *)malloc((size_t)NV_LEN * sizeof(double));
  double *u1 = (double *)malloc((size_t)NU_LEN * sizeof(double));
  double *v1 = (double *)malloc((size_t)NV_LEN * sizeof(double));
  double *ru1 = (double *)malloc((size_t)NU_LEN * sizeof(double));
  double *rv1 = (double *)malloc((size_t)NV_LEN * sizeof(double));
  double *ru2 = (double *)malloc((size_t)NU_LEN * sizeof(double));
  double *rv2 = (double *)malloc((size_t)NV_LEN * sizeof(double));
  double *p = (double *)calloc(NCELLS, sizeof(double));
  double *p1 = (double *)calloc(NCELLS, sizeof(double));
  double *p2 = (double *)calloc(NCELLS, sizeof(double));
  double *rhs = (double *)calloc(NCELLS, sizeof(double));
  double *b = (double *)calloc(NCELLS, sizeof(double));
  double *r = (double *)calloc(NCELLS, sizeof(double));
  double *z = (double *)calloc(NCELLS, sizeof(double));
  double *d = (double *)calloc(NCELLS, sizeof(double));
  double *ad = (double *)calloc(NCELLS, sizeof(double));
  double *inv_diag = (double *)calloc(NCELLS, sizeof(double));
  double *uc = (double *)calloc(NCELLS, sizeof(double));
  double *vc = (double *)calloc(NCELLS, sizeof(double));
  double *w = (double *)calloc(NCELLS, sizeof(double));
{mg_decl_main}
  memcpy(uf, UF_INIT, (size_t)NU_LEN * sizeof(double));
  memcpy(vf, VF_INIT, (size_t)NV_LEN * sizeof(double));
  double inv_dx2 = 1.0 / (DX * DX), inv_dy2 = 1.0 / (DY * DY);
  for (int j = 0; j < NY; ++j) {{
    double dyt = (j > 0 ? inv_dy2 : 0.0) + (j < NY - 1 ? inv_dy2 : 0.0);
    for (int i = 0; i < NX; ++i) {{
      double dg = dyt + (i > 0 ? inv_dx2 : 0.0) + (i < NX - 1 ? inv_dx2 : 0.0);
      inv_diag[j * NX + i] = (dg > 0.0) ? (1.0 / dg) : 0.0;
    }}
  }}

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
      compute_vorticity(uf, vf, uc, vc, w);
      double t0 = 0.0;
      fwrite(&t0, sizeof(double), 1, sf);
      fwrite(w, sizeof(double), NCELLS, sf);
      nframes = 1;
    }}
  }}

  for (int step = 1; step <= STEPS; ++step) {{
    compute_rhs(uf, vf, ru1, rv1);
    for (int k = 0; k < NU_LEN; ++k) u1[k] = uf[k] + DT * ru1[k];
    for (int k = 0; k < NV_LEN; ++k) v1[k] = vf[k] + DT * rv1[k];
    enforce_solid_faces(u1, v1);
    project(u1, v1, p1, rhs, b, r, z, d, ad, inv_diag{mg_arg_call_0});
    enforce_solid_faces(u1, v1);

    compute_rhs(u1, v1, ru2, rv2);
    for (int k = 0; k < NU_LEN; ++k) uf[k] = 0.5 * (uf[k] + u1[k] + DT * ru2[k]);
    for (int k = 0; k < NV_LEN; ++k) vf[k] = 0.5 * (vf[k] + v1[k] + DT * rv2[k]);
    enforce_solid_faces(uf, vf);
    project(uf, vf, p2, rhs, b, r, z, d, ad, inv_diag{mg_arg_call_1});
    enforce_solid_faces(uf, vf);
    enforce_channel_fringe(uf, vf);
    for (int k = 0; k < NCELLS; ++k) p[k] = 0.5 * p1[k] + p2[k];

    if (sf && (step % stride == 0 || step == STEPS)) {{
      compute_vorticity(uf, vf, uc, vc, w);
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

  compute_vorticity(uf, vf, uc, vc, w);
  double u_sq = 0.0, v_sq = 0.0, enst = 0.0;
  for (int k = 0; k < NU_LEN; ++k) u_sq += uf[k] * uf[k];
  for (int k = 0; k < NV_LEN; ++k) v_sq += vf[k] * vf[k];
  for (int k = 0; k < NCELLS; ++k) enst += 0.5 * w[k] * w[k];
  double ke = 0.5 * RHO * DX * DY * (u_sq + v_sq);
  enst *= DX * DY;

  double max_div = 0.0;
  for (int j = 0; j < NY; ++j) {{
    for (int i = 0; i < NX; ++i) {{
      double dv;
      if (IS_PERIODIC) {{
        dv = fabs((uf[j * NX + ((i + 1) % NX)] - uf[j * NX + i]) / DX + (vf[((j + 1) % NY) * NX + i] - vf[j * NX + i]) / DY);
      }} else {{
        dv = fabs((uf[j * U_STRIDE + i + 1] - uf[j * U_STRIDE + i]) / DX + (vf[(j + 1) * NX + i] - vf[j * NX + i]) / DY);
      }}
      if (dv > max_div) max_div = dv;
    }}
  }}

  printf("PES_C99 kind=fluid_box name={adapter.name} steps=%d t=%.15g energy=%.15g metric=%.15g max_div=%.3e\\n",
         STEPS, STEPS * DT, ke, enst, max_div);
  if (dump_ghia && !IS_PERIODIC) {{
    double umin = 1e9, y_umin = 0.0;
    for (int j = 0; j < NY; ++j) {{
      double uval = uf[j * U_STRIDE + NX / 2];
      if (uval < umin) {{ umin = uval; y_umin = (j + 0.5) * DY; }}
      printf("GHIA_U y=%.6f u=%.10f\\n", (j + 0.5) * DY, uval);
    }}
    double vmax = -1e9, vmin = 1e9;
    for (int i = 0; i < NX; ++i) {{
      double vval = vf[(NY / 2) * NX + i];
      if (vval > vmax) vmax = vval;
      if (vval < vmin) vmin = vval;
      printf("GHIA_V x=%.6f v=%.10f\\n", (i + 0.5) * DX, vval);
    }}
    printf("GHIA_SUMMARY u_min=%.10f y_umin=%.6f v_max=%.10f v_min=%.10f max_div=%.3e\\n",
           umin, y_umin, vmax, vmin, max_div);
  }}
{mg_free_main}  free(uf); free(vf); free(u1); free(v1); free(ru1); free(rv1); free(ru2); free(rv2);
  free(p); free(p1); free(p2); free(rhs); free(b); free(r); free(z); free(d); free(ad);
  free(inv_diag); free(uc); free(vc); free(w);
  return 0;
}}
"""
    return EmittedPDEC("fluid_box", adapter.name, method_name, nx, ny, steps, dt, stop_t, code)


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
    return EmittedPDEC(
        "maxwell_fdtd", adapter.name, "yee-fdtd-c99", nx, ny, steps, dt, stop_t, code
    )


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
    mass_v = float(getattr(sol, "mass", getattr(lin, "mass", 1.0)))
    hbar_v = float(getattr(sol, "hbar", getattr(lin, "hbar", 1.0)))
    is_periodic = 1 if getattr(lin, "boundary", "dirichlet") == "periodic" else 0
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
#define IS_PERIODIC {is_periodic}

static const double DT = {dt:.17g};
static const double DX = {dx:.17g};
static const double G_INT = {g_val:.17g};
static const double MASS = {mass_v:.17g};
static const double HBAR = {hbar_v:.17g};
{_c_array_f64("RE_INIT", re_init)}{_c_array_f64("IM_INIT", im_init)}{_c_array_f64("POT_INIT", pot_init)}
static void thomas_solve(double off_i, const double *ip_r, const double *ip_i,
                         const double *up_r, const double *up_i,
                         const double *rr, const double *ri,
                         double *xr, double *xi) {{
  double gr[NX], gi[NX];
  gr[0] = rr[0] * ip_r[0] - ri[0] * ip_i[0];
  gi[0] = rr[0] * ip_i[0] + ri[0] * ip_r[0];
  for (int j = 1; j < NX; ++j) {{
    /* rhs[j] - (i * off_i) * g[j - 1] */
    double tr = rr[j] + off_i * gi[j - 1];
    double ti = ri[j] - off_i * gr[j - 1];
    gr[j] = tr * ip_r[j] - ti * ip_i[j];
    gi[j] = tr * ip_i[j] + ti * ip_r[j];
  }}
  xr[NX - 1] = gr[NX - 1];
  xi[NX - 1] = gi[NX - 1];
  for (int j = NX - 2; j >= 0; --j) {{
    xr[j] = gr[j] - (up_r[j] * xr[j + 1] - up_i[j] * xi[j + 1]);
    xi[j] = gi[j] - (up_r[j] * xi[j + 1] + up_i[j] * xr[j + 1]);
  }}
}}

static void cn_factor(double off_i, const double *orig_d,
                      double *ip_r, double *ip_i, double *up_r, double *up_i,
                      double *qr, double *qi, double *id_r, double *id_i) {{
  double d_r[NX], d_i[NX];
  for (int j = 0; j < NX; ++j) {{ d_r[j] = 1.0; d_i[j] = orig_d[j]; }}
  if (IS_PERIODIC) {{
    d_i[0] = orig_d[0] + off_i;
    d_i[NX - 1] = orig_d[NX - 1] + off_i;
  }}
  double den0 = d_r[0] * d_r[0] + d_i[0] * d_i[0];
  ip_r[0] = d_r[0] / den0; ip_i[0] = -d_i[0] / den0;
  up_r[0] = -off_i * ip_i[0]; up_i[0] = off_i * ip_r[0];
  for (int j = 1; j < NX; ++j) {{
    /* d[j] - (i * off_i) * up[j - 1] */
    double pr = d_r[j] + off_i * up_i[j - 1];
    double pi = d_i[j] - off_i * up_r[j - 1];
    double den = pr * pr + pi * pi;
    ip_r[j] = pr / den; ip_i[j] = -pi / den;
    if (j + 1 < NX) {{
      up_r[j] = -off_i * ip_i[j]; up_i[j] = off_i * ip_r[j];
    }} else {{
      up_r[j] = 0.0; up_i[j] = 0.0;
    }}
  }}
  if (IS_PERIODIC) {{
    double ur[NX], ui[NX];
    memset(ur, 0, sizeof(ur)); memset(ui, 0, sizeof(ui));
    ur[0] = 1.0; ur[NX - 1] = -1.0;
    thomas_solve(off_i, ip_r, ip_i, up_r, up_i, ur, ui, qr, qi);
    double dr = qr[NX - 1] - qr[0], di = qi[NX - 1] - qi[0];
    double den_r = 1.0 - off_i * di, den_i = off_i * dr;
    double d2 = den_r * den_r + den_i * den_i;
    *id_r = den_r / d2; *id_i = -den_i / d2;
  }} else {{
    memset(qr, 0, NX * sizeof(double)); memset(qi, 0, NX * sizeof(double));
    *id_r = 0.0; *id_i = 0.0;
  }}
}}

static void cn_step(double off_i, const double *orig_d,
                    const double *ip_r, const double *ip_i,
                    const double *up_r, const double *up_i,
                    const double *qr, const double *qi, double id_r, double id_i,
                    double *pr, double *pi) {{
  double rhs_r[NX], rhs_i[NX], sol_r[NX], sol_i[NX];
  for (int j = 0; j < NX; ++j) {{
    double lr = (j > 0) ? pr[j - 1] : (IS_PERIODIC ? pr[NX - 1] : 0.0);
    double li = (j > 0) ? pi[j - 1] : (IS_PERIODIC ? pi[NX - 1] : 0.0);
    double ur = (j + 1 < NX) ? pr[j + 1] : (IS_PERIODIC ? pr[0] : 0.0);
    double ui = (j + 1 < NX) ? pi[j + 1] : (IS_PERIODIC ? pi[0] : 0.0);
    double sr = lr + ur, si = li + ui;
    /* (1 - i * orig_d[j]) * psi[j] - (i * off_i) * (left + right) */
    rhs_r[j] = (pr[j] + orig_d[j] * pi[j]) + off_i * si;
    rhs_i[j] = (pi[j] - orig_d[j] * pr[j]) - off_i * sr;
  }}
  thomas_solve(off_i, ip_r, ip_i, up_r, up_i, rhs_r, rhs_i, sol_r, sol_i);
  if (IS_PERIODIC) {{
    double dr = sol_r[NX - 1] - sol_r[0], di = sol_i[NX - 1] - sol_i[0];
    double ar = -off_i * di, ai = off_i * dr;
    double fr = ar * id_r - ai * id_i;
    double fi = ar * id_i + ai * id_r;
    for (int j = 0; j < NX; ++j) {{
      sol_r[j] -= fr * qr[j] - fi * qi[j];
      sol_i[j] -= fr * qi[j] + fi * qr[j];
    }}
  }}
  memcpy(pr, sol_r, NX * sizeof(double));
  memcpy(pi, sol_i, NX * sizeof(double));
}}

static void half_nonlinear(double *pr, double *pi) {{
  if (G_INT == 0.0) return;
  double coef = -0.5 * DT * G_INT / HBAR;
  for (int i = 0; i < NX; ++i) {{
    double r = pr[i], m = pi[i];
    double ang = coef * (r * r + m * m);
    double c = cos(ang), s = sin(ang);
    pr[i] = r * c - m * s;
    pi[i] = r * s + m * c;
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
  double orig_d[NX], ip_r[NX], ip_i[NX], up_r[NX], up_i[NX], qr[NX], qi[NX];
  double id_r = 0.0, id_i = 0.0;
  memcpy(pr, RE_INIT, NX * sizeof(double));
  memcpy(pi, IM_INIT, NX * sizeof(double));

  double kinetic = (HBAR * HBAR) / (2.0 * MASS * DX * DX);
  double tau = DT / (2.0 * HBAR);
  double off_i = -tau * kinetic;
  for (int j = 0; j < NX; ++j) orig_d[j] = tau * (2.0 * kinetic + POT_INIT[j]);
  cn_factor(off_i, orig_d, ip_r, ip_i, up_r, up_i, qr, qi, &id_r, &id_i);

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
    half_nonlinear(pr, pi);
    cn_step(off_i, orig_d, ip_r, ip_i, up_r, up_i, qr, qi, id_r, id_i, pr, pi);
    half_nonlinear(pr, pi);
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
    return EmittedPDEC(
        "gpe_field", adapter.name, "gpe-crank-nicolson-c99", n, 1, steps, dt, stop_t, code
    )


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

    rp_decl = (
        f"static const int ROW_PTR[{len(row_ptr)}] = {{{','.join(str(x) for x in row_ptr)}}};\n"
    )
    ci_decl = (
        f"static const int COL_IDX[{len(col_idx)}] = {{{','.join(str(x) for x in col_idx)}}};\n"
    )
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
{rp_decl}{ci_decl}{_c_array_f64("MAT_VAL", mat_val)}{_c_array_f64("M_LUMPED", m_lumped)}{_c_array_u8("IS_FIXED", is_fixed, emit_has=False)}{_c_array_f64("U_INIT", u_init)}{_c_array_f64("RHS_INIT", rhs_init)}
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
    return EmittedPDEC(
        "fem_domain",
        adapter.name,
        "fem-p1-pcg-c99",
        adapter.nx,
        adapter.ny,
        steps,
        dt,
        stop_t,
        code,
    )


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
            if (
                getattr(src_gs, "kind", "") == "elastic_solid"
                and getattr(dst_gs, "kind", "") == "acoustic_box"
            ):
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
        if (
            kind == "gpe_field"
            and int(getattr(gs, "ny", 1)) == 1
            and int(getattr(gs, "nz", 1)) == 1
        ):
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
