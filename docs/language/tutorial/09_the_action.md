# 9. The action

The chapters before this one wrote a body with its place, its velocity and its acceleration, and the Scene moved it.
Mechanics has a second way to state a world. Name its coordinates, write its Lagrangian L = T - U and state its constraints. Hamilton's principle then gives the motion: the path along which the action, the integral of L over time, is stationary. The scene language writes a world in that form too. The compiler reduces it to one record of the
action, derives the equations of motion from it by nested dual numbers, and reports what the world keeps and why. This
chapter writes a pendulum without an angle, a bead on a turning hoop, and a damped oscillator, and reads the principles
report of each.

Each program of Tiers 0 and 1 lowers through the same record. A body with a given acceleration (`kinematics on`) is a point in a uniform field, L = 1/2 |v|^2 + a . x per unit mass. `planet earth` is the pull of the planet as a term of U. The new rows
below are for worlds the old rows cannot write.

## A pendulum made by a rod

A pendulum is a bob held at a fixed distance from a pivot. The program states exactly that: a particle, an anchor, and
a constraint between them.

<!-- include: 09_rod_pendulum.scene -->
```scene
scene "A pendulum made by a rod"

tier 10

axes 2
step 0.001 s
planet earth
theory newtonian

body Bob
  mass 1 kg
  place (0.6 m, -0.8 m)
  velocity (0 m/s, 0 m/s)
anchor Pivot
  place (0 m, 0 m)
constraint rod distance(Bob, Pivot) = 1 m

stop at 2 s
```

`theory newtonian` names the framework: Galilean relativity, one clock for everything, forces that act at a distance at
once. A `body` in a world of laws is a point with a mass (rule 6.2.2a); its place and velocity are vectors of the scene's axes. An `anchor` is a fixed
place. The `constraint` holds an equation of the places: the bob stays 1 m from the pivot. No angle is written. The compiler finds a particle at a set distance from an anchor in a plane. It removes the constraint with one generalized coordinate: the angle `Bob.theta` from straight down. The bob is at Pivot + (1 m)(sin theta, -cos theta).
The planet's pull becomes a term of U on the bob.

<!-- run: stage check 09_rod_pendulum.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/09_rod_pendulum.scene
tests/language/tutorial/09_rod_pendulum.scene: 0 errors.
```

The principles report reads the world's action and checks each claim over the run.

<!-- run: principles 09_rod_pendulum.scene -->
```console
$ python tools/world.py principles tests/language/tutorial/09_rod_pendulum.scene
The theory
  theory       newtonian
  relativity   Galilean, absolute time (A0.1)
  interaction  action at a distance (A5.1)
  motion       stationary action (A10.1)
Symmetries and what they keep (Noether)
  body       symmetry                      verdict         keeps            start     stop      drift   note
  the world  shift in time                 promised A10.6  E                -7.85618  -7.85618  1.5e-8  -
  the world  shift of the angle Bob.theta  broken          not p_Bob.theta  -         -         -       -
The framework's invariance
  body       Galilean  breaks                note
  the world  no        translations, boosts  planet held fixed; idealization, small parameter m/M
Phase space (Hamilton)
  H  p . q_dot - L at p = dL/dq_dot, Legendre transform of L (A10.5)
  body       H start J  H stop J  drift   kept  H is
  the world  -7.85618   -7.85618  1.5e-8  kept  = T + U = E: no t in the places, T quadratic in q_dot
  step         stormer-verlet, h = 0.001 s
  defect       max |Phi^T Omega Phi - Omega| = 0 at the start; rounding 3.6e-15 (estimate): symplectic (A10.7)
  det Phi - 1  0
  Liouville  loop of 32 states about the start in (q1, p1), 200 steps: area 1.2373e-5 -> 1.2373e-5 J s; Richardson change -7.8e-13 of it, bound 1.1e-11 (rule's error + 200 x 16 EPS, estimate): kept within the bound (Liouville)
Well-posedness
  masses  all positive: T positive definite
Constraints
  kind       what                                                       effect
  holonomic  rod: |Bob - Pivot| = l, eliminated by the angle Bob.theta  ideal: no work in a virtual displacement (d'Alembert)
The non-variational parts
  none  the world is variational whole
The regime
  theory     Newtonian
  precision  2.9e-6 m, step reach max |a| dt²/2, dt = 0.001 s
  steps      Stormer-Verlet, variational (Marsden and West 2001): H = T(p) + U(q), M constant; Richardson's estimate in the Systems panel
  Newtonian (ideal.): m/M ≤ 1.7e-25, error 2e-25 m
  Newtonian (ideal.): h/R ≤ 1.6e-7, error 3.8e-7 m
  Newtonian→post-Newtonian: v/c ≤ 6.6e-9, error 1.3e-17 m
  Newtonian→post-Newtonian: |U|/(m c^2) ≤ 7e-10, error 8.5e-10 m
  post-Newtonian→classical fields: |U|/(m c^2) ≤ 7e-10, error 5.9e-19 m
  post-Newtonian→classical fields: v/c ≤ 6.6e-9, error 2.3e-33 m
  classical fields→the Core Theory: hbar t/(m L^2) ≤ 1.4e-34, error 8.7e-35 m
The assumptions
  kind          id           assumption
  principle     A10.1        A system is its coordinates and L = T - U
  principle     A0.1         One clock for everything (spec A4)
  principle     A0.4         Motion is deterministic (spec A8)
  principle     A1.1         Space is a vector space (spec A1)
  principle     A2.2         Mass is inertia, a surely positive number of kilograms
  principle     A10.6        A symmetry is promised by L's form
  principle     A10.4        L is quadratic in the velocities; constraints are holonomic
  principle     A5.3         Gravitation is G m1 m2 over r squared
  principle     A5.4         A force is the negative gradient of its potential
  limit         A5.1         Gravitation acts instantly at a distance (spec A5)
  limit         A10.15       Interactions in a Lagrangian act at once
  idealization  A2.1         Mass is conserved (spec A9)
  idealization  A0.3         The system is closed (spec A7)
  steps         A10.9 A10.7  stormer-verlet
  idealization  -            Bob: a point in a plane, no size, shape or spin
  idealization  A5.1         planet held still, its pull felt at once; small parameters in the regime
  idealization  -            Pivot held fixed, infinite mass
  closed in E   -            Pivot and the planet, held still: a static field, no work over the run; it takes the momentum the bodies lose
  idealization  -            rod rigid: a push travels at once (infinite speed of sound)
```

A shift in time leaves L as it was, so Noether's theorem keeps the energy E = T + U, and the run keeps it to the step's
error. A shift of the angle changes U, since the bob rises as it swings, so the angle's momentum is not kept. The planet
is held still: an idealization whose small parameter, m/M, the report computes. The rod is rigid, so a push travels
along it at once.

The start must lie on the constraint. The compiler refuses a rod 1.2 m long with the bob 1 m from the pivot.

<!-- include: 09_error_rod_too_long.scene -->
```scene
scene "A rod too long"
axes 2
tier 10
planet earth
theory newtonian

body Bob
  mass 1 kg
  place (0.6 m, -0.8 m)
  velocity (0 m/s, 0 m/s)
anchor Pivot
  place (0 m, 0 m)
constraint rod distance(Bob, Pivot) = 1.2 m
stop at 1 s
```

<!-- run: stage check 09_error_rod_too_long.scene -->
```console
$ python tools/world.py stage check tests/language/tutorial/09_error_rod_too_long.scene
tests/language/tutorial/09_error_rod_too_long.scene:13:12-43: error E444: Bob does not start on the constraint: |r| = 1 ± 4.5e-16 m against 1.2 ± 2.7e-16 m, r . v = 0 m^2/s (rule 6.3.4).
  help: start the particle at the rod's length from its anchor, moving across the rod.
tests/language/tutorial/09_error_rod_too_long.scene: 1 errors.
```

## A bead on a turning hoop

Where no rule eliminates a constraint, the program names the coordinate and writes the place as a function of it and
of the time. A bead slides on a hoop of radius 0.2 m that a motor turns about its upright diameter at 10 rad/s.

<!-- include: 09_turning_hoop.scene -->
```scene
scene "A bead on a turning hoop"

tier 10

axes 3
step 0.001 s
planet earth
theory newtonian

coordinate theta
  start 0.5 rad
  rate 0 rad/s
body Bead
  mass 0.05 kg
  place = (0.2 m * sin(theta) * cos(10 rad/s * t), -0.2 m * cos(theta), 0.2 m * sin(theta) * sin(10 rad/s * t))

stop at 2 s
```

The place holds t: the constraint moves. The kinetic energy is then T = 1/2 m R^2 (theta_dot^2 + Omega^2 sin^2 theta),
and the work the motor does on the bead enters it. L still holds no t of its own, so a shift in time is still a symmetry. The quantity that it keeps is the Jacobi integral h = sum q_dot dL/dq_dot - L. Here h is not E.

<!-- run: principles 09_turning_hoop.scene -->
```console
$ python tools/world.py principles tests/language/tutorial/09_turning_hoop.scene
The theory
  theory       newtonian
  relativity   Galilean, absolute time (A0.1)
  interaction  action at a distance (A5.1)
  motion       stationary action (A10.1)
Symmetries and what they keep (Noether)
  body       symmetry                  verdict          keeps                                    start       stop       drift   note
  the world  shift in time             evidence A10.13  h (Jacobi; not E: the constraint moves)  -0.109165   -0.109165  8.6e-7  -
  the world  shift of the angle theta  broken           not p_theta                              -           -          -       -
  the world  E = T + U                 not kept         E                                        -0.0631957  0.0837618  -       the constraint moves; motor of Bead's place = r(q, t) (holds t) does work
The framework's invariance
  body       Galilean  breaks                note
  the world  no        translations, boosts  planet held fixed; idealization, small parameter m/M
Phase space (Hamilton)
  H  p . q_dot - L at p = dL/dq_dot, Legendre transform of L (A10.5)
  body       H start J  H stop J   drift   kept  H is
  the world  -0.109165  -0.109165  8.6e-7  kept  Jacobi T2 - T0 + U; E = -0.0631957 J differs: the places hold t
  step         implicit-midpoint, h = 0.001 s
  defect       max |Phi^T Omega Phi - Omega| = 0 at the start; rounding 3.6e-15 (estimate): symplectic (A10.7)
  det Phi - 1  -2.2e-16
  Liouville  loop of 32 states about the start in (q1, p1), 200 steps: area 6.52271e-8 -> 6.52271e-8 J s; Richardson change -1e-9 of it, bound 1.5e-8 (rule's error + 200 x 16 EPS, estimate): kept within the bound (Liouville)
Well-posedness
  masses  all positive: T positive definite
Constraints
  kind       what                    effect
  holonomic  Bead's place = r(q, t)  moves with t (rheonomic): the motor does work, h kept, not E
The non-variational parts
  none  the world is variational whole
The regime
  theory     Newtonian
  precision  1.9e-5 m, step reach max |a| dt²/2, dt = 0.001 s
  steps      implicit midpoint, variational (Marsden and West 2001): M depends on q; Richardson's estimate in the Systems panel
  Newtonian (ideal.): m/M ≤ 8.4e-27, error 4.7e-27 m
  Newtonian (ideal.): h/R ≤ 2.8e-8, error 3.1e-8 m
  Newtonian→post-Newtonian: v/c ≤ 6.8e-9, error 6.5e-18 m
  Newtonian→post-Newtonian: |U|/(m c^2) ≤ 7e-10, error 3.9e-10 m
  post-Newtonian→classical fields: |U|/(m c^2) ≤ 7e-10, error 2.7e-19 m
  post-Newtonian→classical fields: v/c ≤ 6.8e-9, error 1.2e-33 m
  classical fields→the Core Theory: hbar t/(m L^2) ≤ 1.3e-32, error 3.7e-33 m
The assumptions
  kind          id           assumption
  principle     A10.1        A system is its coordinates and L = T - U
  principle     A0.1         One clock for everything (spec A4)
  principle     A0.4         Motion is deterministic (spec A8)
  principle     A1.1         Space is a vector space (spec A1)
  principle     A2.2         Mass is inertia, a surely positive number of kilograms
  principle     A10.6        A symmetry is promised by L's form
  principle     A10.4        L is quadratic in the velocities; constraints are holonomic
  principle     A5.3         Gravitation is G m1 m2 over r squared
  principle     A5.4         A force is the negative gradient of its potential
  limit         A5.1         Gravitation acts instantly at a distance (spec A5)
  limit         A10.15       Interactions in a Lagrangian act at once
  idealization  A2.1         Mass is conserved (spec A9)
  steps         A10.8 A10.7  implicit-midpoint
  idealization  -            Bead: a point in space, no size, shape or spin
  open system   -            motor of Bead's place = r(q, t) (holds t) does work on Bead: the bodies' energy not kept
  idealization  A5.1         planet held still, its pull felt at once; small parameters in the regime
  idealization  -            place = r(q, t): an ideal holonomic constraint: frictionless, no work in a virtual displacement (d'Alembert)
```

The report says it: h is kept to the step's error, and E = T + U moves, by the motor's work. The verdict is "evidence" and not "promised". In these axes the t of cos(Omega t) and sin(Omega t) cancels in T only within rounding. The check reports what it found.

## A damped oscillator

Friction is not part of an action. The Lagrange-d'Alembert principle adds it as a generalized force from a Rayleigh
function R, here R = 1/2 b |v|^2, and the row's name marks it: `dissipation`.

<!-- include: 09_damped_oscillator.scene -->
```scene
scene "A damped oscillator"

tier 10

axes 2
step 0.001 s
theory newtonian

body Block
  mass 0.5 kg
  place (0.2 m, 0 m)
  velocity (0 m/s, 0 m/s)
anchor Wall
  place (0 m, 0 m)
potential spring = 1 / 2 * 8 N/m * distance(Block, Wall)^2
dissipation drag = 1 / 2 * 0.4 kg/s * dot(Block.v, Block.v)

stop at 10 s
```

A `potential` is a function of the places and t only, and its dimension must be an energy. A `dissipation` can read the velocities (`Block.v`), and its dimension must be a power. The Euler-Lagrange equations become M q_ddot = dL/dq - d/dt (dL/dq_dot)_rest - dR/dq_dot, each derivative by nested duals. RK4 steps the system, because a variational step would drop the force.

<!-- run: principles 09_damped_oscillator.scene -->
```console
$ python tools/world.py principles tests/language/tutorial/09_damped_oscillator.scene
The theory
  theory       newtonian
  relativity   Galilean, absolute time (A0.1)
  interaction  action at a distance (A5.1)
  motion       stationary action (A10.1)
Symmetries and what they keep (Noether)
  body       symmetry               verdict                              keeps                                                     start  stop        drift  note
  the world  shift in time          promised A10.6 + Rayleigh breaks it  nothing: dE/dt = -2R, Rayleigh force (E falls for b > 0)  0.16   4.97779e-5  1      -
  the world  translation along x    broken                               not p_x                                                   -      -           -      -
  the world  translation along y    broken                               not p_y                                                   -      -           -      -
  the world  turn about the anchor  evidence A10.13                      J (angular momentum)                                      0      -0          abs 0  -
  the world  Rayleigh work          non-variational                      E                                                         0.16   4.97779e-5  -      E falls 0.15995 J; int 2R dt = 0.15995 J (trapezoid, 400 states)
The framework's invariance
  body       Galilean  breaks                note
  the world  no        translations, boosts  anchor held fixed; idealization, small parameter m/M
Phase space (Hamilton)
  H  p . q_dot - L at p = dL/dq_dot, Legendre transform of L (A10.5)
  body       H start J  H stop J    drift  kept      H is
  the world  0.16       4.97779e-5  1      not kept  = T + U = E: no t in the places, T quadratic in q_dot
  step         rk4, h = 0.001 s
  defect       max |Phi^T Omega Phi - Omega| = 0.0008 at the start; rounding 1.4e-14 (estimate): NOT symplectic
  det Phi - 1  -0.0016
  Liouville  loop of 32 states about the start in (q1, p1), 200 steps: area 1.24858e-6 -> 1.06397e-6 J s; Richardson change -0.15 of it, bound 0.00011 (rule's error + 200 x 16 EPS, estimate): falls: the Rayleigh force contracts phase space
Well-posedness
  masses    all positive: T positive definite
  Bertrand  the world: U ~ r^2 about the anchor: closed bound orbits (n = -1 or 2)
Constraints
  none  every particle is free
The non-variational parts
  kind         what  effect
  dissipation  drag  dE/dt = -q_dot . dR/dq_dot (2R for R quadratic, R for degree one); breaks the time shift and the momenta it touches; E goes into the surroundings
The regime
  theory     Newtonian
  precision  1.6e-6 m, step reach max |a| dt²/2, dt = 0.001 s
  steps      RK4 (non-variational): a variational step drops the Rayleigh force or needs a positive M; Richardson's estimate in the Systems panel
  Newtonian→post-Newtonian: v/c ≤ 2.3e-9, error 4.6e-19 m
  Newtonian→post-Newtonian: |U|/(m c^2) ≤ 3.6e-18, error 1.2e-18 m
  post-Newtonian→classical fields: |U|/(m c^2) ≤ 3.6e-18, error 4.4e-36 m
  post-Newtonian→classical fields: v/c ≤ 2.3e-9, error 9.7e-36 m
  classical fields→the Core Theory: hbar t/(m L^2) ≤ 1.8e-32, error 3.1e-33 m
The assumptions
  kind          id      assumption
  principle     A10.1   A system is its coordinates and L = T - U
  principle     A0.1    One clock for everything (spec A4)
  principle     A0.4    Motion is deterministic (spec A8)
  principle     A1.1    Space is a vector space (spec A1)
  principle     A2.2    Mass is inertia, a surely positive number of kilograms
  principle     A10.6   A symmetry is promised by L's form
  principle     A10.4   L is quadratic in the velocities; constraints are holonomic
  limit         A10.15  Interactions in a Lagrangian act at once
  idealization  A2.1    Mass is conserved (spec A9)
  steps         A10.10  rk4
  idealization  -       Block: a point in a plane, no size, shape or spin
  open system   -       Rayleigh force, drag of a medium outside does work on the bodies: the bodies' energy not kept
  idealization  -       Wall held fixed, infinite mass
```

L alone would keep E. The Rayleigh force breaks that promise, and the report checks the balance. It compares the fall of E over the run with the integral of 2R dt: the power that the force takes when R is quadratic in the velocities.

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

body Probe
  mass 1 kg
  place (0 m, 0 m)
  velocity (149896229 m/s, 0 m/s)

stop at 0.000001 s
```

<!-- run: theory 09_fast_particle.scene -->
```console
$ python tools/world.py theory tests/language/tutorial/09_fast_particle.scene
theory     special-relativistic
precision  3.3e-14 m  (binary64 resolution, extent × 2^-52)
edge                                   param           max      correction  error
special-relativistic→classical fields  |U|/(m c^2)     0        0           0 m
classical fields→the Core Theory       hbar t/(m L^2)  4.7e-45  2.3e-45     3.5e-43 m
ruled out       param  max  why
Newtonian       v/c    0.5  error 9.4 m > 3.3e-14 m
post-Newtonian  v/c    0.5  error 9.4 m > 3.3e-14 m
warning  program names Newtonian; error 9.4 m > 3.3e-14 m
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
precision  3.33e-14 m  binary64 resolution, extent × 2^-52
chosen     Newtonian  (by measurement)
```

The place of the coasting particle is v t in the two theories, so the measured difference is 0 m. The estimate bounds the correction to the energy. A place with no acceleration does not feel that correction.

A world with `theory adaptive` and a `precision` share steps in the cheapest theory whose domain holds its state. Where the dropped term reaches the share, the run hands the world up an edge. A probe pushed by a constant force starts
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

body Probe
  mass 1000 kg
  place (0 m, 0 m)
  velocity (0 m/s, 0 m/s)
potential push = dot((-1e11 N, 0 N), Probe)

stop at 3 s
```

<!-- run: theory --map 09_probe.scene -->
```console
$ python tools/world.py theory --map tests/language/tutorial/09_probe.scene
subsystem  theory                from s  to s  margin at end              model error
Probe      newtonian             0       0.6   0.9986 (v/c)               0.01 (v/c, first omitted term)
Probe      special_relativistic  0.6     3     8.79e+51 (hbar t/(m L^2))  9.72e-53 (hbar t/(m L^2), first omitted term)
crossing    Probe at t 0.599586 s                          step 0.599..0.6 s  estimate
edge        newtonian -> special_relativistic              v/c 0.2001
correction  0.01001                                        share 0.01         margin 1.002 -> 0.9986
map         q and p carry over; v = p/sqrt(m^2 + p^2/c^2)  p x 1              v x 0.980555
H           0 -> -1.76727e+16 J                            jump -1.767e+16 J  0.009818 of p^2/2m (the edge's model error)
```

The places and the momentum carry over at the crossing: under one force, p = F t in both theories. The new theory
derives the velocity, v = p/sqrt(m^2 + p^2/c^2), so v drops by 2 %. After the crossing, d(gamma m v)/dt = F holds the
probe below c. At 3 s it moves at 0.707 c, the exact value for a constant force. Newton's law gives c.

## The rows, and what each refuses

| row | holds | refused with |
|---|---|---|
| `theory` | the framework, `newtonian` | |
| `body NAME` (in a world of laws) | `mass`, and `place` with `velocity`, or `place =` | E443 (neither or both), E446 (a negative mass) |
| `anchor NAME` | `place` | |
| `coordinate NAME` | `start` and `rate`, an angle | |
| `constraint NAME LEFT = RIGHT` | an equation of the places | E444 (the start off it), E445 (no rule eliminates it) |
| `potential NAME EXPR` | U, an energy, of the places and t | E440, E441, E442 (a velocity in it) |
| `lagrangian NAME EXPR` | a term of L, of the places, velocities and t | E440, E441 |
| `dissipation NAME EXPR` | a Rayleigh function, a power | E440, E441 |

An expression names particles (their places), `P.v` (a velocity), `P.x` and `P.v.y` (components), anchors, coordinates and `t`. Its functions are `distance`, `dot`, `norm`, `sin`, `cos`, `sqrt`, `exp` and `log`. Any other name is E440 or E447. A negative mass makes the kinetic term indefinite and the energy unbounded below. The world is then ill-posed, and E446 refuses it. A program that bends A2.2 can run it: `worlds/action/NEGATIVE_MASS.scene` does this to show the runaway.

## The phase diagram

The command `phase` runs a program and draws its phase diagram. The diagram has one panel for each degree of freedom.
The horizontal axis is the coordinate q. The vertical axis is the momentum p. For a body, q is its place on one axis.
Its p is its mass times its velocity on that axis. For a world of the action, q is a coordinate and p is its canonical
momentum.

<!-- run: phase 09_rod_pendulum.scene --out docs/language/screenshots/09_rod_pendulum_phase.svg -->
```console
$ python tools/world.py phase tests/language/tutorial/09_rod_pendulum.scene --out docs/language/screenshots/09_rod_pendulum_phase.svg
Bob.theta: 165 flow arrows; saddle at -3.142, centre at 5.086e-18, saddle at 3.142; 4 separatrix curves; 0 watch marks
wrote docs/language/screenshots/09_rod_pendulum_phase.svg
```

![The phase diagram of the rod pendulum](../screenshots/09_rod_pendulum_phase.svg)

Each panel shows these items:

- The path of the run, in blue. The arrowheads are at equal intervals of time. They show the direction of the motion.
- The flow of the equations, in grey. Each short arrow shows the direction of (dq/dt, dp/dt) at that point. A world of
  the action gets the flow from Hamilton's equations. A body gets the flow from the acceleration of the Scene.
- The fixed points. A saddle is a diamond, and a centre is a circle. The rod pendulum has a centre at 0 rad and
  saddles at -pi rad and pi rad.
- The separatrix through each saddle, as a dashed red line. Inside it, the pendulum swings. Outside it, the pendulum
  turns over.
- The start (a green dot), the stop (a black square), and each event of a watch (a pink dot with its label and time).

A panel shows the path only when the equations do not give one flow. A drive, a schedule, noise, a dissipation or an
impulse causes this. The line under the panel gives the reason. With more than one degree of freedom, the flow in a
panel holds the other coordinates at their values at the stop.

Use `--pairs` to select the panels by name, for example `--pairs "Ball y"`. The command does not draw a degree of
freedom that does not move, unless `--pairs` selects it. Use `--out PATH.png` to write a PNG file. In the sandbox,
select Show > Phase portrait, or write `show phase_portrait` in the header of the program.

## Exercises

1. Give the rod pendulum a second bob on a second rod from the first bob. Which rule does the compiler lack, and what
   does `place =` with two coordinates need instead?
2. Run `worlds/action/KEPLER_ORBIT.scene` and `worlds/action/INVERSE_CUBE.scene` with `principles`. What does Bertrand's
   theorem say of each, and what does the run show?
3. Write two masses on a spring with no anchor and no planet. Which momenta are kept, and why is the world Galilean
   invariant?
