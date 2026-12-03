# The sandbox sweep, Tiers 0 and 1

Made by `python tools/sandbox_sweep.py` (offscreen). Each preset is loaded as the app loads it, played once its preview has arrived, and driven for about 90 frames (1.5 s). Budget per frame: 16.7 ms.

Columns: view; dt (the scene's step); sim-s that play advanced / that one step advanced; where play drew from (the live scene, or the preview run recorded by the engine, with the stepping the live scene owes at the end, which a pause pays in slices); frames with a body outside the view (and the worst distance outside, px); frames over budget of the ticks taken; median, 95th percentile and worst frame (ms; the CPU time of the window's thread, so that other work on the machine does not inflate it); faults.

| preset | view | dt (s) | play (s) | step (s) | pace (x) | shown from | out of view | over budget | median / p95 / max (ms) | faults |
|---|---|---|---|---|---|---|---|---|---|---|
| BALL_DROP | plane | 0.001 | 1.496 | 0.001 | 0.99 | recording (live owes 1.8 s) | 0/94 (0 px) | 1/94 (0 stalls) | 5.2 / 5.7 / 19.7 | none |
| CAR_FROM_REST | track | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 4.1 / 6.0 / 7.2 | none |
| HALVING_THE_STEP | track | 0.1 | 1.5 | 0.1 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.4 / 4.5 / 6.2 | none |
| EULER_ERROR_GROWS | track | 0.1 | 1.5 | 0.1 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.5 / 4.7 / 6.4 | none |
| TIMES_SQUARED | track | 0.001 | 1.504 | 0.001 | 1.00 | recording (live owes 2.0 s) | 0/94 (0 px) | 0/94 (0 stalls) | 1.5 / 1.7 / 2.0 | none |
| ODD_NUMBERS | track | 0.001 | 1.505 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 4.1 / 6.3 / 6.7 | none |
| THROWN_UP | track | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 4.4 / 6.5 / 7.3 | none |
| LEDGE_THROW | track | 0.0001 | 1.505 | 0.0001 | 1.00 | recording (live owes 2.8 s) | 0/94 (0 px) | 0/94 (0 stalls) | 1.3 / 1.5 / 1.7 | none |
| BRAKING_CAR | track | 0.001 | 1.505 | 0.001 | 1.00 | recording (live owes 1.6 s) | 0/94 (0 px) | 0/94 (0 stalls) | 1.1 / 1.3 / 2.6 | none |
| CRUISING | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 3.0 / 5.3 / 5.6 | none |
| CHASE | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 3.2 / 5.5 / 6.1 | none |
| HEAD_ON | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 3.2 / 5.5 / 5.9 | none |
| DROPPED_AND_THROWN | track | 0.0001 | 1 | 0.0001 | 0.66 | recording (live owes 1.0 s) | 0/63 (0 px) | 0/63 (0 stalls) | 1.1 / 1.3 / 4.0 | none |
| ROCKET | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 3.2 / 5.6 / 6.1 | none |
| TRIP | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.5 / 4.8 / 5.2 | none |
| ADDED_ACCELERATION | track | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 4.3 / 6.5 / 7.2 | none |
| ACHILLES_AND_THE_TORTOISE | track | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 4.3 / 8.6 / 9.3 | none |
| CHASE_ON_A_MOVING_DECK | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.7 / 7.7 / 8.9 | none |
| ONE_MEETING_ON_THREE_WORLDS | track | 0.001 | 1.2 | 0.001 | 0.79 | live | 0/75 (0 px) | 0/75 (0 stalls) | 7.1 / 15.3 / 15.9 | none |
| PATRIOT_CLOCK | track | 360 | 3.384e+04 | 360 | 22439.18 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.9 / 5.2 / 5.8 | none |
| GALILEOS_FOLIO_107V | track | 0.001 | 1.505 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 4.9 / 8.4 / 11.9 | none |
| SPEED_PROPORTIONAL_TO_DISTANCE | track | 0.001 | 1.504 | 0.001 | 1.00 | recording (live owes 0.8 s) | 0/94 (0 px) | 0/94 (0 stalls) | 1.5 / 9.0 / 15.6 | none |
| GALILEOS_INCLINED_PLANE | track | 0.001 | 1.504 | 0.001 | 1.00 | recording (live owes 0.9 s) | 0/94 (0 px) | 0/94 (0 stalls) | 3.8 / 4.2 / 4.2 | none |
| CRUISING_SWEEP | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 3.0 / 8.4 / 8.7 | none |
| TWO_CARS_THAT_MAY_HAVE_MET | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 3.4 / 5.7 / 6.4 | none |
| MEETING_OF_RANGES | track | 0.001 | 1.505 | 0.001 | 1.00 | recording (live owes 0.8 s) | 0/94 (0 px) | 0/94 (0 stalls) | 1.3 / 1.5 / 2.2 | none |
| CHASE_AT_EQUAL_SPEEDS | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 3.2 / 5.6 / 5.9 | none |
| RANGE_IN_MOTION | track | 0.001 | 1.505 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 3.8 / 6.1 / 6.8 | none |
| GALILEOS_TRUNCATED_ROOTS | track | 0.001 | 0.001 | 0.001 | 0.00 | live | 0/1 (0 px) | 0/1 (0 stalls) | 5.9 / 5.9 / 5.9 | none |
| RANGE_BY_ITS_INPUT | track | 0.001 | 1.496 | 0.001 | 0.99 | recording (live owes 0.2 s) | 0/94 (0 px) | 0/94 (0 stalls) | 4.7 / 10.8 / 11.7 | none |
| GALILEOS_SHIP_CABIN | track | 0.001 | 0.8 | 0.001 | 0.53 | live | 0/50 (0 px) | 0/50 (0 stalls) | 6.3 / 8.3 / 9.8 | none |
| DECK_SPEED_SWEEP | track | 0.001 | 0.8 | 0.001 | 0.52 | live | 0/51 (0 px) | 1/51 (0 stalls) | 3.3 / 8.6 / 21.6 | none |
| SHIP_THAT_FLUTTERS | track | 0.001 | 0.8 | 0.001 | 0.53 | live | 0/50 (0 px) | 0/50 (0 stalls) | 1.4 / 1.7 / 4.7 | none |
| ZENO_SPEED_RATIOS | track | 0.001 | 1.505 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 5.4 / 12.2 / 13.4 | none |
| TORTOISE_SPEEDS_UP | track | 0.001 | 1.505 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 5.3 / 7.6 / 8.7 | none |
| TIMED_FINISH | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/93 (0 px) | 0/93 (0 stalls) | 3.5 / 6.0 / 8.3 | none |
| LAUNCH_45 | plane | 0.001 | 1.504 | 0.001 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.8 / 13.1 / 14.3 | none |
| PROJECTILE_IN_COMPONENTS | plane | 0.001 | 1.505 | 0.001 | 1.00 | live | 0/94 (0 px) | 10/94 (0 stalls) | 2.7 / 18.6 / 22.1 | none |
| SAME_UPWARD_SPEED | plane | 0.001 | 1.504 | 0.001 | 0.99 | live | 0/94 (0 px) | 6/94 (0 stalls) | 5.1 / 17.1 / 18.1 | none |
| COMPLEMENTARY_ANGLES | plane | 0.0005 | 1.496 | 0.0005 | 0.99 | recording (live owes 1.1 s) | 0/94 (0 px) | 1/94 (0 stalls) | 7.0 / 8.3 / 23.6 | none |
| ROLLED_OFF_A_TABLE | plane | 0.0001 | 0.4996 | 0.0001 | 0.33 | recording (live owes 0.5 s) | 0/32 (0 px) | 0/32 (0 stalls) | 5.3 / 6.8 / 15.4 | none |
| SEMI_PARABOLA | plane | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 8/94 (0 stalls) | 2.6 / 17.1 / 20.6 | none |
| MONKEY_AND_HUNTER | plane | 0.0001 | 1 | 0.0001 | 0.66 | recording (live owes 2.3 s) | 0/63 (0 px) | 0/63 (0 stalls) | 5.6 / 6.8 / 15.2 | none |
| CLIFF_LAUNCH | plane | 0.001 | 1.505 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.7 / 12.5 / 14.7 | none |
| KICK_TO_THE_SIDE | solid | 0.001 | 1.479 | 0.001 | 0.96 | recording (live owes 0.3 s) | 0/89 (0 px) | 14/89 (1 stalls) | 12.9 / 24.0 / 37.4 | none |
| RIVER_CROSSING | plane | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.6 / 13.4 / 15.4 | none |
| RAIN_AND_CAR | plane | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.7 / 11.4 / 12.7 | none |
| SIDEWAYS_BURN | plane | 0.001 | 1.505 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.4 / 11.6 / 12.4 | none |
| GALILEOS_CHORDS | plane | 0.001 | 1.481 | 0.001 | 0.98 | recording (live owes 3.7 s) | 0/92 (0 px) | 2/92 (0 stalls) | 8.9 / 9.8 / 22.4 | none |
| SLANTED_ACCELERATION | plane | 0.001 | 1.505 | 0.001 | 1.00 | live | 0/94 (0 px) | 11/94 (0 stalls) | 2.9 / 19.8 / 22.6 | none |
| THROWN_AT_A_WALL | plane | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.7 / 13.2 / 14.8 | none |
| PASSING_SHIPS | plane | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.7 / 10.9 / 11.5 | none |
| CROSSING_STRAIGHT_OVER | plane | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.7 / 11.2 / 12.4 | none |
| BALL_FROM_A_MOVING_CART | plane | 0.0005 | 1.492 | 0.0005 | 0.98 | recording (live owes 0.0 s) | 0/93 (0 px) | 17/93 (0 stalls) | 11.5 / 25.8 / 30.4 | none |
| CLIMB_IN_A_CROSSWIND | solid | 0.1 | 1.4 | 0.1 | 0.93 | live | 0/92 (0 px) | 2/92 (0 stalls) | 0.1 / 15.5 / 17.3 | none |
| CATCH_ON_A_TRAIN | plane | 0.001 | 1.001 | 0.001 | 0.66 | recording (live owes 0.2 s) | 0/63 (0 px) | 2/63 (0 stalls) | 8.7 / 15.2 / 24.2 | none |
| FIRED_BACKWARDS_FROM_A_TRAIN | plane | 0.001 | 1.477 | 0.001 | 0.97 | live | 0/91 (0 px) | 10/91 (0 stalls) | 7.4 / 18.3 / 20.5 | none |
| ONE_BALL_TWO_TRAINS | plane | 0.001 | 1.001 | 0.001 | 0.66 | live | 0/64 (0 px) | 13/64 (0 stalls) | 6.1 / 25.3 / 30.9 | none |
| UNIFORM_CIRCLE | plane | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.2 / 11.8 / 12.4 | none |
| WHEEL_SPUN_UP | plane | 0.01 | 1.47 | 0.01 | 0.97 | live | 0/85 (0 px) | 12/85 (2 stalls) | 0.1 / 32.1 / 55.0 | none |
| CAR_THROUGH_A_BEND | plane | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.2 / 11.0 / 11.9 | none |
| PROJECTILE_DECOMPOSED | plane | 0.001 | 1.505 | 0.001 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.4 / 10.7 / 11.2 | none |
| CYCLOID_CUSP | plane | 0.001 | 0.628 | 0.001 | 0.42 | live | 0/40 (0 px) | 0/40 (0 stalls) | 0.6 / 12.7 / 13.4 | none |
| MOON_CENTRIPETAL | plane | 3600 | 3.384e+05 | 3.6e+03 | 223159.51 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.1 / 11.5 / 11.9 | none |
| MOON_CENTRIPETAL_AS_NEWTON | plane | 3600 | 3.276e+05 | 3.6e+03 | 216453.06 | live | 0/91 (0 px) | 0/91 (0 stalls) | 0.2 / 12.1 / 13.0 | none |
| NEWTONS_POLYGON | plane | 3600 | 3.384e+05 | 3.6e+03 | 224202.50 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.1 / 14.9 / 15.7 | none |
| HUYGENS_CENTRIFUGA | plane | 0.001 | 0.32 | 0.001 | 0.21 | live | 0/20 (0 px) | 1/20 (0 stalls) | 3.2 / 15.6 / 18.3 | none |
| S_BEND | plane | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.2 / 9.1 / 9.6 | none |
| STONE_FROM_THE_MAST | plane | 0.001 | 1.487 | 0.001 | 0.98 | recording (live owes 1.0 s) | 0/94 (0 px) | 1/94 (0 stalls) | 5.2 / 5.8 / 19.9 | none |
| GALILEOS_FOLIO_116V_FLIGHTS | plane | 0.0005 | 0.3985 | 0.0005 | 0.26 | recording (live owes 8.1 s) | 0/24 (0 px) | 6/24 (2 stalls) | 13.2 / 24.5 / 51.1 | hitches |
| RIGHT_HAND_WHEEL | solid | 0.001 | 1.504 | 0.001 | 0.99 | live | 0/94 (0 px) | 4/94 (0 stalls) | 0.5 / 16.1 / 21.4 | none |
| MIRROR_HELIX | solid | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 14/94 (0 stalls) | 0.4 / 18.5 / 29.4 | none |
| LEFT_HANDED_WORLD | solid | 0.001 | 1.488 | 0.001 | 0.99 | live | 0/93 (0 px) | 0/93 (0 stalls) | 0.5 / 15.7 / 16.5 | none |
| FLAT_CROSS_PRODUCT | plane | 0.001 | 1.504 | 0.001 | 0.99 | recording (live owes 17.5 s) | 0/94 (0 px) | 0/94 (0 stalls) | 6.2 / 6.6 / 7.0 | none |
| SPEEDS_THAT_DO_NOT_ADD | plane | 0.01 | 1.51 | 0.01 | 1.00 | live | 0/92 (0 px) | 9/92 (0 stalls) | 1.1 / 17.4 / 25.2 | none |
| CRUISING_ON_A_LATTICE | track | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 5.2 / 9.2 / 9.9 | none |
| ZENO_ON_A_LATTICE | track | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 6.4 / 8.3 / 10.0 | none |
| TIME_RUN_BACKWARDS | track | -0.001 | 1.504 | 0.001 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 1.6 / 13.4 / 15.1 | none |
| CLOCK_THAT_ROUNDS | track | 360 | 3.384e+04 | 360 | 22440.60 | live | 0/94 (0 px) | 0/94 (0 stalls) | 3.2 / 5.9 / 7.0 | none |
| CLOCK_WITHOUT_A_LEAST_COUNT | track | 360 | 3.384e+04 | 360 | 22445.88 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.8 / 5.1 / 5.6 | none |
| RANGES_THAT_MISS | track | 0.1 | 1.3 | 0.1 | 0.86 | live | 0/82 (0 px) | 0/82 (0 stalls) | 2.4 / 4.5 / 5.4 | none |
| A_WORLD_WHERE_THE_AXES_TALK | plane | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.8 / 11.9 / 16.2 | none |
| VERTICAL_THROW_APEX | plane | 0.001 | 1.506 | 0.001 | 1.00 | live | 0/93 (0 px) | 1/93 (0 stalls) | 2.6 / 13.0 / 22.9 | none |
| AIR_PREVIEW | plane | 0.001 | 1.505 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.9 / 14.6 / 15.9 | none |
| GALILEOS_CANNON_ON_THE_TOWER | plane | 0.001 | 1.505 | 0.001 | 0.99 | recording (live owes 1.5 s) | 0/94 (0 px) | 0/94 (0 stalls) | 7.1 / 8.0 / 9.7 | none |
| LONG_SHOT | plane | 0.001 | 1.494 | 0.001 | 0.97 | live | 0/94 (0 px) | 14/94 (0 stalls) | 6.7 / 18.6 / 21.6 | none |
| YBC_7289_DIAGONAL | plane | 0.001 | 1 | 0.001 | 0.66 | live | 0/61 (0 px) | 4/61 (0 stalls) | 7.5 / 16.7 / 17.8 | none |
| NORMS_AROUND_THE_CIRCLE | plane | 0.01 | 1 | 0.01 | 0.66 | live | 0/63 (0 px) | 12/63 (0 stalls) | 1.7 / 19.5 / 22.9 | none |
| TWO_NORMS_AT_ONCE | plane | 0.001 | 1.505 | 0.001 | 0.99 | recording (live owes 1.4 s) | 0/94 (0 px) | 0/94 (0 stalls) | 6.1 / 6.4 / 6.6 | none |
| TAXICAB_CIRCLE | plane | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 3.0 / 7.9 / 8.6 | none |
| HUYGENS_THEOREMS_ON_CIRCLES | plane | 0.001 | 0.334 | 0.001 | 0.22 | live | 0/20 (0 px) | 3/20 (1 stalls) | 14.8 / 30.9 / 45.3 | none |
| ACCELERATION_OFF_CENTRE | plane | 0.001 | 1.5 | 0.001 | 0.99 | live | 0/92 (0 px) | 0/92 (0 stalls) | 0.4 / 11.2 / 15.6 | none |
| CYCLOID_EVOLUTE | plane | 0.001 | 1.504 | 0.001 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.5 / 11.3 / 12.8 | none |
| HANDEDNESS_SWEEP | solid | 0.001 | 0.786 | 0.001 | 0.52 | live | 0/50 (0 px) | 9/50 (1 stalls) | 0.4 / 23.4 / 36.8 | none |

## What the faults left are

- hitches: GALILEOS_FOLIO_116V_FLIGHTS
- a scene of prescribed paths plays from a recording when the engine cannot keep pace: the recording holds the simulation's reading of each path and of the handedness at up to 240 moments of the run (`readings.prescribed_samples`), and a frame shows the sample at or before the playhead. A scene with no body (the handedness sweeps, the wheel) has nothing to record and plays live, which the cheaper readings now keep in budget.
- the sweep is one machine's reading: a frame is its thread's CPU time, but a machine under other work still inflates a frame through its caches.

## Where play drew from

- the live scene: 73
- the recorded run: 21

## Faults by kind

- hitches: 1
- presets with no fault: 93 of 94
