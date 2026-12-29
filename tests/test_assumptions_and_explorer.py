"""Tests for Milestone 2b: 500/500 A-ID citations, AssumptionLedger lifting, mid-run bending, and Explorer API."""

from __future__ import annotations

import json
import math
from pathlib import Path
import re

import pytest

from mathematics.core.enforcement import HELD, PRECONDITION, enforce, lifting
from physics import assumptions as physics_assumptions
import physics_engine as pe
from simulation.api import cli
from simulation.api.mcp_server import MCPServer
from simulation.epistemic.ledger import AssumptionLedger

OSC_SCENE = """scene "Mid-Run Bend Oscillator"
  no_evidence "analytic mid-run sign flip check"

tier 10
axes 1
step 0.02 s
theory newtonian

body Bob
  mass 1 kg
  place 1 m
  velocity 0 m/s

potential spring = 0.5 * (1 N/m) * Bob.x^2

stop at 1 s
ask Bob.x at 1 s as "x_end"
"""


def test_every_registered_engine_assumption_cited_in_code():
    root = Path(__file__).resolve().parents[1]
    code_ids: set[str] = set()
    for pkg in ("mathematics", "physics", "simulation"):
        for p in (root / pkg).rglob("*.py"):
            if "assumptions" in p.parts:
                continue
            code_ids.update(re.findall(r"A\d+[a-z]?\.\d+(?:\.\d+)?", p.read_text(encoding="utf-8")))
    reg_ids = {a.id for a in physics_assumptions.ASSUMPTIONS}
    assert reg_ids <= code_ids, f"uncited engine assumptions: {sorted(reg_ids - code_ids)}"


def test_assumption_ledger_lifts_preconditions_and_keeps_held():
    ledger = AssumptionLedger(lifted_ids=["A13a.0.1"], clock=lambda: 0.75)
    with lifting(ledger):
        ok = enforce("A13a.0.1", False, "supersonic linear Doppler lifted", lift=PRECONDITION)
        assert ok is False
        with pytest.raises(ValueError, match="A0.5"):
            enforce("A0.5", False, "dimension check stays held", lift=HELD)
    assert len(ledger.entries) == 1
    assert ledger.entries[0].assumption_id == "A13a.0.1"
    assert ledger.entries[0].time_s == 0.75


def test_mid_run_assumption_bend_matches_analytic_hyperbolic_continuation():
    cmp = pe.compare_universes(OSC_SCENE, scheduled_bends=[(0.4, "A10.1", "T + U")])
    assert cmp["ok"] is True
    assert len(cmp["answer_deltas"]) == 1
    delta = cmp["answer_deltas"][0]
    exact_ours = math.cos(1.0)
    # Continuous transition at t = 0.4 s: x0 = cos(0.4), v0 = -sin(0.4), then x'' = +x for 0.6 s
    exact_altered = math.cos(0.4) * math.cosh(0.6) - math.sin(0.4) * math.sinh(0.6)
    assert abs(delta["ours"] - exact_ours) < 1e-4
    assert abs(delta["altered"] - exact_altered) < 2e-4
    assert len(cmp["altered"]["events"]) == 1
    assert cmp["altered"]["events"][0]["mid_run"] is True
    assert "energy" in cmp["altered"]["withheld"]


def test_assumption_space_graph_mcp_and_cli(tmp_path: Path, capsys):
    graph = pe.assumption_space_graph()
    assert graph["counts"]["total"] >= 660
    assert graph["counts"]["bendable"] >= 42
    assert graph["counts"]["at_any_moment"] >= 8
    assert graph["counts"]["edges"] >= 180

    srv = MCPServer()
    res = srv.handle_message(
        {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "physics_assumption_space", "arguments": {}}}
    )
    payload = json.loads(res["result"]["content"][0]["text"])
    assert payload["counts"]["bendable"] >= 42

    cmp_msg = srv.handle_message(
        {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {
                "name": "physics_compare_universe",
                "arguments": {
                    "source": OSC_SCENE,
                    "scheduled_bends": [{"time_s": 0.4, "assumption_id": "A10.1", "value": "T + U"}],
                },
            },
        }
    )
    cmp_payload = json.loads(cmp_msg["result"]["content"][0]["text"])
    assert cmp_payload["ok"] is True and len(cmp_payload["answer_deltas"]) == 1

    f = tmp_path / "osc.scene"
    f.write_text(OSC_SCENE, encoding="utf-8")
    rc = cli.main(["compare-universe", str(f), "--bend-at", "0.4:A10.1=T + U", "--json"])
    assert rc == 0
    cli_out = json.loads(capsys.readouterr().out)
    assert cli_out["ok"] is True and len(cli_out["answer_deltas"]) == 1
