# 3. Bodies and motion

A body has a place `x`, a velocity `v` and, in Tier 0 and Tier 1, an acceleration `a`. This chapter covers how a body
moves, what `planet earth` adds to a body, how the scene's axes shape the vectors, and what `polar` builds.

## One axis

A scene of one axis has places and velocities that are single quantities. A ball thrown straight up needs one.

<!-- include: 03_thrown_up.scene -->
```scene
scene "A ball thrown straight up"

tier 0

axes 1
step 0.001 s

body Ball
  x 0.0 m
  v 14.7 m/s
  a -surface_pull(earth)

watch top: Ball.v.x reaches 0.0 m/s
watch ground: Ball.x reaches 0.0 m

stop when ground

ask height = Ball.x at top
ask highest = Ball.x max
```

The body has no mass. Its acceleration `a` is given directly: `-surface_pull(earth)` is the Earth's pull at its surface
with a minus sign, since the axis points up. `surface_pull` is a function of the language, and `earth` is a planet
the language knows. The value is the planet's real pull (9.82022 m/s², from the planet's G M and radius), and a
program that needs the Earth's pull writes this call.

The program asks four things. The watch `top` fires when the velocity reaches 0.0 m/s, `ground` fires when the ball
is back at 0.0 m, and the stop ends the run at the second. `Ball.x max` is the greatest height the run reaches.

<!-- run: run 03_thrown_up.scene -->
```console
$ python tools/world.py run tests/language/tutorial/03_thrown_up.scene
program  03_thrown_up.scene
stop     stop when ground

watch   t                     low                 high                label
top     1.4965000000000002 s  1.4959999999999996  1.4970000000000008  proven
ground  2.9945 s              2.992999999999999   2.996000000000001   proven

answer   value                 low                 high                label
height   11.009632124660508 m  11.00226776524822   11.016996484072795  proven
highest  11.0096459806381 m    11.002295477203404  11.016996484072795  proven
```

The height at the top (`Ball.x at top`, 11.0096 m) and the greatest height (`Ball.x max`, 11.0096 m) agree. By hand,
v₀²/2g = (14.7 m/s)² / (2 × 9.82022 m/s²) = 11.0023 m, inside both ranges.

## A pulled body and a told body

A body with a `mass` stands in the planet's field when the scene has a `planet`: the pull acts on it. A body without a
mass moves by the `a` it is given. Two bodies of one scene show both.

<!-- include: 03_two_ways_to_fall.scene -->
```scene
scene "Two ways to fall"

tier 0

axes 2
step 0.001 s
planet earth

body Pulled
  x (0.0, 20.0) m
  v (0.0, 0.0) m/s
  mass 1.0 kg
body Told
  x (1.0, 20.0) m
  v (0.0, 0.0) m/s
  a (0.0 m/s^2, -9.8 m/s^2)

watch pulled_lands: Pulled.y reaches 0.0 m
watch told_lands: Told.y reaches 0.0 m

stop at 3.0 s
```

`Pulled` has a mass and falls under the Earth's pull. `Told` has an acceleration of 9.8 m/s² downward, written as a
vector, and the planet does not act on it. The watches give the two landing moments.

<!-- run: run 03_two_ways_to_fall.scene -->
```console
$ python tools/world.py run tests/language/tutorial/03_two_ways_to_fall.scene
program  03_two_ways_to_fall.scene
stop     stop at 3.0 s

watch         t         low                 high                label
pulled_lands  2.0185 s  2.0179999999999993  2.0190000000000006  proven
told_lands    2.021 s   2.019999999999999   2.0220000000000007  proven
```

The two bodies fall for nearly the same time. The told body's acceleration is 9.8 m/s² and the pulled body's is
9.82022 m/s², so the told body lands about 0.002 s later: sqrt(2 × 20 m / 9.8 m/s²) = 2.0203 s against 2.0182 s.
The windows of the two are two steps apart. The planet's
pull is the real pull. A stated acceleration is a number the author chose, and a program that wants the Earth's pull
writes `surface_pull(earth)` in the `a` of a body or puts the body on `planet earth` with a mass.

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

body Polar
  x (0.0, 0.0) m
  v polar(20 m/s, 45 deg)
  a (0.0 m/s^2, -surface_pull(earth))
body Components
  x (0.0, 0.0) m
  v (14.142135623730951, 14.142135623730951) m/s
  a (0.0 m/s^2, -surface_pull(earth))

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

watch             t         low                high               label
polar_lands       2.8815 s  2.879999999999999  2.883000000000001  proven
components_lands  2.8815 s  2.879999999999999  2.883000000000001  proven

answer            value                low                high               label
polar_range       40.72935059634505 m  40.68692418946818  40.77177700322192  proven
components_range  40.72935059634505 m  40.68692418946818  40.77177700322192  proven
```

The two bodies land at the same moment and the same place. The ranges agree to the last digit. The program stops when
`polar_lands` fires, and `components_lands` fires at that same step.

The scene's pull acts in the `a` as a vector too: `(0.0 m/s^2, -surface_pull(earth))` has no x component and a
downward y component.

Readings take one component at a time. The next program reads a launch's velocity components at the landing.

<!-- include: 03_vector_readings.scene -->
```scene
scene "A launch read in components"

tier 1

axes 2
step 0.001 s

body Ball
  x (0.0, 0.0) m
  v polar(20 m/s, 45 deg)
  a (0.0 m/s^2, -surface_pull(earth))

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

watch    t         low                high               label
landing  2.8815 s  2.879999999999999  2.883000000000001  proven

answer  value                    low                  high                 label
vx      14.14213562373095 m/s    14.142135623730926   14.142135623730972   proven
vy      -14.140107629051576 m/s  -14.169568469575605  -14.110646788527546  proven
```

The horizontal velocity stays at 20 m/s × cos 45° = 14.1421 m/s. The vertical velocity at the landing is the launch's
vertical velocity reversed, about −14.14 m/s; its range is wide because the landing moment has a window of three steps
and the velocity changes by 9.82 m/s each second.

## Vectors in lets

A `let` may hold a vector. The operations are the ones the mathematics allows: a sum of vectors of one kind, a vector
times a number, `norm`, `dot` and `cross`. A product of two vectors has no single meaning and is refused.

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

body Ball
  x (0.0, 0.0) m
  v launch
  a (0.0 m/s^2, -surface_pull(earth))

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

watch    t         low                 high                label
landing  1.7645 s  1.7629999999999995  1.7660000000000005  proven

answer  value                low                 high                label
range   14.10399999999933 m  14.079999999997373  14.128000000001286  proven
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
  x (0.0, 0.0, 0.0) m
  v polar(20 m/s, 45 deg)

stop at 1 s
```

<!-- run: stage check 03_error_axes.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/03_error_axes.scene
tests/language/tutorial/03_error_axes.scene:9:5-21: error E419: the program's vectors have different counts of components.
   9 |   x (0.0, 0.0, 0.0) m
     |     ----------------- 3 components
  10 |   v polar(20 m/s, 45 deg)
     |     --------------------- 2 components
  help: write every vector with the scene's axes: (0, 0) m in a plane, or a vector of 3 for space.
tests/language/tutorial/03_error_axes.scene:10:5-25: error E401: a v is a vector of 3 components in m/s, and polar(20 m/s, 45 deg) is a vector of 2 components in m/s.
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

body Ball
  x 20.0 m
  a -9.8 m/s^2

watch landing: Stone.x reaches 0.0 m

stop when landing
```

<!-- run: stage check 03_error_unknown_name.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/03_error_unknown_name.scene
tests/language/tutorial/03_error_unknown_name.scene:12:16-20: error E305: Stone is no name this program declares.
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

body Ball
  x 20.0 m
  v 0.0 m/s
  a -9.8 m/s

stop at 1 s
```

<!-- run: stage check 03_error_wrong_unit_acceleration.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/03_error_wrong_unit_acceleration.scene
tests/language/tutorial/03_error_wrong_unit_acceleration.scene:11:5-12: error E401: an a is in m/s^2, and -9.8 m/s is a quantity in m/s.
  help: write the a in metres per square second, such as 0.9 m/s^2.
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
  x (0.0, 0.0) m
  v (0.0, 0.0) m/s

stop at 1 s
```

<!-- run: stage check 03_error_vector_product.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/03_error_vector_product.scene
tests/language/tutorial/03_error_vector_product.scene:7:14-14: error E404: this product of vectors has no single meaning.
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
  x 20.0 m
  v 0.0 m/s

stop at 1 s
```

<!-- run: stage check 03_error_unit_name.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/03_error_unit_name.scene
tests/language/tutorial/03_error_unit_name.scene:5:5-5: error E303: m is the symbol of the metre, a unit, and cannot name a let.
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

body Ball
  x (0.0, 1.1) m
  a (0.0 m/s^2, -9.8 m/s^2)
  mass 0.5 kg

stop at 1 s
```

<!-- run: stage check 03_error_mass_and_a.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/03_error_mass_and_a.scene
tests/language/tutorial/03_error_mass_and_a.scene:11:3-6: error E423: Ball has a mass, and a body with a mass is moved by its forces and fields.
  help: leave the acceleration out and write a force, or leave the mass out; a body without a mass takes an a.
tests/language/tutorial/03_error_mass_and_a.scene: 1 errors.
```

## Exercises

1. Throw the ball straight up at 14.7 m/s on the Moon, `surface_pull(moon)`, and find the height of the top.
2. Write a launch at 10 m/s and 30 degrees in components, and check that it lands where `polar` puts it. The
   components are 10 cos 30° = 8.660254037844387 and 10 sin 30° = 5.0.
3. Toss the ball of the cart example while the cart moves the other way, at −3 m/s. Where does it land?

<!-- include: 03_exercise_1_answer.scene -->
```scene
scene "Exercise 1: thrown up at 14.7 m/s on the Moon"

tier 0

axes 1
step 0.001 s

body Ball
  x 0.0 m
  v 14.7 m/s
  a -surface_pull(moon)

watch top: Ball.v.x reaches 0.0 m/s

stop when top

ask height = Ball.x at top
```

<!-- run: run 03_exercise_1_answer.scene -->
```console
$ python tools/world.py run tests/language/tutorial/03_exercise_1_answer.scene
program  03_exercise_1_answer.scene
stop     stop when top

watch  t         low                high               label
top    9.0505 s  9.049999999999995  9.051000000000004  proven

answer  value                low                high               label
height  66.52855575371534 m  66.52120107413371  66.53591043329696  proven
```

v₀²/2g_moon = (14.7)² / (2 × 1.62) is near 66.5 m, six times the Earth's top.

<!-- include: 03_exercise_2_answer.scene -->
```scene
scene "Exercise 2: a launch at 30 degrees written in components"

tier 1

axes 2
step 0.001 s

body Polar
  x (0.0, 0.0) m
  v polar(10 m/s, 30 deg)
  a (0.0 m/s^2, -surface_pull(earth))
body Components
  x (0.0, 0.0) m
  v (8.660254037844387, 5.0) m/s
  a (0.0 m/s^2, -surface_pull(earth))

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

watch             t         low                 high                label
polar_lands       1.0195 s  1.0179999999999998  1.0210000000000004  proven
components_lands  1.0195 s  1.0179999999999998  1.0210000000000004  proven

answer            value                low                high             label
polar_range       8.816138610525377 m  8.790157848411253  8.8421193726395  proven
components_range  8.816138610525377 m  8.790157848411253  8.8421193726395  proven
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

body Ball
  x (0.0, 0.0) m
  v cart + toss
  a (0.0 m/s^2, -surface_pull(earth))

watch landing: Ball.y reaches 0.0 m

stop when landing

ask range = Ball.x at landing
```

<!-- run: run 03_exercise_3_answer.scene -->
```console
$ python tools/world.py run tests/language/tutorial/03_exercise_3_answer.scene
program  03_exercise_3_answer.scene
stop     stop when landing

watch    t         low                 high                label
landing  1.7645 s  1.7629999999999995  1.7660000000000005  proven

answer  value                 low                high                label
range   3.5259999999998324 m  3.519999999999343  3.5320000000003215  proven
```

The ball's horizontal velocity is −3 + 5 = 2 m/s, and it lands 3.5 m from the start, 10.6 m nearer than it did with
the cart moving forward.
