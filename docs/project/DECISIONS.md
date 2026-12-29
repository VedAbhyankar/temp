# Architectural and Engineering Decision Log

This log records every autonomous decision taken during the full repository revamp of `physics-engine` (2026-12-28 to 2026-12-29), together with the problem solved, trade-offs evaluated, files changed, and verification evidence.

## 1. Repository Safety, Hygiene, and Antigravity Migration

### D1. Untouched Pre-Revamp Backup and Dirty Worktree Preservation
- Decision: Create branch `backup/pre-revamp-2026-12-28` at the original pre-revamp `HEAD` (`adb70230029a60df0179f85d6b091a1a48ccbf2f`) and snapshot every dirty Claude worktree onto `saved/claude-*` branches before cleaning up 468 merged local branches and retiring `.claude/` and `CLAUDE.md`.
- Rationale: Reversible provenance guarantees zero lost code while removing stale Claude-era scaffolding and consolidating agent context into `AGENTS.md`, `.agents/rules/`, and `.agents/skills/`.
- Status: Preserved untouched; verified against `git rev-parse backup/pre-revamp-2026-12-28`.

### D2. Integration of Seven Unmerged Work Branches
- Decision: Inspect and merge `origin/main`, `language/rows-4`, `solver/numrel-2`, `book/part2-b`, `book/part2-c`, `book/figures-review`, and `phase/gallery-2` into `main` prior to structural refactoring.
- Rationale: Prevented silent loss of active compiler rows, numerical relativity upgrades, book figures, and phase-portrait work before kernel reorganization.

## 2. Package Architecture and Cycle Demolition

### D3. Full Repository Subdirectory Reorganization (`mathematics/`, `simulation/`, `simulation/language/`, `viz/`, `tools/`)
- Decision: Eliminate large flat-file roots across all five major modules (286 loose files moved into 24 domain subpackages, matching `physics/`):
  - `mathematics/` (0 loose files at root): `core/`, `geometry/`, `linalg/`, `special/`, `analysis/`, `spectral/`.
  - `simulation/` (5 core files at root: `scene.py`, `scene_types.py`, `world.py`, `state_cache.py`, `run_cache.py`): `solvers/`, `api/`, `language/`, `numrel/`, `observables/`, `mechanics/`, `spacetime/`, `epistemic/`, `mixins/`, `presets/`, `datasets/`, `tier_assumptions/`.
  - `simulation/language/` (2 root files: `pipeline.py`, `stages.py` + `tables/`): `frontend/`, `checker/`, `lowering/`, `codegen/`, `analysis/`.
  - `viz/` (12 core app files at root): `controls/`, `views/`, `overlays/`, `chrome/`, `gpu3d/`, `film/`.
  - `tools/` (14 primary CLI entry scripts at root): `book/`, `language/`, `numrel/`, `bench/`, `figures_cli/`, `book_figures/`, `figlib/`, `scene_tools/`.
- Rationale: Makes every package readable at a glance in IDE/Finder trees, enforces clear layer boundaries via `tests/test_architecture.py`, and produces 54 clean circled module clusters in `docs/project/dependency_graph.{svg,html}` with 0 dangling imports and 0 new import cycles.

### D4. Full-Repository `A -> B` File Dependency Graph
- Decision: Build `tools/dep_graph.py` extracting exact AST module imports across all tracked Python files, emitting directed edges `A -> B` (tail at imported provider `A`, head at dependent `B`) with circled module subgraphs and Tarjan strongly connected component (SCC) diagnostics in `docs/project/dependency_graph.{svg,html}` (with `--check` freshness gate).
- Rationale: Made cyclic coupling directly observable and regression-tested.

### D5. Elimination of Compiler, Runtime, Scene, and Reading Import Cycles
- Decision: Sever `simulation/presets/` from `simulation/language/` via `simulation/bends.py`, and extract seven strictly acyclic leaf modules (`simulation/language/regime_core.py`, `simulation/language/emit_program.py`, `simulation/language/values.py`, `simulation/language/stages.py`, `simulation/language/run_core.py`, `simulation/scene_types.py`, `simulation/reading_core.py`) plus dependency injection in `simulation/language/handover.py`.
- Rationale: Reduced repository-wide SCCs from 4 (134 files in cycles) to 2 isolated non-core SCCs (`simulation/presets/` and `viz/film/`). Zero import cycles remain in `mathematics/`, `physics/`, `simulation/solvers/`, `simulation/api/`, `simulation/numrel/`, `simulation/language/`, `simulation/mixins/`, `simulation/scene.py`, `simulation/readings.py`, `figures/`, or `tools/`.

## 3. General Solver Capabilities

### D6. Centralized Content-Hashed C99 Compilation (`simulation/solvers/codegen.py`)
- Decision: Unify C99 shared-library compilation under `simulation/solvers/codegen.py` with two explicit flag profiles: strict IEEE 754 `INTERVAL_FLAGS` (`-frounding-math -fno-fast-math -ffp-contract=off`) for proven outward-rounded enclosures (`A0.7`), and `FLOAT_FLAGS` (`-O2 -std=c99 -shared -fPIC`) for PDE, fluid, quantum, and lattice kernels.
- Rationale: Eliminated duplicated compilation helpers while preserving zero third-party numeric dependencies (`numpy` and `scipy` remain prohibited).

### D7. Stiff Implicit PDE Stepping in `simulation/solvers/field_equation.py`
- Decision: Add compiled C99 matrix-free Newton–Krylov (`GMRES(24)` restarted with finite-difference Jacobian-vector products) supporting `implicit-midpoint` and `backward-euler` alongside explicit `rk4` and `forward-euler`.
- Rationale: Enables stiff parabolic and fourth-order PDEs (heat, reaction-diffusion, Cahn–Hilliard) far past the explicit CFL limit (`< 1e-10` error verified at 41x explicit CFL). Updated `tests/test_tier10_equation.py` to test unsupported-stepper refusal with `"unsupported-stepper"`.

### D8. 2D Incompressible Navier–Stokes Chorin Projection (`simulation/solvers/fluid_projection.py`)
- Decision: Implement a compiled C99 (with pure-Python reference fallback) 2D MAC staggered-grid Chorin fractional-step / Hodge pressure-projection solver (`FluidProjection2D`) supporting periodic domains and no-slip walls / lid-driven cavities, SSP-RK2 (Heun) advection, viscous Laplacian diffusion, Jacobi-preconditioned Conjugate Gradient Poisson solve, `A10.38` stability refusal, and `FluidProjectionTerm` integration in `simulation/solvers/state.py`.
- Rationale: Closes the Continuum / Fluids solver gap on general 2D incompressible flows; verified on exact Taylor–Green vortex decay ($O(h^2)$ convergence, $\|\nabla \cdot \mathbf{u}\|_\infty < 10^{-12}$) and $Re = 100$ lid-driven cavity recirculation.

### D9. Unitary C99 1D and 2D Crank–Nicolson Quantum Solvers (`simulation/solvers/quantum_c99.py`)
- Decision: Implement compiled C99 1D Thomas / Sherman–Morrison cyclic tridiagonal (`QuantumWave1D`) and 2D symmetric ADI Peaceman–Rachford (`QuantumWave2D`) unitary Crank–Nicolson Schrödinger solvers with pure-Python fallbacks and outward-rounded `Quantity` expectation/norm bounds.
- Rationale: Accelerates arbitrary-potential quantum wavepacket evolution while proving unitarity (`|norm - 1| < 1e-12`) and matching analytical free dispersion and harmonic coherent states.

### D10. Compiled C99 `SU(3)` Lattice Gauge and Coupled Gauge–Higgs Ensembles (`simulation/solvers/gauge_ensemble.py`)
- Decision: Extend `GaugeEnsemble` with compiled C99 `su3` Cabibbo–Marinari 3-`SU(2)`-subgroup Metropolis updates and Gram–Schmidt re-unitarization (`||U^dagger U - I||_inf < 1e-13`, `|det U - 1| < 1e-13`), plus `GaugeHiggsEnsemble` coupling `u1`/`su2` link fields to site scalar Higgs fields with Sokal autocorrelation error estimation. Updated `tests/test_tier10_gauge.py` to test unsupported-group refusal with `"su4"`.
- Rationale: Advances lattice gauge physics from Abelian/`SU(2)` toy models to full `SU(3)` Yang–Mills and gauge–Higgs phase structure at compiled C99 speed.

### D11. First-Class NumRel AMR, Scalar Field, and GRHD Bridges (`simulation/solvers/spacetime_evolved.py`)
- Decision: Keep `Evolved` unchanged for existing scene callers and add `EvolvedAMR` (wrapping `simulation.numrel.boxes.Forest` with SI-to-geometric unit conversion and automatic moving-box hierarchies) and `EvolvedMatter` (wrapping `Spacetime` with symbolic matter fields and `hydro.c` GRHD fluids).
- Rationale: Exposes the full C99 BSSN + AMR + GRHD numerical relativity engine through the clean `simulation.solvers` layer.

## 4. Straight-Line Interval Emitter and WebAssembly Target

### D12. Arbitrary $N$-DOF Moving Mass Matrix Interval Solver and Extended Intrinsics
- Decision:
  1. Add outward-rounded interval intrinsics (`itan`, `iatan`, `iatan2`, `isinh`, `icosh`, `itanh`) across `emit_runtime.py` (Python), `C_PRELUDE` (C99 `FE_UPWARD`), and `WASM_PRELUDE` (`wasm32` `nextafter`), with `tan`, `sinh`, `cosh`, and `tanh` symbolic lowering in `emit.py`.
  2. Add verified Rump preconditioned Neumann interval linear solver `ilsolve` (`Program.solve_linear` -> `lsolve` / `lget` SSA ops) in Python, C99, and `wasm32`, allowing `emit.py` (`solve_or_defer`) to emit RK4 worlds with moving mass matrices $M(q)$ of arbitrary block size $N \ge 4$ without symbolic adjugate explosion.
- Trade-off: Moving blocks of size $N \ge 4$ use box interval enclosure (`jacobian=None`) by default to avoid $O(N^4)$ symbolic Jacobian blowup while preserving 100% mathematically proven outward-rounded enclosures.
- Verification: Verified on a 4-link planar pendulum chain (dense $4 \times 4$ moving $M(q)$) across Python, C99, and `cc -std=c99 -Wall -Wextra -fsyntax-only` on `wasm_source()`.

### D13. `wasm32` Verification Without Local `wasm-ld`
- Decision: Because `wasm-ld` and `emcc` are absent on this host, emit portable C99 with `WASM_EXPORT(...)` attributes and `nextafter`-based outward rounding (zero `<fenv.h>` dependency) and validate syntax and strict warnings via `cc -std=c99 -Wall -Wextra -fsyntax-only`.

## 5. Product Packaging, SDK, MCP Server, and Local Web Workbench

### D14. Public SDK, `world` CLI, Stdio MCP Server, and Local `PES1` Web Workbench
- Decision: Package the verified compiler and epistemic layer under `pyproject.toml` and `simulation/api/`:
  - `simulation/api/sdk.py`: JSON-safe programmatic API preserving `(value, lower, upper, radius, dimension, label)` intervals and assumption IDs.
  - `simulation/api/cli.py`: `world check|run|emit|principles|theory|assumptions|datasets|tree|worlds|mcp|serve`.
  - `simulation/api/mcp_server.py`: zero-dependency stdio JSON-RPC 2.0 Model Context Protocol server.
  - `simulation/api/server.py` + `web/workbench/index.html`: single-threaded stdlib `HTTPServer` (`A0.49`-compliant) streaming binary `PES1` `WorldState` frames decoded directly in browser JavaScript via `DataView` with live playback, world browser, diagnostics, proven interval table, Noether principles, theory-tree view, and C99/WASM code inspector.
- Rationale: Unlocks immediate standalone distribution as a verified physics compiler, AI-agent epistemic tool, and browser-native workbench decoupled from PySide6.

## 6. Graduate Monograph, Book Math Gate, and LaTeX Export

### D15. Graduate+ Monograph Elevation of Volume I Keystones and Part II
- Decision: Elevate Chapters 9, 10, 11, 12, 13, 14, 15, 16 and Interlude D to self-contained graduate+ depth with explicit `::: proof` blocks, worked `::: example` derivations, graduate `::: problem` sets, zero `**bold**` prose, zero leaked `$`, and synthetic run summaries isolated in `::: sim` blocks. Remove the stray bold markup in Interlude E.
- Verification: `tools/build_book.py --math` reports 0 faults across all 45 built HTML pages; `tests/test_book.py` passes 100%.

### D16. LaTeX Exporter Hardening and Structural `--verify-tex` Validator
- Decision: Replace flat block booleans in `tools/book_latex.py` with a LIFO `block_stack`, use recursive `@@TEXSTASH<n>@@` restoration (zero NUL-byte leaks), and add `--verify-tex` checking balanced braces, matching `\begin{...}/\end{...}` environments, display-math pairing, inline `$` parity, and BibTeX key completeness across `docs/book/latex/volume1.{tex,bib}` (since `pdflatex` is absent locally).

## 7. Final Consolidation, Zero-Cycle Completion, Bit-Exact Optimization, and Volume I Completion

### D17. Zero Import Cycles Across All 1,159 Tracked Source Files (0 SCCs)
- Decision: Eliminate the final two repository SCCs:
  1. `simulation/presets/` (112 files): move `SavedRun` and `SAVED_RUNS` to leaf `simulation/presets/preset.py`, decouple `preset.py` from `evidence_kept.py` via `register_evidence_finder` and `evidence_kept.wire_registry(ALL)` invoked at the end of `simulation/presets/__init__.py`, remove `from simulation import presets` back-imports in `run_cache.py`, `saved_runs.py:record`, `tier5_predictions.py`, and `tier16c_thomas.py`.
  2. `viz/film/` (3 files): move shared space-film constants (`TITLE_SECONDS`, `FADE`, `PALETTE`, `_platform`) into leaf `viz/film/wire_film.py`, establishing strict order `wire_film` -> `seen` -> `bodies` -> `space`.
  3. Update `tools/dep_graph.py:cluster_of` to map `mathematics/` directly onto its 6 subpackages (`core`, `geometry`, `linalg`, `special`, `analysis`, `spectral`).
- Verification: `python3 tools/dep_graph.py` reports 1,159 files, 4,956 `A -> B` edges, 57 circled modules, and 0 SCCs.

### D18. Monolith Split, Dead Shim Deletion, and Duplicate Removal
- Decision:
  1. Delete 5 dead re-export shims (`simulation/epistemic/{constraint,gas,induction,optics,statistical}_assumptions.py`), updating their 5 test imports directly to `simulation.tier_assumptions.tier*`, and remove the unreferenced 366 KB root duplicate `Dimensions and Error Ranges.html`.
  2. Extract `simulation/scene_records.py` (588 LOC) and four domain mixins (`simulation/mixins/{constraints,charges_and_springs,lagrangian,relativity}.py`) from `simulation/scene.py`, shrinking `scene.py` from 5,906 to 4,167 LOC while removing a shadowed duplicate `@property def electrostatics` and fixing the missing `A13.31` citation in `simulation/mechanics/charged_wire.py`.

### D19. Bit-Exact Core Arithmetic Optimization and Picklable Action Systems
- Decision:
  1. Intern `Dimension.__new__` singletons with per-dimension `_mul`/`_div` lookup dicts, bind C-level slot descriptors (`Quantity.*.__set__`, `Vector.components.__set__`, `Dual.*.__set__`), inline Dekker corner products with exact 1-corner and 2-corner point-interval fast paths, replace repeated `math.isfinite` C calls with IEEE-754 `x - x == 0.0`, and skip redundant `_g_on` evaluation in `Scene._forces_on` when `weight=False`.
  2. Replace unpicklable local closures in `simulation/solvers/action_world.py:particle_system` with top-level picklable `_ParticlePlaces` and `_ParticlePotential` callables, unlocking `simulation/run_cache.py` for all 279 cut-over Tier 0–7 presets and wiring `run_cache.run_preset` across `tests/test_tier{1,2,3,4,7}_presets.py`.
- Verification: 1.83x measured speedup (`0.2463 s` -> `0.1344 s` on 200 steps of `DROP_ENERGY`) with 100% bit-for-bit identical IEEE-754 hex endpoints, zero approximation, and `test_run_cache.py` + `test_saved_runs.py` passing.

### D20. Completion of All 20 Volume I Chapters and Interludes
- Decision: Elevate the remaining 10 Volume I files (`prologue-1`, `prologue-2`, `03`, `04`, `05`, `interlude-b`, `06`, `07`, `08`, and `16-fluids` examples) with formal `::: proof` blocks, worked `::: example` derivations, and graduate `::: problem` sets so every chapter and interlude in Volume I meets uniform graduate+ monograph depth with 0 math faults and 0 TeX faults.
- Verification: `python3 tools/book_latex.py --verify-tex --check` exits 0 with 0 structural faults across 957 KB of TeX and 94 KB of BibTeX.

## 8. Style Compliance and Golden Test Hygiene

### D21. Zero `tools/style.py scan` Hits Across All Tracked Files
- Decision: Remediate all 898 pre-existing `docs/guides/project-style.md` violations across code, docstrings, comments, tests, and guides, and enforce 0 hits on every new and edited tracked file.

## 9. Practical Simulation Suite, Packaging, Graphical Documentation Portal, and RLVR Training Infrastructure

### D22. High-Order Symplectic `yoshida4` and Adaptive `rk45` Integrators, Sweeps, and Scientific Exporters
- Decision:
  1. Implement Yoshida (1990) 4th-order triple-jump symplectic integrator `yoshida4` and Dormand–Prince 5(4) adaptive `rk45` (FSAL) in `physics/analytical/integrators.py`, wire both through `simulation/mechanics/lagrangian_systems.py`, `simulation/language/lowering/action.py`, `simulation/language/tables/constructs/tier10.toml`, and `simulation/language/analysis/principles.py` (with 3-stage Liouville rounding budget for `yoshida4`).
  2. Add zero-dependency scientific exporters (`simulation/api/exporters.py`: CSV, NumPy `.npy` v1.0 `<f8`, VTK Legacy `STRUCTURED_POINTS` for ParaView/VisIt) and parameter/step-size convergence sweep driver (`simulation/api/sweep.py` + `world sweep` + MCP `physics_sweep`).
  3. Expose top-level installable package facade `physics_engine/__init__.py` and complete `pyproject.toml` wheel package-data (`tables/`, `numrel/*.c`, `datasets/files/`, `presets/explainers/`).

### D23. Concept-Guided Graphical HTML Documentation Portal (`docs/site/`) and README Refresh
- Decision: Build `tools/build_docs.py` (with `--check` freshness gate) generating six offline, XML-valid SVG-illustrated HTML pages under `docs/site/` (`index`, `mathematics`, `physics`, `simulation`, `language`, `simulation-and-ai`) pulled live from registries and `simulation/language/tables/`, and update `README.md`, `docs/README.md`, `docs/guides/README.md`, `mathematics/README.md`, `physics/README.md`, and `simulation/README.md`.

### D24. Deterministic RLVR Candidate Verifier and Small-Model `.scene` Corpus Exporter
- Decision: Add `simulation/api/verifier.py` (`score_scene_candidate`, exposed via `physics_engine`, `world verify`, and MCP `physics_verify_candidate`) scoring `.scene` candidates deterministically on `[0.0, 1.0]` across lex/parse, dimensional/tier checking, execution, and physics/conservation/evidence checks with structured `repair_feedback`. Add `tools/language/export_training_data.py` harvesting all 469 standalone `.scene` worlds and 295 preset explainers into ChatML SFT and RLVR/GRPO JSONL datasets.

### D18. Golden Language Test Reconciliation
- Decision:
  - Fix the truncated `E423` example in `docs/project/plans/language_spec.md` (`5:3-14`, `takes an acceleration.`) and regenerate `E423_mass_and_force.out` via `tools/language_examples.py`.
  - Refresh the 9 sprint golden `.out` files (`E225`, `E440`–`E444`, `E446`–`E448`) to match current rule citations `(rule 6.x.y)` and exact column spans.
  - Record `E445_no_rule` in `GOLDEN_GAPS` as retired (arbitrary holonomic constraints now lower cleanly via Lagrange multipliers, `A10.17`), remove fixed `tier9/A_MILLION_BEADS` from `ORDER_GAPS`, and sort `tier.uses` in `_without_locations` in `tests/test_language_tools.py` so declaration-order-invariant `tier.uses` metadata matches across `fmt` round-trips (`FOUCAULT_PANTHEON`).
