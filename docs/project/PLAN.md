# Master Plan: General Physics Compiler, Solver, IDE, and Graduate Monograph

This document consolidates the live engineering and product roadmap under `docs/project/GOAL.md` (2026-12-25) and owner notes 174 to 180. Superseded plans from the 38-tier fixed-menu era live in `docs/project/plans/archive/`.

## Core Product Identity

The repository converges on four interlocking deliverables:

1. General physics compiler and runtime (`simulation/language/`, `simulation/world_state.py`, `simulation/codegen.py`):
   - Programs state laws directly as Lagrangians, Lagrangian densities, Hamiltonians, Euclidean actions, gauge actions, or differential-algebraic and field equations.
   - Static checking enforces dimensions, units, types, and physical assumptions at the line of fault.
   - One unified `WorldState` and operator-splitting kernel steps particles, fields on grids, gauge links, scalar ODE/DAE variables, and curved spacetime together.
   - One C99 and future WebAssembly code generator compiles symbolic graphs to native loops with outward-rounded IEEE 754 binary64 interval enclosures (`A0.7`).
2. Opt-in granular theory and benchmark layer (`physics/theories/`, `simulation/handover.py`, `simulation/datasets/`, `worlds/`):
   - Approximations (Newtonian, post-Newtonian, special-relativistic, rigid, continuum, uniform fields) sit explicitly above the general solver with quantified small parameters and model errors.
   - Primary historical and modern measurements check solver output statistically (`3σ` / `5σ` with model error combined in quadrature).
3. Unified modern frontend (Desktop + Web):
   - PySide6 `viz/` stays frozen for maintenance until parity.
   - One replacement frontend (WebGPU viewport + CodeMirror 6 `.scene` IDE + KaTeX typography + camera-track film capture, packaged via Tauri for desktop and WASM for web) replaces the fragmented desktop sandbox, popup `gpu3d`, `viz/lessons.py`, hand-ported JS guides, and bespoke film scripts.
4. Self-contained graduate+ physics monograph (`docs/book/`):
   - One canonical teaching surface written at graduate+ mathematical and physical depth (Arnold, Weinberg, Landau-Lifshitz, MTW, Shankar, Tao) in natural scholarly prose, free of synthetic engine-run filler in the main text.
   - Explainers under `simulation/presets/explainers/` shrink to concise in-app lab cards pointing to the relevant book chapter.

## Active Roadmap

### Phase 1: Foundation and Hygiene (Done 2026-12-28)

- Migrated agent rules and skills to Antigravity (`AGENTS.md`, `.agents/rules/`, `.agents/skills/`).
- Rescued dirty Claude worktrees to `saved/claude-*` branches and removed `.claude/` and `CLAUDE.md`.
- Pruned 31+ MB of stale plan screenshots, abandoned generated lab HTML, empty `docs/book/history/`, dead v1 drafts, and stale `.world` build artifacts.
- Deduplicated `tests/language/corpus/tier0..7/` onto `worlds/tier0..7/` as single source of truth.
- Introduced `simulation/world_state.py` (`WorldState` + `Term` + Lie-Trotter/Strang splitting) and `simulation/codegen.py` (centralized C99/interval compiler).
- Fixed `worlds/fields/DAMPED_STRING_TELEGRAPH.scene`, hoisted Tier 14a Schrödinger invariants, cached `wave_runs`, and fixed `test_viz_sandbox.py` double-execution and widget churn.
- Freed `docs/book/` from technical-doc regexes and established the graduate+ monograph bar with rewritten Chapter 12.

### Phase 2: Engine Unification and Test Slimming (Next)

1. Merge and retire rescued Dec 28 branches (`language/rows-4`, `solver/numrel-2`, `phase/gallery-2`, `book/part2-b`, `book/part2-c`, `book/figures-review`) after verification.
2. Extend `simulation/world_state.py` and `simulation/codegen.py`:
   - Emit C99 for general `ActionSystem` and `GaugeEnsemble` (plus coupled site+link lattice actions).
   - Add implicit/IMEX and Poisson-projection steppers to `FieldEquations` for arbitrary-domain Navier-Stokes and stiff diffusion.
   - Merge `physics/analytical/field_theory.py` and `physics/relativity/general/numerical/action.py`, exposing `numrel` AMR, GRHD, and matter fields through `WorldState`.
3. Dismantle `simulation/scene.py` (5,923 LOC + 27 mixins) into composition over `WorldState` and generic `Observable` queries; move `presets/` and `datasets/` out of core `simulation/` into `catalog/` and `benchmarks/`.
4. Rewrite the remaining 52 `_at_rest` calculator presets (Tiers 14b to 19) onto general solver laws and collapse the 61 Python assumption-registry modules into compact TOML data.
5. Finish cutting the test suite from 13.2 CPU hours to under 30 CPU minutes (wire `run_cache` across preset tests, collapse markdown-parsing explainer tests into one contract linter, close the 58-file slow-test CI gap, delete CRC-32 subsampling).

### Phase 3: Unified Frontend and Packaging

1. Define a versioned Compiler RPC + Binary Frame Stream protocol (`compile`, diagnostics, Action IR, principles, packed float/double trajectories, grid textures, interval bounds).
2. Add WebAssembly compilation target to `simulation/codegen.py` so the same C99 kernels run in desktop native workers and browser Web Workers.
3. Build the unified IDE + WebGPU simulator + embedded `<WorldCanvas>` book reader (Tauri desktop + static web build), retiring PySide6 `viz/`, `viz/gpu3d/`, `viz/film/`, `docs/lab/guide/*.js`, and `docs/book/port/*.js`.
4. Package the standalone CLI and Python wheel (`physics-engine` / `world` CLI + C99 backend) for PyPI, plus desktop installers and web demo.

### Phase 4: Volume I Release and Beyond

1. Ship Volume I of the graduate+ monograph (Prologues + Parts I and II + Interludes A to C, complete with verified primary-source notes, worked derivations, and graduate problem sets) alongside Solver + IDE v1.0.
2. Scale Volumes II to IV (Statistical Mechanics, Electrodynamics and Relativity, Quantum Mechanics, QFT, Standard Model, Cosmology and Stars) on top of the stabilized compiler, solver, and publishing stack.
