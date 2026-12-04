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

body Ball
  x 0.0 m
  v 14.7 m/s
  a -surface_pull(earth)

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

watch    t                     low                 high                label
stalled  1.4965000000000002 s  1.4959999999999996  1.4970000000000008  proven
ground   2.9945 s              2.992999999999999   2.996000000000001   proven

answer         value                   low                  high                 label
time_of_top    1.4965000000000002 s    1.4959999999999996   1.4970000000000008   proven
height_at_top  11.009632124660508 m    11.00226776524822    11.016996484072795   proven
highest        11.0096459806381 m      11.002295477203404   11.016996484072795   proven
lowest_speed   -14.71156893822346 m/s  -14.711569115315001  -14.711568761131918  proven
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

body Ball
  x 0.0 m
  v 14.7 m/s
  a -surface_pull(earth)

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

watch   t                     low                 high                label
peak    1.4969109635896405 s  1.4969109545766377  1.4969109726026433  proven
ground  2.9945 s              2.992999999999999   2.996000000000001   proven

answer     value                 low                 high                label
when_peak  1.4969109635896405 s  1.4969109545766377  1.4969109726026433  proven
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

body "Police car"
  x 0.0 m
  v 0.0 m/s
  a 3.0 m/s^2
body Speeder
  x 0.0 m
  v 30.0 m/s
  a 0.0 m/s^2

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

watch   t                     low                high                label
caught  20.009999999999998 s  19.98999999999999  20.030000000000005  proven

answer    value                low                high               label
distance  599.7000000000003 m  598.4999999999628  600.9000000000377  proven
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

body Ball
  x 0.0 m
  v 14.7 m/s
  a -surface_pull(earth)

stop at 2 s

ask height = Ball.x at 1 s
ask velocity = Ball.v.x at 2 s
```

<!-- run: run 04_stop_at_a_time.scene -->
```console
$ python tools/world.py run tests/language/tutorial/04_stop_at_a_time.scene
program  04_stop_at_a_time.scene
stop     stop at 2 s

answer    value                   low                 high                label
height    9.794798435845674 m     9.789888294604367   9.799708577086982   proven
velocity  -4.940446703321267 m/s  -4.940446821579141  -4.940446585063392  proven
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

body Ball
  x 0.0 m
  v 14.7 m/s
  a -surface_pull(earth)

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

watch    t                     low                 high                label
five[1]  0.391 s               0.3899999999999999  0.3920000000000001  proven
five[2]  2.6035000000000004 s  2.6019999999999994  2.6050000000000013  proven

answer       value                                              low                 high                label
speeds       [10.870112892852514 m/s, -10.852221161020989 m/s]                                          proven
first_time   0.391 s                                            0.3899999999999999  0.3920000000000001  proven
second_time  2.6035000000000004 s                               2.6019999999999994  2.6050000000000013  proven
```

The list has two entries: +10.87 m/s going up and −10.85 m/s coming down. By hand, v = ±sqrt(14.7² − 2 × 9.82022 × 5 m) =
±10.86 m/s. The index counts from 1.

## A reading in a backward run

A run whose step is negative runs backward in time. A moment of such a run is read on its own side of the stop, so the
run below, which stops at -1.5 s, reads the ball's height at -1.5 s.

<!-- include: 04_backward_moment.scene -->
```scene
scene "A moment of a backward run"

tier 0

bend A0.17 backward

axes 1
step -0.001 s

body Ball
  x 11.009613896895736 m
  v -0.0303350274908828 m/s
  a -surface_pull(earth)

stop at -1.5 s

ask height = Ball.x at (-1.5 s)
```

<!-- run: run 04_backward_moment.scene -->
```console
$ python tools/world.py run tests/language/tutorial/04_backward_moment.scene
program  04_backward_moment.scene
stop     stop at -1.5 s

answer  value                   low                   high                  label
height  0.014730335027489555 m  0.007365100992533666  0.022095569062445444  proven
```

The ball starts at the state the throw of 14.7 m/s reaches at 1.5 s, near its top, and runs back 1.5 s. The closed
form from that start gives 11.0096 m − 0.0303 m/s × (−1.5 s) − ½ × 9.82022 m/s² × (1.5 s)² = 0.0074 m, the lower end of
the range. The midpoint lies higher by Euler's lag over 1.5 s of steps, ½ g t dt = 0.0074 m; chapter 6 runs the same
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

body Ball
  x (0.0, 0.0) m
  v polar(20 m/s, 45 deg)
  a (0.0 m/s^2, -surface_pull(earth))

watch landing: Ball.y reaches 0.0 m

stop when landing

ask landing_velocity = Ball.v at landing
```

<!-- run: run 04_vector_reading.scene -->
```console
$ python tools/world.py run tests/language/tutorial/04_vector_reading.scene
program  04_vector_reading.scene
stop     stop when landing

watch    t         low                high               label
landing  2.8815 s  2.879999999999999  2.883000000000001  proven

answer            value                                             low                                        high                                       label
landing_velocity  (14.14213562373095 m/s, -14.140107629051576 m/s)  (14.142135623730926, -14.169568469575605)  (14.142135623730972, -14.110646788527546)  proven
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

body Ball
  x 20.0 m
  a -9.8 m/s^2

watch landing: Ball.x reaches 0.0 m

stop when landing

ask late = Ball.x at 9 s
```

<!-- run: run 04_error_past_the_stop.scene -->
```console
$ python tools/world.py run tests/language/tutorial/04_error_past_the_stop.scene
program  04_error_past_the_stop.scene
stop     stop when landing

watch    t        low                high                label
landing  2.021 s  2.019999999999999  2.0220000000000007  proven
tests/language/tutorial/04_error_past_the_stop.scene:16:12-24: error E802: the run cannot answer this question: the moment 9 s is past the stop at 2.021 s (stop when landing)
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

body Ball
  x 20.0 m
  a -9.8 m/s^2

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
tests/language/tutorial/04_error_never_fires.scene:16:15-26: error E802: the run cannot answer this question: the event ceiling never occurs in the run
  help: the stop, the event or the index to change
```

A label is followed by a colon.

<!-- include: 04_error_label_colon.scene -->
```scene
scene "A watch with no colon"
axes 1
tier 0
step 0.001 s

body Ball
  x 20.0 m
  a -9.8 m/s^2

watch landing Ball.x reaches 0.0 m
stop when landing
```

<!-- run: stage check 04_error_label_colon.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/04_error_label_colon.scene
tests/language/tutorial/04_error_label_colon.scene:10:15-18: error E203: in a watch, a label is followed by a colon; found Ball after the label landing.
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

body Ball
  x 20.0 m
  a -9.8 m/s^2

watch landing: Ball.x reaches 1.0 s

stop when landing
```

<!-- run: stage check 04_error_target_time.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/04_error_target_time.scene
tests/language/tutorial/04_error_target_time.scene:12:31-35: error E401: Ball.x is a length, and the target 1.0 s is a time.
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

body Ball
  x 20.0 m
  a -9.8 m/s^2

watch landing: Ball.x reaches 0.0 m

stop when landing
stop at 5 s
```

<!-- run: stage check 04_error_two_stops.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/04_error_two_stops.scene
tests/language/tutorial/04_error_two_stops.scene:15:1-11: error E603: the program has a second stop
  help: keep one
tests/language/tutorial/04_error_two_stops.scene: 1 errors.
```

The words `when`, `where`, `at`, `max` and the other keywords of the language are not names. A label or an ask
named like a keyword is refused at the keyword (E302), and the rest of the program is still read.

<!-- include: 04_error_keyword_name.scene -->
```scene
scene "A name that is a keyword"
axes 1
tier 0
step 0.001 s

body Ball
  x 20.0 m
  a -9.8 m/s^2

watch landing: Ball.x reaches 0.0 m
ask when = landing.time
stop when landing
```

<!-- run: stage check 04_error_keyword_name.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/04_error_keyword_name.scene
tests/language/tutorial/04_error_keyword_name.scene:11:5-8: error E302: when is a keyword and cannot name an ask.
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

body Ball
  x (0.0, 0.0) m
  v polar(20 m/s, 45 deg)
  a (0.0 m/s^2, -surface_pull(earth))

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

watch    t                     low                 high                label
top      1.4405000000000001 s  1.4399999999999995  1.4410000000000007  proven
landing  2.8815 s              2.879999999999999   2.883000000000001   proven

answer         value                 low                 high                label
apex_height    10.190133377872517 m  10.183051921446966  10.197214834298068  proven
apex_distance  20.364675298172674 m  20.350533162547663  20.378817433797686  proven
range          40.72935059634505 m   40.68692418946818   40.77177700322192   proven
```

The top's height is v_y²/2g = (14.142)² / (2 × 9.82022) = 10.18 m, and the distance to the top is half the range.

<!-- include: 04_exercise_2_answer.scene -->
```scene
scene "Exercise 2: the ball at 10 m, up and down"

tier 0

axes 1
step 0.001 s

body Ball
  x 0.0 m
  v 14.7 m/s
  a -surface_pull(earth)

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

watch   t        low                 high                label
ten[1]  1.044 s  1.0419999999999996  1.0460000000000005  proven
ten[2]  1.951 s  1.9479999999999995  1.9540000000000006  proven

answer       value    low                 high                label
going_up     1.044 s  1.0419999999999996  1.0460000000000005  proven
coming_down  1.951 s  1.9479999999999995  1.9540000000000006  proven
```

By hand, 14.7 t − ½ × 9.82022 t² = 10 gives t = 1.045 s and 1.949 s, each inside its window.
