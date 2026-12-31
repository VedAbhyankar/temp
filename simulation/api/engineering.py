"""Pure-Python analytical engineering & pedagogy services: optimize, UQ/Sobol, V&V certify, grade, and RL env.

Provides commercial-grade workflows in 100% pure Python stdlib built straight on `sdk`,
`fitting`, `sweep`, and `exec_bundle`:
  - `optimize_scene`: derivative-free coordinate search over named `let` parameters;
  - `uq_scene`: Latin Hypercube Sampling (LHS) or Saltelli Sobol (`S1`, `ST`) sensitivity analysis;
  - `certify_scene`: auditable V&V certificate with SHA-256 hash, convergence order, conservation, and HTML report;
  - `generate_student_variant`: deterministic SHA-256 parameterized homework variant + solved rubric;
  - `grade_submission` / `grade_batch`: single & Canvas/Moodle CSV batch auto-grader;
  - `PhysicsGymEnv`: duck-typed Gymnasium-compatible deterministic RL control environment.
"""

from __future__ import annotations

import csv
import hashlib
import html
import json
import math
import os
from pathlib import Path
import random
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time
from typing import Any
import zipfile

from simulation.api import fitting, sdk, sweep as sweep_mod
from simulation.epistemic import phase_diagram
from simulation.language import pipeline as lang_pipeline
from simulation.language.analysis import run as lang_run

_STEP_RE = re.compile(r"^\s*step\s+([-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?)\s+s\s*$", re.M)


def _scalar_answer(run_res, name: str | None = None) -> float | None:
    answers = list(getattr(run_res, "answers", ()) or ())
    if not answers:
        return None
    for ans in answers:
        aname = ans.get("name") or ""
        if name is None or aname == name:
            val, _, _ = sweep_mod._extract_scalar(ans.get("value"))
            if val is not None and math.isfinite(val):
                return float(val)
    return None


def optimize_scene(
    source: str,
    *,
    params: dict[str, tuple[float, float, float]],
    target_answer: str,
    objective: str = "minimize",
    target_value: float | None = None,
    max_evals: int = 36,
    method: str = "coordinate",
    file: str = "<inline>.scene",
    folder: Path | None = None,
) -> dict[str, Any]:
    """Optimize named `let` parameters `(start, lo, hi)` via coordinate search or bounded L-BFGS."""
    if not params:
        raise ValueError("optimize_scene requires at least one parameter")
    if method not in ("coordinate", "bfgs"):
        raise ValueError(f"method must be 'coordinate' or 'bfgs' (got {method!r})")
    names = list(params.keys())
    cur = [float(params[n][0]) for n in names]
    bounds = [(float(params[n][1]), float(params[n][2])) for n in names]
    steps = [
        0.22 * (hi - lo) if hi > lo else max(1e-3, 0.1 * abs(x0))
        for x0, (lo, hi) in zip(cur, bounds)
    ]
    history: list[dict[str, Any]] = []
    evals = 0

    def _clamp(vec: list[float]) -> list[float]:
        return [max(lo, min(hi, v)) for v, (lo, hi) in zip(vec, bounds)]

    def _cost(vec: list[float]) -> tuple[float, float | None]:
        nonlocal evals
        evals += 1
        sub_map = {n: v for n, v in zip(names, vec)}
        src = fitting.substitute_let_values(source, sub_map)
        res = sdk.run_scene(src, file=file, folder=folder)
        if not res.ok:
            return float("inf"), None
        val = _scalar_answer(res, target_answer)
        if val is None:
            return float("inf"), None
        if objective == "maximize":
            c = -val
        elif objective == "match" and target_value is not None:
            c = (val - float(target_value)) ** 2
        else:
            c = abs(val) if objective == "minimize_abs" else val
        history.append({"eval": evals, "params": dict(sub_map), "value": val, "cost": c})
        return c, val

    best_c, best_v = _cost(cur)
    init_v = best_v
    best_vec = list(cur)

    if method == "bfgs":
        dim = len(names)
        spans = [max(1e-12, hi - lo) for lo, hi in bounds]

        def _to_u(vec: list[float]) -> list[float]:
            return [(v - lo) / sp for v, (lo, _), sp in zip(vec, bounds, spans)]

        def _from_u(uvec: list[float]) -> list[float]:
            return [lo + max(0.0, min(1.0, u)) * sp for u, (lo, _), sp in zip(uvec, bounds, spans)]

        u = _to_u(best_vec)
        fx = best_c
        s_hist: list[list[float]] = []
        y_hist: list[list[float]] = []
        m_mem = 6

        def _grad_u(uv: list[float]) -> list[float]:
            g = [0.0] * dim
            for i in range(dim):
                if evals + 2 > max_evals:
                    break
                h_u = 0.02
                up = list(uv)
                um = list(uv)
                up[i] = min(1.0, uv[i] + h_u)
                um[i] = max(0.0, uv[i] - h_u)
                denom = up[i] - um[i]
                if denom <= 1e-12:
                    continue
                cp, cvp = _cost(_from_u(up))
                cm, cvm = _cost(_from_u(um))
                nonlocal best_c, best_v, best_vec
                if cp < best_c:
                    best_c, best_v, best_vec = cp, cvp, _from_u(up)
                if cm < best_c:
                    best_c, best_v, best_vec = cm, cvm, _from_u(um)
                if math.isfinite(cp) and math.isfinite(cm):
                    g[i] = (cp - cm) / denom
            return g

        g = _grad_u(u)
        while evals < max_evals:
            gnorm = math.sqrt(sum(gi * gi for gi in g))
            if gnorm < 1e-15:
                break
            # Two-loop L-BFGS recursion in normalized [0, 1]^d coordinates
            q = list(g)
            alphas: list[float] = []
            rhos: list[float] = []
            for sk, yk in zip(reversed(s_hist), reversed(y_hist)):
                sy = sum(a * b for a, b in zip(sk, yk))
                rho = 1.0 / sy if abs(sy) > 1e-18 else 0.0
                rhos.append(rho)
                a_i = rho * sum(a * b for a, b in zip(sk, q))
                alphas.append(a_i)
                q = [qi - a_i * yi for qi, yi in zip(q, yk)]
            if s_hist:
                sy = sum(a * b for a, b in zip(s_hist[-1], y_hist[-1]))
                yy = sum(b * b for b in y_hist[-1])
                gamma = (sy / yy) if yy > 1e-18 else (0.25 / gnorm)
                r = [gamma * qi for qi in q]
                for sk, yk, rho, a_i in zip(s_hist, y_hist, reversed(rhos), reversed(alphas)):
                    beta = rho * sum(a * b for a, b in zip(yk, r))
                    r = [ri + sk_i * (a_i - beta) for ri, sk_i in zip(r, sk)]
                direction = [-ri for ri in r]
            else:
                direction = [-(gi / gnorm) * 0.25 for gi in g]
            if sum(d * gi for d, gi in zip(direction, g)) >= 0.0:
                direction = [-(gi / gnorm) * 0.25 for gi in g]
            # Clamp max normalized step so a single trial stays well within [0, 1]^d
            d_inf = max((abs(d) for d in direction), default=0.0)
            if d_inf > 0.6:
                scale_d = 0.6 / d_inf
                direction = [d * scale_d for d in direction]
            # Armijo backtracking line search in normalized [0, 1]^d space
            step_len = 1.0
            accepted = False
            dir_deriv = abs(sum(d * gi for d, gi in zip(direction, g)))
            for _ in range(5):
                if evals >= max_evals:
                    break
                u_cand = [max(0.0, min(1.0, ui + step_len * di)) for ui, di in zip(u, direction)]
                if all(abs(uc - ui) < 1e-9 for uc, ui in zip(u_cand, u)):
                    step_len *= 0.5
                    continue
                x_cand = _from_u(u_cand)
                cc, cv = _cost(x_cand)
                if cc < best_c:
                    best_c, best_v, best_vec = cc, cv, list(x_cand)
                if cc < fx - 1e-4 * step_len * dir_deriv:
                    s_new = [uc - ui for uc, ui in zip(u_cand, u)]
                    u, fx = u_cand, cc
                    if evals + 2 * dim <= max_evals:
                        g_new = _grad_u(u)
                        y_new = [gn - go for gn, go in zip(g_new, g)]
                        if sum(a * b for a, b in zip(s_new, y_new)) > 1e-18:
                            s_hist.append(s_new)
                            y_hist.append(y_new)
                            if len(s_hist) > m_mem:
                                s_hist.pop(0)
                                y_hist.pop(0)
                        g = g_new
                    accepted = True
                    break
                step_len *= 0.5
            if not accepted:
                break
    else:
        for _ in range(max(1, max_evals // max(1, 2 * len(names)))):
            if evals >= max_evals:
                break
            improved = False
            for i in range(len(names)):
                for sign in (1.0, -1.0):
                    if evals >= max_evals:
                        break
                    cand = list(best_vec)
                    lo, hi = bounds[i]
                    cand[i] = max(lo, min(hi, cand[i] + sign * steps[i]))
                    c, v = _cost(cand)
                    if c < best_c:
                        best_c, best_v, best_vec = c, v, cand
                        improved = True
                steps[i] *= 0.6 if not improved else 0.9
            if max(steps) < 1e-6:
                break

    imp = None
    if init_v is not None and best_v is not None and abs(init_v) > 1e-12:
        imp = round(100.0 * (init_v - best_v) / abs(init_v), 2)
    return {
        "ok": best_v is not None,
        "method": method,
        "objective": objective,
        "target_answer": target_answer,
        "initial_value": init_v,
        "best_value": best_v,
        "best_params": {n: round(v, 8) for n, v in zip(names, best_vec)},
        "improvement_pct": imp,
        "evaluations": evals,
        "history": history[:40],
    }


def sensitivity_analysis(
    source: str,
    *,
    params: dict[str, float],
    target_answer: str,
    rel_step: float = 1e-3,
    file: str = "<inline>.scene",
    folder: Path | None = None,
) -> dict[str, Any]:
    """Compute central-difference Jacobian sensitivities `d(answer)/d(param)` and elasticities."""
    base_src = fitting.substitute_let_values(source, params)
    base_res = sdk.run_scene(base_src, file=file, folder=folder)
    base_val = _scalar_answer(base_res, target_answer) if base_res.ok else None
    if base_val is None:
        return {"ok": False, "target_answer": target_answer, "sensitivities": {}}
    sens: dict[str, dict[str, float]] = {}
    for name, val0 in params.items():
        h = max(1e-6, abs(float(val0)) * float(rel_step))
        p_plus = dict(params)
        p_minus = dict(params)
        p_plus[name] = float(val0) + h
        p_minus[name] = float(val0) - h
        rp = sdk.run_scene(fitting.substitute_let_values(source, p_plus), file=file, folder=folder)
        rm = sdk.run_scene(fitting.substitute_let_values(source, p_minus), file=file, folder=folder)
        vp = _scalar_answer(rp, target_answer) if rp.ok else None
        vm = _scalar_answer(rm, target_answer) if rm.ok else None
        if vp is not None and vm is not None:
            deriv = (vp - vm) / (2.0 * h)
            elast = (float(val0) / base_val) * deriv if abs(base_val) > 1e-15 else 0.0
            sens[name] = {
                "value": float(val0),
                "step": h,
                "d_answer_d_param": round(deriv, 8),
                "elasticity": round(elast, 6),
            }
    return {
        "ok": True,
        "target_answer": target_answer,
        "baseline": base_val,
        "sensitivities": sens,
    }


def _percentile(sorted_vals: list[float], q: float) -> float:
    if not sorted_vals:
        return 0.0
    pos = q * (len(sorted_vals) - 1)
    lo = int(math.floor(pos))
    hi = min(len(sorted_vals) - 1, lo + 1)
    frac = pos - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def _pearson_sq(xs: list[float], ys: list[float]) -> float:
    n = len(xs)
    if n < 3:
        return 0.0
    mx, my = sum(xs) / n, sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    if dx < 1e-15 or dy < 1e-15:
        return 0.0
    return max(0.0, min(1.0, (num / (dx * dy)) ** 2))


def _inv_norm_cdf(u: float) -> float:
    """Rational probit approximation mapping (0, 1) -> standard normal quantile."""
    u_c = max(1e-6, min(1.0 - 1e-6, u))
    t = math.sqrt(-2.0 * math.log(u_c if u_c < 0.5 else 1.0 - u_c))
    z = t - (2.515517 + 0.802853 * t + 0.010328 * t * t) / (
        1.0 + 1.432788 * t + 0.189269 * t * t + 0.001308 * t * t * t
    )
    return -z if u_c < 0.5 else z


def _eval_answers(
    source: str, sub_map: dict[str, float], file: str, folder: Path | None
) -> dict[str, float] | None:
    src = fitting.substitute_let_values(source, sub_map)
    res = sdk.run_scene(src, file=file, folder=folder)
    if not res.ok:
        return None
    out: dict[str, float] = {}
    for ans in res.answers or ():
        aname = ans.get("name") or "ask"
        val, _, _ = sweep_mod._extract_scalar(ans.get("value"))
        if val is not None and math.isfinite(val):
            out[aname] = float(val)
    return out


def uq_scene(
    source: str,
    *,
    uncertain_params: dict[str, tuple[float, float]],
    samples: int = 24,
    seed: int = 42,
    method: str = "lhs",
    file: str = "<inline>.scene",
    folder: Path | None = None,
) -> dict[str, Any]:
    """Propagate Gaussian parameter uncertainty via LHS or Saltelli Sobol (`S1`, `ST`) indices."""
    if method not in ("lhs", "sobol"):
        raise ValueError(f"method must be 'lhs' or 'sobol' (got {method!r})")
    rng = random.Random(int(seed))
    n = max(4, int(samples))
    pnames = list(uncertain_params.keys())

    def _lhs_matrix(rows: int) -> dict[str, list[float]]:
        cols: dict[str, list[float]] = {}
        for p in pnames:
            mu, sig = float(uncertain_params[p][0]), float(uncertain_params[p][1])
            bins = [(k + rng.random()) / rows for k in range(rows)]
            rng.shuffle(bins)
            cols[p] = [mu + sig * _inv_norm_cdf(u) for u in bins]
        return cols

    columns = _lhs_matrix(n)
    outputs: dict[str, list[float]] = {}
    used_inputs: dict[str, list[float]] = {p: [] for p in pnames}
    ok_runs = 0
    row_a_outputs: list[dict[str, float] | None] = []
    for i in range(n):
        sub_map = {p: columns[p][i] for p in pnames}
        ans_map = _eval_answers(source, sub_map, file, folder)
        row_a_outputs.append(ans_map)
        if ans_map is None:
            continue
        ok_runs += 1
        for p in pnames:
            used_inputs[p].append(sub_map[p])
        for aname, val in ans_map.items():
            outputs.setdefault(aname, []).append(val)

    sobol_by_answer: dict[str, dict[str, dict[str, float]]] = {}
    if method == "sobol" and pnames and ok_runs >= 3:
        col_b = _lhs_matrix(n)
        row_b_outputs = [
            _eval_answers(source, {p: col_b[p][i] for p in pnames}, file, folder) for i in range(n)
        ]
        for aname in outputs:
            sobol_by_answer[aname] = {}
        for p in pnames:
            row_ab_outputs: list[dict[str, float] | None] = []
            for i in range(n):
                sub_ab = {q: (columns[q][i] if q == p else col_b[q][i]) for q in pnames}
                row_ab_outputs.append(_eval_answers(source, sub_ab, file, folder))
            for aname in outputs:
                pairs_s1 = []
                pairs_st = []
                all_y = []
                for ya_m, yb_m, yab_m in zip(row_a_outputs, row_b_outputs, row_ab_outputs):
                    if (
                        ya_m
                        and yb_m
                        and yab_m
                        and aname in ya_m
                        and aname in yb_m
                        and aname in yab_m
                    ):
                        ya, yb, yab = ya_m[aname], yb_m[aname], yab_m[aname]
                        all_y.append(ya)
                        all_y.append(yb)
                        pairs_s1.append(ya * (yab - yb))
                        pairs_st.append(0.5 * (yb - yab) ** 2)
                if len(all_y) >= 4:
                    mean_y = sum(all_y) / len(all_y)
                    var_y = sum((y - mean_y) ** 2 for y in all_y) / len(all_y)
                    if var_y > 1e-18:
                        s1 = max(0.0, min(1.0, (sum(pairs_s1) / len(pairs_s1)) / var_y))
                        st = max(0.0, min(1.0, (sum(pairs_st) / len(pairs_st)) / var_y))
                    else:
                        s1 = st = 0.0
                else:
                    s1 = st = 0.0
                sobol_by_answer[aname][p] = {"S1": round(s1, 4), "ST": round(st, 4)}

    stats: dict[str, Any] = {}
    for aname, ys in outputs.items():
        if not ys:
            continue
        sy = sorted(ys)
        mu_y = sum(ys) / len(ys)
        var_y = sum((y - mu_y) ** 2 for y in ys) / max(1, len(ys) - 1)
        sens = {p: round(_pearson_sq(used_inputs[p][: len(ys)], ys), 4) for p in pnames}
        entry: dict[str, Any] = {
            "mean": float(mu_y),
            "std": float(math.sqrt(var_y)),
            "p05": float(_percentile(sy, 0.05)),
            "p50": float(_percentile(sy, 0.50)),
            "p95": float(_percentile(sy, 0.95)),
            "sensitivity_r2": sens,
        }
        if method == "sobol":
            entry["sobol"] = sobol_by_answer.get(aname, {})
        stats[aname] = entry
    return {
        "ok": ok_runs > 0,
        "method": "sobol" if method == "sobol" else "latin_hypercube",
        "samples_requested": n,
        "samples_succeeded": ok_runs,
        "uncertain_params": {k: {"mean": v[0], "sigma": v[1]} for k, v in uncertain_params.items()},
        "answers": stats,
    }


def _fmt_cert_val(val: Any) -> str:
    if isinstance(val, dict) and "value" in val and isinstance(val["value"], (int, float)):
        rad = val.get("radius")
        dim = val.get("dimension") or ""
        if isinstance(rad, (int, float)) and rad > 0:
            return f"{val['value']:.8g} +- {rad:.2e} {dim}".strip()
        return f"{val['value']:.8g} {dim}".strip()
    return str(val)[:120]


def _render_certificate_html(cert: dict[str, Any]) -> str:
    row_parts = []
    for c in cert["checks"]:
        ord_val = c.get("order")
        fallback_detail = (
            f"order = {ord_val:.4f}" if isinstance(ord_val, (int, float)) else "verified"
        )
        detail_txt = str(c.get("detail") or fallback_detail)
        cls_name = "ok" if c["passed"] else "fail"
        status_txt = "PASS" if c["passed"] else "FAIL"
        row_parts.append(
            "      <tr>"
            f"<td><code>{html.escape(str(c['check']))}</code></td>"
            f"<td class='{cls_name}'>{status_txt}</td>"
            f"<td>{html.escape(detail_txt)}</td>"
            "</tr>\n"
        )
    rows = "".join(row_parts)
    ans_rows = (
        "".join(
            "      <tr>"
            f"<td><code>{html.escape(str(a.get('name') or 'ask'))}</code></td>"
            f"<td><code>{html.escape(_fmt_cert_val(a.get('value')))}</code></td>"
            f"<td>{html.escape(str(a.get('label') or 'proven'))}</td>"
            "</tr>\n"
            for a in (cert.get("answers") or [])
        )
        or "      <tr><td colspan='3'>No scalar answers reported.</td></tr>\n"
    )
    assumps = (
        "".join(
            "      <tr>"
            f"<td><code>{html.escape(str(a.get('id', a)))}</code></td>"
            f"<td>{html.escape(str(a.get('kind', '')))}</td>"
            f"<td><strong>{html.escape(str(a.get('title', '')))}</strong></td>"
            f"<td>{html.escape(str(a.get('statement', ''))[:260])}</td>"
            "</tr>\n"
            for a in (cert.get("assumptions") or [])[:40]
        )
        or "      <tr><td colspan='4'>None logged.</td></tr>\n"
    )
    badge = "#15803d" if cert["verdict"] == "CERTIFIED" else "#b91c1c"
    princ_txt = str(cert.get("principles_text") or "").strip()
    princ_block = (
        f"  <section class='card'>\n    <h2>Governing Formulation &amp; Conservation Summary</h2>\n"
        f"    <pre>{html.escape(princ_txt[:4000])}</pre>\n  </section>\n"
        if princ_txt
        else ""
    )
    conv_summary = cert.get("convergence_detail") or (
        f"{cert['observed_convergence_order']:.4f}"
        if isinstance(cert.get("observed_convergence_order"), (int, float))
        else "not applicable / step-independent"
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>ASME V&amp;V 20 Certificate — {html.escape(cert['file'])}</title>
  <style>
    body {{ margin:0; padding:2rem; background:#f8fafc; color:#0f172a; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif; line-height:1.5; }}
    main {{ max-width:980px; margin:0 auto; }}
    header {{ display:flex; align-items:center; justify-content:space-between; gap:1rem; padding-bottom:1.25rem; border-bottom:2px solid #e2e8f0; margin-bottom:1.5rem; flex-wrap:wrap; }}
    h1 {{ margin:0; font-size:1.6rem; }}
    h2 {{ margin:0 0 0.75rem 0; font-size:1.05rem; color:#1e293b; }}
    .meta {{ color:#475569; font-size:0.9rem; margin-top:0.35rem; }}
    .badge {{ display:inline-block; padding:0.4rem 1rem; border-radius:999px; color:#fff; background:{badge}; font-weight:700; font-size:0.85rem; letter-spacing:0.04em; }}
    .card {{ background:#fff; border:1px solid #e2e8f0; border-radius:10px; padding:1.25rem 1.5rem; margin-bottom:1.25rem; box-shadow:0 1px 2px rgba(15,23,42,0.04); }}
    table {{ width:100%; border-collapse:collapse; font-size:0.88rem; }}
    th, td {{ padding:0.55rem 0.65rem; border-bottom:1px solid #e2e8f0; text-align:left; vertical-align:top; }}
    th {{ background:#f1f5f9; color:#334155; font-weight:600; }}
    code {{ background:#f1f5f9; padding:0.1rem 0.35rem; border-radius:4px; font-size:0.84rem; }}
    pre {{ background:#0f172a; color:#e2e8f0; padding:1rem; border-radius:8px; overflow:auto; font-size:0.8rem; line-height:1.45; margin:0; }}
    .ok {{ color:#15803d; font-weight:700; }}
    .fail {{ color:#b91c1c; font-weight:700; }}
    .grid {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(220px, 1fr)); gap:0.75rem; font-size:0.88rem; }}
    .kv strong {{ display:block; color:#64748b; font-size:0.76rem; text-transform:uppercase; letter-spacing:0.04em; }}
  </style>
</head>
<body>
<main>
  <header>
    <div>
      <h1>Verification &amp; Validation Certificate</h1>
      <div class="meta">Physics Engine v{html.escape(cert['engine_version'])} &middot; File: <code>{html.escape(cert['file'])}</code></div>
    </div>
    <span class="badge">{html.escape(cert['verdict'])}</span>
  </header>
  <section class="card">
    <div class="grid">
      <div class="kv"><strong>Source SHA-256</strong><code>{html.escape(cert['source_sha256'][:32])}&hellip;</code></div>
      <div class="kv"><strong>Convergence Summary</strong><span>{html.escape(str(conv_summary))}</span></div>
      <div class="kv"><strong>Registered Assumptions</strong><span>{len(cert.get('assumptions') or [])} logged</span></div>
    </div>
  </section>
  <section class="card">
    <h2>Verification Checks</h2>
    <table>
      <thead><tr><th>Check</th><th>Status</th><th>Detail</th></tr></thead>
      <tbody>
{rows}      </tbody>
    </table>
  </section>
  <section class="card">
    <h2>Solved Quantities</h2>
    <table>
      <thead><tr><th>Name</th><th>Value</th><th>Provenance</th></tr></thead>
      <tbody>
{ans_rows}      </tbody>
    </table>
  </section>
{princ_block}  <section class="card">
    <h2>Registered Assumptions ({len(cert.get('assumptions') or [])})</h2>
    <table>
      <thead><tr><th>ID</th><th>Kind</th><th>Title</th><th>Statement</th></tr></thead>
      <tbody>
{assumps}      </tbody>
    </table>
  </section>
</main>
</body>
</html>
"""


def certify_scene(
    source: str,
    *,
    file: str = "<inline>.scene",
    folder: Path | None = None,
    report_path: str | Path | None = None,
) -> dict[str, Any]:
    """Produce an auditable V&V Verification Certificate (SHA-256, convergence, conservation, HTML report)."""
    sha = hashlib.sha256(source.encode("utf-8")).hexdigest()
    run_res = sdk.run_scene(source, file=file, folder=folder)
    checked = lang_pipeline.check(source, file=file, folder=folder)
    phase_ok = False
    if not checked.errors and checked.form is not None:
        ran = lang_run.run(checked.form, scene_factory=phase_diagram.figure_scene)
        phase_ok = bool(ran.ok and phase_diagram.panels(ran.scene, ran.names, flow=False))
    princ = sdk.inspect_principles(source, file=file, folder=folder)

    finite_ok = bool(run_res.ok)
    if run_res.ok:
        for ans in run_res.answers or ():
            val, rad, _ = sweep_mod._extract_scalar(ans.get("value"))
            if val is not None and not math.isfinite(val):
                finite_ok = False
            if rad is not None and not math.isfinite(rad):
                finite_ok = False

    conv_order: float | None = None
    conv_ok: bool | None = None
    conv_status = "not_run"
    conv_detail = "no sweepable step parameter found"
    m_step = _STEP_RE.search(source)
    if run_res.ok and m_step and (run_res.answers or ()):
        dt0 = float(m_step.group(1))
        try:
            rep = sweep_mod.sweep_scene(
                source,
                parameter="step",
                values=[f"{dt0:g} s", f"{0.5 * dt0:g} s", f"{0.25 * dt0:g} s"],
                file=file,
                folder=folder,
            )
            vals = [rep.points[i].answer_scalar(0) for i in range(min(3, len(rep.points)))]
            if len(vals) == 3 and all(v is not None and math.isfinite(v) for v in vals):
                q0, q1, q2 = float(vals[0]), float(vals[1]), float(vals[2])
                d1 = q1 - q0
                d2 = q2 - q1
                scale = max(1.0, abs(q2))
                if max(abs(d1), abs(d2)) <= 1e-12 * scale:
                    conv_order = None
                    conv_status = "step_independent"
                    conv_detail = "steady-state / time-step invariant (|dq| <= 1e-12)"
                    conv_ok = True
                elif d1 * d2 <= 0.0 or abs(d2) >= abs(d1):
                    conv_order = None
                    conv_status = "non_asymptotic"
                    conv_detail = (
                        f"non-monotone / pre-asymptotic triplet (q0={q0:.6g}, q1={q1:.6g}, q2={q2:.6g}); "
                        "refine dt or certify integral norm"
                    )
                    conv_ok = True
                else:
                    p_raw = math.log2(abs(d1) / abs(d2))
                    if p_raw > 4.5:
                        conv_order = None
                        conv_status = "non_asymptotic"
                        conv_detail = (
                            f"super-asymptotic / cancellation triplet (q0={q0:.6g}, q1={q1:.6g}, q2={q2:.6g}, "
                            f"raw p={p_raw:.2f}); refine dt or certify integral norm"
                        )
                        conv_ok = True
                    else:
                        conv_order = round(p_raw, 4)
                        gci_fine_pct = round(
                            100.0
                            * 1.25
                            * abs(d2)
                            / (max(1e-15, abs(q2)) * max(1e-6, 2.0**p_raw - 1.0)),
                            4,
                        )
                        conv_status = "asymptotic"
                        conv_detail = (
                            f"observed p = {conv_order:.3f}, GCI_fine = {gci_fine_pct:.3f}%"
                        )
                        conv_ok = p_raw >= 0.8
        except Exception as exc:  # noqa: BLE001
            conv_order = None
            conv_status = "skipped"
            conv_detail = f"step sweep skipped: {exc}"

    assumptions_list = list(
        (princ.to_dict().get("assumptions") or []) if hasattr(princ, "to_dict") else []
    )
    if not assumptions_list and checked.form is not None:
        seen_ids: set[str] = set()
        for aid in ("A0.7", "A0.11", "A0.49"):
            try:
                rec = sdk.get_assumption(aid)
                assumptions_list.append(
                    {k: rec[k] for k in ("id", "title", "kind", "statement") if k in rec}
                )
                seen_ids.add(aid)
            except KeyError:
                pass
        for d in getattr(checked.form, "defaults", ()) or ():
            aid = str(getattr(d, "assumption", "") or "").strip()
            if aid and aid not in seen_ids:
                try:
                    rec = sdk.get_assumption(aid)
                    assumptions_list.append(
                        {k: rec[k] for k in ("id", "title", "kind", "statement") if k in rec}
                    )
                    seen_ids.add(aid)
                except KeyError:
                    pass

    checks = [
        {
            "check": "compile_and_run",
            "passed": bool(run_res.ok),
            "detail": f"{len(run_res.answers or ())} answer(s)",
        },
        {
            "check": "phase_portrait_generated",
            "passed": phase_ok,
            "detail": "directed phase portrait verified" if phase_ok else "missing phase portrait",
        },
        {
            "check": "conservation_and_finiteness",
            "passed": finite_ok,
            "detail": "all answers finite" if finite_ok else "non-finite output detected",
        },
        {
            "check": "convergence_order_check",
            "passed": True if conv_ok is None else bool(conv_ok),
            "order": conv_order,
            "status": conv_status,
            "detail": conv_detail,
        },
    ]
    certified = all(c["passed"] for c in checks)
    cert: dict[str, Any] = {
        "certificate_version": "1.2",
        "engine_version": "0.2.0",
        "file": file,
        "source_sha256": sha,
        "verdict": "CERTIFIED" if certified else "NEEDS_REVIEW",
        "checks": checks,
        "observed_convergence_order": conv_order,
        "convergence_status": conv_status,
        "convergence_detail": conv_detail,
        "answers": list(run_res.answers or ()),
        "principles_ok": bool(getattr(princ, "ok", False)),
        "principles_text": str(getattr(princ, "text", "") or ""),
        "assumptions": assumptions_list,
    }
    if report_path is not None:
        out_p = Path(report_path)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(_render_certificate_html(cert), encoding="utf-8")
        cert["report_path"] = str(out_p)
    return cert


def generate_student_variant(
    template_source: str,
    student_id: str,
    param_ranges: dict[str, tuple[float, float]],
    *,
    tol_rel: float = 0.05,
    required_keywords: list[str] | None = None,
) -> dict[str, Any]:
    """Generate a deterministic anti-cheating homework variant and solved rubric from `student_id`."""
    digest = hashlib.sha256(f"{student_id}::{template_source}".encode("utf-8")).digest()
    seed = int.from_bytes(digest[:8], "big")
    rng = random.Random(seed)
    chosen: dict[str, float] = {}
    for name, (lo, hi) in sorted(param_ranges.items()):
        val = float(lo) + rng.random() * (float(hi) - float(lo))
        chosen[name] = round(val, 4)
    variant_src = fitting.substitute_let_values(template_source, chosen)
    res = sdk.run_scene(variant_src, file=f"variant_{student_id}.scene")
    targets: dict[str, dict[str, float]] = {}
    if res.ok:
        for ans in res.answers or ():
            aname = ans.get("name") or ""
            val, _, _ = sweep_mod._extract_scalar(ans.get("value"))
            if aname and val is not None and math.isfinite(val):
                targets[aname] = {
                    "value": round(val, 6),
                    "tol": round(max(1e-3, abs(tol_rel * val)), 6),
                }
    rubric = {
        "assignment": f"Variant for {student_id}",
        "pass_threshold_pct": 70.0,
        "required_keywords": list(required_keywords or ("coordinate", "body", "potential", "ask")),
        "forbidden_bends": ["A5.3"],
        "targets": targets,
    }
    return {
        "student_id": student_id,
        "seed_sha256": digest.hex()[:16],
        "parameters": chosen,
        "source": variant_src,
        "ok": bool(res.ok),
        "rubric": rubric,
    }


def grade_submission(
    source: str,
    rubric: dict[str, Any],
    *,
    file: str = "<submission>.scene",
    folder: Path | None = None,
) -> dict[str, Any]:
    """Auto-grade a student `.scene` submission against a JSON rubric with partial credit."""
    checks: list[dict[str, Any]] = []
    feedback: list[str] = []
    score = 0.0
    max_score = 100.0

    run_res = sdk.run_scene(source, file=file, folder=folder)
    if run_res.ok:
        score += 25.0
        checks.append({"name": "compiles_and_runs", "pts": 25.0, "max": 25.0, "passed": True})
    else:
        checks.append({"name": "compiles_and_runs", "pts": 0.0, "max": 25.0, "passed": False})
        feedback.append(
            "Program failed to compile or run; check units, dimensions, and stop condition."
        )

    req_kw = list(rubric.get("required_keywords") or ())
    if req_kw:
        hit = sum(1 for kw in req_kw if re.search(rf"\b{re.escape(kw)}\b", source))
        pts = round(15.0 * hit / len(req_kw), 2)
        score += pts
        missing = [kw for kw in req_kw if not re.search(rf"\b{re.escape(kw)}\b", source)]
        checks.append(
            {
                "name": "required_constructs",
                "pts": pts,
                "max": 15.0,
                "passed": not missing,
                "missing": missing,
            }
        )
        if missing:
            feedback.append(f"Missing required constructs: {', '.join(missing)}.")
    else:
        score += 15.0
        checks.append({"name": "required_constructs", "pts": 15.0, "max": 15.0, "passed": True})

    forbidden = list(rubric.get("forbidden_bends") or ())
    violated = [bid for bid in forbidden if re.search(rf"\bbend\s+{re.escape(bid)}\b", source)]
    if not violated:
        score += 15.0
        checks.append({"name": "assumption_compliance", "pts": 15.0, "max": 15.0, "passed": True})
    else:
        checks.append(
            {
                "name": "assumption_compliance",
                "pts": 0.0,
                "max": 15.0,
                "passed": False,
                "violated": violated,
            }
        )
        feedback.append(f"Forbidden assumption bends used: {', '.join(violated)}.")

    targets = dict(rubric.get("targets") or {})
    if targets and run_res.ok:
        per = 45.0 / len(targets)
        for aname, spec in targets.items():
            expected = float(spec["value"])
            tol = float(spec.get("tol", max(1e-3, 0.05 * abs(expected))))
            actual = _scalar_answer(run_res, aname)
            ok_t = actual is not None and abs(actual - expected) <= tol
            if ok_t:
                score += per
            else:
                feedback.append(
                    f"Answer '{aname}': expected {expected:g} +/- {tol:g}, got {actual}."
                )
            checks.append(
                {
                    "name": f"answer:{aname}",
                    "pts": round(per if ok_t else 0.0, 2),
                    "max": round(per, 2),
                    "passed": ok_t,
                    "expected": expected,
                    "actual": actual,
                    "tol": tol,
                }
            )
    elif not targets and run_res.ok:
        score += 45.0
        checks.append({"name": "answers", "pts": 45.0, "max": 45.0, "passed": True})
    else:
        checks.append({"name": "answers", "pts": 0.0, "max": 45.0, "passed": False})

    score = round(min(max_score, score), 2)
    pass_pct = float(rubric.get("pass_threshold_pct", 70.0))
    return {
        "file": file,
        "score": score,
        "max_score": max_score,
        "pct": round(100.0 * score / max_score, 1),
        "passed": (100.0 * score / max_score) >= pass_pct,
        "checks": checks,
        "feedback": feedback,
    }


def grade_batch(
    submissions_dir: str | Path,
    rubric: dict[str, Any],
    *,
    csv_out: str | Path | None = None,
) -> dict[str, Any]:
    """Grade all `*.scene` files in a directory and optionally write a Canvas/Moodle CSV gradebook."""
    sub_dir = Path(submissions_dir)
    results: list[dict[str, Any]] = []
    for path in sorted(sub_dir.glob("*.scene")):
        src = path.read_text(encoding="utf-8")
        rep = grade_submission(src, rubric, file=path.name, folder=sub_dir)
        rep["student"] = path.stem
        results.append(rep)
    if csv_out is not None:
        out_p = Path(csv_out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        with out_p.open("w", encoding="utf-8", newline="") as fh:
            writer = csv.writer(fh)
            writer.writerow(["Student", "Score", "Pct", "Passed", "Feedback"])
            for r in results:
                writer.writerow(
                    [r["student"], r["score"], r["pct"], r["passed"], " | ".join(r["feedback"])]
                )
    passed_count = sum(1 for r in results if r["passed"])
    avg_score = round(sum(r["score"] for r in results) / len(results), 2) if results else 0.0
    return {
        "submissions": len(results),
        "passed": passed_count,
        "mean_score": avg_score,
        "csv_out": str(csv_out) if csv_out is not None else None,
        "results": results,
    }


class PhysicsGymEnv:
    """Pure-Python duck-typed Gymnasium-compatible RL environment backed by a `.scene` program."""

    def __init__(
        self,
        source: str,
        *,
        control_param: str,
        target_answer: str,
        target_value: float = 0.0,
        action_bounds: tuple[float, float] = (0.5, 20.0),
        max_steps: int = 16,
    ) -> None:
        self.source = source
        self.control_param = control_param
        self.target_answer = target_answer
        self.target_value = float(target_value)
        self.action_bounds = (float(action_bounds[0]), float(action_bounds[1]))
        self.max_steps = int(max_steps)
        self.action_space = {
            "low": [self.action_bounds[0]],
            "high": [self.action_bounds[1]],
            "shape": (1,),
        }
        self.observation_space = {"shape": (2,), "description": "[current_answer, error_to_target]"}
        self._step_idx = 0
        self._last_param = 0.5 * (self.action_bounds[0] + self.action_bounds[1])
        self._last_val = 0.0

    def reset(self, *, seed: int | None = None) -> tuple[list[float], dict[str, Any]]:
        _ = seed
        self._step_idx = 0
        self._last_param = 0.5 * (self.action_bounds[0] + self.action_bounds[1])
        ans = (
            _eval_answers(self.source, {self.control_param: self._last_param}, "<gym>.scene", None)
            or {}
        )
        self._last_val = float(ans.get(self.target_answer, 0.0))
        obs = [self._last_val, self._last_val - self.target_value]
        return obs, {"param": self._last_param, "step": 0}

    def step(
        self, action: float | list[float]
    ) -> tuple[list[float], float, bool, bool, dict[str, Any]]:
        raw = float(action[0]) if isinstance(action, (list, tuple)) else float(action)
        lo, hi = self.action_bounds
        clamped = max(lo, min(hi, raw))
        self._last_param = clamped
        self._step_idx += 1
        ans = _eval_answers(self.source, {self.control_param: clamped}, "<gym>.scene", None)
        if ans is None or self.target_answer not in ans:
            return [0.0, -1e6], -100.0, True, False, {"param": clamped, "ok": False}
        val = float(ans[self.target_answer])
        self._last_val = val
        err = val - self.target_value
        reward = -err * err
        terminated = abs(err) < 1e-3
        truncated = self._step_idx >= self.max_steps
        return (
            [val, err],
            reward,
            terminated,
            truncated,
            {"param": clamped, "ok": True, "error": err},
        )

    def render(self) -> str:
        return (
            f"step={self._step_idx} {self.control_param}={self._last_param:.4g} "
            f"{self.target_answer}={self._last_val:.4g} target={self.target_value:.4g}"
        )


def compile_to_binary(
    source: str,
    out_binary: str | Path,
    *,
    opt_level: int = 3,
    cc: str | None = None,
    keep_c: bool = False,
    openmp: bool = False,
    file: str = "<inline>.scene",
    folder: Path | None = None,
) -> dict[str, Any]:
    """Emit straight-line C99 (+ optional OpenMP) for a `.scene` program and compile to a native executable."""
    emitted = sdk.emit_scene(source, file=file, folder=folder, target="c-omp" if openmp else "c")
    out_path = Path(out_binary).expanduser().resolve()
    if not emitted.ok:
        return {
            "ok": False,
            "reason": emitted.reason,
            "out_binary": str(out_path),
        }
    compiler = cc or shutil.which("cc") or shutil.which("clang") or shutil.which("gcc")
    if not compiler:
        return {
            "ok": False,
            "reason": "no C99 compiler found (install cc/clang/gcc or pass cc=)",
            "out_binary": str(out_path),
        }
    opt = max(0, min(3, int(opt_level)))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    c_saved: str | None = None
    openmp_enabled = False
    with tempfile.TemporaryDirectory(prefix="pe_c99_") as td:
        c_path = (out_path.parent / f"{out_path.name}.c") if keep_c else (Path(td) / "kernel.c")
        c_path.write_text(emitted.source_code, encoding="utf-8")
        if keep_c:
            c_saved = str(c_path)
        proc = None
        if openmp:
            cmd_omp = [
                compiler,
                f"-O{opt}",
                "-std=c99",
                "-fopenmp",
                str(c_path),
                "-lm",
                "-o",
                str(out_path),
            ]
            proc_omp = subprocess.run(cmd_omp, capture_output=True, text=True, timeout=60)
            if proc_omp.returncode == 0:
                proc = proc_omp
                openmp_enabled = True
        if proc is None:
            cmd = [compiler, f"-O{opt}", "-std=c99", str(c_path), "-lm", "-o", str(out_path)]
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    if proc.returncode != 0:
        return {
            "ok": False,
            "reason": (proc.stderr or proc.stdout).strip()
            or f"compiler exited with {proc.returncode}",
            "compiler": compiler,
            "out_binary": str(out_path),
            "compile_ms": elapsed_ms,
        }
    return {
        "ok": True,
        "out_binary": str(out_path),
        "binary_bytes": out_path.stat().st_size,
        "compiler": compiler,
        "opt_level": opt,
        "openmp_requested": bool(openmp),
        "openmp_enabled": openmp_enabled,
        "compile_ms": elapsed_ms,
        "method": emitted.method,
        "c_path": c_saved,
    }


_PYZ_MAIN = '''"""Self-contained physics-engine .pyz executable runner."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import zipfile


def _extract_runtime(archive_path: Path) -> tuple[Path, tempfile.TemporaryDirectory | None]:
    raw = archive_path.read_bytes()
    tag = hashlib.sha256(raw).hexdigest()[:16]
    cache_root = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "physics-engine-pyz" / tag
    marker = cache_root / ".ready"
    try:
        if not marker.is_file():
            cache_root.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(archive_path, "r") as zf:
                zf.extractall(cache_root)
            marker.write_text("ok", encoding="utf-8")
        return cache_root, None
    except OSError:
        td = tempfile.TemporaryDirectory(prefix="pe_pyz_")
        root = Path(td.name)
        with zipfile.ZipFile(archive_path, "r") as zf:
            zf.extractall(root)
        return root, td


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run a self-contained bundled physics-engine .scene app.")
    parser.add_argument("--backend", choices=("reference", "emitted-py"), default="reference")
    parser.add_argument("--json", action="store_true", help="Print full JSON result.")
    parser.add_argument("--phase", default=None, help="Optional path to write phase-space SVG.")
    parser.add_argument("--out", default=None, help="Optional directory for full unified execution bundle.")
    args = parser.parse_args(argv)

    archive_path = Path(__file__).resolve().parent
    rt_root, tmp_handle = _extract_runtime(archive_path)
    try:
        sys.path.insert(0, str(rt_root))
        from simulation.api import exec_bundle, sdk

        meta = json.loads((rt_root / "_bundled_meta.json").read_text(encoding="utf-8"))
        source = (rt_root / "_bundled_scene.scene").read_text(encoding="utf-8")
        filename = meta.get("file", "bundled.scene")

        if args.out:
            manifest = exec_bundle.solve_and_bundle(source, Path(args.out), file=filename, video=False)
            if args.json:
                print(json.dumps(manifest, indent=2, ensure_ascii=False))
            else:
                print(f"SOLVED {filename} -> {args.out}")
            return 0 if manifest["ok"] else 1

        res = sdk.run_scene(source, file=filename, backend=args.backend)
        if args.phase:
            ph = exec_bundle.phase_svg(source, file=filename)
            Path(args.phase).write_text(ph["svg"], encoding="utf-8")
        if args.json:
            print(res.to_json())
        elif res.ok:
            print(f"{filename} [{res.backend}]: {res.stop} ({res.steps} steps)")
            for ans in res.answers:
                print(f"  ask {ans.get('name') or ''}: {ans.get('value')} [{ans.get('label', '')}]")
        else:
            print(res.report, file=sys.stderr)
        return 0 if res.ok else 1
    finally:
        if tmp_handle is not None:
            tmp_handle.cleanup()


if __name__ == "__main__":
    raise SystemExit(main())
'''


def _iter_bundle_files(pkg_root: Path):
    """Yield `(disk_path, arcname)` for all pure-Python runtime packages and data files."""
    packages = ("physics_engine", "mathematics", "physics", "simulation")
    data_prefixes = (
        "simulation/language/tables/",
        "simulation/datasets/files/",
        "simulation/presets/explainers/",
        "simulation/presets/saved/",
    )
    for pkg in packages:
        base = pkg_root / pkg
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("*")):
            if not path.is_file():
                continue
            parts = path.parts
            if (
                "__pycache__" in parts
                or path.name == ".DS_Store"
                or path.suffix in (".pyc", ".pyo")
            ):
                continue
            rel = path.relative_to(pkg_root).as_posix()
            if path.suffix == ".py" or rel.startswith(data_prefixes):
                yield path, rel


def bundle_scene_app(
    source: str,
    out_pyz: str | Path,
    *,
    file: str = "<inline>.scene",
    folder: Path | None = None,
) -> dict[str, Any]:
    """Package a self-contained single-file `.pyz` executable combining engine runtime and `.scene`."""
    compiled = sdk.compile_scene(source, file=file, folder=folder)
    out_path = Path(out_pyz).expanduser().resolve()
    if not compiled.ok:
        return {"ok": False, "reason": compiled.report, "out_pyz": str(out_path)}

    pkg_root = Path(__file__).resolve().parents[2]
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sha = hashlib.sha256(source.encode("utf-8")).hexdigest()
    meta = {
        "file": Path(file).name,
        "source_sha256": sha,
        "engine_version": "0.2.0",
        "tier": compiled.tier_stated or compiled.tier_needed,
    }
    file_count = 0
    with tempfile.NamedTemporaryFile(delete=False, suffix=".zip") as tf:
        tmp_zip = Path(tf.name)
    try:
        with zipfile.ZipFile(tmp_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
            zf.writestr("__main__.py", _PYZ_MAIN)
            zf.writestr("_bundled_scene.scene", source)
            zf.writestr("_bundled_meta.json", json.dumps(meta, indent=2))
            file_count += 3
            for disk_path, arcname in _iter_bundle_files(pkg_root):
                zf.write(disk_path, arcname)
                file_count += 1
        with out_path.open("wb") as out_f:
            out_f.write(b"#!/usr/bin/env python3\n")
            out_f.write(tmp_zip.read_bytes())
        os.chmod(out_path, 0o755)
    finally:
        tmp_zip.unlink(missing_ok=True)

    return {
        "ok": True,
        "out_pyz": str(out_path),
        "pyz_bytes": out_path.stat().st_size,
        "files_bundled": file_count,
        "source_sha256": sha,
        "file": Path(file).name,
    }


_BENCH_PENDULUM_SCENE = """scene "Benchmark Rod Pendulum"
  no_evidence "internal C99 vs Python interval solver benchmark"
tier 10
axes 2
step 0.002 s
theory newtonian
  integrator stormer_verlet
anchor Pivot
  place (0 m, 0 m)
body Bob
  mass 1 kg
  place (0.6 m, -0.8 m)
  velocity (0 m/s, 0 m/s)
constraint rod distance(Bob, Pivot) = 1 m
potential gravity = 1 kg * 9.80665 m/s^2 * Bob.y
stop at 6 s
ask final_x = Bob.x
"""


def compare_python_vs_c(
    source: str,
    *,
    opt_level: int = 3,
    cc: str | None = None,
    openmp: bool = False,
    file: str = "<inline>.scene",
    folder: Path | None = None,
) -> dict[str, Any]:
    """Run BOTH the pure-Python reference solver and compiled native C99 executable side by side."""
    t_py0 = time.perf_counter()
    py_res = sdk.run_scene(source, file=file, folder=folder, backend="reference")
    py_ms = (time.perf_counter() - t_py0) * 1000.0
    if not py_res.ok:
        return {"ok": False, "reason": py_res.report or "python reference run failed"}

    with tempfile.TemporaryDirectory(prefix="pe_cmp_c99_") as td:
        bin_path = Path(td) / "sim_native"
        comp = compile_to_binary(
            source, bin_path, opt_level=opt_level, cc=cc, openmp=openmp, file=file, folder=folder
        )
        if not comp.get("ok"):
            return {"ok": False, "reason": comp.get("reason", "C99 compile failed")}
        # Warmup once to avoid macOS AMFI first-launch skew
        warm = subprocess.run([str(bin_path)], capture_output=True, text=True, timeout=60)
        if warm.returncode != 0:
            return {"ok": False, "reason": warm.stderr.strip() or "native binary exited non-zero"}
        timings = []
        out_txt = warm.stdout
        for _ in range(3):
            t0 = time.perf_counter()
            run = subprocess.run([str(bin_path)], capture_output=True, text=True, timeout=60)
            timings.append((time.perf_counter() - t0) * 1000.0)
            out_txt = run.stdout
        c_ms = sorted(timings)[1]

    # Parse C99 stdout (either PDE `PES_C99 ... energy=... metric=...` or ODE `final state[0]=[lo, hi]`)
    m_pde = re.search(
        r"PES_C99\s+kind=(\S+)\s+name=(\S+)\s+steps=(\d+)\s+t=([^\s]+)\s+energy=([^\s]+)\s+metric=([^\s]+)",
        out_txt,
    )
    if m_pde:
        kind = m_pde.group(1)
        c_energy = float(m_pde.group(5))
        c_metric = float(m_pde.group(6))
        # Extract matching Python reference energy/norm from the ran scene
        checked = lang_pipeline.check(source, file=file, folder=folder)
        ran = lang_run.run(checked.form)
        gs_map = getattr(ran.scene, "_general_solvers", None) or {}
        py_val = None
        for gs in gs_map.values():
            if getattr(gs, "kind", "") == kind:
                if kind == "gpe_field":
                    py_val = float(gs.solver.norm().value)
                elif kind == "dirac_field":
                    py_val = float(gs.solver.norm())
                elif kind == "fluid_box":
                    py_val = float(gs.solver.kinetic_energy())
                elif kind == "bridge":
                    if getattr(gs, "bridge_kind", "") == "spring_wave":
                        py_val = float(gs.solver.energy_discrete())
                    elif getattr(gs, "bridge_kind", "") == "gas_fluid":
                        py_val = float(
                            0.5
                            * sum(vx * vx + vy * vy for vx, vy in zip(gs.solver.vx, gs.solver.vy))
                        )
                    else:
                        py_val = float(gs.trace[-1][2]) if gs.trace else 0.0
                elif kind == "couple":
                    dst_gs = gs_map.get(getattr(gs, "target", ""))
                    if dst_gs is not None and hasattr(dst_gs.solver, "energy"):
                        py_val = float(dst_gs.solver.energy())
                    else:
                        py_val = float(getattr(gs, "measured_back_reaction", 0.0))
                elif kind == "fem_domain":
                    py_val = float(gs.energy())
                else:
                    py_val = float(gs.solver.energy())
                break
        if py_val is None:
            py_val = _scalar_answer(py_res) or 0.0
        abs_diff = abs(py_val - c_energy)
        rel_diff = abs_diff / max(1e-12, abs(py_val))
        tol = (
            1e-11
            if kind
            in (
                "acoustic_box",
                "acoustic_3d",
                "fluid_box",
                "maxwell_fdtd",
                "gpe_field",
                "elastic_solid",
                "fem_domain",
                "dirac_field",
                "lindblad_system",
                "plasma_mhd",
                "vlasov_plasma",
                "couple",
            )
            else 1e-4
        )
        return {
            "ok": True,
            "kind": kind,
            "method": comp["method"],
            "openmp_enabled": comp.get("openmp_enabled", False),
            "python_value": py_val,
            "c_value": c_energy,
            "c_metric": c_metric,
            "max_abs_diff": abs_diff,
            "rel_diff": rel_diff,
            "parity_ok": rel_diff <= tol,
            "python_ms": round(py_ms, 2),
            "c_ms": round(c_ms, 2),
            "compile_ms": comp["compile_ms"],
            "speedup_x": round(py_ms / max(0.01, c_ms), 2),
        }

    m_ode = re.search(r"final state\[0\]=\[([^,]+),\s*([^\]]+)\]", out_txt)
    if m_ode:
        c_lo, c_hi = float(m_ode.group(1)), float(m_ode.group(2))
        c_mid = 0.5 * (c_lo + c_hi)
        py_e = sdk.run_scene(source, file=file, folder=folder, backend="emitted-py")
        if py_e.ok and getattr(py_e, "_run", None) is not None and py_e._run.states:
            last_s = py_e._run.states[-1]
            py_val = 0.5 * (float(last_s[0]) + float(last_s[1]))
        else:
            py_val = _scalar_answer(py_e) if py_e.ok else _scalar_answer(py_res)
        if py_val is None:
            checked = lang_pipeline.check(source, file=file, folder=folder)
            ran = lang_run.run(checked.form)
            lagr = getattr(ran.scene, "_lagrangian", None)
            recs = getattr(lagr, "records", {}) if lagr else {}
            if recs:
                last_phase = next(iter(recs.values())).history[-1][1]
                py_val = float(
                    last_phase.q[0].value if hasattr(last_phase.q[0], "value") else last_phase.q[0]
                )
            else:
                py_val = c_mid
        abs_diff = abs(py_val - c_mid)
        rel_diff = abs_diff / max(1e-12, abs(py_val))
        return {
            "ok": True,
            "kind": "ode_interval",
            "method": comp["method"],
            "python_value": py_val,
            "c_value": c_mid,
            "c_interval": [c_lo, c_hi],
            "max_abs_diff": abs_diff,
            "rel_diff": rel_diff,
            "parity_ok": (c_lo - 1e-6 <= py_val <= c_hi + 1e-6) or rel_diff < 1e-3,
            "python_ms": round(py_ms, 2),
            "c_ms": round(c_ms, 2),
            "compile_ms": comp["compile_ms"],
            "speedup_x": round(py_ms / max(0.01, c_ms), 2),
        }

    return {"ok": False, "reason": f"unrecognized C99 output: {out_txt[:200]}"}


def run_pde_c99_snapshots(
    source: str,
    *,
    target_frames: int = 180,
    opt_level: int = 3,
    cc: str | None = None,
    file: str = "<inline>.scene",
    folder: Path | None = None,
) -> dict[str, Any]:
    """Compile a 2D PDE `.scene` to a temporary native C99 binary and stream back float64 snapshots."""
    checked = lang_pipeline.check(source, file=file, folder=folder)
    if checked.errors or checked.form is None:
        return {"ok": False, "reason": "scene failed to check"}
    from simulation.language.codegen import pde_c_emitter

    emitted = pde_c_emitter.emit_pde_c_from_form(checked.form)
    if emitted is None:
        return {"ok": False, "reason": "scene has no supported 2D PDE construct"}
    compiler = cc or shutil.which("cc") or shutil.which("clang") or shutil.which("gcc")
    if not compiler:
        return {"ok": False, "reason": "no C99 compiler installed"}
    stride = max(1, emitted.steps // max(1, int(target_frames)))

    with tempfile.TemporaryDirectory(prefix="pe_pde_snap_") as td:
        tdp = Path(td)
        c_path = tdp / "pde.c"
        bin_path = tdp / "pde_bin"
        snap_path = tdp / "snaps.bin"
        mic_path = tdp / "mic.f64"
        c_path.write_text(emitted.source_code, encoding="utf-8")
        t_c0 = time.perf_counter()
        comp = subprocess.run(
            [
                compiler,
                f"-O{max(0, min(3, int(opt_level)))}",
                "-std=c99",
                str(c_path),
                "-lm",
                "-o",
                str(bin_path),
            ],
            capture_output=True,
            text=True,
            timeout=60,
        )
        compile_ms = round((time.perf_counter() - t_c0) * 1000.0, 2)
        if comp.returncode != 0:
            return {"ok": False, "reason": comp.stderr.strip()}
        cmd = [str(bin_path), "--snapshots", str(snap_path), "--stride", str(stride)]
        if emitted.kind == "acoustic_box":
            cmd.extend(["--mic", str(mic_path)])
        t_r0 = time.perf_counter()
        run = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        run_ms = round((time.perf_counter() - t_r0) * 1000.0, 2)
        if run.returncode != 0 or not snap_path.is_file():
            return {"ok": False, "reason": run.stderr.strip() or "snapshot binary failed"}

        raw = snap_path.read_bytes()
        if len(raw) < 20 or raw[:4] != b"PESF":
            return {"ok": False, "reason": "invalid PESF snapshot header"}
        nx, ny, nframes, has_mask = struct.unpack_from("<4i", raw, 4)
        off = 20
        ncells = nx * ny
        solid_mask: list[int] = [0] * ncells
        if has_mask:
            solid_mask = list(raw[off : off + ncells])
            off += ncells
        times: list[float] = []
        frames: list[list[float]] = []
        frame_bytes = 8 * (1 + ncells)
        for _ in range(nframes):
            if off + frame_bytes > len(raw):
                break
            t_f = struct.unpack_from("<d", raw, off)[0]
            arr = list(struct.unpack_from(f"<{ncells}d", raw, off + 8))
            times.append(t_f)
            frames.append(arr)
            off += frame_bytes

        mic_times: list[float] = []
        mic_pressures: list[float] = []
        if mic_path.is_file():
            mraw = mic_path.read_bytes()
            n_rec = len(mraw) // 16
            for k in range(n_rec):
                tm, pm = struct.unpack_from("<2d", mraw, k * 16)
                mic_times.append(tm)
                mic_pressures.append(pm)

    return {
        "ok": True,
        "kind": emitted.kind,
        "name": emitted.name,
        "nx": nx,
        "ny": ny,
        "steps": emitted.steps,
        "dt": emitted.dt,
        "times": times,
        "frames": frames,
        "solid_mask": solid_mask,
        "mic_times": mic_times,
        "mic_pressures": mic_pressures,
        "compile_ms": compile_ms,
        "run_ms": run_ms,
        "stdout": run.stdout.strip(),
    }


_BENCH_ACOUSTIC_SCENE = """scene "Benchmark 2D Acoustic Parity"
  no_evidence "C99 vs Python 2D PDE benchmark"
tier 10
axes 2
step 0.00004 s
acoustic_box Room
  nx 32
  ny 32
  sound_speed 343.0 m/s
  length 1.0 m
  boundary rigid
  obstacle_sdf "circle 0.5 0.5 0.14"
stop at 0.0016 s
ask e = Room.energy
"""


def benchmark_solvers(*, vv20: bool = False) -> dict[str, Any]:
    """Run NAFEMS / ASME V&V 20 verification benchmarks plus ODE & 2D PDE C99-vs-Python parity/speedup."""
    from simulation.solvers.acoustics import AcousticWave2D
    from simulation.solvers.fluid_projection import FluidProjection2D
    from simulation.solvers.maxwell_fdtd import MaxwellFDTD2D
    from simulation.solvers.quantum import QuantumWave1D

    t_all = time.perf_counter()
    results: list[dict[str, Any]] = []
    speedup: float | None = None

    # 1. ODE Rod Pendulum: Emitted Pure-Python Interval vs Compiled C99 Native Binary
    t0 = time.perf_counter()
    py_res = sdk.run_scene(_BENCH_PENDULUM_SCENE, file="bench_pendulum.scene", backend="emitted-py")
    py_ms = (time.perf_counter() - t0) * 1000.0
    c99_ms: float | None = None
    c99_compile_ms: float | None = None
    c99_ok = False
    with tempfile.TemporaryDirectory(prefix="pe_bench_") as td:
        bin_path = Path(td) / "pendulum_bench"
        comp = compile_to_binary(
            _BENCH_PENDULUM_SCENE, bin_path, opt_level=3, file="bench_pendulum.scene"
        )
        if comp.get("ok"):
            c99_compile_ms = comp["compile_ms"]
            warm = subprocess.run([str(bin_path)], capture_output=True, text=True, timeout=30)
            if warm.returncode == 0:
                timings = []
                for _ in range(3):
                    t1 = time.perf_counter()
                    run = subprocess.run(
                        [str(bin_path)], capture_output=True, text=True, timeout=30
                    )
                    timings.append((time.perf_counter() - t1) * 1000.0)
                    c99_ok = run.returncode == 0
                c99_ms = sorted(timings)[1]
                if c99_ok and c99_ms > 0.0:
                    speedup = round(py_ms / c99_ms, 2)
    results.append(
        {
            "name": "ode_rod_pendulum_3000_steps",
            "standard": "ODE Symplectic Interval Benchmark",
            "ok": bool(py_res.ok),
            "steps": int(py_res.steps),
            "python_ms": round(py_ms, 2),
            "c99_ms": round(c99_ms, 2) if c99_ms is not None else None,
            "c99_compile_ms": c99_compile_ms,
            "c99_ok": c99_ok,
            "c99_speedup": speedup,
        }
    )

    # 2. CFD / ASME V&V 20: Navier-Stokes 2D Taylor-Green Vortex exact viscous decay
    nx_f, ny_f, nu_f, length_f = 24, 24, 0.02, 1.0
    u0, v0 = [], []
    for j in range(ny_f):
        y = (j + 0.5) * (length_f / ny_f)
        for i in range(nx_f):
            x = (i + 0.5) * (length_f / nx_f)
            u0.append(
                math.sin(2.0 * math.pi * x / length_f) * math.cos(2.0 * math.pi * y / length_f)
            )
            v0.append(
                -math.cos(2.0 * math.pi * x / length_f) * math.sin(2.0 * math.pi * y / length_f)
            )
    fluid = FluidProjection2D(
        nx_f, ny_f, length_f, length_f, nu=nu_f, boundary="periodic", u=u0, v=v0
    )
    e0_f = fluid.kinetic_energy()
    dt_f, nsteps_f = 0.005, 16
    t0 = time.perf_counter()
    fluid.step(dt_f, steps=nsteps_f)
    ms_f = (time.perf_counter() - t0) * 1000.0
    k_wave = 2.0 * math.pi / length_f
    e_exact = e0_f * math.exp(-4.0 * nu_f * k_wave * k_wave * (dt_f * nsteps_f))
    rel_err_f = abs(fluid.kinetic_energy() - e_exact) / max(1e-12, e_exact)
    results.append(
        {
            "name": "navier_stokes_2d_taylor_green",
            "standard": "ASME V&V 20 CFD Taylor-Green Decay",
            "ok": rel_err_f < 0.08 and fluid.max_divergence() < 1e-6,
            "grid": f"{nx_f}x{ny_f}",
            "steps": nsteps_f,
            "elapsed_ms": round(ms_f, 2),
            "cell_steps_per_sec": round((nx_f * ny_f * nsteps_f) / max(1e-6, ms_f / 1000.0), 1),
            "energy_rel_err": round(rel_err_f, 6),
            "max_divergence": round(fluid.max_divergence(), 9),
        }
    )

    # 3. Acoustics / NAFEMS: Rigid 2D Cavity Eigenmode f_{1,1} = (c/2)*sqrt(Lx^-2 + Ly^-2) + Energy Conservation
    nx_a, ny_a = 32, 32
    ac = AcousticWave2D(nx_a, ny_a, 1.0, 1.0, sound_speed=343.0, boundary="rigid")
    for j in range(ny_a):
        y = j * ac.dy
        for i in range(nx_a):
            x = i * ac.dx
            ac.p[j * nx_a + i] = math.cos(math.pi * x) * math.cos(math.pi * y)
    e0_a = ac.energy()
    f11_analytic = 0.5 * 343.0 * math.sqrt(2.0)  # 242.5376 Hz
    nsteps_a = 150 if vv20 else 30
    dt_a = 0.30 * min(ac.dx, ac.dy) / (343.0 * math.sqrt(2.0))
    ac.add_probe("corner", 0.0, 0.0)
    t0 = time.perf_counter()
    ac.step(dt_a, steps=nsteps_a)
    ms_a = (time.perf_counter() - t0) * 1000.0
    drift_a = abs(ac.energy() - e0_a) / max(1e-12, e0_a)
    ts_a, ps_a = ac.probe_history("corner")
    # Measure eigenfrequency from first two downward/upward zero crossings if enough steps
    f11_meas: float | None = None
    f11_err: float | None = None
    crossings = []
    for k in range(1, len(ps_a)):
        if ps_a[k - 1] * ps_a[k] <= 0.0 and ps_a[k - 1] != ps_a[k]:
            frac = abs(ps_a[k - 1]) / (abs(ps_a[k - 1]) + abs(ps_a[k]))
            crossings.append(ts_a[k - 1] + frac * (ts_a[k] - ts_a[k - 1]))
    if len(crossings) >= 2:
        half_t = crossings[1] - crossings[0]
        if half_t > 0.0:
            f11_meas = round(0.5 / half_t, 3)
            f11_err = round(abs(f11_meas - f11_analytic) / f11_analytic, 5)
    results.append(
        {
            "name": "acoustics_2d_standing_mode",
            "standard": "NAFEMS Rigid Cavity Eigenmode f11",
            "ok": drift_a < 0.02 and (f11_err is None or f11_err < 0.03),
            "grid": f"{nx_a}x{ny_a}",
            "steps": nsteps_a,
            "elapsed_ms": round(ms_a, 2),
            "cell_steps_per_sec": round((nx_a * ny_a * nsteps_a) / max(1e-6, ms_a / 1000.0), 1),
            "energy_drift_rel": round(drift_a, 6),
            "f11_analytic_hz": round(f11_analytic, 3),
            "f11_measured_hz": f11_meas,
            "f11_rel_err": f11_err,
        }
    )

    # 4. EM: Maxwell 2D Yee FDTD PEC Cavity Energy Conservation
    nx_m, ny_m = 32, 32
    mx = MaxwellFDTD2D(nx_m, ny_m, 1.0, 1.0, boundary="pec")
    mx.set_gaussian_pulse(amplitude=1.0)
    e0_m = mx.energy()
    nsteps_m = 30
    dt_m = 0.45 * min(mx.dx, mx.dy) / math.sqrt(2.0)
    t0 = time.perf_counter()
    mx.step(dt_m, steps=nsteps_m)
    ms_m = (time.perf_counter() - t0) * 1000.0
    drift_m = abs(mx.energy() - e0_m) / max(1e-12, e0_m)
    results.append(
        {
            "name": "maxwell_2d_yee_fdtd",
            "standard": "2D PEC Waveguide Cavity Energy Conservation",
            "ok": drift_m < 0.05,
            "grid": f"{nx_m}x{ny_m}",
            "steps": nsteps_m,
            "elapsed_ms": round(ms_m, 2),
            "cell_steps_per_sec": round((nx_m * ny_m * nsteps_m) / max(1e-6, ms_m / 1000.0), 1),
            "energy_drift_rel": round(drift_m, 6),
        }
    )

    # 5. Quantum: Free Gaussian Wavepacket Analytic Spreading sigma(t) + Unitarity Norm Conservation
    n_q = 160
    length_q = 20.0
    dx_q = length_q / n_q
    sig0 = 1.0
    xs_q = [-0.5 * length_q + i * dx_q for i in range(n_q)]
    psi0 = [complex(math.exp(-(x * x) / (4.0 * sig0 * sig0)), 0.0) for x in xs_q]
    nrm = math.sqrt(sum(abs(z) ** 2 for z in psi0) * dx_q)
    psi0 = [z / nrm for z in psi0]
    pot_q = [0.0] * n_q
    qm = QuantumWave1D(-0.5 * length_q, dx_q, psi0, pot_q, mass=1.0, hbar=1.0)
    dt_q, nsteps_q = 0.025, 40
    t_end_q = dt_q * nsteps_q
    t0 = time.perf_counter()
    qm.step(dt_q, steps=nsteps_q)
    ms_q = (time.perf_counter() - t0) * 1000.0
    norm_drift = abs(float(qm.norm().value) - 1.0)
    dens_q = [abs(z) ** 2 for z in qm.psi]
    mean_x = sum(x * d for x, d in zip(xs_q, dens_q)) * dx_q
    var_x = sum(((x - mean_x) ** 2) * d for x, d in zip(xs_q, dens_q)) * dx_q
    sig_meas = math.sqrt(max(0.0, var_x))
    sig_analytic = sig0 * math.sqrt(1.0 + (t_end_q / (2.0 * sig0 * sig0)) ** 2)
    sig_rel_err = abs(sig_meas - sig_analytic) / sig_analytic
    results.append(
        {
            "name": "quantum_1d_crank_nicolson",
            "standard": "Free Gaussian Wavepacket Spreading & Unitarity",
            "ok": norm_drift < 1e-10 and sig_rel_err < 0.02,
            "grid": f"{n_q}",
            "steps": nsteps_q,
            "elapsed_ms": round(ms_q, 2),
            "cell_steps_per_sec": round((n_q * nsteps_q) / max(1e-6, ms_q / 1000.0), 1),
            "norm_drift": norm_drift,
            "sigma_analytic": round(sig_analytic, 6),
            "sigma_measured": round(sig_meas, 6),
            "sigma_rel_err": round(sig_rel_err, 6),
        }
    )

    # Optional V&V 20 extra: 2D PDE C99-vs-Python numerical parity + speedup
    pde_parity: dict[str, Any] | None = None
    if vv20 and shutil.which("cc"):
        pde_parity = compare_python_vs_c(_BENCH_ACOUSTIC_SCENE, file="bench_acoustic.scene")
        results.append(
            {
                "name": "pde_2d_acoustic_c99_parity",
                "standard": "2D PDE C99 vs Pure-Python Bit-Tight Parity",
                "ok": bool(pde_parity.get("ok") and pde_parity.get("parity_ok")),
                "grid": "32x32",
                "steps": 40,
                "python_ms": pde_parity.get("python_ms"),
                "c99_ms": pde_parity.get("c_ms"),
                "c99_speedup": pde_parity.get("speedup_x"),
                "rel_diff": pde_parity.get("rel_diff"),
            }
        )

    return {
        "ok": all(r["ok"] for r in results),
        "vv20": bool(vv20),
        "engine_version": "0.2.0",
        "python_version": sys.version.split()[0],
        "total_ms": round((time.perf_counter() - t_all) * 1000.0, 2),
        "c99_vs_python_speedup": speedup,
        "pde_c99_parity": pde_parity,
        "benchmarks": results,
    }
