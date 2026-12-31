"""Focused tests for B7 (3D CFD) and B8 (3D Elasticity FEM) in the public benchmark suite."""

from __future__ import annotations

import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.bench.public_suite.run_suite import REGISTRY, run_suite


def test_registry_contains_b1_through_b11() -> None:
    expected = {f"B{i}" for i in range(1, 12)}
    assert expected <= set(REGISTRY.keys())


@pytest.mark.slow
def test_b7_cfd_3d_turbulent_reacting_passes_accuracy_gates(tmp_path: Path) -> None:
    manifest, results = run_suite(
        ["B7"],
        repeats=1,
        verify_accuracy=True,
        out_dir=tmp_path,
        argv=["--benchmarks", "B7", "--repeats", "1", "--verify-accuracy"],
    )
    assert manifest["timed_repeats"] == 1
    assert results["summary"]["disqualified"] == 0
    assert results["summary"]["passed"] == 1
    rec = results["benchmarks"][0]
    assert rec["id"] == "B7"
    assert rec["status"] == "PASS"
    assert rec["failures"] == []
    acc = rec["accuracy"]
    assert acc["fluid_compile_warnings"] == ""
    assert acc["comp_compile_warnings"] == ""
    assert acc["fluid_parity_1t"] < 1e-12
    assert acc["fluid_parity_4t"] < 1e-12
    assert acc["comp_parity_1t"] < 1e-12
    assert acc["comp_parity_4t"] < 1e-12
    assert acc["mass_drift_rel"] < 1e-12
    assert acc["energy_drift_rel"] < 1e-12
    assert acc["sod_l1_error_3d"] < 1e-2
    assert (tmp_path / "manifest.json").is_file()
    assert json.loads((tmp_path / "results.json").read_text(encoding="utf-8")) == results


@pytest.mark.slow
def test_b8_elasticity_fem3d_passes_accuracy_gates(tmp_path: Path) -> None:
    manifest, results = run_suite(
        ["B8"],
        repeats=1,
        verify_accuracy=True,
        out_dir=tmp_path,
        argv=["--benchmarks", "B8", "--repeats", "1", "--verify-accuracy"],
    )
    assert manifest["timed_repeats"] == 1
    assert results["summary"]["disqualified"] == 0
    assert results["summary"]["passed"] == 1
    rec = results["benchmarks"][0]
    assert rec["id"] == "B8"
    assert rec["status"] == "PASS"
    assert rec["failures"] == []
    acc = rec["accuracy"]
    assert acc["compile_rc"] == 0
    assert acc["compile_warnings"] == ""
    assert acc["max_disp_rel_err"] < 1e-11
    assert acc["von_mises_rel_err"] < 1e-11
    assert acc["flange_scf_gross"] > 1.8
    assert acc["parity_rel_diff_1t"] < 1e-12
    assert acc["parity_rel_diff_4t"] < 1e-12
    assert (tmp_path / "manifest.json").is_file()
    assert json.loads((tmp_path / "results.json").read_text(encoding="utf-8")) == results


def test_b7_and_b8_disqualification_checks() -> None:
    b7_prep = REGISTRY["B7"]()
    try:
        bad_b7 = {
            "fluid_compile_warnings": "warning: unused variable",
            "comp_compile_warnings": "",
            "fluid_parity_1t": 1e-10,
            "fluid_parity_4t": 0.0,
            "comp_parity_1t": 0.0,
            "comp_parity_4t": 0.0,
            "mass_drift_rel": 1e-10,
            "energy_drift_rel": 0.0,
            "sod_l1_error_3d": 0.05,
        }
        fails_b7 = b7_prep.check_accuracy(bad_b7)
        assert len(fails_b7) == 4
    finally:
        b7_prep.cleanup()

    b8_prep = REGISTRY["B8"]()
    try:
        bad_b8 = {
            "compile_rc": 0,
            "compile_warnings": "warning: test",
            "rc_1t": 0,
            "rc_4t": 0,
            "max_disp_rel_err": 1e-9,
            "von_mises_rel_err": 1e-9,
            "flange_scf_gross": 1.2,
            "parity_rel_diff_1t": 1e-10,
            "parity_rel_diff_4t": 0.0,
        }
        fails_b8 = b8_prep.check_accuracy(bad_b8)
        assert len(fails_b8) == 5
    finally:
        b8_prep.cleanup()


@pytest.mark.slow
def test_b9_nonlinear_fem3d_passes_accuracy_gates(tmp_path: Path) -> None:
    manifest, results = run_suite(
        ["B9"],
        repeats=1,
        verify_accuracy=True,
        out_dir=tmp_path,
        argv=["--benchmarks", "B9", "--repeats", "1", "--verify-accuracy"],
    )
    assert manifest["timed_repeats"] == 1
    assert results["summary"]["disqualified"] == 0
    rec = results["benchmarks"][0]
    assert rec["status"] == "PASS"
    acc = rec["accuracy"]
    assert acc["p2_patch_err"] < 1e-11
    assert acc["cantilever_timoshenko_err"] < 0.05
    assert acc["neohookean_15pct_err"] < 1e-10
    assert acc["j2_cycle_err"] < 1e-10
    assert acc["coulomb_slip_err"] < 1e-9
    assert acc["c99_compile_warnings"] == ""
    assert acc["c99_parity_rel_diff"] < 1e-11


@pytest.mark.slow
def test_b10_unstructured_fvm3d_passes_accuracy_gates(tmp_path: Path) -> None:
    manifest, results = run_suite(
        ["B10"],
        repeats=1,
        verify_accuracy=True,
        out_dir=tmp_path,
        argv=["--benchmarks", "B10", "--repeats", "1", "--verify-accuracy"],
    )
    assert manifest["timed_repeats"] == 1
    assert results["summary"]["disqualified"] == 0
    rec = results["benchmarks"][0]
    assert rec["status"] == "PASS"
    acc = rec["accuracy"]
    assert acc["closure_err"] < 1e-12
    assert acc["diffusion_patch_err"] < 1e-12
    assert acc["simple_mass_residual"] < 1e-10
    assert acc["hllc_freestream_err"] < 1e-13
    assert acc["mass_drift_rel"] < 1e-13
    assert acc["energy_drift_rel"] < 1e-13
    assert acc["c99_compile_warnings"] == ""
    assert acc["c99_parity_rel_diff"] < 1e-12


@pytest.mark.slow
def test_b11_metal_gpu_live_3d_passes_accuracy_gates(tmp_path: Path) -> None:
    from simulation.language.codegen.metal_gpu_emitter import detect_metal_gpu

    if not detect_metal_gpu().get("available", False):
        pytest.skip("Apple Metal GPU runtime is unavailable on this host")
    manifest, results = run_suite(
        ["B11"],
        repeats=1,
        verify_accuracy=True,
        out_dir=tmp_path,
        argv=["--benchmarks", "B11", "--repeats", "1", "--verify-accuracy"],
    )
    assert manifest["timed_repeats"] == 1
    assert results["summary"]["disqualified"] == 0
    rec = results["benchmarks"][0]
    assert rec["status"] == "PASS"
    acc = rec["accuracy"]
    assert acc["clang_warnings"] == 0
    assert acc["fdtd_24_max_rel_err"] < 5e-5
    assert acc["fdtd_64_mcell_steps_per_s"] > 0.0
    assert acc["spmv_rel_res"] < 1e-5
    assert acc["mac_10_all_finite"] is True
    assert 0.25 < acc["pt_mean_luma"] < 0.90


def test_b9_b10_b11_disqualification_checks() -> None:
    b9_prep = REGISTRY["B9"]()
    try:
        fails_b9 = b9_prep.check_accuracy(
            {
                "p2_patch_err": 1e-9,
                "cantilever_timoshenko_err": 0.1,
                "neohookean_15pct_err": 1e-8,
                "j2_cycle_err": 1e-8,
                "coulomb_slip_err": 1e-7,
                "c99_compile_warnings": "warning: test",
                "c99_parity_rel_diff": 1e-9,
            }
        )
        assert len(fails_b9) == 7
    finally:
        b9_prep.cleanup()

    b10_prep = REGISTRY["B10"]()
    try:
        fails_b10 = b10_prep.check_accuracy(
            {
                "closure_err": 1e-9,
                "diffusion_patch_err": 1e-9,
                "simple_mass_residual": 1e-8,
                "hllc_freestream_err": 1e-10,
                "mass_drift_rel": 1e-10,
                "energy_drift_rel": 1e-10,
                "c99_compile_warnings": "warning: test",
                "c99_parity_rel_diff": 1e-9,
            }
        )
        assert len(fails_b10) == 8
    finally:
        b10_prep.cleanup()

    b11_prep = REGISTRY["B11"]()
    try:
        fails_b11 = b11_prep.check_accuracy(
            {
                "metal_available": True,
                "clang_warnings": 1,
                "fdtd_24_all_finite": True,
                "fdtd_24_max_rel_err": 1e-3,
                "fdtd_64_all_finite": True,
                "fdtd_64_mcell_steps_per_s": 0.0,
                "spmv_converged": True,
                "spmv_rel_res": 1e-3,
                "mac_10_all_finite": True,
                "mac_10_max_div": 1e-2,
                "pt_mean_luma": 0.1,
            }
        )
        assert len(fails_b11) == 6
    finally:
        b11_prep.cleanup()
