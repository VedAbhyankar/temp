"""Pinned, reproducible public benchmark runner with accuracy disqualification gates.

Executes one warmup (cold channel) plus N timed repeats (warm channel) per benchmark,
records separate setup/cold/warm timings, peak RSS, percentiles (min, p25, median, p75, max),
and writes `manifest.json` and `results.json` under `--out-dir`.

Any run whose residual or parity check fails, emits NaN/Inf, or hits compiler warnings is
flagged `DISQUALIFIED` under `--verify-accuracy`.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import resource
import shutil
import subprocess
import sys
import tempfile
import time
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _rss_bytes(raw_rss: int) -> int:
    # macOS reports ru_maxrss in bytes; Linux reports kilobytes.
    if sys.platform == "darwin":
        return int(raw_rss)
    return int(raw_rss) * 1024


def _peak_rss_bytes() -> int:
    self_rss = _rss_bytes(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    child_rss = _rss_bytes(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
    return max(self_rss, child_rss)


def _percentile(sorted_vals: list[float], q: float) -> float:
    if not sorted_vals:
        return 0.0
    if len(sorted_vals) == 1:
        return float(sorted_vals[0])
    pos = max(0.0, min(1.0, q)) * (len(sorted_vals) - 1)
    lo = int(math.floor(pos))
    hi = min(len(sorted_vals) - 1, lo + 1)
    frac = pos - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def _stats(samples: list[float]) -> dict[str, float]:
    s = sorted(float(v) for v in samples)
    mean_v = math.fsum(s) / len(s) if s else 0.0
    return {
        "n": float(len(s)),
        "min_s": s[0] if s else 0.0,
        "p25_s": _percentile(s, 0.25),
        "median_s": _percentile(s, 0.50),
        "p75_s": _percentile(s, 0.75),
        "max_s": s[-1] if s else 0.0,
        "mean_s": mean_v,
    }


def _all_finite(obj: Any) -> bool:
    if isinstance(obj, bool):
        return True
    if isinstance(obj, (int, float)):
        return math.isfinite(float(obj))
    if isinstance(obj, dict):
        return all(_all_finite(v) for v in obj.values())
    if isinstance(obj, (list, tuple)):
        return all(_all_finite(v) for v in obj)
    return True


def _cmd_line(cmd: list[str], *, env: dict[str, str] | None = None) -> str | None:
    if shutil.which(cmd[0]) is None and not Path(cmd[0]).is_file():
        return None
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, env=env, check=False, timeout=5.0)
        text = (proc.stdout or proc.stderr).strip()
        return text.splitlines()[0] if text else None
    except (OSError, subprocess.SubprocessError):
        return None


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _wheel_info() -> dict[str, Any]:
    dist_dir = ROOT / "dist"
    if not dist_dir.is_dir():
        return {"path": None, "sha256": None, "note": "no dist/ directory"}
    wheels = sorted(dist_dir.glob("*.whl"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not wheels:
        return {"path": None, "sha256": None, "note": "no wheel found under dist/"}
    whl = wheels[0]
    return {
        "path": str(whl.relative_to(ROOT)),
        "sha256": _sha256_file(whl),
        "size_bytes": whl.stat().st_size,
    }


def _git_info() -> dict[str, Any]:
    commit = _cmd_line(["git", "-C", str(ROOT), "rev-parse", "HEAD"])
    branch = _cmd_line(["git", "-C", str(ROOT), "rev-parse", "--abbrev-ref", "HEAD"])
    dirty = False
    try:
        proc = subprocess.run(
            ["git", "-C", str(ROOT), "status", "--porcelain"],
            capture_output=True,
            text=True,
            check=False,
            timeout=5.0,
        )
        dirty = bool(proc.stdout.strip())
    except (OSError, subprocess.SubprocessError):
        dirty = False
    return {"commit": commit, "branch": branch, "dirty": dirty}


def build_manifest(
    *,
    repeats: int,
    verify_accuracy: bool,
    benchmarks: list[str],
    argv: list[str],
) -> dict[str, Any]:
    """Capture hardware, OS, compiler, git, wheel SHA-256, and runtime pins."""
    mpicc = "/opt/anaconda3/bin/mpicc" if Path("/opt/anaconda3/bin/mpicc").is_file() else "mpicc"
    mpichver = (
        "/opt/anaconda3/bin/mpichversion"
        if Path("/opt/anaconda3/bin/mpichversion").is_file()
        else "mpichversion"
    )
    from simulation.language.codegen.mpi_amg_emitter import _mpi_compile_env

    mpicc_env = _mpi_compile_env(mpicc)
    return {
        "schema_version": 1,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "command": [sys.executable, *argv],
        "warmup_runs": 1,
        "timed_repeats": int(repeats),
        "verify_accuracy": bool(verify_accuracy),
        "benchmarks": list(benchmarks),
        "hardware": {
            "machine": platform.machine(),
            "processor": platform.processor(),
            "cpu_count": os.cpu_count(),
            "platform": platform.platform(),
        },
        "os": {
            "system": platform.system(),
            "release": platform.release(),
            "version": platform.version(),
        },
        "python": {
            "version": sys.version,
            "implementation": platform.python_implementation(),
            "executable": sys.executable,
        },
        "compilers": {
            "clang": _cmd_line(["clang", "--version"]),
            "mpicc": _cmd_line([mpicc, "--version"], env=mpicc_env),
            "mpichversion": _cmd_line([mpichver]),
        },
        "git": _git_info(),
        "wheel": _wheel_info(),
        "env_pins": {
            "FI_PROVIDER": os.environ.get("FI_PROVIDER", "tcp (darwin default)"),
            "MPICH_OFI_SKIP_NIC": os.environ.get(
                "MPICH_OFI_SKIP_NIC",
                "utun0..utun7,awdl0,llw0,gif0,stf0 (darwin default)",
            ),
            "OMP_NUM_THREADS": os.environ.get("OMP_NUM_THREADS"),
            "PYTHONDONTWRITEBYTECODE": os.environ.get("PYTHONDONTWRITEBYTECODE"),
        },
    }


@dataclass(frozen=True)
class _PreparedBench:
    setup_s: float
    run_once: Callable[[], tuple[float, dict[str, Any]]]
    check_accuracy: Callable[[dict[str, Any]], list[str]]
    cleanup: Callable[[], None]
    description: str


class _CylinderMask:
    def __init__(self, cx: float, cy: float, r: float) -> None:
        self.cx = cx
        self.cy = cy
        self.r2 = r * r

    def contains(self, x: float, y: float, z: float = 0.0) -> bool:
        del z
        dx = x - self.cx
        dy = y - self.cy
        return dx * dx + dy * dy <= self.r2


def _prepare_b1_mpi_poisson() -> _PreparedBench:
    from simulation.language.codegen.mpi_amg_emitter import (
        compile_mpi,
        emit_mpi_poisson_mgpcg_c99,
        run_mpi_executable,
    )

    tmp = tempfile.TemporaryDirectory(prefix="pe_pub_b1_")
    t0 = time.perf_counter()
    code = emit_mpi_poisson_mgpcg_c99(63, 63, tol=1e-13, max_iter=200, coarse_levels=4, decomp="1d")
    src, exe = compile_mpi(code, work_dir=tmp.name, stem="poisson63")
    setup_s = time.perf_counter() - t0

    def run_once() -> tuple[float, dict[str, Any]]:
        t1 = time.perf_counter()
        res = run_mpi_executable(exe, source_path=src, nprocs=2, timeout=30.0)
        wall = time.perf_counter() - t1
        return wall, {
            "returncode": res.returncode,
            "solve_time_s": float(res.payload.get("solve_time_s", math.nan)),
            "rel_res": float(res.payload.get("rel_residual", math.nan)),
            "max_err_exact": float(res.payload.get("max_err_exact", math.nan)),
            "iterations": int(res.payload.get("iterations", 0)),
            "levels": int(res.payload.get("levels", 0)),
            "checksum": float(res.payload.get("checksum", math.nan)),
        }

    def check(m: dict[str, Any]) -> list[str]:
        fails: list[str] = []
        if m.get("returncode") != 0:
            fails.append(f"returncode={m.get('returncode')} != 0")
        if not (float(m.get("rel_res", math.inf)) <= 1e-12):
            fails.append(f"rel_res={m.get('rel_res')} > 1e-12")
        if not (float(m.get("max_err_exact", math.inf)) <= 5e-3):
            fails.append(f"max_err_exact={m.get('max_err_exact')} > 5e-3")
        return fails

    return _PreparedBench(
        setup_s=setup_s,
        run_once=run_once,
        check_accuracy=check,
        cleanup=tmp.cleanup,
        description="MPI 2D Poisson MGPCG (63x63, 1D decomp, nprocs=2)",
    )


def _prepare_b2_cfd_channel_cylinder() -> _PreparedBench:
    from simulation.language.codegen.turbulent_cfd_c_emitter import emit_turbulent_fluid_c
    from simulation.solvers.fluid_projection import FluidProjection2D

    tmp = tempfile.TemporaryDirectory(prefix="pe_pub_b2_")
    td = Path(tmp.name)
    t0 = time.perf_counter()
    nx, ny = 66, 13
    sim = FluidProjection2D(
        nx, ny, Lx=2.2, Ly=0.41, nu=1e-3, rho=1.0, boundary="channel", lid_velocity=1.5, poisson_tol=1e-9
    )
    sim.apply_sdf(_CylinderMask(0.2, 0.2, 0.05))
    solid_idx = [k for k, flag in enumerate(sim.solid or ()) if flag]
    em = emit_turbulent_fluid_c(
        sim, 0.002, 80, name="pub_chan_cyl", inflow_profile="parabolic", u_inlet=1.5, nu=1e-3
    )
    c_path = td / "chan.c"
    exe = td / "chan"
    c_path.write_text(em.source_code, encoding="utf-8")
    comp = subprocess.run(
        ["clang", "-O3", "-std=c99", "-Wall", "-Wextra", "-Werror", str(c_path), "-lm", "-o", str(exe)],
        capture_output=True,
        text=True,
        check=False,
    )
    setup_s = time.perf_counter() - t0
    compile_warn = comp.stderr.strip()
    compile_rc = comp.returncode

    def run_once() -> tuple[float, dict[str, Any]]:
        t1 = time.perf_counter()
        proc = subprocess.run([str(exe), "--dump"], capture_output=True, text=True, check=False)
        wall = time.perf_counter() - t1
        fields: dict[str, list[float]] = {}
        kernel_ms = math.nan
        for line in proc.stdout.splitlines():
            if line.startswith("ELAPSED_MS="):
                kernel_ms = float(line.split("=", 1)[1])
            elif line.strip():
                parts = line.split()
                fields[parts[0]] = [float(x) for x in parts[1:]]
        u_vals = fields.get("U", [])
        v_vals = fields.get("V", [])
        p_vals = fields.get("P", [])
        solid_max = max(
            (max(abs(u_vals[k]), abs(v_vals[k])) for k in solid_idx if k < len(u_vals) and k < len(v_vals)),
            default=0.0,
        )
        max_u = max((abs(x) for x in u_vals), default=math.nan)
        all_ok = _all_finite(u_vals) and _all_finite(v_vals) and _all_finite(p_vals)
        return wall, {
            "compile_rc": compile_rc,
            "compile_warnings": compile_warn,
            "returncode": proc.returncode,
            "kernel_s": kernel_ms * 1e-3,
            "solid_max_speed": solid_max,
            "max_u": max_u,
            "all_finite": all_ok,
        }

    def check(m: dict[str, Any]) -> list[str]:
        fails: list[str] = []
        if m.get("compile_rc") != 0 or m.get("compile_warnings"):
            fails.append(f"compile_rc={m.get('compile_rc')} warnings={m.get('compile_warnings')!r}")
        if m.get("returncode") != 0:
            fails.append(f"returncode={m.get('returncode')} != 0")
        if not m.get("all_finite", False):
            fails.append("non-finite U/V/P values detected")
        if not (float(m.get("solid_max_speed", math.inf)) == 0.0):
            fails.append(f"solid_max_speed={m.get('solid_max_speed')} != 0.0")
        return fails

    return _PreparedBench(
        setup_s=setup_s,
        run_once=run_once,
        check_accuracy=check,
        cleanup=tmp.cleanup,
        description="C99 parabolic-inflow channel with solid cylinder obstacle (66x13, 80 steps)",
    )


def _prepare_b3_sparse_amg() -> _PreparedBench:
    from simulation.solvers.sparse_solvers import RugeStubenAMG, SparseCSR, amg_pcg_solve

    t0 = time.perf_counter()
    mat = SparseCSR.gallery_poisson_2d(24, 24)
    rhs = [1.0] * mat.nrows
    amg = RugeStubenAMG(mat, theta=0.25, smoother_sweeps=1, interp="classical")
    setup_s = time.perf_counter() - t0

    def run_once() -> tuple[float, dict[str, Any]]:
        t1 = time.perf_counter()
        res = amg_pcg_solve(mat, rhs, tol=1e-10, max_iter=100, amg=amg)
        wall = time.perf_counter() - t1
        return wall, {
            "rel_res": float(res.relative_residual),
            "iterations": int(res.iterations),
            "levels": int(amg.num_levels),
            "all_finite": _all_finite(res.x),
        }

    def check(m: dict[str, Any]) -> list[str]:
        fails: list[str] = []
        if not m.get("all_finite", False):
            fails.append("non-finite solution entries")
        if not (float(m.get("rel_res", math.inf)) <= 1e-10):
            fails.append(f"rel_res={m.get('rel_res')} > 1e-10")
        return fails

    return _PreparedBench(
        setup_s=setup_s,
        run_once=run_once,
        check_accuracy=check,
        cleanup=lambda: None,
        description="Pure-Python Ruge-Stuben AMG-PCG 2D Poisson (24x24)",
    )


def _prepare_b4_path_tracer_c99() -> _PreparedBench:
    from viz.film.path_tracer import Material, PathTracerScene, _detect_omp_flags, emit_path_tracer_c99, write_png

    tmp = tempfile.TemporaryDirectory(prefix="pe_pub_b4_")
    td = Path(tmp.name)
    t0 = time.perf_counter()
    scene = PathTracerScene(sky_enabled=True, exposure=1.15)
    scene.set_camera((2.4, 2.1, 4.0), (0.0, 0.5, 0.0), fov_deg=40.0)
    flange_m = scene.add_material(Material(kind="lambertian", albedo=(0.60, 0.65, 0.74)))
    ball_m = scene.add_material(Material(kind="lambertian", albedo=(0.78, 0.30, 0.24)))
    scene.add_area_light((2.0, 4.0, 2.0), 2.4, 2.4, (9.0, 8.6, 8.0), facing=(-0.3, -1.0, -0.3))
    bverts = [
        (-1.2, 0.0, -0.6), (0.2, 0.0, -0.6), (0.2, 0.0, 0.6), (-1.2, 0.0, 0.6),
        (-1.2, 0.55, -0.6), (0.2, 0.55, -0.6), (0.2, 0.55, 0.6), (-1.2, 0.55, 0.6),
    ]
    btris = [
        (0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7),
        (0, 1, 5), (0, 5, 4), (2, 3, 7), (2, 7, 6),
        (0, 4, 7), (0, 7, 3), (1, 2, 6), (1, 6, 5),
    ]
    scene.add_mesh(bverts, btris, flange_m, smooth_normals=True, crease_angle_deg=35.0)
    scene.add_sphere((0.95, 0.5, 0.1), 0.5, ball_m, stacks=12, slices=20)
    scene.build_bvh()
    code = emit_path_tracer_c99(scene, 160, 120, samples_per_pixel=8, max_depth=4, openmp=True, seed=7)
    src_c = td / "pt.c"
    exe = td / "pt"
    raw_out = td / "frame.rgb"
    src_c.write_text(code, encoding="utf-8")
    cmd = ["clang", "-O3", "-std=c99", "-Wall", "-Wextra"]
    omp_flags = _detect_omp_flags("clang")
    if omp_flags is not None:
        cmd.extend(omp_flags)
    cmd.extend([str(src_c), "-lm", "-o", str(exe)])
    tc0 = time.perf_counter()
    comp = subprocess.run(cmd, capture_output=True, text=True, check=False)
    compile_s = time.perf_counter() - tc0
    if comp.returncode != 0:
        raise RuntimeError(f"path tracer C99 compile failed: {comp.stderr}")
    setup_s = time.perf_counter() - t0
    out_png = td / "render.png"

    def run_once() -> tuple[float, dict[str, Any]]:
        t1 = time.perf_counter()
        run_proc = subprocess.run([str(exe), "--out", str(raw_out)], capture_output=True, text=True, check=False)
        render_s = time.perf_counter() - t1
        if run_proc.returncode != 0:
            raise RuntimeError(f"path tracer C99 run failed: {run_proc.stderr}")
        rgb = raw_out.read_bytes()
        write_png(out_png, 160, 120, rgb)
        mean_luma = (sum(rgb[0::3]) * 0.2126 + sum(rgb[1::3]) * 0.7152 + sum(rgb[2::3]) * 0.0722) / (160 * 120)
        hdr_ok = out_png.is_file() and out_png.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
        return render_s, {
            "render_s": float(render_s),
            "compile_s": float(compile_s),
            "mean_luma": float(mean_luma),
            "warnings": comp.stderr.strip(),
            "png_ok": hdr_ok,
        }

    def check(m: dict[str, Any]) -> list[str]:
        fails: list[str] = []
        if m.get("warnings"):
            fails.append(f"warnings={m.get('warnings')!r}")
        if not m.get("png_ok", False):
            fails.append("missing or invalid PNG header")
        if not (float(m.get("mean_luma", 0.0)) > 5.0):
            fails.append(f"mean_luma={m.get('mean_luma')} <= 5.0")
        return fails

    return _PreparedBench(
        setup_s=setup_s,
        run_once=run_once,
        check_accuracy=check,
        cleanup=tmp.cleanup,
        description="C99 path tracer with 35 deg crease-angle flange and sphere (160x120, 8 spp)",
    )


def _prepare_b5_turbulent_les_parity() -> _PreparedBench:
    from simulation.language.codegen.turbulent_cfd_c_emitter import emit_turbulent_fluid_c
    from simulation.solvers.fluid_projection import FluidProjection2D

    tmp = tempfile.TemporaryDirectory(prefix="pe_pub_b5_")
    td = Path(tmp.name)
    t0 = time.perf_counter()
    sim = FluidProjection2D(
        16, 16, Lx=1.0, Ly=1.0, nu=0.01, rho=1.0,
        boundary="cavity", lid_velocity=1.0, turbulence_model="smagorinsky_les", wall_function=True,
    )
    dt, steps = 0.001, 10
    em = emit_turbulent_fluid_c(sim, dt, steps, name="pub_les_parity")
    c_path = td / "les.c"
    exe = td / "les"
    c_path.write_text(em.source_code, encoding="utf-8")
    comp = subprocess.run(
        ["clang", "-O3", "-std=c99", "-Wall", "-Wextra", "-Werror", str(c_path), "-lm", "-o", str(exe)],
        capture_output=True,
        text=True,
        check=False,
    )
    sim.step(dt, steps=steps)
    setup_s = time.perf_counter() - t0
    compile_rc = comp.returncode
    compile_warn = comp.stderr.strip()

    def run_once() -> tuple[float, dict[str, Any]]:
        t1 = time.perf_counter()
        proc = subprocess.run([str(exe), "--dump"], capture_output=True, text=True, check=False)
        wall = time.perf_counter() - t1
        fields: dict[str, list[float]] = {}
        kernel_ms = math.nan
        for line in proc.stdout.splitlines():
            if line.startswith("ELAPSED_MS="):
                kernel_ms = float(line.split("=", 1)[1])
            elif line.strip():
                parts = line.split()
                fields[parts[0]] = [float(x) for x in parts[1:]]
        diff_u = max((abs(a - b) for a, b in zip(sim.u, fields.get("U", []))), default=math.inf)
        diff_v = max((abs(a - b) for a, b in zip(sim.v, fields.get("V", []))), default=math.inf)
        diff_nut = max((abs(a - b) for a, b in zip(sim.nu_t, fields.get("NUT", []))), default=math.inf)
        return wall, {
            "compile_rc": compile_rc,
            "compile_warnings": compile_warn,
            "returncode": proc.returncode,
            "kernel_s": kernel_ms * 1e-3,
            "max_diff_u": diff_u,
            "max_diff_v": diff_v,
            "max_diff_nut": diff_nut,
        }

    def check(m: dict[str, Any]) -> list[str]:
        fails: list[str] = []
        if m.get("compile_rc") != 0 or m.get("compile_warnings"):
            fails.append(f"compile_rc={m.get('compile_rc')} warnings={m.get('compile_warnings')!r}")
        if m.get("returncode") != 0:
            fails.append(f"returncode={m.get('returncode')} != 0")
        if not (max(float(m.get("max_diff_u", math.inf)), float(m.get("max_diff_v", math.inf))) <= 1e-12):
            fails.append(f"parity diff u={m.get('max_diff_u')} v={m.get('max_diff_v')} > 1e-12")
        return fails

    return _PreparedBench(
        setup_s=setup_s,
        run_once=run_once,
        check_accuracy=check,
        cleanup=tmp.cleanup,
        description="C99 Smagorinsky LES cavity parity vs Python (16x16, 10 steps)",
    )


def _prepare_b6_mpi_acoustic() -> _PreparedBench:
    from simulation.language.codegen.mpi_amg_emitter import (
        compile_mpi,
        emit_mpi_acoustic_fdtd_c99,
        run_mpi_executable,
    )

    tmp = tempfile.TemporaryDirectory(prefix="pe_pub_b6_")
    t0 = time.perf_counter()
    code = emit_mpi_acoustic_fdtd_c99(64, 64, 40, decomp="1d")
    src, exe = compile_mpi(code, work_dir=tmp.name, stem="acoustic64")
    setup_s = time.perf_counter() - t0

    def run_once() -> tuple[float, dict[str, Any]]:
        t1 = time.perf_counter()
        res = run_mpi_executable(exe, source_path=src, nprocs=2, timeout=30.0)
        wall = time.perf_counter() - t1
        return wall, {
            "returncode": res.returncode,
            "sim_time_s": float(res.payload.get("sim_time_s", math.nan)),
            "energy_drift_rel": float(res.payload.get("energy_drift_rel", math.nan)),
            "checksum": float(res.payload.get("checksum", math.nan)),
        }

    def check(m: dict[str, Any]) -> list[str]:
        fails: list[str] = []
        if m.get("returncode") != 0:
            fails.append(f"returncode={m.get('returncode')} != 0")
        if not (float(m.get("energy_drift_rel", math.inf)) <= 1e-12):
            fails.append(f"energy_drift_rel={m.get('energy_drift_rel')} > 1e-12")
        return fails

    return _PreparedBench(
        setup_s=setup_s,
        run_once=run_once,
        check_accuracy=check,
        cleanup=tmp.cleanup,
        description="MPI 2D acoustic wave leapfrog FDTD (64x64, 40 steps, nprocs=2)",
    )


def _sdf_box(x: float, y: float, z: float, hx: float, hy: float, hz: float) -> float:
    qx = abs(x) - hx
    qy = abs(y) - hy
    qz = abs(z) - hz
    return math.sqrt(max(qx, 0.0) ** 2 + max(qy, 0.0) ** 2 + max(qz, 0.0) ** 2) + min(
        max(qx, qy, qz), 0.0
    )


def _sdf_mounting_flange(x: float, y: float, z: float) -> float:
    """3D perforated mounting flange: rectangular plate with central bore hole."""
    plate = _sdf_box(x, y, z, 2.0, 1.0, 0.25)
    bore = math.hypot(x, y) - 0.35
    return max(plate, -bore)


def _fluid_3d_flat_state(solver: Any) -> list[float]:
    return (
        list(solver.u)
        + list(solver.v)
        + list(solver.w)
        + list(solver.p)
        + list(solver.nu_t)
        + list(solver.k_field)
        + list(solver.omega_field)
    )


def _comp_3d_flat_state(solver: Any) -> list[float]:
    return (
        list(solver.rho)
        + list(solver.rho_u)
        + list(solver.rho_v)
        + list(solver.rho_w)
        + list(solver.energy)
        + list(solver.rho_y)
    )


def _prepare_b7_cfd_3d_turbulent_reacting() -> _PreparedBench:
    from simulation.language.codegen.cfd_3d_c_emitter import (
        compile_c99_3d,
        emit_compressible_reacting_3d_c99,
        emit_fluid_projection_3d_c99,
        run_c99_3d,
    )
    from simulation.solvers.compressible_reacting_3d import (
        reacting_blast_3d,
        sod_l1_error_3d,
        sod_shock_3d,
    )
    from simulation.solvers.fluid_projection_3d import FluidProjection3D

    tmp = tempfile.TemporaryDirectory(prefix="pe_pub_b7_")
    td = Path(tmp.name)
    t0 = time.perf_counter()

    # 3D turbulent channel flow (k-omega SST) with centered solid obstacle.
    nx, ny, nz = 16, 10, 10
    fluid_py = FluidProjection3D(
        nx,
        ny,
        nz,
        Lx=2.0,
        Ly=1.0,
        Lz=1.0,
        nu=0.04,
        boundary="channel",
        inflow_velocity=1.0,
        turbulence_model="k_omega_sst",
    )
    solid = [0] * (nx * ny * nz)
    for k in (4, 5):
        for j in (4, 5):
            for i in (5, 6):
                solid[(k * ny + j) * nx + i] = 1
    fluid_py.set_solid(solid)
    dt_fluid, steps_fluid = 0.005, 3
    em_fluid = emit_fluid_projection_3d_c99(
        fluid_py, dt_fluid, steps_fluid, name="pub_b7_fluid3d"
    )
    fluid_warn = ""
    fluid_bin: Path | None = None
    try:
        fluid_bin = compile_c99_3d(em_fluid, td, openmp=True, opt_level="-O3")
    except RuntimeError as exc:
        fluid_warn = str(exc).strip()
    fluid_py.step(dt_fluid, steps=steps_fluid)
    fluid_ref = _fluid_3d_flat_state(fluid_py)
    fluid_max_div = float(fluid_py.max_divergence())

    # 3D viscous compressible reacting blast wave (12^3).
    comp_py = reacting_blast_3d(nx=12, ny=12, nz=12, length=2.0, viscous=True)
    m0 = float(comp_py.total_mass())
    e0 = float(comp_py.total_energy())
    dt_comp, steps_comp = 0.005, 3
    em_comp = emit_compressible_reacting_3d_c99(
        comp_py, dt_comp, steps_comp, name="pub_b7_comp3d"
    )
    comp_warn = ""
    comp_bin: Path | None = None
    try:
        comp_bin = compile_c99_3d(em_comp, td, openmp=True, opt_level="-O3")
    except RuntimeError as exc:
        comp_warn = str(exc).strip()
    comp_py.step(dt_comp, steps=steps_comp)
    comp_ref = _comp_3d_flat_state(comp_py)
    py_mass_drift_rel = abs(float(comp_py.total_mass()) - m0) / max(abs(m0), 1e-30)
    py_energy_drift_rel = abs(float(comp_py.total_energy()) - e0) / max(abs(e0), 1e-30)

    # 3D planar Sod shock Riemann accuracy verification.
    sod = sod_shock_3d(nx=80, ny=3, nz=3)
    sod.advance(0.15, cfl=0.3)
    sod_l1 = float(sod_l1_error_3d(sod))

    setup_s = time.perf_counter() - t0

    def _max_diff(a: list[float], b: list[float]) -> float:
        if len(a) != len(b):
            return math.inf
        return max((abs(x - y) for x, y in zip(a, b)), default=0.0)

    def run_once() -> tuple[float, dict[str, Any]]:
        if fluid_bin is None or comp_bin is None:
            return 0.0, {
                "fluid_compile_warnings": fluid_warn,
                "comp_compile_warnings": comp_warn,
                "sod_l1_error_3d": sod_l1,
            }
        t1 = time.perf_counter()
        fm1, fd1 = run_c99_3d(fluid_bin, omp_threads=1, dump_path=td / "fluid_1t.bin")
        fm4, fd4 = run_c99_3d(fluid_bin, omp_threads=4, dump_path=td / "fluid_4t.bin")
        cm1, cd1 = run_c99_3d(comp_bin, omp_threads=1, dump_path=td / "comp_1t.bin")
        cm4, cd4 = run_c99_3d(comp_bin, omp_threads=4, dump_path=td / "comp_4t.bin")
        wall = time.perf_counter() - t1

        c_mass_drift_1t = abs(float(cm1.get("mass", math.nan)) - m0) / max(abs(m0), 1e-30)
        c_energy_drift_1t = abs(float(cm1.get("energy", math.nan)) - e0) / max(abs(e0), 1e-30)
        c_mass_drift_4t = abs(float(cm4.get("mass", math.nan)) - m0) / max(abs(m0), 1e-30)
        c_energy_drift_4t = abs(float(cm4.get("energy", math.nan)) - e0) / max(abs(e0), 1e-30)

        return wall, {
            "fluid_compile_warnings": fluid_warn,
            "comp_compile_warnings": comp_warn,
            "fluid_kernel_1t_s": float(fm1.get("wall_ms", math.nan)) * 1e-3,
            "fluid_kernel_4t_s": float(fm4.get("wall_ms", math.nan)) * 1e-3,
            "comp_kernel_1t_s": float(cm1.get("wall_ms", math.nan)) * 1e-3,
            "comp_kernel_4t_s": float(cm4.get("wall_ms", math.nan)) * 1e-3,
            "fluid_parity_1t": _max_diff(fluid_ref, fd1),
            "fluid_parity_4t": _max_diff(fluid_ref, fd4),
            "comp_parity_1t": _max_diff(comp_ref, cd1),
            "comp_parity_4t": _max_diff(comp_ref, cd4),
            "fluid_max_div_py": fluid_max_div,
            "fluid_max_div_1t": float(fm1.get("max_div", math.nan)),
            "fluid_max_div_4t": float(fm4.get("max_div", math.nan)),
            "mass_drift_rel": max(py_mass_drift_rel, c_mass_drift_1t, c_mass_drift_4t),
            "energy_drift_rel": max(py_energy_drift_rel, c_energy_drift_1t, c_energy_drift_4t),
            "sod_l1_error_3d": sod_l1,
        }

    def check(m: dict[str, Any]) -> list[str]:
        fails: list[str] = []
        if m.get("fluid_compile_warnings"):
            fails.append(f"fluid compile issue: {m.get('fluid_compile_warnings')!r}")
        if m.get("comp_compile_warnings"):
            fails.append(f"comp compile issue: {m.get('comp_compile_warnings')!r}")
        for key in ("fluid_parity_1t", "fluid_parity_4t", "comp_parity_1t", "comp_parity_4t"):
            val = float(m.get(key, math.inf))
            if not (val < 1e-12):
                fails.append(f"{key}={val} >= 1e-12")
        for key in ("mass_drift_rel", "energy_drift_rel"):
            val = float(m.get(key, math.inf))
            if not (val < 1e-12):
                fails.append(f"{key}={val} >= 1e-12")
        sod_val = float(m.get("sod_l1_error_3d", math.inf))
        if not (sod_val < 1e-2):
            fails.append(f"sod_l1_error_3d={sod_val} >= 1e-2")
        return fails

    return _PreparedBench(
        setup_s=setup_s,
        run_once=run_once,
        check_accuracy=check,
        cleanup=tmp.cleanup,
        description=(
            "cfd_3d_turbulent_reacting_c99: 3D k-omega SST channel+obstacle (16x10x10), "
            "viscous reacting blast (12^3), C99/OpenMP 1t+4t parity, and Sod 3D (80x3x3)"
        ),
    )


def _prepare_b8_elasticity_fem3d() -> _PreparedBench:
    from simulation.solvers.elasticity_fem3d import (
        ElasticityFEM3D,
        detect_openmp_flags,
        emit_elasticity_fem3d_c99,
    )
    from simulation.solvers.tet_mesh3d import AdaptiveTetMesh3D

    tmp = tempfile.TemporaryDirectory(prefix="pe_pub_b8_")
    td = Path(tmp.name)
    t0 = time.perf_counter()

    # 1. Exact 3D uniaxial tension patch test on a unit cube.
    e_mod = 2.0e11
    nu = 0.3
    stress_p = 1.0e6
    eps_x = stress_p / e_mod
    patch_mesh = AdaptiveTetMesh3D.box(((0.0, 0.0, 0.0), (1.0, 1.0, 1.0)), subdivisions=(2, 2, 2))
    patch_solver = ElasticityFEM3D(patch_mesh, young_modulus=e_mod, poisson_ratio=nu)
    patch_solver.add_dirichlet_where(
        lambda x, y, z: abs(x) < 1e-12, (0.0, 0.0, 0.0), components=(0,)
    )
    patch_solver.add_dirichlet_where(
        lambda x, y, z: abs(x) < 1e-12 and abs(y) < 1e-12 and abs(z) < 1e-12,
        (0.0, 0.0, 0.0),
        components=(1, 2),
    )
    patch_solver.add_dirichlet_where(
        lambda x, y, z: abs(x) < 1e-12 and abs(y) < 1e-12 and abs(z - 1.0) < 1e-12,
        (0.0, 0.0, 0.0),
        components=(1,),
    )
    patch_solver.add_traction_where(
        lambda x, y, z: abs(x - 1.0) < 1e-12,
        (stress_p, 0.0, 0.0),
        normal_filter=lambda nx, ny, nz: nx > 0.9,
    )
    res_patch = patch_solver.solve(method="pcg", tol=1e-14, max_iter=10000)
    max_disp_rel_err = max(
        max(abs(ux - eps_x * x), abs(uy + nu * eps_x * y), abs(uz + nu * eps_x * z)) / eps_x
        for (x, y, z), (ux, uy, uz) in zip(patch_mesh.nodes, res_patch.displacements)
    )
    von_mises_rel_err = max(abs(vm - stress_p) / stress_p for vm in res_patch.von_mises)

    # 2. Perforated CAD mounting flange tension problem via SDF tetrahedral mesh.
    nominal_stress = 1.0e7
    flange_mesh = AdaptiveTetMesh3D.from_sdf(
        _sdf_mounting_flange,
        bounds=((-2.0, -1.0, -0.25), (2.0, 1.0, 0.25)),
        subdivisions=(12, 6, 2),
        refine_passes=0,
        project_boundary=True,
        project_steps=4,
    )
    flange_solver = ElasticityFEM3D(flange_mesh, young_modulus=2.1e11, poisson_ratio=0.3)
    x_min = min(p[0] for p in flange_mesh.nodes)
    x_max = max(p[0] for p in flange_mesh.nodes)
    tol_x = 0.08
    flange_solver.add_dirichlet_where(
        lambda x, y, z: abs(x - x_min) < tol_x, (0.0, 0.0, 0.0), components=(0,)
    )
    anchor = min(
        (i for i, p in enumerate(flange_mesh.nodes) if abs(p[0] - x_min) < tol_x),
        key=lambda i: flange_mesh.nodes[i][1] ** 2 + flange_mesh.nodes[i][2] ** 2,
    )
    flange_solver.add_dirichlet_node(anchor, (0.0, 0.0, 0.0), components=(1, 2))
    anti_rot = min(
        (i for i, p in enumerate(flange_mesh.nodes) if abs(p[0] - x_min) < tol_x and i != anchor),
        key=lambda i: flange_mesh.nodes[i][1] ** 2 + abs(flange_mesh.nodes[i][2] - 0.25) ** 2,
    )
    flange_solver.add_dirichlet_node(anti_rot, (0.0, 0.0, 0.0), components=(1,))
    flange_solver.add_traction_where(
        lambda x, y, z: abs(x - x_max) < tol_x,
        (nominal_stress, 0.0, 0.0),
        normal_filter=lambda nx, ny, nz: nx > 0.7,
    )
    res_flange = flange_solver.solve(method="pcg", tol=1e-11, max_iter=10000)
    scf_gross = float(res_flange.max_von_mises) / nominal_stress

    # 3. C99/OpenMP sparse CSR Jacobi-PCG on 3D cantilever beam system (10x5x5).
    beam_mesh = AdaptiveTetMesh3D.box(((0.0, 0.0, 0.0), (2.0, 1.0, 1.0)), subdivisions=(10, 5, 5))
    beam_solver = ElasticityFEM3D(beam_mesh, young_modulus=2.0e11, poisson_ratio=0.3)
    beam_solver.add_dirichlet_where(
        lambda x, y, z: abs(x) < 1e-12, (0.0, 0.0, 0.0), components=(0, 1, 2)
    )
    beam_solver.add_traction_where(
        lambda x, y, z: abs(x - 2.0) < 1e-12,
        (0.0, -5.0e6, 0.0),
        normal_filter=lambda nx, ny, nz: nx > 0.9,
    )
    k_ff, f_ff, _ = beam_solver.reduced_system()
    res_beam_py = beam_solver.solve(method="pcg", tol=1e-13, max_iter=15000)
    ref_x = res_beam_py.solve_result.x
    ref_norm = max((abs(v) for v in ref_x), default=0.0)

    c_source = emit_elasticity_fem3d_c99(k_ff, f_ff, tol=1e-13, max_iter=15000, bench_repeats=1)
    c_path = td / "elast_pcg.c"
    exe_path = td / "elast_pcg"
    c_path.write_text(c_source, encoding="utf-8")
    compiler = shutil.which("clang") or shutil.which("gcc")
    compile_rc = 1
    compile_warn = "no C99 compiler found"
    if compiler is not None:
        c_flags, ld_flags, found_omp = detect_openmp_flags(compiler)
        if not found_omp and "gcc" not in Path(compiler).name.lower():
            c_flags, ld_flags = [], []
        comp = subprocess.run(
            [
                compiler,
                "-O3",
                "-std=c99",
                "-Wall",
                "-Wextra",
                *c_flags,
                str(c_path),
                *ld_flags,
                "-lm",
                "-o",
                str(exe_path),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        compile_rc = comp.returncode
        compile_warn = comp.stderr.strip()

    setup_s = time.perf_counter() - t0

    def _run_threads(nthreads: int, out_file: Path) -> tuple[dict[str, str], float, float]:
        env = dict(os.environ)
        env["OMP_NUM_THREADS"] = str(nthreads)
        proc = subprocess.run(
            [str(exe_path), str(out_file)],
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0:
            return {"RC": str(proc.returncode)}, math.inf, math.inf
        meta: dict[str, str] = {"RC": "0"}
        for line in proc.stdout.splitlines():
            if "=" in line:
                k_s, v_s = line.split("=", 1)
                meta[k_s.strip()] = v_s.strip()
        x_out = [float(ln) for ln in out_file.read_text(encoding="utf-8").splitlines() if ln]
        if len(x_out) != len(ref_x):
            return meta, math.inf, math.inf
        max_abs = max((abs(a - b) for a, b in zip(x_out, ref_x)), default=0.0)
        rel_diff = max_abs / max(ref_norm, 1e-30)
        return meta, rel_diff, float(meta.get("REL_RES", "inf"))

    def run_once() -> tuple[float, dict[str, Any]]:
        if compile_rc != 0:
            return 0.0, {
                "compile_rc": compile_rc,
                "compile_warnings": compile_warn,
                "max_disp_rel_err": max_disp_rel_err,
                "von_mises_rel_err": von_mises_rel_err,
                "flange_scf_gross": scf_gross,
            }
        t1 = time.perf_counter()
        m1, diff1, rr1 = _run_threads(1, td / "sol_1t.txt")
        m4, diff4, rr4 = _run_threads(4, td / "sol_4t.txt")
        wall = time.perf_counter() - t1
        return wall, {
            "compile_rc": compile_rc,
            "compile_warnings": compile_warn,
            "rc_1t": int(m1.get("RC", "1")),
            "rc_4t": int(m4.get("RC", "1")),
            "openmp_1t": m1.get("OPENMP", "0") == "1",
            "openmp_4t": m4.get("OPENMP", "0") == "1",
            "kernel_1t_s": float(m1.get("ELAPSED_S", "nan")),
            "kernel_4t_s": float(m4.get("ELAPSED_S", "nan")),
            "c99_iters": int(m1.get("ITERS", "0")),
            "c99_rel_res_1t": rr1,
            "c99_rel_res_4t": rr4,
            "parity_rel_diff_1t": diff1,
            "parity_rel_diff_4t": diff4,
            "max_disp_rel_err": max_disp_rel_err,
            "von_mises_rel_err": von_mises_rel_err,
            "flange_scf_gross": scf_gross,
            "flange_tets": len(flange_mesh.tets),
            "flange_nodes": len(flange_mesh.nodes),
            "beam_dofs": k_ff.nrows,
        }

    def check(m: dict[str, Any]) -> list[str]:
        fails: list[str] = []
        if m.get("compile_rc") != 0 or m.get("compile_warnings"):
            fails.append(f"compile_rc={m.get('compile_rc')} warnings={m.get('compile_warnings')!r}")
        if m.get("rc_1t") != 0 or m.get("rc_4t") != 0:
            fails.append(f"rc_1t={m.get('rc_1t')} rc_4t={m.get('rc_4t')}")
        if not (float(m.get("max_disp_rel_err", math.inf)) < 1e-11):
            fails.append(f"max_disp_rel_err={m.get('max_disp_rel_err')} >= 1e-11")
        if not (float(m.get("von_mises_rel_err", math.inf)) < 1e-11):
            fails.append(f"von_mises_rel_err={m.get('von_mises_rel_err')} >= 1e-11")
        if not (float(m.get("flange_scf_gross", 0.0)) > 1.8):
            fails.append(f"flange_scf_gross={m.get('flange_scf_gross')} <= 1.8")
        for key in ("parity_rel_diff_1t", "parity_rel_diff_4t"):
            val = float(m.get(key, math.inf))
            if not (val < 1e-12):
                fails.append(f"{key}={val} >= 1e-12")
        return fails

    return _PreparedBench(
        setup_s=setup_s,
        run_once=run_once,
        check_accuracy=check,
        cleanup=tmp.cleanup,
        description=(
            "elasticity_fem3d_c99: 3D uniaxial patch test, perforated CAD flange SDF "
            "SCF test, and C99/OpenMP sparse CSR Jacobi-PCG 1t+4t parity (10x5x5 beam)"
        ),
    )


def _prepare_b9_nonlinear_fem3d() -> _PreparedBench:
    from simulation.solvers.elasticity_fem3d import (
        jacobi_pcg_solve,
        lame_from_young_poisson,
    )
    from simulation.solvers.nonlinear_fem3d import (
        ContactFEM3D,
        ElastoplasticFEM3D,
        NeoHookeanFEM3D,
        PlaneObstacle,
        QuadraticElasticityFEM3D,
        TetMeshP2,
        compile_and_run_nonlinear_fem3d_c99,
        j2_uniaxial_exact_cycle,
        neo_hookean_uniaxial_exact,
    )
    from simulation.solvers.tet_mesh3d import AdaptiveTetMesh3D

    t0 = time.perf_counter()
    # Pre-build meshes once in setup.
    p2_patch_mesh = TetMeshP2.from_tet_mesh(
        AdaptiveTetMesh3D.box(((0.0, 0.0, 0.0), (1.0, 0.5, 0.4)), (2, 1, 1))
    )
    p2_cant_mesh = TetMeshP2.from_tet_mesh(
        AdaptiveTetMesh3D.box(((0.0, 0.0, 0.0), (1.0, 0.1, 0.1)), (10, 1, 1))
    )
    p2_unit_mesh = TetMeshP2.from_tet_mesh(
        AdaptiveTetMesh3D.box(((0.0, 0.0, 0.0), (1.0, 1.0, 1.0)), (1, 1, 1))
    )
    p2_c99_mesh = TetMeshP2.from_tet_mesh(
        AdaptiveTetMesh3D.box(((0.0, 0.0, 0.0), (1.0, 0.25, 0.25)), (4, 1, 1))
    )
    setup_s = time.perf_counter() - t0

    def _rel(a: float, b: float) -> float:
        return abs(a - b) / max(abs(b), 1e-30)

    def _vec_rel(comp: list[tuple[float, float, float]], ex: list[tuple[float, float, float]]) -> float:
        md = 0.0
        mr = 0.0
        for c, e in zip(comp, ex):
            d = math.sqrt((c[0] - e[0]) ** 2 + (c[1] - e[1]) ** 2 + (c[2] - e[2]) ** 2)
            r = math.sqrt(e[0] ** 2 + e[1] ** 2 + e[2] ** 2)
            md = max(md, d)
            mr = max(mr, r)
        return md / max(mr, 1e-30)

    def run_once() -> tuple[float, dict[str, Any]]:
        t1 = time.perf_counter()
        # 1. P2 quadratic bending patch test.
        young, nu = 1.0e7, 0.3
        lam, mu = lame_from_young_poisson(young, nu)
        s = 1.0e-3

        def u_exact(x: float, y: float, z: float) -> tuple[float, float, float]:
            return (
                s * (2.0 * x * x - y * y + 3.0 * x * z + 0.5 * z),
                s * (x * y + 1.5 * y * y - 0.8 * z * z + 0.2 * x),
                s * (-x * x + 0.5 * y * z + 1.2 * z * z - 0.4 * y),
            )

        def sig_exact(x: float, y: float, z: float) -> tuple[float, ...]:
            exx = s * (4.0 * x + 3.0 * z)
            eyy = s * (x + 3.0 * y)
            ezz = s * (0.5 * y + 2.4 * z)
            gyz = s * (-1.6 * z + 0.5 * z - 0.4)
            gxz = s * (3.0 * x + 0.5 - 2.0 * x)
            gxy = s * (-2.0 * y + y + 0.2)
            tr = exx + eyy + ezz
            return (
                lam * tr + 2.0 * mu * exx,
                lam * tr + 2.0 * mu * eyy,
                lam * tr + 2.0 * mu * ezz,
                mu * gyz,
                mu * gxz,
                mu * gxy,
            )

        bx = -((lam + 2.0 * mu) * 4.0 * s + lam * s + mu * (-s))
        by = -((lam + 2.0 * mu) * 3.0 * s + lam * 0.5 * s + mu * (-1.1 * s))
        bz = -(mu * s + (lam + 2.0 * mu) * 2.4 * s + lam * 3.0 * s)

        patch = QuadraticElasticityFEM3D(p2_patch_mesh, young_modulus=young, poisson_ratio=nu)
        patch.add_dirichlet_where(lambda x, y, z: x < 1e-12, u_exact)
        patch.add_body_force((bx, by, bz))
        for pred, nrm in (
            (lambda x, y, z: x > 1.0 - 1e-12, (1.0, 0.0, 0.0)),
            (lambda x, y, z: y < 1e-12, (0.0, -1.0, 0.0)),
            (lambda x, y, z: y > 0.5 - 1e-12, (0.0, 1.0, 0.0)),
            (lambda x, y, z: z < 1e-12, (0.0, 0.0, -1.0)),
            (lambda x, y, z: z > 0.4 - 1e-12, (0.0, 0.0, 1.0)),
        ):
            nx_v, ny_v, nz_v = nrm

            def _trac(x: float, y: float, z: float, _n=(nx_v, ny_v, nz_v)) -> tuple[float, float, float]:
                sxx, syy, szz, tyz, txz, txy = sig_exact(x, y, z)
                return (
                    sxx * _n[0] + txy * _n[1] + txz * _n[2],
                    txy * _n[0] + syy * _n[1] + tyz * _n[2],
                    txz * _n[0] + tyz * _n[1] + szz * _n[2],
                )

            patch.add_traction_where(
                pred,
                _trac,
                normal_filter=lambda fx, fy, fz, _n=(nx_v, ny_v, nz_v): (
                    fx * _n[0] + fy * _n[1] + fz * _n[2]
                )
                > 0.9,
            )
        patch_res = patch.solve(method="cholesky")
        p2_patch_err = _vec_rel(patch_res.displacements, [u_exact(*pt) for pt in p2_patch_mesh.nodes])

        # 2. Slender L/H=10 cantilever vs Timoshenko.
        length, width, height = 1.0, 0.1, 0.1
        total_load = -10.0
        area = width * height
        inertia = width * height**3 / 12.0
        shear_mod = young / (2.0 * (1.0 + nu))
        tip_timo = (
            abs(total_load) * length**3 / (3.0 * young * inertia)
            + abs(total_load) * length / ((5.0 / 6.0) * shear_mod * area)
        )
        cant = QuadraticElasticityFEM3D(p2_cant_mesh, young_modulus=young, poisson_ratio=nu)
        cant.add_dirichlet_where(lambda x, y, z: x < 1e-12, (0.0, 0.0, 0.0))
        cant.add_traction_where(
            lambda x, y, z: x > length - 1e-12,
            (0.0, 0.0, total_load / area),
            normal_filter=lambda fx, fy, fz: fx > 0.9,
        )
        cant_res = cant.solve(method="cholesky")
        tip_nodes = [i for i, pt in enumerate(p2_cant_mesh.nodes) if pt[0] > length - 1e-12]
        tip_uz = -sum(cant_res.displacements[i][2] for i in tip_nodes) / len(tip_nodes)
        cant_timo_err = _rel(tip_uz, tip_timo)

        # 3. Neo-Hookean 15% uniaxial stretch.
        y_nh, nu_nh = 1.0e6, 0.35
        lam_nh, mu_nh = lame_from_young_poisson(y_nh, nu_nh)
        lam1 = 1.15
        nh_ex = neo_hookean_uniaxial_exact(lam1, lam_nh, mu_nh)
        nh = NeoHookeanFEM3D(p2_unit_mesh, young_modulus=y_nh, poisson_ratio=nu_nh)
        nh.add_dirichlet_where(lambda x, y, z: x < 1e-12, (0.0, 0.0, 0.0), components=(0,))
        nh.add_dirichlet_where(lambda x, y, z: y < 1e-12, (0.0, 0.0, 0.0), components=(1,))
        nh.add_dirichlet_where(lambda x, y, z: z < 1e-12, (0.0, 0.0, 0.0), components=(2,))
        nh.add_dirichlet_where(lambda x, y, z: x > 1.0 - 1e-12, (lam1 - 1.0, 0.0, 0.0), components=(0,))
        nh_res = nh.solve(load_steps=3, tol=1e-11, method="cholesky")
        lam2 = nh_ex["lambda2"]
        nh_err = _vec_rel(
            nh_res.displacements,
            [((lam1 - 1.0) * p[0], (lam2 - 1.0) * p[1], (lam2 - 1.0) * p[2]) for p in p2_unit_mesh.nodes],
        )

        # 4. J2 elastoplastic load-unload-reload cycle.
        y_j2, nu_j2, sy, h_mod, eps_pk = 2.0e11, 0.3, 2.5e8, 2.0e10, 3.0e-3
        j2_ex = j2_uniaxial_exact_cycle(y_j2, sy, h_mod, eps_pk)
        ep = ElastoplasticFEM3D(
            p2_unit_mesh,
            young_modulus=y_j2,
            poisson_ratio=nu_j2,
            yield_stress=sy,
            hardening_modulus=h_mod,
        )

        def _rollers() -> None:
            ep.clear_boundary_conditions()
            ep.add_dirichlet_where(lambda x, y, z: x < 1e-12, (0.0, 0.0, 0.0), components=(0,))
            ep.add_dirichlet_where(lambda x, y, z: y < 1e-12, (0.0, 0.0, 0.0), components=(1,))
            ep.add_dirichlet_where(lambda x, y, z: z < 1e-12, (0.0, 0.0, 0.0), components=(2,))

        _rollers()
        ep.add_dirichlet_where(lambda x, y, z: x > 1.0 - 1e-12, (eps_pk, 0.0, 0.0), components=(0,))
        r_load = ep.solve_step(tol=1e-11, method="cholesky")
        _rollers()
        r_unl = ep.solve_step(tol=1e-11, method="cholesky")
        reload_above = j2_ex["reload_yield_stress"] + 2.0e7
        _rollers()
        ep.add_traction_where(
            lambda x, y, z: x > 1.0 - 1e-12,
            (reload_above, 0.0, 0.0),
            normal_filter=lambda fx, fy, fz: fx > 0.9,
        )
        r_rel = ep.solve_step(tol=1e-11, method="cholesky")
        expected_a2 = (reload_above - sy) / h_mod
        x1_nodes = [i for i, pt in enumerate(p2_unit_mesh.nodes) if pt[0] > 1.0 - 1e-12]
        res_ux = sum(r_unl.displacements[i][0] for i in x1_nodes) / len(x1_nodes)
        j2_err = max(
            max(_rel(sv[0], j2_ex["peak_stress"]) for sv in r_load.stresses),
            _rel(res_ux, j2_ex["residual_plastic_strain"]),
            max(_rel(av, expected_a2) for av in r_rel.plastic_strain),
        )

        # 5. Signorini-Coulomb slip saturation.
        mu_f = 0.3
        slip = ContactFEM3D(p2_unit_mesh, young_modulus=1.0e5, poisson_ratio=0.0, friction_coeff=mu_f)
        slip.add_obstacle(PlaneObstacle(point=(0.0, 0.0, 0.0), normal=(0.0, 0.0, 1.0)))
        slip.add_dirichlet_where(lambda x, y, z: z > 1.0 - 1e-12, (0.08, 0.0, -0.05))
        slip.set_contact_nodes([i for i, pt in enumerate(p2_unit_mesh.nodes) if pt[2] < 1e-12])
        slip_res = slip.solve(tol=1e-9, gap_tol=1e-7, max_al_iter=40)
        sum_ft = sum(math.sqrt(sum(c * c for c in v)) for v in slip_res.tangential_forces.values())
        coulomb_err = _rel(sum_ft, mu_f * slip_res.total_normal_force)

        # 6. C99/OpenMP sparse CSR Jacobi-PCG parity.
        c99_fem = QuadraticElasticityFEM3D(p2_c99_mesh, young_modulus=2.0e7, poisson_ratio=0.3)
        c99_fem.add_dirichlet_where(lambda x, y, z: x < 1e-12, (0.0, 0.0, 0.0))
        c99_fem.add_traction_where(
            lambda x, y, z: x > 1.0 - 1e-12,
            (0.0, 0.0, -1.0e4),
            normal_filter=lambda fx, fy, fz: fx > 0.9,
        )
        k_ff, f_ff, _ = c99_fem.reduced_system()
        py_sol = jacobi_pcg_solve(k_ff, f_ff, tol=1e-13, max_iter=30000)
        c_omp = compile_and_run_nonlinear_fem3d_c99(
            k_ff,
            f_ff,
            tol=1e-13,
            max_iter=30000,
            use_openmp=True,
            num_threads=4,
            bench_repeats=3,
            reference_x=py_sol.x,
        )
        wall = time.perf_counter() - t1
        return wall, {
            "p2_patch_err": p2_patch_err,
            "cantilever_timoshenko_err": cant_timo_err,
            "neohookean_15pct_err": nh_err,
            "j2_cycle_err": j2_err,
            "coulomb_slip_err": coulomb_err,
            "coulomb_min_gap": float(slip_res.min_gap),
            "c99_compile_warnings": str(c_omp.get("compiler_warnings", "")),
            "c99_parity_rel_diff": float(c_omp.get("max_rel_diff", math.inf)),
            "c99_elapsed_s": float(c_omp.get("elapsed_s", math.nan)),
            "c99_dofs": int(k_ff.nrows),
        }

    def check(m: dict[str, Any]) -> list[str]:
        fails: list[str] = []
        if not (float(m.get("p2_patch_err", math.inf)) < 1e-11):
            fails.append(f"p2_patch_err={m.get('p2_patch_err')} >= 1e-11")
        if not (float(m.get("cantilever_timoshenko_err", math.inf)) < 0.05):
            fails.append(f"cantilever_timoshenko_err={m.get('cantilever_timoshenko_err')} >= 0.05")
        if not (float(m.get("neohookean_15pct_err", math.inf)) < 1e-10):
            fails.append(f"neohookean_15pct_err={m.get('neohookean_15pct_err')} >= 1e-10")
        if not (float(m.get("j2_cycle_err", math.inf)) < 1e-10):
            fails.append(f"j2_cycle_err={m.get('j2_cycle_err')} >= 1e-10")
        if not (float(m.get("coulomb_slip_err", math.inf)) < 1e-9):
            fails.append(f"coulomb_slip_err={m.get('coulomb_slip_err')} >= 1e-9")
        if m.get("c99_compile_warnings"):
            fails.append(f"c99_compile_warnings={m.get('c99_compile_warnings')!r}")
        if not (float(m.get("c99_parity_rel_diff", math.inf)) < 1e-11):
            fails.append(f"c99_parity_rel_diff={m.get('c99_parity_rel_diff')} >= 1e-11")
        return fails

    return _PreparedBench(
        setup_s=setup_s,
        run_once=run_once,
        check_accuracy=check,
        cleanup=lambda: None,
        description=(
            "nonlinear_fem3d_p2_c99: P2 patch test, L/H=10 Timoshenko cantilever, "
            "Neo-Hookean 15% stretch, J2 cycle, Signorini-Coulomb slip, and C99/OpenMP parity"
        ),
    )


def _prepare_b10_unstructured_fvm3d() -> _PreparedBench:
    from simulation.solvers.tet_mesh3d import AdaptiveTetMesh3D, orient3d
    from simulation.solvers.unstructured_fvm3d import (
        UnstructuredCompressibleFVM3D,
        UnstructuredDiffusionFVM3D,
        UnstructuredIncompressibleFVM3D,
        UnstructuredMesh3D,
        compile_and_run_unstructured_fvm3d_c99,
        primitive_to_conservative,
    )

    def _skew(tet_mesh: AdaptiveTetMesh3D, amp: float = 0.06) -> AdaptiveTetMesh3D:
        bnodes = tet_mesh.boundary_nodes()
        nodes = list(tet_mesh.nodes)
        for idx, (x, y, z) in enumerate(nodes):
            if idx in bnodes:
                continue
            cand = (
                x + amp * math.sin(2.0 * math.pi * y) * math.cos(math.pi * z),
                y + amp * math.sin(2.0 * math.pi * z) * math.cos(math.pi * x),
                z + amp * math.sin(2.0 * math.pi * x) * math.cos(math.pi * y),
            )
            old = nodes[idx]
            nodes[idx] = cand
            if any(
                orient3d(nodes[t[0]], nodes[t[1]], nodes[t[2]], nodes[t[3]]) <= 0.0
                for t in tet_mesh.tets
                if idx in t
            ):
                nodes[idx] = old
        return AdaptiveTetMesh3D(nodes, tet_mesh.tets, enforce_orientation=True)

    def _duct_cls(x0: float = 0.0, x1: float = 2.0, eps: float = 0.08):
        def _c(center: tuple[float, float, float], normal: tuple[float, float, float]) -> str:
            if center[0] <= x0 + eps and normal[0] < -0.5:
                return "inlet"
            if center[0] >= x1 - eps and normal[0] > 0.5:
                return "outlet"
            return "wall"

        return _c

    t0 = time.perf_counter()
    skew_mesh = UnstructuredMesh3D.from_tet_mesh(
        _skew(AdaptiveTetMesh3D.box(((0.0, 0.0, 0.0), (1.0, 1.0, 1.0)), (3, 3, 3)), amp=0.06)
    )

    def _pipe_sdf(x: float, y: float, z: float) -> float:
        r_pipe = math.sqrt(y * y + z * z) - 0.5
        d_ends = max(-x, x - 2.0)
        d_obs = math.sqrt((x - 1.0) ** 2 + y * y + z * z) - 0.16
        return max(max(r_pipe, d_ends), -d_obs)

    tet_ch = AdaptiveTetMesh3D.from_sdf(
        _pipe_sdf,
        ((0.0, -0.58, -0.58), (2.0, 0.58, 0.58)),
        subdivisions=(5, 3, 3),
        refine_passes=0,
        project_boundary=True,
    )
    ch_mesh = UnstructuredMesh3D.from_tet_mesh(
        tet_ch,
        boundary_classifier=_duct_cls(0.0, 2.0, eps=0.08),
        patch_types={"inlet": "patch", "outlet": "patch", "wall": "wall"},
    )
    c99_mesh = UnstructuredMesh3D.from_tet_mesh(
        AdaptiveTetMesh3D.box(((0.0, 0.0, 0.0), (1.0, 1.0, 1.0)), (3, 3, 3))
    )
    setup_s = time.perf_counter() - t0

    def run_once() -> tuple[float, dict[str, Any]]:
        t1 = time.perf_counter()
        # 1. Closure residual.
        closure_err = max(skew_mesh.closure_residual(), ch_mesh.closure_residual())

        # 2. Diffusion linear patch test on skewed non-orthogonal mesh.
        def _lin(x: float, y: float, z: float) -> float:
            return 2.0 * x - 3.0 * y + 5.0 * z + 1.5

        diff_res = UnstructuredDiffusionFVM3D(skew_mesh, diffusivity=1.7).solve(
            0.0, dirichlet_fn=_lin, max_non_orth_iters=40, tol=1e-14
        )
        exact_cells = [_lin(*c) for c in skew_mesh.cell_centroids]
        diff_patch_err = math.sqrt(
            sum((a - b) ** 2 for a, b in zip(diff_res.phi, exact_cells))
        ) / math.sqrt(sum(b * b for b in exact_cells))

        # 3. Curved SDF perforated channel SIMPLE.
        simple_sol = UnstructuredIncompressibleFVM3D(ch_mesh, rho=1.0, mu=0.15).solve(
            {
                "inlet": {"type": "inlet", "value": (0.5, 0.0, 0.0)},
                "outlet": {"type": "outlet", "pressure": 0.0},
                "wall": {"type": "wall", "value": (0.0, 0.0, 0.0)},
            },
            max_iter=150,
            alpha_u=0.7,
            alpha_p=0.3,
            n_non_orth_corr=25,
            mass_tol=1e-10,
            vel_tol=1e-8,
            linear_tol=1e-12,
        )

        # 4. HLLC freestream preservation on skewed mesh.
        hllc = UnstructuredCompressibleFVM3D(skew_mesh, gamma=1.4)
        u_inf = primitive_to_conservative(1.3, (1.2, -0.7, 0.4), 0.95, 1.4)
        s_inf = [u_inf] * skew_mesh.n_cells
        bcs_inf = {"boundary": {"type": "fixed", "state": u_inf}}
        rhs_inf = hllc.compute_residual(s_inf, bcs_inf)
        hllc_freestream_err = max(
            abs(r[k]) / max(abs(u_inf[k]), 1.0) for r in rhs_inf for k in range(5)
        )

        # 5. Closed-box mass & energy conservation on skewed mesh.
        pulse = [
            primitive_to_conservative(
                1.0 + 0.5 * math.exp(-12.0 * ((c[0] - 0.35) ** 2 + (c[1] - 0.6) ** 2 + (c[2] - 0.45) ** 2)),
                (0.2, -0.1, 0.15),
                1.0 + 1.5 * math.exp(-15.0 * ((c[0] - 0.35) ** 2 + (c[1] - 0.6) ** 2 + (c[2] - 0.45) ** 2)),
                1.4,
            )
            for c in skew_mesh.cell_centroids
        ]
        tot0 = hllc.total_conserved(pulse)
        end_st, _, _ = hllc.advance(pulse, 0.08, cfl=0.4, boundary_conditions={"boundary": {"type": "wall"}})
        tot1 = hllc.total_conserved(end_st)
        mass_drift = abs(tot1[0] - tot0[0]) / tot0[0]
        energy_drift = abs(tot1[4] - tot0[4]) / tot0[4]

        # 6. C99/OpenMP HLLC face-loop parity.
        c99_state = [
            primitive_to_conservative(
                1.0 + 0.3 * math.sin(3.0 * c[0] + c[1]),
                (0.4 * c[1], -0.3 * c[2], 0.2 * c[0]),
                1.0 + 0.5 * c[2],
                1.4,
            )
            for c in c99_mesh.cell_centroids
        ]
        py_rhs = UnstructuredCompressibleFVM3D(c99_mesh, gamma=1.4).compute_residual(
            c99_state, {"boundary": {"type": "wall"}}
        )
        c99_res = compile_and_run_unstructured_fvm3d_c99(
            c99_mesh,
            mode="hllc",
            gamma=1.4,
            state=c99_state,
            use_openmp=True,
            num_threads=4,
            bench_repeats=3,
            reference=[v for row in py_rhs for v in row],
        )
        wall = time.perf_counter() - t1
        return wall, {
            "closure_err": float(closure_err),
            "diffusion_patch_err": float(diff_patch_err),
            "simple_mass_residual": float(simple_sol.mass_residual),
            "simple_converged": bool(simple_sol.converged),
            "hllc_freestream_err": float(hllc_freestream_err),
            "mass_drift_rel": float(mass_drift),
            "energy_drift_rel": float(energy_drift),
            "c99_compile_warnings": str(c99_res.get("compiler_warnings", "")),
            "c99_parity_rel_diff": float(c99_res.get("max_rel_diff", math.inf)),
            "c99_elapsed_s": float(c99_res.get("elapsed_s", math.nan)),
            "ch_cells": int(ch_mesh.n_cells),
        }

    def check(m: dict[str, Any]) -> list[str]:
        fails: list[str] = []
        if not (float(m.get("closure_err", math.inf)) < 1e-12):
            fails.append(f"closure_err={m.get('closure_err')} >= 1e-12")
        if not (float(m.get("diffusion_patch_err", math.inf)) < 1e-12):
            fails.append(f"diffusion_patch_err={m.get('diffusion_patch_err')} >= 1e-12")
        if not (float(m.get("simple_mass_residual", math.inf)) < 1e-10):
            fails.append(f"simple_mass_residual={m.get('simple_mass_residual')} >= 1e-10")
        if not (float(m.get("hllc_freestream_err", math.inf)) < 1e-13):
            fails.append(f"hllc_freestream_err={m.get('hllc_freestream_err')} >= 1e-13")
        if not (float(m.get("mass_drift_rel", math.inf)) < 1e-13):
            fails.append(f"mass_drift_rel={m.get('mass_drift_rel')} >= 1e-13")
        if not (float(m.get("energy_drift_rel", math.inf)) < 1e-13):
            fails.append(f"energy_drift_rel={m.get('energy_drift_rel')} >= 1e-13")
        if m.get("c99_compile_warnings"):
            fails.append(f"c99_compile_warnings={m.get('c99_compile_warnings')!r}")
        if not (float(m.get("c99_parity_rel_diff", math.inf)) < 1e-12):
            fails.append(f"c99_parity_rel_diff={m.get('c99_parity_rel_diff')} >= 1e-12")
        return fails

    return _PreparedBench(
        setup_s=setup_s,
        run_once=run_once,
        check_accuracy=check,
        cleanup=lambda: None,
        description=(
            "unstructured_fvm3d_c99: geometric closure, non-orthogonal diffusion patch, "
            "curved SDF SIMPLE, HLLC freestream/conservation, and C99/OpenMP face-loop parity"
        ),
    )


def _prepare_b11_metal_gpu_live_3d() -> _PreparedBench:
    from simulation.language.codegen import metal_gpu_emitter as mgpu
    from simulation.solvers.sparse_solvers import SparseCSR

    tmp = tempfile.TemporaryDirectory(prefix="pe_pub_b11_")
    t0 = time.perf_counter()
    gpu_info = mgpu.detect_metal_gpu(force_refresh=True)
    csr = SparseCSR.gallery_poisson_3d(10, 10, 10)
    rhs = [1.0 + 0.02 * (i % 9) for i in range(csr.nrows)]
    setup_s = time.perf_counter() - t0

    def run_once() -> tuple[float, dict[str, Any]]:
        if not gpu_info.get("available", False):
            return 0.0, {"metal_available": False, "clang_warnings": 0}
        t1 = time.perf_counter()
        ac_24 = mgpu.run_metal_acoustic_fdtd_3d(24, 24, 24, 40, verify_cpu=True)
        ac_64 = mgpu.run_metal_acoustic_fdtd_3d(64, 64, 64, 60, verify_cpu=False)
        spmv = mgpu.run_metal_csr_spmv_pcg(csr, rhs, tol=1e-6, max_iters=500)
        mac = mgpu.run_metal_fluid_mac_3d(10, 10, 10, 5, nu=0.05, u_lid=1.0, verify_cpu=True)
        pt = mgpu.run_metal_path_tracer(
            width=160,
            height=120,
            spp=16,
            output_png=Path(tmp.name) / "cornell.png",
        )
        wall = time.perf_counter() - t1
        total_warnings = (
            int(gpu_info.get("clang_warnings", 0))
            + int(ac_24.get("clang_warnings", 0))
            + int(ac_64.get("clang_warnings", 0))
            + int(spmv.get("clang_warnings", 0))
            + int(mac.get("clang_warnings", 0))
            + int(pt.get("clang_warnings", 0))
        )
        return wall, {
            "metal_available": True,
            "device_name": str(gpu_info.get("device_name", "")),
            "clang_warnings": total_warnings,
            "fdtd_24_max_rel_err": float(ac_24.get("max_rel_err", math.inf)),
            "fdtd_24_all_finite": bool(ac_24.get("all_finite", False)),
            "fdtd_64_mcell_steps_per_s": float(ac_64.get("mcell_steps_per_s", 0.0)),
            "fdtd_64_all_finite": bool(ac_64.get("all_finite", False)),
            "spmv_rel_res": float(spmv.get("rel_res", math.inf)),
            "spmv_converged": bool(spmv.get("converged", False)),
            "mac_10_all_finite": bool(mac.get("all_finite", False)),
            "mac_10_max_div": float(mac.get("max_div", math.inf)),
            "mac_10_max_u_diff": float(mac.get("max_u_diff", math.inf)),
            "pt_mean_luma": float(pt.get("mean_luma", 0.0)),
            "pt_max_rgb": int(pt.get("max_rgb", 0)),
            "pt_mrays_per_s": float(pt.get("primary_mrays_per_s", 0.0)),
        }

    def check(m: dict[str, Any]) -> list[str]:
        fails: list[str] = []
        if not m.get("metal_available", False):
            fails.append("metal_available=False")
            return fails
        if int(m.get("clang_warnings", 1)) != 0:
            fails.append(f"clang_warnings={m.get('clang_warnings')} != 0")
        if not m.get("fdtd_24_all_finite", False) or not (
            float(m.get("fdtd_24_max_rel_err", math.inf)) < 5e-5
        ):
            fails.append(f"fdtd_24_max_rel_err={m.get('fdtd_24_max_rel_err')} >= 5e-5")
        if not m.get("fdtd_64_all_finite", False) or not (
            float(m.get("fdtd_64_mcell_steps_per_s", 0.0)) > 0.0
        ):
            fails.append(f"fdtd_64_mcell_steps_per_s={m.get('fdtd_64_mcell_steps_per_s')} <= 0")
        if not m.get("spmv_converged", False) or not (float(m.get("spmv_rel_res", math.inf)) < 1e-5):
            fails.append(f"spmv_rel_res={m.get('spmv_rel_res')} >= 1e-5")
        if not m.get("mac_10_all_finite", False) or not (float(m.get("mac_10_max_div", math.inf)) < 1e-4):
            fails.append(f"mac_10_max_div={m.get('mac_10_max_div')} >= 1e-4")
        luma = float(m.get("pt_mean_luma", 0.0))
        if not (0.25 < luma < 0.90):
            fails.append(f"pt_mean_luma={luma} outside (0.25, 0.90)")
        return fails

    return _PreparedBench(
        setup_s=setup_s,
        run_once=run_once,
        check_accuracy=check,
        cleanup=tmp.cleanup,
        description=(
            "metal_gpu_live_3d: Apple Metal GPU detection, 24^3 FDTD parity + 64^3 throughput, "
            "10^3 CSR SpMV/PCG, 10^3 MAC fluid parity, and 160x120 16-spp Metal path tracer"
        ),
    )


REGISTRY: dict[str, Callable[[], _PreparedBench]] = {
    "B1": _prepare_b1_mpi_poisson,
    "B2": _prepare_b2_cfd_channel_cylinder,
    "B3": _prepare_b3_sparse_amg,
    "B4": _prepare_b4_path_tracer_c99,
    "B5": _prepare_b5_turbulent_les_parity,
    "B6": _prepare_b6_mpi_acoustic,
    "B7": _prepare_b7_cfd_3d_turbulent_reacting,
    "B8": _prepare_b8_elasticity_fem3d,
    "B9": _prepare_b9_nonlinear_fem3d,
    "B10": _prepare_b10_unstructured_fvm3d,
    "B11": _prepare_b11_metal_gpu_live_3d,
}


def run_suite(
    benchmarks: list[str],
    *,
    repeats: int = 7,
    verify_accuracy: bool = True,
    out_dir: Path,
    argv: list[str] | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Run selected benchmarks and write `manifest.json` and `results.json` to `out_dir`."""
    if repeats < 1:
        raise ValueError("repeats must be >= 1")
    for key in benchmarks:
        if key not in REGISTRY:
            raise ValueError(f"unknown benchmark id {key!r}; valid ids: {', '.join(REGISTRY)}")

    out_dir.mkdir(parents=True, exist_ok=True)
    manifest = build_manifest(
        repeats=repeats,
        verify_accuracy=verify_accuracy,
        benchmarks=benchmarks,
        argv=sys.argv[1:] if argv is None else argv,
    )

    records: list[dict[str, Any]] = []
    disqualified = 0
    for key in benchmarks:
        prep = REGISTRY[key]()
        try:
            # 1 warmup (cold channel)
            cold_s, cold_metrics = prep.run_once()
            # N timed repeats (warm channel)
            warm_samples: list[float] = []
            last_metrics: dict[str, Any] = cold_metrics
            all_failures: list[str] = []
            if verify_accuracy:
                if not _all_finite(cold_metrics):
                    all_failures.append("warmup emitted NaN/Inf")
                all_failures.extend(f"warmup: {msg}" for msg in prep.check_accuracy(cold_metrics))

            for idx in range(repeats):
                elapsed, metrics = prep.run_once()
                warm_samples.append(elapsed)
                last_metrics = metrics
                if verify_accuracy:
                    if not _all_finite(metrics):
                        all_failures.append(f"repeat[{idx}] emitted NaN/Inf")
                    all_failures.extend(f"repeat[{idx}]: {msg}" for msg in prep.check_accuracy(metrics))

            status = "DISQUALIFIED" if all_failures else "PASS"
            if status == "DISQUALIFIED":
                disqualified += 1

            records.append(
                {
                    "id": key,
                    "description": prep.description,
                    "status": status,
                    "failures": all_failures,
                    "channels": {
                        "setup_s": prep.setup_s,
                        "cold_s": cold_s,
                        "warm_s": warm_samples,
                    },
                    "stats": _stats(warm_samples),
                    "peak_rss_bytes": _peak_rss_bytes(),
                    "accuracy": last_metrics,
                }
            )
        finally:
            prep.cleanup()

    results = {
        "schema_version": 1,
        "manifest_path": "manifest.json",
        "summary": {
            "total": len(records),
            "passed": len(records) - disqualified,
            "disqualified": disqualified,
            "verify_accuracy": bool(verify_accuracy),
        },
        "benchmarks": records,
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (out_dir / "results.json").write_text(json.dumps(results, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return manifest, results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Pinned reproducible public benchmark suite runner.")
    parser.add_argument("--repeats", type=int, default=7, help="Number of timed warm repeats (after 1 warmup).")
    parser.add_argument("--verify-accuracy", action="store_true", help="Enforce accuracy/NaN/warning disqualification gate.")
    parser.add_argument("--out-dir", type=Path, required=True, help="Output directory for manifest.json and results.json.")
    parser.add_argument(
        "--benchmarks",
        type=str,
        default=",".join(REGISTRY.keys()),
        help=f"Comma-separated benchmark ids (available: {','.join(REGISTRY.keys())}).",
    )
    args = parser.parse_args(argv)
    keys = [tok.strip().upper() for tok in args.benchmarks.split(",") if tok.strip()]
    _, results = run_suite(
        keys,
        repeats=args.repeats,
        verify_accuracy=args.verify_accuracy,
        out_dir=args.out_dir,
        argv=sys.argv[1:] if argv is None else argv,
    )
    for rec in results["benchmarks"]:
        st = rec["stats"]
        print(
            f"{rec['id']} [{rec['status']}] setup={rec['channels']['setup_s']:.3f}s "
            f"cold={rec['channels']['cold_s']:.3f}s median={st['median_s']:.4f}s "
            f"(p25={st['p25_s']:.4f}s p75={st['p75_s']:.4f}s min={st['min_s']:.4f}s max={st['max_s']:.4f}s) "
            f"rss={rec['peak_rss_bytes'] / (1024 * 1024):.1f}MiB"
        )
        for msg in rec["failures"]:
            print(f"  DISQUALIFIED reason: {msg}")
    if args.verify_accuracy and results["summary"]["disqualified"] > 0:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
