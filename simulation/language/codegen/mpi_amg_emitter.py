"""Standalone ISO C99 + MPI (`mpicc -O3`) distributed solver emitters and live runner.

Generates zero-dependency C99 source strings that compile cleanly with MPI (`MPI_Isend`,
`MPI_Irecv`, `MPI_Waitall`, `MPI_Allreduce`) without storing `.c`/`.h` files inside core
packages (`A0.49`):
  - `emit_mpi_poisson_mgpcg_c99`: 1D/2D domain-decomposed 2D Poisson solver with non-blocking
    halo exchange, distributed geometric/AMG-style MGPCG V-cycle preconditioner (global-parity
    symmetric Red-Black/Black-Red Gauss-Seidel smoother, full-weighting restriction, bilinear
    prolongation), and inlined sparse banded direct LU solver with partial pivoting for the
    coarsest level and direct-solver fallback mode.
  - `emit_mpi_acoustic_fdtd_c99`: 1D/2D domain-decomposed 2D explicit leapfrog acoustic wave
    FDTD solver with non-blocking halo exchange and global energy reduction.
  - `compile_mpi`, `run_mpi_executable`, and `compile_and_run_mpi`: live build and execution
    helpers using `/opt/anaconda3/bin/mpicc` and `/opt/anaconda3/bin/mpiexec` (falling back to
    `PATH`).
"""

from __future__ import annotations

from dataclasses import dataclass
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
from typing import Mapping, Sequence


_MPIEXEC_IS_HYDRA_CACHE: dict[str, bool] = {}


class MPIRuntimeError(RuntimeError):
    """Raised when MPI toolchain lookup, compilation, or execution fails."""


@dataclass(frozen=True)
class MPIRunResult:
    """Execution output, timing, and parsed key-value payload from an MPI binary run."""

    source_path: Path
    executable_path: Path
    nprocs: int
    returncode: int
    stdout: str
    stderr: str
    wall_time_s: float
    payload: dict[str, float | int | str]


def _resolve_mpi_tool(name: str) -> str:
    candidate = Path("/opt/anaconda3/bin") / name
    if candidate.is_file() and os.access(candidate, os.X_OK):
        return str(candidate)
    found = shutil.which(name)
    if found is not None:
        return found
    raise MPIRuntimeError(f"MPI tool '{name}' was not found in /opt/anaconda3/bin or PATH")


def _mpi_compile_env(mpicc: str) -> dict[str, str]:
    env = dict(os.environ)
    if env.get("MPICH_CC") or env.get("OMPI_CC"):
        return env
    try:
        proc = subprocess.run([mpicc, "-show"], capture_output=True, text=True, check=False)
        tokens = proc.stdout.strip().split()
        if tokens:
            base_cc = tokens[0]
            if not (os.path.isfile(base_cc) and os.access(base_cc, os.X_OK)) and shutil.which(
                base_cc
            ) is None:
                fallback = shutil.which("clang") or shutil.which("cc") or shutil.which("gcc")
                if fallback is not None:
                    env["MPICH_CC"] = fallback
                    env["OMPI_CC"] = fallback
    except OSError:
        pass
    return env


def _parse_payload(stdout: str) -> dict[str, float | int | str]:
    payload: dict[str, float | int | str] = {}
    for line in stdout.splitlines():
        line = line.strip()
        if not line or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip()
        if not key:
            continue
        try:
            if any(ch in val for ch in (".", "e", "E")):
                payload[key] = float(val)
            else:
                payload[key] = int(val)
        except ValueError:
            payload[key] = val
    return payload


def compile_mpi(
    source_code: str,
    *,
    work_dir: Path | str | None = None,
    stem: str = "mpi_kernel",
    cflags: Sequence[str] = ("-std=c99", "-O3", "-Wall", "-Wextra"),
) -> tuple[Path, Path]:
    """Write `source_code` to `work_dir` and compile it with `mpicc`."""
    mpicc = _resolve_mpi_tool("mpicc")
    if work_dir is None:
        base_dir = Path(tempfile.mkdtemp(prefix="pe_mpi_"))
    else:
        base_dir = Path(work_dir)
        base_dir.mkdir(parents=True, exist_ok=True)
    from simulation.language.codegen._c_common import safe_stem

    safe = safe_stem(stem, "mpi_kernel")
    src_path = base_dir / f"{safe}.c"
    exe_path = base_dir / safe
    src_path.write_text(source_code, encoding="utf-8")

    cmd = [mpicc, *cflags, "-fno-fast-math", "-ffp-contract=off", str(src_path), "-o", str(exe_path), "-lm"]
    env = _mpi_compile_env(mpicc)
    proc = subprocess.run(cmd, capture_output=True, text=True, env=env, check=False)
    if proc.returncode != 0:
        raise MPIRuntimeError(
            f"mpicc failed (exit {proc.returncode}):\ncmd: {' '.join(cmd)}\n"
            f"stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
        )
    return src_path, exe_path


def _mpiexec_is_hydra(mpiexec: str) -> bool:
    cached = _MPIEXEC_IS_HYDRA_CACHE.get(mpiexec)
    if cached is not None:
        return cached
    is_hydra = False
    try:
        proc = subprocess.run([mpiexec, "--version"], capture_output=True, text=True, check=False, timeout=5.0)
        blob = (proc.stdout + "\n" + proc.stderr).upper()
        is_hydra = "HYDRA" in blob or "MPICH" in blob
    except (OSError, subprocess.SubprocessError):
        is_hydra = False
    _MPIEXEC_IS_HYDRA_CACHE[mpiexec] = is_hydra
    return is_hydra


def _mpi_run_env(extra_env: Mapping[str, str] | None = None) -> dict[str, str]:
    """Return runtime environment avoiding macOS MPICH 4.3.2 OFI/utun hang and exit 143."""
    env = dict(os.environ)
    if sys.platform == "darwin":
        env.setdefault("FI_PROVIDER", "tcp")
        env.setdefault(
            "MPICH_OFI_SKIP_NIC",
            "utun0,utun1,utun2,utun3,utun4,utun5,utun6,utun7,awdl0,llw0,gif0,stf0",
        )
    if extra_env:
        env.update(extra_env)
    return env


def run_mpi_executable(
    executable_path: Path | str,
    *,
    source_path: Path | str | None = None,
    nprocs: int = 2,
    extra_args: Sequence[str] = (),
    timeout: float = 120.0,
    env: Mapping[str, str] | None = None,
) -> MPIRunResult:
    """Execute a compiled MPI binary via `mpiexec -n <nprocs>` and capture payload."""
    if nprocs < 1:
        raise ValueError("nprocs must be >= 1")
    mpiexec = _resolve_mpi_tool("mpiexec")
    exe = Path(executable_path)
    src = exe.with_suffix(".c") if source_path is None else Path(source_path)
    cmd = [mpiexec]
    has_host_flag = any(
        tok in ("-hosts", "-host", "-hostfile", "-f", "--host", "--hostfile") for tok in extra_args
    )
    if sys.platform == "darwin" and not has_host_flag and _mpiexec_is_hydra(mpiexec):
        cmd.extend(["-hosts", "127.0.0.1"])
    cmd.extend(["-n", str(int(nprocs)), str(exe), *extra_args])
    run_env = _mpi_run_env(env)
    t0 = time.perf_counter()
    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        env=run_env,
        timeout=timeout,
        check=False,
    )
    wall = time.perf_counter() - t0
    if proc.returncode != 0:
        raise MPIRuntimeError(
            f"mpiexec -n {nprocs} failed (exit {proc.returncode}):\n"
            f"stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
        )
    return MPIRunResult(
        source_path=src,
        executable_path=exe,
        nprocs=int(nprocs),
        returncode=proc.returncode,
        stdout=proc.stdout,
        stderr=proc.stderr,
        wall_time_s=wall,
        payload=_parse_payload(proc.stdout),
    )


def compile_and_run_mpi(
    source_code: str,
    *,
    nprocs: int = 2,
    work_dir: Path | str | None = None,
    extra_args: Sequence[str] = (),
    cflags: Sequence[str] = ("-std=c99", "-O3", "-Wall", "-Wextra"),
    timeout: float = 120.0,
) -> MPIRunResult:
    """Compile ISO C99 + MPI source code and execute it via `mpiexec -n <nprocs>`."""
    if work_dir is None:
        with tempfile.TemporaryDirectory(prefix="pe_mpi_run_") as tmp:
            src, exe = compile_mpi(source_code, work_dir=tmp, cflags=cflags)
            return run_mpi_executable(
                exe, source_path=src, nprocs=nprocs, extra_args=extra_args, timeout=timeout
            )
    src, exe = compile_mpi(source_code, work_dir=work_dir, cflags=cflags)
    return run_mpi_executable(
        exe, source_path=src, nprocs=nprocs, extra_args=extra_args, timeout=timeout
    )


def emit_mpi_poisson_mgpcg_c99(
    nx: int,
    ny: int,
    *,
    lx: float = 1.0,
    ly: float = 1.0,
    tol: float = 1e-13,
    max_iter: int = 500,
    coarse_levels: int = 4,
    nu_smooth: int = 2,
    use_direct_lu: bool = False,
    decomp: str = "1d",
) -> str:
    """Emit standalone ISO C99 + MPI 2D Poisson MGPCG / banded direct LU solver.

    Supports `decomp="1d"` (row-slab) and `decomp="2d"` (Cartesian tiles via `MPI_Cart_create`),
    two-phase non-blocking halo exchange (`MPI_Isend`/`MPI_Irecv`/`MPI_Waitall`) filling all
    faces and diagonal corners, global-parity symmetric Red-Black/Black-Red Gauss-Seidel
    smoothing, full-weighting restriction, bilinear prolongation, and inlined sparse banded
    direct LU with partial pivoting.
    """
    if nx < 3 or ny < 3:
        raise ValueError("nx and ny must be >= 3")
    if decomp not in ("1d", "2d"):
        raise ValueError("decomp must be '1d' or '2d'")
    is_2d = 1 if decomp == "2d" else 0
    direct_flag = 1 if use_direct_lu else 0

    return f"""/* Auto-generated standalone ISO C99 + MPI 2D Poisson MGPCG / Direct LU solver. */
#include <math.h>
#include <mpi.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifndef M_PI
#define M_PI 3.14159265358979323846264338327950288
#endif

#define MAX_LEVELS 10

typedef struct {{
    int nx, ny;
    int i0, i1, lnx;
    int j0, j1, lny;
    int stride;
    double hx, hy;
    double inv_hx2, inv_hy2, inv_diag;
    double *u;
    double *f;
    double *r;
    double *send_w, *recv_w;
    double *send_e, *recv_e;
}} Level;

typedef struct {{
    MPI_Comm comm;
    int rank, nprocs;
    int dims[2];
    int coords[2];
    int nbr_w, nbr_e, nbr_s, nbr_n;
    int is_2d;
}} CartCtx;

static void *xcalloc(size_t count, size_t size) {{
    void *p = calloc(count > 0 ? count : 1, size);
    if (!p) {{
        fprintf(stderr, "allocation failed\\n");
        MPI_Abort(MPI_COMM_WORLD, 1);
    }}
    return p;
}}

static double exact_u(double x, double y, double lx, double ly) {{
    return sin(M_PI * x / lx) * sin(M_PI * y / ly)
         + 0.35 * sin(2.0 * M_PI * x / lx) * sin(3.0 * M_PI * y / ly);
}}

static double exact_rhs(double x, double y, double lx, double ly) {{
    double kx1 = M_PI / lx, ky1 = M_PI / ly;
    double kx2 = 2.0 * M_PI / lx, ky2 = 3.0 * M_PI / ly;
    return (kx1 * kx1 + ky1 * ky1) * sin(kx1 * x) * sin(ky1 * y)
         + 0.35 * (kx2 * kx2 + ky2 * ky2) * sin(kx2 * x) * sin(ky2 * y);
}}

static void halo_exchange(Level *lv, double *arr, const CartCtx *ctx, int tag_base) {{
    int str = lv->stride;
    int lnx = lv->lnx;
    int lny = lv->lny;
    MPI_Request reqs[4];
    int nreq = 0;

    if (lnx <= 0 || lny <= 0) {{
        return;
    }}

    /* Phase 1: west-east exchange for interior rows. */
    if (ctx->nbr_w != MPI_PROC_NULL) {{
        for (int jl = 1; jl <= lny; ++jl) {{
            lv->send_w[jl - 1] = arr[jl * str + 1];
        }}
        MPI_Irecv(lv->recv_w, lny, MPI_DOUBLE, ctx->nbr_w, tag_base + 0, ctx->comm, &reqs[nreq++]);
        MPI_Isend(lv->send_w, lny, MPI_DOUBLE, ctx->nbr_w, tag_base + 1, ctx->comm, &reqs[nreq++]);
    }}
    if (ctx->nbr_e != MPI_PROC_NULL) {{
        for (int jl = 1; jl <= lny; ++jl) {{
            lv->send_e[jl - 1] = arr[jl * str + lnx];
        }}
        MPI_Irecv(lv->recv_e, lny, MPI_DOUBLE, ctx->nbr_e, tag_base + 1, ctx->comm, &reqs[nreq++]);
        MPI_Isend(lv->send_e, lny, MPI_DOUBLE, ctx->nbr_e, tag_base + 0, ctx->comm, &reqs[nreq++]);
    }}
    if (nreq > 0) {{
        MPI_Waitall(nreq, reqs, MPI_STATUSES_IGNORE);
    }}
    if (ctx->nbr_w != MPI_PROC_NULL) {{
        for (int jl = 1; jl <= lny; ++jl) {{
            arr[jl * str + 0] = lv->recv_w[jl - 1];
        }}
    }}
    if (ctx->nbr_e != MPI_PROC_NULL) {{
        for (int jl = 1; jl <= lny; ++jl) {{
            arr[jl * str + lnx + 1] = lv->recv_e[jl - 1];
        }}
    }}

    /* Phase 2: south-north exchange across full width [0, lnx + 1] to populate corners. */
    nreq = 0;
    if (ctx->nbr_s != MPI_PROC_NULL) {{
        MPI_Irecv(&arr[0], str, MPI_DOUBLE, ctx->nbr_s, tag_base + 2, ctx->comm, &reqs[nreq++]);
        MPI_Isend(&arr[str], str, MPI_DOUBLE, ctx->nbr_s, tag_base + 3, ctx->comm, &reqs[nreq++]);
    }}
    if (ctx->nbr_n != MPI_PROC_NULL) {{
        MPI_Irecv(&arr[(lny + 1) * str], str, MPI_DOUBLE, ctx->nbr_n, tag_base + 3, ctx->comm, &reqs[nreq++]);
        MPI_Isend(&arr[lny * str], str, MPI_DOUBLE, ctx->nbr_n, tag_base + 2, ctx->comm, &reqs[nreq++]);
    }}
    if (nreq > 0) {{
        MPI_Waitall(nreq, reqs, MPI_STATUSES_IGNORE);
    }}
}}

static void apply_operator(Level *lv, const double *x, double *y, const CartCtx *ctx, int tag_base) {{
    /* Caller exchanges halos on mutable x buffer before invoking apply_operator. */
    (void)ctx;
    (void)tag_base;
    int str = lv->stride;
    double ix2 = lv->inv_hx2;
    double iy2 = lv->inv_hy2;
    double diag = 2.0 * (ix2 + iy2);
    for (int jl = 1; jl <= lv->lny; ++jl) {{
        int row = jl * str;
        for (int il = 1; il <= lv->lnx; ++il) {{
            int k = row + il;
            y[k] = diag * x[k] - ix2 * (x[k - 1] + x[k + 1]) - iy2 * (x[k - str] + x[k + str]);
        }}
    }}
}}

static double global_dot(const Level *lv, const double *a, const double *b, const CartCtx *ctx) {{
    double local_sum = 0.0;
    int str = lv->stride;
    for (int jl = 1; jl <= lv->lny; ++jl) {{
        int row = jl * str;
        for (int il = 1; il <= lv->lnx; ++il) {{
            local_sum += a[row + il] * b[row + il];
        }}
    }}
    double global_sum = 0.0;
    MPI_Allreduce(&local_sum, &global_sum, 1, MPI_DOUBLE, MPI_SUM, ctx->comm);
    return global_sum;
}}

static void rb_gs_sweep(Level *lv, double *u, const double *f, int color, const CartCtx *ctx, int tag_base) {{
    int str = lv->stride;
    double ix2 = lv->inv_hx2;
    double iy2 = lv->inv_hy2;
    double invd = lv->inv_diag;
    for (int jl = 1; jl <= lv->lny; ++jl) {{
        int jg = lv->j0 + (jl - 1);
        int row = jl * str;
        for (int il = 1; il <= lv->lnx; ++il) {{
            int ig = lv->i0 + (il - 1);
            if (((ig + jg) & 1) == color) {{
                int k = row + il;
                double rhs = f[k] + ix2 * (u[k - 1] + u[k + 1]) + iy2 * (u[k - str] + u[k + str]);
                u[k] = rhs * invd;
            }}
        }}
    }}
    halo_exchange(lv, u, ctx, tag_base);
}}

static void compute_residual(Level *lv, double *u, const double *f, double *r, const CartCtx *ctx, int tag_base) {{
    halo_exchange(lv, u, ctx, tag_base);
    int str = lv->stride;
    double ix2 = lv->inv_hx2;
    double iy2 = lv->inv_hy2;
    double diag = 2.0 * (ix2 + iy2);
    for (int jl = 1; jl <= lv->lny; ++jl) {{
        int row = jl * str;
        for (int il = 1; il <= lv->lnx; ++il) {{
            int k = row + il;
            double au = diag * u[k] - ix2 * (u[k - 1] + u[k + 1]) - iy2 * (u[k - str] + u[k + str]);
            r[k] = f[k] - au;
        }}
    }}
}}

/* Exact banded direct LU solver with partial pivoting for 2D Poisson (nx x ny). */
static void banded_poisson_lu_solve(int nx, int ny, double inv_hx2, double inv_hy2,
                                    const double *rhs, double *sol) {{
    int n = nx * ny;
    int kl = nx;
    int ku = nx;
    int width = kl + ku;
    int ld = kl + width + 1;
    double diag = 2.0 * (inv_hx2 + inv_hy2);
    double *ab = (double *)xcalloc((size_t)n * (size_t)ld, sizeof(double));
    int *piv = (int *)xcalloc((size_t)n, sizeof(int));

    for (int j = 0; j < ny; ++j) {{
        for (int i = 0; i < nx; ++i) {{
            int r = j * nx + i;
            double *row = ab + (size_t)r * (size_t)ld;
            row[kl] = diag;
            if (j > 0) row[-nx + kl] = -inv_hy2;
            if (i > 0) row[-1 + kl] = -inv_hx2;
            if (i + 1 < nx) row[1 + kl] = -inv_hx2;
            if (j + 1 < ny) row[nx + kl] = -inv_hy2;
        }}
    }}

    for (int k = 0; k < n; ++k) {{
        int max_r = k + kl;
        if (max_r >= n) max_r = n - 1;
        int best_r = k;
        double best_v = fabs(ab[(size_t)k * ld + kl]);
        for (int r = k + 1; r <= max_r; ++r) {{
            double v = fabs(ab[(size_t)r * ld + (k - r + kl)]);
            if (v > best_v) {{
                best_v = v;
                best_r = r;
            }}
        }}
        piv[k] = best_r;
        int max_c = k + width;
        if (max_c >= n) max_c = n - 1;
        if (best_r != k) {{
            double *rk = ab + (size_t)k * ld;
            double *rp = ab + (size_t)best_r * ld;
            for (int c = k; c <= max_c; ++c) {{
                double tmp = rk[c - k + kl];
                rk[c - k + kl] = rp[c - best_r + kl];
                rp[c - best_r + kl] = tmp;
            }}
        }}
        double *rk = ab + (size_t)k * ld;
        double dk = rk[kl];
        for (int r = k + 1; r <= max_r; ++r) {{
            double *rr = ab + (size_t)r * ld;
            double fac = rr[k - r + kl] / dk;
            rr[k - r + kl] = fac;
            for (int c = k + 1; c <= max_c; ++c) {{
                rr[c - r + kl] -= fac * rk[c - k + kl];
            }}
        }}
    }}

    for (int i = 0; i < n; ++i) sol[i] = rhs[i];
    for (int k = 0; k < n; ++k) {{
        int pr = piv[k];
        if (pr != k) {{
            double tmp = sol[k];
            sol[k] = sol[pr];
            sol[pr] = tmp;
        }}
        int max_r = k + kl;
        if (max_r >= n) max_r = n - 1;
        double yk = sol[k];
        for (int r = k + 1; r <= max_r; ++r) {{
            sol[r] -= ab[(size_t)r * ld + (k - r + kl)] * yk;
        }}
    }}
    for (int i = n - 1; i >= 0; --i) {{
        double *ri = ab + (size_t)i * ld;
        double s = sol[i];
        int max_c = i + width;
        if (max_c >= n) max_c = n - 1;
        for (int c = i + 1; c <= max_c; ++c) {{
            s -= ri[c - i + kl] * sol[c];
        }}
        sol[i] = s / ri[kl];
    }}

    free(ab);
    free(piv);
}}

/* Full-weighting restriction R = 0.25 * P^T using aligned factor-2 partitioning. */
static void restrict_full_weight(Level *fine, Level *coarse, const CartCtx *ctx, int tag_base) {{
    halo_exchange(fine, fine->r, ctx, tag_base);
    int fs = fine->stride;
    int cs = coarse->stride;
    for (int jl = 1; jl <= coarse->lny; ++jl) {{
        int jc = coarse->j0 + (jl - 1);
        int jfl = (2 * jc + 1) - fine->j0 + 1;
        for (int il = 1; il <= coarse->lnx; ++il) {{
            int ic = coarse->i0 + (il - 1);
            int ifl = (2 * ic + 1) - fine->i0 + 1;
            double v = 0.25 * (
                1.0 * fine->r[jfl * fs + ifl]
                + 0.5 * (fine->r[jfl * fs + ifl - 1] + fine->r[jfl * fs + ifl + 1]
                       + fine->r[(jfl - 1) * fs + ifl] + fine->r[(jfl + 1) * fs + ifl])
                + 0.25 * (fine->r[(jfl - 1) * fs + ifl - 1] + fine->r[(jfl - 1) * fs + ifl + 1]
                        + fine->r[(jfl + 1) * fs + ifl - 1] + fine->r[(jfl + 1) * fs + ifl + 1])
            );
            coarse->f[jl * cs + il] = v;
        }}
    }}
}}

/* Bilinear prolongation u_fine += P u_coarse using aligned factor-2 partitioning. */
static void prolong_add_bilinear(Level *coarse, Level *fine, const CartCtx *ctx, int tag_base) {{
    halo_exchange(coarse, coarse->u, ctx, tag_base);
    int cs = coarse->stride;
    int fs = fine->stride;
    for (int jl = 1; jl <= fine->lny; ++jl) {{
        int jg = fine->j0 + (jl - 1);
        int jc = jg / 2;
        int jodd = jg & 1;
        int jcl = jc - coarse->j0 + 1;
        for (int il = 1; il <= fine->lnx; ++il) {{
            int ig = fine->i0 + (il - 1);
            int ic = ig / 2;
            int iodd = ig & 1;
            int icl = ic - coarse->i0 + 1;
            double add = 0.0;
            if (iodd && jodd) {{
                add = coarse->u[jcl * cs + icl];
            }} else if (!iodd && jodd) {{
                add = 0.5 * (coarse->u[jcl * cs + icl - 1] + coarse->u[jcl * cs + icl]);
            }} else if (iodd && !jodd) {{
                add = 0.5 * (coarse->u[(jcl - 1) * cs + icl] + coarse->u[jcl * cs + icl]);
            }} else {{
                add = 0.25 * (coarse->u[(jcl - 1) * cs + icl - 1] + coarse->u[(jcl - 1) * cs + icl]
                            + coarse->u[jcl * cs + icl - 1] + coarse->u[jcl * cs + icl]);
            }}
            fine->u[jl * fs + il] += add;
        }}
    }}
}}

static void vcycle(Level *levels, int nlevels, int l, int nu, const CartCtx *ctx) {{
    Level *lv = &levels[l];
    size_t ntot = (size_t)lv->stride * (size_t)(lv->lny + 2);
    memset(lv->u, 0, ntot * sizeof(double));

    if (l == nlevels - 1) {{
        int cn = lv->nx * lv->ny;
        double *gb = (double *)xcalloc((size_t)cn, sizeof(double));
        double *lb = (double *)xcalloc((size_t)cn, sizeof(double));
        double *gx = (double *)xcalloc((size_t)cn, sizeof(double));
        for (int jl = 1; jl <= lv->lny; ++jl) {{
            int jg = lv->j0 + (jl - 1);
            for (int il = 1; il <= lv->lnx; ++il) {{
                int ig = lv->i0 + (il - 1);
                lb[jg * lv->nx + ig] = lv->f[jl * lv->stride + il];
            }}
        }}
        MPI_Allreduce(lb, gb, cn, MPI_DOUBLE, MPI_SUM, ctx->comm);
        banded_poisson_lu_solve(lv->nx, lv->ny, lv->inv_hx2, lv->inv_hy2, gb, gx);
        for (int jl = 1; jl <= lv->lny; ++jl) {{
            int jg = lv->j0 + (jl - 1);
            for (int il = 1; il <= lv->lnx; ++il) {{
                int ig = lv->i0 + (il - 1);
                lv->u[jl * lv->stride + il] = gx[jg * lv->nx + ig];
            }}
        }}
        free(gb);
        free(lb);
        free(gx);
        return;
    }}

    int tbase = 100 + l * 40;
    for (int s = 0; s < nu; ++s) {{
        rb_gs_sweep(lv, lv->u, lv->f, 0, ctx, tbase + 0);
        rb_gs_sweep(lv, lv->u, lv->f, 1, ctx, tbase + 4);
    }}
    compute_residual(lv, lv->u, lv->f, lv->r, ctx, tbase + 8);
    restrict_full_weight(lv, &levels[l + 1], ctx, tbase + 12);
    vcycle(levels, nlevels, l + 1, nu, ctx);
    prolong_add_bilinear(&levels[l + 1], lv, ctx, tbase + 16);
    halo_exchange(lv, lv->u, ctx, tbase + 20);
    for (int s = 0; s < nu; ++s) {{
        rb_gs_sweep(lv, lv->u, lv->f, 1, ctx, tbase + 24);
        rb_gs_sweep(lv, lv->u, lv->f, 0, ctx, tbase + 28);
    }}
}}

int main(int argc, char **argv) {{
    MPI_Init(&argc, &argv);
    double t_start = MPI_Wtime();

    const char *dump_path = NULL;
    for (int a = 1; a < argc; ++a) {{
        if (strcmp(argv[a], "--dump") == 0 && a + 1 < argc) {{
            dump_path = argv[a + 1];
            ++a;
        }}
    }}

    const int NX = {int(nx)};
    const int NY = {int(ny)};
    const double LX = {float(lx):.17g};
    const double LY = {float(ly):.17g};
    const double TOL = {float(tol):.17g};
    const int MAX_ITER = {int(max_iter)};
    const int MAX_COARSE = {int(coarse_levels)};
    const int NU_SMOOTH = {int(nu_smooth)};
    const int USE_DIRECT_LU = {direct_flag};
    const int IS_2D = {is_2d};

    CartCtx ctx;
    ctx.is_2d = IS_2D;
    MPI_Comm_size(MPI_COMM_WORLD, &ctx.nprocs);
    if (IS_2D) {{
        ctx.dims[0] = 0;
        ctx.dims[1] = 0;
        MPI_Dims_create(ctx.nprocs, 2, ctx.dims);
        int periods[2] = {{0, 0}};
        MPI_Cart_create(MPI_COMM_WORLD, 2, ctx.dims, periods, 0, &ctx.comm);
        MPI_Comm_rank(ctx.comm, &ctx.rank);
        MPI_Cart_coords(ctx.comm, ctx.rank, 2, ctx.coords);
        MPI_Cart_shift(ctx.comm, 0, 1, &ctx.nbr_w, &ctx.nbr_e);
        MPI_Cart_shift(ctx.comm, 1, 1, &ctx.nbr_s, &ctx.nbr_n);
    }} else {{
        ctx.comm = MPI_COMM_WORLD;
        MPI_Comm_rank(ctx.comm, &ctx.rank);
        ctx.dims[0] = 1;
        ctx.dims[1] = ctx.nprocs;
        ctx.coords[0] = 0;
        ctx.coords[1] = ctx.rank;
        ctx.nbr_w = MPI_PROC_NULL;
        ctx.nbr_e = MPI_PROC_NULL;
        ctx.nbr_s = (ctx.rank > 0) ? ctx.rank - 1 : MPI_PROC_NULL;
        ctx.nbr_n = (ctx.rank + 1 < ctx.nprocs) ? ctx.rank + 1 : MPI_PROC_NULL;
    }}

    /* Build aligned geometric/AMG-style hierarchy (top-down dimensions, bottom-up slices). */
    Level levels[MAX_LEVELS];
    memset(levels, 0, sizeof(levels));
    int nlevels = 1;
    levels[0].nx = NX;
    levels[0].ny = NY;
    if (!USE_DIRECT_LU) {{
        while (nlevels < MAX_COARSE + 1 && nlevels < MAX_LEVELS) {{
            int pnx = levels[nlevels - 1].nx;
            int pny = levels[nlevels - 1].ny;
            if ((pnx % 2) == 0 || (pny % 2) == 0) break;
            int cnx = (pnx - 1) / 2;
            int cny = (pny - 1) / 2;
            if (cnx < 3 || cny < 3) break;
            if (cnx < ctx.dims[0] || cny < ctx.dims[1]) break;
            levels[nlevels].nx = cnx;
            levels[nlevels].ny = cny;
            ++nlevels;
        }}
    }}

    /* Partition coarsest level and map upward by factor 2 for exact 1-halo locality. */
    int cidx = nlevels - 1;
    int px = ctx.dims[0], py = ctx.dims[1];
    int rx = ctx.coords[0], ry = ctx.coords[1];
    levels[cidx].i0 = (levels[cidx].nx * rx) / px;
    levels[cidx].i1 = (levels[cidx].nx * (rx + 1)) / px;
    levels[cidx].j0 = (levels[cidx].ny * ry) / py;
    levels[cidx].j1 = (levels[cidx].ny * (ry + 1)) / py;
    for (int l = cidx - 1; l >= 0; --l) {{
        int ni0 = 2 * levels[l + 1].i0;
        int ni1 = (rx + 1 == px) ? levels[l].nx : 2 * levels[l + 1].i1;
        int nj0 = 2 * levels[l + 1].j0;
        int nj1 = (ry + 1 == py) ? levels[l].ny : 2 * levels[l + 1].j1;
        levels[l].i0 = ni0;
        levels[l].i1 = ni1;
        levels[l].j0 = nj0;
        levels[l].j1 = nj1;
    }}

    for (int l = 0; l < nlevels; ++l) {{
        Level *lv = &levels[l];
        lv->lnx = lv->i1 - lv->i0;
        lv->lny = lv->j1 - lv->j0;
        lv->stride = lv->lnx + 2;
        lv->hx = LX / (double)(lv->nx + 1);
        lv->hy = LY / (double)(lv->ny + 1);
        lv->inv_hx2 = 1.0 / (lv->hx * lv->hx);
        lv->inv_hy2 = 1.0 / (lv->hy * lv->hy);
        lv->inv_diag = 1.0 / (2.0 * (lv->inv_hx2 + lv->inv_hy2));
        size_t ntot = (size_t)lv->stride * (size_t)(lv->lny + 2);
        lv->u = (double *)xcalloc(ntot, sizeof(double));
        lv->f = (double *)xcalloc(ntot, sizeof(double));
        lv->r = (double *)xcalloc(ntot, sizeof(double));
        lv->send_w = (double *)xcalloc((size_t)(lv->lny + 1), sizeof(double));
        lv->recv_w = (double *)xcalloc((size_t)(lv->lny + 1), sizeof(double));
        lv->send_e = (double *)xcalloc((size_t)(lv->lny + 1), sizeof(double));
        lv->recv_e = (double *)xcalloc((size_t)(lv->lny + 1), sizeof(double));
    }}

    Level *top = &levels[0];
    size_t ntot0 = (size_t)top->stride * (size_t)(top->lny + 2);
    double *x = (double *)xcalloc(ntot0, sizeof(double));
    double *b = (double *)xcalloc(ntot0, sizeof(double));
    double *r = (double *)xcalloc(ntot0, sizeof(double));
    double *p = (double *)xcalloc(ntot0, sizeof(double));
    double *ap = (double *)xcalloc(ntot0, sizeof(double));

    for (int jl = 1; jl <= top->lny; ++jl) {{
        double ycoord = (double)(top->j0 + jl) * top->hy;
        for (int il = 1; il <= top->lnx; ++il) {{
            double xcoord = (double)(top->i0 + il) * top->hx;
            b[jl * top->stride + il] = exact_rhs(xcoord, ycoord, LX, LY);
        }}
    }}

    MPI_Barrier(ctx.comm);
    double t_solve0 = MPI_Wtime();
    int iters = 0;

    if (USE_DIRECT_LU) {{
        int n = NX * NY;
        double *lb = (double *)xcalloc((size_t)n, sizeof(double));
        double *gb = (double *)xcalloc((size_t)n, sizeof(double));
        double *gx = (double *)xcalloc((size_t)n, sizeof(double));
        for (int jl = 1; jl <= top->lny; ++jl) {{
            int jg = top->j0 + (jl - 1);
            for (int il = 1; il <= top->lnx; ++il) {{
                int ig = top->i0 + (il - 1);
                lb[jg * NX + ig] = b[jl * top->stride + il];
            }}
        }}
        MPI_Allreduce(lb, gb, n, MPI_DOUBLE, MPI_SUM, ctx.comm);
        banded_poisson_lu_solve(NX, NY, top->inv_hx2, top->inv_hy2, gb, gx);
        for (int jl = 1; jl <= top->lny; ++jl) {{
            int jg = top->j0 + (jl - 1);
            for (int il = 1; il <= top->lnx; ++il) {{
                int ig = top->i0 + (il - 1);
                x[jl * top->stride + il] = gx[jg * NX + ig];
            }}
        }}
        free(lb);
        free(gb);
        free(gx);
        iters = 1;
    }} else {{
        double bnorm = sqrt(global_dot(top, b, b, &ctx));
        if (bnorm < 1e-30) bnorm = 1e-30;
        memcpy(r, b, ntot0 * sizeof(double));
        double rel = sqrt(global_dot(top, r, r, &ctx)) / bnorm;
        if (rel > TOL) {{
            memcpy(top->f, r, ntot0 * sizeof(double));
            vcycle(levels, nlevels, 0, NU_SMOOTH, &ctx);
            memcpy(p, top->u, ntot0 * sizeof(double));
            double rz = global_dot(top, r, top->u, &ctx);

            for (int it = 1; it <= MAX_ITER; ++it) {{
                iters = it;
                halo_exchange(top, p, &ctx, 10);
                apply_operator(top, p, ap, &ctx, 10);
                double pAp = global_dot(top, p, ap, &ctx);
                if (pAp <= 0.0) break;
                double alpha = rz / pAp;
                for (int jl = 1; jl <= top->lny; ++jl) {{
                    int row = jl * top->stride;
                    for (int il = 1; il <= top->lnx; ++il) {{
                        int k = row + il;
                        x[k] += alpha * p[k];
                        r[k] -= alpha * ap[k];
                    }}
                }}
                rel = sqrt(global_dot(top, r, r, &ctx)) / bnorm;
                if (rel <= TOL) break;
                memcpy(top->f, r, ntot0 * sizeof(double));
                vcycle(levels, nlevels, 0, NU_SMOOTH, &ctx);
                double rz_new = global_dot(top, r, top->u, &ctx);
                double beta = (rz != 0.0) ? (rz_new / rz) : 0.0;
                for (int jl = 1; jl <= top->lny; ++jl) {{
                    int row = jl * top->stride;
                    for (int il = 1; il <= top->lnx; ++il) {{
                        int k = row + il;
                        p[k] = top->u[k] + beta * p[k];
                    }}
                }}
                rz = rz_new;
            }}
        }}
    }}

    double solve_time = MPI_Wtime() - t_solve0;

    /* True residual, exact error, L2 norm, and deterministic weighted checksum. */
    compute_residual(top, x, b, r, &ctx, 50);
    double bnorm = sqrt(global_dot(top, b, b, &ctx));
    double rnorm = sqrt(global_dot(top, r, r, &ctx));
    double rel_res = rnorm / (bnorm > 1e-30 ? bnorm : 1e-30);
    double l2_norm = sqrt(global_dot(top, x, x, &ctx));

    double local_max_err = 0.0;
    double local_chk = 0.0;
    for (int jl = 1; jl <= top->lny; ++jl) {{
        int jg = top->j0 + (jl - 1);
        double ycoord = (double)(jg + 1) * top->hy;
        for (int il = 1; il <= top->lnx; ++il) {{
            int ig = top->i0 + (il - 1);
            double xcoord = (double)(ig + 1) * top->hx;
            double v = x[jl * top->stride + il];
            double err = fabs(v - exact_u(xcoord, ycoord, LX, LY));
            if (err > local_max_err) local_max_err = err;
            local_chk += v * (1.0 + 0.01 * (double)(ig + 1) + 0.001 * (double)(jg + 1));
        }}
    }}
    double max_err = 0.0;
    double checksum = 0.0;
    MPI_Allreduce(&local_max_err, &max_err, 1, MPI_DOUBLE, MPI_MAX, ctx.comm);
    MPI_Allreduce(&local_chk, &checksum, 1, MPI_DOUBLE, MPI_SUM, ctx.comm);

    if (dump_path != NULL) {{
        int n = NX * NY;
        double *lu = (double *)xcalloc((size_t)n, sizeof(double));
        double *gu = (double *)xcalloc((size_t)n, sizeof(double));
        for (int jl = 1; jl <= top->lny; ++jl) {{
            int jg = top->j0 + (jl - 1);
            for (int il = 1; il <= top->lnx; ++il) {{
                int ig = top->i0 + (il - 1);
                lu[jg * NX + ig] = x[jl * top->stride + il];
            }}
        }}
        MPI_Reduce(lu, gu, n, MPI_DOUBLE, MPI_SUM, 0, ctx.comm);
        if (ctx.rank == 0) {{
            FILE *fp = fopen(dump_path, "w");
            if (fp) {{
                fprintf(fp, "%d %d\\n", NX, NY);
                for (int k = 0; k < n; ++k) {{
                    fprintf(fp, "%.17g\\n", gu[k]);
                }}
                fclose(fp);
            }}
        }}
        free(lu);
        free(gu);
    }}

    double wall_time = MPI_Wtime() - t_start;
    if (ctx.rank == 0) {{
        printf("solver=%s\\n", USE_DIRECT_LU ? "mpi-banded-lu" : "mpi-mgpcg");
        printf("decomp=%s\\n", IS_2D ? "2d" : "1d");
        printf("nprocs=%d\\n", ctx.nprocs);
        printf("nx=%d\\n", NX);
        printf("ny=%d\\n", NY);
        printf("levels=%d\\n", nlevels);
        printf("iterations=%d\\n", iters);
        printf("rel_residual=%.17g\\n", rel_res);
        printf("max_err_exact=%.17g\\n", max_err);
        printf("l2_norm=%.17g\\n", l2_norm);
        printf("checksum=%.17g\\n", checksum);
        printf("solve_time_s=%.17g\\n", solve_time);
        printf("wall_time_s=%.17g\\n", wall_time);
    }}

    free(x);
    free(b);
    free(r);
    free(p);
    free(ap);
    for (int l = 0; l < nlevels; ++l) {{
        free(levels[l].u);
        free(levels[l].f);
        free(levels[l].r);
        free(levels[l].send_w);
        free(levels[l].recv_w);
        free(levels[l].send_e);
        free(levels[l].recv_e);
    }}
    if (IS_2D) MPI_Comm_free(&ctx.comm);
    MPI_Finalize();
    return 0;
}}
"""


def emit_mpi_acoustic_fdtd_c99(
    nx: int,
    ny: int,
    steps: int,
    *,
    lx: float = 1.0,
    ly: float = 1.0,
    c: float = 343.0,
    dt: float | None = None,
    decomp: str = "1d",
) -> str:
    """Emit standalone ISO C99 + MPI 2D acoustic wave leapfrog FDTD solver.

    Supports `decomp="1d"` (row-slab) and `decomp="2d"` (Cartesian tiles via `MPI_Cart_create`),
    non-blocking halo exchange (`MPI_Isend`/`MPI_Irecv`/`MPI_Waitall`) every time step, and
    global discrete wave energy reduction via `MPI_Allreduce`.
    """
    if nx < 4 or ny < 4 or steps < 1:
        raise ValueError("nx, ny must be >= 4 and steps >= 1")
    if decomp not in ("1d", "2d"):
        raise ValueError("decomp must be '1d' or '2d'")
    dx = float(lx) / (nx + 1)
    dy = float(ly) / (ny + 1)
    if dt is None:
        dt_val = 0.45 / (float(c) * math.sqrt(1.0 / (dx * dx) + 1.0 / (dy * dy)))
    else:
        dt_val = float(dt)
    is_2d = 1 if decomp == "2d" else 0

    return f"""/* Auto-generated standalone ISO C99 + MPI 2D acoustic wave FDTD solver. */
#include <math.h>
#include <mpi.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {{
    MPI_Comm comm;
    int rank, nprocs;
    int dims[2];
    int coords[2];
    int nbr_w, nbr_e, nbr_s, nbr_n;
    int i0, i1, lnx;
    int j0, j1, lny;
    int stride;
    double *send_w, *recv_w;
    double *send_e, *recv_e;
}} Domain;

static void *xcalloc(size_t count, size_t size) {{
    void *p = calloc(count > 0 ? count : 1, size);
    if (!p) {{
        fprintf(stderr, "allocation failed\\n");
        MPI_Abort(MPI_COMM_WORLD, 1);
    }}
    return p;
}}

static void halo_exchange(Domain *d, double *arr, int tag_base) {{
    int str = d->stride;
    int lnx = d->lnx;
    int lny = d->lny;
    MPI_Request reqs[4];
    int nreq = 0;

    if (lnx <= 0 || lny <= 0) return;

    if (d->nbr_w != MPI_PROC_NULL) {{
        for (int jl = 1; jl <= lny; ++jl) d->send_w[jl - 1] = arr[jl * str + 1];
        MPI_Irecv(d->recv_w, lny, MPI_DOUBLE, d->nbr_w, tag_base + 0, d->comm, &reqs[nreq++]);
        MPI_Isend(d->send_w, lny, MPI_DOUBLE, d->nbr_w, tag_base + 1, d->comm, &reqs[nreq++]);
    }}
    if (d->nbr_e != MPI_PROC_NULL) {{
        for (int jl = 1; jl <= lny; ++jl) d->send_e[jl - 1] = arr[jl * str + lnx];
        MPI_Irecv(d->recv_e, lny, MPI_DOUBLE, d->nbr_e, tag_base + 1, d->comm, &reqs[nreq++]);
        MPI_Isend(d->send_e, lny, MPI_DOUBLE, d->nbr_e, tag_base + 0, d->comm, &reqs[nreq++]);
    }}
    if (nreq > 0) MPI_Waitall(nreq, reqs, MPI_STATUSES_IGNORE);
    if (d->nbr_w != MPI_PROC_NULL) {{
        for (int jl = 1; jl <= lny; ++jl) arr[jl * str + 0] = d->recv_w[jl - 1];
    }}
    if (d->nbr_e != MPI_PROC_NULL) {{
        for (int jl = 1; jl <= lny; ++jl) arr[jl * str + lnx + 1] = d->recv_e[jl - 1];
    }}

    nreq = 0;
    if (d->nbr_s != MPI_PROC_NULL) {{
        MPI_Irecv(&arr[0], str, MPI_DOUBLE, d->nbr_s, tag_base + 2, d->comm, &reqs[nreq++]);
        MPI_Isend(&arr[str], str, MPI_DOUBLE, d->nbr_s, tag_base + 3, d->comm, &reqs[nreq++]);
    }}
    if (d->nbr_n != MPI_PROC_NULL) {{
        MPI_Irecv(&arr[(lny + 1) * str], str, MPI_DOUBLE, d->nbr_n, tag_base + 3, d->comm, &reqs[nreq++]);
        MPI_Isend(&arr[lny * str], str, MPI_DOUBLE, d->nbr_n, tag_base + 2, d->comm, &reqs[nreq++]);
    }}
    if (nreq > 0) MPI_Waitall(nreq, reqs, MPI_STATUSES_IGNORE);
}}

/* Leapfrog discrete energy (conserved on Dirichlet grids with zero-boundary ghosts). */
static double wave_energy(Domain *d, double *p_curr, double *p_prev,
                          double dx, double dy, double dt, double c) {{
    halo_exchange(d, p_curr, 200);
    halo_exchange(d, p_prev, 210);
    int str = d->stride;
    double c2 = c * c;
    double inv_dt2 = 1.0 / (dt * dt);
    double inv_dx2 = 1.0 / (dx * dx);
    double inv_dy2 = 1.0 / (dy * dy);
    double e_loc = 0.0;
    for (int jl = 1; jl <= d->lny; ++jl) {{
        int row = jl * str;
        for (int il = 1; il <= d->lnx; ++il) {{
            int k = row + il;
            double dp = p_curr[k] - p_prev[k];
            double kin = dp * dp * inv_dt2;
            double dpx_c = p_curr[k] - p_curr[k - 1];
            double dpx_p = p_prev[k] - p_prev[k - 1];
            double dpy_c = p_curr[k] - p_curr[k - str];
            double dpy_p = p_prev[k] - p_prev[k - str];
            double pot = c2 * (dpx_c * dpx_p * inv_dx2 + dpy_c * dpy_p * inv_dy2);
            /* Include eastern/northern boundary contribution on global domain edges. */
            if (d->i0 + il == d->i1 && d->nbr_e == MPI_PROC_NULL) {{
                pot += c2 * (0.0 - p_curr[k]) * (0.0 - p_prev[k]) * inv_dx2;
            }}
            if (d->j0 + jl == d->j1 && d->nbr_n == MPI_PROC_NULL) {{
                pot += c2 * (0.0 - p_curr[k]) * (0.0 - p_prev[k]) * inv_dy2;
            }}
            e_loc += 0.5 * (kin + pot) * dx * dy;
        }}
    }}
    double e_glob = 0.0;
    MPI_Allreduce(&e_loc, &e_glob, 1, MPI_DOUBLE, MPI_SUM, d->comm);
    return e_glob;
}}

int main(int argc, char **argv) {{
    MPI_Init(&argc, &argv);
    double t_start = MPI_Wtime();

    const char *dump_path = NULL;
    for (int a = 1; a < argc; ++a) {{
        if (strcmp(argv[a], "--dump") == 0 && a + 1 < argc) {{
            dump_path = argv[a + 1];
            ++a;
        }}
    }}

    const int NX = {int(nx)};
    const int NY = {int(ny)};
    const int STEPS = {int(steps)};
    const double LX = {float(lx):.17g};
    const double LY = {float(ly):.17g};
    const double C = {float(c):.17g};
    const double DT = {float(dt_val):.17g};
    const int IS_2D = {is_2d};
    const double DX = LX / (double)(NX + 1);
    const double DY = LY / (double)(NY + 1);
    const double CX2 = (C * DT / DX) * (C * DT / DX);
    const double CY2 = (C * DT / DY) * (C * DT / DY);

    Domain d;
    MPI_Comm_size(MPI_COMM_WORLD, &d.nprocs);
    if (IS_2D) {{
        d.dims[0] = 0;
        d.dims[1] = 0;
        MPI_Dims_create(d.nprocs, 2, d.dims);
        int periods[2] = {{0, 0}};
        MPI_Cart_create(MPI_COMM_WORLD, 2, d.dims, periods, 0, &d.comm);
        MPI_Comm_rank(d.comm, &d.rank);
        MPI_Cart_coords(d.comm, d.rank, 2, d.coords);
        MPI_Cart_shift(d.comm, 0, 1, &d.nbr_w, &d.nbr_e);
        MPI_Cart_shift(d.comm, 1, 1, &d.nbr_s, &d.nbr_n);
    }} else {{
        d.comm = MPI_COMM_WORLD;
        MPI_Comm_rank(d.comm, &d.rank);
        d.dims[0] = 1;
        d.dims[1] = d.nprocs;
        d.coords[0] = 0;
        d.coords[1] = d.rank;
        d.nbr_w = MPI_PROC_NULL;
        d.nbr_e = MPI_PROC_NULL;
        d.nbr_s = (d.rank > 0) ? d.rank - 1 : MPI_PROC_NULL;
        d.nbr_n = (d.rank + 1 < d.nprocs) ? d.rank + 1 : MPI_PROC_NULL;
    }}

    d.i0 = (NX * d.coords[0]) / d.dims[0];
    d.i1 = (NX * (d.coords[0] + 1)) / d.dims[0];
    d.j0 = (NY * d.coords[1]) / d.dims[1];
    d.j1 = (NY * (d.coords[1] + 1)) / d.dims[1];
    d.lnx = d.i1 - d.i0;
    d.lny = d.j1 - d.j0;
    d.stride = d.lnx + 2;
    size_t ntot = (size_t)d.stride * (size_t)(d.lny + 2);

    double *p_prev = (double *)xcalloc(ntot, sizeof(double));
    double *p_curr = (double *)xcalloc(ntot, sizeof(double));
    double *p_next = (double *)xcalloc(ntot, sizeof(double));
    d.send_w = (double *)xcalloc((size_t)(d.lny + 1), sizeof(double));
    d.recv_w = (double *)xcalloc((size_t)(d.lny + 1), sizeof(double));
    d.send_e = (double *)xcalloc((size_t)(d.lny + 1), sizeof(double));
    d.recv_e = (double *)xcalloc((size_t)(d.lny + 1), sizeof(double));

    double x0 = 0.5 * LX;
    double y0 = 0.5 * LY;
    double sig = 0.08 * (LX < LY ? LX : LY);
    double inv2 = 1.0 / (2.0 * sig * sig);
    for (int jl = 1; jl <= d.lny; ++jl) {{
        double y = (double)(d.j0 + jl) * DY;
        for (int il = 1; il <= d.lnx; ++il) {{
            double x = (double)(d.i0 + il) * DX;
            double g = exp(-((x - x0) * (x - x0) + (y - y0) * (y - y0)) * inv2);
            p_prev[jl * d.stride + il] = g;
            p_curr[jl * d.stride + il] = g;
        }}
    }}

    double e0 = wave_energy(&d, p_curr, p_prev, DX, DY, DT, C);

    MPI_Barrier(d.comm);
    double t_sim0 = MPI_Wtime();
    for (int s = 0; s < STEPS; ++s) {{
        halo_exchange(&d, p_curr, 10);
        int str = d.stride;
        for (int jl = 1; jl <= d.lny; ++jl) {{
            int row = jl * str;
            for (int il = 1; il <= d.lnx; ++il) {{
                int k = row + il;
                double lap_x = p_curr[k - 1] - 2.0 * p_curr[k] + p_curr[k + 1];
                double lap_y = p_curr[k - str] - 2.0 * p_curr[k] + p_curr[k + str];
                p_next[k] = 2.0 * p_curr[k] - p_prev[k] + CX2 * lap_x + CY2 * lap_y;
            }}
        }}
        double *tmp = p_prev;
        p_prev = p_curr;
        p_curr = p_next;
        p_next = tmp;
    }}
    double sim_time = MPI_Wtime() - t_sim0;

    double e1 = wave_energy(&d, p_curr, p_prev, DX, DY, DT, C);
    double drift = (e0 > 1e-30) ? fabs(e1 - e0) / e0 : 0.0;

    double loc_l2 = 0.0;
    double loc_chk = 0.0;
    for (int jl = 1; jl <= d.lny; ++jl) {{
        int jg = d.j0 + (jl - 1);
        for (int il = 1; il <= d.lnx; ++il) {{
            int ig = d.i0 + (il - 1);
            double v = p_curr[jl * d.stride + il];
            loc_l2 += v * v;
            loc_chk += v * (1.0 + 0.01 * (double)(ig + 1) + 0.001 * (double)(jg + 1));
        }}
    }}
    double l2_sq = 0.0;
    double checksum = 0.0;
    MPI_Allreduce(&loc_l2, &l2_sq, 1, MPI_DOUBLE, MPI_SUM, d.comm);
    MPI_Allreduce(&loc_chk, &checksum, 1, MPI_DOUBLE, MPI_SUM, d.comm);

    if (dump_path != NULL) {{
        int n = NX * NY;
        double *lp = (double *)xcalloc((size_t)n, sizeof(double));
        double *gp = (double *)xcalloc((size_t)n, sizeof(double));
        for (int jl = 1; jl <= d.lny; ++jl) {{
            int jg = d.j0 + (jl - 1);
            for (int il = 1; il <= d.lnx; ++il) {{
                int ig = d.i0 + (il - 1);
                lp[jg * NX + ig] = p_curr[jl * d.stride + il];
            }}
        }}
        MPI_Reduce(lp, gp, n, MPI_DOUBLE, MPI_SUM, 0, d.comm);
        if (d.rank == 0) {{
            FILE *fp = fopen(dump_path, "w");
            if (fp) {{
                fprintf(fp, "%d %d\\n", NX, NY);
                for (int k = 0; k < n; ++k) fprintf(fp, "%.17g\\n", gp[k]);
                fclose(fp);
            }}
        }}
        free(lp);
        free(gp);
    }}

    double wall_time = MPI_Wtime() - t_start;
    if (d.rank == 0) {{
        printf("solver=mpi-acoustic-fdtd\\n");
        printf("decomp=%s\\n", IS_2D ? "2d" : "1d");
        printf("nprocs=%d\\n", d.nprocs);
        printf("nx=%d\\n", NX);
        printf("ny=%d\\n", NY);
        printf("steps=%d\\n", STEPS);
        printf("dt=%.17g\\n", DT);
        printf("energy_initial=%.17g\\n", e0);
        printf("energy_final=%.17g\\n", e1);
        printf("energy_drift_rel=%.17g\\n", drift);
        printf("l2_norm=%.17g\\n", sqrt(l2_sq));
        printf("checksum=%.17g\\n", checksum);
        printf("sim_time_s=%.17g\\n", sim_time);
        printf("wall_time_s=%.17g\\n", wall_time);
    }}

    free(p_prev);
    free(p_curr);
    free(p_next);
    free(d.send_w);
    free(d.recv_w);
    free(d.send_e);
    free(d.recv_e);
    if (IS_2D) MPI_Comm_free(&d.comm);
    MPI_Finalize();
    return 0;
}}
"""


__all__ = [
    "MPIRunResult",
    "MPIRuntimeError",
    "compile_and_run_mpi",
    "compile_mpi",
    "emit_mpi_acoustic_fdtd_c99",
    "emit_mpi_poisson_mgpcg_c99",
    "run_mpi_executable",
]
