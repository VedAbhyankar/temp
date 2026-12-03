# The sandbox sweep, Tiers 0 and 1

Made by `python tools/sandbox_sweep.py` (offscreen). Each preset is loaded as the app loads it, played once its preview has arrived, and driven for about 90 frames (1.5 s). Budget per frame: 16.7 ms.

Columns: view; dt (the scene's step); sim-s that play advanced / that one step advanced; where play drew from (the live scene, or the preview run recorded by the engine, with the stepping the live scene owes at the end, which a pause pays in slices); frames with a body outside the view (and the worst distance outside, px); frames over budget of the ticks taken; median, 95th percentile and worst frame (ms; the CPU time of the window's thread, so that other work on the machine does not inflate it); faults.

| preset | view | dt (s) | play (s) | step (s) | pace (x) | shown from | out of view | over budget | median / p95 / max (ms) | faults |
|---|---|---|---|---|---|---|---|---|---|---|
| BALL_DROP | plane | 0.001 | 1.496 | 0.001 | 0.99 | recording (live owes 1.7 s) | 0/94 (0 px) | 1/94 (0 stalls) | 5.0 / 6.0 / 19.5 | none |
| CAR_FROM_REST | track | 0.001 | 1.505 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 3.7 / 5.3 / 6.5 | none |
| HALVING_THE_STEP | track | 0.1 | 1.5 | 0.1 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.2 / 4.2 / 5.7 | none |
| EULER_ERROR_GROWS | track | 0.1 | 1.5 | 0.1 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.3 / 4.5 / 6.3 | none |
| TIMES_SQUARED | track | 0.001 | 1.505 | 0.001 | 1.00 | recording (live owes 1.8 s) | 0/94 (0 px) | 0/94 (0 stalls) | 1.2 / 1.5 / 1.6 | none |
| ODD_NUMBERS | track | 0.001 | 1.505 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 3.7 / 6.1 / 6.7 | none |
| THROWN_UP | track | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 3.9 / 6.1 / 6.6 | none |
| LEDGE_THROW | track | 0.0001 | 1.505 | 0.0001 | 1.00 | recording (live owes 2.8 s) | 0/94 (0 px) | 0/94 (0 stalls) | 1.0 / 1.4 / 1.7 | none |
| BRAKING_CAR | track | 0.001 | 1.505 | 0.001 | 1.00 | recording (live owes 1.5 s) | 0/94 (0 px) | 0/94 (0 stalls) | 0.9 / 1.2 / 1.3 | none |
| CRUISING | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.7 / 4.9 / 5.3 | none |
| CHASE | track | 0.01 | 1.5 | 0.01 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.8 / 5.0 / 5.5 | none |
| HEAD_ON | track | 0.01 | 1.5 | 0.01 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.7 / 5.1 / 5.5 | none |
| DROPPED_AND_THROWN | track | 0.0001 | 1 | 0.0001 | 0.66 | recording (live owes 1.0 s) | 0/63 (0 px) | 0/63 (0 stalls) | 1.0 / 1.2 / 4.0 | none |
| ROCKET | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.5 / 4.6 / 5.5 | none |
| TRIP | track | 0.01 | 1.5 | 0.01 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.3 / 4.5 / 4.9 | none |
| ADDED_ACCELERATION | track | 0.001 | 1.505 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 3.8 / 5.9 / 6.5 | none |
| ACHILLES_AND_THE_TORTOISE | track | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 4.3 / 8.5 / 9.4 | none |
| CHASE_ON_A_MOVING_DECK | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 4.2 / 7.3 / 8.1 | none |
| ONE_MEETING_ON_THREE_WORLDS | track | 0.001 | 1.2 | 0.001 | 0.79 | live | 0/75 (0 px) | 1/75 (0 stalls) | 7.2 / 15.0 / 18.2 | none |
| PATRIOT_CLOCK | track | 360 | 3.384e+04 | 360 | 22454.94 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.4 / 4.8 / 5.3 | none |
| GALILEOS_FOLIO_107V | track | 0.001 | 1.505 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 4.9 / 8.4 / 11.9 | none |
| SPEED_PROPORTIONAL_TO_DISTANCE | track | 0.001 | 1.505 | 0.001 | 1.00 | recording (live owes 0.7 s) | 0/94 (0 px) | 0/94 (0 stalls) | 1.3 / 9.0 / 15.4 | none |
| GALILEOS_INCLINED_PLANE | track | 0.001 | 1.505 | 0.001 | 1.00 | recording (live owes 0.9 s) | 0/94 (0 px) | 0/94 (0 stalls) | 3.6 / 3.9 / 4.4 | none |
| CRUISING_SWEEP | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.8 / 7.7 / 8.2 | none |
| TWO_CARS_THAT_MAY_HAVE_MET | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.8 / 5.0 / 5.4 | none |
| MEETING_OF_RANGES | track | 0.001 | 1.505 | 0.001 | 1.00 | recording (live owes 0.9 s) | 0/94 (0 px) | 0/94 (0 stalls) | 1.1 / 1.4 / 1.5 | none |
| CHASE_AT_EQUAL_SPEEDS | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 3.1 / 5.4 / 6.9 | none |
| RANGE_IN_MOTION | track | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 3.4 / 5.6 / 6.2 | none |
| GALILEOS_TRUNCATED_ROOTS | track | 0.001 | 0.001 | 0.001 | 0.00 | live | 0/1 (0 px) | 0/1 (0 stalls) | 5.6 / 5.6 / 5.6 | none |
| RANGE_BY_ITS_INPUT | track | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 6.3 / 10.3 / 12.2 | none |
| GALILEOS_SHIP_CABIN | track | 0.001 | 0.8 | 0.001 | 0.53 | live | 0/50 (0 px) | 0/50 (0 stalls) | 5.9 / 8.6 / 11.4 | none |
| DECK_SPEED_SWEEP | track | 0.001 | 0.8 | 0.001 | 0.52 | live | 0/51 (0 px) | 1/51 (0 stalls) | 3.2 / 14.5 / 20.4 | none |
| SHIP_THAT_FLUTTERS | track | 0.001 | 0.8 | 0.001 | 0.53 | live | 0/50 (0 px) | 0/50 (0 stalls) | 1.2 / 1.5 / 4.2 | none |
| ZENO_SPEED_RATIOS | track | 0.001 | 1.505 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 7.0 / 11.5 / 13.1 | none |
| TORTOISE_SPEEDS_UP | track | 0.001 | 1.505 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 4.9 / 7.2 / 7.9 | none |
| TIMED_FINISH | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 3.2 / 5.5 / 6.3 | none |
| LAUNCH_45 | plane | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.7 / 12.4 / 14.7 | none |
| PROJECTILE_IN_COMPONENTS | plane | 0.001 | 1.502 | 0.001 | 0.99 | live | 0/94 (0 px) | 9/94 (0 stalls) | 2.6 / 17.9 / 20.9 | none |
| SAME_UPWARD_SPEED | plane | 0.001 | 1.504 | 0.001 | 0.99 | live | 0/94 (0 px) | 4/94 (0 stalls) | 4.7 / 16.6 / 18.0 | none |
| COMPLEMENTARY_ANGLES | plane | 0.0005 | 1.496 | 0.0005 | 0.99 | recording (live owes 1.0 s) | 0/94 (0 px) | 1/94 (0 stalls) | 6.5 / 7.8 / 23.0 | none |
| ROLLED_OFF_A_TABLE | plane | 0.0001 | 0.4996 | 0.0001 | 0.33 | recording (live owes 0.5 s) | 0/32 (0 px) | 0/32 (0 stalls) | 5.1 / 6.6 / 14.4 | none |
| SEMI_PARABOLA | plane | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 7/94 (0 stalls) | 2.6 / 16.8 / 20.0 | none |
| MONKEY_AND_HUNTER | plane | 0.0001 | 1 | 0.0001 | 0.66 | recording (live owes 2.2 s) | 0/63 (0 px) | 0/63 (0 stalls) | 5.0 / 6.1 / 13.2 | none |
| CLIFF_LAUNCH | plane | 0.001 | 1.504 | 0.001 | 1.00 | recording (live owes 0.8 s) | 0/94 (0 px) | 0/94 (0 stalls) | 3.8 / 4.4 / 4.7 | none |
| KICK_TO_THE_SIDE | solid | 0.001 | 1.487 | 0.001 | 0.98 | recording (live owes 0.3 s) | 0/92 (0 px) | 11/92 (1 stalls) | 12.3 / 23.8 / 37.1 | none |
| RIVER_CROSSING | plane | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.6 / 13.2 / 14.5 | none |
| RAIN_AND_CAR | plane | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.7 / 11.1 / 13.9 | none |
| SIDEWAYS_BURN | plane | 0.001 | 1.504 | 0.001 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.4 / 11.0 / 11.6 | none |
| GALILEOS_CHORDS | plane | 0.001 | 1.467 | 0.001 | 0.97 | recording (live owes 0.2 s) | 0/87 (0 px) | 14/87 (1 stalls) | 9.0 / 21.5 / 117.0 | none |
| SLANTED_ACCELERATION | plane | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 12/94 (0 stalls) | 2.8 / 18.6 / 21.8 | none |
| THROWN_AT_A_WALL | plane | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.7 / 12.8 / 14.2 | none |
| PASSING_SHIPS | plane | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.6 / 10.4 / 11.0 | none |
| CROSSING_STRAIGHT_OVER | plane | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.6 / 11.3 / 12.1 | none |
| BALL_FROM_A_MOVING_CART | plane | 0.0005 | 1.489 | 0.0005 | 0.98 | recording (live owes 0.0 s) | 0/92 (0 px) | 17/92 (0 stalls) | 10.8 / 24.8 / 29.1 | none |
| CLIMB_IN_A_CROSSWIND | solid | 0.1 | 1.5 | 0.1 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.1 / 13.6 / 16.1 | none |
| CATCH_ON_A_TRAIN | plane | 0.001 | 1.001 | 0.001 | 0.66 | recording (live owes 0.2 s) | 0/63 (0 px) | 2/63 (0 stalls) | 7.9 / 13.0 / 23.9 | none |
| FIRED_BACKWARDS_FROM_A_TRAIN | plane | 0.001 | 1.494 | 0.001 | 0.98 | live | 0/94 (0 px) | 7/94 (0 stalls) | 8.2 / 17.5 / 19.2 | none |
| ONE_BALL_TWO_TRAINS | plane | 0.001 | 1.001 | 0.001 | 0.66 | live | 0/62 (0 px) | 13/62 (0 stalls) | 6.2 / 25.6 / 31.8 | none |
| UNIFORM_CIRCLE | plane | 0.01 | 1.48 | 0.01 | 0.98 | live | 0/93 (0 px) | 0/93 (0 stalls) | 0.2 / 10.8 / 11.3 | none |
| WHEEL_SPUN_UP | plane | 0.01 | 1.49 | 0.01 | 0.99 | live | 0/86 (0 px) | 12/86 (2 stalls) | 0.1 / 31.7 / 54.7 | none |
| CAR_THROUGH_A_BEND | plane | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.2 / 10.4 / 10.8 | none |
| PROJECTILE_DECOMPOSED | plane | 0.001 | 1.504 | 0.001 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.4 / 10.6 / 11.7 | none |
| CYCLOID_CUSP | plane | 0.001 | 0.628 | 0.001 | 0.42 | live | 0/40 (0 px) | 0/40 (0 stalls) | 0.4 / 10.7 / 11.1 | none |
| MOON_CENTRIPETAL | plane | 3600 | 3.384e+05 | 3.6e+03 | 223199.72 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.2 / 11.3 / 11.9 | none |
| MOON_CENTRIPETAL_AS_NEWTON | plane | 3600 | 3.348e+05 | 3.6e+03 | 222093.76 | live | 0/93 (0 px) | 0/93 (0 stalls) | 0.2 / 11.2 / 11.8 | none |
| NEWTONS_POLYGON | plane | 3600 | 3.384e+05 | 3.6e+03 | 224180.81 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.1 / 14.6 / 15.8 | none |
| HUYGENS_CENTRIFUGA | plane | 0.001 | 0.32 | 0.001 | 0.21 | live | 0/21 (0 px) | 1/21 (0 stalls) | 2.5 / 14.2 / 17.1 | none |
| S_BEND | plane | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.2 / 9.1 / 9.8 | none |
| STONE_FROM_THE_MAST | plane | 0.001 | 1.49 | 0.001 | 0.99 | recording (live owes 0.9 s) | 0/94 (0 px) | 1/94 (0 stalls) | 5.0 / 5.6 / 19.9 | none |
| GALILEOS_FOLIO_116V_FLIGHTS | plane | 0.0005 | 0.3985 | 0.0005 | 0.26 | recording (live owes 8.2 s) | 0/25 (0 px) | 4/25 (2 stalls) | 12.7 / 27.9 / 35.4 | hitches |
| RIGHT_HAND_WHEEL | solid | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.4 / 14.3 / 15.4 | none |
| MIRROR_HELIX | solid | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 13/94 (0 stalls) | 0.4 / 18.8 / 30.0 | none |
| LEFT_HANDED_WORLD | solid | 0.001 | 1.488 | 0.001 | 0.99 | live | 0/93 (0 px) | 0/93 (0 stalls) | 0.4 / 14.9 / 15.5 | none |
| FLAT_CROSS_PRODUCT | plane | 0.001 | 1.505 | 0.001 | 0.99 | recording (live owes 17.8 s) | 0/94 (0 px) | 0/94 (0 stalls) | 5.9 / 6.3 / 6.8 | none |
| SPEEDS_THAT_DO_NOT_ADD | plane | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 3/94 (0 stalls) | 1.0 / 15.8 / 17.2 | none |
| CRUISING_ON_A_LATTICE | track | 0.001 | 1.505 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 6.4 / 8.9 / 9.7 | none |
| ZENO_ON_A_LATTICE | track | 0.001 | 1.505 | 0.001 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 6.1 / 8.2 / 9.6 | none |
| TIME_RUN_BACKWARDS | track | -0.001 | 1.504 | 0.001 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 1.6 / 13.2 / 14.7 | none |
| CLOCK_THAT_ROUNDS | track | 360 | 3.384e+04 | 360 | 22449.30 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.6 / 5.0 / 5.6 | none |
| CLOCK_WITHOUT_A_LEAST_COUNT | track | 360 | 3.384e+04 | 360 | 22421.06 | live | 0/94 (0 px) | 0/94 (0 stalls) | 3.1 / 5.7 / 9.5 | none |
| RANGES_THAT_MISS | track | 0.1 | 1.3 | 0.1 | 0.86 | live | 0/82 (0 px) | 0/82 (0 stalls) | 1.8 / 4.1 / 4.8 | none |
| A_WORLD_WHERE_THE_AXES_TALK | plane | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.8 / 11.9 / 15.4 | none |
| VERTICAL_THROW_APEX | plane | 0.001 | 1.504 | 0.001 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.5 / 12.2 / 14.5 | none |
| AIR_PREVIEW | plane | 0.001 | 1.504 | 0.001 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.9 / 14.0 / 15.2 | none |
| GALILEOS_CANNON_ON_THE_TOWER | plane | 0.001 | 1.505 | 0.001 | 0.99 | recording (live owes 1.3 s) | 0/94 (0 px) | 0/94 (0 stalls) | 6.5 / 7.3 / 8.7 | none |
| LONG_SHOT | plane | 0.001 | 1.493 | 0.001 | 0.97 | live | 0/94 (0 px) | 13/94 (0 stalls) | 6.7 / 19.2 / 22.5 | none |
| YBC_7289_DIAGONAL | plane | 0.001 | 1 | 0.001 | 0.66 | live | 0/63 (0 px) | 4/63 (0 stalls) | 2.2 / 15.1 / 17.2 | none |
| NORMS_AROUND_THE_CIRCLE | plane | 0.01 | 1 | 0.01 | 0.66 | live | 0/63 (0 px) | 11/63 (0 stalls) | 1.7 / 19.6 / 23.4 | none |
| TWO_NORMS_AT_ONCE | plane | 0.001 | 1.505 | 0.001 | 0.99 | recording (live owes 1.3 s) | 0/94 (0 px) | 0/94 (0 stalls) | 5.4 / 5.9 / 7.2 | none |
| TAXICAB_CIRCLE | plane | 0.001 | 1.489 | 0.001 | 0.99 | live | 0/93 (0 px) | 0/93 (0 stalls) | 5.8 / 8.2 / 8.5 | none |
| HUYGENS_THEOREMS_ON_CIRCLES | plane | 0.001 | 0.334 | 0.001 | 0.22 | live | 0/18 (0 px) | 3/18 (2 stalls) | 15.9 / 33.7 / 48.0 | hitches |
| ACCELERATION_OFF_CENTRE | plane | 0.001 | 1.505 | 0.001 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.5 / 11.7 / 13.2 | none |
| CYCLOID_EVOLUTE | plane | 0.001 | 1.504 | 0.001 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.4 / 10.9 / 11.5 | none |
| HANDEDNESS_SWEEP | solid | 0.001 | 0.786 | 0.001 | 0.52 | live | 0/50 (0 px) | 9/50 (1 stalls) | 0.3 / 23.8 / 37.0 | none |

## What the faults left are

- hitches: GALILEOS_FOLIO_116V_FLIGHTS, HUYGENS_THEOREMS_ON_CIRCLES
- a scene of prescribed paths plays from a recording when the engine cannot keep pace: the recording holds the simulation's reading of each path and of the handedness at up to 240 moments of the run (`readings.prescribed_samples`), and a frame shows the sample at or before the playhead. A scene with no body (the handedness sweeps, the wheel) has nothing to record and plays live, which the cheaper readings now keep in budget.
- the sweep is one machine's reading: a frame is its thread's CPU time, but a machine under other work still inflates a frame through its caches.

## Where play drew from

- the live scene: 73
- the recorded run: 21

## Faults by kind

- hitches: 2
- presets with no fault: 92 of 94
