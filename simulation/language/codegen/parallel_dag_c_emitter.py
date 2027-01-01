"""Standalone ISO C99 + OpenMP wave-scheduled DAG emitter and live runner.

Generates zero-dependency ISO C99 source strings from a `ParallelPlan` produced by
`simulation.language.analysis.parallel_dag`, keeping 100% pure Python stdlib compliance and
single-threaded host imports (`A0.49`):
  - Waves classified as `openmp`, `mpi`, or `mpi_openmp` with two or more terms emit
    `#pragma omp parallel sections` across independent wave terms.
  - Heavy per-term loops emit `#pragma omp parallel for schedule(static) reduction(+:...)`.
  - Explicit barrier boundaries (`#pragma omp flush` plus barrier markers) separate waves.
  - Wave outputs combine in each wave's fixed deterministic `reduction_order`, so serial
    (`OMP_NUM_THREADS=1`) and multi-threaded (`OMP_NUM_THREADS=4`) runs agree to machine
    precision.
  - `compile_and_run_openmp_dag` invokes `clang -O3 -std=c99 -Wall -Wextra` with macOS
    `/opt/homebrew/opt/libomp` auto-detection and serial fallback when `libomp` is absent.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
from typing import Sequence

from simulation.language.analysis.parallel_dag import ParallelPlan, ParallelWave, TermIO

_PARALLEL_HINTS = frozenset({"openmp", "mpi", "mpi_openmp"})
_IDENT_RE = re.compile(r"[^A-Za-z0-9_]+")
_HOMEBREW_LIBOMP_PREFIXES = ("/opt/homebrew/opt/libomp", "/usr/local/opt/libomp")


class OpenMPDAGRuntimeError(RuntimeError):
    """Raised when C99/OpenMP toolchain compilation or execution fails."""


@dataclass(frozen=True)
class OpenMPDAGRunResult:
    """Output, timing, and deterministic reduction values from one C99/OpenMP run."""

    source_path: Path
    executable_path: Path
    threads: int
    openmp_enabled: bool
    returncode: int
    stdout: str
    stderr: str
    kernel_time_s: float
    wall_time_s: float
    final_value: float
    term_values: dict[str, float]
    wave_sums: tuple[float, ...]
    payload: dict[str, float | int | str]


@dataclass(frozen=True)
class OpenMPDAGBenchmarkResult:
    """Comparison across thread counts for a compiled C99/OpenMP DAG executable."""

    source_path: Path
    executable_path: Path
    openmp_enabled: bool
    compile_flags: tuple[str, ...]
    runs: dict[int, OpenMPDAGRunResult]
    max_abs_diff: float
    speedup_by_threads: dict[int, float]
    fallback_reason: str | None


def _sanitize_c_ident(name: str, index: int) -> str:
    cleaned = _IDENT_RE.sub("_", name).strip("_")
    if not cleaned:
        cleaned = "term"
    if cleaned[0].isdigit():
        cleaned = f"t_{cleaned}"
    return f"t{index}_{cleaned}"


def _parse_payload(stdout: str) -> dict[str, float | int | str]:
    payload: dict[str, float | int | str] = {}
    for line in stdout.splitlines():
        stripped = line.strip()
        if not stripped or "=" not in stripped:
            continue
        key, raw = stripped.split("=", 1)
        key = key.strip()
        raw = raw.strip()
        if not key:
            continue
        try:
            if any(ch in raw for ch in (".", "e", "E")):
                payload[key] = float(raw)
            else:
                payload[key] = int(raw)
        except ValueError:
            payload[key] = raw
    return payload


def _term_weight(term: TermIO, index: int) -> float:
    base = 1.0 + 0.125 * float((index % 7) + 1)
    scale = max(0.25, min(4.0, math.sqrt(max(term.cost, 0.25))))
    return round(base * (0.75 + 0.25 * scale), 6)


def _wave_input_sources(plan: ParallelPlan) -> dict[int, tuple[int, ...]]:
    """Map each wave index to predecessor wave indices required by `plan.edges`."""
    wave_of_term: dict[str, int] = {}
    for wave in plan.waves:
        for name in wave.terms:
            wave_of_term[name] = wave.index
    deps: dict[int, set[int]] = {wave.index: set() for wave in plan.waves}
    for edge in plan.edges:
        src_w = wave_of_term.get(edge.src)
        dst_w = wave_of_term.get(edge.dst)
        if src_w is not None and dst_w is not None and src_w < dst_w:
            deps[dst_w].add(src_w)
    return {idx: tuple(sorted(preds)) for idx, preds in deps.items()}


def _is_parallel_wave(wave: ParallelWave) -> bool:
    return wave.backend_hint in _PARALLEL_HINTS and len(wave.terms) >= 2


def emit_parallel_dag_openmp_c99(
    plan: ParallelPlan,
    *,
    work_iters: int = 200000,
    array_size: int = 1024,
) -> str:
    """Emit standalone ISO C99 + OpenMP source implementing a wave-scheduled `ParallelPlan`.

    Each wave reads the committed deterministic scalar states of earlier waves, executes
    independent `[openmp]` / `[mpi]` / `[mpi_openmp]` wave terms inside `#pragma omp parallel
    sections`, runs heavy per-term loops with `#pragma omp parallel for reduction(+:...)`,
    enforces a wave boundary (`#pragma omp flush` after the implicit parallel-sections barrier),
    and reduces outputs strictly in each wave's `reduction_order`.
    """
    if not isinstance(plan, ParallelPlan):
        raise TypeError(
            f"emit_parallel_dag_openmp_c99 expects a ParallelPlan, got {type(plan).__name__}"
        )
    iters = int(work_iters)
    arr_len = int(array_size)
    if iters < 1:
        raise ValueError(f"work_iters must be >= 1, got {work_iters!r}")
    if arr_len < 1:
        raise ValueError(f"array_size must be >= 1, got {array_size!r}")

    term_by_name: dict[str, TermIO] = {term.name: term for term in plan.terms}
    ordered_terms: list[str] = []
    for wave in plan.waves:
        for name in wave.reduction_order:
            ordered_terms.append(name)
    term_idx_by_name = {name: idx for idx, name in enumerate(ordered_terms)}
    c_ident_by_name = {
        name: _sanitize_c_ident(name, idx) for idx, name in enumerate(ordered_terms)
    }
    wave_deps = _wave_input_sources(plan)
    num_terms = len(ordered_terms)
    num_waves = len(plan.waves)

    lines: list[str] = [
        "/* Auto-generated standalone ISO C99 + OpenMP wave-scheduled DAG kernel. */",
        "#define _POSIX_C_SOURCE 200809L",
        "#include <math.h>",
        "#include <stdio.h>",
        "#include <stdlib.h>",
        "#include <time.h>",
        "#ifdef _OPENMP",
        "#include <omp.h>",
        "#endif",
        "",
        f"static const long PE_DEFAULT_WORK_ITERS = {iters}L;",
        f"static const int PE_DEFAULT_ARRAY_SIZE = {arr_len};",
        f"static const int PE_NUM_WAVES = {num_waves};",
        f"static const int PE_NUM_TERMS = {num_terms};",
        "",
        "static double pe_wall_time_s(void) {",
        "#ifdef _OPENMP",
        "    return omp_get_wtime();",
        "#else",
        "    struct timespec ts;",
        "    if (clock_gettime(CLOCK_MONOTONIC, &ts) != 0) {",
        "        return 0.0;",
        "    }",
        "    return (double)ts.tv_sec + (double)ts.tv_nsec * 1e-9;",
        "#endif",
        "}",
        "",
        "static double pe_eval_term_kernel(",
        "    double wave_in,",
        "    double weight,",
        "    int term_id,",
        "    long work_iters,",
        "    int array_size,",
        "    double *buf",
        ") {",
        "    int n = array_size > 0 ? array_size : 1;",
        "    long total_iters = work_iters > 0 ? work_iters : 1L;",
        "    long reps = total_iters / (long)n;",
        "    long rem = total_iters % (long)n;",
        "    if (reps < 1L) {",
        "        reps = 1L;",
        "        rem = 0L;",
        "    }",
        "    double phase = 0.03125 * (double)(term_id + 1) + weight * 0.125;",
        "    double scale = 1.0 / (double)n;",
        "    double acc = 0.0;",
        "    #ifdef _OPENMP",
        "    #pragma omp parallel for schedule(static) reduction(+:acc)",
        "    #endif",
        "    for (int i = 0; i < n; ++i) {",
        "        double base = 0.35 + 0.15 * sin(wave_in * 0.25 + phase + (double)i * scale);",
        "        double x = base;",
        "        double local_sum = 0.0;",
        "        long count = reps + ((long)i < rem ? 1L : 0L);",
        "        for (long r = 0; r < count; ++r) {",
        "            double ang = x + phase + (double)(r & 31L) * 0.015625;",
        "            double s = sin(ang);",
        "            double c = cos(ang * 0.5 + 0.125);",
        "            x = 0.5 * (x + 0.35 + 0.15 * s * s + 0.15 * c * c);",
        "            local_sum += x;",
        "        }",
        "        double elem = (local_sum / (double)count) * scale;",
        "        buf[i] = elem;",
        "        acc += elem;",
        "    }",
        "    return acc;",
        "}",
        "",
    ]

    for idx, name in enumerate(ordered_terms):
        term = term_by_name[name]
        c_name = c_ident_by_name[name]
        weight = _term_weight(term, idx)
        lines.extend(
            [
                f"/* Term {idx}: {name} (kind={term.kind}, cost={term.cost}) */",
                f"static double pe_term_{c_name}(",
                "    double wave_in,",
                "    long work_iters,",
                "    int array_size,",
                "    double *buf",
                ") {",
                f"    return pe_eval_term_kernel(wave_in, {weight:.6f}, {idx}, work_iters, array_size, buf);",
                "}",
                "",
            ]
        )

    lines.extend(
        [
            "int main(int argc, char **argv) {",
            "    long work_iters = PE_DEFAULT_WORK_ITERS;",
            "    int array_size = PE_DEFAULT_ARRAY_SIZE;",
            "    double seed = 1.0;",
            "    if (argc > 1) {",
            "        long parsed = strtol(argv[1], NULL, 10);",
            "        if (parsed > 0) {",
            "            work_iters = parsed;",
            "        }",
            "    }",
            "    if (argc > 2) {",
            "        int parsed_n = (int)strtol(argv[2], NULL, 10);",
            "        if (parsed_n > 0) {",
            "            array_size = parsed_n;",
            "        }",
            "    }",
            "    if (argc > 3) {",
            "        seed = strtod(argv[3], NULL);",
            "    }",
            "    int openmp_enabled = 0;",
            "    int threads_used = 1;",
            "#ifdef _OPENMP",
            "    openmp_enabled = 1;",
            "    threads_used = omp_get_max_threads();",
            "#endif",
            f"    int buf_count = {max(1, num_terms)};",
            "    double *scratch = (double *)calloc((size_t)buf_count * (size_t)array_size, sizeof(double));",
            "    if (scratch == NULL) {",
            '        fprintf(stderr, "allocation failed\\n");',
            "        return 1;",
            "    }",
            f"    double term_vals[{max(1, num_terms)}] = {{0.0}};",
            f"    double wave_sums[{max(1, num_waves)}] = {{0.0}};",
            "    double t_start = pe_wall_time_s();",
            "    double current_state = seed;",
            "",
        ]
    )

    for wave_pos, wave in enumerate(plan.waves):
        preds = wave_deps.get(wave.index, ())
        if preds:
            pred_expr = " + ".join(f"wave_sums[{p_idx}]" for p_idx in preds)
            wave_in_expr = f"({pred_expr}) / {float(len(preds)):.1f}"
        elif wave_pos > 0:
            wave_in_expr = "current_state"
        else:
            wave_in_expr = "seed"

        lines.append(
            f"    /* Wave {wave.index} [{wave.backend_hint}]: "
            f"{', '.join(wave.reduction_order)} */"
        )
        lines.append(f"    double wave_in_{wave_pos} = {wave_in_expr};")

        if wave.backend_hint == "serial_barrier":
            lines.append("    /* BARRIER: entering serial_barrier wave */")
            lines.append("#ifdef _OPENMP")
            lines.append("    #pragma omp flush")
            lines.append("#endif")

        if _is_parallel_wave(wave):
            lines.append("#ifdef _OPENMP")
            lines.append("    #pragma omp parallel sections")
            lines.append("#endif")
            lines.append("    {")
            for name in wave.terms:
                t_idx = term_idx_by_name[name]
                c_name = c_ident_by_name[name]
                lines.append("#ifdef _OPENMP")
                lines.append("        #pragma omp section")
                lines.append("#endif")
                lines.append("        {")
                lines.append(
                    f"            term_vals[{t_idx}] = pe_term_{c_name}("
                    f"wave_in_{wave_pos}, work_iters, array_size, "
                    f"scratch + (size_t){t_idx} * (size_t)array_size);"
                )
                lines.append("        }")
            lines.append("    }")
            lines.append(f"    /* BARRIER: wave {wave.index} complete */")
            lines.append("#ifdef _OPENMP")
            lines.append("    #pragma omp flush")
            lines.append("#endif")
        else:
            for name in wave.terms:
                t_idx = term_idx_by_name[name]
                c_name = c_ident_by_name[name]
                lines.append(
                    f"    term_vals[{t_idx}] = pe_term_{c_name}("
                    f"wave_in_{wave_pos}, work_iters, array_size, "
                    f"scratch + (size_t){t_idx} * (size_t)array_size);"
                )

        if wave.backend_hint == "serial_barrier":
            lines.append("    /* BARRIER: exiting serial_barrier wave */")
            lines.append("#ifdef _OPENMP")
            lines.append("    #pragma omp flush")
            lines.append("#endif")

        lines.append(
            f"    /* Fixed deterministic reduction_order: {', '.join(wave.reduction_order)} */"
        )
        lines.append(f"    double wave_sum_{wave_pos} = 0.0;")
        for name in wave.reduction_order:
            t_idx = term_idx_by_name[name]
            lines.append(f"    wave_sum_{wave_pos} += term_vals[{t_idx}];")
        lines.append(f"    wave_sums[{wave_pos}] = wave_sum_{wave_pos};")
        lines.append(f"    current_state = wave_sum_{wave_pos} / {float(len(wave.reduction_order)):.1f};")
        lines.append("")

    lines.extend(
        [
            "    double t_end = pe_wall_time_s();",
            "    double kernel_time_s = t_end - t_start;",
            "    double final_value = current_state;",
            '    printf("openmp_enabled=%d\\n", openmp_enabled);',
            '    printf("threads_used=%d\\n", threads_used);',
            '    printf("waves=%d\\n", PE_NUM_WAVES);',
            '    printf("terms=%d\\n", PE_NUM_TERMS);',
            '    printf("work_iters=%ld\\n", work_iters);',
            '    printf("array_size=%d\\n", array_size);',
            '    printf("kernel_time_s=%.9f\\n", kernel_time_s);',
            '    printf("final_value=%.17g\\n", final_value);',
            "    for (int w = 0; w < PE_NUM_WAVES; ++w) {",
            '        printf("wave_sum_%d=%.17g\\n", w, wave_sums[w]);',
            "    }",
            "    for (int t = 0; t < PE_NUM_TERMS; ++t) {",
            '        printf("term_val_%d=%.17g\\n", t, term_vals[t]);',
            "    }",
            "    free(scratch);",
            "    return 0;",
            "}",
            "",
        ]
    )
    return "\n".join(lines)


def detect_openmp_flags(compiler: str = "clang") -> list[str] | None:
    """Return compiler and linker flags enabling OpenMP, or `None` if unavailable."""
    for prefix in _HOMEBREW_LIBOMP_PREFIXES:
        inc = Path(prefix) / "include" / "omp.h"
        lib = Path(prefix) / "lib"
        if inc.is_file() and lib.is_dir():
            return [
                "-Xpreprocessor",
                "-fopenmp",
                f"-I{inc.parent}",
                f"-L{lib}",
                "-Xlinker",
                "-rpath",
                "-Xlinker",
                str(lib),
                "-lomp",
            ]
    compiler_path = shutil.which(compiler)
    if compiler_path is None:
        return None
    with tempfile.TemporaryDirectory(prefix="pe_omp_probe_") as td:
        src = Path(td) / "probe.c"
        exe = Path(td) / "probe"
        src.write_text(
            "#include <omp.h>\nint main(void) { return omp_get_max_threads() < 1; }\n",
            encoding="utf-8",
        )
        proc = subprocess.run(
            [compiler_path, "-fopenmp", str(src), "-o", str(exe)],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode == 0:
            return ["-fopenmp"]
    return None


def compile_openmp_dag(
    source_code: str,
    *,
    work_dir: Path | str | None = None,
    stem: str = "parallel_dag_omp",
    compiler: str = "clang",
    cflags: Sequence[str] = ("-O3", "-std=c99", "-Wall", "-Wextra"),
    allow_serial_fallback: bool = True,
) -> tuple[Path, Path, bool, tuple[str, ...], str | None, str]:
    """Write and compile generated C99/OpenMP DAG source, falling back to serial if needed.

    Returns `(source_path, executable_path, openmp_enabled, compile_flags, fallback_reason, stderr)`.
    """
    compiler_path = shutil.which(compiler)
    if compiler_path is None:
        raise OpenMPDAGRuntimeError(f"C compiler '{compiler}' was not found on PATH")

    base_dir = (
        Path(tempfile.mkdtemp(prefix="pe_omp_dag_")) if work_dir is None else Path(work_dir)
    )
    base_dir.mkdir(parents=True, exist_ok=True)
    from simulation.language.codegen._c_common import safe_stem

    safe = safe_stem(stem, "omp_dag")
    src_path = base_dir / f"{safe}.c"
    exe_path = base_dir / safe
    src_path.write_text(source_code, encoding="utf-8")

    omp_flags = detect_openmp_flags(compiler)
    fallback_reason: str | None = None
    if omp_flags is not None:
        used_flags = tuple(cflags) + tuple(omp_flags)
        openmp_enabled = True
    elif allow_serial_fallback:
        used_flags = tuple(cflags)
        openmp_enabled = False
        fallback_reason = "OpenMP runtime (libomp) not detected; compiled serial fallback"
    else:
        raise OpenMPDAGRuntimeError("OpenMP runtime (libomp) not detected")

    cmd = [compiler_path, *used_flags, str(src_path), "-o", str(exe_path), "-lm"]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise OpenMPDAGRuntimeError(
            f"compilation failed (exit {proc.returncode}): {' '.join(cmd)}\n{proc.stderr}"
        )
    return src_path, exe_path, openmp_enabled, used_flags, fallback_reason, proc.stderr


def _ordered_term_names(plan: ParallelPlan) -> tuple[str, ...]:
    names: list[str] = []
    for wave in plan.waves:
        names.extend(wave.reduction_order)
    return tuple(names)


def compile_and_run_openmp_dag(
    plan: ParallelPlan,
    *,
    threads: Sequence[int] = (1, 4),
    work_iters: int = 200000,
    array_size: int = 1024,
    seed: float = 1.0,
    work_dir: Path | str | None = None,
    stem: str = "parallel_dag_omp",
    compiler: str = "clang",
    cflags: Sequence[str] = ("-O3", "-std=c99", "-Wall", "-Wextra"),
    allow_serial_fallback: bool = True,
    timeout_s: float = 120.0,
) -> OpenMPDAGBenchmarkResult:
    """Emit, compile, and run a `ParallelPlan` across requested `OMP_NUM_THREADS` counts."""
    thread_counts = tuple(int(t) for t in threads)
    if not thread_counts or any(t < 1 for t in thread_counts):
        raise ValueError(f"threads must be a non-empty sequence of ints >= 1, got {threads!r}")

    source_code = emit_parallel_dag_openmp_c99(
        plan,
        work_iters=work_iters,
        array_size=array_size,
    )
    src_path, exe_path, openmp_enabled, used_flags, fallback_reason, compile_stderr = (
        compile_openmp_dag(
            source_code,
            work_dir=work_dir,
            stem=stem,
            compiler=compiler,
            cflags=cflags,
            allow_serial_fallback=allow_serial_fallback,
        )
    )

    ordered_names = _ordered_term_names(plan)
    runs: dict[int, OpenMPDAGRunResult] = {}

    for tcount in thread_counts:
        env = dict(os.environ)
        env["OMP_NUM_THREADS"] = str(tcount)
        t0 = time.perf_counter()
        proc = subprocess.run(
            [str(exe_path), str(int(work_iters)), str(int(array_size)), f"{float(seed):.17g}"],
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout_s,
            check=False,
        )
        wall_time_s = time.perf_counter() - t0
        if proc.returncode != 0:
            raise OpenMPDAGRuntimeError(
                f"execution failed for OMP_NUM_THREADS={tcount} "
                f"(exit {proc.returncode}):\n{proc.stderr}"
            )
        payload = _parse_payload(proc.stdout)
        wave_sums = tuple(
            float(payload[f"wave_sum_{idx}"]) for idx in range(len(plan.waves))
        )
        term_values = {
            name: float(payload[f"term_val_{idx}"]) for idx, name in enumerate(ordered_names)
        }
        runs[tcount] = OpenMPDAGRunResult(
            source_path=src_path,
            executable_path=exe_path,
            threads=tcount,
            openmp_enabled=bool(payload.get("openmp_enabled", int(openmp_enabled))),
            returncode=proc.returncode,
            stdout=proc.stdout,
            stderr=compile_stderr + proc.stderr,
            kernel_time_s=float(payload["kernel_time_s"]),
            wall_time_s=wall_time_s,
            final_value=float(payload["final_value"]),
            term_values=term_values,
            wave_sums=wave_sums,
            payload=payload,
        )

    baseline_threads = thread_counts[0]
    baseline = runs[baseline_threads]
    max_abs_diff = 0.0
    speedup_by_threads: dict[int, float] = {}

    for tcount in thread_counts:
        current = runs[tcount]
        max_abs_diff = max(max_abs_diff, abs(current.final_value - baseline.final_value))
        for b_sum, c_sum in zip(baseline.wave_sums, current.wave_sums):
            max_abs_diff = max(max_abs_diff, abs(c_sum - b_sum))
        for name in ordered_names:
            max_abs_diff = max(
                max_abs_diff, abs(current.term_values[name] - baseline.term_values[name])
            )
        speedup_by_threads[tcount] = (
            baseline.kernel_time_s / current.kernel_time_s
            if current.kernel_time_s > 0.0
            else 1.0
        )

    return OpenMPDAGBenchmarkResult(
        source_path=src_path,
        executable_path=exe_path,
        openmp_enabled=openmp_enabled,
        compile_flags=used_flags,
        runs=runs,
        max_abs_diff=max_abs_diff,
        speedup_by_threads=speedup_by_threads,
        fallback_reason=fallback_reason,
    )


__all__ = [
    "OpenMPDAGRuntimeError",
    "OpenMPDAGRunResult",
    "OpenMPDAGBenchmarkResult",
    "detect_openmp_flags",
    "emit_parallel_dag_openmp_c99",
    "compile_openmp_dag",
    "compile_and_run_openmp_dag",
]
