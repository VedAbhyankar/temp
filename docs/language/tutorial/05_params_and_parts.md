# 5. Params and parts

A param is a named value with a stated range. A part is a file of statements that other programs include. The link
stage puts each part in place and checks it against `worlds/scene.lock`. This chapter uses one launch as a param and
then as a part.

## A param

`param NAME = VALUE in [LOW, HIGH]` declares a name, its value and its range. The program uses the value. The sandbox
shows the param as a control over the range.

<!-- include: 05_param_launch.scene -->
```scene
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

The param `elevation` replaces the number of degrees in the `polar` call.

<!-- run: run 05_param_launch.scene -->
```console
$ python tools/world.py run tests/language/tutorial/05_param_launch.scene
program  05_param_launch.scene
stop     stop when landing

watch    t         low                high               label
landing  2.8815 s  2.879999999999999  2.883000000000001  proven

answer  value                low                high               label
range   40.72935059634505 m  40.68692418946818  40.77177700322192  proven
```

Calculation by hand: v² sin 2θ / g = 400 m²/s² / 9.82022 m/s² = 40.73 m. This value is in the range of `range`.

The compiler refuses a value outside its range. The error is at the value.

<!-- include: 05_error_outside_range.scene -->
```scene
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

<!-- run: stage check 05_error_outside_range.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/05_error_outside_range.scene
tests/language/tutorial/05_error_outside_range.scene:5:19-24: error E731: elevation's value, 85 deg, lies outside its range, 10 deg to 80 deg.
  help: give a value within the range, or widen the range.
tests/language/tutorial/05_error_outside_range.scene: 1 errors.
```

## A part

A part file starts with `part "TITLE"`. It holds statements, but no `scene`, `tier`, `stop` or `include` (E202). Its
params are its arguments. The part below is `worlds/parts/launch.scene`.

```scene
part "A ball launched from the ground"

param speed = 20 m/s in [5 m/s, 40 m/s]
param elevation = 45 deg in [10 deg, 80 deg]

body Ball
  x (0.0, 0.0) m
  v polar(speed, elevation)
  a (0.0 m/s^2, -surface_pull(earth))
```

`include NAME with PARAM = VALUE, ...` puts the statements of the part in the program. Each binding sets the value of
one param of the part. A param with no binding keeps the value of the part. The compiler looks for `NAME.scene` in the
folder of the program, then in `worlds/parts/`.

<!-- include: 05_part_launch.scene -->
```scene
scene "A launch made from a part"

tier 1

include launch with elevation = 30 deg

axes 2
step 0.001 s

watch landing: Ball.y reaches 0.0 m

stop when landing

ask range = Ball.x at landing
```

`world.py pin` writes the SHA-256 hash of each part to `worlds/scene.lock`. The link stage compares the hash of the
part with the hash in the lock. A part that has changed is refused (E702). A part with no entry is refused (E705).
Run `world.py pin` after you change a part. `world.py link` shows the parts and the names after the link stage.

<!-- run: link 05_part_launch.scene -->
```console
$ python tools/world.py link tests/language/tutorial/05_part_launch.scene
parts  1
  worlds/parts/launch.scene  bfc922722d9a
names  5
  kind   name       at
  param  speed      launch.scene:3
  param  elevation  launch.scene:4
  body   Ball       launch.scene:6
  watch  landing    05_part_launch.scene:10
  ask    range      05_part_launch.scene:14
```

<!-- run: run 05_part_launch.scene -->
```console
$ python tools/world.py run tests/language/tutorial/05_part_launch.scene
program  05_part_launch.scene
stop     stop when landing

watch    t         low                 high                label
landing  2.0375 s  2.0359999999999996  2.0390000000000006  proven

answer  value                low                high                label
range   35.26455444210176 m  35.21259291787056  35.316515966332965  proven
```

Calculation by hand at 30 degrees: 400 m²/s² × sin 60° / 9.82022 m/s² = 35.27 m. This value is in the range.

## Exercises

1. Include the launch part with a speed of 30 m/s and an elevation of 60 degrees. Find the range.

The answer is the program `05_exercise_1_answer.scene`.

<!-- include: 05_exercise_1_answer.scene -->
```scene
scene "Exercise 1: the launch at 30 m/s and 60 deg"

tier 1

include launch with speed = 30 m/s, elevation = 60 deg

axes 2
step 0.001 s

watch landing: Ball.y reaches 0.0 m

stop when landing

ask range = Ball.x at landing
```

<!-- run: run 05_exercise_1_answer.scene -->
```console
$ python tools/world.py run tests/language/tutorial/05_exercise_1_answer.scene
program  05_exercise_1_answer.scene
stop     stop when landing

watch    t         low                high               label
landing  5.2925 s  5.290999999999999  5.294000000000002  proven

answer  value               low               high              label
range   79.3650000000026 m  79.3200000000023  79.4100000000029  proven
```

Calculation by hand: 900 m²/s² × sin 120° / 9.82022 m/s² = 79.37 m. This value is in the range.
