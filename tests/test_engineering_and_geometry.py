"""Tests for Milestone D: CSG/SDF/STL geometry, C99/WGSL emitters, optimize, UQ, certify, grade, and pilot packs."""

from __future__ import annotations

import json
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import physics_engine as pe


OSC_SCENE = """scene "Harmonic Oscillator"
  no_evidence "unit test oscillator"
tier 10
let k = 4 N/m
let mass0 = 1 kg
axes 2
step 0.02 s
theory newtonian
coordinate q
  start 1 m
  rate 0 m/s
body Bob
  mass mass0
  place = (q, 0 m)
potential spring = 1 / 2 * k * q^2
stop at 2 s
ask final_x = Bob.x
"""


def test_sdf_csg_airfoil_baffle_and_acoustic_mask():
    airfoil = pe.AirfoilSDF(0.2, 0.5, chord=0.4, thickness=0.12, angle_deg=8.0)
    baffle = pe.BaffleSDF(0.65, 0.25, 0.72, 0.75, thickness=0.06)
    circle = pe.CircleSDF(0.4, 0.5, 0.1)
    cut = pe.SubtractSDF(pe.BoxSDF(0.1, 0.1, 0.9, 0.9), circle)
    combo = pe.UnionSDF(airfoil, baffle)
    assert airfoil.contains(0.35, 0.5)
    assert not airfoil.contains(0.05, 0.1)
    assert baffle.contains(0.68, 0.5)
    assert not cut.contains(0.4, 0.5)
    ac = pe.AcousticWave2D(24, 24, 1.0, 1.0, sound_speed=343.0, boundary="rigid")
    marked = ac.apply_sdf(combo)
    assert marked > 5
    normals = pe.sdf_normals_2d(circle, 16, 16, 1.0, 1.0)
    assert len(normals) == 256


def test_ascii_and_binary_stl_voxelization():
    ascii_stl = """solid tri
facet normal 0 0 1
  outer loop
    vertex 0.2 0.2 0.0
    vertex 0.8 0.2 0.0
    vertex 0.5 0.8 0.0
  endloop
endfacet
endsolid tri
"""
    tris_a = pe.load_stl_triangles(ascii_stl.encode("utf-8"))
    assert len(tris_a) == 1
    mask_a = pe.voxelize_stl_2d(tris_a, 16, 16, 1.0, 1.0)
    assert sum(mask_a) > 10

    header = b"binary test" + b"\x00" * (80 - len(b"binary test"))
    bin_stl = header + struct.pack("<I", 1) + struct.pack(
        "<12fH", 0.0, 0.0, 1.0, 0.2, 0.2, 0.0, 0.8, 0.2, 0.0, 0.5, 0.8, 0.0, 0
    )
    tris_b = pe.load_stl_triangles(bin_stl)
    assert len(tris_b) == 1
    assert sum(pe.voxelize_stl_2d(tris_b, 16, 16, 1.0, 1.0)) == sum(mask_a)


def test_c99_and_wgsl_emit_targets():
    src = (ROOT / "worlds" / "general" / "canonical" / "ROD_PENDULUM.scene").read_text(encoding="utf-8")
    c_res = pe.emit_scene(src, file="ROD_PENDULUM.scene", target="c")
    assert c_res.ok, c_res.reason
    assert "pe_step" in c_res.source_code and "nextafter" in c_res.source_code
    cc = shutil.which("cc")
    if cc:
        with tempfile.NamedTemporaryFile(suffix=".c", mode="w", delete=False) as tf:
            tf.write(c_res.source_code)
            c_path = tf.name
        chk = subprocess.run([cc, "-std=c99", "-fsyntax-only", c_path], capture_output=True, text=True)
        Path(c_path).unlink(missing_ok=True)
        assert chk.returncode == 0, chk.stderr

    w_res = pe.emit_scene(src, file="ROD_PENDULUM.scene", target="wgsl")
    assert w_res.ok, w_res.reason
    assert "@compute @workgroup_size(64)" in w_res.source_code


def test_optimize_uq_certify_and_grade_workflows():
    opt = pe.optimize_scene(
        OSC_SCENE,
        params={"k": (4.0, 1.0, 12.0)},
        target_answer="final_x",
        objective="match",
        target_value=0.0,
        max_evals=16,
    )
    assert opt["ok"] and opt["best_value"] is not None

    uq = pe.uq_scene(OSC_SCENE, uncertain_params={"k": (4.0, 0.4)}, samples=8, seed=7)
    assert uq["ok"] and uq["samples_succeeded"] == 8
    assert "final_x" in uq["answers"]
    assert uq["answers"]["final_x"]["std"] > 0.0

    cert = pe.certify_scene(OSC_SCENE, file="osc.scene")
    assert cert["verdict"] == "CERTIFIED"
    assert len(cert["source_sha256"]) == 64

    lab_dir = ROOT / "worlds" / "library" / "university_lab"
    sub = (lab_dir / "LAB01_PENDULUM_SUBMISSION.scene").read_text(encoding="utf-8")
    rubric = json.loads((lab_dir / "lab01_rubric.json").read_text(encoding="utf-8"))
    graded_ok = pe.grade_submission(sub, rubric, file="LAB01.scene")
    assert graded_ok["passed"] and graded_ok["score"] == 100.0, graded_ok

    bad_sub = sub.replace("let k = 4 N/m", "let k = 25 N/m")
    graded_bad = pe.grade_submission(bad_sub, rubric, file="BAD.scene")
    assert graded_bad["score"] < 100.0 and graded_bad["feedback"]


def test_all_pilot_pack_scenes_run_cleanly():
    pilot_files = [
        p
        for p in sorted((ROOT / "worlds" / "library" / "university_lab").rglob("*.scene"))
    ]
    for path in sorted((ROOT / "worlds" / "library").glob("*.scene"))[:12]:
        pilot_files.append(path)
    assert pilot_files
    for path in pilot_files:
        res = pe.run_file(path)
        assert res.ok, f"{path}: {res.diagnostics}"


def test_scene_material_and_obstacle_sdf_ergonomics():
    src = """scene "Material and SDF Ergonomics"
  no_evidence "unit test material lookup and SDF obstacle masking"
tier 10
axes 2
step 0.000005 s
acoustic_box Tank
  nx 16
  ny 16
  length 1.0
  material water
  obstacle_sdf "circle 0.5 0.5 0.16"
fluid_box Flow
  nx 16
  ny 16
  length 1.0
  material water
  obstacle_sdf "airfoil 0.25 0.5 0.35 0.12 6.0"
maxwell_fdtd Lens
  nx 16
  ny 16
  length 1.0
  material fused_silica
  obstacle_sdf "box 0.4 0.4 0.6 0.6"
elastic_solid Bar
  nx 16
  ny 16
  length 1.0
  material aluminum
  obstacle_sdf "baffle 0.3 0.3 0.7 0.7 0.08"
stop at 0.00001 s
ask tank_e = Tank.energy
ask flow_e = Flow.energy
ask lens_e = Lens.energy
ask bar_cp = Bar.p_speed
"""
    res = pe.run_scene(src, file="mat_sdf.scene")
    assert res.ok, res.report
    by_name = {a["name"]: a["value"]["value"] for a in res.answers}
    assert 6000.0 < by_name["bar_cp"] < 6300.0
    assert by_name["tank_e"] > 0.0 and by_name["lens_e"] > 0.0

    bad_mat = src.replace("material water", "material unobtanium", 1)
    bad_res = pe.compile_scene(bad_mat, file="bad_mat.scene")
    assert not bad_res.ok and "unknown material" in bad_res.report


def test_compile_to_binary_bundle_app_and_benchmark():
    rod_path = ROOT / "worlds" / "general" / "canonical" / "ROD_PENDULUM.scene"
    rod_src = rod_path.read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        if shutil.which("cc"):
            bin_path = tmp / "rod_native"
            comp = pe.compile_to_binary(rod_src, bin_path, opt_level=3, file=str(rod_path))
            assert comp["ok"], comp
            assert bin_path.is_file() and comp["binary_bytes"] > 1024
            run = subprocess.run([str(bin_path)], capture_output=True, text=True, timeout=15)
            assert run.returncode == 0 and "final state[0]=[" in run.stdout

        pyz_path = tmp / "osc_app.pyz"
        bundled = pe.bundle_scene_app(OSC_SCENE, pyz_path, file="osc.scene")
        assert bundled["ok"] and pyz_path.is_file() and bundled["files_bundled"] > 100
        run_pyz = subprocess.run(
            [sys.executable, str(pyz_path), "--json"],
            cwd=td,
            env={"PATH": ""},
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert run_pyz.returncode == 0, run_pyz.stderr + run_pyz.stdout
        payload = json.loads(run_pyz.stdout)
        assert payload["ok"] is True and len(payload["answers"]) == 1

    bench = pe.benchmark_solvers()
    assert bench["ok"] is True and len(bench["benchmarks"]) == 5
    if shutil.which("cc"):
        assert bench["c99_vs_python_speedup"] is not None and bench["c99_vs_python_speedup"] > 5.0
