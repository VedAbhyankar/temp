# The scene language: specification

This document is the standard of the language. Each rule has a number. Each refusal of the compiler names the rule
that the program breaks: `error E451: ... (rule 6.3.3)`. The design review (`docs/language/design_review.md`) gives the
audit of the constructs and the decisions behind this standard.

## 1. Scope

1.1 A program describes one world. The world is a **system** of degrees of freedom, an **action** on that system,
**initial data**, **observations** and a **presentation**, in a **theory** of physics, with optional **bends** of that
theory.

1.2 The compiler checks the program and translates it to the action IR (`simulation/language/action.py`) and to the
calls of the Scene (`simulation/scene.py`). The compiler computes no physics. The engine computes the physics.

1.2a Two layers (`docs/project/GOAL.md`). The **laws** of a world (its terms, rule 6.3) with its systems and initial
data are the default path: the general solver computes the world from them. The **granular layer** (a named kind of
the classes ensemble and apparatus, a `body` moved by `force` rows, `theory newtonian`, `special` or `adaptive`, a
part of `worlds/parts/ideal/`) is a choice that the program states explicitly. Each such choice states the limit that
it takes and its model error (rule 7.4). The compiler never chooses a construct or a theory in place of the laws.

1.3 There is one language. A program states no version. The compiler refuses a word that is not a word of the
language (rule A.3).

1.4 Normative tables. The tables in `simulation/language/tables/` are part of this standard: the lexicon
(`lexicon.toml`), the grammar (`grammar.ebnf`), the units, the functions, the readings, the kinds
(`constructs/*.toml`), the spelling (`spelling.toml`) and the error codes (`codes.toml`). A script makes the reference
pages in `docs/language/reference/` from these tables.

1.5 If this document and another document differ, this document applies.

## 2. Terms and notation

2.1 *Program*: a UTF-8 text file with the extension `.scene`. *Scene file*: a program that starts with `scene`. *Part
file*: a program that starts with `part`.

2.2 *Statement*: one line of a program, with the lines of its block. *Line*: a statement inside a block.

2.3 *Kind*: a row of the kind table (`constructs/*.toml`). A kind has a word, forms, typed slots, a phase and a
translation. *Slot*: a typed value that a kind takes.

2.4 *Range*: an interval [low, high] of binary64 numbers that holds the true value. A range is *proven* when the
arithmetic of the run proves it, and *estimated* when a bound of the engine is an estimate.

2.5 The grammar uses EBNF (ISO/IEC 14977). `{ x }` is zero or more x. `[ x ]` is an optional x. `|` separates
alternatives. A word in double quotes is a keyword. A word in single quotes is a NAME with that text.

2.6 "Must" states a requirement. The compiler refuses a program that does not meet a requirement, with the error code
in parentheses after the requirement. Each code is in `docs/language/reference/errors.md`.

2.7 In a typing rule, `Γ ⊢ e : τ` means "in the declarations Γ, the expression e has the type τ". A rule has its
premises above a line and its conclusion below it. Where the rule is short, it is written on one line:
`premises ⟹ conclusion`.

## 3. Lexical structure

3.1 Characters. Outside strings and comments, a program must hold only printable ASCII, the space and the line end
(E102). A line ends at LF. The lexer reads CR LF as LF.

3.2 Comments. A comment starts at `#` and ends at the end of the line.

3.3 Indentation. A tab outside a string or a comment is not permitted (E103). A line with more indentation than the
line before it opens a block. A block has one indentation (E104).

3.4 Lines. A statement is one line. A bracket must close on its line (E210).

3.5 Tokens. The lexer takes the longest match. The token classes are in `lexicon.toml`. A letter must not touch a
number (E106). A tier label (`13b`) is the exception.

3.6 Keywords. The keywords are reserved. A bare name must not be a keyword or a function (E302, E304). A unit's symbol
is a unit only where a unit stands: after a number, a vector or a unit. Elsewhere it is a name. The word `still` is a keyword only as the start of the
film's `still at T`; elsewhere it is a name (`coordinate still`, `body still`). So a system (a body,
a coordinate, a field) and a term may take a unit's symbol as its name (`body A`, `coordinate c`), and `2 A` stays two
amperes; after a unit, `/ s` extends the unit (`3 m / s`), so divide by a name `s` with `(3 m) / s`. A let, a param, a
watch's label and an ask's name must not be a unit's symbol (E303): these are bare values that a line writes beside
quantities, where `9.8 m / g` would read as metres per gram.
A quoted name (`"Cue ball"`) can be any text.

3.7 Numbers. A number keeps its text. The checker reads it as an exact decimal. Its value in SI units must be in the
finite range of binary64 (E107).

3.8 Strings. A string closes on its line (E108). The escapes are `\"` and `\\` (E105).

## 4. Grammar

4.1 The productions are in `simulation/language/tables/grammar.ebnf`. The core statements are:

```ebnf
program      = ( "scene" STRING | "part" STRING ) NEWLINE [ annotations ] { statement } ;
statement    = structure | system | term | setting | theory | observation | presentation ;

structure    = "tier" ( INTEGER | LABEL ) | "let" NAME "=" expr
             | "param" NAME "=" expr "in" "[" expr "," expr "]" [ "as" STRING ]
             | "include" NAME [ "with" NAME "=" expr { "," NAME "=" expr } ] ;

system       = KIND name NEWLINE [ data ] ;                      (* a declaration, rule 6.2 *)
data         = INDENT line { line } DEDENT ;
line         = WORD ( value | "=" expr ) NEWLINE [ data ] ;    (* rule 6.4 *)
value        = { item } ;

term         = ( "kinetic" | "interaction" | "potential" | "hamiltonian" ) NAME "=" expr NEWLINE
             | "dissipation" NAME "=" expr NEWLINE [ INDENT "into" NAME NEWLINE DEDENT ]
             | "constraint" NAME expr ( "=" | "at_most" | "at_least" ) expr NEWLINE ;

setting      = SETTING value NEWLINE ;                         (* axes, step, planet, integrator, ... *)
theory       = "theory" WORD NEWLINE [ data ] | "bend" ASSUMPTION value NEWLINE
             | "model" 'error' STRING expr "by" STRING "from" STRING NEWLINE | "laws" NAME { NAME } NEWLINE ;

observation  = watch | stop | ask | evidence | compare ;
presentation = film | shot | caption | still ;
```

4.2 KIND, WORD and SETTING are NAMEs. The kind table decides the class of a NAME: a kind with `declares` or with a
`<name>` slot first is a KIND; a kind with `once = true` is a SETTING; the six term words are the TERMs. The parser
reads each as `NAME phrase [block]` (production `construct` of `grammar.ebnf`), and the checker applies the
production of its class (E220, E221, E222).

4.3 A scene file starts with its header (E201). A part file holds no `scene`, `tier`, `stop` or `include` (E202). The
header's block holds the annotations: `description`, `follow`, `view`, `show`, `strobe`, `scale`, `stacked`, `steps`,
`saved`, `no_evidence`. An annotation makes no call.

4.4 Syntax. A phrase that the grammar does not derive is refused at its first token (E200). A watch's label is
followed by a colon (E203). An evidence line has its `against dataset` (E204). Two values do not stand in a row
(E216). An exponent is a number or a fraction of numbers in parentheses, each with an
optional minus: `^ 3`, `^ -1.5`, `^ (3/2)` (E217). A unit follows a number or a vector (E218). A unit has at most one
slash (E214). A reciprocal unit follows a number: `0.1 1/s` (E215). After a syntax error the parser continues at the
next line.

4.4a A fraction numeral. A unit closes the fraction of two numbers written before it: `1 / 6 s` is one sixth of a
second, (1/6) s, and `3 * 1 / 6 s` is 3 × (1/6) s. The numerator is a number with no unit that begins the product or
follows `*`; the divisor is the number that carries the unit. A number that follows `/` divides what stands before it,
so `0.65 m / 65 / 143 m/s` is (0.65 m / 65) / (143 m/s). The reciprocal of a quantity is written with a parenthesis,
`1 / (6 s)`, or with a reciprocal unit, `0.1 1/s`. The rule follows the written practice of a quantity (a step of
`1/6 s`, a sixth of a second): a unit names what the number before it counts, and the number before it is the
fraction. The parser reads `a / b u` as `a / b` times one `u`, and prints it back as written.

## 5. Types and dimensions

5.1 The dimension algebra. A dimension is a vector d ∈ ℤ⁷ × ℤ: the exponents of the seven SI base units (m, kg, s, A,
K, mol, cd), then the exponent of the angle. The operations are: d₁ · d₂ = d₁ + d₂ (the product), d₁ / d₂ = d₁ − d₂,
and dⁿ = n d for an integer n. The dimension of a pure number is 0. Two dimensions are equal when each exponent is
equal. The angle is its own base: `rad`, `rad/s` and `1/s` are three dimensions.

5.2 The types. τ ::= Q(d) | V(n, d) | count | switch | word(W) | text | ref(K) | expr(Γ). Q(d) is a quantity of
dimension d. V(n, d) is a vector of n components of one dimension d. word(W) is one word of the set W. ref(K) is the
name of a declaration of the kind K. expr(Γ) is an expression over the names Γ, typed when it is used (rule 6.3).

5.3 The typing rules of expressions.

- T-Num: a NUMBER u with the unit u of dimension d ⟹ `Γ ⊢ NUMBER u : Q(d)`. A NUMBER with no unit has Q(0).
- T-Name: `x : τ ∈ Γ` ⟹ `Γ ⊢ x : τ`. A name that Γ does not hold is refused (E305).
- T-Add: `Γ ⊢ a : Q(d)`, `Γ ⊢ b : Q(d)` ⟹ `Γ ⊢ a ± b : Q(d)`. Different dimensions are refused (E409).
- T-Mul: `Γ ⊢ a : Q(d₁)`, `Γ ⊢ b : Q(d₂)` ⟹ `Γ ⊢ a * b : Q(d₁ + d₂)` and `Γ ⊢ a / b : Q(d₁ − d₂)`.
- T-Pow: `Γ ⊢ a : Q(d)`, r = p/q an exact constant of rule 4.4 and r d whole ⟹ `Γ ⊢ a ^ r : Q(r d)` (E217). A power
  whose dimension r d is not whole has no unit and is refused (E406): an area to 3/2 is a volume, a length to 3/2 is
  nothing. Where r is no integer, a must be at or above 0, and a value that may be below 0 is refused (E406). The
  exponent is exact: `1.5` and `(3/2)` are one exponent.
- T-Vec: `Γ ⊢ cᵢ : Q(d)` for i = 1 … n ⟹ `Γ ⊢ (c₁, …, cₙ) : V(n, d)`. Components of different dimensions are refused
  (E403). A scalar times a vector is a vector. A product of two vectors has no single meaning (E404); use `dot` or
  `cross`.
- T-Call: f has the signature (τ₁, …, τₖ) → τ in `functions.toml`, `Γ ⊢ aᵢ : τᵢ` ⟹ `Γ ⊢ f(a₁, …, aₖ) : τ`. A wrong
  argument type (E405), a wrong count (E425) or an unknown argument name (E426) is refused.
- T-Read: x declares a system of kind K, and the reading r of K has the type τ in `readings.toml` ⟹
  `Γ ⊢ x.r : τ`. A member that K does not have is refused (E307). An axis that the scene does not have is refused
  (E308). A reading is known after the run only (E309).

5.4 Inference. The checker infers the type of each expression bottom up by rule 5.3. It does not need a declared type
for a `let`. The lets must not make a cycle (E310). The engine's own arithmetic (`physics.units`) gives the result of
each operation; a refusal of the engine is E406.

5.5 Slots. A slot value must have the type of the slot (E401). A radius must have the dimension of its value (E402).
Two vectors must have the same count of components (E410). A count is a whole number (E412). A word is one of its set
(E413). A switch is `on` or `off` (E418). All vectors of a scene have its axis count (E419, E420).

5.6 Ranges. A value can carry its range: `V +- R`, `V (quoted)`, `V (exactly)` or `(LOW to HIGH) UNIT`. The low end
must not be above the high end (E427). A value must lie in its own range (E424). A dataset record `dataset KEY
"label"` enters a value slot as its 3σ range (rule 6.6.4).

5.7 The range of exp. e^x is positive for each x. For x <= -745 it is below 2^-1074 (about 4.9e-324), the smallest
binary64 number above 0, so the run gives the range [0, 2^-1074] and does not refuse it. A range of x that reaches
below -700 takes the ends of e^x, which rises with x. An x above 700 is refused: e^x leaves binary64 (A9.5). Thus a
softened contact, `soft * log(1 + exp(x / soft))`, is written for any depth below the surface's far side.

## 6. Core constructs

Each subsection gives the syntax, the typing rule, the static checks and the translation into the action IR.

### 6.1 Program structure

6.1.1 `tier T`. The tier of physics that the program stands on (`physics/tiers.py`). At most one tier line (E602). The
tier must exist (E501). Each kind and each word that the program uses must be at or below the tier (E502). With no
tier line, the program takes the tier that its kinds need. Translation: none; the tier selects the laws of the run.

6.1.2 `let NAME = expr`. Names a value. Typing: the name takes the inferred type of the expression (rule 5.4). A
program declares a name once (E301). The order of lets has no meaning. Translation: the value is substituted where the
name is used.

6.1.3 `param NAME = expr in [low, high] [as STRING]`. A let with a range. The value and the ends must have one type
(E409). The value must lie in the range, ends included (E731). The sandbox shows a param as a control. A part's params
are its arguments.

6.1.4 `include PART [with NAME = expr, ...]`. Puts the statements of `PART.scene` in the program. The compiler reads the
part from the folder of the program, then from `worlds/parts/`, then from `worlds/parts/ideal/`. The part must exist
(E701). Its SHA-256 hash must equal its entry in `worlds/scene.lock` (E702, E705). The parts must not include one
another (E703). A binding must name a param of the part (E704) and lie in its range (E731).

6.1.5 Names. A declaration names one system, one term, one watch or one let. A name is declared once (E301). A slot of
type ref(K) takes the name of a declaration of kind K (E306).

### 6.2 The system

6.2.1 Syntax: `KIND name` and a block of lines (rule 6.4). A declaration adds one system of degrees of freedom to the
world. Its kind gives its state.

6.2.2 The kinds of degrees of freedom. Each kind is in one class:

| Class | Kinds | State (configuration and its rate) |
|---|---|---|
| point | `body` without a shape, `rocket` | r ∈ V(n, m), ṙ ∈ V(n, m/s) |
| rigid body | `body` with a `shape`, `static`, `body_in_space` | r, ṙ, and an orientation with its angular velocity |
| generalized coordinate | `coordinate` | q ∈ Q(d), q̇ ∈ Q(d/s) (E449) |
| fixed point | `anchor`, `magnet`, `monopole` | none: the place is given for all t |
| field on a domain | `wave_function` (a line), `wave_function_2d` (a plane), `field_grid`, `dye_grid`, `flow`, `string` | the field's values on the grid of the domain |
| ensemble | `gas`, `brownian_grains`, `spin_lattice`, `kac_ring`, `urns`, `einstein_solids`, `lattice_wire` | the members' states |
| apparatus | `optical_table`, `wave_bench` and the kinds that they hold | none: a model that the engine evaluates |

6.2.2a One word for a point. `body` is the one word for a point and for a rigid body, and `anchor` the one word for a
fixed point. The parser gives each the row key that its world and its lines select (tables/spelling.toml, `[[context]]`;
the first test that holds gives the key):

| Word | Test | Key | The limit that the key takes |
|---|---|---|---|
| `body` | the phrase has `on BENCH` | `wake_charge` | a charge on a given straight path in a medium (one way, A11.87) |
| `body` | a `motion` or `path` line | `moving_charge` | a charge on a given path: it sources the field, and the field does not move it (one way, A11.43) |
| `body` | a `sources off` line | `test_charge` | a charge that the field moves and that sources nothing (one way, A13.31) |
| `body` | a world of laws: a term, a constraint, a coordinate, an uncharged anchor, `theory`, `subsystem`, `idealization`, `frame turning` or a line `place =` | `particle` | none: a point of the action (the general path, rule 1.2a) |
| `body` | else | `body` | a point or a rigid body moved by the Scene's forces and fields (the granular layer) |
| `anchor` | a `charge` line | `point_charge` | a fixed charge that sources the static field |
| `anchor` | else | `anchor` | a fixed point of the action |

Thus the five old words for a charged point (`test_charge`, `point_charge`, `moving_charge`, `wake_charge` and the
`charge` line of a body) are one word, `body` or `anchor`, with a `charge` line. A one-way coupling is a line of the
body that names its limit (GOAL.md, principle 3). A key written in a program is refused (E226).

6.2.3 The kind table. Each kind has a signature in `constructs/*.toml`: its forms, its slots with their types, the
property lines of its block, its phase and its translation (the Scene calls with their arguments). The reference
(`docs/language/reference/constructs.md`) prints each signature. The phrase must match a form of the kind (E220). The
kind must exist (E221). A line must be a slot or a property of the kind (E222). A word slot takes one identifier
(E225). A kind with `built = false` is refused (E224). A required slot must have a value (E605); an optional slot takes
its default from the table, and each default cites its assumption. A setting is stated once (E606). A block states a
line once (E607). A body cannot have two slots that state one thing two ways, such as `acceleration` and `mass`
(E423).

6.2.3a A prescribed place needs no mass. A `particle` whose place is a line `place = (… t …)` that names no coordinate
and no other body moves on its given path: its mass enters nothing that the run solves for, so the mass is not
required (`body Ship` with `place = (3 m/s * t, 0 m)` alone). With no mass stated it has the mass 0 kg: no kinetic
term, no pull on the other particles and no pull on it. A `place =` that names a coordinate or a body moves with the
system, and its mass enters the kinetic energy, so the mass is required there (E605).

6.2.3b A name is one name, quoted or bare (S2). A line of an action world reaches a body named with a space by its
quoted name: `body "The ball"` is read by `watch far: "The ball".x reaches 0.1 m`.

6.2.4 One vocabulary. A word of the language has one meaning and one dimension in each kind:

| Word | Meaning | Type |
|---|---|---|
| `place` | the place of a point at t = 0; with `=`, its place for all t (rule 6.4.2) | V(n, m) |
| `velocity` | the velocity at t = 0 | V(n, m/s) |
| `acceleration` | a prescribed acceleration, a force per unit mass (rule 6.4.4) | V(n, m/s²) |
| `mass` | the inertial mass | Q(kg) |
| `charge` | the electric charge | Q(C) |
| `angle`, `angular_velocity` | the orientation of a rigid body at t = 0, and its rate | Q(rad), Q(rad/s) |
| `angular_frequency` | ω of an oscillation | Q(1/s) |
| `centre` | the centre of an extended shape | V(n, m) |
| `radius` | the radius of a shape | Q(m) |
| `start`, `rate` | the value of a coordinate at t = 0, and its rate | Q(d), Q(d/s) |
| `first`, `second` | the two systems that a link joins | ref |

A key of the engine that is not a word of the language is refused (rule A.3).

6.2.5 Translation. A point, a rigid body and a coordinate become a coordinate block of the action IR with its kinetic
term: T = ½ m |ṙ|² for a point, T = ½ m |ṙ|² + ½ ω·Iω for a rigid body. A body with no mass and an `acceleration` a
becomes a point with the term L = ½ |ṙ|² + a·r per unit mass. A field, an ensemble and an apparatus become a
non-variational part of the IR, labelled with the name of its engine model; the Scene call of its kind steps it.

### 6.3 The action: terms

6.3.1 Syntax: `TERM NAME = expr`, where TERM is `kinetic`, `interaction`, `potential`, `hamiltonian` or
`dissipation`, and `constraint NAME left REL right`, where REL is `=`, `at_most` or `at_least`. The `=` of a term
defines the term for all t.

6.3.2 `potential NAME = V`. Typing: Γ ⊢ V : Q(kg m²/s²), an energy (E441). V is a function of the places, the
coordinates and t, not of a velocity (E442). Translation: the term −V of L.

6.3.3 `kinetic NAME = T` and `interaction NAME = L`. Typing: an energy (E441). The checker computes the degree k of
the expression in the velocities: a velocity has degree 1; a place, a coordinate, t and a constant have degree 0; a
product adds the degrees; a sum needs equal degrees; `dot` adds, `norm` keeps. A term of degree 2 is `kinetic`. A term
with a velocity and another degree, or with no single degree, is `interaction` (Goldstein's velocity-dependent
potential with its sign changed, such as q A·v). A term of degree 0 is a `potential`. A term written with another word
is refused (E451). Thus each term has one way to be written. Translation: the term +T or +L of L.

6.3.4 `constraint NAME left REL right`. Typing: both sides have one type (E409); each side is a function of the places,
the coordinates and t (E442). `=` is a holonomic equality g = left − right = 0. `at_most` and `at_least` are
unilateral constraints g ≥ 0. The particle must start on its constraint (E444). Translation: a coordinate that a rule
gives eliminates the constraint; else a Lagrange multiplier holds it (E445 where neither applies).

6.3.5 `dissipation NAME = R` with an optional line `into NAME`. Typing: R is a power, Q(kg m²/s³) (E441). Translation:
a Rayleigh function, a non-variational part: the force −∂R/∂q̇ acts, and the power q̇·∂R/∂q̇ goes to the subsystem
that `into` names (E440), or to the surroundings. The run checks P ≥ 0 at each step (A19.8).

6.3.6 `hamiltonian NAME = H`. Typing: an energy (E441); `p(q)` is the momentum conjugate to the coordinate q, of
dimension Q(J s / d) (E440). H is quadratic in the momenta with ∂²H/∂p² positive definite (A10.4); the build checks
this at the start (E801). Translation: L = p·q̇ − H at q̇ = ∂H/∂p (the Legendre transform, A10.5).

6.3.7 An interaction between two systems is a term whose expression reads both. It has no word of its own: it is a
`potential` or an `interaction` by rule 6.3.3. A name in an expression must be a particle, an anchor, a coordinate, a
let or a function (E440). An expression holds no sample, no record and no reading other than the place, the components
and `v` (E447). A negative mass is refused unless A2.2 is bent (E446).

6.3.8 The action. The Lagrangian of the world is L = Σ T + Σ L_int − Σ V over its systems and terms, with the planet's
pull and the gravitation of the settings as potential terms. `gravity g` adds −m g·x for each body with a mass
(A2.14). A world of laws holds the settings `axes`, `step`, `start`, `planet`, `gravity`, `gravitation`,
`speed_of_light` and `frame turning`; any other construct, and the lines of `planet`, would be left out of the run, so
each is refused (E452). The equations of motion are the Euler-Lagrange equations
of L with the constraints and the Rayleigh forces (`physics.analytical.lagrangian`).

6.3.9 A corner at rest. `norm(a)`, `distance(a, b)`, `sqrt` and a power r of rule 5.3 have derivatives that need
care where their argument is 0, as a body at rest under a drag does:

- `norm` and `distance` at a vector of exactly 0 have the value 0 and, of their subgradients (the vectors of length
  at most 1), the least one, 0, with no further derivative;
- `sqrt` and a power r at exactly 0, where the argument's first derivative is also 0 (a least value of its argument,
  as `dot(v, v)` at v = 0), have every derivative 0;
- a power r >= 1 where the argument moves through 0 takes d u^r = r u^(r-1) du; with r < 1 the slope has no bound and
  the run is refused (E801);
- where the proven range of a vector may hold 0 without being 0, the slope of its norm along a change dv lies in
  [-|dv|, |dv|].

So a dissipation `dot(B.v, B.v) ^ (3/2)` or `norm(B.v) ^ 3` starts from rest, and gives the force its law gives there,
0. The emitted step (`run --backend emitted-c`) does not yet hold these corners; the reference engine does.

6.3.10 Gravitational mass. A particle's line `gravitational_mass m_g` is the mass gravitation acts on: the planet's
pull (−G M m_g / |x|), `gravity` (−m_g g·x) and `gravitation on` (−G m_g m_g′ / r) read it, and the kinetic term
reads `mass`. Without the line m_g is the mass. A value apart from the mass is refused (E453) unless the program bends
A5.48; post-Newtonian stepping refuses it. A body with the line is a particle of the action (rule 1.2a).

### 6.4 Initial data

6.4.1 `WORD value`. The line gives the value of the slot at t = 0, or a constant of the system. Typing: the type of the
slot (E401).

6.4.2 `WORD = expr`. The line defines the slot for all t. `place = r(q, t)` gives the place of a particle as a function
of the coordinates and t: a holonomic constraint, eliminated (A10.1). Typing: Γ ⊢ r : V(n, m), with no velocity
(E442). A particle has `place` at t = 0 or `place =`, one of them (E443).

6.4.3 A coordinate has `start` and `rate`; the rate is in the unit of the start per second (E449).

6.4.4 Laws and prescribed motion. A world states the laws of its bodies: a mass in the planet's gravitation
(`planet earth`), a force, a field, a term. This is the default of a world that models nature (`BALL_DROP`). A world can
also prescribe a motion, and the solver path takes it as a general row, labelled as prescribed in the action IR:

| Row | What it prescribes | On the solver path |
|---|---|---|
| `acceleration V` of a body with no mass, and `accelerate BODY by V from T` | an acceleration | a prescribed force per unit mass, the term a·r of L = ½ \|ṙ\|² + a·r (rule 6.2.5) |
| `place = r(q, t)` of a body | a place for all t | a rheonomic constraint, eliminated (A10.1) |
| `path` and `curve` | a place and a velocity for all t | a driven coordinate: the body has no degree of freedom |
| `motion` or `path` of a charged body | the path of a source | a driven source (a one-way limit, rule 6.2.2a) |

A prescribed acceleration takes the limit A0.14: nothing about the body derives it. Its twin with the law shows the
difference (`worlds/tier1/BALL_DROP_PRESCRIBED.scene` beside `worlds/tier0/BALL_DROP.scene`: 2.019 s against
2.0185 s). A prescribed row and a mass on one body are refused (E423).

6.4.5 Any start. The initial data are any state at the start t₀ = 0: places, velocities, the coordinates and their
rates, the fields of a field kind. A world can thus start in the middle of a motion. The solver steps the world from
that state; it does not ask how the state came to be.

6.4.6 Chained runs (built 2026-12-27, simulation/language/handover.py). A world may start from the state of another
world at a moment of its run: the ramp of folio 116v hands its ball to the flight from the table
(`worlds/book/GALILEO_116V_RAMP.scene` and `GALILEO_116V_FLIGHT.scene`).

```
start from GALILEO_116V_RAMP at leave        # a watch of that world; or a time, `at 0.8 s`; or `at end`
```

- Syntax: `start from NAME at MOMENT`, a line at the margin stated once (E606). NAME is a scene file, read from the
  folder of the program (`NAME.scene`, or a path). MOMENT is a time, a watch of that world (its first occurrence,
  `LABEL[k]` for the k-th) or `end`, the stop of its run.
- Meaning: each body of this world that has the name of a body of that world, and states neither `place` nor
  `velocity`, takes that body's place and velocity at the moment; each coordinate of the same name that states neither
  `start` nor `rate` takes its value and rate. A body that states its own start keeps it. A body of that world that this
  world does not name is left behind. The clock of this world starts at t₀ = 0 at that moment (rule 6.4.5): a time in
  this world is a time after the hand-over, and the form's header records the world and the moment handed from.
- How: the other world is checked and run with one `ask` added for each handed value (`Ball.x at MOMENT`,
  `Ball.v.x at MOMENT`, `along at MOMENT`, `along.v at MOMENT`, rules 6.6.3, 6.6.3a and 6.6.3b), and each answer is
  written into this world as the start its body or coordinate leaves out, with its ends (rule 5.6). The `start from`
  line becomes a comment; an error the later stages report is mapped back to the line the author wrote, and an error
  on a written start to the `start from` line.
- Ranges: the handed state carries the ranges of rule 6.6.3 (a body of the Scene) or 6.6.3a (an action world), and
  the label of each answer of this world is `estimated` where any handed value is. The moment of a watch is its
  window; the state is the hull over the window (rule 6.6.3b). An action world takes the start's nominal value: its
  integrator holds binary64 states, so the handed range is recorded in the program and not carried through the run.
- The other world is not pinned in `worlds/scene.lock` (decision of 2026-12-27): it is a program, not a part, and is
  run afresh at each hand-over, so a change to it is a change to this world's start, which the record shows.
- Refusals: two `start from` lines (E606), a file that is not found (E701), a chain that returns to itself (E703), a
  moment past that world's stop, a watch that never fires, a world that does not run, or no body or coordinate to hand
  (E802), a count of axes that differs (E403), and a body named here with no start of its own and none handed (E605).
  The two worlds may differ in their theory and their bends; each is run under its own.

### 6.5 Theory and bends

6.5.1 `theory newtonian | special | adaptive`, with the line `precision expr` (E448 where `adaptive` has none). The
theory gives the kinetic term and the principles of the run. Under `adaptive`, each particle starts in the cheapest
theory whose domain holds its start; the run moves it along the edges of the tree of theories where the margin falls to
1. A turning frame needs its rate, and a latitude on a planet's ground in three axes (E450).

6.5.2 `bend ASSUMPTION value`. Replaces an assumption of our universe with another value (an alternate universe). The
assumption must be bendable (E503). The value must have the form that the assumption takes (E504). Translation: the
Scene call `bend(assumption_id, value)`; the action IR labels the bent term.

6.5.3 `model error STRING expr by STRING from STRING`. The error of a truncated model: its label, its size, its basis
(`first omitted term`, `sourced estimate` or `fit residual`, E417) and its source. A label is stated once (E610).

6.5.4 `laws NAME {NAME}`. The laws whose verdicts the run reports; each a law of the laws table (E413).

### 6.6 Observations

6.6.1 `watch [LABEL:] target reading condition`. An event that the run detects at each step: `reaches expr`, `meets
target [on NAME]`, `max` or `min`. The target of `reaches` has the type of the reading (E401). A label is declared
once (E301).

6.6.2 `stop at expr` or `stop when LABEL`. A scene file has exactly one stop (E603, E604). `stop at` takes a time;
`stop when` takes a watch (E306).

6.6.3 `ask [NAME =] expr [as STRING] [with NAME (on | off)]`. A value that the run reads from its record. A moment
after `at` is a time or an event (E407). `at each` stands at the top of an ask (E408). A switch must be a switch
(E414). A question that the run cannot answer is E802.

6.6.3a A reading of an action world at a moment. A particle of an action world is read like a body: `Ball.x at 2 s`,
`Ball.v.x at 2 s`, and `Ball at 2 s` (its place, the vector of the scene's axes; also a body's). A coordinate is read
by its name, `along at 2 s`, and its rate by `along.v at 2 s`. The system's record holds its state at the end of every
step; between two ends the state is Hermite's quintic, which matches q, q̇ and q̈ at both ends (the interpolant of the
action watches, A10.14), and the reading's range is its gap from the cubic, which matches q and q̇ alone. At a step's
end the range has no width. The label is `estimated`: the integrator's own error is not in the range, and the step is
chosen so that it does not reach the reading's figures. A particle's acceleration is not read at a moment (E802).

6.6.3b A moment read from the run. A moment after `at` may be an expression in parentheses over the run's readings
that is a time: `Ball.x at (first.time * 3)`, the place at three times the first beat. The run answers the moment
first, then the reading at it; the reading's range is the hull of the readings at the moment's two ends and at its
value, and the label is `estimated` where the moment's is. A moment that is no time is E802.

6.6.4 `evidence STRING : expr against dataset KEY STRING [with model STRING]`. A prediction beside a measured record.
The verdict is the separation in standard uncertainties: 3σ or less agrees, 5σ or more disagrees. The prediction and
the record have one dimension (E415). The dataset and the measurement must exist (E711, E712, E715). A measurement with
no σ (E713) or an upper limit (E714) is not a value.

6.6.5 `compare expr with expr [as STRING]`. A proven comparison of two computed values: the ranges overlap (agree) or
do not (disagree). The two sides have one type (E409).

### 6.7 Presentation

6.7.1 `film`, `shot`, `caption`, `still`. Presentation only: they make no Scene call. At most one film (E611). A shot's
`from` is before its `to` (E428). A shot starts at or after the end of the shot before it (E429), except a shot of
layout `space`, which shows the run again. Rates, sizes and seconds are above zero (E430). A caption or a still is in
the film (E431). A view shows the scene's axes (E422). The view lines of a shot are in annex B.

6.6.6 `scan`. `ask [NAME =] (EXPR) max`, `(EXPR) min`, `(EXPR).time max` and `(EXPR).time min`, and the calls
`value_at_max(KEY, EXPR)` and `value_at_min(KEY, EXPR)`. EXPR and KEY are expressions over readings of bodies with no
moment (`Mars.y - Earth.y`, `Venus.v.x`: a reading of one axis); the run reads them at each of its steps. A scan is
the greatest (`max`) or least (`min`) of the turning points of the expression over the run, a turning point being a
step where the readings change from rising to falling (for `max`) or the reverse (for `min`). Around it the run reads the
expression again at eight points between the neighbouring steps, and a parabola through the best three readings
gives the moment. `(EXPR).time` is that moment, a time whose range is the width of the finer interval; `(EXPR)` is the
expression's reading at that moment; `value_at_max(KEY, EXPR)` reads EXPR at the moment where KEY turns. A
scan is an estimate (label `estimated`): the run proves no bound on a turning point between its samples. A run
with no turning point of the kind is E802. The expression has the type of a reading with no moment (E401). A scan
of an action world's parts reads them at the ends of the system's steps and between them by rule 6.6.3a. Translation: none; the answer is read from the
record (rule 6.6.3).

6.6.7 `atan2(y, x)`. The angle of the point (x, y) from the x axis, in (-pi, pi], its range proven
(`mathematics.trigonometric.atan2`, A11.67); y and x are of one type. It is refused where the ranges reach across
the negative x axis or hold the origin (E406). With the scan it reads an angle between three bodies: the direction
of Mars seen from the Earth is `atan2(Mars.y - Earth.y, Mars.x - Earth.x)`, and its turning points are the stations.

6.6.8 `series`. `ask [NAME =] EXPR [as STRING]`, where EXPR reads an axis of a body with no moment and holds no `at`,
`max` or `min`: the expression as a function of time. The run reads it at the ends of its steps, at most 720 of them,
evenly taken. The answer is the list of readings, an estimate; `run` prints their count, their least and their
greatest. The sandbox plots it against time under the view; the series of one `as` title share one panel, one curve
each, named by NAME. An expression is one a scan reads (rule 6.6.6), so it reads the parts of an action world too
(their places, rule 6.6.3a).

6.7.2 The header's view lines. They make no Scene call and change no number; they say what the sandbox shows.
`view vertical | horizontal | plane | solid | front | systems` chooses the view (`front`: a scene of three axes seen
face on, the x-y plane). `follow BODY` chooses the body of the readings. `show WORD, ...` draws vectors and panels;
`show system` gives an action world's drawing the whole view. `zoom BODY ...` fits the view to the places those bodies
take over the whole run; a body outside the view is marked and named at the edge. `link A B [C D ...]` draws a dashed
line between each pair of bodies (a line of sight, a beam, a thread). Each name is a declared body (E305, E306); `zoom`
takes at least one and `link` takes pairs (E413). The statement `frame BODY` (Tier 2, A2.20) reads the scene from that
body, and the view draws it so: the motions and paths as seen from the Earth are `frame Earth`.

## 7. Derived forms

7.1 A derived form is a part (rule 6.1.4) that holds only core statements. It has no engine code. The engine gets new
code only where a core statement is missing.

7.2 The library is in `worlds/parts/`. The ideal parts (`worlds/parts/ideal/`) have two forms with the same params: the
ideal form uses constraints in place of a real body; the resolved form gives the body its mass, its stiffness or its
friction. The ideal form states one `idealization` line for each idealization: the edge of the tree of theories, the
small parameter and the resolved part.

7.3 A kind of the classes field, ensemble and apparatus (rule 6.2.2) is a primitive of the library: its translation
is a model of the engine, labelled non-variational in the IR. The design review lists, for each such kind, the core
terms that would define it.

7.4 Each choice of the granular layer names its limit: an `idealization` line (the edge, the small parameter and the
resolved form), a `model error` line, or the tree's edge that `theory` takes. A world kind that exists today only as a
named kind (the classes field, ensemble and apparatus) is written from its laws by the rows of annex C when the solver
lane builds them; the design review lists the law that each such kind needs.

## 8. Translation and stages

8.1 The compiler runs the stages lex, parse, link, check, action, lower and run. `docs/language/stages.md` shows the
output of each stage on one program, from a real run.

8.2 Lower. The kinds become Scene calls in six phases: 1 the axes, 2 the settings, 3 the systems, 4 the links, 5 the
terms, the forces and the watches, 6 the stop. A value that the Scene refuses is E801. A failure of the compiler is
E901.

8.3 The checker reports each error of the program, in the order of the spans, to a maximum of fifty. Exit status: 0
done; 1 an error in a program; 2 the compiler failed (E901) or the command line is wrong.

## 9. Errors

9.1 Each error prints as `FILE:LINE:FIRST-LAST: error CODE: message (rule R).` and a `help:` line.

9.2 Each message names the rule R of this standard that the program breaks. `codes.toml` holds the rule of each code.

9.3 The phases of the codes: lexical (E1xx), syntax (E2xx), names (E3xx), types (E4xx), tiers (E5xx), counts (E6xx),
parts and params (E70x, E731), records (E71x), run (E8xx), compiler (E9xx).

## Annex A. Spelling

A.1 A kind's row is keyed by the name that its Scene call uses. Where the key and the word of the language differ,
`tables/spelling.toml` gives the word.

A.2 The parser reads the word and gives the key to the later stages. The printer and the reference write the word.

A.3 A key that is not a word of the language is refused where a program writes it (E226). `python tools/migrate.py
--core FILE` rewrites a program to the words of the language.

| Word of the language | Key of the engine | Where |
|---|---|---|
| `kinetic`, `interaction` | `lagrangian` | a term (rule 6.3.3) |
| `lattice_wire` | `charged_wire` | a kind |
| `wave_function_2d` | `wave_plane` | a kind |
| `packet_2d` | `plane_packet` | a kind |
| `barrier_2d` | `plane_wall` | a kind |
| `place` | `x` | a line of `body`, `path`, `curve`, `rocket`, `static` |
| `velocity` | `v` | a line of `body`, `path`, `curve`, `rocket` |
| `acceleration` | `a` | a line of `body`, `path`, `curve` |
| `angular_velocity` | `omega` | a line of `body`, `body_in_space` |
| `angular_frequency` | `omega` | a line of `wave_function` |
| `place =` | `place_by` | a line of `body` in a world of laws |
| `body` | `particle`, `test_charge`, `moving_charge`, `wake_charge` | a kind, by its world and its lines (rule 6.2.2a) |
| `anchor` | `point_charge` | a kind, with a `charge` line (rule 6.2.2a) |
| `place` | `start` | a line of `body ... on BENCH` |
| `bend A13.25 V` | `speed_of_light V` | the speed of light of the world |
| `bend A14a.20 V` | `hbar V` | Planck's constant over 2π of the world |
| `bend A16b.4 V` | `fine_structure_constant V` | the fine-structure constant of the world |

A.4 A constant of nature is a bend of our universe: `bend ASSUMPTION value` (rule 6.5.2). The parser reads the bend of
A13.25, A14a.20 or A16b.4 as the row of that constant, so the Scene call is the constant's own.

## Annex C. The law rows of the general solver

C.1 The grammar holds three rows for laws that are not of a finite number of coordinates
(`plans/general_solver_rework.md`, stages 3 and 6):

| Row | Form | Meaning | Typing |
|---|---|---|---|
| `density` | `density NAME = L` | a Lagrangian density of the fields; the solver derives the field equations by the functional derivative | L in J/m³ |
| `equation` | `equation NAME F.t = right` | a law with no action: a field equation of first or second order in time (a diffusion, an advection, a reaction-diffusion or a telegraph equation) | both sides of one unit (E441) |
| `euclidean` | `euclidean NAME = S` | a Euclidean action as a density over the grid; the solver samples exp(−S_E) | S in 1/m³ (S_E/ħ or E/(k T) per volume) |

C.2 Each row has its lowering: `density` (C.4), `equation` (C.5 over fields, C.7 over variables) and `euclidean` (C.6). No named kind stands in for
any of them.

C.3 `theory` with no value will name the general solver. Today `theory` takes `newtonian`, `special` or `adaptive`,
each a choice of the granular layer (rule 1.2a).

C.4 Fields from a density.

C.4.1 `grid NAME` declares the domain of the fields. It has four lines:

- `domain from LOW to HIGH`: a length on a line, or a vector of lengths on a plane or in space;
- `cells N` along each axis;
- `boundary periodic` or `boundary fixed`;
- `section`: m² on a line, m on a plane.

 The section times the integral of the density over the domain is the action (A10.30). LOW
must be below HIGH, and the section must have its dimension (E441).

C.4.2 `field NAME on GRID` declares one real component. `start` is its value at t = 0 as an expression of the place
`x`, `y`, `z`; its unit is the unit of the start. `rate` is its rate at t = 0, in that unit per second (E449). A
complex field is two components; a vector field is one component for each axis.

C.4.3 `density NAME = L`. Typing: L is in J/m³ (E441). In L, the name of a field is its value. `NAME.t` is its rate.
`NAME.x`, `NAME.y` and `NAME.z` are its derivatives along the axes (E447 for another member).

L is at most quadratic
in the rates, and its kinetic matrix holds no field (A10.32). A component with no rate is a constraint, and the
compiler refuses it (FT5): write the density in a gauge without that component.

C.4.4 Coupling. In a `potential` or an `interaction` row, `FIELD(BODY)` is the value of the field at the place of the
body (A10.33). The term is in the action of the body and in the action of the field. It gives the force on the
body and the source of the field.

C.4.5 Translation. The world lowers to one call, `add_field_system`, built by `simulation/field_world.py`. The solver
derives the Euler-Lagrange equations by the functional derivative (`physics/analytical/field_theory.py`). It steps the
discrete action by Stormer-Verlet where the momenta hold no field and the forces hold no rate (A10.35). Else it
steps by the implicit midpoint rule (A10.34). A density of first order in time steps by the implicit midpoint rule on
its symplectic form.

C.4.6 Readings. `ask FIELD.spectrum` gives the angular frequencies of the peaks of the autocorrelation of the run
(A10.36). `ask FIELD.energy` gives the energy at the stop. A body of a world of fields has the readings of a body. Each
reading of a world of fields is an estimate.

C.5 Fields from their equations.

C.5.1 `equation NAME F.t = RIGHT` writes a law of first order in time for the field F, and `equation NAME F.t.t =
RIGHT` one of second order. The fields live on a `grid` and are declared by `field` rows (C.4.1, C.4.2); a field of
second order takes its rate at t = 0 from its `rate` line. Each field of the world has one equation, and a world of
equations holds no `density`, body or potential (A10.37).

C.5.2 In RIGHT, the name of a field is its value. A chain of axes after it, `F.x`, `F.x.x`, `F.x.y`, `F.x.x.x.x`, is
the spatial derivative of that order along those axes. `F.t` is the field's rate, in an equation of second order. The
place is `x`, `y`, `z` and the time `t`. Typing: RIGHT is in the unit of F per second (per second squared in an
equation of second order) (E441). A left side that is no rate of a field is E441; another member is E447.

C.5.3 Translation. The world lowers to one call, `add_field_system`, built by `simulation/field_equation.py`. Each
derivative becomes its central difference of second order on the grid, with Fornberg's weights; a mixed derivative is
the product of its axes' weights. The fields become one system of ordinary equations over the nodes, stepped by the
`theory` row's integrator: classical RK4 where it names none, or forward Euler (the method of lines, A10.37). A fixed
boundary holds every node whose stencil reaches past the end at its start value.

C.5.4 Stability. The step is checked against the integrator before the run and every 64 steps: every eigenvalue
lambda of the frozen-coefficient von Neumann symbol of the linearized right side has |R(1.02 dt lambda)| <=
max(1, exp(Re(1.02 dt lambda))), R the integrator's amplification polynomial (A10.38). A step past it is E801.

C.5.5 Readings. `ask F.total` gives the integral of the field over the domain and the section at the stop, in the
field's unit times m³. `ask F.centre` gives the place of its mean (one length for each axis of the domain), `ask
F.width` its standard deviation about the centre averaged over the axes, and `ask F.peak` its largest value at a node.
Each is an estimate: the discretization's error, of order h², is not enclosed.

C.6 An ensemble from a Euclidean action.

C.6.1 `euclidean NAME = S` writes a Euclidean action as a density over the grid. Typing: S is in 1/m³ (E441): the sum
over the cells of the cell's volume times the section times S is the number S_E, the action over ħ of a Euclidean
field theory or a classical field's energy over k T. In S, the name of a field is its value and `NAME.x`, `NAME.y`,
`NAME.z` are its forward differences along the axes, as in a `density`; a rate is E447. The block holds three whole
numbers: `sweeps`, the measured sweeps; `thermalise`, the sweeps before them; `seed`, the random numbers' seed (E441
where one is missing). A world of a Euclidean action holds its grid, its fields and its `euclidean` rows alone
(A10.39). A field's `start` is the chain's first configuration.

C.6.2 Translation. The world lowers to one call, `add_field_system`, built by `simulation/field_ensemble.py`. The
solver samples the configurations with the weight exp(-S_E) by Metropolis's chain: each sweep visits every free node of
every component, proposes a step uniform in (-delta, delta), and accepts it with probability min(1, exp(-Delta S)).
The thermalisation tunes delta toward an acceptance of one half; the measured sweeps keep it fixed, so the chain keeps
detailed balance (A10.39). The random numbers are xoshiro256** seeded by splitmix64. The ensemble has no clock: it is
sampled at the scene's first step.

C.6.3 Readings. `ask F.action` gives the mean of S_E, `ask F.mean` the mean of the site average of the field, `ask
F.square` that of its square, and `ask F.correlation` the two-point function G(r) = < f(x) f(x + r e_k) > over the
sites and axes for r = 0 to cells / 2 (a periodic grid). Each is an estimate whose range is one standard error,
sqrt(2 tau_int var / n), tau_int the integrated autocorrelation time summed to Sokal's window; a window that does not
close within half the run is E801 (A10.40).

C.6.4 A gauge field. `gauge NAME on GRID` puts one element of a group on each link of GRID, the line from a site to
its neighbour along an axis. Its block holds `group`: `u1`, `zN` with N >= 2 (`z2`, `z3`, ...) or `su2`. The grid is
periodic, of two axes or more. The plaquette is the product of the four links around a square. In a `euclidean` row,
`NAME.plaquette` is its P = Re tr U_p / n. S reads P alone, so the action is gauge invariant (A10.44).

Wilson's
action is `beta * (1 - NAME.plaquette) / (1 m^3)` on a grid of unit cells. The world lowers to one call,
`add_field_system`, built by `simulation/gauge_ensemble.py`. The links start at the identity. Metropolis's chain samples
u1 and su2, with a step R U, R near the identity and its angle tuned as in C.6.2; the heat-bath samples zN, each link
drawn from its N values with the weight exp(-S). `ask NAME.plaquette` gives the mean of P and `ask NAME.action` the
mean of S_E per plaquette, each with its error as in C.6.3.

C.7 Variables and their equations.

C.7.1 `variable NAME` declares an unknown with no place. `start` is its value where the system begins, and its unit
is the variable's unit (E441). The independent variable of an equilibrium is swept. It has `end` in its unit, or
`until`, an expression of the variables, or both (A10.42).

C.7.2 The `equation` row over variables has three kinds. `X.t = RIGHT` is a rate equation in time. `X.Y = RIGHT`, Y a
variable, is an equation of equilibrium in Y. Any other `LEFT = RIGHT` is an algebraic equation. `equation NAME least
F` makes F least over its variables that have no rate and no algebraic equation. The two sides are of one dimension
(E409). A row whose left names a field is a field equation (C.5).

C.7.3 Counting. The variables with no rate are as many as the algebraic equations and the variables of the least
values (A10.41). One world has one independent variable. It is t, or the variable after the dots, or the variable
with an `end` or an `until` and no rate.

C.7.4 Translation. The world lowers to one call, `add_equation_system`, built by `simulation/equation_world.py`. The
solver derives the Jacobian symbolically and steps the rate equations by the Radau IIA rule of order 5. It solves the
algebraic equations and the stationarity of each least value by Newton's method at each evaluation. A least value
whose Hessian is not positive definite is E801 (A10.43).

A system in t runs on the scene's clock. An equilibrium runs once, from its start to its end or to the first zero of
`until`.

C.7.5 Readings. `ask X.value` gives the variable at the stop, or at the end of an equilibrium. It is an estimate:
its range is the steps' error estimates plus the gap to a run at a tolerance 100 times looser.

C.7.6 A term of `least` that begins with `(` or `-` reads as a call or a difference of the word `least`. Write the
term so that it begins with a name or a number, such as `least 0 - (x - y)^2`.

C.7.7 Integrals. In an `equation` row, `integral(F, x, A, B)` is the integral of F over x from A to B. The name x is
new: no let, variable or other bound name of the program, and it stands in F alone (E441 otherwise). F may read the
variables and hold another integral. Typing: A and B have one dimension D, and the integral has F's dimension times D.
The solver computes it by adaptive Gauss-Kronrod quadrature (15 points, with the 7-point Gauss rule as its error
estimate) to a thousandth of the run's relative tolerance; an integral that 2000 panels do not bring within it is
refused (A10.45). The rule never evaluates F at A or B, so an integrable singularity at an end is allowed. An integral
is a function of the rows; an `ask` does not hold one.

C.7.8 Sums over a whole-number index. In an `equation` row, `sum(F, n, A, B)` is the sum of F over the whole numbers
n from A to B, and `sum(F, n, A)` the sum from A on, taken until it converges. The name n is new, as in C.7.7, and it
stands in F alone. A and B are whole numbers with no unit that hold no variable and not the time (E454 otherwise). F
may read the variables and hold another sum or an integral. The sum has F's dimension. A sum to convergence is read in
blocks of 16 terms; it stops where the tail bound of the last two blocks, a geometric series, is below the integrals'
tolerance (C.7.7) times the sum. The remainder is an estimate. A series that does not reach it in 10^6 terms, such as
one whose terms fall as a power of n, is refused (A10.46). The derivative of a sum is taken term by term. An `ask`
does not hold a sum.

## Annex B. The view lines of a shot

### B. The space layout (3D)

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

### B. The levels layout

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

