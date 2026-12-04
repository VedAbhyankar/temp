# The sandbox sweep, Tiers 0 and 1

Made by `python tools/sandbox_sweep.py` (offscreen). Each preset is loaded as the app loads it, played once its preview has arrived, and driven for about 90 frames (1.5 s). Budget per frame: 16.7 ms.

Columns: view; dt (the scene's step); sim-s that play advanced / that one step advanced; where play drew from (the live scene, or the preview run recorded by the engine, with the stepping the live scene owes at the end, which a pause pays in slices); frames with a body outside the view (and the worst distance outside, px); frames over budget of the ticks taken; median, 95th percentile and worst frame (ms; the CPU time of the window's thread, so that other work on the machine does not inflate it); faults.

| preset | view | dt (s) | play (s) | step (s) | pace (x) | shown from | out of view | over budget | median / p95 / max (ms) | faults |
|---|---|---|---|---|---|---|---|---|---|---|
| BALL_DROP | plane | 0.001 | 1.497 | 0.001 | 0.99 | recording (live owes 1.6 s) | 0/94 (0 px) | 1/94 (0 stalls) | 4.5 / 5.0 / 19.1 | none |
| CAR_FROM_REST | track | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 3.9 / 6.0 / 7.1 | none |
| HALVING_THE_STEP | track | 0.1 | 1.5 | 0.1 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.3 / 9.6 / 14.9 | none |
| EULER_ERROR_GROWS | track | 0.1 | 1.5 | 0.1 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.2 / 8.5 / 13.3 | none |
| TIMES_SQUARED | track | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 6.1 / 9.8 / 10.8 | none |
| ODD_NUMBERS | track | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 4.3 / 6.5 / 8.4 | none |
| THROWN_UP | track | 0.0001 | 1.5 | 0.0001 | 0.99 | recording (live owes 1.3 s) | 0/94 (0 px) | 0/94 (0 stalls) | 2.7 / 5.9 / 13.4 | none |
| LEDGE_THROW | track | 0.0001 | 1.504 | 0.0001 | 1.00 | recording (live owes 1.5 s) | 0/94 (0 px) | 0/94 (0 stalls) | 1.3 / 1.5 / 1.7 | none |
| BRAKING_CAR | track | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 4.5 / 7.6 / 11.7 | none |
| CRUISING | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 1/94 (0 stalls) | 2.5 / 9.5 / 22.0 | none |
| CHASE | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 3.4 / 5.6 / 6.5 | none |
| HEAD_ON | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.9 / 7.8 / 15.4 | none |
| DROPPED_AND_THROWN | track | 0.0001 | 1 | 0.0001 | 0.66 | recording (live owes 1.0 s) | 0/63 (0 px) | 0/63 (0 stalls) | 2.6 / 5.1 / 11.4 | none |
| ROCKET | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 3.0 / 5.2 / 5.8 | none |
| TRIP | track | 0.01 | 1.5 | 0.01 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.5 / 7.1 / 7.8 | none |
| ADDED_ACCELERATION | track | 0.001 | 1.503 | 0.001 | 0.96 | live | 0/88 (0 px) | 4/88 (2 stalls) | 3.8 / 7.6 / 62.1 | none |
| ACHILLES_AND_THE_TORTOISE | track | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 4.7 / 8.6 / 9.7 | none |
| CHASE_ON_A_MOVING_DECK | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.9 / 7.5 / 9.4 | none |
| ONE_MEETING_ON_THREE_WORLDS | track | 0.001 | 1.2 | 0.001 | 0.79 | live | 0/75 (0 px) | 1/75 (0 stalls) | 7.0 / 14.2 / 17.6 | none |
| PATRIOT_CLOCK | track | 360 | 3.384e+04 | 360 | 22453.88 | live | 0/94 (0 px) | 0/94 (0 stalls) | 3.0 / 5.5 / 6.0 | none |
| GALILEOS_FOLIO_107V | track | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/93 (0 px) | 7/93 (0 stalls) | 2.0 / 18.5 / 24.0 | none |
| SPEED_PROPORTIONAL_TO_DISTANCE | track | 0.001 | 1.467 | 0.001 | 0.97 | recording (live owes 0.7 s) | 0/91 (0 px) | 1/91 (1 stalls) | 4.6 / 13.7 / 60.0 | none |
| GALILEOS_INCLINED_PLANE | track | 0.001 | 1.491 | 0.001 | 0.99 | recording (live owes 0.0 s) | 0/94 (0 px) | 0/94 (0 stalls) | 4.4 / 14.3 / 15.3 | none |
| CRUISING_SWEEP | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 1.1 / 9.8 / 14.6 | none |
| TWO_CARS_THAT_MAY_HAVE_MET | track | 0.01 | 1.499 | 0.01 | 0.99 | recording (live owes 0.1 s) | 0/94 (0 px) | 1/94 (0 stalls) | 3.6 / 5.4 / 28.9 | error |
| MEETING_OF_RANGES | track | 0.001 | 1.49 | 0.001 | 0.99 | recording (live owes 0.0 s) | 0/91 (0 px) | 11/91 (0 stalls) | 2.4 / 23.4 / 32.8 | none |
| CHASE_AT_EQUAL_SPEEDS | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.6 / 10.0 / 13.9 | none |
| RANGE_IN_MOTION | track | 0.001 | 1.505 | 0.001 | 1.00 | recording (live owes 0.8 s) | 0/94 (0 px) | 0/94 (0 stalls) | 3.3 / 4.6 / 5.6 | none |
| GALILEOS_TRUNCATED_ROOTS | track | 0.001 | 0.001 | 0.001 | 0.00 | live | 0/1 (0 px) | 0/1 (0 stalls) | 5.6 / 5.6 / 5.6 | none |
| RANGE_BY_ITS_INPUT | track | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 6.1 / 10.7 / 11.4 | none |
| GALILEOS_SHIP_CABIN | track | 0.001 | 0.8 | 0.001 | 0.52 | live | 0/50 (0 px) | 0/50 (0 stalls) | 1.6 / 2.8 / 9.1 | none |
| DECK_SPEED_SWEEP | track | 0.001 | 0.8 | 0.001 | 0.48 | live | 0/50 (0 px) | 2/50 (0 stalls) | 3.9 / 9.0 / 26.5 | none |
| SHIP_THAT_FLUTTERS | track | 0.001 | 0.8 | 0.001 | 0.53 | live | 0/49 (0 px) | 9/49 (0 stalls) | 3.4 / 24.0 / 29.7 | none |
| ZENO_SPEED_RATIOS | track | 0.001 | 1.454 | 0.001 | 0.96 | recording (live owes 0.3 s) | 0/81 (0 px) | 3/81 (3 stalls) | 4.3 / 12.8 / 137.5 | none |
| TORTOISE_SPEEDS_UP | track | 0.001 | 1.504 | 0.001 | 1.00 | recording (live owes 2.8 s) | 0/94 (0 px) | 0/94 (0 stalls) | 3.8 / 5.1 / 5.4 | none |
| TIMED_FINISH | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 3.4 / 7.5 / 12.2 | none |
| LAUNCH_45 | plane | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.7 / 12.5 / 13.3 | none |
| PROJECTILE_IN_COMPONENTS | plane | 0.001 | 1.505 | 0.001 | 1.00 | recording (live owes 1.2 s) | 0/94 (0 px) | 0/94 (0 stalls) | 4.9 / 6.1 / 7.5 | none |
| SAME_UPWARD_SPEED | plane | 0.001 | 1.504 | 0.001 | 1.00 | recording (live owes 1.1 s) | 0/94 (0 px) | 0/94 (0 stalls) | 4.2 / 5.1 / 5.8 | none |
| COMPLEMENTARY_ANGLES | plane | 0.0005 | 1.505 | 0.0005 | 1.00 | recording (live owes 1.1 s) | 0/94 (0 px) | 0/94 (0 stalls) | 5.0 / 5.7 / 7.9 | none |
| ROLLED_OFF_A_TABLE | plane | 0.0001 | 0.4996 | 0.0001 | 0.33 | recording (live owes 0.4 s) | 0/32 (0 px) | 0/32 (0 stalls) | 4.2 / 5.2 / 11.4 | none |
| SEMI_PARABOLA | plane | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.6 / 12.5 / 14.0 | none |
| MONKEY_AND_HUNTER | plane | 0.0001 | 1 | 0.0001 | 0.66 | recording (live owes 2.2 s) | 0/63 (0 px) | 0/63 (0 stalls) | 6.1 / 6.9 / 16.1 | none |
| CLIFF_LAUNCH | plane | 0.001 | 1.505 | 0.001 | 1.00 | recording (live owes 1.0 s) | 0/94 (0 px) | 0/94 (0 stalls) | 4.6 / 4.8 / 7.2 | none |
| KICK_TO_THE_SIDE | solid | 0.001 | 1.505 | 0.001 | 0.99 | recording (live owes 1.0 s) | 0/94 (0 px) | 3/94 (0 stalls) | 10.0 / 11.8 / 24.7 | none |
| RIVER_CROSSING | plane | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/93 (0 px) | 5/93 (0 stalls) | 0.7 / 16.1 / 30.8 | none |
| RAIN_AND_CAR | plane | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 5/94 (0 stalls) | 0.8 / 16.6 / 20.2 | none |
| SIDEWAYS_BURN | plane | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.5 / 11.0 / 12.8 | none |
| GALILEOS_CHORDS | plane | 0.001 | 1.504 | 0.001 | 0.99 | live | 0/94 (0 px) | 19/94 (0 stalls) | 6.4 / 21.2 / 23.7 | none |
| SLANTED_ACCELERATION | plane | 0.001 | 1.505 | 0.001 | 1.00 | recording (live owes 0.9 s) | 0/94 (0 px) | 0/94 (0 stalls) | 4.4 / 4.6 / 7.1 | none |
| THROWN_AT_A_WALL | plane | 0.001 | 1.504 | 0.001 | 1.00 | recording (live owes 0.9 s) | 0/94 (0 px) | 0/94 (0 stalls) | 3.8 / 4.9 / 5.6 | none |
| PASSING_SHIPS | plane | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/93 (0 px) | 7/93 (0 stalls) | 0.7 / 18.6 / 31.9 | none |
| CROSSING_STRAIGHT_OVER | plane | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.6 / 13.4 / 16.6 | none |
| BALL_FROM_A_MOVING_CART | plane | 0.0005 | 1.49 | 0.0005 | 0.98 | recording (live owes 0.7 s) | 0/94 (0 px) | 3/94 (0 stalls) | 6.4 / 15.5 / 19.9 | none |
| CLIMB_IN_A_CROSSWIND | solid | 0.1 | 1.5 | 0.1 | 0.98 | live | 0/94 (0 px) | 11/94 (0 stalls) | 0.1 / 18.7 / 22.3 | none |
| CATCH_ON_A_TRAIN | plane | 0.001 | 1.001 | 0.001 | 0.66 | recording (live owes 0.3 s) | 0/62 (0 px) | 2/62 (1 stalls) | 9.4 / 11.7 / 40.5 | none |
| FIRED_BACKWARDS_FROM_A_TRAIN | plane | 0.001 | 1.486 | 0.001 | 0.99 | recording (live owes 0.3 s) | 0/91 (0 px) | 9/91 (2 stalls) | 4.7 / 23.1 / 34.7 | none |
| ONE_BALL_TWO_TRAINS | plane | 0.001 | 1.001 | 0.001 | 0.51 | live | 0/60 (0 px) | 3/60 (1 stalls) | 4.9 / 16.3 / 67.3 | none |
| UNIFORM_CIRCLE | plane | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.2 / 10.5 / 11.6 | none |
| WHEEL_SPUN_UP | plane | 0.01 | 1.5 | 0.01 | 0.98 | live | 0/94 (0 px) | 12/94 (0 stalls) | 0.1 / 19.1 / 21.6 | none |
| CAR_THROUGH_A_BEND | plane | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.2 / 10.7 / 12.7 | none |
| PROJECTILE_DECOMPOSED | plane | 0.001 | 1.504 | 0.001 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.5 / 12.2 / 12.7 | none |
| CYCLOID_CUSP | plane | 0.001 | 0.628 | 0.001 | 0.41 | live | 0/40 (0 px) | 0/40 (0 stalls) | 0.4 / 12.6 / 13.9 | none |
| MOON_CENTRIPETAL | plane | 3600 | 3.384e+05 | 3.6e+03 | 223747.14 | live | 0/94 (0 px) | 2/94 (0 stalls) | 0.2 / 14.2 / 18.0 | none |
| MOON_CENTRIPETAL_AS_NEWTON | plane | 3600 | 3.384e+05 | 3.6e+03 | 223155.82 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.2 / 10.8 / 11.7 | none |
| NEWTONS_POLYGON | plane | 3600 | 3.384e+05 | 3.6e+03 | 223678.70 | live | 0/94 (0 px) | 14/94 (0 stalls) | 0.1 / 20.2 / 24.2 | none |
| HUYGENS_CENTRIFUGA | plane | 0.001 | 0.32 | 0.001 | 0.21 | live | 0/20 (0 px) | 0/20 (0 stalls) | 2.5 / 14.0 / 16.1 | none |
| S_BEND | plane | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.3 / 11.0 / 11.5 | none |
| STONE_FROM_THE_MAST | plane | 0.001 | 1.49 | 0.001 | 0.99 | recording (live owes 1.0 s) | 0/94 (0 px) | 1/94 (0 stalls) | 4.6 / 5.0 / 20.7 | none |
| GALILEOS_FOLIO_116V_FLIGHTS | plane | 0.0005 | 0.3985 | 0.0005 | 0.26 | recording (live owes 7.4 s) | 0/25 (0 px) | 5/25 (2 stalls) | 13.2 / 28.9 / 46.5 | hitches |
| RIGHT_HAND_WHEEL | solid | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 13/94 (0 stalls) | 0.4 / 19.1 / 29.1 | none |
| MIRROR_HELIX | solid | 0.001 | 1.488 | 0.001 | 0.98 | live | 0/93 (0 px) | 15/93 (1 stalls) | 0.3 / 25.1 / 36.9 | none |
| LEFT_HANDED_WORLD | solid | 0.001 | 1.489 | 0.001 | 0.99 | live | 0/93 (0 px) | 12/93 (0 stalls) | 0.4 / 18.4 / 20.9 | none |
| FLAT_CROSS_PRODUCT | plane | 0.001 | 1.501 | 0.001 | 0.99 | recording (live owes 0.0 s) | 0/93 (0 px) | 13/93 (0 stalls) | 3.3 / 24.2 / 30.9 | none |
| SPEEDS_THAT_DO_NOT_ADD | plane | 0.01 | 1.5 | 0.01 | 0.98 | live | 0/94 (0 px) | 13/94 (0 stalls) | 1.0 / 20.6 / 26.5 | none |
| CRUISING_ON_A_LATTICE | track | 0.001 | 1.506 | 0.001 | 1.00 | recording (live owes 17.1 s) | 0/94 (0 px) | 0/94 (0 stalls) | 2.4 / 4.8 / 5.3 | none |
| ZENO_ON_A_LATTICE | track | 0.001 | 1.49 | 0.001 | 0.99 | recording (live owes 0.0 s) | 0/92 (0 px) | 11/92 (0 stalls) | 3.5 / 21.8 / 30.6 | none |
| TIME_RUN_BACKWARDS | track | -0.001 | 1.504 | 0.001 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 1.7 / 14.9 / 16.3 | none |
| CLOCK_THAT_ROUNDS | track | 360 | 3.384e+04 | 360 | 22282.05 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.8 / 8.6 / 15.1 | none |
| CLOCK_WITHOUT_A_LEAST_COUNT | track | 360 | 3.384e+04 | 360 | 22448.39 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.4 / 9.1 / 10.5 | none |
| RANGES_THAT_MISS | track | 0.1 | 1.3 | 0.1 | 0.86 | live | 0/82 (0 px) | 0/82 (0 stalls) | 3.7 / 6.1 / 8.4 | none |
| A_WORLD_WHERE_THE_AXES_TALK | plane | 0.001 | 1.505 | 0.001 | 1.00 | recording (live owes 12.2 s) | 0/94 (0 px) | 0/94 (0 stalls) | 4.5 / 5.0 / 5.3 | none |
| VERTICAL_THROW_APEX | plane | 0.001 | 1.49 | 0.001 | 0.98 | live | 0/93 (0 px) | 12/93 (0 stalls) | 2.5 / 21.6 / 27.9 | none |
| AIR_PREVIEW | plane | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 8/94 (0 stalls) | 5.5 / 17.4 / 18.9 | none |
| GALILEOS_CANNON_ON_THE_TOWER | plane | 0.001 | 1.48 | 0.001 | 0.98 | recording (live owes 0.3 s) | 0/91 (0 px) | 11/91 (1 stalls) | 7.1 / 22.4 / 33.9 | none |
| LONG_SHOT | plane | 0.001 | 1.489 | 0.001 | 0.99 | recording (live owes 0.3 s) | 0/89 (0 px) | 9/89 (1 stalls) | 4.4 / 23.6 / 37.3 | none |
| YBC_7289_DIAGONAL | plane | 0.001 | 1 | 0.001 | 0.66 | live | 0/63 (0 px) | 0/63 (0 stalls) | 4.7 / 5.2 / 11.6 | none |
| NORMS_AROUND_THE_CIRCLE | plane | 0.01 | 1 | 0.01 | 0.64 | live | 0/63 (0 px) | 0/63 (0 stalls) | 6.5 / 7.2 / 15.1 | none |
| TWO_NORMS_AT_ONCE | plane | 0.001 | 1.497 | 0.001 | 0.99 | recording (live owes 0.1 s) | 0/93 (0 px) | 11/93 (0 stalls) | 5.4 / 21.4 / 32.3 | none |
| TAXICAB_CIRCLE | plane | 0.001 | 1.504 | 0.001 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.5 / 11.7 / 15.1 | none |
| HUYGENS_THEOREMS_ON_CIRCLES | plane | 0.001 | 0.334 | 0.001 | 0.22 | live | 0/20 (0 px) | 2/20 (1 stalls) | 14.6 / 31.1 / 37.8 | none |
| ACCELERATION_OFF_CENTRE | plane | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.4 / 10.2 / 11.2 | none |
| CYCLOID_EVOLUTE | plane | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.4 / 13.1 / 16.6 | none |
| HANDEDNESS_SWEEP | solid | 0.001 | 0.786 | 0.001 | 0.52 | live | 0/49 (0 px) | 7/49 (1 stalls) | 0.3 / 27.5 / 40.9 | none |

## What the faults left are

- error: TWO_CARS_THAT_MAY_HAVE_MET
- hitches: GALILEOS_FOLIO_116V_FLIGHTS
- a scene of prescribed paths plays from a recording when the engine cannot keep pace: the recording holds the simulation's reading of each path and of the handedness at up to 240 moments of the run (`readings.prescribed_samples`), and a frame shows the sample at or before the playhead. A scene with no body (the handedness sweeps, the wheel) has nothing to record and plays live, which the cheaper readings now keep in budget.
- a run of under half a second has few ticks: the frame after Play's click (the panels' first update, 35 ms for ten bodies) and the frame that closes the run (the live scene's reading) each weigh more than the 5% of ticks the rule allows for stalls.
- the sweep is one machine's reading: a frame is its thread's CPU time, but a machine under other work still inflates a frame through its caches.

## Where play drew from

- the live scene: 62
- the recorded run: 32

## Faults by kind

- error: 1
- hitches: 1
- presets with no fault: 92 of 94
