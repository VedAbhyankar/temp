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
        (
            "acoustic_box Room\n  nx 16\n  ny 16\n  sound_speed 343.0\n  length 1.0",
            "acoustic-fdtd-mpi",
        ),
        ("fluid_box Cav\n  nx 16\n  ny 16\n  viscosity 0.01\n  lid_speed 1.0", "fluid-chorin-mpi"),
        ("maxwell_fdtd Wave\n  nx 16\n  ny 16\n  nz 1\n  eps_r 2.0", "maxwell-yee-mpi"),
        (
            "elastic_solid Slab\n  nx 16\n  ny 16\n  density 2700.0\n  lame_lambda 5.0e10\n  lame_mu 2.6e10",
            "elastic-ps-mpi",
        ),
    ],
)
def test_emit_c_mpi_all_pde_kinds(
    block: str, marker: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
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
    obj_path = pe.export_obj_mesh(
        mesh.nodes, mesh.triangles, tmp_path / "plate.obj", z_values=z_vals
    )
    obj_lines = obj_path.read_text(encoding="utf-8").splitlines()
    v_lines = [ln for ln in obj_lines if ln.startswith("v ")]
    f_lines = [ln for ln in obj_lines if ln.startswith("f ")]
    assert len(v_lines) == len(mesh.nodes)
    assert len(f_lines) == len(mesh.triangles)
    assert all(min(int(tok) for tok in ln.split()[1:]) >= 1 for ln in f_lines)

    # Particle/body USD export
    pend_src = Path("worlds/general/PENDULUM.scene").read_text(encoding="utf-8")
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
        nx=nx,
        ny=ny,
        Lx=1.0,
        Ly=1.0,
        nu=nu_5000,
        boundary="periodic",
        u=list(u_init),
        v=list(v_init),
        smagorinsky_cs=0.0,
    )
    les = FluidProjection2D(
        nx=nx,
        ny=ny,
        Lx=1.0,
        Ly=1.0,
        nu=nu_5000,
        boundary="periodic",
        u=list(u_init),
        v=list(v_init),
        smagorinsky_cs=0.17,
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
    src_path = Path("worlds/general/EMERGENT_TWO_FIELD_THREE_BODY_CHAOS.scene")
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
    f_bundle = pe.solve_and_bundle(
        fem_src, out_fem, file="fem_bundle.scene", video=False, verbose=True
    )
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


def test_principles_all_solvers_and_emergent_worlds(tmp_path: Path) -> None:
    fem_src = """
scene "FEM Poisson Principles"
tier 10
axes 2
step 0.05 s
stop at 0.05 s
fem_domain Plate
  nx 6
  ny 6
  length 1.0
  diffusivity 1.0
  mode poisson
  obstacle_sdf "circle 0.5 0.5 0.14"
ask pk = Plate.peak
"""
    fluid_src = """
scene "Fluid Principles"
tier 10
axes 2
step 0.01 s
stop at 0.05 s
fluid_box Cavity
  nx 16
  ny 16
  viscosity 0.02
  lid_speed 1.0
  obstacle_sdf "circle 0.5 0.5 0.12"
ask ke = Cavity.energy
"""
    acoustic_src = """
scene "Acoustic Principles"
tier 10
axes 2
step 5.0e-5 s
stop at 1.0e-3 s
acoustic_box Hall
  nx 18
  ny 18
  sound_speed 343.0
  length 1.0
  amplitude 1.5
  boundary rigid
microphone Mic
  target Hall
  x 0.65
  y 0.5
  sample_rate 44100
ask pk = Mic.peak_pressure
"""
    for label, src in (
        ("fem.scene", fem_src),
        ("fluid.scene", fluid_src),
        ("acoustic.scene", acoustic_src),
    ):
        princ = pe.inspect_principles(src, file=label)
        assert princ.ok, (label, princ.reason)
        assert "holds no variational" not in princ.text
        assert len(princ.assumptions) >= 3, (label, princ.assumptions)

    # V&V certificate HTML includes real registered assumptions & clean convergence note
    cert_html = tmp_path / "vv20.html"
    cert = pe.certify_scene(acoustic_src, file="acoustic.scene", report_path=cert_html)
    assert cert["verdict"] == "CERTIFIED", cert
    assert len(cert["assumptions"]) >= 3
    html_txt = cert_html.read_text(encoding="utf-8")
    assert "None logged" not in html_txt
    assert "Governing Formulation" in html_txt

    # Bundle video_input.json contains fem_mesh / field_anim with solid_mask + real MP4
    fb = pe.solve_and_bundle(
        fem_src, tmp_path / "fem_b", file="fem.scene", video=True, fps=12, size="320x180"
    )
    assert fb["ok"], fb
    import json

    vin_fem = json.loads((tmp_path / "fem_b" / "video_input.json").read_text(encoding="utf-8"))
    assert vin_fem["fem_mesh"] is not None
    assert len(vin_fem["fem_mesh"]["triangles"]) > 10
    assert (tmp_path / "fem_b" / "film.mp4").is_file()
    assert (tmp_path / "fem_b" / "film.mp4").stat().st_size > 1000

    flb = pe.solve_and_bundle(
        fluid_src, tmp_path / "fluid_b", file="fluid.scene", video=True, fps=12, size="320x180"
    )
    assert flb["ok"], flb
    vin_fl = json.loads((tmp_path / "fluid_b" / "video_input.json").read_text(encoding="utf-8"))
    assert vin_fl["field_anim"] is not None
    assert vin_fl["field_anim"]["solid_mask"] is not None
    assert sum(vin_fl["field_anim"]["solid_mask"]) > 0
    assert (tmp_path / "fluid_b" / "film.mp4").is_file()
    assert (tmp_path / "fluid_b" / "film.mp4").stat().st_size > 1000

    # All 6 EMERGENT_*.scene worlds compile, run, pass phase_svg and inspect_principles
    for wpath in (
        "worlds/general/EMERGENT_TWO_FIELD_THREE_BODY_CHAOS.scene",
        "worlds/general/EMERGENT_GRAY_SCOTT_TURING_2D.scene",
        "worlds/general/EMERGENT_NONLINEAR_KINK_BREATHER_SCATTERING.scene",
        "worlds/general/EMERGENT_VIBRO_ELASTIC_ACOUSTIC_CAVITY.scene",
        "worlds/general/EMERGENT_MAXWELL_DRUDE_PHOTONIC_RESONATOR.scene",
        "worlds/general/EMERGENT_THREE_BODY_GRAVITATIONAL_CHOREOGRAPHY.scene",
    ):
        p = Path(wpath)
        wsrc = p.read_text(encoding="utf-8")
        princ_w = pe.inspect_principles(wsrc, file=str(p), folder=p.parent)
        assert princ_w.ok, (wpath, princ_w.reason)
        assert "holds no variational" not in princ_w.text
        assert len(princ_w.assumptions) >= 3
        ph = pe.phase_svg(wsrc, file=str(p), folder=p.parent)
        assert ph["ok"] and ph["panels"] >= 1, (wpath, ph)


def test_acoustic_rigid_eigenmode_and_c99_step_parity() -> None:
    import math
    import shutil

    from simulation.api import sdk
    from simulation.language.codegen import pde_c_emitter
    from simulation.solvers.acoustics import AcousticWave2D

    # 1. Exact step count matches Scene loop without round-down off-by-one drift
    assert pde_c_emitter.exact_step_count(0.005, 1.5e-5) == 334

    # 2. Rigid-wall 24x24 (1,0) cavity eigenfrequency agrees to < 1% (0.057% measured)
    w = AcousticWave2D(24, 24, 1.0, 1.0, sound_speed=343.0, boundary="rigid", damping=0.0)
    for j in range(w.ny):
        for i in range(w.nx):
            w.p[j * w.nx + i] = math.cos(math.pi * (i + 0.5) / w.nx)
    w.add_probe("m", 0.05, 0.5)
    dt = 0.45 * w.dx / 343.0
    w.step(dt, steps=int(0.025 / dt))
    ts, ps = w.probe_history("m")
    zcs = [
        ts[k] + (ts[k + 1] - ts[k]) * abs(ps[k]) / (abs(ps[k]) + abs(ps[k + 1]))
        for k in range(len(ps) - 1)
        if ps[k] * ps[k + 1] < 0
    ]
    assert len(zcs) >= 4
    f_num = 1.0 / (2.0 * (zcs[-1] - zcs[0]) / (len(zcs) - 1))
    f_exact = 343.0 / 2.0
    assert abs(f_num - f_exact) / f_exact < 0.01

    # 3. sdk.run_scene(..., backend="c99") matches reference to < 1e-11 on acoustic_box
    if shutil.which("cc") or shutil.which("clang") or shutil.which("gcc"):
        sc = """
scene "Acoustic C99 Parity"
tier 10
axes 2
step 1.5e-5 s
stop at 0.005 s
acoustic_box Room
  nx 32
  ny 32
  length 1.0
  sound_speed 343.0
  boundary rigid
  damping 10.0
  obstacle_sdf "baffle 0.5 0.0 0.5 0.6 0.05"
ask e = Room.energy
"""
        r_ref = sdk.run_scene(sc, backend="reference")
        r_c = sdk.run_scene(sc, backend="c99")
        assert r_ref.ok and r_c.ok
        assert r_ref.steps == r_c.steps == 334
        e_ref = r_ref.answers[0]["value"]
        if isinstance(e_ref, dict):
            e_ref = e_ref["value"]
        e_c = r_c.observables["energy"]["value"]
        assert abs(e_ref - e_c) / max(1e-12, abs(e_ref)) < 1e-11


def test_staggered_mac_fluid_c99_parity_and_general_watch_events() -> None:
    import shutil

    from simulation.api import sdk

    # 1. Staggered MAC RK2 + Jacobi-PCG C99 fluid matches Python reference to < 1e-12
    if shutil.which("cc") or shutil.which("clang") or shutil.which("gcc"):
        fluid_sc = """
scene "Fluid MAC C99 Parity"
tier 10
axes 2
step 0.01 s
stop at 0.2 s
fluid_box Cavity
  nx 16
  ny 16
  length 1.0
  viscosity 0.01
  lid_speed 1.0
ask ke = Cavity.energy
"""
        r_ref = sdk.run_scene(fluid_sc, backend="reference")
        r_c = sdk.run_scene(fluid_sc, backend="c99")
        assert r_ref.ok and r_c.ok
        ke_ref = r_ref.answers[0]["value"]
        if isinstance(ke_ref, dict):
            ke_ref = ke_ref["value"]
        ke_c = r_c.observables["energy"]["value"]
        assert abs(ke_ref - ke_c) / max(1e-12, abs(ke_ref)) < 1e-12

    # 2. Consolidated complex emergent event-solved worlds (exercises watch_general + stop when)
    p_vib = Path("worlds/general/EMERGENT_COUPLED_VIBRO_ACOUSTIC_EVENT.scene")
    rv = sdk.run_scene(p_vib.read_text(encoding="utf-8"), file=str(p_vib), folder=p_vib.parent)
    assert rv.ok and rv.stopped and rv.stop == "stop when arrival"
    assert rv.steps > 100
    t_v = rv.answers[0]["value"]
    if isinstance(t_v, dict):
        t_v = t_v["value"]
    assert 0.002 < t_v < 0.005
    far_pk = rv.answers[4]["value"]
    if isinstance(far_pk, dict):
        far_pk = far_pk["value"]
    assert far_pk >= 0.20

    p_sw = Path("worlds/general/EMERGENT_BENT_SWARM_ESCAPE.scene")
    rc = sdk.compile_scene(p_sw.read_text(encoding="utf-8"), file=str(p_sw), folder=p_sw.parent)
    assert rc.ok, rc.diagnostics


def test_verifier_runtime_nan_blowup_and_uq_small_scale_precision(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from simulation.api import sdk

    valid_src = """
scene "Small Acoustic Energy"
tier 10
axes 2
step 5e-5 s
stop at 2e-4 s
let amp = 1.0
acoustic_box Room
  nx 8
  ny 8
  length 1.0
  sound_speed 343.0
  amplitude amp
ask e = Room.energy
"""

    # 1. uq_scene preserves full precision for ~1e-7 acoustic energies (no round(..., 8) truncation).
    uq = pe.uq_scene(valid_src, uncertain_params={"amp": (1.0, 0.1)}, samples=6, seed=7)
    assert uq["ok"] and uq["samples_succeeded"] == 6
    stats = uq["answers"]["e"]
    assert 1e-8 < stats["mean"] < 1e-6
    assert 1e-9 < stats["std"] < 1e-7
    for key in ("mean", "std", "p05", "p50", "p95"):
        assert stats[key] != round(stats[key], 8), (key, stats[key])

    # 2. score_scene_candidate handles a NaN ValueError in sdk.run_scene without raising.
    from mathematics.core.quantity import Quantity

    def _boom_run(*_args: object, **_kwargs: object) -> None:
        Quantity(float("nan"))

    monkeypatch.setattr(sdk, "run_scene", _boom_run)
    sc_run = pe.score_scene_candidate(valid_src, timeout_s=5.0)
    assert not sc_run.ok
    assert sc_run.reward == 0.0
    assert not sc_run.ran_ok
    assert "nan" in sc_run.summary and "A0.2" in sc_run.summary
    assert any(d["code"] == "RUNTIME" and "nan" in d["message"] for d in sc_run.diagnostics)
    assert any(
        r["stage"] == "run" and r["code"] == "RUNTIME" and "nan" in r["message"]
        for r in sc_run.repair_feedback
    )

    # 3. score_scene_candidate also handles a NaN ValueError in sdk.inspect_principles.
    monkeypatch.undo()

    def _boom_principles(*_args: object, **_kwargs: object) -> None:
        Quantity(float("nan"))

    monkeypatch.setattr(sdk, "inspect_principles", _boom_principles)
    sc_pr = pe.score_scene_candidate(valid_src, require_principles=True, timeout_s=5.0)
    assert not sc_pr.ok
    assert sc_pr.reward == 0.0
    assert sc_pr.principles_ok is False
    assert "nan" in sc_pr.summary
    assert any(r["stage"] == "principles" and r["code"] == "RUNTIME" for r in sc_pr.repair_feedback)
