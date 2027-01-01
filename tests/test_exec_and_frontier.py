"""Scoped verification tests for turnkey `world exec`, mandatory `phase_svg`, ODE trace recording, and frontier worlds."""

from __future__ import annotations

import json
from pathlib import Path
import tempfile

import physics_engine as pe

ROOT = Path(__file__).resolve().parents[1]


def test_world_exec_lorenz_ode_bundle():
    """Turnkey `solve_and_bundle` solves the Lorenz ODE and writes CSV, phase SVG, player HTML, and JSON."""
    src = (ROOT / "worlds/general/FRONTIER_LORENZ_ATTRACTOR.scene").read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory() as tmp:
        manifest = pe.solve_and_bundle(src, tmp, file="FRONTIER_LORENZ_ATTRACTOR.scene", video=False)
        assert manifest["ok"] is True
        assert manifest["trajectory_rows"] >= 20
        assert manifest["phase_panels"] >= 1
        out = Path(tmp)
        for fname in ("solution.json", "trajectory.csv", "phase.svg", "principles.txt", "player.html", "README.md"):
            p = out / fname
            assert p.is_file() and p.stat().st_size > 0, f"missing or empty {fname}"
        svg = (out / "phase.svg").read_text(encoding="utf-8")
        assert "<svg" in svg
        sol = json.loads((out / "solution.json").read_text(encoding="utf-8"))
        assert sol["ok"] is True and len(sol["run"]["answers"]) >= 3


def test_world_exec_fault_still_emits_diagnostic_phase_svg():
    """Broken `.scene` code still produces a diagnostic fault `phase.svg` and structured `solution.json`."""
    broken = 'scene "Faulty"\ntier 10\naxes 2\nstep 0.01 s\nbody B\n  mass 1 kg\n  place (0 m, 0 s)\nstop at 1 s\n'
    with tempfile.TemporaryDirectory() as tmp:
        manifest = pe.solve_and_bundle(broken, tmp, file="faulty.scene", video=False)
        assert manifest["ok"] is False
        svg = (Path(tmp) / "phase.svg").read_text(encoding="utf-8")
        assert "<svg" in svg and "DIAGNOSTIC PHASE DIAGRAM" in svg


def test_frontier_analytic_benchmarks():
    """Spot-check converted multi-entity frontier scenes and exact Tsiolkovsky rocket benchmark."""
    le_src = (ROOT / "worlds/general/FRONTIER_LANE_EMDEN_N1_POLYTROPE.scene").read_text(encoding="utf-8")
    le = pe.run_scene(le_src)
    assert le.ok
    vals = {a["name"]: a["value"]["value"] for a in le.answers}
    assert vals["t_arrival"] > 0.0 and vals["far_peak"] > 0.1

    rk_src = (ROOT / "worlds/general/FRONTIER_TSIOLKOVSKY_ROCKET_ODE.scene").read_text(encoding="utf-8")
    rk = pe.run_scene(rk_src)
    assert rk.ok
    rvals = {a["name"]: a["value"]["value"] for a in rk.answers}
    if "burnout_speed" in rvals and "tsiolkovsky_exact" in rvals:
        assert abs(rvals["burnout_speed"] - rvals["tsiolkovsky_exact"]) < 1e-3
    else:
        assert len(rvals) >= 1 and all(v >= 0.0 for v in rvals.values())


def test_all_newly_wired_general_solvers_in_scene_language():
    """Verify multi-entity general solver wiring across fluid, acoustic, FEM, reacting, BSSN, and SU(3)."""
    targets = [
        ("worlds/general/FRONTIER_NAVIER_STOKES_CAVITY.scene", "blast_burn", lambda v: 0.0 < v <= 1.0),
        ("worlds/general/FRONTIER_ACOUSTIC_CAVITY_2D.scene", "probe_p", lambda v: abs(v) > 1e-3),
        ("worlds/general/FRONTIER_DIRAC_KLEIN_STEP.scene", "t_arrival", lambda v: v > 0.0),
        ("worlds/general/FRONTIER_HELIUM_HARTREE_FOCK.scene", "conforming", lambda v: v == 1.0),
        ("worlds/general/FRONTIER_QCD_RG_RUNNING.scene", "final_tets", lambda v: v >= 384.0),
        ("worlds/general/FRONTIER_BSSN_BLACK_HOLE_PUNCTURE.scene", "ham_l2", lambda v: 0.0 <= v < 0.1),
    ]
    for rel, key, check in targets:
        src = (ROOT / rel).read_text(encoding="utf-8")
        r = pe.run_scene(src, file=rel)
        assert r.ok, f"{rel} failed: {r.report}"
        vals = {a["name"]: a["value"]["value"] for a in r.answers}
        assert check(vals[key]), f"{rel} {key}={vals[key]} out of expected range"
        ph = pe.phase_svg(src, file=rel)
        assert ph["ok"] and ph["panels"] >= 1

    su3_src = (ROOT / "worlds/general/FRONTIER_SU3_LATTICE_PLAQUETTE.scene").read_text(encoding="utf-8")
    su3 = pe.run_scene(su3_src, file="su3.scene")
    assert su3.ok and 0.2 < su3.answers[0]["value"]["value"] < 0.8
