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
```

The ball is thrown straight up. The watch `stalled` fires when its velocity reaches 0.0 m/s, which is the top. The
watch `ground` fires when its height is back to 0.0 m, and the run stops there.

<!-- run: run 04_top_of_a_throw.scene -->
```console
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
```

<!-- run: run 04_watch_extreme.scene -->
```console
```

The window is about a hundred-thousandth as wide as the step. The run locates an extreme by the quadratic of the step
it lies in, where a crossing of 0.0 m/s is known to the step. The two agree: 1.4969 s.

## A meeting of two bodies

`watch LABEL: BODY meets BODY` fires when the two bodies hold one place. On one axis the meeting is a crossing of
their places. A police car at rest accelerates at 3 m/s² after a speeder that moves at 30 m/s.

<!-- include: 04_chase.scene -->
```scene
```

Quoted names let a body's name hold a space: `"Police car"`. A quoted name and a bare name are one name, so
`"Police car".x` reads the car's place.

<!-- run: run 04_chase.scene -->
```console
```

By hand, ½ × 3 m/s² × t² = 30 m/s × t gives t = 20 s and a place of 600 m. The windows hold both: 20.01 s (19.99 to 20.03) and 599.7 m (598.5 to 600.9).

## The two stops

A program has one stop. It ends the run at a moment.

- `stop when LABEL` ends the run at the watch's moment, as the programs above do.
- `stop at TIME` ends the run at a time. The time has a unit.

A scene that only needs the state at a time stops there.

<!-- include: 04_stop_at_a_time.scene -->
```scene
```

<!-- run: run 04_stop_at_a_time.scene -->
```console
```

A run with no watch prints no watch line. The two questions are the height at 1 s and the velocity at 2 s, and 2 s is
the stop itself, so the question reads the last state.

## Asking at each occurrence

A watch can fire more than once. A ball thrown up passes 5 m twice: going up and coming down. `Ball.v.x at each five`
is the list of the velocities at each firing, and `five[1].time` is the moment of the first.

<!-- include: 04_crossing_twice.scene -->
```scene
```

<!-- run: run 04_crossing_twice.scene -->
```console
```

The list has two entries: +10.87 m/s going up and −10.85 m/s coming down. By hand, v = ±sqrt(14.7² − 2 × 9.82022 × 5 m) =
±10.86 m/s. The index counts from 1.

## The command that asks

`world_next.py ask FILE EXPRESSION` runs the program once and answers one expression, as an `ask` line of the program
would. The expression may use every name the program declares.

<!-- run: ask 04_top_of_a_throw.scene "Ball.x at 1 s" -->
```console
```

`--each` reads expressions one a line from the standard input and answers them all on the same run.

<!-- run: ask 04_top_of_a_throw.scene --each | Ball.x at 1 s ; Ball.v.x at 1 s ; Ball.x at stalled -->
```console
```

A blank line and a line that starts with `#` are skipped.

## The errors the questions meet

A question the run cannot answer is E802, reported at the question's span, and the other answers stand. The moment of
this question lies past the stop.

<!-- include: 04_error_past_the_stop.scene -->
```scene
```

<!-- run: run 04_error_past_the_stop.scene -->
```console
```

The watch's line prints, then the error. The exit status of the run is 1. The fix is to stop later or to ask earlier.

A watch that never fires gives E802 for each question about its moment.

<!-- include: 04_error_never_fires.scene -->
```scene
```

<!-- run: run 04_error_never_fires.scene -->
```console
```

A label is followed by a colon.

<!-- include: 04_error_label_colon.scene -->
```scene
```

<!-- run: check 04_error_label_colon.scene -->
```console
```

A target has its reading's unit.

<!-- include: 04_error_target_time.scene -->
```scene
```

<!-- run: check 04_error_target_time.scene -->
```console
```

A program has one stop.

<!-- include: 04_error_two_stops.scene -->
```scene
```

<!-- run: check 04_error_two_stops.scene -->
```console
```

The words `when`, `where`, `at`, `max` and the other keywords of the language are not names. A label or an ask
named like a keyword stops the parser.

<!-- include: 04_error_keyword_name.scene -->
```scene
```

<!-- run: check 04_error_keyword_name.scene -->
```console
```

The error points at the keyword. A different label, such as `arrival`, removes it.

## Exercises

1. For the 45 degree launch, find the height and distance of the top and the range. Use two watches.
2. For the ball thrown up at 14.7 m/s, find the moments when it passes 10 m.

<!-- include: 04_exercise_1_answer.scene -->
```scene
```

<!-- run: run 04_exercise_1_answer.scene -->
```console
```

The top's height is v_y²/2g = (14.142)² / (2 × 9.82022) = 10.18 m, and the distance to the top is half the range.

<!-- include: 04_exercise_2_answer.scene -->
```scene
```

<!-- run: run 04_exercise_2_answer.scene -->
```console
```

By hand, 14.7 t − ½ × 9.82022 t² = 10 gives t = 1.044 s and 1.951 s.
