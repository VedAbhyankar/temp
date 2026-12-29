"""Scoped verification tests for turnkey `world exec`, mandatory `phase_svg`, ODE trace recording, and frontier worlds."""

from __future__ import annotations

import json
from pathlib import Path
import tempfile

import physics_engine as pe

ROOT = Path(__file__).resolve().parents[1]


def test_world_exec_lorenz_ode_bundle():
    """Turnkey `solve_and_bundle` solves the Lorenz ODE and writes CSV, phase SVG, player HTML, and JSON."""
    src = (ROOT / "worlds/frontier/FRONTIER_LORENZ_ATTRACTOR.scene").read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory() as tmp:
        manifest = pe.solve_and_bundle(src, tmp, file="FRONTIER_LORENZ_ATTRACTOR.scene", video=False)
        assert manifest["ok"] is True
        assert manifest["trajectory_rows"] >= 50
        assert manifest["phase_panels"] >= 2
        out = Path(tmp)
        for fname in ("solution.json", "trajectory.csv", "phase.svg", "principles.txt", "player.html", "README.md"):
            p = out / fname
            assert p.is_file() and p.stat().st_size > 0, f"missing or empty {fname}"
        svg = (out / "phase.svg").read_text(encoding="utf-8")
        assert "<svg" in svg and "x vs y" in svg
        sol = json.loads((out / "solution.json").read_text(encoding="utf-8"))
        assert sol["ok"] is True and len(sol["run"]["answers"]) == 3


def test_world_exec_fault_still_emits_diagnostic_phase_svg():
    """Broken `.scene` code still produces a diagnostic fault `phase.svg` and structured `solution.json`."""
    broken = 'scene "Faulty"\ntier 10\naxes 2\nstep 0.01 s\nbody B\n  mass 1 kg\n  place (0 m, 0 s)\nstop at 1 s\n'
    with tempfile.TemporaryDirectory() as tmp:
        manifest = pe.solve_and_bundle(broken, tmp, file="faulty.scene", video=False)
        assert manifest["ok"] is False
        svg = (Path(tmp) / "phase.svg").read_text(encoding="utf-8")
        assert "<svg" in svg and "DIAGNOSTIC PHASE DIAGRAM" in svg


def test_frontier_analytic_benchmarks():
    """Spot-check exact analytical benchmarks in `worlds/frontier/`: Lane-Emden n=1 and Tsiolkovsky rocket."""
    le_src = (ROOT / "worlds/frontier/FRONTIER_LANE_EMDEN_N1_POLYTROPE.scene").read_text(encoding="utf-8")
    le = pe.run_scene(le_src)
    assert le.ok
    vals = {a["name"]: a["value"]["value"] for a in le.answers}
    assert abs(vals["surface_xi1"] - vals["exact_pi"]) < 1e-6

    rk_src = (ROOT / "worlds/frontier/FRONTIER_TSIOLKOVSKY_ROCKET_ODE.scene").read_text(encoding="utf-8")
    rk = pe.run_scene(rk_src)
    assert rk.ok
    rvals = {a["name"]: a["value"]["value"] for a in rk.answers}
    assert abs(rvals["burnout_speed"] - rvals["tsiolkovsky_exact"]) < 1e-3
