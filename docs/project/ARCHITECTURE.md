# Engine Architecture and Project A Technical Reference

This document records the verified module dependency boundaries, kernel subdirectories, core state
machines, and public Project A interfaces (Python SDK, CLI, and MCP stdio server) for
`physics-engine`. Governing vision: `docs/project/GOAL.md` and `docs/project/PLAN.md`.

## Layer Boundaries and File Dependency Graph

AST checks in `tests/test_architecture.py` enforce strict downward imports across every package.
`tools/dep_graph.py` builds the complete repository file-dependency graph under the convention
`A -> B` (arrow tail at `A`, arrow head at `B`) whenever file `B` imports from file `A`, grouping
every file into circled module clusters in `docs/project/dependency_graph.svg` (static vector) and
`docs/project/dependency_graph.html` (interactive zoom, search, and cluster filter).

| Package | Files | Python LOC | Allowed Imports | Role |
| --- | ---: | ---: | --- | --- |
| `mathematics/` | 52 | 9,932 | `math`, `mathematics` | Outward-rounded binary64 intervals (`Quantity`), tri-state `decide()`, `enforce()`, vectors, duals, symbolic calculus, linear algebra, Radau IIA ODEs, Gauss-Kronrod, FFT, discrete level sums (`series.py`), Monte Carlo. |
| `physics/` | 364 | 51,840 | `math`, `mathematics`, `physics` | Domain physics modules (each declaring `TIER = (number, "letter")`), two-axis theory grid (`physics/theories/`), and 41 assumption registries (`physics/assumptions/`, 446 unique `A`-IDs). |
| `simulation/` | 403 | 100,088 | stdlib, `mathematics`, `physics`, `simulation` | Kernel solvers (`solvers/`), public SDK/CLI/MCP (`api/`), `.scene` compiler (`language/`), 3+1 GR (`numrel/`), empirical `datasets/`, legacy `Scene` + `mixins/`, and `presets/`. Zero third-party numeric packages; single-threaded (`A0.49`). |
| `viz/` | 130 | 33,460 | stdlib, `simulation`, `viz`, PySide6 | Desktop sandbox, `gpu3d/`, and `film/` renderers. Zero imports from `mathematics` or `physics`; zero references to `particle`. |
| `figures/` | 15 | 1,146 | stdlib, `simulation`, `figures` | Standalone SVG figure builders. |
| `tools/` | 160 | 54,591 | stdlib, `mathematics`, `physics`, `simulation`, `viz`, `tools` | Maintenance scripts, book/guide/LaTeX builders, dependency graph generator, style checker, and test harnesses. |

### Kernel Subdirectories Across All Core Modules

Every core package is grouped into explicit domain subpackages with zero import cycles across the
entire 1,184-file repository (`tools/dep_graph.py`: 0 SCCs, 57 circled module clusters):

- `mathematics/` (6 subpackages, 0 loose root files, 0 cycles): `core/` (outward-rounded arithmetic with interned `Dimension` singletons and direct C-descriptor `Quantity` slots, intervals, units, enforcement), `geometry/` (vectors, complex numbers, metrics, Minkowski spacetime, handedness), `linalg/` (linear systems, matrices, operators, spectra, lattices, heaps), `special/` (angles, trig, exp, hyperbolic, Bessel, elliptic, zeta), `analysis/` (duals, symbolic calculus, quadrature, Kronrod, stiff ODEs, Lohner, discrete series), and `spectral/` (FFT, statistics, Monte Carlo).
- `simulation/` (12 subpackages + 6 core root files `scene.py`, `scene_records.py`, `scene_types.py`, `world.py`, `state_cache.py`, `run_cache.py`):
  - `solvers/` (18 files, 0 cycles, 100% pure Python): `action_ir`, `field_grid`, `state` (`WorldState`, `Term` adapters, `PES1`), `action_world`, `acoustics`, `field_world`, `field_equation`, `fluid_projection`, `quantum`, `dirac`, `eigen_solver`, `qft_rg`, `equation_world`, `field_ensemble`, `gauge_ensemble`, `spacetime_evolved`, `handover`.
  - `api/` (10 files, 0 cycles): `sdk`, `cli`, `mcp_server`, `server` (local `PES1` web workbench paired with `web/workbench/index.html`, `/api/phase`, `/api/assumption-space`, `/api/compare-universe`, `/api/fit`), `sweep`, `fitting` (`fit_scene`), `assumptions_explorer`, `exporters` (CSV, NumPy `.npy` v1.0, VTK Structured Points), and `verifier` (deterministic `[0.0, 1.0]` RLVR candidate grader).
- `physics_engine/`: top-level installable Python facade (PEP 562 lazy exports) re-exporting SDK, `SceneBuilder`, `emit_native_library`, `emit_compiled_fmu`, `enterprise_interop` (`export_vtu_binary`, `export_xdmf_bundle`, `export_gmsh_msh41_binary`), `serve_multiprocess` (`physics_engine/server_mp.py`), sweeps, `fit_scene`, Assumption-Space Explorer, RLVR verifier, scientific exporters, PCM WAV sonification, all general pure-Python solvers, and `WorldState`/`WorldRunner`.
- `simulation/solvers/_mesh_io.py` and `simulation/language/codegen/fem_fvm_c_emitter.py`: keep `simulation/solvers/` free of upward `simulation.api` and `subprocess` imports (AST-enforced by `test_solvers_do_not_import_api_or_subprocess` in `tests/test_architecture.py`).
- `simulation/paths.py`: shared asset path resolver for both editable repo checkouts and bundled wheel installs.
- `docs/site/`: offline 8-page graphical HTML documentation portal built by `tools/build_docs.py` (`--check` verified), including `assumptions.html` and `gallery.html`.
  - `language/` (5 stage subpackages + `pipeline.py`, `stages.py`, `tables/`, 0 cycles): `frontend/` (lex, parse, AST, diagnostics, fmt, tables), `checker/` (types, units, stance, expressions, evaluate), `lowering/` (form, lower, action, handover, toolchain), `codegen/` (pure-Python outward-rounded interval emit + `ilsolve`), `analysis/` (run, answers, principles, regime).
  - `numrel/` (14 files, 0 cycles, 100% pure Python): BSSN (`bssn_core.py`), AMR (`Forest`), punctures (`punctures.py`), horizons, GRHD (`hydro.py`), charged bodies (`particles.py`), diagnostics, and symbolic matter fields.
  - `observables/` (23 files, 0 cycles): `reading_core`, `readings`, `system_readings`, `handedness`, and domain reading extractors.
  - `mechanics/` (19 files, 0 cycles): `Scene` runtime engines for charges, constraints, contacts, frames, lagrangian systems, oscillations, and waves.
  - `spacetime/` (6 files, 0 cycles): geodesic integrators, black hole ray tracing, GR checks, and Neptune precomputation.
  - `epistemic/` (13 files, 0 cycles): assumptions, bends, universe stance, empirical `data`, predictions, phase diagrams, registry, colour, inputs (5 dead backward-compat re-export shims deleted).
  - `mixins/` (32 files, 0 cycles): `Scene` domain mixins including extracted `constraints.py`, `charges_and_springs.py`, `lagrangian.py`, and `relativity.py` (reducing `simulation/scene.py` from 5,906 to 4,167 LOC).
  - `datasets/` (104 files, 0 cycles): primary-source empirical measurements with standard uncertainties.
  - `presets/` (113 files, 0 cycles): strictly acyclic pedagogical catalog (`preset.py` leaf + `evidence_kept.wire_registry(ALL)` dependency inversion + `saved_runs.py` above `__init__.py`).
  - `tier_assumptions/` (20 files, 0 cycles): simulation-layer tier assumption registries.
- `viz/` (6 subpackages + 12 core root files, 0 cycles): `controls/`, `views/`, `overlays/`, `chrome/`, `gpu3d/`, `film/` (`wire_film` -> `seen` -> `bodies` -> `space`).
- `tools/` (8 subpackages + 14 primary CLI scripts, 0 cycles): `book/`, `language/`, `numrel/`, `bench/`, `figures_cli/`, `book_figures/`, `figlib/`, `scene_tools/`.

## Core State Machines

### 1. Tri-State Interval Decision and Enforcement (`mathematics/core/enforcement.py`)

`decide(a, relation, b)` verifies dimension agreement (`DimensionError`, `A0.5`) and returns `True`,
`False`, or `UNDECIDED`. Calling `bool(UNDECIDED)` raises `TypeError` (`A0.11`). `enforce(id, holds,
message, error, lift=kind)` passes on `True`, raises `IndeterminateError` on `UNDECIDED` in every
mode, and on `False` raises unless an active `lifting(ledger)` block explicitly lifts `(id, kind)`
for a liftable kind (`INPUT`, `PRECONDITION`, `EVENT`; `HELD` always raises).

### 2. Scene Language Compiler Pipeline (`simulation/language/pipeline.py`)

Stages execute in order: `handover.prepare` (optional rule 6.4.6 sub-world start) -> `lex` (`E1xx`)
-> `parse` (`E2xx`) -> `link` (`E3xx`, `E7xx` lockfile SHA-256 verification) -> `check` (`E4xx`
types/units/action, `E5xx` tiers, `E6xx` counts/defaults) -> `lower` (`action.through` or granular
calls; `E452` blocks unrepresented mixing, `E224` flags unbuilt rows) -> `emit` (straight-line
interval pure Python (`emitted-py`) or `NotEmitted`) -> `run` (`E801` refusal, `E802` unanswerable ask, `E901`
compiler fault).

### 3. Adaptive Theory Handover (`simulation/solvers/handover.py`, `physics/theories/grid.py`)

Under `theory adaptive` with relative precision share `precision`, each particle begins in the
cheapest valid theory (`NEWTONIAN`, `SPECIAL`, or `POST_NEWTONIAN`). After each step, margins from
`v/c` and `|U|/(m c^2)` trigger hand-up when `margin <= 1.0`, preserving canonical `(q, p)` and
re-deriving velocity from the target theory's Legendre transform. Hand-down requires hysteresis
(`below > 1.0` and `below > previous`) to prevent oscillation across the validity boundary.

### 4. Composite Multi-Physics Stepping (`simulation/solvers/state.py`)

`WorldRunner.step(dt)` advances all registered `Term` objects on one clock via `lie_trotter` or
`strang` splitting, records UI-agnostic `WorldState.snapshot()` frames (serializable to `PES1`
binary frames), and exposes `regime_check(theory, precision, enforce_radius)` to walk
`physics/theories/tree.py` over the recorded trajectory (`A19.7`).

## Project A Interfaces (SDK, CLI, MCP Server)

Packaged in `pyproject.toml` (`physics-engine==0.2.0`) with zero required third-party dependencies.
Full setup guide: `docs/guides/mcp-and-sdk.md`.

### Python SDK (`simulation/api/sdk.py`)

- Compilation and codegen: `compile_scene`, `compile_file`, `emit_scene` (`target="python"`)
- Execution: `run_scene`, `run_file` (`backend="reference" | "emitted-py"`)
- Parameter estimation & universe comparison: `sweep_scene`, `fit_scene`, `assumption_space_graph`, `compare_universes`
- Symbolic and epistemic inspection: `inspect_principles`, `infer_theory`, `theory_tree`
- Registries and empirical data: `list_assumptions`, `get_assumption`, `list_datasets`, `get_dataset`, `compare_with_dataset`, `list_worlds`
- Direct programmatic worlds: re-exports `WorldState`, `WorldRunner`, `FieldSlot`, and all `Term` adapters.

### CLI (`world` / `python3 -m simulation.api.cli`)

Subcommands: `check`, `run`, `emit` (`--target python`), `sweep`, `fit`, `verify`, `principles`,
`theory`, `assumptions`, `assumption-space`, `compare-universe`, `datasets`, `tree`, `worlds`, `mcp`, and `serve` (`--host`, `--port`).
Every query subcommand supports `--json`.

### Local Web Workbench (`world serve` / `simulation/api/server.py`)

Single-threaded standard-library `HTTPServer` (`A0.49` compliant) serving `web/workbench/index.html`
alongside REST endpoints (`/api/health`, `/api/worlds`, `/api/world`, `/api/check`, `/api/run`,
`/api/run.pes1`, `/api/emit`, `/api/principles`, `/api/theory`, `/api/tree`, `/api/assumptions`,
`/api/datasets`). Trajectories stream as length-prefixed `PES1` binary frames decoded in browser
JavaScript via `DataView`.

### MCP Stdio Server (`physics-mcp` / `python3 -m simulation.api.mcp_server`)

Synchronous single-threaded JSON-RPC 2.0 server (`A0.49` compliant) supporting both NDJSON and
`Content-Length` framed stdio transport. Exposes 10 tools (`physics_check`, `physics_run`,
`physics_principles`, `physics_theory`, `physics_emit`, `physics_sweep`,
`physics_verify_candidate`, `physics_assumptions`, `physics_datasets`, `physics_theory_tree`)
and 2 resources (`physics://theory-tree`, `physics://language-grammar`).
