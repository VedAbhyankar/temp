# 6. Tiers, assumptions, defaults and bends

The engine's physics is built in tiers, one law at a time. Every law rests on assumptions, and the language names
them. A program states the tier it stands on, the compiler reports every choice it made where the program was silent,
and a program may bend an assumption to run the world where it fails. This chapter covers the four.

## What a tier is

A tier is one step of the ladder of physics: Tier 0 is kinematics along one axis, Tier 1 adds vectors, Tier 2 adds
mass and force, and the ladder climbs on from there. A construct belongs to the tier that introduces it. The tier
a program needs is the latest tier among its constructs, and a program that states a lower tier is refused at each
construct above it.

<!-- include: 06_error_tier_too_low.scene -->
```scene
language 1
scene "A polar vector on Tier 0"

tier 0

axes 2
step 0.001 s

body Ball
  x (0.0, 0.0) m
  v polar(20 m/s, 45 deg)

stop at 1 s
```

<!-- run: check 06_error_tier_too_low.scene -->
```console
$ python tools/world.py check tests/language/tutorial/06_error_tier_too_low.scene
tests/language/tutorial/06_error_tier_too_low.scene:6:6-6: error E502: this scene stands on Tier 0, and axes 2 needs Tier 1 (A1.14).
  help: write tier 1, or leave axes 2 out.
tests/language/tutorial/06_error_tier_too_low.scene:11:5-25: error E502: this scene stands on Tier 0, and polar(20 m/s, 45 deg) needs Tier 1 (A1.14).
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
language 1
scene "A scene with only what it needs to say"

axes 1

body Cart
  x 0.0 m
  v 2.0 m/s

stop at 3 s
```

<!-- run: explain 06_defaults_only.scene -->
```console
$ python tools/world.py explain tests/language/tutorial/06_defaults_only.scene
06_defaults_only.scene, written in language 1.
  line 2   The scene is called "A scene with only what it needs to say".
  line 4   The scene's number of axes is 1.
  line 6   A body named Cart.
  line 7   Cart starts at 0.0 m, exact.
  line 8   Cart moves at 2.0 m/s, exact.
  line 10  The run stops at 3 s.
Left to the language:
  integrator explicit_euler, the Scene's default (A5.7).
  planet none, the Scene's default (A5.27).
  step 0.01 s, the Scene's default (A0.15).
The scene stands on Tier 0, which the constructs it holds need; the program states no tier.
```

The last line reads: the program states no tier, and the constructs it holds need Tier 0.

## Assumptions

An assumption is a statement the engine relies on, with an id: A0.17 is "time steps forward", A1.14 is "a scene has one
axis, two or three", A5.7 is the integrator the Scene starts with. Each tier's notes list its assumptions, and the
language cites an id wherever a rule rests on one.

The assumptions a program may bend are listed by `bends`, one row each. The first four rows are quoted here.

<!-- run: bends ::first 4 -->
```console
$ python tools/world.py bends
A11.3  tier 11a  The exponent of Coulomb's law  (ours: two charges push or pull with k q1 q2 / r², the inverse square)
A11.81  tier 11a  Like charges repel  (ours: like charges push apart and unlike pull together)
A11.6  tier 11a  The magnetic force at right angles to v  (ours: the magnetic force q v × B is at right angles to v, and does no work)
A11.1  tier 11a  No step changes a charge  (ours: no step changes a body's charge: charge is conserved)
```

`bends ID` prints one at length: what our universe holds, the values a bend may take, the form it is written in, and
what the bent universe does.

<!-- run: bends A0.17 ::first 5 -->
```console
$ python tools/world.py bends A0.17
A0.17, Tier 0: Time steps forward.
  ours: time steps forward: a step is surely a positive time.
  a bend may take: forward (ours) or backward.
  written: bend A0.17 WORD (forward, backward) (E504).
  meaning: The equations of kinematics are the same for a negative step, so nothing in them points the arrow of time; the Euler step that runs forward does not run back to where it began, and the round trip misses by twice the forward step's truncation. A backward run takes bodies of one axis with no mass, and no watch.
```

## Defaults

A program states what it needs, and the compiler fills every other choice from a table of defaults. Each default is
recorded: the construct, the value, and the assumption that licenses it. `check` lists them under "defaults", and
`explain` lists them under "Left to the language".

<!-- run: check 06_defaults_only.scene -->
```console
$ python tools/world.py check tests/language/tutorial/06_defaults_only.scene
tests/language/tutorial/06_defaults_only.scene: language 1, 0 errors.
  tier 0, not stated; the constructs need tier 0.
  axes 1; 2 calls: phase 3, 1; phase 6, 1.
  watches: none.
  defaults:
    integrator explicit_euler, the Scene's default (A5.7)
    planet none, the Scene's default (A5.27)
    step 0.01 s, the Scene's default (A0.15)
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
language 1
scene "A ball dropped from 20 m, with its model error"

tier 0

axes 2
step 0.001 s
planet earth

model error "the uniform field over the drop" 6.16556885098684e-05 m/s^2 +- 3.712330871310718e-13 m/s^2 by "first omitted term" from "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)"

body Ball
  x (0.0, 20.0) m
  v (0.0, 0.0) m/s
  mass 1.0 kg

watch w1: Ball.y reaches 0.0 m

stop when w1
```

`model error "LABEL" VALUE by BASIS from "SOURCE"` states the term. Here the omitted term is 2 g h / R = 2 × 9.82022 m/s² ×
20 m / 6.371 × 10⁶ m = 6.17 × 10⁻⁵ m/s², and the line gives it with its own range. The run's answer for the drop is
the one of chapter 1, and the line is part of the record that `explain` reads back.

<!-- run: explain 06_drop_with_model_error.scene ::first 11 -->
```console
$ python tools/world.py explain tests/language/tutorial/06_drop_with_model_error.scene
06_drop_with_model_error.scene, written in language 1.
  line 2   The scene is called "A ball dropped from 20 m, with its model error".
  line 4   The scene stands on Tier 0.
  line 6   The scene's number of axes is 2.
  line 7   Each step advances the time by 0.001 s, exact.
  line 8   The scene stands on earth.
  line 10  The model error of "the uniform field over the drop" is 6.16556885098684e-05 m/s^2 +- 3.712330871310718e-13 m/s^2, by "first omitted term" from "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)".
  line 12  A body named Ball.
  line 13  Ball starts at (0.0, 20.0) m.
  line 14  Ball moves at (0.0, 0.0) m/s.
  line 15  Ball's mass is 1.0 kg, exact.
```

## Bending an assumption

A `bend` line sets an assumption to a value other than ours. The scene runs in the universe where that assumption fails,
and the result shows why ours holds.

A0.17 says time steps forward. The program below throws a ball up at 14.7 m/s and runs the world forward for 1.5 s.

<!-- include: 06_throw_forward.scene -->
```scene
language 1
scene "A ball thrown up, run forward for 1.5 s"

tier 0

axes 1
step 0.001 s

body Ball
  x 0.0 m
  v 14.7 m/s
  a -surface_pull(earth)

stop at 1.5 s

ask height = Ball.x at 1.5 s
ask velocity = Ball.v.x at 1.5 s
```

<!-- run: run 06_throw_forward.scene -->
```console
$ python tools/world.py run tests/language/tutorial/06_throw_forward.scene
06_throw_forward.scene: run to stop at 1.5 s.
  height = 11.009613896895736 m (11.002248662860195 to 11.016979130931277), proven.
  velocity = -0.0303350274908828 m/s (-0.030335116184473126 to -0.030334938797292474), proven.
```

At 1.5 s the ball is at 11.0096 m, moving at −0.03 m/s, just past its top. The next program starts from exactly that state
and runs the same world with `bend A0.17 backward`: the step is −0.001 s, and the run stops at −1.5 s. The ball should return to
the ground where it started.

<!-- include: 06_throw_backward.scene -->
```scene
language 1
scene "The same ball run backward from where it ended"

tier 0

bend A0.17 backward

axes 1
step -0.001 s

body Ball
  x 11.009613896895736 m
  v -0.0303350274908828 m/s
  a -surface_pull(earth)

stop at -1.5 s

ask lowest = Ball.x min
ask fastest = Ball.v.x max
```

<!-- run: run 06_throw_backward.scene -->
```console
$ python tools/world.py run tests/language/tutorial/06_throw_backward.scene
06_throw_backward.scene: run to stop at -1.5 s.
  lowest = 0.014725424915815343 m (0.0073651009925352861 to 0.022085748839095399), proven.
  fastest = 14.7 m/s (14.69999991130641 to 14.700000088693588), proven.
```

The ball's greatest speed in the backward run, 14.7 m/s, is the speed it was thrown with. Its lowest height is
0.0147 m, with a range of 0.0074 m to 0.0221 m, and the forward start was 0.0 m. The round trip misses the start by a
centimetre and a half. The bend's page gives the cause: the Euler step that runs forward does not run back to where
it began, and the round trip misses by twice the forward step's truncation. The equations of motion are the same for a
negative step, so nothing in them points the arrow of time, and the integrator's error is what does.

A backward run takes a scene of one axis, with bodies without mass and no watch. The questions of the run above are
its extremes, `min` and `max`.

The program that bends an assumption is a different universe with its own answers. The compiler runs it as it runs
ours, with the same ranges, and the label proven applies to the bent world.

## The refusals

A bend names an assumption the language knows. A made-up id is E503.

<!-- include: 06_error_bend_not_one.scene -->
```scene
language 1
scene "A bend that is not one"

tier 0

bend A99.1 on

axes 1

body Ball
  x 0.0 m

stop at 1 s
```

<!-- run: check 06_error_bend_not_one.scene -->
```console
$ python tools/world.py check tests/language/tutorial/06_error_bend_not_one.scene
tests/language/tutorial/06_error_bend_not_one.scene:6:6-10: error E503: A99.1 is no assumption a scene may bend.
  help: the bendable assumptions are A0.2, A0.8, A0.17, A0.44, A1.3, A1.5, ...; python tools/world.py bends lists each with its statement and its value.
tests/language/tutorial/06_error_bend_not_one.scene: 1 errors.
```

A bend takes the values its assumption allows. A0.17 takes a word, and any other word is E504.

<!-- include: 06_error_bend_value.scene -->
```scene
language 1
scene "A bend with a value it cannot take"

tier 0

bend A0.17 sideways

axes 1

body Ball
  x 0.0 m

stop at 1 s
```

<!-- run: check 06_error_bend_value.scene -->
```console
$ python tools/world.py check tests/language/tutorial/06_error_bend_value.scene
tests/language/tutorial/06_error_bend_value.scene:6:12-19: error E504: the bend of A0.17 takes a word, one of forward or backward; found a word, sideways.
  help: write A0.17's value as a word, one of forward or backward.
tests/language/tutorial/06_error_bend_value.scene: 1 errors.
```

`explain CODE` prints a code's page, with a refused program beside the message it gets.

<!-- run: explain E503 -->
```console
$ python tools/world.py explain E503
E503, tiers, rule S33.
  message: the id written is no assumption a scene may bend.
  help: the bendable ids, `world.py bends`
Refused, E503_unknown_bend.scene:
  language 1
  scene "Example"
  bend A99.1 on
It prints:
  E503_unknown_bend.scene:3:6-10: error E503: A99.1 is no assumption a scene may bend.
    help: the bendable assumptions are A0.2, A0.8, A0.17, A0.44, A1.3, A1.5, ...; python tools/world.py bends lists
    each with its statement and its value.
```

## Exercises

1. Start a ball at rest 8 m above the ground on the Moon and run the world backward for 4 s. How low does it get?
2. Write the defaults of the cart of `06_defaults_only.scene` as statements, and check that the explanation shortens.

<!-- include: 06_exercise_1_answer.scene -->
```scene
language 1
scene "Exercise 1: a ball thrown up on the Moon, run backward"

tier 0

bend A0.17 backward

axes 1
step -0.001 s

body Ball
  x 8.0 m
  v 0.0 m/s
  a -surface_pull(moon)

stop at -4 s

ask lowest = Ball.x min
```

<!-- run: run 06_exercise_1_answer.scene -->
```console
$ python tools/world.py run tests/language/tutorial/06_exercise_1_answer.scene
06_exercise_1_answer.scene: run to stop at -4 s.
  lowest = -4.990503339149959 m (-4.993751759866832 to -4.9872549184330862), proven.
```

By hand, 8 m − ½ × 1.624 m/s² × (4 s)² = −4.99 m, inside the range. A ball at rest running backward falls as it does
forward, since the acceleration acts the same way in both directions of time.

<!-- include: 06_exercise_2_answer.scene -->
```scene
language 1
scene "Exercise 2: the same cart with its defaults written out"

tier 0

axes 1
step 0.01 s
integrator explicit_euler

body Cart
  x 0.0 m
  v 2.0 m/s
  a 0.0 m/s^2

stop at 3 s
```

<!-- run: explain 06_exercise_2_answer.scene -->
```console
$ python tools/world.py explain tests/language/tutorial/06_exercise_2_answer.scene
06_exercise_2_answer.scene, written in language 1.
  line 2   The scene is called "Exercise 2: the same cart with its defaults written out".
  line 4   The scene stands on Tier 0.
  line 6   The scene's number of axes is 1.
  line 7   Each step advances the time by 0.01 s, exact.
  line 8   The bodies move by the explicit euler integrator.
  line 10  A body named Cart.
  line 11  Cart starts at 0.0 m, exact.
  line 12  Cart moves at 2.0 m/s, exact.
  line 13  Cart accelerates at 0.0 m/s^2, exact.
  line 15  The run stops at 3 s.
Left to the language:
  planet none, the Scene's default (A5.27).
The scene stands on Tier 0, as stated; each construct it holds needs Tier 0.
```

The planet's default is the one left over: the scene still has no planet, and the explanation lists it.
