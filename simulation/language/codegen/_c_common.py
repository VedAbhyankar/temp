"""Shared safe C99/OpenMP formatting, escaping, compilation caching, and runtime detection."""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from typing import Iterable, Sequence

_C_IDENT_RE = re.compile(r"[^A-Za-z0-9_]+")
_SAFE_STEM_RE = re.compile(r"[^A-Za-z0-9_-]+")
_OMP_CACHE: dict[str, tuple[list[str], str | None]] = {}


def sanitize_c_ident(raw: str, fallback: str = "pe_item") -> str:
    """Return a valid C99 identifier containing only ASCII letters, digits, and underscores."""
    cleaned = _C_IDENT_RE.sub("_", str(raw or "")).strip("_")
    if not cleaned or cleaned[0].isdigit():
        cleaned = f"{fallback}_{cleaned}" if cleaned else fallback
    return cleaned[:64]


def escape_c_comment(raw: str) -> str:
    """Escape text for safe embedding inside a C `/* ... */` or `//` comment."""
    text = str(raw or "").replace("\r", " ").replace("\n", " ")
    text = text.replace("/*", "/ *").replace("*/", "* /")
    return text[:160]


def escape_c_string(raw: str, *, for_printf_format: bool = True) -> str:
    """Escape text for safe embedding inside a C string literal (optionally escaping `%`)."""
    text = (
        str(raw or "")
        .replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\r", " ")
        .replace("\n", " ")
        .replace("\x00", "")
    )
    if for_printf_format:
        text = text.replace("%", "%%")
    return text[:160]


def safe_stem(raw: str, fallback: str = "pe_kernel") -> str:
    """Return a basename-only file stem safe against path traversal."""
    base = Path(str(raw or "")).name
    cleaned = _SAFE_STEM_RE.sub("_", base).strip("._-")
    if not cleaned or ".." in cleaned:
        return fallback
    return cleaned[:64]


def exact_step_count(stop_time: float, dt: float) -> int:
    """Return the exact positive integer step count corresponding to `stop_time / dt`."""
    if dt <= 0.0:
        return 1
    return max(1, int(round(max(0.0, float(stop_time)) / float(dt))))


def c_f64_array(name: str, values: Sequence[float], per_line: int = 8) -> str:
    """Emit a C99 `static const double` array initializer."""
    if not values:
        return f"static const double {sanitize_c_ident(name)}[1] = {{0.0}};\n"
    items = [repr(float(v)) for v in values]
    lines = [
        "    " + ", ".join(items[i : i + per_line]) + ","
        for i in range(0, len(items), per_line)
    ]
    return f"static const double {sanitize_c_ident(name)}[{len(items)}] = {{\n" + "\n".join(lines) + "\n};\n"


def c_i32_array(name: str, values: Sequence[int], per_line: int = 16) -> str:
    """Emit a C99 `static const int` array initializer."""
    if not values:
        return f"static const int {sanitize_c_ident(name)}[1] = {{0}};\n"
    items = [str(int(v)) for v in values]
    lines = [
        "    " + ", ".join(items[i : i + per_line]) + ","
        for i in range(0, len(items), per_line)
    ]
    return f"static const int {sanitize_c_ident(name)}[{len(items)}] = {{\n" + "\n".join(lines) + "\n};\n"


def c_u8_array(name: str, values: Sequence[int], per_line: int = 24) -> str:
    """Emit a C99 `static const unsigned char` array initializer."""
    if not values:
        return f"static const unsigned char {sanitize_c_ident(name)}[1] = {{0}};\n"
    items = [str(1 if v else 0) for v in values]
    lines = [
        "    " + ", ".join(items[i : i + per_line]) + ","
        for i in range(0, len(items), per_line)
    ]
    return f"static const unsigned char {sanitize_c_ident(name)}[{len(items)}] = {{\n" + "\n".join(lines) + "\n};\n"


def detect_openmp_flags(compiler: str | None = None) -> tuple[list[str], str | None]:
    """Probe working OpenMP compile/link flags (supporting Homebrew libomp on macOS)."""
    cc = compiler or shutil.which("clang") or shutil.which("cc") or shutil.which("gcc")
    if not cc:
        return [], "no C compiler found"
    if cc in _OMP_CACHE:
        flags, err = _OMP_CACHE[cc]
        return list(flags), err

    candidates: list[list[str]] = [["-fopenmp"]]
    for prefix in ("/opt/homebrew/opt/libomp", "/usr/local/opt/libomp"):
        inc = Path(prefix) / "include"
        lib = Path(prefix) / "lib"
        if inc.is_dir() and lib.is_dir():
            candidates.append(
                [
                    "-Xpreprocessor",
                    "-fopenmp",
                    f"-I{inc}",
                    f"-L{lib}",
                    "-lomp",
                    "-Xlinker",
                    "-rpath",
                    "-Xlinker",
                    str(lib),
                ]
            )

    probe_src = "#include <omp.h>\nint main(void){return omp_get_max_threads()<1;}\n"
    last_err = "OpenMP probe failed"
    with tempfile.TemporaryDirectory(prefix="pe_omp_probe_") as td:
        src_p = Path(td) / "probe.c"
        bin_p = Path(td) / "probe"
        src_p.write_text(probe_src, encoding="utf-8")
        for flags in candidates:
            proc = subprocess.run(
                [cc, "-std=c99", *flags, str(src_p), "-o", str(bin_p)],
                capture_output=True,
                text=True,
                timeout=20,
            )
            if proc.returncode == 0:
                _OMP_CACHE[cc] = (list(flags), None)
                return list(flags), None
            last_err = (proc.stderr or proc.stdout).strip()[:200]
    _OMP_CACHE[cc] = ([], last_err)
    return [], last_err


def should_use_openmp(dof_count: int, *, min_dofs: int = 8192) -> bool:
    """Return True only when problem size amortizes OpenMP thread fork/barrier overhead."""
    return int(dof_count) >= int(min_dofs)


def strict_fp_flags(compiler: str | None = None) -> list[str]:
    """Return IEEE 754 flags disabling fast-math and FMA contraction on C99 compilers."""
    cc = compiler or shutil.which("cc") or "cc"
    flags = ["-fno-fast-math", "-ffp-contract=off"]
    # Probe -frounding-math so compilers without arm64 rounding-math support stay quiet/clean.
    with tempfile.TemporaryDirectory(prefix="pe_fp_probe_") as td:
        src = Path(td) / "p.c"
        obj = Path(td) / "p.o"
        src.write_text("double f(double a, double b){return a+b;}\n", encoding="utf-8")
        proc = subprocess.run(
            [cc, "-std=c99", "-c", "-frounding-math", *flags, str(src), "-o", str(obj)],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if proc.returncode == 0:
            flags = ["-frounding-math", *flags]
    return flags


def c_cache_dir() -> Path:
    """Return the content-addressed C99 binary cache directory."""
    env = os.environ.get("PHYSICS_ENGINE_C_CACHE", "").strip()
    root = Path(env) if env else Path(tempfile.gettempdir()) / "pe_c_cache"
    root.mkdir(parents=True, exist_ok=True)
    return root


def cached_compile_c99(
    source_code: str,
    *,
    compiler: str,
    flags: Iterable[str],
    stem: str = "pe_kernel",
) -> tuple[Path, bool, str]:
    """Compile C99 source into a content-addressed cached binary; returns `(path, cache_hit, stderr)`."""
    flag_list = list(flags)
    digest = hashlib.sha256(
        (compiler + "\0" + " ".join(flag_list) + "\0" + source_code).encode("utf-8")
    ).hexdigest()[:20]
    safe = safe_stem(stem)
    cache_dir = c_cache_dir()
    bin_path = cache_dir / f"{safe}_{digest}"
    if bin_path.is_file() and os.access(bin_path, os.X_OK):
        return bin_path, True, ""
    with tempfile.TemporaryDirectory(prefix="pe_cc_") as td:
        src_p = Path(td) / f"{safe}.c"
        tmp_bin = Path(td) / f"{safe}_{digest}"
        src_p.write_text(source_code, encoding="utf-8")
        proc = subprocess.run(
            [compiler, *flag_list, str(src_p), "-o", str(tmp_bin)],
            capture_output=True,
            text=True,
            timeout=60,
        )
        if proc.returncode != 0:
            return bin_path, False, (proc.stderr or proc.stdout).strip()
        shutil.copy2(tmp_bin, bin_path)
        os.chmod(bin_path, 0o755)
        return bin_path, False, (proc.stderr or "").strip()
