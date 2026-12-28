# The language: design review (2026-12-25)

The owner wrote: "the syntax is confusing, the language does not feel rigorous at all". This review lists each
construct of the language, finds the duplicates, the constructs of one world and the names that do not agree, and
gives the decisions of the core redesign. The standard is `docs/language/specification.md`. The counts are the
programs that use a construct, in `worlds/` and `tests/language/corpus/` (948 programs).

## 1. Findings

F1. The meaning of the language lived in code alone, with no formal definition. The old specification described 18 statements and
pointed to a table of 141 kinds for the rest. No rule had a number, and no typing rule was written. An error gave a
code and no rule.

F2. One thing was said two ways:

| Construct A | Construct B | The common thing |
|---|---|---|
| `body` with `x`, `v`, `a` | `particle` with `place`, `velocity` | the place and the velocity of a point at t = 0 |
| `path`, `curve`, `rocket`, `static` with `x`, `v`, `a` | `particle`, `anchor` with `place` | the same |
| `particle` with `place_by` | `particle` with `place` | the place of the point; `place_by` was the place for all t |
| `lagrangian` (the 5 uses in the programs were kinetic terms) | the kinetic term that `mass` gives | a term T of L |
| `body` / `omega`, `body_in_space` / `omega` | `wave_function` / `omega` | one word for an angular velocity (rad/s) and for an angular frequency of a trap (1/s) |
| `moving_charge` | `driven_charge` | both make `add_driven_charge`; `driven_charge` has no program |
| `potential NAME E` (no `=`) | `let NAME = E`, `constraint NAME L = R` | a definition was written with and without `=` |
| `speed_of_light`, `hbar`, `fine_structure_constant` | `bend ASSUMPTION value` | a changed constant of nature is a bend of our universe |
| `reverse_gas`, `reverse_ring` | - | one act (reverse the velocities at t) on two kinds |
| `heat_bath` (Tier 3) | `subsystem` (Tier 10) | a lumped body that takes heat |

F3. Constructs of one world (one program or none). 41 kinds have one program or none: `curve`, `iterations`,
`rest_age`, `drive`, `charge_magnetism`, `share_charge`, `point_charge`, `magnet`, `bar_on_rails`, `lenz_sign`,
`drive_ring`, `beam`, `prism`, `hot_road`, `fermat_path`, `slit`, `double_slit`, `disc`, `gap`, `plates`, `film_wedge`,
`newtons_rings`, `coating`, `wake_charge`, `einstein_pairs`, `reverse_gas`, `reverse_ring`, `ramp_spin_field`,
`gravity_at_light_speed`, `event`, `hbar`, `spin_beam`, `spin_pairs`, `fine_structure_constant`, `atom`, `subsystem`;
and with no program: `rope`, `error_frame`, `string`, `pluck`, `system`, `twin`, `phase_cloud`, `section`,
`driven_charge`, `lagrangian` (its programs now say `kinetic`). Most are apparatus of Tier 11d and ensembles of Tier 12:
each is one experiment that the engine models as a whole.

F4. Names that do not agree:

| Name | Problem |
|---|---|
| `x`, `v`, `a` as lines | a symbol of a reading used as the word of initial data; `place`, `velocity` elsewhere |
| `place_by` | a suffix for "for all t"; no other line has it |
| `wave_plane` | "plane wave" is a different object (e^{ik·x}); the kind is ψ on a plane |
| `plane_packet`, `plane_wall` | a prefix where the line form is `packet` and the shape `barrier` |
| `charged_wire` | beside `wire` (a line current), the word does not say that it is a lattice of point charges |
| `test_charge`, `point_charge`, `moving_charge`, `wake_charge`, `charge` | five words for a point that carries a charge, in five engines |
| `contact_spring` / `dashpot` take `body` and `second` | `spring`, `pair` and `friction` take `first` and `second` |
| `gm` | an abbreviated symbol where the language uses English words |

F5. Inconsistent forms: a term was `potential NAME EXPR`; a constraint was `constraint NAME L = R`; a let was
`let NAME = E`. The reader could not tell a definition from a value.

## 2. The core

The core has seven kinds of statement. Each has a numbered rule with its syntax, its typing rule, its static checks and
its translation into the action IR (specification, section 6):

| Core | Statements | Rule |
|---|---|---|
| structure | `tier`, `let`, `param`, `include` | 6.1 |
| system | `KIND name` and a block of lines: point, rigid body, coordinate, fixed point, field on a domain, ensemble, apparatus | 6.2 |
| action | `kinetic`, `interaction`, `potential`, `constraint`, `dissipation`, `hamiltonian` | 6.3 |
| initial data | `WORD value` (at t = 0), `WORD = expr` (for all t) | 6.4 |
| theory | `theory`, `bend`, `model error`, `laws` | 6.5 |
| observations | `watch`, `stop`, `ask`, `evidence`, `compare` | 6.6 |
| presentation | `film`, `shot`, `caption`, `still` and the view lines | 6.7 |

The dimension algebra is ℤ⁷ × ℤ (the SI base exponents and the angle). The checker infers the type of each expression
bottom up (rules 5.1 to 5.4). A term is classified by its degree in the velocities (rule 6.3.3): degree 2 is
`kinetic`, degree 0 is `potential`, any other is `interaction`. Thus each term has one way to be written, and the
checker refuses the others (E451).

## 3. Decisions (item 94)

D1. One spelling convention. A word of the language is a lowercase English word or words joined by `_`. A symbol (`x`,
`v`, `a`, `p`) names a reading of the run (`Ball.x`, `Ball.v.y`) and does not stand as a line of initial data. Done for `x`, `v`, `a`,
`omega` (annex A of the specification).

D2. `=` means "defined for all t". `WORD value` means "the value at t = 0", or a constant. Thus `place (1 m, 0 m)` is
the start and `place = (1 m * sin(theta), -1 m * cos(theta))` is the holonomic map r(q). `place_by` is gone. Every term
is `TERM NAME = expr`.

D3. `lagrangian` is split by rule 6.3.3 into `kinetic` and `interaction`. The 5 terms of the programs are of degree 2
and are `kinetic`. The magnetic term q A·v of the table's example is of degree 1 and is `interaction`. An interaction
between two systems has no word of its own: it is a `potential` or an `interaction` by its degree.

D4. The keys of the engine stay in the kind table (`constructs/*.toml`), since the Scene's parameters have those names
and 30 modules read them. A table of words (`tables/spelling.toml`) maps each word of the language to its key; the
parser gives the key to the later stages. A key that a program writes is refused (E226, rule A.3). Reason: the change
of the surface does not touch the lowering, so each run stays equal by construction.

D5. Renamed kinds: `charged_wire` is `lattice_wire`; `wave_plane` is `wave_function_2d`; `plane_packet` is `packet_2d`;
`plane_wall` is `barrier_2d`. The suffix `_2d` names the domain; the line is the default. Reason: a merge of
`wave_function` and `wave_plane` into one kind needs a slot type that depends on the domain (a length on a line, two on
a plane); the kind table has one type for each slot.

D6. Each error names its rule: `error E451: ... (rule 6.3.3).` `codes.toml` holds the rule of each of the 104 codes,
and the JSON form has the field `rule`.

D7. The kinds of the classes field, ensemble and apparatus stay primitives of the library (rule 7.3), with a model of
the engine as their translation. Reason: the action IR has no terms yet for a field on a grid, a statistical ensemble
or a ray model. Each becomes a derived form when the IR gets the term. The ideal parts (18 parts) are the derived forms
of today (`worlds/parts/ideal/`).

D8. Done in the second pass (D12 to D15), except one item: `contact_spring` and `dashpot` keep `body` in place of
`first`. Reason: the forms put the slot in the phrase (`on <body> [ and <second> ]`); a rename changes the forms and 14
programs, and gives no change of meaning.

## 4. Migration and check

`python tools/migrate.py --core` rewrote 927 programs and table examples, 33 test files and 10 language pages. Each of
the 948 programs lowers to the same Scene calls after the migration as before it: the forms (calls, arguments bit for
bit, watches, questions, film) are equal for 948 of 948. `tools/language_parity.py --short` compares the calls of each
preset with its program, by tier.

## 5. One program, before and after

Before (`worlds/tier1/MONKEY_AND_HUNTER.scene`, the first pass): the world is given its answer, the fall.

```
model error "the uniform field over the flight" uniform_field_model_error(15.1 m, earth) by "first omitted term" from "..."
body Dart
  place (0.0 m, 0.0 m)
  velocity (20.0 m/s, 10.0 m/s)
  acceleration (0.0 m/s^2, -surface_pull(earth))
```

After (the second pass): the world states its law, a mass on the Earth, and the solver computes the fall. The uniform
field is no longer a limit of the run, so its model error is gone.

```
planet earth

body Dart
  place (0.0 m, 0.0 m)
  velocity (20.0 m/s, 10.0 m/s)
  mass 1.0 kg
```

## 6. Aim at the general solver (GOAL.md, 2026-12-25)

D9. The laws are the default. A world written with `body` (in a world of laws), `coordinate`, `anchor` and the terms of rule 6.3 goes to
the action IR and its Euler-Lagrange equations: the general path of today. The named kinds, `body` with `force` rows,
`theory newtonian | special | adaptive` and the ideal parts are the granular layer: a program chooses them, and each
names its limit (rule 7.4). The compiler never puts a named kind or a theory in place of the laws (rule 1.2a).

D10. The grammar is ready for the solver lane: `density`, `equation` and `euclidean` are rows of the table now, refused
with E224 until their lowering is built (annex C). Thus no named kind is read in their place. `theory` with no value
will name the solver (C.3).

D11. The calculator world (one body at rest, figures in closed form) and the action stated as text (A11.23, A12.4) are
withdrawn. The language has no construct for them. Their code is outside the language rows
(`simulation/language/principles.py`, `CALCULATOR_TIERS`; `principles_late.py`, `ACTIONS`); the solver lane replaces
them as each tier runs from its laws.

The kinds that exist only as named rows, and the law that writes each one (rule 7.4):

| Kinds | The law that writes them | Row |
|---|---|---|
| `body` with `force`, `pair`, `spring`, `torque`, `friction`, `joint`, `pulley`, `rope`, `chain`, `slinky`, `contact_spring`, `dashpot` | the action of points and rigid bodies with their potentials, constraints and Rayleigh functions | `particle`, `potential`, `constraint`, `dissipation` (built) |
| `planet`, `gravity`, `gravitation` | the potential −G M m / r; the metric in the matter action | `potential` (built); `density` of the metric (annex C) |
| `point_charge`, `shell`, `wire`, `loop`, `magnet`, `monopole`, `electric_field`, `magnetic_field`, `test_charge`, `lattice_wire`, `moving_charge`, `field_grid`, `field_source`, `probe` | the Maxwell density with its charged matter, both ways | `density` (annex C) |
| `ring`, `copper_tube`, `bar_on_rails`, `carry_magnet`, `drive_ring` | Maxwell with Ohm's law in the conductor | `density`, `equation` |
| `optical_table`, `ray`, `beam`, `lens`, `mirror`, `prism`, `slab`, `drop`, `hot_road`, `fermat_path`, `wave_bench` and its kinds | the Maxwell density in a medium; rays as its eikonal limit | `density` |
| `wave_function`, `wave_function_2d`, `packet`, `packet_2d`, `barrier_2d`, `atom` | the Schrodinger or Dirac density with its potential | `density` |
| `gas`, `brownian_grains`, `einstein_pairs`, `heat_engine`, `szilard_engine`, `van_der_waals` | the action of N particles with their walls; a Langevin equation | `particle`, `potential`, `equation` |
| `spin_lattice`, `kac_ring`, `urns`, `einstein_solids` | a Euclidean action or a master equation | `euclidean`, `equation` |
| `dye_grid`, `flow` | the advection-diffusion and the Navier-Stokes equations | `equation` |
| `spin_beam`, `spin_pairs`, `ghz_triples` | the state and its measurement (the Born rule) | `equation` |
| `heat_bath`, `subsystem` | a lumped body, dU = P dt | `equation` |

## 7. The second pass (2026-12-25)

D12. One word for each thing. Decisions:

| Item | Decision | Reason |
|---|---|---|
| `body` and `particle` | one word, `body`; the parser gives the key `particle` in a world of laws, else `body` (rule 6.2.2a) | both are points (rule 6.2.2) and both go to the action IR (`action.from_form` for a body, `action.rows` for a particle); the key keeps each lowering bit for bit |
| `test_charge`, `point_charge`, `moving_charge`, `wake_charge`, a body's `charge` | one word, `body` or `anchor` with a `charge` line; the one-way limit is a line: `sources off` (a test charge), `motion` or `path` (a given path), `on BENCH` (the bench's wake); a charged `anchor` is a fixed charge | a one-way coupling is a labelled limit of the two-way law (GOAL.md, principle 3); the line names it |
| `speed_of_light`, `hbar`, `fine_structure_constant` | `bend A13.25 V`, `bend A14a.20 V`, `bend A16b.4 V` (annex A.4) | a changed constant is a bend of our universe; the parser reads the bend as the constant's row, so the Scene call is the same |
| `system`, `twin`, `phase_cloud`, `section`, `driven_charge` | removed | no program used them; the twelve named systems are the programs of `worlds/action/catalog/`, included as parts; a twin is a second start, a cloud N starts, a section a watch |

Check: `python tools/migrate.py --core` rewrote 69 programs, 7 table files, 4 language pages and 6 test files. The forms
of the 1151 programs (calls, arguments, watches, questions, film) are equal before and after, 1151 of 1151.

D13. Laws by default; prescribed motion stays a general row (rule 6.4.4, corrected by owner note 178 on 2026-12-26).
A world that models nature states its law: a mass in the planet's field, a force, a term. A prescribed acceleration,
place or path, and a start in the middle of a motion (rule 6.4.5), are general rows of the solver path, labelled as
prescribed: a force per unit mass, a rheonomic constraint, a driven coordinate. They are not an opt-in layer and the
checker does not refuse them. The first draft of this pass had a gate, `kinematics on` with E452; note 178 withdrew
it, and the gate is removed from the code, the tables and the 105 programs. `BALL_DROP` states the law, and its twin
`worlds/tier1/BALL_DROP_PRESCRIBED.scene` prescribes the surface pull. The audit of every program with an acceleration
line or an accelerate row (272 programs in `worlds/`, `tests/language/` and `docs/`):

| Action | Programs (a name in `worlds/` and in the corpus counts once) |
|---|---|
| rewritten to the law: a mass on `planet earth`; the model errors of the uniform field and of its turning removed (28) | CLIFF_LAUNCH, COMPLEMENTARY_ANGLES, FLAT_CROSS_PRODUCT, GALILEOS_CANNON_ON_THE_TOWER, KICK_TO_THE_SIDE, LAUNCH_45, LONG_SHOT, MONKEY_AND_HUNTER, PROJECTILE_IN_COMPONENTS, ROLLED_OFF_A_TABLE, SAME_UPWARD_SPEED, SEMI_PARABOLA, THROWN_AT_A_WALL, VERTICAL_THROW_APEX; the tutorial's 03, 04, 05, 07 and 08 launches |
| zero acceleration removed: a free body, the law of inertia (88) | the free bodies of Tiers 0 and 1 (CRUISING, CHASE_AT_EQUAL_SPEEDS, RIVER_CROSSING, ...); the marker bodies of the calculator worlds of Tiers 13b to 19 (BALMER_LINES, ORBITAL_1S, ...), whose law waits for the solver (`general_solver_rework.md`, 2a) |
| kept prescribed: one axis holds no planet's pull (A2.17) (19) | DROPPED_AND_THROWN, HALVING_THE_STEP, LEDGE_THROW, ODD_NUMBERS, THROWN_UP, TIMES_SQUARED, TIME_RUN_BACKWARDS, `parts/launch`; the tutorial's 03, 04 and 06 throws |
| kept prescribed: an acceleration given outright (41) | BRAKING_CAR, CANNON_PUSH, CAR_FROM_REST, CHASE, CHASE_ON_A_MOVING_DECK, EULER_ERROR_GROWS, FIRED_BACKWARDS_FROM_A_TRAIN, GALILEOS_FOLIO_107V, GALILEOS_INCLINED_PLANE, MR_TOMPKINS_TOWN, ONE_BALL_TWO_TRAINS, ONE_G_FOR_A_YEAR, RANGE_BY_ITS_INPUT, RANGE_IN_MOTION, SHIP_THAT_FLUTTERS, SLANTED_ACCELERATION, SPEED_PROPORTIONAL_TO_DISTANCE, TORTOISE_SPEEDS_UP; the tutorial's error programs and `03_two_ways_to_fall` (a told body beside a pulled one) |
| kept prescribed: a scheduled push adds to the given acceleration (item 58) (6) | ADDED_ACCELERATION, AIR_PREVIEW, ROCKET, SIDEWAYS_BURN, TRIP, TWIN_PARADOX |
| kept prescribed: a path given in time (6) | GALILEOS_CHORDS, HUYGENS_CENTRIFUGA, HUYGENS_THEOREMS_ON_CIRCLES, PROJECTILE_DECOMPOSED, STONE_FROM_THE_MAST, YBC_7289_DIAGONAL |
| kept prescribed: a body held at rest beside falling ones (2) | BALL_FROM_A_MOVING_CART, CATCH_ON_A_TRAIN |
| kept prescribed: the bent law A1.5 couples the axes of a given acceleration; with a mass the bend does not act (1) | A_WORLD_WHERE_THE_AXES_TALK |
| kept prescribed: bodies on three planets in one world (1) | ONE_MEETING_ON_THREE_WORLDS |

A kept program carries a comment that names its prescription and the reason, such as `# A prescribed acceleration
(A0.14): one axis holds no planet's pull (A2.17).` The bend A1.5 does not act on a body with a mass, and nothing
refuses it: an engine defect for the solver lane (a bent assumption must act or be refused on its line).

Other places where a world states an answer directly without a law, and their state:

| Place | State |
|---|---|
| the calculator worlds of Tiers 14b, 14d, 14e, 16a to 19: a marker body, figures in closed form | their report code is deleted (`principles.UNSOLVED_TIERS`); the law of each is a work item of the solver (`general_solver_rework.md`, 2a) |
| a charge on a given path (`motion`, `path`), a test charge (`sources off`) | a one-way limit, named by its line (D12) |
| a `path` or `curve` (Tier 1) | a prescribed motion, a driven coordinate (rule 6.4.4) |
| a `rate` body, v = k x (A0.45) | a law taken as given, a rate law with its own assumption |
| the 18 ideal parts | each names its idealization and its resolved form (rule 7.2) |

D14. The library parts (rule 7.3). A named kind of the classes field, ensemble and apparatus becomes a part written in
core rows where the core rows can write it. The state of each:

| Kinds | Part from core rows | What it waits for |
|---|---|---|
| the twelve named systems (pendulum, double and triple pendulum, spring pendulum, the beads, central power, thrown ball, Foucault, eastward fall, Sun and Jupiter) | done: `worlds/action/catalog/` | - |
| `spring`, `rope`, `chain`, `pulley`, `rod`, `box`, `incline`, `atwood` | done: the 18 ideal parts, `worlds/parts/ideal/` | - |
| `heat_bath` | `subsystem` with `capacity` and `temperature` | nothing; the Tier 3 programs keep `heat_bath` until a parity run shows the two agree |
| `gas`, `brownian_grains`, `einstein_pairs`, `string`, `slinky`, `lattice_wire` | N bodies with their potentials and unilateral constraints | a form for N members (an index over a list); the core has none. Decision: the solver lane's `density` row writes the continuum forms first; a list form waits for its first program |
| `heat_engine`, `szilard_engine`, `van_der_waals` | bodies, walls and a subsystem | the list form above, and `equation` for the thermal walls |
| `spin_lattice`, `kac_ring`, `urns`, `einstein_solids` | - | `euclidean` (a sampled action) or `equation` (a master equation) |
| `field_grid`, `field_source`, `probe`, `electric_field`, `magnetic_field`, `magnet`, `monopole`, `wire`, `loop`, `shell` | - | `density` of Maxwell with its charged matter, both ways |
| `ring`, `copper_tube`, `bar_on_rails`, `carry_magnet`, `drive_ring` | - | `density` of Maxwell and `equation` of Ohm's law in the conductor |
| `optical_table`, `ray`, `beam`, `lens`, `mirror`, `prism`, `slab`, `drop`, `hot_road`, `fermat_path`, `wave_bench` and its kinds | - | `density` of Maxwell in a medium; a ray is its eikonal limit |
| `wave_function`, `wave_function_2d`, `packet`, `packet_2d`, `barrier_2d`, `atom` | - | `density` of Schrodinger or Dirac |
| `dye_grid`, `flow` | - | `equation` of advection-diffusion and of Navier-Stokes |
| `spin_beam`, `spin_pairs`, `ghz_triples` | - | `equation` of the state and the Born rule |

D15. The calculator-world code is deleted: `CALCULATOR_TIERS` (`principles.py`) and `principles_late.py` (`ACTIONS` and
the edge calculators that imported preset modules). The report of those tiers says that the solver does not run their
law yet. `general_solver_rework.md`, section 2a, lists the law of each tier.
