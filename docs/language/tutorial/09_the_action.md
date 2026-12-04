# 9. The action

The chapters before this one wrote a body with its place, its velocity and its acceleration, and the Scene moved it.
Mechanics has a second way to say what a world is: name its coordinates, write its Lagrangian L = T - U, state its
constraints, and let Hamilton's principle give the motion, the path along which the action, the integral of L over
time, is stationary. The scene language writes a world in that form too. The compiler reduces it to one record of the
action, derives the equations of motion from it by nested dual numbers, and reports what the world keeps and why. This
chapter writes a pendulum without an angle, a bead on a turning hoop, and a damped oscillator, and reads the principles
report of each.

Every program of Tiers 0 and 1 already lowers through the same record: a body with an acceleration is a particle in a
uniform field, L = 1/2 |v|^2 + a . x per unit mass, and `planet earth` is the planet's pull as a term of U. The new rows
below are for worlds the old rows cannot write.

## A pendulum made by a rod

A pendulum is a bob held at a fixed distance from a pivot. The program states exactly that: a particle, an anchor, and
a constraint between them.

<!-- include: 09_rod_pendulum.scene -->
```scene
language 1
scene "A pendulum made by a rod"
axes 2
tier 10
step 0.001 s
planet earth
theory newtonian

particle Bob
  mass 1 kg
  place (0.6 m, -0.8 m)
  velocity (0 m/s, 0 m/s)
anchor Pivot
  place (0 m, 0 m)
constraint rod distance(Bob, Pivot) = 1 m
stop at 2 s
```

`theory newtonian` names the framework: Galilean relativity, one clock for everything, forces that act at a distance at
once. A `particle` is a point with a mass; its place and velocity are vectors of the scene's axes. An `anchor` is a fixed
place. The `constraint` holds an equation of the places: the bob stays 1 m from the pivot. No angle is written. The
compiler sees a particle held at a set distance from an anchor in a plane, and eliminates the constraint by one
generalized coordinate, the angle `Bob.theta` from straight down, with the bob at Pivot + (1 m)(sin theta, -cos theta).
The planet's pull becomes a term of U on the bob.

<!-- run: check 09_rod_pendulum.scene -->
```console
$ python tools/world.py check tests/language/tutorial/09_rod_pendulum.scene
tests/language/tutorial/09_rod_pendulum.scene: language 1, 0 errors.
  tier 10, stated; the constructs need tier 10.
  axes 2; 5 calls: phase 2, 3; phase 3, 1; phase 6, 1.
  watches: none.
  defaults:
    kind none, the Scene's default (A4.4)
    turning off, the Scene's default (A6.13)
    switch off, the Scene's default (A5.1)
    integrator explicit_euler, the Scene's default (A5.7)
    metric euclidean, the Scene's default (A1.3)
    solver tier_7, the Scene's default (A7.5)
```

The principles report reads the world's action and checks each claim over the run.

<!-- run: principles 09_rod_pendulum.scene -->
```console
$ python tools/world.py principles tests/language/tutorial/09_rod_pendulum.scene
The theory
  newtonian: Galilean relativity, absolute time (A0.1), action at a distance (A5.1); the motion is the path that makes the action stationary (A10.1).
Symmetries and what they keep (Noether)
  the world: a shift in time: promised; keeps E = T + U, the energy; -7.85617939 at the start, -7.856179505 at the end (drift 1.5e-08 of it)
  the world: a shift of the angle Bob.theta: broken; the momentum conjugate to Bob.theta is not kept
The framework's invariance
  the world: the planet, a field held fixed, breaks translations and boosts: an idealization whose small parameter is m/M
Well-posedness
  every mass is positive: the kinetic term is positive definite
The non-variational parts
  a holonomic constraint: rod: |Bob - Pivot| = l, eliminated by the angle Bob.theta; ideal, it does no work (d'Alembert)
The regime
  v/c at most 6.61e-09 over the states read: Newtonian kinematics, its model error of order (v/c)^2 = 4.4e-17
  earth: G M / (R c^2) = 6.96e-10, a weak field (general relativity's correction of that order); m/M = 1.67e-25, the planet held still
  the steps: Stormer-Verlet or the implicit midpoint rule, variational (Marsden and West 2001); Richardson's estimate in the Systems panel
The assumptions
  principles: A10.1 A system is its coordinates and L = T - U; A10.6 A symmetry is promised by L's form; A10.15 Interactions in a Lagrangian act at once; A0.1 One clock for everything (spec A4); A1.1 Space is a vector space (spec A1)
  limits: A5.1 Gravitation acts instantly at a distance (spec A5); A0.15 Acceleration is constant through a step
  idealizations: A0.13 A point on a line; A0.3 The system is closed (spec A7); A2.1 Mass is conserved (spec A9)
  idealization: a rod is rigid, so a push travels along it at once (an infinite speed of sound)
```

A shift in time leaves L as it was, so Noether's theorem keeps the energy E = T + U, and the run keeps it to the step's
error. A shift of the angle changes U, since the bob rises as it swings, so the angle's momentum is not kept. The planet
is held still: an idealization whose small parameter, m/M, the report computes. The rod is rigid, so a push travels
along it at once.

The start must lie on the constraint. A rod 1.2 m long with the bob 1 m from the pivot is refused.

<!-- include: 09_rod_too_long.scene -->
```scene
language 1
scene "A rod too long"
axes 2
tier 10
planet earth
theory newtonian

particle Bob
  mass 1 kg
  place (0.6 m, -0.8 m)
  velocity (0 m/s, 0 m/s)
anchor Pivot
  place (0 m, 0 m)
constraint rod distance(Bob, Pivot) = 1.2 m
stop at 1 s
```

<!-- run: check 09_rod_too_long.scene -->
```console
$ python tools/world.py check tests/language/tutorial/09_rod_too_long.scene
tests/language/tutorial/09_rod_too_long.scene:14:12-43: error E444: Bob does not start on the constraint: |r| = 1 ± 4.5e-16 m against 1.2 ± 2.7e-16 m, r . v = 0 m^2/s
  help: start the particle at the rod's length from its anchor, moving across the rod
tests/language/tutorial/09_rod_too_long.scene: 1 errors.
```

## A bead on a turning hoop

Where no rule eliminates a constraint, the program names the coordinate and writes the place as a function of it and
of the time. A bead slides on a hoop of radius 0.2 m that a motor turns about its upright diameter at 10 rad/s.

<!-- include: 09_turning_hoop.scene -->
```scene
language 1
scene "A bead on a turning hoop"
axes 3
tier 10
step 0.001 s
planet earth
theory newtonian

coordinate theta
  start 0.5 rad
  rate 0 rad/s
particle Bead
  mass 0.05 kg
  place_by (0.2 m * sin(theta) * cos(10 rad/s * t), -0.2 m * cos(theta), 0.2 m * sin(theta) * sin(10 rad/s * t))
stop at 2 s
```

The place holds t: the constraint moves. The kinetic energy is then T = 1/2 m R^2 (theta_dot^2 + Omega^2 sin^2 theta),
and the work the motor does on the bead enters it. L still holds no t of its own, so a shift in time is still a
symmetry, and what it keeps is the Jacobi integral h = sum q_dot dL/dq_dot - L, which here is not E.

<!-- run: principles 09_turning_hoop.scene -->
```console
$ python tools/world.py principles tests/language/tutorial/09_turning_hoop.scene
The theory
  newtonian: Galilean relativity, absolute time (A0.1), action at a distance (A5.1); the motion is the path that makes the action stationary (A10.1).
Symmetries and what they keep (Noether)
  the world: a shift in time: evidence; keeps h, the Jacobi integral (not E: the constraint moves); -0.1091654544 at the start, -0.1091653602 at the end (drift 8.6e-07 of it)
  the world: a shift of the angle theta: broken; the momentum conjugate to theta is not kept
  the world: E = T + U is not kept, -0.06319568499 J at the start and 0.08376180639 J at the end: the constraint moves, and what holds it to its motion does work on the body
The framework's invariance
  the world: the planet, a field held fixed, breaks translations and boosts: an idealization whose small parameter is m/M
Well-posedness
  every mass is positive: the kinetic term is positive definite
The non-variational parts
  none: the world is variational whole
The regime
  v/c at most 6.77e-09 over the states read: Newtonian kinematics, its model error of order (v/c)^2 = 4.6e-17
  earth: G M / (R c^2) = 6.96e-10, a weak field (general relativity's correction of that order); m/M = 8.37e-27, the planet held still
  the steps: Stormer-Verlet or the implicit midpoint rule, variational (Marsden and West 2001); Richardson's estimate in the Systems panel
The assumptions
  principles: A10.1 A system is its coordinates and L = T - U; A10.6 A symmetry is promised by L's form; A10.15 Interactions in a Lagrangian act at once; A0.1 One clock for everything (spec A4); A1.1 Space is a vector space (spec A1)
  limits: A5.1 Gravitation acts instantly at a distance (spec A5); A0.15 Acceleration is constant through a step
  idealizations: A0.13 A point on a line; A0.3 The system is closed (spec A7); A2.1 Mass is conserved (spec A9)
```

The report says it: h is kept to the step's error, and E = T + U moves, by the motor's work. The verdict is "evidence"
and not "promised": in these axes the t of cos(Omega t) and sin(Omega t) cancels in T only within rounding, and the
check says what it saw.

## A damped oscillator

Friction is not part of an action. The Lagrange-d'Alembert principle adds it as a generalized force from a Rayleigh
function R, here R = 1/2 b |v|^2, and the row's name marks it: `dissipation`.

<!-- include: 09_damped_oscillator.scene -->
```scene
language 1
scene "A damped oscillator"
axes 2
tier 10
step 0.001 s
theory newtonian

particle Block
  mass 0.5 kg
  place (0.2 m, 0 m)
  velocity (0 m/s, 0 m/s)
anchor Wall
  place (0 m, 0 m)
potential spring 1/2 * 8 N/m * distance(Block, Wall)^2
dissipation drag 1/2 * 0.4 kg/s * dot(Block.v, Block.v)
stop at 10 s
```

A `potential` is a function of the places and t alone, and its dimension must be an energy; a `dissipation` may read the
velocities (`Block.v`), and its dimension must be a power. The Euler-Lagrange equations become
M q_ddot = dL/dq - d/dt (dL/dq_dot)_rest - dR/dq_dot, each derivative by nested duals, and the system is stepped by RK4,
since a variational step would drop the force.

<!-- run: principles 09_damped_oscillator.scene -->
```console
$ python tools/world.py principles tests/language/tutorial/09_damped_oscillator.scene
The theory
  newtonian: Galilean relativity, absolute time (A0.1), action at a distance (A5.1); the motion is the path that makes the action stationary (A10.1).
Symmetries and what they keep (Noether)
  the world: a shift in time: promised by L alone, broken by the Rayleigh force; keeps nothing: E falls (see below); 0.16 at the start, 4.977791508e-05 at the end (drift 1 of it)
  the world: a translation along x: broken; the momentum along x is not kept
  the world: a translation along y: broken; the momentum along y is not kept
  the world: a turn about the anchor: evidence; keeps the angular momentum; 0 at the start, -0 at the end (drift 0)
  the world: E falls from 0.16 J to 4.977791508e-05 J, by 0.15995 J; the integral of 2R dt over the run is 0.15995 J (the trapezoid rule on 400 states): the Rayleigh force takes 2R of power (Lagrange-d'Alembert)
The framework's invariance
  the world: an anchor, a field held fixed, breaks translations and boosts: an idealization whose small parameter is m/M
Well-posedness
  every mass is positive: the kinetic term is positive definite
  the world: a central potential U ~ r^2 about the anchor: Bertrand's theorem gives closed bound orbits (n = -1 or 2)
The non-variational parts
  dissipation: drag. lowers E at the rate 2R (R quadratic in the velocities); breaks the time shift's promise and every momentum it touches
The regime
  v/c at most 2.3e-09 over the states read: Newtonian kinematics, its model error of order (v/c)^2 = 5.3e-18
  the steps: RK4 (a Rayleigh force is not variational); Richardson's estimate in the Systems panel
The assumptions
  principles: A10.1 A system is its coordinates and L = T - U; A10.6 A symmetry is promised by L's form; A10.15 Interactions in a Lagrangian act at once; A0.1 One clock for everything (spec A4); A1.1 Space is a vector space (spec A1)
  limits: A5.1 Gravitation acts instantly at a distance (spec A5); A0.15 Acceleration is constant through a step
  idealizations: A0.13 A point on a line; A0.3 The system is closed (spec A7); A2.1 Mass is conserved (spec A9)
```

L alone would keep E; the Rayleigh force breaks that promise, and the report checks the books: the fall of E over the
run against the integral of 2R dt, which is the power the force takes when R is quadratic in the velocities.

## The rows, and what each refuses

| row | holds | refused with |
|---|---|---|
| `theory` | the framework, `newtonian` | |
| `particle NAME` | `mass`, and `place` with `velocity`, or `place_by` | E443 (neither or both), E446 (a negative mass) |
| `anchor NAME` | `place` | |
| `coordinate NAME` | `start` and `rate`, an angle | |
| `constraint NAME LEFT = RIGHT` | an equation of the places | E444 (the start off it), E445 (no rule eliminates it) |
| `potential NAME EXPR` | U, an energy, of the places and t | E440, E441, E442 (a velocity in it) |
| `lagrangian NAME EXPR` | a term of L, of the places, velocities and t | E440, E441 |
| `dissipation NAME EXPR` | a Rayleigh function, a power | E440, E441 |

An expression names particles (their places), `P.v` (a velocity), `P.x` and `P.v.y` (components), anchors, coordinates
and `t`, and the functions `distance`, `dot`, `norm`, `sin`, `cos`, `sqrt`, `exp` and `log`; anything else is E440 or
E447. A negative mass makes the kinetic term indefinite and the energy unbounded below: the world is ill-posed, and E446
refuses it unless the program bends A2.2, as `worlds/action/NEGATIVE_MASS.scene` does to show the runaway.

## Exercises

1. Give the rod pendulum a second bob on a second rod from the first bob. Which rule does the compiler lack, and what
   does `place_by` with two coordinates need instead?
2. Run `worlds/action/KEPLER_ORBIT.scene` and `worlds/action/INVERSE_CUBE.scene` with `principles`. What does Bertrand's
   theorem say of each, and what does the run show?
3. Write two masses on a spring with no anchor and no planet. Which momenta are kept, and why is the world Galilean
   invariant?
