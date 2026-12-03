# The sandbox sweep, Tiers 0 and 1

Made by `python tools/sandbox_sweep.py` (offscreen). Each preset is loaded as the app loads it, played once its preview has arrived, and driven for about 90 frames (1.5 s). Budget per frame: 16.7 ms.

Columns: view; dt (the scene's step); sim-s that play advanced / that one step advanced; where play drew from (the live scene, or the preview run recorded by the engine, with the stepping the live scene owes at the end, which a pause pays in slices); frames with a body outside the view (and the worst distance outside, px); frames over budget of the ticks taken; median, 95th percentile and worst frame (ms; the CPU time of the window's thread, so that other work on the machine does not inflate it); faults.

| preset | view | dt (s) | play (s) | step (s) | pace (x) | shown from | out of view | over budget | median / p95 / max (ms) | faults |
|---|---|---|---|---|---|---|---|---|---|---|
| BALL_DROP | plane | 0.001 | 1.489 | 0.001 | 0.98 | recording (live owes 5.3 s) | 0/65 (0 px) | 1/65 (1 stalls) | 12.6 / 14.2 / 33.2 | none |
| CAR_FROM_REST | track | 0.001 | 1.495 | 0.001 | 0.99 | recording (live owes 0.7 s) | 0/94 (0 px) | 0/94 (0 stalls) | 2.5 / 8.8 / 10.8 | none |
| HALVING_THE_STEP | track | 0.1 | 1.4 | 0.1 | 0.93 | live | 0/92 (0 px) | 0/92 (0 stalls) | 2.4 / 5.9 / 9.2 | none |
| EULER_ERROR_GROWS | track | 0.1 | 1.5 | 0.1 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.4 / 6.9 / 12.5 | none |
| TIMES_SQUARED | track | 0.001 | 1.495 | 0.001 | 0.99 | recording (live owes 0.2 s) | 0/94 (0 px) | 0/94 (0 stalls) | 4.1 / 10.9 / 12.8 | none |
| ODD_NUMBERS | track | 0.001 | 1.504 | 0.001 | 0.99 | live | 0/94 (0 px) | 1/94 (0 stalls) | 4.5 / 12.7 / 16.7 | none |
| THROWN_UP | track | 0.001 | 1.496 | 0.001 | 0.99 | live | 0/92 (0 px) | 2/92 (0 stalls) | 4.6 / 12.0 / 18.5 | none |
| LEDGE_THROW | track | 0.0001 | 1.498 | 0.0001 | 1.00 | recording (live owes 1.4 s) | 0/94 (0 px) | 0/94 (0 stalls) | 1.2 / 1.4 / 12.9 | none |
| BRAKING_CAR | track | 0.001 | 1.504 | 0.001 | 1.00 | recording (live owes 0.7 s) | 0/94 (0 px) | 0/94 (0 stalls) | 2.5 / 4.7 / 12.6 | none |
| CRUISING | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 3.1 / 6.2 / 9.9 | none |
| CHASE | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 1.2 / 8.5 / 14.8 | none |
| HEAD_ON | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/93 (0 px) | 0/93 (0 stalls) | 3.3 / 8.0 / 12.0 | none |
| DROPPED_AND_THROWN | track | 0.0001 | 1 | 0.0001 | 0.66 | recording (live owes 3.2 s) | 0/63 (0 px) | 0/63 (0 stalls) | 2.6 / 3.0 / 4.1 | none |
| ROCKET | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.0 / 7.4 / 11.6 | none |
| TRIP | track | 0.01 | 1.49 | 0.01 | 0.99 | live | 0/90 (0 px) | 0/90 (0 stalls) | 2.9 / 6.9 / 11.9 | none |
| ADDED_ACCELERATION | track | 0.001 | 1.495 | 0.001 | 0.98 | live | 0/86 (0 px) | 0/86 (0 stalls) | 4.9 / 12.0 / 13.5 | none |
| ACHILLES_AND_THE_TORTOISE | track | 0.001 | 1.464 | 0.001 | 0.93 | recording (live owes 1.0 s) | 0/87 (0 px) | 0/87 (0 stalls) | 1.8 / 2.8 / 3.6 | none |
| CHASE_ON_A_MOVING_DECK | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 1/94 (0 stalls) | 2.1 / 13.5 / 20.4 | none |
| ONE_MEETING_ON_THREE_WORLDS | track | 0.001 | 1.2 | 0.001 | 0.80 | recording (live owes 0.7 s) | 0/75 (0 px) | 1/75 (0 stalls) | 3.2 / 4.2 / 23.3 | none |
| PATRIOT_CLOCK | track | 360 | 3.384e+04 | 360 | 22442.47 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.9 / 5.5 / 6.1 | none |
| GALILEOS_FOLIO_107V | track | 0.001 | 1.504 | 0.001 | 0.99 | live | 0/94 (0 px) | 1/94 (0 stalls) | 5.7 / 14.7 / 18.2 | none |
| SPEED_PROPORTIONAL_TO_DISTANCE | track | 0.001 | 1.492 | 0.001 | 0.99 | recording (live owes 1.6 s) | 0/94 (0 px) | 0/94 (0 stalls) | 3.1 / 3.8 / 15.2 | none |
| GALILEOS_INCLINED_PLANE | track | 0.001 | 1.501 | 0.001 | 0.99 | recording (live owes 0.8 s) | 0/83 (0 px) | 1/83 (0 stalls) | 7.5 / 8.3 / 26.4 | none |
| CRUISING_SWEEP | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.2 / 8.3 / 11.8 | none |
| TWO_CARS_THAT_MAY_HAVE_MET | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 1.3 / 8.3 / 12.8 | none |
| MEETING_OF_RANGES | track | 0.001 | 1.488 | 0.001 | 0.98 | recording (live owes 0.1 s) | 0/92 (0 px) | 1/92 (0 stalls) | 6.7 / 14.1 / 21.0 | none |
| CHASE_AT_EQUAL_SPEEDS | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 3.3 / 6.4 / 8.9 | none |
| RANGE_IN_MOTION | track | 0.001 | 1.497 | 0.001 | 0.99 | recording (live owes 0.3 s) | 0/89 (0 px) | 1/89 (0 stalls) | 4.0 / 10.5 / 17.0 | none |
| GALILEOS_TRUNCATED_ROOTS | track | 0.001 | 0.001 | 0.001 | 0.00 | live | 0/1 (0 px) | 0/1 (0 stalls) | 5.2 / 5.2 / 5.2 | none |
| RANGE_BY_ITS_INPUT | track | 0.001 | 1.504 | 0.001 | 1.00 | recording (live owes 1.3 s) | 0/94 (0 px) | 0/94 (0 stalls) | 3.2 / 3.6 / 3.9 | none |
| GALILEOS_SHIP_CABIN | track | 0.001 | 0.8 | 0.001 | 0.53 | live | 0/50 (0 px) | 0/50 (0 stalls) | 3.0 / 3.4 / 10.3 | none |
| DECK_SPEED_SWEEP | track | 0.001 | 0.8 | 0.001 | 0.53 | recording (live owes 0.3 s) | 0/51 (0 px) | 1/51 (0 stalls) | 2.9 / 5.5 / 20.3 | none |
| SHIP_THAT_FLUTTERS | track | 0.001 | 0.8 | 0.001 | 0.53 | live | 0/51 (0 px) | 0/51 (0 stalls) | 2.9 / 4.4 / 16.4 | none |
| ZENO_SPEED_RATIOS | track | 0.001 | 1.504 | 0.001 | 1.00 | recording (live owes 1.4 s) | 0/94 (0 px) | 0/94 (0 stalls) | 2.2 / 3.8 / 4.3 | none |
| TORTOISE_SPEEDS_UP | track | 0.001 | 1.504 | 0.001 | 1.00 | recording (live owes 1.2 s) | 0/94 (0 px) | 0/94 (0 stalls) | 2.7 / 3.0 / 3.1 | none |
| TIMED_FINISH | track | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 0/94 (0 stalls) | 3.2 / 6.5 / 7.8 | none |
| LAUNCH_45 | plane | 0.001 | 1.437 | 0.001 | 0.91 | recording (live owes 0.8 s) | 0/69 (0 px) | 0/69 (0 stalls) | 10.9 / 13.1 / 13.9 | none |
| PROJECTILE_IN_COMPONENTS | plane | 0.001 | 1.498 | 0.001 | 0.98 | recording (live owes 1.2 s) | 0/81 (0 px) | 8/81 (2 stalls) | 13.5 / 17.1 / 41.5 | none |
| SAME_UPWARD_SPEED | plane | 0.001 | 1.489 | 0.001 | 0.96 | recording (live owes 1.5 s) | 0/74 (0 px) | 14/74 (0 stalls) | 14.9 / 19.4 / 22.3 | none |
| COMPLEMENTARY_ANGLES | plane | 0.0005 | 1.472 | 0.0005 | 0.95 | recording (live owes 12.6 s) | 0/40 (0 px) | 32/40 (0 stalls) | 19.4 / 24.2 / 32.7 | few-ticks, under-60fps |
| ROLLED_OFF_A_TABLE | plane | 0.0001 | 0.4996 | 0.0001 | 0.33 | recording (live owes 1.7 s) | 0/32 (0 px) | 1/32 (0 stalls) | 7.3 / 10.4 / 18.3 | none |
| SEMI_PARABOLA | plane | 0.001 | 1.486 | 0.001 | 0.97 | recording (live owes 1.1 s) | 0/69 (0 px) | 2/69 (0 stalls) | 12.9 / 15.7 / 18.4 | none |
| MONKEY_AND_HUNTER | plane | 0.0001 | 1 | 0.0001 | 0.66 | recording (live owes 8.3 s) | 0/52 (0 px) | 13/52 (1 stalls) | 13.5 / 20.2 / 38.9 | none |
| CLIFF_LAUNCH | plane | 0.001 | 1.506 | 0.001 | 1.00 | recording (live owes 2.1 s) | 0/94 (0 px) | 0/94 (0 stalls) | 4.9 / 7.7 / 8.6 | none |
| KICK_TO_THE_SIDE | solid | 0.001 | 1.5 | 0.001 | 0.99 | recording (live owes 1.0 s) | 0/90 (0 px) | 2/90 (0 stalls) | 12.0 / 13.7 / 25.8 | none |
| RIVER_CROSSING | plane | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/94 (0 px) | 3/94 (0 stalls) | 0.8 / 15.9 / 19.2 | none |
| RAIN_AND_CAR | plane | 0.01 | 1.5 | 0.01 | 0.97 | live | 0/92 (0 px) | 8/92 (0 stalls) | 1.7 / 22.0 / 27.9 | none |
| SIDEWAYS_BURN | plane | 0.001 | 1.489 | 0.001 | 0.99 | live | 0/90 (0 px) | 2/90 (0 stalls) | 4.6 / 13.3 / 16.8 | none |
| GALILEOS_CHORDS | plane | 0.001 | 1.493 | 0.001 | 0.98 | live | 0/94 (0 px) | 12/94 (0 stalls) | 6.9 / 18.3 / 20.5 | none |
| SLANTED_ACCELERATION | plane | 0.001 | 1.486 | 0.001 | 0.98 | recording (live owes 1.2 s) | 0/75 (0 px) | 12/75 (0 stalls) | 15.2 / 17.6 / 29.2 | none |
| THROWN_AT_A_WALL | plane | 0.001 | 1.511 | 0.001 | 0.98 | recording (live owes 1.4 s) | 0/75 (0 px) | 14/75 (0 stalls) | 14.4 / 18.2 / 18.9 | none |
| PASSING_SHIPS | plane | 0.01 | 1.5 | 0.01 | 0.98 | live | 0/94 (0 px) | 11/94 (0 stalls) | 1.7 / 20.3 / 23.4 | none |
| CROSSING_STRAIGHT_OVER | plane | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/92 (0 px) | 0/92 (0 stalls) | 0.7 / 11.6 / 15.1 | none |
| BALL_FROM_A_MOVING_CART | plane | 0.0005 | 1.5 | 0.0005 | 0.96 | recording (live owes 1.8 s) | 0/58 (0 px) | 21/58 (0 stalls) | 15.8 / 20.5 / 21.3 | none |
| CLIMB_IN_A_CROSSWIND | solid | 0.1 | 1.5 | 0.1 | 0.99 | live | 0/77 (0 px) | 9/77 (3 stalls) | 0.1 / 31.3 / 42.3 | none |
| CATCH_ON_A_TRAIN | plane | 0.001 | 1.2 | 0.001 | 0.79 | recording (live owes 1.0 s) | 0/70 (0 px) | 1/70 (1 stalls) | 9.7 / 14.4 / 34.7 | none |
| FIRED_BACKWARDS_FROM_A_TRAIN | plane | 0.001 | 1.505 | 0.001 | 0.99 | recording (live owes 0.9 s) | 0/94 (0 px) | 0/94 (0 stalls) | 6.2 / 7.0 / 8.0 | none |
| ONE_BALL_TWO_TRAINS | plane | 0.001 | 1.001 | 0.001 | 0.66 | recording (live owes 0.9 s) | 0/39 (0 px) | 1/39 (0 stalls) | 9.6 / 14.4 / 21.4 | none |
| UNIFORM_CIRCLE | plane | 0.01 | 1.51 | 0.01 | 0.98 | live | 0/84 (0 px) | 12/84 (3 stalls) | 0.4 / 28.3 / 33.6 | none |
| WHEEL_SPUN_UP | plane | 0.01 | 1.5 | 0.01 | 0.98 | live | 0/70 (0 px) | 3/70 (3 stalls) | 0.4 / 0.8 / 91.9 | none |
| CAR_THROUGH_A_BEND | plane | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/86 (0 px) | 7/86 (0 stalls) | 0.4 / 20.1 / 24.0 | none |
| PROJECTILE_DECOMPOSED | plane | 0.001 | 1.502 | 0.001 | 0.99 | live | 0/87 (0 px) | 8/87 (0 stalls) | 1.1 / 18.2 / 26.5 | none |
| CYCLOID_CUSP | plane | 0.001 | 0.628 | 0.001 | 0.41 | live | 0/37 (0 px) | 6/37 (1 stalls) | 1.1 / 24.2 / 35.0 | none |
| MOON_CENTRIPETAL | plane | 3600 | 3.06e+05 | 3.6e+03 | 200673.00 | live | 0/85 (0 px) | 8/85 (0 stalls) | 0.3 / 24.1 / 32.3 | none |
| MOON_CENTRIPETAL_AS_NEWTON | plane | 3600 | 2.664e+05 | 3.6e+03 | 174207.61 | live | 0/74 (0 px) | 4/74 (0 stalls) | 0.2 / 16.6 / 22.1 | none |
| NEWTONS_POLYGON | plane | 3600 | 2.844e+05 | 3.6e+03 | 187587.61 | live | 0/79 (0 px) | 11/79 (1 stalls) | 0.3 / 28.8 / 41.6 | none |
| HUYGENS_CENTRIFUGA | plane | 0.001 | 1.486 | 0.001 | 0.98 | live | 0/93 (0 px) | 19/93 (0 stalls) | 2.5 / 21.6 / 23.4 | none |
| S_BEND | plane | 0.01 | 1.49 | 0.01 | 0.98 | live | 0/89 (0 px) | 0/89 (0 stalls) | 0.3 / 10.7 / 15.3 | none |
| STONE_FROM_THE_MAST | plane | 0.001 | 0.961 | 0.001 | 0.63 | live | 0/94 (0 px) | 7/94 (0 stalls) | 15.7 / 18.8 / 19.9 | lags |
| GALILEOS_FOLIO_116V_FLIGHTS | plane | 0.0005 | 0.45 | 0.0005 | 0.30 | recording (live owes 21.0 s) | 0/10 (0 px) | 10/10 (1 stalls) | 33.5 / 66.7 / 103.0 | hitches, under-60fps |
| RIGHT_HAND_WHEEL | solid | 0.001 | 1.495 | 0.001 | 0.97 | live | 0/76 (0 px) | 9/76 (6 stalls) | 1.2 / 34.1 / 49.0 | hitches |
| MIRROR_HELIX | solid | 0.001 | 1.489 | 0.001 | 0.98 | live | 0/92 (0 px) | 15/92 (0 stalls) | 0.4 / 26.0 / 29.9 | none |
| LEFT_HANDED_WORLD | solid | 0.001 | 1.489 | 0.001 | 0.98 | live | 0/93 (0 px) | 13/93 (0 stalls) | 0.4 / 17.8 / 21.0 | none |
| FLAT_CROSS_PRODUCT | plane | 0.001 | 1.512 | 0.001 | 1.00 | live | 0/91 (0 px) | 15/91 (0 stalls) | 7.1 / 25.3 / 29.6 | none |
| SPEEDS_THAT_DO_NOT_ADD | plane | 0.01 | 1.5 | 0.01 | 0.99 | live | 0/89 (0 px) | 13/89 (0 stalls) | 2.9 / 24.6 / 29.6 | none |
| CRUISING_ON_A_LATTICE | track | 0.001 | 1.496 | 0.001 | 0.99 | recording (live owes 0.8 s) | 0/94 (0 px) | 0/94 (0 stalls) | 3.1 / 4.3 / 15.1 | none |
| ZENO_ON_A_LATTICE | track | 0.001 | 1.501 | 0.001 | 1.00 | recording (live owes 1.1 s) | 0/94 (0 px) | 0/94 (0 stalls) | 1.3 / 7.0 / 11.6 | none |
| TIME_RUN_BACKWARDS | track | -0.001 | 1.506 | 0.001 | 0.99 | live | 0/94 (0 px) | 9/94 (0 stalls) | 4.0 / 18.7 / 24.1 | none |
| CLOCK_THAT_ROUNDS | track | 360 | 3.384e+04 | 360 | 22425.92 | live | 0/94 (0 px) | 0/94 (0 stalls) | 0.9 / 9.8 / 14.2 | none |
| CLOCK_WITHOUT_A_LEAST_COUNT | track | 360 | 3.384e+04 | 360 | 22438.76 | live | 0/94 (0 px) | 0/94 (0 stalls) | 3.0 / 5.8 / 6.5 | none |
| RANGES_THAT_MISS | track | 0.1 | 1.3 | 0.1 | 0.86 | live | 0/82 (0 px) | 0/82 (0 stalls) | 2.3 / 4.8 / 5.1 | none |
| A_WORLD_WHERE_THE_AXES_TALK | plane | 0.01 | 1.498 | 0.01 | 0.98 | recording (live owes 3.7 s) | 0/71 (0 px) | 0/71 (0 stalls) | 6.5 / 13.2 / 16.5 | none |
| VERTICAL_THROW_APEX | plane | 0.001 | 1.477 | 0.001 | 0.97 | recording (live owes 0.9 s) | 0/86 (0 px) | 5/86 (0 stalls) | 11.6 / 15.1 / 25.7 | none |
| AIR_PREVIEW | plane | 0.001 | 1.504 | 0.001 | 1.00 | live | 0/94 (0 px) | 0/94 (0 stalls) | 2.9 / 14.3 / 15.2 | none |
| GALILEOS_CANNON_ON_THE_TOWER | plane | 0.001 | 1.491 | 0.001 | 0.98 | recording (live owes 0.8 s) | 0/94 (0 px) | 2/94 (0 stalls) | 6.4 / 8.0 / 21.9 | none |
| LONG_SHOT | plane | 0.001 | 1.475 | 0.001 | 0.96 | recording (live owes 1.2 s) | 0/83 (0 px) | 1/83 (0 stalls) | 12.3 / 14.4 / 27.3 | none |
| YBC_7289_DIAGONAL | plane | 0.001 | 0.001 | 0.001 | 0.00 | live | 0/1 (0 px) | 0/1 (0 stalls) | 12.2 / 12.2 / 12.2 | none |
| NORMS_AROUND_THE_CIRCLE | plane | 0.01 | 1 | 0.01 | 0.65 | live | 0/53 (0 px) | 8/53 (2 stalls) | 4.8 / 32.3 / 48.7 | none |
| TWO_NORMS_AT_ONCE | plane | 0.001 | 1.482 | 0.001 | 0.98 | recording (live owes 1.2 s) | 0/87 (0 px) | 0/87 (0 stalls) | 6.1 / 8.5 / 12.8 | none |
| TAXICAB_CIRCLE | plane | 0.001 | 1.505 | 0.001 | 0.99 | live | 0/94 (0 px) | 6/94 (0 stalls) | 1.2 / 16.9 / 24.6 | none |
| HUYGENS_THEOREMS_ON_CIRCLES | plane | 0.001 | 0.334 | 0.001 | 0.22 | live | 0/12 (0 px) | 2/12 (2 stalls) | 7.7 / 113.6 / 150.1 | hitches |
| ACCELERATION_OFF_CENTRE | plane | 0.001 | 1.498 | 0.001 | 0.99 | live | 0/86 (0 px) | 5/86 (0 stalls) | 0.5 / 16.6 / 22.9 | none |
| CYCLOID_EVOLUTE | plane | 0.001 | 1.493 | 0.001 | 0.99 | live | 0/92 (0 px) | 1/92 (0 stalls) | 0.4 / 15.5 / 27.5 | none |
| HANDEDNESS_SWEEP | solid | 0.001 | 0.786 | 0.001 | 0.52 | live | 0/36 (0 px) | 5/36 (5 stalls) | 1.2 / 66.7 / 72.9 | hitches |

## What the faults left are

- hitches and lags on a preset drawn from the live scene: a scene of prescribed paths (the handedness sweeps, the Huygens theorems, the stone from the mast) has no recorded run to show, and reading it costs the simulation 30 to 400 ms a refresh (the curve's series), which no drawing can hide.
- the sweep is one machine's reading: a frame is its thread's CPU time, but a machine under other work (load average 30 to 60 during parts of this run) still inflates a frame through its caches.

## Where play drew from

- the live scene: 55
- the recorded run: 39

## Faults by kind

- few-ticks: 1
- hitches: 4
- lags: 1
- under-60fps: 2
- presets with no fault: 88 of 94
