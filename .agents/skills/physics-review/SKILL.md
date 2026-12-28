---
name: physics-review
description: >-
  Use this skill when performing a rigorous pre-merge or branch review of physics derivations,
  solver code, datasets, scene programs, presets, or book chapters in physics-engine.
---

# Physics Engine Substantive Review Protocol

Judge a completed task or branch against `docs/project/GOAL.md`, `AGENTS.md`, `docs/guides/project-style.md`, and `docs/guides/data.md`. Treat every report claim as unverified until confirmed directly against code, math, and runs.

## Steps

1. Inspect the scope and diff first:
   - Read the task brief and compare `git diff origin/main...HEAD` (or the target branch) in focused slices.
   - Confirm no conflict markers exist (`git grep -n -E '^(<<<<<<<|=======|>>>>>>>)'`).
2. Exercise the change directly before checking tests (owner note 165):
   - For engine or language work: run a `.scene` program (`python3 tools/world.py run <file>`) or preset (`python3 tools/run_preset.py <KEY>`) on CPython and read the output numbers.
   - For `viz/`, guide, or book work: render an offscreen screenshot (`tools/screenshot.py`) or inspect the built HTML and SVG figures at 1000 px and 390 px.
3. Audit physics and numerical rigour:
   - Re-derive key formulas and spot-check at least two computed figures by hand or independent Python script.
   - Verify every computed quantity is a proven outward-rounded range or a labelled estimate (`A0.7`, `A0.11`).
   - Verify every new assumption id is registered in `physics/assumptions/` or `simulation/tier_assumptions/`, cited on the line of its `enforce()` check (`A0.49`), and tested.
   - Check that no new `_at_rest` calculator stub or hardcoded special case bypasses the general solver (`docs/project/GOAL.md`).
   - Check that C99 emit/kernel flags preserve `-frounding-math -fno-fast-math -ffp-contract=off`.
4. Audit empirical data and citations (`docs/guides/data.md`, `A0.40`):
   - Verify every measured figure lives in `simulation/datasets/` with a traced source, raw units converted in code, and a documented uncertainty basis.
   - Verify truncated theories carry a model error combined in quadrature with measured `σ`, and verdicts follow `3σ` agree / `5σ` disagree.
   - Flag any figure written from memory or any unread source presented as verified.
5. Audit architecture and prose compliance:
   - Run `python3 tools/style.py scan` (must report 0 hits).
   - Run scoped tests plus `tests/test_architecture.py` and `tests/test_style.py`.
   - For book prose, check `docs/book/MODELS.md` and `docs/book/STYLE.md` (zero engine/tier narration outside `::: sim`, zero raw `$` leaks, valid cross-references).
6. Deliver a crisp verdict:
   - Pass: list confirmed figures, small fixes applied, and tests verified.
   - Fail: withhold merge; list every defect with exact `file:line`, expected physics or rule, and concrete fix instructions.
