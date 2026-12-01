# 5. Params and sweeps

A program describes one world. A param is a number the program leaves open within a stated range, a sweep runs the
program at several values of a param, and `find` searches the range of a param for the values that give a wanted
answer. This chapter threads one program, a launch at an elevation, through all three.

## A param

`param NAME = VALUE in [LOW, HIGH]` declares a name with a value and the range it may take. The value is what the
program uses, and the range is what a sweep or a search may vary.

<!-- include: 05_param_launch.scene -->
```scene
language 1
scene "A launch whose angle is a param"

tier 1

param elevation = 45 deg in [10 deg, 80 deg]

axes 2
step 0.001 s

body Ball
  x (0.0, 0.0) m
  v polar(20 m/s, elevation)
  a (0.0 m/s^2, -surface_pull(earth))

watch landing: Ball.y reaches 0.0 m

stop when landing

ask range = Ball.x at landing
```

The param `elevation` stands in the `polar` call where a number of degrees stood. Its value is 45 degrees, and a
sandbox shows it as a control over 10 to 80 degrees.

<!-- run: run 05_param_launch.scene -->
```console
$ python tools/world_next.py run tests/language/tutorial/05_param_launch.scene
05_param_launch.scene: run to stop when landing.
  landing fires at 2.8815 s (2.8799999999999991 to 2.8830000000000008), proven.
  range = 40.72935059634505 m (40.68692418946818 to 40.77177700322192), proven.
```

The run is the one of chapter 3 at 45 degrees. By hand, v² sin 2θ / g = 400 m²/s² / 9.82022 m/s² = 40.73 m, inside the
range.

A value outside its range is refused at the value.

<!-- include: 05_error_outside_range.scene -->
```scene
language 1
scene "A param outside its range"

tier 1

param elevation = 85 deg in [10 deg, 80 deg]

axes 2
step 0.001 s

body Ball
  x (0.0, 0.0) m
  v polar(20 m/s, elevation)

stop at 1 s
```

<!-- run: check 05_error_outside_range.scene -->
```console
$ python tools/world_next.py check tests/language/tutorial/05_error_outside_range.scene
tests/language/tutorial/05_error_outside_range.scene:6:19-24: error E731: elevation's value, 85 deg, lies outside its range, 10 deg to 80 deg.
  help: give a value within the range, or widen the range.
tests/language/tutorial/05_error_outside_range.scene: 1 errors.
```

## A sweep

`sweep NAME over MEMBERS` names a param and gives the values to run: a list, or `LOW to HIGH by STEP`. The program
stands for a family of worlds, one a member, and the answer is one run each.

<!-- include: 05_sweep_launch.scene -->
```scene
language 1
scene "The range at three angles"

tier 1

param elevation = 45 deg in [10 deg, 80 deg]
sweep elevation over 30 deg, 45 deg, 60 deg

axes 2
step 0.001 s

body Ball
  x (0.0, 0.0) m
  v polar(20 m/s, elevation)
  a (0.0 m/s^2, -surface_pull(earth))

watch landing: Ball.y reaches 0.0 m

stop when landing

ask range = Ball.x at landing
```

`tools/world_next.py` reads one world at a time. The tutorial's tool, `tools/language_tutorial.py`, runs each member of
a program with sweeps and prints the members one after another, each under its key.

<!-- run: sweep 05_sweep_launch.scene -->
```console
$ python tools/language_tutorial.py sweep tests/language/tutorial/05_sweep_launch.scene
05_sweep_launch.scene: 3 members.
05_sweep_launch[elevation=30 deg]: run to stop when landing.
  landing fires at 2.0375 s (2.036 to 2.0390000000000005), proven.
  range = 35.26455444210176 m (35.21259291787056 to 35.31651596633296), proven.
05_sweep_launch[elevation=45 deg]: run to stop when landing.
  landing fires at 2.8815 s (2.8799999999999991 to 2.8830000000000008), proven.
  range = 40.72935059634505 m (40.68692418946818 to 40.77177700322192), proven.
05_sweep_launch[elevation=60 deg]: run to stop when landing.
  landing fires at 3.5285 s (3.5269999999999993 to 3.530000000000001), proven.
  range = 35.270000000001545 m (35.239999999997302 to 35.300000000005788), proven.
```

The members at 30 and 60 degrees land at the same distance, 35.26 m and 35.27 m, since sin 60° = sin 120°. Launch
angles that add to 90 degrees give one range, and the sweep shows it. The ranges at the two ends of the list do not
overlap with the one at 45 degrees, so the program proves that 45 degrees throws farther than either.

A step that does not divide the span is refused, with the member it fails on.

<!-- include: 05_error_sweep_step.scene -->
```scene
language 1
scene "A sweep step that does not divide"

tier 1

param elevation = 45 deg in [10 deg, 80 deg]
sweep elevation over 10 deg to 80 deg by 15 deg

axes 2
step 0.001 s

body Ball
  x (0.0, 0.0) m
  v polar(20 m/s, elevation)

stop at 1 s
```

<!-- run: check 05_error_sweep_step.scene -->
```console
$ python tools/world_next.py check tests/language/tutorial/05_error_sweep_step.scene
tests/language/tutorial/05_error_sweep_step.scene:7:22-47: error E734: 10 deg to 80 deg by 15 deg does not end on 80 deg: (80 - 10) / 15 is 4.666...
  help: choose a step that divides the span, such as 10 deg or 14 deg, or write the members as a list.
tests/language/tutorial/05_error_sweep_step.scene: 1 errors.
```

The sweeps of a program give a family of at most 1000 members, and a param is swept once.

## The whole family from the command line

`world_next.py run` on a program with a sweep runs every member and prints each member's answers as a table, one row
a member. The same program is checked by `check`, which lists the members it lowers to.

<!-- run: run 05_sweep_launch.scene -->
```console
$ python tools/world_next.py run tests/language/tutorial/05_sweep_launch.scene
member                             range
05_sweep_launch[elevation=30 deg]  35.26455444210176 m (35.21259291787056 to 35.31651596633296), proven
05_sweep_launch[elevation=45 deg]  40.72935059634505 m (40.68692418946818 to 40.77177700322192), proven
05_sweep_launch[elevation=60 deg]  35.270000000001545 m (35.239999999997302 to 35.300000000005788), proven
```

## The inverse question: find

A sweep answers "what range does this angle give?". `find` runs the question the other way round: for what angle
is the range 35 m?

`find NAME where ASKED = TARGET within TOLERANCE` names a param, an ask of the program, the target and the
tolerance. The tolerance has the unit of the target.

<!-- include: 05_find_range.scene -->
```scene
language 1
scene "The angle for a range of 35 m"

tier 1

param elevation = 45 deg in [10 deg, 80 deg]

axes 2
step 0.001 s

body Ball
  x (0.0, 0.0) m
  v polar(20 m/s, elevation)
  a (0.0 m/s^2, -surface_pull(earth))

watch landing: Ball.y reaches 0.0 m

stop when landing

ask range = Ball.x at landing
find elevation where range = 35 m within 0.5 m
```

The search halves the param's range into cells. A cell is a program in which the param is the cell itself, a range of
angles, and its run gives the range of distances over the whole cell. A cell whose distances all miss 35 m by more than
the tolerance is excluded for good, with the proof of its range. A cell whose distances may hold 35 m is halved. A cell
whose distances all lie within the tolerance of 35 m meets the goal.

<!-- run: find 05_find_range.scene -->
```console
$ python tools/language_tutorial.py find tests/language/tutorial/05_find_range.scene
find elevation where range = 35 within 0.5: 63 programs.
  [29.4140625 deg, 29.6875 deg]: range in [34.7013, 35.2411], f in [-0.299, 0.241]: meets (proven)
  [29.6875 deg, 29.9609375 deg]: range in [34.9009, 35.4414], f in [-0.0991, 0.441]: meets (proven)
  [60.0390625 deg, 60.3125 deg]: range in [34.924, 35.3907], f in [-0.076, 0.391]: meets (proven)
  [60.3125 deg, 60.5859375 deg]: range in [34.7296, 35.1962], f in [-0.27, 0.196]: meets (proven)
cells by status: 28 excluded, 31 halved, 4 meets.
```

The search ran 63 programs and found four cells that meet the goal, in two groups: around 29.4 to 30.0 degrees and
around 60.0 to 60.6 degrees. Each line is a proof. For every angle in the second cell, from 29.6875 to 29.9609375 degrees,
the range lies between 34.9009 m and 35.4414 m, so it is within 0.5 m of 35 m. By hand, sin 2θ = 35 × 9.82022 / 400 =
0.859, so 2θ is 59.2 degrees or 120.8 degrees, and θ is 29.6 degrees or 60.4 degrees. Both lie in the cells found.

A target the throw cannot reach gives no cell that meets.

<!-- include: 05_find_out_of_reach.scene -->
```scene
language 1
scene "A range the throw cannot reach"

tier 1

param elevation = 45 deg in [10 deg, 80 deg]

axes 2
step 0.001 s

body Ball
  x (0.0, 0.0) m
  v polar(20 m/s, elevation)
  a (0.0 m/s^2, -surface_pull(earth))

watch landing: Ball.y reaches 0.0 m

stop when landing

ask range = Ball.x at landing
find elevation where range = 45 m within 0.5 m
```

<!-- run: find 05_find_out_of_reach.scene -->
```console
$ python tools/language_tutorial.py find tests/language/tutorial/05_find_out_of_reach.scene
find elevation where range = 45 within 0.5: 15 programs.
cells by status: 8 excluded, 7 halved.
```

The greatest range of this throw is 40.73 m, so every cell is excluded or halved down to the end, and no cell meets
the goal of 45 m. The result is a proof that no angle in the param's range gives 45 m within 0.5 m.

`tools/language_tutorial.py find` prints the cells that meet and a count of the others; `--record` prints every cell
of the search.

## Exercises

1. Run the 45 degree launch at speeds of 10, 20 and 30 m/s. How does the range scale with the speed?
2. Find the angle at which the 20 m/s throw has a range of 30 m, to within 1 m.

<!-- include: 05_exercise_1_answer.scene -->
```scene
language 1
scene "Exercise 1: the range at three launch speeds"

tier 1

param speed = 20 m/s in [5 m/s, 40 m/s]
sweep speed over 10 m/s, 20 m/s, 30 m/s

axes 2
step 0.001 s

body Ball
  x (0.0, 0.0) m
  v polar(speed, 45 deg)
  a (0.0 m/s^2, -surface_pull(earth))

watch landing: Ball.y reaches 0.0 m

stop when landing

ask range = Ball.x at landing
```

<!-- run: sweep 05_exercise_1_answer.scene -->
```console
$ python tools/language_tutorial.py sweep tests/language/tutorial/05_exercise_1_answer.scene
05_exercise_1_answer.scene: 3 members.
05_exercise_1_answer[speed=10 m/s]: run to stop when landing.
  landing fires at 1.4415 s (1.4399999999999996 to 1.4430000000000005), proven.
  range = 10.182337649086337 m (10.161124445650103 to 10.20355085252257), proven.
05_exercise_1_answer[speed=20 m/s]: run to stop when landing.
  landing fires at 2.8815 s (2.8799999999999991 to 2.8830000000000008), proven.
  range = 40.72935059634505 m (40.68692418946818 to 40.77177700322192), proven.
05_exercise_1_answer[speed=30 m/s]: run to stop when landing.
  landing fires at 4.3215 s (4.319999999999999 to 4.323000000000002), proven.
  range = 91.64103884176784 m (91.57739923143172 to 91.70467845210396), proven.
```

The ranges are 10.18 m, 40.73 m and 91.64 m, in the ratio 1 to 4 to 9: the range is proportional to the square of the
speed.

<!-- include: 05_exercise_2_answer.scene -->
```scene
language 1
scene "Exercise 2: the angle for a range of 30 m"

tier 1

param elevation = 45 deg in [10 deg, 80 deg]

axes 2
step 0.001 s

body Ball
  x (0.0, 0.0) m
  v polar(20 m/s, elevation)
  a (0.0 m/s^2, -surface_pull(earth))

watch landing: Ball.y reaches 0.0 m

stop when landing

ask range = Ball.x at landing
find elevation where range = 30 m within 1 m
```

<!-- run: find 05_exercise_2_answer.scene -->
```console
$ python tools/language_tutorial.py find tests/language/tutorial/05_exercise_2_answer.scene
find elevation where range = 30 within 1: 41 programs.
  [23.125 deg, 23.671875 deg]: range in [29.1975, 30.2223], f in [-0.802, 0.222]: meets (proven)
  [23.671875 deg, 24.21875 deg]: range in [29.7296, 30.7399], f in [-0.27, 0.74]: meets (proven)
  [65.78125 deg, 66.875 deg]: range in [29.1143, 30.8118], f in [-0.886, 0.812]: meets (proven)
cells by status: 18 excluded, 20 halved, 3 meets.
```

The cells near 23.1 to 24.2 degrees and 65.8 to 66.9 degrees meet the goal. By hand, sin 2θ = 30 × 9.82022 / 400 =
0.7365, 2θ is 47.4 degrees or 132.6 degrees, and θ is 23.7 degrees or 66.3 degrees.
