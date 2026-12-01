# 5. Params and sweeps

A program describes one world. A param is a number the program leaves open within a stated range, a sweep runs the
program at several values of a param, and `find` searches the range of a param for the values that give a wanted
answer. This chapter threads one program, a launch at an elevation, through all three.

## A param

`param NAME = VALUE in [LOW, HIGH]` declares a name with a value and the range it may take. The value is what the
program uses, and the range is what a sweep or a search may vary.

<!-- include: 05_param_launch.scene -->
```scene
```

The param `elevation` stands in the `polar` call where a number of degrees stood. Its value is 45 degrees, and a
sandbox shows it as a control over 10 to 80 degrees.

<!-- run: run 05_param_launch.scene -->
```console
```

The run is the one of chapter 3 at 45 degrees. By hand, v² sin 2θ / g = 400 m²/s² / 9.82022 m/s² = 40.73 m, inside the
range.

A value outside its range is refused at the value.

<!-- include: 05_error_outside_range.scene -->
```scene
```

<!-- run: check 05_error_outside_range.scene -->
```console
```

## A sweep

`sweep NAME over MEMBERS` names a param and gives the values to run: a list, or `LOW to HIGH by STEP`. The program
stands for a family of worlds, one a member, and the answer is one run each.

<!-- include: 05_sweep_launch.scene -->
```scene
```

`tools/world_next.py` reads one world at a time. The tutorial's tool, `tools/language_tutorial.py`, runs each member of
a program with sweeps and prints the members one after another, each under its key.

<!-- run: sweep 05_sweep_launch.scene -->
```console
```

The members at 30 and 60 degrees land at the same distance, 35.26 m and 35.27 m, since sin 60° = sin 120°. Launch
angles that add to 90 degrees give one range, and the sweep shows it. The ranges at the two ends of the list do not
overlap with the one at 45 degrees, so the program proves that 45 degrees throws farther than either.

A step that does not divide the span is refused, with the member it fails on.

<!-- include: 05_error_sweep_step.scene -->
```scene
```

<!-- run: check 05_error_sweep_step.scene -->
```console
```

The sweeps of a program give a family of at most 1000 members, and a param is swept once.

## The inverse question: find

A sweep answers "what range does this angle give?". `find` answers the question the other way round: for what angle
is the range 35 m?

`find NAME where ASKED = TARGET within TOLERANCE` names a param, an ask of the program, the target and the
tolerance. The tolerance has the unit of the target.

<!-- include: 05_find_range.scene -->
```scene
```

The search halves the param's range into cells. A cell is a program in which the param is the cell itself, a range of
angles, and its run gives the range of distances over the whole cell. A cell whose distances all miss 35 m by more than
the tolerance is excluded for good, with the proof of its range. A cell whose distances may hold 35 m is halved. A cell
whose distances all lie within the tolerance of 35 m meets the goal.

<!-- run: find 05_find_range.scene -->
```console
```

The search ran 63 programs and found four cells that meet the goal, in two groups: around 29.4 to 30.0 degrees and
around 60.0 to 60.6 degrees. Each line is a proof. For every angle in the second cell, from 29.6875 to 29.9609375 degrees,
the range lies between 34.9009 m and 35.4414 m, so it is within 0.5 m of 35 m. By hand, sin 2θ = 35 × 9.82022 / 400 =
0.859, so 2θ is 59.2 degrees or 120.8 degrees, and θ is 29.6 degrees or 60.4 degrees. Both lie in the cells found.

A target the throw cannot reach gives no cell that meets.

<!-- include: 05_find_out_of_reach.scene -->
```scene
```

<!-- run: find 05_find_out_of_reach.scene -->
```console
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
```

<!-- run: sweep 05_exercise_1_answer.scene -->
```console
```

The ranges are 10.18 m, 40.73 m and 91.64 m, in the ratio 1 to 4 to 9: the range is proportional to the square of the
speed.

<!-- include: 05_exercise_2_answer.scene -->
```scene
```

<!-- run: find 05_exercise_2_answer.scene -->
```console
```

The cells near 23.1 to 24.2 degrees and 65.8 to 66.9 degrees meet the goal. By hand, sin 2θ = 30 × 9.82022 / 400 =
0.7365, 2θ is 47.4 degrees or 132.6 degrees, and θ is 23.7 degrees or 66.3 degrees.
