# 2. Quantities and units

Every number in a scene program is a quantity: a value, a unit and a range. The checker types each one and refuses a
sum of a length and a time, a mass in seconds or an angle with no unit before anything runs. This chapter covers how
a quantity is written, what its range means, and the refusals a newcomer meets.

## A number carries its unit

A unit follows its number after a space. The unit may be a prefixed form (`km`, `cm`, `g`) or a product with a slash
(`m/s`, `km/h`). The checker converts every quantity to SI exactly where the factor is rational, so a program may mix
units.

<!-- include: 02_units_mixed.scene -->
```scene
scene "Dropped from 0.02 km"

tier 0

axes 2
step 0.001 s
planet earth

body Ball
  place (0.0 m, 0.02 km)
  velocity (0.0, 0.0) m/s
  mass 1000 g

watch landing: Ball.y reaches 0.0 m

stop when landing
```

The height 0.02 km is 20 m, and the mass 1000 g is 1 kg.

<!-- run: run 02_units_mixed.scene -->
```console
$ python tools/world.py run tests/language/tutorial/02_units_mixed.scene
program  02_units_mixed.scene
stop     stop when landing

watch    t         low     high    label
landing  2.0185 s  2.0180  2.0190  proven
```

The window is the one chapter 1 printed for 20 m and 1 kg. A vector carries one unit after its closing bracket, and the
unit multiplies every component: `(36.0, 0.0) km/h` is two speeds in km/h.

A `let` names a quantity and keeps its type. The name stands wherever the quantity does.

<!-- include: 02_lets.scene -->
```scene
scene "Named values: a let holds a quantity"

tier 0

let height = 20.0 m
let half = height / 2

axes 2
step 0.001 s
planet earth

body Ball
  place (0.0 m, height)
  velocity (0.0, 0.0) m/s
  mass 1.0 kg

watch halfway: Ball.y reaches half
watch landing: Ball.y reaches 0.0 m

stop when landing

ask halfway_speed = Ball.v.y at halfway
```

`let half = height / 2` divides a length by the number 2 and gives a length. The watch `halfway` fires when the ball
has fallen to half its height.

<!-- run: run 02_lets.scene -->
```console
$ python tools/world.py run tests/language/tutorial/02_lets.scene
program  02_lets.scene
stop     stop when landing

watch    t         low     high    label
halfway  1.4275 s  1.4270  1.4280  proven
landing  2.0185 s  2.0180  2.0190  proven

answer         value        low      high     label
halfway_speed  -14.013 m/s  -14.023  -14.004  proven
```

## Exact values and ranges

A number written as `20.0 m` is exact: its range is the single value 20 m. The program below states the height as
`20.0 m` and names the unit beside the number in the vector.

<!-- include: 02_exact_height.scene -->
```scene
scene "Dropped from exactly 20 m"

tier 0

axes 2
step 0.001 s
planet earth

body Ball
  place (0.0 m, 20.0 m)
  velocity (0.0, 0.0) m/s
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing
```

<!-- run: run 02_exact_height.scene -->
```console
$ python tools/world.py run tests/language/tutorial/02_exact_height.scene
program  02_exact_height.scene
stop     stop when landing

watch    t         low     high    label
landing  2.0185 s  2.0180  2.0190  proven
```

The window is the one of chapter 1. A measurement is not exact, so a quantity may carry a range. There are three ways
to write one.

`+-` gives a radius: the value is `V`, and the range is `V - R` to `V + R`.

<!-- include: 02_ranged_height.scene -->
```scene
scene "Dropped from 20 m, known to half a metre"

tier 0

axes 2
step 0.001 s
planet earth

body Ball
  place (0.0 m, 20.0 m +- 0.5 m)
  velocity (0.0, 0.0) m/s
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing
```

<!-- run: run 02_ranged_height.scene -->
```console
$ python tools/world.py run tests/language/tutorial/02_ranged_height.scene
program  02_ranged_height.scene
stop     stop when landing

watch    t       low   high  label
landing  2.02 s  1.99  2.04  proven
```

The ball starts anywhere from 19.5 m to 20.5 m, and the answer holds every fall time that start allows. The window
of chapter 1, 2.018 s to 2.020 s, has grown to 1.992 s to 2.045 s.

`(quoted)` marks a number as a quoted measurement. Its range is half a unit in the last place written. The last place of 20 is the ones, so `20 m (quoted)` is 20 m ± 0.5 m.

<!-- include: 02_quoted_height.scene -->
```scene
scene "Dropped from 20 m, as it was quoted"

tier 0

axes 2
step 0.001 s
planet earth

body Ball
  place (0.0 m, 20 m (quoted))
  velocity (0.0, 0.0) m/s
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing
```

<!-- run: run 02_quoted_height.scene -->
```console
$ python tools/world.py run tests/language/tutorial/02_quoted_height.scene
program  02_quoted_height.scene
stop     stop when landing

watch    t       low   high  label
landing  2.02 s  1.99  2.04  proven
```

The window equals the one for `20.0 m +- 0.5 m`, and the two are the same range written two ways. A number written
`20.0 m (quoted)` would have a radius of 0.05 m.

The ends form `LOW to HIGH UNIT` writes the range by its two ends. A mass slot reads it.

<!-- include: 02_ends_mass.scene -->
```scene
scene "A mass known by its ends"

tier 0

axes 2
step 0.001 s
planet earth

body Ball
  place (0.0, 20.0) m
  velocity (0.0, 0.0) m/s
  mass 0.9 to 1.1 kg

watch landing: Ball.y reaches 0.0 m

stop when landing
```

<!-- run: run 02_ends_mass.scene -->
```console
$ python tools/world.py run tests/language/tutorial/02_ends_mass.scene
program  02_ends_mass.scene
stop     stop when landing

watch    t      low  high  label
landing  2.1 s  1.8  2.3   proven
```

`mass 0.9 to 1.1 kg` is the range 1.0 kg ± 0.1 kg. The window is as narrow as with an exact mass, 2.018 s to 2.020 s. A free fall does not depend on the mass. The engine adds a field's pull as an acceleration, so no mass divides out of a weight. Where inertia itself is bent (A2.21) the force path is taken and the mass range widens the window.

Write the lower end first. The checker refuses a range with its ends the wrong way round.

<!-- include: 02_error_ends_backwards.scene -->
```scene
scene "The ends written backwards"

tier 0

axes 2
step 0.001 s
planet earth

body Ball
  place (0.0, 20.0) m
  velocity (0.0, 0.0) m/s
  mass 1.1 to 0.9 kg

watch landing: Ball.y reaches 0.0 m

stop when landing
```

<!-- run: stage check 02_error_ends_backwards.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/02_error_ends_backwards.scene
tests/language/tutorial/02_error_ends_backwards.scene:12:8-20: error E427: the ends of mass are written backwards: 1.1 is above 0.9 (rule 5.6)
  help: the lower end first, then the upper: LOW to HIGH UNIT, with LOW at most HIGH
tests/language/tutorial/02_error_ends_backwards.scene: 1 errors.
```

## The ends form in a vector

A component of a vector takes the ends form, as a scalar does. The program below gives the ball's height as a vector
whose second component lies between 19.5 m and 20.5 m. The unit after the closing parenthesis applies to both
components, as it does to any vector.

<!-- include: 02_ends_in_a_vector.scene -->
```scene
scene "The ends form inside a vector"

tier 0

axes 2
step 0.001 s
planet earth

body Ball
  place (0.0 m, 19.5 to 20.5 m)
  velocity (0.0, 0.0) m/s
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing
```

Run to its stop, the landing is a range of the two ends.

<!-- run: run 02_ends_in_a_vector.scene -->
```console
$ python tools/world.py run tests/language/tutorial/02_ends_in_a_vector.scene
program  02_ends_in_a_vector.scene
stop     stop when landing

watch    t       low   high  label
landing  2.02 s  1.99  2.04  proven
```

## Angles

An angle is a quantity of its own kind. The units are `deg` (also spelled `degrees`) and `rad`, and the checker
tracks the angle apart from a plain number: a radian is not the number 1.

`polar(20 m/s, 45 deg)` builds a velocity vector from a length and a direction. The two programs below launch a ball
at the same angle, once in degrees and once in radians.

The constant `pi` is a number. Write it without parentheses. Its value is binary64 `math.pi` with half a unit in the
last place on each side, so its range holds pi. A unit follows a number only, so write `pi * 0.25 rad` for a
quarter turn of a half circle, and `pi * 1 rad/s` for an angular speed.

<!-- include: 02_angle_degrees.scene -->
```scene
scene "Thrown at 45 degrees"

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

ask range = Ball.x at landing
```

<!-- run: run 02_angle_degrees.scene -->
```console
$ python tools/world.py run tests/language/tutorial/02_angle_degrees.scene
program  02_angle_degrees.scene
stop     stop when landing

watch    t         low     high    label
landing  2.8805 s  2.8800  2.8810  proven

answer  value    low    high   label
range   40.73 m  40.72  40.74  proven
```

<!-- include: 02_angle_radians.scene -->
```scene
scene "Thrown at pi/4 rad, a quarter of pi"

tier 1

axes 2
step 0.001 s
planet earth

body Ball
  place (0.0, 0.0) m
  velocity polar(20 m/s, pi * 0.25 rad)
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing

ask range = Ball.x at landing
```

<!-- run: run 02_angle_radians.scene -->
```console
$ python tools/world.py run tests/language/tutorial/02_angle_radians.scene
program  02_angle_radians.scene
stop     stop when landing

watch    t         low     high    label
landing  2.8805 s  2.8800  2.8810  proven

answer  value    low    high   label
range   40.73 m  40.72  40.74  proven
```

The ranges agree to the last digit. The program is in Tier 1 because a launch needs two axes and a vector (chapter 6
explains tiers).

The checker refuses an angle with no unit.

<!-- include: 02_error_bare_angle.scene -->
```scene
scene "An angle with no unit"

tier 1

axes 2
step 0.001 s
planet earth

body Ball
  place (0.0, 0.0) m
  velocity polar(20 m/s, 45)
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing
```

<!-- run: stage check 02_error_bare_angle.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/02_error_bare_angle.scene
tests/language/tutorial/02_error_bare_angle.scene:11:26-27: error E405: polar takes an angle, and 45 is a number with no unit (rule 5.3)
  help: give polar an angle
tests/language/tutorial/02_error_bare_angle.scene: 1 errors.
```

## The refusals

The checker finds a unit mismatch before the run, at the span of the value. The ones below are the refusals a newcomer
meets most.

A mass in seconds is E401.

<!-- include: 02_error_mass_in_seconds.scene -->
```scene
scene "A ball with a mass in seconds"

tier 0

axes 2
step 0.001 s
planet earth

body Ball
  place (0.0 m, 20.0 m)
  velocity (0.0, 0.0) m/s
  mass 1.0 s

watch landing: Ball.y reaches 0.0 m

stop when landing
```

<!-- run: stage check 02_error_mass_in_seconds.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/02_error_mass_in_seconds.scene
tests/language/tutorial/02_error_mass_in_seconds.scene:12:8-12: error E401: a mass is in kg, and 1.0 s is a time (rule 5.5).
  help: write the mass in kilograms, such as 1.0 kg.
tests/language/tutorial/02_error_mass_in_seconds.scene: 1 errors.
```

The message names the slot (a mass), the unit it takes (kg), and the unit it was given. The `help` line gives a
rewrite.

A number joined to its unit with no space is E106.

<!-- include: 02_error_no_space.scene -->
```scene
scene "A height with no space"
axes 2
tier 0
step 0.001 s
planet earth

body Ball
  mass 1.0 kg
  place (0.0 m, 20m)
  velocity (0.0, 0.0) m/s

watch landing: Ball.y reaches 0.0 m
stop when landing
```

<!-- run: stage check 02_error_no_space.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/02_error_no_space.scene
tests/language/tutorial/02_error_no_space.scene:9:17-19: error E106: "20m" joins a number to a letter (rule 3.5).
  help: put a space between the number and its unit: 20 m.
tests/language/tutorial/02_error_no_space.scene: 1 errors.
```

A sum of two different kinds is E409.

<!-- include: 02_error_sum.scene -->
```scene
scene "A sum of a length and a time"

tier 0

let height = 20.0 m + 1.0 s

axes 2
step 0.001 s
planet earth

body Ball
  place (0.0 m, height)
  velocity (0.0, 0.0) m/s
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing
```

<!-- run: stage check 02_error_sum.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/02_error_sum.scene
tests/language/tutorial/02_error_sum.scene:5:21-21: error E409: the two sides differ in type: m and s (rule 5.3)
  help: one type for both; / 1 rad where an angle is read as a number
tests/language/tutorial/02_error_sum.scene: 1 errors.
```

A range of the wrong kind is E402. The radius of a mass must be a mass.

<!-- include: 02_error_radius.scene -->
```scene
scene "A radius of the wrong kind"

tier 0

axes 2
step 0.001 s
planet earth

body Ball
  place (0.0 m, 20.0 m)
  velocity (0.0, 0.0) m/s
  mass 1.0 kg +- 0.5 m

watch landing: Ball.y reaches 0.0 m

stop when landing
```

<!-- run: stage check 02_error_radius.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/02_error_radius.scene
tests/language/tutorial/02_error_radius.scene:12:8-22: error E402: the radius is in m, and the value in kg (rule 5.5)
  help: the radius in the value's dimension
tests/language/tutorial/02_error_radius.scene: 1 errors.
```

A unit with a slash that reads two ways is E214. `kg/m s` could mean kg s / m or kg / (m s), so the language asks for
brackets.

<!-- include: 02_error_slash.scene -->
```scene
scene "A speed with an ambiguous unit"
axes 2
tier 0
step 0.001 s
planet earth

let u0 = 3 kg/m s

body Ball
  mass 1.0 kg
  place (0.0 m, 20.0 m)
  velocity (0.0, 0.0) m/s

watch landing: Ball.y reaches 0.0 m
stop when landing
```

<!-- run: stage check 02_error_slash.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/02_error_slash.scene
tests/language/tutorial/02_error_slash.scene:7:12-17: error E214: kg/m s reads two ways, kg s/m or kg/(m s) (rule 4.4).
  help: write kg/(m s), or kg s/m; a slash takes the one unit or the parenthesised product after it.
tests/language/tutorial/02_error_slash.scene: 1 errors.
```

A program with two faults reports both, in the order of their lines, and counts them.

<!-- include: 02_error_two_faults.scene -->
```scene
scene "Two faults in one program"

tier 0

axes 2
step 0.001 s
planet earth

body Ball
  place (0.0 m, 20.0 kg)
  velocity (0.0, 0.0) m/s
  mass 1.0 s

watch landing: Ball.y reaches 0.0 m

stop when landing
```

<!-- run: stage check 02_error_two_faults.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/02_error_two_faults.scene
tests/language/tutorial/02_error_two_faults.scene:10:9-24: error E403: the components of this vector differ in type (rule 5.3)
  help: one type for every component; / 1 rad where an angle is read as a number
tests/language/tutorial/02_error_two_faults.scene:12:8-12: error E401: a mass is in kg, and 1.0 s is a time (rule 5.5).
  help: write the mass in kilograms, such as 1.0 kg.
tests/language/tutorial/02_error_two_faults.scene: 2 errors.
```

The first error is E403: the vector `(0.0 m, 20.0 kg)` has a length and a mass for its components, and every
component of a vector has one type. `docs/language/reference/errors.md` lists each code with its message.

## Exercises

1. Write the 20 m drop with the height known to 2 cm, `20.0 m +- 2 cm`, and compare the window with the one for
   0.5 m.
2. Roll a ball off a 20 m cliff at 36 km/h and ask how far from the foot of the cliff it lands. A speed in km/h is a
   speed, and the checker converts it.
3. Write a height as the sum `0.02 km + 150 cm` in a `let`, and drop the ball from it.

The answers are `02_exercise_1_answer.scene`, `02_exercise_2_answer.scene` and `02_exercise_3_answer.scene`.

<!-- include: 02_exercise_1_answer.scene -->
```scene
scene "Exercise 1: dropped from 20 m known to 2 cm"

tier 0

axes 2
step 0.001 s
planet earth

body Ball
  place (0.0 m, 20.0 m +- 2 cm)
  velocity (0.0, 0.0) m/s
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing
```

<!-- run: run 02_exercise_1_answer.scene -->
```console
$ python tools/world.py run tests/language/tutorial/02_exercise_1_answer.scene
program  02_exercise_1_answer.scene
stop     stop when landing

watch    t        low    high   label
landing  2.019 s  2.017  2.020  proven
```

A radius of 2 cm gives a window of 2.017 s to 2.021 s, close to the exact one.

<!-- include: 02_exercise_2_answer.scene -->
```scene
scene "Exercise 2: a ball rolled off a 20 m cliff at 36 km/h"

tier 0

axes 2
step 0.001 s
planet earth

body Ball
  place (0.0, 20.0) m
  velocity (36.0, 0.0) km/h
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing

ask distance = Ball.x at landing
```

<!-- run: run 02_exercise_2_answer.scene -->
```console
$ python tools/world.py run tests/language/tutorial/02_exercise_2_answer.scene
program  02_exercise_2_answer.scene
stop     stop when landing

watch    t         low     high    label
landing  2.0185 s  2.0180  2.0190  proven

answer    value     low     high    label
distance  20.180 m  20.170  20.190  proven
```

The ball moves at 10 m/s across and lands after the fall time of chapter 1, so it lands near 20.18 m from the
cliff's foot.

<!-- include: 02_exercise_3_answer.scene -->
```scene
scene "Exercise 3: the drop from a height written in kilometres and centimetres"

tier 0

let height = 0.02 km + 150 cm

axes 2
step 0.001 s
planet earth

body Ball
  place (0.0 m, height)
  velocity (0.0, 0.0) m/s
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing
```

<!-- run: run 02_exercise_3_answer.scene -->
```console
$ python tools/world.py run tests/language/tutorial/02_exercise_3_answer.scene
program  02_exercise_3_answer.scene
stop     stop when landing

watch    t         low     high    label
landing  2.0925 s  2.0920  2.0930  proven
```

The height is 21.5 m, and the fall time is sqrt(2 × 21.5 m / 9.82022 m/s²) = 2.0926 s, inside the window.
