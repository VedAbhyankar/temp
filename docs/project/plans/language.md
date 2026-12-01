# Plan: the scene language

Written on 2026-10-06 for the owner, and for the session that will build it commit by commit. A scene is described
in a small language: a program names the bodies, the fields, the laws watched, the tier the scene stands on, the
assumptions bent, the questions asked of the run and the goals to reach; a compiler checks it, fills what the program
leaves unsaid with defaults it reports, turns it into the Scene's own calls, runs it and renders it. A parameter
search finds the least a person must state for a question to have an answer at the asked tolerance, and an inverse
search finds the parameter that meets a goal, with a proof that the found range meets it. The plan assumes the
packages of `docs/project/plans/architecture.md`; where it names today's paths, it marks them as today's.

## 1. Purpose and readers

The language gives the project one text form for a scene, read and written by four kinds of reader.

- A student writes a scene in a few lines and asks a question of it: when the ball lands, how far it goes, whether
  energy is kept. The compiler refuses a wrong dimension at the line where it is written, tells which tier the scene
  needs and why, and says what it assumed.
- A teacher writes a scene with a goal and a tolerance (an angle for a range of 100 m within 1 cm) and gets the
  answer with its proof, or the list of what must be stated for the answer to exist.
- The book's problems are programs. A problem's statement, its program and its checked answer are one thing, built
  by `tools/build_book.py`, and a reader runs the program beside the page (`docs/project/plans/platforms.md`).
- A program written by Claude from a description, through the Claude API, is checked by the same compiler, and the
  parameter search asks the person for exactly the figures the description left out.

Today a scene is built one of two ways: by a preset's build function, a Python function of a `Scene` that calls its
public methods (`simulation/presets/preset.py`), or by the sandbox's controls, each one of those same calls
(`viz/scene_calls.py` on `wip/sandbox-redesign`). The language is a third way to the same calls, and the record of a
run (`simulation/record.py`, `docs/project/plans/architecture.md` commit 0.4) is a fourth: every path ends in the same list
of Scene calls, which is why the language costs little and changes no physics.

## 2. Design goals

1. Declarative first. A program says what the scene is; the order of its statements carries no meaning except where
   time does (a force from 0 s to 2 s; a field switched on at 2 s). Expressions exist for the arithmetic a statement
   needs (`v = 20 m/s * cos(45 deg)`), and nothing loops or branches.
2. Every literal carries its unit, and a literal may carry its uncertainty: `9.80665 m/s^2` (exact, a decimal, as
   `decimal()` reads it), `0.17 kg +- 0.5 g` (a range, radius 0.0005 kg), `2.02 s (quoted)` (half a unit in the
   last place, as `quoted()` reads it), `7.342e22 kg from dataset moon.mass` (a measured figure with its source and
   σ, `simulation.data.measured`). The compiler converts every unit to SI exactly where the factor is a power of ten
   (km, g, ms, mm) or an exact product (min, h), and through the proven `degrees()` where it is π (A0.6: a value is
   held in SI).
3. Dimensions are checked at compile time. `x = 20 m + 3 s` is refused at its column before anything runs, with the
   two dimensions named. The check is the engine's own `Dimension` algebra applied to the program's expressions.
4. The tier is a statement. `tier 5` makes the scene stand on Tier 5 and refuse Tier 7's contacts
   (`docs/project/plans/architecture.md`, section 4). A program with no tier line stands on the lowest tier that admits every
   statement, and the record says which and why.
5. Assumptions and bends are statements. `bend A4.3 restitution 1.2` relaxes a registered assumption through the
   Scene switch that exists for it, and the compiler refuses a bend no switch exists for, naming the assumption's
   statement. (The id in the example is the brief's; the compiler takes the id from the registry's table of bendable
   assumptions, `physics/assumptions`, and the Laws table flags the bend, as the alternate universes directive asks.)
6. Watches, events, questions and goals are first-class. A question is answered from the run's events and readings
   with its range; a goal is met by the inverse search, with a proof.
7. Every default is a stated value with its range and the assumption that licenses it, and the run's record lists
   every default used.
8. Standard library only, a hand-written recursive-descent parser, in `simulation/language/`. The compiler imports
   `mathematics.arithmetic` for `Dimension`, `physics.tiers` for the ladder and `physics.assumptions` for the
   bendable table; it computes no physics and holds no scene of its own.
9. Round trips. Every preset becomes a program; a program compiles to Scene calls; Scene calls print back as a
   program (`simulation/language/format.py`), so the sandbox's "Save as a program" is the record printed.

## 3. The language by example

The examples below are translations of presets, across the tiers. Each is followed by the readings the run gives,
read from `tools/run_preset.py` on `main` where the preset exists there, and from the tier plans where the preset is
planned, labelled so. Line comments begin with `#`. Blocks are indented, as Python's are.

### 3.1 A fall on the Earth's real pull (Tier 5; the pattern of `BALL_BOUNCES_BACK`'s first part)

```
scene "A ball let go above the ground"
tier 5
step 1 ms

planet earth                      # the Earth's real pull, G M / r^2 toward its centre (A5.27)

body Ball
  mass 0.5 kg
  x (0, 20) m
  v (0, 0) m/s

watch landing: Ball.y reaches 0 m
stop when landing

ask landing.time
ask Ball.v at landing
```

The calculator at the ground's pull of 9.82022 m/s² (A5.27) puts the landing at 2.01823 s, with a model error bounded
by the pull's variation over the 20 m (A5.28); the step of 1 ms makes the event's window one step wide, 2.018 to
2.019 s, and the velocity at landing −19.82 m/s with the step's range. The record says: `axes 2`
inferred from the vector literals; `integrator explicit euler` by default (A5.7, the default); `metric euclidean`
(A1.3); `tier 5` as declared, needed by `planet` (A5.27).

### 3.2 The spec's first scenario (Tier 0, `BALL_DROP`)

```
scene "Ball dropped from 20 m"
tier 0
step 1 ms

body Ball
  x 20 m
  v 0 m/s
  a -9.8 m/s^2

watch landing: Ball.x reaches 0 m
stop when landing
ask landing.time
ask Ball.v at landing
```

Readings (`tools/run_preset.py BALL_DROP`): stopped after 2021 steps, t = 2.021 s; the event validated; the
calculator's moment 2.02031 s lies in the event's window; Ball.v = −19.8058 ± 9.5e-13 m/s. A single axis: `x`, `v`
and `a` are scalars because `tier 0` admits one axis and the literals are scalars.

### 3.3 A projectile and a goal (Tier 1, `LAUNCH_45`)

```
scene "Ball launched at 45 degrees"
tier 1
step 1 ms

param angle = 45 deg in [10 deg, 80 deg]

body Ball
  x (0, 0) m
  v polar(20 m/s, angle)
  a (0, -9.8) m/s^2

watch apex: Ball.v.y reaches 0 m/s
watch landing: Ball.y reaches 0 m
stop when landing

ask range = Ball.x at landing
find angle so that range = 35 m within 1 cm
```

Readings at 45°: stopped at t = 2.888 s after 2888 steps; range 40.8425 ± 3.3e-12 m (the calculator: v² sin 2θ / g
= 40.8163 m exactly at the landing moment; the run's last step overshoots the ground by 12 mm, which the event's
window declares). The goal: the inverse search (section 8) brackets the two angles whose range is 35 m, 29.5° and
60.5° by the closed form, reports both with proven ranges, and says that `within 1 cm` is met at `step 1 ms` for
both.

### 3.4 One push, a cart and a car (Tier 2, `CART_AND_CAR`)

```
scene "One push, a cart and a car"
tier 2
step 0.5 ms

body Cart
  mass 20 kg
  x (0, 0) m
  v (0, 0) m/s
body Car
  mass 1000 kg
  x (0, 4) m
  v (0, 0) m/s

force push on Cart = (200, 0) N from 0 s to 2 s
force push on Car  = (200, 0) N from 0 s to 2 s

watch Cart.v.x reaches 10 m/s
watch Car.v.x reaches 0.2 m/s
stop at 3 s
```

Readings: Cart v = (20 ± 2.2e-12, 0) m/s and x = (39.995 ± 0.005, 0) m at 3 s against the calculator's 40 m; Car v =
(0.4 ± 3.3e-14, 0) m/s; both watches validated; the Laws table reads "changes, as the environment allows" for
energy, momentum and angular momentum from the first step, since named forces act beside the fields.

### 3.5 A collision (Tier 4, `CUT_SHOT`)

```
scene "A cut shot"
tier 4
step 10 us
collisions elastic

body "Cue ball"
  mass 0.17 kg
  radius 0.0285 m
  x (0, 0) m
  v (2, 0) m/s
body "Object ball"
  mass 0.17 kg
  radius 0.0285 m
  x (0.1456, 0.0342) m
  v (0, 0) m/s

laws momentum energy
stop at 0.15 s
ask "Cue ball".v at 0.15 s
ask angle between "Cue ball".v and "Object ball".v at 0.15 s
```

Readings: Cue ball v = (0.72, −0.96) m/s, Object ball v = (1.28, 0.96) m/s, each ± 1.3e-12 m/s; the angle between
them 90° within the ranges (equal masses, elastic); momentum (0.34, 0) kg m/s and energy 0.34 J kept from the
start.

### 3.6 An orbit with the Moon test's data (Tier 5, `EARTH_AND_MOON`)

```
scene "The Earth and the Moon"
tier 5
step 1 h
integrator velocity verlet
gravitation on

body Earth
  mass 5.972e24 kg
  radius 6371 km
  x (0, 0) m
  v (0, 0) m/s
body Moon
  mass 7.342e22 kg
  radius 1737.4 km
  x (3.844e8, 0) m
  v (0, 1024.53) m/s

stop at 2358000 s
ask Moon.a at 0 s as "the Moon's fall toward the Earth"
compare "the Moon's fall toward the Earth" with dataset newton_moon_test.fall_at_the_moon
compare 9.80665 m/s^2 / "the Moon's fall toward the Earth" with 3600 (quoted) as "Newton's ratio"
```

Readings: at 2358000 s (27.3 days) the Moon is at (3.844e8 ± 7.1e2, 2.98388e7 ± 4e5) m with v = (−1.33 ± 1.1,
1024.53 ± 0.0019) m/s: the World's estimated ranges (A5.6) widened over 655 steps; energy −3.7597e28 ± 6e24 J kept;
angular momentum kept. The Moon's acceleration at the start, G M / r² = 2.6972e-3 m/s², against the surface's
9.80665 m/s² gives 3636 with G M's range; Newton's own ratio of 3600 from the 60 Earth radii (Principia, Book III,
Prop. IV) is the compared figure, with the dataset the Tier 5 lesson's data register gives it (`docs/guides/data.md`; the
`compare` statement is `readings.evidence`'s row, written in the program).

### 3.7 A bounce (Tier 7, `BALL_BOUNCES_BACK`)

```
scene "A ball bounces back"
tier 7
step 0.2 ms
planet earth
collisions contact
restitution 1

static Floor
  shape box 4 m by 1 m
  x (0, -0.5) m

body Ball
  mass 0.5 kg
  shape disc 0.1 m
  x (0, 1.1) m
  v (0, 0) m/s

watch top: Ball.v.y reaches 0 m/s
stop at 2.3 s
ask Ball.y at each top
```

Readings (`tools/run_preset.py BALL_BOUNCES_BACK`): the first contact at 0.4513 s (a fall of 1.0 m at 9.82022 m/s²),
the ball's velocity reversed by the impulse with the contact's declared ranges (A7.9, A7.10); at the stop, 2.3 s after
11500 steps, the ball is at y = 0.278479 ± 0.019 m against the calculator's 0.276219 ± 0.011 m, the two events of
`Ball.v.y reaches 0 m/s` validated, the system's energy 5.41221 ± 0.21 J kept beside its start of 5.40112 J, and the
Laws table reading momentum changed by the planet's pull from outside.

### 3.8 A pendulum (Tier 8, `REVOLUTE_PENDULUM`, planned)

```
scene "A pendulum on a joint"
tier 8
step 0.1 ms
planet earth

static Pivot
  x (0, 1) m

body Rod
  mass 1 kg
  shape dumbbell 1 m
  x (0, 0.5) m
  angle 5 deg

joint hinge Pivot to Rod.end

watch swing: Rod.angle reaches 0 rad
ask period = 2 * (swing[2].time - swing[1].time)
compare period with 2 * pi * sqrt(1 m / 9.82022 m/s^2) as "the small-angle period"
```

The plan's numbers (`docs/project/plans/archive/tier8.md`): the period 2.0059769 s by the arithmetic-geometric mean, ten crossings
validated; the small-angle 2.0050222 s agrees within its declared error, 0.96 ms a period. `swing[2]` is the second
event of the watch; `period` is an expression over events.

### 3.9 A gas (Tier 12, `MAXWELL_BOLTZMANN_FROM_ONE_SPEED`, planned)

```
scene "One speed becomes Maxwell's distribution"
tier 12
gas arithmetic floats           # D11: floats in the run, quantities at every reading
seed 1

box 42.6 nm by 42.6 nm
gas 400 discs
  mass 6.6335e-26 kg
  radius 0.2 nm
  speed 337.198 m/s             # so that T = 273.15 K exactly
  directions random

ask temperature at 79 ps
ask histogram of speeds at 79 ps against maxwell_boltzmann within chi2 42.08 at 20 degrees of freedom
```

The plan's numbers (`docs/project/plans/archive/tier12.md`): after about five collisions per disc (79 ps) the histogram passes χ²
against the shell; the temperature, proven from the energy, stays 273.15 K within the collisions' rounding. The
`seed` line is what makes the run reproducible (A8 in the spec: the engine draws nothing; the simulation draws from
`random.Random(seed)` and records the seed).

### 3.10 A charge in crossed fields (Tier 11a, `DRIFT_IN_CROSSED_FIELDS`, planned)

```
scene "Drift in crossed fields"
tier 11a
step 1 ps
integrator boris

field electric E = (0, 1000) V/m
field magnetic B = 0.01 T across

body Electron
  mass 9.1093837015e-31 kg from dataset codata2018.electron_mass
  charge -1.602176634e-19 C
  x (0, 0) m
  v (0, 0) m/s
body Proton
  mass 1.67262192369e-27 kg from dataset codata2018.proton_mass
  charge 1.602176634e-19 C
  x (0, 0.5) m
  v (0, 0) m/s

bend A2.18 third law off      # the plan's THIRD_LAW_FAILS universe is a separate preset; here the pair's pull is left out
ask drift = Electron.x.x at 1 us / 1 us
ask Proton.y max over run - 0.5 m
```

The plan's numbers (`docs/project/plans/archive/tier11a.md`): cycloids 0.1137 mm and 0.2088 m high, both drifting at E/B = 10⁵ m/s
the same way. `across` names the axis out of the plane for a flat scene's B (the plan's two-axis convention). The
bend line is shown to mark the syntax; the compiler refuses it unless the registry lists A2.18 as bendable with a
Scene switch, and the preset itself keeps the pair (its mutual energy is 2.5 × 10⁻⁸ of the electron's largest
kinetic energy, as the plan says).

### 3.11 A double slit (Tier 11d, `YOUNGS_DOUBLE_SLIT`, planned)

```
scene "Young's double slit"
tier 11d
grid 2000 by 400 cells of 20 nm

wave plane
  wavelength 576.6 nm from dataset young1802.yellow
  from the left

conductor Screen1 at x = 5 um
  slits 2 of width 0.6 um apart 0.2 mm   # the plan's geometry at the grid's scale is its own
screen Detector at x = 1 m

ask fringe spacing on Detector
compare fringe spacing * 0.2 mm / 1 m with 576.6 nm (quoted) as "the wavelength read back"
```

The plan's numbers (`docs/project/plans/archive/tier11d.md`): fringes 2.883 mm apart on a screen 1 m away for slits 0.2 mm apart,
turned back into a wavelength as Young did. The grid line is the scene's one grid, the field's state; its size and
its cells are the parameters the search of section 7 asks about first, since the fringe spacing's range depends on
them most.

### 3.12 A muon's clock (Tier 13b, `MUON_RACE`, planned)

```
scene "A muon's race to the ground"
tier 13b
relativity on
step 1 ns

body Muon
  mass 1.883531627e-28 kg from dataset codata2018.muon_mass
  lifetime 2.1969803 us from dataset mulan2013.positive_muon_mean_life
  x (0, 15) km
  v (0, -0.9994) c

watch arrival: Muon.y reaches 0 m
stop when arrival
ask arrival.time
ask Muon.proper_time at arrival
ask survival = exp(-Muon.proper_time at arrival / Muon.lifetime)
ask survival with relativity off as "Newton's survival"
```

The plan's numbers (`docs/project/plans/archive/tier13b.md`): 50.0647 μs of the ground's time, 1.73403 μs of the muon's own, a
survival of 45.42%; without dilation 1.27 × 10⁻¹⁰. `c` is a unit here, exact by definition (A0.6). `with relativity
off` runs the scene a second time under the Newtonian model, the comparison the lesson draws.

## 4. The grammar

In EBNF. Terminals are in quotes or named in capitals; `NEWLINE`, `INDENT` and `DEDENT` come from the lexer as
in Python. A `unit` is a product of powers of unit names from the unit table (section 6.1); a `name` is an
identifier or a quoted string ("Cue ball").

```ebnf
program     = { statement } ;
statement   = header | setting | body | static | field | force | path | accelerate | clock | pair | joint | spring | gas | grid | model
            | wave | conductor | screen | laws | bend | param | let | watch | stop | ask | compare
            | find | NEWLINE ;

header      = "scene" STRING NEWLINE ;
setting     = ( "tier" tier | "step" quantity | "axes" INTEGER | "integrator" NAME | "metric" NAME
            | "collisions" NAME | "restitution" expr | "planet" NAME | "gravitation" ( "on" | "off" )
            | "relativity" ( "on" | "off" ) | "seed" INTEGER | "gas" "arithmetic" NAME ) NEWLINE ;
tier        = INTEGER [ LETTER ] ;

body        = "body" name NEWLINE INDENT { property } DEDENT ;
static      = "static" name NEWLINE INDENT { property } DEDENT ;
property    = ( "mass" | "x" | "v" | "a" | "radius" | "charge" | "gm" | "angle" | "omega" | "lifetime"
            | "colour" ) expr NEWLINE
            | "shape" shape NEWLINE ;
shape       = "disc" expr | "box" expr "by" expr | "dumbbell" expr | "ring" expr ;

field       = "field" fieldkind name "=" expr [ "on" namelist ] [ schedule ] NEWLINE ;
fieldkind   = "uniform" | "electric" | "magnetic" | "potential" ;
force       = "force" name "on" name "=" expr [ schedule ] NEWLINE ;
path        = "path" name NEWLINE INDENT "kind" pathkind NEWLINE { pathprop expr NEWLINE } DEDENT ;
pathkind    = "circle" | "constant_acceleration" | "cycloid" | "sine" | "helix" | "polygon" ;
pathprop    = "centre" | "radius" | "phase" | "rate" | "rate_change" | "x" | "v" | "a" | "start" | "speed"
            | "amplitude" | "wavenumber" | "climb" | "kicks" | "period" | "pole" ;
accelerate  = "accelerate" name "by" expr "from" expr [ "to" expr ] NEWLINE ;
clock       = "clock" "register" expr "places" integer NEWLINE ;
pair        = "pair" name "between" name "and" name "=" expr [ schedule ] NEWLINE ;
schedule    = "from" expr [ "to" expr ] | "at" expr ;
joint       = "joint" ( "hinge" | "distance" expr ) name "to" anchor NEWLINE ;
spring      = "spring" name "between" anchor "and" anchor "k" expr [ "rest" expr ] NEWLINE ;
anchor      = name [ "." NAME ] ;

gas         = "gas" INTEGER "discs" NEWLINE INDENT { property | "speed" expr NEWLINE
            | "directions" ( "random" | expr ) NEWLINE } DEDENT
            | "box" expr "by" expr NEWLINE ;
grid        = "grid" INTEGER "by" INTEGER "cells" "of" expr NEWLINE ;
wave        = "wave" "plane" NEWLINE INDENT { "wavelength" expr NEWLINE | "from" "the" NAME NEWLINE } DEDENT ;
conductor   = "conductor" name "at" "x" "=" expr NEWLINE [ INDENT "slits" INTEGER "of" "width" expr
              "apart" expr NEWLINE DEDENT ] ;
screen      = "screen" name "at" "x" "=" expr NEWLINE ;

laws        = "laws" { NAME } NEWLINE ;
bend        = "bend" ASSUMPTION expr NEWLINE ;   (* bend A7.6 (0, 2); bend A1.14 4; bend A2.2 on; the value a number,
                                            a range (two ends), or a name such as on, off or right *)
model       = "model" "error" STRING expr "by" STRING "from" STRING NEWLINE ;   (* carry_model_error: the label, the size,
                                            the basis and the source, as the preset gives them *)
param       = "param" NAME "=" expr [ "in" "[" expr "," expr "]" ] NEWLINE ;
let         = "let" NAME "=" expr NEWLINE ;

watch       = "watch" [ NAME ":" ] condition NEWLINE ;
condition   = reading "reaches" expr | name "meets" name [ "on" NAME ] | reading "max" | reading "min" ;
stop        = "stop" ( "at" expr | "when" NAME ) NEWLINE ;

ask         = "ask" [ NAME "=" ] question [ "as" STRING ] [ variant ] NEWLINE ;
question    = reading "at" moment | NAME "." "time" | reading "max" "over" "run" | expr
            | "histogram" "of" NAME "at" moment "against" NAME "within" "chi2" expr "at" INTEGER
              "degrees" "of" "freedom" | "fringe" "spacing" "on" name | "temperature" "at" moment ;
moment      = expr | NAME | "each" NAME | NAME "[" INTEGER "]" ;
variant     = "with" NAME ( "on" | "off" ) ;
compare     = "compare" expr "with" ( expr | "dataset" NAME "." NAME ) [ "as" STRING ] NEWLINE ;
find        = "find" NAME "so" "that" expr "=" expr "within" expr NEWLINE ;

reading     = name "." NAME { "." NAME } ;              (* Ball.v.y, Muon.proper_time *)
expr        = term { ( "+" | "-" ) term } ;
term        = factor { ( "*" | "/" ) factor } ;
factor      = [ "-" ] primary [ "^" INTEGER ] ;
primary     = quantity | NUMBER | reading | NAME | STRING | vector | call | "(" expr ")" ;
quantity    = NUMBER unit [ uncertainty ] [ "from" "dataset" NAME "." NAME ] ;
uncertainty = "+-" NUMBER [ unit ] | "(" "quoted" ")" ;
vector      = "(" expr "," expr [ "," expr ] ")" [ unit ] ;
call        = NAME "(" [ expr { "," expr } ] ")" ;      (* polar, sqrt, cos, sin, exp, degrees *)
unit        = unitpart { [ "/" ] unitpart } | "1" "/" unitpart { unitpart } ;   (* 1/s, 1/m s; no quotient after 1/ *)
unitpart    = UNITNAME [ "^" [ "-" ] INTEGER ] ;
namelist    = name { "," name } ;
```

Statements for tiers the engine does not yet hold (`joint`, `spring`, `gas`, `grid`, `wave`, `conductor`, `screen`) are in the grammar so the examples parse today; semantic analysis refuses them with "Tier 8 is not
built" until the tier lands, and the tier's agent fills in their lowering (section 6.4) as part of the tier.

The forms of sprint 3 are `charge`, `gm` and `relativity`, for the calls `set_charge`, `add_body` given by its G M, and
`set_relativity`. A charge is a body's property, as 3.10 writes it: `charge -1.602176634e-19 C`, written in the
body's block, and it is set when the body is made, at the clock's zero; the writer writes a charge set later as a
`# not yet` line. A body given by its G M (A5.43) takes `gm` in place of `mass`: `gm 1.266865319e+17 m^3/s^2`,
with its range where the preset's is wider. `relativity on` or `relativity off` is a setting, as 3.12 writes it,
lowered to `set_relativity` in the program's order; it needs Tier 13b (A13.19).

## 5. The compiler

```
  text ──lexer──> tokens ──parser──> syntax tree ──semantics──> checked tree ──lower──> Scene calls (the record)
                                                                                           │
          rendering <── readings <── the run <── a Scene built from the calls <────────────┘
```

Each stage is one module of `simulation/language/`, and each has a public function and its own tests.

### 5.1 The lexer, `lexer.py`

Reads the text into tokens with a line and a column: `NUMBER` (a decimal as written, kept as text so `decimal()`
reads it exactly), `UNITNAME` (from the unit table; `m` after a number is a unit, `m` elsewhere a name), `NAME`,
`STRING`, `ASSUMPTION` (`A5.27`), the keywords, the operators, `NEWLINE`, `INDENT`, `DEDENT`, and `COMMENT`
dropped. Indentation follows Python's rule: a deeper indent opens a block, a return closes it, and a mixed indent
is an error at its line.

### 5.2 The parser, `parser.py` and `syntax.py`

A hand-written recursive-descent parser, one method per rule of the grammar, producing the tree of `syntax.py`:
plain classes with `__slots__` (the project's idiom, `simulation/presets/preset.py`), one per statement and
expression kind, each carrying the token it began at. A syntax error names the token found, the tokens that could
follow, and the rule being read ("in a body's properties").

### 5.3 Semantic analysis, `semantics.py`

In order:

1. Names. Every body, static, field, force, param and watch is declared once; a reading names a body that exists
   and a property its kind has (`Ball.v.y` needs two axes; `Rod.angle` needs a shape). Undeclared and duplicate names
   are errors at the use.
2. Units and dimensions. Each literal's unit becomes a `Dimension` and an exact scale to SI (section 6.1). Each
   expression's dimension is computed by the engine's `Dimension` algebra: `+` and `-` need equal dimensions,
   `*` and `/` multiply them, `^` raises them, `sqrt` halves them (refused where an exponent is odd), `cos` and
   `sin` take a dimensionless argument, `polar(speed, angle)` gives a vector of the speed's dimension. Each property
   has a required dimension (`mass` kg, `x` m, `v` m/s, `charge` C, `lifetime` s): a mismatch is an error at the
   literal's column with both dimensions printed as units.
3. Axes. The number of axes is the one every vector literal has; a program mixing two and three is refused; a
   program with scalars alone has one axis. `axes` may state it.
4. Tier and features. Each statement maps to a feature (`planet` → "the planet's pull", `collisions contact` →
   "contacts", `charge` → "charge") and `physics.tiers.requires(feature)` gives the tier it needs. The scene's tier
   is the declared one, and a statement above it is an error naming the statement, its tier and the scene's; with no
   `tier` line the tier is the greatest required, written into the record. A tier the engine has not built is an
   error naming the plan file.
5. Assumptions and bends. Each `bend` names a registered assumption that `physics.assumptions.BENDABLE` maps to a
   Scene switch (`set_restitution` for restitution above 1; `set_gravitation_exponent` for the inverse-cube universe;
   `set_gravitational_mass` for heavy-falls-faster), and the bend's value is checked for dimension; an unbendable
   assumption is an error that prints the assumption's statement. The bends and every assumption in force go into
   the record.
6. Datasets. `from dataset young1802.yellow` resolves through `simulation.datasets.find`; a missing dataset or label
   is an error listing the labels that exist.
7. Defaults. Every setting the program leaves unsaid gets its default (section 6.2), each recorded.
8. Questions and goals. A question's reading exists at its moment; a goal's `find` names a `param` with a range, and
   the goal's expression has the dimension of its target.

### 5.4 Lowering, `lower.py`

The checked tree becomes the list of Scene calls, in the order the Scene needs: `set_tier`, `set_axes`,
`set_step_size`, `set_integrator`, `set_metric`, `set_planet`, `set_gravitation`, `set_collisions`,
`set_restitution`, then each `add_object`, `add_body`, `add_rigid_body`, `add_static_body` with its arguments as
quantities and vectors, then `set_force`, `schedule_force`, `set_force_pair`, `set_field_on`, `register`,
`set_law_check`, then the watches (`watch_position`, `watch_velocity`, `watch_meeting`) and the stop. The list is
the run's record (`simulation/record.py`): every entry a call name and its arguments as text, so the same list
prints back as a program (`format.py`) and as Python (the explainer's "Build it yourself" block). A later tier adds
its own calls to the lowering table in its own commit, as it adds them to the Scene.

### 5.5 The run and the rendering, `run.py` and `render.py`

`run.py` builds a `Scene` from the calls, steps it to its stop (or to a time limit the caller gives), gathers the
events, and answers each `ask`: a `reading at moment` is read from the traces at the event's moment with its window
(`readings.event_rows`, `readings.history_columns`), an expression over readings is evaluated in the engine's
arithmetic so its range is proven, a `compare` becomes a `readings.evidence` row with its verdict in σ. `with ... off`
runs the scene a second time with the switch changed. The answers, the record, the laws and the events form the
run's result, plain data. `render.py` writes the result as text (what `tools/run_preset.py` prints today), as JSON,
or hands it to the sandbox, which draws it as it draws any scene. A command, `python -m simulation.language FILE
[--at ...] [--json]`, is the command-line face; the sandbox gains "Open a program" and "Save as a program".

### 5.6 Errors

Every error carries the file, the line, the column, one sentence saying what is wrong, and one saying the fix, in the
word style:

```
fall.mm:9:5: x = 20 m + 3 s adds a length (m) to a time (s).
  Give both terms one dimension; a position is a length.
fall.mm:3:1: this scene stands on Tier 5, and "collisions contact" needs Tier 7 (contacts, A7.1).
  Write "tier 7", or leave contacts out.
fall.mm:12:1: bend A5.1 names an assumption no Scene switch relaxes: "Forces act instantly at a distance."
  The bendable assumptions are listed by "python -m simulation.language --bends".
fall.mm:6:3: Ball has no property "spin"; a body on a line has x, v and a.
```

Refusals at run time (a `ValidationError`, a `ContactError`) are reported the same way, with the statement that
built the body named, and the assumption behind the refusal (`readings.assumptions_behind`, A0.39).

## 6. Defaults, units, and the record

### 6.1 The unit table

`units.py` maps a unit name to a `Dimension` and an exact scale: `m`, `km` (10³), `cm`, `mm`, `um`, `nm`; `s`,
`ms`, `us`, `ns`, `ps`, `min` (60), `h` (3600), `d`; `kg`, `g` (10⁻³), `t`; `m/s`, `km/h` (1000/3600, exact as a
fraction, applied as a decimal product and an exact division); `N`, `J`, `W`, `kg m/s`; `rad`, `deg` (through
`degrees()`, whose range is proven, A1.5); `C`, `A`, `V`, `T`, `V/m`; `K`; `c` (299 792 458 m/s, exact); `eV`
(1.602176634e-19 J, exact since 2019); `u` (the atomic mass unit, measured: it enters with its CODATA range). A
scale that is a power of ten is applied to the decimal's text before `decimal()` reads it, so no rounding enters;
an exact fraction is applied as a `Quantity` product and division, whose rounding is counted in the range.

### 6.2 The defaults

Every default is a stated value with a range and the assumption that licenses it, listed in one table,
`defaults.py`, and written into every run's record under "assumed":

| Setting | Default | Range | Licensed by | Reported as |
|---|---|---|---|---|
| `axes` | the vector literals' count; 1 for scalars | exact | A1.2 | "axes 2, from the vector literals" |
| `step` | 0.01 s (`DEFAULT_STEP_SIZE`), then halved until the asked readings' ranges stop moving by more than a tenth of the asked tolerance (section 7.3) | exact | A0.15, A5.6 | "step 1 ms, chosen so the integrator's error is below the tolerance" |
| `integrator` | explicit Euler where every body has a calculator; velocity Verlet where any force depends on position | exact | A5.7 | "integrator velocity verlet, since gravitation acts" |
| `metric` | euclidean | exact | A1.3 | "metric euclidean" |
| `collisions` | none where no body has a radius or a shape; `contact` where shapes exist at Tier 7 or above | exact | A4.4, A7.1 | as chosen |
| `restitution` | 1 (`ELASTIC`) | exact | A7.14 | "restitution 1, elastic" |
| `planet` | none: a program with bodies and no field states its field; a body with `a` given needs none | | A5.27 | "no field; Ball's acceleration is given" |
| `tier` | the greatest any statement needs | | A0.44 | "tier 5, needed by planet earth" |
| `mass` for a body in a field | refused: a body in a field needs a mass; a body with `a` given needs none | | A2.1 | an error |
| `radius` | none (a point) until a collision statement needs one | | A4.4 | an error where `collisions elastic` finds a body without one |
| `laws` | the laws the environment promises are checked (the Laws table); none watched | | A5.16 | as the Laws table |
| `seed` | refused where anything random is asked (`directions random`) | | A8 (spec) | an error: "give a seed" |
| `stop` | refused where a question asks about a moment no stop reaches | | A0.27 | an error naming the question |

A constant with a measured range (G, a planet's G M) enters with its CODATA range (`physics/constants.py`), and
the record names the edition.

### 6.3 The record

The run's record (`simulation/record.py`) holds the program's text, the Scene calls it lowered to, the tier, every
default used with its table row, every assumption in force (`readings.assumptions_held`), every bend, the seed, the
engine's version (the commit), and after the run every check's verdict (the calculator agreement at every step, the
laws, the events and their validation) and every answer with its range. It is the certificate of
`docs/project/plans/platforms.md` section 6, and a program plus its record reproduces the run bit for bit.

## 7. The parameter search: the least that must be stated

A person writes part of a program and asks a question; the search says which unstated parameters the answer depends
on at the asked tolerance, asks for those, and defaults the rest with a proof that they do not matter.

### 7.1 Inputs

A partial program, a question with a tolerance (`ask landing.time within 1 ms`), and for each unstated parameter
its widest plausible range from the defaults table (a restitution in [0, 1]; a step in [0.1 ms, 10 ms]; a mass in a
body's kind's range; a drag coefficient in [0, 1 kg/s]) or, for a quantity with no plausible range (a position), a
mark "must be stated".

### 7.2 The method

The engine's ranges are proven for every closed form and for the calculator (A0.5 to A0.12, A0.29), and the World
carries each input's range through a run to first and second order with the remainder bounded and every rounding
counted (A5.23 to A5.25; the Scene's measured numbers are the World's inputs, A5.26). The search uses both, and
samples nothing.

1. Run the program once with every unstated parameter at its full plausible range, as a `Quantity` whose radius is
   the half-width of the range. Everything the engine computes then holds the exact answer for every value of every
   unstated parameter at once, by interval arithmetic.
2. If the asked reading's range meets the tolerance, no parameter matters and none is asked: the run itself is the
   proof, and the record lists each unstated parameter as "irrelevant within 1 ms: the answer's range with it anywhere
   in [0, 1] is 2.0183 to 2.0193 s".
3. Otherwise, rank the unstated parameters by their share of the reading's range. For a World run the first-order
   columns of `Sensitivity` give each input's share directly (`Sensitivity.first_order`); for a calculator run the
   share is read by widening one input at a time (one re-run per input, exact in the closed form). The largest share
   is asked for ("give the step: the landing time's range depends on it most, 0.9 ms of the 1.1 ms"), or, where the
   parameter has a default the person accepts, narrowed to the default's own range.
4. Repeat from 1 with the stated parameter fixed, until the tolerance is met or every parameter is stated.

Where a wide range makes the engine refuse (an `IndeterminateError`: the sign of a divisor is undecided, a contact's
normal cannot be placed, A7.19), the parameter is relevant by that very fact and is asked for first.

### 7.3 The step size as a parameter

The step is the one parameter every run has and few people want to state. The search treats it as above, with one
addition: for a run with no closed form the World's range is an estimate (A5.6, a run at half the step), so the
search halves the step until the asked readings' ranges stop moving by more than a tenth of the tolerance, and the
record says "step 1 ms: the landing time moved by 0.02 ms at the last halving, under the tolerance's tenth". The
cost is bounded by the run-time budget (decision 6 of `docs/project/plans/decisions.md`, two minutes a preset).

### 7.4 What the search cannot prove, said plainly

A World run's range is estimated, so a proof over it is labelled estimated, as the Laws table labels it today. A
parameter outside every assumption's range (a restitution above 1 without a bend) is refused, with the assumption.
Where the ranges are too wide for the tolerance even with everything stated (a chaotic system past its prediction
horizon, Tier 10's double pendulum), the search reports the ranges too wide for the tolerance and gives the tolerance the engine can meet.

## 8. The inverse search: goals with a proof

`find angle so that range = 35 m within 1 cm` asks for the parameter values at which a reading meets a target.

1. The bracket. The parameter's declared range `[10 deg, 80 deg]` is split into cells (eight at first); the goal's
   expression f(p) = reading − target is evaluated on each cell as a whole, by interval arithmetic with the parameter
   as a `Quantity` of the cell's width. A cell whose range of f excludes zero (its lower end above zero, or its upper
   end below) holds no solution and is discarded, with that fact in the record. A cell whose range holds zero is
   kept.
2. Bisection on intervals. Each kept cell is halved and step 1 repeated, until a cell's width makes f's range lie
   within ± tolerance, or the cell is narrower than the parameter's own stated range.
3. Newton on intervals, where it converges faster: on a cell X with midpoint m, N(X) = m − f(m) / F′(X), with F′(X)
   the range of the derivative over the cell, by dual numbers (`mathematics.dual`) through the closed form or by the
   World's first-order column (A5.23); the new cell is X ∩ N(X). Where F′(X) holds zero the step is skipped and
   bisection continues (a maximum of the range near 45°, where two solutions sit on either side).
4. The result. Each surviving cell P is reported with the proof: "for every angle in [29.4°, 29.6°] the range lies
   in [34.99 m, 35.01 m]", which is f evaluated on P as a whole; and where two cells survive, both are given. The
   record holds the cells discarded, each with the range that excluded zero.

Where no cell can be narrowed to the tolerance because the reading's own range (the step's declared error, the
contact's lag) is wider than the tolerance, the search says which range blocks it and what tolerance it can meet,
and section 7.3's step halving runs first if the step is unstated.

Both searches live in `simulation/language/search.py`, import `mathematics.arithmetic` and `mathematics.dual`, and
call the run of section 5.5 as a function; neither touches a `Scene` directly.

## 9. Implementation

Place: `simulation/language/`, in the simulation engine, above `physics/` and `mathematics/`, beside `presets/` and
`record.py`. It imports `mathematics.arithmetic` (`Dimension`, `decimal`, `quoted`, `Quantity`), `mathematics.vector`,
`mathematics.series` (`polar`, `degrees`), `mathematics.dual` (for the inverse search's derivative), `physics.tiers`,
`physics.assumptions`, `simulation.mm`, `simulation.readings`, `simulation.record`, `simulation.data`,
`simulation.datasets`. The architecture test's rule P3 holds it to the standard library and the engines; `viz/` and
`tools/` call it through `simulation.language.compile`, `run` and `format`.

Modules: `lexer.py`, `syntax.py`, `parser.py`, `units.py`, `semantics.py`, `defaults.py`, `lower.py`, `run.py`,
`render.py`, `search.py`, `format.py`, `errors.py`, `__main__.py`. Each under 600 lines (`docs/guides/project-style.md`, Code).

Tests, scenario-named, in `tests/test_language_*.py`:

- `test_language_lexer.py`: a program's tokens with lines and columns; a mixed indent refused at its line.
- `test_language_parser.py`: each example of section 3 parses to the expected tree; a missing `by` in a box's shape
  names the rule.
- `test_language_dimensions.py`: `20 m + 3 s` refused at column 5 with both units; `polar(20 m/s, 45 deg)` is a
  velocity; `km/h` reads 10 km/h as 2.777… m/s with the division's rounding in its range.
- `test_language_tiers.py`: `tier 5` with `collisions contact` refused naming Tier 7 and A7.1; a program with no
  tier line gets Tier 7 from its contact and the record lists Tier 7 for it.
- `test_language_bends.py`: `bend` on a bendable assumption lowers to its switch; on another is refused with the
  statement.
- `test_language_presets.py`: for every preset, `simulation/programs/<KEY>.mm` compiles to the same Scene calls
  as the preset's build function (the records compared), and the same scene run to its stop gives the same readings.
- `test_language_search.py`: for `LAUNCH_45` with the step unstated and `ask landing.time within 1 ms`, the search
  asks for nothing and proves the step irrelevant at 1 ms; with `within 1 us` it asks for the step. The inverse
  search finds both angles for a 35 m range with proofs; refuses a 45 m range (above the maximum, 40.8 m) with the
  cells that excluded zero.
- `test_language_format.py`: a preset's record prints as a program that compiles back to the same record.

Each test is written before the module it tests, per rule 4.

## 10. Connections

Presets. Each preset becomes a program, `simulation/programs/<KEY>.mm`, written by `format.py` from the preset's
record and checked by hand against its build function; the preset's `build` then compiles the program, and the
explainer's "Build it yourself" shows the program and the Python that the lowering gives, both from one source.
The sandbox's gallery (`viz/gallery.py` on `wip/sandbox-redesign`) offers "Open as a program" on each card, and
the Programs panel edits the text and recompiles on each change, errors shown at their lines.

The book. A problem is a `::: problem` block holding a program and an `ask` (`tools/build_book.py` on `wip/book`);
the build compiles and runs it, writes the answer with its range into the page, and `tests/test_book.py` fails when a
problem's answer no longer matches the text. In the browser (`docs/project/plans/platforms.md`) the reader edits and runs the
program on the engine itself.

Editors. `docs/project/plans/archive/next_session.md` (form 6) names an editor extension and a notebook cell for the language; both
call `simulation.language.compile` for the errors underlined as one types and the run beside the text, and
`docs/project/plans/platforms.md` section 5 gives them their cost.

Claude. A description in words becomes a program through the Claude API (`docs/project/plans/platforms.md`, section 6); the
compiler checks it; the parameter search asks the person for what the description left out, and nothing else.

## 11. Build order

Each commit is small and leaves `main` green; the titles follow rule 6 with `tier0`, since the language is part of the
layering the Tier 0 registry owns (A0.3x), except where a tier's own lowering is added.

| Commit | Title | What it adds |
|---|---|---|
| 1 | `tier0: a program's tokens` | `lexer.py`, `errors.py`, the failing test of a token with a wrong indent |
| 2 | `tier0: a program's tree` | `syntax.py`, `parser.py` for header, settings, bodies and watches; `BALL_DROP`'s program parses |
| 3 | `tier0: units read exactly` | `units.py`; the dimension check for literals and `+`, `-`, `*`, `/`, `^`; `test_language_dimensions.py` |
| 4 | `tier0: the Scene calls a program lowers to` | `lower.py`, `run.py`, `render.py` for Tier 0's statements; `BALL_DROP.mm` runs and prints what `run_preset.py` prints |
| 5 | `tier1: vectors, polar, degrees and axes in a program` | the vector literal, `polar`, `LAUNCH_45.mm` |
| 6 | `tier2: mass and forces in a program` | `force ... from ... to`, `pair`, `CART_AND_CAR.mm` |
| 7 | `tier0: the tier a program stands on` | `semantics.py`'s tier resolution through `physics.tiers`; `test_language_tiers.py` |
| 8 | `tier0: every default stated and recorded` | `defaults.py`, the record's "assumed" rows |
| 9 | `tier4: collisions and laws in a program`; `tier5: fields, the planet and gravitation in a program`; `tier6: shapes and torques`; `tier7: statics, contacts and restitution` | one commit each, each with its presets' programs |
| 10 | `tier0: bends in a program` | `physics.assumptions.BENDABLE`, `bend`, its tests |
| 11 | `tier0: questions answered from the run` | `ask`, moments, events, `compare` to datasets |
| 12 | `tier0: a program printed from a record` | `format.py`, the round-trip test, `simulation/programs/` for every preset on main |
| 13 | `tier0: the sandbox opens and saves programs` | the Programs panel (viz) |
| 14 | `tier0: the least that must be stated` | `search.py`'s parameter search, `test_language_search.py` |
| 15 | `tier0: a goal met with a proof` | the inverse search |
| 16 | `tier0: the book's problems as programs` | the `::: problem` block's program, built and checked |
| 17 and on | `tierN: ... in a program` | each later tier's statements and lowering, by that tier's agent, with its presets' programs |

Commits 1 to 8 need the record (`docs/project/plans/architecture.md`, commit 0.4) and nothing else of the restructuring; they
can start now against today's `engine/` paths and import through the shims later. Commits 14 and 15 need the
World's sensitivities exposed as readings (`Sensitivity.first_order` is engine-internal today; one small re-opening
of Tier 5, `tier5: a World's sensitivities read out`, logged).

## 12. Decisions for the owner

| Id | Decision | Recommendation |
|---|---|---|
| 1 | The surface: indentation blocks (as the examples) or braces | Indentation. The readers are students and the book; the examples read as a page of a notebook. The lexer's `INDENT`/`DEDENT` is forty lines. |
| 2 | File extension and name: `.mm` (for Motion, Measured, the book's title, as `docs/project/plans/archive/next_session.md` writes `fall.mm` and the tool `mm run`) and "the scene language" | Accept `.mm`, so the files, the command-line tool and the book carry one name. |
| 3 | Units beyond SI (`km/h`, `eV`, `c`, `deg`) accepted and converted exactly, or SI alone | Accept them: a student writes 10 km/h, and the conversion is exact or its rounding counted. The record shows the SI figure. |
| 4 | A program with no `tier` line: the greatest tier any statement needs (recorded), or an error | The greatest, recorded. The book's problems always state the tier; a student's first program should run. |
| 5 | Presets: the program becomes the preset's source (the build function generated), or the build function stays the source and the program is derived | The program becomes the source once commit 12 shows every preset round-trips; until then both exist and the test holds them equal. |
| 6 | The parameter search's plausible ranges: a table in `defaults.py` kept by hand, or asked of the person each time | The table, with "must be stated" where no range is plausible; the record shows the range used. |
| 7 | Expressions over events (`swing[2].time - swing[1].time`) | Accept: the pendulum's period and Newton's cradle's timings need them; the grammar has them. |
| 8 | Loops and conditionals | None. A sweep (`IDEAL_GAS_LAW` at three N and three T) is a `sweep` statement, added when Tier 12 needs it, as a list of programs the runner expands; no control flow inside a program. |
| 9 | `with relativity off` and its kin: a variant that runs the scene again under a switched model | Accept; it is the "theories side by side" directive in one line, and the platforms plan's section 6 builds the view on it. |
| 10 | Where the compiler lives: `simulation/language/` or a fourth package | In the simulation engine. It produces Scene calls and nothing else; a fourth package would import everything the simulation does and add a layer with one client. |

## 13. The cutover: every world a program (owner note 153, 2026-11-30)

Today a preset is a Python object: a build function of a Scene, hints for the sandbox (focus, view, shows, strobe,
stacked, compare), an evidence function and a saved run, and its program in `worlds/` is written from it and compiled
back as a check. At the end every preset, lesson world, figure run, film and benchmark world is a program, and the
Python build functions are gone. The cutover runs tier by tier, at each stop's step 6:

1. The header. A program carries everything a preset carries: its title and one-line description, its tier, the body
   the explainer follows, the view and the vectors shown, the strobe, the step sizes compared side by side. Each is a
   construct of the grammar with its line in the manual.
2. The evidence. A preset's comparison with the record is a construct: the reading, the dataset record that holds the
   measurement (`simulation/data`), and the theory it tests; the compiler checks that both are quantities of one
   dimension, and the run sets them side by side in standard uncertainties, as the evidence functions do now.
3. The loader. `simulation/presets` builds each preset of a cut-over tier by compiling its program; the preset's
   explainer and saved run are found by its key. A preset of a cut-over tier with a Python build function fails
   `tests/test_architecture.py`.
4. The gate. `tools/world.py check` round-trips every program of the tier, and `tools/compare_runs.py` shows every
   reading of the tier unchanged, bit for bit, before the Python build function is deleted.
5. The rest. The presets "outside the Scene" (59, Tiers 14a to 19: wave functions, fields, spectra) need the
   constructs of their physics before they can be cut over, and are built with their stops. Films become programs
   with a shot construct; the sandbox saves every edit as a program; the book's problems and the free-body benchmark
   are programs from the start.

The measure is the count of presets whose source is a program, by tier, kept in `docs/lab/language_coverage.md`
beside the count written whole.

## Built

Sprint 1 of the language (2026-11-15, branch `lang/compiler-1`; owner note 135). Built: `simulation/language/`,
the reader (`lexer.py`, `syntax.py`, `parser.py`, the grammar of section 4 for every construct of sections 3.1 to
3.7 that a preset uses), the checker and the lowering (`compile.py`: names, dimensions against each property, the
axes, the tiers the statements need, the defaults reported, the Scene's own calls), the writer (`program.py`:
`program_of(KEY)`, a recording proxy around a Scene, since the Scene keeps no call record; the Engine is untouched),
the command `tools/world.py` (`run`, `check`, `write`), the six programs in `worlds/examples/`, `tests/test_language.py`
(the round trip of six presets and one refusal at its line), and `simulation/language/README.md`. The round trips
agree: every body's position and velocity, and the time, have overlapping ranges after the same stop. Not built:
the asks and the comparisons (kept on `Compiled.questions`, read by the run in the next sprint), `param` and `find`,
the watch extremes, datasets, the properties charge, angle, omega, lifetime and colour, `carry_model_error` and force
pairs (written as `# not yet` lines). The finding: `BALL_DROP` is labelled Tier 0 and uses the planet's real pull, which the first feature table placed
at Tier 5. The review's decision (2026-11-15): a program's tier is the tier of its concept, as a preset's is; the
planet's pull is the ground every tier stands on (A5.27), so `planet` needs no tier and, on a planet, neither do the
mass and the axes of the bodies it pulls; `BALL_DROP` reads `tier 0`. The feature table is `FEATURE_TIERS` in
`compile.py` until a `physics.tiers` module exists; the ladder's order is `viz/tiers.py`'s, which the simulation
may not import, so the module that owns it moves below the simulation when the compiler first needs a sub-tier.

Sprint 2 of the language (2026-11-15, branch `lang/coverage-2`; the coverage run `tools/language_coverage.py`):
- 2026-11-15: tier labels compared by position, in `simulation/tiers.py` (`LABELS`, `position`, `later_of`), read by
  `viz/tiers.py`; the writer's `'>' between int and str` crash is gone (131 presets of Tiers 11a to 19).
- 2026-11-15: a one-axis scene's position and velocity are scalars, written `x 2 m` (the property line has no `=`, as
  every line of sections 3.1 to 3.12 has none); the header writes `axes N`, and a stated `axes` is honoured.
- 2026-11-15: `bend ASSUMPTION value` (section 4); applied before the scene's other calls, as A0.43 needs
  (27 presets; the four-axis, the restitution above 1 and the negative-mass universes read it).
- 2026-11-15: `model error "label" size by "basis" from "source"` (`carry_model_error`, 11 presets).
- 2026-11-15: `A meets B on y` (the axis a meeting is watched on, 2D and 3D); a quoted body name in a watch or a force
  is written and read as a name.
- 2026-11-15: `angle` and `omega` on a rigid body (`add_rigid_body`'s orientation and omega, radians); `collisions
  stick` and `integrator symplectic euler` lowered as the Scene's own names.
- Not built: `add_spring`, `add_gas`, `set_friction`, `set_surface`, `add_path`, `add_lagrangian_system`,
  `set_system_integrator`, `add_static_body` with an orientation, `set_charge`, `add_body` (with a property the grammar
  lacks), `add_optical_table`, `add_ray`, `add_spin_lattice`, `set_relativity`; each is a row in the next sprint.
- 2026-11-15: an assumption id may carry a sub-tier letter and more than one level (A13a.1.1); the lexer reads it whole.

Sprint 3 of the language (2026-11-22, branch `lang/coverage-3`): `charge` (a body's property, `set_charge`, A11.1),
`gm` (a body given by its G M, `add_body(gm=...)`, A5.43) and `relativity on|off` (`set_relativity`, A13.19). The units
C and A are in the table. A zero distance between two charges is refused at its line (the engine's ZeroDivisionError
named, where it was bare). Not built: `set_electrostatics`, which `OPPOSITE_CURVES` and `MASS_SPECTROMETER` need before
their charges are placed, so both still do not compile; `add_spring`, `add_gas`, `add_flow`, `add_optical_table`,
`add_path`, `add_ray`, `add_spin_lattice`.

Sprint 4 of the language (2026-11-29, branch `lang/sandbox`): the program leads to the simulation. `world.py open FILE`
and the sandbox's File > Open program... and Save as program... (`viz/programs.py`, `Preset.from_program`); a compile
error shows at its line and column in the message area. The writer records causes: `polar(20 m/s, 45 degrees)` and
`surface_pull(earth)`, each kept only if the compiler's evaluation of it gives the same value to the same ends;
`scene_program(scene)` writes a scene built by clicking. `electrostatics on|off` (A11.3) in the grammar, the compiler
and the writer, so `OPPOSITE_CURVES` and `MASS_SPECTROMETER` pass their charges. The manual is `simulation/language/MANUAL.md`.
