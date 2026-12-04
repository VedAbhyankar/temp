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
tests/language/tutorial/09_rod_pendulum.scene: 0 errors.
  tier 10, stated; the constructs need tier 10.
  axes 2; 5 calls: phase 2, 3; phase 3, 1; phase 6, 1.
  watches: none.
  defaults:
    kind none, the Scene's default (A4.4)
    turning off, the Scene's default (A6.13)
    switch off, the Scene's default (A5.1)
    integrator stormer_verlet, the world's own: H = T(p) + U(q) with M constant (A10.9)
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
  the world: a shift in time leaves L unchanged by its form (promised, A10.6), so it keeps E = T + U, the energy: -7.85617939 at the start, -7.856179505 at the end (drift 1.5e-08 of it)
  the world: a shift of the angle Bob.theta changes L, so the momentum conjugate to Bob.theta is not kept
The framework's invariance
  the world: the planet, a field held fixed, breaks translations and boosts: an idealization whose small parameter is m/M
Well-posedness
  every mass is positive: the kinetic term is positive definite
Constraints
  a holonomic constraint: rod: |Bob - Pivot| = l, eliminated by the angle Bob.theta; ideal, it does no work in a virtual displacement (d'Alembert)
The non-variational parts
  none: the world is variational whole
The regime
  theory     Newtonian
  precision  2.95e-06 m, the step's reach, the largest |a| dt^2/2 over the run (dt = 0.001 s)
  Newtonian: m/M ≤ 1.7e-25, so the correction is 1.7e-25 (2e-25 m over 1.22 m), below the 2.9e-06 m precision [an idealization within the node]
  Newtonian: h/R ≤ 1.6e-07, so the correction is 3.1e-07 (3.8e-07 m over 1.22 m), below the 2.9e-06 m precision [an idealization within the node]
  Newtonian: v/c ≤ 6.6e-09, so the correction is 1.1e-17 (1.3e-17 m over 1.22 m), below the 2.9e-06 m precision [Newtonian to post-Newtonian]
  Newtonian: |U|/(m c^2) ≤ 7e-10, so the correction is of order 7e-10 (8.5e-10 m over 1.22 m), below the 2.9e-06 m precision [Newtonian to post-Newtonian]
  Newtonian: |U|/(m c^2) ≤ 7e-10, so the correction is of order 4.8e-19 (5.9e-19 m over 1.22 m), below the 2.9e-06 m precision [post-Newtonian to classical fields]
  Newtonian: v/c ≤ 6.6e-09, so the correction is of order 1.9e-33 (2.3e-33 m over 1.22 m), below the 2.9e-06 m precision [post-Newtonian to classical fields]
  Newtonian: hbar t/(m L^2) ≤ 1.4e-34, so the correction is 7.1e-35 (8.7e-35 m over 1.22 m), below the 2.9e-06 m precision [classical fields to the Core Theory]
  the steps: Stormer-Verlet, variational (Marsden and West 2001): H = T(p) + U(q), M constant; Richardson's estimate in the Systems panel
The assumptions
  principles: A10.1 A system is its coordinates and L = T - U; A0.1 One clock for everything (spec A4); A0.4 Motion is deterministic (spec A8); A1.1 Space is a vector space (spec A1); A2.2 Mass is inertia, a surely positive number of kilograms; A10.6 A symmetry is promised by L's form; A10.4 L is quadratic in the velocities; constraints are holonomic; A5.3 Gravitation is G m1 m2 over r squared; A5.4 A force is the negative gradient of its potential
  limits: A5.1 Gravitation acts instantly at a distance (spec A5); A10.15 Interactions in a Lagrangian act at once
  idealizations: A2.1 Mass is conserved (spec A9); A0.3 The system is closed (spec A7)
  the steps: stormer-verlet (A10.9 Stormer-Verlet only for a separable H; A10.7 A symplectic step is checked)
  idealization: Bob, a point in a plane: no size, shape or spin
  idealization: the planet held still and its pull felt at once (A5.1), its small parameters in the regime above
  idealization: Pivot held fixed, of infinite mass
  closed in energy, not in momentum: Pivot and the planet, held still, is a static field that does no work over the run, and takes the momentum the bodies lose
  idealization: a rod is rigid, so a push travels along it at once (an infinite speed of sound)
```

A shift in time leaves L as it was, so Noether's theorem keeps the energy E = T + U, and the run keeps it to the step's
error. A shift of the angle changes U, since the bob rises as it swings, so the angle's momentum is not kept. The planet
is held still: an idealization whose small parameter, m/M, the report computes. The rod is rigid, so a push travels
along it at once.

The start must lie on the constraint. A rod 1.2 m long with the bob 1 m from the pivot is refused.

<!-- include: 09_rod_too_long.scene -->
```scene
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
tests/language/tutorial/09_rod_too_long.scene:13:12-43: error E444: Bob does not start on the constraint: |r| = 1 ± 4.5e-16 m against 1.2 ± 2.7e-16 m, r . v = 0 m^2/s.
  help: start the particle at the rod's length from its anchor, moving across the rod.
tests/language/tutorial/09_rod_too_long.scene: 1 errors.
```

## A bead on a turning hoop

Where no rule eliminates a constraint, the program names the coordinate and writes the place as a function of it and
of the time. A bead slides on a hoop of radius 0.2 m that a motor turns about its upright diameter at 10 rad/s.

<!-- include: 09_turning_hoop.scene -->
```scene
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
  the world: a shift in time leaves L unchanged at every state judged (evidence, A10.13), so it keeps h, the Jacobi integral (not E: the constraint moves): -0.1091654544 at the start, -0.1091653602 at the end (drift 8.6e-07 of it)
  the world: a shift of the angle theta changes L, so the momentum conjugate to theta is not kept
  the world: E = T + U is not kept, -0.06319568499 J at the start and 0.08376180639 J at the end: the constraint moves, and the motor that moves Bead's constraint (its place_by holds t) does work on the body
The framework's invariance
  the world: the planet, a field held fixed, breaks translations and boosts: an idealization whose small parameter is m/M
Well-posedness
  every mass is positive: the kinetic term is positive definite
Constraints
  Bead's place_by: a holonomic constraint written by its coordinates; it moves with t (rheonomic), so its motor does work and h, not E, is kept
The non-variational parts
  none: the world is variational whole
The regime
  theory     Newtonian
  precision  1.92e-05 m, the step's reach, the largest |a| dt^2/2 over the run (dt = 0.001 s)
  Newtonian: m/M ≤ 8.4e-27, so the correction is 8.4e-27 (4.7e-27 m over 0.565 m), below the 1.9e-05 m precision [an idealization within the node]
  Newtonian: h/R ≤ 2.8e-08, so the correction is 5.5e-08 (3.1e-08 m over 0.565 m), below the 1.9e-05 m precision [an idealization within the node]
  Newtonian: v/c ≤ 6.8e-09, so the correction is 1.1e-17 (6.5e-18 m over 0.565 m), below the 1.9e-05 m precision [Newtonian to post-Newtonian]
  Newtonian: |U|/(m c^2) ≤ 7e-10, so the correction is of order 7e-10 (3.9e-10 m over 0.565 m), below the 1.9e-05 m precision [Newtonian to post-Newtonian]
  Newtonian: |U|/(m c^2) ≤ 7e-10, so the correction is of order 4.8e-19 (2.7e-19 m over 0.565 m), below the 1.9e-05 m precision [post-Newtonian to classical fields]
  Newtonian: v/c ≤ 6.8e-09, so the correction is of order 2.1e-33 (1.2e-33 m over 0.565 m), below the 1.9e-05 m precision [post-Newtonian to classical fields]
  Newtonian: hbar t/(m L^2) ≤ 1.3e-32, so the correction is 6.6e-33 (3.7e-33 m over 0.565 m), below the 1.9e-05 m precision [classical fields to the Core Theory]
  the steps: the implicit midpoint rule, variational (Marsden and West 2001): M depends on q; Richardson's estimate in the Systems panel
The assumptions
  principles: A10.1 A system is its coordinates and L = T - U; A0.1 One clock for everything (spec A4); A0.4 Motion is deterministic (spec A8); A1.1 Space is a vector space (spec A1); A2.2 Mass is inertia, a surely positive number of kilograms; A10.6 A symmetry is promised by L's form; A10.4 L is quadratic in the velocities; constraints are holonomic; A5.3 Gravitation is G m1 m2 over r squared; A5.4 A force is the negative gradient of its potential
  limits: A5.1 Gravitation acts instantly at a distance (spec A5); A10.15 Interactions in a Lagrangian act at once
  idealizations: A2.1 Mass is conserved (spec A9)
  the steps: implicit-midpoint (A10.8 An implicit step is proven by Krawczyk's test; A10.7 A symplectic step is checked)
  idealization: Bead, a point in space: no size, shape or spin
  an open system: the motor that moves Bead's constraint (its place_by holds t) does work on Bead, so the energy of the bodies is not kept
  idealization: the planet held still and its pull felt at once (A5.1), its small parameters in the regime above
  idealization: a place_by is an ideal holonomic constraint: the wire is frictionless and does no work in a virtual displacement (d'Alembert)
```

The report says it: h is kept to the step's error, and E = T + U moves, by the motor's work. The verdict is "evidence"
and not "promised": in these axes the t of cos(Omega t) and sin(Omega t) cancels in T only within rounding, and the
check says what it saw.

## A damped oscillator

Friction is not part of an action. The Lagrange-d'Alembert principle adds it as a generalized force from a Rayleigh
function R, here R = 1/2 b |v|^2, and the row's name marks it: `dissipation`.

<!-- include: 09_damped_oscillator.scene -->
```scene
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
  the world: a shift in time leaves L unchanged by its form (promised, A10.6), but the Rayleigh force breaks it, so it keeps nothing: E falls (below): 0.16 at the start, 4.977791508e-05 at the end (drift 1 of it)
  the world: a translation along x changes L, so the momentum along x is not kept
  the world: a translation along y changes L, so the momentum along y is not kept
  the world: a turn about the anchor leaves L unchanged at every state judged (evidence, A10.13), so it keeps the angular momentum: 0 at the start, -0 at the end (drift 0)
  the world: E falls from 0.16 J to 4.977791508e-05 J, by 0.15995 J; the integral of 2R dt over the run is 0.15995 J (the trapezoid rule on 400 states): the Rayleigh force takes 2R of power (Lagrange-d'Alembert)
The framework's invariance
  the world: an anchor, a field held fixed, breaks translations and boosts: an idealization whose small parameter is m/M
Well-posedness
  every mass is positive: the kinetic term is positive definite
  the world: a central potential U ~ r^2 about the anchor: Bertrand's theorem gives closed bound orbits (n = -1 or 2)
Constraints
  none: every particle is free
The non-variational parts
  dissipation: drag. lowers E at P = q_dot . dR/dq_dot (2R where R is quadratic in the velocities, R where it is of degree one); breaks the time shift's promise and every momentum it touches; the energy goes into the surroundings
The regime
  theory     Newtonian
  precision  1.6e-06 m, the step's reach, the largest |a| dt^2/2 over the run (dt = 0.001 s)
  Newtonian: m/M not read
  Newtonian: h/R not read
  Newtonian: v/c ≤ 2.3e-09, so the correction is 1.3e-18 (4.6e-19 m over 0.346 m), below the 1.6e-06 m precision [Newtonian to post-Newtonian]
  Newtonian: |U|/(m c^2) ≤ 3.6e-18, so the correction is of order 3.6e-18 (1.2e-18 m over 0.346 m), below the 1.6e-06 m precision [Newtonian to post-Newtonian]
  Newtonian: |U|/(m c^2) ≤ 3.6e-18, so the correction is of order 1.3e-35 (4.4e-36 m over 0.346 m), below the 1.6e-06 m precision [post-Newtonian to classical fields]
  Newtonian: v/c ≤ 2.3e-09, so the correction is of order 2.8e-35 (9.7e-36 m over 0.346 m), below the 1.6e-06 m precision [post-Newtonian to classical fields]
  Newtonian: hbar t/(m L^2) ≤ 1.8e-32, so the correction is 8.8e-33 (3.1e-33 m over 0.346 m), below the 1.6e-06 m precision [classical fields to the Core Theory]
  the steps: RK4, not variational: a variational step would drop the Rayleigh force or needs a positive M; Richardson's estimate in the Systems panel
The assumptions
  principles: A10.1 A system is its coordinates and L = T - U; A0.1 One clock for everything (spec A4); A0.4 Motion is deterministic (spec A8); A1.1 Space is a vector space (spec A1); A2.2 Mass is inertia, a surely positive number of kilograms; A10.6 A symmetry is promised by L's form; A10.4 L is quadratic in the velocities; constraints are holonomic
  limits: A10.15 Interactions in a Lagrangian act at once
  idealizations: A2.1 Mass is conserved (spec A9)
  the steps: rk4 (A10.10 Truncation is estimated, and proven for a linear system)
  idealization: Block, a point in a plane: no size, shape or spin
  an open system: the Rayleigh force, the drag of a medium outside the bodies, does work on the bodies, so the energy of the bodies is not kept
  idealization: Wall held fixed, of infinite mass
```

L alone would keep E; the Rayleigh force breaks that promise, and the report checks the books: the fall of E over the
run against the integral of 2R dt, which is the power the force takes when R is quadratic in the velocities.

## The tree of theories

Newtonian mechanics is a limit: of special relativity as v/c goes to 0, of general relativity as the field weakens, of
the quantum theory as hbar goes to 0. Each limit drops a term, and the first term it drops is the model error of the
cheaper theory. `theory FILE` reads the run's states, computes each limit's small parameter, and names the cheapest
theory whose every dropped term, times the motion's extent, stays below the length the run resolves.

<!-- include: 09_fast_particle.scene -->
```scene
scene "A fast particle"
  description "A 1 kg particle at half the speed of light, coasting for a microsecond."
  no_evidence "a made-up particle that tests the tree of theories"

tier 10

axes 2
step 0.0000001 s
theory newtonian

particle Probe
  mass 1 kg
  place (0 m, 0 m)
  velocity (149896229 m/s, 0 m/s)

stop at 0.000001 s
```

<!-- run: theory 09_fast_particle.scene -->
```console
$ python tools/world.py theory tests/language/tutorial/09_fast_particle.scene
the theory: special-relativistic (special-relativistic mechanics)
the precision: 3.33e-14 m, the binary64 resolution of the motion's extent, extent x 2^-52
  not Newtonian: v/c reaches 0.5, so its correction 0.062 of the motion's 150 m is 9.4 m, above the 3.3e-14 m precision; special-relativistic is needed
  not post-Newtonian: v/c reaches 0.5, so its correction 0.062 of the motion's 150 m is 9.4 m, above the 3.3e-14 m precision; special-relativistic is needed
  special-relativistic: |U|/(m c^2) ≤ 0, so the correction is of order 0 (0 m over 150 m), below the 3.3e-14 m precision [special-relativistic to classical fields]
  special-relativistic: hbar t/(m L^2) ≤ 4.7e-45, so the correction is 2.3e-45 (3.5e-43 m over 150 m), below the 3.3e-14 m precision [classical fields to the Core Theory]
warning: the program names Newtonian, cheaper than special-relativistic: it accepts an error of 9.4 m, above the 3.3e-14 m precision
```

At half the speed of light the kinetic energy's first relativistic term, (v/c)^2/4 of 1/2 m v^2, is 6 % of it: the
estimate rules Newton out. `--verify` runs the program in each theory the engine steps it in and measures them apart.

<!-- run: theory --verify 09_fast_particle.scene -->
```console
$ python tools/world.py theory --verify tests/language/tutorial/09_fast_particle.scene
theory                stepped  measured m  estimated m  vs
Newtonian             yes      0           9.37         special-relativistic
special-relativistic  yes      -           -            -
observable  each particle's place over the run (momenta and energies differ apart from it)
precision  3.33e-14 m  the binary64 resolution of the motion's extent, extent x 2^-52
chosen     Newtonian  (by measurement)
```

The coasting particle's place is v t in both theories, so the measured difference is 0 m: the estimate bounds the
energy's correction, and a place that never accelerates never feels it.

A world written `theory adaptive` with a `precision` share is stepped in the cheapest theory whose domain holds its
state, and handed up an edge mid-run where the dropped term reaches the share. A probe pushed by a constant force starts
Newtonian and crosses to special relativity where (v/c)^2/4 reaches 1 %, at v/c = 0.2.

<!-- include: 09_probe.scene -->
```scene
scene "A probe pushed past 0.3 c"
  description "A 1000 kg probe pushed from rest by a constant 1e11 N in empty space: it starts Newtonian, and where (v/c)^2/4 reaches the run's precision share of 1 % it is handed over to special relativity, whose momentum gamma m v grows without bound while v stays below c; at 3 s it moves at 0.707 c, where Newton's law would have reached c."
  no_evidence "an idealized probe with the scenario's own numbers: a constant force in the frame of the start, no exhaust, no gravity"

tier 10

axes 2
step 0.001 s
theory adaptive
  precision 0.01

particle Probe
  mass 1000 kg
  place (0 m, 0 m)
  velocity (0 m/s, 0 m/s)
potential push dot((-1e11 N, 0 N), Probe)

stop at 3 s
```

<!-- run: theory --map 09_probe.scene -->
```console
$ python tools/world.py theory --map tests/language/tutorial/09_probe.scene
subsystem  theory                from s  to s  margin at end
Probe      newtonian             0       0.6   0.9986 (v/c)
Probe      special_relativistic  0.6     3     8.79e+51 (hbar t/(m L^2))
crossing    t 0.599586 s                                   step 0.599..0.6 s  estimate
edge        newtonian -> special_relativistic              v/c 0.2001
correction  0.01001                                        share 0.01         margin 1.002 -> 0.9986
map         q and p carry over; v = p/sqrt(m^2 + p^2/c^2)  p x 1              v x 0.980555
```

The places and the momentum carry over at the crossing: under one force, p = F t in both theories. The new theory
derives the velocity, v = p/sqrt(m^2 + p^2/c^2), so v drops by 2 %. After the crossing, d(gamma m v)/dt = F holds the
probe below c. At 3 s it moves at 0.707 c, the exact value for a constant force. Newton's law gives c.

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
