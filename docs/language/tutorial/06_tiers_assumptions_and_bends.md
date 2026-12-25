# 6. Tiers, assumptions, defaults and bends

The engine's physics is built in tiers, one law at a time. Every law rests on assumptions, and the language names
them. A program states the tier it stands on. The compiler reports each choice that it made where the program states nothing. A program can bend an assumption to run the world where the assumption fails. This chapter covers the four.

## What a tier is

A tier is one step of the ladder of physics. Tier 0 is kinematics along one axis. Tier 1 adds vectors. Tier 2 adds mass and force. The ladder continues from there. A construct belongs to the tier that introduces it. The tier
a program needs is the latest tier among its constructs, and the checker refuses a program that states a lower tier, at each
construct above it.

<!-- include: 06_error_tier_too_low.scene -->
```scene
scene "A polar vector on Tier 0"

tier 0

axes 2
step 0.001 s

body Ball
  place (0.0, 0.0) m
  velocity polar(20 m/s, 45 deg)

stop at 1 s
```

<!-- run: stage check 06_error_tier_too_low.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/06_error_tier_too_low.scene
tests/language/tutorial/06_error_tier_too_low.scene:5:6-6: error E502: this scene stands on Tier 0, and axes 2 needs Tier 1 (A1.14) (rule 6.1.1).
  help: write tier 1, or leave axes 2 out.
tests/language/tutorial/06_error_tier_too_low.scene:10:12-32: error E502: this scene stands on Tier 0, and polar(20 m/s, 45 deg) needs Tier 1 (A1.14) (rule 6.1.1).
  help: write tier 1, or leave polar(20 m/s, 45 deg) out.
tests/language/tutorial/06_error_tier_too_low.scene: 2 errors.
```

Both errors cite the assumption behind the tier, A1.14: the scene has one axis, two or three. A scene of two axes needs
Tier 1, and so does a vector built by `polar`. The fix is `tier 1`, which every program of chapters 2 to 5 that uses
two axes states.

A stated tier above the one needed is accepted. A program with no tier line stands on the tier it needs, and the
record notes it.

<!-- include: 06_defaults_only.scene -->
```scene
scene "A scene with only what it needs to say"

axes 1

body Cart
  place 0.0 m
  velocity 2.0 m/s

stop at 3 s
```

<!-- run: build --no-write 06_defaults_only.scene -->
```console
$ python tools/world.py build --no-write tests/language/tutorial/06_defaults_only.scene
file   tests/language/tutorial/06_defaults_only.scene
built  checked, not written
```

The line `tier` reads `- (needs 0)`: the program states no tier, and its constructs need Tier 0.

## Assumptions

An assumption is a statement that the engine relies on. Each has an id: A0.17 is "time steps forward", A1.14 is "a scene has one axis, two or three", A5.7 is the first integrator of the Scene. Each tier's notes list its assumptions, and the
language cites an id wherever a rule rests on one.

The assumptions registry, `physics/assumptions/`, lists each assumption. An assumption that a program may bend has a `bend` entry: the values a bend may take and the form it is written in. A0.17 is an example. In our universe, a step is a positive time. A bend of A0.17 takes `forward` or `backward`.

## Defaults

A program states what it needs, and the compiler fills every other choice from a table of defaults. Each default is
recorded: the construct, the value, and the assumption that licenses it. `build` lists them under `defaults`.
`lint` reports each one as a `default` finding.

<!-- run: lint 06_defaults_only.scene -->
```console
$ python tools/world.py lint tests/language/tutorial/06_defaults_only.scene
where                                           kind     finding
tests/language/tutorial/06_defaults_only.scene  default  integrator explicit euler: the Scene's default (A5.7)
tests/language/tutorial/06_defaults_only.scene  default  planet none: the Scene's default (A5.27)
tests/language/tutorial/06_defaults_only.scene  default  step 0.01: the Scene's default (A0.15)
```

The scene states no step, no integrator and no planet. The record says what each came to: the step of 0.01 s (A0.15),
the explicit Euler integrator (A5.7), and no planet (A5.27), so each body moves by its own acceleration. Stating a
choice replaces its default: the second exercise writes the integrator out.

A default is a choice the author may not have meant. The record puts it where a reader can see it.

## The model error

A program that stands on a planet carries one more line in the programs of `tests/language/corpus`, the model error.
The Earth's pull falls as the square of the distance from its centre, and the scene treats it as one number near the
surface. The model error records what that costs: the first term the model leaves out, with its range.

<!-- include: 06_drop_with_model_error.scene -->
```scene
scene "A ball dropped from 20 m, with its model error"

tier 0

axes 2
step 0.001 s
planet earth

model error "the uniform field over the drop" 6.16556885098684e-05 m/s^2 +- 3.712330871310718e-13 m/s^2 by "first omitted term" from "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)"

body Ball
  place (0.0, 20.0) m
  velocity (0.0, 0.0) m/s
  mass 1.0 kg

watch w1: Ball.y reaches 0.0 m

stop when w1
```

`model error "LABEL" VALUE by BASIS from "SOURCE"` states the term. Here the omitted term is 2 g h / R = 2 × 9.82022 m/s² × 20 m / 6.371 × 10⁶ m = 6.17 × 10⁻⁵ m/s². The line gives it with its own range. The run's answer for the drop is
the one of chapter 1, and the model error is part of the form.

<!-- run: build --no-write 06_drop_with_model_error.scene -->
```console
$ python tools/world.py build --no-write tests/language/tutorial/06_drop_with_model_error.scene
file   tests/language/tutorial/06_drop_with_model_error.scene
built  checked, not written
```

## Bending an assumption

A `bend` line sets an assumption to a value other than ours. The scene runs in the universe where that assumption fails,
and the result shows why ours holds.

A0.17 says time steps forward. The program below throws a ball up at 14.7 m/s and runs the world forward for 1.5 s.

<!-- include: 06_throw_forward.scene -->
```scene
scene "A ball thrown up, run forward for 1.5 s"

tier 0

axes 1
step 0.001 s
# A given acceleration (A0.14): one axis holds no planet's pull (A2.17).
kinematics on

body Ball
  place 0.0 m
  velocity 14.7 m/s
  acceleration -surface_pull(earth)

stop at 1.5 s

ask height = Ball.x at 1.5 s
ask velocity = Ball.v.x at 1.5 s
```

<!-- run: run 06_throw_forward.scene -->
```console
$ python tools/world.py run tests/language/tutorial/06_throw_forward.scene
program  06_throw_forward.scene
stop     stop at 1.5 s

answer    value            low          high         label
height    11.010 m         11.002       11.017       proven
velocity  -0.03033503 m/s  -0.03033512  -0.03033494  proven
```

At 1.5 s the ball is at 11.0096 m, moving at −0.03 m/s, a short time after its top. The next program starts from exactly that state
and runs the same world with `bend A0.17 backward`: the step is −0.001 s, and the run stops at −1.5 s. The ball should return to
the ground where it started.

<!-- include: 06_throw_backward.scene -->
```scene
scene "The same ball run backward from where it ended"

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

ask lowest = Ball.x min
ask fastest = Ball.v.x max
```

<!-- run: run 06_throw_backward.scene -->
```console
$ python tools/world.py run tests/language/tutorial/06_throw_backward.scene
program  06_throw_backward.scene
stop     stop at -1.5 s

answer   value            low          high         label
lowest   0.015 m          0.007        0.022        proven
fastest  14.70000000 m/s  14.69999991  14.70000009  proven
```

The ball's greatest speed in the backward run, 14.7 m/s, is the speed it was thrown with. Its lowest height is
0.0147 m, with a range of 0.0074 m to 0.0221 m, and the forward start was 0.0 m. The round trip misses the start by a
centimetre and a half. The page of the bend gives the cause. The Euler step that runs forward does not run back to its start. The round trip misses by twice the truncation of the forward step. The equations of motion are the same for a
negative step, so nothing in them points the arrow of time, and the integrator's error is what does.

A backward run takes a scene of one axis, with bodies without mass and no watch. The questions of the run above are
its extremes, `min` and `max`.

The program that bends an assumption is a different universe with its own answers. The compiler runs it as it runs
ours, with the same ranges, and the label proven applies to the bent world.

## The refusals

A bend names an assumption the language knows. A made-up id is E503.

<!-- include: 06_error_bend_not_one.scene -->
```scene
scene "A bend that is not one"

tier 0

bend A99.1 on

axes 1

body Ball
  place 0.0 m

stop at 1 s
```

<!-- run: stage check 06_error_bend_not_one.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/06_error_bend_not_one.scene
tests/language/tutorial/06_error_bend_not_one.scene:5:6-10: error E503: A99.1 is no assumption a scene may bend (rule 6.5.2).
  help: the bendable assumptions are A0.2, A0.8, A0.17, A0.44, A1.3, A1.5, ...; physics/assumptions/ lists each with its statement and its value.
tests/language/tutorial/06_error_bend_not_one.scene: 1 errors.
```

A bend takes the values its assumption allows. A0.17 takes a word, and any other word is E504.

<!-- include: 06_error_bend_value.scene -->
```scene
scene "A bend with a value it cannot take"

tier 0

bend A0.17 sideways

axes 1

body Ball
  place 0.0 m

stop at 1 s
```

<!-- run: stage check 06_error_bend_value.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/06_error_bend_value.scene
tests/language/tutorial/06_error_bend_value.scene:5:12-19: error E504: the bend of A0.17 takes a word, one of forward or backward; found a word, sideways (rule 6.5.2).
  help: write A0.17's value as a word, one of forward or backward.
tests/language/tutorial/06_error_bend_value.scene: 1 errors.
```

## Exercises

1. Start a ball at rest 8 m above the ground on the Moon and run the world backward for 4 s. How low does it get?
2. Write the defaults of the cart of `06_defaults_only.scene` as statements, and check that the explanation shortens.

<!-- include: 06_exercise_1_answer.scene -->
```scene
scene "Exercise 1: a ball thrown up on the Moon, run backward"

tier 0

bend A0.17 backward

axes 1
step -0.001 s
# A given acceleration (A0.14): one axis holds no planet's pull (A2.17).
kinematics on

body Ball
  place 8.0 m
  velocity 0.0 m/s
  acceleration -surface_pull(moon)

stop at -4 s

ask lowest = Ball.x min
```

<!-- run: run 06_exercise_1_answer.scene -->
```console
$ python tools/world.py run tests/language/tutorial/06_exercise_1_answer.scene
program  06_exercise_1_answer.scene
stop     stop at -4 s

answer  value     low     high    label
lowest  -4.991 m  -4.994  -4.987  proven
```

By hand, 8 m − ½ × 1.624 m/s² × (4 s)² = −4.99 m, inside the range. A ball at rest running backward falls as it does
forward, since the acceleration acts the same way in both directions of time.

<!-- include: 06_exercise_2_answer.scene -->
```scene
scene "Exercise 2: the same cart with its defaults written out"

tier 0

axes 1
step 0.01 s
integrator explicit_euler

body Cart
  place 0.0 m
  velocity 2.0 m/s

stop at 3 s
```

<!-- run: build --no-write 06_exercise_2_answer.scene -->
```console
$ python tools/world.py build --no-write tests/language/tutorial/06_exercise_2_answer.scene
file   tests/language/tutorial/06_exercise_2_answer.scene
built  checked, not written
```

The planet's default is the one left over: the scene still has no planet, and the explanation lists it.
