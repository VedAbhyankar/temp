"""Tests for C99/OpenMP parallel DAG emission and ProcessPoolExecutor wave/sweep execution."""

from __future__ import annotations

import math
from pathlib import Path
import time

import pytest

from mathematics.core.enforcement import (
    HELD,
    PRECONDITION,
    RegimeSnapshot,
    enforce,
    lifted,
    snapshot_regime,
)
from physics_engine.parallel import (
    CoarseTaskSpec,
    execute_coarse_waves_mp,
    parallel_sweep_scenes,
)
from simulation.api.sweep import sweep_scene
from simulation.language.analysis.parallel_dag import (
    TermIO,
    analyze_scene_parallelism,
    analyze_term_dependencies,
)
from simulation.language.codegen import parallel_dag_c_emitter as omp_emitter
from simulation.language.codegen.parallel_dag_c_emitter import (
    compile_and_run_openmp_dag,
    detect_openmp_flags,
    emit_parallel_dag_openmp_c99,
)

ROOT = Path(__file__).resolve().parents[1]


class _PicklableStubLedger:
    """Top-level picklable enforcement ledger for cross-process regime isolation tests."""

    def __init__(self, lifted_ids: tuple[str, ...]):
        self.lifted_ids = frozenset(lifted_ids)
        self.rows: list[tuple[str, str, str]] = []

    def lifts(self, assumption_id: str, kind: str) -> bool:
        return kind != HELD and assumption_id in self.lifted_ids

    def record(self, assumption_id: str, kind: str, message: str) -> None:
        self.rows.append((assumption_id, kind, message))

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, _PicklableStubLedger):
            return NotImplemented
        return self.lifted_ids == other.lifted_ids and self.rows == other.rows


def _coarse_cpu_term(
    seed: float,
    iters: int,
    expect_lifted_id: str | None = None,
    forbid_id: str | None = None,
) -> dict[str, object]:
    if expect_lifted_id is not None:
        assert lifted()
        allowed = enforce(expect_lifted_id, False, f"bent {expect_lifted_id}", lift=PRECONDITION)
        assert allowed is False
    else:
        assert not lifted()
    if forbid_id is not None:
        try:
            enforce(forbid_id, False, f"strict {forbid_id}", lift=PRECONDITION)
        except ValueError:
            strict_blocked = True
        else:
            raise AssertionError(f"expected {forbid_id} to remain strict")
    else:
        strict_blocked = False

    acc = 0.0
    for idx in range(1, iters + 1):
        x = seed + idx * 1e-6
        acc += math.sin(x) * math.cos(x * 0.5)
    snap = snapshot_regime()
    recorded = () if snap.active_ledger is None else tuple(r[0] for r in snap.active_ledger.rows)
    return {
        "value": acc,
        "is_lifted": snap.is_lifted,
        "recorded": recorded,
        "strict_blocked": strict_blocked,
    }


def _merge_wave_term(
    expected_order: tuple[str, ...],
    prior_results: dict[str, dict[str, object]],
) -> float:
    assert not lifted()
    total = 0.0
    for name in expected_order:
        total += float(prior_results[name]["value"])
    return total


def _make_multiterm_dag_plan():
    terms = [
        TermIO("FieldA", kind="fluid_box", reads=frozenset({"fa"}), writes=frozenset({"fa"}), cost=16.0),
        TermIO("FieldB", kind="fluid_box", reads=frozenset({"fb"}), writes=frozenset({"fb"}), cost=16.0),
        TermIO("FieldC", kind="acoustic_box", reads=frozenset({"fc"}), writes=frozenset({"fc"}), cost=16.0),
        TermIO("FieldD", kind="elastic_solid", reads=frozenset({"fd"}), writes=frozenset({"fd"}), cost=16.0),
        TermIO(
            "Coupler",
            kind="coupling",
            reads=frozenset({"fa", "fb", "fc", "fd"}),
            writes=frozenset({"fa", "fb", "fc", "fd"}),
            cost=2.0,
            barrier=True,
        ),
        TermIO("PostA", kind="body", reads=frozenset({"fa"}), writes=frozenset({"pa"}), cost=8.0),
        TermIO("PostB", kind="body", reads=frozenset({"fb"}), writes=frozenset({"pb"}), cost=8.0),
        TermIO("PostC", kind="body", reads=frozenset({"fc"}), writes=frozenset({"pc"}), cost=8.0),
        TermIO("PostD", kind="body", reads=frozenset({"fd"}), writes=frozenset({"pd"}), cost=8.0),
    ]
    return analyze_term_dependencies(terms)


def test_emit_openmp_c99_structure_for_wave_hints_and_barriers():
    plan = _make_multiterm_dag_plan()
    assert plan.waves[0].backend_hint == "mpi"
    assert plan.waves[1].backend_hint == "serial_barrier"
    assert plan.waves[2].backend_hint == "openmp"

    code = emit_parallel_dag_openmp_c99(plan, work_iters=200000, array_size=1024)
    assert "#pragma omp parallel sections" in code
    assert code.count("#pragma omp section\n") == 8
    assert "#pragma omp parallel for schedule(static) reduction(+:acc)" in code
    assert "BARRIER: wave 0 complete" in code
    assert "BARRIER: entering serial_barrier wave" in code
    assert "Fixed deterministic reduction_order: FieldA, FieldB, FieldC, FieldD" in code
    assert "Fixed deterministic reduction_order: PostA, PostB, PostC, PostD" in code

    vibro_path = ROOT / "worlds" / "general" / "EMERGENT_COUPLED_VIBRO_ACOUSTIC_EVENT.scene"
    vibro_plan = analyze_scene_parallelism(vibro_path.read_text(encoding="utf-8"), file=str(vibro_path))
    vibro_code = emit_parallel_dag_openmp_c99(vibro_plan)
    assert "#pragma omp parallel sections" in vibro_code
    assert "BARRIER:" in vibro_code


def test_openmp_c99_compiles_warning_free_and_matches_serial_with_speedup(tmp_path: Path):
    plan = _make_multiterm_dag_plan()
    bench = compile_and_run_openmp_dag(
        plan,
        threads=(1, 4),
        work_iters=2_000_000,
        array_size=1024,
        work_dir=tmp_path,
        stem="dag_omp_bench",
        cflags=("-O3", "-std=c99", "-Wall", "-Wextra"),
    )
    assert bench.runs[1].stderr.strip() == ""
    assert bench.runs[4].stderr.strip() == ""
    assert bench.max_abs_diff < 1e-13
    assert set(bench.runs[1].term_values) == set(bench.runs[4].term_values)
    assert len(bench.runs[1].wave_sums) == len(plan.waves)

    if detect_openmp_flags("clang") is not None:
        assert bench.openmp_enabled is True
        assert bench.fallback_reason is None
        assert bench.runs[1].kernel_time_s > 0.0
        assert bench.runs[4].kernel_time_s > 0.0
        assert bench.speedup_by_threads[4] > 1.3
    else:
        assert bench.openmp_enabled is False
        assert bench.fallback_reason is not None


def test_openmp_serial_fallback_matches_openmp_output(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    plan = _make_multiterm_dag_plan()
    ref_bench = compile_and_run_openmp_dag(
        plan,
        threads=(1,),
        work_iters=50_000,
        array_size=256,
        work_dir=tmp_path / "omp",
        stem="dag_ref",
    )

    monkeypatch.setattr(omp_emitter, "detect_openmp_flags", lambda compiler="clang": None)
    fb_bench = compile_and_run_openmp_dag(
        plan,
        threads=(1, 4),
        work_iters=50_000,
        array_size=256,
        work_dir=tmp_path / "serial",
        stem="dag_serial_fb",
        allow_serial_fallback=True,
    )
    assert fb_bench.openmp_enabled is False
    assert fb_bench.fallback_reason is not None
    assert fb_bench.runs[1].stderr.strip() == ""
    assert fb_bench.max_abs_diff == 0.0
    assert abs(fb_bench.runs[1].final_value - ref_bench.runs[1].final_value) < 1e-13


def _make_coarse_specs(iters: int):
    snap_a53_a = RegimeSnapshot((_PicklableStubLedger(("A5.3",)),))
    snap_a017_b = RegimeSnapshot((_PicklableStubLedger(("A0.17",)),))
    snap_a53_d = RegimeSnapshot((_PicklableStubLedger(("A5.3",)),))
    snap_strict = RegimeSnapshot()
    return {
        "WaveA": CoarseTaskSpec(_coarse_cpu_term, (0.1, iters, "A5.3", "A0.17"), regime=snap_a53_a),
        "WaveB": CoarseTaskSpec(_coarse_cpu_term, (0.2, iters, "A0.17", "A5.3"), regime=snap_a017_b),
        "WaveC": CoarseTaskSpec(_coarse_cpu_term, (0.3, iters, None, "A5.3"), regime=snap_strict),
        "WaveD": CoarseTaskSpec(_coarse_cpu_term, (0.4, iters, "A5.3", "A0.17"), regime=snap_a53_d),
        "BarrierMerge": CoarseTaskSpec(
            _merge_wave_term,
            (("WaveA", "WaveB", "WaveC", "WaveD"),),
            regime=snap_strict,
            pass_wave_context=True,
        ),
    }


def test_execute_coarse_waves_mp_parity_isolation_and_speedup():
    terms = [
        TermIO("WaveA", kind="body", reads=frozenset({"a"}), writes=frozenset({"a"}), cost=4.0),
        TermIO("WaveB", kind="body", reads=frozenset({"b"}), writes=frozenset({"b"}), cost=4.0),
        TermIO("WaveC", kind="body", reads=frozenset({"c"}), writes=frozenset({"c"}), cost=4.0),
        TermIO("WaveD", kind="body", reads=frozenset({"d"}), writes=frozenset({"d"}), cost=4.0),
        TermIO(
            "BarrierMerge",
            kind="coupling",
            reads=frozenset({"a", "b", "c", "d"}),
            writes=frozenset({"out"}),
            cost=1.0,
            barrier=True,
        ),
    ]
    plan = analyze_term_dependencies(terms)
    iters = 8_000_000

    assert not lifted()
    t0 = time.perf_counter()
    seq_res = execute_coarse_waves_mp(plan, _make_coarse_specs(iters), max_workers=1)
    seq_s = time.perf_counter() - t0

    t1 = time.perf_counter()
    mp_res = execute_coarse_waves_mp(plan, _make_coarse_specs(iters), max_workers=4)
    mp_s = time.perf_counter() - t1

    assert not lifted()
    assert mp_res.ordered_names == seq_res.ordered_names == (
        "WaveA",
        "WaveB",
        "WaveC",
        "WaveD",
        "BarrierMerge",
    )
    assert mp_res.wave_snapshots == seq_res.wave_snapshots
    assert mp_res.results["BarrierMerge"] == seq_res.results["BarrierMerge"]
    for name in ("WaveA", "WaveB", "WaveC", "WaveD"):
        assert mp_res.results[name]["value"] == seq_res.results[name]["value"]

    assert mp_res.results["WaveA"]["recorded"] == ("A5.3",)
    assert mp_res.results["WaveA"]["strict_blocked"] is True
    assert mp_res.results["WaveB"]["recorded"] == ("A0.17",)
    assert mp_res.results["WaveB"]["strict_blocked"] is True
    assert mp_res.results["WaveC"]["is_lifted"] is False
    assert mp_res.results["WaveC"]["strict_blocked"] is True
    assert mp_res.results["WaveD"]["recorded"] == ("A5.3",)
    assert mp_res.regimes["WaveA"].is_lifted is True
    assert mp_res.regimes["WaveC"].is_lifted is False
    assert mp_res.regimes["BarrierMerge"].is_lifted is False
    assert mp_s < seq_s


_SWEEP_SCENE = """scene "Parallel Sweep Ball"
  no_evidence "synthetic unit test for parallel_sweep_scenes"

tier 1
axes 2
planet earth
step 0.02 s
stop at 1.0 s

let h0 = 10.0 m
let v0 = 2.0 m/s

body Ball
  mass 1.0 kg
  place (0.0 m, h0)
  velocity (0.0 m/s, v0)

ask final_y = Ball.y
ask final_vy = Ball.v.y
"""


def test_parallel_sweep_scenes_exact_parity_with_sequential_sweep_scene():
    values = ["5.0 m", "10.0 m", "15.0 m", "20.0 m"]
    seq_report = sweep_scene(_SWEEP_SCENE, "h0", values, file="<ball_sweep>.scene")
    par_report = parallel_sweep_scenes(
        _SWEEP_SCENE,
        values,
        parameter="h0",
        file="<ball_sweep>.scene",
        max_workers=4,
    )

    assert par_report.ok is True
    assert par_report.parameter == seq_report.parameter
    assert len(par_report.points) == len(seq_report.points) == 4
    for seq_pt, par_pt in zip(seq_report.points, par_report.points):
        assert par_pt == seq_pt

    grid_report = parallel_sweep_scenes(
        _SWEEP_SCENE,
        {"h0": ["5.0 m", "10.0 m"], "v0": ["1.0 m/s", "2.0 m/s"]},
        file="<ball_sweep>.scene",
        max_workers=4,
    )
    assert grid_report.ok is True
    assert grid_report.parameter == "h0, v0"
    assert [pt.parameter_value for pt in grid_report.points] == [
        "h0=5.0 m, v0=1.0 m/s",
        "h0=5.0 m, v0=2.0 m/s",
        "h0=10.0 m, v0=1.0 m/s",
        "h0=10.0 m, v0=2.0 m/s",
    ]
    assert grid_report.points[1].answers == seq_report.points[0].answers
    assert grid_report.points[3].answers == seq_report.points[1].answers


def test_parallel_sweep_scenes_regime_isolation():
    values = ["5.0 m", "10.0 m"]
    snap_bent = RegimeSnapshot((_PicklableStubLedger(("A5.3",)),))
    snap_strict = RegimeSnapshot()

    assert not lifted()
    report = parallel_sweep_scenes(
        _SWEEP_SCENE,
        values,
        parameter="h0",
        max_workers=2,
        point_regimes=(snap_bent, snap_strict),
    )
    assert not lifted()
    assert report.ok is True
    assert [pt.parameter_value for pt in report.points] == values
