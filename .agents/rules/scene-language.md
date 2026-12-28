---
trigger: glob
globs: "**/simulation/language/**/*.py, **/simulation/language/**/*.toml, **/worlds/**/*.scene, **/tools/scene_tools/**/*.py"
---

# Scene Language Compiler and World Programs

## One Language, Six Stages

- There is one scene language with no version header line (`language 1` and editions were removed).
- Keep the six-stage pipeline intact (`simulation/language/pipeline.py`): `lex` -> `parse` -> `link` -> `check` (single walk) -> `lower` -> `run`, passing typed stage records (`pipeline.Linked` -> `check.Checked` -> `form.Form`).
- The compiler checks syntax, names, types, dimensions, units, tiers, and assumptions, then lowers to runtime calls. The compiler computes no physics.
- Keep `simulation/language/tables/` (TOML lexicon, units, functions, readings, error codes, and `constructs/tier*.toml`) as the single declarative source of language syntax and diagnostics.

## General Law Rows and Shared-File Ownership

- The 18 general-solver rows live in `tables/constructs/tier10.toml` (`theory`, `particle`, `anchor`, `coordinate`, `constraint`, `potential`, `lagrangian`, `hamiltonian`, `dissipation`, `subsystem`, `idealization`, `grid`, `field`, `density`, `variable`, `equation`, `gauge`, `euclidean`). Prefer extending these general rows over adding new fixed-menu construct tables.
- Preserve `world.py` subcommands (`build`, `lint`, `link`, `run`, `fmt`, `stage`, `pin`, `open`, `render`, `theory`, `principles`, `phase`) as modules under `tools/scene_tools/`.
- Coordinate edits to shared compiler files (`lower.py`, `run.py`, `names.py`, `check.py`, `tables.py`, `printer.py`, `evaluate.py`, `answers.py`, `pipeline.py`, `action.py`, `principles.py`) under one owner per sprint to prevent parallel merge collisions.
- Keep `simulation/language/principles.py` free of preset module imports and free of calculator-tier stubs (`CALCULATOR_TIERS` and `ACTIONS` are withdrawn).

## World Files, Parts, and Lock Hygiene

- Keep generated `.world` build artifacts out of git (`worlds/` holds `.scene` sources and `scene.lock`).
- After adding or modifying reusable parts under `worlds/parts/`, update `worlds/scene.lock` via `python3 tools/world.py pin` and verify with `python3 tools/world.py pin --check`.
- After changing any stage representation or output, regenerate `docs/language/stages.md` and verify with `python3 tools/language_stages.py --check`.
- Watch unit-division precedence in `.scene` expressions: `128 / 1 m` parses as `(128 / 1) * m`. Always parenthesize unit denominators, such as `128 / (1 m)`.
- Validate edited `.scene` files with `python3 tools/world.py stage check <file>` and `python3 tools/world.py lint <file>`.
