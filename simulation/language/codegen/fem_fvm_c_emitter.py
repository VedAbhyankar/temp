"""Subprocess C99/OpenMP compile-and-run bridge for 3D FEM and unstructured FVM kernels.

Isolates `subprocess`, `tempfile`, and `shutil` compiler invocations inside
`simulation/language/codegen/` so pure-Python solver modules under `simulation/solvers/`
carry zero native compilation or subprocess imports.
"""

from __future__ import annotations

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from typing import Any, Callable, Sequence

from simulation.language.codegen._c_common import detect_openmp_flags


def run_c99_kernel(
    c_source: str,
    *,
    prefix: str,
    stem: str,
    error_cls: type[Exception],
    use_openmp: bool = True,
    num_threads: int | None = None,
    bench_repeats: int = 1,
    compiler: str = "clang",
    allow_serial_fallback: bool = True,
    output_key: str = "x",
    reference: Sequence[float] | None = None,
    include_iterations: bool = True,
    include_compile_cmd: bool = True,
    ref_mismatch_msg: Callable[[int, int], str] | None = None,
) -> dict[str, Any]:
    """Compile (`-O3 -std=c99 -Wall -Wextra`) and execute an emitted C99/OpenMP kernel."""
    compiler_path = shutil.which(compiler)
    if compiler_path is None:
        raise error_cls(f"C compiler {compiler!r} not found on PATH")

    omp_cflags: list[str] = []
    omp_ldflags: list[str] = []
    omp_requested = bool(use_openmp)
    openmp_enabled = False
    if omp_requested:
        c_flags, ld_flags, found_libomp = detect_openmp_flags(compiler_path)
        if found_libomp or "gcc" in Path(compiler_path).name.lower():
            omp_cflags = c_flags
            omp_ldflags = ld_flags
            openmp_enabled = True
        elif not allow_serial_fallback:
            raise error_cls("OpenMP runtime (libomp) not found")

    with tempfile.TemporaryDirectory(prefix=prefix) as tmp:
        tmp_dir = Path(tmp)
        c_path = tmp_dir / f"{stem}.c"
        exe_path = tmp_dir / stem
        out_path = tmp_dir / "solution.txt"
        c_path.write_text(c_source, encoding="utf-8")

        cmd = [
            compiler_path,
            "-O3",
            "-std=c99",
            "-Wall",
            "-Wextra",
            *omp_cflags,
            str(c_path),
            *omp_ldflags,
            "-lm",
            "-o",
            str(exe_path),
        ]
        comp = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if comp.returncode != 0 and omp_requested and allow_serial_fallback and openmp_enabled:
            openmp_enabled = False
            omp_cflags = []
            omp_ldflags = []
            cmd = [
                compiler_path,
                "-O3",
                "-std=c99",
                "-Wall",
                "-Wextra",
                str(c_path),
                "-lm",
                "-o",
                str(exe_path),
            ]
            comp = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if comp.returncode != 0:
            raise error_cls(
                f"C99 compilation failed (exit {comp.returncode}): {' '.join(cmd)}\n{comp.stderr}"
            )

        env = os.environ.copy()
        if num_threads is not None:
            env["OMP_NUM_THREADS"] = str(max(1, int(num_threads)))

        run_proc = subprocess.run(
            [str(exe_path), str(out_path)],
            capture_output=True,
            text=True,
            env=env,
            check=False,
        )
        if run_proc.returncode != 0:
            raise error_cls(f"C99 executable failed (exit {run_proc.returncode}): {run_proc.stderr}")

        meta: dict[str, str] = {}
        for line in run_proc.stdout.splitlines():
            if "=" in line:
                key, val = line.split("=", 1)
                meta[key.strip()] = val.strip()

        values = [float(line) for line in out_path.read_text(encoding="utf-8").splitlines() if line]
        elapsed_s = float(meta["ELAPSED_S"])
        repeats = int(meta.get("REPEATS", str(max(1, int(bench_repeats)))))

        max_abs_diff: float | None = None
        max_rel_diff: float | None = None
        if reference is not None:
            if len(reference) != len(values):
                msg = (
                    ref_mismatch_msg(len(reference), len(values))
                    if ref_mismatch_msg is not None
                    else f"reference length {len(reference)} differs from C99 output {len(values)}"
                )
                raise error_cls(msg)
            max_abs_diff = max((abs(a - b_val) for a, b_val in zip(values, reference)), default=0.0)
            ref_norm = max((abs(b_val) for b_val in reference), default=0.0)
            max_rel_diff = max_abs_diff / max(ref_norm, 1e-30)

        out: dict[str, Any] = {
            output_key: values,
            "elapsed_s": elapsed_s,
            "avg_elapsed_s": elapsed_s / max(1, repeats),
            "openmp_enabled": meta.get("OPENMP", "0") == "1",
            "num_threads": int(meta.get("THREADS", "1")),
            "compiler": compiler_path,
            "compiler_warnings": comp.stderr.strip(),
            "c_source": c_source,
            "max_abs_diff": max_abs_diff,
            "max_rel_diff": max_rel_diff,
        }
        if include_iterations:
            out["iterations"] = int(meta["ITERS"])
            out["relative_residual"] = float(meta["REL_RES"])
        if include_compile_cmd:
            out["compile_cmd"] = cmd
        return out


__all__ = ["run_c99_kernel"]
