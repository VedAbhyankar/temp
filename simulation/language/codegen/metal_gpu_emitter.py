"""Live Apple Metal GPU compute runtime plus portable CUDA and WebGPU WGSL emitters.

Compiles Objective-C and Metal Shading Language (MSL) source strings at runtime into a
temporary directory via `clang -O3 -x objective-c -fobjc-arc -Wall -Wextra -framework Metal
-framework Foundation`. Zero `.c`, `.h`, `.m`, `.metal`, or `ctypes` artifacts are stored in
the repository, and the Python layer uses only the standard library (`A0.49`).

Live Apple Metal compute runners:
  - `detect_metal_gpu()`: live device probe (name, limits, unified memory, GPU family).
  - `run_metal_acoustic_fdtd_3d(...)`: 3D leapfrog acoustic FDTD with rigid Neumann walls.
  - `run_metal_csr_spmv_pcg(...)`: sparse CSR SpMV + Jacobi-preconditioned CG solver.
  - `run_metal_fluid_mac_3d(...)`: 3D staggered-MAC laminar cavity Chorin projection.
  - `run_metal_path_tracer(...)`: Monte Carlo Cornell-box path tracer with PNG output.

Portable cross-vendor kernel emitters from the same canonical kernel definitions:
  - `emit_cuda_kernel_3d(kind)`: NVIDIA CUDA (`.cu`) source text.
  - `emit_wgsl_kernel_3d(kind)`: WebGPU Shading Language (`.wgsl`) compute shader text.
"""

from __future__ import annotations

import array
import json
import math
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import time
from typing import Any
import zlib

from simulation.solvers.fluid_projection_3d import FluidProjection3D
from simulation.solvers.sparse_solvers import SparseCSR

MAX_GRID_CELLS = 64 * 64 * 64
SUPPORTED_EMITTER_KINDS = ("acoustic_fdtd_3d", "csr_spmv", "fluid_mac_3d")

_KERNEL_SPECS: dict[str, dict[str, Any]] = {
    "acoustic_fdtd_3d": {
        "entry": "acoustic_fdtd_step_3d",
        "workgroup": (8, 8, 4),
        "description": (
            "3D second-order leapfrog acoustic wave equation with rigid Neumann walls "
            "(zero-flux clamped neighbor indices)."
        ),
        "buffers": ("p_curr", "p_prev", "params"),
    },
    "csr_spmv": {
        "entry": "csr_spmv_f32",
        "workgroup": (256, 1, 1),
        "description": (
            "Compressed Sparse Row (CSR) matrix-vector product y = A x in float32 "
            "with one thread per row."
        ),
        "buffers": ("row_ptr", "col_idx", "values", "x", "y", "params"),
    },
    "fluid_mac_3d": {
        "entry": "rbgs_pressure_3d",
        "workgroup": (8, 8, 4),
        "description": (
            "3D staggered-MAC incompressible Navier-Stokes cavity solver: "
            "advection-diffusion RHS, divergence, Red-Black Gauss-Seidel SOR pressure "
            "Poisson sweep, and face-velocity projection."
        ),
        "buffers": ("uf", "vf", "wf", "p", "rhs", "params"),
    },
}

_CLANG_FLAGS = (
    "-O3",
    "-x",
    "objective-c",
    "-fobjc-arc",
    "-Wall",
    "-Wextra",
    "-framework",
    "Metal",
    "-framework",
    "Foundation",
)

_DETECT_CACHE: dict[str, Any] | None = None


def _count_clang_warnings(stderr: str) -> int:
    """Count compiler warning diagnostics emitted by clang."""
    return sum(1 for line in stderr.splitlines() if "warning:" in line)


def _compile_and_run_objc(
    objc_source: str,
    args: list[str] | None = None,
    *,
    input_files: dict[str, bytes] | None = None,
    output_files: list[str] | None = None,
    timeout: float = 120.0,
) -> tuple[subprocess.CompletedProcess[str], int, str, dict[str, bytes]]:
    """Write Objective-C source into a temporary directory, compile with clang, and run it."""
    if sys.platform != "darwin":
        raise RuntimeError("Apple Metal runtime requires macOS")
    clang_bin = shutil.which("clang")
    if not clang_bin:
        raise RuntimeError("clang compiler was not found on PATH")

    with tempfile.TemporaryDirectory(prefix="pe_metal_") as tmp:
        tmp_path = Path(tmp)
        src_path = tmp_path / "runner.m"
        bin_path = tmp_path / "runner"
        src_path.write_text(objc_source, encoding="utf-8")

        if input_files:
            for rel_name, payload in input_files.items():
                (tmp_path / rel_name).write_bytes(payload)

        compile_cmd = [clang_bin, *_CLANG_FLAGS, str(src_path), "-o", str(bin_path)]
        comp = subprocess.run(
            compile_cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        warnings = _count_clang_warnings(comp.stderr)
        if comp.returncode != 0:
            raise RuntimeError(
                f"clang failed (exit {comp.returncode}):\n{comp.stderr.strip()}"
            )

        run_cmd = [str(bin_path)]
        if args:
            run_cmd.extend(a.replace("{TMP}", str(tmp_path)) for a in args)
        run_proc = subprocess.run(
            run_cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        if run_proc.returncode != 0:
            raise RuntimeError(
                f"Metal runner failed (exit {run_proc.returncode}):\n"
                f"{run_proc.stderr.strip()}\n{run_proc.stdout.strip()}"
            )

        collected: dict[str, bytes] = {}
        if output_files:
            for rel_name in output_files:
                out_path = tmp_path / rel_name
                if not out_path.exists():
                    raise RuntimeError(f"Metal runner did not produce {rel_name}")
                collected[rel_name] = out_path.read_bytes()

        return run_proc, warnings, comp.stderr, collected


_OBJC_PROBE_SOURCE = r"""
#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include <stdio.h>

int main(void) {
    @autoreleasepool {
        id<MTLDevice> dev = MTLCreateSystemDefaultDevice();
        if (!dev) {
            printf("{\"available\":false,\"reason\":\"no Metal device\"}\n");
            return 0;
        }
        BOOL apple7 = NO;
        BOOL apple8 = NO;
        BOOL apple9 = NO;
        if (@available(macOS 10.15, *)) {
            apple7 = [dev supportsFamily:MTLGPUFamilyApple7];
        }
        if (@available(macOS 13.0, *)) {
            apple8 = [dev supportsFamily:MTLGPUFamilyApple8];
        }
        if (@available(macOS 14.0, *)) {
            apple9 = [dev supportsFamily:MTLGPUFamilyApple9];
        }
        NSString* name = dev.name ? dev.name : @"unknown";
        NSString* escaped = [name stringByReplacingOccurrencesOfString:@"\"" withString:@"\\\""];
        printf(
            "{\"available\":true,"
            "\"device_name\":\"%s\","
            "\"max_threads_per_threadgroup\":%llu,"
            "\"max_threadgroup_memory_length\":%llu,"
            "\"recommended_max_working_set_bytes\":%llu,"
            "\"unified_memory\":%s,"
            "\"is_low_power\":%s,"
            "\"is_headless\":%s,"
            "\"registry_id\":%llu,"
            "\"has_bfloat\":%s,"
            "\"apple_gpu_family\":%d}\n",
            escaped.UTF8String,
            (unsigned long long)dev.maxThreadsPerThreadgroup.width,
            (unsigned long long)dev.maxThreadgroupMemoryLength,
            (unsigned long long)dev.recommendedMaxWorkingSetSize,
            dev.hasUnifiedMemory ? "true" : "false",
            dev.isLowPower ? "true" : "false",
            dev.isHeadless ? "true" : "false",
            (unsigned long long)dev.registryID,
            apple9 ? "true" : "false",
            apple9 ? 9 : (apple8 ? 8 : (apple7 ? 7 : 0))
        );
    }
    return 0;
}
"""


def detect_metal_gpu(*, force_refresh: bool = False) -> dict[str, Any]:
    """Probe the system for a live Apple Metal GPU device via runtime Objective-C compilation."""
    global _DETECT_CACHE
    if _DETECT_CACHE is not None and not force_refresh:
        return dict(_DETECT_CACHE)

    if sys.platform != "darwin" or shutil.which("clang") is None:
        info: dict[str, Any] = {
            "available": False,
            "reason": "macOS or clang unavailable",
            "clang_warnings": 0,
        }
        _DETECT_CACHE = info
        return dict(info)

    try:
        proc, warnings, _, _ = _compile_and_run_objc(_OBJC_PROBE_SOURCE)
        parsed = json.loads(proc.stdout.strip().splitlines()[-1])
        parsed["clang_warnings"] = warnings
        _DETECT_CACHE = parsed
        return dict(parsed)
    except Exception as exc:
        info = {
            "available": False,
            "reason": str(exc),
            "clang_warnings": 0,
        }
        _DETECT_CACHE = info
        return dict(info)


def _encode_png_rgb(width: int, height: int, rgb: bytes) -> bytes:
    """Encode packed 8-bit RGB bytes (row-major, top-to-bottom) as a valid PNG image."""
    expected = width * height * 3
    if len(rgb) != expected:
        raise ValueError(f"Expected {expected} RGB bytes, got {len(rgb)}")

    def _chunk(tag: bytes, payload: bytes) -> bytes:
        crc = zlib.crc32(tag + payload) & 0xFFFFFFFF
        return struct.pack(">I", len(payload)) + tag + payload + struct.pack(">I", crc)

    stride = width * 3
    raw_rows = bytearray((stride + 1) * height)
    for y in range(height):
        dst = y * (stride + 1)
        src = y * stride
        raw_rows[dst] = 0
        raw_rows[dst + 1 : dst + 1 + stride] = rgb[src : src + stride]

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    idat = zlib.compress(bytes(raw_rows), level=6)
    return b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) + _chunk(b"IDAT", idat) + _chunk(b"IEND", b"")


# ---------------------------------------------------------------------------
# 1. Live Metal 3D Acoustic FDTD (rigid Neumann walls, leapfrog ping-pong)
# ---------------------------------------------------------------------------

_ACOUSTIC_MSL = r"""
#include <metal_stdlib>
using namespace metal;

struct AcousticParams {
    uint nx;
    uint ny;
    uint nz;
    float coeff;
};

kernel void acoustic_fdtd_step_3d(
    device const float* p_curr [[buffer(0)]],
    device float* p_prev_out [[buffer(1)]],
    constant AcousticParams& prm [[buffer(2)]],
    uint3 gid [[thread_position_in_grid]]) {
    uint nx = prm.nx;
    uint ny = prm.ny;
    uint nz = prm.nz;
    if (gid.x >= nx || gid.y >= ny || gid.z >= nz) {
        return;
    }
    uint i = gid.x;
    uint j = gid.y;
    uint k = gid.z;
    uint sxy = nx * ny;
    uint idx = k * sxy + j * nx + i;

    uint im = (i > 0) ? (i - 1) : 0;
    uint ip = (i + 1 < nx) ? (i + 1) : (nx - 1);
    uint jm = (j > 0) ? (j - 1) : 0;
    uint jp = (j + 1 < ny) ? (j + 1) : (ny - 1);
    uint km = (k > 0) ? (k - 1) : 0;
    uint kp = (k + 1 < nz) ? (k + 1) : (nz - 1);

    float pc = p_curr[idx];
    float lap = p_curr[k * sxy + j * nx + im]
              + p_curr[k * sxy + j * nx + ip]
              + p_curr[k * sxy + jm * nx + i]
              + p_curr[k * sxy + jp * nx + i]
              + p_curr[km * sxy + j * nx + i]
              + p_curr[kp * sxy + j * nx + i]
              - 6.0f * pc;
    p_prev_out[idx] = 2.0f * pc - p_prev_out[idx] + prm.coeff * lap;
}
"""

_ACOUSTIC_OBJC_TEMPLATE = r"""
#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

typedef struct {
    uint32_t nx;
    uint32_t ny;
    uint32_t nz;
    float coeff;
} AcousticParams;

static void write_file(const char* path, const void* ptr, size_t nbytes) {
    FILE* f = fopen(path, "wb");
    if (!f) { fprintf(stderr, "failed to open output %s\n", path); exit(2); }
    if (fwrite(ptr, 1, nbytes, f) != nbytes) {
        fprintf(stderr, "short write to %s\n", path);
        fclose(f);
        exit(2);
    }
    fclose(f);
}

static void read_file_exact(const char* path, void* ptr, size_t nbytes) {
    FILE* f = fopen(path, "rb");
    if (!f) { fprintf(stderr, "failed to open input %s\n", path); exit(2); }
    if (fread(ptr, 1, nbytes, f) != nbytes) {
        fprintf(stderr, "short read from %s\n", path);
        fclose(f);
        exit(2);
    }
    fclose(f);
}

int main(int argc, const char** argv) {
    @autoreleasepool {
        if (argc < 8) {
            fprintf(stderr, "usage: runner nx ny nz steps coeff in_p out_p\n");
            return 1;
        }
        uint32_t nx = (uint32_t)strtoul(argv[1], NULL, 10);
        uint32_t ny = (uint32_t)strtoul(argv[2], NULL, 10);
        uint32_t nz = (uint32_t)strtoul(argv[3], NULL, 10);
        uint32_t steps = (uint32_t)strtoul(argv[4], NULL, 10);
        float coeff = (float)strtod(argv[5], NULL);
        const char* in_path = argv[6];
        const char* out_path = argv[7];

        size_t n = (size_t)nx * (size_t)ny * (size_t)nz;
        size_t bytes = n * sizeof(float);

        id<MTLDevice> dev = MTLCreateSystemDefaultDevice();
        if (!dev) { fprintf(stderr, "no Metal device\n"); return 1; }
        id<MTLCommandQueue> queue = [dev newCommandQueue];
        if (!queue) { fprintf(stderr, "no command queue\n"); return 1; }

        NSError* err = nil;
        NSString* msl = @__MSL_LITERAL__;
        MTLCompileOptions* msl_opts = [[MTLCompileOptions alloc] init];
        msl_opts.fastMathEnabled = NO;
        id<MTLLibrary> lib = [dev newLibraryWithSource:msl options:msl_opts error:&err];
        if (!lib) {
            fprintf(stderr, "MSL compile error: %s\n", err.localizedDescription.UTF8String);
            return 1;
        }
        id<MTLFunction> fn = [lib newFunctionWithName:@"acoustic_fdtd_step_3d"];
        if (!fn) { fprintf(stderr, "missing kernel acoustic_fdtd_step_3d\n"); return 1; }
        id<MTLComputePipelineState> pso =
            [dev newComputePipelineStateWithFunction:fn error:&err];
        if (!pso) {
            fprintf(stderr, "PSO error: %s\n", err.localizedDescription.UTF8String);
            return 1;
        }

        id<MTLBuffer> buf_a = [dev newBufferWithLength:bytes options:MTLResourceStorageModeShared];
        id<MTLBuffer> buf_b = [dev newBufferWithLength:bytes options:MTLResourceStorageModeShared];
        if (!buf_a || !buf_b) { fprintf(stderr, "buffer alloc failed\n"); return 1; }

        read_file_exact(in_path, buf_a.contents, bytes);
        read_file_exact(in_path, buf_b.contents, bytes);

        AcousticParams prm = {nx, ny, nz, coeff};
        MTLSize tg = MTLSizeMake(8, 8, 4);
        MTLSize grid = MTLSizeMake(nx, ny, nz);

        id<MTLBuffer> p_curr = buf_a;
        id<MTLBuffer> p_prev = buf_b;

        /* Warmup pass when benchmarking larger grids */
        if (steps > 0) {
            id<MTLCommandBuffer> cb = [queue commandBuffer];
            id<MTLComputeCommandEncoder> enc = [cb computeCommandEncoder];
            [enc setComputePipelineState:pso];
            [enc setBytes:&prm length:sizeof(prm) atIndex:2];
            for (uint32_t s = 0; s < steps; ++s) {
                [enc setBuffer:p_curr offset:0 atIndex:0];
                [enc setBuffer:p_prev offset:0 atIndex:1];
                [enc dispatchThreads:grid threadsPerThreadgroup:tg];
                id<MTLBuffer> tmp = p_curr;
                p_curr = p_prev;
                p_prev = tmp;
            }
            [enc endEncoding];
            double t0 = CFAbsoluteTimeGetCurrent();
            [cb commit];
            [cb waitUntilCompleted];
            double wall_ms = (CFAbsoluteTimeGetCurrent() - t0) * 1000.0;
            if (cb.status != MTLCommandBufferStatusCompleted) {
                fprintf(stderr, "command buffer error: %s\n",
                        cb.error.localizedDescription.UTF8String);
                return 1;
            }
            double gpu_ms = (cb.GPUEndTime > cb.GPUStartTime)
                ? (cb.GPUEndTime - cb.GPUStartTime) * 1000.0
                : wall_ms;
            write_file(out_path, p_curr.contents, bytes);
            printf("{\"gpu_kernel_ms\":%.6f,\"wall_ms\":%.6f,\"device_name\":\"%s\"}\n",
                   gpu_ms, wall_ms,
                   (dev.name ? dev.name.UTF8String : "unknown"));
        } else {
            write_file(out_path, p_curr.contents, bytes);
            printf("{\"gpu_kernel_ms\":0.0,\"wall_ms\":0.0,\"device_name\":\"%s\"}\n",
                   (dev.name ? dev.name.UTF8String : "unknown"));
        }
    }
    return 0;
}
"""


def _objc_string_literal(text: str) -> str:
    """Encode arbitrary multiline text as a C/Objective-C string literal."""
    return json.dumps(text)


def _acoustic_gaussian_init(nx: int, ny: int, nz: int) -> list[float]:
    """Initialize a smooth 3D Gaussian pressure pulse centered in the unit box."""
    cx = 0.5 * (nx - 1)
    cy = 0.5 * (ny - 1)
    cz = 0.5 * (nz - 1)
    sigma_x = max(1.5, 0.12 * nx)
    sigma_y = max(1.5, 0.12 * ny)
    sigma_z = max(1.5, 0.12 * nz)
    inv_2sx2 = 0.5 / (sigma_x * sigma_x)
    inv_2sy2 = 0.5 / (sigma_y * sigma_y)
    inv_2sz2 = 0.5 / (sigma_z * sigma_z)
    out = [0.0] * (nx * ny * nz)
    sxy = nx * ny
    for k in range(nz):
        dz = k - cz
        ez = dz * dz * inv_2sz2
        base_k = k * sxy
        for j in range(ny):
            dy = j - cy
            eyz = ez + dy * dy * inv_2sy2
            row = base_k + j * nx
            for i in range(nx):
                dx = i - cx
                out[row + i] = math.exp(-(dx * dx * inv_2sx2 + eyz))
    return out


def _cpu_acoustic_fdtd_3d(
    p_init: list[float],
    nx: int,
    ny: int,
    nz: int,
    steps: int,
    coeff: float,
) -> tuple[list[float], float]:
    """Pure-Python float64 3D leapfrog acoustic FDTD reference with rigid Neumann walls."""
    sxy = nx * ny
    p_curr = list(p_init)
    p_prev = list(p_init)
    t0 = time.perf_counter()
    for _ in range(steps):
        for k in range(nz):
            km = k - 1 if k > 0 else 0
            kp = k + 1 if k + 1 < nz else nz - 1
            bk = k * sxy
            bkm = km * sxy
            bkp = kp * sxy
            for j in range(ny):
                jm = j - 1 if j > 0 else 0
                jp = j + 1 if j + 1 < ny else ny - 1
                rj = bk + j * nx
                rjm = bk + jm * nx
                rjp = bk + jp * nx
                rkm = bkm + j * nx
                rkp = bkp + j * nx
                for i in range(nx):
                    im = i - 1 if i > 0 else 0
                    ip = i + 1 if i + 1 < nx else nx - 1
                    idx = rj + i
                    pc = p_curr[idx]
                    lap = (
                        p_curr[rj + im]
                        + p_curr[rj + ip]
                        + p_curr[rjm + i]
                        + p_curr[rjp + i]
                        + p_curr[rkm + i]
                        + p_curr[rkp + i]
                        - 6.0 * pc
                    )
                    p_prev[idx] = 2.0 * pc - p_prev[idx] + coeff * lap
        p_curr, p_prev = p_prev, p_curr
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    return p_curr, elapsed_ms


def run_metal_acoustic_fdtd_3d(
    nx: int,
    ny: int,
    nz: int,
    steps: int,
    c: float = 343.0,
    dx: float = 0.05,
    dt: float | None = None,
    *,
    verify_cpu: bool = True,
) -> dict[str, Any]:
    """Run 3D leapfrog acoustic FDTD with rigid Neumann walls on Apple Metal GPU."""
    if nx < 2 or ny < 2 or nz < 2:
        raise ValueError(f"Grid dimensions must be >= 2 (got {nx}x{ny}x{nz})")
    if nx * ny * nz > MAX_GRID_CELLS:
        raise ValueError(f"Grid exceeds unified-memory cap of {MAX_GRID_CELLS} cells")
    if steps < 0:
        raise ValueError(f"steps must be nonnegative (got {steps})")
    if c <= 0.0 or dx <= 0.0:
        raise ValueError("Sound speed c and grid spacing dx must be positive")

    cfl_max = dx / (c * math.sqrt(3.0))
    if dt is None:
        dt = 0.45 * cfl_max
    if dt <= 0.0 or dt >= cfl_max:
        raise ValueError(f"dt={dt:.6g} violates 3D acoustic CFL limit {cfl_max:.6g}")

    coeff = (c * dt / dx) ** 2
    p_init = _acoustic_gaussian_init(nx, ny, nz)
    p_init_bytes = array.array("f", p_init).tobytes()

    objc = _ACOUSTIC_OBJC_TEMPLATE.replace("__MSL_LITERAL__", _objc_string_literal(_ACOUSTIC_MSL))
    proc, warnings, _, outs = _compile_and_run_objc(
        objc,
        args=[str(nx), str(ny), str(nz), str(steps), f"{coeff:.9g}", "{TMP}/p_in.bin", "{TMP}/p_out.bin"],
        input_files={"p_in.bin": p_init_bytes},
        output_files=["p_out.bin"],
    )
    meta = json.loads(proc.stdout.strip().splitlines()[-1])
    p_gpu_arr = array.array("f")
    p_gpu_arr.frombytes(outs["p_out.bin"])
    p_gpu = list(p_gpu_arr)
    all_finite = all(math.isfinite(v) for v in p_gpu)

    gpu_ms = float(meta["gpu_kernel_ms"])
    total_cell_steps = float(nx * ny * nz) * float(steps)
    mcell_steps_per_s = (
        (total_cell_steps / (gpu_ms * 1e-3)) / 1e6 if gpu_ms > 0.0 and steps > 0 else 0.0
    )

    max_abs_err: float | None = None
    max_rel_err: float | None = None
    cpu_ref_ms = 0.0
    cpu_ref_extrapolated = False
    speedup = 0.0

    if verify_cpu and steps > 0:
        if nx * ny * nz <= 24 * 24 * 24 and steps <= 120:
            p_cpu, cpu_ref_ms = _cpu_acoustic_fdtd_3d(p_init, nx, ny, nz, steps, coeff)
            ref_peak = max((abs(v) for v in p_cpu), default=1.0)
            ref_peak = max(ref_peak, 1e-12)
            max_abs_err = max(abs(a - b) for a, b in zip(p_gpu, p_cpu))
            max_rel_err = max_abs_err / ref_peak
        else:
            _, step1_ms = _cpu_acoustic_fdtd_3d(p_init, nx, ny, nz, 1, coeff)
            cpu_ref_ms = step1_ms * float(steps)
            cpu_ref_extrapolated = True
        if gpu_ms > 0.0:
            speedup = cpu_ref_ms / gpu_ms

    return {
        "nx": nx,
        "ny": ny,
        "nz": nz,
        "steps": steps,
        "c": c,
        "dx": dx,
        "dt": dt,
        "coeff": coeff,
        "p": p_gpu,
        "all_finite": all_finite,
        "gpu_kernel_ms": gpu_ms,
        "wall_ms": float(meta["wall_ms"]),
        "cpu_ref_ms": cpu_ref_ms,
        "cpu_ref_extrapolated": cpu_ref_extrapolated,
        "speedup": speedup,
        "mcell_steps_per_s": mcell_steps_per_s,
        "max_abs_err": max_abs_err,
        "max_rel_err": max_rel_err,
        "clang_warnings": warnings,
        "device_name": meta["device_name"],
    }


# ---------------------------------------------------------------------------
# 2. Live Metal Sparse CSR SpMV + Jacobi-PCG Solver
# ---------------------------------------------------------------------------

_CSR_PCG_MSL = r"""
#include <metal_stdlib>
using namespace metal;

kernel void csr_spmv_f32(
    device const uint* row_ptr [[buffer(0)]],
    device const uint* col_idx [[buffer(1)]],
    device const float* values [[buffer(2)]],
    device const float* x [[buffer(3)]],
    device float* y [[buffer(4)]],
    constant uint& n [[buffer(5)]],
    uint gid [[thread_position_in_grid]]) {
    if (gid >= n) {
        return;
    }
    uint start = row_ptr[gid];
    uint end = row_ptr[gid + 1];
    float acc = 0.0f;
    for (uint k = start; k < end; ++k) {
        acc = fma(values[k], x[col_idx[k]], acc);
    }
    y[gid] = acc;
}

kernel void jacobi_apply_f32(
    device const float* inv_diag [[buffer(0)]],
    device const float* r [[buffer(1)]],
    device float* z [[buffer(2)]],
    constant uint& n [[buffer(3)]],
    uint gid [[thread_position_in_grid]]) {
    if (gid >= n) {
        return;
    }
    z[gid] = inv_diag[gid] * r[gid];
}

kernel void update_xr_f32(
    device float* x [[buffer(0)]],
    device float* r [[buffer(1)]],
    device const float* p [[buffer(2)]],
    device const float* ap [[buffer(3)]],
    constant float& alpha [[buffer(4)]],
    constant uint& n [[buffer(5)]],
    uint gid [[thread_position_in_grid]]) {
    if (gid >= n) {
        return;
    }
    x[gid] = fma(alpha, p[gid], x[gid]);
    r[gid] = fma(-alpha, ap[gid], r[gid]);
}

kernel void update_p_f32(
    device float* p [[buffer(0)]],
    device const float* z [[buffer(1)]],
    constant float& beta [[buffer(2)]],
    constant uint& n [[buffer(3)]],
    uint gid [[thread_position_in_grid]]) {
    if (gid >= n) {
        return;
    }
    p[gid] = fma(beta, p[gid], z[gid]);
}

kernel void dot_reduce_f32(
    device const float* a [[buffer(0)]],
    device const float* b [[buffer(1)]],
    device float* partials [[buffer(2)]],
    constant uint& n [[buffer(3)]],
    uint gid [[thread_position_in_grid]],
    uint tid [[thread_position_in_threadgroup]],
    uint tgid [[threadgroup_position_in_grid]]) {
    threadgroup float scratch[256];
    float prod = 0.0f;
    if (gid < n) {
        prod = a[gid] * b[gid];
    }
    scratch[tid] = prod;
    threadgroup_barrier(mem_flags::mem_threadgroup);
    for (uint s = 128; s > 0; s >>= 1) {
        if (tid < s) {
            scratch[tid] += scratch[tid + s];
        }
        threadgroup_barrier(mem_flags::mem_threadgroup);
    }
    if (tid == 0) {
        partials[tgid] = scratch[0];
    }
}
"""

_CSR_PCG_OBJC_TEMPLATE = r"""
#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

static void read_file_exact(const char* path, void* ptr, size_t nbytes) {
    FILE* f = fopen(path, "rb");
    if (!f) { fprintf(stderr, "open fail %s\n", path); exit(2); }
    if (nbytes > 0 && fread(ptr, 1, nbytes, f) != nbytes) {
        fprintf(stderr, "short read %s\n", path);
        fclose(f);
        exit(2);
    }
    fclose(f);
}

static void write_file(const char* path, const void* ptr, size_t nbytes) {
    FILE* f = fopen(path, "wb");
    if (!f) { fprintf(stderr, "open fail %s\n", path); exit(2); }
    if (nbytes > 0 && fwrite(ptr, 1, nbytes, f) != nbytes) {
        fprintf(stderr, "short write %s\n", path);
        fclose(f);
        exit(2);
    }
    fclose(f);
}

static double gpu_dot(
    id<MTLCommandQueue> queue,
    id<MTLComputePipelineState> pso_dot,
    id<MTLBuffer> a,
    id<MTLBuffer> b,
    id<MTLBuffer> partials,
    uint32_t n,
    uint32_t groups) {
    id<MTLCommandBuffer> cb = [queue commandBuffer];
    id<MTLComputeCommandEncoder> enc = [cb computeCommandEncoder];
    [enc setComputePipelineState:pso_dot];
    [enc setBuffer:a offset:0 atIndex:0];
    [enc setBuffer:b offset:0 atIndex:1];
    [enc setBuffer:partials offset:0 atIndex:2];
    [enc setBytes:&n length:sizeof(n) atIndex:3];
    [enc dispatchThreadgroups:MTLSizeMake(groups, 1, 1)
        threadsPerThreadgroup:MTLSizeMake(256, 1, 1)];
    [enc endEncoding];
    [cb commit];
    [cb waitUntilCompleted];
    const float* ps = (const float*)partials.contents;
    double acc = 0.0;
    for (uint32_t g = 0; g < groups; ++g) {
        acc += (double)ps[g];
    }
    return acc;
}

int main(int argc, const char** argv) {
    @autoreleasepool {
        if (argc < 11) {
            fprintf(stderr, "usage: runner n nnz tol max_iters rowptr colidx vals rhs invdiag outx\n");
            return 1;
        }
        uint32_t n = (uint32_t)strtoul(argv[1], NULL, 10);
        uint32_t nnz = (uint32_t)strtoul(argv[2], NULL, 10);
        double tol = strtod(argv[3], NULL);
        uint32_t max_iters = (uint32_t)strtoul(argv[4], NULL, 10);
        const char* rp_path = argv[5];
        const char* ci_path = argv[6];
        const char* vl_path = argv[7];
        const char* rhs_path = argv[8];
        const char* id_path = argv[9];
        const char* out_path = argv[10];

        id<MTLDevice> dev = MTLCreateSystemDefaultDevice();
        if (!dev) { fprintf(stderr, "no Metal device\n"); return 1; }
        id<MTLCommandQueue> queue = [dev newCommandQueue];
        NSError* err = nil;
        NSString* msl = @__MSL_LITERAL__;
        MTLCompileOptions* msl_opts = [[MTLCompileOptions alloc] init];
        msl_opts.fastMathEnabled = NO;
        id<MTLLibrary> lib = [dev newLibraryWithSource:msl options:msl_opts error:&err];
        if (!lib) {
            fprintf(stderr, "MSL error: %s\n", err.localizedDescription.UTF8String);
            return 1;
        }
        id<MTLComputePipelineState> pso_spmv =
            [dev newComputePipelineStateWithFunction:[lib newFunctionWithName:@"csr_spmv_f32"] error:&err];
        id<MTLComputePipelineState> pso_jac =
            [dev newComputePipelineStateWithFunction:[lib newFunctionWithName:@"jacobi_apply_f32"] error:&err];
        id<MTLComputePipelineState> pso_xr =
            [dev newComputePipelineStateWithFunction:[lib newFunctionWithName:@"update_xr_f32"] error:&err];
        id<MTLComputePipelineState> pso_p =
            [dev newComputePipelineStateWithFunction:[lib newFunctionWithName:@"update_p_f32"] error:&err];
        id<MTLComputePipelineState> pso_dot =
            [dev newComputePipelineStateWithFunction:[lib newFunctionWithName:@"dot_reduce_f32"] error:&err];
        if (!pso_spmv || !pso_jac || !pso_xr || !pso_p || !pso_dot) {
            fprintf(stderr, "PSO creation failed\n");
            return 1;
        }

        uint32_t groups = (n + 255u) / 256u;
        size_t vec_bytes = (size_t)n * sizeof(float);
        id<MTLBuffer> row_ptr = [dev newBufferWithLength:(size_t)(n + 1) * sizeof(uint32_t) options:MTLResourceStorageModeShared];
        id<MTLBuffer> col_idx = [dev newBufferWithLength:(size_t)(nnz > 0 ? nnz : 1) * sizeof(uint32_t) options:MTLResourceStorageModeShared];
        id<MTLBuffer> vals = [dev newBufferWithLength:(size_t)(nnz > 0 ? nnz : 1) * sizeof(float) options:MTLResourceStorageModeShared];
        id<MTLBuffer> rhs = [dev newBufferWithLength:vec_bytes options:MTLResourceStorageModeShared];
        id<MTLBuffer> inv_diag = [dev newBufferWithLength:vec_bytes options:MTLResourceStorageModeShared];
        id<MTLBuffer> x = [dev newBufferWithLength:vec_bytes options:MTLResourceStorageModeShared];
        id<MTLBuffer> r = [dev newBufferWithLength:vec_bytes options:MTLResourceStorageModeShared];
        id<MTLBuffer> z = [dev newBufferWithLength:vec_bytes options:MTLResourceStorageModeShared];
        id<MTLBuffer> p = [dev newBufferWithLength:vec_bytes options:MTLResourceStorageModeShared];
        id<MTLBuffer> ap = [dev newBufferWithLength:vec_bytes options:MTLResourceStorageModeShared];
        id<MTLBuffer> partials = [dev newBufferWithLength:(size_t)groups * sizeof(float) options:MTLResourceStorageModeShared];

        read_file_exact(rp_path, row_ptr.contents, (size_t)(n + 1) * sizeof(uint32_t));
        read_file_exact(ci_path, col_idx.contents, (size_t)nnz * sizeof(uint32_t));
        read_file_exact(vl_path, vals.contents, (size_t)nnz * sizeof(float));
        read_file_exact(rhs_path, rhs.contents, vec_bytes);
        read_file_exact(id_path, inv_diag.contents, vec_bytes);

        memset(x.contents, 0, vec_bytes);
        memcpy(r.contents, rhs.contents, vec_bytes);

        double t0 = CFAbsoluteTimeGetCurrent();
        double rr = gpu_dot(queue, pso_dot, r, r, partials, n, groups);
        double bnorm = sqrt(rr);
        if (bnorm < 1e-30) {
            bnorm = 1.0;
        }
        double rel_res = sqrt(rr) / bnorm;
        uint32_t iters = 0;

        if (rel_res > tol) {
            id<MTLCommandBuffer> cb0 = [queue commandBuffer];
            id<MTLComputeCommandEncoder> e0 = [cb0 computeCommandEncoder];
            [e0 setComputePipelineState:pso_jac];
            [e0 setBuffer:inv_diag offset:0 atIndex:0];
            [e0 setBuffer:r offset:0 atIndex:1];
            [e0 setBuffer:z offset:0 atIndex:2];
            [e0 setBytes:&n length:sizeof(n) atIndex:3];
            [e0 dispatchThreads:MTLSizeMake(n, 1, 1) threadsPerThreadgroup:MTLSizeMake(256, 1, 1)];
            [e0 endEncoding];
            [cb0 commit];
            [cb0 waitUntilCompleted];
            memcpy(p.contents, z.contents, vec_bytes);

            double rz_old = gpu_dot(queue, pso_dot, r, z, partials, n, groups);

            for (uint32_t it = 1; it <= max_iters; ++it) {
                iters = it;
                {
                    id<MTLCommandBuffer> cb = [queue commandBuffer];
                    id<MTLComputeCommandEncoder> enc = [cb computeCommandEncoder];
                    [enc setComputePipelineState:pso_spmv];
                    [enc setBuffer:row_ptr offset:0 atIndex:0];
                    [enc setBuffer:col_idx offset:0 atIndex:1];
                    [enc setBuffer:vals offset:0 atIndex:2];
                    [enc setBuffer:p offset:0 atIndex:3];
                    [enc setBuffer:ap offset:0 atIndex:4];
                    [enc setBytes:&n length:sizeof(n) atIndex:5];
                    [enc dispatchThreads:MTLSizeMake(n, 1, 1)
                        threadsPerThreadgroup:MTLSizeMake(256, 1, 1)];

                    [enc setComputePipelineState:pso_dot];
                    [enc setBuffer:p offset:0 atIndex:0];
                    [enc setBuffer:ap offset:0 atIndex:1];
                    [enc setBuffer:partials offset:0 atIndex:2];
                    [enc setBytes:&n length:sizeof(n) atIndex:3];
                    [enc dispatchThreadgroups:MTLSizeMake(groups, 1, 1)
                        threadsPerThreadgroup:MTLSizeMake(256, 1, 1)];
                    [enc endEncoding];
                    [cb commit];
                    [cb waitUntilCompleted];
                }
                const float* ps = (const float*)partials.contents;
                double pAp = 0.0;
                for (uint32_t g = 0; g < groups; ++g) {
                    pAp += (double)ps[g];
                }
                if (fabs(pAp) < 1e-30) {
                    break;
                }
                float alpha = (float)(rz_old / pAp);

                {
                    id<MTLCommandBuffer> cb = [queue commandBuffer];
                    id<MTLComputeCommandEncoder> enc = [cb computeCommandEncoder];
                    [enc setComputePipelineState:pso_xr];
                    [enc setBuffer:x offset:0 atIndex:0];
                    [enc setBuffer:r offset:0 atIndex:1];
                    [enc setBuffer:p offset:0 atIndex:2];
                    [enc setBuffer:ap offset:0 atIndex:3];
                    [enc setBytes:&alpha length:sizeof(alpha) atIndex:4];
                    [enc setBytes:&n length:sizeof(n) atIndex:5];
                    [enc dispatchThreads:MTLSizeMake(n, 1, 1)
                        threadsPerThreadgroup:MTLSizeMake(256, 1, 1)];

                    [enc setComputePipelineState:pso_dot];
                    [enc setBuffer:r offset:0 atIndex:0];
                    [enc setBuffer:r offset:0 atIndex:1];
                    [enc setBuffer:partials offset:0 atIndex:2];
                    [enc setBytes:&n length:sizeof(n) atIndex:3];
                    [enc dispatchThreadgroups:MTLSizeMake(groups, 1, 1)
                        threadsPerThreadgroup:MTLSizeMake(256, 1, 1)];
                    [enc endEncoding];
                    [cb commit];
                    [cb waitUntilCompleted];
                }
                double rr_new = 0.0;
                ps = (const float*)partials.contents;
                for (uint32_t g = 0; g < groups; ++g) {
                    rr_new += (double)ps[g];
                }
                rel_res = sqrt(rr_new) / bnorm;
                if (rel_res <= tol) {
                    break;
                }

                {
                    id<MTLCommandBuffer> cb = [queue commandBuffer];
                    id<MTLComputeCommandEncoder> enc = [cb computeCommandEncoder];
                    [enc setComputePipelineState:pso_jac];
                    [enc setBuffer:inv_diag offset:0 atIndex:0];
                    [enc setBuffer:r offset:0 atIndex:1];
                    [enc setBuffer:z offset:0 atIndex:2];
                    [enc setBytes:&n length:sizeof(n) atIndex:3];
                    [enc dispatchThreads:MTLSizeMake(n, 1, 1)
                        threadsPerThreadgroup:MTLSizeMake(256, 1, 1)];

                    [enc setComputePipelineState:pso_dot];
                    [enc setBuffer:r offset:0 atIndex:0];
                    [enc setBuffer:z offset:0 atIndex:1];
                    [enc setBuffer:partials offset:0 atIndex:2];
                    [enc setBytes:&n length:sizeof(n) atIndex:3];
                    [enc dispatchThreadgroups:MTLSizeMake(groups, 1, 1)
                        threadsPerThreadgroup:MTLSizeMake(256, 1, 1)];
                    [enc endEncoding];
                    [cb commit];
                    [cb waitUntilCompleted];
                }
                double rz_new = 0.0;
                ps = (const float*)partials.contents;
                for (uint32_t g = 0; g < groups; ++g) {
                    rz_new += (double)ps[g];
                }
                if (fabs(rz_old) < 1e-30) {
                    break;
                }
                float beta = (float)(rz_new / rz_old);
                rz_old = rz_new;

                {
                    id<MTLCommandBuffer> cb = [queue commandBuffer];
                    id<MTLComputeCommandEncoder> enc = [cb computeCommandEncoder];
                    [enc setComputePipelineState:pso_p];
                    [enc setBuffer:p offset:0 atIndex:0];
                    [enc setBuffer:z offset:0 atIndex:1];
                    [enc setBytes:&beta length:sizeof(beta) atIndex:2];
                    [enc setBytes:&n length:sizeof(n) atIndex:3];
                    [enc dispatchThreads:MTLSizeMake(n, 1, 1)
                        threadsPerThreadgroup:MTLSizeMake(256, 1, 1)];
                    [enc endEncoding];
                    [cb commit];
                    [cb waitUntilCompleted];
                }
            }
        }
        double gpu_ms = (CFAbsoluteTimeGetCurrent() - t0) * 1000.0;
        write_file(out_path, x.contents, vec_bytes);
        printf("{\"iterations\":%u,\"gpu_rel_res\":%.9g,\"gpu_ms\":%.6f,\"device_name\":\"%s\"}\n",
               iters, rel_res, gpu_ms, (dev.name ? dev.name.UTF8String : "unknown"));
    }
    return 0;
}
"""


def _cpu_jacobi_pcg(
    csr: SparseCSR,
    rhs: list[float],
    tol: float,
    max_iters: int,
) -> tuple[list[float], int, float, float]:
    """Pure-Python float64 Jacobi-preconditioned CG reference solver."""
    n = csr.nrows
    diag = csr.diagonal()
    inv_diag = [(1.0 / d if abs(d) > 1e-30 else 1.0) for d in diag]
    x = [0.0] * n
    r = list(rhs)
    t0 = time.perf_counter()
    bnorm = math.sqrt(math.fsum(v * v for v in r))
    if bnorm < 1e-30:
        return x, 0, 0.0, (time.perf_counter() - t0) * 1000.0
    z = [inv_diag[i] * r[i] for i in range(n)]
    p = list(z)
    rz_old = math.fsum(ri * zi for ri, zi in zip(r, z))
    iters = 0
    rel_res = 1.0
    for it in range(1, max_iters + 1):
        iters = it
        ap = csr.matvec(p)
        p_ap = math.fsum(pi * api for pi, api in zip(p, ap))
        if abs(p_ap) < 1e-30:
            break
        alpha = rz_old / p_ap
        for i in range(n):
            x[i] += alpha * p[i]
            r[i] -= alpha * ap[i]
        rel_res = math.sqrt(math.fsum(ri * ri for ri in r)) / bnorm
        if rel_res <= tol:
            break
        for i in range(n):
            z[i] = inv_diag[i] * r[i]
        rz_new = math.fsum(ri * zi for ri, zi in zip(r, z))
        beta = rz_new / rz_old
        rz_old = rz_new
        for i in range(n):
            p[i] = z[i] + beta * p[i]
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    return x, iters, rel_res, elapsed_ms


def run_metal_csr_spmv_pcg(
    csr: SparseCSR,
    rhs: list[float],
    tol: float = 1e-6,
    max_iters: int = 500,
) -> dict[str, Any]:
    """Solve `csr @ x = rhs` using live Apple Metal CSR SpMV and Jacobi-PCG kernels."""
    if csr.nrows != csr.ncols:
        raise ValueError(f"CSR matrix must be square (got {csr.shape})")
    n = csr.nrows
    if n == 0 or len(rhs) != n:
        raise ValueError(f"rhs length ({len(rhs)}) must match square matrix size ({n})")
    if n > MAX_GRID_CELLS:
        raise ValueError(f"System size {n} exceeds unified-memory cap {MAX_GRID_CELLS}")

    diag = csr.diagonal()
    inv_diag = [(1.0 / d if abs(d) > 1e-30 else 1.0) for d in diag]

    inputs = {
        "row_ptr.bin": array.array("I", csr.indptr).tobytes(),
        "col_idx.bin": array.array("I", csr.indices).tobytes(),
        "values.bin": array.array("f", csr.data).tobytes(),
        "rhs.bin": array.array("f", rhs).tobytes(),
        "inv_diag.bin": array.array("f", inv_diag).tobytes(),
    }

    objc = _CSR_PCG_OBJC_TEMPLATE.replace("__MSL_LITERAL__", _objc_string_literal(_CSR_PCG_MSL))
    proc, warnings, _, outs = _compile_and_run_objc(
        objc,
        args=[
            str(n),
            str(csr.nnz),
            f"{tol:.12g}",
            str(max_iters),
            "{TMP}/row_ptr.bin",
            "{TMP}/col_idx.bin",
            "{TMP}/values.bin",
            "{TMP}/rhs.bin",
            "{TMP}/inv_diag.bin",
            "{TMP}/x_out.bin",
        ],
        input_files=inputs,
        output_files=["x_out.bin"],
    )
    meta = json.loads(proc.stdout.strip().splitlines()[-1])
    x_arr = array.array("f")
    x_arr.frombytes(outs["x_out.bin"])
    x_gpu = list(x_arr)

    true_rel_res = csr.relative_residual(x_gpu, rhs)
    x_cpu, cpu_iters, cpu_rel_res, cpu_ref_ms = _cpu_jacobi_pcg(csr, rhs, min(tol, 1e-10), max_iters * 2)
    max_diff = max(abs(a - b) for a, b in zip(x_gpu, x_cpu))
    cpu_peak = max((abs(v) for v in x_cpu), default=1.0)
    max_rel_diff = max_diff / max(cpu_peak, 1e-12)
    gpu_ms = float(meta["gpu_ms"])

    return {
        "x": x_gpu,
        "iterations": int(meta["iterations"]),
        "gpu_rel_res": float(meta["gpu_rel_res"]),
        "rel_res": true_rel_res,
        "python_iterations": cpu_iters,
        "python_rel_res": cpu_rel_res,
        "max_diff": max_diff,
        "max_rel_diff": max_rel_diff,
        "converged": true_rel_res < max(tol * 10.0, 1e-5),
        "all_finite": all(math.isfinite(v) for v in x_gpu),
        "gpu_ms": gpu_ms,
        "cpu_ref_ms": cpu_ref_ms,
        "speedup": (cpu_ref_ms / gpu_ms) if gpu_ms > 0.0 else 0.0,
        "clang_warnings": warnings,
        "device_name": meta["device_name"],
    }


# ---------------------------------------------------------------------------
# 3. Live Metal 3D Staggered-MAC Laminar Cavity Fluid Projection Solver
# ---------------------------------------------------------------------------

_FLUID_MAC_MSL = r"""
#include <metal_stdlib>
using namespace metal;

struct FluidParams {
    uint nx;
    uint ny;
    uint nz;
    float inv_dx;
    float inv_dy;
    float inv_dz;
    float nu;
    float rho;
    float dt;
    float u_lid;
    float omega;
};

static inline float u_at_ext(
    device const float* uf, int i, int j, int k, constant FluidParams& p) {
    int nx = (int)p.nx;
    int ny = (int)p.ny;
    int nz = (int)p.nz;
    int us = nx + 1;
    int ii = clamp(i, 0, nx);
    int kk = clamp(k, 0, nz - 1);
    if (j < 0) {
        return -uf[kk * ny * us + ii];
    }
    if (j >= ny) {
        return 2.0f * p.u_lid - uf[(kk * ny + (ny - 1)) * us + ii];
    }
    if (k < 0) {
        return -uf[j * us + ii];
    }
    if (k >= nz) {
        return -uf[((nz - 1) * ny + j) * us + ii];
    }
    return uf[(k * ny + j) * us + ii];
}

static inline float v_at_ext(
    device const float* vf, int i, int j, int k, constant FluidParams& p) {
    int nx = (int)p.nx;
    int ny = (int)p.ny;
    int nz = (int)p.nz;
    int vs = ny + 1;
    int jj = clamp(j, 0, ny);
    int kk = clamp(k, 0, nz - 1);
    if (i < 0) {
        return -vf[(kk * vs + jj) * nx];
    }
    if (i >= nx) {
        return -vf[(kk * vs + jj) * nx + (nx - 1)];
    }
    if (k < 0) {
        return -vf[jj * nx + i];
    }
    if (k >= nz) {
        return -vf[((nz - 1) * vs + jj) * nx + i];
    }
    return vf[(k * vs + jj) * nx + i];
}

static inline float w_at_ext(
    device const float* wf, int i, int j, int k, constant FluidParams& p) {
    int nx = (int)p.nx;
    int ny = (int)p.ny;
    int nz = (int)p.nz;
    int kk = clamp(k, 0, nz);
    int jj = clamp(j, 0, ny - 1);
    if (i < 0) {
        return -wf[(kk * ny + jj) * nx];
    }
    if (i >= nx) {
        return -wf[(kk * ny + jj) * nx + (nx - 1)];
    }
    if (j < 0) {
        return -wf[kk * ny * nx + i];
    }
    if (j >= ny) {
        return -wf[(kk * ny + (ny - 1)) * nx + i];
    }
    return wf[(k * ny + j) * nx + i];
}

kernel void mac_rhs_u(
    device const float* uf [[buffer(0)]],
    device const float* vf [[buffer(1)]],
    device const float* wf [[buffer(2)]],
    device float* ru [[buffer(3)]],
    constant FluidParams& prm [[buffer(4)]],
    uint3 gid [[thread_position_in_grid]]) {
    uint nx = prm.nx, ny = prm.ny, nz = prm.nz;
    uint us = nx + 1;
    if (gid.x >= us || gid.y >= ny || gid.z >= nz) {
        return;
    }
    int i = (int)gid.x, j = (int)gid.y, k = (int)gid.z;
    uint uidx = (gid.z * ny + gid.y) * us + gid.x;
    if (gid.x == 0 || gid.x == nx) {
        ru[uidx] = 0.0f;
        return;
    }
    float uc = uf[uidx];
    float ul = u_at_ext(uf, i - 1, j, k, prm);
    float ur = u_at_ext(uf, i + 1, j, k, prm);
    float ud = u_at_ext(uf, i, j - 1, k, prm);
    float uu = u_at_ext(uf, i, j + 1, k, prm);
    float ub = u_at_ext(uf, i, j, k - 1, prm);
    float uf_p = u_at_ext(uf, i, j, k + 1, prm);

    float vc = 0.25f * (
        v_at_ext(vf, i - 1, j, k, prm) + v_at_ext(vf, i, j, k, prm) +
        v_at_ext(vf, i - 1, j + 1, k, prm) + v_at_ext(vf, i, j + 1, k, prm));
    float wc = 0.25f * (
        w_at_ext(wf, i - 1, j, k, prm) + w_at_ext(wf, i, j, k, prm) +
        w_at_ext(wf, i - 1, j, k + 1, prm) + w_at_ext(wf, i, j, k + 1, prm));

    float adv = -(uc * (ur - ul) * (0.5f * prm.inv_dx)
                + vc * (uu - ud) * (0.5f * prm.inv_dy)
                + wc * (uf_p - ub) * (0.5f * prm.inv_dz));
    float inv_dx2 = prm.inv_dx * prm.inv_dx;
    float inv_dy2 = prm.inv_dy * prm.inv_dy;
    float inv_dz2 = prm.inv_dz * prm.inv_dz;
    float diff = prm.nu * (
        (ur - 2.0f * uc + ul) * inv_dx2 +
        (uu - 2.0f * uc + ud) * inv_dy2 +
        (uf_p - 2.0f * uc + ub) * inv_dz2);
    ru[uidx] = adv + diff;
}

kernel void mac_rhs_v(
    device const float* uf [[buffer(0)]],
    device const float* vf [[buffer(1)]],
    device const float* wf [[buffer(2)]],
    device float* rv [[buffer(3)]],
    constant FluidParams& prm [[buffer(4)]],
    uint3 gid [[thread_position_in_grid]]) {
    uint nx = prm.nx, ny = prm.ny, nz = prm.nz;
    uint vs = ny + 1;
    if (gid.x >= nx || gid.y >= vs || gid.z >= nz) {
        return;
    }
    int i = (int)gid.x, j = (int)gid.y, k = (int)gid.z;
    uint vidx = (gid.z * vs + gid.y) * nx + gid.x;
    if (gid.y == 0 || gid.y == ny) {
        rv[vidx] = 0.0f;
        return;
    }
    float vc = vf[vidx];
    float vl = v_at_ext(vf, i - 1, j, k, prm);
    float vr = v_at_ext(vf, i + 1, j, k, prm);
    float vd = v_at_ext(vf, i, j - 1, k, prm);
    float vu = v_at_ext(vf, i, j + 1, k, prm);
    float vb = v_at_ext(vf, i, j, k - 1, prm);
    float vf_p = v_at_ext(vf, i, j, k + 1, prm);

    float uc = 0.25f * (
        u_at_ext(uf, i, j - 1, k, prm) + u_at_ext(uf, i + 1, j - 1, k, prm) +
        u_at_ext(uf, i, j, k, prm) + u_at_ext(uf, i + 1, j, k, prm));
    float wc = 0.25f * (
        w_at_ext(wf, i, j - 1, k, prm) + w_at_ext(wf, i, j, k, prm) +
        w_at_ext(wf, i, j - 1, k + 1, prm) + w_at_ext(wf, i, j, k + 1, prm));

    float adv = -(uc * (vr - vl) * (0.5f * prm.inv_dx)
                + vc * (vu - vd) * (0.5f * prm.inv_dy)
                + wc * (vf_p - vb) * (0.5f * prm.inv_dz));
    float inv_dx2 = prm.inv_dx * prm.inv_dx;
    float inv_dy2 = prm.inv_dy * prm.inv_dy;
    float inv_dz2 = prm.inv_dz * prm.inv_dz;
    float diff = prm.nu * (
        (vr - 2.0f * vc + vl) * inv_dx2 +
        (vu - 2.0f * vc + vd) * inv_dy2 +
        (vf_p - 2.0f * vc + vb) * inv_dz2);
    rv[vidx] = adv + diff;
}

kernel void mac_rhs_w(
    device const float* uf [[buffer(0)]],
    device const float* vf [[buffer(1)]],
    device const float* wf [[buffer(2)]],
    device float* rw [[buffer(3)]],
    constant FluidParams& prm [[buffer(4)]],
    uint3 gid [[thread_position_in_grid]]) {
    uint nx = prm.nx, ny = prm.ny, nz = prm.nz;
    if (gid.x >= nx || gid.y >= ny || gid.z >= nz + 1) {
        return;
    }
    int i = (int)gid.x, j = (int)gid.y, k = (int)gid.z;
    uint widx = (gid.z * ny + gid.y) * nx + gid.x;
    if (gid.z == 0 || gid.z == nz) {
        rw[widx] = 0.0f;
        return;
    }
    float wc = wf[widx];
    float wl = w_at_ext(wf, i - 1, j, k, prm);
    float wr = w_at_ext(wf, i + 1, j, k, prm);
    float wd = w_at_ext(wf, i, j - 1, k, prm);
    float wu = w_at_ext(wf, i, j + 1, k, prm);
    float wb = w_at_ext(wf, i, j, k - 1, prm);
    float wf_p = w_at_ext(wf, i, j, k + 1, prm);

    float uc = 0.25f * (
        u_at_ext(uf, i, j, k - 1, prm) + u_at_ext(uf, i + 1, j, k - 1, prm) +
        u_at_ext(uf, i, j, k, prm) + u_at_ext(uf, i + 1, j, k, prm));
    float vc = 0.25f * (
        v_at_ext(vf, i, j, k - 1, prm) + v_at_ext(vf, i, j + 1, k - 1, prm) +
        v_at_ext(vf, i, j, k, prm) + v_at_ext(vf, i, j + 1, k, prm));

    float adv = -(uc * (wr - wl) * (0.5f * prm.inv_dx)
                + vc * (wu - wd) * (0.5f * prm.inv_dy)
                + wc * (wf_p - wb) * (0.5f * prm.inv_dz));
    float inv_dx2 = prm.inv_dx * prm.inv_dx;
    float inv_dy2 = prm.inv_dy * prm.inv_dy;
    float inv_dz2 = prm.inv_dz * prm.inv_dz;
    float diff = prm.nu * (
        (wr - 2.0f * wc + wl) * inv_dx2 +
        (wu - 2.0f * wc + wd) * inv_dy2 +
        (wf_p - 2.0f * wc + wb) * inv_dz2);
    rw[widx] = adv + diff;
}

kernel void mac_euler_advance(
    device const float* src [[buffer(0)]],
    device const float* rhs [[buffer(1)]],
    device float* dst [[buffer(2)]],
    constant float& dt [[buffer(3)]],
    constant uint& count [[buffer(4)]],
    uint gid [[thread_position_in_grid]]) {
    if (gid >= count) {
        return;
    }
    dst[gid] = src[gid] + dt * rhs[gid];
}

kernel void mac_heun_combine(
    device float* u0 [[buffer(0)]],
    device const float* u1 [[buffer(1)]],
    device const float* r2 [[buffer(2)]],
    constant float& dt [[buffer(3)]],
    constant uint& count [[buffer(4)]],
    uint gid [[thread_position_in_grid]]) {
    if (gid >= count) {
        return;
    }
    u0[gid] = 0.5f * (u0[gid] + u1[gid] + dt * r2[gid]);
}

kernel void mac_divergence_rhs(
    device const float* uf [[buffer(0)]],
    device const float* vf [[buffer(1)]],
    device const float* wf [[buffer(2)]],
    device float* rhs [[buffer(3)]],
    constant FluidParams& prm [[buffer(4)]],
    uint3 gid [[thread_position_in_grid]]) {
    uint nx = prm.nx, ny = prm.ny, nz = prm.nz;
    if (gid.x >= nx || gid.y >= ny || gid.z >= nz) {
        return;
    }
    uint i = gid.x, j = gid.y, k = gid.z;
    uint us = nx + 1, vs = ny + 1;
    uint ub = (k * ny + j) * us;
    float div = (uf[ub + i + 1] - uf[ub + i]) * prm.inv_dx
              + (vf[(k * vs + j + 1) * nx + i] - vf[(k * vs + j) * nx + i]) * prm.inv_dy
              + (wf[((k + 1) * ny + j) * nx + i] - wf[(k * ny + j) * nx + i]) * prm.inv_dz;
    rhs[(k * ny + j) * nx + i] = -(prm.rho / prm.dt) * div;
}

kernel void mac_rbgs_sweep(
    device float* p [[buffer(0)]],
    device const float* rhs [[buffer(1)]],
    constant FluidParams& prm [[buffer(2)]],
    constant uint& color [[buffer(3)]],
    uint3 gid [[thread_position_in_grid]]) {
    uint nx = prm.nx, ny = prm.ny, nz = prm.nz;
    if (gid.x >= nx || gid.y >= ny || gid.z >= nz) {
        return;
    }
    uint i = gid.x, j = gid.y, k = gid.z;
    if (((i + j + k) & 1u) != color) {
        return;
    }
    uint sxy = nx * ny;
    uint idx = k * sxy + j * nx + i;
    float inv_dx2 = prm.inv_dx * prm.inv_dx;
    float inv_dy2 = prm.inv_dy * prm.inv_dy;
    float inv_dz2 = prm.inv_dz * prm.inv_dz;
    float d = 0.0f;
    float nb = 0.0f;
    if (i > 0) { nb += p[idx - 1] * inv_dx2; d += inv_dx2; }
    if (i + 1 < nx) { nb += p[idx + 1] * inv_dx2; d += inv_dx2; }
    if (j > 0) { nb += p[idx - nx] * inv_dy2; d += inv_dy2; }
    if (j + 1 < ny) { nb += p[idx + nx] * inv_dy2; d += inv_dy2; }
    if (k > 0) { nb += p[idx - sxy] * inv_dz2; d += inv_dz2; }
    if (k + 1 < nz) { nb += p[idx + sxy] * inv_dz2; d += inv_dz2; }
    float p_gs = (rhs[idx] + nb) / d;
    p[idx] = (1.0f - prm.omega) * p[idx] + prm.omega * p_gs;
}

kernel void mac_project_u(
    device float* uf [[buffer(0)]],
    device const float* p [[buffer(1)]],
    constant FluidParams& prm [[buffer(2)]],
    uint3 gid [[thread_position_in_grid]]) {
    uint nx = prm.nx, ny = prm.ny, nz = prm.nz;
    if (gid.x == 0 || gid.x >= nx || gid.y >= ny || gid.z >= nz) {
        return;
    }
    uint us = nx + 1;
    uint sxy = nx * ny;
    float cx = (prm.dt / prm.rho) * prm.inv_dx;
    uint pidx = gid.z * sxy + gid.y * nx + gid.x;
    uf[(gid.z * ny + gid.y) * us + gid.x] -= cx * (p[pidx] - p[pidx - 1]);
}

kernel void mac_project_v(
    device float* vf [[buffer(0)]],
    device const float* p [[buffer(1)]],
    constant FluidParams& prm [[buffer(2)]],
    uint3 gid [[thread_position_in_grid]]) {
    uint nx = prm.nx, ny = prm.ny, nz = prm.nz;
    if (gid.x >= nx || gid.y == 0 || gid.y >= ny || gid.z >= nz) {
        return;
    }
    uint vs = ny + 1;
    uint sxy = nx * ny;
    float cy = (prm.dt / prm.rho) * prm.inv_dy;
    uint pidx = gid.z * sxy + gid.y * nx + gid.x;
    vf[(gid.z * vs + gid.y) * nx + gid.x] -= cy * (p[pidx] - p[pidx - nx]);
}

kernel void mac_project_w(
    device float* wf [[buffer(0)]],
    device const float* p [[buffer(1)]],
    constant FluidParams& prm [[buffer(2)]],
    uint3 gid [[thread_position_in_grid]]) {
    uint nx = prm.nx, ny = prm.ny, nz = prm.nz;
    if (gid.x >= nx || gid.y >= ny || gid.z == 0 || gid.z >= nz) {
        return;
    }
    uint sxy = nx * ny;
    float cz = (prm.dt / prm.rho) * prm.inv_dz;
    uint pidx = gid.z * sxy + gid.y * nx + gid.x;
    wf[(gid.z * ny + gid.y) * nx + gid.x] -= cz * (p[pidx] - p[pidx - sxy]);
}

kernel void mac_avg_pressure(
    device float* p_out [[buffer(0)]],
    device const float* p1 [[buffer(1)]],
    device const float* p2 [[buffer(2)]],
    constant uint& count [[buffer(3)]],
    uint gid [[thread_position_in_grid]]) {
    if (gid >= count) {
        return;
    }
    p_out[gid] = 0.5f * (p1[gid] + p2[gid]);
}
"""

_FLUID_MAC_OBJC_TEMPLATE = r"""
#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

typedef struct {
    uint32_t nx;
    uint32_t ny;
    uint32_t nz;
    float inv_dx;
    float inv_dy;
    float inv_dz;
    float nu;
    float rho;
    float dt;
    float u_lid;
    float omega;
} FluidParams;

static void write_file(const char* path, const void* ptr, size_t nbytes) {
    FILE* f = fopen(path, "wb");
    if (!f) { fprintf(stderr, "open fail %s\n", path); exit(2); }
    if (fwrite(ptr, 1, nbytes, f) != nbytes) {
        fprintf(stderr, "short write %s\n", path);
        fclose(f);
        exit(2);
    }
    fclose(f);
}

static void subtract_mean_host(float* ptr, uint32_t n) {
    double sum = 0.0;
    for (uint32_t i = 0; i < n; ++i) {
        sum += (double)ptr[i];
    }
    float mean = (float)(sum / (double)n);
    for (uint32_t i = 0; i < n; ++i) {
        ptr[i] -= mean;
    }
}

static id<MTLComputePipelineState> make_pso(
    id<MTLDevice> dev, id<MTLLibrary> lib, NSString* name) {
    NSError* err = nil;
    id<MTLFunction> fn = [lib newFunctionWithName:name];
    if (!fn) { fprintf(stderr, "missing fn %s\n", name.UTF8String); exit(1); }
    id<MTLComputePipelineState> pso =
        [dev newComputePipelineStateWithFunction:fn error:&err];
    if (!pso) {
        fprintf(stderr, "PSO %s failed: %s\n",
                name.UTF8String, err.localizedDescription.UTF8String);
        exit(1);
    }
    return pso;
}

static void solve_poisson_rbgs_gpu(
    id<MTLCommandQueue> queue,
    id<MTLComputePipelineState> pso_div,
    id<MTLComputePipelineState> pso_rbgs,
    id<MTLBuffer> uf,
    id<MTLBuffer> vf,
    id<MTLBuffer> wf,
    id<MTLBuffer> p,
    id<MTLBuffer> rhs,
    const FluidParams* prm,
    uint32_t poisson_iters) {
    uint32_t ncell = prm->nx * prm->ny * prm->nz;
    MTLSize tg3 = MTLSizeMake(4, 4, 4);
    MTLSize g_cell = MTLSizeMake(prm->nx, prm->ny, prm->nz);

    id<MTLCommandBuffer> cb0 = [queue commandBuffer];
    id<MTLComputeCommandEncoder> e0 = [cb0 computeCommandEncoder];
    [e0 setComputePipelineState:pso_div];
    [e0 setBuffer:uf offset:0 atIndex:0];
    [e0 setBuffer:vf offset:0 atIndex:1];
    [e0 setBuffer:wf offset:0 atIndex:2];
    [e0 setBuffer:rhs offset:0 atIndex:3];
    [e0 setBytes:prm length:sizeof(FluidParams) atIndex:4];
    [e0 dispatchThreads:g_cell threadsPerThreadgroup:tg3];
    [e0 endEncoding];
    [cb0 commit];
    [cb0 waitUntilCompleted];

    subtract_mean_host((float*)rhs.contents, ncell);
    memset(p.contents, 0, (size_t)ncell * sizeof(float));

    id<MTLCommandBuffer> cb = [queue commandBuffer];
    id<MTLComputeCommandEncoder> enc = [cb computeCommandEncoder];
    [enc setComputePipelineState:pso_rbgs];
    [enc setBuffer:p offset:0 atIndex:0];
    [enc setBuffer:rhs offset:0 atIndex:1];
    [enc setBytes:prm length:sizeof(FluidParams) atIndex:2];
    uint32_t c0 = 0, c1 = 1;
    for (uint32_t it = 0; it < poisson_iters; ++it) {
        [enc setBytes:&c0 length:sizeof(c0) atIndex:3];
        [enc dispatchThreads:g_cell threadsPerThreadgroup:tg3];
        [enc setBytes:&c1 length:sizeof(c1) atIndex:3];
        [enc dispatchThreads:g_cell threadsPerThreadgroup:tg3];
    }
    [enc endEncoding];
    [cb commit];
    [cb waitUntilCompleted];
    subtract_mean_host((float*)p.contents, ncell);
}

int main(int argc, const char** argv) {
    @autoreleasepool {
        if (argc < 16) {
            fprintf(stderr, "missing args\n");
            return 1;
        }
        FluidParams prm;
        prm.nx = (uint32_t)strtoul(argv[1], NULL, 10);
        prm.ny = (uint32_t)strtoul(argv[2], NULL, 10);
        prm.nz = (uint32_t)strtoul(argv[3], NULL, 10);
        uint32_t steps = (uint32_t)strtoul(argv[4], NULL, 10);
        float lx = (float)strtod(argv[5], NULL);
        float ly = (float)strtod(argv[6], NULL);
        float lz = (float)strtod(argv[7], NULL);
        prm.nu = (float)strtod(argv[8], NULL);
        prm.rho = (float)strtod(argv[9], NULL);
        prm.dt = (float)strtod(argv[10], NULL);
        prm.u_lid = (float)strtod(argv[11], NULL);
        uint32_t poisson_iters = (uint32_t)strtoul(argv[12], NULL, 10);
        const char* out_u = argv[13];
        const char* out_v = argv[14];
        const char* out_w = argv[15];
        const char* out_p = (argc > 16) ? argv[16] : "p.bin";

        prm.inv_dx = (float)prm.nx / lx;
        prm.inv_dy = (float)prm.ny / ly;
        prm.inv_dz = (float)prm.nz / lz;
        prm.omega = 1.65f;

        uint32_t nu_count = prm.nz * prm.ny * (prm.nx + 1);
        uint32_t nv_count = prm.nz * (prm.ny + 1) * prm.nx;
        uint32_t nw_count = (prm.nz + 1) * prm.ny * prm.nx;
        uint32_t nc = prm.nx * prm.ny * prm.nz;

        id<MTLDevice> dev = MTLCreateSystemDefaultDevice();
        if (!dev) { fprintf(stderr, "no Metal device\n"); return 1; }
        id<MTLCommandQueue> queue = [dev newCommandQueue];
        NSError* err = nil;
        MTLCompileOptions* msl_opts = [[MTLCompileOptions alloc] init];
        msl_opts.fastMathEnabled = NO;
        id<MTLLibrary> lib = [dev newLibraryWithSource:@__MSL_LITERAL__ options:msl_opts error:&err];
        if (!lib) {
            fprintf(stderr, "MSL error: %s\n", err.localizedDescription.UTF8String);
            return 1;
        }
        id<MTLComputePipelineState> pso_ru = make_pso(dev, lib, @"mac_rhs_u");
        id<MTLComputePipelineState> pso_rv = make_pso(dev, lib, @"mac_rhs_v");
        id<MTLComputePipelineState> pso_rw = make_pso(dev, lib, @"mac_rhs_w");
        id<MTLComputePipelineState> pso_eu = make_pso(dev, lib, @"mac_euler_advance");
        id<MTLComputePipelineState> pso_hc = make_pso(dev, lib, @"mac_heun_combine");
        id<MTLComputePipelineState> pso_div = make_pso(dev, lib, @"mac_divergence_rhs");
        id<MTLComputePipelineState> pso_rbgs = make_pso(dev, lib, @"mac_rbgs_sweep");
        id<MTLComputePipelineState> pso_pu = make_pso(dev, lib, @"mac_project_u");
        id<MTLComputePipelineState> pso_pv = make_pso(dev, lib, @"mac_project_v");
        id<MTLComputePipelineState> pso_pw = make_pso(dev, lib, @"mac_project_w");
        id<MTLComputePipelineState> pso_ap = make_pso(dev, lib, @"mac_avg_pressure");

        MTLResourceOptions opts = MTLResourceStorageModeShared;
        id<MTLBuffer> uf = [dev newBufferWithLength:(size_t)nu_count * sizeof(float) options:opts];
        id<MTLBuffer> vf = [dev newBufferWithLength:(size_t)nv_count * sizeof(float) options:opts];
        id<MTLBuffer> wf = [dev newBufferWithLength:(size_t)nw_count * sizeof(float) options:opts];
        id<MTLBuffer> u1 = [dev newBufferWithLength:(size_t)nu_count * sizeof(float) options:opts];
        id<MTLBuffer> v1 = [dev newBufferWithLength:(size_t)nv_count * sizeof(float) options:opts];
        id<MTLBuffer> w1 = [dev newBufferWithLength:(size_t)nw_count * sizeof(float) options:opts];
        id<MTLBuffer> ru = [dev newBufferWithLength:(size_t)nu_count * sizeof(float) options:opts];
        id<MTLBuffer> rv = [dev newBufferWithLength:(size_t)nv_count * sizeof(float) options:opts];
        id<MTLBuffer> rw = [dev newBufferWithLength:(size_t)nw_count * sizeof(float) options:opts];
        id<MTLBuffer> p1 = [dev newBufferWithLength:(size_t)nc * sizeof(float) options:opts];
        id<MTLBuffer> p2 = [dev newBufferWithLength:(size_t)nc * sizeof(float) options:opts];
        id<MTLBuffer> p_out = [dev newBufferWithLength:(size_t)nc * sizeof(float) options:opts];
        id<MTLBuffer> rhs = [dev newBufferWithLength:(size_t)nc * sizeof(float) options:opts];

        memset(uf.contents, 0, (size_t)nu_count * sizeof(float));
        memset(vf.contents, 0, (size_t)nv_count * sizeof(float));
        memset(wf.contents, 0, (size_t)nw_count * sizeof(float));
        memset(p_out.contents, 0, (size_t)nc * sizeof(float));

        MTLSize tg3 = MTLSizeMake(4, 4, 4);
        MTLSize tg1 = MTLSizeMake(128, 1, 1);
        MTLSize gu = MTLSizeMake(prm.nx + 1, prm.ny, prm.nz);
        MTLSize gv = MTLSizeMake(prm.nx, prm.ny + 1, prm.nz);
        MTLSize gw = MTLSizeMake(prm.nx, prm.ny, prm.nz + 1);
        float dt = prm.dt;

        double t0 = CFAbsoluteTimeGetCurrent();
        for (uint32_t s = 0; s < steps; ++s) {
            /* Stage 1: RHS + Euler advance */
            {
                id<MTLCommandBuffer> cb = [queue commandBuffer];
                id<MTLComputeCommandEncoder> e = [cb computeCommandEncoder];
                [e setComputePipelineState:pso_ru];
                [e setBuffer:uf offset:0 atIndex:0];
                [e setBuffer:vf offset:0 atIndex:1];
                [e setBuffer:wf offset:0 atIndex:2];
                [e setBuffer:ru offset:0 atIndex:3];
                [e setBytes:&prm length:sizeof(prm) atIndex:4];
                [e dispatchThreads:gu threadsPerThreadgroup:tg3];

                [e setComputePipelineState:pso_rv];
                [e setBuffer:rv offset:0 atIndex:3];
                [e dispatchThreads:gv threadsPerThreadgroup:tg3];

                [e setComputePipelineState:pso_rw];
                [e setBuffer:rw offset:0 atIndex:3];
                [e dispatchThreads:gw threadsPerThreadgroup:tg3];

                [e setComputePipelineState:pso_eu];
                [e setBytes:&dt length:sizeof(dt) atIndex:3];
                [e setBuffer:uf offset:0 atIndex:0];
                [e setBuffer:ru offset:0 atIndex:1];
                [e setBuffer:u1 offset:0 atIndex:2];
                [e setBytes:&nu_count length:sizeof(nu_count) atIndex:4];
                [e dispatchThreads:MTLSizeMake(nu_count, 1, 1) threadsPerThreadgroup:tg1];

                [e setBuffer:vf offset:0 atIndex:0];
                [e setBuffer:rv offset:0 atIndex:1];
                [e setBuffer:v1 offset:0 atIndex:2];
                [e setBytes:&nv_count length:sizeof(nv_count) atIndex:4];
                [e dispatchThreads:MTLSizeMake(nv_count, 1, 1) threadsPerThreadgroup:tg1];

                [e setBuffer:wf offset:0 atIndex:0];
                [e setBuffer:rw offset:0 atIndex:1];
                [e setBuffer:w1 offset:0 atIndex:2];
                [e setBytes:&nw_count length:sizeof(nw_count) atIndex:4];
                [e dispatchThreads:MTLSizeMake(nw_count, 1, 1) threadsPerThreadgroup:tg1];
                [e endEncoding];
                [cb commit];
                [cb waitUntilCompleted];
            }
            /* Stage 1: Pressure Poisson + projection */
            solve_poisson_rbgs_gpu(queue, pso_div, pso_rbgs, u1, v1, w1, p1, rhs, &prm, poisson_iters);
            {
                id<MTLCommandBuffer> cb = [queue commandBuffer];
                id<MTLComputeCommandEncoder> e = [cb computeCommandEncoder];
                [e setBytes:&prm length:sizeof(prm) atIndex:2];
                [e setComputePipelineState:pso_pu];
                [e setBuffer:u1 offset:0 atIndex:0];
                [e setBuffer:p1 offset:0 atIndex:1];
                [e dispatchThreads:gu threadsPerThreadgroup:tg3];
                [e setComputePipelineState:pso_pv];
                [e setBuffer:v1 offset:0 atIndex:0];
                [e dispatchThreads:gv threadsPerThreadgroup:tg3];
                [e setComputePipelineState:pso_pw];
                [e setBuffer:w1 offset:0 atIndex:0];
                [e dispatchThreads:gw threadsPerThreadgroup:tg3];
                [e endEncoding];
                [cb commit];
                [cb waitUntilCompleted];
            }
            /* Stage 2: RHS + Heun combine */
            {
                id<MTLCommandBuffer> cb = [queue commandBuffer];
                id<MTLComputeCommandEncoder> e = [cb computeCommandEncoder];
                [e setComputePipelineState:pso_ru];
                [e setBuffer:u1 offset:0 atIndex:0];
                [e setBuffer:v1 offset:0 atIndex:1];
                [e setBuffer:w1 offset:0 atIndex:2];
                [e setBuffer:ru offset:0 atIndex:3];
                [e setBytes:&prm length:sizeof(prm) atIndex:4];
                [e dispatchThreads:gu threadsPerThreadgroup:tg3];

                [e setComputePipelineState:pso_rv];
                [e setBuffer:rv offset:0 atIndex:3];
                [e dispatchThreads:gv threadsPerThreadgroup:tg3];

                [e setComputePipelineState:pso_rw];
                [e setBuffer:rw offset:0 atIndex:3];
                [e dispatchThreads:gw threadsPerThreadgroup:tg3];

                [e setComputePipelineState:pso_hc];
                [e setBytes:&dt length:sizeof(dt) atIndex:3];
                [e setBuffer:uf offset:0 atIndex:0];
                [e setBuffer:u1 offset:0 atIndex:1];
                [e setBuffer:ru offset:0 atIndex:2];
                [e setBytes:&nu_count length:sizeof(nu_count) atIndex:4];
                [e dispatchThreads:MTLSizeMake(nu_count, 1, 1) threadsPerThreadgroup:tg1];

                [e setBuffer:vf offset:0 atIndex:0];
                [e setBuffer:v1 offset:0 atIndex:1];
                [e setBuffer:rv offset:0 atIndex:2];
                [e setBytes:&nv_count length:sizeof(nv_count) atIndex:4];
                [e dispatchThreads:MTLSizeMake(nv_count, 1, 1) threadsPerThreadgroup:tg1];

                [e setBuffer:wf offset:0 atIndex:0];
                [e setBuffer:w1 offset:0 atIndex:1];
                [e setBuffer:rw offset:0 atIndex:2];
                [e setBytes:&nw_count length:sizeof(nw_count) atIndex:4];
                [e dispatchThreads:MTLSizeMake(nw_count, 1, 1) threadsPerThreadgroup:tg1];
                [e endEncoding];
                [cb commit];
                [cb waitUntilCompleted];
            }
            /* Stage 2: Pressure Poisson + projection + average p */
            solve_poisson_rbgs_gpu(queue, pso_div, pso_rbgs, uf, vf, wf, p2, rhs, &prm, poisson_iters);
            {
                id<MTLCommandBuffer> cb = [queue commandBuffer];
                id<MTLComputeCommandEncoder> e = [cb computeCommandEncoder];
                [e setBytes:&prm length:sizeof(prm) atIndex:2];
                [e setComputePipelineState:pso_pu];
                [e setBuffer:uf offset:0 atIndex:0];
                [e setBuffer:p2 offset:0 atIndex:1];
                [e dispatchThreads:gu threadsPerThreadgroup:tg3];
                [e setComputePipelineState:pso_pv];
                [e setBuffer:vf offset:0 atIndex:0];
                [e dispatchThreads:gv threadsPerThreadgroup:tg3];
                [e setComputePipelineState:pso_pw];
                [e setBuffer:wf offset:0 atIndex:0];
                [e dispatchThreads:gw threadsPerThreadgroup:tg3];

                [e setComputePipelineState:pso_ap];
                [e setBuffer:p_out offset:0 atIndex:0];
                [e setBuffer:p1 offset:0 atIndex:1];
                [e setBuffer:p2 offset:0 atIndex:2];
                [e setBytes:&nc length:sizeof(nc) atIndex:3];
                [e dispatchThreads:MTLSizeMake(nc, 1, 1) threadsPerThreadgroup:tg1];
                [e endEncoding];
                [cb commit];
                [cb waitUntilCompleted];
            }
        }
        double gpu_ms = (CFAbsoluteTimeGetCurrent() - t0) * 1000.0;
        write_file(out_u, uf.contents, (size_t)nu_count * sizeof(float));
        write_file(out_v, vf.contents, (size_t)nv_count * sizeof(float));
        write_file(out_w, wf.contents, (size_t)nw_count * sizeof(float));
        write_file(out_p, p_out.contents, (size_t)nc * sizeof(float));
        printf("{\"gpu_ms\":%.6f,\"device_name\":\"%s\"}\n",
               gpu_ms, (dev.name ? dev.name.UTF8String : "unknown"));
    }
    return 0;
}
"""


def run_metal_fluid_mac_3d(
    nx: int,
    ny: int,
    nz: int,
    steps: int,
    nu: float = 0.05,
    u_lid: float = 1.0,
    dt: float | None = None,
    *,
    Lx: float = 1.0,
    Ly: float = 1.0,
    Lz: float = 1.0,
    rho: float = 1.0,
    poisson_iters: int | None = None,
    verify_cpu: bool = True,
) -> dict[str, Any]:
    """Run 3D staggered-MAC laminar lid-driven cavity Chorin projection on Apple Metal GPU."""
    if nx < 4 or ny < 4 or nz < 4:
        raise ValueError(f"3D cavity grid requires at least 4 cells per axis (got {nx}x{ny}x{nz})")
    if nx * ny * nz > MAX_GRID_CELLS:
        raise ValueError(f"Grid exceeds unified-memory cap of {MAX_GRID_CELLS} cells")
    if steps < 0:
        raise ValueError(f"steps must be nonnegative (got {steps})")
    if nu <= 0.0 or rho <= 0.0 or Lx <= 0.0 or Ly <= 0.0 or Lz <= 0.0:
        raise ValueError("Domain extents, viscosity nu, and density rho must be positive")

    dx, dy, dz = Lx / nx, Ly / ny, Lz / nz
    if dt is None:
        cfl_dt = 0.25 * dx / max(abs(u_lid), 1e-6)
        visc_dt = 0.20 / (nu * (1.0 / (dx * dx) + 1.0 / (dy * dy) + 1.0 / (dz * dz)))
        dt = min(cfl_dt, visc_dt)
    if poisson_iters is None:
        poisson_iters = max(200, min(600, 12 * max(nx, ny, nz)))

    objc = _FLUID_MAC_OBJC_TEMPLATE.replace("__MSL_LITERAL__", _objc_string_literal(_FLUID_MAC_MSL))
    proc, warnings, _, outs = _compile_and_run_objc(
        objc,
        args=[
            str(nx),
            str(ny),
            str(nz),
            str(steps),
            f"{Lx:.9g}",
            f"{Ly:.9g}",
            f"{Lz:.9g}",
            f"{nu:.9g}",
            f"{rho:.9g}",
            f"{dt:.9g}",
            f"{u_lid:.9g}",
            str(poisson_iters),
            "{TMP}/uf.bin",
            "{TMP}/vf.bin",
            "{TMP}/wf.bin",
            "{TMP}/p.bin",
        ],
        output_files=["uf.bin", "vf.bin", "wf.bin", "p.bin"],
    )
    meta = json.loads(proc.stdout.strip().splitlines()[-1])

    def _from_f32(raw: bytes) -> list[float]:
        arr = array.array("f")
        arr.frombytes(raw)
        return list(arr)

    uf = _from_f32(outs["uf.bin"])
    vf = _from_f32(outs["vf.bin"])
    wf = _from_f32(outs["wf.bin"])
    p = _from_f32(outs["p.bin"])

    us = nx + 1
    vs = ny + 1
    inv_dx, inv_dy, inv_dz = 1.0 / dx, 1.0 / dy, 1.0 / dz
    u_cell = [0.0] * (nx * ny * nz)
    v_cell = [0.0] * (nx * ny * nz)
    w_cell = [0.0] * (nx * ny * nz)
    max_div = 0.0
    ke_sum = 0.0
    for k in range(nz):
        for j in range(ny):
            for i in range(nx):
                idx = (k * ny + j) * nx + i
                ub = (k * ny + j) * us
                uc = 0.5 * (uf[ub + i] + uf[ub + i + 1])
                vc = 0.5 * (vf[(k * vs + j) * nx + i] + vf[(k * vs + j + 1) * nx + i])
                wc = 0.5 * (wf[(k * ny + j) * nx + i] + wf[((k + 1) * ny + j) * nx + i])
                u_cell[idx] = uc
                v_cell[idx] = vc
                w_cell[idx] = wc
                ke_sum += 0.5 * rho * (uc * uc + vc * vc + wc * wc) * dx * dy * dz
                div = (
                    (uf[ub + i + 1] - uf[ub + i]) * inv_dx
                    + (vf[(k * vs + j + 1) * nx + i] - vf[(k * vs + j) * nx + i]) * inv_dy
                    + (wf[((k + 1) * ny + j) * nx + i] - wf[(k * ny + j) * nx + i]) * inv_dz
                )
                if abs(div) > max_div:
                    max_div = abs(div)

    all_finite = (
        all(math.isfinite(v) for v in uf)
        and all(math.isfinite(v) for v in vf)
        and all(math.isfinite(v) for v in wf)
        and all(math.isfinite(v) for v in p)
    )

    cpu_ref_ms = 0.0
    max_u_diff: float | None = None
    max_v_diff: float | None = None
    max_w_diff: float | None = None
    max_p_diff: float | None = None
    cpu_max_div: float | None = None
    if verify_cpu and steps > 0 and nx * ny * nz <= 16 * 16 * 16:
        ref = FluidProjection3D(
            nx,
            ny,
            nz,
            Lx,
            Ly,
            Lz,
            nu=nu,
            rho=rho,
            boundary="cavity",
            lid_velocity=u_lid,
            turbulence_model="laminar",
            poisson_solver="rbgs",
            poisson_tol=1e-7,
            max_poisson_iter=max(poisson_iters, 400),
            rbgs_omega=1.65,
        )
        t0 = time.perf_counter()
        ref.step(dt, steps=steps)
        cpu_ref_ms = (time.perf_counter() - t0) * 1000.0
        max_u_diff = max(abs(a - b) for a, b in zip(u_cell, ref.u))
        max_v_diff = max(abs(a - b) for a, b in zip(v_cell, ref.v))
        max_w_diff = max(abs(a - b) for a, b in zip(w_cell, ref.w))
        p_mean_cpu = math.fsum(ref.p) / len(ref.p)
        p_mean_gpu = math.fsum(p) / len(p)
        max_p_diff = max(abs((a - p_mean_gpu) - (b - p_mean_cpu)) for a, b in zip(p, ref.p))
        cpu_max_div = ref.max_divergence()

    gpu_ms = float(meta["gpu_ms"])
    return {
        "nx": nx,
        "ny": ny,
        "nz": nz,
        "steps": steps,
        "dt": dt,
        "poisson_iters": poisson_iters,
        "u": u_cell,
        "v": v_cell,
        "w": w_cell,
        "p": p,
        "u_face": uf,
        "v_face": vf,
        "w_face": wf,
        "max_div": max_div,
        "cpu_max_div": cpu_max_div,
        "kinetic_energy": ke_sum,
        "all_finite": all_finite,
        "max_u_diff": max_u_diff,
        "max_v_diff": max_v_diff,
        "max_w_diff": max_w_diff,
        "max_p_diff": max_p_diff,
        "gpu_ms": gpu_ms,
        "cpu_ref_ms": cpu_ref_ms,
        "speedup": (cpu_ref_ms / gpu_ms) if gpu_ms > 0.0 and cpu_ref_ms > 0.0 else 0.0,
        "clang_warnings": warnings,
        "device_name": meta["device_name"],
    }


# ---------------------------------------------------------------------------
# 4. Live Metal Monte Carlo Path Tracer (Cornell box + glass/metal/diffuse)
# ---------------------------------------------------------------------------

_PATH_TRACER_MSL = r"""
#include <metal_stdlib>
using namespace metal;

struct RenderParams {
    uint width;
    uint height;
    uint spp;
    uint max_bounces;
};

struct Hit {
    float t;
    float3 p;
    float3 n;
    float3 albedo;
    float3 emission;
    float fuzz;
    float ior;
    int mat; /* 0=diffuse, 1=metal, 2=glass, 3=light */
};

static inline uint pcg_next(thread uint& state) {
    state = state * 747796405u + 2891336453u;
    uint word = ((state >> ((state >> 28u) + 4u)) ^ state) * 277803737u;
    return (word >> 22u) ^ word;
}

static inline float rand01(thread uint& rng) {
    return float(pcg_next(rng) >> 8u) * (1.0f / 16777216.0f);
}

static inline float3 cosine_hemisphere(float3 n, thread uint& rng) {
    float r1 = rand01(rng);
    float r2 = rand01(rng);
    float phi = 6.28318530718f * r1;
    float sr2 = sqrt(r2);
    float3 local = float3(cos(phi) * sr2, sin(phi) * sr2, sqrt(max(0.0f, 1.0f - r2)));
    float3 up = fabs(n.z) < 0.999f ? float3(0.0f, 0.0f, 1.0f) : float3(1.0f, 0.0f, 0.0f);
    float3 t = normalize(cross(up, n));
    float3 b = cross(n, t);
    return normalize(t * local.x + b * local.y + n * local.z);
}

static inline float schlick(float cosine, float ior) {
    float r0 = (1.0f - ior) / (1.0f + ior);
    r0 = r0 * r0;
    float c = clamp(1.0f - cosine, 0.0f, 1.0f);
    return r0 + (1.0f - r0) * (c * c * c * c * c);
}

static inline bool hit_sphere(
    float3 ro, float3 rd, float3 center, float radius,
    float t_min, float t_max, thread Hit& best,
    float3 albedo, float3 emission, float fuzz, float ior, int mat) {
    float3 oc = ro - center;
    float b = dot(oc, rd);
    float c = dot(oc, oc) - radius * radius;
    float disc = b * b - c;
    if (disc < 0.0f) {
        return false;
    }
    float sq = sqrt(disc);
    float t = -b - sq;
    if (t < t_min || t > t_max) {
        t = -b + sq;
        if (t < t_min || t > t_max) {
            return false;
        }
    }
    best.t = t;
    best.p = ro + rd * t;
    best.n = (best.p - center) / radius;
    best.albedo = albedo;
    best.emission = emission;
    best.fuzz = fuzz;
    best.ior = ior;
    best.mat = mat;
    return true;
}

static inline bool hit_plane_quad(
    float3 ro, float3 rd, float t_min, float t_max,
    int axis, float val,
    float a0, float a1, float b0, float b1,
    float3 normal, float3 albedo, float3 emission, int mat,
    thread Hit& best) {
    float denom = rd[axis];
    if (fabs(denom) < 1e-6f) {
        return false;
    }
    float t = (val - ro[axis]) / denom;
    if (t < t_min || t > t_max) {
        return false;
    }
    float3 p = ro + rd * t;
    int ax_a = (axis == 0) ? 1 : 0;
    int ax_b = (axis == 2) ? 1 : 2;
    if (p[ax_a] < a0 || p[ax_a] > a1 || p[ax_b] < b0 || p[ax_b] > b1) {
        return false;
    }
    best.t = t;
    best.p = p;
    best.n = normal;
    best.albedo = albedo;
    best.emission = emission;
    best.fuzz = 0.0f;
    best.ior = 1.0f;
    best.mat = mat;
    return true;
}

static inline bool trace_scene(float3 ro, float3 rd, thread Hit& h) {
    bool found = false;
    float tmax = 1e20f;
    Hit tmp;

    /* Cornell room bounds: x in [-2.6, 2.6], y in [0, 3.6], z in [-3.2, 2.8] */
    /* Floor with subtle checkerboard tiles */
    if (hit_plane_quad(ro, rd, 1e-4f, tmax, 1, 0.0f, -2.6f, 2.6f, -3.2f, 2.8f,
                       float3(0.0f, 1.0f, 0.0f), float3(0.84f, 0.83f, 0.80f),
                       float3(0.0f), 0, tmp)) {
        float checker = fmod(floor(tmp.p.x * 1.4f + 10.0f) + floor(tmp.p.z * 1.4f + 10.0f), 2.0f);
        tmp.albedo = (checker < 0.5f) ? float3(0.86f, 0.84f, 0.80f) : float3(0.68f, 0.67f, 0.64f);
        h = tmp; tmax = tmp.t; found = true;
    }
    /* Ceiling */
    if (hit_plane_quad(ro, rd, 1e-4f, tmax, 1, 3.6f, -2.6f, 2.6f, -3.2f, 2.8f,
                       float3(0.0f, -1.0f, 0.0f), float3(0.86f, 0.86f, 0.88f),
                       float3(0.0f), 0, tmp)) {
        h = tmp; tmax = tmp.t; found = true;
    }
    /* Area light flush just below ceiling: x in [-0.95, 0.95], z in [-1.55, 0.15] */
    if (hit_plane_quad(ro, rd, 1e-4f, tmax, 1, 3.58f, -0.95f, 0.95f, -1.55f, 0.15f,
                       float3(0.0f, -1.0f, 0.0f), float3(1.0f),
                       float3(5.2f, 4.9f, 4.3f), 3, tmp)) {
        h = tmp; tmax = tmp.t; found = true;
    }
    /* Back wall */
    if (hit_plane_quad(ro, rd, 1e-4f, tmax, 2, -3.2f, -2.6f, 2.6f, 0.0f, 3.6f,
                       float3(0.0f, 0.0f, 1.0f), float3(0.84f, 0.84f, 0.86f),
                       float3(0.0f), 0, tmp)) {
        h = tmp; tmax = tmp.t; found = true;
    }
    /* Left wall (warm coral-red) */
    if (hit_plane_quad(ro, rd, 1e-4f, tmax, 0, -2.6f, 0.0f, 3.6f, -3.2f, 2.8f,
                       float3(1.0f, 0.0f, 0.0f), float3(0.82f, 0.28f, 0.24f),
                       float3(0.0f), 0, tmp)) {
        h = tmp; tmax = tmp.t; found = true;
    }
    /* Right wall (cool teal-green) */
    if (hit_plane_quad(ro, rd, 1e-4f, tmax, 0, 2.6f, 0.0f, 3.6f, -3.2f, 2.8f,
                       float3(-1.0f, 0.0f, 0.0f), float3(0.22f, 0.62f, 0.56f),
                       float3(0.0f), 0, tmp)) {
        h = tmp; tmax = tmp.t; found = true;
    }
    /* Front wall behind camera so reflections stay enclosed and bright */
    if (hit_plane_quad(ro, rd, 1e-4f, tmax, 2, 2.8f, -2.6f, 2.6f, 0.0f, 3.6f,
                       float3(0.0f, 0.0f, -1.0f), float3(0.76f, 0.78f, 0.84f),
                       float3(0.0f), 0, tmp)) {
        h = tmp; tmax = tmp.t; found = true;
    }

    /* Hero spheres grounded cleanly on y = 0 */
    /* Brushed gold metallic sphere (back-left) */
    if (hit_sphere(ro, rd, float3(-1.12f, 0.88f, -1.55f), 0.88f, 1e-4f, tmax, tmp,
                   float3(0.95f, 0.78f, 0.44f), float3(0.0f), 0.05f, 1.0f, 1)) {
        h = tmp; tmax = tmp.t; found = true;
    }
    /* Clear dielectric glass sphere (center-front) */
    if (hit_sphere(ro, rd, float3(0.05f, 0.66f, -0.58f), 0.66f, 1e-4f, tmax, tmp,
                   float3(0.98f, 0.99f, 1.0f), float3(0.0f), 0.0f, 1.50f, 2)) {
        h = tmp; tmax = tmp.t; found = true;
    }
    /* Cobalt matte Lambertian sphere (right-back) */
    if (hit_sphere(ro, rd, float3(1.18f, 0.74f, -1.62f), 0.74f, 1e-4f, tmax, tmp,
                   float3(0.24f, 0.46f, 0.88f), float3(0.0f), 0.0f, 1.0f, 0)) {
        h = tmp; tmax = tmp.t; found = true;
    }
    /* Small mirror chrome accent sphere (front-left) */
    if (hit_sphere(ro, rd, float3(-1.32f, 0.36f, -0.18f), 0.36f, 1e-4f, tmax, tmp,
                   float3(0.94f, 0.95f, 0.97f), float3(0.0f), 0.02f, 1.0f, 1)) {
        h = tmp; tmax = tmp.t; found = true;
    }
    /* Small coral matte sphere (front-right) */
    if (hit_sphere(ro, rd, float3(1.15f, 0.38f, -0.12f), 0.38f, 1e-4f, tmax, tmp,
                   float3(0.92f, 0.42f, 0.28f), float3(0.0f), 0.0f, 1.0f, 0)) {
        h = tmp; tmax = tmp.t; found = true;
    }
    return found;
}

static inline float3 sample_area_light(float3 p, float3 n, float3 albedo, thread uint& rng) {
    float lx = mix(-0.95f, 0.95f, rand01(rng));
    float lz = mix(-1.55f, 0.15f, rand01(rng));
    float3 lp = float3(lx, 3.57f, lz);
    float3 to_l = lp - p;
    float dist2 = dot(to_l, to_l);
    float dist = sqrt(dist2);
    float3 ldir = to_l / dist;
    float ndl = dot(n, ldir);
    float light_cos = ldir.y;
    if (ndl <= 0.0f || light_cos <= 0.0f) {
        return float3(0.0f);
    }
    Hit sh;
    if (trace_scene(p + n * 1e-3f, ldir, sh) && sh.t < dist - 2e-2f) {
        return float3(0.0f);
    }
    float area = 1.90f * 1.70f;
    float3 emission = float3(5.2f, 4.9f, 4.3f);
    return (albedo * (1.0f / 3.14159265f)) * emission * (ndl * light_cos * area / max(dist2, 0.05f));
}

static inline float3 trace_ray(float3 ro, float3 rd, uint max_bounces, thread uint& rng) {
    float3 radiance = float3(0.0f);
    float3 throughput = float3(1.0f);
    bool specular_bounce = true;

    for (uint b = 0; b < max_bounces; ++b) {
        Hit h;
        if (!trace_scene(ro, rd, h)) {
            radiance += throughput * float3(0.18f, 0.20f, 0.24f);
            break;
        }
        if (h.mat == 3) {
            if (specular_bounce) {
                radiance += throughput * h.emission;
            }
            break;
        }
        if (h.mat == 0) {
            radiance += throughput * sample_area_light(h.p, h.n, h.albedo, rng);
            throughput *= h.albedo;
            ro = h.p + h.n * 1e-3f;
            rd = cosine_hemisphere(h.n, rng);
            specular_bounce = false;
        } else if (h.mat == 1) {
            float3 refl = reflect(rd, h.n);
            float3 fuzz_dir = normalize(refl + h.fuzz * cosine_hemisphere(h.n, rng));
            if (dot(fuzz_dir, h.n) <= 0.0f) {
                fuzz_dir = refl;
            }
            throughput *= h.albedo;
            ro = h.p + h.n * 1e-3f;
            rd = fuzz_dir;
            specular_bounce = true;
        } else {
            bool front = dot(rd, h.n) < 0.0f;
            float3 n = front ? h.n : -h.n;
            float ratio = front ? (1.0f / h.ior) : h.ior;
            float cos_theta = min(dot(-rd, n), 1.0f);
            float sin_theta = sqrt(max(0.0f, 1.0f - cos_theta * cos_theta));
            bool cannot_refract = ratio * sin_theta > 1.0f;
            float3 dir;
            if (cannot_refract || schlick(cos_theta, h.ior) > rand01(rng)) {
                dir = reflect(rd, n);
                ro = h.p + n * 1e-3f;
            } else {
                dir = refract(rd, n, ratio);
                ro = h.p - n * 1e-3f;
            }
            throughput *= h.albedo;
            rd = normalize(dir);
            specular_bounce = true;
        }

        if (b >= 3) {
            float p_surv = clamp(max(throughput.r, max(throughput.g, throughput.b)), 0.1f, 0.95f);
            if (rand01(rng) > p_surv) {
                break;
            }
            throughput /= p_surv;
        }
    }
    return radiance;
}

static inline float3 aces_tonemap(float3 x) {
    float3 a = x * (2.51f * x + 0.03f);
    float3 b = x * (2.43f * x + 0.59f) + 0.14f;
    return clamp(a / b, 0.0f, 1.0f);
}

kernel void path_trace_kernel(
    device uchar* out_rgb [[buffer(0)]],
    constant RenderParams& prm [[buffer(1)]],
    uint2 gid [[thread_position_in_grid]]) {
    if (gid.x >= prm.width || gid.y >= prm.height) {
        return;
    }
    uint rng = (gid.y * 1973u + gid.x * 9277u + prm.spp * 26699u + 13u) | 1u;
    (void)pcg_next(rng);

    float3 cam_pos = float3(0.0f, 1.38f, 2.48f);
    float3 target = float3(0.0f, 0.86f, -1.05f);
    float3 forward = normalize(target - cam_pos);
    float3 right = normalize(cross(forward, float3(0.0f, 1.0f, 0.0f)));
    float3 up = cross(right, forward);
    float aspect = float(prm.width) / float(prm.height);
    float half_h = tan(0.46f);
    float half_w = half_h * aspect;

    float3 accum = float3(0.0f);
    for (uint s = 0; s < prm.spp; ++s) {
        float u = (float(gid.x) + rand01(rng)) / float(prm.width);
        float v = 1.0f - (float(gid.y) + rand01(rng)) / float(prm.height);
        float sx = (2.0f * u - 1.0f) * half_w;
        float sy = (2.0f * v - 1.0f) * half_h;
        float3 rd = normalize(forward + right * sx + up * sy);
        float3 col = trace_ray(cam_pos, rd, prm.max_bounces, rng);
        /* Suppress extreme fireflies from rare glossy-glass-light paths */
        accum += clamp(col, 0.0f, 12.0f);
    }
    float3 linear_col = accum / float(max(prm.spp, 1u));
    float3 mapped = aces_tonemap(linear_col * 1.05f);
    float3 srgb = pow(max(mapped, float3(0.0f)), float3(1.0f / 2.2f));

    uint base = (gid.y * prm.width + gid.x) * 3u;
    out_rgb[base + 0] = (uchar)clamp(srgb.r * 255.0f + 0.5f, 0.0f, 255.0f);
    out_rgb[base + 1] = (uchar)clamp(srgb.g * 255.0f + 0.5f, 0.0f, 255.0f);
    out_rgb[base + 2] = (uchar)clamp(srgb.b * 255.0f + 0.5f, 0.0f, 255.0f);
}
"""

_PATH_TRACER_OBJC_TEMPLATE = r"""
#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

typedef struct {
    uint32_t width;
    uint32_t height;
    uint32_t spp;
    uint32_t max_bounces;
} RenderParams;

int main(int argc, const char** argv) {
    @autoreleasepool {
        if (argc < 6) {
            fprintf(stderr, "usage: runner width height spp max_bounces out_rgb\n");
            return 1;
        }
        RenderParams prm;
        prm.width = (uint32_t)strtoul(argv[1], NULL, 10);
        prm.height = (uint32_t)strtoul(argv[2], NULL, 10);
        prm.spp = (uint32_t)strtoul(argv[3], NULL, 10);
        prm.max_bounces = (uint32_t)strtoul(argv[4], NULL, 10);
        const char* out_path = argv[5];

        id<MTLDevice> dev = MTLCreateSystemDefaultDevice();
        if (!dev) { fprintf(stderr, "no Metal device\n"); return 1; }
        id<MTLCommandQueue> queue = [dev newCommandQueue];
        NSError* err = nil;
        MTLCompileOptions* msl_opts = [[MTLCompileOptions alloc] init];
        msl_opts.fastMathEnabled = NO;
        id<MTLLibrary> lib = [dev newLibraryWithSource:@__MSL_LITERAL__ options:msl_opts error:&err];
        if (!lib) {
            fprintf(stderr, "MSL error: %s\n", err.localizedDescription.UTF8String);
            return 1;
        }
        id<MTLFunction> fn = [lib newFunctionWithName:@"path_trace_kernel"];
        id<MTLComputePipelineState> pso = [dev newComputePipelineStateWithFunction:fn error:&err];
        if (!pso) {
            fprintf(stderr, "PSO error: %s\n", err.localizedDescription.UTF8String);
            return 1;
        }

        size_t nbytes = (size_t)prm.width * (size_t)prm.height * 3u;
        id<MTLBuffer> buf = [dev newBufferWithLength:nbytes options:MTLResourceStorageModeShared];
        if (!buf) { fprintf(stderr, "buffer alloc failed\n"); return 1; }

        id<MTLCommandBuffer> cb = [queue commandBuffer];
        id<MTLComputeCommandEncoder> enc = [cb computeCommandEncoder];
        [enc setComputePipelineState:pso];
        [enc setBuffer:buf offset:0 atIndex:0];
        [enc setBytes:&prm length:sizeof(prm) atIndex:1];
        [enc dispatchThreads:MTLSizeMake(prm.width, prm.height, 1)
            threadsPerThreadgroup:MTLSizeMake(16, 16, 1)];
        [enc endEncoding];

        double t0 = CFAbsoluteTimeGetCurrent();
        [cb commit];
        [cb waitUntilCompleted];
        double wall_ms = (CFAbsoluteTimeGetCurrent() - t0) * 1000.0;
        if (cb.status != MTLCommandBufferStatusCompleted) {
            fprintf(stderr, "render failed: %s\n", cb.error.localizedDescription.UTF8String);
            return 1;
        }
        double gpu_ms = (cb.GPUEndTime > cb.GPUStartTime)
            ? (cb.GPUEndTime - cb.GPUStartTime) * 1000.0
            : wall_ms;

        FILE* f = fopen(out_path, "wb");
        if (!f) { fprintf(stderr, "open fail %s\n", out_path); return 2; }
        if (fwrite(buf.contents, 1, nbytes, f) != nbytes) {
            fprintf(stderr, "short write\n");
            fclose(f);
            return 2;
        }
        fclose(f);

        printf("{\"gpu_ms\":%.6f,\"wall_ms\":%.6f,\"device_name\":\"%s\"}\n",
               gpu_ms, wall_ms, (dev.name ? dev.name.UTF8String : "unknown"));
    }
    return 0;
}
"""


def run_metal_path_tracer(
    width: int = 320,
    height: int = 240,
    spp: int = 32,
    output_png: str | Path | None = None,
    *,
    max_bounces: int = 6,
) -> dict[str, Any]:
    """Render a Cornell-box multi-material scene via a live Apple Metal path tracer."""
    if width < 8 or height < 8 or width * height > 1280 * 720:
        raise ValueError(f"Unsupported render size {width}x{height}")
    if spp < 1 or max_bounces < 1:
        raise ValueError("spp and max_bounces must be >= 1")

    objc = _PATH_TRACER_OBJC_TEMPLATE.replace(
        "__MSL_LITERAL__", _objc_string_literal(_PATH_TRACER_MSL)
    )
    proc, warnings, _, outs = _compile_and_run_objc(
        objc,
        args=[str(width), str(height), str(spp), str(max_bounces), "{TMP}/frame.rgb"],
        output_files=["frame.rgb"],
    )
    meta = json.loads(proc.stdout.strip().splitlines()[-1])
    rgb = outs["frame.rgb"]
    png_bytes = _encode_png_rgb(width, height, rgb)

    png_path_str: str | None = None
    if output_png is not None:
        out_path = Path(output_png)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_bytes(png_bytes)
        png_path_str = str(out_path)

    n_px = width * height
    luma_sum = 0.0
    min_rgb = 255
    max_rgb = 0
    for i in range(0, len(rgb), 3):
        r, g, b = rgb[i], rgb[i + 1], rgb[i + 2]
        luma_sum += 0.2126 * r + 0.7152 * g + 0.0722 * b
        lo = min(r, g, b)
        hi = max(r, g, b)
        if lo < min_rgb:
            min_rgb = lo
        if hi > max_rgb:
            max_rgb = hi
    mean_luma = (luma_sum / n_px) / 255.0
    gpu_ms = float(meta["gpu_ms"])
    primary_rays = float(n_px * spp)

    return {
        "width": width,
        "height": height,
        "spp": spp,
        "max_bounces": max_bounces,
        "png_path": png_path_str,
        "png_bytes": png_bytes,
        "png_byte_count": len(png_bytes),
        "mean_luma": mean_luma,
        "min_rgb": min_rgb,
        "max_rgb": max_rgb,
        "gpu_ms": gpu_ms,
        "wall_ms": float(meta["wall_ms"]),
        "primary_mrays_per_s": (primary_rays / (gpu_ms * 1e-3)) / 1e6 if gpu_ms > 0.0 else 0.0,
        "clang_warnings": warnings,
        "device_name": meta["device_name"],
    }


# ---------------------------------------------------------------------------
# 5. Portable Cross-Vendor GPU Kernel Emitters (CUDA .cu and WebGPU .wgsl)
# ---------------------------------------------------------------------------


def _validate_emitter_kind(kind: str) -> dict[str, Any]:
    if kind not in _KERNEL_SPECS:
        raise ValueError(
            f"Unsupported kernel kind {kind!r}; expected one of {SUPPORTED_EMITTER_KINDS}"
        )
    return _KERNEL_SPECS[kind]


def emit_cuda_kernel_3d(kind: str = "acoustic_fdtd_3d") -> str:
    """Emit portable NVIDIA CUDA (`.cu`) source text for the specified canonical GPU kernel."""
    spec = _validate_emitter_kind(kind)
    header = (
        f"// Portable NVIDIA CUDA kernel: {spec['entry']}\n"
        f"// {spec['description']}\n"
        "#include <stdint.h>\n\n"
    )
    if kind == "acoustic_fdtd_3d":
        return header + (
            "struct AcousticParams {\n"
            "  uint32_t nx;\n"
            "  uint32_t ny;\n"
            "  uint32_t nz;\n"
            "  float coeff;\n"
            "};\n\n"
            'extern "C" __global__ void acoustic_fdtd_step_3d(\n'
            "    const float* __restrict__ p_curr,\n"
            "    float* __restrict__ p_prev_out,\n"
            "    AcousticParams prm) {\n"
            "  uint32_t i = blockIdx.x * blockDim.x + threadIdx.x;\n"
            "  uint32_t j = blockIdx.y * blockDim.y + threadIdx.y;\n"
            "  uint32_t k = blockIdx.z * blockDim.z + threadIdx.z;\n"
            "  if (i >= prm.nx || j >= prm.ny || k >= prm.nz) return;\n"
            "  uint32_t sxy = prm.nx * prm.ny;\n"
            "  uint32_t idx = k * sxy + j * prm.nx + i;\n"
            "  uint32_t im = (i > 0u) ? (i - 1u) : 0u;\n"
            "  uint32_t ip = (i + 1u < prm.nx) ? (i + 1u) : (prm.nx - 1u);\n"
            "  uint32_t jm = (j > 0u) ? (j - 1u) : 0u;\n"
            "  uint32_t jp = (j + 1u < prm.ny) ? (j + 1u) : (prm.ny - 1u);\n"
            "  uint32_t km = (k > 0u) ? (k - 1u) : 0u;\n"
            "  uint32_t kp = (k + 1u < prm.nz) ? (k + 1u) : (prm.nz - 1u);\n"
            "  float pc = p_curr[idx];\n"
            "  float lap = p_curr[k * sxy + j * prm.nx + im]\n"
            "            + p_curr[k * sxy + j * prm.nx + ip]\n"
            "            + p_curr[k * sxy + jm * prm.nx + i]\n"
            "            + p_curr[k * sxy + jp * prm.nx + i]\n"
            "            + p_curr[km * sxy + j * prm.nx + i]\n"
            "            + p_curr[kp * sxy + j * prm.nx + i]\n"
            "            - 6.0f * pc;\n"
            "  p_prev_out[idx] = 2.0f * pc - p_prev_out[idx] + prm.coeff * lap;\n"
            "}\n"
        )
    if kind == "csr_spmv":
        return header + (
            'extern "C" __global__ void csr_spmv_f32(\n'
            "    const uint32_t* __restrict__ row_ptr,\n"
            "    const uint32_t* __restrict__ col_idx,\n"
            "    const float* __restrict__ values,\n"
            "    const float* __restrict__ x,\n"
            "    float* __restrict__ y,\n"
            "    uint32_t n) {\n"
            "  uint32_t row = blockIdx.x * blockDim.x + threadIdx.x;\n"
            "  if (row >= n) return;\n"
            "  uint32_t start = row_ptr[row];\n"
            "  uint32_t end = row_ptr[row + 1u];\n"
            "  float acc = 0.0f;\n"
            "  for (uint32_t k = start; k < end; ++k) {\n"
            "    acc = fmaf(values[k], x[col_idx[k]], acc);\n"
            "  }\n"
            "  y[row] = acc;\n"
            "}\n"
        )
    # fluid_mac_3d
    return header + (
        "struct FluidParams {\n"
        "  uint32_t nx, ny, nz;\n"
        "  float inv_dx, inv_dy, inv_dz;\n"
        "  float nu, rho, dt, u_lid, omega;\n"
        "};\n\n"
        'extern "C" __global__ void mac_divergence_rhs(\n'
        "    const float* __restrict__ uf,\n"
        "    const float* __restrict__ vf,\n"
        "    const float* __restrict__ wf,\n"
        "    float* __restrict__ rhs,\n"
        "    FluidParams prm) {\n"
        "  uint32_t i = blockIdx.x * blockDim.x + threadIdx.x;\n"
        "  uint32_t j = blockIdx.y * blockDim.y + threadIdx.y;\n"
        "  uint32_t k = blockIdx.z * blockDim.z + threadIdx.z;\n"
        "  if (i >= prm.nx || j >= prm.ny || k >= prm.nz) return;\n"
        "  uint32_t us = prm.nx + 1u, vs = prm.ny + 1u;\n"
        "  uint32_t ub = (k * prm.ny + j) * us;\n"
        "  float div = (uf[ub + i + 1u] - uf[ub + i]) * prm.inv_dx\n"
        "            + (vf[(k * vs + j + 1u) * prm.nx + i] - vf[(k * vs + j) * prm.nx + i]) * prm.inv_dy\n"
        "            + (wf[((k + 1u) * prm.ny + j) * prm.nx + i] - wf[(k * prm.ny + j) * prm.nx + i]) * prm.inv_dz;\n"
        "  rhs[(k * prm.ny + j) * prm.nx + i] = -(prm.rho / prm.dt) * div;\n"
        "}\n\n"
        'extern "C" __global__ void rbgs_pressure_3d(\n'
        "    float* __restrict__ p,\n"
        "    const float* __restrict__ rhs,\n"
        "    FluidParams prm,\n"
        "    uint32_t color) {\n"
        "  uint32_t i = blockIdx.x * blockDim.x + threadIdx.x;\n"
        "  uint32_t j = blockIdx.y * blockDim.y + threadIdx.y;\n"
        "  uint32_t k = blockIdx.z * blockDim.z + threadIdx.z;\n"
        "  if (i >= prm.nx || j >= prm.ny || k >= prm.nz) return;\n"
        "  if (((i + j + k) & 1u) != color) return;\n"
        "  uint32_t sxy = prm.nx * prm.ny;\n"
        "  uint32_t idx = k * sxy + j * prm.nx + i;\n"
        "  float inv_dx2 = prm.inv_dx * prm.inv_dx;\n"
        "  float inv_dy2 = prm.inv_dy * prm.inv_dy;\n"
        "  float inv_dz2 = prm.inv_dz * prm.inv_dz;\n"
        "  float d = 0.0f, nb = 0.0f;\n"
        "  if (i > 0u) { nb += p[idx - 1u] * inv_dx2; d += inv_dx2; }\n"
        "  if (i + 1u < prm.nx) { nb += p[idx + 1u] * inv_dx2; d += inv_dx2; }\n"
        "  if (j > 0u) { nb += p[idx - prm.nx] * inv_dy2; d += inv_dy2; }\n"
        "  if (j + 1u < prm.ny) { nb += p[idx + prm.nx] * inv_dy2; d += inv_dy2; }\n"
        "  if (k > 0u) { nb += p[idx - sxy] * inv_dz2; d += inv_dz2; }\n"
        "  if (k + 1u < prm.nz) { nb += p[idx + sxy] * inv_dz2; d += inv_dz2; }\n"
        "  float p_gs = (rhs[idx] + nb) / d;\n"
        "  p[idx] = (1.0f - prm.omega) * p[idx] + prm.omega * p_gs;\n"
        "}\n"
    )


def emit_wgsl_kernel_3d(kind: str = "acoustic_fdtd_3d") -> str:
    """Emit portable WebGPU Shading Language (`.wgsl`) compute shader text."""
    spec = _validate_emitter_kind(kind)
    wx, wy, wz = spec["workgroup"]
    header = (
        f"// Portable WebGPU WGSL compute shader: {spec['entry']}\n"
        f"// {spec['description']}\n\n"
    )
    if kind == "acoustic_fdtd_3d":
        return header + (
            "struct AcousticParams {\n"
            "  nx: u32,\n"
            "  ny: u32,\n"
            "  nz: u32,\n"
            "  coeff: f32,\n"
            "};\n\n"
            "@group(0) @binding(0) var<storage, read> p_curr: array<f32>;\n"
            "@group(0) @binding(1) var<storage, read_write> p_prev_out: array<f32>;\n"
            "@group(0) @binding(2) var<uniform> prm: AcousticParams;\n\n"
            f"@compute @workgroup_size({wx}, {wy}, {wz})\n"
            "fn acoustic_fdtd_step_3d(@builtin(global_invocation_id) gid: vec3<u32>) {\n"
            "  if (gid.x >= prm.nx || gid.y >= prm.ny || gid.z >= prm.nz) { return; }\n"
            "  let i = gid.x;\n"
            "  let j = gid.y;\n"
            "  let k = gid.z;\n"
            "  let sxy = prm.nx * prm.ny;\n"
            "  let idx = k * sxy + j * prm.nx + i;\n"
            "  let im = select(0u, i - 1u, i > 0u);\n"
            "  let ip = select(prm.nx - 1u, i + 1u, i + 1u < prm.nx);\n"
            "  let jm = select(0u, j - 1u, j > 0u);\n"
            "  let jp = select(prm.ny - 1u, j + 1u, j + 1u < prm.ny);\n"
            "  let km = select(0u, k - 1u, k > 0u);\n"
            "  let kp = select(prm.nz - 1u, k + 1u, k + 1u < prm.nz);\n"
            "  let pc = p_curr[idx];\n"
            "  let lap = p_curr[k * sxy + j * prm.nx + im]\n"
            "          + p_curr[k * sxy + j * prm.nx + ip]\n"
            "          + p_curr[k * sxy + jm * prm.nx + i]\n"
            "          + p_curr[k * sxy + jp * prm.nx + i]\n"
            "          + p_curr[km * sxy + j * prm.nx + i]\n"
            "          + p_curr[kp * sxy + j * prm.nx + i]\n"
            "          - 6.0 * pc;\n"
            "  p_prev_out[idx] = 2.0 * pc - p_prev_out[idx] + prm.coeff * lap;\n"
            "}\n"
        )
    if kind == "csr_spmv":
        return header + (
            "struct SpMVParams {\n"
            "  n: u32,\n"
            "};\n\n"
            "@group(0) @binding(0) var<storage, read> row_ptr: array<u32>;\n"
            "@group(0) @binding(1) var<storage, read> col_idx: array<u32>;\n"
            "@group(0) @binding(2) var<storage, read> values: array<f32>;\n"
            "@group(0) @binding(3) var<storage, read> x: array<f32>;\n"
            "@group(0) @binding(4) var<storage, read_write> y: array<f32>;\n"
            "@group(0) @binding(5) var<uniform> prm: SpMVParams;\n\n"
            f"@compute @workgroup_size({wx}, {wy}, {wz})\n"
            "fn csr_spmv_f32(@builtin(global_invocation_id) gid: vec3<u32>) {\n"
            "  let row = gid.x;\n"
            "  if (row >= prm.n) { return; }\n"
            "  let start = row_ptr[row];\n"
            "  let end = row_ptr[row + 1u];\n"
            "  var acc: f32 = 0.0;\n"
            "  for (var k: u32 = start; k < end; k = k + 1u) {\n"
            "    acc = fma(values[k], x[col_idx[k]], acc);\n"
            "  }\n"
            "  y[row] = acc;\n"
            "}\n"
        )
    # fluid_mac_3d
    return header + (
        "struct FluidParams {\n"
        "  nx: u32,\n"
        "  ny: u32,\n"
        "  nz: u32,\n"
        "  color: u32,\n"
        "  inv_dx: f32,\n"
        "  inv_dy: f32,\n"
        "  inv_dz: f32,\n"
        "  omega: f32,\n"
        "};\n\n"
        "@group(0) @binding(0) var<storage, read_write> p: array<f32>;\n"
        "@group(0) @binding(1) var<storage, read> rhs: array<f32>;\n"
        "@group(0) @binding(2) var<uniform> prm: FluidParams;\n\n"
        f"@compute @workgroup_size({wx}, {wy}, {wz})\n"
        "fn rbgs_pressure_3d(@builtin(global_invocation_id) gid: vec3<u32>) {\n"
        "  if (gid.x >= prm.nx || gid.y >= prm.ny || gid.z >= prm.nz) { return; }\n"
        "  let i = gid.x;\n"
        "  let j = gid.y;\n"
        "  let k = gid.z;\n"
        "  if (((i + j + k) & 1u) != prm.color) { return; }\n"
        "  let sxy = prm.nx * prm.ny;\n"
        "  let idx = k * sxy + j * prm.nx + i;\n"
        "  let inv_dx2 = prm.inv_dx * prm.inv_dx;\n"
        "  let inv_dy2 = prm.inv_dy * prm.inv_dy;\n"
        "  let inv_dz2 = prm.inv_dz * prm.inv_dz;\n"
        "  var d: f32 = 0.0;\n"
        "  var nb: f32 = 0.0;\n"
        "  if (i > 0u) { nb += p[idx - 1u] * inv_dx2; d += inv_dx2; }\n"
        "  if (i + 1u < prm.nx) { nb += p[idx + 1u] * inv_dx2; d += inv_dx2; }\n"
        "  if (j > 0u) { nb += p[idx - prm.nx] * inv_dy2; d += inv_dy2; }\n"
        "  if (j + 1u < prm.ny) { nb += p[idx + prm.nx] * inv_dy2; d += inv_dy2; }\n"
        "  if (k > 0u) { nb += p[idx - sxy] * inv_dz2; d += inv_dz2; }\n"
        "  if (k + 1u < prm.nz) { nb += p[idx + sxy] * inv_dz2; d += inv_dz2; }\n"
        "  let p_gs = (rhs[idx] + nb) / d;\n"
        "  p[idx] = (1.0 - prm.omega) * p[idx] + prm.omega * p_gs;\n"
        "}\n"
    )


__all__ = [
    "MAX_GRID_CELLS",
    "SUPPORTED_EMITTER_KINDS",
    "detect_metal_gpu",
    "emit_cuda_kernel_3d",
    "emit_wgsl_kernel_3d",
    "run_metal_acoustic_fdtd_3d",
    "run_metal_csr_spmv_pcg",
    "run_metal_fluid_mac_3d",
    "run_metal_path_tracer",
]
