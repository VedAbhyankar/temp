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
  description "Converted to a turbulent fluid_box (k_omega_sst, wall_function on) with CSG obstacle geometry, coupled with an acoustic_box chamber monitored by a virtual microphone."
  view plane
  no_evidence "first-principles multi-entity general-solver conversion"

tier 10
axes 2
step 0.005 s
stop at 0.04 s

fluid_box Cavity
  nx 16
  ny 16
  viscosity 0.0036
  lid_speed 2.036
  length 0.861
  boundary channel
  turbulence k_omega_sst
  wall_function on
  obstacle_sdf "circle 0.367 0.472 0.105"

acoustic_box Chamber
  nx 16
  ny 16
  sound_speed 344.0
  length 0.861
  amplitude 1.207
  boundary absorbing
  obstacle_x 0.431
  obstacle_y 0.301
  obstacle_size 0.103

couple FlowToSound
  source Cavity
  target Chamber
  mode two_way
  strength 0.066

microphone Listener
  target Chamber
  x 0.637
  y 0.551
  sample_rate 44100

ask max_nu_t = Cavity.max_nu_t
ask wall_shear = Cavity.wall_shear
ask flow_peak_pressure = Cavity.peak_pressure
ask flow_energy = Cavity.energy
ask flow_div = Cavity.divergence
ask acoustic_energy = Chamber.energy
ask mic_peak = Listener.peak_pressure
ask mic_rms = Listener.rms_pressure
```

## 1. lex

The lexer reads one line at a time. It gives each token its class from the tables (keyword, unit, name, number, string, label, assumption, operator) and its span. It emits INDENT and DEDENT from the indentation.

`python tools/world.py stage lex worlds/tier0/BALL_DROP.scene` (the first 24 of 184 tokens):

```text
at     kind     text
1:1    KEYWORD  scene
1:7    STRING   "Ball dropped from 20 m"
1:31   NEWLINE
2:3    INDENT
2:3    NAME     description
2:15   STRING   "Converted to a turbulent fluid_box (k_omega_sst, wall_function on) with CSG obstacle geometry, coupled with an acoustic_box chamber monitored by a virtual microphone."
2:183  NEWLINE
3:3    NAME     view
3:8    NAME     plane
3:13   NEWLINE
4:3    NAME     no_evidence
4:15   STRING   "first-principles multi-entity general-solver conversion"
4:72   NEWLINE
6:1    DEDENT
6:1    KEYWORD  tier
6:6    NUMBER   10
6:8    NEWLINE
7:1    NAME     axes
7:6    NUMBER   2
7:7    NEWLINE
8:1    NAME     step
8:6    NUMBER   0.005
8:12   UNIT     s
8:13   NEWLINE
```

## 2. parse

The parser builds one node for each statement. After an error it continues at the next line. The output below shows one row for each statement: its first line, its node and its source.

`python tools/world.py stage parse worlds/tier0/BALL_DROP.scene`:

```text
line  node           source
1     Header         scene "Ball dropped from 20 m"
6     Tier           tier 10
7     Construct      axes 2
8     Construct      step 0.005 s
9     Stop           stop at 0.04 s
11    Construct +11  fluid_box Cavity
22    Construct +11  acoustic_box Chamber
33    Construct +6   couple FlowToSound
39    Construct +6   microphone Listener
45    Ask            ask max_nu_t = Cavity.max_nu_t
46    Ask            ask wall_shear = Cavity.wall_shear
47    Ask            ask flow_peak_pressure = Cavity.peak_pressure
48    Ask            ask flow_energy = Cavity.energy
49    Ask            ask flow_div = Cavity.divergence
50    Ask            ask acoustic_energy = Chamber.energy
51    Ask            ask mic_peak = Listener.peak_pressure
52    Ask            ask mic_rms = Listener.rms_pressure
```

## 3. link

Link replaces each `include` with the statements of the part. It checks the hash of each part against worlds/scene.lock. It then resolves each name to its declaration.

`python tools/world.py stage link worlds/tier0/BALL_DROP.scene`:

```text
parts  0
names  12
  kind   name                at
  field  Cavity              BALL_DROP.scene:11
  field  Chamber             BALL_DROP.scene:22
  field  FlowToSound         BALL_DROP.scene:33
  field  Listener            BALL_DROP.scene:39
  ask    max_nu_t            BALL_DROP.scene:45
  ask    wall_shear          BALL_DROP.scene:46
  ask    flow_peak_pressure  BALL_DROP.scene:47
  ask    flow_energy         BALL_DROP.scene:48
  ask    flow_div            BALL_DROP.scene:49
  ask    acoustic_energy     BALL_DROP.scene:50
  ask    mic_peak            BALL_DROP.scene:51
  ask    mic_rms             BALL_DROP.scene:52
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
not through the action: tier 10: the IR lowers Tiers 0 to 19 (section 5, A5, A6)
```

The same stage on `worlds/general/ROD_PENDULUM.scene`. A rod holds the bob, so the world keeps one angle:

```scene
scene "A pendulum made by a rod"
  description "Converted to a multi-entity unified_world with blind global-BVH contact discovery: self-colliding cloth with zero obstacle lists drops onto an unknown cad_flange, a deformable 3D tet beam, a discrete spring lattice, and a continuum 2D acoustic field monitored by a virtual microphone."
  view solid
  no_evidence "an idealized pendulum with the scenario's own numbers: a rigid massless rod, no air"

tier 10
axes 3
step 0.02 s
stop at 0.44 s

unified_world Arena
  substeps 2
  iterations 2
  kernel_sigma 0.439
  coupling_strength 1.189

world_entity Drape
  world Arena
  kind cloth
  x 0.0
  y 2.320
  z 0.0
  nx 6
  ny 6
  width 1.625
  height 1.625
  mass 0.203
  stiffness 2458.5
  damping 0.137
  gravity -9.81
  contact_radius 0.039
  self_collision on

world_entity Flange
  world Arena
  kind cad_flange
  x -0.207
  y 1.590
  z -0.054
  width 1.803
  height 0.16
  depth 1.538
  resolution 6

world_entity Ridge
  world Arena
  kind sculpted_ridge
  x 0.124
  y 1.08
  z 0.0
  radius 0.38
  sculpt_strength 0.16
  contact_radius 0.02

world_entity Beam
  world Arena
  kind tet
  x 0.0
  y 0.55
  z 0.0
  nx 5
  ny 1
  nz 2
  width 2.452
  height 0.28
  depth 0.9
  mass 0.203
  stiffness 4679.0
  damping 0.12
  contact_radius 0.03

world_entity Lattice
  world Arena
  kind lattice
  x -1.253
  y 0.30
  z 0.0
  nx 12
  spacing 0.209
  mass 0.05
  stiffness 90.0
  damping 0.04
  mode 1
  amplitude 0.063

world_entity AirField
  world Arena
  kind acoustic
  x -1.722
  y 0.30
  z -1.722
  nx 16
  ny 16
  width 3.445
  depth 3.445
  sound_speed 333.7

microphone Mic
  target AirField
  x 0.696
  y 0.384
  sample_rate 44100

ask contact_count = Arena.contact_count
ask first_contact_time = Arena.first_contact_time_s
ask total_impulse = Arena.total_impulse
ask peak_tet_deflection = Arena.peak_tet_deflection
ask peak_pressure = Arena.peak_pressure
ask bvh_triangles = Arena.bvh_triangles
ask mic_peak = Mic.peak_pressure
ask mic_rms = Mic.rms_pressure
```

`python tools/world.py stage action worlds/general/ROD_PENDULUM.scene`:

```text
not through the action: tier 10: the IR lowers Tiers 0 to 19 (section 5, A5, A6)
```

## 6. lower

Lower turns each construct into Scene calls through the construct table. The programs of Tiers 0 to 9 pass through the action IR (action.through) where the IR holds them. The calls run in six phases: settings, bodies, links, forces, watches, stop.

`python tools/world.py stage lower worlds/tier0/BALL_DROP.scene`:

```text
tier     10 (needs 10)
axes     2
calls    7  by phase 2:2 3:2 4:2 6:1
watches  -
defaults
  acoustic_box.damping            Build(builder='simulation.language.lowering.engine_values.plain', args={'number': QuantityValue(value=0.0, lower=0.0, upper=0.0, dimension=(0, 0, 0, 0, 0), angle=0)})  A10.38
  acoustic_box.nonlinearity_beta  Build(builder='simulation.language.lowering.engine_values.plain', args={'number': QuantityValue(value=0.0, lower=0.0, upper=0.0, dimension=(0, 0, 0, 0, 0), angle=0)})  A10.38
  collisions.kind                 none                                                                                                                                                                    A4.4
  couple.model_error              Build(builder='simulation.language.lowering.engine_values.plain', args={'number': QuantityValue(value=0.0, lower=0.0, upper=0.0, dimension=(0, 0, 0, 0, 0), angle=0)})  A10.33
  fluid_box.smagorinsky_cs        Build(builder='simulation.language.lowering.engine_values.plain', args={'number': QuantityValue(value=0.0, lower=0.0, upper=0.0, dimension=(0, 0, 0, 0, 0), angle=0)})  A10.37
  frame.turning                   off                                                                                                                                                                     A6.13
  gravitation.switch              off                                                                                                                                                                     A5.1
  integrator                      explicit euler                                                                                                                                                          A5.7
  metric                          euclidean                                                                                                                                                               A1.3
  microphone.z                    Build(builder='simulation.language.lowering.engine_values.plain', args={'number': QuantityValue(value=0.5, lower=0.5, upper=0.5, dimension=(0, 0, 0, 0, 0), angle=0)})  A10.38
  planet                          none                                                                                                                                                                    A5.27
  solver                          tier 7                                                                                                                                                                  A7.5

n  phase  call              arguments
0  2      set_axes          axes=2
1  2      set_step_size     dt=0.005
2  3      add_fluid_box     name=Cavity nx=16 ny=16 viscosity=simulation.language.lowering.engi...
3  3      add_acoustic_box  name=Chamber nx=16 ny=16 sound_speed=simulation.language.lowering.e...
4  4      add_coupling      name=FlowToSound source=Cavity target=Chamber mode=two_way strength...
5  4      add_microphone    name=Listener target=Chamber x=simulation.language.lowering.engine_...
6  6      stop_at_time      time=0.04
```

## 7. run

Run makes the calls on a new Scene, runs it to the stop and answers the questions from the record of the run. Each time is an enclosure: low and high are the ends of its range.

`python tools/world.py stage run worlds/tier0/BALL_DROP.scene`:

```text
program  BALL_DROP.scene
stop     stop at 0.04 s

answer              value                           low                    high                   label
max_nu_t            0.03181844347753805 m^2/s       0.03181844347753805    0.03181844347753805    estimated
wall_shear          0.0 kg/(m s^2)                  0.0                    0.0                    estimated
flow_peak_pressure  3.6336377398202453 kg/(m s^2)   3.6336377398202453     3.6336377398202453     estimated
flow_energy         1.5858122783163466 J            1.5858122783163466     1.5858122783163466     estimated
flow_div            2.57209981021283 1/s            2.57209981021283       2.57209981021283       estimated
acoustic_energy     7.355583421297133e-14 J         7.355583421297133e-14  7.355583421297133e-14  estimated
mic_peak            0.2565703297182242 kg/(m s^2)   0.2565703297182242     0.2565703297182242     estimated
mic_rms             0.03097048044395846 kg/(m s^2)  0.03097048044395846    0.03097048044395846    estimated

bundle          artifacts/runs/BALL_DROP
phase.svg       artifacts/runs/BALL_DROP/phase.svg (3 panels)
08_solution     artifacts/runs/BALL_DROP/08_solution.json
video_input     artifacts/runs/BALL_DROP/video_input.json (9 frames)
```

## 8. lint

Lint reports three kinds of finding. `format`: a line that the canonical form writes differently. `default`: a setting that the program leaves to the Scene's default, with its assumption. `unused`: a let, param or watch that no other line reads. A `format` or `unused` finding gives exit status 1.

`python tools/world.py lint worlds/tier0/BALL_DROP.scene`:

```text
where                           kind     finding
worlds/tier0/BALL_DROP.scene:7  format   not in canonical form (world.py fmt)
worlds/tier0/BALL_DROP.scene    default  acoustic_box Build(builder='simulation.language.lowering.engine_values.plain', args={'number': QuantityValue(value=0.0, lower=0.0, upper=0.0, dimension=(0, 0, 0, 0, 0), angle=0)}): the Scene's default (A10.38)
worlds/tier0/BALL_DROP.scene    default  acoustic_box Build(builder='simulation.language.lowering.engine_values.plain', args={'number': QuantityValue(value=0.0, lower=0.0, upper=0.0, dimension=(0, 0, 0, 0, 0), angle=0)}): the Scene's default (A10.38)
worlds/tier0/BALL_DROP.scene    default  collisions none: the Scene's default (A4.4)
worlds/tier0/BALL_DROP.scene    default  couple Build(builder='simulation.language.lowering.engine_values.plain', args={'number': QuantityValue(value=0.0, lower=0.0, upper=0.0, dimension=(0, 0, 0, 0, 0), angle=0)}): the Scene's default (A10.33)
worlds/tier0/BALL_DROP.scene    default  fluid_box Build(builder='simulation.language.lowering.engine_values.plain', args={'number': QuantityValue(value=0.0, lower=0.0, upper=0.0, dimension=(0, 0, 0, 0, 0), angle=0)}): the Scene's default (A10.37)
worlds/tier0/BALL_DROP.scene    default  frame off: the Scene's default (A6.13)
worlds/tier0/BALL_DROP.scene    default  gravitation off: the Scene's default (A5.1)
worlds/tier0/BALL_DROP.scene    default  integrator explicit euler: the Scene's default (A5.7)
worlds/tier0/BALL_DROP.scene    default  metric euclidean: the Scene's default (A1.3)
worlds/tier0/BALL_DROP.scene    default  microphone Build(builder='simulation.language.lowering.engine_values.plain', args={'number': QuantityValue(value=0.5, lower=0.5, upper=0.5, dimension=(0, 0, 0, 0, 0), angle=0)}): the Scene's default (A10.38)
worlds/tier0/BALL_DROP.scene    default  planet none: the Scene's default (A5.27)
worlds/tier0/BALL_DROP.scene    default  solver tier 7: the Scene's default (A7.5)
```
