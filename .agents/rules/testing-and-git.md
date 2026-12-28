---
trigger: model_decision
description: Apply when running tests, writing test files, formatting commits, merging branches, or executing long-running commands or verification gates in this repository.
---

# Testing, Verification Gates, and Git Workflow

## Scoped Testing (Owner Note 167)

- Run tests strictly within the scope of your changes plus architecture and style guards:
  `tools/test.sh tests/test_<touched>.py tests/test_architecture.py tests/test_style.py`
- Do not run the full test suite, full project gate, or night suite unless the owner asks explicitly. The full suite takes over 13 CPU hours across 532 test files.
- Use `/opt/anaconda3/envs/physics-engine/bin/python` (via `tools/test.sh`) for tests needing `pytest` or `PySide6`. Export `QT_QPA_PLATFORM=offscreen` and `PYTHONDONTWRITEBYTECODE=1`.
- Treat tests as checks of physics behavior (laws, conservation, convergence, measured data). Avoid writing tests to inflate counts. Fix real defects in code; update stale expectations in passing.

## Slow Marks, Shards, and PyPy

- Mark any test taking more than a few seconds with `@pytest.mark.slow` (or register it in `tests/conftest.py` `NIGHTLY_TESTS` / `NIGHTLY_SAMPLE`) and verify `tests/test_suite_shards.py` passes when touching sharded or slow test files.
- `tools/test.sh --pypy` accelerates headless `mathematics/`, `physics/`, and `simulation/` tests. Because PyPy 3.11 lacks Python 3.12+ compensated `sum()` and Python 3.13 `math.fma`, keep PyPy numbers out of explainers, tier notes, book text, and bit-for-bit saved runs. Always take quoted numbers from CPython.
- Wire `simulation/run_cache.py` where appropriate to avoid repeating identical preset runs across test files.

## Long Commands and Machine-Wide Queue

- Run heavy gates (`compare_runs.py`, multi-shard test runs, `language_coverage.py`, film renders) through `python3 tools/queue_run.py -- <command>` so concurrent sessions share the 3 machine-wide slots.
- Run commands expected to exceed 1 minute detached with logs under `logs/`, and avoid polling loops.

## Commits and Merges

- Commit messages for tier or solver capabilities follow the repository form in the word style:
  ```text
  tier<N>: <capability added>

  Failure: <scenario the previous state failed to handle>
  Adds: <new class, function, or row named explicitly>
  Excludes: <scope left out deliberately>
  Ref: <literature source, lecture, or section>
  ```
- Before merging any branch:
  1. Exercise the feature directly (run a `.scene` program, play the preset via `tools/run_preset.py`, or inspect a screenshot via `tools/screenshot.py`).
  2. Scan for conflict markers with `git grep -n -E '^(<<<<<<<|=======|>>>>>>>)'`.
  3. Run scoped tests, `tests/test_architecture.py`, `tests/test_style.py`, and `python3 tools/style.py scan`.
  4. Re-generate conflicted generated files (assumption tables, built HTML, lock files) with their scripts; avoid hand-merging generated output.
- Per owner note 165, pre-existing unrelated test failures do not block merging sound, verified changes when macro signs hold (imports clean, programs run, presets open and play, outputs read clean).
