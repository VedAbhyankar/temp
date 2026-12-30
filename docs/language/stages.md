# The stages

A program passes through seven stages. Each stage takes the output of the stage before it. An error stops the chain after the stage that finds it.

| Stage | Input | Output | Code |
|---|---|---|---|
| lex | the program text (UTF-8) | tokens with their spans, comments as trivia, lexical errors E102 to E108 | simulation/language/frontend/lexer.py |
| parse | the program text | the syntax tree (simulation/language/frontend/syntax.py), syntax errors E200 to E218 | simulation/language/frontend/parser.py, expressions.py |
| link | the syntax tree | the program with each part in place, the declared names, errors E301 to E310 and E701 to E705 | simulation/language/frontend/expand.py, names.py |
| check | the linked program | errors of types and units (E4xx), tiers and assumptions (E5xx), counts (E6xx), records (E71x), action rows (E44x) | simulation/language/checker/check.py, statements.py, stance.py, defaults.py, records.py, evaluate.py |
| action | the checked program | the ActionWorld: the coordinates, the terms of L, the constraints, the non-variational parts, the Euler-Lagrange equations, the integrator | simulation/language/lowering/action.py, action_view.py, simulation/action_world.py |
| lower | the checked program | the form: the Scene calls in phase order, the watches, the questions, the defaults (`--json` gives the whole form) | simulation/language/lowering/lower.py, form.py, action.py |
| run | the form | the run to the stop: each watch's time with its range, each answer, each evidence | simulation/language/analysis/run.py, answers.py |

Lint is not part of the chain. It reads a program that has no error and reports what is legal but looks wrong.

| Command | Stages |
|---|---|
| `world.py stage NAME FILE` | the stages up to NAME; prints the output of NAME |
| `world.py link FILE` | lex, parse, link |
| `world.py build FILE` | lex to lower; resolves the externals; writes FILE.world |
| `world.py run FILE` | lex to run (or run alone, for FILE.world) |
| `world.py lint FILE` | lex to lower, then lint |
| `world.py fmt FILE` | lex, parse; writes the canonical form |

The outputs below are from `worlds/tier0/BALL_DROP.scene`:

```scene
scene "Ball dropped from 20 m"
  description "The spec's first scenario: a ball let go 20 m up lands at 2.018 s at 19.82 m/s."
  follow Ball
  view vertical

tier 0

axes 2
step 0.001 s
planet earth

model error "the uniform field over the drop" uniform_field_model_error(20 m, earth) by "first omitted term" from "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)"
model error "the air's share of the fall" riccioli_drag_shift() by "sourced estimate" from "Riccioli 1651, p. 387, class IV, row 1: a 10-ounce ball 15 feet behind a 20-ounce ball of one size after 280 feet, scaled to 8 ounces as (A/m)"

body Ball
  place (0.0, 20.0) m
  velocity (0.0, 0.0) m/s
  mass 1.0 kg

watch w1: Ball.y reaches 0.0 m

stop when w1

evidence "Law of fall: height fallen as t^2 from rest": 2 against dataset TIMED_FALLS "Riccioli 1651, the power of the time in h = c n^b" with model "the air's share of the fall"
```

## 1. lex

The lexer reads one line at a time. It gives each token its class from the tables (keyword, unit, name, number, string, label, assumption, operator) and its span. It emits INDENT and DEDENT from the indentation.

`python tools/world.py stage lex worlds/tier0/BALL_DROP.scene` (the first 24 of 107 tokens):

```text
at      kind     text
1:1     KEYWORD  scene
1:7     STRING   "Ball dropped from 20 m"
1:31    NEWLINE
2:3     INDENT
2:3     NAME     description
2:15    STRING   "The spec's first scenario: a ball let go 20 m up lands at 2.018 s at 19.82 m/s."
2:96    NEWLINE
3:3     NAME     follow
3:10    NAME     Ball
3:14    NEWLINE
4:3     NAME     view
4:8     NAME     vertical
4:16    NEWLINE
6:1     DEDENT
6:1     KEYWORD  tier
6:6     NUMBER   0
6:7     NEWLINE
8:1     NAME     axes
8:6     NUMBER   2
8:7     NEWLINE
9:1     NAME     step
9:6     NUMBER   0.001
9:12    UNIT     s
9:13    NEWLINE
```

## 2. parse

The parser builds one node for each statement. After an error it continues at the next line. The output below shows one row for each statement: its first line, its node and its source.

`python tools/world.py stage parse worlds/tier0/BALL_DROP.scene`:

```text
line  node          source
1     Header        scene "Ball dropped from 20 m"
6     Tier          tier 0
8     Construct     axes 2
9     Construct     step 0.001 s
10    Construct     planet earth
12    ModelError    model error "the uniform field over the drop" uniform_fie...
13    ModelError    model error "the air's share of the fall" riccioli_drag_s...
15    Construct +5  body Ball
20    Watch         watch w1: Ball.y reaches 0.0 m
22    Stop          stop when w1
24    Evidence      evidence "Law of fall: height fallen as t^2 from rest": 2...
```

## 3. link

Link replaces each `include` with the statements of the part. It checks the hash of each part against worlds/scene.lock. It then resolves each name to its declaration.

`python tools/world.py stage link worlds/tier0/BALL_DROP.scene`:

```text
parts  0
names  2
  kind   name  at
  body   Ball  BALL_DROP.scene:15
  watch  w1    BALL_DROP.scene:20
```

## 4. check

Check gives every value its type and unit. It checks each slot against the construct table, each tier against the tier the program states, and each bend against the assumptions registry. No output means no error.

`python tools/world.py stage check worlds/tier0/BALL_DROP.scene`:

```text
worlds/tier0/BALL_DROP.scene: 0 errors.
```

## 5. action

The action stage reads the program as mechanics states it: a configuration space, an action on it and constraints. Each body is a particle, and each field, force and spring is a term of L. The stage labels each part that no term of L gives as non-variational. It eliminates each holonomic constraint by a generalized coordinate. It writes the Euler-Lagrange equations where the terms have a known form, else M, Q and q'' at the start. Lower makes the Scene calls from this world.

`python tools/world.py stage action worlds/tier0/BALL_DROP.scene`:

```text
theory
  node    newtonian (Newtonian gravity and particle mechanics)
  action  S = ∫ dt [Σ ½ m v² + Σ_{a<b} G m_a m_b / r_ab − U_ext], made stationary (Hamilton's principle)
  axes    2

coordinates
  name  space  held  place      velocity    mass
  Ball  plane  free  (0, 20) m  (0, 0) m/s  1 kg
  generalized  Ball.x Ball.y (2 dof)

lagrangian
  part  kind                  expression
  T     kinetic               1/2 * 1 kg * |Ball.v|^2
  U     planet field (earth)  -G M m / |x - X| + G M m / R, X = (0, -R) the centre (A5.27)

constraints
  none: every particle is free

non-variational
  none: the world is variational whole

euler-lagrange
  equation                               with
  m Ball.x'' = -G M m (x - X)/|x - X|^3  m = 1 kg, X = (0, -R)
  structure at the start, M q'' = Q_U + Q_R + (velocity terms)
  q       M_ii  Q_U       Q_R  q''
  Ball.x  1     0         0    0 +- 0 m/s^2
  Ball.y  1     -9.82016  0    -9.82016 +- 5.9e-8 m/s^2

integrator
  method  Stormer-Verlet
  why     variational for L = T - U, bodies with a mass (truncation estimated, A5.6); exact x(t) for bodies with no mass
  ids     A10.9 A5.6 A0.18

subsystems
  none
```

The same stage on `worlds/general/ROD_PENDULUM.scene`. A rod holds the bob, so the world keeps one angle:

```scene
scene "A pendulum made by a rod"
  description "A bob held 1 m from a pivot by a constraint, in the Earth's pull: the compiler finds the angle itself; released at 36.87 degrees, it turns back at half its period, 1.02909 s."
  no_evidence "an idealized pendulum with the scenario's own numbers: a rigid massless rod, no air"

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

watch turn: Bob.v.x reaches 0 m/s
stop when turn
```

`python tools/world.py stage action worlds/general/ROD_PENDULUM.scene`:

```text
theory
  node    newtonian (Newtonian gravity and particle mechanics)
  action  S = ∫ dt [Σ ½ m v² + Σ_{a<b} G m_a m_b / r_ab − U_ext], made stationary (Hamilton's principle)
  axes    2

coordinates
  name  space  held             place          velocity    mass
  Bob   plane  by a constraint  (0.6, -0.8) m  (0, 0) m/s  1 kg
  generalized  Bob.theta (1 dof)

lagrangian
  part  kind                  expression
  T     kinetic               1/2 * 1 kg * |Bob.v|^2, v from the constraint's coordinate
  U     planet field (earth)  -G M m / |x - X| + G M m / R, X = (0, -R) the centre (A5.27)

constraints
  kind  what                 handled
  rod   |Bob - Pivot| = 1 m  eliminated: the angle Bob.theta

non-variational
  none: the world is variational whole

euler-lagrange
  equation                             with
  Bob.theta'' = -(g/l) sin(Bob.theta)  g = G M/(R + y_A)^2 = 9.820223 m/s^2, l = 1 m, g/l = 9.820223 1/s^2
  check at start  written -5.892134, compiled -5.8921362 1/s^2; gap 3.8e-7 of it: the pull changes over the swing, order 2 l/R = 3.1e-7
  structure at the start, M q'' = Q_U + Q_R + (velocity terms)
  q          M_ii  Q_U       Q_R  q''
  Bob.theta  1     -5.89214  0    -5.89214 +- 3.5e-8 1/s^2

integrator
  method  stormer-verlet
  why     H = T(p) + U(q) with M constant: variational (Marsden and West 2001), A10.9

subsystems
  none
```

## 6. lower

Lower turns each construct into Scene calls through the construct table. The programs of Tiers 0 to 9 pass through the action IR (action.through) where the IR holds them. The calls run in six phases: settings, bodies, links, forces, watches, stop.

`python tools/world.py stage lower worlds/tier0/BALL_DROP.scene`:

```text
tier     0 (needs 0)
axes     2
calls    9  by phase 2:5 3:2 5:1 6:1
watches  w1
defaults
  integrator  explicit euler  A5.7

n  phase  call               arguments
0  2      set_axes           axes=2
1  2      set_step_size      dt=0.001
2  2      set_planet         planet=earth
3  2      carry_model_error  label=the uniform field over the drop size=6.16557e-5 basis=first o...
4  2      carry_model_error  label=the air's share of the fall size=0.062488 basis=sourced estim...
5  3      add_body           name=Ball x=(0, 20) v=(0, 0) mass=1
6  5      watch_position     object_id=Ball x=0 axis=1  -> w1
7  6      stop_when          watch=w1
8  3      step_by_action     object_id=Ball
```

## 7. run

Run makes the calls on a new Scene, runs it to the stop and answers the questions from the record of the run. Each time is an enclosure: low and high are the ends of its range.

`python tools/world.py stage run worlds/tier0/BALL_DROP.scene`:

```text
program  BALL_DROP.scene
stop     stop when w1

watch  t         low     high    label
w1     2.0185 s  2.0180  2.0190  proven

verdict  prediction  record  σ      sep/σ  model  combined  evidence
agrees   2.0         1.992   0.059  0.093  0.062  0.086     Law of fall: height fallen as t^2 from rest

bundle          artifacts/runs/BALL_DROP
phase.svg       artifacts/runs/BALL_DROP/phase.svg (1 panels)
08_solution     artifacts/runs/BALL_DROP/08_solution.json
video_input     artifacts/runs/BALL_DROP/video_input.json (360 frames)
```

## 8. lint

Lint reports three kinds of finding. `format`: a line that the canonical form writes differently. `default`: a setting that the program leaves to the Scene's default, with its assumption. `unused`: a let, param or watch that no other line reads. A `format` or `unused` finding gives exit status 1.

`python tools/world.py lint worlds/tier0/BALL_DROP.scene`:

```text
where                         kind     finding
worlds/tier0/BALL_DROP.scene  default  integrator explicit euler: the Scene's default (A5.7)
```
