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


## Handover, 2026-12-25 16:08 UTC (the cloud session stops here)

Owner's order for the rest (item: "everything needs to be done"): live charges, point bodies, mesh refinement, 3D
orbiting holes, the cleaner merger, fluids, the default path (the language's field rows to this solver: touches
existing files, last).

Done and pushed, with results (details in docs/notes/tier_notes/tier15d_numerical_relativity.md):
- Gravity (BSSN, moving punctures), starting data, horizons, waves, cartoon axisymmetry; scalar collapse to a black
  hole (0.592 to 0.462); head-on merger (energy 4e-4 of the mass in l = 2; ringdown not clean at spacing 1/16).
- The Lagrangian route (`action.FieldTheory`, default): velocities solved on the grid, Euler-Lagrange right side,
  sources by the Legendre property; no symbolic inverse, so scalar electrodynamics derives in 0.6 s.
- Live charges: `theories.electromagnetism(external, gauge="temporal"|"lorenz")`, `scalar_electrodynamics(q, m)`;
  `Spacetime(gravity=False)` (flat fixed background); `solve_gauss` (temporal gauge) and `solve_static` (Lorenz
  gauge's A_t); `matter_rest`. Two charged scalar blobs attract with acceleration 0.00154 to 0.00174 against
  Coulomb's 0.00173 (spreading blobs; to t = 6). Gauss's law starts at 1.6e-3 (from 0.31) and stays there.
- Four ghost points (`spacetime.NG = 4`) and D1 D1 for the fields' second derivatives (discrete div curl = 0).
- Point bodies (`particles.c`, `Spacetime.add_body`): Lorentz force in 3+1 from the bodies' action, kinetic
  momentum in the state, current and dust stress-energy deposited by a kernel of radius R.
- Mesh refinement, fixed boxes (`refine.Hierarchy`): Berger-Oliger with parent ghosts interpolated in space and time
  at each RK stage (`nr_set_parent_boundary`), restriction by `nr_scatter`. A six-level axisymmetric head-on
  (spacing 1 down to 1/32, `/tmp`-style script in this note's run below) ran stable to t = 10.

In progress, where it stopped:
- Point charges, Lorenz gauge, axisymmetric (two bodies q = +-3, m = 1, d = 8): the field at the body is right
  (E_z = -0.00396 against Coulomb's -0.00373 from the partner, the spurious E_y fixed by a centred five-point
  derivative at grid points in `interp_ag`), but the momentum lags Coulomb's (t = 1: -0.0049 against -0.0112) and
  later turns back (t = 4 to 6 positive). Suspects: the kernel's self-field near the axis in cartoon (try the same
  test in 3D with planes "xy"), the static solve's residual 0.14 near the kernel, and continuity between the deposited
  charge and current. Test script shape: two `add_body` on z, `electromagnetism(external=True, gauge="lorenz")`,
  `solve_static(th, "A_t")`, watch `body_state(0)`.
- The cleaner merger: the six-level head-on (widths 128, 48, 24, 12, 6, 3.5; h0 = 1; planes "z", axisymmetric) is
  the run to finish to t = 100, then fit the ringdown against 0.3737 - 0.0890i. A first attempt crashed at t of
  about 9.5 while the source files were being edited under it; a clean rerun reached t = 10 with no fault, not
  further.
- Moving boxes (`boxes.Forest`): written (boxes follow holes, merge when near, Bowen-York u from one stretched-grid
  solve interpolated to every box), not yet run past building: the first test stopped at a containment margin, now
  `NG * h_parent`; the rerun stopped at the next level (level 2 box half-height 3.5 against level 1 half-height 7,
  margin of the half axis to check in `Forest._inside`). Next: the test with two holes at x = +-3, P = 0.13 tangential, planes "z", levels h = 2, 1, 0.5
  and two following boxes of h = 0.25; then finer levels for an inspiral (equal masses; GW150914 scaled).

Known problems and costs:
- No resolution study yet for any run; every figure is a labelled estimate.
- The matter kernels for Maxwell compile slowly (about 190 s at -O3: one long expression per output).
- The 3D inspiral needs two moving boxes per fine level; a single box over both holes at h = 1/16 is about 1.5 million
  points and many hours here.
- `tests/test_architecture.py` passes for the new modules; no other test was added (the owner asked for few).

## Handover, 2026-12-26 21:05 UTC (cloud session on branch `cloud/solver-continue-k7q2`, off `main` at 1fb02aa4)

The usage limit stopped this session at 18:00 UTC; everything below is committed and pushed on that branch. Nothing
was pushed to `main`. The files touched: `simulation/numrel/{punctures.c,bssn_core.c,spacetime.py}` (shared with the
Mac lane's work on `main`), and new `worlds/numrel/orbit.py`, `tools/numrel_orbit.py`, `films/numrel/orbit/`.

Works:
- Charged black holes: `Spacetime.add_black_hole(..., charge=Q)` (Reissner-Nordstrom Q, geometric units). The hole
  brings Maxwell's field (the world's own Maxwell theory, or a temporal-gauge one added); `nr_charged_field` writes
  E^i = psi^-6 Et^i, and the Hamiltonian constraint is solved with the field's energy each Newton pass. Single hole
  m = 1, Q = 0.6 (cartoon, spacing 1/16): psi within 4e-4 of exact, M_irr 1.0839 against 1.0831, Gauss flux 0.6000.
- Field excision: `Spacetime(excise=alpha_cut)`, default 0.1 with a charged hole (fields' rates zero where the lapse
  has collapsed). Without it the charged hole went unstable at t = 3 (temporal gauge) or 0.5 (Lorenz). With it the
  temporal gauge ran to t = 15 (M_irr 1.0820, flux 0.5967 at r = 4, 0.5998 at r = 10); the Lorenz gauge to t = 6.1.
- A fluid's slice solved: a fluid with gravity on and no `metric=` now goes through the coupled constraint solve.
  TOV star from its fluid alone (octant, h = 0.5): psi within 1.4e-4 of TOV, mass 1.402 against 1.400.
- Moving boxes (`boxes.Forest`) run: two holes on an orbit in 3D (`worlds/numrel/orbit.py`), boxes follow and merge;
  ran to t = 13 (separation 6.000 to 5.830), 14 s wall per unit t on 4 threads. Partial record in films/numrel/orbit.

Doesn't work yet / not done:
- The orbit run to merger: restart with `OMP_NUM_THREADS=4 python3 tools/numrel_orbit.py worlds/numrel/orbit.py
  films/numrel/orbit` (about an hour to t = 260; nothing tested past t = 13, notably the level-5 boxes' merge).
- The Gauss violation from the excision boundary is not damped (flux at r = 4 drifts 0.6 % by t = 15); a
  constraint-damped Maxwell system, or a higher excision lapse, is the next try. Lorenz gauge with charged holes fails.
- Charges in the Forest (`Forest.add_black_hole` takes no charge; a box with fields would re-solve its own slice).
- No charged-hole collision world yet (axisymmetric head-on with Q = +-0.3 is the natural first one).
- Fluid evolution runs (TOV in 3D) not run; the cleaner merger's ringdown fit, and the solver as the default path
  (the language's field rows to this solver), not started.

Where it stopped exactly: after the fluid slice solve and the orbit's first 13 M; the next item in the owner's order
is finishing the orbit to merger, then the merger's ringdown fit, the fluid runs, and the default path.
