# The language cutover record: the parity run of Tiers 0 and 1

The parity run of language_spec.md Q6 (B35) over every Tier 0 and Tier 1 preset. Each program is `tests/language/corpus/tierT/KEY.scene`, the migrated programs (`worlds/tierT/` is written at the switch, M8). Command: `tools/language_parity.py --tier 0` and `--tier 1`, detached through `tools/queue_run.py`. The run is on `language/parity-fixes` merged with `origin/language/next` (main, tools-2, extremes-find); its logs are not committed.

## What is compared

1. The calls: the preset's build on `tools/scene_recorder.py` against the lowered form's calls, each bound to its parameters with the defaults applied. A quantity is compared by value, both ends (`float.hex`) and dimension; a vector by component; a built path by its builder's parts, bit for bit; a reference by the declaring body's name. Calls that leave a fresh Scene's state as it was are dropped (S36).
2. The readings: both Scenes are stepped 20 steps and `readings.snapshot` is compared as JSON. A scene with a stop is then run to it, and each watch's events and each body's final state are compared bit for bit.
3. The runs decide (the coordinator's ruling of 2026-12-01): both sides always run. The calls are compared too, and their first difference is reported beside the run's verdict. Calls that differ only in order, with equal rows, are `equal (order)` when the runs agree.

Verdicts: `equal`; `equal (order)`; `equal run, calls differ` (the runs agree, the calls do not); `readings differ` (the runs differ; ` (order)` when the calls differ only in order).

Not compared yet: the Laws table's verdicts and the evidence rows, which Q6 part 2 names.

## Counts

Before this sprint the harness stopped at the first differing call, so its counts left the readings of the calls-differ presets unseen. The table gives the counts before and after, on the same 29 and 40 presets.

| Tier | presets | equal | equal (order) | equal run, calls differ | readings differ |
|---|---|---|---|---|---|
| 0, before | 29 | 12 | 2 | 15 (calls differ) | 0 (not reached) |
| 0, after | 29 | 12 | 2 | 10 | 5 |
| 1, before | 40 | 15 | 1 | 22 (calls differ) | 2 (not reached) |
| 1, after | 40 | 17 | 1 | 9 | 13 |

Tier 0, after, by verdict: equal 12, equal (order) 2, equal run, calls differ 10, readings differ 5.

Tier 1, after, by verdict: equal 17, equal (order) 1, equal run, calls differ 9, readings differ 13.

## Causes, counted (after this sprint)

- B: 36 presets. A value: a quantity's ends. The migrator writes a measured quantity as `V +- R`, and the reader widens it symmetrically (`simulation/language_next/evaluate.py:265-271`, `Quantity.widened_by`). The preset's quantity, computed by arithmetic (2π/T, a product of two quantities, a model error), has ends that are not symmetric about its value: MOON_CENTRIPETAL's rate has its lower end 4.871019843852081e-12 below the value and its upper end 4.871037672625071e-12 above, while the printed `+- 4.871037672625071e-12` makes both 4.871037672625071e-12. The difference is 1.8e-17 on the rate (about 0.0004 % of its radius). Verified on MOON_CENTRIPETAL, HALVING_THE_STEP (the model error's size: 0x1.029a4a9bd9424p-14 against 0x1.029a4a9bd9423p-14) and PATRIOT_CLOCK (the speed's lower end); the other B presets share the first difference and were not each checked. Not fixed: a reader that calls `decimal` or `from_ends` cannot reproduce an arbitrary computed quantity; the fix is for the printer to write the ends form `V (L to U)` for an asymmetric quantity (`numbers.print_range`, whose text reads back to the same binary64 numbers, K3), which is a migrator decision; the reader needs no change. Needs the owner's word.
- F: 1 preset. A bend the program makes before set_axes (A_WORLD_WHERE_THE_AXES_TALK, call 0); readings differ. Not diagnosed beyond the first call.
- O: 3 presets. Calls differ only in order, with equal rows (CRUISING_ON_A_LATTICE, ZENO_ON_A_LATTICE, SPEEDS_THAT_DO_NOT_ADD), so the lowering's order stands (coordinator's ruling). Their runs are equal except SPEEDS_THAT_DO_NOT_ADD, which is equal (order).
- Cause A (carry_model_error before the declaration) is not an order difference: HALVING_THE_STEP and its siblings differ in the model error's size ends (cause B). Their order rule does not apply, so the group is not moved.
- Cause C is fixed (below). Cause D is cause B (the Moon's rate ends are the path's parts).
- Engine fault in `simulation/language_next/run.py`: fixed (below).

## Fixes made in this sprint

- The harness always runs both sides; the verdict is the runs', the call difference reported beside it (`tools/language_parity.py`, commit 24bc177d).
- Cause C: `add_path` gets `pole=None` from a left-out `pole` (the origin, A1.25): the lowering's `_slot_argument` with `direct=True` lowers a direct argument whose default is `origin` to None; the default record keeps `origin` (S36). `simulation/language_next/lower.py`, commit b4d5a949. CYCLOID_CUSP and STONE_FROM_THE_MAST are now equal.
- The engine fault: a body made by `add_path` has no `id`; `run.py` names it by the object `add_path` returns (`simulation/language_next/run.py`, commit b4d5a949). The 14 Tier 1 presets that stopped at E901 now run.
- The harness compares a built path's parts bit for bit (`tools/language_parity.py`).
- Cause B is not fixed (see above).

## What blocks the cutover of Tiers 0 and 1

1. Cause B (about 27 presets): the printed `+-` ends of a computed quantity are symmetric, the preset's are not. Decision needed: the printer writes the ends form for an asymmetric quantity (the owner's word). After it, re-run both tiers.
2. Cause F (A_WORLD_WHERE_THE_AXES_TALK): the program bends before set_axes; not diagnosed beyond the first call.
3. The Laws table and the evidence rows are not compared (Q6 part 2).

## Each preset

| Preset | Tier | Verdict | First difference | Cause |
|---|---|---|---|---|
| BALL_DROP | 0 | equal run, calls differ | call 3: {'call': 3, 'python': 'add_body', 'form': 'carry_model_error', 'argument': None} [6.6 s] | B |
| CAR_FROM_REST | 0 | equal | 3 calls, 3 kept on the form side [1.6 s] | |
| HALVING_THE_STEP | 0 | equal run, calls differ | call 1: {'call': 1, 'python': 'add_object', 'form': 'carry_model_error', 'argument': None} [0.0 s] | B |
| EULER_ERROR_GROWS | 0 | equal | 4 calls, 4 kept on the form side [0.1 s] | |
| TIMES_SQUARED | 0 | equal run, calls differ | call 1: {'call': 1, 'python': 'add_object', 'form': 'carry_model_error', 'argument': None} [1.3 s] | B |
| ODD_NUMBERS | 0 | equal run, calls differ | call 1: {'call': 1, 'python': 'add_object', 'form': 'carry_model_error', 'argument': None} [0.7 s] | B |
| THROWN_UP | 0 | equal run, calls differ | call 1: {'call': 1, 'python': 'add_object', 'form': 'carry_model_error', 'argument': None} [0.6 s] | B |
| LEDGE_THROW | 0 | equal run, calls differ | call 1: {'call': 1, 'python': 'add_object', 'form': 'carry_model_error', 'argument': None} [3.7 s] | B |
| BRAKING_CAR | 0 | equal | 4 calls, 4 kept on the form side [1.0 s] | |
| CRUISING | 0 | equal | 4 calls, 4 kept on the form side [0.4 s] | |
| CHASE | 0 | equal | 5 calls, 5 kept on the form side [0.6 s] | |
| HEAD_ON | 0 | equal | 5 calls, 5 kept on the form side [0.3 s] | |
| DROPPED_AND_THROWN | 0 | equal run, calls differ | call 1: {'call': 1, 'python': 'add_object', 'form': 'carry_model_error', 'argument': None} [31.2 s] | B |
| ROCKET | 0 | equal run, calls differ | call 1: {'call': 1, 'python': 'add_object', 'form': 'carry_model_error', 'argument': None} [1.0 s] | B |
| TRIP | 0 | equal | 6 calls, 6 kept on the form side [0.6 s] | |
| ADDED_ACCELERATION | 0 | equal run, calls differ | call 1: {'call': 1, 'python': 'add_object', 'form': 'carry_model_error', 'argument': None} [0.9 s] | B |
| ACHILLES_AND_THE_TORTOISE | 0 | equal | 9 calls, 9 kept on the form side [3.4 s] | |
| CHASE_ON_A_MOVING_DECK | 0 | equal | 9 calls, 9 kept on the form side [0.4 s] | |
| ONE_MEETING_ON_THREE_WORLDS | 0 | equal run, calls differ | call 1: {'call': 1, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.029a4a9bd9424p-14', '0x1.029a4a81b9b7dp-14', '0x1.029a4ab | B |
| PATRIOT_CLOCK | 0 | readings differ | calls: {'call': 2, 'method': 'add_object', 'argument': 'v', 'python': "('q', '0x1.a31999999999ap+10', '0x1.a319999999997p+10', '0x1.a31999999999dp+10' | B |
| GALILEOS_FOLIO_107V | 0 | readings differ | calls: {'call': 1, 'method': 'add_object', 'argument': 'a', 'python': "('q', '0x1.a39f704a7b5b7p-3', '0x1.a39f704a7b5aep-3', '0x1.a39f704a7b5bep-3', ' | B |
| SPEED_PROPORTIONAL_TO_DISTANCE | 0 | equal | 5 calls, 5 kept on the form side [3.6 s] | |
| GALILEOS_INCLINED_PLANE | 0 | readings differ | calls: {'call': 1, 'python': 'add_object', 'form': 'carry_model_error', 'argument': None}; readings: {"snapshot_path": "/objects[0]/a/radius/float", " | B |
| CRUISING_ON_A_LATTICE | 0 | equal (order) | calls differ only in order: first at call 0 [44.0 s] | O |
| ZENO_ON_A_LATTICE | 0 | equal (order) | calls differ only in order: first at call 0 [4.8 s] | O |
| TIME_RUN_BACKWARDS | 0 | equal | 4 calls, 4 kept on the form side [0.4 s] | |
| CLOCK_THAT_ROUNDS | 0 | readings differ | calls: {'call': 3, 'method': 'add_object', 'argument': 'v', 'python': "('q', '0x1.a31999999999ap+10', '0x1.a319999999997p+10', '0x1.a31999999999dp+10' | B |
| CLOCK_WITHOUT_A_LEAST_COUNT | 0 | readings differ | calls: {'call': 3, 'method': 'add_object', 'argument': 'v', 'python': "('q', '0x1.a31999999999ap+10', '0x1.a319999999997p+10', '0x1.a31999999999dp+10' | B |
| RANGES_THAT_MISS | 0 | equal | 4 calls, 4 kept on the form side [0.0 s] | |
| LAUNCH_45 | 1 | readings differ | calls: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.0784228de9ee4p-15', '0x1.078422734b539p-15', '0x1.078422a8 | B |
| PROJECTILE_IN_COMPONENTS | 1 | equal run, calls differ | call 2: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.076308a93a558p-14', '0x1.0763088e9f12dp-14', '0x1.076308c | B |
| SAME_UPWARD_SPEED | 1 | equal run, calls differ | call 2: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.1cb8b90e67c72p-15', '0x1.1cb8b8f1a4cbap-15', '0x1.1cb8b92 | B |
| COMPLEMENTARY_ANGLES | 1 | readings differ | calls: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.edee606c3b1fep-15', '0x1.edee603a55ebdp-15', '0x1.edee609e | B |
| ROLLED_OFF_A_TABLE | 1 | equal run, calls differ | call 2: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.fadc7dc0d2c99p-19', '0x1.fadc7d8d9f351p-19', '0x1.fadc7df | B |
| SEMI_PARABOLA | 1 | equal run, calls differ | call 2: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.1d1c06bc76916p-13', '0x1.1d1c069fa98ddp-13', '0x1.1d1c06d | B |
| MONKEY_AND_HUNTER | 1 | equal run, calls differ | call 2: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.867d75c77dd22p-15', '0x1.867d75a00ba24p-15', '0x1.867d75e | B |
| CLIFF_LAUNCH | 1 | readings differ | calls: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.a966c4f8b0e92p-14', '0x1.a966c4cdb7e7ep-14', '0x1.a966c523 | B |
| KICK_TO_THE_SIDE | 1 | readings differ | calls: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.0784228de9ee4p-15', '0x1.078422734b539p-15', '0x1.078422a8 | B |
| RIVER_CROSSING | 1 | equal | 6 calls, 6 kept on the form side [1.4 s] | |
| RAIN_AND_CAR | 1 | equal | 6 calls, 6 kept on the form side [0.4 s] | |
| SIDEWAYS_BURN | 1 | equal | 6 calls, 6 kept on the form side [3.5 s] | |
| GALILEOS_CHORDS | 1 | readings differ | calls: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.fadc7dc0d2c99p-15', '0x1.fadc7d8d9f351p-15', '0x1.fadc7df4 | B |
| SLANTED_ACCELERATION | 1 | equal run, calls differ | call 2: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.1c7685450895bp-15', '0x1.1c7685284c4a3p-15', '0x1.1c76856 | B |
| THROWN_AT_A_WALL | 1 | equal run, calls differ | call 2: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.1c7685450895bp-15', '0x1.1c7685284c4a3p-15', '0x1.1c76856 | B |
| PASSING_SHIPS | 1 | equal | 6 calls, 6 kept on the form side [1.1 s] | |
| CROSSING_STRAIGHT_OVER | 1 | equal | 6 calls, 6 kept on the form side [1.3 s] | |
| BALL_FROM_A_MOVING_CART | 1 | equal run, calls differ | call 2: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.fadc7dc0d2c99p-17', '0x1.fadc7d8d9f351p-17', '0x1.fadc7df | B |
| CLIMB_IN_A_CROSSWIND | 1 | equal | 7 calls, 7 kept on the form side [0.7 s] | |
| CATCH_ON_A_TRAIN | 1 | equal | 11 calls, 11 kept on the form side [1.8 s] | |
| FIRED_BACKWARDS_FROM_A_TRAIN | 1 | equal | 8 calls, 8 kept on the form side [1.7 s] | |
| ONE_BALL_TWO_TRAINS | 1 | equal | 7 calls, 7 kept on the form side [0.8 s] | |
| UNIFORM_CIRCLE | 1 | equal | 4 calls, 4 kept on the form side [1.4 s] | |
| WHEEL_SPUN_UP | 1 | equal | 4 calls, 4 kept on the form side [1.4 s] | |
| CAR_THROUGH_A_BEND | 1 | equal | 4 calls, 4 kept on the form side [1.2 s] | |
| PROJECTILE_DECOMPOSED | 1 | readings differ | calls: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.0784228de9ee4p-15', '0x1.078422734b539p-15', '0x1.078422a8 | B |
| CYCLOID_CUSP | 1 | equal | 4 calls, 4 kept on the form side [1.1 s] | |
| MOON_CENTRIPETAL | 1 | readings differ | calls: {'call': 2, 'method': 'add_path', 'argument': 'path', 'python': "('path', 'Path', (('centre', ('v', (('q', '0x0.0p+0', '0x0.0p+0', '0x0.0p+0',  | B |
| MOON_CENTRIPETAL_AS_NEWTON | 1 | readings differ | calls: {'call': 2, 'method': 'add_path', 'argument': 'path', 'python': "('path', 'Path', (('centre', ('v', (('q', '0x0.0p+0', '0x0.0p+0', '0x0.0p+0',  | B |
| NEWTONS_POLYGON | 1 | readings differ | calls: {'call': 2, 'method': 'add_path', 'argument': 'path', 'python': "('path', 'Path', (('centre', ('v', (('q', '0x0.0p+0', '0x0.0p+0', '0x0.0p+0',  | B |
| HUYGENS_CENTRIFUGA | 1 | readings differ | calls: {'call': 2, 'method': 'add_path', 'argument': 'path', 'python': "('path', 'Path', (('centre', ('v', (('q', '0x0.0p+0', '0x0.0p+0', '0x0.0p+0',  | B |
| S_BEND | 1 | readings differ | calls: {'call': 2, 'method': 'add_path', 'argument': 'path', 'python': "('path', 'Path', (('amplitude', ('q', '0x1.4000000000000p+4', '0x1.40000000000 | B |
| STONE_FROM_THE_MAST | 1 | equal | 7 calls, 7 kept on the form side [7.6 s] | |
| GALILEOS_FOLIO_116V_FLIGHTS | 1 | readings differ | calls: {'call': 3, 'method': 'add_body', 'argument': 'v', 'python': "('v', (('q', '0x1.12fddfddb4accp+2', '0x1.12fddfcfd0fe0p+2', '0x1.12fddfeb985b8p+ | B |
| RIGHT_HAND_WHEEL | 1 | equal | 4 calls, 4 kept on the form side [1.2 s] | |
| MIRROR_HELIX | 1 | equal | 5 calls, 5 kept on the form side [2.2 s] | |
| LEFT_HANDED_WORLD | 1 | equal | 5 calls, 5 kept on the form side [1.1 s] | |
| FLAT_CROSS_PRODUCT | 1 | equal run, calls differ | call 2: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.f4a7a2dfe6262p-17', '0x1.f4a7a2ad5311dp-17', '0x1.f4a7a31 | B |
| SPEEDS_THAT_DO_NOT_ADD | 1 | equal (order) | calls differ only in order: first at call 0 [0.4 s] | O |
| A_WORLD_WHERE_THE_AXES_TALK | 1 | readings differ | calls: {'call': 0, 'python': 'set_axes', 'form': 'bend', 'argument': None}; readings: {"snapshot_path": "/handedness/vectors[0]/vector/components[2]/r | F |
