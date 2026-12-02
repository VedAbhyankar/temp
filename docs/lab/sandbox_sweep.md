# The sandbox sweep, Tiers 0 and 1

Made by `python tools/sandbox_sweep.py` (offscreen). Each preset is loaded as the app loads it, played once its preview has arrived, and driven for about 90 frames (1.5 s). Budget per frame: 16.7 ms.

Columns: view; dt (the scene's step); sim-s that play advanced / that one step advanced; frames with a body outside the view (and the worst distance outside, px); frames over budget of the ticks taken; median, 95th percentile and worst frame (ms); faults.

| preset | view | dt (s) | play (s) | step (s) | pace (x) | out of view | over budget | median / p95 / max (ms) | faults |
|---|---|---|---|---|---|---|---|---|---|
| BALL_DROP | plane | 0.001 | 0.746 | 0.001 | 0.49 | 0/89 (0 px) | 24/89 (0 stalls) | 16.3 / 20.1 / 24.8 | lags |
| CAR_FROM_REST | track | 0.001 | 1.504 | 0.001 | 1.00 | 0/94 (0 px) | 0/94 (0 stalls) | 3.4 / 5.7 / 7.5 | none |
| HALVING_THE_STEP | track | 0.1 | 1.5 | 0.1 | 0.99 | 0/94 (0 px) | 0/94 (0 stalls) | 2.2 / 4.3 / 12.6 | none |
| EULER_ERROR_GROWS | track | 0.1 | 1.5 | 0.1 | 1.00 | 0/94 (0 px) | 0/94 (0 stalls) | 2.2 / 4.2 / 7.2 | none |
| TIMES_SQUARED | track | 0.001 | 1.504 | 0.001 | 0.99 | 0/94 (0 px) | 0/94 (0 stalls) | 4.0 / 11.8 / 15.0 | none |
| ODD_NUMBERS | track | 0.001 | 1.504 | 0.001 | 1.00 | 0/94 (0 px) | 0/94 (0 stalls) | 3.5 / 5.8 / 6.8 | none |
| THROWN_UP | track | 0.001 | 1.504 | 0.001 | 0.99 | 0/94 (0 px) | 0/94 (0 stalls) | 4.1 / 6.4 / 8.2 | none |
| LEDGE_THROW | track | 0.0001 | 1.313 | 0.0001 | 0.86 | 0/94 (0 px) | 3/94 (0 stalls) | 15.2 / 16.1 / 19.3 | none |
| BRAKING_CAR | track | 0.001 | 1.505 | 0.001 | 1.00 | 0/94 (0 px) | 0/94 (0 stalls) | 3.9 / 6.3 / 7.2 | none |
| CRUISING | track | 0.01 | 1.5 | 0.01 | 1.00 | 0/94 (0 px) | 0/94 (0 stalls) | 2.4 / 4.3 / 4.9 | none |
| CHASE | track | 0.01 | 1.5 | 0.01 | 0.99 | 0/94 (0 px) | 0/94 (0 stalls) | 2.8 / 4.8 / 7.6 | none |
| HEAD_ON | track | 0.01 | 1.5 | 0.01 | 0.99 | 0/94 (0 px) | 0/94 (0 stalls) | 3.2 / 5.5 / 5.8 | none |
| DROPPED_AND_THROWN | track | 0.0001 | 0.79 | 0.0001 | 0.52 | 0/94 (0 px) | 5/94 (0 stalls) | 15.2 / 16.3 / 18.8 | lags |
| ROCKET | track | 0.01 | 1.5 | 0.01 | 0.99 | 0/94 (0 px) | 0/94 (0 stalls) | 2.5 / 4.3 / 4.7 | none |
| TRIP | track | 0.01 | 1.5 | 0.01 | 0.99 | 0/94 (0 px) | 0/94 (0 stalls) | 2.6 / 4.5 / 5.1 | none |
| ADDED_ACCELERATION | track | 0.001 | 1.504 | 0.001 | 1.00 | 0/94 (0 px) | 0/94 (0 stalls) | 4.3 / 6.8 / 8.6 | none |
| ACHILLES_AND_THE_TORTOISE | track | 0.001 | 1.504 | 0.001 | 1.00 | 0/94 (0 px) | 0/94 (0 stalls) | 4.2 / 8.9 / 13.1 | none |
| CHASE_ON_A_MOVING_DECK | track | 0.01 | 1.5 | 0.01 | 0.99 | 0/94 (0 px) | 0/94 (0 stalls) | 4.1 / 6.5 / 7.2 | none |
| ONE_MEETING_ON_THREE_WORLDS | track | 0.001 | 1.2 | 0.001 | 0.80 | 0/75 (0 px) | 7/75 (0 stalls) | 8.2 / 19.2 / 28.5 | none |
| PATRIOT_CLOCK | track | 360 | 3.384e+04 | 360 | 22442.33 | 0/94 (0 px) | 1/94 (0 stalls) | 3.0 / 5.6 / 21.9 | none |
| GALILEOS_FOLIO_107V | track | 0.001 | 1.504 | 0.001 | 1.00 | 0/94 (0 px) | 0/94 (0 stalls) | 4.9 / 8.5 / 12.4 | none |
| SPEED_PROPORTIONAL_TO_DISTANCE | track | 0.001 | 1.5 | 0.001 | 0.99 | 0/83 (0 px) | 9/83 (5 stalls) | 12.6 / 26.5 / 60.7 | hitches |
| GALILEOS_INCLINED_PLANE | track | 0.001 | 1.504 | 0.001 | 1.00 | 0/94 (0 px) | 8/94 (0 stalls) | 5.1 / 18.0 / 20.0 | none |
| CRUISING_SWEEP | track | 0.01 | 1.5 | 0.01 | 0.99 | 0/94 (0 px) | 0/94 (0 stalls) | 2.7 / 7.4 / 8.2 | none |
| TWO_CARS_THAT_MAY_HAVE_MET | track | 0.01 | 1.5 | 0.01 | 1.00 | 0/94 (0 px) | 0/94 (0 stalls) | 2.9 / 5.2 / 5.4 | none |
| MEETING_OF_RANGES | track | 0.001 | 1.504 | 0.001 | 1.00 | 0/94 (0 px) | 0/94 (0 stalls) | 4.6 / 7.2 / 9.7 | none |
| CHASE_AT_EQUAL_SPEEDS | track | 0.01 | 1.5 | 0.01 | 0.99 | 0/94 (0 px) | 0/94 (0 stalls) | 2.6 / 4.7 / 9.6 | none |
| RANGE_IN_MOTION | track | 0.001 | 1.488 | 0.001 | 0.99 | 0/93 (0 px) | 1/93 (0 stalls) | 3.7 / 6.1 / 17.0 | none |
| GALILEOS_TRUNCATED_ROOTS | track | 0.001 | 0.001 | 0.001 | 0.00 | 0/1 (0 px) | 0/1 (0 stalls) | 5.5 / 5.5 / 5.5 | none |
| RANGE_BY_ITS_INPUT | track | 0.001 | 1.505 | 0.001 | 1.00 | 0/94 (0 px) | 4/94 (0 stalls) | 4.8 / 11.8 / 20.4 | none |
| GALILEOS_SHIP_CABIN | track | 0.001 | 0.8 | 0.001 | 0.53 | 0/50 (0 px) | 0/50 (0 stalls) | 5.7 / 9.6 / 14.5 | none |
| DECK_SPEED_SWEEP | track | 0.001 | 0.8 | 0.001 | 0.53 | 0/46 (0 px) | 10/46 (5 stalls) | 15.8 / 42.8 / 86.2 | hitches |
| SHIP_THAT_FLUTTERS | track | 0.001 | 0.8 | 0.001 | 0.53 | 0/50 (0 px) | 0/50 (0 stalls) | 3.5 / 10.5 / 15.9 | none |
| ZENO_SPEED_RATIOS | track | 0.001 | 1.504 | 0.001 | 1.00 | 0/94 (0 px) | 4/94 (0 stalls) | 5.3 / 15.3 / 22.7 | none |
| TORTOISE_SPEEDS_UP | track | 0.001 | 1.504 | 0.001 | 1.00 | 0/94 (0 px) | 0/94 (0 stalls) | 4.9 / 9.1 / 12.1 | none |
| TIMED_FINISH | track | 0.01 | 1.5 | 0.01 | 1.00 | 0/94 (0 px) | 1/94 (0 stalls) | 3.2 / 5.6 / 17.0 | none |
| LAUNCH_45 | plane | 0.001 | 1.489 | 0.001 | 0.99 | 0/93 (0 px) | 2/93 (0 stalls) | 2.7 / 14.6 / 17.4 | none |
| PROJECTILE_IN_COMPONENTS | plane | 0.001 | 1.504 | 0.001 | 1.00 | 0/94 (0 px) | 14/94 (0 stalls) | 2.6 / 19.5 / 24.2 | none |
| SAME_UPWARD_SPEED | plane | 0.001 | 1.496 | 0.001 | 0.98 | 0/94 (0 px) | 18/94 (0 stalls) | 4.5 / 22.1 / 28.9 | none |
| COMPLEMENTARY_ANGLES | plane | 0.0005 | 0.7965 | 0.0005 | 0.52 | 0/75 (0 px) | 12/75 (9 stalls) | 15.6 / 43.5 / 63.0 | hitches, lags |
| ROLLED_OFF_A_TABLE | plane | 0.0001 | 0.403 | 0.0001 | 0.27 | 0/89 (0 px) | 14/89 (0 stalls) | 15.5 / 21.6 / 31.4 | lags |
| SEMI_PARABOLA | plane | 0.001 | 1.504 | 0.001 | 1.00 | 0/94 (0 px) | 11/94 (0 stalls) | 2.6 / 19.2 / 22.6 | none |
| MONKEY_AND_HUNTER | plane | 0.0001 | 0.3996 | 0.0001 | 0.26 | 0/87 (0 px) | 17/87 (0 stalls) | 15.6 / 23.6 / 30.4 | lags |
| CLIFF_LAUNCH | plane | 0.001 | 1.504 | 0.001 | 1.00 | 0/94 (0 px) | 1/94 (0 stalls) | 2.7 / 15.2 / 17.3 | none |
| KICK_TO_THE_SIDE | solid | 0.001 | 1.503 | 0.001 | 0.99 | 0/76 (0 px) | 12/76 (9 stalls) | 6.3 / 43.7 / 71.2 | hitches |
| RIVER_CROSSING | plane | 0.01 | 1.5 | 0.01 | 0.99 | 0/94 (0 px) | 1/94 (0 stalls) | 0.6 / 13.5 / 23.2 | none |
| RAIN_AND_CAR | plane | 0.01 | 1.5 | 0.01 | 0.99 | 0/94 (0 px) | 0/94 (0 stalls) | 0.7 / 12.0 / 13.0 | none |
| SIDEWAYS_BURN | plane | 0.001 | 1.505 | 0.001 | 1.00 | 0/94 (0 px) | 1/94 (0 stalls) | 2.4 / 12.7 / 19.9 | none |
| GALILEOS_CHORDS | plane | 0.001 | 1.504 | 0.001 | 0.99 | 0/90 (0 px) | 16/90 (3 stalls) | 6.7 / 24.3 / 37.8 | none |
| SLANTED_ACCELERATION | plane | 0.001 | 1.495 | 0.001 | 0.99 | 0/91 (0 px) | 13/91 (1 stalls) | 2.9 / 22.2 / 40.4 | none |
| THROWN_AT_A_WALL | plane | 0.001 | 1.504 | 0.001 | 1.00 | 0/94 (0 px) | 2/94 (0 stalls) | 2.7 / 15.4 / 20.6 | none |
| PASSING_SHIPS | plane | 0.01 | 1.5 | 0.01 | 0.99 | 0/94 (0 px) | 0/94 (0 stalls) | 0.7 / 9.8 / 11.0 | none |
| CROSSING_STRAIGHT_OVER | plane | 0.01 | 1.5 | 0.01 | 0.99 | 0/94 (0 px) | 1/94 (0 stalls) | 0.7 / 10.4 / 29.7 | none |
| BALL_FROM_A_MOVING_CART | plane | 0.0005 | 1.49 | 0.0005 | 0.99 | 0/87 (0 px) | 14/87 (2 stalls) | 11.5 / 30.5 / 40.4 | none |
| CLIMB_IN_A_CROSSWIND | solid | 0.1 | 1.5 | 0.1 | 0.99 | 0/94 (0 px) | 0/94 (0 stalls) | 0.5 / 9.2 / 10.2 | none |
| CATCH_ON_A_TRAIN | plane | 0.001 | 1.2 | 0.001 | 0.79 | 0/64 (0 px) | 11/64 (8 stalls) | 15.7 / 42.2 / 61.3 | hitches |
| FIRED_BACKWARDS_FROM_A_TRAIN | plane | 0.001 | 1.5 | 0.001 | 0.99 | 0/88 (0 px) | 15/88 (2 stalls) | 6.6 / 26.4 / 66.5 | none |
| ONE_BALL_TWO_TRAINS | plane | 0.001 | 1.001 | 0.001 | 0.66 | 0/55 (0 px) | 10/55 (6 stalls) | 6.5 / 34.6 / 41.1 | hitches |
| UNIFORM_CIRCLE | plane | 0.01 | 1.5 | 0.01 | 0.99 | 0/94 (0 px) | 4/94 (0 stalls) | 0.1 / 15.6 / 17.4 | none |
| WHEEL_SPUN_UP | plane | 0.01 | 1.48 | 0.01 | 0.98 | 0/93 (0 px) | 15/93 (0 stalls) | 0.2 / 24.3 / 28.3 | none |
| CAR_THROUGH_A_BEND | plane | 0.01 | 1.49 | 0.01 | 0.97 | 0/91 (0 px) | 2/91 (2 stalls) | 0.2 / 14.7 / 47.5 | none |
| PROJECTILE_DECOMPOSED | plane | 0.001 | 1.504 | 0.001 | 0.99 | 0/94 (0 px) | 0/94 (0 stalls) | 3.2 / 8.6 / 11.3 | none |
| CYCLOID_CUSP | plane | 0.001 | 0.628 | 0.001 | 0.42 | 0/40 (0 px) | 1/40 (0 stalls) | 0.4 / 13.1 / 27.1 | none |
| MOON_CENTRIPETAL | plane | 3600 | 3.384e+05 | 3.6e+03 | 223249.20 | 0/94 (0 px) | 0/94 (0 stalls) | 0.1 / 13.8 / 15.5 | none |
| MOON_CENTRIPETAL_AS_NEWTON | plane | 3600 | 3.384e+05 | 3.6e+03 | 223018.99 | 0/94 (0 px) | 1/94 (0 stalls) | 0.2 / 15.5 / 18.0 | none |
| NEWTONS_POLYGON | plane | 3600 | 3.384e+05 | 3.6e+03 | 224301.13 | 0/94 (0 px) | 1/94 (0 stalls) | 0.2 / 12.0 / 24.4 | none |
| HUYGENS_CENTRIFUGA | plane | 0.001 | 1.487 | 0.001 | 0.98 | 0/93 (0 px) | 18/93 (0 stalls) | 2.5 / 24.1 / 27.6 | none |
| S_BEND | plane | 0.01 | 1.5 | 0.01 | 0.99 | 0/94 (0 px) | 0/94 (0 stalls) | 0.2 / 9.2 / 9.5 | none |
| STONE_FROM_THE_MAST | plane | 0.001 | 0.615 | 0.001 | 0.40 | 0/78 (0 px) | 24/78 (2 stalls) | 16.3 / 25.4 / 170.0 | lags |
| GALILEOS_FOLIO_116V_FLIGHTS | plane | 0.0005 | 0.0375 | 0.0005 | 0.02 | 0/44 (0 px) | 40/44 (4 stalls) | 29.9 / 60.3 / 64.4 | few-ticks, hitches, under-60fps, lags |
| RIGHT_HAND_WHEEL | solid | 0.001 | 1.494 | 0.001 | 0.98 | 0/92 (0 px) | 1/92 (1 stalls) | 0.4 / 13.5 / 36.3 | none |
| MIRROR_HELIX | solid | 0.001 | 1.488 | 0.001 | 0.98 | 0/93 (0 px) | 14/93 (0 stalls) | 0.4 / 20.9 / 23.3 | none |
| LEFT_HANDED_WORLD | solid | 0.001 | 1.504 | 0.001 | 0.99 | 0/94 (0 px) | 2/94 (0 stalls) | 0.4 / 14.2 / 17.1 | none |
| FLAT_CROSS_PRODUCT | plane | 0.001 | 1.504 | 0.001 | 1.00 | 0/94 (0 px) | 2/94 (0 stalls) | 2.6 / 15.2 / 21.1 | none |
| SPEEDS_THAT_DO_NOT_ADD | plane | 0.01 | 1.5 | 0.01 | 0.99 | 0/94 (0 px) | 0/94 (0 stalls) | 1.0 / 14.3 / 16.2 | none |
| CRUISING_ON_A_LATTICE | track | 0.001 | 1.504 | 0.001 | 1.00 | 0/94 (0 px) | 0/94 (0 stalls) | 6.1 / 9.5 / 13.4 | none |
| ZENO_ON_A_LATTICE | track | 0.001 | 1.504 | 0.001 | 1.00 | 0/94 (0 px) | 0/94 (0 stalls) | 6.3 / 9.8 / 15.0 | none |
| TIME_RUN_BACKWARDS | track | -0.001 | 1.504 | 0.001 | 0.98 | 0/94 (0 px) | 0/94 (0 stalls) | 1.5 / 13.1 / 14.6 | none |
| CLOCK_THAT_ROUNDS | track | 360 | 3.384e+04 | 360 | 22440.32 | 0/94 (0 px) | 0/94 (0 stalls) | 2.4 / 4.8 / 5.8 | none |
| CLOCK_WITHOUT_A_LEAST_COUNT | track | 360 | 3.384e+04 | 360 | 22441.74 | 0/94 (0 px) | 0/94 (0 stalls) | 2.5 / 4.8 / 5.2 | none |
| RANGES_THAT_MISS | track | 0.1 | 1.3 | 0.1 | 0.86 | 0/82 (0 px) | 0/82 (0 stalls) | 2.1 / 4.0 / 4.8 | none |
| A_WORLD_WHERE_THE_AXES_TALK | plane | 0.01 | 1.5 | 0.01 | 0.99 | 0/94 (0 px) | 0/94 (0 stalls) | 0.7 / 10.0 / 12.8 | none |
| VERTICAL_THROW_APEX | plane | 0.001 | 1.504 | 0.001 | 1.00 | 0/94 (0 px) | 0/94 (0 stalls) | 2.5 / 13.5 / 16.4 | none |
| AIR_PREVIEW | plane | 0.001 | 1.5 | 0.001 | 0.99 | 0/94 (0 px) | 4/94 (0 stalls) | 3.2 / 16.3 / 21.2 | none |
| GALILEOS_CANNON_ON_THE_TOWER | plane | 0.001 | 1.487 | 0.001 | 0.98 | 0/74 (0 px) | 10/74 (9 stalls) | 15.3 / 47.8 / 71.9 | hitches |
| LONG_SHOT | plane | 0.001 | 1.506 | 0.001 | 0.99 | 0/90 (0 px) | 15/90 (2 stalls) | 6.5 / 27.6 / 39.2 | none |
| YBC_7289_DIAGONAL | plane | 0.001 | 0.001 | 0.001 | 0.00 | 0/1 (0 px) | 0/1 (0 stalls) | 4.1 / 4.1 / 4.1 | none |
| NORMS_AROUND_THE_CIRCLE | plane | 0.01 | 1 | 0.01 | 0.66 | 0/63 (0 px) | 10/63 (0 stalls) | 1.7 / 20.0 / 23.6 | none |
| TWO_NORMS_AT_ONCE | plane | 0.001 | 1.48 | 0.001 | 0.98 | 0/93 (0 px) | 13/93 (0 stalls) | 4.7 / 18.9 / 25.2 | none |
| TAXICAB_CIRCLE | plane | 0.001 | 1.504 | 0.001 | 1.00 | 0/94 (0 px) | 0/94 (0 stalls) | 2.6 / 7.0 / 8.7 | none |
| HUYGENS_THEOREMS_ON_CIRCLES | plane | 0.001 | 0.334 | 0.001 | 0.22 | 0/17 (0 px) | 2/17 (2 stalls) | 2.5 / 88.9 / 108.6 | hitches |
| ACCELERATION_OFF_CENTRE | plane | 0.001 | 1.504 | 0.001 | 0.99 | 0/94 (0 px) | 1/94 (0 stalls) | 0.4 / 15.1 / 16.8 | none |
| CYCLOID_EVOLUTE | plane | 0.001 | 1.504 | 0.001 | 0.99 | 0/94 (0 px) | 0/94 (0 stalls) | 0.4 / 13.7 / 15.7 | none |
| HANDEDNESS_SWEEP | solid | 0.001 | 0.786 | 0.001 | 0.52 | 0/46 (0 px) | 8/46 (4 stalls) | 0.4 / 35.0 / 36.2 | hitches |

## Faults by kind

- few-ticks: 1
- hitches: 10
- lags: 7
- under-60fps: 1
- presets with no fault: 79 of 94
