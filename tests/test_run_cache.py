"""Runs cached by code hash (consolidation section 4, item 3; simulation/run_cache.py).

A preset's run is stored with the sha256 of every repo source file the run loaded, and reused
while those files are unchanged. RUN_CACHE=0 turns the cache off; RUN_CACHE=verify recomputes
and compares bit for bit with the stored record.
"""

import pytest

from simulation import presets, readings, run_cache
from simulation.scene import Scene


@pytest.fixture
def store(tmp_path, monkeypatch):
    monkeypatch.setattr(run_cache, "STORE", tmp_path / "runs")
    monkeypatch.delenv("RUN_CACHE", raising=False)
    return tmp_path


@pytest.fixture
def engine_calls(monkeypatch):
    calls = []
    real = Scene.run

    def counting(self, *args, **kwargs):
        calls.append(1)
        return real(self, *args, **kwargs)

    monkeypatch.setattr(Scene, "run", counting)
    return calls


def test_a_preset_run_twice_through_the_cache_runs_the_engine_once(store, engine_calls):
    preset = presets.find_preset("BALL_DROP")
    first = run_cache.run_preset(preset)
    second = run_cache.run_preset(preset)
    assert len(engine_calls) == 1
    assert readings.snapshot(first) == readings.snapshot(second)


def test_the_manifest_holds_the_repo_source_files_the_run_loaded(store):
    files = set(run_cache.loaded_sources())
    assert run_cache.ROOT / "simulation" / "scene.py" in files
    assert run_cache.ROOT / "engine" / "tier0_kinematics_scalar" / "quantity.py" in files
    assert all(p.suffix == ".py" and "tests" not in p.parts for p in files)


def test_touching_a_source_file_the_run_loaded_invalidates_its_entry(store, monkeypatch):
    source = store / "touched_source.py"
    source.write_text("X = 1\n", encoding="utf-8")
    monkeypatch.setattr(run_cache, "loaded_sources", lambda: [source])
    calls = []

    def compute():
        calls.append(1)
        return ["a record"]

    assert run_cache.cached("probe", {}, compute) == ["a record"]
    assert run_cache.cached("probe", {}, compute) == ["a record"]
    assert len(calls) == 1  # unchanged file: the stored record is reused
    source.write_text("X = 2\n", encoding="utf-8")  # touched: its hash no longer matches
    run_cache.cached("probe", {}, compute)
    assert len(calls) == 2


def test_run_cache_verify_recomputes_and_compares_bit_for_bit(store, monkeypatch):
    source = store / "verified_source.py"
    source.write_text("Y = 1\n", encoding="utf-8")
    monkeypatch.setattr(run_cache, "loaded_sources", lambda: [source])
    run_cache.cached("probe", {}, lambda: [1, 2])  # stored
    monkeypatch.setenv("RUN_CACHE", "verify")
    calls = []

    def same():
        calls.append(1)
        return [1, 2]

    assert run_cache.cached("probe", {}, same) == [1, 2]  # recomputed, equal: no error
    assert len(calls) == 1
    with pytest.raises(RuntimeError, match="differs"):
        run_cache.cached("probe", {}, lambda: [1, 3])  # recomputed, and not identical


def test_run_cache_off_always_computes_and_stores_nothing(store, monkeypatch):
    source = store / "off_source.py"
    source.write_text("Z = 1\n", encoding="utf-8")
    monkeypatch.setattr(run_cache, "loaded_sources", lambda: [source])
    monkeypatch.setenv("RUN_CACHE", "0")
    calls = []

    def compute():
        calls.append(1)
        return "x"

    run_cache.cached("probe", {}, compute)
    run_cache.cached("probe", {}, compute)
    assert len(calls) == 2
    assert not (store / "runs").exists() or not any((store / "runs").iterdir())


def test_changing_a_data_file_a_run_read_invalidates_its_entry(store, monkeypatch):
    # the data a run reads is part of its code's inputs: a corrected record must not serve old results
    monkeypatch.setattr(run_cache, "ROOT", store)
    data = store / "simulation" / "datasets" / "files" / "table.txt"
    data.parent.mkdir(parents=True)
    data.write_text("1\n", encoding="utf-8")
    monkeypatch.setattr(run_cache, "loaded_sources", lambda: [])
    calls = []

    def compute():
        calls.append(1)
        return data.read_text(encoding="utf-8")

    assert run_cache.cached("reader", {}, compute) == "1\n"
    assert run_cache.cached("reader", {}, compute) == "1\n"
    assert len(calls) == 1  # unchanged data: the stored record is reused
    data.write_text("2\n", encoding="utf-8")  # the corrected figure
    assert run_cache.cached("reader", {}, compute) == "2\n"
    assert len(calls) == 2
