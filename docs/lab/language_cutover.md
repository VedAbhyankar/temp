# The language cutover record: the parity run of Tiers 0 and 1

The parity run of language_spec.md Q6 (B35) over every Tier 0 and Tier 1 preset. Each program is `tests/language/corpus/tierT/KEY.scene`, the migrated programs (`worlds/tierT/` is written at the switch, M8). Command: `tools/language_parity.py --tier 0` and `--tier 1`, detached through `tools/queue_run.py`. The runs are on `language/parity-2`; their logs are not committed.

## What is compared

1. The calls: the preset's build on `tools/scene_recorder.py` against the lowered form's calls, each bound to its parameters with the defaults applied. A quantity is compared by value, both ends (`float.hex`) and dimension; a vector by component; a built path by its builder's parts, bit for bit; a reference by the declaring body's name. Calls that leave a fresh Scene's state as it was are dropped (S36).
2. The readings: both Scenes are stepped 20 steps and `readings.snapshot` is compared as JSON. A scene with a stop is then run to it, and each watch's events and each body's final state are compared bit for bit.
3. The runs decide (the coordinator's ruling of 2026-12-01): both sides always run. The calls are compared too, and their first difference is reported beside the run's verdict. Calls that differ only in order, with equal rows, are `equal (order)` when the runs agree.

Verdicts: `equal`; `equal (order)`; `equal run, calls differ` (the runs agree, the calls do not); `readings differ` (the runs differ; ` (order)` when the calls differ only in order).

Not compared yet: the Laws table's verdicts and the evidence rows, which Q6 part 2 names.

## Counts

| Tier | presets | equal | equal (order) | equal run, calls differ | readings differ |
|---|---|---|---|---|---|
| 0, parity-fixes | 29 | 12 | 2 | 10 | 5 |
| 0, parity-2 | 29 | 12 | 2 | 10 | 5 |
| 1, parity-fixes | 40 | 17 | 1 | 9 | 13 |
| 1, parity-2 | 40 | 17 | 1 | 9 | 13 |

The counts did not move: the ends form is in the language and the printer, but the corpus programs are not yet regenerated (see below), so the programs still carry the writer's `+-` ranges and the same ends differ.

## Causes (parity-2)

- B: 37 presets. A computed quantity's ends are not those of a symmetric `V +- H`. The present writer (`simulation/language/program.py:353-372`, `_quantity`) keeps a `+-` range only where the present reader gives back the ends, and `simulation/language_next/evaluate.py:265-271` widens a `+-` symmetrically. The program's vector components are written as plain decimals (`simulation/language/program.py:482-495`, `_vector`), so a computed component's asymmetric ends are dropped (A_WORLD_WHERE_THE_AXES_TALK's velocity: lower equal to the value, upper one step above, written as 14.142135623730951 with a symmetric step). Verified: MOON_CENTRIPETAL's rate (1.8e-17 apart), HALVING_THE_STEP (the model error's size, one step), PATRIOT_CLOCK (the speed's lower end), A_WORLD (the velocity). The other B presets share the first difference and were not each checked.
- O: 3 presets (CRUISING_ON_A_LATTICE, ZENO_ON_A_LATTICE, SPEEDS_THAT_DO_NOT_ADD): calls in another order with equal rows; the lowering's order stands.
- F (A_WORLD_WHERE_THE_AXES_TALK, cause F of the last record): the order does not matter. A fresh Scene's state after `bend` then `set_axes` equals its state after `set_axes` then `bend` (checked); the bend's coefficient (0.1 1/s) and the gravity term (`surface_pull(earth)`) are bit-equal on both sides (checked). The residual readings difference is the velocity component of cause B. Reclassified as B.

## Fixes made in parity-2

- The ends form `LOW to HIGH UNIT` is a slot's value: `simulation/language_next/lower.py` (`_stated_value`, the ends form, `evaluate.ends_quantity`), checked in `simulation/language_next/check.py` (`ends`, E427 and E402). Each end is the binary64 nearest its decimal for an exact unit scale, and outward-rounded otherwise (as `V (L to U)`). The nominal value is the nearest midpoint of the ends.
- E427: LOW above HIGH; `simulation/language_next/tables/codes.toml`, the spec's table (section 4.4), the golden pair `tests/language/golden/E427_ends_backwards.*`.
- `V (L to U)` reads each end nearest for an exact unit scale (`simulation/language_next/evaluate.py`, `_ends`).
- The printer writes a range as `V UNIT (repr(LOW) to repr(HIGH))` in every context; a range below zero is written under one minus on its magnitude (the grammar's ends take no sign); a range that crosses zero is refused (`simulation/language_next/printer.py`, `_Writer.value`). read(print(x)) == x bit for bit on MOON_CENTRIPETAL's rate and on a model error's size (`tests/test_language_ends.py`, `tests/test_language_printer.py`).
- Not done: regenerating the corpus with `tools/migrate_language.py`. The present writer's output cannot carry the ends form: its own parser refuses `(L to U)` after a model-error value (`expected by, found '('`), and its `_vector` writes plain components. The migration's input would need the present dialect to read the form, or a sidecar of the writer's ends that M3 reads. This needs the coordinator's decision.

## What blocks the cutover of Tiers 0 and 1

1. Cause B (about 37 presets): the corpus programs carry the writer's ranges. The fix is in the writer, which needs the decision above, then a regeneration and a parity re-run.
2. The ends form is a slot value only; the expression reader (`let x = a to b m`) does not take it, and the printer does not write it in a slot.
3. The Laws table and the evidence rows are not compared (Q6 part 2).

## Each preset

| Preset | Tier | Verdict | First difference | Cause |
|---|---|---|---|---|
| BALL_DROP | 0 | equal run, calls differ | call 3: {'call': 3, 'python': 'add_body', 'form': 'carry_model_error', 'argument': None} [6.7 s] | B |
| CAR_FROM_REST | 0 | equal | 3 calls, 3 kept on the form side [1.6 s] |  |
| HALVING_THE_STEP | 0 | equal run, calls differ | call 1: {'call': 1, 'python': 'add_object', 'form': 'carry_model_error', 'argument': None} [0.0 s] | B |
| EULER_ERROR_GROWS | 0 | equal | 4 calls, 4 kept on the form side [0.1 s] |  |
| TIMES_SQUARED | 0 | equal run, calls differ | call 1: {'call': 1, 'python': 'add_object', 'form': 'carry_model_error', 'argument': None} [1.4 s] | B |
| ODD_NUMBERS | 0 | equal run, calls differ | call 1: {'call': 1, 'python': 'add_object', 'form': 'carry_model_error', 'argument': None} [0.8 s] | B |
| THROWN_UP | 0 | equal run, calls differ | call 1: {'call': 1, 'python': 'add_object', 'form': 'carry_model_error', 'argument': None} [0.7 s] | B |
| LEDGE_THROW | 0 | equal run, calls differ | call 1: {'call': 1, 'python': 'add_object', 'form': 'carry_model_error', 'argument': None} [3.7 s] | B |
| BRAKING_CAR | 0 | equal | 4 calls, 4 kept on the form side [0.9 s] |  |
| CRUISING | 0 | equal | 4 calls, 4 kept on the form side [0.3 s] |  |
| CHASE | 0 | equal | 5 calls, 5 kept on the form side [0.6 s] |  |
| HEAD_ON | 0 | equal | 5 calls, 5 kept on the form side [0.3 s] |  |
| DROPPED_AND_THROWN | 0 | equal run, calls differ | call 1: {'call': 1, 'python': 'add_object', 'form': 'carry_model_error', 'argument': None} [32.3 s] | B |
| ROCKET | 0 | equal run, calls differ | call 1: {'call': 1, 'python': 'add_object', 'form': 'carry_model_error', 'argument': None} [1.0 s] | B |
| TRIP | 0 | equal | 6 calls, 6 kept on the form side [0.6 s] |  |
| ADDED_ACCELERATION | 0 | equal run, calls differ | call 1: {'call': 1, 'python': 'add_object', 'form': 'carry_model_error', 'argument': None} [0.8 s] | B |
| ACHILLES_AND_THE_TORTOISE | 0 | equal | 9 calls, 9 kept on the form side [3.3 s] |  |
| CHASE_ON_A_MOVING_DECK | 0 | equal | 9 calls, 9 kept on the form side [0.4 s] |  |
| ONE_MEETING_ON_THREE_WORLDS | 0 | equal run, calls differ | call 1: {'call': 1, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.029a4a9bd9424p-14', '0x1.029a4a81b9b7dp-14', '0x1.029a4ab | B |
| PATRIOT_CLOCK | 0 | readings differ | calls: {'call': 2, 'method': 'add_object', 'argument': 'v', 'python': "('q', '0x1.a31999999999ap+10', '0x1.a319999999997p+10', '0x1.a31999999999dp+10' | B |
| GALILEOS_FOLIO_107V | 0 | readings differ | calls: {'call': 1, 'method': 'add_object', 'argument': 'a', 'python': "('q', '0x1.a39f704a7b5b7p-3', '0x1.a39f704a7b5aep-3', '0x1.a39f704a7b5bep-3', ' | B |
| SPEED_PROPORTIONAL_TO_DISTANCE | 0 | equal | 5 calls, 5 kept on the form side [3.5 s] |  |
| GALILEOS_INCLINED_PLANE | 0 | readings differ | calls: {'call': 1, 'python': 'add_object', 'form': 'carry_model_error', 'argument': None}; readings: {"snapshot_path": "/objects[0]/a/radius/float", " | B |
| CRUISING_ON_A_LATTICE | 0 | equal (order) | calls differ only in order: first at call 0 [43.7 s] | O |
| ZENO_ON_A_LATTICE | 0 | equal (order) | calls differ only in order: first at call 0 [4.8 s] | O |
| TIME_RUN_BACKWARDS | 0 | equal | 4 calls, 4 kept on the form side [0.4 s] |  |
| CLOCK_THAT_ROUNDS | 0 | readings differ | calls: {'call': 3, 'method': 'add_object', 'argument': 'v', 'python': "('q', '0x1.a31999999999ap+10', '0x1.a319999999997p+10', '0x1.a31999999999dp+10' | B |
| CLOCK_WITHOUT_A_LEAST_COUNT | 0 | readings differ | calls: {'call': 3, 'method': 'add_object', 'argument': 'v', 'python': "('q', '0x1.a31999999999ap+10', '0x1.a319999999997p+10', '0x1.a31999999999dp+10' | B |
| RANGES_THAT_MISS | 0 | equal | 4 calls, 4 kept on the form side [0.0 s] |  |
| LAUNCH_45 | 1 | readings differ | calls: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.0784228de9ee4p-15', '0x1.078422734b539p-15', '0x1.078422a8 | B |
| PROJECTILE_IN_COMPONENTS | 1 | equal run, calls differ | call 2: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.076308a93a558p-14', '0x1.0763088e9f12dp-14', '0x1.076308c | B |
| SAME_UPWARD_SPEED | 1 | equal run, calls differ | call 2: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.1cb8b90e67c72p-15', '0x1.1cb8b8f1a4cbap-15', '0x1.1cb8b92 | B |
| COMPLEMENTARY_ANGLES | 1 | readings differ | calls: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.edee606c3b1fep-15', '0x1.edee603a55ebdp-15', '0x1.edee609e | B |
| ROLLED_OFF_A_TABLE | 1 | equal run, calls differ | call 2: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.fadc7dc0d2c99p-19', '0x1.fadc7d8d9f351p-19', '0x1.fadc7df | B |
| SEMI_PARABOLA | 1 | equal run, calls differ | call 2: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.1d1c06bc76916p-13', '0x1.1d1c069fa98ddp-13', '0x1.1d1c06d | B |
| MONKEY_AND_HUNTER | 1 | equal run, calls differ | call 2: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.867d75c77dd22p-15', '0x1.867d75a00ba24p-15', '0x1.867d75e | B |
| CLIFF_LAUNCH | 1 | readings differ | calls: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.a966c4f8b0e92p-14', '0x1.a966c4cdb7e7ep-14', '0x1.a966c523 | B |
| KICK_TO_THE_SIDE | 1 | readings differ | calls: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.0784228de9ee4p-15', '0x1.078422734b539p-15', '0x1.078422a8 | B |
| RIVER_CROSSING | 1 | equal | 6 calls, 6 kept on the form side [1.3 s] |  |
| RAIN_AND_CAR | 1 | equal | 6 calls, 6 kept on the form side [0.4 s] |  |
| SIDEWAYS_BURN | 1 | equal | 6 calls, 6 kept on the form side [3.7 s] |  |
| GALILEOS_CHORDS | 1 | readings differ | calls: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.fadc7dc0d2c99p-15', '0x1.fadc7d8d9f351p-15', '0x1.fadc7df4 | B |
| SLANTED_ACCELERATION | 1 | equal run, calls differ | call 2: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.1c7685450895bp-15', '0x1.1c7685284c4a3p-15', '0x1.1c76856 | B |
| THROWN_AT_A_WALL | 1 | equal run, calls differ | call 2: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.1c7685450895bp-15', '0x1.1c7685284c4a3p-15', '0x1.1c76856 | B |
| PASSING_SHIPS | 1 | equal | 6 calls, 6 kept on the form side [1.2 s] |  |
| CROSSING_STRAIGHT_OVER | 1 | equal | 6 calls, 6 kept on the form side [1.4 s] |  |
| BALL_FROM_A_MOVING_CART | 1 | equal run, calls differ | call 2: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.fadc7dc0d2c99p-17', '0x1.fadc7d8d9f351p-17', '0x1.fadc7df | B |
| CLIMB_IN_A_CROSSWIND | 1 | equal | 7 calls, 7 kept on the form side [0.8 s] |  |
| CATCH_ON_A_TRAIN | 1 | equal | 11 calls, 11 kept on the form side [1.8 s] |  |
| FIRED_BACKWARDS_FROM_A_TRAIN | 1 | equal | 8 calls, 8 kept on the form side [1.9 s] |  |
| ONE_BALL_TWO_TRAINS | 1 | equal | 7 calls, 7 kept on the form side [0.9 s] |  |
| UNIFORM_CIRCLE | 1 | equal | 4 calls, 4 kept on the form side [1.5 s] |  |
| WHEEL_SPUN_UP | 1 | equal | 4 calls, 4 kept on the form side [1.5 s] |  |
| CAR_THROUGH_A_BEND | 1 | equal | 4 calls, 4 kept on the form side [1.2 s] |  |
| PROJECTILE_DECOMPOSED | 1 | readings differ | calls: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.0784228de9ee4p-15', '0x1.078422734b539p-15', '0x1.078422a8 | B |
| CYCLOID_CUSP | 1 | equal | 4 calls, 4 kept on the form side [1.1 s] |  |
| MOON_CENTRIPETAL | 1 | readings differ | calls: {'call': 2, 'method': 'add_path', 'argument': 'path', 'python': "('path', 'Path', (('centre', ('v', (('q', '0x0.0p+0', '0x0.0p+0', '0x0.0p+0',  | B |
| MOON_CENTRIPETAL_AS_NEWTON | 1 | readings differ | calls: {'call': 2, 'method': 'add_path', 'argument': 'path', 'python': "('path', 'Path', (('centre', ('v', (('q', '0x0.0p+0', '0x0.0p+0', '0x0.0p+0',  | B |
| NEWTONS_POLYGON | 1 | readings differ | calls: {'call': 2, 'method': 'add_path', 'argument': 'path', 'python': "('path', 'Path', (('centre', ('v', (('q', '0x0.0p+0', '0x0.0p+0', '0x0.0p+0',  | B |
| HUYGENS_CENTRIFUGA | 1 | readings differ | calls: {'call': 2, 'method': 'add_path', 'argument': 'path', 'python': "('path', 'Path', (('centre', ('v', (('q', '0x0.0p+0', '0x0.0p+0', '0x0.0p+0',  | B |
| S_BEND | 1 | readings differ | calls: {'call': 2, 'method': 'add_path', 'argument': 'path', 'python': "('path', 'Path', (('amplitude', ('q', '0x1.4000000000000p+4', '0x1.40000000000 | B |
| STONE_FROM_THE_MAST | 1 | equal | 7 calls, 7 kept on the form side [7.7 s] |  |
| GALILEOS_FOLIO_116V_FLIGHTS | 1 | readings differ | calls: {'call': 3, 'method': 'add_body', 'argument': 'v', 'python': "('v', (('q', '0x1.12fddfddb4accp+2', '0x1.12fddfcfd0fe0p+2', '0x1.12fddfeb985b8p+ | B |
| RIGHT_HAND_WHEEL | 1 | equal | 4 calls, 4 kept on the form side [1.2 s] |  |
| MIRROR_HELIX | 1 | equal | 5 calls, 5 kept on the form side [2.2 s] |  |
| LEFT_HANDED_WORLD | 1 | equal | 5 calls, 5 kept on the form side [1.2 s] |  |
| FLAT_CROSS_PRODUCT | 1 | equal run, calls differ | call 2: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.f4a7a2dfe6262p-17', '0x1.f4a7a2ad5311dp-17', '0x1.f4a7a31 | B |
| SPEEDS_THAT_DO_NOT_ADD | 1 | equal (order) | calls differ only in order: first at call 0 [0.4 s] | O |
| A_WORLD_WHERE_THE_AXES_TALK | 1 | readings differ | calls: {'call': 0, 'python': 'set_axes', 'form': 'bend', 'argument': None}; readings: {"snapshot_path": "/handedness/vectors[0]/vector/components[2]/r | B |
