"""Tests for Project A: public SDK, CLI, MCP stdio server, GaugeEnsemble, Python emit, and WorldState terms."""

from __future__ import annotations

import json
import math

from mathematics.analysis import symbolic as S
from mathematics.core.quantity import DIMENSIONLESS, Quantity
from simulation.api import cli, sdk
from simulation.solvers.gauge_ensemble import PLAQUETTE, GaugeEnsemble
from simulation.api.mcp_server import MCPServer
from simulation.solvers.state import ActionTerm, EnsembleTerm, WorldRunner, WorldState

HARMONIC_SCENE = """scene "Harmonic Oscillator"
  no_evidence "analytic harmonic oscillator check: x(t) = cos(2 t)"

tier 10

axes 2
step 0.01 s
theory newtonian

body Bob
  mass 1 kg
  place (1 m, 0 m)
  velocity (0 m/s, 0 m/s)

potential spring = 1 / 2 * 4 N/m * dot(Bob, Bob)

stop at 1 s
ask Bob.x at 1 s as "x_end"
"""

BAD_UNIT_SCENE = """scene "Bad Dimensions"
  no_evidence "intentional dimension mismatch test"

tier 10

axes 2
step 0.01 s
theory newtonian

body Bob
  mass 1 kg
  place (1 s, 0 m)
  velocity (0 m/s, 0 m/s)

stop at 1 s
"""


def _wilson(beta: float):
    return S.multiply(S.number(beta), S.add(S.number(1), S.multiply(S.number(-1), S.variable(PLAQUETTE))))


def test_sdk_compile_and_reject_dimension_mismatch():
    ok = sdk.compile_scene(HARMONIC_SCENE)
    assert ok.ok
    assert ok.emittable
    assert ok.emit_method == "stormer-verlet"
    assert ok.action_summary is not None
    assert ok.action_summary["kind"] == "action_world"
    assert "Bob" in ok.action_summary["particles"]

    bad = sdk.compile_scene(BAD_UNIT_SCENE)
    assert not bad.ok
    assert bad.diagnostics
    assert bad.diagnostics[0].code.startswith("E")


def test_sdk_run_reference_and_emitted_py_agree_with_cosine():
    import pytest

    ref = sdk.run_scene(HARMONIC_SCENE, backend="reference")
    assert ref.ok
    assert ref.answers
    x_ref = ref.answers[0]["value"]
    exact = math.cos(2.0)  # omega = sqrt(4/1) = 2 rad/s at t = 1 s
    assert abs(x_ref["value"] - exact) < 1e-3

    emitted = sdk.emit_scene(HARMONIC_SCENE, target="python")
    assert emitted.ok
    assert emitted.backend == "emitted-py"
    assert "def step(" in emitted.source_code
    assert emitted.instruction_count > 0

    emitted_alias = sdk.emit_scene(HARMONIC_SCENE, target="emitted-py")
    assert emitted_alias.ok and emitted_alias.source_code == emitted.source_code

    with pytest.raises(ValueError):
        sdk.emit_scene(HARMONIC_SCENE, target="unknown-target")

    py_run = sdk.run_scene(HARMONIC_SCENE, backend="emitted-py")
    assert py_run.ok
    assert py_run.steps == 100
    assert abs(py_run.observables["Bob.x.x"]["value"] - exact) < 1e-3


def test_sdk_principles_and_theory_tree_epistemology():
    pr = sdk.inspect_principles(HARMONIC_SCENE)
    assert pr.ok
    assert pr.sections
    assert "symmetries" in " ".join(pr.sections).lower() or "energy" in pr.text.lower()

    th = sdk.infer_theory(HARMONIC_SCENE)
    assert th.ok
    assert th.chosen == "newtonian"
    assert th.edges

    tree = sdk.theory_tree()
    assert tree["root"] == "core"
    assert "newtonian" in tree["nodes"]
    assert tree["open_gaps"]


def test_sdk_assumptions_and_datasets_catalogue():
    a07 = sdk.get_assumption("A0.7")
    assert a07["id"] == "A0.7"
    tier0 = sdk.list_assumptions(tier="0")
    assert len(tier0) >= 20

    all_ds = sdk.list_datasets()
    assert len(all_ds) >= 50
    first_key = all_ds[0]["key"]
    full = sdk.get_dataset(first_key)
    assert full["key"] == first_key
    assert full["measurements"]

    # Check comparison helper against a known record
    first_label, rec = next(
        (lbl, item) for lbl, item in full["measurements"].items() if item["kind"] == "measurement"
    )
    val = rec["value"]["value"]
    dim_str = rec["value"]["dimension"]
    if dim_str == "1":
        comp = sdk.compare_with_dataset(Quantity(val, DIMENSIONLESS), first_key, first_label)
        assert comp["verdict"] in ("agrees", "undecided")


def test_emit_unlocks_idealization_and_gravitation_worlds():
    for rel in ("worlds/general/canonical/ROD_PENDULUM_IDEAL.scene", "worlds/book/MOON_MONTH.scene"):
        res = sdk.compile_file(sdk.ROOT / rel)
        assert res.ok
        assert res.emittable, f"{rel} should emit, got: {res.emit_reason}"


def test_gauge_ensemble_and_world_state_ensemble_term():
    ens = GaugeEnsemble(6, 2, "u1", _wilson(1.5), 1.0, 200, 50, seed=7)
    ens.run()
    est = ens.estimate(ens.plaquettes)
    assert 0.5 < est.mean < 0.7

    # EnsembleTerm integrated into unified WorldState + WorldRunner + regime_check
    ens2 = GaugeEnsemble(6, 2, "z2", _wilson(0.8), 1.0, 250, 50, seed=3)
    state = WorldState()
    runner = WorldRunner(state, [EnsembleTerm("ising_gauge", ens2)])
    runner.run(steps=1, dt=1.0)
    assert "ising_gauge.plaquette" in state.scalars
    assert abs(state.scalars["ising_gauge.plaquette"] - math.tanh(0.8)) < 4.0 * state.scalars["ising_gauge.plaquette_err"]


def test_world_runner_regime_check_detects_relativistic_margin():
    def fast_stepper(q, v, t, dt):
        return [q[0] + v[0] * dt], [v[0]]

    state = WorldState()
    term = ActionTerm("beam", stepper=fast_stepper, initial_q=[0.0], initial_v=[3.0e7], mass=1.0)
    runner = WorldRunner(state, [term])
    runner.run(steps=5, dt=1e-3)
    report = runner.regime_check("newtonian", precision=1e-4)
    assert report["binding_parameter"] == "v/c"
    assert not report["holds"]  # (0.1)^2 / 4 = 2.5e-3 > 1e-4


def test_mcp_server_full_jsonrpc_roundtrip():
    server = MCPServer()
    init = server.handle_message({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
    assert init["result"]["serverInfo"]["name"] == "physics-engine"

    listed = server.handle_message({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
    tool_names = {t["name"] for t in listed["result"]["tools"]}
    assert {
        "physics_check",
        "physics_run",
        "physics_principles",
        "physics_theory",
        "physics_emit",
        "physics_assumptions",
        "physics_datasets",
        "physics_theory_tree",
    } <= tool_names

    check_reply = server.handle_message(
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "physics_check", "arguments": {"source": HARMONIC_SCENE}},
        }
    )
    payload = json.loads(check_reply["result"]["content"][0]["text"])
    assert payload["ok"] is True
    assert payload["emittable"] is True

    run_reply = server.handle_message(
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {"name": "physics_run", "arguments": {"source": HARMONIC_SCENE, "backend": "emitted-py"}},
        }
    )
    run_payload = json.loads(run_reply["result"]["content"][0]["text"])
    assert run_payload["ok"] is True
    assert run_payload["steps"] == 100

    emit_reply = server.handle_message(
        {
            "jsonrpc": "2.0",
            "id": 41,
            "method": "tools/call",
            "params": {"name": "physics_emit", "arguments": {"source": HARMONIC_SCENE, "target": "python"}},
        }
    )
    emit_payload = json.loads(emit_reply["result"]["content"][0]["text"])
    assert emit_payload["ok"] is True
    assert "def step(" in emit_payload["source_code"]

    res_reply = server.handle_message(
        {
            "jsonrpc": "2.0",
            "id": 5,
            "method": "resources/read",
            "params": {"uri": "physics://language-grammar"},
        }
    )
    assert "scene_file" in res_reply["result"]["contents"][0]["text"]

    # Notifications return None
    assert server.handle_message({"jsonrpc": "2.0", "method": "notifications/initialized"}) is None


def test_cli_json_commands(capsys):
    rc = cli.main(["tree", "--json"])
    assert rc == 0
    tree = json.loads(capsys.readouterr().out)
    assert tree["root"] == "core"

    rc = cli.main(["assumptions", "--id", "A0.7", "--json"])
    assert rc == 0
    row = json.loads(capsys.readouterr().out)
    assert row["id"] == "A0.7"
    assert row["bend"]["bendable"] is False

    # Every registered assumption and dataset must serialize cleanly to JSON.
    assert json.dumps(sdk.list_assumptions())
    assert json.dumps(sdk.list_datasets())


def test_stiff_implicit_pde_python_emit_and_binary_world_state():
    from simulation.solvers.field_equation import FieldEquations
    from simulation.solvers.field_grid import Grid, derivative_symbol
    from simulation.solvers.state import FieldSlot

    # Stiff heat equation u_t = u_xx at ~41x explicit CFL limit
    grid = Grid([0.0], [1.0], [64], boundary="periodic")
    h = grid.h[0]
    dt = 0.005
    rhs = S.variable(derivative_symbol("u", (2,)))
    fe = FieldEquations(grid, {"u": (1, rhs)}, {"u": lambda x: math.sin(2 * math.pi * x[0])}, method="implicit-midpoint")
    fe.run_steps(dt, 10)
    lam = -(4.0 / (h * h)) * (math.sin(math.pi * h) ** 2)
    z = dt * lam
    exact_cn = ((1.0 + 0.5 * z) / (1.0 - 0.5 * z)) ** 10
    assert abs(max(fe.values("u")) - exact_cn) < 1e-10

    # Turning frame and log emission + Python source target
    for rel in ("worlds/book/CENTRAL_FORCES.scene", "worlds/general/canonical/FOUCAULT_PENDULUM.scene"):
        res = sdk.compile_file(sdk.ROOT / rel)
        assert res.ok and res.emittable, (rel, res.emit_reason)
    py_out = sdk.emit_scene(HARMONIC_SCENE, target="python")
    assert py_out.ok and "def step(" in py_out.source_code

    # PES1 binary round-trip
    st = WorldState(
        t=2.5,
        coords={"a": [1.0, -3.0]},
        velocities={"a": [0.5, 0.25]},
        masses={"a": 2.0},
        fields={"f": FieldSlot(grid=grid, components={"u": [0.1, 0.2]}, rates={"u": [0.3, 0.4]})},
        scalars={"k": 9.0},
        reservoirs={"heat": 0.5},
    )
    decoded = WorldState.from_binary(st.to_binary())
    assert decoded.t == st.t
    assert decoded.coords == st.coords
    assert decoded.velocities == st.velocities
    assert decoded.fields["f"].components == st.fields["f"].components
    assert decoded.scalars == st.scalars
    assert decoded.reservoirs == st.reservoirs


def test_workbench_http_api_and_pes1_binary_stream():
    import base64
    from simulation.api import server

    # Workbench HTML page serves cleanly
    status, ctype, html = server.dispatch_request("GET", "/")
    assert status == 200 and "text/html" in ctype
    assert b"decodePes1Frame" in html and b"Physics Engine Workbench" in html

    # Health, worlds catalogue, safe path traversal rejection
    status, _, body = server.dispatch_request("GET", "/api/health")
    health = json.loads(body)
    assert status == 200 and health["ok"] and health["pes_format"] == "PES1" and health["worlds"] >= 400

    status, _, body = server.dispatch_request("GET", "/api/world?path=worlds/general/ROD_PENDULUM.scene")
    world_res = json.loads(body)
    assert status == 200 and world_res["ok"] and "scene" in world_res["source"]

    status, _, _ = server.dispatch_request("GET", "/api/world?path=../../etc/passwd")
    assert status in (400, 403)

    # Check, Run (reference + emitted-py), Emit (python), Principles, Theory
    req_json = json.dumps({"source": HARMONIC_SCENE, "file": "<workbench>.scene"}).encode("utf-8")
    status, _, body = server.dispatch_request("POST", "/api/check", req_json)
    assert status == 200 and json.loads(body)["emittable"] is True

    run_req = json.dumps({"source": HARMONIC_SCENE, "backend": "emitted-py", "max_frames": 40}).encode("utf-8")
    status, _, body = server.dispatch_request("POST", "/api/run", run_req)
    run_res = json.loads(body)
    assert status == 200 and run_res["ok"] and run_res["pes1_frames"] > 10
    frames = server.decode_pes1_stream(base64.b64decode(run_res["pes1_stream_b64"]))
    assert len(frames) == run_res["pes1_frames"]
    assert "Bob" in frames[-1].coords
    assert abs(frames[-1].coords["Bob"][0] - math.cos(2.0)) < 1e-3

    # Raw binary PES1 stream endpoint on reference backend
    ref_req = json.dumps({"source": HARMONIC_SCENE, "backend": "reference", "max_frames": 25}).encode("utf-8")
    status, ctype, stream = server.dispatch_request("POST", "/api/run.pes1", ref_req)
    assert status == 200 and ctype == "application/octet-stream"
    ref_frames = server.decode_pes1_stream(stream)
    assert len(ref_frames) >= 10 and "Bob" in ref_frames[-1].coords

    emit_req = json.dumps({"source": HARMONIC_SCENE, "target": "python"}).encode("utf-8")
    status, _, body = server.dispatch_request("POST", "/api/emit", emit_req)
    assert status == 200 and "def step(" in json.loads(body)["source_code"]

    status, _, body = server.dispatch_request("POST", "/api/principles", req_json)
    assert status == 200 and json.loads(body)["ok"]

    status, _, body = server.dispatch_request("POST", "/api/theory", req_json)
    assert status == 200 and json.loads(body)["chosen"] == "newtonian"
