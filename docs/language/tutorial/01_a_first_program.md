# 1. A first program

A scene program describes a small world and asks it questions. The compiler checks the program, runs the world to the
stop the program names, and prints each answer with a range that holds the true value of the model. This chapter writes
a ball dropped from a height, checks it, runs it and reads what the run prints.

Every command in this tutorial runs from the repository's root with the project's interpreter, and every program sits
in `tests/language/tutorial/`. The tool is `tools/world.py`.

## The program

<!-- include: 01_first_drop.scene -->
```scene
scene "A ball dropped from 20 m"

tier 0

axes 2
step 0.001 s
planet earth

body Ball
  x (0.0, 20.0) m
  v (0.0, 0.0) m/s
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing
```

The file has the lines of every program, in the order the language asks for them.

- `scene "A ball dropped from 20 m"` opens the scene and gives it a title.
- `tier 0` names the physics the scene stands on. A tier is one step of a ladder of physics, from the kinematics of
  Tier 0 up; chapter 6 returns to it.
- `axes 2` makes space a plane: every place and every velocity has two components, x then y.
- `step 0.001 s` is the length of one step of the clock. The run advances the world one step at a time.
- `planet earth` puts the scene on the Earth: every body with a mass feels the Earth's pull, G M / r² toward its
  centre, with y the height above the ground.
- `body Ball` declares a body named Ball. The indented lines under it are its properties: a place `x` of 0.0 m across
  and 20.0 m up, a velocity `v` of zero, and a mass of 1.0 kg, which registers the ball to the planet's pull. The fall
  does not depend on the mass; chapter 3 drops a body without one. A number carries its unit, and a vector carries one unit
  after the closing bracket for both components.
- `watch landing: Ball.y reaches 0.0 m` is a question the run asks as it goes: when does the height of Ball, its y
  component, reach 0.0 m? The word before the colon, `landing`, is the watch's label.
- `stop when landing` ends the run at the moment the watch fires. Every program has exactly one stop.

A line is one statement, and an indent is two spaces. A `#` starts a comment that runs to the end of the line.

## Checking

`stage check` runs the stages lex, parse, link and check. It reports every error in the program. It does not run
the program.

<!-- run: stage check 01_first_drop.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/01_first_drop.scene
tests/language/tutorial/01_first_drop.scene: 0 errors.
```

The exit status is 0 for a program with no error and 1 for a program with an error. `build` runs the same stages,
then lower, and prints the record of the program: the tier, the axes, the Scene calls by phase, the watches and the
defaults. A default is a setting that the program does not state. The integrator, the rule that advances the bodies
one step, is explicit Euler unless the program states another. The record cites the assumption (A5.7) for this
default. Chapter 6 shows the defaults. `docs/language/stages.md` shows the output of each stage.

## Running

<!-- run: run 01_first_drop.scene -->
```console
$ python tools/world.py run tests/language/tutorial/01_first_drop.scene
program  01_first_drop.scene
stop     stop when landing

watch    t         low                 high                label
landing  2.0185 s  2.0179999999999993  2.0190000000000006  proven
```

The run prints the program, its stop, and one row for each watch.

- `t` is the middle of the range of the moment at which the watch fires.
- `low` and `high` are the ends of that range. The range holds the moment at which the model's ball reaches 0.0 m.
  Each end is rounded outward to the next binary64 number, so the ends show the rounding of the machine.
- `proven` means that the arithmetic of the run proves the range. Each operation rounds outward, and the truncation
  error of the integrator in each step is added to the range. `estimated` means that a bound in the engine is an
  estimate.

The width of the range is set by the step of the clock. The height at each step has a range of its own. The window
runs from the last step at which the height is surely above the ground to the first step at which it is surely below
the ground. A shorter step makes both ranges narrower.

<!-- include: 01_drop_coarse_step.scene -->
```scene
scene "A ball dropped from 20 m, in steps of 0.01 s"

tier 0

axes 2
step 0.01 s
planet earth

body Ball
  x (0.0, 20.0) m
  v (0.0, 0.0) m/s
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing
```

<!-- run: run 01_drop_coarse_step.scene -->
```console
$ python tools/world.py run tests/language/tutorial/01_drop_coarse_step.scene
program  01_drop_coarse_step.scene
stop     stop when landing

watch    t                     low                high                label
landing  2.0149999999999997 s  2.009999999999999  2.0200000000000005  proven
```

A step ten times longer gives a wider window.

<!-- include: 01_drop_fine_step.scene -->
```scene
scene "A ball dropped from 20 m, in steps of 0.0002 s"

tier 0

axes 2
step 0.0002 s
planet earth

body Ball
  x (0.0, 20.0) m
  v (0.0, 0.0) m/s
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing
```

<!-- run: run 01_drop_fine_step.scene -->
```console
$ python tools/world.py run tests/language/tutorial/01_drop_fine_step.scene
program  01_drop_fine_step.scene
stop     stop when landing

watch    t         low                 high                label
landing  2.0183 s  2.0181999999999993  2.0184000000000006  proven
```

A step five times shorter gives a narrower window, and the run takes five times the steps. Each range holds the
fall time of a body that starts at rest 20 m up and falls under the pull of the Earth. Calculation by hand: the pull at
the surface that `planet earth` uses is 9.82022 m/s² (the next section asks the program for it), and
t = sqrt(2h/g) = sqrt(2 × 20 m / 9.82022 m/s²) = 2.0182 s. This value is in each range above.

The pull is the planet's real pull, and a program never writes 9.8. A scene that needs a stated acceleration writes it
as a property of a body, and chapter 3 shows the two side by side.

## Asking a question of the run

A watch gives a moment. An `ask` line gives a value the run holds at some moment.

<!-- include: 01_drop_asked.scene -->
```scene
scene "A ball dropped from 20 m, and three questions"

tier 0

axes 2
step 0.001 s
planet earth

body Ball
  x (0.0, 20.0) m
  v (0.0, 0.0) m/s
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing

ask fall_time = landing.time
ask speed = Ball.v.y at landing
ask pull = surface_pull(earth)
```

`ask fall_time = landing.time` names the watch's moment, and `ask speed = Ball.v.y at landing` reads the y component
of Ball's velocity at that moment. `ask pull = surface_pull(earth)` asks for the pull of the planet the scene stands
on. A label before `=` names the answer.

<!-- run: run 01_drop_asked.scene -->
```console
$ python tools/world.py run tests/language/tutorial/01_drop_asked.scene
program  01_drop_asked.scene
stop     stop when landing

watch    t         low                 high                label
landing  2.0185 s  2.0179999999999993  2.0190000000000006  proven

answer     value                    low                  high                 label
fall_time  2.0185 s                 2.0179999999999993   2.0190000000000006   proven
speed      -19.817127767055716 m/s  -19.826948159857977  -19.807307374253455  proven
pull       9.820223351660761 m/s^2  9.820223292532532    9.82022341078899     proven
```

The speed is negative because y points up. Its range is wider than the moment's, since the ball's speed changes by
about 9.8 m/s each second and the moment is known to a step. The pull is 9.82022 m/s², with a radius of 6 × 10⁻⁸ m/s²,
and the speed at landing, g t = 9.82022 × 2.0182 = 19.82 m/s, lies in its range.

## Formatting

The compiler has one canonical form of a program. `lint` reports a program that is not in canonical form. `fmt`
rewrites the file in place.

<!-- include: 01_untidy.scene -->
```scene
scene "A ball dropped from 20 m"
axes 2
tier 0
step 0.001 s
planet earth
body Ball
 mass 1.0 kg
 v (0.0, 0.0) m/s
 x (0.0, 20.0) m
watch landing: Ball.y reaches 0.0 m
stop when landing
```

<!-- run: lint 01_untidy.scene -->
```console
$ python tools/world.py lint tests/language/tutorial/01_untidy.scene
where                                      kind     finding
tests/language/tutorial/01_untidy.scene:2  format   not in canonical form (world.py fmt)
tests/language/tutorial/01_untidy.scene    default  integrator explicit euler: the Scene's default (A5.7)
```

The canonical form puts the tier right after the scene's title, groups each kind of statement, and puts a body's
properties in a fixed order. Every program in this tutorial is in canonical form except this one.

## A refused program

A program must have a stop.

<!-- include: 01_error_no_stop.scene -->
```scene
scene "A ball dropped from 20 m"

tier 0

axes 2
step 0.001 s
planet earth

body Ball
  x (0.0, 20.0) m
  v (0.0, 0.0) m/s
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m
```

<!-- run: stage check 01_error_no_stop.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/01_error_no_stop.scene
tests/language/tutorial/01_error_no_stop.scene:14:1-35: error E604: the program has no stop, so its run would go on to the run's limit of 2 000 000 steps (A0.33).
  help: write stop at a time, such as stop at 3 s, or stop when a watch fires.
tests/language/tutorial/01_error_no_stop.scene: 1 errors.
```

A run with no stop would go on to the engine's limit of two million steps, so the compiler asks for the stop before it
runs anything. The error points at the end of the program, where the stop belongs.

Each error has the form `FILE:LINE:COLUMN-COLUMN: error CODE: what is wrong.` and a `help:` line with the fix. All
the errors of a program print together, up to fifty.

## Exercises

1. Write the drop from 45 m and find the time the ball takes. Check it against sqrt(2h/g) with the pull above.
2. Put the same 20 m drop on the Moon, with `planet moon`, and compare the time with the Earth's.

The answers are programs: `01_exercise_1_answer.scene` and `01_exercise_2_answer.scene`.

<!-- include: 01_exercise_1_answer.scene -->
```scene
scene "Exercise 1: dropped from 45 m"

tier 0

axes 2
step 0.001 s
planet earth

body Ball
  x (0.0, 45.0) m
  v (0.0, 0.0) m/s
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing
```

<!-- run: run 01_exercise_1_answer.scene -->
```console
$ python tools/world.py run tests/language/tutorial/01_exercise_1_answer.scene
program  01_exercise_1_answer.scene
stop     stop when landing

watch    t         low                high               label
landing  3.0275 s  3.026999999999999  3.028000000000001  proven
```

By hand, sqrt(2 × 45 m / 9.82022 m/s²) = 3.0273 s, inside the range.

<!-- include: 01_exercise_2_answer.scene -->
```scene
scene "Exercise 2: dropped from 20 m on the Moon"

tier 0

axes 2
step 0.001 s
planet moon

body Ball
  x (0.0, 20.0) m
  v (0.0, 0.0) m/s
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing
```

<!-- run: run 01_exercise_2_answer.scene -->
```console
$ python tools/world.py run tests/language/tutorial/01_exercise_2_answer.scene
program  01_exercise_2_answer.scene
stop     stop when landing

watch    t         low                high               label
landing  4.9625 s  4.961999999999999  4.963000000000002  proven
```

The Moon's pull at its surface is about a sixth of the Earth's, so the fall takes about the square root of six times
as long: 4.963 s / 2.019 s = 2.46, and the square root of 6 is 2.45.
