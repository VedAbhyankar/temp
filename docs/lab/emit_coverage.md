# The emit stage's coverage

This page records which programs the emit stage holds, and how fast each back end runs them. The emit stage is in
sections 9 and 10 of `docs/project/plans/action_language.md`. `tools/emit_coverage.py` makes the table:

```
python tools/emit_coverage.py --limit 300 --out docs/lab/emit_coverage.md worlds tests/language/corpus
```

The tool reads every program in `worlds/` and in `tests/language/corpus/`, 931 programs. For each program, the check
stage runs, then the emit stage. A refused program shows the reason of the emit stage. An emitted program runs on the
reference engine and on each back end.

"holds" is "yes" when two things are true. The reference's state after every step lies inside the
back end's enclosure. Each watch of the reference fires inside the back end's window.

The speed-up is the wall time of the reference's run, with its watches, over the wall time of the back end's run. The
tool builds the C before the clock starts.

## The coverage on 2026-12-12, before the widening (branch `cloud/emit` at 993d3d53)

The emit stage emits 21 programs of 931, and they hold in both back ends. The stage also emits
`worlds/action/SPRING_PAIR.scene`, but its run divides by a range that holds 0. The reference's state lies inside both back ends' enclosures in
all 21 programs. The speed-up of the emitted Python is 4 to 380. The speed-up of the emitted C is 84 to 850.

The emit stage sent every program without rows of the action to the Boris step of charges. So the reasons of most
refusals name charges ("Boris in three axes", "beside charges"), and most of those programs have no charge.

### The counts

| programs | emitted, or the reason |
|---|---|
| 202 | refused: Boris in three axes (the emitted step holds a plane, B across it) |
| 142 | refused: the term planet field beside charges |
| 95 | refused: a constraint, a non-variational part or a bend beside charges |
| 85 | refused: the term gravitation beside charges |
| 64 | refused: the term uniform field beside charges |
| 36 | refused: the call watch_meeting |
| 34 | refused: the term given force beside charges |
| 32 | failed: TypeError: float() argument must be a string or a real number, not '...' |
| 28 | refused: the term spring beside charges |
| 27 | refused: a body without a charge, or held, beside charges |
| 21 | emitted |
| 14 | refused: the term given torque beside charges |
| 14 | refused: the term optical medium beside charges |
| 13 | refused: the term gas beside charges |
| 11 | error: the program has an error (check stage) |
| 11 | refused: the term gravity field beside charges |
| 10 | refused: the term relativity beside charges |
| 10 | refused: the term pair force beside charges |
| 9 | refused: the term waves beside charges |
| 7 | refused: the integrator implicit-midpoint: the emitted step holds Stormer-Verlet, RK4 and Boris (the implicit midpoint rule needs an interval Newton operator t |
| 6 | refused: A1.26 bent: a speed measured by a norm other than Euclid's: T is not 1/2 m /v/^2, a quadratic form |
| 6 | refused: no step size |
| 6 | failed: TypeError: cannot unpack non-iterable NoneType object |
| 4 | refused: the term turning frame |
| 4 | refused: the term one-sided pair force beside charges |
| 4 | refused: an oblate planet: its J2 term (A5.46) is not in the IR yet |
| 4 | refused: the term current beside charges |
| 4 | refused: the call watch_proper_time |
| 4 | refused: the term contact spring beside charges |
| 3 | refused: the theory adaptive: the emitted step holds Newtonian worlds |
| 3 | refused: the term idealization |
| 3 | refused: the term field beside charges |
| 2 | refused: a non-variational part (a Rayleigh function, an impact) |
| 2 | refused: the call add_charged_wire (from `charged_wire`) has no place in the action yet |
| 2 | refused: the call set_hue (from `colour`) has no place in the action yet |
| 2 | refused: a turning planet: the scene's frame turns with it, a term the IR does not hold yet |
| 2 | refused: the term shell beside charges |
| 1 | refused: a subsystem (the emitted step holds our universe's laws alone) |
| 1 | refused: an alternate universe (the emitted step holds our universe's laws alone) |
| 1 | failed: ZeroDivisionError: a divisor whose range holds 0 |
| 1 | refused: the call watch_arrival |
| 1 | refused: the call set_gravity_at_light_speed (from `gravity_at_light_speed`) has no place in the action yet |

### The table

| program | emitted, or the reason | steps | holds (Python, C) | speed-up Python | speed-up C |
|---|---|---|---|---|---|
| `worlds/action/DAMPED_OSCILLATOR.scene` | refused: a non-variational part (a Rayleigh function, an impact) | | | | |
| `worlds/action/DRIVEN_PENDULUM.scene` | emitted | 24000 | yes, yes | 35.8 | 493 |
| `worlds/action/FRICTION_HEATS_FLOOR.scene` | refused: a subsystem (the emitted step holds our universe's laws alone) | | | | |
| `worlds/action/INVERSE_CUBE.scene` | emitted | 6500 | yes, yes | 120.0 | 144 |
| `worlds/action/KEPLER_ORBIT.scene` | emitted | 16000 | yes, yes | 71.4 | 127 |
| `worlds/action/NEGATIVE_MASS.scene` | refused: an alternate universe (the emitted step holds our universe's laws alone) | | | | |
| `worlds/action/PENDULUM_BY_HAMILTONIAN.scene` | emitted | 1030 | yes, yes | 23.5 | 355 |
| `worlds/action/PROBES_ON_A_SPRING.scene` | refused: the theory adaptive: the emitted step holds Newtonian worlds | | | | |
| `worlds/action/PROBE_FORCED_NEWTONIAN.scene` | emitted | 3000 | yes, yes | 117.2 | 96 |
| `worlds/action/PROBE_PAST_POINT_THREE_C.scene` | refused: the theory adaptive: the emitted step holds Newtonian worlds | | | | |
| `worlds/action/ROD_PENDULUM.scene` | emitted | 1030 | yes, yes | 4.9 | 91 |
| `worlds/action/SPRING_PAIR.scene` | failed: ZeroDivisionError: a divisor whose range holds 0 | | | | |
| `worlds/action/SPRING_PAST_POINT_THREE_C.scene` | refused: the theory adaptive: the emitted step holds Newtonian worlds | | | | |
| `worlds/action/TURNING_HOOP.scene` | refused: the integrator implicit-midpoint: the emitted step holds Stormer-Verlet, RK4 and Boris (the implicit midpoint rule needs an interval Newton operator to enclose its solution) | | | | |
| `worlds/action/catalog/BEAD_ON_A_CYCLOID.scene` | refused: the integrator implicit-midpoint: the emitted step holds Stormer-Verlet, RK4 and Boris (the implicit midpoint rule needs an interval Newton operator to enclose its solution) | | | | |
| `worlds/action/catalog/BEAD_ON_A_HOOP.scene` | refused: the integrator implicit-midpoint: the emitted step holds Stormer-Verlet, RK4 and Boris (the implicit midpoint rule needs an interval Newton operator to enclose its solution) | | | | |
| `worlds/action/catalog/BEAD_ON_A_LINE.scene` | emitted | 800 | yes, yes | 19.6 | 107 |
| `worlds/action/catalog/CENTRAL_POWER.scene` | refused: the integrator implicit-midpoint: the emitted step holds Stormer-Verlet, RK4 and Boris (the implicit midpoint rule needs an interval Newton operator to enclose its solution) | | | | |
| `worlds/action/catalog/DOUBLE_PENDULUM.scene` | refused: the integrator implicit-midpoint: the emitted step holds Stormer-Verlet, RK4 and Boris (the implicit midpoint rule needs an interval Newton operator to enclose its solution) | | | | |
| `worlds/action/catalog/EASTWARD_FALL.scene` | refused: the term turning frame | | | | |
| `worlds/action/catalog/FOUCAULT_PENDULUM.scene` | refused: the term turning frame | | | | |
| `worlds/action/catalog/PENDULUM.scene` | emitted | 2000 | yes, yes | 4.1 | 84 |
| `worlds/action/catalog/SPRING_PENDULUM.scene` | refused: the integrator implicit-midpoint: the emitted step holds Stormer-Verlet, RK4 and Boris (the implicit midpoint rule needs an interval Newton operator to enclose its solution) | | | | |
| `worlds/action/catalog/SUN_AND_JUPITER.scene` | refused: the term turning frame | | | | |
| `worlds/action/catalog/THROWN_BALL.scene` | emitted | 2000 | yes, yes | 21.0 | 85 |
| `worlds/action/catalog/TRIPLE_PENDULUM.scene` | refused: the integrator implicit-midpoint: the emitted step holds Stormer-Verlet, RK4 and Boris (the implicit midpoint rule needs an interval Newton operator to enclose its solution) | | | | |
| `worlds/examples/BALL_BOUNCES_BACK.scene` | refused: the term planet field beside charges | | | | |
| `worlds/examples/BALL_DROP.scene` | refused: the term planet field beside charges | | | | |
| `worlds/examples/CART_AND_CAR.scene` | refused: the term given force beside charges | | | | |
| `worlds/examples/CUT_SHOT.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/examples/DRIFT_PROTON_AND_ALPHA.scene` | emitted | 400 | yes, yes | 175.9 | 612 |
| `worlds/examples/DRIFT_PROTON_AND_ALPHA_BENT.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/examples/EARTH_AND_MOON.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/examples/ELECTRONS_AT_THE_ULTIMATE_SPEED.scene` | refused: the term relativity beside charges | | | | |
| `worlds/examples/ELECTROSTATICS_OFF.scene` | emitted | 100 | yes, yes | 187.2 | 247 |
| `worlds/examples/GALILEOS_MOONS_1610.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/examples/HUYGENS_SECOND.scene` | refused: the term planet field beside charges | | | | |
| `worlds/examples/LAUNCH_45.scene` | refused: the term uniform field beside charges | | | | |
| `worlds/examples/LIKE_AND_UNLIKE.scene` | emitted | 1000 | yes, yes | 244.1 | 642 |
| `worlds/examples/PROJECTILE_IN_COMPONENTS.scene` | refused: the term uniform field beside charges | | | | |
| `worlds/examples/THIRD_LAW_INVERSE_CUBE.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/films/LAUNCH_45.scene` | refused: the term uniform field beside charges | | | | |
| `worlds/films/MAGNETISM_IS_RELATIVITY.scene` | refused: the call add_charged_wire (from `charged_wire`) has no place in the action yet | | | | |
| `worlds/films/MAGNETISM_IS_RELATIVITY_OUR_C.scene` | refused: the call add_charged_wire (from `charged_wire`) has no place in the action yet | | | | |
| `worlds/ideal/ATWOOD_HEAVY_STRING.scene` | emitted | 1000 | yes, yes | 25.2 | 167 |
| `worlds/ideal/ATWOOD_IDEAL_STRING.scene` | refused: the term idealization | | | | |
| `worlds/ideal/INCLINE_FRICTIONLESS.scene` | refused: the term idealization | | | | |
| `worlds/ideal/INCLINE_WITH_FRICTION.scene` | refused: a non-variational part (a Rayleigh function, an impact) | | | | |
| `worlds/ideal/SLACK_STRING_PENDULUM.scene` | refused: the term idealization | | | | |
| `worlds/parts/ideal/atwood.scene` | error: the program has an error (check stage) | | | | |
| `worlds/parts/ideal/atwood_resolved.scene` | error: the program has an error (check stage) | | | | |
| `worlds/parts/ideal/incline.scene` | error: the program has an error (check stage) | | | | |
| `worlds/parts/ideal/incline_resolved.scene` | error: the program has an error (check stage) | | | | |
| `worlds/parts/ideal/string_pendulum.scene` | error: the program has an error (check stage) | | | | |
| `worlds/parts/ideal/string_pendulum_resolved.scene` | error: the program has an error (check stage) | | | | |
| `worlds/parts/launch.scene` | error: the program has an error (check stage) | | | | |
| `worlds/tier0/ACHILLES_AND_THE_TORTOISE.scene` | failed: TypeError: float() argument must be a string or a real number, not 'Word' | | | | |
| `worlds/tier0/ADDED_ACCELERATION.scene` | failed: TypeError: float() argument must be a string or a real number, not 'Word' | | | | |
| `worlds/tier0/BALL_DROP.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier0/BRAKING_CAR.scene` | failed: TypeError: float() argument must be a string or a real number, not 'Word' | | | | |
| `worlds/tier0/CAR_FROM_REST.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier0/CHASE.scene` | refused: the call watch_meeting | | | | |
| `worlds/tier0/CHASE_AT_EQUAL_SPEEDS.scene` | refused: the call watch_meeting | | | | |
| `worlds/tier0/CHASE_ON_A_MOVING_DECK.scene` | refused: the call watch_meeting | | | | |
| `worlds/tier0/CLOCK_THAT_ROUNDS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier0/CLOCK_WITHOUT_A_LEAST_COUNT.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier0/CRUISING.scene` | failed: TypeError: float() argument must be a string or a real number, not 'Word' | | | | |
| `worlds/tier0/CRUISING_ON_A_LATTICE.scene` | failed: TypeError: float() argument must be a string or a real number, not 'Word' | | | | |
| `worlds/tier0/CRUISING_SWEEP.scene` | failed: TypeError: float() argument must be a string or a real number, not 'Word' | | | | |
| `worlds/tier0/DECK_SPEED_SWEEP.scene` | refused: the call set_hue (from `colour`) has no place in the action yet | | | | |
| `worlds/tier0/DROPPED_AND_THROWN.scene` | refused: the call watch_meeting | | | | |
| `worlds/tier0/EULER_ERROR_GROWS.scene` | failed: TypeError: float() argument must be a string or a real number, not 'Word' | | | | |
| `worlds/tier0/GALILEOS_FOLIO_107V.scene` | failed: TypeError: float() argument must be a string or a real number, not 'Word' | | | | |
| `worlds/tier0/GALILEOS_INCLINED_PLANE.scene` | failed: TypeError: float() argument must be a string or a real number, not 'Word' | | | | |
| `worlds/tier0/GALILEOS_SHIP_CABIN.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier0/GALILEOS_TRUNCATED_ROOTS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier0/HALVING_THE_STEP.scene` | failed: TypeError: float() argument must be a string or a real number, not 'Word' | | | | |
| `worlds/tier0/HEAD_ON.scene` | refused: the call watch_meeting | | | | |
| `worlds/tier0/LEDGE_THROW.scene` | failed: TypeError: float() argument must be a string or a real number, not 'Word' | | | | |
| `worlds/tier0/MEETING_OF_RANGES.scene` | refused: the call watch_meeting | | | | |
| `worlds/tier0/ODD_NUMBERS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier0/ONE_MEETING_ON_THREE_WORLDS.scene` | refused: the call watch_meeting | | | | |
| `worlds/tier0/PATRIOT_CLOCK.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier0/RANGES_THAT_MISS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier0/RANGE_BY_ITS_INPUT.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier0/RANGE_IN_MOTION.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier0/ROCKET.scene` | failed: TypeError: float() argument must be a string or a real number, not 'Word' | | | | |
| `worlds/tier0/SHIP_THAT_FLUTTERS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier0/SPEED_PROPORTIONAL_TO_DISTANCE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier0/THROWN_UP.scene` | failed: TypeError: float() argument must be a string or a real number, not 'Word' | | | | |
| `worlds/tier0/TIMED_FINISH.scene` | failed: TypeError: float() argument must be a string or a real number, not 'Word' | | | | |
| `worlds/tier0/TIMES_SQUARED.scene` | failed: TypeError: float() argument must be a string or a real number, not 'Word' | | | | |
| `worlds/tier0/TIME_RUN_BACKWARDS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier0/TORTOISE_SPEEDS_UP.scene` | refused: the call watch_meeting | | | | |
| `worlds/tier0/TRIP.scene` | failed: TypeError: float() argument must be a string or a real number, not 'Word' | | | | |
| `worlds/tier0/TWO_CARS_THAT_MAY_HAVE_MET.scene` | refused: the call watch_meeting | | | | |
| `worlds/tier0/ZENO_ON_A_LATTICE.scene` | refused: the call watch_meeting | | | | |
| `worlds/tier0/ZENO_SPEED_RATIOS.scene` | refused: the call watch_meeting | | | | |
| `worlds/tier1/ACCELERATION_OFF_CENTRE.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier1/AIR_PREVIEW.scene` | refused: the term uniform field beside charges | | | | |
| `worlds/tier1/A_WORLD_WHERE_THE_AXES_TALK.scene` | refused: the term uniform field beside charges | | | | |
| `worlds/tier1/BALL_FROM_A_MOVING_CART.scene` | refused: the term uniform field beside charges | | | | |
| `worlds/tier1/CAR_THROUGH_A_BEND.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier1/CATCH_ON_A_TRAIN.scene` | refused: the call watch_meeting | | | | |
| `worlds/tier1/CLIFF_LAUNCH.scene` | refused: the term uniform field beside charges | | | | |
| `worlds/tier1/CLIMB_IN_A_CROSSWIND.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier1/COMPLEMENTARY_ANGLES.scene` | refused: the term uniform field beside charges | | | | |
| `worlds/tier1/CROSSING_STRAIGHT_OVER.scene` | refused: the term uniform field beside charges | | | | |
| `worlds/tier1/CYCLOID_CUSP.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier1/CYCLOID_EVOLUTE.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier1/FIRED_BACKWARDS_FROM_A_TRAIN.scene` | refused: the term uniform field beside charges | | | | |
| `worlds/tier1/FLAT_CROSS_PRODUCT.scene` | refused: the term uniform field beside charges | | | | |
| `worlds/tier1/GALILEOS_CANNON_ON_THE_TOWER.scene` | refused: the term uniform field beside charges | | | | |
| `worlds/tier1/GALILEOS_CHORDS.scene` | refused: the term uniform field beside charges | | | | |
| `worlds/tier1/GALILEOS_FOLIO_116V_FLIGHTS.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier1/HANDEDNESS_SWEEP.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier1/HUYGENS_CENTRIFUGA.scene` | refused: the term uniform field beside charges | | | | |
| `worlds/tier1/HUYGENS_THEOREMS_ON_CIRCLES.scene` | refused: the term uniform field beside charges | | | | |
| `worlds/tier1/KICK_TO_THE_SIDE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier1/LAUNCH_45.scene` | refused: the term uniform field beside charges | | | | |
| `worlds/tier1/LEFT_HANDED_WORLD.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier1/LONG_SHOT.scene` | refused: the term uniform field beside charges | | | | |
| `worlds/tier1/MIRROR_HELIX.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier1/MONKEY_AND_HUNTER.scene` | refused: the call watch_meeting | | | | |
| `worlds/tier1/MOON_CENTRIPETAL.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier1/MOON_CENTRIPETAL_AS_NEWTON.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier1/NEWTONS_POLYGON.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier1/NORMS_AROUND_THE_CIRCLE.scene` | refused: the term uniform field beside charges | | | | |
| `worlds/tier1/ONE_BALL_TWO_TRAINS.scene` | refused: the term uniform field beside charges | | | | |
| `worlds/tier1/PASSING_SHIPS.scene` | refused: the call watch_meeting | | | | |
| `worlds/tier1/PROJECTILE_DECOMPOSED.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier1/PROJECTILE_IN_COMPONENTS.scene` | refused: the term uniform field beside charges | | | | |
| `worlds/tier1/RAIN_AND_CAR.scene` | refused: the term uniform field beside charges | | | | |
| `worlds/tier1/RIGHT_HAND_WHEEL.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier1/RIVER_CROSSING.scene` | refused: the term uniform field beside charges | | | | |
| `worlds/tier1/ROLLED_OFF_A_TABLE.scene` | refused: the term uniform field beside charges | | | | |
| `worlds/tier1/SAME_UPWARD_SPEED.scene` | refused: the term uniform field beside charges | | | | |
| `worlds/tier1/SEMI_PARABOLA.scene` | refused: the term uniform field beside charges | | | | |
| `worlds/tier1/SIDEWAYS_BURN.scene` | refused: the term uniform field beside charges | | | | |
| `worlds/tier1/SLANTED_ACCELERATION.scene` | refused: the term uniform field beside charges | | | | |
| `worlds/tier1/SPEEDS_THAT_DO_NOT_ADD.scene` | refused: the term uniform field beside charges | | | | |
| `worlds/tier1/STONE_FROM_THE_MAST.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier1/S_BEND.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier1/TAXICAB_CIRCLE.scene` | refused: A1.26 bent: a speed measured by a norm other than Euclid's: T is not 1/2 m /v/^2, a quadratic form | | | | |
| `worlds/tier1/THROWN_AT_A_WALL.scene` | refused: the term uniform field beside charges | | | | |
| `worlds/tier1/TWO_NORMS_AT_ONCE.scene` | refused: A1.26 bent: a speed measured by a norm other than Euclid's: T is not 1/2 m /v/^2, a quadratic form | | | | |
| `worlds/tier1/UNIFORM_CIRCLE.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier1/VERTICAL_THROW_APEX.scene` | refused: the term uniform field beside charges | | | | |
| `worlds/tier1/WHEEL_SPUN_UP.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier1/YBC_7289_DIAGONAL.scene` | refused: the term uniform field beside charges | | | | |
| `worlds/tier2/APPLE_IN_A_FALLING_ELEVATOR.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier2/ARISTOTLES_WORLD.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier2/BLOCK_PUSHED.scene` | refused: the term given force beside charges | | | | |
| `worlds/tier2/CANNON_PUSH.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier2/CART_AND_CAR.scene` | refused: the term given force beside charges | | | | |
| `worlds/tier2/CRATE_ON_THE_MOON.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier2/CROSSWIND_KICK.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier2/DIRECTIONAL_INERTIA.scene` | refused: the term given force beside charges | | | | |
| `worlds/tier2/DOCKING.scene` | refused: the term given force beside charges | | | | |
| `worlds/tier2/FALLING_ELEVATOR.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier2/FIRST_LAW.scene` | refused: the term given force beside charges | | | | |
| `worlds/tier2/FORCES_ADD.scene` | refused: the term given force beside charges | | | | |
| `worlds/tier2/HAMMER_AND_FEATHER.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier2/HOVER.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier2/MARS_CLIMATE_ORBITER.scene` | refused: the term given force beside charges | | | | |
| `worlds/tier2/MASSES_FALL_TOGETHER.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier2/MASSES_ON_ONE_PATH.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier2/MODEL_ROCKET.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier2/PAIR_PUSHES_ITSELF.scene` | refused: the term one-sided pair force beside charges | | | | |
| `worlds/tier2/PULLED_TOGETHER.scene` | refused: the call watch_meeting | | | | |
| `worlds/tier2/SKATERS_PUSH_APART.scene` | refused: the term pair force beside charges | | | | |
| `worlds/tier2/SKATERS_WITHOUT_THE_THIRD_LAW.scene` | refused: the term one-sided pair force beside charges | | | | |
| `worlds/tier2/THIRD_LAW_SWITCHED_OFF.scene` | refused: the term pair force beside charges | | | | |
| `worlds/tier2/TUG_OF_WAR.scene` | refused: the term given force beside charges | | | | |
| `worlds/tier2/WEIGHED_WITHOUT_WEIGHT.scene` | refused: the term pair force beside charges | | | | |
| `worlds/tier2/WIND_ON_LIGHT_AND_HEAVY.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier3/BLOCK_WORK.scene` | refused: the term given force beside charges | | | | |
| `worlds/tier3/BRAKING_WORK.scene` | refused: the term given force beside charges | | | | |
| `worlds/tier3/CAR_POWER.scene` | refused: the term given force beside charges | | | | |
| `worlds/tier3/CRASH_AS_A_FALL.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier3/DRONE_CLIMB.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier3/DROP_ENERGY.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier3/EULER_ENERGY_DRIFT.scene` | refused: the term gravity field beside charges | | | | |
| `worlds/tier3/HEAVY_AND_LIGHT_ENERGY.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier3/JOULES_PADDLE.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier3/KICKS_IN_SPACE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier3/LAUNCH_ENERGY.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier3/LEIBNIZ_LIVING_FORCE.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier3/PULL_SWITCHED_ON_MID_FLIGHT.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier3/PUSH_APART.scene` | refused: the term pair force beside charges | | | | |
| `worlds/tier3/ROCKET_WORK.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier3/SAME_SPEED_ANY_DIRECTION.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier3/SAME_WORK_TWO_RATES.scene` | refused: the term given force beside charges | | | | |
| `worlds/tier3/SIDEWAYS_WORK.scene` | refused: the term given force beside charges | | | | |
| `worlds/tier3/THROWN_UP_ENERGY.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier3/WORK_BY_WEIGHT.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier3/WORK_SEEN_FROM_A_TRAIN.scene` | refused: the term given force beside charges | | | | |
| `worlds/tier3/ZERO_OF_POTENTIAL.scene` | refused: the term gravity field beside charges | | | | |
| `worlds/tier4/AIR_TABLE.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier4/ASTRONAUT_THROWS_A_WRENCH.scene` | refused: the call watch_meeting | | | | |
| `worlds/tier4/BOWLING.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier4/COLLISION_IN_SPACE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier4/CRADLE_TWO_IN_TWO_OUT.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier4/CROSSROADS.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier4/CUT_SHOT.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier4/DESCARTES_RULES_OF_IMPACT.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier4/GLANCING_PUCKS.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier4/GLIDERS_EXCHANGE.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier4/GLIDERS_PUSHED_APART.scene` | refused: the term pair force beside charges | | | | |
| `worlds/tier4/GLIDERS_STICK.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier4/GODDARD_1926.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier4/GRAVITY_LOSS.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier4/HUYGENS_AND_WREN.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier4/MOMENTUM_FROM_NOWHERE.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier4/MUNCHHAUSEN.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier4/NEGATIVE_MASS_COLLISION.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier4/NEWTONS_PENDULUM_COLLISIONS.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier4/PASSING_THROUGH.scene` | refused: the call watch_meeting | | | | |
| `worlds/tier4/PUCK_STRUCK_SIDEWAYS.scene` | refused: the term given force beside charges | | | | |
| `worlds/tier4/REAR_END.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier4/ROBINS_PENDULUM.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier4/ROW_OF_BALLS.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier4/SLED_PUSH.scene` | refused: the term given force beside charges | | | | |
| `worlds/tier4/STACKED_BALL_DROP.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier4/STOP_SHOT.scene` | refused: the call watch_meeting | | | | |
| `worlds/tier4/TACKLE.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier4/TENNIS_AND_BASKETBALL.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier4/THE_EARTH_RECOILS.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier4/THROWN_AT_EACH_OTHER.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier4/TSIOLKOVSKY_1903.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier4/TWO_STAGES.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier5/ADAMS_PLANET.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier5/BALLS_PULL_AS_THEY_FALL.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier5/BINARY_STARS.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/CAPTURE_BY_DRAG.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier5/CAVENDISH_WEIGHS_THE_EARTH.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/EAGLES_DESCENT_ORBIT.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier5/EARTH_AND_MOON.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/EARTH_FLATTENED.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/ESCAPE_SPEED.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/EUCLIDEAN_ORBIT.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/FALL_FROM_THE_MOONS_DISTANCE.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/FIELD_TURNED_OFF.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier5/FIELD_WITH_MEMBERS.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier5/FIGURE_EIGHT.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/FLYBY_CANNOT_CAPTURE.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/FORWARD_DRIVE.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/FOUR_AXES_ORBITS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier5/GALILEAN_MOONS.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/GALILEOS_MOONS_1610.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/GRAVITATIONAL_SLINGSHOT.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/GROWING_G.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/HALLEYS_COMET_RETURNS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier5/INVERSE_CUBE_SPIRAL.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/KEPLER_THIRD_LAW.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/LAUNCH_SITE_SPEED.scene` | refused: a turning planet: the scene's frame turns with it, a term the IR does not hold yet | | | | |
| `worlds/tier5/LE_VERRIERS_PLANET.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier5/MANHATTAN_SPEEDS.scene` | refused: A1.26 bent: a speed measured by a norm other than Euclid's: T is not 1/2 m /v/^2, a quadratic form | | | | |
| `worlds/tier5/MARS_ELLIPSE_AND_EQUANT.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/MERCURYS_PERIHELION.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier5/MERCURY_ELLIPSE.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/MOON_AROUND_THE_SUN.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/NEGATIVE_MASS_RUNAWAY.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/NEPTUNE_INVERSE_PROBLEM.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier5/NEWTONS_CANNON.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/NEWTONS_MOON_TEST.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/NEWTONS_MOUNTAIN.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier5/NEWTONS_SUN_TO_MOON.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/ORBIT_IN_COMPONENTS.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/ORBIT_RAISING_BURN.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/PARKING_ORBIT_NODE_DRIFT.scene` | refused: an oblate planet: its J2 term (A5.46) is not in the IR yet | | | | |
| `worlds/tier5/PHASE_PATCH_EULER.scene` | refused: the term spring beside charges | | | | |
| `worlds/tier5/PHASE_PATCH_LEAPFROG.scene` | refused: the term spring beside charges | | | | |
| `worlds/tier5/PHASE_PATCH_RK4.scene` | refused: the term spring beside charges | | | | |
| `worlds/tier5/PHASE_PATCH_STIFFENING_SPRING.scene` | refused: the term spring beside charges | | | | |
| `worlds/tier5/PHASE_PATCH_SYMPLECTIC_EULER.scene` | refused: the term spring beside charges | | | | |
| `worlds/tier5/ROEMER_LIGHT_TIME.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/SATELLITE_EULER.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/SATELLITE_SYMPLECTIC.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/SATELLITE_VERLET.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/SCHIEHALLION.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier5/SPRING_AND_NEAP_TIDES.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/SUN_SYNCHRONOUS_ORBIT.scene` | refused: an oblate planet: its J2 term (A5.46) is not in the IR yet | | | | |
| `worlds/tier5/SYMPLECTIC_FALL.scene` | refused: the term gravity field beside charges | | | | |
| `worlds/tier5/TAXICAB_ORBIT_BY_FORCE.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/TAXICAB_ORBIT_BY_POTENTIAL.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/THIRD_LAW_INVERSE_CUBE.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/THREE_BODY_CAPTURE.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/TIDAL_FIELD_ROUND_THE_EARTH.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/TIDES_IN_AN_INVERSE_CUBE_UNIVERSE.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/TIDES_WITH_THE_MOON_AT_HALF_THE_DISTANCE.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/TROJAN_ASTEROID.scene` | refused: the term gravitation beside charges | | | | |
| `worlds/tier5/UNIFORM_FIELD_FROM_NEWTON.scene` | refused: the term gravity field beside charges | | | | |
| `worlds/tier5/UNSEEN_PLANET_FOUND.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier5/VERLET_ENERGY_KEPT.scene` | refused: the term gravity field beside charges | | | | |
| `worlds/tier6/BALL_ACROSS_A_MERRY_GO_ROUND.scene` | refused: a body without a charge, or held, beside charges | | | | |
| `worlds/tier6/BRAKED_FLYWHEEL.scene` | refused: the term given torque beside charges | | | | |
| `worlds/tier6/COUPLE_AND_PUSH.scene` | refused: the term given torque beside charges | | | | |
| `worlds/tier6/FOUCAULT_PENDULUM_AT_BLUMENAU.scene` | refused: the term spring beside charges | | | | |
| `worlds/tier6/FOUCAULT_PENDULUM_AT_THE_OBSERVATOIRE.scene` | refused: the term spring beside charges | | | | |
| `worlds/tier6/FOUCAULT_PENDULUM_ON_A_TURNTABLE.scene` | refused: the term spring beside charges | | | | |
| `worlds/tier6/MOON_LIBRATION.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier6/MOTOR_SPINS_A_WHEEL.scene` | refused: the term given torque beside charges | | | | |
| `worlds/tier6/ONE_TORQUE_THREE_SHAPES.scene` | refused: the term given torque beside charges | | | | |
| `worlds/tier6/POINSOT_CONSTRUCTION.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier6/PRECESSION_OF_THE_EQUINOXES.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier6/REACTION_WHEEL.scene` | refused: the term given torque beside charges | | | | |
| `worlds/tier6/ROD_FROM_LUMPS.scene` | refused: the term given torque beside charges | | | | |
| `worlds/tier6/SPINNING_BATON.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier6/SPINNING_WHEEL.scene` | refused: a body without a charge, or held, beside charges | | | | |
| `worlds/tier6/TENNIS_RACKET_FLIP.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier6/TOUTATIS_TUMBLES.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `worlds/tier6/WHERE_THE_MASS_IS.scene` | refused: the term given torque beside charges | | | | |
| `worlds/tier7/BALL_BOUNCES_BACK.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier7/BALL_BOUNCES_HIGHER.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier7/BALL_BOUNCES_LOWER.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier7/BALL_BOUNCES_ON_THE_MOON.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier7/BALL_OFF_A_WALL.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier7/BLOCK_ON_A_FRICTIONLESS_SLOPE.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier7/BOX_LANDS_ON_A_CORNER.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier7/CORNER_SENDS_IT_BACK.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier7/CRADLE_THAT_GAINS.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier7/DISCS_MEET_OFF_CENTRE.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier7/DOMINOES_ON_ICE.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier7/GLANCING_HIT_WITHOUT_THE_THIRD_LAW.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier7/ICE_LAW_BESIDE_CONSTANT_E.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier7/ICE_SPHERES_AND_SATURNS_RINGS.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier7/NEWTONS_CRADLE.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier7/NEWTONS_PENDULUMS.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier7/PUSHES_ON_TWO_LINES.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier7/ROD_STRUCK_OFF_CENTRE.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier7/SUPERBALL_IN_A_BOX.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier7/THE_BREAK.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `worlds/tier7/THREE_BOX_STACK.scene` | refused: the term planet field beside charges | | | | |
| `worlds/tier7/THREE_RESTITUTIONS.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier0/ACHILLES_AND_THE_TORTOISE.scene` | failed: TypeError: float() argument must be a string or a real number, not 'Word' | | | | |
| `tests/language/corpus/tier0/ADDED_ACCELERATION.scene` | failed: TypeError: float() argument must be a string or a real number, not 'Word' | | | | |
| `tests/language/corpus/tier0/BALL_DROP.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier0/BRAKING_CAR.scene` | failed: TypeError: float() argument must be a string or a real number, not 'Word' | | | | |
| `tests/language/corpus/tier0/CAR_FROM_REST.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier0/CHASE.scene` | refused: the call watch_meeting | | | | |
| `tests/language/corpus/tier0/CHASE_AT_EQUAL_SPEEDS.scene` | refused: the call watch_meeting | | | | |
| `tests/language/corpus/tier0/CHASE_ON_A_MOVING_DECK.scene` | refused: the call watch_meeting | | | | |
| `tests/language/corpus/tier0/CLOCK_THAT_ROUNDS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier0/CLOCK_WITHOUT_A_LEAST_COUNT.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier0/CRUISING.scene` | failed: TypeError: float() argument must be a string or a real number, not 'Word' | | | | |
| `tests/language/corpus/tier0/CRUISING_ON_A_LATTICE.scene` | failed: TypeError: float() argument must be a string or a real number, not 'Word' | | | | |
| `tests/language/corpus/tier0/CRUISING_SWEEP.scene` | failed: TypeError: float() argument must be a string or a real number, not 'Word' | | | | |
| `tests/language/corpus/tier0/DECK_SPEED_SWEEP.scene` | refused: the call set_hue (from `colour`) has no place in the action yet | | | | |
| `tests/language/corpus/tier0/DROPPED_AND_THROWN.scene` | refused: the call watch_meeting | | | | |
| `tests/language/corpus/tier0/EULER_ERROR_GROWS.scene` | failed: TypeError: float() argument must be a string or a real number, not 'Word' | | | | |
| `tests/language/corpus/tier0/GALILEOS_FOLIO_107V.scene` | failed: TypeError: float() argument must be a string or a real number, not 'Word' | | | | |
| `tests/language/corpus/tier0/GALILEOS_INCLINED_PLANE.scene` | failed: TypeError: float() argument must be a string or a real number, not 'Word' | | | | |
| `tests/language/corpus/tier0/GALILEOS_SHIP_CABIN.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier0/GALILEOS_TRUNCATED_ROOTS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier0/HALVING_THE_STEP.scene` | failed: TypeError: float() argument must be a string or a real number, not 'Word' | | | | |
| `tests/language/corpus/tier0/HEAD_ON.scene` | refused: the call watch_meeting | | | | |
| `tests/language/corpus/tier0/LEDGE_THROW.scene` | failed: TypeError: float() argument must be a string or a real number, not 'Word' | | | | |
| `tests/language/corpus/tier0/MEETING_OF_RANGES.scene` | refused: the call watch_meeting | | | | |
| `tests/language/corpus/tier0/ODD_NUMBERS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier0/ONE_MEETING_ON_THREE_WORLDS.scene` | refused: the call watch_meeting | | | | |
| `tests/language/corpus/tier0/PATRIOT_CLOCK.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier0/RANGES_THAT_MISS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier0/RANGE_BY_ITS_INPUT.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier0/RANGE_IN_MOTION.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier0/ROCKET.scene` | failed: TypeError: float() argument must be a string or a real number, not 'Word' | | | | |
| `tests/language/corpus/tier0/SHIP_THAT_FLUTTERS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier0/SPEED_PROPORTIONAL_TO_DISTANCE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier0/THROWN_UP.scene` | failed: TypeError: float() argument must be a string or a real number, not 'Word' | | | | |
| `tests/language/corpus/tier0/TIMED_FINISH.scene` | failed: TypeError: float() argument must be a string or a real number, not 'Word' | | | | |
| `tests/language/corpus/tier0/TIMES_SQUARED.scene` | failed: TypeError: float() argument must be a string or a real number, not 'Word' | | | | |
| `tests/language/corpus/tier0/TIME_RUN_BACKWARDS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier0/TORTOISE_SPEEDS_UP.scene` | refused: the call watch_meeting | | | | |
| `tests/language/corpus/tier0/TRIP.scene` | failed: TypeError: float() argument must be a string or a real number, not 'Word' | | | | |
| `tests/language/corpus/tier0/TWO_CARS_THAT_MAY_HAVE_MET.scene` | refused: the call watch_meeting | | | | |
| `tests/language/corpus/tier0/ZENO_ON_A_LATTICE.scene` | refused: the call watch_meeting | | | | |
| `tests/language/corpus/tier0/ZENO_SPEED_RATIOS.scene` | refused: the call watch_meeting | | | | |
| `tests/language/corpus/tier1/ACCELERATION_OFF_CENTRE.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier1/AIR_PREVIEW.scene` | refused: the term uniform field beside charges | | | | |
| `tests/language/corpus/tier1/A_WORLD_WHERE_THE_AXES_TALK.scene` | refused: no step size | | | | |
| `tests/language/corpus/tier1/BALL_FROM_A_MOVING_CART.scene` | refused: the term uniform field beside charges | | | | |
| `tests/language/corpus/tier1/CAR_THROUGH_A_BEND.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier1/CATCH_ON_A_TRAIN.scene` | refused: the call watch_meeting | | | | |
| `tests/language/corpus/tier1/CLIFF_LAUNCH.scene` | refused: the term uniform field beside charges | | | | |
| `tests/language/corpus/tier1/CLIMB_IN_A_CROSSWIND.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier1/COMPLEMENTARY_ANGLES.scene` | refused: the term uniform field beside charges | | | | |
| `tests/language/corpus/tier1/CROSSING_STRAIGHT_OVER.scene` | refused: the term uniform field beside charges | | | | |
| `tests/language/corpus/tier1/CYCLOID_CUSP.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier1/CYCLOID_EVOLUTE.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier1/FIRED_BACKWARDS_FROM_A_TRAIN.scene` | refused: the term uniform field beside charges | | | | |
| `tests/language/corpus/tier1/FLAT_CROSS_PRODUCT.scene` | refused: the term uniform field beside charges | | | | |
| `tests/language/corpus/tier1/GALILEOS_CANNON_ON_THE_TOWER.scene` | refused: the term uniform field beside charges | | | | |
| `tests/language/corpus/tier1/GALILEOS_CHORDS.scene` | refused: the term uniform field beside charges | | | | |
| `tests/language/corpus/tier1/GALILEOS_FOLIO_116V_FLIGHTS.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier1/HANDEDNESS_SWEEP.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier1/HUYGENS_CENTRIFUGA.scene` | refused: the term uniform field beside charges | | | | |
| `tests/language/corpus/tier1/HUYGENS_THEOREMS_ON_CIRCLES.scene` | refused: the term uniform field beside charges | | | | |
| `tests/language/corpus/tier1/KICK_TO_THE_SIDE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier1/LAUNCH_45.scene` | refused: the term uniform field beside charges | | | | |
| `tests/language/corpus/tier1/LEFT_HANDED_WORLD.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier1/LONG_SHOT.scene` | refused: the term uniform field beside charges | | | | |
| `tests/language/corpus/tier1/MIRROR_HELIX.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier1/MONKEY_AND_HUNTER.scene` | refused: the call watch_meeting | | | | |
| `tests/language/corpus/tier1/MOON_CENTRIPETAL.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier1/MOON_CENTRIPETAL_AS_NEWTON.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier1/NEWTONS_POLYGON.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier1/NORMS_AROUND_THE_CIRCLE.scene` | refused: the term uniform field beside charges | | | | |
| `tests/language/corpus/tier1/ONE_BALL_TWO_TRAINS.scene` | refused: the term uniform field beside charges | | | | |
| `tests/language/corpus/tier1/PASSING_SHIPS.scene` | refused: the call watch_meeting | | | | |
| `tests/language/corpus/tier1/PROJECTILE_DECOMPOSED.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier1/PROJECTILE_IN_COMPONENTS.scene` | refused: the term uniform field beside charges | | | | |
| `tests/language/corpus/tier1/RAIN_AND_CAR.scene` | refused: the term uniform field beside charges | | | | |
| `tests/language/corpus/tier1/RIGHT_HAND_WHEEL.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier1/RIVER_CROSSING.scene` | refused: the term uniform field beside charges | | | | |
| `tests/language/corpus/tier1/ROLLED_OFF_A_TABLE.scene` | refused: the term uniform field beside charges | | | | |
| `tests/language/corpus/tier1/SAME_UPWARD_SPEED.scene` | refused: the term uniform field beside charges | | | | |
| `tests/language/corpus/tier1/SEMI_PARABOLA.scene` | refused: the term uniform field beside charges | | | | |
| `tests/language/corpus/tier1/SIDEWAYS_BURN.scene` | refused: the term uniform field beside charges | | | | |
| `tests/language/corpus/tier1/SLANTED_ACCELERATION.scene` | refused: the term uniform field beside charges | | | | |
| `tests/language/corpus/tier1/SPEEDS_THAT_DO_NOT_ADD.scene` | refused: the term uniform field beside charges | | | | |
| `tests/language/corpus/tier1/STONE_FROM_THE_MAST.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier1/S_BEND.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier1/TAXICAB_CIRCLE.scene` | refused: A1.26 bent: a speed measured by a norm other than Euclid's: T is not 1/2 m /v/^2, a quadratic form | | | | |
| `tests/language/corpus/tier1/THROWN_AT_A_WALL.scene` | refused: the term uniform field beside charges | | | | |
| `tests/language/corpus/tier1/TWO_NORMS_AT_ONCE.scene` | refused: A1.26 bent: a speed measured by a norm other than Euclid's: T is not 1/2 m /v/^2, a quadratic form | | | | |
| `tests/language/corpus/tier1/UNIFORM_CIRCLE.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier1/VERTICAL_THROW_APEX.scene` | refused: the term uniform field beside charges | | | | |
| `tests/language/corpus/tier1/WHEEL_SPUN_UP.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier1/YBC_7289_DIAGONAL.scene` | refused: the term uniform field beside charges | | | | |
| `tests/language/corpus/tier10/BEAD_ON_A_SPINNING_HOOP.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier10/BRACHISTOCHRONE_RACE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier10/DOUBLE_PENDULUM_SECTIONS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier10/DOUBLE_PENDULUM_TWINS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier10/FOUCAULT_PANTHEON.scene` | refused: the term turning frame | | | | |
| `tests/language/corpus/tier10/HAMILTONIAN_KEPT.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier10/INVERSE_CUBE_UNIVERSE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier10/KEPLER_IN_HAMILTONS_FORM.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier10/LAGRANGE_POINTS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier10/LIOUVILLE_BLOB.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier10/NOETHER_WITH_A_BENT_LAW.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier11a/AURORA.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier11a/CAVENDISHS_SHELL.scene` | refused: the term shell beside charges | | | | |
| `tests/language/corpus/tier11a/COULOMBS_BALANCE.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier11a/COULOMB_EXPONENT_BENT.scene` | refused: the term shell beside charges | | | | |
| `tests/language/corpus/tier11a/CYCLOTRON_ORBIT.scene` | emitted | 629 | yes, yes | 381.8 | 556 |
| `tests/language/corpus/tier11a/DIPOLE_FIELD_LINES.scene` | emitted | 100 | yes, yes | 118.5 | 465 |
| `tests/language/corpus/tier11a/DRIFT_IN_CROSSED_FIELDS.scene` | emitted | 377 | yes, yes | 83.2 | 293 |
| `tests/language/corpus/tier11a/EARNSHAWS_SADDLE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier11a/ELECTROSTATICS_OFF.scene` | emitted | 100 | yes, yes | 195.9 | 410 |
| `tests/language/corpus/tier11a/LIKE_AND_UNLIKE.scene` | emitted | 1000 | yes, yes | 353.0 | 846 |
| `tests/language/corpus/tier11a/LIKE_CHARGES_ATTRACT.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier11a/MAGNETIC_BOTTLE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier11a/MAGNETIC_FORCE_DOES_NO_WORK.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier11a/MAGNETIC_FORCE_DOES_WORK.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier11a/MASS_SPECTROMETER.scene` | emitted | 346 | yes, yes | 261.4 | 442 |
| `tests/language/corpus/tier11a/MILLIKANS_DROP.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier11a/MILLIKANS_DROP_FALLING_AND_RISING.scene` | refused: the call watch_arrival | | | | |
| `tests/language/corpus/tier11a/MONOPOLE_CONE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier11a/OERSTEDS_NEEDLE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier11a/OPPOSITE_CURVES.scene` | emitted | 314 | yes, yes | 286.5 | 290 |
| `tests/language/corpus/tier11a/PARALLEL_CURRENTS_ATTRACT.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier11a/THIRD_LAW_FAILS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier11a/THOMSONS_TUBE.scene` | emitted | 100 | yes, yes | 100.3 | 165 |
| `tests/language/corpus/tier11a/WIRE_FIELD_FALLS_AS_ONE_OVER_R.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier11b/BAR_ON_RAILS.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier11b/COPPER_PIPE_BRAKE.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier11b/COPPER_PIPE_STACKS.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier11b/FARADAYS_RING_1831.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier11b/LENZ_REVERSED.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier11b/MAGNET_THROUGH_A_RING.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier11c/CAVITY_STANDING_WAVE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier11c/DIPOLE_RADIATES.scene` | refused: the term current beside charges | | | | |
| `tests/language/corpus/tier11c/FLASH_IN_FLATLAND.scene` | refused: the term field beside charges | | | | |
| `tests/language/corpus/tier11c/GRAVITY_AT_LIGHT_SPEED.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier11c/PAINT_B_WATCH_E.scene` | refused: the term field beside charges | | | | |
| `tests/language/corpus/tier11c/PULSE_CROSSES_THE_GRID.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier11c/PUSH_A_LONG_ROD.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier11c/RADIO_ANTENNA_RADIATES.scene` | refused: the term field beside charges | | | | |
| `tests/language/corpus/tier11c/RETARDED_NEWS.scene` | refused: the term current beside charges | | | | |
| `tests/language/corpus/tier11c/SHEETS_IN_ONE_DIMENSION.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier11c/SLOW_LIGHT_UNIVERSE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier11c/THIRD_LAW_FAILS_AND_THE_FIELD_PAYS.scene` | refused: the term current beside charges | | | | |
| `tests/language/corpus/tier11c/WITHOUT_DISPLACEMENT_CURRENT.scene` | refused: the term current beside charges | | | | |
| `tests/language/corpus/tier11d/ANTI_REFLECTION_COATING.scene` | refused: the term waves beside charges | | | | |
| `tests/language/corpus/tier11d/BREWSTERS_ANGLE.scene` | refused: the term optical medium beside charges | | | | |
| `tests/language/corpus/tier11d/CHERENKOV_CONE.scene` | refused: the term waves beside charges | | | | |
| `tests/language/corpus/tier11d/COLOURLESS_RAINBOW.scene` | refused: the term optical medium beside charges | | | | |
| `tests/language/corpus/tier11d/COMPOUND_MICROSCOPE.scene` | refused: the term optical medium beside charges | | | | |
| `tests/language/corpus/tier11d/FOUCAULT_SPEED_OF_LIGHT_1862.scene` | refused: the term optical medium beside charges | | | | |
| `tests/language/corpus/tier11d/KEPLERS_TELESCOPE.scene` | refused: the term optical medium beside charges | | | | |
| `tests/language/corpus/tier11d/LIFEGUARD_FERMAT.scene` | refused: the term optical medium beside charges | | | | |
| `tests/language/corpus/tier11d/LIGHT_SLOWER_IN_WATER.scene` | refused: the term optical medium beside charges | | | | |
| `tests/language/corpus/tier11d/LIGHT_TUNNELS.scene` | refused: the term waves beside charges | | | | |
| `tests/language/corpus/tier11d/MICHELSON_ON_A_MOVING_EARTH.scene` | refused: the term optical medium beside charges | | | | |
| `tests/language/corpus/tier11d/MIRAGE_ON_A_HOT_ROAD.scene` | refused: the term optical medium beside charges | | | | |
| `tests/language/corpus/tier11d/NEGATIVE_INDEX_UNIVERSE.scene` | refused: the term optical medium beside charges | | | | |
| `tests/language/corpus/tier11d/NEWTONS_PRISM.scene` | refused: the term optical medium beside charges | | | | |
| `tests/language/corpus/tier11d/NEWTONS_RINGS.scene` | refused: the term waves beside charges | | | | |
| `tests/language/corpus/tier11d/OPTICAL_FIBRE.scene` | refused: the term optical medium beside charges | | | | |
| `tests/language/corpus/tier11d/POISSONS_SPOT.scene` | refused: the term waves beside charges | | | | |
| `tests/language/corpus/tier11d/PTOLEMY_AGAINST_SNELL.scene` | refused: the term optical medium beside charges | | | | |
| `tests/language/corpus/tier11d/RAINBOW_FROM_A_DROP.scene` | refused: the term optical medium beside charges | | | | |
| `tests/language/corpus/tier11d/SLIT_NARROWED.scene` | refused: the term waves beside charges | | | | |
| `tests/language/corpus/tier11d/SOAP_FILM_COLOURS.scene` | refused: the term waves beside charges | | | | |
| `tests/language/corpus/tier11d/WAVEGUIDE_CUTOFF.scene` | refused: the term waves beside charges | | | | |
| `tests/language/corpus/tier11d/YOUNGS_DOUBLE_SLIT.scene` | refused: the term waves beside charges | | | | |
| `tests/language/corpus/tier12/ANDREWS_CARBON_DIOXIDE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/BOYLES_J_TUBE.scene` | refused: the term gas beside charges | | | | |
| `tests/language/corpus/tier12/BROWNIAN_GRAINS_IN_SPACE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/CARNOT_ENGINE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/CARNOT_SLOW_AND_FAST.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/CHAUDESAIGUES_ON_A_LINE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/CONTINUITY_OF_STATES.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/COUNTS_IN_HALF_A_BOX.scene` | refused: the term gas beside charges | | | | |
| `tests/language/corpus/tier12/COUNTS_IN_SPACE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/CRITICAL_ISOTHERM.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/CROWDED_WALLS.scene` | refused: the term gas beside charges | | | | |
| `tests/language/corpus/tier12/DEMON_PAID_NOTHING.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/DEMON_WHO_NEVER_FORGETS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/EHRENFEST_RECURRENCE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/EHRENFEST_URNS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/EINSTEINS_RELATION.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier12/ENGINE_WITHOUT_COLLISIONS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/FLUCTUATIONS_SHRINK.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/FOURIERS_LAW.scene` | refused: the term gas beside charges | | | | |
| `tests/language/corpus/tier12/GRAINS_NO_MOLECULE_KICKS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/HOT_ELECTRON_GAS.scene` | refused: the term gas beside charges | | | | |
| `tests/language/corpus/tier12/IDEAL_GAS_LAW.scene` | refused: the term gas beside charges | | | | |
| `tests/language/corpus/tier12/ISING_CHAIN_NEVER_ORDERS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/ISING_CRITICAL_SLOWING_DOWN.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/ISING_EVERY_STATE_COUNTED.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/ISING_FOUR_AXES.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/ISING_HYSTERESIS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/ISING_IN_SPACE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/ISING_ONSAGERS_TEMPERATURE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/ISING_ORDER_AND_DISORDER.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/ISING_QUENCH.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/ISING_SPONTANEOUS_MAGNETIZATION.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/KAC_RING.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/KAC_RING_BACKWARDS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/MAXWELL_BOLTZMANN_FROM_ONE_SPEED.scene` | refused: the term gas beside charges | | | | |
| `tests/language/corpus/tier12/MILLER_KUSCH_1955.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/MILLER_KUSCH_BEAM.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/MOLECULES_NEVER_MEET.scene` | refused: the term gas beside charges | | | | |
| `tests/language/corpus/tier12/NEWTON_AGAINST_LAPLACE.scene` | refused: the term gas beside charges | | | | |
| `tests/language/corpus/tier12/OTTO_ENGINE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/PERRINS_RINGS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/PISTON_SLOW_AND_SLAMMED.scene` | refused: the term gas beside charges | | | | |
| `tests/language/corpus/tier12/POWER_STATIONS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/REVERSED_GAS.scene` | refused: the term gas beside charges | | | | |
| `tests/language/corpus/tier12/SMALL_SOLIDS_COUNTED.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/SOUND_IN_A_NARROW_TUBE.scene` | refused: the term gas beside charges | | | | |
| `tests/language/corpus/tier12/SOUND_WITHOUT_MEETINGS.scene` | refused: the term gas beside charges | | | | |
| `tests/language/corpus/tier12/STIRLING_ENGINE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/SZILARD_ENGINE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/SZILARD_IN_A_HURRY.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/TWO_EINSTEIN_SOLIDS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier12/VAN_DER_WAALS_ISOTHERM.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier13a/CAVITY_OF_NEGATIVE_VISCOSITY.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier13a/CHANNEL_POISEUILLE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier13a/CHANNEL_POISEUILLE_COARSE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier13a/CHANNEL_POISEUILLE_FINE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier13a/CYLINDER_BLOCKAGE_EIGHTH.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier13a/CYLINDER_DRAG.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier13a/CYLINDER_DRAG_RE_FIVE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier13a/CYLINDER_DRAG_RE_FORTY_SEVEN.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier13a/CYLINDER_DRAG_RE_HALF.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier13a/CYLINDER_DRAG_RE_TWO.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier13a/DIFFUSION_RUN_BACKWARDS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier13a/DYE_IN_A_STREAM.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier13a/DYE_IN_A_STREAM_HALF_COURANT.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier13a/DYE_SPREADS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier13a/DYE_SPREADS_COARSE_GRID.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier13a/DYE_SPREADS_TEN_TIMES_D.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier13a/LID_DRIVEN_CAVITY.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier13a/LID_DRIVEN_CAVITY_RE_1000.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier13a/LID_DRIVEN_CAVITY_RE_400.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier13a/TAYLOR_GREEN_LOOSE_PROJECTION.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier13a/TAYLOR_GREEN_PROJECTED.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier13a/VORTEX_WITHOUT_THE_PROJECTION.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier13b/BARN_AND_POLE.scene` | refused: the term relativity beside charges | | | | |
| `tests/language/corpus/tier13b/ELECTRONS_AT_THE_ULTIMATE_SPEED.scene` | refused: the term relativity beside charges | | | | |
| `tests/language/corpus/tier13b/ELECTRON_THROUGH_A_MEGAVOLT.scene` | refused: the term relativity beside charges | | | | |
| `tests/language/corpus/tier13b/FAST_BALL_STICKS_TO_ONE_AT_REST.scene` | refused: the term relativity beside charges | | | | |
| `tests/language/corpus/tier13b/GALILEOS_UNIVERSE.scene` | refused: the term given force beside charges | | | | |
| `tests/language/corpus/tier13b/GPS_CLOCK.scene` | refused: the term relativity beside charges | | | | |
| `tests/language/corpus/tier13b/HEAVIER_WHEN_STUCK.scene` | refused: the term relativity beside charges | | | | |
| `tests/language/corpus/tier13b/LIGHT_CLOCK.scene` | refused: the call watch_proper_time | | | | |
| `tests/language/corpus/tier13b/MICHELSON_AND_MORLEY.scene` | refused: the term relativity beside charges | | | | |
| `tests/language/corpus/tier13b/MOUNT_WASHINGTON_MUONS.scene` | refused: the term relativity beside charges | | | | |
| `tests/language/corpus/tier13b/MR_TOMPKINS_TOWN.scene` | refused: the term relativity beside charges | | | | |
| `tests/language/corpus/tier13b/MUONS_AT_GAMMA_29.scene` | refused: the call watch_proper_time | | | | |
| `tests/language/corpus/tier13b/ONE_G_FOR_A_YEAR.scene` | refused: the call watch_proper_time | | | | |
| `tests/language/corpus/tier13b/PUSHED_STEEL_ROD.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier13b/SUNS_MOVE_FELT_AT_ONCE.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier13b/SUNS_MOVE_REACHES_THE_EARTH.scene` | refused: the call set_gravity_at_light_speed (from `gravity_at_light_speed`) has no place in the action yet | | | | |
| `tests/language/corpus/tier13b/TWIN_PARADOX.scene` | refused: the call watch_proper_time | | | | |
| `tests/language/corpus/tier14a/BASEBALL_WAVELENGTH.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier14a/DAVISSON_GERMER_1927.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier14a/ELECTRON_IN_A_BOX.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier14a/FREE_PACKET_SPREADS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier14a/PROTON_MASS_ELECTRON.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier14a/TUNNELLING_THROUGH_A_BARRIER.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier14a/WAVE_PACKET_SPREADS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier14b/BALMER_1885.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier14b/BALMER_LINES.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier14b/H2PLUS_LCAO.scene` | refused: the term uniform field beside charges | | | | |
| `tests/language/corpus/tier14b/HALPHA_ALLOWED_COMPONENTS.scene` | refused: a body without a charge, or held, beside charges | | | | |
| `tests/language/corpus/tier14b/HYDROGEN_LEVELS_BY_L.scene` | refused: a body without a charge, or held, beside charges | | | | |
| `tests/language/corpus/tier14b/HYDROGEN_LEVELS_IN_N.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier14b/LYMAN_ALPHA_SCHRODINGER.scene` | refused: a body without a charge, or held, beside charges | | | | |
| `tests/language/corpus/tier14b/MERCURY_1S.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier14b/MUONIC_HYDROGEN.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier14b/ORBITAL_1S.scene` | refused: the term uniform field beside charges | | | | |
| `tests/language/corpus/tier14b/ORBITAL_2PX.scene` | refused: the term uniform field beside charges | | | | |
| `tests/language/corpus/tier14b/ORBITAL_2PY.scene` | refused: the term uniform field beside charges | | | | |
| `tests/language/corpus/tier14b/ORBITAL_2PZ.scene` | refused: the term uniform field beside charges | | | | |
| `tests/language/corpus/tier14b/ORBITAL_3DZ2.scene` | refused: the term uniform field beside charges | | | | |
| `tests/language/corpus/tier14b/ZEEMAN_BASE_CASE.scene` | refused: a body without a charge, or held, beside charges | | | | |
| `tests/language/corpus/tier14b/ZEEMAN_FIELD_SWEEP.scene` | refused: a body without a charge, or held, beside charges | | | | |
| `tests/language/corpus/tier14b/ZEEMAN_HALPHA_TRIPLET.scene` | refused: a body without a charge, or held, beside charges | | | | |
| `tests/language/corpus/tier14c/BELL_CHSH.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier14c/GHZ_FOUR_SETTINGS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier14c/GHZ_LOCAL_BREAKDOWN.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier14c/STERN_GERLACH_SILVER.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier14d/BLACK_BODY_FIRAS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier14d/BOSE_CONDENSATE_RB87_BOX.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier14d/BOSE_TRAP_FINITE_SIZE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier14d/SIRIUS_B_DEGENERATE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier14e/ALPHA_DECAY_GAMOW.scene` | refused: a body without a charge, or held, beside charges | | | | |
| `tests/language/corpus/tier14e/BARIUM_LANTHANUM_TRANSIENT.scene` | refused: a body without a charge, or held, beside charges | | | | |
| `tests/language/corpus/tier14e/BINDING_ENERGY_CURVE.scene` | refused: a body without a charge, or held, beside charges | | | | |
| `tests/language/corpus/tier14e/PP_CHAIN_GAMOW_PEAK.scene` | refused: a body without a charge, or held, beside charges | | | | |
| `tests/language/corpus/tier14e/PP_NEUTRINO_FLUX.scene` | refused: a body without a charge, or held, beside charges | | | | |
| `tests/language/corpus/tier14e/RADON_INGROWTH.scene` | refused: a body without a charge, or held, beside charges | | | | |
| `tests/language/corpus/tier14e/SOLAR_CORE_LUMINOSITY.scene` | refused: a body without a charge, or held, beside charges | | | | |
| `tests/language/corpus/tier14e/THORIUM_X_RECOVERY.scene` | refused: a body without a charge, or held, beside charges | | | | |
| `tests/language/corpus/tier14e/URANIUM_238_EARLY_CHAIN.scene` | refused: a body without a charge, or held, beside charges | | | | |
| `tests/language/corpus/tier15a/GPS_CLOCKS.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier15a/POUND_REBKA_1960.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier15b/BLACK_HOLE_ORBITS.scene` | error: the program has an error (check stage) | | | | |
| `tests/language/corpus/tier15b/MERCURY_PERIHELION.scene` | error: the program has an error (check stage) | | | | |
| `tests/language/corpus/tier15c/SHAPIRO_DELAY_CASSINI.scene` | error: the program has an error (check stage) | | | | |
| `tests/language/corpus/tier15c/SUN_BENDS_LIGHT.scene` | error: the program has an error (check stage) | | | | |
| `tests/language/corpus/tier15d/GW150914_CHIRP.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier15d/GW150914_TRACK.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier15d/HULSE_TAYLOR_DECAY.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier16a/KLEIN_GORDON_LATTICE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier16a/KLEIN_STEP_1929.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier16a/KLEIN_STEP_SWEEP.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier16a/MUON_ZITTERBEWEGUNG.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier16a/ZITTERBEWEGUNG.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier16b/HYDROGEN_FINE_STRUCTURE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier16b/HYDROGEN_RESIDUAL_BUDGET.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier16b/LAMB_SHIFT_RESIDUAL.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier16c/THOMAS_DOUBLET.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier16c/WIGNER_SWEEP.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier17a/CASIMIR_LATTICE.scene` | failed: TypeError: cannot unpack non-iterable NoneType object | | | | |
| `tests/language/corpus/tier17b/ALPHA_TEN_TIMES.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier17b/ELECTRON_ANOMALY.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier17b/KLEIN_NISHINA_SWEEP.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier17b/KUSCH_FOLEY_1948.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier17b/THOMSON_BREAKDOWN.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier17c/HIGGS_ELITZUR_ZERO.scene` | refused: no step size | | | | |
| `tests/language/corpus/tier17c/HIGGS_KAPPA_SWEEP.scene` | refused: no step size | | | | |
| `tests/language/corpus/tier17c/HIGGS_LINE_AT_BETA_ZERO.scene` | refused: no step size | | | | |
| `tests/language/corpus/tier17c/ISING_CRITICAL_COUPLING_BY_MONTE_CARLO.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier17c/ISING_FINITE_SIZE_DRIFT.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier17c/PHI4_CORRELATION_LENGTH.scene` | refused: no step size | | | | |
| `tests/language/corpus/tier17c/PHI4_CRITICAL_COUPLING.scene` | refused: no step size | | | | |
| `tests/language/corpus/tier17d/ALPHA_S_RUNNING.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier17d/COUNTING_NEUTRINOS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier17d/FIRST_ROW_UNITARITY.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier17d/OCTET_GMO_RESIDUAL.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier17d/W_MASS_AT_TREE_LEVEL.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier17d/Z_WIDTH_BUDGET.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier18a/AGE_OF_THE_UNIVERSE.scene` | refused: a body without a charge, or held, beside charges | | | | |
| `tests/language/corpus/tier18a/EXPANDING_EINSTEIN_DE_SITTER.scene` | failed: TypeError: cannot unpack non-iterable NoneType object | | | | |
| `tests/language/corpus/tier18a/EXPANDING_LAMBDA_HALF.scene` | failed: TypeError: cannot unpack non-iterable NoneType object | | | | |
| `tests/language/corpus/tier18a/EXPANDING_LAMBDA_NINETY.scene` | failed: TypeError: cannot unpack non-iterable NoneType object | | | | |
| `tests/language/corpus/tier18a/EXPANDING_UNIVERSE.scene` | failed: TypeError: cannot unpack non-iterable NoneType object | | | | |
| `tests/language/corpus/tier18a/HUBBLE_TENSION.scene` | refused: a body without a charge, or held, beside charges | | | | |
| `tests/language/corpus/tier18a/SUPERNOVAE_ACCELERATE.scene` | refused: a body without a charge, or held, beside charges | | | | |
| `tests/language/corpus/tier18c/RECOMBINATION_BREAKDOWN.scene` | refused: a body without a charge, or held, beside charges | | | | |
| `tests/language/corpus/tier18c/RECOMBINATION_SAHA.scene` | refused: a body without a charge, or held, beside charges | | | | |
| `tests/language/corpus/tier18d/GROWTH_BASE.scene` | refused: a body without a charge, or held, beside charges | | | | |
| `tests/language/corpus/tier18d/JEANS_DECOUPLING.scene` | refused: a body without a charge, or held, beside charges | | | | |
| `tests/language/corpus/tier19/BALMER_PEAK.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier19/EDDINGTON_LIMIT.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier19/SUN_AS_A_POLYTROPE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier2/APPLE_IN_A_FALLING_ELEVATOR.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier2/ARISTOTLES_WORLD.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier2/BLOCK_PUSHED.scene` | refused: the term given force beside charges | | | | |
| `tests/language/corpus/tier2/CANNON_PUSH.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier2/CART_AND_CAR.scene` | refused: the term given force beside charges | | | | |
| `tests/language/corpus/tier2/CRATE_ON_THE_MOON.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier2/CROSSWIND_KICK.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier2/DIRECTIONAL_INERTIA.scene` | refused: the term given force beside charges | | | | |
| `tests/language/corpus/tier2/DOCKING.scene` | refused: the term given force beside charges | | | | |
| `tests/language/corpus/tier2/FALLING_ELEVATOR.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier2/FIRST_LAW.scene` | refused: the term given force beside charges | | | | |
| `tests/language/corpus/tier2/FORCES_ADD.scene` | refused: the term given force beside charges | | | | |
| `tests/language/corpus/tier2/HAMMER_AND_FEATHER.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier2/HOVER.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier2/MARS_CLIMATE_ORBITER.scene` | refused: the term given force beside charges | | | | |
| `tests/language/corpus/tier2/MASSES_FALL_TOGETHER.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier2/MASSES_ON_ONE_PATH.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier2/MODEL_ROCKET.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier2/PAIR_PUSHES_ITSELF.scene` | refused: the term one-sided pair force beside charges | | | | |
| `tests/language/corpus/tier2/PULLED_TOGETHER.scene` | refused: the call watch_meeting | | | | |
| `tests/language/corpus/tier2/SKATERS_PUSH_APART.scene` | refused: the term pair force beside charges | | | | |
| `tests/language/corpus/tier2/SKATERS_WITHOUT_THE_THIRD_LAW.scene` | refused: the term one-sided pair force beside charges | | | | |
| `tests/language/corpus/tier2/THIRD_LAW_SWITCHED_OFF.scene` | refused: the term pair force beside charges | | | | |
| `tests/language/corpus/tier2/TUG_OF_WAR.scene` | refused: the term given force beside charges | | | | |
| `tests/language/corpus/tier2/WEIGHED_WITHOUT_WEIGHT.scene` | refused: the term pair force beside charges | | | | |
| `tests/language/corpus/tier2/WIND_ON_LIGHT_AND_HEAVY.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier3/BLOCK_WORK.scene` | refused: the term given force beside charges | | | | |
| `tests/language/corpus/tier3/BRAKING_WORK.scene` | refused: the term given force beside charges | | | | |
| `tests/language/corpus/tier3/CAR_POWER.scene` | refused: the term given force beside charges | | | | |
| `tests/language/corpus/tier3/CRASH_AS_A_FALL.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier3/DRONE_CLIMB.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier3/DROP_ENERGY.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier3/EULER_ENERGY_DRIFT.scene` | refused: the term gravity field beside charges | | | | |
| `tests/language/corpus/tier3/HEAVY_AND_LIGHT_ENERGY.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier3/JOULES_PADDLE.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier3/KICKS_IN_SPACE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier3/LAUNCH_ENERGY.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier3/LEIBNIZ_LIVING_FORCE.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier3/PULL_SWITCHED_ON_MID_FLIGHT.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier3/PUSH_APART.scene` | refused: the term pair force beside charges | | | | |
| `tests/language/corpus/tier3/ROCKET_WORK.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier3/SAME_SPEED_ANY_DIRECTION.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier3/SAME_WORK_TWO_RATES.scene` | refused: the term given force beside charges | | | | |
| `tests/language/corpus/tier3/SIDEWAYS_WORK.scene` | refused: the term given force beside charges | | | | |
| `tests/language/corpus/tier3/THROWN_UP_ENERGY.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier3/WORK_BY_WEIGHT.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier3/WORK_SEEN_FROM_A_TRAIN.scene` | refused: the term given force beside charges | | | | |
| `tests/language/corpus/tier3/ZERO_OF_POTENTIAL.scene` | refused: the term gravity field beside charges | | | | |
| `tests/language/corpus/tier4/AIR_TABLE.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier4/ASTRONAUT_THROWS_A_WRENCH.scene` | refused: the call watch_meeting | | | | |
| `tests/language/corpus/tier4/BOWLING.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier4/COLLISION_IN_SPACE.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier4/CRADLE_TWO_IN_TWO_OUT.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier4/CROSSROADS.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier4/CUT_SHOT.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier4/DESCARTES_RULES_OF_IMPACT.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier4/GLANCING_PUCKS.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier4/GLIDERS_EXCHANGE.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier4/GLIDERS_PUSHED_APART.scene` | refused: the term pair force beside charges | | | | |
| `tests/language/corpus/tier4/GLIDERS_STICK.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier4/GODDARD_1926.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier4/GRAVITY_LOSS.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier4/HUYGENS_AND_WREN.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier4/MOMENTUM_FROM_NOWHERE.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier4/MUNCHHAUSEN.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier4/NEGATIVE_MASS_COLLISION.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier4/NEWTONS_PENDULUM_COLLISIONS.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier4/PASSING_THROUGH.scene` | refused: the call watch_meeting | | | | |
| `tests/language/corpus/tier4/PUCK_STRUCK_SIDEWAYS.scene` | refused: the term given force beside charges | | | | |
| `tests/language/corpus/tier4/REAR_END.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier4/ROBINS_PENDULUM.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier4/ROW_OF_BALLS.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier4/SLED_PUSH.scene` | refused: the term given force beside charges | | | | |
| `tests/language/corpus/tier4/STACKED_BALL_DROP.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier4/STOP_SHOT.scene` | refused: the call watch_meeting | | | | |
| `tests/language/corpus/tier4/TACKLE.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier4/TENNIS_AND_BASKETBALL.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier4/THE_EARTH_RECOILS.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier4/THROWN_AT_EACH_OTHER.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier4/TSIOLKOVSKY_1903.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier4/TWO_STAGES.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier5/ADAMS_PLANET.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier5/BALLS_PULL_AS_THEY_FALL.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier5/BINARY_STARS.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/CAPTURE_BY_DRAG.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier5/CAVENDISH_WEIGHS_THE_EARTH.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/EAGLES_DESCENT_ORBIT.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier5/EARTH_AND_MOON.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/EARTH_FLATTENED.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/ESCAPE_SPEED.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/EUCLIDEAN_ORBIT.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/FALL_FROM_THE_MOONS_DISTANCE.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/FIELD_TURNED_OFF.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier5/FIELD_WITH_MEMBERS.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier5/FIGURE_EIGHT.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/FLYBY_CANNOT_CAPTURE.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/FORWARD_DRIVE.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/FOUR_AXES_ORBITS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier5/GALILEAN_MOONS.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/GALILEOS_MOONS_1610.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/GRAVITATIONAL_SLINGSHOT.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/GROWING_G.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/HALLEYS_COMET_RETURNS.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier5/INVERSE_CUBE_SPIRAL.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/KEPLER_THIRD_LAW.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/LAUNCH_SITE_SPEED.scene` | refused: a turning planet: the scene's frame turns with it, a term the IR does not hold yet | | | | |
| `tests/language/corpus/tier5/LE_VERRIERS_PLANET.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier5/MANHATTAN_SPEEDS.scene` | refused: A1.26 bent: a speed measured by a norm other than Euclid's: T is not 1/2 m /v/^2, a quadratic form | | | | |
| `tests/language/corpus/tier5/MARS_ELLIPSE_AND_EQUANT.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/MERCURYS_PERIHELION.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier5/MERCURY_ELLIPSE.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/MOON_AROUND_THE_SUN.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/NEGATIVE_MASS_RUNAWAY.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/NEPTUNE_INVERSE_PROBLEM.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier5/NEWTONS_CANNON.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/NEWTONS_MOON_TEST.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/NEWTONS_MOUNTAIN.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier5/NEWTONS_SUN_TO_MOON.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/ORBIT_IN_COMPONENTS.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/ORBIT_RAISING_BURN.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/PARKING_ORBIT_NODE_DRIFT.scene` | refused: an oblate planet: its J2 term (A5.46) is not in the IR yet | | | | |
| `tests/language/corpus/tier5/PHASE_PATCH_EULER.scene` | refused: the term spring beside charges | | | | |
| `tests/language/corpus/tier5/PHASE_PATCH_LEAPFROG.scene` | refused: the term spring beside charges | | | | |
| `tests/language/corpus/tier5/PHASE_PATCH_RK4.scene` | refused: the term spring beside charges | | | | |
| `tests/language/corpus/tier5/PHASE_PATCH_STIFFENING_SPRING.scene` | refused: the term spring beside charges | | | | |
| `tests/language/corpus/tier5/PHASE_PATCH_SYMPLECTIC_EULER.scene` | refused: the term spring beside charges | | | | |
| `tests/language/corpus/tier5/ROEMER_LIGHT_TIME.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/SATELLITE_EULER.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/SATELLITE_SYMPLECTIC.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/SATELLITE_VERLET.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/SCHIEHALLION.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier5/SPRING_AND_NEAP_TIDES.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/SUN_SYNCHRONOUS_ORBIT.scene` | refused: an oblate planet: its J2 term (A5.46) is not in the IR yet | | | | |
| `tests/language/corpus/tier5/SYMPLECTIC_FALL.scene` | refused: the term gravity field beside charges | | | | |
| `tests/language/corpus/tier5/TAXICAB_ORBIT_BY_FORCE.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/TAXICAB_ORBIT_BY_POTENTIAL.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/THIRD_LAW_INVERSE_CUBE.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/THREE_BODY_CAPTURE.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/TIDAL_FIELD_ROUND_THE_EARTH.scene` | refused: the term gravity field beside charges | | | | |
| `tests/language/corpus/tier5/TIDES_IN_AN_INVERSE_CUBE_UNIVERSE.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/TIDES_WITH_THE_MOON_AT_HALF_THE_DISTANCE.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/TROJAN_ASTEROID.scene` | refused: the term gravitation beside charges | | | | |
| `tests/language/corpus/tier5/UNIFORM_FIELD_FROM_NEWTON.scene` | refused: the term gravity field beside charges | | | | |
| `tests/language/corpus/tier5/UNSEEN_PLANET_FOUND.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier5/VERLET_ENERGY_KEPT.scene` | refused: the term gravity field beside charges | | | | |
| `tests/language/corpus/tier6/BALL_ACROSS_A_MERRY_GO_ROUND.scene` | refused: a body without a charge, or held, beside charges | | | | |
| `tests/language/corpus/tier6/BRAKED_FLYWHEEL.scene` | refused: the term given torque beside charges | | | | |
| `tests/language/corpus/tier6/COUPLE_AND_PUSH.scene` | refused: the term given torque beside charges | | | | |
| `tests/language/corpus/tier6/FOUCAULT_PENDULUM_AT_BLUMENAU.scene` | refused: the term spring beside charges | | | | |
| `tests/language/corpus/tier6/FOUCAULT_PENDULUM_AT_THE_OBSERVATOIRE.scene` | refused: the term spring beside charges | | | | |
| `tests/language/corpus/tier6/FOUCAULT_PENDULUM_ON_A_TURNTABLE.scene` | refused: the term spring beside charges | | | | |
| `tests/language/corpus/tier6/MOON_LIBRATION.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier6/MOTOR_SPINS_A_WHEEL.scene` | refused: the term given torque beside charges | | | | |
| `tests/language/corpus/tier6/ONE_TORQUE_THREE_SHAPES.scene` | refused: the term given torque beside charges | | | | |
| `tests/language/corpus/tier6/POINSOT_CONSTRUCTION.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier6/PRECESSION_OF_THE_EQUINOXES.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier6/REACTION_WHEEL.scene` | refused: the term given torque beside charges | | | | |
| `tests/language/corpus/tier6/ROD_FROM_LUMPS.scene` | refused: the term given torque beside charges | | | | |
| `tests/language/corpus/tier6/SPINNING_BATON.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier6/SPINNING_WHEEL.scene` | refused: a body without a charge, or held, beside charges | | | | |
| `tests/language/corpus/tier6/TENNIS_RACKET_FLIP.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier6/TOUTATIS_TUMBLES.scene` | refused: Boris in three axes (the emitted step holds a plane, B across it) | | | | |
| `tests/language/corpus/tier6/WHERE_THE_MASS_IS.scene` | refused: the term given torque beside charges | | | | |
| `tests/language/corpus/tier7/BALL_BOUNCES_BACK.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier7/BALL_BOUNCES_HIGHER.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier7/BALL_BOUNCES_LOWER.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier7/BALL_BOUNCES_ON_THE_MOON.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier7/BALL_OFF_A_WALL.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier7/BLOCK_ON_A_FRICTIONLESS_SLOPE.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier7/BOX_LANDS_ON_A_CORNER.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier7/CORNER_SENDS_IT_BACK.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier7/CRADLE_THAT_GAINS.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier7/DISCS_MEET_OFF_CENTRE.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier7/DOMINOES_ON_ICE.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier7/GLANCING_HIT_WITHOUT_THE_THIRD_LAW.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier7/ICE_LAW_BESIDE_CONSTANT_E.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier7/ICE_SPHERES_AND_SATURNS_RINGS.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier7/NEWTONS_CRADLE.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier7/NEWTONS_PENDULUMS.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier7/PUSHES_ON_TWO_LINES.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier7/ROD_STRUCK_OFF_CENTRE.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier7/SUPERBALL_IN_A_BOX.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier7/THE_BREAK.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier7/THREE_BOX_STACK.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier7/THREE_RESTITUTIONS.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier8/AMONTONS_GREASED_THIRD.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier8/AMONTONS_STRING_AND_WEIGHT.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier8/ATWOODS_MACHINE.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier8/A_WORLD_THAT_GRIPS_TWICE.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier8/BLOCK_HOLDS_ON_A_SLOPE.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier8/BLOCK_SLIDES_DOWN_A_SLOPE.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier8/CHAIN_OF_JOINTS.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier8/COULOMBS_REPOSE.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier8/CUE_BALL_SLIDES_THEN_ROLLS.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier8/EULERS_SLOWLY_TILTED_PLANE.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier8/FOLLOW_STUN_DRAW.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier8/FRICTION_THAT_PUSHES.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier8/GALILEOS_FOLIO_116V.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier8/LADDER_SLIPS.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier8/LADDER_STANDS.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier8/LEONARDOS_QUARTER.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier8/PENDULUM_FROM_LEVEL.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier8/ROLLING_RACE.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier8/SKATE_ON_AN_ICY_SLOPE.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier8/STACK_OF_TEN.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier8/STACK_RESTS.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier8/STACK_WITHOUT_MEMORY.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier8/STATIC_BELOW_KINETIC.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier9/A_MILLION_BEADS.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier9/BALL_STACK.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier9/CAPTURE_BY_DRAG.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier9/CHAIN_WAVE_SPEED.scene` | refused: a constraint, a non-variational part or a bend beside charges | | | | |
| `tests/language/corpus/tier9/CRUMPLE_ZONE.scene` | refused: the term contact spring beside charges | | | | |
| `tests/language/corpus/tier9/DAMPED_THREE_WAYS.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier9/FALLING_SLINKY.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier9/FOUCAULT_PENDULUM_AT_BLUMENAU.scene` | refused: the term spring beside charges | | | | |
| `tests/language/corpus/tier9/FOUCAULT_PENDULUM_AT_THE_OBSERVATOIRE.scene` | refused: the term spring beside charges | | | | |
| `tests/language/corpus/tier9/FOUCAULT_PENDULUM_ON_A_TURNTABLE.scene` | refused: the term spring beside charges | | | | |
| `tests/language/corpus/tier9/GALILEO_AT_EIGHTY_DEGREES.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier9/HANGING_SLINKY_WITH_WEIGHT.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier9/JOULES_PADDLE.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier9/MILLENNIUM_BRIDGE_AS_MEASURED.scene` | refused: the term spring beside charges | | | | |
| `tests/language/corpus/tier9/MILLENNIUM_BRIDGE_CROWD.scene` | refused: the term spring beside charges | | | | |
| `tests/language/corpus/tier9/NEGATIVE_MASS_ON_A_SPRING.scene` | refused: the term spring beside charges | | | | |
| `tests/language/corpus/tier9/NEWTONS_BLADDERS_FROM_THE_LANTERN.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier9/NEWTONS_DROPS_FROM_ST_PAULS.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier9/PHASE_PATCH_EULER.scene` | refused: the term spring beside charges | | | | |
| `tests/language/corpus/tier9/PHASE_PATCH_LEAPFROG.scene` | refused: the term spring beside charges | | | | |
| `tests/language/corpus/tier9/PHASE_PATCH_RK4.scene` | refused: the term spring beside charges | | | | |
| `tests/language/corpus/tier9/PHASE_PATCH_STIFFENING_SPRING.scene` | refused: the term spring beside charges | | | | |
| `tests/language/corpus/tier9/PHASE_PATCH_SYMPLECTIC_EULER.scene` | refused: the term spring beside charges | | | | |
| `tests/language/corpus/tier9/PLUCKED_AT_A_FIFTH.scene` | failed: TypeError: cannot unpack non-iterable NoneType object | | | | |
| `tests/language/corpus/tier9/RESONANCE.scene` | refused: a body without a charge, or held, beside charges | | | | |
| `tests/language/corpus/tier9/RIGID_AGAINST_DEFORMABLE.scene` | refused: the term contact spring beside charges | | | | |
| `tests/language/corpus/tier9/SKYDIVER_REACHES_TERMINAL_SPEED.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier9/SLINKY_ON_THE_MOON.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier9/SOFT_FLOOR.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier9/SPRINGY_NEWTONS_CRADLE.scene` | refused: the term contact spring beside charges | | | | |
| `tests/language/corpus/tier9/SPRING_AND_MASS.scene` | refused: the term planet field beside charges | | | | |
| `tests/language/corpus/tier9/STEEL_CRADLE.scene` | refused: the term contact spring beside charges | | | | |
| `tests/language/corpus/tier9/TACOMA_TWIST.scene` | refused: the term spring beside charges | | | | |
