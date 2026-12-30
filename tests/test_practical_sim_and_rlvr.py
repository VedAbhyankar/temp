"""Tests for practical simulation upgrades, packaging facade, exporters, RLVR verifier, and docs portal."""

from __future__ import annotations

import csv
import json
import math
from pathlib import Path

from mathematics.core.quantity import METRE, SECOND, Quantity
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from physics.analytical import integrators as I_mod
from physics.analytical.coordinates import Coordinates, PhaseState, State
from physics.analytical.lagrangian import LagrangianSystem
import physics_engine as pe
from simulation.api import cli
from simulation.api.mcp_server import MCPServer
from tools import build_docs
from tools.language import export_training_data

OSC_YOSHIDA_SCENE = """scene "Harmonic Oscillator Yoshida4"
  no_evidence "analytic harmonic oscillator check: x(t) = cos(t)"

tier 10
axes 1
step 0.05 s
theory newtonian
  integrator yoshida4

let k = 1 N/m

body Bob
  mass 1 kg
  place 1 m
  velocity 0 m/s

potential spring = 0.5 * k * Bob.x^2

stop at 1 s
ask Bob.x at 1 s as "x_end"
"""

OSC_RK45_SCENE = """scene "Harmonic Oscillator RK45"
  no_evidence "analytic harmonic oscillator check: x(t) = cos(t)"

tier 10
axes 1
step 0.05 s
theory newtonian
  integrator rk45

body Bob
  mass 1 kg
  place 1 m
  velocity 0 m/s

potential spring = 0.5 * (1 N/m) * Bob.x^2

stop at 1 s
ask Bob.x at 1 s as "x_end"
"""


def _harmonic_system() -> LagrangianSystem:
    coords = Coordinates(("x", METRE))
    params = {"m": Quantity(1.0, KILOGRAM), "k": Quantity(1.0, NEWTON / METRE)}
    return LagrangianSystem(
        coords,
        params,
        potential=lambda q, t, p: 0.5 * p.k * q[0] * q[0],
        kinetic=lambda q, qd, t, p: 0.5 * p.m * qd[0] * qd[0],
        name="oscillator",
    )


def test_yoshida4_symplectic_and_fourth_order_convergence():
    sys_l = _harmonic_system()
    q0 = Quantity(1.0, METRE)
    p0 = Quantity(0.0, KILOGRAM * METRE / SECOND)
    t0 = Quantity(0.0, SECOND)
    dt_q = Quantity(0.1, SECOND)
    step_fn = I_mod.phase_step(sys_l, "yoshida4", dt_q)
    jac = I_mod.step_jacobian(step_fn, PhaseState((q0,), (p0,), t0))
    defect = I_mod.symplectic_defect(jac)
    assert I_mod.is_symplectic(defect)

    # Measure order via p(2*pi) error (exact p(2*pi) = 0, linear in phase error)
    errs = []
    for n in (20, 40, 80):
        h = (2.0 * math.pi) / n
        z = PhaseState((1.0,), (0.0,), 0.0)
        for _ in range(n):
            z = I_mod.yoshida4(sys_l, z, h)
        errs.append(abs(z.p[0]))
    order = math.log2(errs[0] / errs[1])
    assert 3.9 < order < 4.15
    assert errs[-1] < 1e-4

    res = pe.run_scene(OSC_YOSHIDA_SCENE)
    assert res.ok
    assert abs(res.answers[0]["value"]["value"] - math.cos(1.0)) < 1e-5


def test_rk45_adaptive_accuracy_and_scene_execution():
    sys_l = _harmonic_system()
    st = State((1.0,), (0.0,), 0.0)
    after = I_mod.rk45(sys_l, st, 2.0 * math.pi, rtol=1e-10, atol=1e-12)
    assert abs(after.q[0] - 1.0) < 1e-9
    assert abs(after.q_dot[0]) < 1e-9

    res = pe.run_scene(OSC_RK45_SCENE)
    assert res.ok
    assert abs(res.answers[0]["value"]["value"] - math.cos(1.0)) < 1e-8


def test_scientific_exporters_csv_npy_and_vtk(tmp_path: Path):
    # CSV export
    csv_path = pe.export_csv(tmp_path / "traj.csv", ["t", "x"], [[0.0, 1.0], [1.0, 0.54]])
    rows = list(csv.reader(csv_path.open(encoding="utf-8")))
    assert rows == [["t", "x"], ["0.0", "1.0"], ["1.0", "0.54"]]

    # NumPy .npy v1.0 round-trip across 1D, 2D, and 3D arrays
    arr_2d = [[1.25, -2.5, 3.75], [4.0, 5.5, -6.25]]
    npy_path = pe.export_npy(tmp_path / "grid2d.npy", arr_2d)
    raw = npy_path.read_bytes()
    assert raw[:6] == b"\x93NUMPY"
    shape, flat = pe.load_npy(npy_path)
    assert shape == (2, 3)
    assert flat == [1.25, -2.5, 3.75, 4.0, 5.5, -6.25]

    arr_3d = [[[1.0, 2.0], [3.0, 4.0]], [[5.0, 6.0], [7.0, 8.0]]]
    npy_3d = pe.export_npy(tmp_path / "grid3d.npy", arr_3d)
    shape3, flat3 = pe.load_npy(npy_3d)
    assert shape3 == (2, 2, 2) and flat3 == [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0]

    # Live FluidProjection2D -> VTK Structured Points export (flat array + explicit shape)
    fluid = pe.FluidProjection2D.taylor_green(8, 8, nu=0.05)
    fluid.step(0.01, steps=2)
    vtk_path = pe.export_vtk(
        tmp_path / "fluid.vtk",
        {"vorticity": fluid.vorticity(), "pressure": fluid.pressure_field()},
        shape=(fluid.ny, fluid.nx),
        spacing=(fluid.dx, fluid.dy, 1.0),
        title="Taylor-Green smoke",
    )
    text = vtk_path.read_text(encoding="utf-8")
    assert "# vtk DataFile Version 3.0" in text
    assert "DATASET STRUCTURED_POINTS" in text
    assert "DIMENSIONS 8 8 1" in text
    assert "POINT_DATA 64" in text
    assert "SCALARS vorticity double 1" in text
    assert "SCALARS pressure double 1" in text


def test_parameter_sweep_richardson_order_and_cli(tmp_path: Path, capsys):
    rep = pe.sweep_scene(OSC_YOSHIDA_SCENE, "step", ["0.1 s", "0.05 s", "0.025 s"])
    assert rep.ok
    order = rep.convergence_order()
    assert order is not None and 3.9 < order < 4.15
    csv_out = rep.to_csv(tmp_path / "sweep.csv")
    assert csv_out.exists() and "step" in csv_out.read_text(encoding="utf-8")

    # Sweep a `let` parameter
    k_rep = pe.sweep_scene(OSC_YOSHIDA_SCENE, "k", ["1 N/m", "4 N/m"])
    assert k_rep.ok
    assert abs(k_rep.points[0].answer_scalar(0) - math.cos(1.0)) < 1e-4
    assert abs(k_rep.points[1].answer_scalar(0) - math.cos(2.0)) < 1e-4

    # CLI `world sweep` and `world verify`
    scene_file = tmp_path / "osc.scene"
    scene_file.write_text(OSC_YOSHIDA_SCENE, encoding="utf-8")
    rc = cli.main(["sweep", str(scene_file), "--param", "step", "--values", "0.1 s,0.05 s,0.025 s", "--json"])
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["ok"] is True and 3.9 < payload["convergence_order"] < 4.15

    rc_v = cli.main(["verify", str(scene_file), "--principles", "--conservation", "--json"])
    assert rc_v == 0
    v_payload = json.loads(capsys.readouterr().out)
    assert v_payload["ok"] is True and v_payload["reward"] == 1.0


def test_rlvr_verifier_stages_and_mcp_tools():
    empty = pe.score_scene_candidate("")
    assert not empty.ok and empty.reward == 0.0

    bad_unit = OSC_YOSHIDA_SCENE.replace("place 1 m", "place 1 s")
    sc_bad = pe.score_scene_candidate(bad_unit)
    assert not sc_bad.ok
    assert 0.2 <= sc_bad.reward < 0.5
    assert sc_bad.repair_feedback and sc_bad.repair_feedback[0]["code"] == "E401"

    sc_good = pe.score_scene_candidate(
        OSC_YOSHIDA_SCENE,
        expected_keywords=("yoshida4", "potential"),
        expected_assumptions=("A10.1", "A10.6"),
        require_principles=True,
        require_conservation=True,
    )
    assert sc_good.ok and sc_good.reward == 1.0 and sc_good.conservation_ok is True

    # MCP dispatch for `physics_verify_candidate` and `physics_sweep`
    srv = MCPServer()
    tools = {t["name"] for t in srv.handle_message({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})["result"]["tools"]}
    assert {"physics_verify_candidate", "physics_sweep"} <= tools

    vr = srv.handle_message(
        {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {
                "name": "physics_verify_candidate",
                "arguments": {
                    "source": OSC_YOSHIDA_SCENE,
                    "expected_keywords": ["yoshida4"],
                    "require_principles": True,
                    "require_conservation": True,
                },
            },
        }
    )
    vp = json.loads(vr["result"]["content"][0]["text"])
    assert vp["ok"] is True and vp["reward"] == 1.0

    sr = srv.handle_message(
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "physics_sweep",
                "arguments": {
                    "source": OSC_YOSHIDA_SCENE,
                    "parameter": "step",
                    "values": ["0.1 s", "0.05 s", "0.025 s"],
                },
            },
        }
    )
    sp = json.loads(sr["result"]["content"][0]["text"])
    assert sp["ok"] is True and 3.9 < sp["convergence_order"] < 4.15


def test_training_corpus_exporter_and_docs_portal_fresh(tmp_path: Path):
    stats = export_training_data.export_corpus(tmp_path / "corpus", validate=True, limit=12)
    assert stats["scanned"] == 12
    assert stats["exported"] == 12
    assert (tmp_path / "corpus" / "sft_train.jsonl").exists()
    assert (tmp_path / "corpus" / "sft_val.jsonl").exists()
    assert (tmp_path / "corpus" / "rlvr_tasks.jsonl").exists()
    assert (tmp_path / "corpus" / "grammar_system_prompt.txt").exists()
    first_rlvr = json.loads((tmp_path / "corpus" / "rlvr_tasks.jsonl").read_text(encoding="utf-8").splitlines()[0])
    assert {"id", "prompt", "reference_scene", "verifier_args"} <= set(first_rlvr)

    assert build_docs.main(["--check"]) == 0


def test_sdk_reference_steps_watches_and_emitted_horizon_handling():
    pend = pe.run_file(Path("worlds/general/ROD_PENDULUM.scene"))
    assert pend.ok
    assert pend.steps == 1030
    assert "turn" in pend.watches and len(pend.watches["turn"]) == 1
    turn_t = pend.watches["turn"][0]["time"]["value"]
    assert abs(turn_t - 1.0290895130) < 1e-6

    # Emitted interval horizon returns structured RunResult(ok=False) cleanly
    moon = pe.run_file(Path("worlds/book/MOON_MONTH.scene"), backend="emitted-py")
    assert not moon.ok
    assert ("emitted step" in moon.report) or ("range holds 0" in moon.report)
