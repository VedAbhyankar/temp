"""Tests for pure-Python phase-space analytics, canonical phase-diagram prioritization,
and ActionWorld physical theory classification."""

from __future__ import annotations

import json
import math
from pathlib import Path

import pytest

from simulation.epistemic import phase_analytics, phase_diagram
from simulation.language import pipeline
from simulation.language.lowering import action

ROOT = Path(__file__).resolve().parents[1]


def _rk4_step(state, dt, rhs):
    k1 = rhs(state)
    s2 = [s + 0.5 * dt * k for s, k in zip(state, k1)]
    k2 = rhs(s2)
    s3 = [s + 0.5 * dt * k for s, k in zip(state, k2)]
    k3 = rhs(s3)
    s4 = [s + dt * k for s, k in zip(state, k3)]
    k4 = rhs(s4)
    return [s + (dt / 6.0) * (a + 2.0 * b + 2.0 * c + d) for s, a, b, c, d in zip(state, k1, k2, k3, k4)]


def test_harmonic_oscillator_action_center_and_lyapunov():
    mass = 2.0
    k_spring = 8.0
    omega = math.sqrt(k_spring / mass)
    amp = 1.5
    energy = 0.5 * k_spring * amp * amp
    dt = 0.02
    n_steps = 1200

    ts = [k * dt for k in range(n_steps)]
    qs = [amp * math.cos(omega * t) for t in ts]
    ps = [-mass * omega * amp * math.sin(omega * t) for t in ts]

    report = phase_analytics.analyze_phase_space(ts, qs, ps, label="sho", section_q0=0.0)
    # Must serialize cleanly to JSON.
    encoded = json.dumps(report)
    assert '"sho"' in encoded

    # Exact action integral J = E / omega = 4.5.
    expected_j = energy / omega
    act = report["action_integral"]
    assert act["n_loops"] >= 6
    assert abs(act["j_mean"] - expected_j) / expected_j < 0.01
    assert act["fractional_drift"] < 0.01

    # Linear stability must identify the equilibrium near (0, 0) as a center.
    fps = report["fixed_points"]
    assert fps
    fp0 = fps[0]
    assert fp0["classification"] == "center"
    assert abs(fp0["q"]) < 1e-6 and abs(fp0["p"]) < 1e-6
    assert abs(abs(fp0["eigenvalues"][0]["im"]) - omega) / omega < 0.01

    # Dominant spectral frequency matches omega / (2 pi).
    dom = report["spectrum"]["dominant_peaks"][0]
    assert abs(dom["omega_rad_s"] - omega) / omega < 0.02

    # Regular closed orbit: zero Poincare dispersion and near-zero Lyapunov exponent.
    sec = report["poincare_section"]
    assert sec["n_crossings"] >= 6
    assert sec["dispersion"] < 0.01
    assert sec["regime"] == "periodic"
    assert abs(report["lyapunov"]["lambda_max"]) < 0.05


def test_jacobian_classification_covers_all_six_types():
    cases = [
        ([[0.0, 1.0], [-4.0, 0.0]], "center"),
        ([[0.0, 1.0], [4.0, 0.0]], "saddle"),
        ([[-0.5, 2.0], [-2.0, -0.5]], "stable_focus"),
        ([[0.5, 2.0], [-2.0, 0.5]], "unstable_focus"),
        ([[-2.0, 0.0], [0.0, -1.0]], "stable_node"),
        ([[2.0, 0.0], [0.0, 1.0]], "unstable_node"),
    ]
    for jac, expected in cases:
        res = phase_analytics.classify_jacobian_2x2(jac)
        assert res["classification"] == expected


def test_henon_heiles_chaos_positive_lyapunov_and_section_dispersion():
    # Henon-Heiles Hamiltonian at chaotic energy E = 1/6.
    def rhs(s):
        x, y, px, py = s
        return [px, py, -x - 2.0 * x * y, -y - x * x + y * y]

    def energy(s):
        x, y, px, py = s
        return 0.5 * (px * px + py * py + x * x + y * y) + x * x * y - (y * y * y) / 3.0

    # Initial condition on the chaotic sea at E = 1/6.
    y0, py0, x0 = 0.0, 0.0, 0.0
    target_e = 1.0 / 6.0
    px0 = math.sqrt(2.0 * (target_e - 0.5 * y0 * y0))
    state = [x0, y0, px0, py0]
    e0 = energy(state)

    dt = 0.1
    ts, qs, ps = [], [], []
    # Integrate for 180 time units (1800 steps) and sample every 2 steps for 900 points.
    for step in range(1800):
        if step % 2 == 0:
            ts.append(step * dt)
            qs.append([state[0], state[1]])
            ps.append([state[2], state[3]])
        state = _rk4_step(state, dt, rhs)
    assert abs(energy(state) - e0) < 1e-3

    report = phase_analytics.analyze_phase_space(ts, qs, ps, label="henon_heiles", section_q0=0.0)
    lyap = report["lyapunov"]
    assert lyap["lambda_max"] > 0.02
    assert lyap["horizon_s"] is not None and lyap["horizon_s"] > 0.0
    assert abs(lyap["horizon_s"] * lyap["lambda_max"] - 1.0) < 1e-12

    sec = report["poincare_section"]
    assert sec["n_crossings"] >= 8
    assert sec["dispersion"] > 0.05
    assert sec["regime"] != "periodic"


def test_principal_coordinate_pca_orthogonality_and_variance_capture():
    n = 400
    ts = [0.02 * k for k in range(n)]
    # Primary oscillation in a tilted 3D direction u = (1, 1, 0)/sqrt(2), secondary in z,
    # and tiny noise/mode orthogonal to both in the xy plane.
    inv_s2 = 1.0 / math.sqrt(2.0)
    q_rows, p_rows = [], []
    for t in ts:
        m1 = 3.0 * math.cos(1.7 * t)
        m2 = 1.0 * math.cos(2.9 * t + 0.4)
        m3 = 0.02 * math.cos(4.1 * t)
        v1 = -3.0 * 1.7 * math.sin(1.7 * t)
        v2 = -1.0 * 2.9 * math.sin(2.9 * t + 0.4)
        v3 = -0.02 * 4.1 * math.sin(4.1 * t)
        q_rows.append([inv_s2 * (m1 + m3), inv_s2 * (m1 - m3), m2])
        p_rows.append([inv_s2 * (v1 + v3), inv_s2 * (v1 - v3), v2])

    res_row = phase_analytics.analyze_phase_space(ts, q_rows, p_rows, label="3d_modes")
    # Verify column-major input produces matching results.
    q_cols = [[row[j] for row in q_rows] for j in range(3)]
    p_cols = [[row[j] for row in p_rows] for j in range(3)]
    res_col = phase_analytics.analyze_phase_space(ts, q_cols, p_cols, label="3d_modes")

    pca = res_row["principal_modes"]
    ratios = pca["explained_variance_ratios"]
    assert pca["canonical_symplectic"] is True
    assert pca["orthogonality_error"] < 1e-11
    assert abs(sum(ratios) - 1.0) < 1e-12
    assert ratios[0] >= ratios[1] >= ratios[2] >= 0.0
    assert ratios[0] + ratios[1] > 0.999
    assert ratios == pytest.approx(res_col["principal_modes"]["explained_variance_ratios"], abs=1e-12)

    # Check canonical symplectic area invariance: sum dp_i ^ dq_i == sum dP_k ^ dQ_k.
    modes = pca["modes"]
    dq0 = [q_rows[10][i] - q_rows[0][i] for i in range(3)]
    dp0 = [p_rows[10][i] - p_rows[0][i] for i in range(3)]
    dq1 = [q_rows[25][i] - q_rows[0][i] for i in range(3)]
    dp1 = [p_rows[25][i] - p_rows[0][i] for i in range(3)]
    omega_orig = sum(dq0[i] * dp1[i] - dp0[i] * dq1[i] for i in range(3))

    dQ0 = [modes[m]["q"][10] - modes[m]["q"][0] for m in range(3)]
    dP0 = [modes[m]["p"][10] - modes[m]["p"][0] for m in range(3)]
    dQ1 = [modes[m]["q"][25] - modes[m]["q"][0] for m in range(3)]
    dP1 = [modes[m]["p"][25] - modes[m]["p"][0] for m in range(3)]
    omega_proj = sum(dQ0[m] * dP1[m] - dP0[m] * dQ1[m] for m in range(3))
    assert abs(omega_orig - omega_proj) < 1e-10


def test_phase_diagram_prioritizes_canonical_and_principal_panels():
    ts = [0.05 * k for k in range(120)]
    raw = []
    for idx in range(5):
        path = [(t, math.cos(t + idx), -math.sin(t + idx)) for t in ts]
        raw.append(
            {
                "name": f"Body x{idx}",
                "body": "b0",
                "q_label": f"x{idx}",
                "p_label": f"p{idx}",
                "q_unit": "m",
                "p_unit": "kg m/s",
                "path": path,
                "box": [-1.2, 1.2, -1.2, 1.2],
                "field": [],
                "fixed": [],
                "separatrix": [],
                "marks": [],
                "note": None,
                "canonical": False,
                "kind": "cartesian",
            }
        )
    canon = {
        "name": "theta",
        "body": None,
        "q_label": "theta",
        "p_label": "p_theta",
        "q_unit": "rad",
        "p_unit": "kg m^2/s",
        "path": [(t, 0.2 * math.cos(t), -0.2 * math.sin(t)) for t in ts],
        "box": [-0.3, 0.3, -0.3, 0.3],
        "field": [],
        "fixed": [],
        "separatrix": [],
        "marks": [],
        "note": None,
        "canonical": True,
        "kind": "canonical",
    }
    pm = phase_diagram.principal_panels(raw, max_modes=1)
    assert len(pm) == 1
    assert pm[0]["kind"] == "principal_mode" and pm[0]["canonical"] is True
    assert pm[0]["variance_ratio"] > 0.4

    # Even though theta has smaller raw span, canonical and principal panels take priority.
    kept = phase_diagram.most_moving(raw + pm + [canon], most=2)
    kept_names = {p["name"] for p in kept}
    assert "theta" in kept_names
    assert pm[0]["name"] in kept_names

    # analyze_panels works seamlessly on the canonical/raw panel set.
    analysis = phase_diagram.analyze_panels([canon])
    assert analysis is not None
    assert analysis["fixed_points"][0]["classification"] == "center"


def _world_from_scene(path: Path):
    checked = pipeline.check(path.read_text(encoding="utf-8"), file=str(path), folder=path.parent)
    assert not checked.errors and checked.form is not None
    return action.from_form(checked.form)


def test_hydrogen_alpha_quantum_and_field_worlds_never_report_galilean():
    hbar_world = _world_from_scene(ROOT / "worlds" / "general" / "A_LARGER_HBAR.scene")
    assert hbar_world.theory == "quantum_mechanics"
    assert hbar_world.theory != "galilean"

    em_bent = _world_from_scene(ROOT / "worlds" / "general" / "DRIFT_PROTON_AND_ALPHA_BENT.scene")
    assert em_bent.theory == "classical_fields"
    assert em_bent.theory != "galilean"

    # Inject a bend directly into the quantum form to guard against bend fallback regressions.
    from dataclasses import replace
    from simulation.language.lowering import form as F

    hbar_checked = pipeline.check(
        (ROOT / "worlds" / "general" / "A_LARGER_HBAR.scene").read_text(encoding="utf-8"),
        file=str(ROOT / "worlds" / "general" / "A_LARGER_HBAR.scene"),
    )
    bent_call = F.Call(
        "bend",
        hbar_checked.form.calls[0].phase,
        "bend",
        hbar_checked.form.calls[0].span,
        {"assumption": F.Argument(F.Text("A16b.4"))},
    )
    bent_hbar_form = replace(hbar_checked.form, calls=hbar_checked.form.calls + (bent_call,))
    assert action.from_form(bent_hbar_form).theory == "quantum_mechanics"

    # Unbent Newtonian world stays newtonian; Newtonian taxicab bend stays galilean.
    thrown_world = _world_from_scene(ROOT / "worlds" / "tier0" / "THROWN_UP.scene")
    assert thrown_world.theory == "newtonian"

    taxicab_world = _world_from_scene(ROOT / "worlds" / "general" / "LATTICE_BLOCKS_COLLIDE_TAXICAB.scene")
    assert taxicab_world.theory == "galilean"
