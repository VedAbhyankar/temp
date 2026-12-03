# The language cutover record: the parity run of Tiers 0 and 1

Since the switch (B39) the new compiler is `simulation/language/` and the command line `tools/world.py`: a path below that names `simulation/language_next/` or `world_next.py` is the same file under its new name, and the old writer (`simulation/language/program.py`) is deleted.

The parity run of language_spec.md Q6 (B35) over every Tier 0 and Tier 1 preset. Each program is
`tests/language/corpus/tierT/KEY.scene` (copied to `worlds/tierT/`), regenerated in B40a from the presets of the merged
branch `language/cutover`, which holds the language switch (B39) and Stop 1 (`stop01/integration`). Commands:
`tools/language_parity.py --tier 0 --out logs/parity_b40_t0` and `--tier 1 --out logs/parity_b40_t1`, detached through
`tools/queue_run.py`. The logs are not committed.

## What is compared

1. The calls: the preset's build on `tools/scene_recorder.py` against the lowered form's calls, each bound to its
   parameters with the defaults applied. A quantity is compared by value, both ends (`float.hex`) and dimension; a
   vector by component; a built path by its builder's parts, bit for bit; a reference by the declaring body's name.
   Calls that leave a fresh Scene's state as it was are dropped (S36).
2. The readings: both Scenes are stepped 20 steps and `readings.snapshot` is compared as JSON. A scene with a stop is
   then run to it, and each watch's events and each body's final state are compared bit for bit.
3. The runs decide (the coordinator's ruling of 2026-12-01): both sides always run. The calls are compared too, and
   their first difference is reported beside the run's verdict.

Verdicts: `equal`; `equal (order)`; `equal run, calls differ`; `readings differ`.

## Counts

| Tier | presets | equal | equal (order) | equal run, calls differ | readings differ |
|---|---|---|---|---|---|
| 0, language/b38 (before the merge) | 29 | 13 | 10 | 6 | 0 |
| 0, language/cutover (B40a) | 42 | 24 | 12 | 6 | 0 |
| 1, language/b38 (before the merge) | 40 | 30 | 8 | 1 | 1 |
| 1, language/cutover (B40a) | 52 | 40 | 12 | 0 | 0 |
| 1, the cutover (B41: annotations, causes, evidence lines; the build functions deleted) | 52 | 40 | 12 | 0 | 0 |

Every run of Tiers 0 and 1 is bit-equal: every readings comparison and every run to the stop agrees on all 94 presets.

## What B40a changed

- The merge: `language/b39-switch` with `stop01/integration`. Stop 1 adds 13 presets of Tier 0 and 12 of Tier 1 to the 29 and 40 of B38; three of them
  (TIMED_FINISH, TORTOISE_SPEEDS_UP, ZENO_SPEED_RATIOS) had no program before.
  `Preset.no_evidence` (Stop 1) and `Preset.from_record` (the switch) both stand in `simulation/presets/preset.py`.
- The corpus and `worlds/` of Tiers 0 and 1 were regenerated from the merged presets by the migration's steps (the
  recording writer, then rules M3 and note 161's one-token words) and printed by the new printer's value writer. The
  presets of B38 give the same programs as before. The 25 programs that changed are the Stop 1 presets (13 of Tier 0, 12 of Tier 1); B38's
  corpus held ten and twelve of them as stale hand text in the old dialect with `+-`, and three had no program.
- A range that crosses zero cannot be written as `V (LOW to HIGH)`, since the ends take no sign. A symmetric one
  (RANGE_IN_MOTION, RANGE_BY_ITS_INPUT) is written `0.0 m +- H`, with the fewest places of H that read back to the
  preset's ends; one that is not (the x component of NORMS_AROUND_THE_CIRCLE's heading 90, a range of about 1e-14 either
  side of zero) is written by its vector's `polar(...)` call, which reads back to the same ends.
- The degree literal (S19, language_spec.md section 12.5, B40a): `45 deg` evaluates by `mathematics.angles.degrees`
  applied to 45, as the presets compute it. It read one ulp wider on each end before, as 45 times the enclosure of
  pi/180. LAUNCH_45's angle is written `45 deg` again (it was written in radians in B39), and its parity stays `equal`.
- The three hand examples keep their text: BALL_DROP, LAUNCH_45 and PROJECTILE_IN_COMPONENTS (`worlds/examples/`, M1).
  Stop 1's evidence rows and `no_evidence` reasons are not program lines yet (B40b).

## The cutover of Tier 1 (B41)

`CUT_OVER = ("0", "1")` (`simulation/presets/__init__.py`): each of the 52 presets of Tier 1 is built by `Preset.from_program`
over `worlds/tier1/KEY.scene`, and its Python build function is deleted. `tests/test_architecture.py` refuses a Tier 1
build function. The gate ran `tools/language_parity.py --tier 1` on the Python presets of the commit before the
deletion, against the programs as they stand: all 52 are bit-equal in their runs and in their evidence rows (40 equal, 12
equal (order), the same twelve as in B40a: the lowering's order stands). The fields of each preset (name, description,
focus, view, strobe, steps, tier, shows, no_evidence, stacked, saved, whether it has evidence, its explainer) are equal
before and after, preset by preset.

What the programs gained over B40a's:

- The annotations of each preset: `description`, `follow`, `view`, `show`, `strobe`, `steps`, `no_evidence`. No preset of
  Tier 1 has `stacked` or `saved`.
- The ends of decimal literals dropped (`step 0.001 s`, `x 9.8 m`), each drop checked to leave the lowered form equal.
- Causes written where the language states them: `uniform_field_model_error(H m, earth)` for the model error of the
  uniform field (21 lines), `polar(S m/s, A deg)` for a velocity given as a speed and an angle, `polar(sqrt(R m *
  surface_pull(earth)), 45 deg)` for the long shot, `polar(surface_pull(earth) * cos(30 deg), -60 deg)` for a chord's
  acceleration, and `1.19 m +- 0.005 m` for the air preview's quoted figure. Each is checked to give the same lowered form.
- The evidence of YBC_7289_DIAGONAL as two `evidence` lines (`norm((1, 1))` and `norm((30, 30))` against the record of
  YBC 7289).

Evidence functions kept as Python, found by the key in `simulation/presets/evidence_kept.py`:

| Preset | Function | Reason |
|---|---|---|
| MOON_CENTRIPETAL | `tier1_curvilinear._moon_inverse_square_evidence` | its prediction and the model errors of its two rows come from `lunar_orbit` (`surface_pull_scaled`, `inverse_square_terms`, `corrected_terms`, `quadrature`), none a row of the function table |
| MOON_CENTRIPETAL_AS_NEWTON | `tier1_curvilinear._newton_moon_evidence` | its prediction works `newton_distance()` and `newton_period()`, which the table has no row for |
| HUYGENS_CENTRIFUGA | `tier1_curvilinear._huygens_fall_evidence` | `HUYGENS_FALL` is a printed figure with no sigma and no record of a dataset, so `dataset KEY "label"` cannot name it |
| GALILEOS_FOLIO_116V_FLIGHTS | `tier1_folio._flight_evidence` | each of its ten rows builds a model error at the run from the difference of two landings, and takes the rolling factor of Tier 6's `Ball.inertia` |

Values still in the ends form (the number with its range written as `V (LOW to HIGH)`), 72 in 25 programs after the cutover:

- The model error of the field's turning, `turning_model_error(d, planet)`: 20 lines in 18 programs (the flights, the chords, the cannon, the long shots). The function has no row of the function table.
- GALILEOS_FOLIO_116V_FLIGHTS: the 10 launch speeds and the table's heights, from `sqrt(2 g h / (1 + k))` with the ball's rolling factor.
- GALILEOS_CANNON_ON_THE_TOWER: the four speeds, from the braccio and the fall's time.
- HUYGENS_CENTRIFUGA: the circle's rate and the faller's acceleration, from `HUYGENS_FALL`.
- The two Moon programs and NEWTONS_POLYGON: the radius, rate and period, from the records of `moon_test` and `lunar_orbit`
  (a record without a σ enters no quantity slot, E713).
- KICK_TO_THE_SIDE: the two velocities, from `spherical(...)`, which has no row of the function table.
- A_WORLD_WHERE_THE_AXES_TALK: the speed `20 m/s * 0.5 ** 0.5` of the preset, a bare float's square root that the language's `sqrt` does not reproduce bit for bit.
- S_BEND: the wavenumber pi / 100 per metre.

The call order: the twelve presets of "equal (order)" keep the lowering's order (M15); their readings are bit-equal.

## Remaining causes

- O1: the preset makes its calls in another order than the lowering; each row of the form equals one of the preset.
- O2, a model error written before its body (TIMES_SQUARED, GALILEOS_INCLINED_PLANE), lowered after the bodies.
- O3, a clock register (PATRIOT_CLOCK, CLOCK_THAT_ROUNDS, CLOCK_WITHOUT_A_LEAST_COUNT): the row calls
  `set_clock_register` in a settings phase.
- O4, CRUISING_SWEEP: the preset interleaves each body with its watch; the lowering makes the bodies, then the watches.
- Bends: a bend's value is written bare, since the phrase takes `NUMBER UNIT` only (`stance.py`, E504). A bent value's
  ends are a named cause (A0.2 in ZENO_ON_A_LATTICE and CRUISING_ON_A_LATTICE; A1.5 in A_WORLD_WHERE_THE_AXES_TALK).

## Each preset

| Preset | Tier | Verdict | Cause |
|---|---|---|---|
| BALL_DROP | 0 | equal (order) | O1 (calls in another order with equal rows; the lowering order stands) |
| CAR_FROM_REST | 0 | equal |  |
| HALVING_THE_STEP | 0 | equal (order) | O1 (calls in another order with equal rows; the lowering order stands) |
| EULER_ERROR_GROWS | 0 | equal |  |
| TIMES_SQUARED | 0 | equal run, calls differ | O2 (a model error is written before its body; the lowering carries it after the bodies) |
| ODD_NUMBERS | 0 | equal (order) | O1 (calls in another order with equal rows; the lowering order stands) |
| THROWN_UP | 0 | equal (order) | O1 (calls in another order with equal rows; the lowering order stands) |
| LEDGE_THROW | 0 | equal (order) | O1 (calls in another order with equal rows; the lowering order stands) |
| BRAKING_CAR | 0 | equal |  |
| CRUISING | 0 | equal |  |
| CHASE | 0 | equal |  |
| HEAD_ON | 0 | equal |  |
| DROPPED_AND_THROWN | 0 | equal (order) | O1 (calls in another order with equal rows; the lowering order stands) |
| ROCKET | 0 | equal (order) | O1 (calls in another order with equal rows; the lowering order stands) |
| TRIP | 0 | equal |  |
| ADDED_ACCELERATION | 0 | equal (order) | O1 (calls in another order with equal rows; the lowering order stands) |
| ACHILLES_AND_THE_TORTOISE | 0 | equal |  |
| CHASE_ON_A_MOVING_DECK | 0 | equal |  |
| ONE_MEETING_ON_THREE_WORLDS | 0 | equal (order) | O1 (calls in another order with equal rows; the lowering order stands) |
| PATRIOT_CLOCK | 0 | equal run, calls differ | O3 (the clock row calls set_clock_register in a settings phase; the preset calls it after its bodies) |
| GALILEOS_FOLIO_107V | 0 | equal |  |
| SPEED_PROPORTIONAL_TO_DISTANCE | 0 | equal |  |
| GALILEOS_INCLINED_PLANE | 0 | equal run, calls differ | O2 (a model error is written before its body; the lowering carries it after the bodies) |
| CRUISING_SWEEP | 0 | equal run, calls differ | O4 (the preset makes each body's watch before the next body; the lowering makes the bodies, then the watches) |
| TWO_CARS_THAT_MAY_HAVE_MET | 0 | equal |  |
| MEETING_OF_RANGES | 0 | equal |  |
| CHASE_AT_EQUAL_SPEEDS | 0 | equal |  |
| RANGE_IN_MOTION | 0 | equal |  |
| GALILEOS_TRUNCATED_ROOTS | 0 | equal |  |
| RANGE_BY_ITS_INPUT | 0 | equal |  |
| GALILEOS_SHIP_CABIN | 0 | equal |  |
| DECK_SPEED_SWEEP | 0 | equal |  |
| SHIP_THAT_FLUTTERS | 0 | equal |  |
| ZENO_SPEED_RATIOS | 0 | equal (order) | O1 (calls in another order with equal rows; the lowering order stands) |
| TORTOISE_SPEEDS_UP | 0 | equal |  |
| TIMED_FINISH | 0 | equal |  |
| CRUISING_ON_A_LATTICE | 0 | equal (order) | O1 (calls in another order with equal rows; the lowering order stands) |
| ZENO_ON_A_LATTICE | 0 | equal (order) | O1 (calls in another order with equal rows; the lowering order stands) |
| TIME_RUN_BACKWARDS | 0 | equal |  |
| CLOCK_THAT_ROUNDS | 0 | equal run, calls differ | O3 (the clock row calls set_clock_register in a settings phase; the preset calls it after its bodies) |
| CLOCK_WITHOUT_A_LEAST_COUNT | 0 | equal run, calls differ | O3 (the clock row calls set_clock_register in a settings phase; the preset calls it after its bodies) |
| RANGES_THAT_MISS | 0 | equal |  |
| LAUNCH_45 | 1 | equal |  |
| PROJECTILE_IN_COMPONENTS | 1 | equal |  |
| SAME_UPWARD_SPEED | 1 | equal (order) | O1 (calls in another order with equal rows; the lowering order stands) |
| COMPLEMENTARY_ANGLES | 1 | equal (order) | O1 (calls in another order with equal rows; the lowering order stands) |
| ROLLED_OFF_A_TABLE | 1 | equal (order) | O1 (calls in another order with equal rows; the lowering order stands) |
| SEMI_PARABOLA | 1 | equal |  |
| MONKEY_AND_HUNTER | 1 | equal |  |
| CLIFF_LAUNCH | 1 | equal |  |
| KICK_TO_THE_SIDE | 1 | equal (order) | O1 (calls in another order with equal rows; the lowering order stands) |
| RIVER_CROSSING | 1 | equal |  |
| RAIN_AND_CAR | 1 | equal |  |
| SIDEWAYS_BURN | 1 | equal |  |
| GALILEOS_CHORDS | 1 | equal (order) | O1 (calls in another order with equal rows; the lowering order stands) |
| SLANTED_ACCELERATION | 1 | equal |  |
| THROWN_AT_A_WALL | 1 | equal |  |
| PASSING_SHIPS | 1 | equal |  |
| CROSSING_STRAIGHT_OVER | 1 | equal |  |
| BALL_FROM_A_MOVING_CART | 1 | equal |  |
| CLIMB_IN_A_CROSSWIND | 1 | equal |  |
| CATCH_ON_A_TRAIN | 1 | equal |  |
| FIRED_BACKWARDS_FROM_A_TRAIN | 1 | equal |  |
| ONE_BALL_TWO_TRAINS | 1 | equal |  |
| UNIFORM_CIRCLE | 1 | equal |  |
| WHEEL_SPUN_UP | 1 | equal |  |
| CAR_THROUGH_A_BEND | 1 | equal |  |
| PROJECTILE_DECOMPOSED | 1 | equal |  |
| CYCLOID_CUSP | 1 | equal |  |
| MOON_CENTRIPETAL | 1 | equal |  |
| MOON_CENTRIPETAL_AS_NEWTON | 1 | equal |  |
| NEWTONS_POLYGON | 1 | equal |  |
| HUYGENS_CENTRIFUGA | 1 | equal |  |
| S_BEND | 1 | equal |  |
| STONE_FROM_THE_MAST | 1 | equal |  |
| GALILEOS_FOLIO_116V_FLIGHTS | 1 | equal (order) | O1 (calls in another order with equal rows; the lowering order stands) |
| RIGHT_HAND_WHEEL | 1 | equal |  |
| MIRROR_HELIX | 1 | equal |  |
| LEFT_HANDED_WORLD | 1 | equal |  |
| FLAT_CROSS_PRODUCT | 1 | equal |  |
| SPEEDS_THAT_DO_NOT_ADD | 1 | equal (order) | O1 (calls in another order with equal rows; the lowering order stands) |
| A_WORLD_WHERE_THE_AXES_TALK | 1 | equal (order) | O1 (calls in another order with equal rows; the lowering order stands) |
| VERTICAL_THROW_APEX | 1 | equal |  |
| AIR_PREVIEW | 1 | equal |  |
| GALILEOS_CANNON_ON_THE_TOWER | 1 | equal (order) | O1 (calls in another order with equal rows; the lowering order stands) |
| LONG_SHOT | 1 | equal (order) | O1 (calls in another order with equal rows; the lowering order stands) |
| YBC_7289_DIAGONAL | 1 | equal |  |
| NORMS_AROUND_THE_CIRCLE | 1 | equal |  |
| TWO_NORMS_AT_ONCE | 1 | equal (order) | O1 (calls in another order with equal rows; the lowering order stands) |
| TAXICAB_CIRCLE | 1 | equal (order) | O1 (calls in another order with equal rows; the lowering order stands) |
| HUYGENS_THEOREMS_ON_CIRCLES | 1 | equal |  |
| ACCELERATION_OFF_CENTRE | 1 | equal |  |
| CYCLOID_EVOLUTE | 1 | equal |  |
| HANDEDNESS_SWEEP | 1 | equal |  |

## Tier 2

Tier 2 has 26 presets, all built from `worlds/tier2/KEY.scene` with no build function, and `CUT_OVER = ("0", "1", "2")`.
`tools/language_parity.py --tier 2` ran on the Python presets of the commit before the deletions (d6ef8ba2) against the
programs as they stand: every run, readings and evidence, equals its preset's. Verdicts: 7 equal, 16 equal (order), and
three "equal run, calls differ" for the values with no cause the language can state (below). The eight of cause T2-1 now
read equal: `force NAME on BODY = V [ from S ] [ to E ]` takes a `to` without a `from`, so a force set at 0 s with an
end lowers to `set_force` plus its end, as the Python builds do. Three more mechanisms landed with the last two presets:

- WEIGHED_WITHOUT_WEIGHT: a pair's name is per body (S4, D10), declared in the namespace of each of its two bodies, so
  the four pairs named `spring` between disjoint bodies are no E301 (the Scene keeps one name a pair for each body and
  refuses a second at the run, E801). It reads 5 and 1.351 m/s, 10 and 2.703 m/s, and 2.0 and -1.0, 7.4 and -1.0 m/s.
- DIRECTIONAL_INERTIA: `bend A2.21` leans on the scene's axes (the Scene refuses a mass tensor in one axis), so the
  compiler makes it after `set_axes` (I3, `lower.AXES_BENDS`); before, it was made first and the program failed with
  E801. Its program chooses `integrator velocity_verlet`, which is A5.7's choice and a Tier 5 setting (E502 at Tier 2),
  so the program states `tier 5` and the preset's tier is 5; the Tier 5 notes link it beside the Tier 2 notes.
  It reads δ = 0.5 ± 1.2e-15, as before.
- `third_law off` is phase 1 and `printer.PHASE_GROUP[1]` is the bends' group: PAIR_PUSHES_ITSELF and
  SKATERS_WITHOUT_THE_THIRD_LAW stand with the bends, above `axes`.

Values with no cause the language can state, kept as ends: HOVER's rotor force (the weight at 10 m, the free-air
gradient included; no function reads the field at a height), CANNON_PUSH's ball's acceleration (`field_at`, whose range
differs from `surface_pull(earth)`), CROSSWIND_KICK's velocity (`spherical` has no function). Causes written: `polar(20
m/s, 45 deg)` (MASSES_ON_ONE_PATH), `polar(100000 N, 45 deg)` and `polar(20 m/s, 45 deg)` (CANNON_PUSH), the pound force
`0.45359237 kg * 9.80665 m/s^2` and its evidence line (MARS_CLIMATE_ORBITER).

Evidence kept as Python functions, found by the key (`simulation/presets/evidence_kept.py`): MASSES_FALL_TOGETHER,
CRATE_ON_THE_MOON, HAMMER_AND_FEATHER, the three third-law presets, ARISTOTLES_WORLD, DIRECTIONAL_INERTIA.

## Tier 3

Tier 3 has 22 presets, all built from `worlds/tier3/KEY.scene` with no build function, and `CUT_OVER = ("0", "1", "2", "3")`.
`tools/language_parity.py --tier 3` ran on the Python presets of the commit before the deletions against the programs
as they stand, in four runs of the preset lists: 12 equal, 9 equal (order), and JOULES_PADDLE "equal run, calls differ"
(the Python build reads `field_at` for the weights' mass, a value with no cause the language can state, kept as ends). Every run,
readings and evidence, equals its preset's. The migration (`tools/migrate.py --tier 3`) wrote every program with no waiting
line once the rows of Tiers 2 to 9 stood: before, six programs held `# not yet:` lines (`set_gravity`, the force pairs,
`set_field_on`, `schedule_field`, `set_drag`, `set_heat_bath`).

- Evidence: DROP_ENERGY (the power of the height against Folio 116v) and LEIBNIZ_LIVING_FORCE (the power of the speed against
  's Gravesande) state theirs as `evidence` lines against the datasets GALILEO and TIMED_FALLS. JOULES_PADDLE keeps its
  function (`tier3_history._joule_evidence`: the bath's warming over twenty falls, from `bath_warming` and `spring_heat`,
  which have no reading in the language). The other 19 have no evidence and no reason for lacking it (`LACKING`).
- JOULES_PADDLE states `tier 9`. The paddles hold the weights at a steady speed by the Scene's linear drag, `set_drag`,
  which is A9.3's and a Tier 9 row: the body's `drag` line (the spec's table lists it among the body's properties; a
  logged re-opening of the body's block in tier00.toml). At `tier 3` the program is refused (E502), as DIRECTIONAL_INERTIA
  was for its integrator. The preset's tier is 9, the Tier 3 notes show it, and the Tier 9 notes link it.
- The migration writes a body's property rows (`set_charge`, `set_drag`) as lines of the body's block, and a force set at
  once with an end as `force NAME on BODY = V to E`, with no `from 0 s` (the form of Tier 2's fix).


## Tier 4

Tier 4 has 33 presets, all built from `worlds/tier4/KEY.scene` with no build function, and `CUT_OVER = ("0", "1", "2", "3", "4")`.
`tools/language_parity.py --tier 4` ran on the Python presets of the commit before the deletions against the programs as they
stand: 24 equal, 8 equal (order) (CRADLE_TWO_IN_TWO_OUT, MOMENTUM_FROM_NOWHERE, NEGATIVE_MASS_COLLISION,
DESCARTES_RULES_OF_IMPACT and the four rockets, where the lowering makes every rocket, then every stage), and
NEWTONS_PENDULUM_COLLISIONS "equal run, calls differ" (the rigid bodies' `omega`: the form passes 0 where the build passes None, a
spin of zero both ways). Every run, readings and evidence, equals its preset's, and the fields of each preset (name,
description, focus, view, strobe, steps, shows, no_evidence, stacked, saved, evidence, explainer) are equal before and after.
Three of the four rocket programs and GODDARD_1926 first failed at the run (E801), a defect of the lowering: the rocket's `name` slot
was replaced by its stage's `name` slot, a reference (`lower._construct`: a property's slot no longer replaces the owner's own).

- Tiers stated by the programs (note 168): THE_EARTH_RECOILS states `tier 5` (velocity Verlet and gravitation), so its preset is Tier 5's;
  NEWTONS_PENDULUM_COLLISIONS states `tier 7` (contact, the disc shapes, the pair restitution).
- The language gained: the pair restitution reads `restitution between A and B with E` (the form held two values in a row,
  `"B, case 1" 0.55`, E216; `at` reads as a moment); the migration writes a stage and a thrust turning as lines of the rocket's block
  (`rad` and `rad/s` for the turning), `collisions none` for the call `set_collisions(None)`, and a tier a row needs where the preset's
  own is lower; the program keeps the last of two stops.
- Evidence kept as Python functions, found by the key (`simulation/presets/evidence_kept.py`): STOP_SHOT, GLIDERS_EXCHANGE and GLIDERS_STICK
  (`tier4._collision_evidence`), HUYGENS_AND_WREN, ROBINS_PENDULUM, NEWTONS_PENDULUM_COLLISIONS and GODDARD_1926. The other 26 have no evidence
  and no reason for lacking it (`LACKING`).
- By hand: NEWTONS_PENDULUM_COLLISIONS (the migration does not read a rigid body's shape object yet) and THE_EARTH_RECOILS's tier.

## Content defects of the first milestone (worlds/t01-content, 2026-12-03)

What the programs of Tiers 0 and 1 could not say with the language as it stands, found while fixing the milestone review's
content defects. Each item names what is needed and what the program does meanwhile.

1. A body that lands stays where it landed. A run can stop at one watch (`stop when w`), so the runs of the
   simultaneous landings now stop there: STONE_FROM_THE_MAST, HUYGENS_CENTRIFUGA, GALILEOS_FOLIO_116V_FLIGHTS,
   CATCH_ON_A_TRAIN, FIRED_BACKWARDS_FROM_A_TRAIN. Three programs launch bodies that land at different moments:
   COMPLEMENTARY_ANGLES (15 degrees at 0.79 s, 75 degrees at 3.94 s), LONG_SHOT (14 s, 45 s, 143 s) and
   TIMES_SQUARED (1 s, 2 s, 3 s). Each stops at the last landing, and the earlier bodies fall on below the ground (the 15
   degree ball ends 55 m down, the 1 km shot 90 km down), because Tier 1 has neither a floor (`static` is Tier 7) nor a
   way to stop one body at a watch. Needed: a per-body stop, for example `hold BODY at WATCH` (the body keeps its place
   from that moment, velocity zero, an idealization of the landing named in the scene) or `stop BODY when WATCH`. The
   film's end card then prints the landing place and not the depth.
2. Two functions have no row of the function table. `turning_model_error(d, planet)` (the engine's
   `simulation.uniform_field.turning_model_error`, A0.14) stands for the 20 sixteen-digit `model error "the field's
   turning ..."` lines in 18 programs; `spherical(...)` stood for KICK_TO_THE_SIDE's velocities, which are now written
   with `cos` and `sin` (their lowered form is bit-identical). The row of `turning_model_error` is the entry of
   `uniform_field_model_error` with the name, the engine function and the example `turning_model_error(20 m, earth)`
   in `simulation/language/tables/functions.toml`. The lane that wrote this did not edit the table (the integrator owns it).
3. Forms that give the same run to the last digit of the enclosure but not bit for bit were left as the printed
   ends form, because the item's rule is bit for bit. The language evaluates `sqrt`, `deg` and unit products by its own
   rounding, and the enclosures differ from the engine's by one to three units in the last place, checked by lowering
   both forms: PATRIOT_CLOCK, CLOCK_THAT_ROUNDS and CLOCK_WITHOUT_A_LEAST_COUNT (`3750 * 1609.344 m / 3600 s * (1 - 2^-20)`),
   HUYGENS_CENTRIFUGA (`sqrt(9.809375 m/s^2 +- 0.01464375 m/s^2 / 1 m)`), A_WORLD_WHERE_THE_AXES_TALK
   (`polar(20 m/s, 45 deg)`), CAR_THROUGH_A_BEND (`phase -90 deg`), MOON_CENTRIPETAL's rate and MOON_CENTRIPETAL_AS_NEWTON's
   (`360 deg / (27.3217 day +- 0.00005 day)`), NEWTONS_POLYGON's period, GALILEOS_FOLIO_116V_FLIGHTS (the ten speeds as
   `sqrt(2 * pull * N * punto)`, rolling over `1 + 2 / 5`, six association orders tried) and GALILEOS_CANNON_ON_THE_TOWER
   (`N * braccio / sqrt(2 * 50 m / surface_pull(earth))`, five orders tried). A bit-identical rewrite needs the
   language's `sqrt` and product to round as the engine's `Quantity` does, or a `let` bound to the engine's value. No `pi`
   constant exists either (`` with a negative exponent does not parse, `pi` is not a word). Only
   KICK_TO_THE_SIDE's velocities and the Moon's radius (`384400 km +- 50 km`) were rewritten, each checked equal.
4. A view's axis scale. GALILEOS_CANNON_ON_THE_TOWER's fall is 50 m beside ranges of 5.7 km: the plane view draws one
   scale on both axes, so the four paths lie on the ground line, and `view vertical` is a view of one-axis scenes only.
   The subject (one fall, four ranges) is read in the time graphs the preset shows, y(t) one curve and x(t) four
   lines. Needed: a header word for the plane view's vertical exaggeration or its extent, for example `scale y 50`.
5. The polygon path takes no phase. The table lists `phase` for `polygon`, but `Scene.add_path` builds
   `polygon_path(centre, radius, period, n)` with none, so four kicks always give a square standing on a corner. YBC 7289's
   square is drawn by four straight paths (`constant_acceleration`, one a side), which draws it axis-aligned.
6. Seen from the Scud. PATRIOT_CLOCK's two bodies were 6 x 10^8 m out and 575 m apart, a dot's width. The program is
   now written in the Scud's frame (the Scud at rest, the gate going back at 1.599 mm/s), which gives the same gap. CLOCK_THAT_ROUNDS
   and CLOCK_WITHOUT_A_LEAST_COUNT keep the ground frame; the same change would draw their gaps. A view centred on a pair of
   bodies (a header `follow` that takes two names and frames them) would draw all three from one program.

## Tiers 6 and 7 (partly cut over; whole since the section at the end)

Neither tier is in `CUT_OVER`: a tier joins it only when all its presets are programs. 6 of Tier 6's 18 presets and 18 of Tier
7's 23 (the 17 below and NEWTONS_PENDULUM_COLLISIONS of Tier 4) are built from `worlds/tierT/KEY.scene` with their build functions deleted; the rest stay on their Python build
until the compiler holds the mechanisms below. `tools/language_parity.py` ran on the Python presets of the commit before the
deletions: all 23 programs equal their presets in their runs, readings and evidence. Verdicts: every one "equal run, calls
differ", for two causes that change no reading. T67-1: the lowering makes `restitution` (phase 4) after the bodies, the build
before them (20 of the 23); T67-2: the lowering passes `orientation` and `omega` as zero where the build passes None (the
five Tier 6 rigid bodies without them). PUSHES_ON_TWO_LINES and GLANCING_HIT_WITHOUT_THE_THIRD_LAW differ in the place of
`bend` (before `set_axes`).

Tier 6 on programs: BALL_ACROSS_A_MERRY_GO_ROUND, SPINNING_WHEEL, MOTOR_SPINS_A_WHEEL, BRAKED_FLYWHEEL, SPINNING_BATON,
COUPLE_AND_PUSH. Tier 7 on programs: BALL_BOUNCES_BACK, BALL_BOUNCES_LOWER, BALL_BOUNCES_ON_THE_MOON, BOX_LANDS_ON_A_CORNER,
DISCS_MEET_OFF_CENTRE, THREE_BOX_STACK, NEWTONS_CRADLE, SUPERBALL_IN_A_BOX, BLOCK_ON_A_FRICTIONLESS_SLOPE, BALL_OFF_A_WALL,
ROD_STRUCK_OFF_CENTRE, CORNER_SENDS_IT_BACK, PUSHES_ON_TWO_LINES, GLANCING_HIT_WITHOUT_THE_THIRD_LAW, and (after the merge of Tier 4's
`restitution between A and B with E`, which reads quoted names) DOMINOES_ON_ICE, NEWTONS_PENDULUMS, THREE_RESTITUTIONS. Evidence: the
bounce, slope and Newton's pendulums presets keep Python functions (`tier7.KEPT_EVIDENCE`, found by key in `evidence_kept.py`); the other
18 have no evidence and no reason for lacking it (`LACKING`).

What the migration (`tools/migrate.py`) gained, each change in its writing of statements: a rigid body's `shape`, `angle` and
`omega` are lines of the body's block, the shape read off the built object by the `build` of the table's templates; a static
body's shape the same way; a row of two forms is written in the form its call fills (`restitution between A and B E` against
`restitution E`; `spring N between A and anchor at P`); a slot's unit comes from its type (`rad/s`, `N m`), since the engine's
quantity carries no angle; a tuple of quantities is a vector; a bent range is `bend A7.6 0.0 to 2.0`; a call that gives an
argument no template names (and that is not the method's default) is left as a `# not yet:` line, so the argument is kept; a
program whose rows need a later tier states it (`tier 9`, note 168). The table: tier07.toml gives the static body a `shape` row
(disc and box, owner `static`) and its `add_static_body` templates build the shape as the body's do (the argument `shape` had no slot).

### Mechanisms still needed (each preset stays on its Python build)

Tier 6, 12 presets:

- FOUCAULT_PENDULUM_AT_BLUMENAU, FOUCAULT_PENDULUM_ON_A_TURNTABLE, FOUCAULT_PENDULUM_AT_THE_OBSERVATOIRE (they state `tier 9`,
  A9.1). The program checks and fails at the run: `spring "String's pull" between Bob and anchor at (0.0 m, 0.0 m)` gives
  E801 `('body', 'anchor at (0.0 m, 0.0 m)')`: the form's `second` takes `anchor at ...` as a reference to a body. It should lower to
  `add_spring(name, first_id, stiffness, anchor=POINT, rest_length)` (the second template of the row in tier05.toml).
- ONE_TORQUE_THREE_SHAPES, REACTION_WHEEL, WHERE_THE_MASS_IS: `torque twist on Disc` and `torque twist on Square` give E301. The
  Scene keeps a torque's name per body (`set_torque(object_id, name, torque)`), and the name is a key of the readings
  (`/objects[1]/turning/torques/twist`), so a program that labels the second `twist_2` reads differently (tried: readings
  differ). The torque's name should be per body, as a pair's is (D10, S4).
- ROD_FROM_LUMPS: the shape `LumpedRod(length, count)` (A6.22) has no row. It needs a form `shape lumped_rod <rod_length> lumps
  <rod_lumps>` (slots a length and a count) in tier06.toml and an `add_rigid_body` template for it in the body row of
  tier00.toml (`build = "physics.rotation.shapes.LumpedRod"`, `build_args = { length = "rod_length", count = "rod_lumps" }`).
- TENNIS_RACKET_FLIP, TOUTATIS_TUMBLES: `add_body_in_space(..., shape=Ellipsoid(a, b, c), watch=...)`: the row has no `shape`
  (semi-axes of `physics.rotation.space.Ellipsoid`, with `moments` None) and no `watch` (the words flip, tumble, swing, pole).
- MOON_LIBRATION, PRECESSION_OF_THE_EQUINOXES: the same, and `orientation=Quaternion.about(axis, angle)` (a value of a kind the
  language has no type for) and `orbiters=[Orbiter(name, gm, radius, rate), ...]`.
- POINSOT_CONSTRUCTION (its program is written, `tests/language/corpus/tier6/`): it fails at the run with E901 `a quantity has
  no truth value`: `moments` is a `vector kg m^2` slot lowered to a `Vector`, where `add_body_in_space(moments=...)` takes a tuple
  of three quantities.

Tier 7, 5 presets:

- ICE_SPHERES_AND_SATURNS_RINGS, ICE_LAW_BESIDE_CONSTANT_E: `set_restitution(ice_law())` takes a `SpeedLaw` (A7.23), where the row takes a quantity;
  the row `restitution` has a slot for a number only. It needs a word or a function for the law (`ice_law()`, and the constant e beside it).
- THE_BREAK: `add_rigid_body(shape=shapes.Ball(radius))` (`Ball` is a `Disc` that touches as one, with another moment, A6.2): no
  `shape ball` form; the same body-row template as the lumped rod's.
- BALL_BOUNCES_HIGHER, CRADLE_THAT_GAINS: `bend A7.6 0.0 to 2.0` checks and fails at the run with E801 `a value of the kind Pair has
  no engine value yet (W5)`; it should lower to `bend("A7.6", (Quantity(0.0), Quantity(2.0)))`, the tuple the build passes.

## The three mechanisms of the milestone's content defects (2026-12-03)

Items 1, 2 and 4 of "Content defects of the first milestone" are built; each is a language word or row, shown by a run.

- A body that lands stays where it landed (item 1): `rest BODY from WATCH`, lowering to `Scene.rest_when` (assumption A0.50, a Tier 0
  row of the table). When the watch fires, the body is edited as `set_acceleration`, `set_velocity` and `set_position` edit it
  (A0.25, A0.26): it keeps the place the event's window proves, with no velocity and no acceleration, and the run goes on for the
  others; a body with a mass also leaves every field's set (A5.15). It is the end of that body's flight and no contact force: a floor is
  Tier 7's (A7.1). The programs COMPLEMENTARY_ANGLES, LONG_SHOT and TIMES_SQUARED use it. COMPLEMENTARY_ANGLES ends with its balls at
  rest at 20.38, 35.29, 40.74 and 35.28 m and the run stops with the 75 degree ball at 3.935 s (before: the 15 degree ball ended 55.65 m
  down); LONG_SHOT's 1 and 10 km shots rest at 1000.04 and 10000.14 m (before: 90 km down); TIMES_SQUARED's events and its
  evidence (the law of squares in tension at 3.876 standard uncertainties) are unchanged. The language's connectives are `from`, `to`,
  `by`, `with`, `in`, `over`, `between`, `and`, `on`, `off`, so the form reads `rest BODY from WATCH`: `when` and `at` are not
  connectives (`Ball at w1` is a reading at a moment).
- The model error of the field's turning (item 2): `turning_model_error(d, planet)` is a row of the function table
  (`simulation.uniform_field.turning_model_error`, A0.14). 43 files (21 programs, their corpus copies, the film's and the examples')
  write `turning_model_error(40.74 m, earth)` and the like in place of the 16-digit interval, each lowered equal bit for bit to the
  old line (the label and the size's value and ends compared before the line was written).
- A view's scale (item 4): the header's `scale y K` (`Preset.y_scale`) draws the plane view's y axis K times taller than x. The
  numbers stay in metres: the y axis is read on its own step and says "drawn 50 times taller than x"; the scene is not touched.
  GALILEOS_CANNON_ON_THE_TOWER says `scale y 50` and the sandbox draws its four parabolas from the 50 m tower down to the ground.

## Tier 5

Tier 5 has 60 presets (64 built before the cutover, six of them now stated on Tier 9, THE_EARTH_RECOILS and DIRECTIONAL_INERTIA joined), all built
from `worlds/tierT/KEY.scene` with no build function, and `CUT_OVER = ("0", "1", "2", "3", "4", "5")`. `tools/language_parity.py --tier 5`
ran on the Python presets of the commit before the deletions against the programs as they stand, one process each (the runs take 1 s to
43 minutes under load): 47 equal, 9 equal (order) (the lowering's order stands), 4 equal run with calls that differ
(NEWTONS_SUN_TO_MOON, TIDES_IN_AN_INVERSE_CUBE_UNIVERSE and TIDES_WITH_THE_MOON_AT_HALF_THE_DISTANCE: the preset's helper sets a
stop that the preset's own replaces, and the program keeps the last; LAUNCH_SITE_SPEED: the preset reads `ground_place` for the
body's x, the program states it), and four with a cause each:

- BALLS_PULL_AS_THEY_FALL, "readings differ (order)": the preset makes gravitation before the planet, the printer places `planet`
  before `gravitation`, so the snapshot's fields are in the other order; that path is the only difference found.
- TIDAL_FIELD_ROUND_THE_EARTH, "readings differ": the four drops are `polar(6371008.8 m, K deg)` (the Python preset's `2 pi K / 4`); the
  ranges of the enclosures of the angle differ in the seventh digit of a range of 1e-26 m.
- NEWTONS_CANNON and UNIFORM_FIELD_FROM_NEWTON, "harness fails": the Python preset itself raises at the run to its stop (A5.47: the
  ball's separation from the Earth may fall below the Earth's radius as it lands), so the run cannot be compared; the program raises
  the same error. The defect is the preset's and stands.

The fields of each preset (name, description, focus, view, strobe, steps, shows, no_evidence, stacked, saved, evidence, explainer) are
equal before and after, except the tier of the seven that state a higher one (CAPTURE_BY_DRAG and the five PHASE_PATCH presets state `tier 9`,
the springs' and the drag's tier; THE_EARTH_RECOILS states 5), after two defects were found and fixed: a description with a quotation
mark kept its backslash (`Preset.from_program` now reads a string's escapes), and the saved runs of EUCLIDEAN_ORBIT, the two taxicab
orbits and THREE_BODY_CAPTURE were lost (`saved "orbit"` and `saved "capture"`, found in `saved_runs.SAVED_RUNS`).

What the language gained: the field word `gravitation` for `switch` and `unregister`; the planet's block lines `centred on`, `turning on`
and `oblateness 2`; a spring's `cubic`; `phase_patch BODY` with its block (A5.44); the spring to a fixed point reads `spring N between
B and anchor to P` (the old `anchor at` was read as a name with a moment, and the form stands first so that `second` does not take it);
a plane view of four axes; a pair restitution's `with` and a speed law (`restitution law` with its five lines, A7.23); a bend's range
(`bend A7.6 0.0 to 2.0`, a pair of ends the run passes as a tuple); the torque's name per body; the shapes `ball` and `lumped_rod`; and
`body_in_space` with `semi_axes`, `tilt_axis` and `tilt`, `watch`, up to two orbiters and its moments as a tuple (the lowering takes
`builds`, a list of further arguments made by builders). Each was run on a program of its own before it was used.

Evidence kept as Python functions, found by the key (`evidence_kept.KEPT_BY_NAME`): 28 of Tier 5 (the Kepler, moon-test and Cavendish
rows, Kater's pendulum, the predictions, Neptune's, the Principia's, the tides', the oblate presets', GROWING_G and NEGATIVE_MASS_RUNAWAY).
The other 36 have no evidence and no reason for lacking it (`LACKING`).

## The cutover of Tiers 6 and 7 (2026-12-03)

`CUT_OVER = ("0", "1", "2", "3", "4", "5", "6", "7")`: every preset of Tiers 6 and 7 is built by `Preset.from_program` over
`worlds/tierT/KEY.scene`, and the Python build functions of the last 17 are deleted (12 of Tier 6, 5 of Tier 7). Tier 6 holds 15
presets (its 18 programs, less the three Foucault pendulums, whose programs state `tier 9` for the string's spring, A9.1, so
they list under Tier 9 as Tier 5's seven did) and Tier 7 holds 23.

What `tools/migrate.py` gained: `add_body_in_space` is written as a `body_in_space` block (the ellipsoid as `semi_axes`, the
quaternion as `tilt_axis` and `tilt`, the orbiters as `first_*` and `second_*`, the moments as a vector); a `SpeedLaw` is
written as `restitution law` with its five lines; and a row's form with no hole (`restitution law`) is chosen only where no
value fills another form of the row (the constant `restitution 1.0` was written as `restitution law`, `e 1.0` before).

Parity (`tools/language_parity.py`, on the Python presets of the commit before the deletions, against the programs): the 17
agree in their runs, readings and evidence (the stop and each watch's events, each body's final state, bit for bit).

| Preset | Verdict | Cause of the difference in the calls |
|---|---|---|
| TENNIS_RACKET_FLIP, POINSOT_CONSTRUCTION, TOUTATIS_TUMBLES | equal | none |
| FOUCAULT_PENDULUM_AT_BLUMENAU, _ON_A_TURNTABLE, _AT_THE_OBSERVATOIRE, ROD_FROM_LUMPS | equal run, calls differ | T67-2: `orientation` and `omega` passed as zero where the build passes None |
| MOON_LIBRATION, PRECESSION_OF_THE_EQUINOXES | equal run, calls differ | the tilt's quaternion rebuilt from the angle's value: the same nominal quaternion, its enclosure radius narrower (8.5e-22 against 2.5e-21 in the vector part of the Moon's); the run's readings are equal |
| ONE_TORQUE_THREE_SHAPES, REACTION_WHEEL, WHERE_THE_MASS_IS | equal run, calls differ | T67-2 |
| BALL_BOUNCES_HIGHER, CRADLE_THAT_GAINS | equal run, calls differ | the place of `bend`: after `set_axes` in the build, before it in the lowering |
| ICE_SPHERES_AND_SATURNS_RINGS, ICE_LAW_BESIDE_CONSTANT_E, THE_BREAK | equal run, calls differ | T67-1: `restitution` made after the bodies (phase 4) in the lowering, before them in the build |

Evidence: five Tier 6 presets keep Python functions (`evidence_kept.KEPT_TIER6`: both Foucault pendulums with a dataset's runs
beside the bob's turning, TOUTATIS_TUMBLES, MOON_LIBRATION, PRECESSION_OF_THE_EQUINOXES); POINSOT_CONSTRUCTION,
TENNIS_RACKET_FLIP, ROD_FROM_LUMPS, the turntable pendulum, both ice presets and THE_BREAK have none and no reason for lacking it
(`LACKING`).
