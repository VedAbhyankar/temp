# Plan: the engine reworked into a general physics solver

Written 2026-12-25 from `main` at ff15e69, for the owner and for every session that carries the work. The goal and
its principles are in `docs/project/GOAL.md`; read that first. This plan says how the engine as it stands maps onto
that goal: what is already general and stays as the core, what gets generalised, what becomes an example, and in
what order. It deletes no code and no test. Each step below is its own commit series, merged as it passes review.

## 1. Where the engine stands, read from the code

### 1.1 The parts that are already general

- The compiler's front end. `simulation/language/` (about 22,000 lines): lexer, parser, one-walk checker of types,
  units, dimensions, tiers and assumptions, the lowering to a form, the run and the answers. Dimensional checking at
  the line of the fault is a real asset of a general solver, and it stays.
- Mechanics from an action, for any finite system. The action rows of Tier 10 (`coordinate`, `particle` with
  `place_by`, `anchor`, `potential`, `lagrangian`, `hamiltonian`, `constraint`, `dissipation`, `subsystem`;
  `simulation/language/tables/constructs/tier10.toml`) let a program state any Lagrangian or Hamiltonian of any number
  of particles and generalized coordinates. `physics/analytical/lagrangian.py` derives the Euler-Lagrange equations
  by nested dual numbers (automatic differentiation, exact within ranges); `physics/analytical/hamiltonian.py`,
  `integrators.py` (RK4, Stormer-Verlet, implicit midpoint) and `simulation/action_world.py` step them;
  `simulation/subsystems.py` books Rayleigh dissipation into lumped subsystems with the second law checked. The
  programs in `worlds/action/` (`INVERSE_CUBE.scene`, `DRIVEN_PENDULUM.scene`, `NEGATIVE_MASS.scene`) are written
  this way and contain no named case. This is the seed of the general solver.
- Symbolic calculus and compiled code. `mathematics/symbolic.py` differentiates exact expression trees by rule;
  `simulation/language/emit.py` (`hamilton_program`) and `emit_targets.py` turn derived equations into C with
  outward-rounded constants. `simulation/spacetime_world.py` uses them to derive Hamilton's equations of
  H = 1/2 g^mu_nu p_mu p_nu for any metric expression and step geodesics by Dormand-Prince 5(4).
- The granular layer's hand-off between rungs. `theory adaptive` with a `precision` (tier10.toml,
  `simulation/handover.py`, `physics/theories/grid.py`) starts each particle in the cheapest theory whose domain
  holds its start and, after every step, reads the margin against the tree's leading corrections; it hands the
  particle up (Newtonian to special relativity, or to post-Newtonian gravity) or back down, carrying q and p across
  and logging each handover. The metric picks its rung by the sources' |Phi|/c^2 (`weak_field.infer`: exact
  one-source solution, weak field, second-order weak field, refused past 0.1 with E807). After a run, `regime.infer`
  (`simulation/language/regime.py`, `world.py theory`) names the cheapest node of the tree whose corrections fit the
  run's precision and warns where the program named a cheaper one. The handover covers particles in the action rows
  only and climbs only to post-Newtonian gravity and special relativity; the rest of the tree is read and reported.
  It stays as part of the opt-in granular layer.
- The numerics and their rigour. Interval quantities with dimensions (`mathematics/quantity.py`), vectors of any
  dimension, the sensitivity and shadow-step error estimates of `simulation/world.py`, the run cache by code hash
  (`simulation/run_cache.py`), the FFT, Crank-Nicolson, the Yee scheme (`physics/electromagnetism/fields_that_move/
  yee.py`), lattice leapfrog and Metropolis/Wolff samplers (`physics/fields/lattice/`, `physics/fields/monte_carlo/`).
  These are the right building blocks; today each is wired to one kind of world.

### 1.2 The parts that are a fixed menu

- The language's semantics. Outside the action rows, the 170 construct rows in 23 tables
  (`simulation/language/tables/constructs/tier*.toml`) each name one fixed word that lowers to fixed Scene methods:
  `add_gas`, `add_spin_lattice`, `add_universe`, `add_source`, `add_heat_engine` and so on. A program can only build
  a world some Scene method already knows. This is not literally an if/else chain, but its reach is the same: the
  language can say what the menu holds and nothing else.
- Named systems even inside the general path. `system <name> <kind>` (tier10.toml) picks one of 12 kinds from
  `physics/analytical/catalog.py`: pendulum, double pendulum, bead on a hoop, sun and Jupiter, and the rest.
- The Scene. `simulation/scene.py` (5,847 lines, 92 `add_`/`set_` methods) steps each kind of subsystem by its
  own stepper in `_step_once`: the World for masses under gravitation, the springs, Boris for charges, the Yee grids,
  the Lagrangian systems, each body's own particle. Couplings between kinds are wired pair by pair. There is no one
  world state with one right-hand side.
- One-way couplings. Charges move on given paths and source the grid (`simulation/fields_that_move.py`,
  `add_charge(name, charge, path)`); test charges feel the field and source nothing. Sources of gravity sit still
  (A15b.6). The metric is chosen from a tree of known solutions (exact Kerr-Newman for one source, the weak field for
  several) and refused beyond |Phi|/c^2 = 0.1 (E807); Einstein's equations are solved only for spherical dust
  (`physics/relativity/general/collapse.py`).
- Calculator worlds. Tiers 14b, 14d, 14e, 16a to 19 hold "one body at rest that marks the particle", and their
  figures are closed forms (decisions A11.23 and A12.4, `plans/action_language.md`). The principles report imports
  preset modules for its numbers (`simulation/language/principles_late.py` imports `simulation.presets.tier17b`,
  `tier16a`, `tier16b_fine_structure`, `tier16c_thomas`). The action of each of these tiers is a string in a dict.
- Named flows and potentials. `physics/continuum/` holds `cavity.py`, `channel.py`, `cylinder.py`, `blast.py`;
  the wave function takes "a named potential" (`simulation/wave_function.py`). Each is a case. None is a solver that takes any domain and any
  potential.
- Presets as the measure. 113 preset modules and 372 `.scene` programs, many written to reproduce one historical
  figure. The rule of each tier, "starts with a failing test that encodes the trigger scenario, then the minimum code
  to pass it" (CLAUDE.md rule 4), steered the work toward the narrowest code that makes one scenario agree.

### 1.3 The withdrawn rule

The plans and the code carry this rule, now withdrawn by the owner ("if physics defines it and is known then you
implement it"):

- `plans/action_language.md`, A11.23: "The report has a section 'The world's own theory' that states the action of
  each tier, or the reason for no action".
- `plans/action_language.md`, A12.4: "'The world's own theory' states the tier's action, or the reason for no
  action."
- `simulation/language/principles_late.py`, line 19: `ACTIONS = {  # decisions A12.4 on: the action of each tier, or
  the reason for none`; and `simulation/language/principles.py`, `CALCULATOR_TIERS` ("decision A11.23: the body is
  a marker at rest; the figures are closed forms of the evidence").

The report section may stay as documentation, but a stated action is now a work item until the engine evolves it.

## 2. The tiers whose action is only stated, or missing with a reason

Each line is work to implement in the general path (section 4). It is no longer a fact to report.

| Tier | Stated today | What the engine must implement |
|---|---|---|
| 11c | Maxwell's equations on Yee grids; charges on given paths, test charges | Maxwell coupled to charges both ways: current deposited from the moving charges, the Lorentz force from the grid on the same charges (particle in cell), and the Lienard-Wiechert route as its check |
| 11d | diffusion "no L", flows by name (cavity, channel, cylinder, blast) | the Navier-Stokes and advection-diffusion equations on any domain and boundary, with bodies in the flow pushed by it and pushing back |
| 12 | Markov rules "no L" (urns, spins, solids, engines) | a general sampler of any stated energy or master equation; molecular dynamics of any pair potential as the deterministic route to the same ensembles |
| 14a | Schrodinger on a grid with a named potential | Schrodinger for any potential, any number of dimensions, from its action density, with the potential possibly set by other parts of the world |
| 14b | "the electron's Schrodinger action in V = -k e^2 / r"; levels as closed forms, marker body | the eigenproblem and the evolution of that action solved numerically for any central or non-central potential; many electrons by a stated approximation (Hartree-Fock first) with its model error |
| 14c | Born draws, "a draw has no L" | spin evolution by the Schrodinger or Pauli equation in any field, measurement as a stated, separate rule |
| 14d | "none in t: least free energy F = E - T S"; closed forms | a free-energy minimizer and the grand-canonical ensembles computed for any spectrum (Bose, Fermi), the black body and the textbook cases among them |
| 14e | "none: a decay is a rate law"; the semi-empirical mass formula | the rate equations (Bateman) for any chain from a nuclide dataset; binding from a stated nuclear model with its model error |
| 15a to 15d | Einstein-Hilbert stated; geodesics in a chosen known metric; sources fixed | Einstein's equations evolved (3+1, the branch `cloud/numrel-*` begins this) with matter as source, and bodies that move the geometry |
| 16a | Dirac and Klein-Gordon densities; trembling and Klein step as closed forms, marker body | both densities discretized and evolved in 1, 2, 3 dimensions for any potential and start, by a variational scheme |
| 16b | an atom at rest, its levels the evidence | Dirac's equation in the atom's potential solved numerically; the fine structure from the solution |
| 16c | spin-orbit term stated; Wigner rotation "none" | the Pauli limit evolved in any field; the Lorentz group composition as a general function used by the dynamics |
| 17a | the free scalar's lattice and zero-point sum | the field theory of a scalar with any boundary and potential, evolved and, for the vacuum energy, summed numerically |
| 17b | the QED density; "calculators", series in alpha / pi, Klein-Nishina; "no run in t" | QED solved where it is solvable here: classical Maxwell-Dirac evolution, lattice QED, perturbative amplitudes computed from the density by a general diagram generator, which replaces the typed series |
| 17c | Wilson, phi^4 and Ising actions sampled on 2D lattices | the Euclidean sampler for any stated lattice action, gauge group and dimension |
| 17d | the Standard Model density; tree-level relations and the running of alpha_s as calculators | amplitudes and widths computed from the density; the renormalization-group flow integrated from the beta functions derived from the field content |
| 18a | minisuperspace action stated; scale factor stepped | kept, and joined to 15's solver: the background as a case of Einstein's equations with homogeneous matter |
| 18c | Saha "none in t"; Peebles "a rate law, no L" | the Saha minimizer and the recombination rate equations solved for any composition and history |
| 18d | the growth equation stated | N-body and fluid evolution of matter in the expanding background (the general gravity and fluid paths on a comoving grid) |
| 19 | Lane-Emden as an Euler-Lagrange equation; Eddington and the atmosphere "none" | stellar structure and evolution solved from hydrostatic balance, transport, an equation of state and nuclear rates, for any mass and composition |

### 2a. The calculator-world code, deleted (2026-12-25)

The language lane deleted `CALCULATOR_TIERS` (`simulation/language/principles.py`) and `ACTIONS` with its edge
calculators (`simulation/language/principles_late.py`, which imported preset modules for its figures). The
principles report of these tiers now says that the general solver does not run their law yet
(`principles.UNSOLVED_TIERS`). The solver must implement these laws:

| Tier | The law that the solver must implement | Row (specification, annex C) | State, 2026-12-27 |
|---|---|---|---|
| 14b | Schrodinger's density in any potential: eigenstates and evolution; many electrons by Hartree-Fock | `density` | listed; 0 of 17 corpus programs rewritten |
| 14d | the least free energy F = E − T S for any spectrum, Bose and Fermi counting | `equation` (a minimizer) | listed; 3 of 4 run (black body, Bose box, Sirius B). The trap's exact level sum is not run: the language holds no sum over a discrete index |
| 14e | the Bateman rate equations for any chain; binding from a stated nuclear model | `equation` | run, 9 of 9. Open: the fit of Gamow's r0 and of the liquid drop's five coefficients runs outside the language (no least over a parameter of an integral or over a data table) |
| 16a | the Dirac and Klein-Gordon densities, evolved by a variational scheme | `density` | listed; 0 of 5 rewritten |
| 16c | the Pauli limit of Dirac's density in any field; the Lorentz group's composition | `density` | listed; 0 of 2 rewritten |
| 17a | the scalar field with any boundary and potential; the vacuum sum computed | `density` | listed; 0 of 1 rewritten |
| 17b | the QED density: Maxwell-Dirac evolution, lattice QED, amplitudes from the density | `density`, `euclidean` | listed; 0 of 5 rewritten |
| 17c | any lattice action of any gauge group, sampled | `euclidean` | listed; the `gauge` row samples u1, zN and su2 (2D U(1) 0.6995(18) against I1/I0 = 0.69777). 0 of 7 corpus programs rewritten: Ising spins need a discrete site field, the Higgs worlds a site field coupled to the links, the critical couplings a sweep of runs |
| 17d | the Standard Model density: amplitudes, widths, the flow from derived beta functions | `density`, `equation` | listed; 0 of 6 rewritten |
| 18a | the Einstein-Hilbert action with homogeneous matter (the minisuperspace case) | `density` of the metric | run, 7 of 7, through Friedmann's equation as an `equation` row. Open: the equation is stated directly and awaits derivation from the minisuperspace action; the fit to the 1590 supernovae is not run; HUBBLE_TENSION compares two measurements and runs no law |
| 18c | the Saha minimizer and the Peebles rate equation for any composition | `equation` | run, 2 of 2 (hydrogen; helium not written) |
| 18d | the growth of matter in the expanding background (N-body and fluid) | `density`, `equation` | run, 2 of 2 (the linear growth equation and the Jeans dispersion relation). Open: N-body and the nonlinear fluid |
| 19 | hydrostatic balance, transport, an equation of state and nuclear rates | `equation` | run, 3 of 3. Open: radiative transport and the nuclear rates are not coupled into one star; SOLAR_CORE_LUMINOSITY (14e) integrates the pp rate over a polytrope with a nested integral |

"Run" means every corpus program of the tier computes its figures through the rows; the tier then leaves
`UNSOLVED_TIERS`. The equation row gained what this needed: Newton's step test in each unknown's own scale (a Jeans
wavenumber of 1e-21 per metre stopped at its start), the stage system of Radau IIA in the variables' own scales (a
luminosity of 1e21 W beside theta diverged), and `integral(F, x, A, B)` (A10.45).

## 3. The core to keep, to generalise, and the plug-and-play layer over it

### Keep as the core

- `mathematics/` whole: quantities, intervals, vectors, duals, symbolic calculus, linear algebra, FFT.
- `physics/analytical/`: the Lagrangian, the Hamiltonian, the integrators, Noether, the brackets.
- The language front end, the checker and the emit stage.
- `simulation/run_cache.py`, the readings, the sandbox reading state.
- The assumption registry and its checks on their lines.

### Generalise

1. The action rows into the whole language. Every theory is written in the same rows: `lagrangian`,
   `hamiltonian`, a new `density` row for fields (with the field, its components and its domain), a `euclidean`
   action for samplers, an `equation` row for laws with no action (rate, master, diffusion). The checker checks their
   units; the lowering derives the equations.
2. One world state and one assembled right-hand side. A `WorldState` holding particles, fields on grids and
   internal variables; each term (from a row) contributes to the derivatives; one integrator steps the whole, with
   named operator splitting where the stiffness differs. The Scene's per-kind branches in `_step_once` become terms.
3. Fields from densities. From a density L(phi, d phi, x), derive the field equations symbolically (functional
   derivative), discretize them on a grid by a chosen scheme (variational/leapfrog first, it is what the lattice and
   Yee code already do), and emit them as C. The Yee grid becomes the discretization of the Maxwell density.
4. Two-way coupling as the default. Interaction terms in the action (q A . v, the metric in the matter action, a
   fluid-body boundary) produce both the force on matter and the source of the field. One-way limits become a world
   switch with its model error.
5. Gravity. Merge the `cloud/numrel-*` branch's action to field equations to evolution solver into this path;
   the tree of known metrics becomes a check and an initial-data source.
6. Equilibrium and rates. A general free-energy minimizer and a general rate-equation integrator, each taking
   the world's stated spectrum or reactions.

### Keep as the plug-and-play layer, opt-in over the solver

The owner (2026-12-25): "the plug and play physics is fine. it gives a control over granularity especially if its
to be dual used as a pedagogical tool. but the default most general system or setting has to be the physics solver".
The owner, on the same layer: "not (just?) the presets but the theories and heirarchies", and "the general solver
is the general solver. that shouldn't default to predefined theories etc". The tree of theories and its rungs, the
rung hand-off of `theory adaptive`, the constructs, the named systems and the presets stay, as one opt-in layer. A
world that chooses none of them runs through the solver, always; the solver never falls back to a theory or rung on
its own. A world that chooses one gets that specialisation, with its limit and model error stated beside the run. The changes below
move each piece from being the only route to being an opt-in route over the solver.


- The 12 kinds of `physics/analytical/catalog.py`: each also written as a `.scene` program in the action rows; the
  `system <name> <kind>` row stays as a plug-and-play choice that expands to those rows.
- Calculator worlds (14b, 14d, 14e, 16a to 19): the default becomes a world run through the general path; the closed
  forms stay as an opt-in quick reading and as the checks printed beside the run.
- Named flows of `physics/continuum/` and named potentials of the wave function: kept as plug-and-play choices
  that set up the general fluid and Schrodinger solvers.
- Presets: kept as opt-in specialisations, each a program through the general path with its historical figure as a
  check (GOAL.md, principle 6). A preset whose figure comes from a formula the engine does not run is marked as such until it runs.

## 4. Order

Each stage leaves `main` running and every existing preset working (the old path stays until the new path computes
the same world within ranges).

1. The state and the terms (mechanics). Introduce `WorldState` and the term interface; lower the action rows and
   Tiers 0 to 10's worlds through it; the World, springs, rigid bodies and constraints become terms. Check: every
   `worlds/action/` program and the Tier 0 to 10 presets agree with today's runs within ranges.
2. Electromagnetism both ways. The Maxwell density on the grid, current deposition from the charges, the Lorentz
   force from the grid; Lienard-Wiechert as the check. First world nobody wrote: a cloud of charges in a cavity.
3. The density row and the field generator. Symbolic functional derivatives, a discretizer, emitted C. Apply it
   to Klein-Gordon, Schrodinger with any potential, Dirac (16a, 14a, 14b, 16b) and the free scalar (17a).
4. Gravity. Bring in the numerical-relativity branch; sources move; geodesics come from the evolved metric;
   18a's background as a case; 15a to 15d's presets as checks.
5. Fluids and continua. Navier-Stokes and advection-diffusion on any domain, coupled to bodies; 11d's named
   flows as examples; 18d and 19 use it with gravity.
6. Equilibrium, rates and samplers. The minimizer, the rate integrator, the general Euclidean sampler; 12, 14d,
   14e, 17c, 18c, 19's atmosphere through them.
7. Quantum fields beyond the lattice samplers. Amplitudes from densities (17b, 17d), the renormalization-group
   flow from derived beta functions. This is the longest stage and gets its own plan when stage 6 lands.
8. The language's default turned over. A program with laws and no construct runs through the solver; the
   `theory` row with no value means the solver, and `newtonian`, `special`, `post_newtonian` and `adaptive` stay as
   explicit choices of the granular layer; each fixed
   construct row stays as a plug-and-play choice that expands to the general rows or names its limit. The principles report reads the run. It imports no preset module.

## 5. How the work is judged

By the questions at the end of `GOAL.md`: can a user write a world nobody has written, does its physics come from
the law, do matter and field act on each other, would the run stand if the closed form were deleted. The count of
tests and of presets is not a measure. Existing tests stay; new tests check laws, conservation and convergence, and
are few.
