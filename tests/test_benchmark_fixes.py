"""Regression tests for the four bugs surfaced by the apples-to-apples production benchmark.

1. `compile_to_binary` on implicit-midpoint action worlds (`DOUBLE_PENDULUM.scene`, `TURNING_HOOP.scene`).
2. `compile_to_binary` on `yoshida4` (`FRONTIER_HENON_HEILES_CHAOS.scene`) and watch-triggered
   `stop when` (`ROD_PENDULUM.scene`).
3. Optimized `DelaunayMesh2D` (structured regular-grid fast path + sweep-line circumcircle caching)
   cutting `N=32` meshing time dramatically while keeping hole triangulation and P1 Galerkin exact.
4. Static SI dimension checking in `sdk.compile_scene()` catching injected SI unit mismatches at
   compile time without breaking valid `.scene` programs in `worlds/general/`.
"""

from __future__ import annotations

import math
from pathlib import Path
import re
import subprocess
import time

import pytest

from simulation.api import engineering, sdk
from simulation.language.codegen.emit_targets import _yoshida_weights
from simulation.solvers.fem2d import (
    DelaunayMesh2D,
    FEMSolver2D,
    _circumcircle_contains,
    _tri_area2,
)

WORLDS_GENERAL = Path(__file__).resolve().parents[1] / "worlds" / "general"


def _run_compiled_c99(path: Path, tmp_path: Path) -> tuple[dict, str]:
    src = path.read_text(encoding="utf-8")
    bin_path = tmp_path / f"{path.stem}_native"
    comp = engineering.compile_to_binary(src, bin_path, opt_level=3, file=str(path), folder=path.parent)
    assert comp["ok"], comp.get("reason")
    proc = subprocess.run([str(bin_path)], capture_output=True, text=True, timeout=30)
    assert proc.returncode == 0, proc.stderr
    return comp, proc.stdout.strip()


def _parse_state0_mid(stdout: str) -> float:
    m = re.search(r"final state\[0\]=\[([^,]+),\s*([^\]]+)\]", stdout)
    assert m is not None, f"unrecognized C99 output: {stdout!r}"
    return 0.5 * (float(m.group(1)) + float(m.group(2)))


@pytest.mark.parametrize("scene_name", ["DOUBLE_PENDULUM.scene", "TURNING_HOOP.scene"])
def test_compile_to_binary_implicit_midpoint_worlds(scene_name: str, tmp_path: Path) -> None:
    path = WORLDS_GENERAL / scene_name
    src = path.read_text(encoding="utf-8")
    comp, out = _run_compiled_c99(path, tmp_path)
    assert comp["method"] == "implicit-midpoint"
    c_mid = _parse_state0_mid(out)

    py_e = sdk.run_scene(src, file=str(path), folder=path.parent, backend="emitted-py")
    assert py_e.ok, py_e.report
    last_s = py_e._run.states[-1]
    py_mid = 0.5 * (float(last_s[0]) + float(last_s[1]))
    assert abs(c_mid - py_mid) < 1e-11, (scene_name, c_mid, py_mid)


def test_yoshida4_weights_and_compile_to_binary_parity(tmp_path: Path) -> None:
    from physics.analytical.integrators import _YOSHIDA_W0, _YOSHIDA_W1

    (w1_lo, w1_hi), (w0_lo, w0_hi) = _yoshida_weights()
    assert w1_lo <= _YOSHIDA_W1 <= w1_hi
    assert w0_lo <= _YOSHIDA_W0 <= w0_hi
    assert abs((2.0 * w1_lo + w0_lo)) < 1.0001 and w1_lo > 1.35 and w0_hi < -1.70

    path = WORLDS_GENERAL / "FRONTIER_HENON_HEILES_CHAOS.scene"
    src = path.read_text(encoding="utf-8")
    comp, out = _run_compiled_c99(path, tmp_path)
    assert comp["method"] == "yoshida4"
    c_x = _parse_state0_mid(out)

    m_steps = re.search(r"steps=(\d+)", out)
    assert m_steps is not None and int(m_steps.group(1)) == 1800

    py_e = sdk.run_scene(src, file=str(path), folder=path.parent, backend="emitted-py")
    assert py_e.ok, py_e.report
    lo, hi = float(py_e._run.states[-1][0]), float(py_e._run.states[-1][1])
    assert lo <= c_x <= hi, (lo, c_x, hi)

    ref = sdk.run_scene(src, file=str(path), folder=path.parent, backend="reference")
    assert ref.ok, ref.report
    ref_x = float(ref.answers[0]["value"]["v_end"])
    assert abs(c_x - ref_x) < 1e-12, (c_x, ref_x)


def test_rod_pendulum_watch_stop_in_c99(tmp_path: Path) -> None:
    path = WORLDS_GENERAL / "ROD_PENDULUM.scene"
    src = path.read_text(encoding="utf-8")
    comp, out = _run_compiled_c99(path, tmp_path)
    assert comp["method"] == "stormer-verlet"
    assert "stop=turn" in out, out
    m_steps = re.search(r"steps=(\d+)", out)
    assert m_steps is not None and int(m_steps.group(1)) == 1030
    m_win = re.search(r"stop_window=\[([^,]+),\s*([^\]]+)\]", out)
    assert m_win is not None, out
    w_lo, w_hi = float(m_win.group(1)), float(m_win.group(2))
    assert 1.028 <= w_lo < w_hi <= 1.031

    py_e = sdk.run_scene(src, file=str(path), folder=path.parent, backend="emitted-py")
    assert py_e.ok, py_e.report
    assert py_e.steps == 1030
    last_s = py_e._run.states[-1]
    assert abs(_parse_state0_mid(out) - 0.5 * (float(last_s[0]) + float(last_s[1]))) < 1e-12


def test_fem2d_fast_structured_and_hole_equivalence() -> None:
    t0 = time.perf_counter()
    mesh32 = DelaunayMesh2D.rectangle(32, 32, lx=1.0, ly=1.0)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    stats = mesh32.quality_stats()
    assert stats["vertices"] == 33 * 33
    assert stats["triangles"] == 2 * 32 * 32
    assert stats["euler_characteristic"] == 1
    assert abs(float(stats["total_area"]) - 1.0) < 1e-12
    assert elapsed_ms < 50.0, f"expected fast N=32 meshing, got {elapsed_ms:.2f} ms"

    # Verify optimized sweep-line Bowyer-Watson matches unoptimized reference on an arbitrary hole mesh.
    hole = lambda x, y: math.hypot(x - 0.5, y - 0.5) - 0.2
    nx = ny = 12
    dx = dy = 1.0 / nx
    pts: list[tuple[float, float]] = []
    for j in range(ny + 1):
        y = j * dy
        for i in range(nx + 1):
            x = i * dx
            if hole(x, y) < 0.0:
                continue
            if 0 < i < nx and 0 < j < ny:
                eps = 0.04
                jx = eps * dx * math.sin(1.7 * i + 2.3 * j)
                jy = eps * dy * math.cos(2.1 * i - 1.3 * j)
                if hole(x + jx, y + jy) >= 0.0:
                    pts.append((x + jx, y + jy))
                    continue
            pts.append((x, y))

    # Naive reference Bowyer-Watson
    p2 = list(pts)
    xs, ys = [p[0] for p in p2], [p[1] for p in p2]
    span = max(max(xs) - min(xs), max(ys) - min(ys), 1.0)
    cx, cy = 0.5 * (min(xs) + max(xs)), 0.5 * (min(ys) + max(ys))
    n0 = len(p2)
    p2.extend([(cx - 20.0 * span, cy - 10.0 * span), (cx + 20.0 * span, cy - 10.0 * span), (cx, cy + 25.0 * span)])
    tris = [(n0, n0 + 1, n0 + 2)]
    for pi in range(n0):
        px, py = p2[pi]
        bad = [
            t
            for t in tris
            if _circumcircle_contains(p2[t[0]][0], p2[t[0]][1], p2[t[1]][0], p2[t[1]][1], p2[t[2]][0], p2[t[2]][1], px, py)
        ]
        ec: dict[tuple[int, int], int] = {}
        for a, b, c in bad:
            for u, v in ((a, b), (b, c), (c, a)):
                e = (u, v) if u < v else (v, u)
                ec[e] = ec.get(e, 0) + 1
        bs = set(bad)
        tris = [t for t in tris if t not in bs]
        for (u, v), cnt in ec.items():
            if cnt == 1:
                a2 = _tri_area2(p2[u][0], p2[u][1], p2[v][0], p2[v][1], px, py)
                if a2 > 1e-18:
                    tris.append((u, v, pi))
                elif a2 < -1e-18:
                    tris.append((v, u, pi))
    ref_tris = [
        t
        for t in tris
        if t[0] < n0
        and t[1] < n0
        and t[2] < n0
        and hole((p2[t[0]][0] + p2[t[1]][0] + p2[t[2]][0]) / 3.0, (p2[t[0]][1] + p2[t[1]][1] + p2[t[2]][1]) / 3.0) >= 0.0
    ]
    m_ref = DelaunayMesh2D(p2[:n0], ref_tris)
    m_opt = DelaunayMesh2D.rectangle(nx, ny, hole_sdf=hole)
    assert len(m_opt.triangles) == len(m_ref.triangles)
    assert m_opt.quality_stats()["euler_characteristic"] == 0
    u_ref = FEMSolver2D(m_ref).solve_poisson(lambda x, y: 1.0, 0.0)
    u_opt = FEMSolver2D(m_opt).solve_poisson(lambda x, y: 1.0, 0.0)
    max_diff = max(abs(a - b) for a, b in zip(u_ref, u_opt))
    assert max_diff < 1e-13, max_diff


def test_compile_scene_static_si_dimension_checks() -> None:
    dp_path = WORLDS_GENERAL / "DOUBLE_PENDULUM.scene"
    th_path = WORLDS_GENERAL / "TURNING_HOOP.scene"
    dp_src = dp_path.read_text(encoding="utf-8")
    th_src = th_path.read_text(encoding="utf-8")

    # Valid scenes compile cleanly.
    assert sdk.compile_scene(dp_src, file=str(dp_path), folder=WORLDS_GENERAL).ok
    assert sdk.compile_scene(th_src, file=str(th_path), folder=WORLDS_GENERAL).ok

    cases = [
        (dp_src.replace("1 m * sin(theta_1)", "1 s * sin(theta_1)", 1), "E409", "SI dimension"),
        (th_src.replace("0.2 m * sin(theta)", "0.2 kg * sin(theta)", 1), "E409", "SI dimension"),
        (th_src.replace("10 rad/s * t", "10 m/s * t", 1), "E409", "dimensionless"),
        (dp_src.replace("mass 1 kg", "mass 1 m", 1), "E401", "mass"),
    ]
    for bad_src, code, needle in cases:
        res = sdk.compile_scene(bad_src, file="injected_bad.scene", folder=WORLDS_GENERAL)
        assert not res.ok, f"expected compile_scene failure for {needle!r}"
        assert any(d.code == code and needle in d.message for d in res.diagnostics), res.diagnostics
