"""Pure-Python ISO C99 + OpenMP code generators for 3D turbulent and compressible reacting CFD.

Emits standalone zero-dependency ISO C99 sources (`-std=c99 -Wall -Wextra` with zero warnings)
matching `FluidProjection3D` and `CompressibleReacting3D` step for step. All periodic wraparound
uses explicit branch selection to avoid Apple Clang `-O3` modulo vectorization bugs.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import shutil
import struct
import subprocess
from typing import Any


@dataclass(frozen=True)
class EmittedC993D:
    """Container holding emitted 3D ISO C99 + OpenMP source text and kernel metadata."""

    name: str
    solver_kind: str
    source_code: str
    nx: int
    ny: int
    nz: int
    steps: int


def _c_f64_arr(name: str, values: list[float]) -> str:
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


def detect_openmp_flags(compiler: str = "clang") -> list[str]:
    """Return compiler/linker flags enabling OpenMP, auto-detecting Homebrew libomp on macOS."""
    brew_omp = Path("/opt/homebrew/opt/libomp")
    if brew_omp.exists():
        inc = brew_omp / "include"
        lib = brew_omp / "lib"
        if "clang" in Path(compiler).name:
            return [
                "-Xpreprocessor",
                "-fopenmp",
                f"-I{inc}",
                f"-L{lib}",
                "-lomp",
            ]
        return ["-fopenmp", f"-I{inc}", f"-L{lib}", "-lomp"]
    return ["-fopenmp"]


def compile_c99_3d(
    emitted: EmittedC993D,
    work_dir: str | Path,
    *,
    compiler: str | None = None,
    openmp: bool = True,
    opt_level: str = "-O3",
) -> Path:
    """Compile an emitted 3D C99 source file and verify zero warnings."""
    cc = compiler or shutil.which("clang") or shutil.which("gcc")
    if cc is None:
        raise RuntimeError("no C99 compiler (clang/gcc) found on PATH")
    out_dir = Path(work_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    from simulation.language.codegen._c_common import safe_stem

    stem = safe_stem(emitted.name)
    src_path = out_dir / f"{stem}.c"
    bin_path = out_dir / stem
    src_path.write_text(emitted.source_code, encoding="utf-8")

    cmd = [cc, opt_level, "-std=c99", "-fno-fast-math", "-ffp-contract=off", "-Wall", "-Wextra", str(src_path), "-o", str(bin_path), "-lm"]
    if openmp:
        cmd.extend(detect_openmp_flags(cc))
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(
            f"C99 compilation failed (rc={proc.returncode}):\nCMD: {' '.join(cmd)}\n{proc.stderr}"
        )
    if proc.stderr.strip():
        raise RuntimeError(f"C99 compilation produced warnings:\n{proc.stderr}")
    return bin_path


def run_c99_3d(
    binary: str | Path,
    *,
    omp_threads: int | None = None,
    dump_path: str | Path | None = None,
) -> tuple[dict[str, float], list[float]]:
    """Run compiled 3D C99 binary, returning parsed stdout metrics and optional binary dump."""
    import os

    env = dict(os.environ)
    if omp_threads is not None:
        env["OMP_NUM_THREADS"] = str(int(omp_threads))
    cmd = [str(binary)]
    dump_file: Path | None = Path(dump_path) if dump_path is not None else None
    if dump_file is not None:
        dump_file.parent.mkdir(parents=True, exist_ok=True)
        cmd.extend(["--dump", str(dump_file)])
    proc = subprocess.run(cmd, env=env, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"C99 binary failed (rc={proc.returncode}):\n{proc.stderr}")
    metrics: dict[str, float] = {}
    for token in proc.stdout.strip().split():
        if "=" in token:
            key, val = token.split("=", 1)
            metrics[key] = float(val)
    dumped: list[float] = []
    if dump_file is not None and dump_file.exists():
        raw = dump_file.read_bytes()
        count = len(raw) // 8
        dumped = list(struct.unpack(f"<{count}d", raw))
    return (metrics, dumped)


def emit_fluid_projection_3d_c99(
    solver: Any,
    dt: float,
    steps: int,
    *,
    name: str = "fluid_3d",
) -> EmittedC993D:
    """Emit standalone ISO C99 + OpenMP source matching `FluidProjection3D`."""
    from simulation.solvers.fluid_projection import (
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

    if getattr(solver, "forcing", None) is not None:
        raise ValueError("emit_fluid_projection_3d_c99 does not support Python forcing callbacks")

    nx, ny, nz = int(solver.nx), int(solver.ny), int(solver.nz)
    n_p = nx * ny * nz
    bcode = int(solver._bcode)
    us, vs, ws = int(solver._us), int(solver._vs), int(solver._ws)
    n_u = len(solver.u_face)
    n_v = len(solver.v_face)
    n_w = len(solver.w_face)
    tmap = {"laminar": 0, "smagorinsky_les": 1, "k_omega_sst": 2}
    tcode = tmap[solver.turbulence_model]
    psolver_code = 1 if solver.poisson_solver == "rbgs" else 0
    wf_flag = 1 if solver.wall_function else 0
    solid_raw = getattr(solver, "solid", None)
    solid_mask = [1 if flag else 0 for flag in solid_raw] if solid_raw is not None else [0] * n_p
    has_solid = 1 if any(solid_mask) else 0

    arrays = "".join(
        [
            _c_f64_arr("UF_INIT", list(solver.u_face)),
            _c_f64_arr("VF_INIT", list(solver.v_face)),
            _c_f64_arr("WF_INIT", list(solver.w_face)),
            _c_f64_arr("P_INIT", list(solver.p)),
            _c_f64_arr("NUT_INIT", list(solver.nu_t)),
            _c_f64_arr("K_INIT", list(solver.k_field)),
            _c_f64_arr("OMEGA_INIT", list(solver.omega_field)),
            _c_f64_arr("SST_F1_INIT", list(solver.sst_f1)),
            _c_f64_arr("SST_F2_INIT", list(solver.sst_f2)),
            _c_f64_arr("WALL_DIST", list(solver._wall_dist)),
            _c_i32_arr("SOLID_MASK", solid_mask),
        ]
    )

    code = f"""/* Standalone ISO C99 + OpenMP 3D staggered-MAC Navier-Stokes kernel ({nx}x{ny}x{nz}) */
#define _POSIX_C_SOURCE 199309L
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#ifdef _OPENMP
#include <omp.h>
#endif

#define NX {nx}
#define NY {ny}
#define NZ {nz}
#define SXY (NX * NY)
#define NP {n_p}
#define US {us}
#define VS {vs}
#define WS {ws}
#define NU_FACE {n_u}
#define NV_FACE {n_v}
#define NW_FACE {n_w}
#define BCODE {bcode}
#define TCODE {tcode}
#define PSOLVER {psolver_code}
#define USE_WF {wf_flag}
#define HAS_SOLID {has_solid}
#define STEPS {int(steps)}
#define MAX_P_ITER {int(solver.max_poisson_iter)}

static const double DT = {float(dt):.17g};
static const double LX = {float(solver.Lx):.17g};
static const double LY = {float(solver.Ly):.17g};
static const double LZ = {float(solver.Lz):.17g};
static const double DX = {float(solver.dx):.17g};
static const double DY = {float(solver.dy):.17g};
static const double DZ = {float(solver.dz):.17g};
static const double NU = {float(solver.nu):.17g};
static const double RHO = {float(solver.rho):.17g};
static const double LID_V = {float(solver.lid_velocity):.17g};
static const double INFLOW_U = {float(solver.inflow_velocity):.17g};
static const double POISSON_TOL = {float(solver.poisson_tol):.17g};
static const double RBGS_OMEGA = {float(solver.rbgs_omega):.17g};
static const double SMAG_CS = {float(solver.smagorinsky_cs):.17g};
static const double VD_A_PLUS = {float(solver.van_driest_a_plus):.17g};
static const double MAX_NUT_RATIO = {float(solver.max_eddy_viscosity_ratio):.17g};
static const double KAPPA = {KAPPA_VON_KARMAN:.17g};
static const double LOG_B = {LOG_LAW_B:.17g};
static const double YP_CRIT = {LOG_LAW_YP_CRIT:.17g};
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
static const double OMEGA_FLOOR = 1e-6;
static const double CD_KW_FLOOR = 1e-10;

{arrays}
static double wall_time_ms(void) {{
  struct timespec ts;
  clock_gettime(CLOCK_MONOTONIC, &ts);
  return 1000.0 * (double)ts.tv_sec + 1e-6 * (double)ts.tv_nsec;
}}

static int wrap_idx(int idx, int n) {{
  if (idx < 0) return n - 1;
  if (idx >= n) return 0;
  return idx;
}}

static int clamp_idx(int idx, int n) {{
  if (idx < 0) return 0;
  if (idx >= n) return n - 1;
  return idx;
}}

static double inflow_u_at(int j, int k) {{
  double yc = ((double)j + 0.5) * DY / LY;
  double zc = ((double)k + 0.5) * DZ / LZ;
  return 16.0 * INFLOW_U * yc * (1.0 - yc) * zc * (1.0 - zc);
}}

static double u_at_ext(const double *uf, int i, int j, int k) {{
  if (BCODE == 0) {{
    int ii = wrap_idx(i, NX);
    int jj = wrap_idx(j, NY);
    int kk = wrap_idx(k, NZ);
    return uf[(kk * NY + jj) * NX + ii];
  }}
  int ii = (i < 0) ? 0 : ((i > NX) ? NX : i);
  if (j < 0) {{
    int kk = clamp_idx(k, NZ);
    return -uf[(kk * NY) * US + ii];
  }}
  if (j >= NY) {{
    int kk = clamp_idx(k, NZ);
    double u_top = (BCODE == 1) ? LID_V : 0.0;
    return 2.0 * u_top - uf[(kk * NY + (NY - 1)) * US + ii];
  }}
  if (k < 0) return -uf[j * US + ii];
  if (k >= NZ) return -uf[((NZ - 1) * NY + j) * US + ii];
  return uf[(k * NY + j) * US + ii];
}}

static double v_at_ext(const double *vf, int i, int j, int k) {{
  if (BCODE == 0) {{
    int ii = wrap_idx(i, NX);
    int jj = wrap_idx(j, NY);
    int kk = wrap_idx(k, NZ);
    return vf[(kk * NY + jj) * NX + ii];
  }}
  int jj = (j < 0) ? 0 : ((j > NY) ? NY : j);
  int kk = clamp_idx(k, NZ);
  if (i < 0) return -vf[(kk * VS + jj) * NX];
  if (i >= NX) {{
    if (BCODE == 2) return vf[(kk * VS + jj) * NX + (NX - 1)];
    return -vf[(kk * VS + jj) * NX + (NX - 1)];
  }}
  if (k < 0) return -vf[jj * NX + i];
  if (k >= NZ) return -vf[((NZ - 1) * VS + jj) * NX + i];
  return vf[(k * VS + jj) * NX + i];
}}

static double w_at_ext(const double *wf, int i, int j, int k) {{
  if (BCODE == 0) {{
    int ii = wrap_idx(i, NX);
    int jj = wrap_idx(j, NY);
    int kk = wrap_idx(k, NZ);
    return wf[(kk * NY + jj) * NX + ii];
  }}
  int kk = (k < 0) ? 0 : ((k > NZ) ? NZ : k);
  int jj = clamp_idx(j, NY);
  if (i < 0) return -wf[(kk * NY + jj) * NX];
  if (i >= NX) {{
    if (BCODE == 2) return wf[(kk * NY + jj) * NX + (NX - 1)];
    return -wf[(kk * NY + jj) * NX + (NX - 1)];
  }}
  if (j < 0) return -wf[(kk * NY) * NX + i];
  if (j >= NY) return -wf[(kk * NY + (NY - 1)) * NX + i];
  return wf[(kk * NY + j) * NX + i];
}}

static double nut_c(const double *nut, int ci, int cj, int ck) {{
  if (TCODE == 0) return 0.0;
  if (BCODE == 0) {{
    int ii = wrap_idx(ci, NX);
    int jj = wrap_idx(cj, NY);
    int kk = wrap_idx(ck, NZ);
    return nut[kk * SXY + jj * NX + ii];
  }}
  int ii = clamp_idx(ci, NX);
  int jj = clamp_idx(cj, NY);
  int kk = clamp_idx(ck, NZ);
  int idx = kk * SXY + jj * NX + ii;
  if (HAS_SOLID && SOLID_MASK[idx]) return 0.0;
  return nut[idx];
}}

static void enforce_boundary_faces(double *uf, double *vf, double *wf) {{
  if (BCODE == 0) return;
  for (int k = 0; k < NZ; ++k) {{
    for (int j = 0; j < NY; ++j) {{
      int base = (k * NY + j) * US;
      if (BCODE == 2) {{
        uf[base] = inflow_u_at(j, k);
      }} else {{
        uf[base] = 0.0;
        uf[base + NX] = 0.0;
      }}
    }}
  }}
  for (int k = 0; k < NZ; ++k) {{
    int base_k = k * VS * NX;
    for (int i = 0; i < NX; ++i) {{
      vf[base_k + i] = 0.0;
      vf[base_k + NY * NX + i] = 0.0;
    }}
  }}
  for (int j = 0; j < NY; ++j) {{
    int row = j * NX;
    for (int i = 0; i < NX; ++i) {{
      wf[row + i] = 0.0;
      wf[NZ * SXY + row + i] = 0.0;
    }}
  }}
}}

static void enforce_solid_faces(double *uf, double *vf, double *wf) {{
  if (!HAS_SOLID) return;
  for (int k = 0; k < NZ; ++k) {{
    for (int j = 0; j < NY; ++j) {{
      for (int i = 0; i < NX; ++i) {{
        if (!SOLID_MASK[k * SXY + j * NX + i]) continue;
        uf[(k * NY + j) * US + i] = 0.0;
        int ip = (BCODE == 0) ? wrap_idx(i + 1, NX) : (i + 1);
        uf[(k * NY + j) * US + ip] = 0.0;
        vf[(k * VS + j) * NX + i] = 0.0;
        int jp = (BCODE == 0) ? wrap_idx(j + 1, NY) : (j + 1);
        vf[(k * VS + jp) * NX + i] = 0.0;
        wf[(k * NY + j) * NX + i] = 0.0;
        int kp = (BCODE == 0) ? wrap_idx(k + 1, NZ) : (k + 1);
        wf[(kp * NY + j) * NX + i] = 0.0;
      }}
    }}
  }}
}}

static void sync_cells(
    const double *uf, const double *vf, const double *wf, const double *p_in,
    double *u_c, double *v_c, double *w_c, double *p_c) {{
#ifdef _OPENMP
#pragma omp parallel for schedule(static)
#endif
  for (int k = 0; k < NZ; ++k) {{
    int kp = (BCODE == 0) ? ((k == NZ - 1) ? 0 : (k + 1)) : (k + 1);
    for (int j = 0; j < NY; ++j) {{
      int jp = (BCODE == 0) ? ((j == NY - 1) ? 0 : (j + 1)) : (j + 1);
      for (int i = 0; i < NX; ++i) {{
        int idx = k * SXY + j * NX + i;
        if (HAS_SOLID && SOLID_MASK[idx]) {{
          u_c[idx] = 0.0;
          v_c[idx] = 0.0;
          w_c[idx] = 0.0;
          p_c[idx] = 0.0;
          continue;
        }}
        int ip = (BCODE == 0) ? ((i == NX - 1) ? 0 : (i + 1)) : (i + 1);
        int ub = (k * NY + j) * US;
        u_c[idx] = 0.5 * (uf[ub + i] + uf[ub + ip]);
        v_c[idx] = 0.5 * (vf[(k * VS + j) * NX + i] + vf[(k * VS + jp) * NX + i]);
        w_c[idx] = 0.5 * (wf[(k * NY + j) * NX + i] + wf[(kp * NY + j) * NX + i]);
        p_c[idx] = p_in[idx];
      }}
    }}
  }}
}}

static void cell_prim_vel(
    const double *u_c, const double *v_c, const double *w_c,
    int i, int j, int k, double *uo, double *vo, double *wo) {{
  if (BCODE == 0) {{
    int ii = wrap_idx(i, NX);
    int jj = wrap_idx(j, NY);
    int kk = wrap_idx(k, NZ);
    int idx = kk * SXY + jj * NX + ii;
    *uo = u_c[idx];
    *vo = v_c[idx];
    *wo = w_c[idx];
    return;
  }}
  double su = 1.0, sv = 1.0, sw = 1.0, u_lid = 0.0;
  int ii = i, jj = j, kk = k;
  if (ii < 0) {{
    ii = 0;
    if (BCODE == 2) {{
      int jc = clamp_idx(jj, NY);
      int kc = clamp_idx(kk, NZ);
      int idx = kc * SXY + jc * NX;
      *uo = 2.0 * inflow_u_at(jc, kc) - u_c[idx];
      *vo = -v_c[idx];
      *wo = -w_c[idx];
      return;
    }}
    su = sv = sw = -1.0;
  }} else if (ii >= NX) {{
    ii = NX - 1;
    if (BCODE == 2) {{
      int jc = clamp_idx(jj, NY);
      int kc = clamp_idx(kk, NZ);
      int idx = kc * SXY + jc * NX + ii;
      *uo = u_c[idx];
      *vo = v_c[idx];
      *wo = w_c[idx];
      return;
    }}
    su = sv = sw = -1.0;
  }}
  if (jj < 0) {{
    jj = 0;
    su = sv = sw = -1.0;
  }} else if (jj >= NY) {{
    jj = NY - 1;
    u_lid = (BCODE == 1) ? (2.0 * LID_V) : 0.0;
    su = sv = sw = -1.0;
  }}
  if (kk < 0) {{
    kk = 0;
    su = sv = sw = -1.0;
  }} else if (kk >= NZ) {{
    kk = NZ - 1;
    su = sv = sw = -1.0;
  }}
  int idx = kk * SXY + jj * NX + ii;
  *uo = u_lid + su * u_c[idx];
  *vo = sv * v_c[idx];
  *wo = sw * w_c[idx];
}}

static void strain_rate_mag(
    const double *u_c, const double *v_c, const double *w_c, double *smag) {{
  double inv_2dx = 0.5 / DX;
  double inv_2dy = 0.5 / DY;
  double inv_2dz = 0.5 / DZ;
#ifdef _OPENMP
#pragma omp parallel for schedule(static)
#endif
  for (int k = 0; k < NZ; ++k) {{
    for (int j = 0; j < NY; ++j) {{
      for (int i = 0; i < NX; ++i) {{
        int idx = k * SXY + j * NX + i;
        if (HAS_SOLID && SOLID_MASK[idx]) {{
          smag[idx] = 0.0;
          continue;
        }}
        double uml, vml, wml, upr, vpr, wpr;
        double umd, vmd, wmd, upu, vpu, wpu;
        double umb, vmb, wmb, upf, vpf, wpf;
        cell_prim_vel(u_c, v_c, w_c, i - 1, j, k, &uml, &vml, &wml);
        cell_prim_vel(u_c, v_c, w_c, i + 1, j, k, &upr, &vpr, &wpr);
        cell_prim_vel(u_c, v_c, w_c, i, j - 1, k, &umd, &vmd, &wmd);
        cell_prim_vel(u_c, v_c, w_c, i, j + 1, k, &upu, &vpu, &wpu);
        cell_prim_vel(u_c, v_c, w_c, i, j, k - 1, &umb, &vmb, &wmb);
        cell_prim_vel(u_c, v_c, w_c, i, j, k + 1, &upf, &vpf, &wpf);
        double ux = (upr - uml) * inv_2dx;
        double vx = (vpr - vml) * inv_2dx;
        double wx = (wpr - wml) * inv_2dx;
        double uy = (upu - umd) * inv_2dy;
        double vy = (vpu - vmd) * inv_2dy;
        double wy = (wpu - wmd) * inv_2dy;
        double uz = (upf - umb) * inv_2dz;
        double vz = (vpf - vmb) * inv_2dz;
        double wz = (wpf - wmb) * inv_2dz;
        double sxy = 0.5 * (uy + vx);
        double sxz = 0.5 * (uz + wx);
        double syz = 0.5 * (vz + wy);
        smag[idx] = sqrt(2.0 * (ux * ux + vy * vy + wz * wz)
                         + 4.0 * (sxy * sxy + sxz * sxz + syz * syz));
      }}
    }}
  }}
}}

static double eval_wall_tau(double u_tan, double y_w) {{
  if (u_tan <= 1e-15) return 0.0;
  if (USE_WF && TCODE != 0) {{
    double re_y = u_tan * y_w / NU;
    double yp;
    if (re_y <= YP_CRIT * YP_CRIT) {{
      yp = sqrt(re_y);
    }} else {{
      double inv_k = 1.0 / KAPPA;
      yp = 0.5 * sqrt(re_y);
      if (yp < YP_CRIT) yp = YP_CRIT;
      for (int it = 0; it < 30; ++it) {{
        double up = inv_k * log(yp) + LOG_B;
        double g = yp * up - re_y;
        double dg = up + inv_k;
        double step = g / dg;
        double next = yp - step;
        yp = (next < 0.5 * YP_CRIT) ? (0.5 * YP_CRIT) : next;
        double sc = (yp > 1.0) ? yp : 1.0;
        if (fabs(step) <= 1e-13 * sc) break;
      }}
    }}
    double u_tau = yp * NU / y_w;
    return RHO * u_tau * u_tau;
  }}
  return RHO * NU * u_tan / y_w;
}}

static void update_smagorinsky(
    const double *u_c, const double *v_c, const double *w_c, double *nut,
    double *tau_bot, double *tau_top, double *tau_left, double *tau_right,
    double *tau_back, double *tau_front, double *smag) {{
  strain_rate_mag(u_c, v_c, w_c, smag);
  double delta = pow(DX * DY * DZ, 1.0 / 3.0);
  double cs_d = SMAG_CS * delta;
  double nu_cap = NU * MAX_NUT_RATIO;
  if (BCODE == 0 && !HAS_SOLID) {{
    double c2 = cs_d * cs_d;
#ifdef _OPENMP
#pragma omp parallel for schedule(static)
#endif
    for (int idx = 0; idx < NP; ++idx) {{
      double v = c2 * smag[idx];
      if (v < 0.0) v = 0.0;
      if (v > nu_cap) v = nu_cap;
      nut[idx] = v;
    }}
    return;
  }}
  if (BCODE != 0) {{
    double ywy = 0.5 * DY;
    double ywx = 0.5 * DX;
    double ywz = 0.5 * DZ;
    double u_lid = (BCODE == 1) ? LID_V : 0.0;
    for (int k = 0; k < NZ; ++k) {{
      for (int i = 0; i < NX; ++i) {{
        int ib = k * SXY + i;
        int it = k * SXY + (NY - 1) * NX + i;
        tau_bot[k * NX + i] = eval_wall_tau(hypot(u_c[ib], w_c[ib]), ywy);
        tau_top[k * NX + i] = eval_wall_tau(hypot(u_lid - u_c[it], w_c[it]), ywy);
      }}
    }}
    for (int k = 0; k < NZ; ++k) {{
      for (int j = 0; j < NY; ++j) {{
        int il = k * SXY + j * NX;
        int ir = il + (NX - 1);
        if (BCODE == 1) {{
          tau_left[k * NY + j] = eval_wall_tau(hypot(v_c[il], w_c[il]), ywx);
          tau_right[k * NY + j] = eval_wall_tau(hypot(v_c[ir], w_c[ir]), ywx);
        }} else {{
          tau_left[k * NY + j] = 0.0;
          tau_right[k * NY + j] = 0.0;
        }}
      }}
    }}
    for (int j = 0; j < NY; ++j) {{
      for (int i = 0; i < NX; ++i) {{
        int ik0 = j * NX + i;
        int ik1 = (NZ - 1) * SXY + j * NX + i;
        tau_back[j * NX + i] = eval_wall_tau(hypot(u_c[ik0], v_c[ik0]), ywz);
        tau_front[j * NX + i] = eval_wall_tau(hypot(u_c[ik1], v_c[ik1]), ywz);
      }}
    }}
  }}
  double inv_nu = 1.0 / NU;
  double inv_rho = 1.0 / RHO;
#ifdef _OPENMP
#pragma omp parallel for schedule(static)
#endif
  for (int k = 0; k < NZ; ++k) {{
    double zc = ((double)k + 0.5) * DZ;
    for (int j = 0; j < NY; ++j) {{
      double yc = ((double)j + 0.5) * DY;
      for (int i = 0; i < NX; ++i) {{
        int idx = k * SXY + j * NX + i;
        if (HAS_SOLID && SOLID_MASK[idx]) {{
          nut[idx] = 0.0;
          continue;
        }}
        double dw = WALL_DIST[idx];
        double u_tau;
        if (BCODE == 0) {{
          double pr = NU * smag[idx];
          u_tau = sqrt((pr > 0.0) ? pr : 0.0);
        }} else {{
          double xc = ((double)i + 0.5) * DX;
          double pd[6], pt[6];
          int np = 4;
          pd[0] = yc; pt[0] = tau_bot[k * NX + i];
          pd[1] = LY - yc; pt[1] = tau_top[k * NX + i];
          pd[2] = zc; pt[2] = tau_back[j * NX + i];
          pd[3] = LZ - zc; pt[3] = tau_front[j * NX + i];
          if (BCODE == 1) {{
            pd[4] = xc; pt[4] = tau_left[k * NY + j];
            pd[5] = LX - xc; pt[5] = tau_right[k * NY + j];
            np = 6;
          }}
          int best = 0;
          for (int m = 1; m < np; ++m) {{
            if (pd[m] < pd[best]) best = m;
          }}
          double tr = pt[best] * inv_rho;
          u_tau = sqrt((tr > 0.0) ? tr : 0.0);
          if (u_tau <= 1e-15) {{
            double pr = NU * smag[idx];
            u_tau = sqrt((pr > 0.0) ? pr : 0.0);
          }}
        }}
        double yp = dw * u_tau * inv_nu;
        double damp = (yp <= 0.0) ? 0.0 : (1.0 - exp(-yp / VD_A_PLUS));
        double ls = cs_d * damp;
        double val = ls * ls * smag[idx];
        if (val < 0.0) val = 0.0;
        if (val > nu_cap) val = nu_cap;
        nut[idx] = val;
      }}
    }}
  }}
}}

static void refresh_sst(
    const double *u_c, const double *v_c, const double *w_c,
    const double *kf, const double *wf,
    double *f1_arr, double *f2_arr, double *nut, double *smag) {{
  strain_rate_mag(u_c, v_c, w_c, smag);
  double inv_2dx = 0.5 / DX;
  double inv_2dy = 0.5 / DY;
  double inv_2dz = 0.5 / DZ;
  double nu_cap = NU * MAX_NUT_RATIO;
#ifdef _OPENMP
#pragma omp parallel for schedule(static)
#endif
  for (int k = 0; k < NZ; ++k) {{
    int km = (BCODE == 0) ? wrap_idx(k - 1, NZ) : clamp_idx(k - 1, NZ);
    int kp = (BCODE == 0) ? wrap_idx(k + 1, NZ) : clamp_idx(k + 1, NZ);
    for (int j = 0; j < NY; ++j) {{
      int jm = (BCODE == 0) ? wrap_idx(j - 1, NY) : clamp_idx(j - 1, NY);
      int jp = (BCODE == 0) ? wrap_idx(j + 1, NY) : clamp_idx(j + 1, NY);
      for (int i = 0; i < NX; ++i) {{
        int idx = k * SXY + j * NX + i;
        if (HAS_SOLID && SOLID_MASK[idx]) {{
          nut[idx] = 0.0;
          f1_arr[idx] = 1.0;
          f2_arr[idx] = 1.0;
          continue;
        }}
        int im = (BCODE == 0) ? wrap_idx(i - 1, NX) : clamp_idx(i - 1, NX);
        int ip = (BCODE == 0) ? wrap_idx(i + 1, NX) : clamp_idx(i + 1, NX);
        double gkx = (kf[k * SXY + j * NX + ip] - kf[k * SXY + j * NX + im]) * inv_2dx;
        double gky = (kf[k * SXY + jp * NX + i] - kf[k * SXY + jm * NX + i]) * inv_2dy;
        double gkz = (kf[kp * SXY + j * NX + i] - kf[km * SXY + j * NX + i]) * inv_2dz;
        double gwx = (wf[k * SXY + j * NX + ip] - wf[k * SXY + j * NX + im]) * inv_2dx;
        double gwy = (wf[k * SXY + jp * NX + i] - wf[k * SXY + jm * NX + i]) * inv_2dy;
        double gwz = (wf[kp * SXY + j * NX + i] - wf[km * SXY + j * NX + i]) * inv_2dz;
        double gkgw = gkx * gwx + gky * gwy + gkz * gwz;
        double ks = (kf[idx] > K_FLOOR) ? kf[idx] : K_FLOOR;
        double ws = (wf[idx] > OMEGA_FLOOR) ? wf[idx] : OMEGA_FLOOR;
        double ds = (WALL_DIST[idx] > 1e-12) ? WALL_DIST[idx] : 1e-12;
        double cd = 2.0 * SST_SW2 * gkgw / ws;
        if (cd < CD_KW_FLOOR) cd = CD_KW_FLOOR;
        double t1 = sqrt(ks) / (SST_BS * ws * ds);
        double t2 = 500.0 * NU / (ds * ds * ws);
        double t3 = 4.0 * SST_SW2 * ks / (cd * ds * ds);
        double m12 = (t1 > t2) ? t1 : t2;
        double arg1 = (m12 < t3) ? m12 : t3;
        double a1sq = arg1 * arg1;
        double f1 = tanh(a1sq * a1sq);
        double a2 = (2.0 * t1 > t2) ? (2.0 * t1) : t2;
        double f2 = tanh(a2 * a2);
        f1_arr[idx] = f1;
        f2_arr[idx] = f2;
        double kp_v = (kf[idx] > 0.0) ? kf[idx] : 0.0;
        double den1 = SST_A1 * ws;
        double den2 = smag[idx] * f2;
        double denom = (den1 > den2) ? den1 : den2;
        double nv = (denom > 0.0) ? (SST_A1 * kp_v / denom) : 0.0;
        if (nv < 0.0) nv = 0.0;
        if (nv > nu_cap) nv = nu_cap;
        nut[idx] = nv;
      }}
    }}
  }}
}}

static void scalar_adv_diff(
    const double *u_c, const double *v_c, const double *w_c,
    const double *nut, const double *phi, const double *sigma,
    int has_bc, double bc_val, double *out) {{
  double inv_dx = 1.0 / DX;
  double inv_dy = 1.0 / DY;
  double inv_dz = 1.0 / DZ;
  double inv_dx2 = inv_dx * inv_dx;
  double inv_dy2 = inv_dy * inv_dy;
  double inv_dz2 = inv_dz * inv_dz;
#ifdef _OPENMP
#pragma omp parallel for schedule(static)
#endif
  for (int k = 0; k < NZ; ++k) {{
    int km = (BCODE == 0) ? wrap_idx(k - 1, NZ) : (k - 1);
    int kp = (BCODE == 0) ? wrap_idx(k + 1, NZ) : (k + 1);
    for (int j = 0; j < NY; ++j) {{
      int jm = (BCODE == 0) ? wrap_idx(j - 1, NY) : (j - 1);
      int jp = (BCODE == 0) ? wrap_idx(j + 1, NY) : (j + 1);
      for (int i = 0; i < NX; ++i) {{
        int idx = k * SXY + j * NX + i;
        if (HAS_SOLID && SOLID_MASK[idx]) {{
          out[idx] = 0.0;
          continue;
        }}
        int im = (BCODE == 0) ? wrap_idx(i - 1, NX) : (i - 1);
        int ip = (BCODE == 0) ? wrap_idx(i + 1, NX) : (i + 1);
        double pc = phi[idx];
        double sc = NU + sigma[idx] * nut[idx];
        int n_i[6] = {{im, ip, i, i, i, i}};
        int n_j[6] = {{j, j, jm, jp, j, j}};
        int n_k[6] = {{k, k, k, k, km, kp}};
        int n_out[6] = {{0, (BCODE == 2 && i == NX - 1) ? 1 : 0, 0, 0, 0, 0}};
        double pv[6], sv[6];
        for (int m = 0; m < 6; ++m) {{
          int ni = n_i[m], nj = n_j[m], nk = n_k[m];
          if (BCODE != 0 && (ni < 0 || ni >= NX || nj < 0 || nj >= NY || nk < 0 || nk >= NZ)) {{
            pv[m] = (!n_out[m] && has_bc) ? bc_val : pc;
            sv[m] = sc;
          }} else {{
            int nidx = nk * SXY + nj * NX + ni;
            if (HAS_SOLID && SOLID_MASK[nidx]) {{
              pv[m] = has_bc ? bc_val : pc;
              sv[m] = sc;
            }} else {{
              pv[m] = phi[nidx];
              sv[m] = NU + sigma[nidx] * nut[nidx];
            }}
          }}
        }}
        double uc = u_c[idx], vc = v_c[idx], wc = w_c[idx];
        double ax = uc * ((uc >= 0.0) ? (pc - pv[0]) : (pv[1] - pc)) * inv_dx;
        double ay = vc * ((vc >= 0.0) ? (pc - pv[2]) : (pv[3] - pc)) * inv_dy;
        double az = wc * ((wc >= 0.0) ? (pc - pv[4]) : (pv[5] - pc)) * inv_dz;
        double diff =
            (0.5 * (sc + sv[1]) * (pv[1] - pc) - 0.5 * (sc + sv[0]) * (pc - pv[0])) * inv_dx2
          + (0.5 * (sc + sv[3]) * (pv[3] - pc) - 0.5 * (sc + sv[2]) * (pc - pv[2])) * inv_dy2
          + (0.5 * (sc + sv[5]) * (pv[5] - pc) - 0.5 * (sc + sv[4]) * (pc - pv[4])) * inv_dz2;
        out[idx] = diff - (ax + ay + az);
      }}
    }}
  }}
}}

static void step_sst(
    const double *u_c, const double *v_c, const double *w_c,
    const double *nut, const double *f1_arr,
    double *kf, double *wf, double *smag,
    double *sig_k, double *sig_w, double *ad_k, double *ad_w,
    double *k_new, double *w_new) {{
  strain_rate_mag(u_c, v_c, w_c, smag);
  for (int idx = 0; idx < NP; ++idx) {{
    double f1 = f1_arr[idx];
    sig_k[idx] = f1 * SST_SK1 + (1.0 - f1) * SST_SK2;
    sig_w[idx] = f1 * SST_SW1 + (1.0 - f1) * SST_SW2;
  }}
  scalar_adv_diff(u_c, v_c, w_c, nut, kf, sig_k, 1, 0.0, ad_k);
  scalar_adv_diff(u_c, v_c, w_c, nut, wf, sig_w, 0, 0.0, ad_w);
  double inv_2dx = 0.5 / DX;
  double inv_2dy = 0.5 / DY;
  double inv_2dz = 0.5 / DZ;
#ifdef _OPENMP
#pragma omp parallel for schedule(static)
#endif
  for (int k = 0; k < NZ; ++k) {{
    int km = (BCODE == 0) ? wrap_idx(k - 1, NZ) : clamp_idx(k - 1, NZ);
    int kp = (BCODE == 0) ? wrap_idx(k + 1, NZ) : clamp_idx(k + 1, NZ);
    for (int j = 0; j < NY; ++j) {{
      int jm = (BCODE == 0) ? wrap_idx(j - 1, NY) : clamp_idx(j - 1, NY);
      int jp = (BCODE == 0) ? wrap_idx(j + 1, NY) : clamp_idx(j + 1, NY);
      for (int i = 0; i < NX; ++i) {{
        int idx = k * SXY + j * NX + i;
        if (HAS_SOLID && SOLID_MASK[idx]) {{
          k_new[idx] = kf[idx];
          w_new[idx] = wf[idx];
          continue;
        }}
        int im = (BCODE == 0) ? wrap_idx(i - 1, NX) : clamp_idx(i - 1, NX);
        int ip = (BCODE == 0) ? wrap_idx(i + 1, NX) : clamp_idx(i + 1, NX);
        double f1 = f1_arr[idx];
        double kv = (kf[idx] > K_FLOOR) ? kf[idx] : K_FLOOR;
        double wv = (wf[idx] > OMEGA_FLOOR) ? wf[idx] : OMEGA_FLOOR;
        double sm = smag[idx];
        double nv = nut[idx];
        double p1 = nv * sm * sm;
        double p2 = 10.0 * SST_BS * kv * wv;
        double prod_k = (p1 < p2) ? p1 : p2;
        double kn = (kv + DT * (ad_k[idx] + prod_k)) / (1.0 + DT * SST_BS * wv);
        double g_sst = f1 * SST_G1 + (1.0 - f1) * SST_G2;
        double b_sst = f1 * SST_B1 + (1.0 - f1) * SST_B2;
        double gkx = (kf[k * SXY + j * NX + ip] - kf[k * SXY + j * NX + im]) * inv_2dx;
        double gky = (kf[k * SXY + jp * NX + i] - kf[k * SXY + jm * NX + i]) * inv_2dy;
        double gkz = (kf[kp * SXY + j * NX + i] - kf[km * SXY + j * NX + i]) * inv_2dz;
        double gwx = (wf[k * SXY + j * NX + ip] - wf[k * SXY + j * NX + im]) * inv_2dx;
        double gwy = (wf[k * SXY + jp * NX + i] - wf[k * SXY + jm * NX + i]) * inv_2dy;
        double gwz = (wf[kp * SXY + j * NX + i] - wf[km * SXY + j * NX + i]) * inv_2dz;
        double cd_kw = 2.0 * (1.0 - f1) * SST_SW2 * (gkx * gwx + gky * gwy + gkz * gwz) / wv;
        double prod_w = (nv > 1e-16) ? ((g_sst / nv) * prod_k) : (g_sst * sm * sm);
        double wn = (wv + DT * (ad_w[idx] + prod_w + ((cd_kw > 0.0) ? cd_kw : 0.0)))
                    / (1.0 + DT * b_sst * wv);
        if (kn < K_FLOOR) kn = K_FLOOR;
        if (kn > 1e6) kn = 1e6;
        if (wn < OMEGA_FLOOR) wn = OMEGA_FLOOR;
        if (wn > 1e8) wn = 1e8;
        k_new[idx] = kn;
        w_new[idx] = wn;
      }}
    }}
  }}
  memcpy(kf, k_new, (size_t)NP * sizeof(double));
  memcpy(wf, w_new, (size_t)NP * sizeof(double));
}}

static void compute_rhs(
    const double *uf, const double *vf, const double *wf, const double *nut,
    double *ru, double *rv, double *rw) {{
  double inv_dx = 1.0 / DX;
  double inv_dy = 1.0 / DY;
  double inv_dz = 1.0 / DZ;
  double inv_dx2 = inv_dx * inv_dx;
  double inv_dy2 = inv_dy * inv_dy;
  double inv_dz2 = inv_dz * inv_dz;
  memset(ru, 0, (size_t)NU_FACE * sizeof(double));
  memset(rv, 0, (size_t)NV_FACE * sizeof(double));
  memset(rw, 0, (size_t)NW_FACE * sizeof(double));

  int i_lo = (BCODE == 0) ? 0 : 1;
  int i_hi = (BCODE == 0) ? NX : ((BCODE == 2) ? (NX + 1) : NX);
#ifdef _OPENMP
#pragma omp parallel for schedule(static)
#endif
  for (int k = 0; k < NZ; ++k) {{
    for (int j = 0; j < NY; ++j) {{
      for (int i = i_lo; i < i_hi; ++i) {{
        if (HAS_SOLID) {{
          int il = (BCODE == 0) ? ((i == 0) ? (NX - 1) : (i - 1)) : (i - 1);
          int ir = (i < NX) ? i : ((BCODE == 0) ? 0 : (NX - 1));
          if (SOLID_MASK[k * SXY + j * NX + il] || (i < NX && SOLID_MASK[k * SXY + j * NX + ir]))
            continue;
        }}
        int uidx = (k * NY + j) * US + i;
        double uc = uf[uidx];
        if (BCODE == 2 && i == NX) {{
          double um = uf[uidx - 1];
          ru[uidx] = -((uc > 0.0) ? uc : 0.0) * (uc - um) * inv_dx;
          continue;
        }}
        double ul = u_at_ext(uf, i - 1, j, k);
        double ur = u_at_ext(uf, i + 1, j, k);
        double ud = u_at_ext(uf, i, j - 1, k);
        double uu = u_at_ext(uf, i, j + 1, k);
        double ub = u_at_ext(uf, i, j, k - 1);
        double ufp = u_at_ext(uf, i, j, k + 1);
        int im_c = (BCODE == 0) ? ((i == 0) ? (NX - 1) : (i - 1)) : (i - 1);
        int ir_c = (i < NX) ? i : 0;
        double vc = 0.25 * (v_at_ext(vf, im_c, j, k) + v_at_ext(vf, ir_c, j, k)
                          + v_at_ext(vf, im_c, j + 1, k) + v_at_ext(vf, ir_c, j + 1, k));
        double wc = 0.25 * (w_at_ext(wf, im_c, j, k) + w_at_ext(wf, ir_c, j, k)
                          + w_at_ext(wf, im_c, j, k + 1) + w_at_ext(wf, ir_c, j, k + 1));
        double adv = -(uc * (ur - ul) * (0.5 * inv_dx)
                     + vc * (uu - ud) * (0.5 * inv_dy)
                     + wc * (ufp - ub) * (0.5 * inv_dz));
        double diff;
        if (TCODE != 0) {{
          double ne = NU + nut_c(nut, ir_c, j, k);
          double nw = NU + nut_c(nut, im_c, j, k);
          double nn = NU + 0.25 * (nut_c(nut, im_c, j, k) + nut_c(nut, ir_c, j, k)
                                 + nut_c(nut, im_c, j + 1, k) + nut_c(nut, ir_c, j + 1, k));
          double ns = NU + 0.25 * (nut_c(nut, im_c, j, k) + nut_c(nut, ir_c, j, k)
                                 + nut_c(nut, im_c, j - 1, k) + nut_c(nut, ir_c, j - 1, k));
          double nf = NU + 0.25 * (nut_c(nut, im_c, j, k) + nut_c(nut, ir_c, j, k)
                                 + nut_c(nut, im_c, j, k + 1) + nut_c(nut, ir_c, j, k + 1));
          double nb = NU + 0.25 * (nut_c(nut, im_c, j, k) + nut_c(nut, ir_c, j, k)
                                 + nut_c(nut, im_c, j, k - 1) + nut_c(nut, ir_c, j, k - 1));
          diff = (ne * (ur - uc) - nw * (uc - ul)) * inv_dx2
               + (nn * (uu - uc) - ns * (uc - ud)) * inv_dy2
               + (nf * (ufp - uc) - nb * (uc - ub)) * inv_dz2;
        }} else {{
          diff = NU * ((ur - 2.0 * uc + ul) * inv_dx2
                     + (uu - 2.0 * uc + ud) * inv_dy2
                     + (ufp - 2.0 * uc + ub) * inv_dz2);
        }}
        ru[uidx] = adv + diff;
      }}
    }}
  }}

  int j_lo = (BCODE == 0) ? 0 : 1;
#ifdef _OPENMP
#pragma omp parallel for schedule(static)
#endif
  for (int k = 0; k < NZ; ++k) {{
    for (int j = j_lo; j < NY; ++j) {{
      for (int i = 0; i < NX; ++i) {{
        if (HAS_SOLID) {{
          int jd = (BCODE == 0) ? ((j == 0) ? (NY - 1) : (j - 1)) : (j - 1);
          if (SOLID_MASK[k * SXY + jd * NX + i] || SOLID_MASK[k * SXY + j * NX + i])
            continue;
        }}
        int vidx = (k * VS + j) * NX + i;
        double vc = vf[vidx];
        double vl = v_at_ext(vf, i - 1, j, k);
        double vr = v_at_ext(vf, i + 1, j, k);
        double vd = v_at_ext(vf, i, j - 1, k);
        double vu = v_at_ext(vf, i, j + 1, k);
        double vb = v_at_ext(vf, i, j, k - 1);
        double vfp = v_at_ext(vf, i, j, k + 1);
        int jm_c = (BCODE == 0) ? ((j == 0) ? (NY - 1) : (j - 1)) : (j - 1);
        double uc = 0.25 * (u_at_ext(uf, i, jm_c, k) + u_at_ext(uf, i + 1, jm_c, k)
                          + u_at_ext(uf, i, j, k) + u_at_ext(uf, i + 1, j, k));
        double wc = 0.25 * (w_at_ext(wf, i, jm_c, k) + w_at_ext(wf, i, j, k)
                          + w_at_ext(wf, i, jm_c, k + 1) + w_at_ext(wf, i, j, k + 1));
        double adv = -(uc * (vr - vl) * (0.5 * inv_dx)
                     + vc * (vu - vd) * (0.5 * inv_dy)
                     + wc * (vfp - vb) * (0.5 * inv_dz));
        double diff;
        if (TCODE != 0) {{
          double nn = NU + nut_c(nut, i, j, k);
          double ns = NU + nut_c(nut, i, jm_c, k);
          double ne = NU + 0.25 * (nut_c(nut, i, jm_c, k) + nut_c(nut, i, j, k)
                                 + nut_c(nut, i + 1, jm_c, k) + nut_c(nut, i + 1, j, k));
          double nw = NU + 0.25 * (nut_c(nut, i, jm_c, k) + nut_c(nut, i, j, k)
                                 + nut_c(nut, i - 1, jm_c, k) + nut_c(nut, i - 1, j, k));
          double nf = NU + 0.25 * (nut_c(nut, i, jm_c, k) + nut_c(nut, i, j, k)
                                 + nut_c(nut, i, jm_c, k + 1) + nut_c(nut, i, j, k + 1));
          double nb = NU + 0.25 * (nut_c(nut, i, jm_c, k) + nut_c(nut, i, j, k)
                                 + nut_c(nut, i, jm_c, k - 1) + nut_c(nut, i, j, k - 1));
          diff = (ne * (vr - vc) - nw * (vc - vl)) * inv_dx2
               + (nn * (vu - vc) - ns * (vc - vd)) * inv_dy2
               + (nf * (vfp - vc) - nb * (vc - vb)) * inv_dz2;
        }} else {{
          diff = NU * ((vr - 2.0 * vc + vl) * inv_dx2
                     + (vu - 2.0 * vc + vd) * inv_dy2
                     + (vfp - 2.0 * vc + vb) * inv_dz2);
        }}
        rv[vidx] = adv + diff;
      }}
    }}
  }}

  int k_lo = (BCODE == 0) ? 0 : 1;
#ifdef _OPENMP
#pragma omp parallel for schedule(static)
#endif
  for (int k = k_lo; k < NZ; ++k) {{
    for (int j = 0; j < NY; ++j) {{
      for (int i = 0; i < NX; ++i) {{
        if (HAS_SOLID) {{
          int kb = (BCODE == 0) ? ((k == 0) ? (NZ - 1) : (k - 1)) : (k - 1);
          if (SOLID_MASK[kb * SXY + j * NX + i] || SOLID_MASK[k * SXY + j * NX + i])
            continue;
        }}
        int widx = (k * NY + j) * NX + i;
        double wc = wf[widx];
        double wl = w_at_ext(wf, i - 1, j, k);
        double wr = w_at_ext(wf, i + 1, j, k);
        double wd = w_at_ext(wf, i, j - 1, k);
        double wu = w_at_ext(wf, i, j + 1, k);
        double wb = w_at_ext(wf, i, j, k - 1);
        double wfp = w_at_ext(wf, i, j, k + 1);
        int km_c = (BCODE == 0) ? ((k == 0) ? (NZ - 1) : (k - 1)) : (k - 1);
        double uc = 0.25 * (u_at_ext(uf, i, j, km_c) + u_at_ext(uf, i + 1, j, km_c)
                          + u_at_ext(uf, i, j, k) + u_at_ext(uf, i + 1, j, k));
        double vc = 0.25 * (v_at_ext(vf, i, j, km_c) + v_at_ext(vf, i, j + 1, km_c)
                          + v_at_ext(vf, i, j, k) + v_at_ext(vf, i, j + 1, k));
        double adv = -(uc * (wr - wl) * (0.5 * inv_dx)
                     + vc * (wu - wd) * (0.5 * inv_dy)
                     + wc * (wfp - wb) * (0.5 * inv_dz));
        double diff;
        if (TCODE != 0) {{
          double nf = NU + nut_c(nut, i, j, k);
          double nb = NU + nut_c(nut, i, j, km_c);
          double ne = NU + 0.25 * (nut_c(nut, i, j, km_c) + nut_c(nut, i, j, k)
                                 + nut_c(nut, i + 1, j, km_c) + nut_c(nut, i + 1, j, k));
          double nw = NU + 0.25 * (nut_c(nut, i, j, km_c) + nut_c(nut, i, j, k)
                                 + nut_c(nut, i - 1, j, km_c) + nut_c(nut, i - 1, j, k));
          double nn = NU + 0.25 * (nut_c(nut, i, j, km_c) + nut_c(nut, i, j, k)
                                 + nut_c(nut, i, j + 1, km_c) + nut_c(nut, i, j + 1, k));
          double ns = NU + 0.25 * (nut_c(nut, i, j, km_c) + nut_c(nut, i, j, k)
                                 + nut_c(nut, i, j - 1, km_c) + nut_c(nut, i, j - 1, k));
          diff = (ne * (wr - wc) - nw * (wc - wl)) * inv_dx2
               + (nn * (wu - wc) - ns * (wc - wd)) * inv_dy2
               + (nf * (wfp - wc) - nb * (wc - wb)) * inv_dz2;
        }} else {{
          diff = NU * ((wr - 2.0 * wc + wl) * inv_dx2
                     + (wu - 2.0 * wc + wd) * inv_dy2
                     + (wfp - 2.0 * wc + wb) * inv_dz2);
        }}
        rw[widx] = adv + diff;
      }}
    }}
  }}
}}

static void apply_neg_lap(
    double inv_dx2, double inv_dy2, double inv_dz2, const double *x, double *out) {{
#ifdef _OPENMP
#pragma omp parallel for schedule(static)
#endif
  for (int k = 0; k < NZ; ++k) {{
    int km = (k == 0) ? (NZ - 1) : (k - 1);
    int kp = (k == NZ - 1) ? 0 : (k + 1);
    for (int j = 0; j < NY; ++j) {{
      int jm = (j == 0) ? (NY - 1) : (j - 1);
      int jp = (j == NY - 1) ? 0 : (j + 1);
      for (int i = 0; i < NX; ++i) {{
        int idx = k * SXY + j * NX + i;
        if (HAS_SOLID && SOLID_MASK[idx]) {{
          out[idx] = 0.0;
          continue;
        }}
        double c = x[idx];
        double acc = 0.0;
        if (BCODE == 0) {{
          int im = (i == 0) ? (NX - 1) : (i - 1);
          int ip = (i == NX - 1) ? 0 : (i + 1);
          int n0 = k * SXY + j * NX + im;
          int n1 = k * SXY + j * NX + ip;
          int n2 = k * SXY + jm * NX + i;
          int n3 = k * SXY + jp * NX + i;
          int n4 = km * SXY + j * NX + i;
          int n5 = kp * SXY + j * NX + i;
          if (!HAS_SOLID || !SOLID_MASK[n0]) acc += (c - x[n0]) * inv_dx2;
          if (!HAS_SOLID || !SOLID_MASK[n1]) acc += (c - x[n1]) * inv_dx2;
          if (!HAS_SOLID || !SOLID_MASK[n2]) acc += (c - x[n2]) * inv_dy2;
          if (!HAS_SOLID || !SOLID_MASK[n3]) acc += (c - x[n3]) * inv_dy2;
          if (!HAS_SOLID || !SOLID_MASK[n4]) acc += (c - x[n4]) * inv_dz2;
          if (!HAS_SOLID || !SOLID_MASK[n5]) acc += (c - x[n5]) * inv_dz2;
        }} else {{
          if (i > 0 && (!HAS_SOLID || !SOLID_MASK[idx - 1])) acc += (c - x[idx - 1]) * inv_dx2;
          if (i < NX - 1) {{
            if (!HAS_SOLID || !SOLID_MASK[idx + 1]) acc += (c - x[idx + 1]) * inv_dx2;
          }} else if (BCODE == 2) {{
            acc += c * inv_dx2;
          }}
          if (j > 0 && (!HAS_SOLID || !SOLID_MASK[idx - NX])) acc += (c - x[idx - NX]) * inv_dy2;
          if (j < NY - 1 && (!HAS_SOLID || !SOLID_MASK[idx + NX])) acc += (c - x[idx + NX]) * inv_dy2;
          if (k > 0 && (!HAS_SOLID || !SOLID_MASK[idx - SXY])) acc += (c - x[idx - SXY]) * inv_dz2;
          if (k < NZ - 1 && (!HAS_SOLID || !SOLID_MASK[idx + SXY])) acc += (c - x[idx + SXY]) * inv_dz2;
        }}
        out[idx] = acc;
      }}
    }}
  }}
}}

static void build_inv_diag(double inv_dx2, double inv_dy2, double inv_dz2, double *inv_diag) {{
  for (int k = 0; k < NZ; ++k) {{
    int km = (k == 0) ? (NZ - 1) : (k - 1);
    int kp = (k == NZ - 1) ? 0 : (k + 1);
    for (int j = 0; j < NY; ++j) {{
      int jm = (j == 0) ? (NY - 1) : (j - 1);
      int jp = (j == NY - 1) ? 0 : (j + 1);
      for (int i = 0; i < NX; ++i) {{
        int idx = k * SXY + j * NX + i;
        if (HAS_SOLID && SOLID_MASK[idx]) {{
          inv_diag[idx] = 0.0;
          continue;
        }}
        double d = 0.0;
        if (BCODE == 0) {{
          int im = (i == 0) ? (NX - 1) : (i - 1);
          int ip = (i == NX - 1) ? 0 : (i + 1);
          if (!HAS_SOLID || !SOLID_MASK[k * SXY + j * NX + im]) d += inv_dx2;
          if (!HAS_SOLID || !SOLID_MASK[k * SXY + j * NX + ip]) d += inv_dx2;
          if (!HAS_SOLID || !SOLID_MASK[k * SXY + jm * NX + i]) d += inv_dy2;
          if (!HAS_SOLID || !SOLID_MASK[k * SXY + jp * NX + i]) d += inv_dy2;
          if (!HAS_SOLID || !SOLID_MASK[km * SXY + j * NX + i]) d += inv_dz2;
          if (!HAS_SOLID || !SOLID_MASK[kp * SXY + j * NX + i]) d += inv_dz2;
        }} else {{
          if (i > 0 && (!HAS_SOLID || !SOLID_MASK[idx - 1])) d += inv_dx2;
          if (i < NX - 1) {{
            if (!HAS_SOLID || !SOLID_MASK[idx + 1]) d += inv_dx2;
          }} else if (BCODE == 2) {{
            d += inv_dx2;
          }}
          if (j > 0 && (!HAS_SOLID || !SOLID_MASK[idx - NX])) d += inv_dy2;
          if (j < NY - 1 && (!HAS_SOLID || !SOLID_MASK[idx + NX])) d += inv_dy2;
          if (k > 0 && (!HAS_SOLID || !SOLID_MASK[idx - SXY])) d += inv_dz2;
          if (k < NZ - 1 && (!HAS_SOLID || !SOLID_MASK[idx + SXY])) d += inv_dz2;
        }}
        inv_diag[idx] = (d > 0.0) ? (1.0 / d) : 0.0;
      }}
    }}
  }}
}}

static void project_3d(
    double *uf, double *vf, double *wf, double *p_out,
    double *rhs, double *b, double *r, double *z, double *d, double *ad, const double *inv_diag) {{
  double inv_dx = 1.0 / DX;
  double inv_dy = 1.0 / DY;
  double inv_dz = 1.0 / DZ;
  double inv_dx2 = inv_dx * inv_dx;
  double inv_dy2 = inv_dy * inv_dy;
  double inv_dz2 = inv_dz * inv_dz;
  double scale = -RHO / DT;
#ifdef _OPENMP
#pragma omp parallel for schedule(static)
#endif
  for (int k = 0; k < NZ; ++k) {{
    int kp = (BCODE == 0) ? ((k == NZ - 1) ? 0 : (k + 1)) : (k + 1);
    for (int j = 0; j < NY; ++j) {{
      int jp = (BCODE == 0) ? ((j == NY - 1) ? 0 : (j + 1)) : (j + 1);
      for (int i = 0; i < NX; ++i) {{
        int idx = k * SXY + j * NX + i;
        if (HAS_SOLID && SOLID_MASK[idx]) {{
          rhs[idx] = 0.0;
          continue;
        }}
        int ip = (BCODE == 0) ? ((i == NX - 1) ? 0 : (i + 1)) : (i + 1);
        int ub = (k * NY + j) * US;
        double div = (uf[ub + ip] - uf[ub + i]) * inv_dx
                   + (vf[(k * VS + jp) * NX + i] - vf[(k * VS + j) * NX + i]) * inv_dy
                   + (wf[(kp * NY + j) * NX + i] - wf[(k * NY + j) * NX + i]) * inv_dz;
        rhs[idx] = scale * div;
      }}
    }}
  }}

  if (BCODE != 2) {{
    double sum_b = 0.0;
    int cnt = 0;
    for (int idx = 0; idx < NP; ++idx) {{
      if (HAS_SOLID && SOLID_MASK[idx]) continue;
      sum_b += rhs[idx];
      cnt += 1;
    }}
    double mb = (cnt > 0) ? (sum_b / (double)cnt) : 0.0;
    for (int idx = 0; idx < NP; ++idx) {{
      b[idx] = (HAS_SOLID && SOLID_MASK[idx]) ? 0.0 : (rhs[idx] - mb);
    }}
  }} else {{
    for (int idx = 0; idx < NP; ++idx) {{
      b[idx] = (HAS_SOLID && SOLID_MASK[idx]) ? 0.0 : rhs[idx];
    }}
  }}

  double b_sq = 0.0;
  for (int idx = 0; idx < NP; ++idx) b_sq += b[idx] * b[idx];
  double b_norm = sqrt(b_sq);
  memset(p_out, 0, (size_t)NP * sizeof(double));

  if (b_norm > 0.0) {{
    double target = POISSON_TOL * b_norm;
    if (PSOLVER == 1) {{
      for (int it = 0; it < MAX_P_ITER; ++it) {{
        for (int color = 0; color < 2; ++color) {{
#ifdef _OPENMP
#pragma omp parallel for schedule(static)
#endif
          for (int k = 0; k < NZ; ++k) {{
            int km = (k == 0) ? (NZ - 1) : (k - 1);
            int kp = (k == NZ - 1) ? 0 : (k + 1);
            for (int j = 0; j < NY; ++j) {{
              int jm = (j == 0) ? (NY - 1) : (j - 1);
              int jp = (j == NY - 1) ? 0 : (j + 1);
              int i_start = (color - j - k) & 1;
              for (int i = i_start; i < NX; i += 2) {{
                int idx = k * SXY + j * NX + i;
                double idg = inv_diag[idx];
                if (idg == 0.0) continue;
                double nb = 0.0;
                if (BCODE == 0) {{
                  int im = (i == 0) ? (NX - 1) : (i - 1);
                  int ip = (i == NX - 1) ? 0 : (i + 1);
                  int n0 = k * SXY + j * NX + im;
                  int n1 = k * SXY + j * NX + ip;
                  int n2 = k * SXY + jm * NX + i;
                  int n3 = k * SXY + jp * NX + i;
                  int n4 = km * SXY + j * NX + i;
                  int n5 = kp * SXY + j * NX + i;
                  if (!HAS_SOLID || !SOLID_MASK[n0]) nb += p_out[n0] * inv_dx2;
                  if (!HAS_SOLID || !SOLID_MASK[n1]) nb += p_out[n1] * inv_dx2;
                  if (!HAS_SOLID || !SOLID_MASK[n2]) nb += p_out[n2] * inv_dy2;
                  if (!HAS_SOLID || !SOLID_MASK[n3]) nb += p_out[n3] * inv_dy2;
                  if (!HAS_SOLID || !SOLID_MASK[n4]) nb += p_out[n4] * inv_dz2;
                  if (!HAS_SOLID || !SOLID_MASK[n5]) nb += p_out[n5] * inv_dz2;
                }} else {{
                  if (i > 0 && (!HAS_SOLID || !SOLID_MASK[idx - 1])) nb += p_out[idx - 1] * inv_dx2;
                  if (i < NX - 1 && (!HAS_SOLID || !SOLID_MASK[idx + 1])) nb += p_out[idx + 1] * inv_dx2;
                  if (j > 0 && (!HAS_SOLID || !SOLID_MASK[idx - NX])) nb += p_out[idx - NX] * inv_dy2;
                  if (j < NY - 1 && (!HAS_SOLID || !SOLID_MASK[idx + NX])) nb += p_out[idx + NX] * inv_dy2;
                  if (k > 0 && (!HAS_SOLID || !SOLID_MASK[idx - SXY])) nb += p_out[idx - SXY] * inv_dz2;
                  if (k < NZ - 1 && (!HAS_SOLID || !SOLID_MASK[idx + SXY])) nb += p_out[idx + SXY] * inv_dz2;
                }}
                double pgs = (b[idx] + nb) * idg;
                p_out[idx] = p_out[idx] + RBGS_OMEGA * (pgs - p_out[idx]);
              }}
            }}
          }}
        }}
        if ((it & 7) == 7 || it == MAX_P_ITER - 1) {{
          apply_neg_lap(inv_dx2, inv_dy2, inv_dz2, p_out, ad);
          double rsq = 0.0;
#ifdef _OPENMP
#pragma omp parallel for reduction(+:rsq) schedule(static)
#endif
          for (int idx = 0; idx < NP; ++idx) {{
            if (HAS_SOLID && SOLID_MASK[idx]) continue;
            double ri = b[idx] - ad[idx];
            rsq += ri * ri;
          }}
          if (sqrt(rsq) <= target) break;
        }}
      }}
    }} else {{
      double rz = 0.0;
      double dad = 0.0;
      double rsq = 0.0;
      double rz_new = 0.0;
      double alpha = 0.0;
      double beta = 0.0;
      int done = 0;
#ifdef _OPENMP
#pragma omp parallel if(NP >= 4096)
#endif
      {{
#ifdef _OPENMP
#pragma omp for reduction(+:rz) schedule(static)
#endif
        for (int idx = 0; idx < NP; ++idx) {{
          r[idx] = b[idx];
          z[idx] = r[idx] * inv_diag[idx];
          d[idx] = z[idx];
          rz += r[idx] * z[idx];
        }}
        for (int it = 0; it < MAX_P_ITER; ++it) {{
#ifdef _OPENMP
#pragma omp for schedule(static)
#endif
          for (int k = 0; k < NZ; ++k) {{
            int km = (k == 0) ? (NZ - 1) : (k - 1);
            int kp = (k == NZ - 1) ? 0 : (k + 1);
            for (int j = 0; j < NY; ++j) {{
              int jm = (j == 0) ? (NY - 1) : (j - 1);
              int jp = (j == NY - 1) ? 0 : (j + 1);
              for (int i = 0; i < NX; ++i) {{
                int idx = k * SXY + j * NX + i;
                if (HAS_SOLID && SOLID_MASK[idx]) {{
                  ad[idx] = 0.0;
                  continue;
                }}
                double c = d[idx];
                double acc = 0.0;
                if (BCODE == 0) {{
                  int im = (i == 0) ? (NX - 1) : (i - 1);
                  int ip = (i == NX - 1) ? 0 : (i + 1);
                  int n0 = k * SXY + j * NX + im;
                  int n1 = k * SXY + j * NX + ip;
                  int n2 = k * SXY + jm * NX + i;
                  int n3 = k * SXY + jp * NX + i;
                  int n4 = km * SXY + j * NX + i;
                  int n5 = kp * SXY + j * NX + i;
                  if (!HAS_SOLID || !SOLID_MASK[n0]) acc += (c - d[n0]) * inv_dx2;
                  if (!HAS_SOLID || !SOLID_MASK[n1]) acc += (c - d[n1]) * inv_dx2;
                  if (!HAS_SOLID || !SOLID_MASK[n2]) acc += (c - d[n2]) * inv_dy2;
                  if (!HAS_SOLID || !SOLID_MASK[n3]) acc += (c - d[n3]) * inv_dy2;
                  if (!HAS_SOLID || !SOLID_MASK[n4]) acc += (c - d[n4]) * inv_dz2;
                  if (!HAS_SOLID || !SOLID_MASK[n5]) acc += (c - d[n5]) * inv_dz2;
                }} else {{
                  if (i > 0 && (!HAS_SOLID || !SOLID_MASK[idx - 1])) acc += (c - d[idx - 1]) * inv_dx2;
                  if (i < NX - 1) {{
                    if (!HAS_SOLID || !SOLID_MASK[idx + 1]) acc += (c - d[idx + 1]) * inv_dx2;
                  }} else if (BCODE == 2) {{
                    acc += c * inv_dx2;
                  }}
                  if (j > 0 && (!HAS_SOLID || !SOLID_MASK[idx - NX])) acc += (c - d[idx - NX]) * inv_dy2;
                  if (j < NY - 1 && (!HAS_SOLID || !SOLID_MASK[idx + NX])) acc += (c - d[idx + NX]) * inv_dy2;
                  if (k > 0 && (!HAS_SOLID || !SOLID_MASK[idx - SXY])) acc += (c - d[idx - SXY]) * inv_dz2;
                  if (k < NZ - 1 && (!HAS_SOLID || !SOLID_MASK[idx + SXY])) acc += (c - d[idx + SXY]) * inv_dz2;
                }}
                ad[idx] = acc;
              }}
            }}
          }}
#ifdef _OPENMP
#pragma omp single
#endif
          {{ dad = 0.0; rsq = 0.0; rz_new = 0.0; }}
#ifdef _OPENMP
#pragma omp for reduction(+:dad) schedule(static)
#endif
          for (int idx = 0; idx < NP; ++idx) dad += d[idx] * ad[idx];
#ifdef _OPENMP
#pragma omp single
#endif
          {{
            if (fabs(dad) <= 1e-30) done = 1;
            else alpha = rz / dad;
          }}
          if (done) break;
#ifdef _OPENMP
#pragma omp for reduction(+:rsq,rz_new) schedule(static)
#endif
          for (int idx = 0; idx < NP; ++idx) {{
            p_out[idx] += alpha * d[idx];
            double ri = r[idx] - alpha * ad[idx];
            r[idx] = ri;
            rsq += ri * ri;
            double zi = ri * inv_diag[idx];
            z[idx] = zi;
            rz_new += ri * zi;
          }}
#ifdef _OPENMP
#pragma omp single
#endif
          {{
            if (sqrt(rsq) <= target || fabs(rz) <= 1e-30) done = 1;
            else {{ beta = rz_new / rz; rz = rz_new; }}
          }}
          if (done) break;
#ifdef _OPENMP
#pragma omp for schedule(static)
#endif
          for (int idx = 0; idx < NP; ++idx) d[idx] = z[idx] + beta * d[idx];
        }}
      }}
    }}
    if (BCODE != 2) {{
      double sum_p = 0.0;
      int cnt = 0;
      for (int idx = 0; idx < NP; ++idx) {{
        if (HAS_SOLID && SOLID_MASK[idx]) continue;
        sum_p += p_out[idx];
        cnt += 1;
      }}
      double mp = (cnt > 0) ? (sum_p / (double)cnt) : 0.0;
      for (int idx = 0; idx < NP; ++idx) {{
        p_out[idx] = (HAS_SOLID && SOLID_MASK[idx]) ? 0.0 : (p_out[idx] - mp);
      }}
    }}
  }}

  double cx = DT / (RHO * DX);
  double cy = DT / (RHO * DY);
  double cz = DT / (RHO * DZ);
  int i_lo = (BCODE == 0) ? 0 : 1;
  int i_hi = (BCODE == 0) ? NX : ((BCODE == 2) ? (NX + 1) : NX);
  for (int k = 0; k < NZ; ++k) {{
    for (int j = 0; j < NY; ++j) {{
      for (int i = i_lo; i < i_hi; ++i) {{
        int il = (BCODE == 0) ? ((i == 0) ? (NX - 1) : (i - 1)) : (i - 1);
        if (BCODE == 2 && i == NX) {{
          if (HAS_SOLID && SOLID_MASK[k * SXY + j * NX + il]) continue;
          uf[(k * NY + j) * US + NX] -= cx * (0.0 - p_out[k * SXY + j * NX + il]);
          continue;
        }}
        if (HAS_SOLID && (SOLID_MASK[k * SXY + j * NX + il] || SOLID_MASK[k * SXY + j * NX + i]))
          continue;
        uf[(k * NY + j) * US + i] -= cx * (p_out[k * SXY + j * NX + i] - p_out[k * SXY + j * NX + il]);
      }}
    }}
  }}
  int j_lo = (BCODE == 0) ? 0 : 1;
  for (int k = 0; k < NZ; ++k) {{
    for (int j = j_lo; j < NY; ++j) {{
      int jd = (BCODE == 0) ? ((j == 0) ? (NY - 1) : (j - 1)) : (j - 1);
      for (int i = 0; i < NX; ++i) {{
        if (HAS_SOLID && (SOLID_MASK[k * SXY + jd * NX + i] || SOLID_MASK[k * SXY + j * NX + i]))
          continue;
        vf[(k * VS + j) * NX + i] -= cy * (p_out[k * SXY + j * NX + i] - p_out[k * SXY + jd * NX + i]);
      }}
    }}
  }}
  int k_lo = (BCODE == 0) ? 0 : 1;
  for (int k = k_lo; k < NZ; ++k) {{
    int kb = (BCODE == 0) ? ((k == 0) ? (NZ - 1) : (k - 1)) : (k - 1);
    for (int j = 0; j < NY; ++j) {{
      for (int i = 0; i < NX; ++i) {{
        if (HAS_SOLID && (SOLID_MASK[kb * SXY + j * NX + i] || SOLID_MASK[k * SXY + j * NX + i]))
          continue;
        wf[(k * NY + j) * NX + i] -= cz * (p_out[k * SXY + j * NX + i] - p_out[kb * SXY + j * NX + i]);
      }}
    }}
  }}
}}

int main(int argc, char **argv) {{
  const char *dump_path = NULL;
  for (int a = 1; a + 1 < argc; ++a) {{
    if (strcmp(argv[a], "--dump") == 0) dump_path = argv[a + 1];
  }}

  double *uf = (double *)malloc((size_t)NU_FACE * sizeof(double));
  double *vf = (double *)malloc((size_t)NV_FACE * sizeof(double));
  double *wf = (double *)malloc((size_t)NW_FACE * sizeof(double));
  double *u1 = (double *)malloc((size_t)NU_FACE * sizeof(double));
  double *v1 = (double *)malloc((size_t)NV_FACE * sizeof(double));
  double *w1 = (double *)malloc((size_t)NW_FACE * sizeof(double));
  double *ru = (double *)malloc((size_t)NU_FACE * sizeof(double));
  double *rv = (double *)malloc((size_t)NV_FACE * sizeof(double));
  double *rw = (double *)malloc((size_t)NW_FACE * sizeof(double));
  double *u_c = (double *)malloc((size_t)NP * sizeof(double));
  double *v_c = (double *)malloc((size_t)NP * sizeof(double));
  double *w_c = (double *)malloc((size_t)NP * sizeof(double));
  double *p_c = (double *)malloc((size_t)NP * sizeof(double));
  double *p1 = (double *)malloc((size_t)NP * sizeof(double));
  double *p2 = (double *)malloc((size_t)NP * sizeof(double));
  double *nut = (double *)malloc((size_t)NP * sizeof(double));
  double *kf = (double *)malloc((size_t)NP * sizeof(double));
  double *om = (double *)malloc((size_t)NP * sizeof(double));
  double *f1 = (double *)malloc((size_t)NP * sizeof(double));
  double *f2 = (double *)malloc((size_t)NP * sizeof(double));
  double *smag = (double *)malloc((size_t)NP * sizeof(double));
  double *rhs = (double *)malloc((size_t)NP * sizeof(double));
  double *b = (double *)malloc((size_t)NP * sizeof(double));
  double *r = (double *)malloc((size_t)NP * sizeof(double));
  double *z = (double *)malloc((size_t)NP * sizeof(double));
  double *d = (double *)malloc((size_t)NP * sizeof(double));
  double *ad = (double *)malloc((size_t)NP * sizeof(double));
  double *inv_diag = (double *)malloc((size_t)NP * sizeof(double));
  double *sig_k = (double *)malloc((size_t)NP * sizeof(double));
  double *sig_w = (double *)malloc((size_t)NP * sizeof(double));
  double *ad_k = (double *)malloc((size_t)NP * sizeof(double));
  double *ad_w = (double *)malloc((size_t)NP * sizeof(double));
  double *k_new = (double *)malloc((size_t)NP * sizeof(double));
  double *w_new = (double *)malloc((size_t)NP * sizeof(double));
  double *tau_bot = (double *)calloc((size_t)(NX * NZ), sizeof(double));
  double *tau_top = (double *)calloc((size_t)(NX * NZ), sizeof(double));
  double *tau_left = (double *)calloc((size_t)(NY * NZ), sizeof(double));
  double *tau_right = (double *)calloc((size_t)(NY * NZ), sizeof(double));
  double *tau_back = (double *)calloc((size_t)(NX * NY), sizeof(double));
  double *tau_front = (double *)calloc((size_t)(NX * NY), sizeof(double));

  memcpy(uf, UF_INIT, (size_t)NU_FACE * sizeof(double));
  memcpy(vf, VF_INIT, (size_t)NV_FACE * sizeof(double));
  memcpy(wf, WF_INIT, (size_t)NW_FACE * sizeof(double));
  memcpy(p_c, P_INIT, (size_t)NP * sizeof(double));
  memcpy(nut, NUT_INIT, (size_t)NP * sizeof(double));
  memcpy(kf, K_INIT, (size_t)NP * sizeof(double));
  memcpy(om, OMEGA_INIT, (size_t)NP * sizeof(double));
  memcpy(f1, SST_F1_INIT, (size_t)NP * sizeof(double));
  memcpy(f2, SST_F2_INIT, (size_t)NP * sizeof(double));
  build_inv_diag(1.0 / (DX * DX), 1.0 / (DY * DY), 1.0 / (DZ * DZ), inv_diag);
  sync_cells(uf, vf, wf, p_c, u_c, v_c, w_c, p_c);

  double t0 = wall_time_ms();
  for (int st = 0; st < STEPS; ++st) {{
    compute_rhs(uf, vf, wf, nut, ru, rv, rw);
    for (int m = 0; m < NU_FACE; ++m) u1[m] = uf[m] + DT * ru[m];
    for (int m = 0; m < NV_FACE; ++m) v1[m] = vf[m] + DT * rv[m];
    for (int m = 0; m < NW_FACE; ++m) w1[m] = wf[m] + DT * rw[m];
    enforce_boundary_faces(u1, v1, w1);
    enforce_solid_faces(u1, v1, w1);
    project_3d(u1, v1, w1, p1, rhs, b, r, z, d, ad, inv_diag);
    enforce_boundary_faces(u1, v1, w1);
    enforce_solid_faces(u1, v1, w1);

    compute_rhs(u1, v1, w1, nut, ru, rv, rw);
    for (int m = 0; m < NU_FACE; ++m) uf[m] = 0.5 * (uf[m] + u1[m] + DT * ru[m]);
    for (int m = 0; m < NV_FACE; ++m) vf[m] = 0.5 * (vf[m] + v1[m] + DT * rv[m]);
    for (int m = 0; m < NW_FACE; ++m) wf[m] = 0.5 * (wf[m] + w1[m] + DT * rw[m]);
    enforce_boundary_faces(uf, vf, wf);
    enforce_solid_faces(uf, vf, wf);
    project_3d(uf, vf, wf, p2, rhs, b, r, z, d, ad, inv_diag);
    enforce_boundary_faces(uf, vf, wf);
    enforce_solid_faces(uf, vf, wf);

    for (int m = 0; m < NP; ++m) p_c[m] = 0.5 * (p1[m] + p2[m]);
    sync_cells(uf, vf, wf, p_c, u_c, v_c, w_c, p_c);

    if (TCODE == 1) {{
      update_smagorinsky(u_c, v_c, w_c, nut, tau_bot, tau_top, tau_left, tau_right, tau_back, tau_front, smag);
    }} else if (TCODE == 2) {{
      step_sst(u_c, v_c, w_c, nut, f1, kf, om, smag, sig_k, sig_w, ad_k, ad_w, k_new, w_new);
      refresh_sst(u_c, v_c, w_c, kf, om, f1, f2, nut, smag);
    }}
  }}
  double elapsed_ms = wall_time_ms() - t0;

  double ke_sum = 0.0;
  for (int m = 0; m < NP; ++m) ke_sum += u_c[m] * u_c[m] + v_c[m] * v_c[m] + w_c[m] * w_c[m];
  double ke = 0.5 * RHO * DX * DY * DZ * ke_sum;
  double max_div = 0.0;
  double inv_dx = 1.0 / DX, inv_dy = 1.0 / DY, inv_dz = 1.0 / DZ;
  for (int k = 0; k < NZ; ++k) {{
    int kp = (BCODE == 0) ? ((k == NZ - 1) ? 0 : (k + 1)) : (k + 1);
    for (int j = 0; j < NY; ++j) {{
      int jp = (BCODE == 0) ? ((j == NY - 1) ? 0 : (j + 1)) : (j + 1);
      for (int i = 0; i < NX; ++i) {{
        int idx = k * SXY + j * NX + i;
        if (HAS_SOLID && SOLID_MASK[idx]) continue;
        int ip = (BCODE == 0) ? ((i == NX - 1) ? 0 : (i + 1)) : (i + 1);
        int ub = (k * NY + j) * US;
        double dv = (uf[ub + ip] - uf[ub + i]) * inv_dx
                  + (vf[(k * VS + jp) * NX + i] - vf[(k * VS + j) * NX + i]) * inv_dy
                  + (wf[(kp * NY + j) * NX + i] - wf[(k * NY + j) * NX + i]) * inv_dz;
        if (fabs(dv) > max_div) max_div = fabs(dv);
      }}
    }}
  }}
  printf("wall_ms=%.6f ke=%.17g max_div=%.17g\\n", elapsed_ms, ke, max_div);

  if (dump_path != NULL) {{
    FILE *fp = fopen(dump_path, "wb");
    if (fp != NULL) {{
      fwrite(u_c, sizeof(double), (size_t)NP, fp);
      fwrite(v_c, sizeof(double), (size_t)NP, fp);
      fwrite(w_c, sizeof(double), (size_t)NP, fp);
      fwrite(p_c, sizeof(double), (size_t)NP, fp);
      fwrite(nut, sizeof(double), (size_t)NP, fp);
      fwrite(kf, sizeof(double), (size_t)NP, fp);
      fwrite(om, sizeof(double), (size_t)NP, fp);
      fclose(fp);
    }}
  }}

  free(uf); free(vf); free(wf); free(u1); free(v1); free(w1); free(ru); free(rv); free(rw);
  free(u_c); free(v_c); free(w_c); free(p_c); free(p1); free(p2);
  free(nut); free(kf); free(om); free(f1); free(f2); free(smag);
  free(rhs); free(b); free(r); free(z); free(d); free(ad); free(inv_diag);
  free(sig_k); free(sig_w); free(ad_k); free(ad_w); free(k_new); free(w_new);
  free(tau_bot); free(tau_top); free(tau_left); free(tau_right); free(tau_back); free(tau_front);
  return 0;
}}
"""
    return EmittedC993D(
        name=name,
        solver_kind="fluid_projection_3d",
        source_code=code,
        nx=nx,
        ny=ny,
        nz=nz,
        steps=int(steps),
    )


def emit_compressible_reacting_3d_c99(
    solver: Any,
    dt: float,
    steps: int,
    *,
    name: str = "reacting_3d",
) -> EmittedC993D:
    """Emit standalone ISO C99 + OpenMP source matching `CompressibleReacting3D`."""
    nx, ny, nz = int(solver.nx), int(solver.ny), int(solver.nz)
    bc_map = {"transmissive": 0, "reflective": 1, "periodic": 2}
    bcx = bc_map[solver.boundary_x]
    bcy = bc_map[solver.boundary_y]
    bcz = bc_map[solver.boundary_z]
    visc_flag = 1 if solver.viscous else 0

    arrays = "".join(
        [
            _c_f64_arr("RHO_INIT", list(solver.rho)),
            _c_f64_arr("RU_INIT", list(solver.rho_u)),
            _c_f64_arr("RV_INIT", list(solver.rho_v)),
            _c_f64_arr("RW_INIT", list(solver.rho_w)),
            _c_f64_arr("E_INIT", list(solver.energy)),
            _c_f64_arr("RY_INIT", list(solver.rho_y)),
        ]
    )

    code = f"""/* Standalone ISO C99 + OpenMP 3D reacting HLLC + MUSCL-Hancock kernel ({nx}x{ny}x{nz}) */
#define _POSIX_C_SOURCE 199309L
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#ifdef _OPENMP
#include <omp.h>
#endif

#define NX {nx}
#define NY {ny}
#define NZ {nz}
#define SXY (NX * NY)
#define NP (NX * NY * NZ)
#define SX (NX + 2)
#define SY (NY + 2)
#define SZ (NZ + 2)
#define SXY_E (SX * SY)
#define N_EXT (SX * SY * SZ)
#define BCX {bcx}
#define BCY {bcy}
#define BCZ {bcz}
#define VISCOUS {visc_flag}
#define STEPS {int(steps)}

static const double DT = {float(dt):.17g};
static const double DX = {float(solver.dx):.17g};
static const double DY = {float(solver.dy):.17g};
static const double DZ = {float(solver.dz):.17g};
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

static double clamp01(double v) {{
  if (v < 0.0) return 0.0;
  if (v > 1.0) return 1.0;
  return v;
}}

static double sutherland(double temp) {{
  double ts = (temp > T_FLOOR) ? temp : T_FLOOR;
  double ratio = ts / T_REF_S;
  return MU0 * (ratio * sqrt(ratio)) * ((T_REF_S + S_SUTH) / (ts + S_SUTH));
}}

static double van_leer(double dl, double dr) {{
  double prod = dl * dr;
  if (prod <= 0.0) return 0.0;
  double denom = dl + dr;
  if (denom == 0.0) return 0.0;
  return (2.0 * prod) / denom;
}}

static double p_from_cons(double r, double ru, double rv, double rw, double e, double ry) {{
  double ir = 1.0 / r;
  double u = ru * ir;
  double v = rv * ir;
  double w = rw * ir;
  double y = ry * ir;
  double eint = e - 0.5 * r * (u * u + v * v + w * w) - r * Q_HEAT * (1.0 - y);
  return (GAMMA - 1.0) * eint;
}}

static void cons_from_prim(const double q[6], double u[6]) {{
  double r = q[0], ux = q[1], uy = q[2], uz = q[3], p = q[4], y = q[5];
  u[0] = r;
  u[1] = r * ux;
  u[2] = r * uy;
  u[3] = r * uz;
  u[4] = p / (GAMMA - 1.0) + 0.5 * r * (ux * ux + uy * uy + uz * uz) + r * Q_HEAT * (1.0 - y);
  u[5] = r * y;
}}

static int ghost_1d(int idx, int n, int bc, double *sgn) {{
  if (idx >= 0 && idx < n) {{
    *sgn = 1.0;
    return idx;
  }}
  if (bc == 2) {{
    *sgn = 1.0;
    if (idx < 0) return n + idx;
    return idx - n;
  }}
  if (bc == 1) {{
    *sgn = -1.0;
    if (idx < 0) return -1 - idx;
    return 2 * n - 1 - idx;
  }}
  *sgn = 1.0;
  return (idx < 0) ? 0 : (n - 1);
}}

static void prim_at(
    const double *rho, const double *ru, const double *rv, const double *rw,
    const double *en, const double *ry, int i, int j, int k, double q[6]) {{
  double su, sv, sw;
  int ii = ghost_1d(i, NX, BCX, &su);
  int jj = ghost_1d(j, NY, BCY, &sv);
  int kk = ghost_1d(k, NZ, BCZ, &sw);
  int idx = (kk * NY + jj) * NX + ii;
  double r = (rho[idx] > RHO_FLOOR) ? rho[idx] : RHO_FLOOR;
  double ir = 1.0 / r;
  double p = p_from_cons(r, ru[idx], rv[idx], rw[idx], en[idx], ry[idx]);
  q[0] = r;
  q[1] = su * ru[idx] * ir;
  q[2] = sv * rv[idx] * ir;
  q[3] = sw * rw[idx] * ir;
  q[4] = (p > P_FLOOR) ? p : P_FLOOR;
  q[5] = clamp01(ry[idx] * ir);
}}

static void hllc_flux_3d(
    double rl, double unl, double ut1l, double ut2l, double pl, double yl,
    double rr, double unr, double ut1r, double ut2r, double pr, double yr,
    double f[6]) {{
  double rls = (rl > RHO_FLOOR) ? rl : RHO_FLOOR;
  double rrs = (rr > RHO_FLOOR) ? rr : RHO_FLOOR;
  double pls = (pl > P_FLOOR) ? pl : P_FLOOR;
  double prs = (pr > P_FLOOR) ? pr : P_FLOOR;
  double gm1 = GAMMA - 1.0;
  double gp1_2g = (GAMMA + 1.0) / (2.0 * GAMMA);
  double al = sqrt(GAMMA * pls / rls);
  double ar = sqrt(GAMMA * prs / rrs);
  double el = pls / gm1 + 0.5 * rls * (unl * unl + ut1l * ut1l + ut2l * ut2l) + rls * Q_HEAT * (1.0 - yl);
  double er = prs / gm1 + 0.5 * rrs * (unr * unr + ut1r * ut1r + ut2r * ut2r) + rrs * Q_HEAT * (1.0 - yr);
  double p_pvrs = 0.5 * (pls + prs) - 0.5 * (unr - unl) * 0.5 * (rls + rrs) * 0.5 * (al + ar);
  double p_star = (p_pvrs > 0.0) ? p_pvrs : 0.0;
  double ql = (p_star <= pls) ? 1.0 : sqrt(1.0 + gp1_2g * (p_star / pls - 1.0));
  double qr = (p_star <= prs) ? 1.0 : sqrt(1.0 + gp1_2g * (p_star / prs - 1.0));
  double sl = unl - al * ql;
  double sr = unr + ar * qr;
  if (sl >= 0.0) {{
    f[0] = rls * unl;
    f[1] = rls * unl * unl + pls;
    f[2] = rls * unl * ut1l;
    f[3] = rls * unl * ut2l;
    f[4] = (el + pls) * unl;
    f[5] = rls * yl * unl;
    return;
  }}
  if (sr <= 0.0) {{
    f[0] = rrs * unr;
    f[1] = rrs * unr * unr + prs;
    f[2] = rrs * unr * ut1r;
    f[3] = rrs * unr * ut2r;
    f[4] = (er + prs) * unr;
    f[5] = rrs * yr * unr;
    return;
  }}
  double ml = rls * (sl - unl);
  double mr = rrs * (sr - unr);
  double denom = ml - mr;
  double sstar = (fabs(denom) > 1e-30) ? ((prs - pls + unl * ml - unr * mr) / denom) : (0.5 * (unl + unr));
  if (sstar >= 0.0) {{
    double fac = (fabs(sl - sstar) > 1e-30) ? (ml / (sl - sstar)) : rls;
    double us0 = fac;
    double us1 = fac * sstar;
    double us2 = fac * ut1l;
    double us3 = fac * ut2l;
    double us4 = fac * (el / rls + (sstar - unl) * (sstar + pls / ml));
    double us5 = fac * yl;
    f[0] = rls * unl + sl * (us0 - rls);
    f[1] = rls * unl * unl + pls + sl * (us1 - rls * unl);
    f[2] = rls * unl * ut1l + sl * (us2 - rls * ut1l);
    f[3] = rls * unl * ut2l + sl * (us3 - rls * ut2l);
    f[4] = (el + pls) * unl + sl * (us4 - el);
    f[5] = rls * yl * unl + sl * (us5 - rls * yl);
    return;
  }}
  double fac = (fabs(sr - sstar) > 1e-30) ? (mr / (sr - sstar)) : rrs;
  double us0 = fac;
  double us1 = fac * sstar;
  double us2 = fac * ut1r;
  double us3 = fac * ut2r;
  double us4 = fac * (er / rrs + (sstar - unr) * (sstar + prs / mr));
  double us5 = fac * yr;
  f[0] = rrs * unr + sr * (us0 - rrs);
  f[1] = rrs * unr * unr + prs + sr * (us1 - rrs * unr);
  f[2] = rrs * unr * ut1r + sr * (us2 - rrs * ut1r);
  f[3] = rrs * unr * ut2r + sr * (us3 - rrs * ut2r);
  f[4] = (er + prs) * unr + sr * (us4 - er);
  f[5] = rrs * yr * unr + sr * (us5 - rrs * yr);
}}

static double react_temp(double yv, double e_sens_base, double rho, double rho_cv) {{
  double t = (e_sens_base - rho * Q_HEAT * (1.0 - yv)) / rho_cv;
  return (t > T_FLOOR) ? t : T_FLOOR;
}}

static double react_k(double temp) {{
  if (temp < T_IGN) return 0.0;
  double arg = -ACT_E / (R_GAS * temp);
  if (arg < -700.0) return 0.0;
  return PRE_EXP * exp(arg);
}}

static double react_rate(double yv, double e_sens_base, double rho, double rho_cv) {{
  if (yv >= 1.0) return 0.0;
  return (1.0 - yv) * react_k(react_temp(yv, e_sens_base, rho, rho_cv));
}}

static void react_substep(
    double *rho, const double *ru, const double *rv, const double *rw,
    const double *en, double *ry, double dt_r) {{
  if (PRE_EXP <= 0.0 || dt_r <= 0.0) return;
  double cv = R_GAS / (GAMMA - 1.0);
  double d_t_dy = Q_HEAT / cv;
#ifdef _OPENMP
#pragma omp parallel for schedule(static)
#endif
  for (int idx = 0; idx < NP; ++idx) {{
    double r = (rho[idx] > RHO_FLOOR) ? rho[idx] : RHO_FLOOR;
    double ir = 1.0 / r;
    double e_kin = 0.5 * (ru[idx] * ru[idx] + rv[idx] * rv[idx] + rw[idx] * rw[idx]) * ir;
    double y = clamp01(ry[idx] * ir);
    if (y >= 1.0) {{
      ry[idx] = r * y;
      continue;
    }}
    double rho_cv = r * cv;
    double e_sens_base = en[idx] - e_kin;
    double t_loc = 0.0;
    for (int sub = 0; sub < 256; ++sub) {{
      double rem = dt_r - t_loc;
      if (rem <= 1e-15 * dt_r || y >= 1.0) break;
      double temp = react_temp(y, e_sens_base, r, rho_cv);
      double kr = react_k(temp);
      if (kr <= 0.0) break;
      double h = rem;
      double hk = 0.15 / kr;
      if (hk < h) h = hk;
      double dt_rate = kr * (1.0 - y) * d_t_dy;
      if (dt_rate > 0.0) {{
        double ht = 0.15 * temp / dt_rate;
        if (ht < h) h = ht;
      }}
      if (h < rem / 256.0) {{
        y = clamp01(1.0 - (1.0 - y) * exp(-kr * rem));
        break;
      }}
      double k1 = react_rate(y, e_sens_base, r, rho_cv);
      double k2 = react_rate(clamp01(y + 0.5 * h * k1), e_sens_base, r, rho_cv);
      double k3 = react_rate(clamp01(y + 0.5 * h * k2), e_sens_base, r, rho_cv);
      double k4 = react_rate(clamp01(y + h * k3), e_sens_base, r, rho_cv);
      y = clamp01(y + (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4));
      t_loc += h;
    }}
    ry[idx] = r * y;
  }}
}}

static void pred_state(const double u_vec[6], const double q_orig[6], const double du[6], double out[6]) {{
  double rp = u_vec[0] - du[0];
  if (rp <= RHO_FLOOR) {{
    memcpy(out, q_orig, 6 * sizeof(double));
    return;
  }}
  double rup = u_vec[1] - du[1];
  double rvp = u_vec[2] - du[2];
  double rwp = u_vec[3] - du[3];
  double ep = u_vec[4] - du[4];
  double ryp = u_vec[5] - du[5];
  double pp = p_from_cons(rp, rup, rvp, rwp, ep, ryp);
  if (pp <= P_FLOOR) {{
    memcpy(out, q_orig, 6 * sizeof(double));
    return;
  }}
  double ir = 1.0 / rp;
  out[0] = rp;
  out[1] = rup * ir;
  out[2] = rvp * ir;
  out[3] = rwp * ir;
  out[4] = pp;
  out[5] = clamp01(ryp * ir);
}}

int main(int argc, char **argv) {{
  const char *dump_path = NULL;
  for (int a = 1; a + 1 < argc; ++a) {{
    if (strcmp(argv[a], "--dump") == 0) dump_path = argv[a + 1];
  }}

  double *rho = (double *)malloc((size_t)NP * sizeof(double));
  double *ru = (double *)malloc((size_t)NP * sizeof(double));
  double *rv = (double *)malloc((size_t)NP * sizeof(double));
  double *rw = (double *)malloc((size_t)NP * sizeof(double));
  double *en = (double *)malloc((size_t)NP * sizeof(double));
  double *ry = (double *)malloc((size_t)NP * sizeof(double));
  double *qw_h = (double *)malloc((size_t)(N_EXT * 6) * sizeof(double));
  double *qe_h = (double *)malloc((size_t)(N_EXT * 6) * sizeof(double));
  double *qs_h = (double *)malloc((size_t)(N_EXT * 6) * sizeof(double));
  double *qn_h = (double *)malloc((size_t)(N_EXT * 6) * sizeof(double));
  double *qb_h = (double *)malloc((size_t)(N_EXT * 6) * sizeof(double));
  double *qf_h = (double *)malloc((size_t)(N_EXT * 6) * sizeof(double));
  size_t n_fx = (size_t)(NX + 1) * NY * NZ * 6;
  size_t n_fy = (size_t)NX * (NY + 1) * NZ * 6;
  size_t n_fz = (size_t)NX * NY * (NZ + 1) * 6;
  double *fx = (double *)malloc(n_fx * sizeof(double));
  double *fy = (double *)malloc(n_fy * sizeof(double));
  double *fz = (double *)malloc(n_fz * sizeof(double));

  memcpy(rho, RHO_INIT, (size_t)NP * sizeof(double));
  memcpy(ru, RU_INIT, (size_t)NP * sizeof(double));
  memcpy(rv, RV_INIT, (size_t)NP * sizeof(double));
  memcpy(rw, RW_INIT, (size_t)NP * sizeof(double));
  memcpy(en, E_INIT, (size_t)NP * sizeof(double));
  memcpy(ry, RY_INIT, (size_t)NP * sizeof(double));

  double dtdx = DT / DX, dtdy = DT / DY, dtdz = DT / DZ;
  double hx = 0.5 * dtdx, hy = 0.5 * dtdy, hz = 0.5 * dtdz;
  double inv_dx = 1.0 / DX, inv_dy = 1.0 / DY, inv_dz = 1.0 / DZ;
  double inv_2dx = 0.5 * inv_dx, inv_2dy = 0.5 * inv_dy, inv_2dz = 0.5 * inv_dz;
  double cp = GAMMA * R_GAS / (GAMMA - 1.0);

  double t0 = wall_time_ms();
  for (int st = 0; st < STEPS; ++st) {{
    react_substep(rho, ru, rv, rw, en, ry, 0.5 * DT);

#ifdef _OPENMP
#pragma omp parallel for schedule(static)
#endif
    for (int ek = 0; ek < SZ; ++ek) {{
      int k = ek - 1;
      for (int ej = 0; ej < SY; ++ej) {{
        int j = ej - 1;
        for (int ei = 0; ei < SX; ++ei) {{
          int i = ei - 1;
          double qc[6], ql[6], qr[6], qd[6], qu[6], qb[6], qf[6];
          prim_at(rho, ru, rv, rw, en, ry, i, j, k, qc);
          prim_at(rho, ru, rv, rw, en, ry, i - 1, j, k, ql);
          prim_at(rho, ru, rv, rw, en, ry, i + 1, j, k, qr);
          prim_at(rho, ru, rv, rw, en, ry, i, j - 1, k, qd);
          prim_at(rho, ru, rv, rw, en, ry, i, j + 1, k, qu);
          prim_at(rho, ru, rv, rw, en, ry, i, j, k - 1, qb);
          prim_at(rho, ru, rv, rw, en, ry, i, j, k + 1, qf);
          double qw[6], qe[6], qs[6], qn[6], qbk[6], qfr[6];
          for (int c = 0; c < 6; ++c) {{
            double slx = van_leer(qc[c] - ql[c], qr[c] - qc[c]);
            double sly = van_leer(qc[c] - qd[c], qu[c] - qc[c]);
            double slz = van_leer(qc[c] - qb[c], qf[c] - qc[c]);
            qw[c] = qc[c] - 0.5 * slx;
            qe[c] = qc[c] + 0.5 * slx;
            qs[c] = qc[c] - 0.5 * sly;
            qn[c] = qc[c] + 0.5 * sly;
            qbk[c] = qc[c] - 0.5 * slz;
            qfr[c] = qc[c] + 0.5 * slz;
          }}
          qw[5] = clamp01(qw[5]); qe[5] = clamp01(qe[5]);
          qs[5] = clamp01(qs[5]); qn[5] = clamp01(qn[5]);
          qbk[5] = clamp01(qbk[5]); qfr[5] = clamp01(qfr[5]);
          if (qw[0] <= RHO_FLOOR || qe[0] <= RHO_FLOOR || qw[4] <= P_FLOOR || qe[4] <= P_FLOOR) {{
            memcpy(qw, qc, 6 * sizeof(double));
            memcpy(qe, qc, 6 * sizeof(double));
          }}
          if (qs[0] <= RHO_FLOOR || qn[0] <= RHO_FLOOR || qs[4] <= P_FLOOR || qn[4] <= P_FLOOR) {{
            memcpy(qs, qc, 6 * sizeof(double));
            memcpy(qn, qc, 6 * sizeof(double));
          }}
          if (qbk[0] <= RHO_FLOOR || qfr[0] <= RHO_FLOOR || qbk[4] <= P_FLOOR || qfr[4] <= P_FLOOR) {{
            memcpy(qbk, qc, 6 * sizeof(double));
            memcpy(qfr, qc, 6 * sizeof(double));
          }}
          double uw[6], ue[6], us[6], un[6], ubk[6], ufr[6];
          cons_from_prim(qw, uw); cons_from_prim(qe, ue);
          cons_from_prim(qs, us); cons_from_prim(qn, un);
          cons_from_prim(qbk, ubk); cons_from_prim(qfr, ufr);
          double du[6];
          du[0] = hx * (qe[0] * qe[1] - qw[0] * qw[1])
                + hy * (qn[0] * qn[2] - qs[0] * qs[2])
                + hz * (qfr[0] * qfr[3] - qbk[0] * qbk[3]);
          du[1] = hx * ((qe[0] * qe[1] * qe[1] + qe[4]) - (qw[0] * qw[1] * qw[1] + qw[4]))
                + hy * (qn[0] * qn[1] * qn[2] - qs[0] * qs[1] * qs[2])
                + hz * (qfr[0] * qfr[1] * qfr[3] - qbk[0] * qbk[1] * qbk[3]);
          du[2] = hx * (qe[0] * qe[1] * qe[2] - qw[0] * qw[1] * qw[2])
                + hy * ((qn[0] * qn[2] * qn[2] + qn[4]) - (qs[0] * qs[2] * qs[2] + qs[4]))
                + hz * (qfr[0] * qfr[2] * qfr[3] - qbk[0] * qbk[2] * qbk[3]);
          du[3] = hx * (qe[0] * qe[1] * qe[3] - qw[0] * qw[1] * qw[3])
                + hy * (qn[0] * qn[2] * qn[3] - qs[0] * qs[2] * qs[3])
                + hz * ((qfr[0] * qfr[3] * qfr[3] + qfr[4]) - (qbk[0] * qbk[3] * qbk[3] + qbk[4]));
          du[4] = hx * ((ue[4] + qe[4]) * qe[1] - (uw[4] + qw[4]) * qw[1])
                + hy * ((un[4] + qn[4]) * qn[2] - (us[4] + qs[4]) * qs[2])
                + hz * ((ufr[4] + qfr[4]) * qfr[3] - (ubk[4] + qbk[4]) * qbk[3]);
          du[5] = hx * (qe[0] * qe[5] * qe[1] - qw[0] * qw[5] * qw[1])
                + hy * (qn[0] * qn[5] * qn[2] - qs[0] * qs[5] * qs[2])
                + hz * (qfr[0] * qfr[5] * qfr[3] - qbk[0] * qbk[5] * qbk[3]);
          int eidx = (ek * SXY_E + ej * SX + ei) * 6;
          pred_state(uw, qw, du, &qw_h[eidx]);
          pred_state(ue, qe, du, &qe_h[eidx]);
          pred_state(us, qs, du, &qs_h[eidx]);
          pred_state(un, qn, du, &qn_h[eidx]);
          pred_state(ubk, qbk, du, &qb_h[eidx]);
          pred_state(ufr, qfr, du, &qf_h[eidx]);
        }}
      }}
    }}

#ifdef _OPENMP
#pragma omp parallel for schedule(static)
#endif
    for (int k = 0; k < NZ; ++k) {{
      int ek = k + 1;
      for (int j = 0; j < NY; ++j) {{
        int ej = j + 1;
        for (int fi = 0; fi <= NX; ++fi) {{
          const double *ql = &qe_h[(ek * SXY_E + ej * SX + fi) * 6];
          const double *qr = &qw_h[(ek * SXY_E + ej * SX + fi + 1) * 6];
          double f[6];
          hllc_flux_3d(ql[0], ql[1], ql[2], ql[3], ql[4], ql[5],
                       qr[0], qr[1], qr[2], qr[3], qr[4], qr[5], f);
          if (VISCOUS) {{
            double pln[6], prn[6], plu[6], pld[6], pru[6], prd[6], plf[6], plb[6], prf[6], prb[6];
            prim_at(rho, ru, rv, rw, en, ry, fi - 1, j, k, pln);
            prim_at(rho, ru, rv, rw, en, ry, fi, j, k, prn);
            double tl = pln[4] / (pln[0] * R_GAS);
            double tr = prn[4] / (prn[0] * R_GAS);
            double muf = sutherland(0.5 * (tl + tr));
            double dudx = (prn[1] - pln[1]) * inv_dx;
            double dvdx = (prn[2] - pln[2]) * inv_dx;
            double dwdx = (prn[3] - pln[3]) * inv_dx;
            prim_at(rho, ru, rv, rw, en, ry, fi - 1, j + 1, k, plu);
            prim_at(rho, ru, rv, rw, en, ry, fi - 1, j - 1, k, pld);
            prim_at(rho, ru, rv, rw, en, ry, fi, j + 1, k, pru);
            prim_at(rho, ru, rv, rw, en, ry, fi, j - 1, k, prd);
            double dudy = 0.5 * ((plu[1] - pld[1]) + (pru[1] - prd[1])) * inv_2dy;
            double dvdy = 0.5 * ((plu[2] - pld[2]) + (pru[2] - prd[2])) * inv_2dy;
            prim_at(rho, ru, rv, rw, en, ry, fi - 1, j, k + 1, plf);
            prim_at(rho, ru, rv, rw, en, ry, fi - 1, j, k - 1, plb);
            prim_at(rho, ru, rv, rw, en, ry, fi, j, k + 1, prf);
            prim_at(rho, ru, rv, rw, en, ry, fi, j, k - 1, prb);
            double dudz = 0.5 * ((plf[1] - plb[1]) + (prf[1] - prb[1])) * inv_2dz;
            double dwdz = 0.5 * ((plf[3] - plb[3]) + (prf[3] - prb[3])) * inv_2dz;
            double divu = dudx + dvdy + dwdz;
            double txx = muf * (2.0 * dudx - (2.0 / 3.0) * divu);
            double txy = muf * (dudy + dvdx);
            double txz = muf * (dudz + dwdx);
            double kf = muf * cp / PRANDTL;
            double qx = -kf * (tr - tl) * inv_dx;
            double jx = -(muf / SCHMIDT) * (prn[5] - pln[5]) * inv_dx;
            f[1] -= txx; f[2] -= txy; f[3] -= txz;
            f[4] -= (0.5 * (pln[1] + prn[1]) * txx + 0.5 * (pln[2] + prn[2]) * txy
                   + 0.5 * (pln[3] + prn[3]) * txz - qx);
            f[5] += jx;
          }}
          memcpy(&fx[((k * NY + j) * (NX + 1) + fi) * 6], f, 6 * sizeof(double));
        }}
      }}
    }}

#ifdef _OPENMP
#pragma omp parallel for schedule(static)
#endif
    for (int k = 0; k < NZ; ++k) {{
      int ek = k + 1;
      for (int fj = 0; fj <= NY; ++fj) {{
        for (int i = 0; i < NX; ++i) {{
          int ei = i + 1;
          const double *ql = &qn_h[(ek * SXY_E + fj * SX + ei) * 6];
          const double *qr = &qs_h[(ek * SXY_E + (fj + 1) * SX + ei) * 6];
          double fl[6];
          hllc_flux_3d(ql[0], ql[2], ql[1], ql[3], ql[4], ql[5],
                       qr[0], qr[2], qr[1], qr[3], qr[4], qr[5], fl);
          double f[6] = {{fl[0], fl[2], fl[1], fl[3], fl[4], fl[5]}};
          if (VISCOUS) {{
            double pdn[6], pun[6], pdr[6], pdl[6], pur[6], pul[6], pdf[6], pdb[6], puf[6], pub[6];
            prim_at(rho, ru, rv, rw, en, ry, i, fj - 1, k, pdn);
            prim_at(rho, ru, rv, rw, en, ry, i, fj, k, pun);
            double td = pdn[4] / (pdn[0] * R_GAS);
            double tu = pun[4] / (pun[0] * R_GAS);
            double muf = sutherland(0.5 * (td + tu));
            double dudy = (pun[1] - pdn[1]) * inv_dy;
            double dvdy = (pun[2] - pdn[2]) * inv_dy;
            double dwdy = (pun[3] - pdn[3]) * inv_dy;
            prim_at(rho, ru, rv, rw, en, ry, i + 1, fj - 1, k, pdr);
            prim_at(rho, ru, rv, rw, en, ry, i - 1, fj - 1, k, pdl);
            prim_at(rho, ru, rv, rw, en, ry, i + 1, fj, k, pur);
            prim_at(rho, ru, rv, rw, en, ry, i - 1, fj, k, pul);
            double dudx = 0.5 * ((pdr[1] - pdl[1]) + (pur[1] - pul[1])) * inv_2dx;
            double dvdx = 0.5 * ((pdr[2] - pdl[2]) + (pur[2] - pul[2])) * inv_2dx;
            prim_at(rho, ru, rv, rw, en, ry, i, fj - 1, k + 1, pdf);
            prim_at(rho, ru, rv, rw, en, ry, i, fj - 1, k - 1, pdb);
            prim_at(rho, ru, rv, rw, en, ry, i, fj, k + 1, puf);
            prim_at(rho, ru, rv, rw, en, ry, i, fj, k - 1, pub);
            double dvdz = 0.5 * ((pdf[2] - pdb[2]) + (puf[2] - pub[2])) * inv_2dz;
            double dwdz = 0.5 * ((pdf[3] - pdb[3]) + (puf[3] - pub[3])) * inv_2dz;
            double divu = dudx + dvdy + dwdz;
            double tyy = muf * (2.0 * dvdy - (2.0 / 3.0) * divu);
            double txy = muf * (dudy + dvdx);
            double tyz = muf * (dwdy + dvdz);
            double kf = muf * cp / PRANDTL;
            double qy = -kf * (tu - td) * inv_dy;
            double jy = -(muf / SCHMIDT) * (pun[5] - pdn[5]) * inv_dy;
            f[1] -= txy; f[2] -= tyy; f[3] -= tyz;
            f[4] -= (0.5 * (pdn[1] + pun[1]) * txy + 0.5 * (pdn[2] + pun[2]) * tyy
                   + 0.5 * (pdn[3] + pun[3]) * tyz - qy);
            f[5] += jy;
          }}
          memcpy(&fy[((k * (NY + 1) + fj) * NX + i) * 6], f, 6 * sizeof(double));
        }}
      }}
    }}

#ifdef _OPENMP
#pragma omp parallel for schedule(static)
#endif
    for (int fk = 0; fk <= NZ; ++fk) {{
      for (int j = 0; j < NY; ++j) {{
        int ej = j + 1;
        for (int i = 0; i < NX; ++i) {{
          int ei = i + 1;
          const double *ql = &qf_h[(fk * SXY_E + ej * SX + ei) * 6];
          const double *qr = &qb_h[((fk + 1) * SXY_E + ej * SX + ei) * 6];
          double fl[6];
          hllc_flux_3d(ql[0], ql[3], ql[1], ql[2], ql[4], ql[5],
                       qr[0], qr[3], qr[1], qr[2], qr[4], qr[5], fl);
          double f[6] = {{fl[0], fl[2], fl[3], fl[1], fl[4], fl[5]}};
          if (VISCOUS) {{
            double pbn[6], pfn[6], pbr[6], pbl[6], pfr[6], pfl[6], pbu[6], pbd[6], pfu[6], pfd[6];
            prim_at(rho, ru, rv, rw, en, ry, i, j, fk - 1, pbn);
            prim_at(rho, ru, rv, rw, en, ry, i, j, fk, pfn);
            double tb = pbn[4] / (pbn[0] * R_GAS);
            double tf = pfn[4] / (pfn[0] * R_GAS);
            double muf = sutherland(0.5 * (tb + tf));
            double dudz = (pfn[1] - pbn[1]) * inv_dz;
            double dvdz = (pfn[2] - pbn[2]) * inv_dz;
            double dwdz = (pfn[3] - pbn[3]) * inv_dz;
            prim_at(rho, ru, rv, rw, en, ry, i + 1, j, fk - 1, pbr);
            prim_at(rho, ru, rv, rw, en, ry, i - 1, j, fk - 1, pbl);
            prim_at(rho, ru, rv, rw, en, ry, i + 1, j, fk, pfr);
            prim_at(rho, ru, rv, rw, en, ry, i - 1, j, fk, pfl);
            double dudx = 0.5 * ((pbr[1] - pbl[1]) + (pfr[1] - pfl[1])) * inv_2dx;
            double dwdx = 0.5 * ((pbr[3] - pbl[3]) + (pfr[3] - pfl[3])) * inv_2dx;
            prim_at(rho, ru, rv, rw, en, ry, i, j + 1, fk - 1, pbu);
            prim_at(rho, ru, rv, rw, en, ry, i, j - 1, fk - 1, pbd);
            prim_at(rho, ru, rv, rw, en, ry, i, j + 1, fk, pfu);
            prim_at(rho, ru, rv, rw, en, ry, i, j - 1, fk, pfd);
            double dvdy = 0.5 * ((pbu[2] - pbd[2]) + (pfu[2] - pfd[2])) * inv_2dy;
            double dwdy = 0.5 * ((pbu[3] - pbd[3]) + (pfu[3] - pfd[3])) * inv_2dy;
            double divu = dudx + dvdy + dwdz;
            double tzz = muf * (2.0 * dwdz - (2.0 / 3.0) * divu);
            double txz = muf * (dudz + dwdx);
            double tyz = muf * (dvdz + dwdy);
            double kf = muf * cp / PRANDTL;
            double qz = -kf * (tf - tb) * inv_dz;
            double jz = -(muf / SCHMIDT) * (pfn[5] - pbn[5]) * inv_dz;
            f[1] -= txz; f[2] -= tyz; f[3] -= tzz;
            f[4] -= (0.5 * (pbn[1] + pfn[1]) * txz + 0.5 * (pbn[2] + pfn[2]) * tyz
                   + 0.5 * (pbn[3] + pfn[3]) * tzz - qz);
            f[5] += jz;
          }}
          memcpy(&fz[((fk * NY + j) * NX + i) * 6], f, 6 * sizeof(double));
        }}
      }}
    }}

#ifdef _OPENMP
#pragma omp parallel for schedule(static)
#endif
    for (int k = 0; k < NZ; ++k) {{
      for (int j = 0; j < NY; ++j) {{
        for (int i = 0; i < NX; ++i) {{
          int idx = k * SXY + j * NX + i;
          const double *fxl = &fx[((k * NY + j) * (NX + 1) + i) * 6];
          const double *fxr = &fx[((k * NY + j) * (NX + 1) + i + 1) * 6];
          const double *fyd = &fy[((k * (NY + 1) + j) * NX + i) * 6];
          const double *fyu = &fy[((k * (NY + 1) + j + 1) * NX + i) * 6];
          const double *fzb = &fz[((k * NY + j) * NX + i) * 6];
          const double *fzf = &fz[(((k + 1) * NY + j) * NX + i) * 6];
          double rn = rho[idx] + dtdx * (fxl[0] - fxr[0]) + dtdy * (fyd[0] - fyu[0]) + dtdz * (fzb[0] - fzf[0]);
          if (rn < RHO_FLOOR) rn = RHO_FLOOR;
          double run = ru[idx] + dtdx * (fxl[1] - fxr[1]) + dtdy * (fyd[1] - fyu[1]) + dtdz * (fzb[1] - fzf[1]);
          double rvn = rv[idx] + dtdx * (fxl[2] - fxr[2]) + dtdy * (fyd[2] - fyu[2]) + dtdz * (fzb[2] - fzf[2]);
          double rwn = rw[idx] + dtdx * (fxl[3] - fxr[3]) + dtdy * (fyd[3] - fyu[3]) + dtdz * (fzb[3] - fzf[3]);
          double en_n = en[idx] + dtdx * (fxl[4] - fxr[4]) + dtdy * (fyd[4] - fyu[4]) + dtdz * (fzb[4] - fzf[4]);
          double ryn = ry[idx] + dtdx * (fxl[5] - fxr[5]) + dtdy * (fyd[5] - fyu[5]) + dtdz * (fzb[5] - fzf[5]);
          if (ryn < 0.0) ryn = 0.0;
          if (ryn > rn) ryn = rn;
          double pn = p_from_cons(rn, run, rvn, rwn, en_n, ryn);
          if (pn < P_FLOOR) {{
            double ir = 1.0 / rn;
            en_n = P_FLOOR / (GAMMA - 1.0)
                 + 0.5 * (run * run + rvn * rvn + rwn * rwn) * ir
                 + rn * Q_HEAT * (1.0 - ryn * ir);
          }}
          rho[idx] = rn; ru[idx] = run; rv[idx] = rvn; rw[idx] = rwn; en[idx] = en_n; ry[idx] = ryn;
        }}
      }}
    }}

    react_substep(rho, ru, rv, rw, en, ry, 0.5 * DT);
  }}
  double elapsed_ms = wall_time_ms() - t0;

  double dv = DX * DY * DZ;
  double mass = 0.0, etot = 0.0, ysum = 0.0;
  for (int idx = 0; idx < NP; ++idx) {{
    mass += rho[idx];
    etot += en[idx];
    ysum += ry[idx] / rho[idx];
  }}
  printf("wall_ms=%.6f mass=%.17g energy=%.17g mean_y=%.17g\\n",
         elapsed_ms, mass * dv, etot * dv, ysum / (double)NP);

  if (dump_path != NULL) {{
    FILE *fp = fopen(dump_path, "wb");
    if (fp != NULL) {{
      fwrite(rho, sizeof(double), (size_t)NP, fp);
      fwrite(ru, sizeof(double), (size_t)NP, fp);
      fwrite(rv, sizeof(double), (size_t)NP, fp);
      fwrite(rw, sizeof(double), (size_t)NP, fp);
      fwrite(en, sizeof(double), (size_t)NP, fp);
      fwrite(ry, sizeof(double), (size_t)NP, fp);
      fclose(fp);
    }}
  }}

  free(rho); free(ru); free(rv); free(rw); free(en); free(ry);
  free(qw_h); free(qe_h); free(qs_h); free(qn_h); free(qb_h); free(qf_h);
  free(fx); free(fy); free(fz);
  return 0;
}}
"""
    return EmittedC993D(
        name=name,
        solver_kind="compressible_reacting_3d",
        source_code=code,
        nx=nx,
        ny=ny,
        nz=nz,
        steps=int(steps),
    )
