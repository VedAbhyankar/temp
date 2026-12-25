# 3. Bodies and motion

A body has a place and a velocity. The world states the law that moves it: a mass on `planet earth`, a force, a term
of the action. This chapter covers how a body moves, what `planet earth` adds to a body, how the scene's axes shape the
vectors, and what `polar` builds. Tier 0's lessons can also give a body its acceleration outright. That is an opt-in of
the world, `kinematics on` (rule 6.4.4).

## One axis

A scene of one axis has places and velocities that are single quantities. A ball thrown straight up needs one.

<!-- include: 03_thrown_up.scene -->
```scene
scene "A ball thrown straight up"

tier 0

axes 1
step 0.001 s
# A given acceleration (A0.14): one axis holds no planet's pull (A2.17).
kinematics on

body Ball
  place 0.0 m
  velocity 14.7 m/s
  acceleration -surface_pull(earth)

watch top: Ball.v.x reaches 0.0 m/s
watch ground: Ball.x reaches 0.0 m

stop when ground

ask height = Ball.x at top
ask highest = Ball.x max
```

The body has no mass, and its acceleration is given outright. A planet's pull needs two or three axes (A2.17), so a
world of one axis cannot state the law of the fall. The world states `kinematics on`: the acceleration is given, and
nothing about the body derives it (A0.14). Without that line the checker refuses the `acceleration` line (E452).
`-surface_pull(earth)` is the Earth's pull at its surface with a minus sign, since the axis points up. The value is the
planet's real pull (9.82022 m/s², from the planet's G M and radius). The next section states the law in two axes.

The program asks four things. The watch `top` fires when the velocity reaches 0.0 m/s, `ground` fires when the ball
is back at 0.0 m, and the stop ends the run at the second. `Ball.x max` is the greatest height the run reaches.

<!-- run: run 03_thrown_up.scene -->
```console
$ python tools/world.py run tests/language/tutorial/03_thrown_up.scene
program  03_thrown_up.scene
stop     stop when ground

watch   t         low     high    label
top     1.4965 s  1.4960  1.4970  proven
ground  2.994 s   2.993   2.996   proven

answer   value     low     high    label
height   11.010 m  11.002  11.017  proven
highest  11.010 m  11.002  11.017  proven
```

The height at the top (`Ball.x at top`, 11.0096 m) and the greatest height (`Ball.x max`, 11.0096 m) agree. By hand,
v₀²/2g = (14.7 m/s)² / (2 × 9.82022 m/s²) = 11.0023 m, inside both ranges.

## A pulled body and a told body

A body with a `mass` stands in the planet's field when the scene has a `planet`: the pull acts on it. This is the law,
and the default. A body without a mass moves by the acceleration it is given, under `kinematics on`. Two bodies of one
scene show both.

<!-- include: 03_two_ways_to_fall.scene -->
```scene
scene "Two ways to fall"

tier 0

axes 2
step 0.001 s
planet earth
# A given acceleration (A0.14): nothing about the body derives it.
kinematics on

body Pulled
  place (0.0, 20.0) m
  velocity (0.0, 0.0) m/s
  mass 1.0 kg
body Told
  place (1.0, 20.0) m
  velocity (0.0, 0.0) m/s
  acceleration (0.0 m/s^2, -9.8 m/s^2)

watch pulled_lands: Pulled.y reaches 0.0 m
watch told_lands: Told.y reaches 0.0 m

stop at 3.0 s
```

`Pulled` has a mass and falls under the Earth's pull. `Told` has an acceleration of 9.8 m/s² downward, written as a
vector, and the planet does not act on it: the world states `kinematics on` for it. The watches give the two landing moments.

<!-- run: run 03_two_ways_to_fall.scene -->
```console
$ python tools/world.py run tests/language/tutorial/03_two_ways_to_fall.scene
program  03_two_ways_to_fall.scene
stop     stop at 3.0 s

watch         t         low     high    label
pulled_lands  2.0185 s  2.0180  2.0190  proven
told_lands    2.021 s   2.020   2.022   proven
```

The two bodies fall for nearly the same time. The told body's acceleration is 9.8 m/s². The pulled body's is 9.82022 m/s². Thus the told body lands about 0.002 s later: sqrt(2 × 20 m / 9.8 m/s²) = 2.0203 s against 2.0182 s.
The windows of the two are two steps apart. The planet's
pull is the real pull. A stated acceleration is a number that the author chose. For the Earth's pull, put the body on
`planet earth` with a mass.

## Two axes

`axes 2` makes every place and velocity a pair, `(x, y)`, with one unit after the bracket or a unit after each
component. A reading takes a component with `.x` or `.y`: `Ball.y` is the height and `Ball.v.y` the vertical velocity.

A launch needs two axes. `polar(20 m/s, 45 deg)` is the vector of length 20 m/s at 45 degrees from the x axis, and it
is the same vector as `(14.142135623730951, 14.142135623730951) m/s`. The next program writes one launch both ways in
one scene and asks where each lands.

<!-- include: 03_polar_and_components.scene -->
```scene
scene "One launch written two ways"

tier 1

axes 2
step 0.001 s
planet earth

body Polar
  place (0.0, 0.0) m
  velocity polar(20 m/s, 45 deg)
  mass 1.0 kg
body Components
  place (0.0, 0.0) m
  velocity (14.142135623730951, 14.142135623730951) m/s
  mass 1.0 kg

watch polar_lands: Polar.y reaches 0.0 m
watch components_lands: Components.y reaches 0.0 m

stop when polar_lands

ask polar_range = Polar.x at polar_lands
ask components_range = Components.x at components_lands
```

<!-- run: run 03_polar_and_components.scene -->
```console
$ python tools/world.py run tests/language/tutorial/03_polar_and_components.scene
program  03_polar_and_components.scene
stop     stop when polar_lands

watch             t         low     high    label
polar_lands       2.8805 s  2.8800  2.8810  proven
components_lands  2.8805 s  2.8800  2.8810  proven

answer            value    low    high   label
polar_range       40.73 m  40.72  40.74  proven
components_range  40.73 m  40.72  40.74  proven
```

The two bodies land at the same moment and the same place. The ranges agree to the last digit. The program stops when
`polar_lands` fires, and `components_lands` fires at that same step.

The planet's pull acts on each body with a mass. In two axes the pull points to the planet's centre, below the
origin, and its size falls with the height (A5.27).

Readings take one component at a time. The next program reads a launch's velocity components at the landing.

<!-- include: 03_vector_readings.scene -->
```scene
scene "A launch read in components"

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

ask vx = Ball.v.x at landing
ask vy = Ball.v.y at landing
```

<!-- run: run 03_vector_readings.scene -->
```console
$ python tools/world.py run tests/language/tutorial/03_vector_readings.scene
program  03_vector_readings.scene
stop     stop when landing

watch    t         low     high    label
landing  2.8805 s  2.8800  2.8810  proven

answer  value            low          high         label
vx      14.14204522 m/s  14.14204515  14.14204529  proven
vy      -14.140 m/s      -14.150      -14.130      proven
```

The horizontal velocity stays at 20 m/s × cos 45° = 14.1421 m/s. The vertical velocity at the landing is the launch's vertical velocity reversed, about −14.14 m/s. Its range is wide: the landing moment has a window of three steps, and the velocity changes by 9.82 m/s each second.

## Vectors in lets

A `let` may hold a vector. The operations are the ones the mathematics allows: a sum of vectors of one kind, a vector
times a number, `norm`, `dot` and `cross`. A product of two vectors has no single meaning, so the checker refuses it.

<!-- include: 03_vector_lets.scene -->
```scene
scene "Vectors in lets: a throw from a moving cart"

tier 1

let cart = (3.0, 0.0) m/s
let toss = polar(10 m/s, 60 deg)
let launch = cart + toss
let toss_speed = norm(toss)

axes 2
step 0.001 s
planet earth

body Ball
  place (0.0, 0.0) m
  velocity launch
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing

ask range = Ball.x at landing
```

The ball is tossed at 10 m/s and 60 degrees from a cart that moves at 3 m/s. Its launch velocity is the sum of the
two vectors.

<!-- run: run 03_vector_lets.scene -->
```console
$ python tools/world.py run tests/language/tutorial/03_vector_lets.scene
program  03_vector_lets.scene
stop     stop when landing

watch    t         low     high    label
landing  1.7635 s  1.7630  1.7640  proven

answer  value     low     high    label
range   14.104 m  14.096  14.112  proven
```

The sum is (3 + 5, 8.66) m/s, so the ball covers about 8 m/s × 1.7645 s = 14.1 m.

## The refusals

Every vector of a program has as many components as the scene's axes. A scene of three axes with a vector of two is
refused at each vector.

<!-- include: 03_error_axes.scene -->
```scene
scene "Axes that disagree with the vectors"

tier 1

axes 3
step 0.001 s

body Ball
  place (0.0, 0.0, 0.0) m
  velocity polar(20 m/s, 45 deg)

stop at 1 s
```

<!-- run: stage check 03_error_axes.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/03_error_axes.scene
tests/language/tutorial/03_error_axes.scene:9:9-25: error E419: the program's vectors have different counts of components (rule 5.5).
   9 |   place (0.0, 0.0, 0.0) m
     |         ----------------- 3 components
  10 |   velocity polar(20 m/s, 45 deg)
     |            --------------------- 2 components
  help: write every vector with the scene's axes: (0, 0) m in a plane, or a vector of 3 for space.
tests/language/tutorial/03_error_axes.scene:10:12-32: error E401: a velocity is a vector of 3 components in m/s, and polar(20 m/s, 45 deg) is a vector of 2 components in m/s (rule 5.5).
  help: write the v as 3 components in metres per second, such as (0, 0, 0) m/s.
tests/language/tutorial/03_error_axes.scene: 2 errors.
```

E419 draws the two vectors with their counts. E401 follows, because the velocity `polar(...)` has two components and the
axes ask for three.

A name that a program never declared is E305.

<!-- include: 03_error_unknown_name.scene -->
```scene
scene "A watch on a body that is not there"

tier 0

axes 1
step 0.001 s
# A given acceleration (A0.14): nothing about the body derives it.
kinematics on

body Ball
  place 20.0 m
  acceleration -9.8 m/s^2

watch landing: Stone.x reaches 0.0 m

stop when landing
```

<!-- run: stage check 03_error_unknown_name.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/03_error_unknown_name.scene
tests/language/tutorial/03_error_unknown_name.scene:14:16-20: error E305: Stone is no name this program declares (rule 5.3).
  help: declare a body Stone.
tests/language/tutorial/03_error_unknown_name.scene: 1 errors.
```

An acceleration in a unit that is not an acceleration is E401.

<!-- include: 03_error_wrong_unit_acceleration.scene -->
```scene
scene "An acceleration in the wrong unit"

tier 0

axes 1
step 0.001 s
# A given acceleration (A0.14): nothing about the body derives it.
kinematics on

body Ball
  place 20.0 m
  velocity 0.0 m/s
  acceleration -9.8 m/s

stop at 1 s
```

<!-- run: stage check 03_error_wrong_unit_acceleration.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/03_error_wrong_unit_acceleration.scene
tests/language/tutorial/03_error_wrong_unit_acceleration.scene:13:16-23: error E401: an acceleration is in m/s^2, and -9.8 m/s is a quantity in m/s (rule 5.5).
  help: write the acceleration in metres per square second, such as 0.9 m/s^2.
tests/language/tutorial/03_error_wrong_unit_acceleration.scene: 1 errors.
```

A product of two vectors is E404.

<!-- include: 03_error_vector_product.scene -->
```scene
scene "A product of two vectors"

tier 1

let a = (3.0, 4.0) m
let b = (1.0, 2.0) m
let area = a * b

axes 2
step 0.001 s

body Ball
  place (0.0, 0.0) m
  velocity (0.0, 0.0) m/s

stop at 1 s
```

<!-- run: stage check 03_error_vector_product.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/03_error_vector_product.scene
tests/language/tutorial/03_error_vector_product.scene:7:14-14: error E404: this product of vectors has no single meaning (rule 5.3).
  help: write the dot product, the cross product or the norm instead.
tests/language/tutorial/03_error_vector_product.scene: 1 errors.
```

A name that is a unit's symbol cannot name a let. `m` is the metre.

<!-- include: 03_error_unit_name.scene -->
```scene
scene "A let named like a unit"
axes 1
tier 0
step 0.001 s
let m = 3.0 kg

body Ball
  place 20.0 m
  velocity 0.0 m/s

stop at 1 s
```

<!-- run: stage check 03_error_unit_name.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/03_error_unit_name.scene
tests/language/tutorial/03_error_unit_name.scene:5:5-5: error E303: m is the symbol of the metre, a unit, and cannot name a let (rule 3.6).
  help: choose another name, such as m0 or pull; a unit's symbol is reserved in the language.
tests/language/tutorial/03_error_unit_name.scene: 1 errors.
```

## A mass and an acceleration

A body with a `mass` is moved by the forces and fields that act on it, so it takes no acceleration of its own. The
checker refuses a body that has both at the second property, at the `a` (E423).

<!-- include: 03_error_mass_and_a.scene -->
```scene
scene "A body with a mass and an acceleration of its own"

tier 2

axes 2
step 0.001 s
# A given acceleration (A0.14): nothing about the body derives it.
kinematics on

body Ball
  place (0.0, 1.1) m
  acceleration (0.0 m/s^2, -9.8 m/s^2)
  mass 0.5 kg

stop at 1 s
```

<!-- run: stage check 03_error_mass_and_a.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/03_error_mass_and_a.scene
tests/language/tutorial/03_error_mass_and_a.scene:13:3-6: error E423: Ball has a mass, and a body with a mass is moved by its forces and fields (rule 6.2.3).
  help: leave the acceleration out and write a force, or leave the mass out; a body without a mass takes an acceleration.
tests/language/tutorial/03_error_mass_and_a.scene: 1 errors.
```

## Exercises

1. Throw the ball straight up at 14.7 m/s on the Moon (`-surface_pull(moon)` under `kinematics on`), and find the height
   of the top.
2. Write a launch at 10 m/s and 30 degrees in components, and check that it lands where `polar` puts it. The
   components are 10 cos 30° = 8.660254037844387 and 10 sin 30° = 5.0.
3. Toss the ball of the cart example while the cart moves the other way, at −3 m/s. Where does it land?

<!-- include: 03_exercise_1_answer.scene -->
```scene
scene "Exercise 1: thrown up at 14.7 m/s on the Moon"

tier 0

axes 1
step 0.001 s
# A given acceleration (A0.14): one axis holds no planet's pull (A2.17).
kinematics on

body Ball
  place 0.0 m
  velocity 14.7 m/s
  acceleration -surface_pull(moon)

watch top: Ball.v.x reaches 0.0 m/s

stop when top

ask height = Ball.x at top
```

<!-- run: run 03_exercise_1_answer.scene -->
```console
$ python tools/world.py run tests/language/tutorial/03_exercise_1_answer.scene
program  03_exercise_1_answer.scene
stop     stop when top

watch  t         low     high    label
top    9.0505 s  9.0500  9.0510  proven

answer  value     low     high    label
height  66.529 m  66.521  66.536  proven
```

v₀²/2g_moon = (14.7)² / (2 × 1.62) is near 66.5 m, six times the Earth's top.

<!-- include: 03_exercise_2_answer.scene -->
```scene
scene "Exercise 2: a launch at 30 degrees written in components"

tier 1

axes 2
step 0.001 s
planet earth

body Polar
  place (0.0, 0.0) m
  velocity polar(10 m/s, 30 deg)
  mass 1.0 kg
body Components
  place (0.0, 0.0) m
  velocity (8.660254037844387, 5.0) m/s
  mass 1.0 kg

watch polar_lands: Polar.y reaches 0.0 m
watch components_lands: Components.y reaches 0.0 m

stop at 2 s

ask polar_range = Polar.x at polar_lands
ask components_range = Components.x at components_lands
```

<!-- run: run 03_exercise_2_answer.scene -->
```console
$ python tools/world.py run tests/language/tutorial/03_exercise_2_answer.scene
program  03_exercise_2_answer.scene
stop     stop at 2 s

watch             t         low     high    label
polar_lands       1.0185 s  1.0180  1.0190  proven
components_lands  1.0185 s  1.0180  1.0190  proven

answer            value    low    high   label
polar_range       8.816 m  8.807  8.825  proven
components_range  8.816 m  8.807  8.825  proven
```

The two ranges are equal, 8.816 m, and the formula v² sin 2θ / g = 100 × 0.866 / 9.82022 = 8.82 m agrees.

<!-- include: 03_exercise_3_answer.scene -->
```scene
scene "Exercise 3: the same throw from a cart moving the other way"

tier 1

let cart = (-3.0, 0.0) m/s
let toss = polar(10 m/s, 60 deg)

axes 2
step 0.001 s
planet earth

body Ball
  place (0.0, 0.0) m
  velocity cart + toss
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing

ask range = Ball.x at landing
```

<!-- run: run 03_exercise_3_answer.scene -->
```console
$ python tools/world.py run tests/language/tutorial/03_exercise_3_answer.scene
program  03_exercise_3_answer.scene
stop     stop when landing

watch    t         low     high    label
landing  1.7635 s  1.7630  1.7640  proven

answer  value    low    high   label
range   3.526 m  3.524  3.528  proven
```

The ball's horizontal velocity is −3 + 5 = 2 m/s, and it lands 3.5 m from the start, 10.6 m nearer than it did with
the cart moving forward.
