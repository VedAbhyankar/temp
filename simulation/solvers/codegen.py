"""Central C99 shared-library compilation and content-hash caching for emitted kernels.

Two flag profiles keep strict IEEE 754 interval discipline apart from plain float kernels:

- `INTERVAL_FLAGS`: disables fast-math and FMA contraction (`-frounding-math -fno-fast-math
  -ffp-contract=off`) so `fesetround(FE_UPWARD)` produces proven enclosures (A0.7).
- `FLOAT_FLAGS`: standard `-O2 -std=c99 -shared -fPIC` for PDE, geodesic, and lattice kernels.

Standard library alone (`ctypes`, `hashlib`, `os`, `subprocess`, `tempfile`, `pathlib`).
"""

from __future__ import annotations

import ctypes
import hashlib
import os
import subprocess
import tempfile
from pathlib import Path

INTERVAL_FLAGS = [
    "-O2",
    "-std=c99",
    "-frounding-math",
    "-fno-fast-math",
    "-ffp-contract=off",
    "-shared",
    "-fPIC",
]
FLOAT_FLAGS = ["-O2", "-std=c99", "-shared", "-fPIC"]

_PATH_CACHE: dict[tuple[str, str, str], Path] = {}
_LIB_CACHE: dict[Path, ctypes.CDLL] = {}
_OMP_CACHE: dict[str, tuple[str, ...]] = {}
_STATS = {"compiles": 0, "hits": 0}


def default_cache_dir() -> Path:
    """Return `.cache/codegen` under the repository root, falling back to the system temp folder."""
    repo_cache = Path(__file__).resolve().parents[2] / ".cache" / "codegen"
    try:
        repo_cache.mkdir(parents=True, exist_ok=True)
        probe = repo_cache / f".probe.{os.getpid()}"
        probe.write_text("", encoding="utf-8")
        probe.unlink(missing_ok=True)
        return repo_cache
    except OSError:
        fallback = Path(tempfile.gettempdir()) / "physics-engine-codegen"
        fallback.mkdir(parents=True, exist_ok=True)
        return fallback


def openmp_flags(compiler: str | None = None) -> tuple[str, ...]:
    """Return the flags that enable OpenMP on `compiler`, or `()` when OpenMP is unavailable."""
    cc = compiler or os.environ.get("CC", "cc")
    cached = _OMP_CACHE.get(cc)
    if cached is not None:
        return cached
    scratch = Path(tempfile.gettempdir())
    pid = os.getpid()
    probe = scratch / f"physics_engine_omp_probe_{pid}.c"
    binary = scratch / f"physics_engine_omp_probe_{pid}.out"
    probe.write_text(
        "#include <omp.h>\nint main(void) { return omp_get_max_threads() > 0 ? 0 : 1; }\n",
        encoding="utf-8",
    )
    candidates = (
        ("-fopenmp",),
        (
            "-Xpreprocessor",
            "-fopenmp",
            "-I/opt/homebrew/opt/libomp/include",
            "-L/opt/homebrew/opt/libomp/lib",
            "-lomp",
        ),
        (
            "-Xpreprocessor",
            "-fopenmp",
            "-I/usr/local/opt/libomp/include",
            "-L/usr/local/opt/libomp/lib",
            "-lomp",
        ),
    )
    found: tuple[str, ...] = ()
    try:
        for extra in candidates:
            result = subprocess.run(
                [cc, *extra, str(probe), "-o", str(binary)],
                capture_output=True,
                text=True,
            )
            if result.returncode == 0:
                found = extra
                break
    finally:
        probe.unlink(missing_ok=True)
        binary.unlink(missing_ok=True)
    _OMP_CACHE[cc] = found
    return found


def resolve_openmp_flags(flags, *, compiler: str | None = None) -> tuple[str, ...]:
    """Expand `-fopenmp` inside `flags` to the compiler's working OpenMP flags."""
    seq = tuple(flags)
    if "-fopenmp" not in seq:
        return seq
    rest = tuple(flag for flag in seq if flag != "-fopenmp")
    return rest + openmp_flags(compiler=compiler)


def compile_shared(
    source: str,
    *,
    flags,
    extra_libs: tuple[str, ...] = ("-lm",),
    cache_dir: str | Path | None = None,
    prefix: str = "kernel",
) -> Path:
    """Compile C99 `source` to a shared library, cached in-process and on disk by content hash."""
    compiler = os.environ.get("CC", "cc")
    resolved_flags = resolve_openmp_flags(flags, compiler=compiler)
    libs = tuple(extra_libs)
    target_dir = Path(cache_dir) if cache_dir is not None else default_cache_dir()
    target_dir.mkdir(parents=True, exist_ok=True)

    payload = "\0".join((compiler, " ".join(resolved_flags), " ".join(libs), source))
    digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:24]
    key = (str(target_dir.resolve()), prefix, digest)

    cached = _PATH_CACHE.get(key)
    if cached is not None and cached.exists():
        _STATS["hits"] += 1
        return cached

    library = target_dir / f"{prefix}_{digest}.so"
    if library.exists():
        _PATH_CACHE[key] = library
        _STATS["hits"] += 1
        return library

    pid = os.getpid()
    source_file = target_dir / f"{prefix}_{digest}.{pid}.c"
    temp_library = target_dir / f"{prefix}_{digest}.{pid}.tmp"
    source_file.write_text(source, encoding="utf-8")
    try:
        made = subprocess.run(
            [compiler, *resolved_flags, str(source_file), "-o", str(temp_library), *libs],
            capture_output=True,
            text=True,
        )
        if made.returncode != 0:
            raise RuntimeError(f"{compiler} failed on generated C: {made.stderr.strip()[:400]}")
        os.replace(temp_library, library)
    finally:
        source_file.unlink(missing_ok=True)
        temp_library.unlink(missing_ok=True)

    _STATS["compiles"] += 1
    _PATH_CACHE[key] = library
    return library


def load_shared(library_path: str | Path) -> ctypes.CDLL:
    """Load a compiled shared library and retain its `ctypes.CDLL` handle in process memory."""
    resolved = Path(library_path).resolve()
    cached = _LIB_CACHE.get(resolved)
    if cached is not None:
        return cached
    loaded = ctypes.CDLL(str(resolved))
    _LIB_CACHE[resolved] = loaded
    return loaded


def build_interval_library(
    source: str,
    *,
    flags=None,
    extra_libs: tuple[str, ...] = ("-lm",),
    cache_dir: str | Path | None = None,
) -> ctypes.CDLL:
    """Compile and load a strict IEEE 754 interval C99 shared library using `INTERVAL_FLAGS`."""
    use_flags = INTERVAL_FLAGS if flags is None else flags
    path = compile_shared(
        source,
        flags=use_flags,
        extra_libs=extra_libs,
        cache_dir=cache_dir,
        prefix="interval",
    )
    return load_shared(path)


def build_float_library(
    source: str,
    *,
    openmp: bool = False,
    flags=None,
    extra_libs: tuple[str, ...] = ("-lm",),
    cache_dir: str | Path | None = None,
) -> ctypes.CDLL:
    """Compile and load a plain binary64 C99 shared library using `FLOAT_FLAGS`."""
    base = tuple(FLOAT_FLAGS) if flags is None else tuple(flags)
    if openmp and "-fopenmp" not in base:
        base = base + ("-fopenmp",)
    path = compile_shared(
        source,
        flags=base,
        extra_libs=extra_libs,
        cache_dir=cache_dir,
        prefix="float",
    )
    return load_shared(path)


def cache_stats() -> dict[str, int]:
    """Return counts of cached paths, loaded libraries, compilations, and cache hits."""
    return {
        "paths": len(_PATH_CACHE),
        "libraries": len(_LIB_CACHE),
        "compiles": _STATS["compiles"],
        "hits": _STATS["hits"],
    }


def compile_wasm(
    source: str,
    *,
    cache_dir: str | Path | None = None,
    prefix: str = "world",
) -> Path:
    """Compile portable C99 interval source to a WebAssembly `.wasm` module using `emcc` or `clang`."""
    target_dir = Path(cache_dir) if cache_dir is not None else default_cache_dir()
    target_dir.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(source.encode("utf-8")).hexdigest()[:24]
    out_wasm = target_dir / f"{prefix}_{digest}.wasm"
    if out_wasm.exists():
        _STATS["hits"] += 1
        return out_wasm

    pid = os.getpid()
    src_file = target_dir / f"{prefix}_{digest}.{pid}.c"
    tmp_wasm = target_dir / f"{prefix}_{digest}.{pid}.tmp.wasm"
    src_file.write_text(source, encoding="utf-8")
    commands = (
        ["emcc", "-O2", "-std=c99", "-sSTANDALONE_WASM=1", "--no-entry", str(src_file), "-o", str(tmp_wasm)],
        [
            "clang",
            "--target=wasm32",
            "-O2",
            "-std=c99",
            "-nostdlib",
            "-Wl,--no-entry",
            "-Wl,--export-dynamic",
            str(src_file),
            "-o",
            str(tmp_wasm),
        ],
    )
    last_err = ""
    try:
        for cmd in commands:
            try:
                res = subprocess.run(cmd, capture_output=True, text=True)
            except FileNotFoundError as exc:
                last_err = str(exc)
                continue
            if res.returncode == 0 and tmp_wasm.exists():
                os.replace(tmp_wasm, out_wasm)
                _STATS["compiles"] += 1
                return out_wasm
            last_err = res.stderr.strip()[:300]
        raise RuntimeError(f"no working wasm32 compiler (emcc or clang+wasm-ld) succeeded: {last_err}")
    finally:
        src_file.unlink(missing_ok=True)
        tmp_wasm.unlink(missing_ok=True)
