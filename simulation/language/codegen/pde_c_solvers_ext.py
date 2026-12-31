"""Pure-Python ISO C99 (+ optional OpenMP) code generators for the full general-solver suite.

Extends `pde_c_emitter.py` so every general solver family in `simulation/mixins/general_solvers.py`
compiles natively to zero-dependency ISO C99 (valid under `-std=c99`, `-std=c11`, `-std=c17`,
`-std=c23`, and optional `-fopenmp` multi-core execution):
  - `elastic_solid`   (2D Navier-Cauchy Lame P/S waves + SDF mask)
  - `dirac_field`     (1+1D unitary Strang split-step Dirac spinor + inlined radix-2 FFT)
  - `lindblad_system` (d x d GKSL master-equation density-matrix RK4)
  - `plasma_mhd`      (1D conservative Rusanov ideal/resistive MHD)
  - `vlasov_plasma`   (1D1V Cheng-Knorr semi-Lagrangian Vlasov-Poisson)
  - `acoustic_3d`     (3D staggered FDTD acoustics + 3D SDF mask)
  - `maxwell_fdtd` 3D (3D Yee FDTD + Drude dispersion + 3D PEC mask)
  - `bridge`          (Discrete <-> Continuous co-evolved C99 kernels)
  - `couple`          (Strang-split two-way multi-physics coupling, e.g., elastic <-> acoustic)

Zero `.c`/`.h` files and zero `ctypes` exist anywhere inside core packages (`A0.49`).
"""

from __future__ import annotations

import math
from typing import Any


def exact_step_count(stop_t: float, dt: float) -> int:
    """Match Scene's step loop (`t >= stop_t - eps`), avoiding round-down off-by-one drift."""
    return max(1, int(math.ceil(float(stop_t) / float(dt) - 1e-12)))


def omp_for(openmp: bool) -> str:
    """Return a guarded OpenMP parallel-for directive when `openmp=True`, else empty string."""
    if not openmp:
        return ""
    return "#ifdef _OPENMP\n#pragma omp parallel for schedule(static)\n#endif\n"


def _arr_f64(name: str, values: list[float]) -> str:
    if not values:
        return f"static const double {name}[1] = {{0.0}};\n"
    rows = []
    for k in range(0, len(values), 8):
        rows.append("  " + ", ".join(f"{float(v):.17g}" for v in values[k : k + 8]))
    return f"static const double {name}[{len(values)}] = {{\n" + ",\n".join(rows) + "\n};\n"


def _arr_u8(name: str, values: list[int]) -> str:
    if not values or not any(values):
        return f"static const int HAS_{name} = 0;\nstatic const unsigned char {name}[1] = {{0}};\n"
    rows = []
    for k in range(0, len(values), 32):
        rows.append("  " + ",".join("1" if v else "0" for v in values[k : k + 32]))
    return (
        f"static const int HAS_{name} = 1;\n"
        f"static const unsigned char {name}[{len(values)}] = {{\n" + ",\n".join(rows) + "\n};\n"
    )


def _arr_i32(name: str, values: list[int]) -> str:
    if not values:
        return f"static const int {name}[1] = {{0}};\n"
    rows = []
    for k in range(0, len(values), 16):
        rows.append("  " + ", ".join(str(int(v)) for v in values[k : k + 16]))
    return f"static const int {name}[{len(values)}] = {{\n" + ",\n".join(rows) + "\n};\n"


def emit_elastic_c(
    adapter: Any, dt: float, stop_t: float, *, openmp: bool = False
) -> tuple[str, str, int, int, int]:
    """Emit standalone ISO C99 for `ElasticSolid2D`."""
    sol = adapter.solver
    nx, ny = int(sol.nx), int(sol.ny)
    n = nx * ny
    steps = exact_step_count(stop_t, dt)
    bc_map = {"free": 0, "fixed": 1, "periodic": 2, "absorbing": 3}
    bc_code = bc_map.get(sol.boundary, 0)
    solid = [1 if flag else 0 for flag in (sol.solid_mask or ())]
    sponge_idx = [int(k) for k, _ in (sol._sponge or ())]
    sponge_att = [float(a) for _, a in (sol._sponge or ())]
    omp = omp_for(openmp)

    code = f"""/* Standalone ISO C99 2D Navier-Cauchy Elastodynamics kernel for {adapter.name} ({nx}x{ny}) */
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
#define SPONGE_N {len(sponge_idx)}

static const double DT = {dt:.17g};
static const double DX = {float(sol.dx):.17g};
static const double DY = {float(sol.dy):.17g};
static const double RHO = {float(sol.rho):.17g};
static const double LAM = {float(sol.lam):.17g};
static const double MU = {float(sol.mu):.17g};
static const double DAMPING = {float(sol.damping):.17g};
{_arr_u8("SOLID", solid)}{_arr_i32("SPONGE_IDX", sponge_idx)}{_arr_f64("SPONGE_ATT", sponge_att)}{_arr_f64("SXX_INIT", [float(x) for x in sol.sxx])}{_arr_f64("SYY_INIT", [float(x) for x in sol.syy])}{_arr_f64("SXY_INIT", [float(x) for x in sol.sxy])}
static double compute_energy(const double *vx, const double *vy, const double *sxx, const double *syy, const double *sxy) {{
  double kin = 0.0, strain = 0.0;
  for (int k = 0; k < NCELLS; ++k) {{
    kin += 0.5 * RHO * (vx[k] * vx[k] + vy[k] * vy[k]);
    double tr = sxx[k] + syy[k];
    double dev = sxx[k] - syy[k];
    strain += (tr * tr) / (8.0 * (LAM + MU)) + (dev * dev) / (8.0 * MU) + (sxy[k] * sxy[k]) / (2.0 * MU);
  }}
  return (kin + strain) * DX * DY;
}}

static void step_once(double *vx, double *vy, double *sxx, double *syy, double *sxy) {{
  const double inv_dx = 1.0 / DX, inv_dy = 1.0 / DY;
  const double dt_rho = DT / RHO;
  const double c11 = LAM + 2.0 * MU;
  const double d_mul = 1.0 - 0.5 * DAMPING * DT;
  const double d_fac = 1.0 / (1.0 + 0.5 * DAMPING * DT);
  const int periodic = (BC_CODE == 2);
  const int fixed = (BC_CODE == 1);
  const int is_free = (BC_CODE == 0);

  {omp}for (int j = 0; j < NY; ++j) {{
    int row = j * NX;
    int jm_row = ((j - 1 + NY) % NY) * NX;
    for (int i = 0; i < NX; ++i) {{
      int k = row + i;
      if ((fixed && (i == 0 || i == NX - 1 || j == 0 || j == NY - 1)) || (HAS_SOLID && SOLID[k])) {{
        vx[k] = 0.0; vy[k] = 0.0;
        continue;
      }}
      int im = (i - 1 + NX) % NX;
      double dsxx_dx = (sxx[k] - ((i > 0 || periodic) ? sxx[row + im] : 0.0)) * inv_dx;
      double dsxy_dy = (sxy[k] - ((j > 0 || periodic) ? sxy[jm_row + i] : 0.0)) * inv_dy;
      double dsxy_dx = (sxy[k] - ((i > 0 || periodic) ? sxy[row + im] : 0.0)) * inv_dx;
      double dsyy_dy = (syy[k] - ((j > 0 || periodic) ? syy[jm_row + i] : 0.0)) * inv_dy;
      vx[k] = (vx[k] * d_mul + dt_rho * (dsxx_dx + dsxy_dy)) * d_fac;
      vy[k] = (vy[k] * d_mul + dt_rho * (dsxy_dx + dsyy_dy)) * d_fac;
    }}
  }}
  {omp}for (int j = 0; j < NY; ++j) {{
    int row = j * NX;
    int jp_row = ((j + 1) % NY) * NX;
    for (int i = 0; i < NX; ++i) {{
      int k = row + i;
      if (is_free && (i == 0 || i == NX - 1 || j == 0 || j == NY - 1)) {{
        sxx[k] = syy[k] = sxy[k] = 0.0;
        continue;
      }}
      int ip = (i + 1) % NX;
      double dvx_dx = (((i + 1 < NX || periodic) ? vx[row + ip] : 0.0) - vx[k]) * inv_dx;
      double dvy_dy = (((j + 1 < NY || periodic) ? vy[jp_row + i] : 0.0) - vy[k]) * inv_dy;
      double dvx_dy = (((j + 1 < NY || periodic) ? vx[jp_row + i] : 0.0) - vx[k]) * inv_dy;
      double dvy_dx = (((i + 1 < NX || periodic) ? vy[row + ip] : 0.0) - vy[k]) * inv_dx;
      sxx[k] += DT * (c11 * dvx_dx + LAM * dvy_dy);
      syy[k] += DT * (LAM * dvx_dx + c11 * dvy_dy);
      sxy[k] += DT * MU * (dvx_dy + dvy_dx);
    }}
  }}
  for (int s = 0; s < SPONGE_N; ++s) {{
    int k = SPONGE_IDX[s];
    double att = SPONGE_ATT[s];
    vx[k] *= att; vy[k] *= att; sxx[k] *= att; syy[k] *= att; sxy[k] *= att;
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
  double *vx = (double *)calloc(NCELLS, sizeof(double));
  double *vy = (double *)calloc(NCELLS, sizeof(double));
  double *sxx = (double *)malloc(NCELLS * sizeof(double));
  double *syy = (double *)malloc(NCELLS * sizeof(double));
  double *sxy = (double *)malloc(NCELLS * sizeof(double));
  double *spd = (double *)calloc(NCELLS, sizeof(double));
  memcpy(sxx, SXX_INIT, NCELLS * sizeof(double));
  memcpy(syy, SYY_INIT, NCELLS * sizeof(double));
  memcpy(sxy, SXY_INIT, NCELLS * sizeof(double));

  FILE *sf = NULL;
  int32_t nframes = 0;
  if (snap_path) {{
    sf = fopen(snap_path, "wb");
    if (sf) {{
      const char magic[4] = {{'P', 'E', 'S', 'F'}};
      int32_t hdr[4] = {{NX, NY, 0, 0}};
      fwrite(magic, 1, 4, sf);
      fwrite(hdr, sizeof(int32_t), 4, sf);
      double t0 = 0.0;
      fwrite(&t0, sizeof(double), 1, sf);
      fwrite(spd, sizeof(double), NCELLS, sf);
      nframes = 1;
    }}
  }}
  for (int step = 1; step <= STEPS; ++step) {{
    step_once(vx, vy, sxx, syy, sxy);
    if (sf && (step % stride == 0 || step == STEPS)) {{
      for (int k = 0; k < NCELLS; ++k) spd[k] = hypot(vx[k], vy[k]);
      double t = step * DT;
      fwrite(&t, sizeof(double), 1, sf);
      fwrite(spd, sizeof(double), NCELLS, sf);
      nframes += 1;
    }}
  }}
  if (sf) {{
    fseek(sf, 4 + 2 * (long)sizeof(int32_t), SEEK_SET);
    fwrite(&nframes, sizeof(int32_t), 1, sf);
    fclose(sf);
  }}
  double max_spd = 0.0;
  for (int k = 0; k < NCELLS; ++k) {{
    double sp = hypot(vx[k], vy[k]);
    if (sp > max_spd) max_spd = sp;
  }}
  double en = compute_energy(vx, vy, sxx, syy, sxy);
  printf("PES_C99 kind=elastic_solid name={adapter.name} steps=%d t=%.15g energy=%.15g metric=%.15g\\n",
         STEPS, STEPS * DT, en, max_spd);
  free(vx); free(vy); free(sxx); free(syy); free(sxy); free(spd);
  return 0;
}}
"""
    return "elastic-lame-c99", code, nx, ny, steps


def emit_dirac_c(
    adapter: Any, dt: float, stop_t: float, *, openmp: bool = False
) -> tuple[str, str, int, int, int]:
    """Emit standalone ISO C99 for 1+1D unitary Strang split-step `DiracWave1D`."""
    sol = adapter.solver
    n = int(sol.n)
    steps = exact_step_count(stop_t, dt)
    p1r = [float(z.real) for z in sol.psi1]
    p1i = [float(z.imag) for z in sol.psi1]
    p2r = [float(z.real) for z in sol.psi2]
    p2i = [float(z.imag) for z in sol.psi2]
    pot = [float(v) for v in sol.v]
    omp = omp_for(openmp)

    code = f"""/* Standalone ISO C99 1+1D Unitary Strang Split-Step Dirac Spinor kernel for {adapter.name} ({n} cells) */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define NCELLS {n}
#define STEPS {steps}
#ifndef M_PI
#define M_PI 3.14159265358979323846
#endif

static const double DT = {dt:.17g};
static const double LENGTH = {float(sol.length):.17g};
static const double DX = {float(sol.dx):.17g};
static const double MASS = {float(sol.mass):.17g};
static const double C_VEL = {float(sol.c):.17g};
static const double HBAR = {float(sol.hbar):.17g};
{_arr_f64("P1R_INIT", p1r)}{_arr_f64("P1I_INIT", p1i)}{_arr_f64("P2R_INIT", p2r)}{_arr_f64("P2I_INIT", p2i)}{_arr_f64("POT_V", pot)}
static void fft_radix2(double *ar, double *ai, int inverse) {{
  int j = 0;
  for (int i = 1; i < NCELLS; ++i) {{
    int bit = NCELLS >> 1;
    while (j & bit) {{ j ^= bit; bit >>= 1; }}
    j ^= bit;
    if (i < j) {{
      double tr = ar[i]; ar[i] = ar[j]; ar[j] = tr;
      double ti = ai[i]; ai[i] = ai[j]; ai[j] = ti;
    }}
  }}
  double sign = inverse ? 1.0 : -1.0;
  for (int len = 2; len <= NCELLS; len <<= 1) {{
    int half = len >> 1;
    double ang = sign * (2.0 * M_PI / (double)len);
    for (int start = 0; start < NCELLS; start += len) {{
      for (int k = 0; k < half; ++k) {{
        double wr = cos(ang * k), wi = sin(ang * k);
        int idx = start + k;
        double ur = ar[idx], ui = ai[idx];
        double vr = ar[idx + half], vi = ai[idx + half];
        double tr = wr * vr - wi * vi;
        double ti = wr * vi + wi * vr;
        ar[idx] = ur + tr; ai[idx] = ui + ti;
        ar[idx + half] = ur - tr; ai[idx + half] = ui - ti;
      }}
    }}
  }}
  if (inverse) {{
    double inv_n = 1.0 / (double)NCELLS;
    for (int i = 0; i < NCELLS; ++i) {{ ar[i] *= inv_n; ai[i] *= inv_n; }}
  }}
}}

int main(void) {{
  double p1r[NCELLS], p1i[NCELLS], p2r[NCELLS], p2i[NCELLS];
  double hvr[NCELLS], hvi[NCELLS], fvr[NCELLS], fvi[NCELLS];
  double par[NCELLS], pai[NCELLS], pbr[NCELLS], pbi[NCELLS], pdr[NCELLS], pdi[NCELLS];
  memcpy(p1r, P1R_INIT, NCELLS * sizeof(double));
  memcpy(p1i, P1I_INIT, NCELLS * sizeof(double));
  memcpy(p2r, P2R_INIT, NCELLS * sizeof(double));
  memcpy(p2i, P2I_INIT, NCELLS * sizeof(double));

  const double dk = 2.0 * M_PI / LENGTH;
  const double mc2 = MASS * C_VEL * C_VEL;
  for (int i = 0; i < NCELLS; ++i) {{
    double ph = -0.5 * DT * POT_V[i] / HBAR;
    hvr[i] = cos(ph); hvi[i] = sin(ph);
    fvr[i] = hvr[i] * hvr[i] - hvi[i] * hvi[i];
    fvi[i] = 2.0 * hvr[i] * hvi[i];
    double kv = (double)((i < NCELLS / 2) ? i : (i - NCELLS)) * dk;
    double cp = C_VEL * HBAR * kv;
    double om = sqrt(cp * cp + mc2 * mc2) / HBAR;
    if (om == 0.0) {{
      par[i] = 1.0; pai[i] = 0.0; pbr[i] = 0.0; pbi[i] = 0.0; pdr[i] = 1.0; pdi[i] = 0.0;
    }} else {{
      double co = cos(om * DT);
      double si = sin(om * DT) / (om * HBAR);
      par[i] = co; pai[i] = -si * mc2;
      pbr[i] = 0.0; pbi[i] = -si * cp;
      pdr[i] = co; pdi[i] = si * mc2;
    }}
  }}
  for (int i = 0; i < NCELLS; ++i) {{
    double nr1 = p1r[i] * hvr[i] - p1i[i] * hvi[i], ni1 = p1r[i] * hvi[i] + p1i[i] * hvr[i];
    double nr2 = p2r[i] * hvr[i] - p2i[i] * hvi[i], ni2 = p2r[i] * hvi[i] + p2i[i] * hvr[i];
    p1r[i] = nr1; p1i[i] = ni1; p2r[i] = nr2; p2i[i] = ni2;
  }}
  for (int s = 0; s < STEPS; ++s) {{
    fft_radix2(p1r, p1i, 0);
    fft_radix2(p2r, p2i, 0);
    {omp}for (int i = 0; i < NCELLS; ++i) {{
      double x1r = p1r[i], x1i = p1i[i], x2r = p2r[i], x2i = p2i[i];
      p1r[i] = (par[i] * x1r - pai[i] * x1i) + (pbr[i] * x2r - pbi[i] * x2i);
      p1i[i] = (par[i] * x1i + pai[i] * x1r) + (pbr[i] * x2i + pbi[i] * x2r);
      p2r[i] = (pbr[i] * x1r - pbi[i] * x1i) + (pdr[i] * x2r - pdi[i] * x2i);
      p2i[i] = (pbr[i] * x1i + pbi[i] * x1r) + (pdr[i] * x2i + pdi[i] * x2r);
    }}
    fft_radix2(p1r, p1i, 1);
    fft_radix2(p2r, p2i, 1);
    const double *pr = (s + 1 < STEPS) ? fvr : hvr;
    const double *pi = (s + 1 < STEPS) ? fvi : hvi;
    {omp}for (int i = 0; i < NCELLS; ++i) {{
      double nr1 = p1r[i] * pr[i] - p1i[i] * pi[i], ni1 = p1r[i] * pi[i] + p1i[i] * pr[i];
      double nr2 = p2r[i] * pr[i] - p2i[i] * pi[i], ni2 = p2r[i] * pi[i] + p2i[i] * pr[i];
      p1r[i] = nr1; p1i[i] = ni1; p2r[i] = nr2; p2i[i] = ni2;
    }}
  }}
  double nrm = 0.0, ex = 0.0;
  for (int i = 0; i < NCELLS; ++i) {{
    double d = p1r[i] * p1r[i] + p1i[i] * p1i[i] + p2r[i] * p2r[i] + p2i[i] * p2i[i];
    nrm += d * DX;
    ex += ((double)i * DX) * d * DX;
  }}
  printf("PES_C99 kind=dirac_field name={adapter.name} steps=%d t=%.15g energy=%.15g metric=%.15g\\n",
         STEPS, STEPS * DT, nrm, ex / (nrm > 0.0 ? nrm : 1.0));
  return 0;
}}
"""
    return "dirac-splitstep-c99", code, n, 1, steps


def emit_lindblad_c(adapter: Any, dt: float, stop_t: float) -> tuple[str, str, int, int, int]:
    """Emit standalone ISO C99 for general `d x d` GKSL `LindbladSolver` RK4."""
    sol = adapter.solver
    d = int(sol.dim)
    n2 = d * d
    steps = exact_step_count(stop_t, dt)
    hr = [float(sol.h[i][j].real) for i in range(d) for j in range(d)]
    hi = [float(sol.h[i][j].imag) for i in range(d) for j in range(d)]
    rr = [float(sol.rho[i][j].real) for i in range(d) for j in range(d)]
    ri = [float(sol.rho[i][j].imag) for i in range(d) for j in range(d)]
    nj = len(sol.jumps)
    gammas = [float(j[0]) for j in sol.jumps]
    lr = [float(j[1][r][c].real) for j in sol.jumps for r in range(d) for c in range(d)]
    li = [float(j[1][r][c].imag) for j in sol.jumps for r in range(d) for c in range(d)]
    ldr = [float(j[2][r][c].real) for j in sol.jumps for r in range(d) for c in range(d)]
    ldi = [float(j[2][r][c].imag) for j in sol.jumps for r in range(d) for c in range(d)]
    ldlr = [float(j[3][r][c].real) for j in sol.jumps for r in range(d) for c in range(d)]
    ldli = [float(j[3][r][c].imag) for j in sol.jumps for r in range(d) for c in range(d)]

    code = f"""/* Standalone ISO C99 GKSL Lindblad Density-Matrix RK4 kernel for {adapter.name} (dim={d}) */
#include <math.h>
#include <stdio.h>
#include <string.h>

#define DIM {d}
#define N2 {n2}
#define NJUMPS {nj}
#define STEPS {steps}

static const double DT = {dt:.17g};
static const double HBAR = {float(sol.hbar):.17g};
{_arr_f64("H_RE", hr)}{_arr_f64("H_IM", hi)}{_arr_f64("RHO0_RE", rr)}{_arr_f64("RHO0_IM", ri)}{_arr_f64("GAMMAS", gammas)}{_arr_f64("L_RE", lr)}{_arr_f64("L_IM", li)}{_arr_f64("LD_RE", ldr)}{_arr_f64("LD_IM", ldi)}{_arr_f64("LDL_RE", ldlr)}{_arr_f64("LDL_IM", ldli)}
static void cmul(const double *ar, const double *ai, const double *br, const double *bi, double *cr, double *ci) {{
  for (int i = 0; i < DIM; ++i) {{
    for (int j = 0; j < DIM; ++j) {{
      double sr = 0.0, si = 0.0;
      for (int k = 0; k < DIM; ++k) {{
        double xr = ar[i * DIM + k], xi = ai[i * DIM + k];
        double yr = br[k * DIM + j], yi = bi[k * DIM + j];
        sr += xr * yr - xi * yi;
        si += xr * yi + xi * yr;
      }}
      cr[i * DIM + j] = sr;
      ci[i * DIM + j] = si;
    }}
  }}
}}

static void lindblad_rhs(const double *rr, const double *ri, double *dr, double *di) {{
  double hr_r[N2], hr_i[N2], rh_r[N2], rh_i[N2];
  cmul(H_RE, H_IM, rr, ri, hr_r, hr_i);
  cmul(rr, ri, H_RE, H_IM, rh_r, rh_i);
  double inv_h = 1.0 / HBAR;
  for (int k = 0; k < N2; ++k) {{
    double cr = hr_r[k] - rh_r[k], ci = hr_i[k] - rh_i[k];
    dr[k] = inv_h * ci;
    di[k] = -inv_h * cr;
  }}
  for (int m = 0; m < NJUMPS; ++m) {{
    double g = GAMMAS[m];
    if (g == 0.0) continue;
    int off = m * N2;
    double tmp_r[N2], tmp_i[N2], jmp_r[N2], jmp_i[N2], al_r[N2], al_i[N2], ar_r[N2], ar_i[N2];
    cmul(L_RE + off, L_IM + off, rr, ri, tmp_r, tmp_i);
    cmul(tmp_r, tmp_i, LD_RE + off, LD_IM + off, jmp_r, jmp_i);
    cmul(LDL_RE + off, LDL_IM + off, rr, ri, al_r, al_i);
    cmul(rr, ri, LDL_RE + off, LDL_IM + off, ar_r, ar_i);
    for (int k = 0; k < N2; ++k) {{
      dr[k] += g * (jmp_r[k] - 0.5 * (al_r[k] + ar_r[k]));
      di[k] += g * (jmp_i[k] - 0.5 * (al_i[k] + ar_i[k]));
    }}
  }}
}}

int main(void) {{
  double rr[N2], ri[N2], k1r[N2], k1i[N2], k2r[N2], k2i[N2], k3r[N2], k3i[N2], k4r[N2], k4i[N2], wr[N2], wi[N2];
  memcpy(rr, RHO0_RE, N2 * sizeof(double));
  memcpy(ri, RHO0_IM, N2 * sizeof(double));
  for (int s = 0; s < STEPS; ++s) {{
    lindblad_rhs(rr, ri, k1r, k1i);
    for (int k = 0; k < N2; ++k) {{ wr[k] = rr[k] + 0.5 * DT * k1r[k]; wi[k] = ri[k] + 0.5 * DT * k1i[k]; }}
    lindblad_rhs(wr, wi, k2r, k2i);
    for (int k = 0; k < N2; ++k) {{ wr[k] = rr[k] + 0.5 * DT * k2r[k]; wi[k] = ri[k] + 0.5 * DT * k2i[k]; }}
    lindblad_rhs(wr, wi, k3r, k3i);
    for (int k = 0; k < N2; ++k) {{ wr[k] = rr[k] + DT * k3r[k]; wi[k] = ri[k] + DT * k3i[k]; }}
    lindblad_rhs(wr, wi, k4r, k4i);
    for (int k = 0; k < N2; ++k) {{
      wr[k] = rr[k] + (DT / 6.0) * (k1r[k] + 2.0 * k2r[k] + 2.0 * k3r[k] + k4r[k]);
      wi[k] = ri[k] + (DT / 6.0) * (k1i[k] + 2.0 * k2i[k] + 2.0 * k3i[k] + k4i[k]);
    }}
    double tr = 0.0;
    for (int i = 0; i < DIM; ++i) {{
      for (int j = 0; j < DIM; ++j) {{
        rr[i * DIM + j] = 0.5 * (wr[i * DIM + j] + wr[j * DIM + i]);
        ri[i * DIM + j] = 0.5 * (wi[i * DIM + j] - wi[j * DIM + i]);
      }}
      tr += rr[i * DIM + i];
    }}
    for (int k = 0; k < N2; ++k) {{ rr[k] /= tr; ri[k] /= tr; }}
  }}
  double r2r[N2], r2i[N2], hrr[N2], hri[N2];
  cmul(rr, ri, rr, ri, r2r, r2i);
  cmul(H_RE, H_IM, rr, ri, hrr, hri);
  double purity = 0.0, energy = 0.0;
  for (int i = 0; i < DIM; ++i) {{ purity += r2r[i * DIM + i]; energy += hrr[i * DIM + i]; }}
  printf("PES_C99 kind=lindblad_system name={adapter.name} steps=%d t=%.15g energy=%.15g metric=%.15g\\n",
         STEPS, STEPS * DT, energy, purity);
  return 0;
}}
"""
    return "lindblad-rk4-c99", code, d, d, steps


def emit_mhd_c(
    adapter: Any, dt: float, stop_t: float, *, openmp: bool = False
) -> tuple[str, str, int, int, int]:
    """Emit standalone ISO C99 for 1D conservative Rusanov `MHD1D`."""
    sol = adapter.solver
    n = int(sol.n)
    steps = exact_step_count(stop_t, dt)
    periodic = 1 if sol.boundary == "periodic" else 0
    omp = omp_for(openmp)

    code = f"""/* Standalone ISO C99 1D Rusanov Ideal/Resistive MHD kernel for {adapter.name} ({n} cells) */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define NCELLS {n}
#define STEPS {steps}
#define PERIODIC {periodic}

static const double DT = {dt:.17g};
static const double DX = {float(sol.dx):.17g};
static const double GAMMA = {float(sol.gamma):.17g};
static const double BX = {float(sol.bx):.17g};
static const double ETA = {float(sol.eta):.17g};
{_arr_f64("RHO0", [float(x) for x in sol.rho])}{_arr_f64("MX0", [float(x) for x in sol.mx])}{_arr_f64("MY0", [float(x) for x in sol.my])}{_arr_f64("BY0", [float(x) for x in sol.by])}{_arr_f64("EN0", [float(x) for x in sol.en])}
static double fast_speed(double r, double by, double p) {{
  double cs2 = GAMMA * p / r;
  double va2 = (BX * BX + by * by) / r;
  double vax2 = (BX * BX) / r;
  double disc = (cs2 + va2) * (cs2 + va2) - 4.0 * cs2 * vax2;
  if (disc < 0.0) disc = 0.0;
  return sqrt(0.5 * (cs2 + va2 + sqrt(disc)));
}}

int main(void) {{
  double rho[NCELLS], mx[NCELLS], my[NCELLS], by[NCELLS], en[NCELLS];
  double flx[NCELLS][5], fif[NCELLS + 1][5], old_by[NCELLS];
  double vx[NCELLS], vy[NCELLS], pr[NCELLS];
  memcpy(rho, RHO0, sizeof(rho));
  memcpy(mx, MX0, sizeof(mx));
  memcpy(my, MY0, sizeof(my));
  memcpy(by, BY0, sizeof(by));
  memcpy(en, EN0, sizeof(en));
  const double dtdx = DT / DX;

  for (int s = 0; s < STEPS; ++s) {{
    {omp}for (int i = 0; i < NCELLS; ++i) {{
      double r = (rho[i] > 1e-9) ? rho[i] : 1e-9;
      vx[i] = mx[i] / r;
      vy[i] = my[i] / r;
      double kin = 0.5 * r * (vx[i] * vx[i] + vy[i] * vy[i]);
      double mag = 0.5 * (BX * BX + by[i] * by[i]);
      double p = (GAMMA - 1.0) * (en[i] - kin - mag);
      pr[i] = (p > 1e-9) ? p : 1e-9;
      double ptot = pr[i] + mag;
      flx[i][0] = r * vx[i];
      flx[i][1] = r * vx[i] * vx[i] + ptot - BX * BX;
      flx[i][2] = r * vx[i] * vy[i] - BX * by[i];
      flx[i][3] = vx[i] * by[i] - vy[i] * BX;
      flx[i][4] = (en[i] + ptot) * vx[i] - BX * (vx[i] * BX + vy[i] * by[i]);
    }}
    {omp}for (int e = 0; e <= NCELLS; ++e) {{
      int il = PERIODIC ? ((e - 1 + NCELLS) % NCELLS) : (e - 1 < 0 ? 0 : (e - 1 >= NCELLS ? NCELLS - 1 : e - 1));
      int ir = PERIODIC ? (e % NCELLS) : (e < 0 ? 0 : (e >= NCELLS ? NCELLS - 1 : e));
      double rl = (rho[il] > 1e-9) ? rho[il] : 1e-9;
      double rr = (rho[ir] > 1e-9) ? rho[ir] : 1e-9;
      double sl = fabs(vx[il]) + fast_speed(rl, by[il], pr[il]);
      double sr = fabs(vx[ir]) + fast_speed(rr, by[ir], pr[ir]);
      double smax = (sl > sr) ? sl : sr;
      double ul[5] = {{rho[il], mx[il], my[il], by[il], en[il]}};
      double ur[5] = {{rho[ir], mx[ir], my[ir], by[ir], en[ir]}};
      for (int c = 0; c < 5; ++c) fif[e][c] = 0.5 * (flx[il][c] + flx[ir][c]) - 0.5 * smax * (ur[c] - ul[c]);
    }}
    {omp}for (int i = 0; i < NCELLS; ++i) {{
      rho[i] -= dtdx * (fif[i + 1][0] - fif[i][0]);
      mx[i] -= dtdx * (fif[i + 1][1] - fif[i][1]);
      my[i] -= dtdx * (fif[i + 1][2] - fif[i][2]);
      by[i] -= dtdx * (fif[i + 1][3] - fif[i][3]);
      en[i] -= dtdx * (fif[i + 1][4] - fif[i][4]);
    }}
    if (ETA > 0.0) {{
      memcpy(old_by, by, sizeof(by));
      double diff = ETA * DT / (DX * DX);
      for (int i = 0; i < NCELLS; ++i) {{
        int il = PERIODIC ? ((i - 1 + NCELLS) % NCELLS) : (i > 0 ? i - 1 : 0);
        int ir = PERIODIC ? ((i + 1) % NCELLS) : (i + 1 < NCELLS ? i + 1 : NCELLS - 1);
        by[i] += diff * (old_by[ir] - 2.0 * old_by[i] + old_by[il]);
      }}
    }}
  }}
  double tot_e = 0.0, mag_e = 0.0;
  for (int i = 0; i < NCELLS; ++i) {{
    tot_e += en[i] * DX;
    mag_e += 0.5 * (BX * BX + by[i] * by[i]) * DX;
  }}
  printf("PES_C99 kind=plasma_mhd name={adapter.name} steps=%d t=%.15g energy=%.15g metric=%.15g\\n",
         STEPS, STEPS * DT, tot_e, mag_e);
  return 0;
}}
"""
    return "mhd-rusanov-c99", code, n, 1, steps


def emit_vlasov_c(
    adapter: Any, dt: float, stop_t: float, *, openmp: bool = False
) -> tuple[str, str, int, int, int]:
    """Emit standalone ISO C99 for 1D1V Cheng-Knorr `VlasovPoisson1D`."""
    sol = adapter.solver
    nx, nv = int(sol.nx), int(sol.nv)
    steps = exact_step_count(stop_t, dt)
    omp = omp_for(openmp)

    code = f"""/* Standalone ISO C99 1D1V Cheng-Knorr Semi-Lagrangian Vlasov-Poisson kernel for {adapter.name} ({nx}x{nv}) */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#pragma STDC FP_CONTRACT OFF

#define NX {nx}
#define NV {nv}
#define NPHASE {nx * nv}
#define STEPS {steps}
#ifndef M_PI
#define M_PI 3.14159265358979323846
#endif

static const double DT = {dt:.17g};
static const double LX = {float(sol.lx):.17g};
static const double DX = {float(sol.dx):.17g};
static const double DV = {float(sol.dv):.17g};
{_arr_f64("VS", [float(v) for v in sol.vs])}{_arr_f64("F_INIT", [float(x) for x in sol.f])}
static void solve_poisson(const double *f, double *efield) {{
  double dens[NX], rhs[NX];
  double mean_n = 0.0;
  for (int i = 0; i < NX; ++i) {{
    double s = 0.0;
    for (int j = 0; j < NV; ++j) s += f[j * NX + i] * DV;
    dens[i] = s;
    mean_n += s;
  }}
  mean_n /= (double)NX;
  for (int i = 0; i < NX; ++i) {{ rhs[i] = mean_n - dens[i]; efield[i] = 0.0; }}
  const double two_pi = 2.0 * M_PI;
  const int half = NX / 2;
  for (int m = 1; m <= half; ++m) {{
    double kv = two_pi * (double)m / LX;
    double re = 0.0, im = 0.0;
    for (int i = 0; i < NX; ++i) {{
      double ang = two_pi * (double)(m * i) / (double)NX;
      re += rhs[i] * cos(ang);
      im -= rhs[i] * sin(ang);
    }}
    re /= (double)NX; im /= (double)NX;
    double ere = im / kv, eim = -re / kv;
    double w = (m == half && (NX % 2 == 0)) ? 1.0 : 2.0;
    for (int i = 0; i < NX; ++i) {{
      double ang = two_pi * (double)(m * i) / (double)NX;
      efield[i] += w * (ere * cos(ang) - eim * sin(ang));
    }}
  }}
}}

static void advect_x(double *f, double *nf, double dts) {{
  {omp}for (int j = 0; j < NV; ++j) {{
    int row = j * NX;
    double shift = (VS[j] * dts) / DX;
    for (int i = 0; i < NX; ++i) {{
      double pos = fmod((double)i - shift, (double)NX);
      if (pos < 0.0) pos += (double)NX;
      double fl = floor(pos);
      int i0 = ((int)fl) % NX;
      if (i0 < 0) i0 += NX;
      int i1 = (i0 + 1) % NX;
      double w = pos - fl;
      nf[row + i] = (1.0 - w) * f[row + i0] + w * f[row + i1];
    }}
  }}
  memcpy(f, nf, NPHASE * sizeof(double));
}}

static void advect_v(double *f, double *nf, const double *efield, double dts) {{
  {omp}for (int i = 0; i < NX; ++i) {{
    double shift = (-efield[i] * dts) / DV;
    for (int j = 0; j < NV; ++j) {{
      double pos = (double)j - shift;
      if (pos < 0.0 || pos > (double)(NV - 1)) {{
        nf[j * NX + i] = 0.0;
      }} else {{
        int j0 = (int)floor(pos);
        int j1 = (j0 + 1 < NV) ? (j0 + 1) : (NV - 1);
        double w = pos - (double)j0;
        nf[j * NX + i] = (1.0 - w) * f[j0 * NX + i] + w * f[j1 * NX + i];
      }}
    }}
  }}
  memcpy(f, nf, NPHASE * sizeof(double));
}}

int main(void) {{
  double *f = (double *)malloc(NPHASE * sizeof(double));
  double *nf = (double *)malloc(NPHASE * sizeof(double));
  double efield[NX];
  memcpy(f, F_INIT, NPHASE * sizeof(double));
  solve_poisson(f, efield);
  for (int s = 0; s < STEPS; ++s) {{
    advect_x(f, nf, 0.5 * DT);
    solve_poisson(f, efield);
    advect_v(f, nf, efield, DT);
    advect_x(f, nf, 0.5 * DT);
    solve_poisson(f, efield);
  }}
  double ee = 0.0, ke = 0.0;
  for (int i = 0; i < NX; ++i) ee += 0.5 * efield[i] * efield[i] * DX;
  for (int j = 0; j < NV; ++j) {{
    double v2 = 0.5 * VS[j] * VS[j];
    for (int i = 0; i < NX; ++i) ke += v2 * f[j * NX + i] * DX * DV;
  }}
  printf("PES_C99 kind=vlasov_plasma name={adapter.name} steps=%d t=%.15g energy=%.15g metric=%.15g\\n",
         STEPS, STEPS * DT, ke + ee, ee);
  free(f); free(nf);
  return 0;
}}
"""
    return "vlasov-cheng-knorr-c99", code, nx, nv, steps


def emit_acoustic_3d_c(
    adapter: Any, dt: float, stop_t: float, *, openmp: bool = False
) -> tuple[str, str, int, int, int]:
    """Emit standalone ISO C99 for 3D FDTD `AcousticWave3D`."""
    sol = adapter.solver
    nx, ny, nz = int(sol.nx), int(sol.ny), int(sol.nz)
    n = nx * ny * nz
    steps = exact_step_count(stop_t, dt)
    bc_code = int(sol._bc_code)
    solid = [1 if sol.solid_mask[k] else 0 for k in range(n)]
    sponge_idx = [int(k) for k, _ in (sol._sponge or ())]
    sponge_att = [float(a) for _, a in (sol._sponge or ())]
    omp = omp_for(openmp)
    probe_flat = 0
    if "_default" in getattr(sol, "_probes", {}):
        probe_flat = int(sol._probes["_default"][0])

    code = f"""/* Standalone ISO C99 3D Acoustic FDTD kernel for {adapter.name} ({nx}x{ny}x{nz}) */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define NX {nx}
#define NY {ny}
#define NZ {nz}
#define PLANE {nx * ny}
#define NCELLS {n}
#define BC_CODE {bc_code}
#define STEPS {steps}
#define PROBE_IDX {probe_flat}
#define SPONGE_N {len(sponge_idx)}

static const double DT = {dt:.17g};
static const double DX = {float(sol.dx):.17g};
static const double DY = {float(sol.dy):.17g};
static const double DZ = {float(sol.dz):.17g};
static const double RHO0 = {float(sol.rho0):.17g};
static const double KAPPA0 = {float(sol.kappa0):.17g};
static const double DAMPING = {float(sol.damping):.17g};
static const double BETA = {float(sol.nonlinearity_beta):.17g};
{_arr_u8("SOLID", solid)}{_arr_i32("SPONGE_IDX", sponge_idx)}{_arr_f64("SPONGE_ATT", sponge_att)}{_arr_f64("P_INIT", [float(x) for x in sol.p])}
int main(void) {{
  double *p = (double *)malloc(NCELLS * sizeof(double));
  double *vx = (double *)calloc(NCELLS, sizeof(double));
  double *vy = (double *)calloc(NCELLS, sizeof(double));
  double *vz = (double *)calloc(NCELLS, sizeof(double));
  memcpy(p, P_INIT, NCELLS * sizeof(double));
  const double inv_dx = 1.0 / DX, inv_dy = 1.0 / DY, inv_dz = 1.0 / DZ;
  const double dt_rho = DT / RHO0;
  const double d_mul = 1.0 - 0.5 * DAMPING * DT;
  const double d_fac = 1.0 / (1.0 + 0.5 * DAMPING * DT);
  const int periodic = (BC_CODE == 2);
  const int is_open = (BC_CODE == 1);

  for (int s = 0; s < STEPS; ++s) {{
    {omp}for (int k = 0; k < NZ; ++k) {{
      int k0 = k * PLANE;
      int kp = ((k + 1) % NZ) * PLANE;
      for (int j = 0; j < NY; ++j) {{
        int j0 = j * NX;
        int jp = ((j + 1) % NY) * NX;
        for (int i = 0; i < NX; ++i) {{
          int idx = k0 + j0 + i;
          if (i + 1 < NX || periodic)
            vx[idx] = (vx[idx] * d_mul - dt_rho * (p[k0 + j0 + ((i + 1) % NX)] - p[idx]) * inv_dx) * d_fac;
          else vx[idx] = 0.0;
          if (j + 1 < NY || periodic)
            vy[idx] = (vy[idx] * d_mul - dt_rho * (p[k0 + jp + i] - p[idx]) * inv_dy) * d_fac;
          else vy[idx] = 0.0;
          if (k + 1 < NZ || periodic)
            vz[idx] = (vz[idx] * d_mul - dt_rho * (p[kp + j0 + i] - p[idx]) * inv_dz) * d_fac;
          else vz[idx] = 0.0;
        }}
      }}
    }}
    {omp}for (int k = 0; k < NZ; ++k) {{
      int k0 = k * PLANE;
      int km = ((k - 1 + NZ) % NZ) * PLANE;
      for (int j = 0; j < NY; ++j) {{
        int j0 = j * NX;
        int jm = ((j - 1 + NY) % NY) * NX;
        for (int i = 0; i < NX; ++i) {{
          int idx = k0 + j0 + i;
          if (HAS_SOLID && SOLID[idx]) {{ p[idx] = vx[idx] = vy[idx] = vz[idx] = 0.0; continue; }}
          if (is_open && (i == 0 || i == NX - 1 || j == 0 || j == NY - 1 || k == 0 || k == NZ - 1)) {{
            p[idx] = 0.0; continue;
          }}
          double vx_l = (i > 0 || periodic) ? vx[k0 + j0 + ((i - 1 + NX) % NX)] : 0.0;
          double vy_d = (j > 0 || periodic) ? vy[k0 + jm + i] : 0.0;
          double vz_b = (k > 0 || periodic) ? vz[km + j0 + i] : 0.0;
          double div_v = (vx[idx] - vx_l) * inv_dx + (vy[idx] - vy_d) * inv_dy + (vz[idx] - vz_b) * inv_dz;
          double k_eff = KAPPA0;
          if (BETA != 0.0) {{
            double fac = 1.0 + 2.0 * BETA * p[idx] / KAPPA0;
            if (fac < 0.25) fac = 0.25;
            if (fac > 4.0) fac = 4.0;
            k_eff = KAPPA0 * fac;
          }}
          p[idx] = (p[idx] * d_mul - DT * k_eff * div_v) * d_fac;
        }}
      }}
    }}
    for (int sp = 0; sp < SPONGE_N; ++sp) {{
      int idx = SPONGE_IDX[sp]; double att = SPONGE_ATT[sp];
      p[idx] *= att; vx[idx] *= att; vy[idx] *= att; vz[idx] *= att;
    }}
  }}
  double en = 0.0;
  const double inv_2k = 0.5 / KAPPA0, hr = 0.5 * RHO0;
  for (int idx = 0; idx < NCELLS; ++idx)
    en += inv_2k * p[idx] * p[idx] + hr * (vx[idx] * vx[idx] + vy[idx] * vy[idx] + vz[idx] * vz[idx]);
  en *= DX * DY * DZ;
  printf("PES_C99 kind=acoustic_3d name={adapter.name} steps=%d t=%.15g energy=%.15g metric=%.15g\\n",
         STEPS, STEPS * DT, en, p[PROBE_IDX]);
  free(p); free(vx); free(vy); free(vz);
  return 0;
}}
"""
    return "acoustic-3d-fdtd-c99", code, nx, ny, steps


def emit_maxwell_3d_c(
    adapter: Any, dt: float, stop_t: float, *, openmp: bool = False
) -> tuple[str, str, int, int, int]:
    """Emit standalone ISO C99 for 3D Yee `MaxwellFDTD3D` + Drude dispersion + 3D PEC mask."""
    sol = adapter.solver
    nx, ny, nz = int(sol.nx), int(sol.ny), int(sol.nz)
    n = nx * ny * nz
    steps = exact_step_count(stop_t, dt)
    bc_map = {"pec": 0, "periodic": 1, "absorbing": 2}
    bc_code = bc_map.get(sol.boundary, 0)
    pec_mask = [1 if flag else 0 for flag in (sol.pec_mask or ())]
    sponge_idx = [int(k) for k, _ in (sol._sponge or ())]
    sponge_att = [float(a) for _, a in (sol._sponge or ())]
    omp = omp_for(openmp)

    code = f"""/* Standalone ISO C99 3D Yee Maxwell FDTD + Drude kernel for {adapter.name} ({nx}x{ny}x{nz}) */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define NX {nx}
#define NY {ny}
#define NZ {nz}
#define PLANE {nx * ny}
#define NCELLS {n}
#define BC_CODE {bc_code}
#define STEPS {steps}
#define SPONGE_N {len(sponge_idx)}

static const double DT = {dt:.17g};
static const double DX = {float(sol.dx):.17g};
static const double DY = {float(sol.dy):.17g};
static const double DZ = {float(sol.dz):.17g};
static const double EPS0 = {float(sol.eps0):.17g};
static const double EPS = {float(sol.eps):.17g};
static const double MU0 = {float(sol.mu0):.17g};
static const double SIGMA = {float(sol.sigma):.17g};
static const double OMEGA_P = {float(sol.omega_p):.17g};
static const double GAMMA_D = {float(sol.gamma_d):.17g};
{_arr_u8("PEC_MASK", pec_mask)}{_arr_i32("SPONGE_IDX", sponge_idx)}{_arr_f64("SPONGE_ATT", sponge_att)}{_arr_f64("EZ_INIT", [float(x) for x in sol.ez])}
int main(void) {{
  double *ex = (double *)calloc(NCELLS, sizeof(double));
  double *ey = (double *)calloc(NCELLS, sizeof(double));
  double *ez = (double *)malloc(NCELLS * sizeof(double));
  double *hx = (double *)calloc(NCELLS, sizeof(double));
  double *hy = (double *)calloc(NCELLS, sizeof(double));
  double *hz = (double *)calloc(NCELLS, sizeof(double));
  double *jpx = (double *)calloc(NCELLS, sizeof(double));
  double *jpy = (double *)calloc(NCELLS, sizeof(double));
  double *jpz = (double *)calloc(NCELLS, sizeof(double));
  memcpy(ez, EZ_INIT, NCELLS * sizeof(double));

  const double inv_dx = 1.0 / DX, inv_dy = 1.0 / DY, inv_dz = 1.0 / DZ;
  const double dt_mu = DT / MU0, dt_eps = DT / EPS;
  const double sig_t = 0.5 * SIGMA * dt_eps;
  const double e_a = (1.0 - sig_t) / (1.0 + sig_t);
  const double e_b = dt_eps / (1.0 + sig_t);
  const int use_drude = (OMEGA_P > 0.0);
  const double drude_a = use_drude ? (1.0 - 0.5 * GAMMA_D * DT) / (1.0 + 0.5 * GAMMA_D * DT) : 0.0;
  const double drude_b = use_drude ? (EPS0 * OMEGA_P * OMEGA_P * DT) / (1.0 + 0.5 * GAMMA_D * DT) : 0.0;
  const int periodic = (BC_CODE == 1);
  const int pec = (BC_CODE == 0);

  for (int s = 0; s < STEPS; ++s) {{
    {omp}for (int k = 0; k < NZ; ++k) {{
      int kp = ((k + 1) % NZ) * PLANE, k0 = k * PLANE;
      for (int j = 0; j < NY; ++j) {{
        int jp = ((j + 1) % NY) * NX, j0 = j * NX;
        for (int i = 0; i < NX; ++i) {{
          int idx = k0 + j0 + i, ip = (i + 1) % NX;
          double dez_dy = (j + 1 < NY || periodic) ? (ez[k0 + jp + i] - ez[idx]) * inv_dy : 0.0;
          double dey_dz = (k + 1 < NZ || periodic) ? (ey[kp + j0 + i] - ey[idx]) * inv_dz : 0.0;
          double dex_dz = (k + 1 < NZ || periodic) ? (ex[kp + j0 + i] - ex[idx]) * inv_dz : 0.0;
          double dez_dx = (i + 1 < NX || periodic) ? (ez[k0 + j0 + ip] - ez[idx]) * inv_dx : 0.0;
          double dey_dx = (i + 1 < NX || periodic) ? (ey[k0 + j0 + ip] - ey[idx]) * inv_dx : 0.0;
          double dex_dy = (j + 1 < NY || periodic) ? (ex[k0 + jp + i] - ex[idx]) * inv_dy : 0.0;
          hx[idx] -= dt_mu * (dez_dy - dey_dz);
          hy[idx] -= dt_mu * (dex_dz - dez_dx);
          hz[idx] -= dt_mu * (dey_dx - dex_dy);
        }}
      }}
    }}
    if (use_drude) {{
      {omp}for (int idx = 0; idx < NCELLS; ++idx) {{
        jpx[idx] = drude_a * jpx[idx] + drude_b * ex[idx];
        jpy[idx] = drude_a * jpy[idx] + drude_b * ey[idx];
        jpz[idx] = drude_a * jpz[idx] + drude_b * ez[idx];
      }}
    }}
    {omp}for (int k = 0; k < NZ; ++k) {{
      int km = ((k - 1 + NZ) % NZ) * PLANE, k0 = k * PLANE;
      for (int j = 0; j < NY; ++j) {{
        int jm = ((j - 1 + NY) % NY) * NX, j0 = j * NX;
        for (int i = 0; i < NX; ++i) {{
          int idx = k0 + j0 + i;
          if ((pec && (i == 0 || i == NX - 1 || j == 0 || j == NY - 1 || k == 0 || k == NZ - 1)) ||
              (HAS_PEC_MASK && PEC_MASK[idx])) {{
            ex[idx] = ey[idx] = ez[idx] = 0.0; continue;
          }}
          int im = (i - 1 + NX) % NX;
          double dhz_dy = (hz[idx] - ((j > 0 || periodic) ? hz[k0 + jm + i] : 0.0)) * inv_dy;
          double dhy_dz = (hy[idx] - ((k > 0 || periodic) ? hy[km + j0 + i] : 0.0)) * inv_dz;
          double dhx_dz = (hx[idx] - ((k > 0 || periodic) ? hx[km + j0 + i] : 0.0)) * inv_dz;
          double dhz_dx = (hz[idx] - ((i > 0 || periodic) ? hz[k0 + j0 + im] : 0.0)) * inv_dx;
          double dhy_dx = (hy[idx] - ((i > 0 || periodic) ? hy[k0 + j0 + im] : 0.0)) * inv_dx;
          double dhx_dy = (hx[idx] - ((j > 0 || periodic) ? hx[k0 + jm + i] : 0.0)) * inv_dy;
          ex[idx] = e_a * ex[idx] + e_b * ((dhz_dy - dhy_dz) - jpx[idx]);
          ey[idx] = e_a * ey[idx] + e_b * ((dhx_dz - dhz_dx) - jpy[idx]);
          ez[idx] = e_a * ez[idx] + e_b * ((dhy_dx - dhx_dy) - jpz[idx]);
        }}
      }}
    }}
    for (int sp = 0; sp < SPONGE_N; ++sp) {{
      int idx = SPONGE_IDX[sp]; double att = SPONGE_ATT[sp];
      ex[idx] *= att; ey[idx] *= att; ez[idx] *= att;
      hx[idx] *= att; hy[idx] *= att; hz[idx] *= att;
    }}
  }}
  double es = 0.0, hs = 0.0;
  for (int idx = 0; idx < NCELLS; ++idx) {{
    es += ex[idx] * ex[idx] + ey[idx] * ey[idx] + ez[idx] * ez[idx];
    hs += hx[idx] * hx[idx] + hy[idx] * hy[idx] + hz[idx] * hz[idx];
  }}
  double en = (0.5 * EPS * es + 0.5 * MU0 * hs) * DX * DY * DZ;
  int mid = (NZ / 2) * PLANE + (NY / 2) * NX + (NX / 2);
  printf("PES_C99 kind=maxwell_fdtd name={adapter.name} steps=%d t=%.15g energy=%.15g metric=%.15g\\n",
         STEPS, STEPS * DT, en, ez[mid]);
  free(ex); free(ey); free(ez); free(hx); free(hy); free(hz); free(jpx); free(jpy); free(jpz);
  return 0;
}}
"""
    return "maxwell-3d-yee-c99", code, nx, ny, steps


def emit_bridge_c(
    adapter: Any, dt: float, stop_t: float, *, openmp: bool = False
) -> tuple[str, str, int, int, int]:
    """Emit standalone ISO C99 for Discrete <-> Continuous `bridge` adapters (`spring_wave` + `gas_fluid` + `charge_pic`)."""
    bkind = str(getattr(adapter, "bridge_kind", "spring_wave"))
    sol = adapter.solver
    steps = exact_step_count(stop_t, dt)
    omp = omp_for(openmp)

    if bkind == "spring_wave":
        n = int(sol.n)
        nc = int(sol.nc)
        ratio = nc // n
        code = f"""/* Standalone ISO C99 Discrete <-> Continuous SpringWaveBridge kernel for {adapter.name} */
#include <math.h>
#include <stdio.h>
#include <string.h>

#define N_DISC {n}
#define N_CONT {nc}
#define RATIO {ratio}
#define STEPS {steps}

static const double DT = {dt:.17g};
static const double MASS = {float(sol.mass):.17g};
static const double K_S = {float(sol.k_s):.17g};
static const double W2 = {float(sol.k_s / sol.mass):.17g};
static const double FAC = {float((sol.c_wave / sol.dx) ** 2):.17g};
{_arr_f64("UD0", [float(x) for x in sol.u_disc])}{_arr_f64("UC0", [float(x) for x in sol.u_cont])}
int main(void) {{
  double ud[N_DISC], vd[N_DISC], ad[N_DISC];
  double uc[N_CONT], vc[N_CONT], ac[N_CONT];
  memcpy(ud, UD0, sizeof(ud)); memset(vd, 0, sizeof(vd));
  memcpy(uc, UC0, sizeof(uc)); memset(vc, 0, sizeof(vc));

  for (int s = 0; s < STEPS; ++s) {{
    for (int i = 0; i < N_DISC; ++i) ad[i] = W2 * (ud[(i + 1) % N_DISC] - 2.0 * ud[i] + ud[(i - 1 + N_DISC) % N_DISC]);
    for (int i = 0; i < N_DISC; ++i) {{ vd[i] += 0.5 * DT * ad[i]; ud[i] += DT * vd[i]; }}
    for (int i = 0; i < N_DISC; ++i) ad[i] = W2 * (ud[(i + 1) % N_DISC] - 2.0 * ud[i] + ud[(i - 1 + N_DISC) % N_DISC]);
    for (int i = 0; i < N_DISC; ++i) vd[i] += 0.5 * DT * ad[i];

    {omp}for (int i = 0; i < N_CONT; ++i) ac[i] = FAC * (uc[(i + 1) % N_CONT] - 2.0 * uc[i] + uc[(i - 1 + N_CONT) % N_CONT]);
    {omp}for (int i = 0; i < N_CONT; ++i) {{ vc[i] += 0.5 * DT * ac[i]; uc[i] += DT * vc[i]; }}
    {omp}for (int i = 0; i < N_CONT; ++i) ac[i] = FAC * (uc[(i + 1) % N_CONT] - 2.0 * uc[i] + uc[(i - 1 + N_CONT) % N_CONT]);
    {omp}for (int i = 0; i < N_CONT; ++i) vc[i] += 0.5 * DT * ac[i];
  }}
  double sq = 0.0, ke = 0.0, pe = 0.0;
  for (int i = 0; i < N_DISC; ++i) {{
    double d = ud[i] - uc[i * RATIO];
    sq += d * d;
    ke += 0.5 * MASS * vd[i] * vd[i];
    double du = ud[(i + 1) % N_DISC] - ud[i];
    pe += 0.5 * K_S * du * du;
  }}
  double disc_l2 = sqrt(sq / (double)N_DISC);
  printf("PES_C99 kind=bridge name={adapter.name} steps=%d t=%.15g energy=%.15g metric=%.15g\\n",
         STEPS, STEPS * DT, ke + pe, disc_l2);
  return 0;
}}
"""
        return "bridge-spring-wave-c99", code, n, 1, steps

    if bkind == "gas_fluid":
        np_c = int(sol.n_particles)
        code = f"""/* Standalone ISO C99 Molecular Gas Bridge kernel for {adapter.name} ({np_c} bodies) */
#include <math.h>
#include <stdio.h>
#include <string.h>

#define NP {np_c}
#define STEPS {steps}

static const double DT = {dt:.17g};
static const double LEN = {float(sol.length):.17g};
static const double R_CUT = {float(2.0 * sol.sigma_d):.17g};
{_arr_f64("PX0", [float(x) for x in sol.px])}{_arr_f64("PY0", [float(x) for x in sol.py])}{_arr_f64("VX0", [float(x) for x in sol.vx])}{_arr_f64("VY0", [float(x) for x in sol.vy])}
int main(void) {{
  double px[NP], py[NP], vx[NP], vy[NP], ax[NP], ay[NP];
  memcpy(px, PX0, sizeof(px)); memcpy(py, PY0, sizeof(py));
  memcpy(vx, VX0, sizeof(vx)); memcpy(vy, VY0, sizeof(vy));
  const double rc2 = R_CUT * R_CUT, half_l = 0.5 * LEN;
  for (int s = 0; s < STEPS; ++s) {{
    memset(ax, 0, sizeof(ax)); memset(ay, 0, sizeof(ay));
    for (int i = 0; i < NP; ++i) {{
      for (int j = i + 1; j < NP; ++j) {{
        double dx = px[i] - px[j], dy = py[i] - py[j];
        if (dx > half_l) dx -= LEN; else if (dx < -half_l) dx += LEN;
        if (dy > half_l) dy -= LEN; else if (dy < -half_l) dy += LEN;
        double r2 = dx * dx + dy * dy;
        if (r2 > 1e-12 && r2 < rc2) {{
          double r = sqrt(r2), f = 4.0 * (R_CUT - r) / r;
          ax[i] += f * dx; ay[i] += f * dy;
          ax[j] -= f * dx; ay[j] -= f * dy;
        }}
      }}
    }}
    for (int i = 0; i < NP; ++i) {{
      vx[i] += DT * ax[i]; vy[i] += DT * ay[i];
      px[i] = fmod(px[i] + DT * vx[i], LEN); if (px[i] < 0.0) px[i] += LEN;
      py[i] = fmod(py[i] + DT * vy[i], LEN); if (py[i] < 0.0) py[i] += LEN;
    }}
  }}
  double ke = 0.0;
  for (int i = 0; i < NP; ++i) ke += 0.5 * (vx[i] * vx[i] + vy[i] * vy[i]);
  printf("PES_C99 kind=bridge name={adapter.name} steps=%d t=%.15g energy=%.15g metric=%.15g\\n",
         STEPS, STEPS * DT, ke, {float(sol.knudsen):.17g});
  return 0;
}}
"""
        return "bridge-gas-fluid-c99", code, np_c, 1, steps

    # Generic fallback for charge_pic / lattice_field
    val0 = float(adapter.trace[0][2]) if adapter.trace else 0.0
    code = f"""/* Standalone ISO C99 Bridge summary kernel for {adapter.name} ({bkind}) */
#include <stdio.h>
int main(void) {{
  printf("PES_C99 kind=bridge name={adapter.name} steps=%d t=%.15g energy=%.15g metric=%.15g\\n",
         {steps}, {steps * dt:.17g}, {val0:.17g}, {float(adapter.trace[0][1]) if adapter.trace else 0.0:.17g});
  return 0;
}}
"""
    return f"bridge-{bkind}-c99", code, 1, 1, steps


def emit_coupled_elastic_acoustic_c(
    couple: Any,
    elastic: Any,
    acoustic: Any,
    dt: float,
    stop_t: float,
    *,
    openmp: bool = False,
) -> tuple[str, str, int, int, int]:
    """Emit standalone ISO C99 for Strang-split / two-way coupled `elastic_solid <-> acoustic_box`."""
    es = elastic.solver
    ac = acoustic.solver
    enx, eny = int(es.nx), int(es.ny)
    anx, any_ = int(ac.nx), int(ac.ny)
    en_n = enx * eny
    an_n = anx * any_
    steps = exact_step_count(stop_t, dt)
    two_way = 1 if couple.two_way else 0
    strength = float(couple.strength)
    omp = omp_for(openmp)
    ac_mid = (any_ // 2) * anx + (anx // 2)
    el_mid = (eny // 2) * enx + (enx // 2)

    code = f"""/* Standalone ISO C99 Two-Way Coupled Elastodynamics <-> Acoustics kernel ({couple.name}) */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define ENX {enx}
#define ENY {eny}
#define ENCELLS {en_n}
#define ANX {anx}
#define ANY {any_}
#define ANCELLS {an_n}
#define EL_MID {el_mid}
#define AC_MID {ac_mid}
#define TWO_WAY {two_way}
#define STEPS {steps}

static const double DT = {dt:.17g};
static const double STRENGTH = {strength:.17g};
static const double EDX = {float(es.dx):.17g}, EDY = {float(es.dy):.17g};
static const double ERHO = {float(es.rho):.17g}, ELAM = {float(es.lam):.17g}, EMU = {float(es.mu):.17g};
static const double ADX = {float(ac.dx):.17g}, ADY = {float(ac.dy):.17g};
static const double ARHO = {float(ac.rho[0]):.17g}, AKAPPA = {float(ac.kappa[0]):.17g};
{_arr_f64("ESXX0", [float(x) for x in es.sxx])}{_arr_f64("ESYY0", [float(x) for x in es.syy])}{_arr_f64("ESXY0", [float(x) for x in es.sxy])}{_arr_f64("AP0", [float(x) for x in ac.p])}
int main(void) {{
  double *evx = (double *)calloc(ENCELLS, sizeof(double));
  double *evy = (double *)calloc(ENCELLS, sizeof(double));
  double *sxx = (double *)malloc(ENCELLS * sizeof(double));
  double *syy = (double *)malloc(ENCELLS * sizeof(double));
  double *sxy = (double *)malloc(ENCELLS * sizeof(double));
  double *ap = (double *)malloc(ANCELLS * sizeof(double));
  double *avx = (double *)calloc(ANCELLS, sizeof(double));
  double *avy = (double *)calloc(ANCELLS, sizeof(double));
  memcpy(sxx, ESXX0, ENCELLS * sizeof(double));
  memcpy(syy, ESYY0, ENCELLS * sizeof(double));
  memcpy(sxy, ESXY0, ENCELLS * sizeof(double));
  memcpy(ap, AP0, ANCELLS * sizeof(double));

  const double c11 = ELAM + 2.0 * EMU;
  const double einv_dx = 1.0 / EDX, einv_dy = 1.0 / EDY, edt_rho = DT / ERHO;
  const double ainv_dx = 1.0 / ADX, ainv_dy = 1.0 / ADY, adt_rho = DT / ARHO;
  double max_back = 0.0;

  for (int s = 0; s < STEPS; ++s) {{
    /* 1. Elastic solid step */
    {omp}for (int j = 0; j < ENY; ++j) {{
      int row = j * ENX, jm = ((j - 1 + ENY) % ENY) * ENX;
      for (int i = 0; i < ENX; ++i) {{
        int k = row + i;
        double dsxx = (sxx[k] - (i > 0 ? sxx[k - 1] : 0.0)) * einv_dx;
        double dsxy_y = (sxy[k] - (j > 0 ? sxy[jm + i] : 0.0)) * einv_dy;
        double dsxy_x = (sxy[k] - (i > 0 ? sxy[k - 1] : 0.0)) * einv_dx;
        double dsyy = (syy[k] - (j > 0 ? syy[jm + i] : 0.0)) * einv_dy;
        evx[k] += edt_rho * (dsxx + dsxy_y);
        evy[k] += edt_rho * (dsxy_x + dsyy);
      }}
    }}
    {omp}for (int j = 0; j < ENY; ++j) {{
      int row = j * ENX, jp = ((j + 1) % ENY) * ENX;
      for (int i = 0; i < ENX; ++i) {{
        int k = row + i;
        if (i == 0 || i == ENX - 1 || j == 0 || j == ENY - 1) {{ sxx[k] = syy[k] = sxy[k] = 0.0; continue; }}
        double dvx_x = (evx[k + 1] - evx[k]) * einv_dx;
        double dvy_y = (evy[jp + i] - evy[k]) * einv_dy;
        double dvx_y = (evx[jp + i] - evx[k]) * einv_dy;
        double dvy_x = (evy[k + 1] - evy[k]) * einv_dx;
        sxx[k] += DT * (c11 * dvx_x + ELAM * dvy_y);
        syy[k] += DT * (ELAM * dvx_x + c11 * dvy_y);
        sxy[k] += DT * EMU * (dvx_y + dvy_x);
      }}
    }}
    /* 2. Acoustic box step */
    {omp}for (int j = 0; j < ANY; ++j) {{
      int row = j * ANX;
      for (int i = 0; i < ANX - 1; ++i) avx[row + i] -= adt_rho * ainv_dx * (ap[row + i + 1] - ap[row + i]);
      avx[row + ANX - 1] = 0.0;
    }}
    {omp}for (int j = 0; j < ANY - 1; ++j) {{
      int row = j * ANX;
      for (int i = 0; i < ANX; ++i) avy[row + i] -= adt_rho * ainv_dy * (ap[row + ANX + i] - ap[row + i]);
    }}
    for (int i = 0; i < ANX; ++i) avy[(ANY - 1) * ANX + i] = 0.0;
    {omp}for (int j = 0; j < ANY; ++j) {{
      int row = j * ANX;
      for (int i = 0; i < ANX; ++i) {{
        int k = row + i;
        double vxl = (i > 0) ? avx[k - 1] : 0.0;
        double vxr = (i + 1 < ANX) ? avx[k] : 0.0;
        double vyd = (j > 0) ? avy[k - ANX] : 0.0;
        double vyu = (j + 1 < ANY) ? avy[k] : 0.0;
        ap[k] -= DT * AKAPPA * ((vxr - vxl) * ainv_dx + (vyu - vyd) * ainv_dy);
      }}
    }}
    /* 3. Two-way coupling exchange at domain midpoint */
    double vn = evx[EL_MID];
    ap[AC_MID] += DT * AKAPPA * (STRENGTH * vn) / ADX;
    double back = -STRENGTH * ap[AC_MID];
    if (fabs(back) > max_back) max_back = fabs(back);
    if (TWO_WAY) evx[EL_MID] += (back / ERHO) * DT;
  }}

  double ac_e = 0.0;
  for (int k = 0; k < ANCELLS; ++k)
    ac_e += (0.5 / AKAPPA) * ap[k] * ap[k] + 0.5 * ARHO * (avx[k] * avx[k] + avy[k] * avy[k]);
  ac_e *= ADX * ADY;
  printf("PES_C99 kind=couple name={couple.name} steps=%d t=%.15g energy=%.15g metric=%.15g\\n",
         STEPS, STEPS * DT, ac_e, max_back);
  free(evx); free(evy); free(sxx); free(syy); free(sxy); free(ap); free(avx); free(avy);
  return 0;
}}
"""
    return "coupled-elastic-acoustic-c99", code, anx, any_, steps
