# Plan: three engines

Written on 2026-10-06 for the owner, and for the session that will carry it out commit by commit. It restructures
the project into a mathematics engine, a physics engine and a simulation engine with its user interfaces, each a
package with a public interface, with dependencies in one direction only. It keeps every rule of `CLAUDE.md` that
can survive the move and says plainly which rules change, and how. It names every file that moves and where it goes,
and gives the migration as a sequence of small commits, each leaving `main` running with every test green. The two
plans that follow it, `docs/project/plans/archive/language.md` (the scene language and its compiler) and `docs/project/plans/platforms.md`
(the browser, the server, the containers, the desktop app, and the ideas beyond them), build on the packages this
plan defines.

The plan is written from the code as it stood on `main` on 2026-10-06 (Tiers 0 to 7) and from the `wip/` branches of
Tiers 8 to 13b fetched the same day (`wip/tier8`, `wip/tier9`, `wip/tier10`, `wip/tier11a`, `wip/tier13b` carry engine
code; `wip/tier11d` and `wip/tier12` were empty). By the evening `wip/tier10` and `wip/tier13b` had merged: `main` now
holds `engine/tier10_analytical/` (coordinates, the Lagrangian, the Hamiltonian, the area-keeping steps, linear systems,
the two arithmetics, potentials) and `engine/tier13b_relativity/` (the proven functions, the Lorentz transformation,
events and 4-vectors with the Minkowski product), and the ampere as a base dimension. Where the plan names one of those
branches, read `main`. Where it speaks of a file a plan names and no branch yet holds, it says "planned". The
coordinating session's `docs/project/plans/archive/next_session.md` places the restructuring at the end, after Tiers 8
to 15 and the book. Section 8 takes that as given.

## 1. What the code is today, and why it wants restructuring

The repository has three layers and one axis of growth. The layers are `engine/` (the mathematics and the physics,
on the `math` module alone), `simulation/` (the `Scene`, its readings, presets and data) and `viz/` (the PySide6
sandbox and the lessons window, which read `simulation.readings` and compute nothing). The axis of growth is the
tier: `engine/` is one package per tier, `tier0_kinematics_scalar` to `tier7_collision`, and
`tests/test_architecture.py` holds the rules that a tier never imports a later tier, that `engine/` imports `math`
alone, that `simulation/` imports the standard library and `engine/`, that `viz/` imports `simulation/` alone, and that no module names a concept from a tier above its own (`LATER_TIER_WORDS`, `REOPENED`).

That shape served the build. It has three costs now that the tiers are many.

The first is that the tier packages mix mathematics with physics. `engine/tier5_gravitation/` holds Newton's law
(`gravity.py`), the environment's fields (`fields.py`) and the N-body `World` (`integrators.py`), and beside them
dual numbers and vector calculus (`calculus.py`), the sensitivity of an iterated map to its inputs
(`sensitivity.py`, `slopes.py`, `enclosure.py`) and the integrators' schemes. The dual numbers are used by Tier 10's
Lagrangian (`wip/tier10`, `engine/tier10_analytical/numbers.py` imports `engine.tier5_gravitation.calculus`), by
Tier 11a's `B = curl A`, and by Tier 13b's Jacobians: they are mathematics, and nothing in them knows a mass.
`engine/tier7_collision/rounding.py` (floats rounded upward for declared bounds) does what
`engine/tier0_kinematics_scalar/quantity.py` does in `_up`, `_down` and `_product_up`, written a second time because
a Tier 7 module may not reach into Tier 0's private names. `engine/tier13b_relativity/functions.py` (on
`wip/tier13b`) sums exp, log and the hyperbolic functions with proven ranges and says in its docstring that "Tier 9's
exp and log were not on main when Tier 13b was built; this module sums its own". Each of these is mathematics that
a tier wrote for itself because the package layout gave it no shared place.

The second cost is that `simulation/scene.py` is 2434 lines and `viz/app.py` 1982, with `simulation/readings.py` at 1288
and `viz/panels.py` at 1529. Each tier from 8 on adds a stage to `Scene.step` (joints, springs, grids, charges, a proper
time), as `docs/project/plans/archive/tiers_8_to_13.md` says under P5. The component pattern of `simulation/contacts.py`
(a `Contacts` object the `Scene` holds, with `resolve(scene, was)` called from `Scene.step` and `withheld(scene)` for
the laws the component may break) is the right shape, and `simulation/interactions.py` follows it. The plan makes it the
rule for every stage.

The third is that the tier is a property of the code and no property of a scene. A preset carries `tier=7`
(`simulation/presets/preset.py`, a hint for the sandbox), and the sandbox groups by it, but a scene declared for
Tier 5's lesson can call `set_collisions("contact")` and nothing refuses. The lessons, the book and the scene
language all want a scene that knows its tier and refuses what lies above it.

## 2. The three engines

```
   viz/ (the sandbox, the lessons window)      tools/ (the guide's, the book's and the site's builds)
          |                                             |
          v                                             v
   simulation/  the Scene and its components, the World, the calculator, readings, presets, data, the record
          |
          v
   physics/     bodies, laws, fields, interactions, closed forms, constants, the assumptions registry, the tiers
          |
          v
   mathematics/ quantities and dimensions, units, vectors and metrics, series, duals, linear algebra,
                quadrature, integrators, sensitivities, grids, statistics
          |
          v
   math (the standard library's), and nothing else
```

An arrow is the only direction an import may point. `mathematics/` imports `math` and itself. `physics/` imports `math`,
`mathematics/` and itself. `simulation/` imports the standard library, `mathematics/`, `physics/` and itself. `viz/` and
`tools/` import the standard library, PySide6 (viz alone) and `simulation/`. They never import `physics/` or
`mathematics/`, so that every number a person sees is a reading the simulation made, as today.

Every module in `mathematics/` and `physics/` carries the tier that introduced it, as a module constant:

```python
TIER = (5, "")      # dual numbers: Tier 5 opened them for the gradient of a potential
```

The tier is the pair `tests/test_architecture.py` already uses, `(number, sub-tier letter)`, so `(11, "a")` orders
before `(11, "b")`. The constant replaces the directory name as the carrier of the tier, and the architecture test
reads it (section 5). A module introduced at one tier and extended at another keeps the tier that introduced it and
lists its re-openings in its docstring, as the registries already do.

### 2.1 The mathematics engine, `mathematics/`

What it holds: everything that is true of numbers, vectors and functions whatever they measure. A module here never
names a mass, a force or a charge. The architecture test holds it to that (section 5, rule M3), with the base dimensions
as the one recorded exception, since the dimension algebra must name length, time, mass, current and temperature to
print a unit.

| Module | Tier | Holds (from) | Public names |
|---|---|---|---|
| `mathematics/arithmetic.py` | 0 | `Quantity`, `Dimension`, the error-free transformations, the upward rounding of radii (`engine/tier0_kinematics_scalar/quantity.py`) | `Quantity`, `Dimension`, `DimensionError`, `IndeterminateError`, `decimal`, `quoted`, `sqrt`, `agrees`, `between`, `require`, `UNIT_ROUNDOFF`, `DIMENSIONLESS` |
| `mathematics/units.py` | 0, 2, 3, 4, 6, 11a, 12 | every named unit, each labelled with the tier that named it (today spread over `quantity.py` and each tier's `units.py`) | `METRE`, `SECOND`, `KILOGRAM`, `NEWTON`, `JOULE`, `WATT`, `NEWTON_SECOND`, `RADIAN`, `NEWTON_METRE`, `KILOGRAM_METRE_SQUARED`, `AMPERE`, `COULOMB`, `VOLT`, `TESLA`, `KELVIN`, and the derived ones |
| `mathematics/rounding.py` | 7 | floats rounded upward for declared bounds (`engine/tier7_collision/rounding.py`) | `up`, `mul_up`, `sum_up`, `bound`, `nominal`, `spread` |
| `mathematics/vector.py` | 1 | `Vector`, one quantity per axis (`engine/tier1_vectors/vector.py`) | `Vector`, `Vector2`, `Vector3`, `AxisCountError`, `agrees` |
| `mathematics/metric.py` | 1 | the metric of space as a choice (`engine/tier1_vectors/metric.py`; the commit `tier1: the metric measures space; spacetime's interval is Tier 13b's` keeps the two apart) | `Metric`, `EUCLIDEAN`, `MANHATTAN`, `CHEBYSHEV`, `METRICS`, `largest` |
| `mathematics/spacetime.py` | 13b | events and 4-vectors measured by the Minkowski product (`engine/tier13b_relativity/spacetime.py`) | `Event`, `FourVector`, `minkowski`, `interval` |
| `mathematics/series.py` | 1, 13b | functions summed as series with proven remainders: sin, cos, polar and spherical directions (`engine/tier1_vectors/angles.py`); exp, log, sinh, cosh, tanh, asinh (`engine/tier13b_relativity/functions.py`) | `PI`, `degrees`, `sin`, `cos`, `polar`, `spherical`, `exp`, `log`, `sinh`, `cosh`, `tanh`, `asinh` |
| `mathematics/dual.py` | 5, 10 | dual numbers and vector calculus (`engine/tier5_gravitation/calculus.py`); the float `Jet` and the two-arithmetic functions of `engine/tier10_analytical/numbers.py` (`wip/tier10`) | `Dual`, `Jet`, `partial`, `gradient`, `divergence`, `curl`, `sqrt` |
| `mathematics/slopes.py` | 5 | slopes, Hessians and curvatures of a map by duals (`engine/tier5_gravitation/slopes.py`) | `Slopes`, `slopes`, `hessian`, `curvature`, `boxed` |
| `mathematics/enclosure.py` | 5 | the box that turns with a flow (`engine/tier5_gravitation/enclosure.py`) | `Enclosure`, `gamma`, `sizes`, `scales_for` |
| `mathematics/sensitivity.py` | 5 | how an iterated map carries its inputs' ranges to first and second order with every rounding counted (`engine/tier5_gravitation/sensitivity.py`) | `Sensitivity`, `Input`, `Nominal`, `significant` |
| `mathematics/integrators.py` | 5, 10, 11a | the stepping schemes and their declared truncation, each a map from a state to the next: explicit Euler, symplectic Euler, velocity Verlet, RK4 (the method table `METHODS` and `World._advance`, `_proven_truncation` of `engine/tier5_gravitation/integrators.py`); the area-keeping steps of `engine/tier10_analytical/integrators.py` (`wip/tier10`); the Boris rotation (planned, 11a) | `METHODS`, `explicit_euler`, `symplectic_euler`, `velocity_verlet`, `rk4`, `truncation`, `jacobian`; planned `stormer_verlet_q`, `boris` |
| `mathematics/linear.py` | 10 | small linear systems, Cholesky's square-root-free factorization in either arithmetic (`engine/tier10_analytical/linear.py`, `wip/tier10`) | `factor`, `solve` |
| `mathematics/elliptic.py` | 8 | the arithmetic-geometric mean and K(k) with its bracket (planned, `docs/project/plans/archive/tier8.md`) | `agm`, `complete_k` |
| `mathematics/grid.py` | 9, 11c | grids of floats in lists with one proven rounding bound from a discrete energy (planned, D11 of `docs/project/plans/archive/tiers_8_to_13.md`) | `Grid`, `curl_e`, `curl_b`, `rounding_bound` |
| `mathematics/complex.py` | 11d | complex numbers with ranges (planned) | `Complex` |
| `mathematics/statistics.py` | 0, 12 | separations in standard uncertainties and the 3σ and 5σ verdicts (the arithmetic of `simulation/data.py::compare`); histograms, chi-squared and standard errors (planned, 12) | `separation`, `verdict`, `chi_squared`, `standard_error` |

The package's docstring holds the one rule a reader needs: every number is a `Quantity` whose range holds the exact
value with every rounding counted (A0.5 to A0.12), and every function here says what it leaves out.

### 2.2 The physics engine, `physics/`

What it holds: the laws, the bodies they act on, the fields and interactions between bodies, the closed forms the
calculator checks against, the constants with their measured ranges, the telemetry registry, the assumptions
registry, and the ladder of tiers a scene can stand on. It is organised by domain, each domain a sub-package, and
every module carries its `TIER`.

| Sub-package or module | Tier | Holds (from) | Public names |
|---|---|---|---|
| `physics/bodies/line.py` | 0 | `Particle1D` (`engine/tier0_kinematics_scalar/particle.py`) | `Particle1D` |
| `physics/bodies/point.py` | 1 | the kinematic `Particle` (`engine/tier1_vectors/particle.py`) | `Particle` |
| `physics/bodies/massive.py` | 2 | the particle with a mass and the force accumulator (`engine/tier2_dynamics/particle.py`) | `Particle` |
| `physics/bodies/rigid.py` | 6 | `RigidBody`, `reduced`, `perpendicular`, `turned` (`engine/tier6_rotation/body.py`) | `RigidBody` |
| `physics/bodies/shapes.py` | 6 | `Disc`, `Box`, `Dumbbell`, `SHAPES`; planned `Ring` (`engine/tier6_rotation/shapes.py`) | as named |
| `physics/bodies/static.py` | 7 | `StaticBody` (`engine/tier7_collision/static.py`) | `StaticBody` |
| `physics/kinematics/line.py`, `physics/kinematics/vector.py` | 0, 1 | the calculator's closed forms (`engine/tier0_kinematics_scalar/closed_form.py`, `engine/tier1_vectors/closed_form.py`) | `position_at`, `velocity_at`, `times_at_position`, `time_at_velocity`, `meeting_times`, `times_at`, `relative_velocity`, `relative_position` |
| `physics/dynamics/second_law.py` | 2 | `acceleration`, `weight`, `checked_mass`, `checked_vector` (`engine/tier2_dynamics/closed_form.py`) | as named |
| `physics/dynamics/third_law.py` | 2 | `reaction`, `imbalance`, `balanced` (`engine/tier2_dynamics/pairs.py`) | as named |
| `physics/energy.py` | 3 | work, power, kinetic and potential energy (`engine/tier3_energy/energy.py`) | `work`, `power`, `kinetic`, `potential`, `kinetic_energy`, `gravitational_pe`, `total_mechanical_energy` |
| `physics/momentum.py` | 4 | momentum and impulse (`engine/tier4_momentum/momentum.py`) | `of`, `momentum`, `total_momentum`, `impulse`, `zero` |
| `physics/collisions.py` | 4 | two point masses in closed form (`engine/tier4_momentum/collisions.py`) | `touching`, `closing`, `elastic`, `stuck` |
| `physics/gravitation/newton.py` | 5 | Newton's law and its closed forms (`engine/tier5_gravitation/gravity.py`) | `acceleration`, `force`, `potential_energy`, `circular_speed`, `period`, `potential_rise`, `surface_gravity`, `surface_field`, `surface_truncation` |
| `physics/gravitation/potential.py` | 5 | a force from a potential, exactly (`engine/tier5_gravitation/potential.py`) | `force_from` |
| `physics/fields.py` | 5 | `Field`, `UniformField`, `PlanetField`, `Gravitation`, `Environment`, `FORMULATIONS` (`engine/tier5_gravitation/fields.py`) | as named |
| `physics/laws.py` | 5 | `Law` and its makers (`engine/tier5_gravitation/integrators.py`: `Law`, `uniform_field`, `fixed_masses`, `mutual_gravitation`, `stand_in`) | as named |
| `physics/rotation/closed_form.py` | 6 | torque, angular acceleration, the parallel axis, orientation and spin in closed form (`engine/tier6_rotation/closed_form.py`) | as named |
| `physics/rotation/turning.py` | 6 | rigid bodies turned by gravitation (`engine/tier6_rotation/turning.py`) | `pull`, `Tumbling` |
| `physics/contact/broad.py`, `narrow.py`, `outline.py`, `impulse.py`, `solver.py`, `declared.py` | 7 | Tier 7's pipeline, module for module (`engine/tier7_collision/`) | as today |
| `physics/constraints/` | 8 | `Constraint`, `ContactConstraint`, `DistanceJoint`, `RevoluteJoint`, friction, warm starting, projection (planned, `docs/project/plans/archive/tier8.md`) | planned |
| `physics/oscillation/` | 9 | springs, damping, driving, the chain, the string (planned, `docs/project/plans/archive/tier9.md`) | planned |
| `physics/analytical/` | 10 | `coordinates.py`, `lagrangian.py`, `hamiltonian.py`, `potentials.py` (`engine/tier10_analytical/`; its `integrators.py` goes to `mathematics/integrators.py`, its `linear.py` to `mathematics/linear.py`, its `numbers.py` to `mathematics/dual.py`) | `Coordinates`, `System`, `Lagrangian`, `Hamiltonian` |
| `physics/electromagnetism/` | 11a to 11d | charge and the Lorentz force, induction, the Yee grid's laws, optics (planned, `docs/project/plans/tier11*.md`) | planned |
| `physics/statistical/` | 12 | the hard-disc gas, temperature, pressure, entropy (planned, `docs/project/plans/archive/tier12.md`) | planned |
| `physics/relativity/` | 13b | the Lorentz transformation and what follows from it (`engine/tier13b_relativity/lorentz.py`); proper time, the 4-momentum and the Newtonian bounds (planned); `functions.py` goes to `mathematics/series.py` and `spacetime.py` to `mathematics/spacetime.py` | `boost`, `gamma`, planned `proper_time`, `four_momentum`, `newtonian_bound` |
| `physics/constants.py` | 5, 11a, 12 | G, the planets' G M and radii, `SIGMAS` (`engine/tier5_gravitation/units.py`); planned: e, ε₀, μ₀, c, k_B, each CODATA 2018 with its range | `G`, `PLANETS`, `EARTH_GM`, `EARTH_RADIUS`, `MOON_GM`, `MOON_RADIUS`, `SIGMAS` |
| `physics/telemetry.py` | 1 | the registry every tier adds its readings to (`engine/tier1_vectors/telemetry.py`) | `TelemetryRegistry`, `TelemetryEntry`, `TELEMETRY` |
| `physics/assumptions/__init__.py`, `tier0.py` … `tier13b.py` | each | the engine registries, one module per tier, ids unchanged (`engine/tier*/assumptions.py`); `Assumption` itself | `Assumption`, `ASSUMPTIONS`, `by_tier` |
| `physics/tiers.py` | 0 | the ladder: every tier's number, name and the domains it opens; `requires(feature)` giving the tier a feature needs (section 4) | `TIERS`, `HIGHEST`, `requires`, `Tier` |

The registries keep their ids. An assumption's `enforced_by` names a dotted path (`"simulation.scene.Scene.step"`,
`"engine.tier5_gravitation.integrators.World.step"`), and `tests/registry_checks.py` fails the build when the path names
no code or the code does not cite the id. Every move therefore rewrites the paths of the modules it moves, in the same
commit (section 6).

### 2.3 The simulation engine and its interfaces, `simulation/`, `viz/`, `tools/`

What it holds: one scene on one clock, the World that steps the bodies whose forces depend on where they all are,
the calculator that checks every step, the readings, the presets, the measured data, and the record of a run. The
user interfaces read it: the sandbox, the lessons window, the guide's and the book's builds, and later the browser
site and the server (`docs/project/plans/platforms.md`).

| Module | Holds (from) | Public names |
|---|---|---|
| `simulation/scene/__init__.py` | the `Scene` class, its public calls (today's `simulation/scene.py`, split by P5 of `docs/project/plans/archive/tiers_8_to_13.md` into the modules below; the public calls stay on `Scene`) | `Scene`, `ValidationError` |
| `simulation/scene/objects.py` | `SceneObject`, `Watch`, `Occurrence`, `Reading`, `Trace`, the scheduled changes | as named |
| `simulation/scene/calculator.py` | `Phase`, `Spin`, the stretches of closed form and the validation of each step (`Scene._validate`, `_bound_planet_model`, `_calculated`) | `Phase`, `Spin`, `validate` |
| `simulation/scene/environment.py` | the fields' registration and formulations, the laws promised and checked (`Scene.set_field_on`, `_check_laws`, `_system_totals`) | `EnvironmentState`, `check_laws` |
| `simulation/scene/watches.py` | the watches, their trackers, the events and their windows (`Scene._watch_step`, `_finish`) | `watch_step` |
| `simulation/scene/tier.py` | the scene's declared tier and the refusal of a feature above it (section 4) | `TierGate` |
| `simulation/world.py` | `World`: bodies stepped together under one law by one scheme, its error model (`engine/tier5_gravitation/integrators.py::World`, using `mathematics.integrators` and `mathematics.sensitivity`) | `World` |
| `simulation/contacts.py`, `simulation/interactions.py` | as today, the components of the step | as today |
| `simulation/readings/` | today's `simulation/readings.py` split by subject: `snapshot.py`, `history.py`, `laws.py`, `energy.py`, `contacts.py`, `evidence.py`, `assumptions.py`; every public name re-exported from `simulation/readings/__init__.py` so `readings.snapshot(scene)` stays | as today |
| `simulation/record.py` | the run's record: the program or preset that built the scene, every Scene call made, the assumptions in force, the bends, the step size, the integrator, every check and its verdict, the seeds (new; `docs/project/plans/archive/language.md` section 7 and `docs/project/plans/platforms.md` section 6 use it) | `Record`, `record` |
| `simulation/presets/`, `simulation/data.py`, `simulation/datasets/`, `simulation/inputs.py`, `simulation/assumptions.py` | as today | as today |
| `simulation/language/` | the scene language's compiler (`docs/project/plans/archive/language.md`) | later |
| `viz/` | the sandbox and the lessons window, as `wip/sandbox-redesign` shapes them (`viz/scene_calls.py`: every edit one of the Scene's public calls; `viz/gallery.py`; `viz/book_view.py`) | as today |
| `tools/` | `build_guide.py`, `build_book.py` (`wip/book`), `run_preset.py`, `screenshot.py`, `style.py`, `assumptions_table.py`; later `build_site.py` and `serve.py` (`docs/project/plans/platforms.md`) | as today |

The `Scene` keeps every public call it has, so that every preset, every explainer's "Build it yourself", every
sandbox control (`viz/scene_calls.py`) and every walkthrough stays valid through the move. What changes inside it
is the split into modules and the components it holds.

## 3. How CLAUDE.md's rules survive

| Rule | Today | After the move |
|---|---|---|
| 1. No third-party numerics in `engine/`; `viz/` only reads engine state | the architecture test holds `engine/` to `math` | `mathematics/` and `physics/` import `math` alone; `simulation/` the standard library; `viz/` and `tools/` read `simulation/` alone. The rule's text names the three packages. |
| 2. No abstraction before its triggering failure (with `Vector` dimension-parametric as the one exception) | each new class waits for a failing test | unchanged in force. The move adds no class and no function: a move is a move. Three things the move brings are new and each is named here with its failure: the `TIER` constant (the failure: the directory name can no longer carry the tier once modules of several tiers share a package), `physics/tiers.py` and the scene's tier gate (the failure: a Tier 5 lesson's scene accepts a contact, section 4), and `simulation/record.py` (the failure: a run's reproducibility is in nobody's hands today, since the calls that built a scene are kept only in a preset's source). Each gets its failing test first. |
| 3. One physics concept per tier; a tier's module never imports a module from a later tier | the test reads the tier from the directory | the test reads `TIER` from the module and holds the same rule across all three packages (section 5, rule T1). A later tier's concept in an earlier tier's names is still a leak (rule T2), with `REOPENED` kept. |
| 4. Every tier starts with a failing test in the current tier's vocabulary | per tier | unchanged. |
| 5. A closed tier is re-opened deliberately, in its own commit | the commit touches `engine/tierN_*/` | the commit touches a module whose `TIER` is N, in whichever package, titled `tierN:`, and is logged in `docs/notes/tier_notes/tierN.md` under Re-openings, as today. |
| 6. Commit format `tier<N>: …` | N is the tier of the code changed | unchanged: N is the `TIER` of the module changed. A migration commit that moves a module carries that module's tier (`tier5: dual numbers move to mathematics/dual.py`). A commit that touches `tests/test_architecture.py`, the shims or the packages' `__init__` carries `tier0`, the tier that holds the layering rules (A0.3x, the layer assumptions in `engine/tier0_kinematics_scalar/assumptions.py` under `_LAYERS`). |
| 7. Literature cited in `docs/notes/tier_notes/tierN.md` | per tier | unchanged. Each tier's notes gain a table, "Where its code lives", from `tools/code_map.py` (section 6, commit 3), so a reader of Tier 5's lesson finds `mathematics/dual.py` and `physics/gravitation/newton.py`. |
| 8. A tier boundary found wrong is stated as wrong, with the code-level reason | in the notes and the spec | the move finds three and says them (section 7). Each is a logged re-opening of the tier concerned, its own commit, apart from the move. |
| 9. When unsure, ask | | unchanged; section 9 lists the decisions. |

The owner's directives (`CLAUDE.md`, "The owner's standing directives") hold throughout: the word style, every
assumption enforced in code that cites its id, assets as local files, the simulation first class. The move changes
no behaviour, so no preset's numbers, explainer, walkthrough or lesson table changes; `tools/run_preset.py` prints
the same figures before and after, and the migration's acceptance test runs every preset to its stop on both sides
and compares the readings (section 6, commit 2).

### 3.1 The amended rules, proposed text for CLAUDE.md

To replace rules 1 and 3 of "Non-negotiable rules", and to add two:

1. Three packages hold the engine, in one order: `mathematics/` imports `math` and itself; `physics/` imports
   `math`, `mathematics/` and itself; `simulation/` imports the standard library, `physics/`, `mathematics/` and
   itself. `viz/` and `tools/` import `simulation/` and the standard library (and PySide6, in `viz/`). No
   `numpy`, `scipy` or any third-party numerics anywhere. `tests/test_architecture.py` checks every one of these.

3. Every module in `mathematics/` and `physics/` declares `TIER = (n, letter)`, the tier that introduced it. A module
   never imports a module of a later tier, in any package, and no module names a concept of a later tier. A scene
   declares its tier and refuses a feature of a later tier (`physics/tiers.py`). Check this before writing code for
   tier N.

10. A move is a move. A commit that moves code changes no name a caller uses, merges no functions and generalizes
    nothing. It leaves a shim at the old path until the last caller moves, and the shim's removal is its own commit. A
    duplication the move finds is a re-opening of the tier that owns the original, in its own commit.

11. `mathematics/` knows no physics. A mass, a force, a charge or a body appears in `physics/` and above. The
    base dimensions and the named units are the one recorded exception.

## 4. The tiers as layers a scene stands on

The physics engine keeps the tiers as layers. `physics/tiers.py` holds the ladder:

```python
TIERS = (
    Tier((0, ""), "scalar kinematics", opens={"bodies on a line", "watches", "the calculator"}),
    Tier((1, ""), "vector kinematics", opens={"axes", "vectors", "the metric"}),
    Tier((2, ""), "dynamics", opens={"mass", "forces", "force pairs"}),
    Tier((3, ""), "energy", opens={"energy readings", "the energy law"}),
    Tier((4, ""), "momentum", opens={"radii", "closed-form collisions", "the momentum law"}),
    Tier((5, ""), "gravitation", opens={"gravitation", "the planet's pull", "potentials", "integrators"}),
    Tier((6, ""), "rotation", opens={"rigid bodies", "shapes", "torques"}),
    Tier((7, ""), "contact", opens={"contacts", "static bodies", "restitution"}),
    ...
)

def requires(feature):
    """The tier that opens `feature`; KeyError for a feature no tier opens."""
```

Each Scene call that opens a feature passes through the scene's gate before it changes anything:

```python
def set_collisions(self, kind):
    self._tier.allows("contacts" if kind == "contact" else "closed-form collisions")  # A0.44
    ...
```

A scene is made at the highest tier the engine holds, `Scene()`, or declared, `Scene(tier=5)` and
`scene.set_tier(5)`, and a feature above its tier is refused with a `TierError` naming the feature, the tier that
opens it and the scene's own, through the assumption that licenses the refusal (new, A0.44, "A scene stands on a
tier"). Lowering the tier of a scene that already uses a higher feature is refused too, naming the feature. The
sandbox gets a Tier control beside the integrator's, the readings report the tier (`readings.snapshot(scene)["tier"]`),
and every preset's `tier=` stops being a hint: `simulation.presets.load` builds the scene at the preset's tier, and a
new test, `tests/test_simulation_presets.py::test_every_preset_builds_within_its_declared_tier`, fails for a preset
that reaches above it. Tier 7's three-box stack, which Tier 8 closes, is a Tier 7 preset and stays one.

The lessons and the book use the gate directly: a chapter's presets build at the chapter's tier, so the reader of
Chapter 5 cannot be shown a contact by accident, and the scene language's `tier 5` line (`docs/project/plans/archive/language.md`)
compiles to `Scene(tier=5)`.

The gate reads `physics/tiers.py` and the modules' `TIER` constants agree with it by a test: every feature a tier
opens is implemented in modules of that tier or below (rule T4, section 5).

## 5. The new architecture test

`tests/test_architecture.py` keeps its reading of the source by `ast` and its helpers (`imports_of`, `names_in`,
`words_of`, `leaks`), and replaces the directory-based rules with these. Each is one test function, named as the
rule.

Package rules:

| Id | Rule | Test |
|---|---|---|
| P1 | `mathematics/` imports `math` and `mathematics` alone | `test_the_mathematics_runs_on_the_math_module_alone` |
| P2 | `physics/` imports `math`, `mathematics` and `physics` alone | `test_the_physics_runs_on_the_mathematics_and_the_math_module` |
| P3 | `simulation/` imports the standard library, `mathematics`, `physics` and `simulation` | `test_the_simulation_runs_on_the_standard_library_and_the_engines` |
| P4 | `viz/` and `tools/` import the standard library, PySide6 (viz) and `simulation` alone; no name `particle` in `viz/` (as today) | `test_the_interfaces_take_every_number_from_the_simulation` |
| P5 | nothing imports `numpy` or `scipy` (as today) | `test_nothing_imports_numpy_or_scipy` |
| P6 | no module in `mathematics/`, `physics/` or `simulation/` imports `viz` or `tools` | `test_the_engines_never_import_an_interface` |

Tier rules:

| Id | Rule | Test |
|---|---|---|
| T1 | every module in `mathematics/` and `physics/` declares `TIER`, a pair `(int, str)` in `physics.tiers.TIERS`; a module never imports a module with a greater `TIER` | `test_every_engine_module_declares_its_tier`, `test_no_module_imports_a_later_tier` |
| T2 | no module names a concept of a tier above its own (`LATER_TIER_WORDS`, `LATER_TIER_NAMES`, `REOPENED` kept, paths rewritten) | `test_no_module_names_a_concept_from_a_later_tier` |
| T3 | `simulation/` names no concept beyond the highest `TIER` present | `test_the_simulation_names_no_concept_beyond_the_engine_it_runs` |
| T4 | every feature `physics.tiers` says a tier opens is implemented in a module of that tier or below: each `Tier.opens` entry maps to a module (`Tier.implemented_in`) whose `TIER` is at most the tier's | `test_every_feature_is_implemented_at_or_below_the_tier_that_opens_it` |
| T5 | every Scene call listed in `physics.tiers.GATED_CALLS` calls `self._tier.allows(...)` before its first assignment or engine call (read by `ast`) | `test_every_gated_scene_call_passes_the_tier_gate` |

Mathematics rules:

| Id | Rule | Test |
|---|---|---|
| M1 | `mathematics/` names no physics word: `PHYSICS_WORDS = r"mass(es)?|forces?|weight|gravit\w*|energ\w*|momentum|impulses?|charges?|bod(y|ies)|particles?|torques?|inertia|restitution|temperature|pressure"`, with `mathematics/arithmetic.py` and `mathematics/units.py` recorded for the base dimensions and the named units | `test_the_mathematics_knows_no_physics` |
| M2 | no module in `mathematics/` imports `physics` or `simulation` (covered by P1, kept as its own message) | `test_the_mathematics_never_reaches_upward` |

Shim rules, in force during the migration only:

| Id | Rule | Test |
|---|---|---|
| S1 | every file under `engine/` is a shim: its body is `from <new module> import *` plus `__all__` and a one-line docstring naming the new path; or the package is gone | `test_every_engine_file_is_a_shim` |
| S2 | every shim has at least one importer outside `engine/` and outside the shims; a shim nobody imports must be deleted in the same commit that moved its last caller | `test_no_shim_outlives_its_last_caller` |

The test module's docstring says which rules are permanent and which end with the shims, and the commit that
deletes `engine/` deletes S1 and S2 with it.

## 6. The migration, commit by commit

Principles. One module per commit where a module can move alone. A group where its members import one another's private
names. Every commit: `git mv` the file, leave a shim at the old path, rewrite the registry paths the file owns, rebuild
the guide (`python tools/build_guide.py`, since `{{code:FILE:NAME}}` carries file names and line numbers and
`tests/test_guide.py` fails on a stale page), rebuild the book where it cuts the same code (`python tools/build_book.py`
on `wip/book` once merged), run `tools/style.py scan`, run the tests the move touches plus `tests/test_architecture.py`,
and push. The full suite (34 minutes in the cloud) runs at the end of each stage below, and the whole-run comparison
(commit 2) at each stage's end.

Stage 0, preparation (before any file moves; no conflict with the agents' branches, since nothing they touch moves):

| Commit | Title | What it does |
|---|---|---|
| 0.1 | `tier0: the run comparison tool` | `tools/compare_runs.py`: runs every preset to its stop, writes `readings.snapshot` at the end and at the preset's `--at` moments to a JSON file; `--against FILE` compares two such files figure by figure, exact. The acceptance test of every later stage. |
| 0.2 | `tier0: the three packages, empty, with the layering rules` | `mathematics/__init__.py`, `physics/__init__.py` with their docstrings; `physics/tiers.py` with `TIERS` and `requires`; `tests/test_architecture.py` gains P1 to P6, T1, T4, M1, M2, S1 and S2, each passing on empty packages and a still-whole `engine/`, beside the old rules, which stay until commit 4.1. |
| 0.3 | `tier0: a scene stands on a tier` | the failing test first (`Scene(tier=5).set_collisions("contact")` raises); A0.44 registered; `simulation/scene/tier.py`'s `TierGate`; the gate in each Scene call `physics.tiers.GATED_CALLS` lists; T5; `readings.snapshot(...)["tier"]`; `presets.load` at the preset's tier; the preset test; the sandbox's Tier control (viz). Several commits in practice, one per layer. |
| 0.4 | `tier5: the World's inputs as the Scene's own record` | the failing test: a scene cannot say which calls built it. `simulation/record.py`: `Scene` records every public call (name and arguments as text, through `simulation.inputs`' inverse), the step size, the integrator, the metric, the tier, the assumptions in force; `readings.record(scene)`. Needed by the language and the server; placed here because the migration's own comparison tool uses it to prove a scene rebuilt from its record is the same scene. |

Stage 1, the mathematics engine (after Tier 13b's code lands, section 8; order from the bottom of the dependency
graph up, so every moved module's imports already point at new paths):

| Commit | Title | Moves |
|---|---|---|
| 1.1 | `tier0: quantities and dimensions move to mathematics/arithmetic.py` | `engine/tier0_kinematics_scalar/quantity.py` → `mathematics/arithmetic.py`; the named units of every `units.py` and `quantity.py` → `mathematics/units.py` (each line labelled by tier); shims at the nine old paths; `A0.5` to `A0.12`'s paths; `tools/build_guide.py`'s `SOURCES["quantity"]`; `docs/lab/guide/quantity.js`'s header comment names the new path. The guide's correctness page is rebuilt. |
| 1.2 | `tier7: upward rounding moves to mathematics/rounding.py` | `engine/tier7_collision/rounding.py` → `mathematics/rounding.py`. The duplication with `arithmetic.py`'s `_up` is said in `docs/notes/tier_notes/tier7.md` and left for commit 5.2. |
| 1.3 | `tier1: vectors and the metric move to mathematics/` | `vector.py` → `mathematics/vector.py`; `metric.py` → `mathematics/metric.py`; A1.1 to A1.11's paths; `SOURCES["vector"]`. |
| 1.4 | `tier1: the proven series move to mathematics/series.py` | `engine/tier1_vectors/angles.py` → `mathematics/series.py`; Tier 13b's `functions.py` joins it (its own `TIER` line says 13b for exp, log and the hyperbolics: one module, two tiers, each function labelled; or two modules, `series.py` and `series_13b.py`, decision 4). |
| 1.5 | `tier5: dual numbers and vector calculus move to mathematics/dual.py` | `calculus.py` → `mathematics/dual.py`; Tier 10's `numbers.py` (`Jet`, the two-arithmetic functions) joins it or sits beside it as `mathematics/jet.py` (decision 5). |
| 1.6 | `tier5: slopes, the enclosure and the sensitivity move to mathematics/` | `slopes.py`, `enclosure.py`, `sensitivity.py` → `mathematics/`, together: they share private names. |
| 1.7 | `tier5: the stepping schemes move to mathematics/integrators.py` | `World._advance`, `_proven_truncation`, `METHODS` and the per-method truncation become module functions in `mathematics/integrators.py`; `World` stays in `engine/tier5_gravitation/integrators.py` for now and calls them. Tier 10's `integrators.py` joins (its Jacobian check too). This is the one commit that changes code beyond a move, and it is the smallest that separates the schemes from the container; the comparison tool proves the run unchanged. |
| 1.8 | `tier10: small linear systems move to mathematics/linear.py` | as named. |
| 1.9 | `tier8: the arithmetic-geometric mean moves to mathematics/elliptic.py`; `tier9: grids move to mathematics/grid.py`; `tier11d: complex ranges move to mathematics/complex.py`; `tier12: statistics move to mathematics/statistics.py` | one commit each, as those tiers' code exists when the move runs; the `compare` arithmetic of `simulation/data.py` moves into `statistics.py` with Tier 0's label. |

Stage 2, the physics engine:

| Commit | Title | Moves |
|---|---|---|
| 2.1 | `tier0: the assumptions registry moves to physics/assumptions/` | `Assumption` and every `engine/tier*/assumptions.py` → `physics/assumptions/tierN.py`; `physics/assumptions/__init__.py` gathers `ASSUMPTIONS` and `by_tier`; `readings.assumptions_held` reads the new place; `tools/assumptions_table.py` likewise; `docs/notes/ASSUMPTIONS.md` rebuilt. Mathematics modules cite ids as before; the registry's `enforced_by` paths point into `mathematics/` where the enforcer moved. |
| 2.2 | `tier0: bodies on a line and their calculator move to physics/` | `particle.py` → `physics/bodies/line.py`; `closed_form.py` → `physics/kinematics/line.py`. |
| 2.3 | `tier1: the point body, its calculator and the telemetry move to physics/` | `particle.py`, `closed_form.py`, `telemetry.py`. |
| 2.4 | `tier2: mass, the second law and the third law move to physics/` | `particle.py` → `physics/bodies/massive.py`; `closed_form.py` → `physics/dynamics/second_law.py`; `pairs.py` → `physics/dynamics/third_law.py`. |
| 2.5 | `tier3: energy moves to physics/energy.py`; `tier4: momentum and collisions move to physics/` | as named. |
| 2.6 | `tier5: Newton's law, potentials, fields and laws move to physics/` | `gravity.py`, `potential.py`, `fields.py`, and `Law` with its makers out of `integrators.py` → `physics/laws.py`; `units.py` → `physics/constants.py`. |
| 2.7 | `tier6: rigid bodies, shapes and rotation move to physics/` | `body.py`, `shapes.py`, `closed_form.py`, `turning.py`. |
| 2.8 | `tier7: the contact pipeline moves to physics/contact/` | `broad.py`, `narrow.py`, `outline.py`, `impulse.py`, `solver.py`, `declared.py`, `static.py` (to `physics/bodies/static.py`). |
| 2.9 | `tier8: constraints move to physics/constraints/` … `tier13b: relativity moves to physics/relativity/` | one commit per tier, as the code exists. |
| 2.10 | `tier5: the World moves to simulation/world.py` | the container alone, importing `mathematics.integrators`, `mathematics.sensitivity` and `physics.laws`; `Scene.world` imports it. A5.5 to A5.7, A5.23 to A5.25's paths. |

Stage 3, the callers:

| Commit | Title | What it does |
|---|---|---|
| 3.1 | `tier0: the simulation imports the engines by their new names` | `simulation/scene.py`, `contacts.py`, `interactions.py`, `readings.py`, `inputs.py`, `data.py`, `datasets/`, `presets/*.py` import from `mathematics` and `physics`; the explainers' "Build it yourself" blocks are regenerated from the presets' source by the existing test's fixture (they quote the build function exactly, imports included: decision 6). Several commits, one per package of callers. |
| 3.2 | `tier0: the tests import the engines by their new names` | `tests/test_tier*.py` by tier, each its own commit; the guide's `SOURCES` and the book's cut paths. |
| 3.3 | `tier0: the shims go` | `engine/` deleted once S2 reports every shim callerless; S1 and S2 deleted; the old directory-based tests deleted; `pyproject.toml`'s comment, `README.md`'s layout section, `tools/README.md` and `docs/notes/tier_notes/*.md`'s concept-to-code tables rewritten (by `tools/code_map.py`, commit 4.1); `HANDOVER.md`'s section 1 and 2 (the owner's call, since the plan does not edit it). |

Stage 4, the simulation's own split (P5 of the overview plan, due in any case):

| Commit | Title | What it does |
|---|---|---|
| 4.1 | `tier0: the code map` | `tools/code_map.py`: writes "Where its code lives" into each `docs/notes/tier_notes/tierN.md` from the `TIER` constants, and `--check` for the test. |
| 4.2 | `tier0: scene.py becomes a package` | `simulation/scene/` as in section 2.3, `Scene`'s methods unchanged, each component module owning its state; `readings.py` split likewise. One commit per module cut out. |

Stage 5, the duplications the move found (section 7), each a logged re-opening in its own commit, after the move
so that each is a change of one kind.

Estimated size: on `main` today, 55 engine files and about 30 simulation and preset modules. With Tiers 8 to 13b landed,
about 110 engine files. About 45 commits in stages 1 and 2, 15 in stage 3, 10 in stage 4: 70 to 80 commits in all, each
small, over about two weeks of agent time with the full suite run at each stage's end. Three agents can share stages 1
and 2 by package (one on `mathematics/`, one on `physics/bodies/` and `physics/kinematics/`, `dynamics/`, `energy.py`,
`momentum.py`, one on `physics/gravitation/`, `fields.py`, `laws.py`, `rotation/`, `contact/`) once stage 0 is on
`main`, since each moves files no other touches and leaves shims. Stage 3 is one agent.

## 7. Boundaries the move finds wrong, said plainly (rule 8)

1. Dual numbers were filed under gravitation. `engine/tier5_gravitation/calculus.py` was opened by Tier 5's potential,
   −∇φ, and has since been imported by Tier 10 (`wip/tier10`, `numbers.py` and `lagrangian.py`) and is planned for 11a
   and 13b. They are mathematics and move to `mathematics/dual.py` with `TIER = (5, "")`: the tier that opened them is
   kept. The package that holds them changes. No boundary between tiers moves.
2. Upward rounding was written twice. `engine/tier7_collision/rounding.py` (`up`, `mul_up`, `sum_up`) repeats what
   `quantity.py` does privately in `_up`, `_down`, `_product_up` and `_half_ulp`, because Tier 7 could not import Tier
   0's private names. After the move both are in `mathematics/`. Commit 5.1, `tier0: one upward rounding`, makes
   `arithmetic.py` import `rounding.py` and deletes its private copies, a re-opening of Tier 0 logged in
   `docs/notes/tier_notes/tier0.md`, with the bit-for-bit comparison of every radius before and after by the run
   comparison tool and by `tests/test_tier0_units_and_margins.py`'s seeded cases.
3. Exp and log were summed twice. `engine/tier13b_relativity/functions.py` sums exp, log and the hyperbolics with proven
   ranges, and Tier 9's plan (`docs/project/plans/archive/tier9.md`) brings exp for damping's envelope. Tier 10's
   `numbers.py` has float `exp` and `log` for its float run. After stage 1 they share `mathematics/series.py`. Commit
   5.2, `tier9: one exp and one log with proven ranges`, keeps the one with the tighter proven remainder (to be
   measured: both bound the remainder of a Taylor series after reduction, by `ln 2` in 13b's), and the other tier's
   notes log the re-opening.

A fourth finding is a non-finding worth recording: `World` is a container that steps bodies under a law and carries an
error model, and the brief lists it with the simulation. The plan agrees and moves it to `simulation/world.py`, since it
owns no law and no scheme once `physics/laws.py` and `mathematics/integrators.py` exist. Its assumptions A5.5 to A5.7
and A5.23 to A5.25 keep their ids and their tier.

## 8. When to do it, and the cost of doing it early

The owner's decision of 2026-10-12 (item 66) replaces the timing below: the restructuring is Phase R of
`tier15_onward.md`. It comes once the initial design has reached its limits for everything it can model, and it adds
a numerical backend (numpy and the libraries that pay) and the mathematical optimisations. The text below is kept as
the record of the earlier reasoning.


The coordinating session has decided the moment (`docs/project/plans/archive/next_session.md`, "The order", item 5): the
restructuring comes at the end, once Tiers 8 to 13b, the book and Tiers 14 and 15 are on `main`, and nothing before the
end is shaped toward it. Its estimate is 10 to 15 agent-hours, with the language and the platforms after it. This plan
takes that as given: stage 0 is the first week of the end phase, and the two moments below are kept as the reasoning
behind the decision and as the cost of changing it.

After Tier 13b's code lands on `main` (the recommendation). The agents of Tiers 8 to 13b work on `wip/` branches
that each touch engine files: `wip/tier11a` rewrites `quantity.py` (the ampere) and `vector.py` (the cross product
in space), `wip/tier9` touches `angles.py` and `body.py`, `wip/tier10` touches `calculus.py` and
`tier5_gravitation/assumptions.py`, `wip/tier8` touches `narrow.py`. Every one of those files moves in stage 1 or 2.
Git follows a rename when the moved file's content is close to the original's, but a branch that changes a file's
imports and body while `main` has moved it conflicts on every such file, and the agent must resolve the conflict in
a file whose path it does not know. With five branches in flight, that is five agents paying the cost, each
re-learning the layout mid-tier. After 13b lands, the move is one agent's work over two weeks with a merge freeze
(no agent merges to `main` while a stage is open; each stage ends green; agents rebase once at the end), and the
stage 0 commits can land now, since they touch no file a branch touches.

Earlier, now, in parallel with the tiers. The gain is that Tiers 11b to 13b are written straight into `physics/` and
`mathematics/`, with no shims to clean up for them. The cost is the conflicts above, borne by the agents, plus the cost
of every tier plan's file names (`docs/project/plans/tier*.md` name `engine/tier11a_charge/coulomb.py` and the like)
going stale while the agents read them. A middle path exists: land stage 0 now; move `mathematics/` only (stage 1) at
the first quiet moment after 11a lands, when `quantity.py` and `vector.py` have taken their last planned re-opening (the
ampere, the cross product in space; 13b's `MINKOWSKI` is a new name in `metric.py`, a small merge). Leave `physics/` for
after 13b. The plan recommends the middle path if the owner wants the mathematics engine early for the browser build
(`docs/project/plans/platforms.md`), and the plain "after 13b" otherwise.

## 9. Risks

| Risk | Where it bites | Mitigation |
|---|---|---|
| A registry path left stale | `tests/registry_checks.py` fails the build on a path that names no code | the move commit rewrites the paths it owns; `tools/assumptions_table.py --check` and the registry tests run in every move commit |
| The guide's cut code and line numbers | `tests/test_guide.py` compares the page on disk with a fresh build | rebuild in the same commit; `SOURCES` in `tools/build_guide.py` is the one place paths are named |
| The explainers' "Build it yourself" | `tests/test_simulation_presets.py` checks the block is the build function's own text, imports included | regenerate the blocks in commit 3.1 from the presets' source; decision 6 |
| Pickled or deep-copied state | `Quantity.__reduce__`, `Vector.__reduce__`, `Scene.copy` (deepcopy) carry class paths | no run is persisted on disk today; `Scene.copy` copies live objects; a saved run (platforms plan) saves the record and the readings as plain data |
| An import cycle between `mathematics.sensitivity` and `physics.laws` | `Sensitivity.step(method, law, ...)` takes the law as an argument | it already does; the type is duck-typed, so `mathematics/` never names `Law` |
| Performance | `Quantity` arithmetic is the hot path (HANDOVER, Speed) | a move changes no arithmetic; the run comparison tool times each preset too, and a slowdown beyond 2% blocks the stage |
| Walkthroughs and lessons quoting paths | prose, unchecked | `tools/code_map.py` rewrites the concept-to-code tables; a grep for `engine/` in `docs/` is the stage 3 checklist's last item |
| Agents' branches conflicting | section 8 | the merge freeze; stage 0 now; the middle path if the browser build is wanted early |
| The tier gate refusing a preset that reaches above its tier by accident | `test_every_preset_builds_within_its_declared_tier` | run first on today's presets: every Tier 7 preset calls `set_planet` (Tier 5) and `set_collisions("contact")` (Tier 7); a Tier 5 preset that calls `add_rigid_body` is mislabelled and the test says which |

## 10. Decisions for the owner

| Id | Decision | Recommendation |
|---|---|---|
| 1 | Package names: `mathematics/`, `physics/`, `simulation/` (with `viz/` and `tools/` as the interfaces) | Accept. They are the three cornerstones `README.md` already names. `maths/` or `calc/` save letters and lose the sentence. |
| 2 | When: at the end as `docs/project/plans/archive/next_session.md` decides, or the middle path (stage 0 now, `mathematics/` after 11a, `physics/` after 13b) | At the end, as decided, with stage 0 as the end phase's first week. The middle path only if the owner wants the browser build (`docs/project/plans/platforms.md`) before the tiers close. |
| 3 | The tier as a module constant `TIER` read by the test, or kept in directory names within each package (`physics/tier05_gravitation/`) | The constant. Directories by tier inside `physics/` would repeat today's shape and leave `mathematics/dual.py` with no home. |
| 4 | Tier 1's and Tier 13b's series in one `mathematics/series.py` with each function labelled, or two modules | One module, each function's docstring labelled with its tier, `TIER = (1, "")` for the module and `TIERS_IN_MODULE = {(1, ""), (13, "b")}` read by rule T2 so 13b's names are no leak in it. |
| 5 | Tier 10's float `Jet` beside Tier 5's `Dual` in one `mathematics/dual.py`, or `mathematics/jet.py` | One module: the two are one idea in two arithmetics, and `numbers.py` already treats them as one idea. |
| 6 | The explainers' "Build it yourself" blocks: regenerate from the presets' source in commit 3.1 (every explainer changes in one commit), or keep the old imports in the blocks under a shim kept for them alone | Regenerate: the block must be the build function's own text, and the shims should die. |
| 7 | The `World`: `simulation/world.py` (the brief's placement), or `physics/world.py` | `simulation/world.py`: it owns no law and no scheme after stage 1 and 2. |
| 8 | The scene's tier gate: a hard refusal (`TierError`) or a flag in the Laws table | A refusal. A lesson's scene that silently used a later tier's physics would teach the wrong thing; the sandbox shows the refusal's sentence with the assumption, as every refusal is shown (A0.39). |
| 9 | The merge freeze for stages 1 to 3 | Accept: two weeks, announced in `HANDOVER.md` (by the owner's session) before stage 1 starts. |
| 10 | Rewrite the tier plans' file names (`docs/project/plans/tier*.md`) at stage 3, or leave them as history with one line at the top of each pointing to the code map | One line at the top of each; the plans are history once their tiers are built. |

## 11. The layout as built (2026-11-15)

Phase R stage 1, done by `tools/split_layout.py` (owner item 135): a move of code, no change to what any
function computes. `tools/compare_runs.py` took every preset's readings after 20 steps before the move and after
it, and the two snapshots are equal bit for bit once the path strings of the old layout are rewritten as the
move rewrote them. Where this section and sections 2 to 6 differ, this section is what was built: modules keep
their own boundaries and names, so none of the merges of section 6 (`series.py` from two modules, `dual.py` from
two, `arithmetic.py` for `quantity.py`) has happened; `viz/` reads the simulation alone, and the architecture test holds it there.

`tools/` is the exception to section 2's rule that interfaces read `simulation/` alone: 53 of its files import the
engines directly, 279 import lines in all (141 of `physics`, 138 of `mathematics`), most of them the book's and the
guide's figure scripts (`tools/guide_figures.py` 41, `tools/book_figures/ch*.py` the rest), which draw a law's curve
from the law itself. Routing them through `simulation/` would add a facade per law read by the figures alone, a change
of code in a stage that changes none, so they stay as they are for stage 1 and no test holds `tools/` to the layering.
The rerouting is filed in HANDOVER section 8 for stage 2, where the figures move to `figures/`, the package the
architecture test already holds to `simulation/` and the standard library.

One row per old directory; the destinations count modules. `python tools/split_layout.py --table` prints every file.

| Old directory | Files | New homes (modules) |
|---|---|---|
| `engine/tier0_kinematics_scalar/` | 9 | `physics/assumptions/` 1; `physics/kinematics/` 4; `mathematics/` 3 |
| `engine/tier1_vectors/` | 14 | `mathematics/` 5; `physics/assumptions/` 1; `physics/kinematics/` 7 |
| `engine/tier2_dynamics/` | 7 | `physics/assumptions/` 1; `physics/dynamics/` 4; `mathematics/` 1 |
| `engine/tier3_energy/` | 5 | `physics/assumptions/` 1; `physics/energy/` 2; `mathematics/` 1 |
| `engine/tier4_momentum/` | 7 | `physics/assumptions/` 1; `physics/momentum/` 4; `mathematics/` 1 |
| `engine/tier5_gravitation/` | 14 | `physics/assumptions/` 1; `mathematics/` 4; `physics/gravitation/` 8; `simulation/` 1 |
| `engine/tier6_rotation/` | 12 | `physics/assumptions/` 1; `physics/rotation/` 9; `mathematics/` 1 |
| `engine/tier7_collision/` | 11 | `physics/assumptions/` 1; `physics/collision/` 8; `mathematics/` 1 |
| `engine/tier8_constraints/` | 14 | `physics/assumptions/` 1; `physics/constraints/` 10; `mathematics/` 2 |
| `engine/tier9_oscillation/` | 16 | `physics/oscillation/` 11; `physics/assumptions/` 1; `mathematics/` 3 |
| `engine/tier10_analytical/` | 22 | `physics/analytical/` 18; `physics/assumptions/` 1; `mathematics/` 2 |
| `engine/tier11a_charge/` | 13 | `physics/assumptions/` 1; `physics/electromagnetism/charge/` 9; `mathematics/` 2 |
| `engine/tier11b_induction/` | 13 | `physics/assumptions/` 1; `physics/electromagnetism/induction/` 11 |
| `engine/tier11c_fields_that_move/` | 13 | `physics/assumptions/` 1; `physics/electromagnetism/fields_that_move/` 11 |
| `engine/tier11d_optics/` | 16 | `physics/assumptions/` 1; `mathematics/` 2; `physics/electromagnetism/optics/` 12 |
| `engine/tier12_thermodynamics/` | 28 | `mathematics/` 5; `physics/assumptions/` 2; `physics/thermodynamics/` 20 |
| `engine/tier13a_continuum/` | 9 | `physics/continuum/` 7; `physics/assumptions/` 1 |
| `engine/tier13b_relativity/` | 11 | `physics/assumptions/` 1; `physics/relativity/special/` 7; `mathematics/` 2 |
| `engine/tier14a_waves_of_matter/` | 15 | `physics/assumptions/` 1; `mathematics/` 6; `physics/quantum/waves/` 7 |
| `engine/tier14b_atom/` | 13 | `physics/quantum/atom/` 11; `physics/assumptions/` 1 |
| `engine/tier14c_spin/` | 9 | `physics/assumptions/` 1; `physics/quantum/spin/` 7 |
| `engine/tier14d_statistics/` | 9 | `physics/assumptions/` 1; `physics/quantum/statistics/` 6; `mathematics/` 1 |
| `engine/tier14e_nuclei/` | 7 | `physics/quantum/nuclei/` 5; `physics/assumptions/` 1 |
| `engine/tier15a_clocks_in_gravity/` | 5 | `physics/assumptions/` 1; `physics/relativity/general/` 3 |
| `engine/tier15b_geodesics/` | 6 | `physics/assumptions/` 1; `physics/relativity/general/` 4 |
| `engine/tier15c_light/` | 5 | `physics/assumptions/` 1; `physics/relativity/general/` 3 |
| `engine/tier15d_waves/` | 5 | `physics/assumptions/` 1; `physics/relativity/general/` 3 |
| `engine/tier16a_relativistic/` | 5 | `physics/assumptions/` 1; `physics/quantum/relativistic/` 3 |
| `engine/tier16b_fine_structure/` | 5 | `physics/assumptions/` 1; `physics/quantum/fine_structure/` 3 |
| `engine/tier16c_thomas/` | 6 | `physics/assumptions/` 1; `physics/quantum/thomas/` 4 |
| `engine/tier17a_fields/` | 7 | `physics/assumptions/` 1; `mathematics/` 1; `physics/fields/` 4 |
| `engine/tier17b_qed/` | 8 | `physics/fields/qed/` 6; `physics/assumptions/` 1 |
| `engine/tier17c_lattice/` | 8 | `physics/assumptions/` 1; `mathematics/` 1; `physics/fields/monte_carlo/` 3; `physics/fields/lattice/` 2 |
| `engine/tier17d_standard_model/` | 10 | `physics/assumptions/` 1; `physics/fields/standard_model/` 8 |
| `engine/tier18a_cosmology/` | 7 | `physics/assumptions/` 1; `physics/cosmology/expansion/` 4; `mathematics/` 1 |
| `engine/tier18b_nucleosynthesis/` | 3 | `physics/assumptions/` 1; `physics/cosmology/nucleosynthesis/` 1 |
| `engine/tier18c_recombination/` | 4 | `physics/assumptions/` 1; `physics/cosmology/recombination/` 2 |
| `engine/tier18d_growth/` | 4 | `physics/assumptions/` 1; `physics/cosmology/growth/` 2 |
| `engine/tier19_stars/` | 7 | `physics/assumptions/` 1; `physics/stars/` 5 |

Calls that were not obvious, one line each:

- `mathematics/enforcement.py` (Tier 0's refusal check) sits in `mathematics/` because `quantity.py` imports it.
- Tier 10's `integrators.py` and `krawczyk.py` stay in `physics/analytical/`: each takes a Lagrangian system, so each imports `coordinates.py`; their separation from the system waits for stage 2.
- Tier 14a's `grid.py` stays in `physics/quantum/waves/` (it imports Planck's constant); Tier 16c's `groups.py` stays in `physics/quantum/thomas/` (it imports that tier's tolerance from its registry).
- The units of Tiers 2, 3, 4, 6 and 9 are only unit definitions and go to `mathematics/units_dynamics.py`,
  `units_energy.py`, `units_momentum.py`, `units_rotation.py`, `units_oscillation.py`. Every other tier's `units.py` and
  `constants.py` holds measured constants and stays in its physics package.
- Same-named mathematics modules keep the name for the lowest tier, and the others are named for what they hold (the
  review of 2026-11-15 renamed the builder's `_t<tier>` suffixes): `elliptic.py` (Tier 8, the mean and K),
  `elliptic_period.py` (Tier 9, the mean and the pendulum's period ratio), `elliptic_integrals.py` (Tier 11a, K(m) and
  E(m) with their slopes); `functions.py` (Tier 9, exp and log), `elementary.py` (Tier 11a, exp, log, atan, powers, sin
  and cos of any angle), `trigonometric.py` (Tier 11d, the circular functions and their inverses, Bessel's J),
  `hyperbolic.py` (Tier 13b, exp, log and the hyperbolic functions); `bessel.py` (Tier 17a, K_1), `bessel_i.py` (Tier
  17c, I_n). The four exp's are one function four times. Their merge is stage 2's. The two kinematics tiers' same-named
  modules are `line_*` (Tier 0) and `vector_*` (Tier 1).
- Tier 5's `integrators.py` is cut in two: `class World` to `simulation/world.py`, everything else (the law, its makers, the constants) to `physics/gravitation/laws.py`; `fields.py` imported the law lazily, which would have made physics import the simulation.
- Tier 17c's lattice Monte Carlo (`criticality.py`, `phi4.py`, `phi4_analysis.py`) is `physics/fields/monte_carlo/`, its gauge and Higgs modules `physics/fields/lattice/`; Tier 17a's modules sit directly in `physics/fields/`.
- The registries are `physics/assumptions/tier<label>.py` (Tier 12's second one `tier12_statistical.py`), each keeping its own `TIER` (a number or a label) and `LAYER`; `simulation/registry.py` reads the package, and the architecture test takes a registry's tier from its file name.
- The tiers' order is `physics/tiers.py` (`TIERS`, `tier_order`); `simulation/tiers.py` re-exports it and `viz/tiers.py` reads that, so `viz/` never imports `physics/`.
