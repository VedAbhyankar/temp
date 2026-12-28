# Project Status

Snapshot date: 2026-12-28 (post-revamp). Governing plan: `docs/project/PLAN.md` and
`docs/project/GOAL.md`. Pre-revamp backup branch: `backup/pre-revamp-2026-12-28` (`adb702300`).

## Solver Capability Matrix

| Domain | General Solver Path | Current Status and Next Steps |
| --- | --- | --- |
| Unified multi-physics state | `simulation/solvers/state.py` (`WorldState`, 7 `Term` adapters, Lie-Trotter and Strang splitting, `PES1` binary frame codec, `regime_check`) | Complete across all general solvers with 0 import cycles; `Scene` still holds 27 isolated mixins in `simulation/mixins/` pending gradual dismantling |
| Unified C99 and WASM codegen | `simulation/solvers/codegen.py` (IEEE 754 `INTERVAL_FLAGS`, `FLOAT_FLAGS`, OpenMP detection, `wasm32` C99 emission, hash cache) | Wired to `emit_targets`, `field_world`, `field_equation`, `field_ensemble`, `gauge_ensemble`, and `numrel/spacetime`; general solvers sit in zero-cycle `simulation/solvers/` |
| Analytical mechanics (Lagrangian, Hamiltonian, Rayleigh, constraints) | `simulation/solvers/action_world.py`, `physics/analytical/`, `simulation/language/emit.py` (252+ straight-line interval emitted worlds incl. `idealization`, `gravitation`, `exp`/`log`, rotating frames, block mass matrices) | Pure-Python nested duals handle remaining worlds; general high-DOF C99 `ActionSystem` emission pending |
| Variational fields and bodies (PIC) | `simulation/solvers/field_world.py`, `simulation/solvers/field_grid.py`, `physics/analytical/field_theory.py` | Uniform grid, periodic and fixed BCs, constant kinetic matrix; 1st-order field with bodies pending |
| Method-of-lines PDEs | `simulation/solvers/field_equation.py` (compiled C99 explicit RK4/Euler, von Neumann check, and matrix-free restarted Newton-GMRES `implicit-midpoint` and `backward-euler`) | Stiff implicit PDEs verified at 41x explicit CFL (`< 1e-12` vs exact discrete mode); Poisson pressure projection for general Navier-Stokes pending |
| Stiff ODE/DAE, level sums, and free energy | `simulation/solvers/equation_world.py`, `mathematics/odes.py` (Radau IIA, Gauss-Kronrod), `mathematics/series.py` (`A10.46`) | Scalars and discrete level sums working; automated data fitting pending |
| Euclidean and gauge lattice samplers | `simulation/solvers/field_ensemble.py` (C99), `simulation/solvers/gauge_ensemble.py` (C99: `u1`, `zN` heat-bath, `su2` Metropolis, 135x warm speedup) | Coupled site+link actions and `SU(3)` pending |
| Packageable SDK, CLI, and MCP server (Project A) | `pyproject.toml`, `simulation/api/{sdk,cli,mcp_server}.py`, `docs/guides/mcp-and-sdk.md` (zero runtime dependencies, 8 MCP tools, 2 resources, C/Python/WASM emit) | Complete and verified (`tests/test_sdk_and_mcp.py`) |
| 3+1 Numerical relativity | `simulation/numrel/` (OpenMP C99 BSSN, AMR `Forest.save`/`load`, `nr_scan`, punctures, horizons, GRHD, symbolic matter fields) | `spacetime_evolved.py` bridges vacuum punctures; wire full AMR, GRHD, and matter fields into `WorldState` |
| Quantum bound states, QED, Standard Model | Partial (`14a` hoisted Crank-Nicolson, `14b` radial Dirac, `14d`/`14e`/`18a`/`18c`/`18d`/`19` equation rows) | `UNSOLVED_TIERS`: `14b`, `14d`, `16a`, `16c`, `17a`, `17b`, `17c`, `17d`; 52 `_at_rest` calculator presets remain |

## Repository Metrics

| Measure | Value | Notes |
| --- | --- | --- |
| Tracked source graph (`tools/dep_graph.py`) | 1,124 files, 4,690 `A -> B` edges, 41 circled modules | 0 cycles in `mathematics/`, `physics/`, `simulation/solvers/`, `simulation/api/`, `simulation/numrel/`, `simulation/mixins/`; 4 isolated legacy SCCs |
| Core Python LOC (`mathematics`, `physics`, `simulation`) | 161,860 | `simulation/solvers/`: 7,385 LOC; `simulation/api/`: 1,540 LOC; `simulation/language/`: 23,409 LOC; `simulation/mixins/`: 7,554 LOC |
| Word style gate (`tools/style.py scan`) | 0 hits | Down from 898 hits; all tracked code, docstrings, comments, and docs comply with `docs/guides/project-style.md` |
| Worlds under `worlds/` | 469 non-part `.scene` + 20 pinned parts | `worlds/scene.lock` 20/20 valid |
| Epistemic and empirical registries | 500 `A`-IDs, 112 datasets, 592 presets | 279 presets built from `.scene` (`CUT_OVER` Tiers 0 to 7 plus 10 Tier 9) |
| Graduate+ monograph (`docs/book/`) | 45 HTML pages (0 math faults) + 891 KB Volume I LaTeX | Part II Chapters 12, 13, 14, 15, and 16 rewritten to graduate+ depth; `tools/build_book.py --math` reports 0 faults; `tools/book_latex.py` builds `docs/book/latex/volume1.tex` |
| Visual layer (`viz/`) | 33,460 LOC (PySide6 + popup `gpu3d` + `film`) | Frozen for maintenance pending unified WebGPU + WASM IDE frontend |
