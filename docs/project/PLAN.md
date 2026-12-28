# Master Plan: General Physics Compiler, Solver, IDE, and Graduate Monograph

This document consolidates the live engineering and product roadmap under `docs/project/GOAL.md`
(2026-12-25) and owner notes 174 to 180. Superseded plans from the 38-tier fixed-menu era live in
`docs/project/plans/archive/`.

## Core Product Identity

The repository converges on four interlocking deliverables:

1. General physics compiler and runtime (`simulation/language/`, `simulation/solvers/`, `simulation/api/`):
   - Programs state laws directly as Lagrangians, Lagrangian densities, Hamiltonians, Euclidean actions, gauge actions, or differential-algebraic and field equations.
   - Static checking enforces dimensions, units, types, and physical assumptions at the line of fault.
   - One unified `WorldState` and operator-splitting kernel steps particles, fields on grids, gauge links, scalar ODE/DAE variables, and curved spacetime together, exporting `PES1` binary frame snapshots.
   - One C99 and WebAssembly (`wasm32`) code generator compiles symbolic graphs to native loops with outward-rounded IEEE 754 binary64 interval enclosures (`A0.7`).
2. Opt-in granular theory and benchmark layer (`physics/theories/`, `simulation/solvers/handover.py`, `simulation/datasets/`, `worlds/`):
   - Approximations (Newtonian, post-Newtonian, special-relativistic, rigid, continuum, uniform fields) sit explicitly above the general solver with quantified small parameters and model errors.
   - Primary historical and modern measurements check solver output statistically (`3σ` / `5σ` with model error combined in quadrature).
3. Unified modern frontend (Desktop + Web):
   - PySide6 `viz/` stays frozen for maintenance until parity.
   - One replacement frontend (WebGPU viewport + CodeMirror 6 `.scene` IDE + KaTeX typography + camera-track film capture, packaged via Tauri for desktop and WASM for web) consumes `PES1` frames and `wasm32` kernels, replacing the fragmented desktop sandbox, popup `gpu3d`, `viz/lessons.py`, hand-ported JS guides, and bespoke film scripts.
4. Self-contained graduate+ physics monograph (`docs/book/`):
   - One canonical teaching surface written at graduate+ mathematical and physical depth (Arnold, Weinberg, Landau-Lifshitz, MTW, Shankar, Tao) in natural scholarly prose, with computational notes confined to collapsed `::: sim` blocks.
   - Compiles to both zero-fault MathML HTML (`tools/build_book.py`) and print-ready Volume I LaTeX (`tools/book_latex.py`).

## Active Roadmap

### Phase 1: Foundation, Reorganization, and Hygiene (Done 2026-12-28)

- Saved exact pre-revamp repository snapshot on `backup/pre-revamp-2026-12-28` (`adb702300`) and preserved dirty Claude worktrees on `saved/claude-*`; removed `.claude/` and `CLAUDE.md`; pruned 468 merged local branches.
- Migrated agent rules and skills to Antigravity (`AGENTS.md`, `.agents/rules/`, `.agents/skills/`).
- Integrated all 7 rescued Dec 28 branches (`origin/main`, `language/rows-4`, `solver/numrel-2`, `book/part2-b`, `book/part2-c`, `book/figures-review`, `phase/gallery-2`).
- Reorganized core `simulation/` modules into explicit zero-cycle kernel subdirectories (`simulation/solvers/`, `simulation/api/`, `simulation/mixins/`), severed `simulation/presets/` from `simulation/language/` via `simulation/bends.py`, and built full-repository `A -> B` file dependency graph artifacts (`tools/dep_graph.py`, `docs/project/dependency_graph.{svg,html}`).
- Fixed all 898 repository style hits down to 0 (`tools/style.py scan` exits 0).
- Deduplicated `tests/language/corpus/tier0..7/` onto `worlds/tier0..7/` and fixed `test_viz_sandbox.py` double-execution and widget churn.

### Phase 2: Project A, Solver Upgrades, and Volume I Part II (Done 2026-12-28)

- Shipped zero-dependency Project A package (`pyproject.toml`, `simulation/api/{sdk,cli,mcp_server}.py`, `docs/guides/mcp-and-sdk.md`).
- Compiled `gauge_ensemble.py` to C99 (135x warm speedup on `su2`), added compiled C99 matrix-free restarted Newton-GMRES implicit midpoint and backward Euler PDE steppers to `field_equation.py`, added `exp`/`log`, rotating frames, and block-by-block mass matrices to `emit.py`, added `wasm32` interval C99 codegen to `emit_targets.py` and `codegen.py`, and added the `PES1` binary frame codec to `simulation/solvers/state.py`.
- Eliminated all 15 book math faults (`tools/build_book.py --math` reports 0 faults across all 45 HTML pages), rewrote Volume I Part II Chapters 12, 13, 14, 15, and 16 to graduate+ monograph depth, and built the Volume I LaTeX exporter (`tools/book_latex.py`).

### Phase 3: Remaining Solver Consolidation and Test Slimming (Next)

1. Dismantle `simulation/scene.py` (5,923 LOC + 27 mixins in `simulation/mixins/`) into composition over `WorldState` and generic `Observable` queries; move `presets/` and `datasets/` out of core `simulation/` into optional `catalog/` and `benchmarks/` packages to eliminate the remaining 17-file language/Scene cycle.
2. Unify granular constructs (`tier00` to `tier18a`) to desugar into general `ActionWorld` rows (`tier10.toml`), retiring `E452` mixing restrictions.
3. Add Poisson pressure projection to `field_equation.py` for general-domain incompressible Navier-Stokes, add `SU(3)` and coupled site+link actions to `gauge_ensemble.py`, and expose full `numrel` AMR/GRHD/matter fields through `SpacetimeTerm`.
4. Rewrite the remaining 52 `_at_rest` calculator presets (Tiers 14b to 19) onto general solver laws and collapse Python assumption-registry modules into TOML data.
5. Cut the full test suite from 13.2 CPU hours to under 30 CPU minutes (wire `run_cache` across preset tests, C99-emit Tier 14a Crank-Nicolson loops, collapse explainer markdown tests into one schema gate, remove CRC-32 subsampling).

### Phase 4: Unified WebGPU + WASM Frontend and Volume I Publication

1. Build the unified IDE + WebGPU simulator + embedded book canvas (Tauri desktop + static web) powered by `wasm32` kernels and `PES1` binary streams, retiring PySide6 `viz/`, `viz/gpu3d/`, `viz/film/`, `docs/lab/guide/*.js`, and `docs/book/port/*.js`.
2. Verify all remaining Volume I bibliographic dossiers (Prologues + Ch 1 to 11), compile `docs/book/latex/volume1.tex` to publication PDF, and ship Volume I alongside `physics-engine` v1.0 on PyPI.
3. Scale Volumes II to IV (Statistical Mechanics, Electrodynamics and Relativity, Quantum Mechanics, QFT, Standard Model, Cosmology) on top of the stabilized compiler and publishing pipeline.
