# Project Status

Snapshot date: 2026-12-29 (full revamp complete). Governing plan: `docs/project/PLAN.md`,
`docs/project/DECISIONS.md`, and `docs/project/GOAL.md`. Pre-revamp backup branch:
`backup/pre-revamp-2026-12-28` (`adb702300`).

## Solver Capability Matrix

| Domain | General Solver Path | Current Status and Next Steps |
| --- | --- | --- |
| Unified multi-physics state | `simulation/solvers/state.py` (`WorldState`, 8 `Term` adapters including `FluidProjectionTerm`, Lie-Trotter and Strang splitting, `PES1` binary frame codec, `regime_check`) | Complete across all general solvers with 0 import cycles; `Scene` holds 28 isolated mixins in `simulation/mixins/` with 0 cycles |
| Unified C99 and WASM codegen | `simulation/solvers/codegen.py` (IEEE 754 `INTERVAL_FLAGS`, `FLOAT_FLAGS`, OpenMP detection, `wasm32` C99 emission, hash cache) | Wired across `emit_targets`, `field_world`, `field_equation`, `fluid_projection`, `quantum_c99`, `field_ensemble`, `gauge_ensemble`, and `numrel/spacetime`; all general solvers sit in zero-cycle `simulation/solvers/` |
| Analytical mechanics and interval emit | `simulation/solvers/action_world.py`, `physics/analytical/`, `simulation/language/emit.py` (C99/Python/WASM straight-line intervals with `tan`/`atan`/`atan2`/`sinh`/`cosh`/`tanh`/`exp`/`log`, rotating frames, and arbitrary $N$-DOF moving `M(q)` verified Rump interval linear solve `ilsolve`) | General $N \ge 4$ moving mass-matrix RK4 worlds emit cleanly to Python, C99, and `wasm32` |
| Variational fields and bodies (PIC) | `simulation/solvers/field_world.py`, `simulation/solvers/field_grid.py`, `physics/analytical/field_theory.py` | Uniform grid, periodic and fixed BCs, constant kinetic matrix; 1st-order field with bodies pending |
| Method-of-lines PDEs and incompressible fluids | `simulation/solvers/field_equation.py` (C99 explicit RK4/Euler + matrix-free Newton-GMRES `implicit-midpoint` and `backward-euler`), `simulation/solvers/fluid_projection.py` (`FluidProjection2D` C99 Chorin fractional-step / Jacobi-CG Poisson projection) | Stiff implicit PDEs verified at 41x CFL (`< 1e-10`); 2D Navier-Stokes verified on exact Taylor-Green decay ($O(h^2)$, `div < 1e-12`) and `Re = 100` lid-driven cavity |
| Quantum wavepackets (1D and 2D) | `simulation/solvers/quantum_c99.py` (`QuantumWave1D` C99 Thomas / Sherman-Morrison cyclic Crank-Nicolson, `QuantumWave2D` C99 symmetric ADI Crank-Nicolson) | Unitary to `< 1e-12` with outward-rounded `Quantity` norm and expectation bounds; verified on free Gaussian dispersion and harmonic coherent states |
| Stiff ODE/DAE, level sums, and free energy | `simulation/solvers/equation_world.py`, `mathematics/odes.py` (Radau IIA, Gauss-Kronrod), `mathematics/series.py` (`A10.46`) | Scalars and discrete level sums working; automated data fitting pending |
| Euclidean and lattice gauge samplers | `simulation/solvers/field_ensemble.py` (C99), `simulation/solvers/gauge_ensemble.py` (C99 `u1`, `zN` heat-bath, `su2`, `su3` Cabibbo-Marinari with Gram-Schmidt re-unitarization, and `GaugeHiggsEnsemble`) | Verified against exact 2D Bessel plaquettes, `SU(3)` strong-coupling expansion (`beta/18 + beta^2/216`), weak-coupling ordering, and gauge-Higgs crossover |
| 3+1 Numerical relativity | `simulation/numrel/` (OpenMP C99 BSSN, AMR `Forest`, punctures, horizons, GRHD `hydro.c`, symbolic matter fields), bridged via `simulation/solvers/spacetime_evolved.py` (`Evolved`, `EvolvedAMR`, `EvolvedMatter`) | Verified across vacuum punctures, 2-level moving-mesh AMR, relativistic scalar wave pulse, and ideal-gas GRHD rest-mass conservation |
| Packageable SDK, CLI, MCP server, and web workbench | `pyproject.toml`, `simulation/api/{sdk,cli,mcp_server,server}.py`, `web/workbench/index.html`, `docs/guides/mcp-and-sdk.md` (zero runtime dependencies, 8 MCP tools, single-threaded `world serve` HTTP + `PES1` binary streamer) | Complete and verified (`tests/test_sdk_and_mcp.py`) |
| Quantum bound states, QED, Standard Model | Partial (`14a` C99 Crank-Nicolson, `14b` radial Dirac, `14d`/`14e`/`18a`/`18c`/`18d`/`19` equation rows) | Remaining `UNSOLVED_TIERS`: `14b`, `14d`, `16a`, `16c`, `17a`, `17b`, `17c`, `17d` |

## Repository Metrics

| Measure | Value | Notes |
| --- | ---: | --- |
| Tracked source graph (`tools/dep_graph.py`) | 1,159 files, 4,887 `A -> B` edges, 54 circled modules | Only 2 isolated legacy SCCs (`simulation/presets/`, `viz/film/`); 0 cycles across `mathematics/` (6 subpackages), `physics/`, `simulation/` (12 subpackages incl. `solvers/`, `api/`, `language/` 5 stage subpackages, `numrel/`, `observables/`, `mechanics/`, `spacetime/`, `epistemic/`, `mixins/`), `figures/`, and `tools/` (8 subpackages) |
| Word style gate (`tools/style.py scan`) | 0 hits | Down from 898 hits; all tracked code, docstrings, comments, tests, and guides comply with `docs/guides/project-style.md` |
| Worlds under `worlds/` | 469 non-part `.scene` + 20 pinned parts | `worlds/scene.lock` 20/20 valid |
| Epistemic and empirical registries | 500 `A`-IDs, 112 datasets, 592 presets | 279 presets built from `.scene` (`CUT_OVER` Tiers 0 to 7 plus 10 Tier 9) |
| Graduate+ monograph (`docs/book/`) | 45 HTML pages (0 math faults) + 957 KB Volume I LaTeX (0 TeX faults) | Chapters 9, 10, 11, 12, 13, 14, 15, 16, and Interlude D elevated to graduate+ monograph depth; `tools/build_book.py --math` and `tools/book_latex.py --verify-tex --check` report 0 faults |
| Visual layer (`viz/` + `web/workbench/`) | 33,460 LOC PySide6 (maintenance) + browser `PES1` workbench (`world serve`) | Zero-dependency offline browser workbench decodes `PES1` streams directly via JavaScript `DataView` |
