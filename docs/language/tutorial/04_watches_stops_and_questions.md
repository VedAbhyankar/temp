# 4. Watches, stops and questions

A program is the record of a run, and a run ends where the program says. The run asks two kinds of question. A watch
is asked at every step and fires at a moment. An `ask` is answered after the run, from what the run held. This
chapter covers the watches, the two stops, the `ask` forms and the command that puts a question to a run.

## A watch fires at a moment

`watch LABEL: READING reaches TARGET` fires when the reading crosses the target. The reading is a body's place or
velocity component; the target has the reading's unit. A watch has a window, the stretch of time the crossing surely
lies in (chapter 1), and its label names that moment elsewhere in the program.

<!-- include: 04_top_of_a_throw.scene -->
```scene
scene "The top of a throw, three ways"

tier 0

axes 1
step 0.001 s
# A given acceleration (A0.14): one axis holds no planet's pull (A2.17).
kinematics on

body Ball
  place 0.0 m
  velocity 14.7 m/s
  acceleration -surface_pull(earth)

watch stalled: Ball.v.x reaches 0.0 m/s
watch ground: Ball.x reaches 0.0 m

stop when ground

ask time_of_top = stalled.time
ask height_at_top = Ball.x at stalled
ask highest = Ball.x max
ask lowest_speed = Ball.v.x min
```

The ball is thrown straight up. The watch `stalled` fires when its velocity reaches 0.0 m/s, which is the top. The
watch `ground` fires when its height is back to 0.0 m, and the run stops there.

<!-- run: run 04_top_of_a_throw.scene -->
```console
$ python tools/world.py run tests/language/tutorial/04_top_of_a_throw.scene
program  04_top_of_a_throw.scene
stop     stop when ground

watch    t         low     high    label
stalled  1.4965 s  1.4960  1.4970  proven
ground   2.994 s   2.993   2.996   proven

answer         value            low          high         label
time_of_top    1.4965 s         1.4960       1.4970       proven
height_at_top  11.010 m         11.002       11.017       proven
highest        11.010 m         11.002       11.017       proven
lowest_speed   -14.7115689 m/s  -14.7115691  -14.7115688  proven
```

Four questions follow the watches.

- `stalled.time` is the watch's moment. It is the same range as the watch's line.
- `Ball.x at stalled` is the height at that moment.
- `Ball.x max` is the greatest height over the whole run.
- `Ball.v.x min` is the least velocity over the run, the speed with which the ball returns, with its sign.

The two heights agree: 11.0096 m at the stalling and 11.0096 m for the greatest. By hand, the top is at
v₀/g = 14.7 / 9.82022 = 1.4969 s and 11.0023 m, inside the ranges.

## A watch on an extreme

A watch may ask for the extreme of a reading itself: `watch peak: Ball.x max` fires at the top.

<!-- include: 04_watch_extreme.scene -->
```scene
scene "A watch on the top of a throw"

tier 0

axes 1
step 0.001 s
# A given acceleration (A0.14): one axis holds no planet's pull (A2.17).
kinematics on

body Ball
  place 0.0 m
  velocity 14.7 m/s
  acceleration -surface_pull(earth)

watch peak: Ball.x max
watch ground: Ball.x reaches 0.0 m

stop when ground

ask when_peak = peak.time
```

<!-- run: run 04_watch_extreme.scene -->
```console
$ python tools/world.py run tests/language/tutorial/04_watch_extreme.scene
program  04_watch_extreme.scene
stop     stop when ground

watch   t              low          high         label
peak    1.496910964 s  1.496910955  1.496910973  proven
ground  2.994 s        2.993        2.996        proven

answer     value          low          high         label
when_peak  1.496910964 s  1.496910955  1.496910973  proven
```

The window, 1.8 × 10⁻⁸ s wide, is about a fifty-thousandth of the step. The run locates an extreme by the quadratic of the step
it lies in, where a crossing of 0.0 m/s is known to the step. The two agree: 1.4969 s.

## A meeting of two bodies

`watch LABEL: BODY meets BODY` fires when the two bodies hold one place. On one axis the meeting is a crossing of
their places. A police car at rest accelerates at 3 m/s² after a speeder that moves at 30 m/s.

<!-- include: 04_chase.scene -->
```scene
scene "A police car and a speeder"

tier 0

axes 1
step 0.01 s
# A given acceleration (A0.14): nothing about the body derives it.
kinematics on

body "Police car"
  place 0.0 m
  velocity 0.0 m/s
  acceleration 3.0 m/s^2
body Speeder
  place 0.0 m
  velocity 30.0 m/s
  acceleration 0.0 m/s^2

watch caught: "Police car" meets Speeder

stop when caught

ask distance = Speeder.x at caught
```

Quoted names let a body's name hold a space: `"Police car"`. A quoted name and a bare name are one name, so
`"Police car".x` reads the car's place.

<!-- run: run 04_chase.scene -->
```console
$ python tools/world.py run tests/language/tutorial/04_chase.scene
program  04_chase.scene
stop     stop when caught

watch   t        low    high   label
caught  20.01 s  19.99  20.03  proven

answer    value  low  high  label
distance  600 m  598  601   proven
```

By hand, ½ × 3 m/s² × t² = 30 m/s × t gives t = 20 s and a place of 600 m. The windows hold both: 20.01 s (19.99 to 20.03) and 599.7 m (598.5 to 600.9).

## The two stops

A program has one stop. It ends the run at a moment.

- `stop when LABEL` ends the run at the watch's moment, as the programs above do.
- `stop at TIME` ends the run at a time. The time has a unit.

A scene that only needs the state at a time stops there.

<!-- include: 04_stop_at_a_time.scene -->
```scene
scene "Thrown up, and stopped at 2 s"

tier 0

axes 1
step 0.001 s
# A given acceleration (A0.14): one axis holds no planet's pull (A2.17).
kinematics on

body Ball
  place 0.0 m
  velocity 14.7 m/s
  acceleration -surface_pull(earth)

stop at 2 s

ask height = Ball.x at 1 s
ask velocity = Ball.v.x at 2 s
```

<!-- run: run 04_stop_at_a_time.scene -->
```console
$ python tools/world.py run tests/language/tutorial/04_stop_at_a_time.scene
program  04_stop_at_a_time.scene
stop     stop at 2 s

answer    value           low         high        label
height    9.795 m         9.790       9.800       proven
velocity  -4.9404467 m/s  -4.9404468  -4.9404466  proven
```

A run with no watch prints no watch line. The two questions are the height at 1 s and the velocity at 2 s, and 2 s is
the stop itself, so the question reads the last state.

## Asking at each occurrence

A watch can fire more than once. A ball thrown up passes 5 m twice: going up and coming down. `Ball.v.x at each five`
is the list of the velocities at each firing, and `five[1].time` is the moment of the first.

<!-- include: 04_crossing_twice.scene -->
```scene
scene "A ball passes 5 m going up and coming down"

tier 0

axes 1
step 0.001 s
# A given acceleration (A0.14): one axis holds no planet's pull (A2.17).
kinematics on

body Ball
  place 0.0 m
  velocity 14.7 m/s
  acceleration -surface_pull(earth)

watch five: Ball.x reaches 5.0 m

stop at 3 s

ask speeds = Ball.v.x at each five
ask first_time = five[1].time
ask second_time = five[2].time
```

<!-- run: run 04_crossing_twice.scene -->
```console
$ python tools/world.py run tests/language/tutorial/04_crossing_twice.scene
program  04_crossing_twice.scene
stop     stop at 3 s

watch    t        low    high   label
five[1]  0.391 s  0.390  0.392  proven
five[2]  2.604 s  2.602  2.605  proven

answer       value                    low    high   label
speeds       [10.87 m/s, -10.85 m/s]                proven
first_time   0.391 s                  0.390  0.392  proven
second_time  2.604 s                  2.602  2.605  proven
```

The list has two entries: +10.87 m/s going up and −10.85 m/s coming down. By hand, v = ±sqrt(14.7² − 2 × 9.82022 × 5 m) =
±10.86 m/s. The index counts from 1.

## A reading in a backward run

A run whose step is negative runs backward in time. A question reads a moment of such a run on its own side of the stop. The run below stops at -1.5 s and reads the ball's height at -1.5 s.

<!-- include: 04_backward_moment.scene -->
```scene
scene "A moment of a backward run"

tier 0

bend A0.17 backward

axes 1
step -0.001 s
# A given acceleration (A0.14): one axis holds no planet's pull (A2.17).
kinematics on

body Ball
  place 11.009613896895736 m
  velocity -0.0303350274908828 m/s
  acceleration -surface_pull(earth)

stop at -1.5 s

ask height = Ball.x at (-1.5 s)
```

<!-- run: run 04_backward_moment.scene -->
```console
$ python tools/world.py run tests/language/tutorial/04_backward_moment.scene
program  04_backward_moment.scene
stop     stop at -1.5 s

answer  value    low    high   label
height  0.015 m  0.007  0.022  proven
```

The ball starts at the state the throw of 14.7 m/s reaches at 1.5 s, near its top, and runs back 1.5 s. From that start, the closed form gives 11.0096 m − 0.0303 m/s × (−1.5 s) − ½ × 9.82022 m/s² × (1.5 s)² = 0.0074 m. This is the lower end of the range. The midpoint lies higher by Euler's lag over 1.5 s of steps, ½ g t dt = 0.0074 m; chapter 6 runs the same
round trip as a bend.

## A vector reading

A reading with no axis, such as the velocity of a body, is a vector. An `ask` of it answers each component with its
range, and prints the components as a vector. The program below asks the velocity of the ball at its landing.

<!-- include: 04_vector_reading.scene -->
```scene
scene "A vector read at the landing"

tier 1

axes 2
step 0.001 s
planet earth

body Ball
  place (0.0, 0.0) m
  velocity polar(20 m/s, 45 deg)
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing

ask landing_velocity = Ball.v at landing
```

<!-- run: run 04_vector_reading.scene -->
```console
$ python tools/world.py run tests/language/tutorial/04_vector_reading.scene
program  04_vector_reading.scene
stop     stop when landing

watch    t         low     high    label
landing  2.8805 s  2.8800  2.8810  proven

answer            value                           low                     high                    label
landing_velocity  (14.14204522 m/s, -14.140 m/s)  (14.14204515, -14.150)  (14.14204529, -14.130)  proven
```

## The errors the questions meet

A question the run cannot answer is E802, reported at the question's span, and the other answers stand. The moment of
this question lies past the stop.

<!-- include: 04_error_past_the_stop.scene -->
```scene
scene "A question past the stop"

tier 0

axes 1
step 0.001 s
# A given acceleration (A0.14): nothing about the body derives it.
kinematics on

body Ball
  place 20.0 m
  acceleration -9.8 m/s^2

watch landing: Ball.x reaches 0.0 m

stop when landing

ask late = Ball.x at 9 s
```

<!-- run: run 04_error_past_the_stop.scene -->
```console
$ python tools/world.py run tests/language/tutorial/04_error_past_the_stop.scene
program  04_error_past_the_stop.scene
stop     stop when landing

watch    t        low    high   label
landing  2.021 s  2.020  2.022  proven
tests/language/tutorial/04_error_past_the_stop.scene:18:12-24: error E802: the run cannot answer this question: the moment 9 s is past the stop at 2.021 s (stop when landing) (rule 6.6.3)
  help: the stop, the event or the index to change
```

The watch's line prints, then the error. The exit status of the run is 1. The fix is to stop later or to ask earlier.

A watch that never fires gives E802 for each question about its moment.

<!-- include: 04_error_never_fires.scene -->
```scene
scene "A watch that never fires"

tier 0

axes 1
step 0.001 s
# A given acceleration (A0.14): nothing about the body derives it.
kinematics on

body Ball
  place 20.0 m
  acceleration -9.8 m/s^2

watch ceiling: Ball.x reaches 50.0 m

stop at 1 s

ask arrival = ceiling.time
```

<!-- run: run 04_error_never_fires.scene -->
```console
$ python tools/world.py run tests/language/tutorial/04_error_never_fires.scene
program  04_error_never_fires.scene
stop     stop at 1 s

watch    t      low  high  label
ceiling  never
tests/language/tutorial/04_error_never_fires.scene:18:15-26: error E802: the run cannot answer this question: the event ceiling never occurs in the run (rule 6.6.3)
  help: the stop, the event or the index to change
```

A label is followed by a colon.

<!-- include: 04_error_label_colon.scene -->
```scene
scene "A watch with no colon"
axes 1
tier 0
step 0.001 s
# A given acceleration (A0.14): nothing about the body derives it.
kinematics on

body Ball
  place 20.0 m
  acceleration -9.8 m/s^2

watch landing Ball.x reaches 0.0 m
stop when landing
```

<!-- run: stage check 04_error_label_colon.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/04_error_label_colon.scene
tests/language/tutorial/04_error_label_colon.scene:12:15-18: error E203: in a watch, a label is followed by a colon; found Ball after the label landing (rule 4.4).
  help: watch LABEL: READING ...
tests/language/tutorial/04_error_label_colon.scene: 1 errors.
```

A target has its reading's unit.

<!-- include: 04_error_target_time.scene -->
```scene
scene "A place watched against a time"

tier 0

axes 1
step 0.001 s
# A given acceleration (A0.14): nothing about the body derives it.
kinematics on

body Ball
  place 20.0 m
  acceleration -9.8 m/s^2

watch landing: Ball.x reaches 1.0 s

stop when landing
```

<!-- run: stage check 04_error_target_time.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/04_error_target_time.scene
tests/language/tutorial/04_error_target_time.scene:14:31-35: error E401: Ball.x is a length, and the target 1.0 s is a time (rule 5.5).
  help: watch for a place: Ball.x reaches 0 m.
tests/language/tutorial/04_error_target_time.scene: 1 errors.
```

A program has one stop.

<!-- include: 04_error_two_stops.scene -->
```scene
scene "Two stops"

tier 0

axes 1
step 0.001 s
# A given acceleration (A0.14): nothing about the body derives it.
kinematics on

body Ball
  place 20.0 m
  acceleration -9.8 m/s^2

watch landing: Ball.x reaches 0.0 m

stop when landing
stop at 5 s
```

<!-- run: stage check 04_error_two_stops.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/04_error_two_stops.scene
tests/language/tutorial/04_error_two_stops.scene:17:1-11: error E603: the program has a second stop (rule 6.6.2)
  help: keep one
tests/language/tutorial/04_error_two_stops.scene: 1 errors.
```

The words `when`, `where`, `at`, `max` and the other keywords of the language are not names. A label or an ask
named like a keyword gets E302 at the keyword, and the parser continues to read the rest of the program.

<!-- include: 04_error_keyword_name.scene -->
```scene
scene "A name that is a keyword"
axes 1
tier 0
step 0.001 s
# A given acceleration (A0.14): nothing about the body derives it.
kinematics on

body Ball
  place 20.0 m
  acceleration -9.8 m/s^2

watch landing: Ball.x reaches 0.0 m
ask when = landing.time
stop when landing
```

<!-- run: stage check 04_error_keyword_name.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/04_error_keyword_name.scene
tests/language/tutorial/04_error_keyword_name.scene:13:5-8: error E302: when is a keyword and cannot name an ask (rule 3.6).
  help: another name, or quote it
tests/language/tutorial/04_error_keyword_name.scene: 1 errors.
```

The error points at the keyword. A different label, such as `arrival`, removes it.

## Exercises

1. For the 45 degree launch, find the height and distance of the top and the range. Use two watches.
2. For the ball thrown up at 14.7 m/s, find the moments when it passes 10 m.

<!-- include: 04_exercise_1_answer.scene -->
```scene
scene "Exercise 1: the top and the landing of a 45 degree launch"

tier 1

axes 2
step 0.001 s
planet earth

body Ball
  place (0.0, 0.0) m
  velocity polar(20 m/s, 45 deg)
  mass 1.0 kg

watch top: Ball.v.y reaches 0.0 m/s
watch landing: Ball.y reaches 0.0 m

stop when landing

ask apex_height = Ball.y at top
ask apex_distance = Ball.x at top
ask range = Ball.x at landing
```

<!-- run: run 04_exercise_1_answer.scene -->
```console
$ python tools/world.py run tests/language/tutorial/04_exercise_1_answer.scene
program  04_exercise_1_answer.scene
stop     stop when landing

watch    t         low     high    label
top      1.4405 s  1.4400  1.4410  proven
landing  2.8805 s  2.8800  2.8810  proven

answer         value        low        high       label
apex_height    10.183084 m  10.183080  10.183088  proven
apex_distance  20.36 m      20.35      20.38      proven
range          40.73 m      40.72      40.74      proven
```

The top's height is v_y²/2g = (14.142)² / (2 × 9.82022) = 10.18 m, and the distance to the top is half the range.

<!-- include: 04_exercise_2_answer.scene -->
```scene
scene "Exercise 2: the ball at 10 m, up and down"

tier 0

axes 1
step 0.001 s
# A given acceleration (A0.14): one axis holds no planet's pull (A2.17).
kinematics on

body Ball
  place 0.0 m
  velocity 14.7 m/s
  acceleration -surface_pull(earth)

watch ten: Ball.x reaches 10.0 m

stop at 3 s

ask going_up = ten[1].time
ask coming_down = ten[2].time
```

<!-- run: run 04_exercise_2_answer.scene -->
```console
$ python tools/world.py run tests/language/tutorial/04_exercise_2_answer.scene
program  04_exercise_2_answer.scene
stop     stop at 3 s

watch   t        low    high   label
ten[1]  1.044 s  1.042  1.046  proven
ten[2]  1.951 s  1.948  1.954  proven

answer       value    low    high   label
going_up     1.044 s  1.042  1.046  proven
coming_down  1.951 s  1.948  1.954  proven
```

By hand, 14.7 t − ½ × 9.82022 t² = 10 gives t = 1.045 s and 1.949 s, each inside its window.
