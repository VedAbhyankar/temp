"""Regression tests for public benchmark fixes and the reproducible benchmark runner."""

from __future__ import annotations

import json
import math
from pathlib import Path
import struct
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from simulation.language.codegen.mpi_amg_emitter import (
    compile_mpi,
    emit_mpi_poisson_mgpcg_c99,
    run_mpi_executable,
)
from simulation.language.codegen.turbulent_cfd_c_emitter import emit_turbulent_fluid_c
from simulation.solvers.fluid_projection import FluidProjection2D
from tools.bench.public_suite.run_suite import _all_finite, run_suite
from viz.film.path_tracer import Material, PathTracerScene, render_path_traced_c99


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


def _compile_and_run_cfd(source: str, tmp_path: Path, stem: str, args: tuple[str, ...] = ("--dump",)) -> str:
    c_path = tmp_path / f"{stem}.c"
    exe_path = tmp_path / stem
    c_path.write_text(source, encoding="utf-8")
    comp = subprocess.run(
        ["clang", "-O3", "-std=c99", "-Wall", "-Wextra", "-Werror", str(c_path), "-lm", "-o", str(exe_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert comp.returncode == 0, f"{stem} compile failed:\n{comp.stderr}"
    assert comp.stderr.strip() == "", f"{stem} emitted warnings:\n{comp.stderr}"
    run = subprocess.run([str(exe_path), *args], capture_output=True, text=True, check=True)
    return run.stdout


def _parse_cfd_dump(stdout: str) -> dict[str, list[float]]:
    fields: dict[str, list[float]] = {}
    for line in stdout.splitlines():
        if line.startswith(("ELAPSED_MS=", "PROBE ")):
            continue
        parts = line.split()
        if parts:
            fields[parts[0]] = [float(x) for x in parts[1:]]
    return fields


def test_cfd_c99_solid_cylinder_channel_parity(tmp_path: Path) -> None:
    """C99 emitter matches Python FluidProjection2D < 1e-12 with solid cylinder mask and 0 warnings."""
    for model in ("laminar", "smagorinsky_les", "k_epsilon", "k_omega_sst"):
        sim = FluidProjection2D(
            32,
            16,
            Lx=2.0,
            Ly=1.0,
            nu=0.01,
            rho=1.0,
            boundary="channel",
            lid_velocity=1.0,
            turbulence_model=model,
            u=[1.0] * (32 * 16),
            v=[0.0] * (32 * 16),
        )
        solid_count = sim.apply_sdf(_CylinderMask(0.5, 0.5, 0.15))
        assert solid_count > 0
        dt, steps = 0.005, 10
        em = emit_turbulent_fluid_c(sim, dt, steps, name=f"chan_{model}")
        sim.step(dt, steps=steps)
        data = _parse_cfd_dump(_compile_and_run_cfd(em.source_code, tmp_path, f"chan_{model}"))

        for key, py_arr in (
            ("U", sim.u),
            ("V", sim.v),
            ("P", sim.p),
            ("NUT", sim.nu_t),
        ):
            diff = max(abs(a - b) for a, b in zip(py_arr, data[key]))
            assert diff < 1e-12, f"{model} {key} parity diff={diff}"

        # Solid cells must have identically zero velocity.
        for k, is_solid in enumerate(sim.solid or ()):
            if is_solid:
                assert data["U"][k] == 0.0
                assert data["V"][k] == 0.0


def test_cfd_c99_parabolic_inflow_channel_with_obstacle(tmp_path: Path) -> None:
    """Parabolic-inflow channel C99 compiles cleanly with 0 warnings and enforces solid obstacle BCs."""
    nx, ny = 66, 13
    sim = FluidProjection2D(
        nx,
        ny,
        Lx=2.2,
        Ly=0.41,
        nu=1e-3,
        rho=1.0,
        boundary="channel",
        lid_velocity=1.5,
        poisson_tol=1e-9,
    )
    solid_count = sim.apply_sdf(_CylinderMask(0.2, 0.2, 0.05))
    assert solid_count > 0
    em = emit_turbulent_fluid_c(
        sim,
        0.002,
        60,
        name="parabolic_cyl",
        inflow_profile="parabolic",
        u_inlet=1.5,
        nu=1e-3,
    )
    out = _compile_and_run_cfd(em.source_code, tmp_path, "parabolic_cyl")
    data = _parse_cfd_dump(out)
    assert all(math.isfinite(x) for x in data["U"])
    assert all(math.isfinite(x) for x in data["V"])
    assert all(math.isfinite(x) for x in data["P"])
    # Parabolic peak near channel centerline > near wall.
    u_mid = data["U"][(ny // 2) * nx + 0]
    u_wall = data["U"][0]
    assert u_mid > u_wall > 0.0
    for k, is_solid in enumerate(sim.solid or ()):
        if is_solid:
            assert data["U"][k] == 0.0
            assert data["V"][k] == 0.0


def test_live_mpi_poisson_mgpcg_clean_exit_63_and_255(tmp_path: Path) -> None:
    """Live macOS MPICH 4.3.2 exits 0 cleanly across n=1, 2, 4 on 63x63 and 255x255 MGPCG."""
    for n in (63, 255):
        code = emit_mpi_poisson_mgpcg_c99(n, n, tol=1e-13, max_iter=200, coarse_levels=4, decomp="1d")
        src, exe = compile_mpi(code, work_dir=tmp_path, stem=f"poisson_{n}")
        chk_ref = None
        for nprocs in (1, 2, 4):
            res = run_mpi_executable(exe, source_path=src, nprocs=nprocs, timeout=20.0)
            assert res.returncode == 0
            assert float(res.payload["rel_residual"]) < 1e-12
            assert int(res.payload["levels"]) >= 4
            # Ensure fast teardown on repeated launches (no 10s hostname/utun hang).
            if nprocs >= 2:
                assert res.wall_time_s < 2.0, f"slow MPI teardown: {res.wall_time_s:.3f}s"
            chk = float(res.payload["checksum"])
            if chk_ref is None:
                chk_ref = chk
            else:
                rel_chk_diff = abs(chk - chk_ref) / max(1.0, abs(chk_ref))
                assert rel_chk_diff < 1e-12, f"{n}x{n} n={nprocs} checksum drift={rel_chk_diff}"


def test_path_tracer_crease_angle_flat_and_smooth_normals(tmp_path: Path) -> None:
    """Default 35 deg crease angle keeps box faces crisp and curved cylinders/spheres smooth."""
    scene = PathTracerScene(sky_enabled=True, exposure=1.15)
    scene.set_camera((2.4, 2.2, 4.0), (0.0, 0.5, 0.0), fov_deg=40.0)
    flange_m = scene.add_material(Material(kind="lambertian", albedo=(0.58, 0.64, 0.74)))
    cyl_m = scene.add_material(Material(kind="ggx", albedo=(0.82, 0.84, 0.88), roughness=0.25, metallic=0.85))
    ball_m = scene.add_material(Material(kind="lambertian", albedo=(0.78, 0.28, 0.22)))
    scene.add_area_light((2.0, 4.0, 2.0), 2.4, 2.4, (9.0, 8.6, 8.0), facing=(-0.3, -1.0, -0.3))

    # Shared-vertex box (90 deg edges) must split normals cleanly with default crease_angle_deg=35.0.
    bverts = [
        (-1.4, 0.0, -0.7), (0.2, 0.0, -0.7), (0.2, 0.0, 0.7), (-1.4, 0.0, 0.7),
        (-1.4, 0.6, -0.7), (0.2, 0.6, -0.7), (0.2, 0.6, 0.7), (-1.4, 0.6, 0.7),
    ]
    btris = [
        (0, 2, 1), (0, 3, 2),
        (4, 5, 6), (4, 6, 7),
        (0, 1, 5), (0, 5, 4),
        (2, 3, 7), (2, 7, 6),
        (0, 4, 7), (0, 7, 3),
        (1, 2, 6), (1, 6, 5),
    ]
    scene.add_mesh(bverts, btris, flange_m, smooth_normals=True)
    for tri in scene.triangles:
        # Every box face triangle has constant vertex normals equal to its face normal.
        for nrm in (tri.n0, tri.n1, tri.n2):
            assert abs(nrm[0] - tri.face_normal[0]) < 1e-12
            assert abs(nrm[1] - tri.face_normal[1]) < 1e-12
            assert abs(nrm[2] - tri.face_normal[2]) < 1e-12

    # 24-slice cylinder (15 deg between side facets, 90 deg to caps): sides smooth, caps flat.
    start_idx = len(scene.triangles)
    cx, cz, r, cy0, cy1, slices = -0.6, 0.0, 0.4, 0.6, 1.05, 24
    cverts = []
    for y in (cy0, cy1):
        for i in range(slices):
            a = 2.0 * math.pi * i / slices
            cverts.append((cx + r * math.cos(a), y, cz + r * math.sin(a)))
    ib = len(cverts)
    cverts.append((cx, cy0, cz))
    it = len(cverts)
    cverts.append((cx, cy1, cz))
    ctris = []
    for i in range(slices):
        j = (i + 1) % slices
        b0, b1 = i, j
        t0, t1 = slices + i, slices + j
        ctris.append((b0, t0, b1))
        ctris.append((b1, t0, t1))
        ctris.append((ib, b0, b1))
        ctris.append((it, t1, t0))
    scene.add_mesh(cverts, ctris, cyl_m, smooth_normals=True)
    saw_smooth_side = False
    for tri in scene.triangles[start_idx:]:
        if abs(tri.face_normal[1]) > 0.99:
            for nrm in (tri.n0, tri.n1, tri.n2):
                assert abs(nrm[1] - tri.face_normal[1]) < 1e-12
        else:
            # Side vertices are smoothly averaged (normal differs from flat face normal).
            if max(abs(tri.n0[k] - tri.face_normal[k]) for k in range(3)) > 1e-3:
                saw_smooth_side = True
    assert saw_smooth_side, "cylinder side facets should remain smoothly shaded at 35 deg crease angle"

    scene.add_sphere((1.05, 0.5, 0.1), 0.5, ball_m, stacks=12, slices=20)
    out_png = tmp_path / "crease_check.png"
    res = render_path_traced_c99(scene, out_png, width=160, height=120, samples_per_pixel=8, max_depth=4, seed=7)
    assert res["warnings"] == ""
    assert res["mean_luma"] > 5.0
    raw = out_png.read_bytes()
    assert raw[:8] == b"\x89PNG\r\n\x1a\n"
    w, h = struct.unpack(">II", raw[16:24])
    assert (w, h) == (160, 120)


def test_public_suite_runner_smoke_and_manifest(tmp_path: Path) -> None:
    """Smoke run of run_suite.py produces valid manifest.json and results.json with PASS status."""
    assert _all_finite({"a": 1.0, "b": [2.0, 3.0]}) is True
    assert _all_finite({"a": float("nan")}) is False
    assert _all_finite({"a": float("inf")}) is False

    manifest, results = run_suite(
        ["B1", "B3"],
        repeats=2,
        verify_accuracy=True,
        out_dir=tmp_path,
        argv=["--benchmarks", "B1,B3", "--repeats", "2", "--verify-accuracy"],
    )
    m_path = tmp_path / "manifest.json"
    r_path = tmp_path / "results.json"
    assert m_path.is_file() and r_path.is_file()
    m_disk = json.loads(m_path.read_text(encoding="utf-8"))
    r_disk = json.loads(r_path.read_text(encoding="utf-8"))
    assert m_disk == manifest
    assert r_disk == results
    for key in ("hardware", "os", "python", "compilers", "git", "wheel", "env_pins"):
        assert key in m_disk
    assert m_disk["warmup_runs"] == 1
    assert m_disk["timed_repeats"] == 2
    assert r_disk["summary"]["disqualified"] == 0
    assert r_disk["summary"]["passed"] == 2
    for rec in r_disk["benchmarks"]:
        assert rec["status"] == "PASS"
        assert len(rec["channels"]["warm_s"]) == 2
        assert rec["channels"]["cold_s"] > 0.0
        assert rec["channels"]["setup_s"] >= 0.0
        assert rec["peak_rss_bytes"] > 0
        for s_key in ("min_s", "p25_s", "median_s", "p75_s", "max_s"):
            assert s_key in rec["stats"]
