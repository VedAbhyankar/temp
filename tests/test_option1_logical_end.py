"""Verification tests for Option 1 Logical-End Code Wave.

Covers:
  1. 2D PDE ISO C99 codegen, binary float64 snapshot export, and Python-vs-C numerical parity & speedup
     across `acoustic_box`, `maxwell_fdtd`, `gpe_field`, and `fluid_box` (`channel` + airfoil SDF).
  2. 3D SDF voxelization (`AcousticWave3D`, `MaxwellFDTD3D`, `ParabolicDishSDF`) and `.scene` `obstacle_stl`.
  3. Bounded L-BFGS quasi-Newton optimizer (`method="bfgs"`) and central-difference `sensitivity_analysis`.
  4. NAFEMS / ASME V&V 20 5-domain verification benchmark pack (`benchmark_solvers(vv20=True)`).
  5. Optional enterprise `PHYSICS_API_TOKEN` auth and `PHYSICS_AUDIT_LOG` JSONL audit trail on `world serve`.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import struct
import sys
import tempfile
import threading
import urllib.error
import urllib.request

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import physics_engine as pe


OSC_SCENE = """scene "BFGS Oscillator"
  no_evidence "unit check"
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
stop at 1.5707963267948966 s
ask x_end = Bob.x
"""


def test_2d_pde_c99_codegen_parity_and_snapshots():
    if not shutil.which("cc"):
        pytest.skip("system C compiler `cc` not installed")
    cases = [
        (
            "acoustic",
            """scene "AC C99"
  no_evidence "parity"
tier 10
axes 2
step 0.00003 s
acoustic_box Room
  nx 32
  ny 32
  sound_speed 343.0
  length 1.0
  boundary rigid
  obstacle_sdf "parabola 0.2 0.5 0.25 0.5 0.04 0.0"
stop at 0.0012 s
ask e = Room.energy
""",
            1e-12,
        ),
        (
            "maxwell",
            """scene "EM C99"
  no_evidence "parity"
tier 10
axes 2
step 0.01 s
maxwell_fdtd Cav
  nx 24
  ny 24
  nz 1
  boundary pec
  obstacle_sdf "circle 0.5 0.5 0.14"
stop at 0.25 s
ask e = Cav.energy
""",
            1e-12,
        ),
        (
            "gpe",
            """scene "GPE C99"
  no_evidence "parity"
tier 10
axes 1
step 0.02 s
gpe_field BEC
  nx 48
  length 10.0
  g 1.0
  trap 0.5
stop at 0.4 s
ask n = BEC.norm
""",
            1e-11,
        ),
        (
            "fluid",
            """scene "CFD C99"
  no_evidence "parity"
tier 10
axes 2
step 0.005 s
fluid_box Tunnel
  nx 20
  ny 20
  viscosity 0.02
  lid_speed 1.0
  boundary channel
  obstacle_sdf "airfoil 0.25 0.5 0.30 0.14 10.0"
stop at 0.08 s
ask e = Tunnel.energy
""",
            0.05,
        ),
    ]
    for label, src, max_rel in cases:
        cmp_r = pe.compare_python_vs_c(src, file=f"{label}.scene")
        assert cmp_r["ok"] and cmp_r["parity_ok"], f"{label}: {cmp_r}"
        assert cmp_r["rel_diff"] <= max_rel, f"{label}: rel_diff={cmp_r['rel_diff']} > {max_rel}"

    # Verify binary float64 snapshot streaming (`PESF`)
    snap = pe.run_pde_c99_snapshots(cases[0][1], target_frames=10, file="acoustic.scene")
    assert snap["ok"] and snap["nx"] == 32 and snap["ny"] == 32
    assert len(snap["frames"]) >= 5 and sum(snap["solid_mask"]) > 10
    assert len(snap["mic_pressures"]) >= 10


def test_3d_sdf_parabola_and_scene_obstacle_stl(tmp_path: Path):
    # 3D SDF obstacles in AcousticWave3D and MaxwellFDTD3D
    sphere = pe.SphereSDF(0.5, 0.5, 0.5, 0.22)
    mask3 = pe.voxelize_sdf_3d(sphere, 10, 10, 10, 1.0, 1.0, 1.0)
    assert sum(mask3) > 10

    ac3 = pe.AcousticWave3D(10, 10, 10, 1.0, 1.0, 1.0, sound_speed=343.0, boundary="rigid")
    assert ac3.apply_sdf(sphere) == sum(mask3)
    ac3.step(0.0001, steps=2)
    assert all(ac3.p[k] == 0.0 for k, flag in enumerate(mask3) if flag)

    mx3 = pe.MaxwellFDTD3D(8, 8, 8, 1.0, 1.0, 1.0, boundary="pec")
    assert mx3.apply_sdf(sphere) > 5
    mx3.set_dipole_pulse(1.0)
    mx3.apply_sdf(sphere)
    mx3.step(0.04, steps=2)
    assert all(mx3.ez[k] == 0.0 for k, flag in enumerate(mx3.pec_mask or []) if flag)

    # ParabolicDishSDF
    dish = pe.ParabolicDishSDF(0.18, 0.50, 0.26, 0.60, thickness=0.05)
    assert dish.contains(0.18, 0.50)
    assert not dish.contains(0.44, 0.50)

    # `.scene` obstacle_stl loading a binary STL triangle footprint
    stl_file = tmp_path / "wedge.stl"
    header = b"binary wedge" + b"\x00" * (80 - len(b"binary wedge"))
    stl_file.write_bytes(
        header
        + struct.pack("<I", 1)
        + struct.pack("<12fH", 0.0, 0.0, 1.0, 0.25, 0.25, 0.0, 0.75, 0.25, 0.0, 0.50, 0.75, 0.0, 0)
    )
    scene_stl = f"""scene "STL Obstacle"
  no_evidence "unit test"
tier 10
axes 2
step 0.00005 s
acoustic_box Chamber
  nx 16
  ny 16
  length 1.0
  obstacle_stl "{stl_file}"
stop at 0.0001 s
ask e = Chamber.energy
"""
    res = pe.run_scene(scene_stl, file="stl_test.scene")
    assert res.ok, res.report


def test_bfgs_optimizer_and_sensitivity_analysis():
    sens = pe.sensitivity_analysis(OSC_SCENE, params={"k": 4.0}, target_answer="x_end")
    assert sens["ok"] and "k" in sens["sensitivities"]
    assert abs(sens["sensitivities"]["k"]["d_answer_d_param"]) > 1e-4

    opt = pe.optimize_scene(
        OSC_SCENE,
        params={"k": (2.5, 1.0, 12.0)},
        target_answer="x_end",
        objective="match",
        target_value=-1.0,
        max_evals=24,
        method="bfgs",
    )
    assert opt["ok"] and opt["method"] == "bfgs"
    assert abs(opt["best_value"] - (-1.0)) < abs(opt["initial_value"] - (-1.0))


def test_nafems_asme_vv20_benchmark_pack():
    rep = pe.benchmark_solvers(vv20=True)
    assert rep["ok"] is True, rep
    assert rep["vv20"] is True
    names = {b["name"] for b in rep["benchmarks"]}
    assert {
        "ode_rod_pendulum_3000_steps",
        "navier_stokes_2d_taylor_green",
        "acoustics_2d_standing_mode",
        "maxwell_2d_yee_fdtd",
        "quantum_1d_crank_nicolson",
    } <= names
    if shutil.which("cc"):
        assert rep["pde_c99_parity"]["parity_ok"] is True
        assert rep["pde_c99_parity"]["rel_diff"] < 1e-12


def test_enterprise_api_token_and_audit_log(tmp_path: Path, monkeypatch):
    from simulation.api.server import create_server

    audit_path = tmp_path / "audit.jsonl"
    monkeypatch.setenv("PHYSICS_API_TOKEN", "secret-enterprise-token")
    monkeypatch.setenv("PHYSICS_AUDIT_LOG", str(audit_path))

    httpd = create_server("127.0.0.1", 0)
    host, port = httpd.server_address[:2]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    base = f"http://{host}:{port}"
    try:
        # Health stays open
        with urllib.request.urlopen(base + "/api/health", timeout=10) as r:
            assert r.status == 200
        # Protected route rejects missing token
        with pytest.raises(urllib.error.HTTPError) as exc:
            urllib.request.urlopen(base + "/api/materials", timeout=10)
        assert exc.value.code == 401
        # Protected route succeeds with Bearer token
        req = urllib.request.Request(
            base + "/api/materials", headers={"Authorization": "Bearer secret-enterprise-token"}
        )
        with urllib.request.urlopen(req, timeout=10) as r:
            assert r.status == 200
            assert len(json.loads(r.read())["materials"]) >= 10
    finally:
        httpd.shutdown()
        httpd.server_close()
        t.join(timeout=5)

    lines = [json.loads(line) for line in audit_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(lines) >= 3
    assert [row["status"] for row in lines[:3]] == [200, 401, 200]
