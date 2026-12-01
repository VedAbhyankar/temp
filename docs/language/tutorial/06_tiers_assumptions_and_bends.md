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
```

<!-- run: check 06_error_tier_too_low.scene -->
```console
```

Both errors cite the assumption behind the tier, A1.14: the scene has one axis, two or three. A scene of two axes needs
Tier 1, and so does a vector built by `polar`. The fix is `tier 1`, which every program of chapters 2 to 5 that uses
two axes states.

A stated tier above the one needed is accepted. A program with no tier line stands on the tier it needs, and the
record says so.

<!-- include: 06_defaults_only.scene -->
```scene
```

<!-- run: explain 06_defaults_only.scene -->
```console
```

The last line reads: the program states no tier, and the constructs it holds need Tier 0.

## Assumptions

An assumption is a statement the engine relies on, with an id: A0.17 is "time steps forward", A1.14 is "a scene has one
axis, two or three", A5.7 is the integrator the Scene starts with. Each tier's notes list its assumptions, and the
language cites an id wherever a rule rests on one.

The assumptions a program may bend are listed by `bends`.

<!-- run: bends ::first 4 -->
```console
```

`bends ID` prints one at length: what our universe holds, the values a bend may take, the form it is written in, and
what the bent universe does.

<!-- run: bends A0.17 ::first 5 -->
```console
```

## Defaults

A program states what it needs, and the compiler fills every other choice from a table of defaults. Each default is
recorded: the construct, the value, and the assumption that licenses it. `check` lists them under "defaults", and
`explain` lists them under "Left to the language".

<!-- run: check 06_defaults_only.scene -->
```console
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
```

`model error "LABEL" VALUE by BASIS from "SOURCE"` states the term. Here the omitted term is 2 g h / R = 2 × 9.82022 m/s² ×
20 m / 6.357 × 10⁶ m = 6.17 × 10⁻⁵ m/s², and the line gives it with its own range. The run's answer for the drop is
the one of chapter 1, and the line is part of the record that `explain` reads back.

<!-- run: explain 06_drop_with_model_error.scene ::first 11 -->
```console
```

## Bending an assumption

A `bend` line sets an assumption to a value other than ours. The scene runs in the universe where that assumption fails,
and the result shows why ours holds.

A0.17 says time steps forward. The program below throws a ball up at 14.7 m/s and runs the world forward for 1.5 s.

<!-- include: 06_throw_forward.scene -->
```scene
```

<!-- run: run 06_throw_forward.scene -->
```console
```

At 1.5 s the ball is at 11.0096 m, moving at −0.03 m/s, just past its top. The next program starts from exactly that state
and runs the same world with `bend A0.17 backward`: the step is −0.001 s, and the run stops at −1.5 s. The ball should return to
the ground where it started.

<!-- include: 06_throw_backward.scene -->
```scene
```

<!-- run: run 06_throw_backward.scene -->
```console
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
```

<!-- run: check 06_error_bend_not_one.scene -->
```console
```

A bend takes the values its assumption allows. A0.17 takes a word, and any other word is E504.

<!-- include: 06_error_bend_value.scene -->
```scene
```

<!-- run: check 06_error_bend_value.scene -->
```console
```

`explain CODE` prints a code's page, with a refused program beside the message it gets.

<!-- run: explain E503 ::first 4 -->
```console
```

## Exercises

1. Start a ball at rest 8 m above the ground on the Moon and run the world backward for 4 s. How low does it get?
2. Write the defaults of the cart of `06_defaults_only.scene` as statements, and check that the explanation shortens.

<!-- include: 06_exercise_1_answer.scene -->
```scene
```

<!-- run: run 06_exercise_1_answer.scene -->
```console
```

By hand, 8 m − ½ × 1.624 m/s² × (4 s)² = −4.99 m, inside the range. A ball at rest running backward falls as it does
forward, since the acceleration acts the same way in both directions of time.

<!-- include: 06_exercise_2_answer.scene -->
```scene
```

<!-- run: explain 06_exercise_2_answer.scene -->
```console
```

The planet's default is the one left over: the scene still has no planet, and the explanation lists it.
