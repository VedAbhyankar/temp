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

### Kernel Subdirectories Inside `simulation/`

Core simulation modules are separated by responsibility into explicit subdirectories with zero
import cycles inside `simulation/solvers/`, `simulation/api/`, `simulation/numrel/`, and
`simulation/mixins/`:

- `simulation/solvers/` (15 files, 0 cycles):
  - `action_ir.py`: pure-data `Particle`, `Anchor`, `Part`, `ActionWorld` dataclasses and lossless binary64 JSON codecs (`encode`, `decode`).
  - `codegen.py`: centralized C99 and WebAssembly (`wasm32`) builder and `.cache/codegen/` content-hash cache supporting strict IEEE 754 `INTERVAL_FLAGS` (`-frounding-math -fno-fast-math -ffp-contract=off`), `FLOAT_FLAGS`, and automatic OpenMP detection.
  - `field_grid.py`: shared leaf `Grid`, `FieldWorldError`, B-spline weights, and symbolic derivative helpers.
  - `state.py`: unified `WorldState`, `WorldRunner` (Lie-Trotter and Strang operator splitting), `PES1` binary frame codec (`to_binary`, `from_binary`), `regime_check()`, and all 8 `Term` adapters (`ActionTerm`, `FieldTerm`, `FieldEquationTerm`, `EquationTerm`, `EnsembleTerm`, `FluidProjectionTerm`, `SpacetimeTerm`, `CouplingTerm`).
  - `action_world.py`: Lagrangian, Hamiltonian, Rayleigh, and holonomic/unilateral constraint solver.
  - `field_world.py`: variational PDE densities and two-way B-spline PIC bodies (C99).
  - `field_equation.py`: method-of-lines PDEs with von Neumann stability check, explicit RK4/Euler, and compiled C99 matrix-free restarted Newton-GMRES implicit midpoint (Crank-Nicolson) and backward Euler steppers.
  - `fluid_projection.py`: compiled C99 2D incompressible Navier-Stokes Chorin fractional-step / Jacobi-CG Poisson projection solver on periodic and lid-driven cavity domains.
  - `quantum_c99.py`: compiled C99 unitary 1D (Thomas / Sherman-Morrison) and 2D (symmetric ADI) Crank-Nicolson Schrodinger wavepacket solvers with outward-rounded `Quantity` expectation bounds.
  - `equation_world.py`: stiff index-1 ODE/DAE, free-energy minimization, and discrete level sums (Radau IIA).
  - `field_ensemble.py` and `gauge_ensemble.py`: C99 scalar Euclidean Metropolis, lattice gauge (`u1`, `zN` heat-bath, `su2`, `su3` Cabibbo-Marinari), and coupled `GaugeHiggsEnsemble` samplers.
  - `spacetime_evolved.py` and `handover.py`: 3+1 BSSN spacetime, AMR (`EvolvedAMR`), GRHD/scalar matter (`EvolvedMatter`) bridges, and `theory adaptive` canonical handover driver.
- `simulation/api/` (5 files, 0 cycles): public Python SDK (`sdk.py`), standalone `world` CLI (`cli.py`), zero-dependency JSON-RPC 2.0 MCP stdio server (`mcp_server.py`), and single-threaded local HTTP workbench + `PES1` binary trajectory server (`server.py`, paired with `web/workbench/index.html`).
- `simulation/numrel/` (14 files, 0 cycles): OpenMP C99 BSSN, AMR (`Forest.save`/`load`), punctures, horizons, GRHD, and symbolic matter fields.
- `simulation/language/` (46 files, 0 cycles): `.scene` compiler, straight-line C99/Python/WASM interval emitter (including `tan`/`atan`/`atan2`/`sinh`/`cosh`/`tanh`/`exp`/`log`, rotating frames, and arbitrary $N$-DOF moving mass matrices via verified Rump interval linear solves), symbolic principles, and regime inference.
- `simulation/mixins/` (28 files, 7,554 LOC, 0 cycles): legacy `Scene` domain mixins isolated from the general solver core.
- `simulation/presets/` (113 files, 16,418 LOC): pedagogical presets decoupled from `simulation/language/` and `simulation/solvers/` via `simulation/bends.py`.
- `simulation/datasets/` (104 files, 10,971 LOC): primary-source empirical measurements with citations and standard uncertainties.

## Core State Machines

### 1. Tri-State Interval Decision and Enforcement (`mathematics/enforcement.py`)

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
interval C99/Python/WASM or `NotEmitted`) -> `run` (`E801` refusal, `E802` unanswerable ask, `E901`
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

- Compilation and codegen: `compile_scene`, `compile_file`, `emit_scene` (`target="c" | "python" | "wasm"`)
- Execution: `run_scene`, `run_file` (`backend="reference" | "emitted-c" | "emitted-py"`)
- Symbolic and epistemic inspection: `inspect_principles`, `infer_theory`, `theory_tree`
- Registries and empirical data: `list_assumptions`, `get_assumption`, `list_datasets`, `get_dataset`, `compare_with_dataset`, `list_worlds`
- Direct programmatic worlds: re-exports `WorldState`, `WorldRunner`, `FieldSlot`, and all `Term` adapters.

### CLI (`world` / `python3 -m simulation.api.cli`)

Subcommands: `check`, `run`, `emit` (`--target c|python|wasm`), `principles`, `theory`,
`assumptions`, `datasets`, `tree`, `worlds`, `mcp`, and `serve` (`--host`, `--port`). Every query
subcommand supports `--json`.

### Local Web Workbench (`world serve` / `simulation/api/server.py`)

Single-threaded standard-library `HTTPServer` (`A0.49` compliant) serving `web/workbench/index.html`
alongside REST endpoints (`/api/health`, `/api/worlds`, `/api/world`, `/api/check`, `/api/run`,
`/api/run.pes1`, `/api/emit`, `/api/principles`, `/api/theory`, `/api/tree`, `/api/assumptions`,
`/api/datasets`). Trajectories stream as length-prefixed `PES1` binary frames decoded in browser
JavaScript via `DataView`.

### MCP Stdio Server (`physics-mcp` / `python3 -m simulation.api.mcp_server`)

Synchronous single-threaded JSON-RPC 2.0 server (`A0.49` compliant) supporting both NDJSON and
`Content-Length` framed stdio transport. Exposes 8 tools (`physics_check`, `physics_run`,
`physics_principles`, `physics_theory`, `physics_emit`, `physics_assumptions`, `physics_datasets`,
`physics_theory_tree`) and 2 resources (`physics://theory-tree`, `physics://language-grammar`).
