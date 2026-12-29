# Project Status

Snapshot date: 2026-12-29 (100% pure-Python baseline, acoustics/audio, mid-run assumptions, new solvers & datasets, and M4-M5 portal). Governing plan: `docs/project/PLAN.md`, `docs/project/DECISIONS.md`, and `docs/project/GOAL.md`. Pre-revamp backup branch: `backup/pre-revamp-2026-12-28` (`adb702300`).

## Solver Capability Matrix

| Domain | General Solver Path | Current Status and Next Steps |
| --- | --- | --- |
| Unified pure-Python stdlib base | Zero third-party numeric packages (`numpy`/`scipy`) and zero `.c`/`.h`/`ctypes` extensions across `mathematics/`, `physics/`, `simulation/`, and `physics_engine/` (enforced by AST gate in `tests/test_architecture.py`) | Complete across every solver, emitter, and numerical relativity kernel; ready for holistic pure-Python optimization pass (M3) |
| Unified multi-physics state | `simulation/solvers/state.py` (`WorldState`, `Term` adapters including `FluidProjectionTerm` and `AcousticTerm`, Lie-Trotter and Strang splitting, `PES1` binary frame codec, `regime_check`) | Complete across all general solvers with 0 import cycles |
| Analytical mechanics and interval emit | `simulation/solvers/action_world.py`, `physics/analytical/` (`yoshida4`, `rk45`, `stormer_verlet`, `implicit_midpoint`, `rk4`), `simulation/language/codegen/emit_targets.py` (`emitted-py` outward-rounded `math.nextafter` intervals + Rump `ilsolve`) | General $N \ge 4$ moving mass-matrix worlds plus `.scene` `integrator yoshida4` and `integrator rk45` verified in pure Python |
| Acoustics, fluids, and audio | `physics/continuum/acoustics.py`, `simulation/solvers/acoustics.py` (`AcousticWave1D`/`2D`), `simulation/solvers/fluid_projection.py` (`FluidProjection2D` Chorin + PCG Poisson), `simulation/observables/audio.py` (pure-stdlib PCM `.wav` + `ffmpeg` AAC soundtrack muxing) | Verified on standing pipe modes, moving supersonic source, Taylor-Green ($O(h^2)$, `div < 1e-15`), `Re = 100` cavity, and `film.mp4` audio muxing |
| Quantum, Dirac, eigensolver, and QFT RG | `simulation/solvers/quantum.py` (1D/2D Crank-Nicolson/ADI), `simulation/solvers/dirac.py` (1+1D split-step Dirac & Pauli spin), `simulation/solvers/eigen_solver.py` (Sturm-Liouville & Helium Hartree-Fock SCF), `simulation/solvers/qft_rg.py` (2-loop QED/QCD RG & Casimir Abel sum) | Verified on harmonic oscillator, Hydrogen radial states, Helium HF (`-2.856 Ha`), Dirac Klein tunneling, Pauli Larmor, QCD asymptotic freedom, and Casimir |
| Method-of-lines PDEs and ODE/DAE | `simulation/solvers/field_equation.py` (explicit RK4/Euler + matrix-free Newton-GMRES `implicit-midpoint` and `backward-euler`), `simulation/solvers/equation_world.py`, `simulation/api/fitting.py` (`fit_scene`) | Stiff implicit PDEs verified at 41x CFL (`< 1e-10`); pure-Python `fit_scene` recovers parameters and analytical Fisher uncertainties |
| Euclidean and lattice gauge samplers | `simulation/solvers/field_ensemble.py`, `simulation/solvers/gauge_ensemble.py` (`u1`, `zN` heat-bath, `su2`, `su3` Cabibbo-Marinari + Gram-Schmidt, `GaugeHiggsEnsemble`) | Verified against exact 2D Bessel plaquettes, `SU(3)` strong-coupling expansion, weak-coupling ordering, and gauge-Higgs crossover |
| 3+1 Numerical relativity | `simulation/numrel/` (`bssn_core.py`, `punctures.py`, `diagnostics.py`, `hydro.py`, `particles.py`, `boxes.py`, `refine.py`, `spacetime.py`), bridged via `simulation/solvers/spacetime_evolved.py` | 100% pure Python across vacuum BSSN, moving-mesh AMR, puncture binaries, GRHD, and charged bodies |
| Assumptions, lifting, and mid-run bending | `simulation/epistemic/ledger.py` (`AssumptionLedger`), `simulation/epistemic/late_bends.py`, `simulation/api/assumptions_explorer.py` (`assumption_space_graph`, `compare_universes`) | 500/500 engine assumptions cited in code; 663 total assumptions, 42 registered bends, 41 mid-run bendable, 8 continuous at-any-moment, 202 dependency edges |
| Packageable facade, CLI, MCP, Workbench & Docs Portal | `pyproject.toml`, `physics_engine/__init__.py`, `simulation/api/{sdk,cli,mcp_server,server,sweep,fitting,assumptions_explorer,exporters,verifier}.py`, `web/workbench/index.html`, `docs/site/*.html` (8 pages), `.github/workflows/ci.yml` | 13 MCP tools, browser workbench with Phase Space + 2D field heatmaps + Assumption-Space Explorer, and 8-page graphical portal (`--check` verified) |

## Repository Metrics

| Measure | Value | Notes |
| --- | ---: | --- |
| Tracked source graph (`tools/dep_graph.py`) | 1,184 files, 5,047 `A -> B` edges, 57 circled modules, 0 SCCs | 100% strictly acyclic directed graph across all 6 packages |
| Word style gate (`tools/style.py scan`) | 0 hits | All tracked code, docstrings, comments, tests, and guides comply with `docs/guides/project-style.md` |
| Worlds under `worlds/` | 484+ `.scene` worlds + 20 pinned parts | Includes 14 new equation/field worlds spanning Tiers 14b–17d and new primary-source datasets |
| Epistemic and empirical registries | 663 `A`-IDs, 42 bends, 122 datasets, 592 presets | Includes EHT M87*/Sgr A*, Muon g-2 2023, GW170817, Higgs LHC, Quantum Hall, He-4 lambda, Rb-87 BEC, Stern-Gerlach, FLAG QCD 2024, and Bezginov 2019 Lamb shift |
| Graduate+ monograph (`docs/book/`) | Volume I complete (45 HTML pages, 0 math faults, `volume1.tex` 0 TeX faults) | Volume II chronological completion and dual-check book preset gate queued in M7 |
