# The cutover of Tiers 0 and 1 to the action IR

Milestone A1 of `docs/project/plans/action_language.md`: every program of the presets of Tiers 0 and 1 lowers
through the action IR (`simulation/language/action.py`). The pipeline runs each program's form through
`action.through`, which reads its calls into an ActionWorld and makes the Scene calls from the world's parts.

## How each call of Tiers 0 and 1 enters the action

| call | in the action |
|---|---|
| `add_object` | a particle per unit mass, and a uniform-field term L = 1/2 \|v\|^2 + a . x (the closed form steps it exactly) |
| `add_body` | a particle of its mass, pulled by the planet's term where the scene has one; stepped by Störmer–Verlet on its action (`step_by_action`) |
| `set_planet` | a field term, U = the planet's pull on each body with a mass (A5.27) |
| `schedule_acceleration` | a scheduled field term: L holds t, so the time shift is broken at the switch |
| `add_path`, `add_curve` | a prescribed path, a holonomic constraint that leaves the body no degree of freedom |
| `add_rate_object` | non-variational: a first-order law v = k x with no Lagrangian of the form T - U |
| `rest_when` | non-variational: a perfectly inelastic impact at the watch |
| settings, watches, stops, model errors, clocks, bends | the run's apparatus, carried as they stand |

## The record (2026-12-04)

- 94 programs (42 of Tier 0, 52 of Tier 1): all 94 lower through the IR, and the IR makes the same calls bit for bit
  (`action.calls(world) == form.calls` for each, families included).
- `python tools/language_parity.py --tier T --action` in five batches: 83 equal, 11 "readings differ". The 11 are
  GALILEOS_CHORDS, CATCH_ON_A_TRAIN, GALILEOS_FOLIO_116V_FLIGHTS, A_WORLD_WHERE_THE_AXES_TALK, AIR_PREVIEW,
  RAIN_AND_CAR, PROJECTILE_DECOMPOSED, NEWTONS_POLYGON, HUYGENS_CENTRIFUGA, HUYGENS_THEOREMS_ON_CIRCLES and
  SPEEDS_THAT_DO_NOT_ADD, all of Tier 1; each gives the same verdict on today's path without `--action` (a
  preset's call the program does not make yet, add_curve against add_path, a body's x or a), so the difference is the
  program's against its preset and not the IR's.
- At the start of every one of the 94 runs the Euler-Lagrange accelerations of each group, by nested duals in the
  proven arithmetic, agree with the Scene's acceleration within their ranges.
- `python tools/world.py principles FILE` reports on each of the 94; no program is left on today's path.

## The action drives the steps (2026-12-04, A1 step B2)

A body with a mass now steps by its action: the lowering adds `step_by_action(BODY)` for it, and the Scene advances
it by Störmer–Verlet, the variational step of L = 1/2 m |v|^2 - U, whose accelerations are the Euler-Lagrange
equations of `simulation/action_world.py`'s `particle_system` by nested duals, in the proven arithmetic (A10.9). Each
step's truncation, h^2/6 |a1 - a0| in place and h/6 |a1 - a0| in velocity, is added to the ranges as an estimate
(A5.6). A body with no mass and its acceleration given keeps the exact closed form: its motion is a prescribed x(t),
a constraint that leaves it no degree of freedom, and the closed form is the exact solution of its Euler-Lagrange
equation. A prescribed path is likewise fully constrained and stays as it is. Three programs have bodies with a mass:
BALL_DROP, STONE_FROM_THE_MAST and GALILEOS_FOLIO_116V_FLIGHTS.

Parity is now "equal run within ranges" (`tools/language_parity.py --action`): the preset's side steps by today's
closed forms, the program's by the action, and each body's place and velocity after 20 steps, each watch's event (its
window of one step overlapping the other's, the states there) and the final states must agree within their ranges.
Seven batches, each under 3 minutes:

- Tier 0: 42 of 42 equal.
- Tier 1: 41 equal, 6 "equal run, calls differ", 5 "readings differ".

The 11 that are not "equal" are the 11 of the record above, each a call the program makes otherwise than its preset
(add_curve against add_path, a body's x or a, a stop's time, a schedule in place of a body). None comes from the
action: the 3 programs with a mass are equal in their runs except GALILEOS_FOLIO_116V_FLIGHTS, whose program starts
"Slides from 828" 0.1 m from the preset's (x = 0.139 m against 0.039 m), the difference of the calls. Six of the
earlier 11 now read "equal run": compared within their ranges, their runs agree where the bits did not.

What changes in the readings. The landing step is the same in all three (BALL_DROP lands in the step ending at
2.019 s, as before), and the velocity there agrees (-19.8269 m/s). The ranges narrow: BALL_DROP's place at the stop is
-0.015283 m ± 1.7e-7 m against the old (0, |y| ≤ 0.016 m), whose width was forward Euler's declared error; Störmer–
Verlet's nominal value agrees with an RK4 reference at dt = 1e-6 s to 4e-13 m/s. STONE_FROM_THE_MAST's horizontal speed
falls from 5 to 4.99998 m/s over the flight: the planet's pull is radial, and 10 m from the plumb line it has a
horizontal part g x / R, read by both paths.

A defect found on the way: the closed form's bound for the planet's pull (A5.28) was gathered only for the World's
bodies, so a body held by another stepper had its calculator unbounded; the bound now covers the action's bodies too,
and the Verlet body is checked against it every step (A0.29).

The sandbox sweep (`tools/sandbox_sweep.py`) on BALL_DROP, STONE_FROM_THE_MAST, GALILEOS_FOLIO_116V_FLIGHTS,
LEDGE_THROW, THROWN_UP, LAUNCH_45, CHASE, ROCKET, RAIN_AND_CAR and HEAD_ON: all play and stay in view; the three with
a mass cost as before (worst frame 19, 6 and 40 ms with the action against 20, 5 and 37 ms with the closed forms; the
ten bodies of GALILEOS_FOLIO_116V_FLIGHTS had one stall on both paths). A run of BALL_DROP takes 2.3 s against 2.1 s.

## What does not fit yet

Nothing of Tiers 0 and 1. The later tiers lower as before (`action.through` gives the reason: "A1 lowers Tiers 0 and 1"),
and follow tier by tier.

## Tier 2 through the action (2026-12-05, milestone A5)

Every program of Tier 2 that needs Tier 2 or less lowers through the action IR. DIRECTIONAL_INERTIA needs Tier 5
(its `integrator velocity_verlet`) and keeps today's path.

| call | in the action |
|---|---|
| `set_force` | a potential term U = -F . x: the force is uniform in space, so it is the gradient of U (A2.12) |
| `schedule_force` | the same term from its moment (A0.26); L holds t, so the time shift is broken at the switch |
| `set_force_pair`, `schedule_force_pair` | a potential of the relative place, U = -F . (x1 - x2) (A2.15); the translations are kept |
| `set_third_law off` | the bend A2.19: a pair acts on its first body alone, U = -F . x1; the translation along F is broken |
| `bend A2.3` | non-variational: Aristotle's v = F/k, a first-order law; the engine steps the bodies |
| `set_frame` | apparatus: the frame the scene is read in; the scene steps in its own inertial frame (A2.10) |

A body with a mass steps by Störmer–Verlet on L = 1/2 m |v|^2 - U. U holds the planet's pull and -f . x, with f the sum
of the body's named forces over the step, read from the Scene at the step's start (A0.26). Where f changes, the
body's system is made again and a0 is evaluated again. A force uniform in space and constant over the step adds a
constant acceleration, which Störmer–Verlet steps exactly. Drag and other forces of the velocity do not occur in
Tier 2's programs; no Rayleigh or Lagrange–d'Alembert term is needed yet.

The principles report joins the particles that one pair acts on into one group (`action._joined`), so the momentum
of the pair is judged as one quantity.

### Parity (`python tools/language_parity.py --tier 2 --action`)

25 presets, one batch: 18 equal, 7 "readings differ". Every one lowers through the IR, and at the start the
Euler-Lagrange accelerations agree with the Scene's in all 25.

| program | what differs | why |
|---|---|---|
| CANNON_PUSH | a body's state at event 1 | event step (below) |
| CROSSWIND_KICK | a body's state at event 0 | event step: v_y -14.1499 m/s at 2.881 s against -14.1597 m/s at 2.882 s; only the first is in the crossing step's range |
| FORCES_ADD | a body's state at event 0 | event step: x reaches 6 m at t = 2 s exactly; the action reads 6.0000000000000515 ± 1.1e-12 m at 2.000 s, the preset 6.003 ± 0.003 m at 2.001 s |
| HAMMER_AND_FEATHER | a body's state at event 0 | event step: y -0.00084 m against -0.00198 ± 0.00114 m |
| MASSES_ON_ONE_PATH | a body's state at event 0 | event step |
| MASSES_FALL_TOGETHER | an evidence prediction: 0 against 2^-53 | the action divides m g by m in binary64; the closed form uses g itself (A2.7), so its difference of the falls is 0 exactly. 1.1e-16 is one rounding |
| CRATE_ON_THE_MOON | an evidence range's lower end: 41.5395 against 41.5398 | the action's ranges are narrower, so the lower end rises |

Event step. At the step where the body crosses the watch's target, the preset's step carries a range of 1e-3 m to
2e-2 m. The range holds the target, so the preset's watch fires one step later. The action's range at that step is
1e-12 m to 1e-6 m, and its watch fires in the crossing step. The two windows overlap, so the tool accepts the event
times. The tool then compares the bodies' states at the two events, one step apart, and these differ by one step of
motion. The action's event is the correct one in each case checked (CROSSWIND_KICK, FORCES_ADD).

### What changes in the presets' readings

The presets of Tier 2 are built from their programs, so their bodies with a mass now step by the action. Under a
force constant over the step, Störmer–Verlet is exact, and forward Euler lagged by 1/2 a h t. The figures move:

| preset | before (Euler) | now (the action) |
|---|---|---|
| WEIGHED_WITHOUT_WEIGHT | standard kilogram at 9.225 ± 0.025 m | 9.25 m ± 1e-13 m, the calculator's |
| THIRD_LAW_SWITCHED_OFF | one-sided pair's centre 5.32333 ± 0.01 m | 16/3 m ± 1e-13 m |
| FALLING_ELEVATOR (try) | apple 0.21481 m above the passenger | 0.21442 m |
| CANNON_PUSH | the ball does not move in the push's step | it moves 1/2 a h^2 = 1 cm, the calculator's |
| HOVER | 25 m inside the range | 25.000077 m ± 2.9e-6 m: the pull weakens as it climbs |
| MASSES_FALL_TOGETHER | coarse landing noticed at 2.03 s | 2.02 s, the step that holds 2.019 s |
| HAMMER_AND_FEATHER (try) | 1.398 s and 1.405 s | 1.397 s and 1.404 s |

Thirteen explainers of Tier 2 name Euler or its lag (APPLE_IN_A_FALLING_ELEVATOR, ARISTOTLES_WORLD, BLOCK_PUSHED,
CANNON_PUSH, CART_AND_CAR, DOCKING, FALLING_ELEVATOR, FIRST_LAW, FORCES_ADD, HAMMER_AND_FEATHER, HOVER,
THIRD_LAW_SWITCHED_OFF, WEIGHED_WITHOUT_WEIGHT). The explainers' lane reads their figures again from runs.
Two defects found on the way: a body's mass set after `step_by_action` was not read by its step, and a removed body
stayed in the action's list; both are fixed in `simulation/scene.py`.

## Tier 3 through the action (2026-12-05, milestone A6)

Every program of Tier 3 that needs Tier 3 or less lowers through the action IR. JOULES_PADDLE needs Tier 9 (its
`drag` and `heat_bath`) and keeps today's path.

| call | in the action |
|---|---|
| `set_gravity` | a potential term U = -m g . x on each body with a mass (A2.14) |
| `set_field_on`, `schedule_field` | the planet or the uniform field acts in a window of t (A5.15); L holds t, and dH/dt = -dL/dt is the work of the switch. A field on in two windows is refused (NotAction) |
| `set_integrator` | apparatus; where a program names its integrator, the engine's step moves its bodies (A6.2) |

The Scene's action step reads the uniform field at the start of each step, as it reads the planet and the given
forces. A switch makes the body's system again.

EULER_ENERGY_DRIFT now states `integrator explicit_euler`. Its subject is forward Euler's drift, 1/2 m g^2 t h. The
action keeps E for this world, so the program names the step it shows.

### The principles report: work and energy

A new section, "Work and energy", is given for each program of Tiers 0 to 3 with a body with a mass:

- where L holds no t: the time shift keeps E = T + U. A force uniform in space and constant is a term -F . x of U.
- where L holds t (a force set or ended at a moment, a field switched): the terms and their windows, and dH/dt = -dL/dt.
- after a run: E of each group at the start and at the stop, with the cause of the change; the work of each force on
  each body against the change of T (A3.11).

Three programs read:

| program | what the report says |
|---|---|
| PULL_SWITCHED_ON_MID_FLIGHT | time shift broken (the planet acts from 1 s); E from 50 J to 148.2021 J, the work of the switch; the weight's work 98.29111 J against the change of T 98.29111 J |
| SAME_WORK_TWO_RATES | the pushes end at 0.5 s and 2 s; each E from 0 J to 50 J; each push's work 50.000000000 J, the change of T the same |
| EULER_ENERGY_DRIFT | L holds no t, so E is kept; the run's E goes from 4802 J to 4850.02 J: forward Euler's drift, named as the program's own step |

Two faults found on the way: the report took a field switched at a moment for a field held constant (the time shift
"promised"), and it named "an anchor" for a uniform field. Both are corrected.

### Parity (`python tools/language_parity.py --tier 3 --action`)

21 presets, four batches: 13 equal, 8 "readings differ". Each lowers through the IR, and at the start the
Euler-Lagrange accelerations agree with the Scene's in all 21. The 8 differ by the event step of Tier 2: the preset's
wider range fires its watch one step later, so the bodies' states at the two events are one step of motion apart.

| program | what differs | why |
|---|---|---|
| THROWN_UP_ENERGY | state at event 1 | event step: v_y -14.70168 against -14.71150 m/s (g h = 0.0098 m/s) |
| LAUNCH_ENERGY | state at event 1 | event step |
| SAME_SPEED_ANY_DIRECTION | state at event 1 | event step |
| KICKS_IN_SPACE | state at event 0 | event step |
| DRONE_CLIMB | state at event 1 | event step |
| LEIBNIZ_LIVING_FORCE | state at event 0 | event step |
| PULL_SWITCHED_ON_MID_FLIGHT | state at event 1 | event step: v_y -17.22156 against -17.23138 m/s |
| CRASH_AS_A_FALL | state at event 3 | event step: v_y -55.56100 against -55.58064 m/s, two steps of 1 ms |

### What changes in the presets' readings

The bodies with a mass now step by the action. The figures move to the exact ones under a force constant over a step,
and the ranges narrow from Euler's declared error to the action's estimate (A5.6):

| preset | before (Euler) | now (the action) |
|---|---|---|
| BLOCK_WORK | push's work 49.975 +- 0.025 J; x 9.995 m | 50 J +- 1e-11 J; x 10 m |
| DROP_ENERGY | E at the stop 392.8272 J; drift 0.0195 J | 392.8077 J; drift 5e-9 J |
| CAR_POWER | the drive's work 1998, 49990, 199980 J | 2000, 50000, 200000 J |
| BRAKING_WORK | the brakes' work -200050 J | -200000 J |
| ROCKET_WORK | the thrust's work 1517.22 J | 1517.98 J, the calculator's |
| DRONE_CLIMB | the thrust's work 197.303 J | 197.40151 J |
| PUSH_APART | the pushes' work 99.9 J and 49.95 J | 100 J and 50 J |
| ZERO_OF_POTENTIAL | the weight's work 392.076 J at the stop | 392.27 J, 14 mm past -20 m |

Where a run stops at a watch, the stop is the step past the crossing. The weight's work at the stop is then the change
of T there (0.0247 J on THROWN_UP_ENERGY's round trip). Euler's range held the figure at the crossing; the action's
range does not, so those tests compare the work with the change of T. The tests' lines carry the tag A6.1. The Tier 3
explainers that name Euler's figures are left to the explainers' lane.

## Tier 4 through the action (2026-12-05, milestone A6)

Every program of Tier 4 that needs Tier 4 or less lowers through the action IR. THE_EARTH_RECOILS (Tier 5,
`gravitation`) and NEWTONS_PENDULUM_COLLISIONS (Tier 7, shapes) keep today's path.

| call | in the action |
|---|---|
| `set_collisions elastic`, `stick` | an impact law at the unilateral constraint \|x1 - x2\| >= r1 + r2 of each pair with a radius: Newton's restitution, e = 1 or e = 0. A fitted law: the root does not derive it (physics/theories/mapping.py, A4.6 and A4.7) |
| `set_collisions none` | apparatus: the bodies pass through each other |
| `add_rocket`, `add_stage`, `set_thrust_turning` | a rocket is a particle held "rocket": its mass falls as it burns, so no L of a fixed mass holds it (A4.13). The engine steps it, labelled non-variational |
| `unregister` | the body has no term of that field in its U |
| `bend A4.16`, `bend A4.3` | the impact law bent: Descartes's rules, or a reaction that is a share of the action. The report says the total momentum is not kept across an impact |
| `bend A2.2 either` | a body with a negative mass has no positive M: the engine steps it, and the report calls the world ill-posed |

Between impacts a body steps by Störmer–Verlet on its action. At an impact the Scene's contact plan (A4.4) reads
each body's acceleration over the step. The action's step now gives the hull of its two ends, a0 and a1, as that
acceleration. Before, a body that stepped by its action kept the acceleration of its start (zero) there.

### The principles report: impacts and momentum

A new section, "Impacts and momentum", is given for a world with an impact law, a rocket or a pair:

- the impact law with its e, labelled fitted; the impulse is equal and opposite along the line of centres, so the
  pair's total momentum is kept by translation symmetry (A4.3, A4.5); T is kept for e = 1 and falls by
  (1 - e^2) mu |v_n|^2 / 2 for e < 1;
- each pair force: U = -F . (x1 - x2) holds the relative place alone, so the pair keeps its total momentum (the third
  law); the recoil of one body is minus the other's;
- after a run: each impact from the Scene's log (A4.10) with the total momentum and T before and after; the total
  momentum and the centre of mass's velocity P/M at the start and the stop, kept where no force from outside acts.

The Noether lines of a body an impact took say "until an impact takes it", and E and H are "kept between impacts".

| program | what the report says |
|---|---|
| GLIDERS_STICK | e = 0; the impact at 0.2 s keeps the momentum (6, 0) kg m/s and loses 3 J of T's 9 J; P/M = 2 m/s at the start and the stop |
| NEGATIVE_MASS_COLLISION | e = 1; momentum (-1, 0) kept across the impact, T -0.5 J kept; the negative mass is ill-posed (Bondi 1957) |
| ASTRONAUT_THROWS_A_WRENCH | the pair 'throw' keeps the total momentum, 0 at the start and 0 within 3e-14 kg m/s at the stop; the recoil; P/M 0 at both |

### Parity (`python tools/language_parity.py --tier 4 --action`)

31 presets, seven batches: 29 equal, 2 "readings differ". Each lowers through the IR, and at the start the
Euler-Lagrange accelerations agree with the Scene's in all 31.

| program | what differs | why |
|---|---|---|
| THROWN_AT_EACH_OTHER | state at event 0 | event step (A5.8): one step of 0.1 ms |
| STACKED_BALL_DROP | event 1, the basketball's second top: 1.7809 s against 1.7813 s | the closed form: after its first bounce the basketball leaves at 4.35223 m/s, comes back to the heavy body at 0.4513 + 2 v/g = 1.3377 s and rises to 1.3377 + v/g = 1.7809 s. The action's run bounces at 1.3377 s; forward Euler bounces at 1.3383 s and loses 0.002 m/s in the flight |

A fault found on the way: the IR gave a body taken out of the planet's field (`unregister`) the planet's pull in its
U, so its Euler-Lagrange acceleration disagreed with the Scene's (STACKED_BALL_DROP's heavy body). Corrected.

### What changes in the presets' readings

| preset | before (Euler) | now (the action) |
|---|---|---|
| STACKED_BALL_DROP | the ping-pong ball leaves at 13.21671 m/s, range 1.9e-3 m/s; top at 9.15548 m | 13.21574 m/s, range 4e-7 m/s; 9.15282 m |
| MUNCHHAUSEN | centre of mass and stone at 1.03531 m at 0.6 s | 1.03236 m: Euler lagged by 1/2 g h t = 2.95 mm |

The tests' lines carry the tag A6.1.

## A let of t and the world's names (2026-12-05, decision A6.8)

In a world of the action's rows, a `let` whose value names t, a particle, an anchor or a coordinate is a term of the
action. The checker does not evaluate it and names.py does not resolve its names; action.py compiles it where a row
names it, and refuses an unknown name there (E440). DRIVEN_PENDULUM now writes its shaking as two lets:

```
let drive = pull * cos(omega * t)
let sway = 0.005 m * Small.x + 0.06 m * Middle.x + 0.3 m * Large.x
potential shake drive * sway
```

Its system's JSON is the same as before, byte for byte, so its run is the same.

## Tier 5 through the action (2026-12-06, milestone A7)

Every program of Tier 5 that states Tier 5 lowers through the action IR, but four: LAUNCH_SITE_SPEED (a turning
planet), PARKING_ORBIT_NODE_DRIFT and SUN_SYNCHRONOUS_ORBIT (the J2 term) and MANHATTAN_SPEEDS (A1.26). The six
programs that state Tier 9 (drag, springs, phase patches) keep today's path.

| call | in the action |
|---|---|
| `set_gravitation on` | a pair potential -G m_i m_j / r for each pair in the field (A5.8); k_j m_i for a body given by its G M (A5.43) |
| `bend A5.3 n`, `bend A1.14 4` | the power of distance: U = -S/r (R/r)^(n-2) / (n - 1); in four axes n = 3 |
| `bend A5.2 rate` | G grows as exp(rate t): L holds t |
| `set_metric` | the distance by the metric (A1.3); by force, a metric other than Euclid's is non-variational (A7.2) |
| `set_planet ... centred on` | U = -G M m / \|x\| |
| `unregister B from F` | no term of F in B's U; F is the planet, the uniform field or gravitation |
| `set_formulation`, `show_phase_patch` | apparatus |

The bodies in gravitation step by the World with the integrator the program names. 60 of 64 programs name velocity
Verlet, which is Stormer-Verlet, the action's variational step (A7.1).

### Parity (`--action`)

58 presets lower through the IR; at the start the Euler-Lagrange accelerations agree with the Scene's in all 58. The
calls and the snapshot after 20 steps were compared for all 62 presets with a program (quick script; a full run of
INVERSE_CUBE_SPIRAL takes 9 minutes): 55 equal. The full runs of FIELD_WITH_MEMBERS, FIELD_TURNED_OFF and
INVERSE_CUBE_SPIRAL are equal within their ranges.

| program | what differs | why |
|---|---|---|
| FIELD_WITH_MEMBERS, FIELD_TURNED_OFF | the 20-step snapshot in the last bits | no integrator named: the action's step, the closed form's figure, against Euler (below); the full runs agree within their ranges |
| TIDAL_FIELD_ROUND_THE_EARTH | call 3: `set_gravity` against the preset's `set_gravitation` | the program's own order, the same without the action |

### What changes in the presets' readings

| preset | before (Euler) | now (the action) |
|---|---|---|
| FIELD_WITH_MEMBERS | the ball in the field at 0.3695 m at 2 s | 0.3597 m: Euler lagged 9.8 mm |
| FIELD_TURNED_OFF | the ball at 11.0098 m | 11.0073 m: Euler lagged 2.5 mm |

The tests' lines carry the tag A7.1.

### The principles report: orbits

| program | what the report says |
|---|---|
| MERCURY_ELLIPSE | Bertrand: closed; L 8.95588e38 kg m^2/s kept (drift 3.4e-16); e 0.205388 at both ends, its direction turns 13.4 arcseconds (the step's); G M/(r c^2) 3.21e-8; Einstein's advance 0.104 arcseconds an orbit, the model error |
| INVERSE_CUBE_SPIRAL | the pull 1/r^3 (A5.3 bent); Cotes's spirals; L 0.8088 kg m^2/s kept (drift 1.4e-15) |
| BINARY_STARS | e 6.4e-6 (a circle: no pericentre to read); G M/(r c^2) 1.97e-8; the advance 0.0768 arcseconds an orbit |

## Tier 6 through the action (2026-12-06, milestone A7)

Every program that states Tier 6 lowers through the IR. The three Foucault pendulums state Tier 9 and keep today's
path.

| call | in the action |
|---|---|
| `add_rigid_body` | q = (x, y, theta), T = 1/2 m \|v\|^2 + 1/2 I theta_dot^2, I from the shape (A6.2) |
| `set_torque` | U = -tau theta: a torque about a fixed axis is variational (A6.10) |
| `add_body_in_space` | an orientation in SO(3), T = 1/2 Omega . I Omega; the orbiters' gravity gradient a potential of the orientation and t |

The engine keeps the steps: the turning calculator's closed form is exact under a constant torque; a body in space
steps by RK4 sub-steps (A6.18).

### Parity (`--action`)

15 presets: 15 equal (11 full runs, 4 by calls and the 20-step snapshot). At the start theta_ddot agrees with the
Scene's alpha in every planar body.

### The principles report: rotation

| program | what the report says |
|---|---|
| TENNIS_RACKET_FLIP | Euler's equations from the action agree with Euler's own; L and E kept (drift 4.7e-10, 2.1e-11); the middle axis unstable, sigma 10.51 1/s; 4 flips, the first at 0.569 s |
| PRECESSION_OF_THE_EQUINOXES | L not kept under the Sun's and the Moon's gravity gradient (it turns 9.8e-5 of itself over the run); the largest axis stable, its free nutation 2.395e-7 rad/s (Euler's 304 days) |
| COUPLE_AND_PUSH | the couple's U = -tau theta breaks the angle's shift: I w goes from 0 to 6 kg m^2/s; the push through the centre keeps the angle's momentum |

## Tier 7 through the action (2026-12-06, milestone A7)

Every program of Tier 7 lowers through the IR, and NEWTONS_PENDULUM_COLLISIONS (Tier 4's corpus) with them.

| call | in the action |
|---|---|
| `collisions contact` | a unilateral constraint g(q) >= 0 between outlines; an impulse along the normal by Newton's restitution (fitted, A7.6), sequential impulses (A7.7) |
| `restitution e`, `restitution between A and B with e` | the impact law's e, for every contact or for one pair |
| `static_body` | a particle held still, its place and angle fixed (A7.8) |
| `bend A7.6`, `bend A7.5`, `bend A4.3` | e above 1 (energy grows), pushes on two lines, a reaction that is a share of the action (P not kept) |

No program of Tier 7 has friction. Coulomb's set-valued law (A19.10, event-driven) is the action's friction law, and
it enters with Tier 8.

### Parity (`--action`)

22 presets with a program: 22 equal by the calls and the 20-step snapshot; the full runs of BALL_BOUNCES_BACK,
DISCS_MEET_OFF_CENTRE and THREE_RESTITUTIONS are equal. At the start the Euler-Lagrange accelerations agree with the
Scene's in all 22, and in NEWTONS_PENDULUM_COLLISIONS and THE_EARTH_RECOILS of Tier 4's corpus. The engine keeps the
steps, so no preset's figures change.

### The principles report: contacts

| program | what the report says |
|---|---|
| THREE_RESTITUTIONS | e = 1, 0.5 and 0 for the three pairs; T 2 J goes to 2 J, 1 J and 0.67 J at 1 ms; P (2, 0) kg m/s kept by each pair |
| BALL_BOUNCES_BACK | three bounces on the floor: P changed (the floor takes it), T 4.92 J kept at each; the planet's pull changes P between them |
| CRADLE_THAT_GAINS | e = 1.1 (A7.6 bent): T grows by (e^2 - 1) mu v_n^2 / 2 at each contact |

## Tiers 8 and 9 through the action (2026-12-06, milestone A8)

The IR now holds every call of the Tier 8 and Tier 9 programs. The engine keeps the step of each body that an element
of these tiers names. The action gives the equations, the checks at the start and the report.

| call | in the action |
|---|---|
| `spring` | U = 1/2 k (d - l)^2 + 1/4 c (d - l)^4, a potential (A9.1) |
| `contact_spring` | U = 1/2 k s^2 (Hooke) or 8/15 E sqrt(R s) s^2 (Hertz) for s > 0, else 0 (A9.12) |
| `drive` | U = -F0 cos(Omega t + phi) . x; L holds t (A9.4) |
| `dashpot` | R = 1/2 b (d_dot)^2, a Rayleigh function; non-variational (A9.3) |
| `drag` | R = 1/2 b \|v\|^2, the force of a medium; non-variational (A9.3) |
| `chain`, `slinky` | beads of the engine, joined by springs; labelled |
| `joint distance`, `joint hinge` | holonomic constraints; the engine solves them by impulses (A8.15, A7.7) |
| `rope`, `pulley` | unilateral constraints (A8.13, A8.26) |
| `friction` | Coulomb's set-valued law, R = mu_k N \|v_t\| of degree one (A8.3, A19.10) |
| solver rows, `rest_age`, surfaces | apparatus |

### The corpus

`tools/migrate.py --tier 9` now writes the rows of K12 and K13, so 24 Tier 9 programs are whole. Ten presets have a
program for the first time: three Foucault pendulums, five phase patches, CAPTURE_BY_DRAG and JOULES_PADDLE. Tier 8 has
three whole programs: STACK_OF_TEN, STACK_RESTS and STACK_WITHOUT_MEMORY. The other Tier 8 programs waited on rows
that the language did not have. These rows are a joint to a fixed point, a pulley wheel with a mass, and surfaces by
name. Decision A8.5 adds them (below).

### Parity (`--action`)

| tier | presets | equal | equal (order) | equal run, calls differ |
|---|---|---|---|---|
| 8 | 3 | 0 | 3 | 0 |
| 9 | 23 | 19 | 3 | 1 |

The tool compared Tier 9 by the calls and 20 steps (`--short`). The full runs of SPRING_AND_MASS, DAMPED_THREE_WAYS,
GALILEO_AT_EIGHTY_DEGREES and CAPTURE_BY_DRAG are equal. The full runs of the three Tier 8 stacks are equal. Where the
tool reports "readings differ" on these full runs, the difference is the evidence: the migrated program has no
evidence lines yet.

TACOMA_TWIST writes the drive's phase 0 rad, and the preset leaves it to the Scene's 0. At the start
the Euler-Lagrange accelerations agree with the Scene's in all 26 programs. The engine keeps the steps, so no
preset's figures change.

### Tier 8: the three new rows (decision A8.5)

The language now has the three rows that the Tier 8 programs waited on.

| row | what it writes | in the action |
|---|---|---|
| `joint <name> distance from <body>`, `anchor` | a joint to a fixed point, the Scene's second body None | \|a1 - anchor\| = l, holonomic (A8.15) |
| `pulley ... wheel_mass` | a wheel with a mass, a disc pinned at the axle (A8.27) | T gains 1/2 I omega^2, I = 1/2 M R^2; the string rolls with no slip, omega R = the speed of a leg |
| `surface <name>` in a body or a static body | the surface of the body (A8.16) | apparatus |
| `friction between <surface> and <surface>` | a row of the table of pairs; `repose_from`, `repose_to`, `repose_time` give the law at rest (A8.24) | Coulomb's set-valued law; mu_s(t) is a fitted law |

`friction between` now names two surfaces. It named two bodies before. The Scene keeps its table by the names of
surfaces. The old row gave the Scene the names of bodies, and no body had those surfaces.

A program writes a bend word with spaces with underscores: `bend A8.3 friction_that_pushes`.

`tools/migrate.py --tier 8` now writes all 23 Tier 8 programs. No program waits, and the tool writes no program by
hand. The 14 programs that waited and 6 presets with no program before are whole.

### Tier 8 parity (`--action --short`, 2026-12-06)

| presets | equal | equal (order) | equal run, calls differ | readings differ | fails |
|---|---|---|---|---|---|
| 23 | 0 | 0 | 23 | 0 | 0 |

All 23 runs are equal for 20 steps. At the start, the Euler-Lagrange accelerations agree with the Scene's in all 23.
The calls differ for the reasons in the table. No difference changes the state of the Scene.

| difference | presets | why |
|---|---|---|
| `orientation` or `omega` of a body: the program gives 0 rad or 0 rad/s, the preset gives None | 23 | The body row states its default, zero. The Scene reads None as zero. |
| `static`, `kinetic` of `set_friction`: the preset gives the dataset's Measurement, the program gives a quantity | 11 | The program writes the range that the Scene takes from the Measurement (Coefficient.value): the 3 sigma range, or the precision as printed. The Scene labels the coefficient "chosen", not "measured". |
| `anchor_first` of AMONTONS_STRING_AND_WEIGHT's pulley: equal value, ends 2 ulp wider | 1 | The anchor is 0.1 m from the centre of the block. The run adds the offset to the place, and outward rounding makes the ends wider. |
| `field_at` in the preset only | 2 | LEONARDOS_QUARTER and GALILEOS_FOLIO_116V read the field when they build. A reading writes no line. |
| a second `set_step_size` in the preset only | 1 | GALILEOS_FOLIO_116V sets the step two times. The header writes the last step. |

The first difference also holds for the 3 stacks, which the table of A8.4 gives as "equal (order)".

### Tier 9: the evidence of the 10 new programs (decision A8.6)

Ten Tier 9 programs have no `evidence` line. Three of their presets keep a Python function in
`simulation/presets/evidence_kept.py`, because the lines cannot state their evidence. The other seven presets have
no evidence (`LACKING`). `world.py run` now gives the verdicts of the kept function in a table "kept verdict". It
does this for a program with no `evidence` line and no `no_evidence` line.

| program | the preset's verdicts (sep/σ) | `world.py run` |
|---|---|---|
| JOULES_PADDLE | in tension (3.13), disagrees (516) | the same |
| FOUCAULT_PENDULUM_AT_BLUMENAU | agrees (0.03, 0.03, 0.63, 0.97) | the same |
| FOUCAULT_PENDULUM_AT_THE_OBSERVATOIRE | allowed (0.75) | the same |
| FOUCAULT_PENDULUM_ON_A_TURNTABLE, CAPTURE_BY_DRAG, 5 phase patches | none | none |

The lines cannot state these three. JOULES_PADDLE reads the warming of the bath, which has no reading in the
language. The two Foucault pendulums read the turning of the bob and a dataset's runs.

### The principles report: springs and dampers

| program | what the report says |
|---|---|
| SPRING_AND_MASS | no non-variational part; the program's own symplectic Euler steps the body |
| TACOMA_TWIST | five dashpots as Rayleigh functions; the time shift broken; E of "Wind in step" grows from 0.079 J to 0.353 J (b < 0) |
| STEEL_CRADLE | Hertz contact springs as potentials; the rigid bodies keep their quantities until a contact takes them |
| STACK_RESTS | contacts with e = 0; no friction; the floor takes the momentum |

## Tier 10: the catalogue by the action's rows (2026-12-06, decision A8.7)

Ten of the twelve systems of `physics/analytical/catalog.py` are programs in `worlds/action/catalog/`. Each program
writes its system with the rows `coordinate`, `particle`, `potential` and `let`. It does not use the `system` row.

`tools/catalog_parity.py` runs each program to its stop. It then makes the catalogue's system of the same kind. It
gives that system the start, the integrator, the substep and the stop of the program, and runs it. It compares q and
p at the stop.

| program | kind | integrator | stop | q1: start to stop | verdict |
|---|---|---|---|---|---|
| PENDULUM | pendulum | Stormer-Verlet | 2 s | 0.5 to 0.496814 | equal |
| DOUBLE_PENDULUM | double pendulum | implicit midpoint | 2 s | 1 to -0.202521 | equal |
| TRIPLE_PENDULUM | triple pendulum | implicit midpoint | 1 s | 0.6 to -0.214404 | equal |
| SPRING_PENDULUM | spring pendulum | implicit midpoint | 2 s | 1.1 m to 1.05572 m | equal |
| BEAD_ON_A_HOOP | bead on a hoop | implicit midpoint | 2 s | 0.5 to 1.2761 | equal |
| BEAD_ON_A_CYCLOID | bead on a cycloid | implicit midpoint | 2 s | 2 to -0.470444 | equal |
| BEAD_ON_A_LINE | bead on a line | Stormer-Verlet | 0.8 s | 0 m to 1.6876 m | equal |
| CENTRAL_POWER | central power | implicit midpoint | 3 s | 1 m to 0.833476 m | equal |
| THROWN_BALL | thrown ball | Stormer-Verlet | 2 s | 0 m to 0.359574 m | equal |
| SUN_AND_JUPITER | sun and jupiter | implicit midpoint | 10^6 s | 3.8e11 m to 3.79999e11 m | equal |

"Equal" is bit for bit in q and p. A check with the centre's pull at 1.001 N gives "differ" (1.15e-3), so the tool
finds a difference where one is.

The Foucault pendulum and the eastward fall are not programs yet. Their places are in the axes of the ground of a
turning planet (`on_turning_planet`, A5.30, A10.12). The rows can write these places only by hand, with the figure of
the planet. A row for the turning ground is the next step.

The language changed in two places. A coordinate takes the unit of its start, an angle or a length. Before, a
coordinate was an angle alone, so r, s and y had no row. The rate of a coordinate is in that unit per second (E449).

### The principles report on three programs

| program | what the report says |
|---|---|
| CENTRAL_POWER | the time shift keeps E (-0.68 J, drift 2.7e-9 J); the shift of phi keeps p_phi (0.8 J s, drift 1.4e-16); H = E; the place is scleronomic |
| BEAD_ON_A_HOOP | L holds t: E is not kept (-0.327 J to 0.290 J), and the motor does work; Jacobi's h is kept (-0.534335 J, drift 2e-7); the shift of theta is broken |
| SUN_AND_JUPITER | L holds t through the turning axes; Jacobi's h is kept (-2.55931e8 J, drift 0), as the catalogue says (A10.5) |

For SUN_AND_JUPITER the report says "the constraint moves". The t in L comes from the turning axes and from the pulls
of two bodies that move. Here the place_by row is a change of axes. It is no constraint. The verdict is correct. The
reason that the report gives is the reason for a bead on a wire that moves.

## Tier 11a: every system of charges by the action (2026-12-06, decisions A10.1 and A10.2)

The action now builds the system of the charges in all 22 programs with charges. Before, it built 14. The new
systems are in this table.

| program | the part that the action now evaluates |
|---|---|
| MAGNETIC_BOTTLE | the A of two loops, by K and E |
| MONOPOLE_CONE | the A of a pole, on Wu and Yang's two charts |
| COULOMB_EXPONENT_BENT | the phi of a shell under the exponent 2.02 |
| COULOMBS_BALANCE | the start holds the charges after the balls touch |
| THIRD_LAW_FAILS | Q = q v x B_slow, a force with no potential (A11.13) |
| MAGNETIC_FORCE_DOES_WORK | Q along v, a force with no potential (A11.6 bent) |
| MILLIKANS_DROP_FALLING_AND_RISING | Stokes's drag as a Rayleigh function; the air's lift as U = -F . x |

MILLIKANS_DROP_FALLING_AND_RISING had no program before. The new rows `stokes_drag` and `displacement` in a watch
write it.

### Tier 11a parity (`--action --short`)

| verdict | programs | difference |
|---|---|---|
| equal | 11 | none |
| equal in another order of calls | 10 | the bend or a property comes before the axes or the body |
| equal runs, other calls | 2 | the bend comes before the axes, and the Scene keeps it in another call |

The Euler-Lagrange accelerations agree with the Scene's at the start in all 23. In MILLIKANS_DROP_FALLING_AND_RISING
the drops start at rest, so the drag is zero at the start. The check then tests the pull, the field and the lift.

### The principles report on three programs

| program | what the report says |
|---|---|
| MAGNETIC_BOTTLE | E is kept (1.67262e-17 J, dE -5.2e-32 J); the turn about z keeps J; p = m v + q A differs from m v; the second gauge gives the same accelerations to 1.6e-15 |
| THIRD_LAW_FAILS | E is kept, because Q is normal to v; Q breaks the translations and the turn, so p and J are shown and not judged |
| MILLIKANS_DROP_FALLING_AND_RISING | the Rayleigh force breaks the time shift; four Stokes drags are listed as non-variational parts |

## Tier 11b: circuits by the action (2026-12-06, decision A10.3)

`tools/migrate.py` writes the rows of Tier 11b. A ring's charge Q is a coordinate of the action.

| program | system | Euler-Lagrange check | parity (full run) |
|---|---|---|---|
| BAR_ON_RAILS | the bar, with the Rayleigh function of its circuit | agrees after the first step | equal |
| MAGNET_THROUGH_A_RING | Ring.Q; the magnet on its given path | no body with a mass | equal |
| LENZ_REVERSED | Ring.Q with s = -1 | no body with a mass | equal runs, other calls |
| FARADAYS_RING_1831 | waits: `drive_ring` has no row | - | partly |
| COPPER_PIPE_BRAKE, COPPER_PIPE_STACKS | wait: the tube needs a recorded magnet | - | partly |

LENZ_REVERSED: the program writes `lenz_sign -1` before the body, and the preset calls it after. The runs are equal.

The engine pushes a body from its first step on (A11.30: the push and the EMF are one step apart). At the start the
Scene gives the bar no acceleration. The action gives -(B l)^2 v / (R m) = -20 m/s^2. After the first step the two
agree.

### The principles report on three programs

| program | what the report says |
|---|---|
| BAR_ON_RAILS | E falls from 0.2 J to 0.00366 J; the Rayleigh force breaks the time shift and p_x; the work-energy theorem agrees (dT -0.196337 J) |
| MAGNET_THROUGH_A_RING | p_Q = L I + Phi = 3.98493e-7 Wb at 0.3 s, I = 0.004165 A; the resistance takes p_Q |
| LENZ_REVERSED | s = -1: I grows to -1.12e6 A at 3 ms; the Rayleigh force feeds energy in |

## Tier 11c: the field as a coordinate (2026-12-06, decision A10.4)

The action holds the field on the grid. The Yee step is the Stormer-Verlet step of the discrete Maxwell action.

| program | parity (`--action --short`) | difference |
|---|---|---|
| GRAVITY_AT_LIGHT_SPEED | equal | none |
| CAVITY_STANDING_WAVE | equal runs, other calls | a place on the grid: floats in the preset, metres in the program |
| SHEETS_IN_ONE_DIMENSION | equal runs, other calls | the grid's origin: floats in the preset, metres in the program |
| SLOW_LIGHT_UNIVERSE | equal runs, other calls | the grid's origin, as above |
| FLASH_IN_FLATLAND, PAINT_B_WATCH_E, RADIO_ANTENNA_RADIATES | partly | a grid of two axes: the slot `cells` holds one count |
| PULSE_CROSSES_THE_GRID, PUSH_A_LONG_ROD | partly | `paint_field`, `release_field` and `set_velocity` have no rows |
| DIPOLE_RADIATES, RETARDED_NEWS, THIRD_LAW_FAILS_AND_THE_FIELD_PAYS | partly | a moving charge's object is made by no recorded call |

The Scene now takes the origin of a line grid as one quantity. Before, it took a tuple alone.

### The principles report on three programs

| program | what the report says |
|---|---|
| CAVITY_STANDING_WAVE | the Yee step against the action's step on 490 cells at S = 1: 1.5e-14 of max E in E and in c B, agree to rounding |
| SHEETS_IN_ONE_DIMENSION | the same check on 1024 cells at S = 1: 1.5e-14; the source is the term J . A |
| SLOW_LIGHT_UNIVERSE | 400 cells at S = 0.5: 1.2e-14 in E, 9.9e-15 in c B; the slow light changes dt alone, so S is the same |

## Tier 11d: rays by Fermat's action (2026-12-06, decision A10.5)

A ray's action is its optical length, S = integral n |dx|. The report checks each corner of each traced ray: the
range of dS/dxi along the surface holds 0.

| program | parity (`--action --short`) | Fermat check |
|---|---|---|
| PTOLEMY_AGAINST_SNELL | equal runs, other calls | 16 of 16 corners; largest dS/dxi / n 1.5e-12 |
| BREWSTERS_ANGLE | equal runs, other calls | 13 of 13 corners; 1.6e-11 |
| LIGHT_SLOWER_IN_WATER | equal runs, other calls | 2 of 2 corners; 1.1e-16 |
| KEPLERS_TELESCOPE | equal runs, other calls | 20 of 20 corners; 3.9e-8 (the ranges of the lenses) |
| COMPOUND_MICROSCOPE | equal runs, other calls | 16 of 16 corners; 1.7e-9 |
| LIFEGUARD_FERMAT | equal runs, other calls | dS/dxi <= 3.3e-16 s/m, d2S/dxi2 = 0.0475 s/m^2: least time |
| MIRAGE_ON_A_HOT_ROAD | equal runs, other calls | the strata: not read yet |
| POISSONS_SPOT, SLIT_NARROWED | equal runs, other calls | the wave bench: the sum over paths, no corner |
| 13 others | partly or no program | rays with wavelengths, interference rows, two by hand |

In each of the 9 programs, the one other call is `set_axes 2`. The program states the axes. The preset gets them from
the table, because a scene with a table and no body now takes the axes of the table.

### The principles report on three programs

| program | what the report says |
|---|---|
| PTOLEMY_AGAINST_SNELL | S = integral n |dx|; Snell's law as the Noether momentum along the water's surface; 16 corners stationary |
| LIFEGUARD_FERMAT | the crossing: dS/dxi holds 0, d2S/dxi2 = 0.0475 s/m^2 > 0, the least time |
| KEPLERS_TELESCOPE | 20 corners stationary; the largest dS/dxi / n is 3.9e-8, from the ranges of the lenses' faces |

## Tier 11d: the waiting programs (2026-12-06, decisions A11.1 to A11.3)

`tools/migrate.py --tier 11d` now writes 20 of 23 programs whole. Before, it wrote 9. The new slot type `list UNIT`
holds the wavelengths of a ray (A11.1). The names of the elements are per table (A11.2).

| program | what unlocks it | parity (`--action --short`) | the report |
|---|---|---|---|
| RAINBOW_FROM_A_DROP | three wavelengths on a ray | equal runs, other calls | 37 of 37 corners, 3 wavelengths: n(lambda) |
| COLOURLESS_RAINBOW | three wavelengths on a ray | equal runs, other calls | 36 of 36 corners, one n for all wavelengths |
| NEWTONS_PRISM | wavelengths on a ray | equal runs, other calls | 14 of 14 corners |
| FOUCAULT_SPEED_OF_LIGHT_1862 | wavelengths on a ray | equal runs, other calls | 1 of 1 corner (the mirror) |
| MICHELSON_ON_A_MOVING_EARTH | wavelengths on a ray | equal runs, other calls | - |
| OPTICAL_FIBRE | the names per table (was E301) | equal runs, other calls | 27 of 27 corners in air (3.3e-4), 14 of 14 in water |
| YOUNGS_DOUBLE_SLIT | `double_slit` with a list | equal runs, other calls | the sum over paths |
| NEWTONS_RINGS | `newtons_rings` with a list | equal runs, other calls | the sum over paths |
| SOAP_FILM_COLOURS | `film_wedge` with a list | equal runs, other calls | the sum over paths |
| LIGHT_TUNNELS | `gap` with a list of gaps; the angle in unit 1 | equal runs, other calls | the sum over paths |
| WAVEGUIDE_CUTOFF | `plates` with a list of frequencies | equal runs, other calls | - |

In each program, the one other call is `set_axes 2`, as in decision A10.5.

The Fermat check now reads the hot road (A11.3). For MIRAGE_ON_A_HOT_ROAD, 48 of 48 corners of 4 rays keep
p_x = n cos(theta). The largest |n cos(theta) - beta| / beta is 5.9e-4. This number is the width of the range, and
each range holds 0. The width comes from the ranges of the angles through the strata.

Three programs wait. CHERENKOV_CONE gives the index of its medium as a figure, and the slot takes a word.
NEGATIVE_INDEX_UNIVERSE and ANTI_REFLECTION_COATING also give an index as a figure.

## Tier 11c: moving charges and planes (2026-12-06, decisions A11.4 to A11.7)

`tools/migrate.py --tier 11c` now writes 12 of 13 programs whole. Before, it wrote 4.

| program | what unlocks it | parity (`--action --short`) |
|---|---|---|
| RETARDED_NEWS | `moving_charge` with `motion starting` | equal |
| DIPOLE_RADIATES | `motion oscillating` | equal |
| THIRD_LAW_FAILS_AND_THE_FIELD_PAYS | `motion uniform` | equal |
| WITHOUT_DISPLACEMENT_CURRENT | `motion starting` and `rest` | equal in another order of calls |
| PAINT_B_WATCH_E | `cells 60 and 60`, `paint_field` | equal runs, other calls |
| FLASH_IN_FLATLAND | `cells 80 and 80`, `polarization across`, `paint_field`, `release_field` | equal runs, other calls |
| RADIO_ANTENNA_RADIATES | `cells 140 and 140`, a source's `current` in A | equal runs, other calls |
| PULSE_CROSSES_THE_GRID | `paint_field`, `release_field` on a line | equal runs, other calls |
| PUSH_A_LONG_ROD | waits: `set_velocity` has no row | partly |

The four programs of a moving charge are equal bit for bit, the retarded paths too. In the programs with
other calls, the preset gives a place or a width as floats, and the program gives them as quantities in metres. The
runs are equal. The Euler-Lagrange accelerations agree in all 12.

### The principles report on three programs

| program | what the report says |
|---|---|
| RETARDED_NEWS | the field of each charge at the other, at 2.5 ns and 5 ns: \|E - (-grad phi - dA/dt)\| / \|E\| at most 4.0e-16 |
| RADIO_ANTENNA_RADIATES | the plane of 140 x 140 cells, across, S = 0.5, 20 steps: the Yee step against MaxwellPlane, 8.1e-15 in E and 5.7e-15 in c B |
| PAINT_B_WATCH_E | 60 x 60 cells, in plane: 1.2e-15 in E and 1.6e-15 in c B, agree to rounding |

DIPOLE_RADIATES gives 12 rows of the Lienard-Wiechert check, the largest 5.9e-16. The check of a line grid stays
as in decision A10.4: CAVITY_STANDING_WAVE gives 1.5e-14 on 490 cells.

## Tiers 11b and 11d complete (2026-12-06, decisions A11.8 and A11.9)

All 6 programs of Tier 11b and all 23 programs of Tier 11d are now whole.

| tier | program | what unlocks it | parity (`--action --short`) |
|---|---|---|---|
| 11b | FARADAYS_RING_1831 | `drive_ring` | equal |
| 11b | COPPER_PIPE_BRAKE | the magnet named by its name; the extent as a pair | equal |
| 11b | COPPER_PIPE_STACKS | as COPPER_PIPE_BRAKE, three pipes | equal |
| 11d | CHERENKOV_CONE | `wake_charge` with `index 2.0` | equal runs, other calls |
| 11d | NEGATIVE_INDEX_UNIVERSE | a slab with `index -1.0` | equal runs, other calls |
| 11d | ANTI_REFLECTION_COATING | a coating with `layer_index 1.2316` | equal runs, other calls |

In Tier 11d the one other call is `set_axes 2`, as in decision A10.5. Tier 11b has 5 equal programs and LENZ_REVERSED
with equal runs (decision A10.3).

For COPPER_PIPE_BRAKE the report now says that the Rayleigh force of the tube breaks the time shift. E falls from
0.1001662515 J to 2.4e-5 J. For NEGATIVE_INDEX_UNIVERSE, 7 of 7 corners in each slab hold dS/dxi = 0, with n = 1.517
and with n = -1.

One program of Tier 11 waits: PUSH_A_LONG_ROD (Tier 11c) needs a row for `set_velocity`.

## Tier 13b: the interval as the action (2026-12-06, decisions A11.10 and A11.11)

The action of a free particle is S = -m c^2 integral d tau. Lorentz invariance is the symmetry: a boost keeps the
interval. `tools/migrate.py --tier 13b` writes 15 of 17 programs whole.

### Parity (`--action --short`)

| verdict | programs | difference |
|---|---|---|
| equal | 11 | none |
| equal in another order of calls | 4 | `relativity on` or `speed_of_light` comes before the bodies |
| partly | 1 | PUSHED_STEEL_ROD: `set_velocity` has no row |
| refused | 1 | LIGHT_CLOCK: the watch reads a mirror that the program does not declare (E305) |

The Euler-Lagrange accelerations agree with the Scene's at the start in all 15. SUNS_MOVE_REACHES_THE_EARTH does not
lower through the action: gravity at c (A13.30) is a retarded pull, and the action has no term for it yet.

### The principles report on three programs

| program | what the report says |
|---|---|
| TWIN_PARADOX | the interval of each twin is kept under a boost of 0.6 c (4.8e-16 and 7.0e-14); each twin's interval is 3.15576e8 s, the home twin's clock 3.15576e8 s, the travelling twin's clock 1.90052e8 s |
| ELECTRONS_AT_THE_ULTIMATE_SPEED | E = gamma m c^2: 1.6198e-13 J for the 0.5 MeV electron, kept; the interval is kept for all five; at 15 MeV the range is 1.2e-2 of d tau^2, the cancellation in dt^2 - dx^2 / c^2 near c |
| MR_TOMPKINS_TOWN | c = 10 m/s, a what-if universe (A13.25); the cyclist at 5 m/s: tau 8.66025 s in 10 s, as 10 s / gamma |

The theory line names Einstein's relativity: Lorentz boosts keep the interval d tau (A13.19). The framework's
invariance says "Galilean: no; Lorentz: yes".

## Tier 12: statistics by the action (2026-12-06, decisions A11.12 and A11.13)

A gas of hard discs is billiards, a variational system. The noise of the walls, the kicks and the Markov rules has no
L, and the report labels its source. Brownian grains have the Onsager-Machlup action.

### Parity (`--action --short`), 52 presets

| verdict | programs | difference |
|---|---|---|
| equal | 36 | none |
| equal in another order of calls | 7 | a wall, a piston or the snapshots come after the gas |
| equal runs, other calls | 1 | CHAUDESAIGUES_ON_A_LINE: `axes 1`, the default, comes first in the program |
| partly | 8 | five rows wait (A11.12); three van der Waals programs are by hand |

DEMON_WHO_NEVER_FORGETS had `erase` on in the program and off in the preset. `migrate.py` now writes a switch that is
off where its default is on, and the program is now equal.

A run to the stop gives "readings differ" on Tier 12. The check of the evidence asks for evidence lines, and the
programs of Tier 12 have none yet.

### The principles report on three programs

| program | what the report says |
|---|---|
| PERRINS_RINGS | 10000 steps and axes of the gamboge grains: mean S = 0.50743 +- 0.00734, +1.0 sigma from 1/2, agree |
| MOLECULES_NEVER_MEET | 400 discs: free path 4.72e-9 m, Kn = 0.111, Kn^2 = 0.012, 1/sqrt(N) = 0.05: the grain "particles" |
| ISING_ONSAGERS_TEMPERATURE | each lattice a Markov chain of Metropolis's rule from the seeded generator: no L, E = -J sum s_i s_j - h sum s_i |

MOLECULES_NEVER_MEET bends the collisions off. Thus its discs meet no disc, and the free path of the table is the one
of discs that meet. The report reads Kn from the diameter alone.

## The waits of Tiers 11c, 12 and 13b cleared (2026-12-06, decisions A11.14 to A11.18)

All 13 programs of Tier 11c, all 52 programs of Tier 12 and all 17 programs of Tier 13b are now whole.

| tier | program | what unlocks it | parity (`--action --short`) |
|---|---|---|---|
| 11c | PUSH_A_LONG_ROD | `strike` | equal in another order of calls |
| 13b | PUSHED_STEEL_ROD | `strike` | equal in another order of calls |
| 13b | LIGHT_CLOCK | the clock named as a body by its first mirror | equal runs, other calls (the preset reads `objects()`) |
| 12 | REVERSED_GAS | `reverse_gas` | equal in another order of calls |
| 12 | KAC_RING_BACKWARDS | `reverse_ring` | equal |
| 12 | ISING_HYSTERESIS | `ramp_spin_field` | equal in another order of calls |
| 12 | ENGINE_WITHOUT_COLLISIONS | `axes 3` of a heat engine | equal |
| 12 | VAN_DER_WAALS_ISOTHERM, CONTINUITY_OF_STATES, CRITICAL_ISOTHERM | `floats` written by the tool | equal |
| 12 | ANDREWS_CARBON_DIOXIDE | `critical_temperature`, `critical_pressure` | equal |

### Tier 12 to the stop (`--action`)

The evidence of Tier 12 comes from `evidence_kept` (decision A11.17). A run to the stop now compares it.

| verdict | programs |
|---|---|
| equal | 37 |
| equal in another order of calls | 6 |
| equal runs, other calls | 1 (CHAUDESAIGUES_ON_A_LINE, as before) |
| slower than 30 s to the stop, equal with `--short` | 8 |

Ten of the 11 programs with evidence ran to the stop. Their evidence is equal. They are Perrin, Chaudesaigues, Einstein's relation,
the power stations, Andrews, Miller and Kusch, Boyle, Newton against Laplace, Fourier and the spontaneous
magnetization. ISING_IN_SPACE runs for more than 168 s. The check of ISING_IN_SPACE uses `--short`.

### A grid of space

The principles report checks a grid of three axes (decision A11.18). For a box of 12 x 12 x 12 cells with S = 0.5, the
report gives this row:

| grid | check (periodic) | \|dE\| / \|d cB\| over max \|E\| | verdict |
|---|---|---|---|
| box | 12 x 12 x 12 cells, S = 0.5, 20 steps | 7.4e-16 / 7.7e-16 | agree to rounding |

No preset of Tier 11c has a grid of three axes yet.

## Tier 13a: the continuum by its density (2026-12-06, decisions A11.19 and A11.20)

An ideal fluid is variational in the labels of its parcels. The pressure is the multiplier of incompressibility.
Viscosity is a Rayleigh density, and diffusion has no L.

### Parity (`--action --short`), 25 presets

| verdict | programs | difference |
|---|---|---|
| equal runs, other calls | 22 | the header writes `step`: the preset sets no step, and the flow or the grid sets the Scene's step |
| not written | 3 | the Scene refuses the preset by design: DYE_IN_A_STREAM_COURANT_TWO, TAYLOR_GREEN_COURANT_TWO, CHANNEL_POISEUILLE_STEP_PAST_BOUND |

In the five dye programs the preset also calls `set_axes 1`. The program writes `axes 1`, the default, and makes no
call. The runs are equal in all 22.

### The principles report on three programs

| program | what the report says |
|---|---|
| TAYLOR_GREEN_PROJECTED | an ideal fluid, 32 places, Re = inf, max div u = 9.43e-13 1/s; T / rho falls from 9.8696 to 7.18699 m^4/s^2, so the step's own 1/Re = 0.0404 |
| DYE_SPREADS | r = 2.66, C = 0, sqrt(2 D t) / dx = 46.1; the dye integral c dx is 1 kg/m^2 at the start and now, kept to 6.8e-14 |
| LID_DRIVEN_CAVITY | the Rayleigh density of viscosity at Re = 100, 1/Re = 0.01 on the tree's edge; max div u = 5.74e-7 1/s; T / rho grows from 0 to 0.0287 m^4/s^2, as the lid drives the fluid |

VORTEX_WITHOUT_THE_PROJECTION has the constraint off (A13a.2.1 bent). Its max div u is 4.17 1/s, and its step's own
1/Re is 0.0555.

## Tiers 14a to 14e through the action (2026-12-06, decisions A11.21 to A11.25)

`tools/migrate.py` writes every program of Tiers 14a to 14e whole: 7, 17, 4, 4 and 9.

### Parity (`--action`, to the stop)

| tier | equal | equal in another order of calls | slow (`--short`, equal) |
|---|---|---|---|
| 14a | 5 | 0 | 2: WAVE_PACKET_SPREADS and TUNNELLING_THROUGH_A_BARRIER (`--short`: equal in another order of calls) |
| 14b | 17 | 0 | 0 |
| 14c | 4 | 0 | 0 |
| 14d | 4 | 0 | 0 |
| 14e | 9 | 0 | 0 |

The evidence of 13b is also compared now: 16 of 17 programs are equal to the stop. SUNS_MOVE_FELT_AT_ONCE runs for
more than 25 s.

### The principles report on three programs

| program | what the report says |
|---|---|
| WAVE_PACKET_SPREADS | 200 steps: the norm is 1 at the start and now (2.5e-14), <H> = 1.525113e-21 J kept to 1.6e-14; sigma_x sigma_p / hbar = 1.12 at t = 2 t_s, as 1/2 sqrt(1 + 4) |
| TUNNELLING_THROUGH_A_BARRIER, 200 steps | the norm kept to 2.5e-14, <H> = 1.580731e-19 J kept; k0 sigma = 5.42: the packet holds few wavelengths, so the world is on the quantum side of the edge |
| BELL_CHSH | the singlet: S = 2.8734 +- 0.0440, +19.9 sigma from 2, beyond every local model; the local model: S = 1.9326 +- 0.0554, -1.2 sigma, within the local bound |

The singlet's S is +1.0 sigma from 2 sqrt(2) = 2.8284.

## Tier 15a: the geodesic action (2026-12-06, decision A11.26)

Both programs of Tier 15a are equal in another order of calls (`--action --short`).

| program | body | GM / (r c^2) | v^2 / c^2 | the tree's edge |
|---|---|---|---|---|
| GPS_CLOCKS | Satellite clock | 1.670e-10 | 1.670e-10 | Newton within the share 3.3e-10 |
| GPS_CLOCKS | Ground clock | 6.961e-10 | 0 | Newton within the share 7.0e-10 |
| POUND_REBKA_1960 | Top clock | 6.961e-10 | 0 | Newton within the share 7.0e-10 |

The satellite's two shares are equal, as for a circular orbit: v^2 = GM / r.

## Tiers 15b to 15d: the geodesic action (2026-12-15, decisions A12.1 to A12.3)

The presets of 15b and 15c now have a stop that the physics names (A12.1). `tools/migrate.py` writes the 7 programs
of Tiers 15b to 15d whole.

### Parity (`--action`)

| tier | equal | equal in another order of calls | slow (`--short`, equal) |
|---|---|---|---|
| 15b | 0 | 2 | 0 |
| 15c | 0 | 2 | 0 |
| 15d | 1 | 0 | 2: GW150914_CHIRP and GW150914_TRACK (1143 steps in ranges, more than 3 minutes) |

In the other order, the program sets the step before the bodies, and the preset sets it after them.

### The principles report on three programs

| program | what the report says |
|---|---|
| MERCURY_PERIHELION | E and p agree in their ranges; J kept to 1.2e-15; e = 0.205636 at the start and the stop; the Runge-Lenz vector turns -14.71 arcseconds, the Verlet step's own turn |
| SUN_BENDS_LIGHT | the ray: GM / (r c^2) = 7.1e-8 and v^2 / c^2 = 1, a null ray past the expansion; the Scene's ray bends by 4.24e-6 rad, 0.875 arcseconds, Soldner's half |
| HULSE_TAYLOR_DECAY | the ranges at the stop are wider than r; p_x, p_y and J are read from the middles, each within N u S (A12.3) |

### The tree's edges, read from the run

| program | body | GM / (r c^2) | v^2 / c^2 | the tree's edge |
|---|---|---|---|---|
| MERCURY_PERIHELION | Mercury | 3.210e-08 | 3.870e-08 | Newton within the share 7.1e-8 |
| BLACK_HOLE_ORBITS | Test particle | 0.125 | 0.2125 | the strong field, share 0.34 |
| SUN_BENDS_LIGHT | Ray | 7.071e-08 | 1 | a null ray |
| HULSE_TAYLOR_DECAY | Companion | 2.846e-06 | 2.340e-06 | Newton within the share 5.2e-6 |

## Tier 16a: the densities of Dirac and Klein-Gordon (2026-12-15, decision A12.4)

`tools/migrate.py` writes the 5 programs whole. Parity (`--action`, to the stop): 5 equal.

### The principles report on three programs, and the tree's edges

| program | parameter | value | the tree's edge |
|---|---|---|---|
| ZITTERBEWEGUNG | omega / (m c^2 / hbar) | 2.0065 | Dirac's 2 |
| ZITTERBEWEGUNG | amplitude / (hbar / m c), against the width 6 | 0.4789 | the two signs of the energy mix |
| ZITTERBEWEGUNG | the amplitude of a packet of one sign | 3.5e-13 | no trembling: the side of Schrodinger |
| KLEIN_STEP_1929 | V0 / (m c^2) | 6 | past E + m c^2 = 3: pairs, the one-particle theory breaks |
| KLEIN_STEP_1929 | R | 0.1459 | the limit at V0 -> inf is 0.0718 |
| KLEIN_GORDON_LATTICE | v_g on the lattice / v_g of the continuum, k dx = 0.2 | 0.9962 | the continuum within 1e-2 |
| KLEIN_GORDON_LATTICE | the same, k dx = 1 | 0.9039 | past the lattice's edge |

## Tier 16c: the Pauli limit and the Lorentz group (2026-12-15, decision A12.5)

`tools/migrate.py` writes the 2 programs whole. Parity (`--action`, to the stop): 2 equal.

| program | parameter | value | the tree's edge |
|---|---|---|---|
| THOMAS_DOUBLET | the doublet, no Thomas half | 2.188665e10 Hz | +728344 sigma from NIST's 1.096905e10 +- 1.5e4 Hz |
| THOMAS_DOUBLET | the doublet, the Thomas half | 1.094332e10 Hz | -1716 sigma |
| THOMAS_DOUBLET | the doublet, the Thomas half and a_e | 1.096868e10 Hz | -24.8 sigma, before the model error |
| THOMAS_DOUBLET | (v / c)^2 = (alpha / 2)^2 | 1.33e-5 | the order of the first omitted term |
| WIGNER_SWEEP | the angle at beta = 0.1 | 0.00503 rad | beta^2 / 2 = 0.00500: the Thomas limit within 1e-2 |
| WIGNER_SWEEP | the angle at beta = 0.99 | 1.29051 rad | past the small-beta limit |

## Tier 17a: a field on a lattice (2026-12-15, decision A12.6)

`tools/migrate.py` writes the program whole. Parity (`--action`, to the stop): 1 equal.

| program | parameter | value | the tree's edge |
|---|---|---|---|
| CASIMIR_LATTICE | E / E_continuum - 1 at N = 200 | 1.018e-6 | pi^2 / (240 M^2) = 1.018e-6 |
| CASIMIR_LATTICE | the same at N = 800 | 6.567e-8 | 6.409e-8; the energy's range grows with N |
| CASIMIR_LATTICE | the plates' pressure at 1 micrometre | -1.3001e-3 Pa | the continuum's figure |

## Tier 17b: QED as calculators (2026-12-15, decision A12.7)

`tools/migrate.py` writes the 5 programs whole. Parity (`--action`, to the stop): 5 equal.

| program | parameter | value | the tree's edge |
|---|---|---|---|
| ELECTRON_ANOMALY | a_e to order 3 | 1.159652231241e-3 | the first omitted term 5.57e-11 |
| ALPHA_TEN_TIMES | a_e to order 3 at 10 alpha | 1.145167101855e-2 | the first omitted term 5.57e-7; alpha / pi = 0.023 |
| KLEIN_NISHINA_SWEEP | sigma_KN / sigma_T at 0.001 MeV | 0.9961 | Thomson within 1e-2 |
| KLEIN_NISHINA_SWEEP | sigma_KN / sigma_T at 10 MeV | 0.0766 | past Thomson's limit |
| KUSCH_FOLEY_1948 | alpha / (2 pi) | 1.161410e-3 | the first omitted term 1.77e-6 |

## Tier 17c: lattice Monte Carlo by the Euclidean action (2026-12-15, decision A12.8)

`tools/migrate.py` writes the 7 programs whole. The Ising presets use the `spin_lattice` row of Tier 12.

| verdict (`--action`) | programs | difference |
|---|---|---|
| equal | 1 | ISING_CRITICAL_COUPLING_BY_MONTE_CARLO |
| equal (`--short`) | 1 | ISING_FINITE_SIZE_DRIFT: four lattices, more than 3 minutes to the stop |
| equal runs, other calls | 5 | the program writes `step 0.01 s`, the Scene's default, as a call; the preset makes no call |

| program | evidence row | z | the theory's side |
|---|---|---|---|
| ISING_CRITICAL_COUPLING_BY_MONTE_CARLO | Onsager's kT_c / J = 2.26919, against 2.27287 +- 0.017 | -0.2 | agree |
| HIGGS_KAPPA_SWEEP | the tree level sqrt(kappa / beta) at kappa = 0.25, against the decay length | +0.1 | agree |
| HIGGS_KAPPA_SWEEP | the same at kappa = 3 | -111.8 | disagree: past the tree level |
| PHI4_CRITICAL_COUPLING | the Ising limit kappa_c = 0.440687, against 0.677156 +- 0.0027 | -87.9 | disagree: lambda is finite |
| HIGGS_ELITZUR_ZERO | the gauge-variant one-point function is 0 | +0.1, -0.6 | agree |

## Tier 17d: the Standard Model as calculators (2026-12-15, decision A12.9)

`tools/migrate.py` writes the 6 programs whole. Parity (`--action`, to the stop): 6 equal.

| program | evidence row | z | the theory's side |
|---|---|---|---|
| COUNTING_NEUTRINOS | the invisible width at three kinds, tree level | -0.3 | agree |
| COUNTING_NEUTRINOS | N_nu = 3, against 2.98772 +- 0.008 | +1.5 | agree |
| FIRST_ROW_UNITARITY | 1, against the first row's sum 0.998363 +- 0.00073 | +2.2 | agree |

## Tier 18a: the Friedmann equations from the minisuperspace action (2026-12-15, decision A12.10)

`tools/migrate.py` writes the 7 programs whole with the rows `universe` and `comoving_galaxy`.

| verdict (`--action`, to the stop) | programs | difference |
|---|---|---|
| equal | 2 | AGE_OF_THE_UNIVERSE, SUPERNOVAE_ACCELERATE |
| equal in another order of calls | 5 | the program sets the step before the universe or the hosts |

| program | parameter | value | the tree's edge |
|---|---|---|---|
| EXPANDING_LAMBDA_HALF | a_ddot / a by differences, against the Euler-Lagrange equation | 1.191360e-36 1/s^2 | share 2.8e-7, the error of the differences |
| EXPANDING_LAMBDA_HALF | Omega_Lambda / (Omega_m a^-3) now | 1.0 | above 1/2: Lambda drives the acceleration (q = -0.25) |
| EXPANDING_EINSTEIN_DE_SITTER | a_ddot / a, against the Euler-Lagrange equation | -2.382721e-36 1/s^2 | share 2.5e-7; q = 0.5 |
| AGE_OF_THE_UNIVERSE | v / c of the far host | 0.4494 | the flow is not Newtonian motion there |
| AGE_OF_THE_UNIVERSE | Einstein-de Sitter's age 2 / (3 H0) | -7.3 sigma | disagree |
| AGE_OF_THE_UNIVERSE | flat Lambda-CDM at Planck's parameters | +0.6 sigma | agree |

## Tiers 18b to 18d: the first minutes, recombination and growth (2026-12-15, decision A12.11)

Tier 18b has no presets. `tools/migrate.py` writes the 2 + 2 programs of 18c and 18d whole. Parity (`--action`, to the
stop): 4 equal.

| program | parameter | value | the tree's edge |
|---|---|---|---|
| RECOMBINATION_SAHA | Saha's z of x_e = 1/2 | 1369.06 | 279 above Planck's z_* = 1089.92: equilibrium fails, a rate law takes over |
| GROWTH_BASE | D(0.5), with D(1) = 1 | 0.606706 | Einstein-de Sitter's 0.5: Lambda slows the growth |
| GROWTH_BASE | f at a = 0.5 | 0.87658 | Linder's fit 0.87606, share 6.0e-4 |
| JEANS_DECOUPLING | the Jeans length before z_* | 1.293 Mpc | c_s / c = 0.453: pressure holds the baryons |
| JEANS_DECOUPLING | the Jeans length after z_* | 55.1 pc | the adiabatic gas |
| all four | v / c of the far host | 0.0022 | Newton's flow within 1e-2 |

## Tier 19: stars by their variational principle (2026-12-15, decision A12.12)

`tools/migrate.py` writes the 3 programs whole. Parity (`--action`, to the stop): 3 equal.

| program | parameter | value | the tree's edge |
|---|---|---|---|
| SUN_AS_A_POLYTROPE | n = 3: rho_c / rho_mean, T_c | 54.18, 1.2026e7 K | bound for n < 5 |
| SUN_AS_A_POLYTROPE | n = 1.5: rho_c / rho_mean, T_c | 5.99, 7.58e6 K | bound for n < 5 |
| EDDINGTON_LIMIT | L_sun / L_Edd | 2.61e-5 | gravity holds the gas |
| EDDINGTON_LIMIT | L / L_Edd at 100 solar masses | 0.26 | the balance ends at 1 (an illustrative L) |
| BALMER_PEAK | T of the peak of the n = 2 share | 9870 K | below the limit of A19.3 near 11 200 K |

## Programs on the action form, per tier (2026-12-15)

"Whole" is a program with no `# not yet:` line and no error from the checker. "Action form" is a whole program that
`action.through` lowers through the IR. The figures come from the corpus, tests/language/corpus.

| tier | programs | whole | action form |
|---|---|---|---|
| 0 | 42 | 42 | 41 |
| 1 | 52 | 52 | 50 |
| 2 | 26 | 26 | 26 |
| 3 | 22 | 22 | 22 |
| 4 | 33 | 33 | 33 |
| 5 | 64 | 64 | 60 |
| 6 | 18 | 18 | 18 |
| 7 | 22 | 22 | 22 |
| 8 | 23 | 23 | 23 |
| 9 | 33 | 23 | 23 |
| 10 | 11 | 1 | 0 |
| 11a | 24 | 24 | 24 |
| 11b | 6 | 6 | 6 |
| 11c | 13 | 13 | 13 |
| 11d | 23 | 23 | 23 |
| 12 | 52 | 52 | 52 |
| 13a | 22 | 22 | 22 |
| 13b | 17 | 17 | 16 |
| 14a | 7 | 7 | 7 |
| 14b | 17 | 17 | 17 |
| 14c | 4 | 4 | 4 |
| 14d | 4 | 4 | 4 |
| 14e | 9 | 9 | 9 |
| 15a | 2 | 2 | 2 |
| 15b | 2 | 2 | 2 |
| 15c | 2 | 2 | 2 |
| 15d | 3 | 3 | 3 |
| 16a | 5 | 5 | 5 |
| 16b | 3 | 3 | 3 |
| 16c | 2 | 2 | 2 |
| 17a | 1 | 1 | 1 |
| 17b | 5 | 5 | 5 |
| 17c | 7 | 7 | 7 |
| 17d | 6 | 6 | 6 |
| 18a | 7 | 7 | 7 |
| 18b | 0 | 0 | 0 |
| 18c | 2 | 2 | 2 |
| 18d | 2 | 2 | 2 |
| 19 | 3 | 3 | 3 |
| all | 596 | 576 | 567 |

Tier 10 is the catalogue of systems (decision A8.7). 10 of its 11 programs wait for rows, and the IR does not lower
the other. In Tiers 0, 1, 5 and 13b, 8 whole programs hold a part that the IR does not hold. In Tier 9, 10 programs
wait for rows. Tier 18b has no presets.
