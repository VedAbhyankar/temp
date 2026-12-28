# Engine Architecture and Project A Technical Reference

This document records the verified module dependency boundaries, core state machines, and public
Project A interfaces (Python SDK, CLI, and MCP stdio server) for `physics-engine`. Governing vision:
`docs/project/GOAL.md` and `docs/project/PLAN.md`.

## Layer Boundaries and Dependency Graph

AST checks in `tests/test_architecture.py` enforce strict downward imports across every package:

| Package | Allowed Imports | Role |
| --- | --- | --- |
| `mathematics/` | `math`, `mathematics` | Outward-rounded binary64 intervals (`Quantity`), tri-state `decide()`, `enforce()`, vectors, duals, symbolic calculus, linear algebra, Radau IIA ODEs, Gauss-Kronrod, FFT, Monte Carlo. |
| `physics/` | `math`, `mathematics`, `physics` | Domain physics modules (each declaring `TIER = (number, "letter")`), two-axis theory grid (`physics/theories/`), and 41 assumption registries (`physics/assumptions/`, 446 unique `A`-IDs). |
| `simulation/` | stdlib, `mathematics`, `physics`, `simulation` | General solvers, `.scene` compiler (`simulation/language/`), public SDK/CLI/MCP surface, datasets (`simulation/datasets/`), legacy `Scene`, and presets (`simulation/presets/`). Zero third-party numeric packages; single-threaded (`A0.49`). |
| `viz/` | stdlib, `simulation`, `viz`, PySide6 | Desktop sandbox, `gpu3d/`, and `film/` renderers. Zero imports from `mathematics` or `physics`; zero references to `particle`. |
| `figures/` | stdlib, `simulation`, `figures` | Standalone SVG figure builders. |
| `tools/` | stdlib, `mathematics`, `physics`, `simulation`, `viz`, `tools` | Repository maintenance scripts, book/guide builders, style checker, and test harnesses. |

### Decoupled General Solver Core

General physics solvers sit cleanly outside the legacy `Scene` and `presets` import cycle via two
zero-cycle leaf modules:

- `simulation/action_ir.py`: pure-data `Particle`, `Anchor`, `Part`, `ActionWorld` dataclasses and lossless binary64 JSON codecs (`encode`, `decode`), re-exported by `simulation/language/action.py`.
- `simulation/codegen.py`: centralized C99 shared-library builder and `.cache/codegen/` content-hash cache supporting strict IEEE 754 `INTERVAL_FLAGS` (`-frounding-math -fno-fast-math -ffp-contract=off`), `FLOAT_FLAGS`, and automatic OpenMP detection.

Every general solver imports `simulation.action_ir` and `simulation.codegen` directly and composes
through `simulation/world_state.py`:

- `ActionTerm` -> `simulation/action_world.py` (Lagrangian, Hamiltonian, Rayleigh, holonomic/unilateral constraints)
- `FieldTerm` -> `simulation/field_world.py` (variational PDE densities + two-way B-spline PIC bodies, C99)
- `FieldEquationTerm` -> `simulation/field_equation.py` (method-of-lines PDEs + von Neumann stability check, C99)
- `EquationTerm` -> `simulation/equation_world.py` (stiff index-1 ODE/DAE + free-energy minimization, Radau IIA)
- `EnsembleTerm` -> `simulation/field_ensemble.py` (scalar Euclidean Metropolis, C99) and `simulation/gauge_ensemble.py` (lattice gauge `u1`, `zN` heat-bath, `su2` Metropolis, C99)
- `SpacetimeTerm` -> `simulation/numrel/spacetime.py` (3+1 BSSN, punctures, GRHD, symbolic matter fields, OpenMP C99)
- `CouplingTerm` -> arbitrary bidirectional state couplings stepped via Lie-Trotter (order 1) or symmetric Strang (order 2) splitting in `WorldRunner`.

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
interval C99/Python or `NotEmitted`) -> `run` (`E801` refusal, `E802` unanswerable ask, `E901`
compiler fault).

### 3. Adaptive Theory Handover (`simulation/handover.py`, `physics/theories/grid.py`)

Under `theory adaptive` with relative precision share `precision`, each particle begins in the
cheapest valid theory (`NEWTONIAN`, `SPECIAL`, or `POST_NEWTONIAN`). After each step, margins from
`v/c` and `|U|/(m c^2)` trigger hand-up when `margin <= 1.0`, preserving canonical `(q, p)` and
re-deriving velocity from the target theory's Legendre transform. Hand-down requires hysteresis
(`below > 1.0` and `below > previous`) to avoid oscillation across the validity boundary.

### 4. Composite Multi-Physics Stepping (`simulation/world_state.py`)

`WorldRunner.step(dt)` advances all registered `Term` objects on one clock via `lie_trotter` or
`strang` splitting, records UI-agnostic `WorldState.snapshot()` frames, and exposes
`regime_check(theory, precision, enforce_radius)` to walk `physics/theories/tree.py` over the
recorded trajectory (`A19.7`).

## Project A Interfaces (SDK, CLI, MCP Server)

Packaged in `pyproject.toml` (`physics-engine==0.2.0`) with zero required third-party dependencies.

### Python SDK (`simulation/sdk.py`)

- Compilation and codegen: `compile_scene`, `compile_file`, `emit_scene`
- Execution: `run_scene`, `run_file` (`backend="reference" | "emitted-c" | "emitted-py"`)
- Symbolic and epistemic inspection: `inspect_principles`, `infer_theory`, `theory_tree`
- Registries and empirical data: `list_assumptions`, `get_assumption`, `list_datasets`, `get_dataset`, `compare_with_dataset`, `list_worlds`
- Direct programmatic worlds: re-exports `WorldState`, `WorldRunner`, `FieldSlot`, and all `Term` adapters.

### CLI (`world` / `python3 -m simulation.cli`)

Subcommands: `check`, `run`, `emit`, `principles`, `theory`, `assumptions`, `datasets`, `tree`,
`worlds`, and `mcp`. Every subcommand supports `--json` machine-readable output.

### MCP Stdio Server (`physics-mcp` / `python3 -m simulation.mcp_server`)

Synchronous single-threaded JSON-RPC 2.0 server (`A0.49` compliant) supporting both NDJSON and
`Content-Length` framed stdio transport. Exposes 8 tools (`physics_check`, `physics_run`,
`physics_principles`, `physics_theory`, `physics_emit`, `physics_assumptions`, `physics_datasets`,
`physics_theory_tree`) and 2 resources (`physics://theory-tree`, `physics://language-grammar`).
