# Physics Engine From Scratch

## The Goal (2026-12-25)

This project builds a general physics world simulator and solver from first principles, evolved to include numerical methods. Where any older plan, specification rule, or habit conflicts with `docs/project/GOAL.md`, `docs/project/GOAL.md` wins.

- Theories enter as actions, Lagrangian densities, Hamiltonians, Euclidean actions, or field and rate equations. The engine derives the equations by symbolic or automatic differentiation and evolves them numerically.
- Arbitrary worlds come first. Core solvers handle general initial conditions, boundary conditions, and particle or field counts without naming specific experiments.
- Matter and fields couple both ways by default. One-way couplings enter as labelled opt-in limits with their model errors.
- Two layers separate generality from pedagogy. The general solver is the base and default. An opt-in granular layer holds the theory tree (`physics/theories/tree.py`), `theory adaptive` hand-offs (`simulation/handover.py`), named constructs, and presets. The solver uses the granular layer only when a program requests it explicitly.
- Calculator worlds (`CALCULATOR_TIERS`, marker bodies at rest whose figures come from closed forms) are withdrawn. Known experiments serve as checks beside numerical runs.
- The language and solvers lead (owner note 179). Presets serve pedagogy and act as expressivity tests for the compiler.

## Repository Layout and Package Boundaries

AST checks in `tests/test_architecture.py` enforce every import direction below.

- `physics_engine/`: top-level installable Python facade exposing SDK, `sweep_scene`, `fit_scene`, `score_scene_candidate`, `assumption_space_graph`, `compare_universes`, CSV/NumPy `.npy`/VTK exporters, all general pure-Python solvers, and `WorldState`/`WorldRunner`.
- `mathematics/`: organized into six subpackages — `core/` (numbers, intervals, units, enforcement), `geometry/` (vectors, complex, metric, spacetime, handedness), `linalg/` (linear, matrix, operators, spectrum, lattice, heap), `special/` (angles, trig, exp, hyperbolic, Bessel, elliptic, zeta), `analysis/` (duals, symbolic, quadrature, Kronrod, ODEs, Lohner, series), and `spectral/` (FFT, statistics, Monte Carlo). Imports `math` and `mathematics` alone.
- `physics/`: physical laws by domain, `tiers.py`, `theories/`, and `assumptions/` registries. Imports `math`, `mathematics`, and `physics` alone.
- `simulation/`: core shell (`scene.py`, `scene_records.py`, `scene_types.py`, `world.py`, `run_cache.py`, `state_cache.py`) plus twelve subpackages — `solvers/`, `api/`, `language/` (`frontend/`, `checker/`, `lowering/`, `codegen/`, `analysis/`, `tables/`), `numrel/`, `observables/`, `mechanics/`, `spacetime/`, `epistemic/`, `mixins/`, `presets/`, `datasets/`, and `tier_assumptions/`. Imports the Python standard library, `mathematics`, `physics`, and `simulation`.
- `viz/`: PySide6 sandbox core (`app.py`, `clock.py`, `refresh.py`) plus six subpackages — `controls/`, `views/`, `overlays/`, `chrome/`, `gpu3d/`, and `film/`. Reads `simulation` alone. Zero imports from `mathematics` or `physics`. Zero references to identifier `particle`.
- `figures/`: standalone SVG figures. Imports the standard library, `simulation`, and `figures` alone.
- `tools/`: 14 primary CLI entry scripts at root (`world.py`, `style.py`, `dep_graph.py`, `build_book.py`, `build_guide.py`, `book_latex.py`, `assumptions_table.py`, `language_docs.py`, `language_examples.py`, `language_stages.py`, `run_preset.py`, `screenshot.py`, `queue_run.py`, `test.sh`) plus subpackages `book/`, `language/`, `numrel/`, `bench/`, `figures_cli/`, `book_figures/`, `figlib/`, and `scene_tools/`. Reads `simulation` without computing physics.
- `worlds/`: `.scene` programs (`tier0` to `tier7`, `action`, `fields`, `equations`, `book`, `parts`, `ideal`, `showcase`, `films`, `examples`, `collision`) plus `numrel/` scripts.
- `docs/`: `site/` (graphical HTML documentation portal built by `tools/build_docs.py`), `guides/`, `project/` (`GOAL.md`, `plans/`), `book/`, `language/`, `notes/`, and `lab/`.

## Exact Commands

Use the project environment `/opt/anaconda3/envs/physics-engine/bin/python` (Python 3.11+ with `pytest==9.1.1`, `pyside6==6.11.2`, `black`, and `deno`). Pure-stdlib commands also run under `python3`.

```bash
# Scoped tests only (owner note 167 forbids routine full-suite runs; full suite takes 13+ CPU hours)
tools/test.sh tests/test_<touched>.py tests/test_architecture.py tests/test_style.py

# Word style and Simplified Technical English checks (scan must report 0 hits)
python3 tools/style.py scan
python3 tools/style.py ste <paths>

# Python formatting (line length 100)
black -q -l 100 <files>

# Scene language CLI
python3 tools/world.py build|lint|link|run|fmt|stage|pin|open|render|theory|principles|phase <file>

# Canonical preset readings (always quote numbers from CPython, outside PyPy)
python3 tools/run_preset.py <KEY> --at <times>

# Offscreen visual checks
QT_QPA_PLATFORM=offscreen python3 tools/screenshot.py sandbox|guide|book <target>
python3 tools/figlib/check.py <page>

# Generated artifact freshness checks (exit 1 when stale)
python3 tools/build_docs.py --check
python3 tools/assumptions_table.py --check
python3 tools/build_guide.py --check
python3 tools/build_book.py --check --jobs 8 --cache
python3 tools/language_stages.py --check
python3 tools/world.py pin --check

# Machine-wide throttle for heavy gates (3 shared slots)
python3 tools/queue_run.py -- <command>
```

## Non-Negotiable Invariants

1. Zero third-party numeric packages (`numpy`, `scipy`) and zero C99/`ctypes` extensions in `mathematics/`, `physics/`, `simulation/`, `physics_engine/`, `viz/`, `figures/`, or `tests/`. Every core solver (`simulation/solvers/`, `simulation/numrel/`) and straight-line interval emitter (`simulation/language/codegen/emit_targets.py`) runs in 100% pure Python stdlib.
2. Every non-`__init__.py` module in `mathematics/` and `physics/` declares top-level `TIER = (number, "letter")`, imports no later tier, and leaks no later-tier identifier unless logged in `REOPENED` (`tests/test_architecture.py`).
3. Every computed number is a proven outward-rounded binary64 `Quantity` (`A0.7`) or a labelled estimate. Comparisons use `decide()` (`UNDECIDED` raises on `bool()`, `A0.11`). Refusals go through `enforce()` (`A0.49`) with a registered `A<tier>.<n>` id on the line of the check.
4. Single-threaded enforcement (`A0.49`): `threading`, `concurrent`, `asyncio`, and `multiprocessing` are banned in `mathematics/`, `physics/`, and `simulation/` (exemptions: `simulation/spacetime/neptune.py`, `simulation/observables/film_readings.py`).
5. Cut-over tiers (`CUT_OVER = ("0", "1", "2", "3", "4", "5", "6", "7")` in `simulation/presets/__init__.py`) build presets exclusively from `worlds/tierT/KEY.scene`.
6. Measured figures live in `simulation/datasets/` with cited primary sources and standard uncertainties (`A0.40`, `docs/guides/data.md`). Model errors combine in quadrature; `3σ` agrees and `5σ` disagrees.
7. Every tracked text file complies with `docs/guides/project-style.md` (`tools/style.py scan` reports 0 hits).

## Key References

- Goal and solver map: `docs/project/GOAL.md`, `docs/project/plans/general_solver_rework.md`
- Tier specification and operations: `Physics Engine From Scratch — Tiered Build Specification.md`, `RUNME.md`, `docs/project/ARCHITECTURE.md`
- Project guides: `docs/guides/README.md`, `docs/guides/project-style.md`, `docs/guides/data.md`, `docs/guides/agent-operations.md`
- Status and tools: `docs/project/plans/status.md`, `tools/README.md`
