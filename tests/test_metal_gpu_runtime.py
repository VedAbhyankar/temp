"""Tests for the live Apple Metal GPU compute runtime and CUDA/WGSL kernel emitters."""

from __future__ import annotations

import ast
from pathlib import Path
import struct

import pytest

from simulation.language.codegen import metal_gpu_emitter as mgpu
from simulation.solvers.sparse_solvers import SparseCSR

pytestmark = pytest.mark.skipif(
    not mgpu.detect_metal_gpu().get("available", False),
    reason="Apple Metal GPU runtime is unavailable on this host",
)


def test_metal_module_invariants() -> None:
    """Confirm pure-stdlib imports with zero ctypes, numpy, scipy, or threading."""
    src = Path(mgpu.__file__).read_text(encoding="utf-8")
    tree = ast.parse(src)
    banned = {"ctypes", "numpy", "scipy", "threading", "concurrent", "asyncio", "multiprocessing"}
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                found.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom) and node.module:
            found.add(node.module.split(".")[0])
    assert not (found & banned), f"Forbidden imports in metal_gpu_emitter: {found & banned}"


def test_detect_metal_gpu() -> None:
    info = mgpu.detect_metal_gpu(force_refresh=True)
    assert info["available"] is True
    assert isinstance(info["device_name"], str) and len(info["device_name"]) > 0
    assert info["max_threads_per_threadgroup"] >= 256
    assert info["recommended_max_working_set_bytes"] > 0
    assert isinstance(info["unified_memory"], bool)
    assert info["clang_warnings"] == 0


def test_acoustic_fdtd_3d_parity_and_validation() -> None:
    res = mgpu.run_metal_acoustic_fdtd_3d(24, 24, 24, 40)
    assert res["all_finite"] is True
    assert res["clang_warnings"] == 0
    assert res["max_rel_err"] is not None
    assert res["max_rel_err"] < 5e-5
    assert res["gpu_kernel_ms"] > 0.0
    assert res["cpu_ref_ms"] > 0.0
    assert res["mcell_steps_per_s"] > 0.0
    assert res["speedup"] > 1.0

    with pytest.raises(ValueError, match="CFL"):
        mgpu.run_metal_acoustic_fdtd_3d(8, 8, 8, 2, c=343.0, dx=0.05, dt=1.0)
    with pytest.raises(ValueError, match="cap"):
        mgpu.run_metal_acoustic_fdtd_3d(65, 65, 65, 1)


def test_acoustic_fdtd_3d_benchmark_64_cubed() -> None:
    res = mgpu.run_metal_acoustic_fdtd_3d(64, 64, 64, 100)
    assert res["all_finite"] is True
    assert res["clang_warnings"] == 0
    assert res["gpu_kernel_ms"] > 0.0
    assert res["cpu_ref_ms"] > 0.0
    assert res["mcell_steps_per_s"] > 0.0
    assert res["speedup"] > 1.0


def test_csr_spmv_pcg_parity() -> None:
    csr = SparseCSR.gallery_poisson_3d(10, 10, 10)
    rhs = [1.0 + 0.02 * (i % 9) for i in range(csr.nrows)]
    res = mgpu.run_metal_csr_spmv_pcg(csr, rhs, tol=1e-6, max_iters=500)
    assert res["clang_warnings"] == 0
    assert res["all_finite"] is True
    assert res["converged"] is True
    assert res["iterations"] > 0
    assert res["rel_res"] < 1e-5
    assert res["max_diff"] < 1e-4


def test_fluid_mac_3d_parity() -> None:
    res = mgpu.run_metal_fluid_mac_3d(8, 8, 8, 5, nu=0.05, u_lid=1.0)
    assert res["clang_warnings"] == 0
    assert res["all_finite"] is True
    assert res["kinetic_energy"] > 0.0
    assert res["max_div"] < 1e-4
    assert res["max_u_diff"] is not None and res["max_u_diff"] < 1e-4
    assert res["max_v_diff"] is not None and res["max_v_diff"] < 1e-4
    assert res["max_w_diff"] is not None and res["max_w_diff"] < 1e-4
    assert res["max_p_diff"] is not None and res["max_p_diff"] < 1e-4


def test_metal_path_tracer_png_output(tmp_path: Path) -> None:
    out_png = tmp_path / "cornell.png"
    res = mgpu.run_metal_path_tracer(width=160, height=120, spp=16, output_png=out_png)
    assert res["clang_warnings"] == 0
    assert out_png.exists()
    data = out_png.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    assert data[12:16] == b"IHDR"
    w, h = struct.unpack(">II", data[16:24])
    assert (w, h) == (160, 120)
    assert 0.25 < res["mean_luma"] < 0.90
    assert res["max_rgb"] > 200
    assert res["primary_mrays_per_s"] > 0.0


@pytest.mark.parametrize("kind", mgpu.SUPPORTED_EMITTER_KINDS)
def test_cuda_and_wgsl_emitters(kind: str) -> None:
    cu = mgpu.emit_cuda_kernel_3d(kind=kind)
    assert 'extern "C" __global__ void' in cu
    assert "blockIdx." in cu and "threadIdx." in cu

    wgsl = mgpu.emit_wgsl_kernel_3d(kind=kind)
    assert "@compute @workgroup_size(" in wgsl
    assert "@group(0) @binding(0)" in wgsl
    assert "@builtin(global_invocation_id)" in wgsl

    with pytest.raises(ValueError, match="Unsupported"):
        mgpu.emit_cuda_kernel_3d(kind="unknown_kernel")
    with pytest.raises(ValueError, match="Unsupported"):
        mgpu.emit_wgsl_kernel_3d(kind="unknown_kernel")
