# The scene language: specification

## 1. Scope

1.1 This document specifies the scene language: its lexical structure, its grammar, the semantics and the constraints
of each statement, and the stages of its compiler.

1.2 A program describes one world: its tier, its bodies and their quantities, its laws, its watches, its questions
and its stop. The compiler checks the program and lowers it to calls of the Scene (`simulation/scene.py`). The
compiler computes no physics.

1.3 There is one language. A program states no version. Each program runs in the current language.

1.4 Normative tables. The tables in `simulation/language/tables/` are part of this specification: the lexicon, the
grammar (`grammar.ebnf`), the units, the functions, the readings, the constructs of each tier and the error codes.
The reference pages in `docs/language/reference/` are generated from them.

1.5 Design record. The decisions and their reasons are in `docs/project/plans/language_spec.md` (the design document).
Where this document and the design document differ, this document applies.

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

2.5 "Shall" states a requirement. A program that does not meet a requirement is refused with the error code given in
parentheses. The codes, messages and help lines are in `docs/language/reference/errors.md`.

## 3. Lexical structure

3.1 Characters. A program is UTF-8. Outside strings and comments, a program shall hold only printable ASCII
(U+0020 to U+007E), the space and the line end (E102). A line ends at LF. CR LF is read as LF.

3.2 Comments. A comment starts at `#` and ends at the end of the line. A comment is attached to the next token.

3.3 Indentation. Indentation is by spaces. A tab outside a string or a comment is refused (E103). A line indented more
than the line before it opens a block. A block has one indentation (E104).

3.4 Lines. A statement is one line. There is no continuation line. A bracket that is open at the end of its line is
refused (E210).

3.5 Tokens. The lexer takes the longest match. The token classes and their forms are in
`docs/language/reference/grammar.md`. A number touching a letter is refused (E106), except a tier label (`13b`).

3.6 Keywords. The keywords are reserved. A bare name shall not be a keyword, a unit or a function name (E302, E303,
E304). A quoted name (`"Cue ball"`) may be any text.

3.7 Numbers. A number keeps its text, and the checker reads it as an exact decimal. Its value scaled to SI shall be in
the finite range of binary64 (E107).

## 4. Grammar

4.1 The productions are in `simulation/language/tables/grammar.ebnf`, reproduced in
`docs/language/reference/grammar.md`.

4.2 A scene file is a header and statements. A part file is `part STRING` and statements.

4.3 The header is `scene STRING` with an optional block of annotations: `description`, `follow`, `view`, `show`,
`strobe`, `scale`, `stacked`, `steps`, `saved`, `no_evidence`. An annotation makes no Scene call.

## 5. Statements

Each subsection gives the syntax, the semantics, the constraints and an example.

### 5.1 tier

Syntax: `tier ( INTEGER | LABEL )`.
Semantics: states the tier of physics that the program stands on (`physics/tiers.py`).
Constraints: at most one tier line (E602). The tier shall exist (E501). Each construct shall need a tier at or below
the stated tier (E502). A program with no tier line takes the tier that its constructs need.
Example: `tier 13b`.

### 5.2 let

Syntax: `let NAME = expr`.
Semantics: names a value. The order of lets has no meaning.
Constraints: a name is declared once (E301). The lets shall form no cycle (E310).
Example: `let g0 = surface_pull(earth)`.

### 5.3 param

Syntax: `param NAME = expr in [expr, expr] [as STRING]`.
Semantics: names a value with a range. The sandbox shows a param as a control over its range. A part's params are its
arguments.
Constraints: the value and the ends shall have one type (E409). The value shall lie in the range, ends included
(E731).
Example: `param elevation = 45 deg in [10 deg, 80 deg]`.

### 5.4 include

Syntax: `include NAME [with NAME = expr {, NAME = expr}]`.
Semantics: puts the statements of the part `NAME.scene` in the program. The compiler reads the part from the folder
of the program, then from `worlds/parts/`. Each binding sets the value of one param of the part.
Constraints: the part shall exist (E701). Its SHA-256 hash shall equal the entry in `worlds/scene.lock` (E702, E705).
A binding shall name a param of the part (E704) and lie in its range (E731). A part shall hold no `scene`, `tier`,
`stop` or `include` (E202), so the include graph has depth one.
Example: `include launch with elevation = 30 deg`.

### 5.5 bend

Syntax: `bend ASSUMPTION phrase`.
Semantics: replaces an assumption of our universe with another value (an alternate universe).
Constraints: the assumption shall be bendable (E503). The value shall have the form that the assumption takes (E504).
Example: `bend A0.17 backward`.

### 5.6 model error

Syntax: `model error STRING expr by STRING from STRING`.
Semantics: states the error of a truncated model: its label, its size, its basis (`first omitted term`, `sourced
estimate` or `fit residual`) and its source. An `evidence` combines it with the measured σ.
Constraints: the basis shall be one of the three (E417). A label is stated once (E610).
Example: `model error "the step" 0.01 s by "first omitted term" from "Hairer"`.

### 5.7 laws

Syntax: `laws NAME {NAME}`.
Semantics: lists the laws whose verdicts the run reports.
Constraints: each name shall be a law of the laws table (E413).

### 5.8 watch

Syntax: `watch [NAME:] target reading condition`, where the condition is `reaches expr`, `meets target [on NAME]`,
`max` or `min`.
Semantics: an event that the run detects at each step. The label names the event for `stop when` and for `at`.
Constraints: the target of `reaches` shall have the type of the reading (E401). A label is declared once (E301).
Example: `watch landing: Ball.y reaches 0.0 m`.

### 5.9 stop

Syntax: `stop at expr` or `stop when NAME`.
Semantics: ends the run at a time, or when a watch fires.
Constraints: a scene file shall have exactly one stop (E603, E604). `stop at` takes a time. `stop when` takes a
watch (E306: a slot takes a name of the wrong kind). A part has no stop (E202).
Example: `stop when landing`.

### 5.10 ask

Syntax: `ask [NAME =] expr [as STRING] [with NAME (on | off)]`.
Semantics: a value read from the record of the run after the run. `at` samples a reading at a time or an event;
`at each EVENT` gives one value for each occurrence; `max` and `min` give the extremes. A variant runs the program
again with one switch changed.
Constraints: a moment after `at` shall be a time or an event (E407). A question that the run cannot answer is E802.
Example: `ask speed = Ball.v.y at landing`.

### 5.11 evidence

Syntax: `evidence STRING : expr against dataset KEY STRING [with model STRING]`.
Semantics: sets a prediction beside a dataset record. The verdict is the separation in standard uncertainties:
3σ or less agrees, 5σ or more disagrees. A model error named by `with model` is combined with σ in quadrature.
Constraints: the prediction and the record shall have one dimension (E409). The record shall exist (E711, E712). A
measurement with no σ cannot enter a scene as a value (E713).

### 5.12 compare

Syntax: `compare expr with expr [as STRING]`.
Semantics: compares two computed values. The verdict is proven: the ranges overlap (agree) or do not (disagree).
Constraints: both sides shall have one type (E409).

### 5.13 film, shot, caption, still

Syntax: see `docs/language/reference/grammar.md`.
Semantics: presentation only. They make no Scene call. `world.py render` draws the film.
Constraints: at most one `film` (E611). A shot's `from` is before its `to` (E428). Each shot starts at or after the
end of the shot before it (E429). Rates, sizes and seconds are above zero (E430). A caption or a still is in the film
(E431).

### 5.14 construct

Syntax: `NAME phrase [block]`. The forms of each construct are in the construct table.
Semantics: the Scene calls of the construct table, in six phases: 1 the axes, 2 the settings, 3 the bodies, 4 the
links, 5 the forces and the watches, 6 the stop.
Constraints: the phrase shall match a form of the row (E220, E221). Each slot value shall have the slot's type
(E401). A setting marked once is stated once (E606). A required slot shall have a value (E605). A property is stated once in its block (E607). A construct
marked `built = false` is refused (E224).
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
Constraints: `theory adaptive` needs `precision` (E447). A special or adaptive world holds free particles in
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

6.1 A quantity is a number with a unit: `20 m`, `9.8 m/s^2`. A unit takes at most one slash (E214). A reciprocal unit
follows a number: `0.1 1/s` (E215). The units are in `docs/language/reference/units.md`.

6.2 A range is written `V +- R` (a radius), `V (quoted)` (half a unit of the last digit), `V (exactly)` (no width) or
`(LOW to HIGH) UNIT`. A low end above the high end is refused (E427).

6.3 A type is a quantity type Q(D, k), with D a dimension and k an angle exponent, a vector type V(n, D, k), a count,
a switch, a word, a text, or a reference. An angle is a kind of its own: `rad`, `rad/s` and `1/s` are three types.

6.4 The operations: `+` and `-` take one type (E409); `*` and `/` multiply dimensions; `^` takes an integer exponent
(E217). A vector has one type for all components (E403). The scene has one axis count (E419, E420).

6.5 A function call is typed against its signature (`docs/language/reference/functions.md`).

6.6 A dataset record `dataset KEY "label"` enters a value slot as its 3σ range.

6.7 A slot that the program leaves unstated takes its default from the construct table. Each default cites its
assumption, and `world.py lint` reports it.

## 7. Stages

7.1 The compiler runs six stages: lex, parse, link, check, lower, run. Lint is a separate stage. The input and the
output of each stage are in `docs/language/stages.md`.

7.2 The checker reports every error of the program, sorted by span, up to fifty. After a syntax error, the parser
continues at the next line.

7.3 Exit status of each command: 0 done; 1 an error in a program; 2 the compiler failed (E901) or the command line is
wrong.

## 8. Errors

8.1 Each error prints as `FILE:LINE:FIRST-LAST: error CODE: message.` and a `help:` line. Each code belongs to one
phase: lexical (E1xx), syntax (E2xx), names (E3xx), types (E4xx), tiers (E5xx), counts (E6xx), parts and params
(E70x, E731), records (E71x), run (E8xx), compiler (E9xx).

8.2 The codes are in `simulation/language/tables/codes.toml` and in `docs/language/reference/errors.md`.
