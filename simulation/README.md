# simulation

General numerical solvers, the `.scene` language compiler, multi-physics world state composition, empirical
comparison, and public API/CLI/MCP interfaces. Imports Python's standard library, `mathematics/`, `physics/`, and
`simulation/` alone, with single-threaded enforcement (`A0.49`).

Graphical architecture explainer: [docs/site/simulation.html](../docs/site/simulation.html).
Language reference: [docs/site/language.html](../docs/site/language.html).

## Core shell and subpackages

- Core shell: `scene.py`, `scene_records.py`, `scene_types.py`, `world.py`, `run_cache.py`, `state_cache.py`.
- `solvers/`: unified `WorldState` and Lie-Trotter/Strang `WorldRunner` (`state.py`), general `ActionSystem`
  (`action_world.py`), 2D Chorin Navier-Stokes C99 (`fluid_projection.py`), 1D/2D unitary Crank-Nicolson/ADI quantum
  C99 (`quantum_c99.py`), explicit/Newton-GMRES stiff PDEs (`field_equation.py`), C99 `Z2`/`U(1)`/`SU(2)`/`SU(3)`
  lattice gauge Monte Carlo (`gauge_ensemble.py`), and 3+1 BSSN AMR/GRHD spacetime bridge (`spacetime_evolved.py`).
- `language/`: 8-stage `.scene` compiler (`frontend/`, `checker/`, `lowering/`, `codegen/` emitting C99/Python/WASM,
  `analysis/`, `tables/`, `pipeline.py`).
- `api/`: public SDK (`sdk.py`), CLI (`cli.py`), stdio MCP server (`mcp_server.py`), HTTP/PES1 workbench server
  (`server.py`), parameter sweeps (`sweep.py`), CSV/NumPy `.npy`/VTK exporters (`exporters.py`), and RLVR candidate
  verifier (`verifier.py`).
- `numrel/`: 3+1 BSSN, Berger-Oliger AMR, moving-puncture binary black hole, and Valencia GRHD C99 kernels.
- `observables/`: trajectory, energy, mechanics, quantum, fluid, and film readings.
- `mechanics/`: Lagrangian/Hamiltonian runtime records (`lagrangian_systems.py`), constraints, and rigid bodies.
- `spacetime/`: geodesics, post-Newtonian orbits, lensing, and ephemeris checks.
- `epistemic/`: empirical comparison (`data.py`, quadrature model error, 3σ agrees / 5σ disagrees) and provenance.
- `mixins/`: modular capabilities extracted from `scene.py` (`constraints`, `charges_and_springs`, `lagrangian`,
  `relativity`).
- `presets/`: 279 cut-over pedagogical presets compiled from `worlds/tier0` to `worlds/tier7` and 592 explainers.
- `datasets/`: 112 cited primary-source experimental datasets with standard uncertainties.
- `tier_assumptions/`: per-tier runtime assumption enforcement modules.

Reading order: `solvers/state.py`, `api/sdk.py`, `language/pipeline.py`, `epistemic/data.py`, and `scene.py`.
