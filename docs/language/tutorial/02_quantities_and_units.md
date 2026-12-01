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
language 1
scene "Dropped from 0.02 km"

tier 0

axes 2
step 0.001 s
planet earth

body Ball
  x (0.0 m, 0.02 km)
  v (0.0, 0.0) m/s
  mass 1000 g

watch landing: Ball.y reaches 0.0 m

stop when landing
```

The height 0.02 km is 20 m, and the mass 1000 g is 1 kg.

<!-- run: run 02_units_mixed.scene -->
```console
$ python tools/world_next.py run tests/language/tutorial/02_units_mixed.scene
02_units_mixed.scene: run to stop when landing.
  landing fires at 2.019 s (2.0179999999999994 to 2.0200000000000009), proven.
```

The window is the one chapter 1 printed for 20 m and 1 kg. A vector carries one unit after its closing bracket, and the
unit multiplies every component: `(36.0, 0.0) km/h` is two speeds in km/h.

A `let` names a quantity and keeps its type. The name stands wherever the quantity does.

<!-- include: 02_lets.scene -->
```scene
language 1
scene "Named values: a let holds a quantity"

tier 0

let height = 20.0 m
let half = height / 2

axes 2
step 0.001 s
planet earth

body Ball
  x (0.0 m, height)
  v (0.0, 0.0) m/s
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
$ python tools/world_next.py run tests/language/tutorial/02_lets.scene
02_lets.scene: run to stop when landing.
  halfway fires at 1.428 s (1.4269999999999994 to 1.4290000000000004), proven.
  landing fires at 2.019 s (2.0179999999999994 to 2.0200000000000009), proven.
  halfway_speed = -14.013385371282233 m/s (-14.033026164365919 to -13.993744578198547), proven.
```

## Exact values and ranges

A number written as `20.0 m` is exact: its range is the single value 20 m. The program below states the height as
`20.0 m` and names the unit beside the number in the vector.

<!-- include: 02_exact_height.scene -->
```scene
language 1
scene "Dropped from exactly 20 m"

tier 0

axes 2
step 0.001 s
planet earth

body Ball
  x (0.0 m, 20.0 m)
  v (0.0, 0.0) m/s
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing
```

<!-- run: run 02_exact_height.scene -->
```console
$ python tools/world_next.py run tests/language/tutorial/02_exact_height.scene
02_exact_height.scene: run to stop when landing.
  landing fires at 2.019 s (2.0179999999999994 to 2.0200000000000009), proven.
```

The window is the one of chapter 1. A measurement is not exact, so a quantity may carry a range. There are three ways
to write one.

`+-` gives a radius: the value is `V`, and the range is `V - R` to `V + R`.

<!-- include: 02_ranged_height.scene -->
```scene
language 1
scene "Dropped from 20 m, known to half a metre"

tier 0

axes 2
step 0.001 s
planet earth

body Ball
  x (0.0 m, 20.0 m +- 0.5 m)
  v (0.0, 0.0) m/s
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing
```

<!-- run: run 02_ranged_height.scene -->
```console
$ python tools/world_next.py run tests/language/tutorial/02_ranged_height.scene
02_ranged_height.scene: run to stop when landing.
  landing fires at 2.0185000000000004 s (1.9919999999999996 to 2.045000000000001), proven.
```

The ball starts anywhere from 19.5 m to 20.5 m, and the answer holds every fall time that start allows. The window
of chapter 1, 2.018 s to 2.020 s, has grown to 1.992 s to 2.045 s.

`(quoted)` marks a number as a quoted measurement: its range is half a unit in the last place written. 20 has its last place in the ones, so `20 m (quoted)` is 20 m ± 0.5 m.

<!-- include: 02_quoted_height.scene -->
```scene
language 1
scene "Dropped from 20 m, as it was quoted"

tier 0

axes 2
step 0.001 s
planet earth

body Ball
  x (0.0 m, 20 m (quoted))
  v (0.0, 0.0) m/s
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing
```

<!-- run: run 02_quoted_height.scene -->
```console
$ python tools/world_next.py run tests/language/tutorial/02_quoted_height.scene
02_quoted_height.scene: run to stop when landing.
  landing fires at 2.0185000000000004 s (1.9919999999999996 to 2.045000000000001), proven.
```

The window equals the one for `20.0 m +- 0.5 m`, and the two are the same range written two ways. A number written
`20.0 m (quoted)` would have a radius of 0.05 m.

The ends form `LOW to HIGH UNIT` writes the range by its two ends. A mass slot reads it.

<!-- include: 02_ends_mass.scene -->
```scene
language 1
scene "A mass known by its ends"

tier 0

axes 2
step 0.001 s
planet earth

body Ball
  x (0.0, 20.0) m
  v (0.0, 0.0) m/s
  mass 0.9 to 1.1 kg

watch landing: Ball.y reaches 0.0 m

stop when landing
```

<!-- run: run 02_ends_mass.scene -->
```console
$ python tools/world_next.py run tests/language/tutorial/02_ends_mass.scene
02_ends_mass.scene: run to stop when landing.
  landing fires at 2.029 s (1.8249999999999993 to 2.2330000000000005), proven.
```

`mass 0.9 to 1.1 kg` is the range 1.0 kg ± 0.1 kg. The window is wide, 1.825 s to 2.233 s, and a free fall does not
depend on the mass. The compiler computes the pull on the ball and divides by the ball's mass, and a range divided by
the same range is not 1: it is every ratio of a mass in the range to another mass in the range. The answer is proven
and pessimistic. A range that has to be narrow needs inputs whose ranges are narrow, and a body of a pulled scene
should keep its mass exact.

The ends are written lower first. A range with its ends the wrong way round is refused.

<!-- include: 02_error_ends_backwards.scene -->
```scene
language 1
scene "The ends written backwards"

tier 0

axes 2
step 0.001 s
planet earth

body Ball
  x (0.0, 20.0) m
  v (0.0, 0.0) m/s
  mass 1.1 to 0.9 kg

watch landing: Ball.y reaches 0.0 m

stop when landing
```

<!-- run: check 02_error_ends_backwards.scene -->
```console
$ python tools/world_next.py check tests/language/tutorial/02_error_ends_backwards.scene
tests/language/tutorial/02_error_ends_backwards.scene:13:8-20: error E427: the ends of mass are written backwards: 1.1 is above 0.9
  help: the lower end first, then the upper: LOW to HIGH UNIT, with LOW at most HIGH
tests/language/tutorial/02_error_ends_backwards.scene: 1 errors.
```

## The ends form in a vector

A component of a vector takes the ends form, as a scalar does. The program below gives the ball's height as a vector
whose second component lies between 19.5 m and 20.5 m. The unit after the closing parenthesis applies to both
components, as it does to any vector.

<!-- include: 02_ends_in_a_vector.scene -->
```scene
language 1
scene "The ends form inside a vector"

tier 0

axes 2
step 0.001 s
planet earth

body Ball
  x (0.0 m, 19.5 to 20.5 m)
  v (0.0, 0.0) m/s
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing
```

Run to its stop, the landing is a range of the two ends.

<!-- run: run 02_ends_in_a_vector.scene -->
```console
$ python tools/world_next.py run tests/language/tutorial/02_ends_in_a_vector.scene
02_ends_in_a_vector.scene: run to stop when landing.
  landing fires at 2.0185000000000004 s (1.9919999999999996 to 2.045000000000001), proven.
```

## Angles

An angle is a quantity of its own kind. The units are `deg` (also spelled `degrees`) and `rad`, and the checker
tracks the angle apart from a plain number: a radian is not the number 1.

`polar(20 m/s, 45 deg)` builds a velocity vector from a length and a direction. The two programs below launch a ball
at the same angle, once in degrees and once in radians.

<!-- include: 02_angle_degrees.scene -->
```scene
language 1
scene "Thrown at 45 degrees"

tier 1

axes 2
step 0.001 s
planet earth

body Ball
  x (0.0, 0.0) m
  v polar(20 m/s, 45 deg)
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing

ask range = Ball.x at landing
```

<!-- run: run 02_angle_degrees.scene -->
```console
$ python tools/world_next.py run tests/language/tutorial/02_angle_degrees.scene
02_angle_degrees.scene: run to stop when landing.
  landing fires at 2.8815 s (2.8799999999999991 to 2.8830000000000008), proven.
  range = 40.729263900145 m (40.68683762863924 to 40.77169017165076), proven.
```

<!-- include: 02_angle_radians.scene -->
```scene
language 1
scene "Thrown at 0.7853981633974483 rad"

tier 1

axes 2
step 0.001 s
planet earth

body Ball
  x (0.0, 0.0) m
  v polar(20 m/s, 0.7853981633974483 rad)
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing

ask range = Ball.x at landing
```

<!-- run: run 02_angle_radians.scene -->
```console
$ python tools/world_next.py run tests/language/tutorial/02_angle_radians.scene
02_angle_radians.scene: run to stop when landing.
  landing fires at 2.8815 s (2.8799999999999991 to 2.8830000000000008), proven.
  range = 40.729263900145 m (40.68683762863924 to 40.77169017165076), proven.
```

The ranges agree to the last digit. The program is in Tier 1 because a launch needs two axes and a vector (chapter 6
explains tiers).

An angle with no unit is refused.

<!-- include: 02_error_bare_angle.scene -->
```scene
language 1
scene "An angle with no unit"

tier 1

axes 2
step 0.001 s
planet earth

body Ball
  x (0.0, 0.0) m
  v polar(20 m/s, 45)
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing
```

<!-- run: check 02_error_bare_angle.scene -->
```console
$ python tools/world_next.py check tests/language/tutorial/02_error_bare_angle.scene
tests/language/tutorial/02_error_bare_angle.scene:12:19-20: error E405: polar takes an angle, and 45 is a number with no unit
  help: give polar an angle
tests/language/tutorial/02_error_bare_angle.scene: 1 errors.
```

## The refusals

The checker finds a unit mismatch before the run, at the span of the value. The ones below are the refusals a newcomer
meets most.

A mass in seconds is E401.

<!-- include: 02_error_mass_in_seconds.scene -->
```scene
language 1
scene "A ball with a mass in seconds"

tier 0

axes 2
step 0.001 s
planet earth

body Ball
  x (0.0 m, 20.0 m)
  v (0.0, 0.0) m/s
  mass 1.0 s

watch landing: Ball.y reaches 0.0 m

stop when landing
```

<!-- run: check 02_error_mass_in_seconds.scene -->
```console
$ python tools/world_next.py check tests/language/tutorial/02_error_mass_in_seconds.scene
tests/language/tutorial/02_error_mass_in_seconds.scene:13:8-12: error E401: a mass is in kg, and 1.0 s is a time.
  help: write the mass in kilograms, such as 1.0 kg.
tests/language/tutorial/02_error_mass_in_seconds.scene: 1 errors.
```

The message names the slot (a mass), the unit it takes (kg), and the unit it was given. The `help` line gives a
rewrite.

A number joined to its unit with no space is E106.

<!-- include: 02_error_no_space.scene -->
```scene
language 1
scene "A height with no space"
axes 2
tier 0
step 0.001 s
planet earth

body Ball
  mass 1.0 kg
  x (0.0 m, 20m)
  v (0.0, 0.0) m/s

watch landing: Ball.y reaches 0.0 m
stop when landing
```

<!-- run: check 02_error_no_space.scene -->
```console
$ python tools/world_next.py check tests/language/tutorial/02_error_no_space.scene
tests/language/tutorial/02_error_no_space.scene:10:13-15: error E106: "20m" joins a number to a letter.
  help: put a space between the number and its unit: 20 m.
tests/language/tutorial/02_error_no_space.scene: 1 errors.
```

A sum of two different kinds is E409.

<!-- include: 02_error_sum.scene -->
```scene
language 1
scene "A sum of a length and a time"

tier 0

let height = 20.0 m + 1.0 s

axes 2
step 0.001 s
planet earth

body Ball
  x (0.0 m, height)
  v (0.0, 0.0) m/s
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing
```

<!-- run: check 02_error_sum.scene -->
```console
$ python tools/world_next.py check tests/language/tutorial/02_error_sum.scene
tests/language/tutorial/02_error_sum.scene:6:21-21: error E409: the two sides differ in type: m and s
  help: one type for both; / 1 rad where an angle is read as a number
tests/language/tutorial/02_error_sum.scene: 1 errors.
```

A range of the wrong kind is E402. The radius of a mass must be a mass.

<!-- include: 02_error_radius.scene -->
```scene
language 1
scene "A radius of the wrong kind"

tier 0

axes 2
step 0.001 s
planet earth

body Ball
  x (0.0 m, 20.0 m)
  v (0.0, 0.0) m/s
  mass 1.0 kg +- 0.5 m

watch landing: Ball.y reaches 0.0 m

stop when landing
```

<!-- run: check 02_error_radius.scene -->
```console
$ python tools/world_next.py check tests/language/tutorial/02_error_radius.scene
tests/language/tutorial/02_error_radius.scene:13:8-22: error E402: the radius is in m, and the value in kg
  help: the radius in the value's dimension
tests/language/tutorial/02_error_radius.scene: 1 errors.
```

A unit with a slash that reads two ways is E214. `kg/m s` could mean kg s / m or kg / (m s), so the language asks for
brackets.

<!-- include: 02_error_slash.scene -->
```scene
language 1
scene "A speed with an ambiguous unit"
axes 2
tier 0
step 0.001 s
planet earth

let u0 = 3 kg/m s

body Ball
  mass 1.0 kg
  x (0.0 m, 20.0 m)
  v (0.0, 0.0) m/s

watch landing: Ball.y reaches 0.0 m
stop when landing
```

<!-- run: check 02_error_slash.scene -->
```console
$ python tools/world_next.py check tests/language/tutorial/02_error_slash.scene
tests/language/tutorial/02_error_slash.scene:8:12-17: error E214: kg/m s reads two ways, kg s/m or kg/(m s).
  help: write kg/(m s), or kg s/m; a slash takes the one unit or the parenthesised product after it.
tests/language/tutorial/02_error_slash.scene: 1 errors.
```

A program with two faults reports both, in the order of their lines, and counts them.

<!-- include: 02_error_two_faults.scene -->
```scene
language 1
scene "Two faults in one program"

tier 0

axes 2
step 0.001 s
planet earth

body Ball
  x (0.0 m, 20.0 kg)
  v (0.0, 0.0) m/s
  mass 1.0 s

watch landing: Ball.y reaches 0.0 m

stop when landing
```

<!-- run: check 02_error_two_faults.scene -->
```console
$ python tools/world_next.py check tests/language/tutorial/02_error_two_faults.scene
tests/language/tutorial/02_error_two_faults.scene:11:5-20: error E403: the components of this vector differ in type
  help: one type for every component; / 1 rad where an angle is read as a number
tests/language/tutorial/02_error_two_faults.scene:13:8-12: error E401: a mass is in kg, and 1.0 s is a time.
  help: write the mass in kilograms, such as 1.0 kg.
tests/language/tutorial/02_error_two_faults.scene: 2 errors.
```

The first error is E403: the vector `(0.0 m, 20.0 kg)` has a length and a mass for its components, and every
component of a vector has one type. `explain CODE` prints a code's page with a refused program beside its message.

<!-- run: explain E409 -->
```console
$ python tools/world_next.py explain E409
E409, types, rule S11, S13, S26, S40.
  message: the two sides differ in type: U and U'
  help: one type for both; / 1 rad where an angle is read as a number
```

## Exercises

1. Write the 20 m drop with the height known to 2 cm, `20.0 m +- 2 cm`, and compare the window with the one for
   0.5 m.
2. Roll a ball off a 20 m cliff at 36 km/h and ask how far from the foot of the cliff it lands. A speed in km/h is a
   speed, and the checker converts it.
3. Write a height as the sum `0.02 km + 150 cm` in a `let`, and drop the ball from it.

The answers are `02_exercise_1_answer.scene`, `02_exercise_2_answer.scene` and `02_exercise_3_answer.scene`.

<!-- include: 02_exercise_1_answer.scene -->
```scene
language 1
scene "Exercise 1: dropped from 20 m known to 2 cm"

tier 0

axes 2
step 0.001 s
planet earth

body Ball
  x (0.0 m, 20.0 m +- 2 cm)
  v (0.0, 0.0) m/s
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing
```

<!-- run: run 02_exercise_1_answer.scene -->
```console
$ python tools/world_next.py run tests/language/tutorial/02_exercise_1_answer.scene
02_exercise_1_answer.scene: run to stop when landing.
  landing fires at 2.019 s (2.0169999999999995 to 2.0210000000000007), proven.
```

A radius of 2 cm gives a window of 2.017 s to 2.021 s, close to the exact one.

<!-- include: 02_exercise_2_answer.scene -->
```scene
language 1
scene "Exercise 2: a ball rolled off a 20 m cliff at 36 km/h"

tier 0

axes 2
step 0.001 s
planet earth

body Ball
  x (0.0, 20.0) m
  v (36.0, 0.0) km/h
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing

ask distance = Ball.x at landing
```

<!-- run: run 02_exercise_2_answer.scene -->
```console
$ python tools/world_next.py run tests/language/tutorial/02_exercise_2_answer.scene
02_exercise_2_answer.scene: run to stop when landing.
  landing fires at 2.019 s (2.0179999999999994 to 2.0200000000000009), proven.
  distance = 20.179978919698552 m (20.159978935275405 to 20.199978904121699), proven.
```

The ball moves at 10 m/s across and lands after the fall time of chapter 1, so it lands near 20.18 m from the
cliff's foot.

<!-- include: 02_exercise_3_answer.scene -->
```scene
language 1
scene "Exercise 3: the drop from a height written in kilometres and centimetres"

tier 0

let height = 0.02 km + 150 cm

axes 2
step 0.001 s
planet earth

body Ball
  x (0.0 m, height)
  v (0.0, 0.0) m/s
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing
```

<!-- run: run 02_exercise_3_answer.scene -->
```console
$ python tools/world_next.py run tests/language/tutorial/02_exercise_3_answer.scene
02_exercise_3_answer.scene: run to stop when landing.
  landing fires at 2.093 s (2.0919999999999992 to 2.0940000000000007), proven.
```

The height is 21.5 m, and the fall time is sqrt(2 × 21.5 m / 9.82022 m/s²) = 2.0926 s, inside the window.
