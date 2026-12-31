"""Multi-process coarse wave executor and parallel scene sweep driver.

Lives outside `simulation/` so `mathematics/`, `physics/`, and `simulation/` remain strictly
single-threaded (`A0.49`). Each spawned `ProcessPoolExecutor` worker reconstructs an immutable
`RegimeSnapshot` from its ledger tuple and restores it inside a fresh `contextvars.copy_context()`
via `restore_regime()`, keeping bent assumption regimes strictly isolated across concurrent
processes and tasks.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
import contextvars
from dataclasses import dataclass, field
import itertools
from pathlib import Path
from typing import Any

from mathematics.core.enforcement import (
    RegimeSnapshot,
    restore_regime,
    snapshot_regime,
)
from simulation.api import sdk
from simulation.api.sweep import SweepPoint, SweepReport, _substitute_parameter
from simulation.language.analysis.parallel_dag import ParallelExecutionResult, ParallelPlan


@dataclass(frozen=True)
class CoarseTaskSpec:
    """Picklable specification for one coarse worker task in a `ParallelPlan` wave."""

    fn: Callable[..., Any]
    args: tuple[Any, ...] = ()
    kwargs: Mapping[str, Any] = field(default_factory=dict)
    regime: RegimeSnapshot | None = None
    pass_wave_context: bool = False

    def __post_init__(self) -> None:
        if not callable(self.fn):
            raise TypeError(f"CoarseTaskSpec.fn must be callable, got {self.fn!r}")
        if self.regime is not None and not isinstance(self.regime, RegimeSnapshot):
            raise TypeError(
                f"CoarseTaskSpec.regime must be a RegimeSnapshot or None, got {self.regime!r} (A0.49)"
            )
        object.__setattr__(self, "args", tuple(self.args))
        object.__setattr__(self, "kwargs", dict(self.kwargs))


def _coerce_task_spec(name: str, raw: CoarseTaskSpec | Callable[..., Any] | Mapping[str, Any]) -> CoarseTaskSpec:
    if isinstance(raw, CoarseTaskSpec):
        return raw
    if callable(raw):
        return CoarseTaskSpec(fn=raw)
    if isinstance(raw, Mapping) and "fn" in raw:
        return CoarseTaskSpec(
            fn=raw["fn"],
            args=tuple(raw.get("args", ())),
            kwargs=dict(raw.get("kwargs", {})),
            regime=raw.get("regime"),
            pass_wave_context=bool(raw.get("pass_wave_context", False)),
        )
    raise TypeError(
        f"task spec for {name!r} must be a CoarseTaskSpec, callable, or mapping with 'fn'"
    )


def _pack_regime(snapshot: RegimeSnapshot) -> tuple[Any, ...]:
    """Extract the immutable ledger tuple from a `RegimeSnapshot` for IPC serialization."""
    return snapshot.ledgers


def _unpack_regime(ledgers: tuple[Any, ...]) -> RegimeSnapshot:
    """Rebuild an immutable `RegimeSnapshot` inside a worker or parent process."""
    return RegimeSnapshot(ledgers)


def _run_coarse_task_worker(
    term_name: str,
    fn: Callable[..., Any],
    args: tuple[Any, ...],
    kwargs: dict[str, Any],
    packed_ledgers: tuple[Any, ...],
    prior_results: dict[str, Any] | None,
) -> tuple[str, Any, tuple[Any, ...]]:
    ctx = contextvars.copy_context()

    def _invoke() -> tuple[Any, tuple[Any, ...]]:
        restore_regime(_unpack_regime(packed_ledgers))
        if prior_results is not None:
            value = fn(*args, prior_results=prior_results, **kwargs)
        else:
            value = fn(*args, **kwargs)
        return value, _pack_regime(snapshot_regime())

    value, final_ledgers = ctx.run(_invoke)
    return term_name, value, final_ledgers


def execute_coarse_waves_mp(
    plan: ParallelPlan,
    task_specs: Mapping[str, CoarseTaskSpec | Callable[..., Any] | Mapping[str, Any]],
    *,
    max_workers: int = 4,
    base_snapshot: RegimeSnapshot | None = None,
) -> ParallelExecutionResult:
    """Execute coarse independent waves of `plan` across `ProcessPoolExecutor` workers.

    Each term receives its own immutable `RegimeSnapshot` (`spec.regime` or `base_snapshot`),
    restored via `restore_regime()` inside a fresh `contextvars.copy_context()`. Barrier waves
    wait until every preceding wave commits its outputs in fixed `reduction_order`.
    """
    if not isinstance(plan, ParallelPlan):
        raise TypeError(
            f"execute_coarse_waves_mp expects a ParallelPlan, got {type(plan).__name__}"
        )
    if max_workers < 1:
        raise ValueError(f"max_workers must be >= 1, got {max_workers!r}")

    effective_base = snapshot_regime() if base_snapshot is None else base_snapshot
    if not isinstance(effective_base, RegimeSnapshot):
        raise TypeError(
            f"base_snapshot must be a RegimeSnapshot or None, got {base_snapshot!r} (A0.49)"
        )

    resolved: dict[str, CoarseTaskSpec] = {}
    for wave in plan.waves:
        for term_name in wave.reduction_order:
            if term_name not in task_specs:
                raise KeyError(f"missing task spec for term {term_name!r}")
            resolved[term_name] = _coerce_task_spec(term_name, task_specs[term_name])

    needs_pool = max_workers > 1 and any(len(wave.terms) > 1 for wave in plan.waves)
    results: dict[str, Any] = {}
    ordered_names: list[str] = []
    wave_snapshots: list[tuple[str, ...]] = []
    regimes: dict[str, RegimeSnapshot] = {}

    def _run_wave(wave_terms: tuple[str, ...], pool: ProcessPoolExecutor | None) -> None:
        prior_snapshot = dict(results)
        if pool is not None and len(wave_terms) > 1:
            futures = {}
            for term_name in wave_terms:
                spec = resolved[term_name]
                term_base = effective_base if spec.regime is None else spec.regime
                prior_arg = prior_snapshot if spec.pass_wave_context else None
                futures[term_name] = pool.submit(
                    _run_coarse_task_worker,
                    term_name,
                    spec.fn,
                    spec.args,
                    dict(spec.kwargs),
                    _pack_regime(term_base),
                    prior_arg,
                )
            wave_entries = [futures[term_name].result() for term_name in wave_terms]
        else:
            wave_entries = []
            for term_name in wave_terms:
                spec = resolved[term_name]
                term_base = effective_base if spec.regime is None else spec.regime
                prior_arg = prior_snapshot if spec.pass_wave_context else None
                wave_entries.append(
                    _run_coarse_task_worker(
                        term_name,
                        spec.fn,
                        spec.args,
                        dict(spec.kwargs),
                        _pack_regime(term_base),
                        prior_arg,
                    )
                )

        for term_name, value, final_ledgers in wave_entries:
            results[term_name] = value
            ordered_names.append(term_name)
            regimes[term_name] = _unpack_regime(final_ledgers)
        wave_snapshots.append(wave_terms)

    if needs_pool:
        with ProcessPoolExecutor(max_workers=max_workers) as pool:
            for wave in plan.waves:
                _run_wave(wave.reduction_order, pool)
    else:
        for wave in plan.waves:
            _run_wave(wave.reduction_order, None)

    return ParallelExecutionResult(
        results=results,
        ordered_names=tuple(ordered_names),
        wave_snapshots=tuple(wave_snapshots),
        regimes=regimes,
    )


def _expand_param_grid(
    param_grid: Sequence[Any] | Mapping[str, Sequence[Any]],
    parameter: str | None,
) -> tuple[str, list[dict[str, str]], list[str]]:
    """Expand a single-parameter sequence, mapping grid, or combo list into ordered runs."""
    if isinstance(param_grid, Mapping):
        if not param_grid:
            return parameter or "", [], []
        keys = [str(k) for k in param_grid.keys()]
        value_lists = [[str(v) for v in param_grid[k]] for k in keys]
        combos = [dict(zip(keys, values)) for values in itertools.product(*value_lists)]
        if len(keys) == 1:
            labels = [combo[keys[0]] for combo in combos]
            return keys[0], combos, labels
        labels = [", ".join(f"{k}={combo[k]}" for k in keys) for combo in combos]
        return ", ".join(keys), combos, labels

    if isinstance(param_grid, Sequence) and not isinstance(param_grid, (str, bytes)):
        items = list(param_grid)
        if not items:
            return parameter or "", [], []
        if all(isinstance(item, Mapping) for item in items):
            combos = [{str(k): str(v) for k, v in item.items()} for item in items]
            keys = list(combos[0].keys())
            if len(keys) == 1:
                labels = [combo[keys[0]] for combo in combos]
                return parameter or keys[0], combos, labels
            labels = [
                ", ".join(f"{k}={v}" for k, v in combo.items()) for combo in combos
            ]
            return parameter or ", ".join(keys), combos, labels
        if parameter is None:
            raise ValueError(
                "parameter name is required when param_grid is a sequence of scalar values"
            )
        combos = [{parameter: str(val)} for val in items]
        labels = [str(val) for val in items]
        return parameter, combos, labels

    raise TypeError(
        "param_grid must be a mapping of parameter -> values, a sequence of override mappings, "
        f"or a sequence of values with parameter=..., got {type(param_grid).__name__}"
    )


def _run_sweep_point_worker(
    index: int,
    source: str,
    assignments: dict[str, str],
    label: str,
    backend: str,
    file: str,
    folder: str | None,
    packed_ledgers: tuple[Any, ...],
) -> tuple[int, SweepPoint]:
    ctx = contextvars.copy_context()

    def _invoke() -> SweepPoint:
        restore_regime(_unpack_regime(packed_ledgers))
        variant = source
        for key, val_text in assignments.items():
            variant = _substitute_parameter(variant, key, val_text)
        result = sdk.run_scene(variant, file=file, folder=folder, backend=backend)
        return SweepPoint(
            parameter_value=label,
            ok=result.ok,
            backend=result.backend,
            stop=result.stop,
            steps=result.steps,
            answers=tuple(result.answers),
            watches=dict(result.watches),
            observables=dict(result.observables),
            diagnostics=tuple(d.to_dict() for d in result.diagnostics),
        )

    return index, ctx.run(_invoke)


def parallel_sweep_scenes(
    source: str,
    param_grid: Sequence[Any] | Mapping[str, Sequence[Any]],
    *,
    parameter: str | None = None,
    backend: str = "reference",
    file: str = "<sweep>.scene",
    folder: str | Path | None = None,
    max_workers: int = 4,
    base_snapshot: RegimeSnapshot | None = None,
    point_regimes: Sequence[RegimeSnapshot | None] | None = None,
) -> SweepReport:
    """Run a `.scene` parameter sweep in parallel across `ProcessPoolExecutor` workers.

    Each worker restores its assigned immutable `RegimeSnapshot` via `restore_regime()` inside
    an isolated `contextvars.copy_context()`. Returned `SweepPoint` records match the exact
    deterministic input order of `param_grid`.
    """
    if max_workers < 1:
        raise ValueError(f"max_workers must be >= 1, got {max_workers!r}")

    effective_base = snapshot_regime() if base_snapshot is None else base_snapshot
    if not isinstance(effective_base, RegimeSnapshot):
        raise TypeError(
            f"base_snapshot must be a RegimeSnapshot or None, got {base_snapshot!r} (A0.49)"
        )

    report_param, combos, labels = _expand_param_grid(param_grid, parameter)
    if point_regimes is not None:
        if len(point_regimes) != len(combos):
            raise ValueError(
                f"point_regimes length ({len(point_regimes)}) must match grid size ({len(combos)})"
            )
        regimes_per_point = []
        for snap in point_regimes:
            if snap is not None and not isinstance(snap, RegimeSnapshot):
                raise TypeError(
                    f"point_regimes entries must be RegimeSnapshot or None, got {snap!r} (A0.49)"
                )
            regimes_per_point.append(effective_base if snap is None else snap)
    else:
        regimes_per_point = [effective_base] * len(combos)

    folder_str = None if folder is None else str(folder)
    if not combos:
        return SweepReport(parameter=report_param, backend=backend, points=())

    if max_workers > 1 and len(combos) > 1:
        collected: dict[int, SweepPoint] = {}
        with ProcessPoolExecutor(max_workers=max_workers) as pool:
            futures = [
                pool.submit(
                    _run_sweep_point_worker,
                    idx,
                    source,
                    combos[idx],
                    labels[idx],
                    backend,
                    file,
                    folder_str,
                    _pack_regime(regimes_per_point[idx]),
                )
                for idx in range(len(combos))
            ]
            for future in futures:
                idx, point = future.result()
                collected[idx] = point
        ordered_points = tuple(collected[idx] for idx in range(len(combos)))
    else:
        ordered_points = tuple(
            _run_sweep_point_worker(
                idx,
                source,
                combos[idx],
                labels[idx],
                backend,
                file,
                folder_str,
                _pack_regime(regimes_per_point[idx]),
            )[1]
            for idx in range(len(combos))
        )

    return SweepReport(parameter=report_param, backend=backend, points=ordered_points)


__all__ = [
    "CoarseTaskSpec",
    "execute_coarse_waves_mp",
    "parallel_sweep_scenes",
]
