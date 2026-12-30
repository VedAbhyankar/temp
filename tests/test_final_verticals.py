"""End-to-end tests for the final commercial completion wave (Phase A)."""

from __future__ import annotations

from pathlib import Path
import time

import pytest

import physics_engine as pe
from simulation.api import cli as world_cli
from simulation.solvers.fem2d import DelaunayMesh2D
from simulation.solvers.fluid_projection import FluidProjection2D


def test_verifier_timeout_guard(tmp_path: Path) -> None:
    slow_scene = """
scene "Slow Run"
tier 10
axes 2
step 1e-4 s
stop at 20.0 s
fluid_box SlowCavity
  nx 24
  ny 24
  viscosity 0.01
  lid_speed 1.0
ask ke = SlowCavity.energy
"""
    t0 = time.perf_counter()
    sc = pe.score_scene_candidate(slow_scene, timeout_s=0.15)
    elapsed = time.perf_counter() - t0
    assert not sc.ok
    assert elapsed < 3.0
    assert any(d["code"] == "TIMEOUT" for d in sc.diagnostics)
    assert any(r["code"] == "TIMEOUT" for r in sc.repair_feedback)

    # Confirm normal SIGALRM handler restoration on a quick valid scene
    fast_scene = """
scene "Quick Check"
tier 10
axes 1
step 0.05 s
stop at 0.2 s
fem_domain Plate
  nx 4
  ny 4
  mode poisson
ask pk = Plate.peak
"""
    ok_sc = pe.score_scene_candidate(fast_scene, timeout_s=5.0)
    assert ok_sc.ok
    assert ok_sc.ran_ok


@pytest.mark.parametrize(
    "block,marker",
    [
        ("acoustic_box Room\n  nx 16\n  ny 16\n  sound_speed 343.0\n  length 1.0", "acoustic-fdtd-mpi"),
        ("fluid_box Cav\n  nx 16\n  ny 16\n  viscosity 0.01\n  lid_speed 1.0", "fluid-chorin-mpi"),
        ("maxwell_fdtd Wave\n  nx 16\n  ny 16\n  nz 1\n  eps_r 2.0", "maxwell-yee-mpi"),
        ("elastic_solid Slab\n  nx 16\n  ny 16\n  density 2700.0\n  lame_lambda 5.0e10\n  lame_mu 2.6e10", "elastic-ps-mpi"),
    ],
)
def test_emit_c_mpi_all_pde_kinds(block: str, marker: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    src = f"""
scene "MPI Test"
tier 10
axes 2
step 1e-4 s
stop at 1e-3 s
{block}
"""
    em = pe.emit_scene(src, target="c-mpi")
    assert em.ok, em.reason
    assert em.backend == "c-mpi"
    assert em.method == marker
    for token in ("#include <mpi.h>", "MPI_Sendrecv", "MPI_Allreduce", "MPI_Finalize"):
        assert token in em.source_code

    p = tmp_path / "mpi_test.scene"
    p.write_text(src, encoding="utf-8")
    rc = world_cli.main(["emit", str(p), "--target", "c-mpi"])
    assert rc == 0
    out = capsys.readouterr().out
    assert "MPI_Sendrecv" in out


def test_native_scene_fem_domain_poisson_and_c99_parity() -> None:
    src = """
scene "FEM Poisson Plate With Hole"
tier 10
axes 2
step 0.05 s
stop at 0.05 s
fem_domain Plate
  nx 8
  ny 8
  length 1.0
  diffusivity 1.0
  mode poisson
  obstacle_sdf "circle 0.5 0.5 0.16"
ask pk = Plate.peak
ask en = Plate.energy
ask nt = Plate.triangles
ask nv = Plate.vertices
ask nb = Plate.boundary_nodes
"""
    res = pe.run_scene(src)
    assert res.ok, res.report
    vals = {a["name"]: float(a["value"]["value"]) for a in res.answers}
    assert vals["pk"] > 0.01
    assert vals["en"] > 0.0
    assert vals["nt"] >= 50
    assert vals["nv"] >= 30
    assert vals["nb"] >= 20

    cmp_r = pe.compare_python_vs_c(src)
    assert cmp_r["ok"], cmp_r.get("reason")
    assert cmp_r["kind"] == "fem_domain"
    assert cmp_r["rel_diff"] < 1e-6, cmp_r


def test_native_scene_fem_domain_heat_and_c99_parity() -> None:
    src = """
scene "FEM Transient Heat"
tier 10
axes 2
step 0.02 s
stop at 0.10 s
fem_domain Slab
  nx 8
  ny 8
  length 1.0
  diffusivity 0.5
  mode heat
ask en = Slab.energy
ask pk = Slab.peak
"""
    res = pe.run_scene(src)
    assert res.ok, res.report
    cmp_r = pe.compare_python_vs_c(src)
    assert cmp_r["ok"], cmp_r.get("reason")
    assert cmp_r["kind"] == "fem_domain"
    assert cmp_r["rel_diff"] < 1e-6, cmp_r


def test_export_obj_and_usda_scene(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    mesh = DelaunayMesh2D.rectangle(5, 5, lx=1.0, ly=1.0)
    z_vals = [x * (1.0 - x) * y * (1.0 - y) for x, y in mesh.nodes]
    obj_path = pe.export_obj_mesh(mesh.nodes, mesh.triangles, tmp_path / "plate.obj", z_values=z_vals)
    obj_lines = obj_path.read_text(encoding="utf-8").splitlines()
    v_lines = [ln for ln in obj_lines if ln.startswith("v ")]
    f_lines = [ln for ln in obj_lines if ln.startswith("f ")]
    assert len(v_lines) == len(mesh.nodes)
    assert len(f_lines) == len(mesh.triangles)
    assert all(min(int(tok) for tok in ln.split()[1:]) >= 1 for ln in f_lines)

    # Particle/body USD export
    pend_src = Path("worlds/action/catalog/pendulum.scene").read_text(encoding="utf-8")
    usd_body = pe.export_usda_scene(pend_src, tmp_path / "pendulum.usda", max_frames=24)
    assert usd_body["ok"], usd_body
    text_body = (tmp_path / "pendulum.usda").read_text(encoding="utf-8")
    assert text_body.startswith("#usda 1.0")
    assert "xformOp:translate.timeSamples" in text_body

    # FEM Mesh USD export via CLI
    fem_scene = tmp_path / "fem_heat.scene"
    fem_scene.write_text(
        """
scene "FEM Heat USD"
tier 10
axes 2
step 0.02 s
stop at 0.08 s
fem_domain Plate
  nx 5
  ny 5
  diffusivity 0.4
  mode heat
ask en = Plate.energy
""",
        encoding="utf-8",
    )
    out_usda = tmp_path / "fem_heat.usda"
    rc = world_cli.main(["export-usd", str(fem_scene), "--out", str(out_usda), "--frames", "12"])
    assert rc == 0
    _ = capsys.readouterr()
    text_fem = out_usda.read_text(encoding="utf-8")
    assert "#usda 1.0" in text_fem
    assert 'def Mesh "Plate"' in text_fem
    assert "points.timeSamples" in text_fem


def test_verify_video_physics_and_conditioning(tmp_path: Path) -> None:
    src = """
scene "Channel Airfoil Conditioning"
tier 10
axes 2
step 0.01 s
stop at 0.05 s
fluid_box Tunnel
  nx 24
  ny 16
  viscosity 0.02
  lid_speed 1.0
  boundary channel
  obstacle_sdf "circle 0.5 0.5 0.14"
ask en = Tunnel.energy
"""
    cond_dir = tmp_path / "cond"
    exp = pe.export_video_conditioning(src, cond_dir, target_frames=6)
    assert exp["ok"], exp

    mp4_cand = Path("artifacts/films/flagships/KARMAN_AIRFOIL_VORTEX_STREET/film.mp4")
    rep = pe.verify_video_physics(cond_dir, mp4_path=mp4_cand if mp4_cand.is_file() else None)
    assert rep["ok"], rep
    assert rep["physics_obedience_score"] == 1.0
    assert rep["checks"]["finite_ok"]
    assert rep["checks"]["normals_unit_ok"]
    assert rep["checks"]["depth_positive_ok"]
    assert rep["checks"]["flow_obstacle_ok"]
    assert rep["checks"]["masks_valid_ok"]
    assert rep["metrics"]["max_normal_unit_err"] < 1e-3
    assert rep["metrics"]["max_obstacle_flow_px"] == 0.0

    # Inject NaN into depth.npy and verify critic catches the violation cleanly
    d_shape, d_vals = pe.load_npy(cond_dir / "depth.npy")
    d_vals[0] = float("nan")
    pe.export_npy(cond_dir / "depth.npy", d_vals, shape=d_shape)
    bad = pe.verify_video_physics(cond_dir)
    assert not bad["ok"]
    assert not bad["checks"]["finite_ok"]
    assert bad["physics_obedience_score"] < 1.0


def test_high_re_smagorinsky_les_vs_laminar() -> None:
    import math

    nx = ny = 24
    nu_5000 = 1.0 / 5000.0
    u_init, v_init = [], []
    for j in range(ny):
        y = (j + 0.5) / ny
        for i in range(nx):
            x = (i + 0.5) / nx
            u_init.append(math.sin(2.0 * math.pi * x) * math.cos(2.0 * math.pi * y))
            v_init.append(-math.cos(2.0 * math.pi * x) * math.sin(2.0 * math.pi * y))
    lam = FluidProjection2D(
        nx=nx, ny=ny, Lx=1.0, Ly=1.0, nu=nu_5000, boundary="periodic",
        u=list(u_init), v=list(v_init), smagorinsky_cs=0.0,
    )
    les = FluidProjection2D(
        nx=nx, ny=ny, Lx=1.0, Ly=1.0, nu=nu_5000, boundary="periodic",
        u=list(u_init), v=list(v_init), smagorinsky_cs=0.17,
    )
    ke0 = lam.kinetic_energy()
    for _ in range(12):
        lam.step(0.01)
        les.step(0.01)
    ke_lam = lam.kinetic_energy()
    ke_les = les.kinetic_energy()
    div_les = les.max_divergence()
    assert 0.0 < ke_les < ke0
    assert 0.0 < ke_lam < ke0
    assert div_les < 1e-4
    # Smagorinsky eddy viscosity adds positive subgrid dissipation in periodic decaying turbulence
    assert ke_les < ke_lam


def test_emergent_two_field_three_body_and_c_bundle(tmp_path: Path) -> None:
    src_path = Path("worlds/frontier/EMERGENT_TWO_FIELD_THREE_BODY_CHAOS.scene")
    src = src_path.read_text(encoding="utf-8")
    out_emergent = tmp_path / "emergent"
    bundle = pe.solve_and_bundle(src, out_emergent, file=str(src_path), video=False, verbose=True)
    assert bundle["ok"], bundle
    assert bundle["phase_panels"] >= 5
    ir_file = out_emergent / "07_emitted_ir.txt"
    assert ir_file.is_file()
    ir_txt = ir_file.read_text(encoding="utf-8")
    assert "FieldWorld" in ir_txt
    assert "add_field_system" in ir_txt
    svg_txt = (out_emergent / "phase.svg").read_text(encoding="utf-8")
    assert "phi field phase" in svg_txt
    assert "psi field phase" in svg_txt
    assert "Resonator y" in svg_txt

    # General PDE/FEM bundles emit real standalone ISO C99 into 07_emitted.c
    fem_src = """
scene "FEM C99 Bundle"
tier 10
axes 2
step 0.05 s
stop at 0.05 s
fem_domain Plate
  nx 5
  ny 5
  length 1.0
  diffusivity 1.0
  mode poisson
ask pk = Plate.peak
"""
    out_fem = tmp_path / "fem_bundle"
    f_bundle = pe.solve_and_bundle(fem_src, out_fem, file="fem_bundle.scene", video=False, verbose=True)
    assert f_bundle["ok"], f_bundle
    c_file = out_fem / "07_emitted.c"
    assert c_file.is_file()
    assert "PES_C99 kind=fem_domain" in c_file.read_text(encoding="utf-8")


def test_scaled_lbfgs_optimize_and_general_solver_sonify(tmp_path: Path) -> None:
    import math
    import struct
    import wave

    from simulation.language import pipeline as lang_pipeline
    from simulation.language.analysis import run as lang_run

    # 1. Scaled [0, 1]^d L-BFGS moves meaningfully on wide-range damping [10, 600]
    muffler_src = """
scene "Scaled Acoustic Optimization"
tier 10
axes 2
step 5.0e-5 s
stop at 0.0025 s
let damp = 120.0
acoustic_box Duct
  nx 20
  ny 14
  length 1.0
  sound_speed 343.0
  amplitude 1.0
  boundary absorbing
  damping damp
microphone Mic
  target Duct
  x 0.72
  y 0.50
  sample_rate 44100
ask peak_p = Mic.peak_pressure
"""
    opt = pe.optimize_scene(
        muffler_src,
        params={"damp": (120.0, 10.0, 600.0)},
        target_answer="peak_p",
        objective="minimize",
        method="bfgs",
        max_evals=16,
    )
    assert opt["ok"], opt
    assert opt["best_value"] < opt["initial_value"] * 0.90, opt
    assert opt["best_params"]["damp"] > 200.0, opt

    # 2. sonify_scene produces non-silent WAV audio for general PDE solver (elastic_solid)
    el_src = """
scene "Elastic Sonification"
tier 10
axes 2
step 4e-6 s
stop at 4e-5 s
elastic_solid Granite
  nx 16
  ny 16
  density 2700.0
  lame_lambda 3.0e10
  lame_mu 2.5e10
"""
    ck = lang_pipeline.check(el_src, file="el_sonify.scene")
    ran = lang_run.run(ck.form)
    assert ran.ok
    wav_path = tmp_path / "elastic.wav"
    pe.sonify_scene(ran.scene, wav_path, duration=0.5, sample_rate=44100, base_freq=110.0)
    with wave.open(str(wav_path), "rb") as wf:
        raw = wf.readframes(wf.getnframes())
    samples = struct.unpack(f"<{len(raw) // 2}h", raw)
    rms = math.sqrt(sum((s / 32767.0) ** 2 for s in samples) / max(1, len(samples)))
    assert rms > 0.05, rms
