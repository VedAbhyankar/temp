"""Tests for ContextVar enforcement regime isolation and static parallel DAG scheduling."""

from __future__ import annotations

import contextvars
from pathlib import Path

import pytest

from mathematics.core.enforcement import (
    HELD,
    INPUT,
    PRECONDITION,
    RegimeSnapshot,
    enforce,
    lifted,
    lifting,
    restore_regime,
    snapshot_regime,
    using_regime,
)
from simulation.language.analysis.parallel_dag import (
    ParallelPlan,
    TermIO,
    analyze_scene_parallelism,
    analyze_term_dependencies,
    execute_parallel_plan,
)
from simulation.solvers.state import CouplingTerm, WorldRunner, WorldState

ROOT = Path(__file__).resolve().parents[1]


class _StubLedger:
    def __init__(self, lifted_ids: tuple[str, ...]):
        self.lifted_ids = frozenset(lifted_ids)
        self.rows: list[tuple[str, str, str]] = []

    def lifts(self, assumption_id: str, kind: str) -> bool:
        return kind != HELD and assumption_id in self.lifted_ids

    def record(self, assumption_id: str, kind: str, message: str) -> None:
        self.rows.append((assumption_id, kind, message))


def test_contextvar_isolation_across_copy_context():
    assert not lifted()
    ledger_a = _StubLedger(("A0.17",))
    ledger_b = _StubLedger(("A5.3",))

    def worker_a():
        with lifting(ledger_a):
            assert lifted()
            assert enforce("A0.17", False, "backward step in A", lift=INPUT) is False
            with pytest.raises(ValueError):
                enforce("A5.3", False, "A does not lift A5.3", lift=PRECONDITION)
            return snapshot_regime()

    def worker_b():
        with lifting(ledger_b):
            assert lifted()
            assert enforce("A5.3", False, "bent gravity in B", lift=PRECONDITION) is False
            with pytest.raises(ValueError):
                enforce("A0.17", False, "B does not lift A0.17", lift=INPUT)
            return snapshot_regime()

    ctx_a = contextvars.copy_context()
    ctx_b = contextvars.copy_context()
    snap_a = ctx_a.run(worker_a)
    snap_b = ctx_b.run(worker_b)

    assert not lifted()
    assert snap_a.active_ledger is ledger_a
    assert snap_b.active_ledger is ledger_b
    assert [row[0] for row in ledger_a.rows] == ["A0.17"]
    assert [row[0] for row in ledger_b.rows] == ["A5.3"]


def test_contextvar_isolation_from_mutated_child_context():
    base_ledger = _StubLedger(("A0.17",))
    child_ledger = _StubLedger(("A5.3",))

    with lifting(base_ledger):
        parent_before = snapshot_regime()
        child_ctx = contextvars.copy_context()

        def mutate_without_exit():
            restore_regime(RegimeSnapshot((child_ledger,)))
            assert enforce("A5.3", False, "child bent", lift=PRECONDITION) is False
            return snapshot_regime()

        child_after = child_ctx.run(mutate_without_exit)
        assert snapshot_regime() == parent_before
        assert snapshot_regime().active_ledger is base_ledger
        assert child_after.active_ledger is child_ledger
        with pytest.raises(ValueError):
            enforce("A5.3", False, "must not leak to parent", lift=PRECONDITION)

    assert not lifted()


def test_regime_snapshot_round_trip_and_immutability():
    ledger_1 = _StubLedger(("A0.17",))
    ledger_2 = _StubLedger(("A5.3",))

    base = snapshot_regime()
    assert base.depth == 0
    assert not base.is_lifted
    assert base.active_ledger is None

    with pytest.raises(AttributeError):
        base.ledgers = ()  # type: ignore[misc]

    with lifting(ledger_1):
        snap_1 = snapshot_regime()
        assert snap_1.depth == 1
        assert snap_1.is_lifted
        assert snap_1.active_ledger is ledger_1
        with lifting(ledger_2):
            snap_2 = snapshot_regime()
            assert snap_2.depth == 2
            assert snap_2.ledgers == (ledger_1, ledger_2)

    assert snapshot_regime() == base
    with using_regime(snap_2):
        assert snapshot_regime() == snap_2
        assert enforce("A5.3", False, "restored regime", lift=PRECONDITION) is False
        with using_regime(RegimeSnapshot()):
            assert not lifted()
            with pytest.raises(ValueError):
                enforce("A5.3", False, "our universe", lift=PRECONDITION)
    assert snapshot_regime() == base

    with pytest.raises(TypeError):
        restore_regime("not a snapshot")  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        using_regime("not a snapshot")  # type: ignore[arg-type]


def test_analyze_term_dependencies_detects_raw_war_waw_and_barriers():
    terms = [
        TermIO("init_x", kind="body", reads=frozenset(), writes=frozenset({"x"}), cost=2.0),
        TermIO("read_x_1", kind="probe", reads=frozenset({"x"}), writes=frozenset({"y"}), cost=1.0),
        TermIO("read_x_2", kind="probe", reads=frozenset({"x"}), writes=frozenset({"z"}), cost=3.0),
        TermIO("sync", kind="coupling", reads=frozenset({"y"}), writes=frozenset({"x"}), cost=1.0, barrier=True),
        TermIO("after_sync", kind="body", reads=frozenset({"x"}), writes=frozenset({"w"}), cost=2.0),
    ]
    plan = analyze_term_dependencies(terms)
    assert isinstance(plan, ParallelPlan)

    edge_set = {(e.src, e.dst, e.kind) for e in plan.edges}
    assert ("init_x", "read_x_1", "RAW") in edge_set
    assert ("init_x", "read_x_2", "RAW") in edge_set
    assert ("init_x", "sync", "WAW") in edge_set
    assert ("read_x_1", "sync", "WAR") in edge_set
    assert ("read_x_2", "sync", "WAR") in edge_set
    assert ("read_x_1", "sync", "BARRIER") in edge_set
    assert ("read_x_2", "sync", "BARRIER") in edge_set
    assert ("sync", "after_sync", "BARRIER") in edge_set
    assert ("sync", "after_sync", "RAW") in edge_set

    assert plan.barriers == ("sync",)
    assert [w.terms for w in plan.waves] == [
        ("init_x",),
        ("read_x_1", "read_x_2"),
        ("sync",),
        ("after_sync",),
    ]
    assert plan.waves[1].backend_hint == "openmp"
    assert plan.waves[2].backend_hint == "serial_barrier"
    assert plan.total_work == pytest.approx(9.0)
    assert plan.critical_path_cost == pytest.approx(8.0)
    assert plan.speedup_bound == pytest.approx(9.0 / 8.0)


def test_analyze_term_dependencies_tracks_bend_conflicts():
    terms = [
        TermIO("bend_grav", kind="bend", bends=frozenset({"A5.3"}), barrier=True),
        TermIO("body_a", kind="body", reads=frozenset({"a"}), writes=frozenset({"a"})),
        TermIO("body_b", kind="body", reads=frozenset({"b"}), writes=frozenset({"b"})),
        TermIO("rebend_grav", kind="bend", bends=frozenset({"A5.3"}), barrier=True),
    ]
    plan = analyze_term_dependencies(terms)
    assert plan.barriers == ("bend_grav", "rebend_grav")
    assert any(
        e.src == "bend_grav" and e.dst == "rebend_grav" and e.kind == "WAW" and "bend:A5.3" in e.resources
        for e in plan.edges
    )
    assert [w.terms for w in plan.waves] == [
        ("bend_grav",),
        ("body_a", "body_b"),
        ("rebend_grav",),
    ]


def test_scene_vibro_acoustic_couple_and_stop_when_barriers():
    path = ROOT / "worlds" / "general" / "EMERGENT_COUPLED_VIBRO_ACOUSTIC_EVENT.scene"
    plan = analyze_scene_parallelism(path.read_text(encoding="utf-8"), file=str(path))

    assert len(plan.waves) >= 4
    assert plan.waves[0].terms == ("Duct", "Plate")
    assert plan.waves[0].backend_hint in ("openmp", "mpi", "mpi_openmp")
    assert "couple:PlateToAir" in plan.barriers
    assert "watch:arrival" in plan.barriers
    assert "stop:arrival" in plan.barriers
    assert plan.waves[1].terms == ("couple:PlateToAir",)
    assert plan.waves[2].terms == ("MicFar", "MicNear")
    assert plan.speedup_bound > 1.0


def test_scene_multi_body_midrun_bend_wave_partitioning():
    path = ROOT / "worlds" / "general" / "EMERGENT_BENT_SWARM_ESCAPE.scene"
    plan = analyze_scene_parallelism(path.read_text(encoding="utf-8"), file=str(path))

    assert "bend:A5.3" in plan.barriers
    assert "watch:escape" in plan.barriers
    assert "stop:escape" in plan.barriers
    body_wave = next(w for w in plan.waves if "BinaryA" in w.terms)
    assert body_wave.terms == ("BinaryA", "BinaryB", "Orb1", "Orb2", "Orb3", "Orb4")
    assert body_wave.backend_hint == "openmp"
    assert plan.speedup_bound > 1.5


def test_world_runner_parallel_analysis_and_mpi_hint():
    state = WorldState(coords={"probe": [0.0, 0.0]})
    terms = [
        CouplingTerm("F1", step_fn=lambda s, dt: None, kind="field"),
        CouplingTerm("F2", step_fn=lambda s, dt: None, kind="field"),
        CouplingTerm("F3", step_fn=lambda s, dt: None, kind="field"),
        CouplingTerm("F4", step_fn=lambda s, dt: None, kind="field"),
        CouplingTerm("Bridge", step_fn=lambda s, dt: None, kind="coupling"),
    ]
    runner = WorldRunner(state, terms)
    plan = analyze_scene_parallelism(runner)

    assert plan.waves[0].terms == ("F1", "F2", "F3", "F4")
    assert plan.waves[0].backend_hint == "mpi"
    assert plan.waves[1].terms == ("Bridge",)
    assert plan.waves[1].backend_hint == "serial_barrier"
    assert plan.speedup_bound > 2.5


def test_execute_parallel_plan_deterministic_parity_and_regime_isolation():
    terms = [
        TermIO("B", kind="body", reads=frozenset({"b"}), writes=frozenset({"b"}), cost=1.0),
        TermIO("A", kind="body", reads=frozenset({"a"}), writes=frozenset({"a"}), cost=1.0),
        TermIO("C", kind="body", reads=frozenset({"c"}), writes=frozenset({"c"}), cost=1.0),
        TermIO("Merge", kind="coupling", reads=frozenset({"a", "b", "c"}), writes=frozenset({"out"}), cost=1.0, barrier=True),
    ]
    plan = analyze_term_dependencies(terms)

    ledger_a = _StubLedger(("A5.3",))
    accum: dict[str, float] = {}

    def run_a():
        restore_regime(RegimeSnapshot((ledger_a,)))
        assert enforce("A5.3", False, "only in A", lift=PRECONDITION) is False
        accum["A"] = 0.1
        return accum["A"]

    def run_b():
        assert not lifted()
        with pytest.raises(ValueError):
            enforce("A5.3", False, "B stays strict", lift=PRECONDITION)
        accum["B"] = 0.2
        return accum["B"]

    def run_c():
        assert not lifted()
        accum["C"] = 0.3
        return accum["C"]

    def run_merge():
        assert not lifted()
        return sum(accum[name] for name in plan.waves[0].reduction_order)

    runners = {"A": run_a, "B": run_b, "C": run_c, "Merge": run_merge}
    exec_result = execute_parallel_plan(plan, runners)

    assert not lifted()
    assert exec_result.ordered_names == ("A", "B", "C", "Merge")
    assert exec_result.wave_snapshots == (("A", "B", "C"), ("Merge",))
    assert exec_result.regimes["A"].active_ledger is ledger_a
    assert not exec_result.regimes["B"].is_lifted
    assert not exec_result.regimes["Merge"].is_lifted

    seq_values = {"A": 0.1, "B": 0.2, "C": 0.3}
    seq_merge = sum(seq_values[name] for name in sorted(seq_values))
    assert exec_result.results["Merge"] == seq_merge
    assert exec_result.results["Merge"] == pytest.approx(0.6)
