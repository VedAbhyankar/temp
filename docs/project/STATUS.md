# Project Status

Snapshot date: 2026-12-28. Governing plan: `docs/project/PLAN.md` and `docs/project/GOAL.md`.

## Solver Capability Matrix

| Domain | General Solver Path | Current Limits and Open Gaps |
| --- | --- | --- |
| Unified multi-physics state | `simulation/world_state.py` (`WorldState`, `Term` adapters including `EnsembleTerm` and `SpacetimeTerm`, Lie-Trotter/Strang splitting, `regime_check`) | Complete across all general solvers; `Scene` still holds 27 legacy mixins pending gradual dismantling |
| Unified C99 codegen | `simulation/codegen.py` (strict IEEE 754 interval flags, float and OpenMP builds, hash cache) | Wired to `emit_targets`, `field_world`, `field_equation`, `field_ensemble`, `gauge_ensemble`, and `numrel/spacetime`; general solvers severed from `simulation/language/` via `simulation/action_ir.py` |
| Analytical mechanics (Lagrangian, Hamiltonian, Rayleigh, constraints) | `simulation/action_world.py`, `physics/analytical/`, `simulation/language/emit.py` (246/458 worlds straight-line interval emitted incl. `idealization` and `gravitation`) | Pure-Python nested duals for non-emitted worlds; turning frames and general `M(q)` (>3 coords) C emit pending |
| Variational fields and bodies (PIC) | `simulation/field_world.py`, `physics/analytical/field_theory.py` | Uniform grid, periodic/fixed BCs, constant kinetic matrix, no 1st-order field with bodies yet |
| Method-of-lines PDEs | `simulation/field_equation.py` (compiled C RK4/Euler, von Neumann check) | Explicit steppers only; implicit/IMEX and Poisson projection needed for general Navier-Stokes |
| Stiff ODE/DAE and free-energy minimization | `simulation/equation_world.py`, `mathematics/odes.py` (Radau IIA, Gauss-Kronrod) | Scalars composable via `WorldState`; discrete level sums and data fitting open |
| Euclidean and gauge lattice samplers | `simulation/field_ensemble.py` (C99), `simulation/gauge_ensemble.py` (C99: U(1), Z_N heat-bath, SU(2), 135x warm speedup) | Coupled site+link actions and SU(3) open |
| Packageable SDK, CLI, and MCP server (Project A) | `pyproject.toml`, `simulation/sdk.py`, `simulation/cli.py`, `simulation/mcp_server.py` (zero runtime dependencies, 8 MCP tools + 2 resources) | Core Project A surface complete and tested (`tests/test_sdk_and_mcp.py`) |
| 3+1 Numerical relativity | `simulation/numrel/` (OpenMP BSSN, AMR, punctures, horizons, GRHD, symbolic matter fields) | `spacetime_evolved.py` exposes vacuum punctures only; wire full AMR/GRHD/matter fields into `WorldState` |
| Quantum bound states, QED, Standard Model | Partial (`14a` Crank-Nicolson, `14b` radial Dirac, `14d/14e/18a/18c/18d/19` equation rows) | `UNSOLVED_TIERS`: `14b`, `14d`, `16a`, `16c`, `17a`, `17b`, `17c`, `17d`; 52 `_at_rest` calculator presets remain |

## Repository Metrics

| Measure | Value | Notes |
| --- | --- | --- |
| Core Python LOC (`mathematics`, `physics`, `simulation` excl. language) | ~134,000 | `Scene` god-object accounts for 13,504 LOC across 27 mixins |
| Scene language compiler LOC (`simulation/language/`) | ~23,200 | 18 general rows (`tier10.toml`) beside 154 legacy construct rows |
| Presets in `simulation.presets.ALL` | 592 | 279 built from `.scene` (`CUT_OVER` Tiers 0 to 7 + 10 Tier 9); 313 still Python-built |
| Worlds under `worlds/` | 458 non-part `.scene` + 20 pinned parts | 458/458 check with 0 errors (`worlds/scene.lock` 20/20 valid) |
| Book (`docs/book/src/`) | 14 of 66 chapters + 3 of 10 interludes rewritten | Ch 12 upgraded to graduate+ monograph exemplar; Ch 13 and 14 ready on rescued branch `book/part2-b`; legacy Ch 17 to 31 awaiting rewrite |
| Visual layer (`viz/`) | 33,812 LOC (PySide6 + popup `gpu3d` + `film`) | Frozen for maintenance pending unified GPU + IDE frontend |

## Rescued Branches Ready for Integration

Active Dec 28 work preserved on git branches (verify and merge in Phase 2):

- `book/part2-b` (Chapters 13 and 14) and `book/part2-c` (Interlude C and Part II polish)
- `book/figures-review` (Prologues and Chapter 3 figure fixes)
- `language/rows-4` (`mathematics/series.py`, `BOSE_TRAP_FINITE_SIZE`, field/equation updates)
- `phase/gallery-2` (nominal phase diagrams and gallery tool)
- `solver/numrel-2` (`simulation/numrel/{boxes.py, diagnostics.c, spacetime.py}`)
- `origin/main` is 2 commits ahead of local `main` (`81bfbf521`)
