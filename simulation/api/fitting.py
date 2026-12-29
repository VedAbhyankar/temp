"""Pure-Python inverse parameter estimation for .scene programs (fit_scene).

Fits named `let` parameters in a `.scene` program against target observations with standard
uncertainties by minimizing weighted chi-squared using a bounded Nelder-Mead simplex search
followed by finite-difference Gauss-Newton covariance estimation.

Zero third-party numeric dependencies; single-threaded (A0.49).
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from typing import Any

from simulation.api.sdk import run_scene

_LET_RE_CACHE: dict[str, re.Pattern[str]] = {}


def _let_pattern(name: str) -> re.Pattern[str]:
    pat = _LET_RE_CACHE.get(name)
    if pat is None:
        pat = re.compile(
            rf"^(\s*let\s+{re.escape(name)}\s*=\s*)([-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?)(.*)$",
            re.MULTILINE,
        )
        _LET_RE_CACHE[name] = pat
    return pat


def substitute_let_values(source: str, params: dict[str, float]) -> str:
    """Replace numeric values in `let <name> = <number><unit>` lines while preserving units."""
    updated = source
    for name, value in params.items():
        pat = _let_pattern(name)
        if not pat.search(updated):
            raise ValueError(f"parameter {name!r} was not found as a numeric `let` declaration")
        updated = pat.sub(lambda m, v=value: f"{m.group(1)}{v:.12g}{m.group(3)}", updated, count=1)
    return updated


def _invert_matrix(matrix: list[list[float]]) -> list[list[float]] | None:
    """Gauss-Jordan matrix inversion with partial pivoting; returns None if singular."""
    n = len(matrix)
    aug = [list(row) + [1.0 if i == j else 0.0 for j in range(n)] for i, row in enumerate(matrix)]
    for col in range(n):
        pivot_row = max(range(col, n), key=lambda r: abs(aug[r][col]))
        pivot = aug[pivot_row][col]
        if abs(pivot) < 1e-30:
            return None
        if pivot_row != col:
            aug[col], aug[pivot_row] = aug[pivot_row], aug[col]
        inv_pivot = 1.0 / pivot
        row_c = aug[col]
        for j in range(2 * n):
            row_c[j] *= inv_pivot
        for r in range(n):
            if r == col:
                continue
            factor = aug[r][col]
            if factor == 0.0:
                continue
            row_r = aug[r]
            for j in range(2 * n):
                row_r[j] -= factor * row_c[j]
    return [row[n:] for row in aug]


@dataclass(frozen=True)
class FitResult:
    """Structured outcome of `fit_scene` inverse parameter estimation."""

    ok: bool
    parameters: dict[str, float]
    uncertainties: dict[str, float | None]
    chi2: float
    dof: int
    reduced_chi2: float | None
    evaluations: int
    converged: bool
    predictions: dict[str, float]
    residuals: dict[str, float]
    fitted_source: str
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "ok": self.ok,
            "parameters": dict(self.parameters),
            "uncertainties": dict(self.uncertainties),
            "chi2": self.chi2,
            "dof": self.dof,
            "reduced_chi2": self.reduced_chi2,
            "evaluations": self.evaluations,
            "converged": self.converged,
            "predictions": dict(self.predictions),
            "residuals": dict(self.residuals),
            "fitted_source": self.fitted_source,
            "error": self.error,
        }


def _parse_targets(
    targets: dict[str, float | tuple[float, float] | dict[str, float]],
) -> dict[str, tuple[float, float]]:
    parsed: dict[str, tuple[float, float]] = {}
    for key, spec in targets.items():
        if isinstance(spec, dict):
            val = float(spec["value"])
            sig = float(spec.get("sigma", 1.0))
        elif isinstance(spec, (tuple, list)):
            val = float(spec[0])
            sig = float(spec[1]) if len(spec) > 1 else 1.0
        else:
            val = float(spec)
            sig = 1.0
        if sig <= 0.0:
            raise ValueError(f"target {key!r} sigma must be positive, got {sig}")
        parsed[key] = (val, sig)
    if not parsed:
        raise ValueError("targets must contain at least one observation")
    return parsed


def _parse_params(
    initial: dict[str, float | tuple[float, float, float] | dict[str, float]],
) -> tuple[list[str], list[float], list[tuple[float | None, float | None]]]:
    names: list[str] = []
    starts: list[float] = []
    bounds: list[tuple[float | None, float | None]] = []
    for name, spec in initial.items():
        names.append(name)
        if isinstance(spec, dict):
            x0 = float(spec["start"])
            lo = float(spec["low"]) if "low" in spec and spec["low"] is not None else None
            hi = float(spec["high"]) if "high" in spec and spec["high"] is not None else None
        elif isinstance(spec, (tuple, list)):
            x0 = float(spec[0])
            lo = float(spec[1]) if len(spec) > 1 and spec[1] is not None else None
            hi = float(spec[2]) if len(spec) > 2 and spec[2] is not None else None
        else:
            x0 = float(spec)
            lo, hi = None, None
        if lo is not None and hi is not None and lo >= hi:
            raise ValueError(f"parameter {name!r} has invalid bounds ({lo}, {hi})")
        starts.append(x0)
        bounds.append((lo, hi))
    if not names:
        raise ValueError("parameters must contain at least one `let` name")
    return names, starts, bounds


def _clamp(vec: list[float], bounds: list[tuple[float | None, float | None]]) -> list[float]:
    out = list(vec)
    for i, (lo, hi) in enumerate(bounds):
        if lo is not None and out[i] < lo:
            out[i] = lo
        if hi is not None and out[i] > hi:
            out[i] = hi
    return out


def _extract_predictions(result: Any, target_keys: list[str]) -> dict[str, float] | None:
    if not getattr(result, "ok", False):
        return None
    by_name = {a["name"]: a for a in result.answers}
    preds: dict[str, float] = {}
    for key in target_keys:
        if key not in by_name:
            return None
        val = by_name[key].get("value")
        if isinstance(val, dict):
            val = val.get("value")
        if val is None or not isinstance(val, (int, float)) or not math.isfinite(val):
            return None
        preds[key] = float(val)
    return preds


def fit_scene(
    source: str,
    parameters: dict[str, float | tuple[float, float, float] | dict[str, float]],
    targets: dict[str, float | tuple[float, float] | dict[str, float]],
    *,
    backend: str = "reference",
    max_evals: int = 80,
    tol: float = 1e-6,
) -> FitResult:
    """Fit named `let` parameters in a `.scene` program against target answer readings.

    Uses a bounded Nelder-Mead simplex search to minimize weighted chi-squared, then estimates
    1-sigma parameter uncertainties from the inverse Fisher matrix (J^T W J)^-1.
    """
    names, x0, bounds = _parse_params(parameters)
    parsed_targets = _parse_targets(targets)
    target_keys = list(parsed_targets.keys())
    dim = len(names)
    eval_count = 0
    best_preds: dict[str, float] = {}
    best_chi2 = math.inf

    def evaluate(vec: list[float]) -> tuple[float, dict[str, float] | None]:
        nonlocal eval_count, best_preds, best_chi2
        clamped = _clamp(vec, bounds)
        eval_count += 1
        param_map = dict(zip(names, clamped))
        try:
            cand_src = substitute_let_values(source, param_map)
            res = run_scene(cand_src, backend=backend)
        except Exception:
            return 1e30, None
        preds = _extract_predictions(res, target_keys)
        if preds is None:
            return 1e30, None
        chi2 = 0.0
        for key, (obs, sig) in parsed_targets.items():
            diff = (preds[key] - obs) / sig
            chi2 += diff * diff
        if chi2 < best_chi2:
            best_chi2 = chi2
            best_preds = preds
        return chi2, preds

    # Build initial simplex
    start = _clamp(x0, bounds)
    simplex: list[list[float]] = [start]
    for j in range(dim):
        vertex = list(start)
        step = 0.05 * abs(start[j]) if abs(start[j]) > 1e-9 else 0.05
        lo, hi = bounds[j]
        if hi is not None and vertex[j] + step > hi:
            step = -step
        vertex[j] += step
        simplex.append(_clamp(vertex, bounds))

    values: list[float] = [evaluate(v)[0] for v in simplex]
    converged = False

    while eval_count < max_evals:
        order = sorted(range(dim + 1), key=lambda i: values[i])
        simplex = [simplex[i] for i in order]
        values = [values[i] for i in order]

        f_best = values[0]
        f_worst = values[-1]
        if f_best < tol * tol or (f_worst - f_best) <= tol * max(1.0, abs(f_best)):
            span = max(
                abs(simplex[k][j] - simplex[0][j]) / max(1.0, abs(simplex[0][j]))
                for k in range(1, dim + 1)
                for j in range(dim)
            )
            if span <= max(tol, 1e-5) or f_best < tol * tol:
                converged = True
                break

        centroid = [sum(simplex[i][j] for i in range(dim)) / dim for j in range(dim)]
        worst = simplex[-1]

        # Reflection
        xr = _clamp([centroid[j] + (centroid[j] - worst[j]) for j in range(dim)], bounds)
        fr, _ = evaluate(xr)
        if values[0] <= fr < values[-2]:
            simplex[-1], values[-1] = xr, fr
            continue
        if fr < values[0]:
            # Expansion
            xe = _clamp([centroid[j] + 2.0 * (xr[j] - centroid[j]) for j in range(dim)], bounds)
            fe, _ = evaluate(xe)
            if fe < fr:
                simplex[-1], values[-1] = xe, fe
            else:
                simplex[-1], values[-1] = xr, fr
            continue

        # Contraction
        if fr < values[-1]:
            xc = _clamp([centroid[j] + 0.5 * (xr[j] - centroid[j]) for j in range(dim)], bounds)
        else:
            xc = _clamp([centroid[j] + 0.5 * (worst[j] - centroid[j]) for j in range(dim)], bounds)
        fc, _ = evaluate(xc)
        if fc < min(fr, values[-1]):
            simplex[-1], values[-1] = xc, fc
            continue

        # Shrink toward best vertex
        best = simplex[0]
        for i in range(1, dim + 1):
            simplex[i] = _clamp([best[j] + 0.5 * (simplex[i][j] - best[j]) for j in range(dim)], bounds)
            values[i], _ = evaluate(simplex[i])

    order = sorted(range(dim + 1), key=lambda i: values[i])
    best_vec = simplex[order[0]]
    chi2_opt, opt_preds = evaluate(best_vec)
    if opt_preds is None:
        return FitResult(
            ok=False,
            parameters=dict(zip(names, best_vec)),
            uncertainties={n: None for n in names},
            chi2=math.inf,
            dof=max(0, len(target_keys) - dim),
            reduced_chi2=None,
            evaluations=eval_count,
            converged=False,
            predictions={},
            residuals={},
            fitted_source=substitute_let_values(source, dict(zip(names, best_vec))),
            error="model evaluation failed at all simplex points",
        )

    # Estimate parameter covariance via finite-difference Jacobian J^T W J
    jac: list[list[float]] = [[0.0] * dim for _ in range(len(target_keys))]
    for j in range(dim):
        h = max(1e-5 * abs(best_vec[j]), 1e-6)
        plus = list(best_vec)
        plus[j] += h
        plus = _clamp(plus, bounds)
        step_eff = plus[j] - best_vec[j]
        if abs(step_eff) < 1e-12:
            plus = list(best_vec)
            plus[j] -= h
            plus = _clamp(plus, bounds)
            step_eff = plus[j] - best_vec[j]
        _, p_plus = evaluate(plus)
        if p_plus is not None and abs(step_eff) > 1e-12:
            for i, key in enumerate(target_keys):
                jac[i][j] = (p_plus[key] - opt_preds[key]) / step_eff

    fisher = [[0.0] * dim for _ in range(dim)]
    for i, key in enumerate(target_keys):
        inv_var = 1.0 / (parsed_targets[key][1] ** 2)
        for a in range(dim):
            for b in range(dim):
                fisher[a][b] += jac[i][a] * inv_var * jac[i][b]

    cov = _invert_matrix(fisher)
    uncertainties: dict[str, float | None] = {}
    for j, name in enumerate(names):
        if cov is not None and cov[j][j] >= 0.0 and math.isfinite(cov[j][j]):
            uncertainties[name] = math.sqrt(cov[j][j])
        else:
            uncertainties[name] = None

    residuals = {k: opt_preds[k] - parsed_targets[k][0] for k in target_keys}
    dof = len(target_keys) - dim
    reduced = chi2_opt / dof if dof > 0 else None
    best_map = dict(zip(names, best_vec))

    return FitResult(
        ok=True,
        parameters=best_map,
        uncertainties=uncertainties,
        chi2=chi2_opt,
        dof=dof,
        reduced_chi2=reduced,
        evaluations=eval_count,
        converged=converged,
        predictions=opt_preds,
        residuals=residuals,
        fitted_source=substitute_let_values(source, best_map),
    )


__all__ = ["FitResult", "fit_scene", "substitute_let_values"]
