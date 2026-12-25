# The scene language: specification

## 1. Scope

1.1 This document specifies the scene language: its lexical structure, its grammar, the semantics and the constraints
of each statement, and the stages of its compiler.

1.2 A program describes one world: its tier, its bodies and their quantities, its laws, its watches, its questions
and its stop. The compiler checks the program and lowers it to calls of the Scene (`simulation/scene.py`). The
compiler computes no physics.

1.3 There is one language. A program states no version. Each program runs in the current language.

1.4 Normative tables. The tables in `simulation/language/tables/` are part of this specification. They are the
lexicon, the grammar (`grammar.ebnf`), the units, the functions, the readings, the constructs of each tier and the
error codes. A script makes the reference pages in `docs/language/reference/` from these tables.

1.5 Design record. The design document (`docs/project/plans/language_spec.md`) gives the decisions and their
reasons. If this document and the design document differ, this document applies.

## 2. Terms and notation

2.1 *Program*: a text file with the extension `.scene`. *Scene file*: a program that starts with `scene`. *Part
file*: a program that starts with `part`.

2.2 *Statement*: one line of a program, with the lines of its block. *Construct*: a statement that starts with a
NAME; its form is in the construct table. *Slot*: a value that a construct takes. *Property*: a line in the block of
a construct.

2.3 *Range*: an interval [low, high] of binary64 numbers that holds the true value. A range is *proven* when the
arithmetic of the run proves it, and *estimated* when a bound in the engine is an estimate.

2.4 The grammar uses EBNF (ISO/IEC 14977). `{ x }` is zero or more x. `[ x ]` is an optional x. `|` separates
alternatives. A word in double quotes is a keyword. A word in single quotes is a NAME with that text.

2.5 "Must" states a requirement. The compiler refuses a program that does not meet a requirement. The error code is
in parentheses after the requirement. `docs/language/reference/errors.md` gives the codes, the messages and the help
lines.

## 3. Lexical structure

3.1 Characters. A program is UTF-8. Outside strings and comments, a program must hold only printable ASCII
(U+0020 to U+007E), the space and the line end (E102). A line ends at LF. The lexer reads CR LF as LF.

3.2 Comments. A comment starts at `#` and ends at the end of the line. A comment is attached to the next token.

3.3 Indentation. Indentation is by spaces. A tab outside a string or a comment is not permitted (E103). A line with
more indentation than the line before it opens a block. A block has one indentation (E104).

3.4 Lines. A statement is one line. There is no continuation line. A bracket must close on its line (E210).

3.5 Tokens. The lexer takes the longest match. `docs/language/reference/grammar.md` gives the token classes and
their forms. A letter must not touch a number (E106). A tier label (`13b`) is the exception.

3.6 Keywords. The keywords are reserved. A bare name must not be a keyword, a unit or a function name (E302, E303,
E304). A quoted name (`"Cue ball"`) can be any text.

3.7 Numbers. A number keeps its text. The checker reads it as an exact decimal. Its value in SI units must be in the
finite range of binary64 (E107).

## 4. Grammar

4.1 `simulation/language/tables/grammar.ebnf` gives the productions. `docs/language/reference/grammar.md` shows
them.

4.2 A scene file is a header and statements. A part file is `part STRING` and statements.

4.3 The header is `scene STRING` with an optional block of annotations: `description`, `follow`, `view`, `show`,
`strobe`, `scale`, `stacked`, `steps`, `saved`, `no_evidence`. An annotation makes no Scene call.

## 5. Statements

Each subsection gives the syntax, the semantics, the constraints and an example.

### 5.1 tier

Syntax: `tier ( INTEGER | LABEL )`.
Semantics: states the tier of physics that the program stands on (`physics/tiers.py`).
Constraints: at most one tier line (E602). The tier must exist (E501). The tier of each construct must be at or below
the stated tier (E502). A program with no tier line takes the tier that its constructs need.
Example: `tier 13b`.

### 5.2 let

Syntax: `let NAME = expr`.
Semantics: names a value. The order of lets has no meaning.
Constraints: a program declares a name once (E301). The lets must not make a cycle (E310).
Example: `let g0 = surface_pull(earth)`.

### 5.3 param

Syntax: `param NAME = expr in [expr, expr] [as STRING]`.
Semantics: names a value with a range. The sandbox shows a param as a control over its range. A part's params are its
arguments.
Constraints: the value and the ends must have one type (E409). The value must be in the range, ends included
(E731).
Example: `param elevation = 45 deg in [10 deg, 80 deg]`.

### 5.4 include

Syntax: `include NAME [with NAME = expr {, NAME = expr}]`.
Semantics: puts the statements of the part `NAME.scene` in the program. The compiler reads the part from the folder
of the program, then from `worlds/parts/`. Each binding sets the value of one param of the part.
Constraints: the part must exist (E701). Its SHA-256 hash must equal the entry in `worlds/scene.lock` (E702, E705).
A binding must name a param of the part (E704) and be in its range (E731). A part must not hold `scene`, `tier`,
`stop` or `include` (E202). Thus the include graph has a depth of one.
Example: `include launch with elevation = 30 deg`.

### 5.5 bend

Syntax: `bend ASSUMPTION phrase`.
Semantics: replaces an assumption of our universe with another value (an alternate universe).
Constraints: the assumption must be bendable (E503). The value must have the form that the assumption takes (E504).
Example: `bend A0.17 backward`.

### 5.6 model error

Syntax: `model error STRING expr by STRING from STRING`.
Semantics: states the error of a truncated model: its label, its size, its basis (`first omitted term`, `sourced
estimate` or `fit residual`) and its source. An `evidence` combines it with the measured σ.
Constraints: the basis must be one of the three (E417). A program states a label once (E610).
Example: `model error "the step" 0.01 s by "first omitted term" from "Hairer"`.

### 5.7 laws

Syntax: `laws NAME {NAME}`.
Semantics: lists the laws whose verdicts the run reports.
Constraints: each name must be a law of the laws table (E413).

### 5.8 watch

Syntax: `watch [NAME:] target reading condition`, where the condition is `reaches expr`, `meets target [on NAME]`,
`max` or `min`.
Semantics: an event that the run detects at each step. The label names the event for `stop when` and for `at`.
Constraints: the target of `reaches` must have the type of the reading (E401). A program declares a label once
(E301).
Example: `watch landing: Ball.y reaches 0.0 m`.

### 5.9 stop

Syntax: `stop at expr` or `stop when NAME`.
Semantics: ends the run at a time, or when a watch fires.
Constraints: a scene file must have exactly one stop (E603, E604). `stop at` takes a time. `stop when` takes a
watch (E306). A part has no stop (E202).
Example: `stop when landing`.

### 5.10 ask

Syntax: `ask [NAME =] expr [as STRING] [with NAME (on | off)]`.
Semantics: a value that the run reads from its record after the run. `at` samples a reading at a time or an
event. `at each EVENT` gives one value for each occurrence. `max` and `min` give the extremes. A variant runs the
program again with one switch changed.
Constraints: a moment after `at` must be a time or an event (E407). A question that the run cannot answer is E802.
Example: `ask speed = Ball.v.y at landing`.

### 5.11 evidence

Syntax: `evidence STRING : expr against dataset KEY STRING [with model STRING]`.
Semantics: sets a prediction beside a dataset record. The verdict is the separation in standard uncertainties:
3σ or less agrees, 5σ or more disagrees. A model error named by `with model` is combined with σ in quadrature.
Constraints: the prediction and the record must have one dimension (E409). The record must exist (E711, E712). A
measurement with no σ cannot go into a scene as a value (E713).

### 5.12 compare

Syntax: `compare expr with expr [as STRING]`.
Semantics: compares two computed values. The verdict is proven: the ranges overlap (agree) or do not (disagree).
Constraints: the two sides must have one type (E409).

### 5.13 film, shot, caption, still

Syntax: see `docs/language/reference/grammar.md`.
Semantics: presentation only. They make no Scene call. `world.py render` draws the film.
Constraints: at most one `film` (E611). The `from` of a shot must be before its `to` (E428). Each shot must start at
or after the end of the shot before it (E429). Rates, sizes and seconds must be more than zero (E430). A caption or a
still must be in the film (E431).

#### The space layout (3D)

Syntax: `shot layout space from expr to expr seconds NUMBER`, then a block of view lines, one level in:

| Line | Form | Does |
|---|---|---|
| camera | `camera orbit around TARGET radius LENGTH from ANGLE to ANGLE [elevation ANGLE to ANGLE]` | The eye turns about the target. The elevation is 18 deg to 12 deg if you do not give it. |
| camera | `camera follow BODY [offset PLACE]` | The eye stays at the offset from the body. The body stays near the middle. |
| camera | `camera look_at TARGET` | The camera looks at the target. |
| camera | `camera ease in`, `out` or `in_out` | `in`: the camera moves from the last camera of the shot before, and starts slowly. `out`: it stops slowly. |
| frame | `frame lab`, `frame rest of BODY`, `frame lab to rest of BODY` | The frame of the shot. `A to B` moves each charge from its place in A to its place in B. |
| split | `split FRAME \| FRAME` | Two frames side by side, at one clock. |
| split | `split world FILE \| world FILE` | Two programs side by side, each in its half of the frame. FILE is a program beside this one, in double quotes. Each half is drawn by its own program's back end on this program's shots, so both halves have one clock, one film time and one frame rate. Each half shows its own readings and its own captions; this program's captions go above them. A later shot keeps the pair; a film splits one pair. The back end is `viz/film/split.py`. |
| table | `table frames of BODY` | The frame check of the body (its push in each frame, with ranges) on the split. |
| plot | `plot READING over READING` | An inset: the first reading of each charge over the second, from the start to the clock of the shot. A reading is t, x, y, z, v_parallel, v_perp, mu, mu_ratio (mu over its start), B, pitch, speed or r_L. |
| camera | `camera ride` | In a `seen` shot: the left eye is the observer's, with her direction and field of view. |
| seen | `seen from TARGET [offset PLACE] [toward PLACE] [fov ANGLE]` | An action world split at one clock: the lab on the left; on the right, the scene as the observer sees it now. Each corner of each surface is where its light left it (c is the world's own). Its colour is shifted by the Doppler factor and its brightness scaled by D². If TARGET is a body, the observer rides it: the eye is at the offset, and the aberration of light turns each ray into her frame. `toward` is the direction she faces; `fov` is her field of view (80 deg if you do not give it). The back end is `viz/film/seen.py`. |
| box | `box BODY by PLACE [centre PLACE] [material WORD] [windows] [lamps]` | A box that the body carries, with the sides of PLACE in its own frame, its centre at the offset. Shorter by 1/gamma along the motion in the lab; each corner at its own retarded time in a `seen` view. `windows`: rows of lit panes on the four upright faces. `lamps`: white lamps on the +x face, red on the -x face. A body can carry many boxes. |
| wheel | `wheel BODY centre PLACE radius LENGTH [material WORD]` | A spoked wheel across the body's y axis. It rolls with the body: its angle is the integral of v_x dτ over the radius, at the time τ − v·o/c² of each of its points. |
| dial | `dial BODY centre PLACE radius LENGTH turn TIME [material WORD]` | A clock face toward −y. Its hand turns one time in TIME of the body's proper time. |
| shape | `shape box centre PLACE by PLACE [material WORD] [windows]` | A box that is fixed in the lab: a street, a building. |
| pulse | `pulse from PLACE start TIME` | A flash of light at an event of the lab. In a `seen` shot the left half draws its shell, the sphere of radius c (t − TIME) about PLACE, where it cuts the plane y = PLACE's y; the right half marks the flash when its light reaches the observer. |
| hbar | `hbar ACTION` | The shot shows a run of the program in a world with this hbar (A14a.20). Each shot with a different hbar is a different run. The back end is `viz/film/table_space.py`. |

WORD is a material: brick, stone, concrete, glass, steel, red, blue, yellow, green, cream, white, dark, brass, asphalt,
pavement, grass, rail or wood. A space shot without `box`, `wheel`, `dial` or `shape` lines keeps the scene lines of
the shot before it. The back end for the surfaces is `viz/film/shapes.py`; a caption sets the text between two dollar
signs as mathematics (`$tau = int sqrt(1 - v^2/c^2) dt$`, `viz/film/math_text.py`).

TARGET is a body's name (`"Muon"`) or a place, a vector of lengths. BODY is a test charge.
Semantics: the run is made one time, to the stop, before the first frame. Each space shot shows the run again. Thus
a space shot can start before the end of the shot before it (E429 does not apply). In `frame rest of BODY` the clock
of the shot is the clock of that frame. The frame moves with the velocity of the body at its start. Its origin is the
start event of the body. An event (t, x) of the lab shows at t' = gamma (t - V (x - x0) / c^2). Thus events that occur
at one time in the lab can occur at different times in the shot (A13.21). The back end is `viz/film/space.py`.
A caption can quote a reading of the run: `{Muon.F}`. A name with spaces or marks goes in single quotes:
`{'Electron, 55°'.mu}`. The readings are F, F_lab, F_rest, ratio, gamma and r (a test
charge), and net, ion_spacing, electron_spacing and contraction (a wire). The value is that of the event that the shot
shows, in the frame of the shot.
A scene with no wire and an action world is drawn by `viz/film/bodies.py` (decision S4 of
docs/project/plans/action_language.md): each particle a sphere with its trail, TARGET a particle or a place, the lab
frame alone. A world of four axes is drawn turned in the x-w plane, w dropped. Its captions quote speed, distance (from
the heaviest particle), closest (the least such distance over the run) and theory (with its margin, in an adaptive
world), at the shot's clock.


A scene with no wire and no test charge is drawn by `viz/film/bodies_space.py`: its charges in their fixed sources
(loops, magnets, poles), in the lab frame. Each charge has its path, kept by the engine at each step
(`simulation/charges.py`, Charges.paths). The readings of a charge are mu, v_parallel, v_perp, pitch, B, r_L and
speed at the clock of the shot. The other readings are turns (the turning points so far), mu_drift (the spread of mu
over the turning points so far), loss_cone, mirror_ratio and fate (held or lost) of the mirror on its line of force,
and L_swing and J_drift about a magnetic pole (`simulation/gyration_readings.py`). The charge's colour is its fate:
held, lost past a mirror, or outside the guiding centre's regime (r_L / L_B above 0.3).
A scene with wave planes (`wave_plane`) is drawn by `viz/film/table_space.py`. Each shot is one run at the hbar of
its `hbar` line. A ball that the tree keeps quantum is drawn as |psi|^2, a glowing height field over the table. A ball
that the tree hands to Newton is drawn as a sphere. The panel shows hbar, the wavelength, the edge hbar t/(m L^2), the
grid, the norm, the drift of <H> and the share past the cushion.

#### The levels layout

Syntax: `shot layout levels from expr to expr seconds NUMBER`, then one view line, one level in:

| Line | Form | Does |
|---|---|---|
| alpha | `alpha from NUMBER to NUMBER` | The shot moves the fine-structure constant from the first value to the second. The step is geometric if the ratio is more than 4, else linear (A16b.4). |

Semantics: the film shows the first `atom` of the program. It shows the levels of Bohr and of Dirac in units of the
Bohr ground binding, the Dirac ground state E / m c^2 = sqrt(1 - (Z alpha)^2), and the n = 2 doublet with its leading
term. Past Z alpha = j + 1/2 a Dirac level does not exist, and the film strikes it out (A16b.5). The back end is
`viz/film/levels.py`.
Constraints: view lines only in a shot of layout `space` or `levels` (E413). Each line must have its form, and each value its
kind (E413). A quote must read a reading of the list (E413). The charges' back end draws the lab frame alone: it
refuses `frame rest of`, `frame A to B` and `split`.

### 5.14 construct

The rows that bend a constant of nature, and the rows that use it:

| Row | Form | Does |
|---|---|---|
| hbar | `hbar ACTION` | Sets the hbar of the world before the run (A14a.20). The wave planes and the edge hbar t/(m L^2) of the tree use it. |
| wave_plane | `wave_plane NAME` with mass, origin, size, extent, horizon, and optional per_wavelength, tick, share | A particle on a plane grid with psi = 0 on the frame (A14a.17). The spacing comes from the wavelength. The step is split Crank-Nicolson: the norm stays to rounding, and a drift of <H> above 2 % of <T> stops the run (A14a.18). If hbar horizon / (mass extent^2) is less than the share (0.01 if not given), Newton moves the ball from r = <r>, p = <p> (A14a.21). |
| plane_wall | `plane_wall WAVE` with low, high, height | A potential of this height on the rectangle from low to high. |
| plane_packet | `plane_packet WAVE` with centre, width, momentum | The Gaussian packet at the start (A14a.1). |
| fine_structure_constant | `fine_structure_constant NUMBER` | Sets the alpha of the world before the run (A16b.4). |
| atom | `atom NAME` with charge, optional levels | A hydrogen-like atom at rest. Its reading gives the levels of Bohr and of Dirac, the n = 2 doublet, E_1s / m c^2 and the edge (Z alpha)^2. A Dirac level stops at Z alpha = j + 1/2 (A16b.5). |

Syntax: `NAME phrase [block]`. The forms of each construct are in the construct table.
Semantics: the Scene calls of the construct table, in six phases: 1 the axes, 2 the settings, 3 the bodies, 4 the
links, 5 the forces and the watches, 6 the stop.
Constraints: the phrase must match a form of the row (E220, E221). Each slot value must have the type of the slot
(E401). A program states a `once` setting once (E606). A required slot must have a value (E605). A block states a
property once (E607). A construct with `built = false` is not permitted (E224).
Reference: `docs/language/reference/constructs.md` gives the syntax, the semantics, the constraints and an example of
each construct.

### 5.15 theory adaptive, precision

Syntax: `theory adaptive` with the block line `precision expr`. `theory newtonian` and `theory special` take the
same block line.
Semantics: the world of the action's rows has each particle as a subsystem of its own. Each particle starts in the
cheapest theory whose domain holds its start. After each step, the run reads the margin of each particle: the share
over the largest leading correction of the edges above its theory. Where the margin falls to 1 or less, the particle
goes up the binding edge. Where the theory below holds again and its correction falls, the particle goes down. At a
handover, q and p carry over. The new theory derives v. A row that joins particles in different theories is a
coupling at their lowest common ancestor. `world.py theory --map` gives each stretch, each crossing and the balance
across each coupling. Under a forced theory, `world.py run` and `world.py theory --map` give each stretch outside the
domain of that theory and the error accepted there, measured against the adaptive run.
Constraints: `theory adaptive` needs `precision` (E448). A special or adaptive world holds free particles in
Cartesian coordinates only.
Example: `theory adaptive` with `precision 0.01` (`worlds/action/PROBES_ON_A_SPRING.scene`).

### 5.16 subsystem

Syntax: `subsystem NAME` with the block lines `capacity expr`, `temperature expr`, `relaxation expr` and
`grain lumped`.
Semantics: declares a lumped body in equilibrium, with heat capacity C and start temperature T0. It takes the
energy of each `dissipation` into it: T = T0 + U/C.
Constraints: the capacity is in J/K, the temperature in K and the relaxation in s (E401). The lumped grain holds while
tau/t is below the precision.
Example: `subsystem Floor` with `capacity 45 J/K` and `temperature 293.15 K`.

### 5.17 dissipation into

Syntax: `dissipation NAME expr` with the block line `into NAME`.
Semantics: adds a Rayleigh function R, a power. The force -dR/dq_dot acts on the motion. The power lost is
P = q_dot . dR/dq_dot. The subsystem that `into` names takes it; without `into`, the surroundings take it. The run
checks the balance E0 - E - U by Richardson's rule at h, h/2 and h/4.
Constraints: R is in W (E441). `into` names a subsystem (E440). P >= 0 at each substep (A19.8). A homogeneous R of
degree one is isotropic (A19.10).
Example: `dissipation drag 1/2 * 0.3 kg/s * dot(Bob.v, Bob.v)` with `into Air`.

### 5.18 hamiltonian

Syntax: `hamiltonian NAME expr`. In the expression, `p(q)` is the momentum conjugate to the coordinate q.
Semantics: writes the kinetic part of the world as H(q, p, t). The particles' masses do not add 1/2 m |v|^2. The
potential rows and the planet's pull add to H. The compiler transforms H to L = p . q_dot - H at q_dot = dH/dp (the
Legendre transform, A10.5). Then Hamilton's equations, q_dot = dH/dp and p_dot = -dH/dq, are the steps of L. The
principles report compares them with the derivatives of the H written, at the start.
Constraints: the expression is in J (E441). `p` names a `coordinate` row (E440). `p(q)` is in J s. H is quadratic in
the momenta, with d2H/dp2 positive definite (A10.4). The build checks this at the start; a world that fails stops
with E801. Each coordinate starts from its `start` and its `rate`.
Example: `hamiltonian kinetic p(theta)^2 / (2 * 1 kg * 1 m^2)` (`worlds/action/PENDULUM_BY_HAMILTONIAN.scene`).

## 6. Values and types

6.1 A quantity is a number with a unit: `20 m`, `9.8 m/s^2`. A unit has a maximum of one slash (E214). A reciprocal
unit follows a number: `0.1 1/s` (E215). `docs/language/reference/units.md` gives the units.

6.2 A range is written `V +- R` (a radius), `V (quoted)` (half a unit of the last digit), `V (exactly)` (no width) or
`(LOW to HIGH) UNIT`. The low end must not be above the high end (E427).

6.3 The types are: a quantity type Q(D, k), a vector type V(n, D, k), a count, a switch, a word, a text and a
reference. D is a dimension and k is an angle exponent. An angle is a kind of its own: `rad`, `rad/s` and `1/s` are
three types.

6.4 The operations: `+` and `-` take one type (E409); `*` and `/` multiply dimensions; `^` takes an integer exponent
(E217). A vector has one type for all components (E403). The scene has one axis count (E419, E420).

6.5 A function call is typed against its signature (`docs/language/reference/functions.md`).

6.6 A dataset record `dataset KEY "label"` goes into a value slot as its 3σ range.

6.7 A slot that the program does not state takes its default from the construct table. Each default cites its
assumption. `world.py lint` reports each default.

## 7. Stages

7.1 The compiler runs six stages: lex, parse, link, check, lower, run. Lint is a separate stage.
`docs/language/stages.md` gives the input and the output of each stage.

7.2 The checker reports each error of the program, in the order of the spans, to a maximum of fifty. After a syntax
error, the parser continues at the next line.

7.3 Exit status of each command: 0 done; 1 an error in a program; 2 the compiler failed (E901) or the command line is
wrong.

## 8. Errors

8.1 Each error prints as `FILE:LINE:FIRST-LAST: error CODE: message.` and a `help:` line. Each code is in one
phase: lexical (E1xx), syntax (E2xx), names (E3xx), types (E4xx), tiers (E5xx), counts (E6xx), parts and params
(E70x, E731), records (E71x), run (E8xx), compiler (E9xx).

8.2 `simulation/language/tables/codes.toml` and `docs/language/reference/errors.md` give the codes.
