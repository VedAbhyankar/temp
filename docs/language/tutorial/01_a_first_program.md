# 1. A first program

A scene program describes a small world and asks it questions. The compiler checks the program, runs the world to the
stop the program names, and prints each answer with a range that holds the true value of the model. This chapter writes
a ball dropped from a height, checks it, runs it and reads what the run prints.

Every command in this tutorial runs from the repository's root with the project's interpreter, and every program sits
in `tests/language/tutorial/`. The tool is `tools/world.py`.

## The program

<!-- include: 01_first_drop.scene -->
```scene
language 1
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

- `language 1` states the version of the language. A program says which language it is written in, so a later version
  of the compiler reads the file by the rules it was written to. The line comes first.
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

`check` reads the program and reports every error it holds, with no run.

<!-- run: check 01_first_drop.scene -->
```console
$ python tools/world.py check tests/language/tutorial/01_first_drop.scene
tests/language/tutorial/01_first_drop.scene: language 1, 0 errors.
  tier 0, stated; the constructs need tier 0.
  axes 2; 6 calls: phase 2, 3; phase 3, 1; phase 5, 1; phase 6, 1.
  watches: landing.
  defaults:
    integrator explicit_euler, the Scene's default (A5.7)
```

The first line says the program is written in language 1 and holds 0 errors. The lines under it are the record of
what the compiler understood.

- `tier 0, stated; the constructs need tier 0` means the program names Tier 0 and nothing in it needs a later tier.
- `axes 2; 6 calls: ...` counts the building calls the program turns into, in the phases the Scene builds in.
- `watches: landing` lists the watches.
- `defaults:` lists each choice the program left unstated and the compiler made for it. The integrator, the rule
  that advances the bodies one step, is explicit Euler unless the program says another, and the line cites the
  assumption (A5.7) that licenses the choice. Chapter 6 reads these records at length.

The exit status of `check` is 0 for a program with no error and 1 for a program with one.

## Running

<!-- run: run 01_first_drop.scene -->
```console
$ python tools/world.py run tests/language/tutorial/01_first_drop.scene
01_first_drop.scene: run to stop when landing.
  landing fires at 2.019 s (2.0179999999999994 to 2.0200000000000009), proven.
```

The run prints one line for the program and one for each watch. Read the watch's line from left to right.

- `landing fires at 2.019 s` is the middle of the answer: the watch noticed the ball at 0.0 m at about 2.019 s.
- `(2.0179999999999994 to 2.0200000000000009)` is its range. The range holds the moment the model's ball reaches
  0.0 m. Each end is rounded outward to the nearest binary64 number beyond it, so the true values stay inside the
  range and the ends show the rounding of the machine: 2.0179999999999994 is a hair below 2.018 and 2.0200000000000009 a hair above 2.020.
- `proven` says that the program's own arithmetic proves the range. Every operation of the run rounds outward and the
  integrator's truncation in each step is added to the range, so the range holds the moment for the model the program
  states. A label of `estimated` would say a bound inside the engine is an estimate.

The range's width, 0.002 s, is two steps of the clock. The height at each step carries a range of its own, ½ g t dt =
0.0099 m either side near the ground, and the ball falls 0.0198 m in a step there, so one step boundary has a height
range that holds 0.0 m. The window runs from the last boundary whose height is surely above the ground, 2.018 s, to the
first whose height is surely below it, 2.020 s. A shorter step narrows both the height's range and the window.

<!-- include: 01_drop_coarse_step.scene -->
```scene
language 1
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
01_drop_coarse_step.scene: run to stop when landing.
  landing fires at 2.02 s (2.0099999999999994 to 2.0300000000000006), proven.
```

A step ten times longer gives a window ten times wider.

<!-- include: 01_drop_fine_step.scene -->
```scene
language 1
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
01_drop_fine_step.scene: run to stop when landing.
  landing fires at 2.0184 s (2.0182 to 2.0186000000000006), proven.
```

A step five times shorter than the first program's narrows the range to 0.0004 s, and the run takes five times the
steps. Each of the three ranges holds the fall time of a body that starts at rest 20 m up and falls under the Earth's
pull. By hand: the pull at the Earth's surface that `planet earth` uses is 9.82022 m/s² (the next section asks the
program for it), and t = sqrt(2h/g) = sqrt(2 × 20 m / 9.82022 m/s²) = 2.0182 s, inside every range above.

The pull is the planet's real pull, and a program never writes 9.8. A scene that needs a stated acceleration writes it
as a property of a body, and chapter 3 shows the two side by side.

## Asking a question of the run

A watch gives a moment. An `ask` line gives a value the run holds at some moment.

<!-- include: 01_drop_asked.scene -->
```scene
language 1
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
01_drop_asked.scene: run to stop when landing.
  landing fires at 2.019 s (2.0179999999999994 to 2.0200000000000009), proven.
  fall_time = 2.019 s (2.0179999999999994 to 2.0200000000000009), proven.
  speed = -19.81712770546006 m/s (-19.836768819296096 to -19.797486591624022), proven.
  pull = 9.820223351660761 m/s^2 (9.820223292532532 to 9.82022341078899), proven.
```

The speed is negative because y points up. Its range is wider than the moment's, since the ball's speed changes by
about 9.8 m/s each second and the moment is known to a step. The pull is 9.82022 m/s², with a radius of 6 × 10⁻⁸ m/s²,
and the speed at landing, g t = 9.82022 × 2.0182 = 19.82 m/s, lies in its range.

A single question can be put to a program without editing it. `ask` runs the program once and answers an expression.

<!-- run: ask 01_first_drop.scene "Ball.y at 1 s" -->
```console
$ python tools/world.py ask tests/language/tutorial/01_first_drop.scene 'Ball.y at 1 s'
  Ball.y at 1 s = 15.094827978889056 m (15.089917781596733 to 15.099738176181379), proven.
```

## Reading the program back

`explain` reads a program that checks as sentences, one a line, and lists what the compiler chose where the program
said nothing.

<!-- run: explain 01_first_drop.scene -->
```console
$ python tools/world.py explain tests/language/tutorial/01_first_drop.scene
01_first_drop.scene, written in language 1.
  line 2   The scene is called "A ball dropped from 20 m".
  line 4   The scene stands on Tier 0.
  line 6   The scene's number of axes is 2.
  line 7   Each step advances the time by 0.001 s, exact.
  line 8   The scene stands on earth.
  line 10  A body named Ball.
  line 11  Ball starts at (0.0, 20.0) m.
  line 12  Ball moves at (0.0, 0.0) m/s.
  line 13  Ball's mass is 1.0 kg, exact.
  line 15  A watch named landing fires when Ball.y reaches 0.0 m.
  line 17  The run stops when landing fires.
Left to the language:
  integrator explicit_euler, the Scene's default (A5.7).
The scene stands on Tier 0, as stated; each construct it holds needs Tier 0.
```

The sentences are the way to confirm that a program says what its author meant. The part under "Left to the
language" is the list of defaults.

## Formatting

The compiler has one canonical form of a program. `fmt --diff` shows how a program differs from it and writes
nothing; `fmt` rewrites the file in place.

<!-- include: 01_untidy.scene -->
```scene
language 1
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

<!-- run: fmt --diff 01_untidy.scene -->
```console
$ python tools/world.py fmt --diff tests/language/tutorial/01_untidy.scene
--- tests/language/tutorial/01_untidy.scene
+++ tests/language/tutorial/01_untidy.scene (canonical)
@@ -1,12 +1,17 @@
 language 1
 scene "A ball dropped from 20 m"
+
+tier 0
+
 axes 2
-tier 0
 step 0.001 s
 planet earth
+
 body Ball
- mass 1.0 kg
- v (0.0, 0.0) m/s
- x (0.0, 20.0) m
+  x (0.0, 20.0) m
+  v (0.0, 0.0) m/s
+  mass 1.0 kg
+
 watch landing: Ball.y reaches 0.0 m
+
 stop when landing
```

The canonical form puts the tier right after the scene's title, groups each kind of statement, and puts a body's
properties in a fixed order. Every program in this tutorial is in canonical form except this one.

## The errors a newcomer meets first

Two refusals greet nearly everyone. The first is a program that does not state its version.

<!-- include: 01_error_no_version.scene -->
```scene
scene "A ball dropped from 20 m"
axes 2
tier 0
step 0.001 s
planet earth

body Ball
  mass 1.0 kg
  x (0.0, 20.0) m
  v (0.0, 0.0) m/s

watch landing: Ball.y reaches 0.0 m
stop when landing
```

<!-- run: check 01_error_no_version.scene -->
```console
$ python tools/world.py check tests/language/tutorial/01_error_no_version.scene
tests/language/tutorial/01_error_no_version.scene:1:1-5: error E101: the program does not state its version.
  help: write "language 1" as its first line.
tests/language/tutorial/01_error_no_version.scene: 1 errors.
```

The message names the code, `E101`, the line, the columns and the fix. The code's page gives the rule behind it.

<!-- run: explain E101 -->
```console
$ python tools/world.py explain E101
E101, lexical, rule L1.
  message: the program does not state its version
  help: write "language 1" as its first line
Refused, E101_version_line.scene:
  scene "A fall"
It prints:
  E101_version_line.scene:1:1-5: error E101: the program does not state its version.
    help: write "language 1" as its first line.
```

The second is a program with no stop.

<!-- include: 01_error_no_stop.scene -->
```scene
language 1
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

<!-- run: check 01_error_no_stop.scene -->
```console
$ python tools/world.py check tests/language/tutorial/01_error_no_stop.scene
tests/language/tutorial/01_error_no_stop.scene:15:1-35: error E604: the program has no stop, so its run would go on to the run's limit of 2 000 000 steps (A0.33).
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
language 1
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
01_exercise_1_answer.scene: run to stop when landing.
  landing fires at 3.028 s (3.0269999999999993 to 3.0290000000000008), proven.
```

By hand, sqrt(2 × 45 m / 9.82022 m/s²) = 3.0273 s, inside the range.

<!-- include: 01_exercise_2_answer.scene -->
```scene
language 1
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
01_exercise_2_answer.scene: run to stop when landing.
  landing fires at 4.963 s (4.961999999999999 to 4.964000000000001), proven.
```

The Moon's pull at its surface is about a sixth of the Earth's, so the fall takes about the square root of six times
as long: 4.963 s / 2.019 s = 2.46, and the square root of 6 is 2.45.
