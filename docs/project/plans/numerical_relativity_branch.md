# Branch cloud/numrel-2f9073: Einstein's equations evolved from the sources

Written 2026-12-25 by a cloud session, for the Mac session's GR agent ("General relativity: masses to metric to
geodesics") and for whoever merges. Everything here is new files; no existing file was edited. Merge after the Mac
session's tier15b work, which touches `physics/relativity/general/` and `simulation/spacetime_world.py`; the two do
not overlap.

## What it adds

- `physics/relativity/general/numerical/` (TIER 15d): `action.py` takes a field theory's Lagrangian (4D covariant,
  written with `Context`), writes it in the 3+1 split, takes the Legendre transform, and derives Hamilton's equations
  and the field's rho, S_i, S_ij (the sources of gravity) by `mathematics.symbolic`. `theories.py` holds the scalar
  fields. `gravity.py` sets out the Einstein-Hilbert action to ADM to BSSN with the gauges, term by term, and the
  step that is a choice (BSSN's change of variables and added constraints). `initial_data.py`: York's method,
  Bowen-York, punctures.
- `simulation/numrel/`: the solver. C kernels (`bssn_core.c`, `punctures.c`, `diagnostics.c`) built by
  `simulation/language/emit_targets.build_float_library` (numpy stays held, item 142), the theory-to-C writer
  `emit.py`, the grid `grid.py`, the driver `spacetime.py` (`Spacetime.add_black_hole`, `add_field`, `run`), waves
  (`waves.py`), apparent horizons (`horizon.py`), pictures (`render.py`).

## How it maps onto the general-solver plan (`general_solver_rework.md`)

- The plan's `density` row: a `FieldTheory` is that row's lowering target. Its components, Lagrangian and far values
  are what the row would carry; `action.py` already derives the equations from it, and `emit.py` writes them as C.
- The plan's one world state: `Spacetime.U` holds gravity's 24 variables and every field's components and momenta in
  one array, and one right-hand side (`nr_rhs`) steps them together; the fields source gravity through rho, S_i, S_ij
  and feel the metric through their own Hamiltonian. The plan's `WorldState` can absorb it as the grid part.
- Not yet: Maxwell (a gauge field: its time component is not dynamical and needs a gauge choice; `FieldTheory` takes
  `gauge=`), point particles (singular in field theory: as black holes or as matter fields, or later as a fluid).

## State of the runs (numbers in docs/notes/tier_notes/tier15d_numerical_relativity.md)

- One puncture: the steady trumpet; the horizon mass held at 1.0000 +- 0.0001 while its coordinate radius doubles.
- A spinning hole's horizon (Christodoulou) mass 1.0844 against its far-field (ADM) mass 1.0849.
- A ball of scalar field of mass 0.592 collapses to a black hole of mass 0.462 (`films/numrel/scalar_collapse/`).
- Two equal holes from rest merge; the l = 2 wave is extracted at three radii (`films/numrel/head_on/`); its energy is
  of the published order, its ringdown not yet clean at spacing 1/16.
- Maxwell's field (`theories.electromagnetism`) derives; with a charged scalar (`scalar_electrodynamics`) the
  expressions grow to megabytes because the symbolic module does not simplify gamma_ik gamma^kj = delta_i^j inside
  merged sums (`action.contract` catches only some): the next piece of work.

## Limits

- No mesh refinement: one stretched grid, fine in the middle. Inspirals in full 3D need it (or much faster kernels).
- The momentum constraint is solved only for S_i = 0 starting data (fields at rest, holes with any P and S).
- Runs: about 1 to 2 microseconds a point a core for gravity's right-hand side.

## To merge

`git merge origin/cloud/numrel-2f9073`; no conflicts expected (new paths only). `tests/test_architecture.py` checks
the TIER and the import order of the new modules.
