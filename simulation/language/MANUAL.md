# The scene language: the reader's manual

A program is a text file, `FILE.scene`, that says a scene: the tier it stands on, the bodies with their
mass, position and velocity as quantities with units, the forces, the watches and the stop. The compiler
checks it and makes the Scene's own public calls, the calls a preset's build function makes. It computes
no physics. The design is `docs/project/plans/language.md`; the package is described in `README.md`.

## 1. What a program is

A program is the causes the author set, in the order of the Scene's calls. A body's velocity is
`polar(20 m/s, 45 degrees)`; the two components to sixteen digits are the Scene's to derive. The planet's pull is
`surface_pull(earth)` or `planet earth`; the number -9.82 m/s^2 is derived from it. A value the program does not write is the
Scene's default, and the compiler reports each default it used.

Three properties hold:

- It compiles to a Scene, and the Scene runs to the program's stop.
- It opens in the sandbox as a preset does: its title, the body the readings follow, its watches and its stop.
- It round-trips: `world.py write KEY` writes a preset as a program, and the program's Scene reads the same
  positions, velocities and times as the preset's, to overlapping ranges (`tests/test_language.py`).

```
scene "Ball launched at 45 degrees"
tier 1
axes 2
step 0.001 s

body Ball
  x (0.0, 0.0) m
  v polar(20 m/s, 45 degrees)
  a (0.0 m/s^2, -surface_pull(earth))

watch top: Ball.v.y reaches 0.0 m/s
watch landing: Ball.y reaches 0.0 m
stop when landing
```

A line holds one statement. A `#` begins a comment. A block (`body`, `static`) is its indented lines. A name is
a word, or a quoted string when it holds a space (`"Cue ball"`).

## 2. How to run, check, write and open one

Run every command from the repository root with the project's interpreter.

| Command | What it does |
|---|---|
| `python tools/world.py check FILE.scene` | Compiles. Prints the tier, the axes, each default used and each note. Runs nothing. |
| `python tools/world.py run FILE.scene` | Compiles, runs to the stop, prints the readings as `tools/run_preset.py` does. |
| `python tools/world.py write KEY` | Prints the preset `KEY` as a program. The calls the language cannot say are `# not yet:` lines; they are listed on stderr. |
| `python tools/world.py open FILE.scene` | Compiles and opens the sandbox with the program's Scene installed. `--run` runs it to the stop; `--screenshot OUT.png` saves the window and exits (with `QT_QPA_PLATFORM=offscreen`). |
| `python -m viz --program FILE.scene` | The same, from the sandbox's own entry. |
| `python tools/screenshot.py sandbox FILE.scene STEPS OUT.png` | A picture of the sandbox with the program open, after STEPS steps. |

In the sandbox, File > Open program... (Ctrl+O) compiles a file and shows its Scene. File > Save as program...
(Ctrl+Shift+S) writes the scene shown: a preset as its recorded calls (`program_of`), any other scene, one built
by clicking, from its start state (`scene_program`). A refusal shows in the message area, in red, as
`file:line:column: what is wrong; the fix`, and the scene shown does not change.

A program is a refusal at its line when it breaks a rule, and the rest of this manual lists them. A tier is
declared with `tier N`; a statement that needs a later tier is refused at its line. A program that states no
tier stands on the greatest tier its statements need.

## 3. The statements

Each entry gives the form, the units, the defaults and the refusals. A quantity is a number with a unit
(`0.5 kg`, `9.8 m/s^2`, `1 ms`), an optional range (`0.17 kg +- 0.5 g`) or `(quoted)`, which is half a unit in
the last written place. A vector is `(a, b) unit`, or `(a unit, b unit)` where the parts differ in range.
Units: m, km, cm, mm, s, ms, us, min, h, mph, kg, g, N, C, A, rad, deg (also `degrees`), with `/` and `^`.
`mph` is the mile over the hour, exact: `3750 mph` is 1676.4 m/s, the GAO's Scud speed (CLOCK_THAT_ROUNDS).
A reciprocal, `1/` before one product of units, is a unit of its own: `0.1 1/s` is a rate of a tenth per second,
`1/m s` is the inverse of a metre-second, and `1/m/s` is refused (it reads two ways; write `1/m s`). The
dimension is checked as for any unit, so `0.1 1/s` cannot stand where a length is wanted.

### scene, tier, axes

```
scene "Title"
tier 5
axes 2
```

`scene` names the program; it is the sandbox's title. `tier N` is the tier label of the ladder (`0` to `19`, with
sub-tiers: `11a`, `13b`); the compiler refuses a statement that needs a later one (`planet` needs none, as the
planet's pull is the ground every tier stands on, A5.27). `axes N` is 1, 2 or 3; the default is the number of
components of the program's vectors, and a program that mixes counts is refused at line 1. A stated `axes` that
differs from its vectors is refused at its line.

### step, integrator, collisions, restitution

```
step 0.001 s
integrator velocity verlet
collisions elastic
restitution 0.9
```

`step` is a time. `integrator` is `explicit euler` (the default), `symplectic euler` or `velocity verlet`
(Tier 5). `collisions` is `elastic`, `stick` or `contact`; `elastic` needs Tier 4, the others Tier 7;
`collisions none` is not built. `restitution` is a dimensionless number (Tier 7). Defaults, each reported:
the Scene's step, `explicit euler`, no collisions, the Scene's restitution.

### planet, gravitation, relativity, electrostatics

```
planet earth
gravitation on
relativity on
electrostatics off
```

`planet earth|moon|none` stands the scene on a planet's real pull (A5.27); the planet's centre is straight
below the origin, so y is the height. `gravitation on|off` is the pull between bodies (Tier 5, A5.1; default
off). `relativity on|off` chooses Einstein's mechanics (Tier 13b, A13.19; default off, Newton's). 
`electrostatics on|off` is the Coulomb push between charged bodies (A11.3, Tier 11a); the Scene's default is
reported. `off` lets two charges stand at one place, as two protons crossing do; with it on, a zero distance
between two charges is refused at its line.

### body, static

```
body "Cue ball"
  mass 0.17 kg
  radius 0.0285 m
  x (0.0, 0.0) m
  v (2.0, 0.0) m/s
  charge 1.6e-19 C
  shape box 4 m by 1 m
  angle 0.3 rad
  omega 2 rad/s
  a (0 m/s^2, -9.8 m/s^2)
  gm 3.986e14 m^3/s^2
```

A `body` is made by the Scene call its properties pick: a `mass` makes `add_body`; a `mass` and a `shape` make
`add_rigid_body` (`disc r`, `box w by h`, `dumbbell d`, `ring r`); no mass makes `add_object`, which is moved by
its `a`. A `static` body has a `shape` and an `x`, and it stays where it is (Tier 7).

| Property | Unit | Default | Notes |
|---|---|---|---|
| `mass` | kg | none | Tier 2 (not needed on a planet). |
| `gm` | m^3/s^2 | none | A5.43: the body's G M in place of its mass. |
| `radius` | m | none | Tier 4, for collisions. |
| `x`, `v` | m, m/s | zero | Reported as a default when left out. |
| `a` | m/s^2 | zero | Only a body without a mass. |
| `charge` | C | none | Set at the clock's zero (A11.1); needs Tier 11a. |
| `shape` | m | none | Tier 6; a rigid body needs a mass. |
| `angle`, `omega` | rad, rad/s | none | Only a body with a shape. |

Refusals, at the line: a dimension that does not match the property (`mass 2 s`); two lines of one property; a
duplicate body name; a mass and a `gm` together (A5.43); an `a` on a body with a mass or a `gm`; a radius
without a mass; `angle` or `omega` without a shape; a `gm` with a shape; `lifetime` and `colour` (not built).

### force

```
force push on Cart = (200.0, 0.0) N
force kick on Ball = (0.0, 5.0) N from 2 s to 3 s
```

A named force on a body, in newtons, Tier 2. `from T` starts it at T (a scheduled change that adds to the
others); `to T` ends it. Without `from` it acts from the start. The body must be given above, and the force
must have the scene's number of components.

### path

```
path Stone
  kind circle
  centre (0.0, 0.0) m
  radius 2.0 m
  phase 0.0
  rate 3.0 rad/s
  pole (0.0, 0.0) m
```

A body moved along a curve the engine gives in closed form (`add_path`, A1.20, A1.25), in two or three axes (Tier 1).
`kind` is one of `circle` (`centre`, `radius`, `phase`, `rate`, and `rate_change` in rad/s^2 where the wheel speeds up),
`constant_acceleration` (`x`, `v`, `a`), `cycloid` (`start`, `radius`, `rate`), `sine` (`start`, `speed`, `amplitude`,
`wavenumber` in rad/m), `helix` (`radius`, `rate`, `climb` in m/s) and `polygon` (`centre`, `radius`, `period`, `kicks`,
Newton's polygon). `pole` is the place the polar split is taken about; it may be left out. A line with a missing quantity,
or a kind not listed, is refused at its line. An angle's rate is written with `rad`: `3 rad/s`, `0.03 rad/m`; a rate
of the Scene that is not an angle's is written with the reciprocal, `1/s` (section 3, Units).

### accelerate

```
accelerate Rocket by 20 m/s^2 from 0 s to 10 s
accelerate Rocket by -surface_pull(earth) from 10 s
```

A body without a mass gains an acceleration from T, to T2 if given (`schedule_acceleration`, A0.26); it adds to the
body's own `a` and to every other change. A body with a mass is refused: write a force.

### clock

```
clock register 0.1 s places 23
```

The scene keeps its time also as a count of ticks held in a register of that many binary places, beside the exact
clock (`set_clock_register`, A0.44, A0.46); the Patriot's lag is read from it.

### A body on a rate law

```
body Ball
  rate 1/s
  x 0.001 m
```

A `rate` line on a body of one axis makes `add_rate_object` (A0.45, A0.47): its velocity is the rate times its place.

### bend

```
bend A7.6 (0, 2)
bend A1.14 4
bend A2.2 on
```

An alternate universe: an assumption id with the value it takes, a number, a range written as a pair, a count,
`on`, `off` or a name. Every `bend` is applied before the program's other calls (A0.43).

### model error

```
model error "the uniform field over the flight" 3.1e-5 m/s^2 by "first omitted term" from "2 g_R dh / R"
```

A truncated theory's model error: the label, the size (a quantity), the basis and the source, each beside the
numerical range (`carry_model_error`).

### watch, stop

```
watch top: Ball.v.y reaches 0.0 m/s
watch landing: Ball.y reaches 0.0 m
watch meet: Cart meets Car on x
stop at 3.0 s
stop when landing
```

`BODY.x|y|z reaches position` and `BODY.v.x|y|z reaches velocity` are crossings; `A meets B` (with `on x|y|z`
for the axis) is a meeting. A label before the colon lets `stop when LABEL` name the watch. A watch names bodies
given above and an axis the scene has. `max` and `min` are not built.

### Values: arithmetic, let, polar, surface_pull

```
let launch = 20 m/s
body Ball
  v polar(launch, 45 degrees)
  a (0 m/s^2, -surface_pull(earth))
```

`let NAME = expr` binds a value for the lines below. `+ - * /`, `^` with an integer power and the
engine's `Dimension` algebra apply: adding a length to a time is refused at its line. Functions: `polar(r,
angle)` (a vector of two axes), `cos`, `sin`, `sqrt`, `degrees`, and `surface_pull(planet)` (g_R = G M / R^2
of `earth`, `moon` or another planet of the record, with its range, A5.27).

### laws, ask, compare

`laws energy momentum` is noted and not lowered. `ask` and `compare` parse and are kept on
`Compiled.questions`; the run that answers them is not built.

## 4. How a program becomes a simulation

```
text -> lexer -> tokens -> parser -> syntax tree -> checker -> lowering -> Scene calls -> the run
```

1. Lexer (`lexer.py`). The text becomes tokens, each with its line and column; indentation becomes blocks.
2. Parser (`parser.py`, `syntax.py`). A recursive-descent reader of the grammar of `language.md`, section 4,
   gives the syntax tree. A syntax error names the token found, the rule being read and the fix.
3. Checker (`compile.py`, `_Checker`). The tier each statement needs against the declared tier (`FEATURE_TIERS`),
   the axes against the vectors. Names, dimensions and the properties a body may carry are checked as the
   lowering reaches each line.
4. Lowering (`compile.py`, `_Lowering`). Values are evaluated by the engine's own arithmetic (`Quantity`,
   `Vector`, `angles`), so a range is a proven enclosure. The Scene is made, the bends first (A0.43), then the
   axes, then each statement in order: `set_step_size`, `add_body`, `set_force`, `watch_position`, `stop_when`
   and the rest. The Scene's own validation refuses a call it cannot take, and the compiler reports that at
   the statement's line.
5. The run. `Scene.run()` steps to the stop and the readings are the Scene's, as a preset's are. The sandbox
   installs the Scene as `Preset.from_program` describes it; `world.py run` prints the readings.

The writer goes the other way (`program.py`): `program_of(KEY)` builds a preset on a recording proxy and writes
each call's arguments, keeping their units and ranges; a value the preset computed is written as its cause
where a short form reproduces it to the same ends (`polar(r, angle)`, `surface_pull(planet)`), and as the
value with its range otherwise. `scene_program(scene)` writes a scene from its start state.

## 5. What the language cannot yet say

From `tools/language_coverage.py` (`docs/lab/language_coverage.md`): the presets written as programs and
compiled back. Of 558 presets, 186 are whole, 290 partly, 59 outside the Scene, 2 do not compile and 21 the writer fails on. The calls with no statement, by the number of presets that make them:

- Springs, gases, flows, optical tables, paths, rays, spin lattices (`add_spring`, `add_gas`, `add_flow`,
  `add_optical_table`, `add_ray`, `add_spin_lattice`).
- Friction and surfaces (`set_friction`, `set_surface`), force pairs (`set_force_pair`,
  `schedule_force_pair`), Lagrangian systems and their integrators (`add_lagrangian_system`,
  `set_system_integrator`), wave benches, grids, probes, Brownian grains and uniform magnetic fields
  (`add_uniform_magnetic_field`).
- A static body with an orientation; a charge set after the run began; `collisions none` by name.
- `param` and `find` (the parameter and inverse searches), `ask` and `compare` (kept on the program, with no run to answer them), the
  watch extremes, datasets, `lifetime` and `colour`.
- A value the preset computed with no short form is written as a number with its range; its cause is lost.
- Presets whose physics is outside the Scene's calls (their evidence rows, compare or saved runs) write only
  their settings: the coverage run counts them as outside the Scene.

Each is a row for the sprint that builds it; a program that uses one is refused at its line, and the writer
leaves a `# not yet:` line in its place.
