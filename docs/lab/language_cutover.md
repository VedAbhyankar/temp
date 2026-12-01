# The language cutover record: the parity run of Tiers 0 and 1

The parity run of language_spec.md Q6 (B35) over every Tier 0 and Tier 1 preset. Each program is `tests/language/corpus/tierT/KEY.scene`, the migrated programs (`worlds/tierT/` is written at the switch, M8). Command: `tools/language_parity.py --tier 0` and `--tier 1`, detached through `tools/queue_run.py`. Logs: `logs/language_parity_tier0/` and `logs/language_parity_tier1/` (`parity.tsv`, `parity.json`).

## What is compared

1. The calls: the preset's build on `tools/scene_recorder.py` against the lowered form's calls, each bound to its parameters with the defaults applied. A quantity is compared by value, both ends (`float.hex`) and dimension; a vector by component; a reference by the declaring body's name. Calls that leave a fresh Scene's state as it was are dropped (S36).
2. The readings: both Scenes are stepped 20 steps and `readings.snapshot` is compared as JSON. A scene with a stop is then run to it, and each watch's events and each body's final state are compared bit for bit.
3. Calls that differ only in order, with equal readings, are `equal (order)` (the coordinator's ruling, 2026-12-01). The lowering's order stands.

Not compared yet: the Laws table's verdicts and the evidence rows, which Q6 part 2 names.

## Counts

| Tier | presets | equal | equal (order) | calls differ | readings differ |
|---|---|---|---|---|---|
| 0 | 29 | 12 | 2 | 15 | 0 |
| 1 | 40 | 15 | 1 | 22 | 2 |

## Causes, counted

- A: 10 preset(s). order: the lowering makes carry_model_error (group 8) before the declaration (group 9), the preset after it. The run stops at the first call, so the values behind the order are not yet compared.
- B: 22 preset(s). a value: a quantity's ends differ from the preset's by one unit in the last place, the lowering's outward rounding of the program's text (B15a) against the preset's own ends. Not fixed.
- C: 3 preset(s). a default: the preset passes no pole to add_path (None) and the lowering supplies a zero vector. To check in the lowering's default records.
- D: 2 preset(s). readings: the calls agree, the 20-step snapshot differs at one component. Not diagnosed.
- E: 1 preset(s). a value: add_object's a (a vector) differs. Not diagnosed.
- F: 1 preset(s). a bend the program makes first, where the preset calls set_axes first. Not diagnosed.
- Engine fault in `simulation/language_next/run.py`: a body made by `add_path` has no `id`, so `names[(body, NAME)] = result.id` fails and the run reports E901. Fourteen Tier 1 presets stopped at it in the harness before the harness named such a body by its object. Not fixed in the engine.

## Fixes made

No fix in the lowering or the migrator: none of the causes above was small enough to change in this run. The commits on `language/parity` are the tool (e85cfe2b), the order rule (c0b01aad) and the id-less body naming in the harness (d00dc871).

## What blocks the cutover of Tier 0

1. Cause A (10 presets): the group order of carry_model_error. Whether it changes a run is not yet known. Moving group 8 after the declarations is the coordinator's call (M15).
2. Cause B (5 presets in Tier 0): one-unit differences in quantity ends. The outward rounding of B15a against the preset's own ends needs a decision before these are equal.

## Each preset

| Preset | Tier | Verdict | First difference | Cause |
|---|---|---|---|---|
| BALL_DROP | 0 | calls differ | call 3: {'call': 3, 'python': 'add_body', 'form': 'carry_model_error', 'argument': None} | A |
| CAR_FROM_REST | 0 | equal | 3 calls, 3 kept on the form side |  |
| HALVING_THE_STEP | 0 | calls differ | call 1: {'call': 1, 'python': 'add_object', 'form': 'carry_model_error', 'argument': None} | A |
| EULER_ERROR_GROWS | 0 | equal | 4 calls, 4 kept on the form side |  |
| TIMES_SQUARED | 0 | calls differ | call 1: {'call': 1, 'python': 'add_object', 'form': 'carry_model_error', 'argument': None} | A |
| ODD_NUMBERS | 0 | calls differ | call 1: {'call': 1, 'python': 'add_object', 'form': 'carry_model_error', 'argument': None} | A |
| THROWN_UP | 0 | calls differ | call 1: {'call': 1, 'python': 'add_object', 'form': 'carry_model_error', 'argument': None} | A |
| LEDGE_THROW | 0 | calls differ | call 1: {'call': 1, 'python': 'add_object', 'form': 'carry_model_error', 'argument': None} | A |
| BRAKING_CAR | 0 | equal | 4 calls, 4 kept on the form side |  |
| CRUISING | 0 | equal | 4 calls, 4 kept on the form side |  |
| CHASE | 0 | equal | 5 calls, 5 kept on the form side |  |
| HEAD_ON | 0 | equal | 5 calls, 5 kept on the form side |  |
| DROPPED_AND_THROWN | 0 | calls differ | call 1: {'call': 1, 'python': 'add_object', 'form': 'carry_model_error', 'argument': None} | A |
| ROCKET | 0 | calls differ | call 1: {'call': 1, 'python': 'add_object', 'form': 'carry_model_error', 'argument': None} | A |
| TRIP | 0 | equal | 6 calls, 6 kept on the form side |  |
| ADDED_ACCELERATION | 0 | calls differ | call 1: {'call': 1, 'python': 'add_object', 'form': 'carry_model_error', 'argument': None} | A |
| ACHILLES_AND_THE_TORTOISE | 0 | equal | 9 calls, 9 kept on the form side |  |
| CHASE_ON_A_MOVING_DECK | 0 | equal | 9 calls, 9 kept on the form side |  |
| ONE_MEETING_ON_THREE_WORLDS | 0 | calls differ | call 1: {'call': 1, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.029a4a9bd9424p-14', '0x1.029a4a81b9b7dp-14', '0x1.029a4ab | B |
| PATRIOT_CLOCK | 0 | calls differ | call 2: {'call': 2, 'method': 'add_object', 'argument': 'v', 'python': "('q', '0x1.a31999999999ap+10', '0x1.a319999999997p+10', '0x1.a31999999999dp+10 | B |
| GALILEOS_FOLIO_107V | 0 | calls differ | call 1: {'call': 1, 'method': 'add_object', 'argument': 'a', 'python': "('q', '0x1.a39f704a7b5b7p-3', '0x1.a39f704a7b5aep-3', '0x1.a39f704a7b5bep-3',  | B |
| SPEED_PROPORTIONAL_TO_DISTANCE | 0 | equal | 5 calls, 5 kept on the form side |  |
| GALILEOS_INCLINED_PLANE | 0 | calls differ | call 1: {'call': 1, 'python': 'add_object', 'form': 'carry_model_error', 'argument': None} | A |
| CRUISING_ON_A_LATTICE | 0 | equal (order) | calls differ only in order: first at call 0 |  |
| ZENO_ON_A_LATTICE | 0 | equal (order) | calls differ only in order: first at call 0 |  |
| TIME_RUN_BACKWARDS | 0 | equal | 4 calls, 4 kept on the form side |  |
| CLOCK_THAT_ROUNDS | 0 | calls differ | call 3: {'call': 3, 'method': 'add_object', 'argument': 'v', 'python': "('q', '0x1.a31999999999ap+10', '0x1.a319999999997p+10', '0x1.a31999999999dp+10 | B |
| CLOCK_WITHOUT_A_LEAST_COUNT | 0 | calls differ | call 3: {'call': 3, 'method': 'add_object', 'argument': 'v', 'python': "('q', '0x1.a31999999999ap+10', '0x1.a319999999997p+10', '0x1.a31999999999dp+10 | B |
| RANGES_THAT_MISS | 0 | equal | 4 calls, 4 kept on the form side |  |
| LAUNCH_45 | 1 | calls differ | call 2: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.0784228de9ee4p-15', '0x1.078422734b539p-15', '0x1.078422a | B |
| PROJECTILE_IN_COMPONENTS | 1 | calls differ | call 2: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.076308a93a558p-14', '0x1.0763088e9f12dp-14', '0x1.076308c | B |
| SAME_UPWARD_SPEED | 1 | calls differ | call 2: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.1cb8b90e67c72p-15', '0x1.1cb8b8f1a4cbap-15', '0x1.1cb8b92 | B |
| COMPLEMENTARY_ANGLES | 1 | calls differ | call 2: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.edee606c3b1fep-15', '0x1.edee603a55ebdp-15', '0x1.edee609 | B |
| ROLLED_OFF_A_TABLE | 1 | calls differ | call 2: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.fadc7dc0d2c99p-19', '0x1.fadc7d8d9f351p-19', '0x1.fadc7df | B |
| SEMI_PARABOLA | 1 | calls differ | call 2: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.1d1c06bc76916p-13', '0x1.1d1c069fa98ddp-13', '0x1.1d1c06d | B |
| MONKEY_AND_HUNTER | 1 | calls differ | call 2: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.867d75c77dd22p-15', '0x1.867d75a00ba24p-15', '0x1.867d75e | B |
| CLIFF_LAUNCH | 1 | calls differ | call 2: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.a966c4f8b0e92p-14', '0x1.a966c4cdb7e7ep-14', '0x1.a966c52 | B |
| KICK_TO_THE_SIDE | 1 | calls differ | call 2: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.0784228de9ee4p-15', '0x1.078422734b539p-15', '0x1.078422a | B |
| RIVER_CROSSING | 1 | equal | 6 calls, 6 kept on the form side |  |
| RAIN_AND_CAR | 1 | equal | 6 calls, 6 kept on the form side |  |
| SIDEWAYS_BURN | 1 | equal | 6 calls, 6 kept on the form side |  |
| GALILEOS_CHORDS | 1 | calls differ | call 2: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.fadc7dc0d2c99p-15', '0x1.fadc7d8d9f351p-15', '0x1.fadc7df | B |
| SLANTED_ACCELERATION | 1 | calls differ | call 2: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.1c7685450895bp-15', '0x1.1c7685284c4a3p-15', '0x1.1c76856 | B |
| THROWN_AT_A_WALL | 1 | calls differ | call 2: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.1c7685450895bp-15', '0x1.1c7685284c4a3p-15', '0x1.1c76856 | B |
| PASSING_SHIPS | 1 | equal | 6 calls, 6 kept on the form side |  |
| CROSSING_STRAIGHT_OVER | 1 | equal | 6 calls, 6 kept on the form side |  |
| BALL_FROM_A_MOVING_CART | 1 | calls differ | call 2: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.fadc7dc0d2c99p-17', '0x1.fadc7d8d9f351p-17', '0x1.fadc7df | B |
| CLIMB_IN_A_CROSSWIND | 1 | equal | 7 calls, 7 kept on the form side |  |
| CATCH_ON_A_TRAIN | 1 | equal | 11 calls, 11 kept on the form side |  |
| FIRED_BACKWARDS_FROM_A_TRAIN | 1 | equal | 8 calls, 8 kept on the form side |  |
| ONE_BALL_TWO_TRAINS | 1 | equal | 7 calls, 7 kept on the form side |  |
| UNIFORM_CIRCLE | 1 | equal | 4 calls, 4 kept on the form side |  |
| WHEEL_SPUN_UP | 1 | equal | 4 calls, 4 kept on the form side |  |
| CAR_THROUGH_A_BEND | 1 | equal | 4 calls, 4 kept on the form side |  |
| PROJECTILE_DECOMPOSED | 1 | calls differ | call 2: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.0784228de9ee4p-15', '0x1.078422734b539p-15', '0x1.078422a | B |
| CYCLOID_CUSP | 1 | calls differ | call 2: {'call': 2, 'method': 'add_path', 'argument': 'pole', 'python': 'None', 'form': "('v', (('q', '0x0.0p+0', '0x0.0p+0', '0x0.0p+0', 'Dimension(l | C |
| MOON_CENTRIPETAL | 1 | readings differ | {"snapshot_path": "/handedness/vectors[0]/vector/components[2]/radius/float", "python": "'0x1.7f1a3532ee000p-30'", "form": "'0x1.7f1a353bc9000p-30'",  | D |
| MOON_CENTRIPETAL_AS_NEWTON | 1 | readings differ | {"snapshot_path": "/handedness/vectors[0]/vector/components[2]/radius/float", "python": "'0x1.5000000000000p-66'", "form": "'0x1.8000000000000p-66'",  | D |
| NEWTONS_POLYGON | 1 | calls differ | call 6: {'call': 6, 'method': 'stop_at_time', 'argument': 'time', 'python': "('q', '0x1.2028970a3d70ap+21', '0x1.2028747ae147ap+21', '0x1.2028b9999999 | B |
| HUYGENS_CENTRIFUGA | 1 | calls differ | call 3: {'call': 3, 'method': 'add_object', 'argument': 'a', 'python': "('v', (('q', '0x0.0p+0', '0x0.0p+0', '0x0.0p+0', 'Dimension(length=1, time=-2) | E |
| S_BEND | 1 | calls differ | call 2: {'call': 2, 'method': 'add_path', 'argument': 'pole', 'python': 'None', 'form': "('v', (('q', '0x0.0p+0', '0x0.0p+0', '0x0.0p+0', 'Dimension(l | C |
| STONE_FROM_THE_MAST | 1 | calls differ | call 3: {'call': 3, 'method': 'add_path', 'argument': 'pole', 'python': 'None', 'form': "('v', (('q', '0x0.0p+0', '0x0.0p+0', '0x0.0p+0', 'Dimension(l | C |
| GALILEOS_FOLIO_116V_FLIGHTS | 1 | calls differ | call 3: {'call': 3, 'method': 'add_body', 'argument': 'v', 'python': "('v', (('q', '0x1.12fddfddb4accp+2', '0x1.12fddfcfd0fe0p+2', '0x1.12fddfeb985b8p | B |
| RIGHT_HAND_WHEEL | 1 | equal | 4 calls, 4 kept on the form side |  |
| MIRROR_HELIX | 1 | equal | 5 calls, 5 kept on the form side |  |
| LEFT_HANDED_WORLD | 1 | equal | 5 calls, 5 kept on the form side |  |
| FLAT_CROSS_PRODUCT | 1 | calls differ | call 2: {'call': 2, 'method': 'carry_model_error', 'argument': 'size', 'python': "('q', '0x1.f4a7a2dfe6262p-17', '0x1.f4a7a2ad5311dp-17', '0x1.f4a7a31 | B |
| SPEEDS_THAT_DO_NOT_ADD | 1 | equal (order) | calls differ only in order: first at call 0 |  |
| A_WORLD_WHERE_THE_AXES_TALK | 1 | calls differ | call 0: {'call': 0, 'python': 'set_axes', 'form': 'bend', 'argument': None} | F |
