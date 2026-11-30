# Specification: the scene language, version 1

Part 1 of 2, written 2026-11-30 on branch `language/design` (owner notes 153 and 154). Part 1 holds the lexical
grammar, the syntactic grammar, the static semantics and the error model. Part 2 holds the intermediate form and the
lowering, the canonical printer, the tooling, the testing and the build plan (section 5 lists what it must cover).

The sources are the review `docs/project/reviews/language_2026-11-30.md` (its findings F1 to F22 and its probes V, C,
P and H, run by `logs/language_review/probe.py` on `a5018e1d`), the plan `docs/project/plans/language.md` (sections 2,
4 to 6, 12 and 13), the code of `simulation/language/` at `f77b4846`, its `MANUAL.md`, `simulation/presets/preset.py`,
and branch `stop01/language` at `b4656c41` (the units `1/s` and `mph`, `path`, `accelerate`, `clock register`, a
body's `rate`). Where this specification and the plan differ, this specification holds, and section 0 gives each
change with its reason.

The specification speaks of version 1 of the language. A program states its version in its first line (rule L1), so
a later version may change a rule without changing the meaning of a program written to this one.

## Contents

0. Decisions
1. The lexical grammar
2. The syntactic grammar
3. The static semantics
4. The error model
5. What part 2 must cover

## How to read the rules

Every rule has an id (L for the lexical grammar, G for the syntax, S for the static semantics, E for an error code),
a statement, one program the rule accepts and one it refuses, and the error the refusal reports. A program in an
example is a whole file unless it begins with `...`, which stands for the lines `language 1` and `scene "Example"`
that every program needs (rules L1 and G2). An error is shown as the checker prints it (rule E1):

```
FILE:LINE:COLUMN-COLUMN: error CODE: what is wrong.
  help: the fix.
```

A term is defined at its first use and kept. A program is the text of one `.scene` file. A construct is any form the
grammar has a production for: a statement, a property, a function, a unit. A slot is a place in a construct's form
that takes a value (the mass in `mass 0.5 kg`). The checker is the static pass of section 3; the lowering turns a
checked tree into the Scene's calls (part 2).

## 0. Decisions

### 0.1 The decisions of language.md section 12

| Id | language.md's decision | Here | Reason |
|---|---|---|---|
| 1 | indentation blocks | kept | The lexer's rule is sound (review 2, item 2); the tab check is fixed by rule L4 (F9, probe C17). |
| 2 | the extension `.mm` | changed to `.scene` | Every program built on `main` and on `stop01/language`, `tools/world.py` and the sandbox's dialogs use `.scene`; editors read `.mm` as Objective-C++ (review 12). |
| 3 | units beyond SI, converted exactly | kept, with the table as data, exact rational scales and units reserved from names | review 3.3 and 11, item 3 (Frink's table); rules L8 to L11. |
| 4 | a program with no tier stands on the greatest tier needed | kept, recorded as a default | rule S30. |
| 5 | the program derived from the preset | superseded | Owner note 153 and language.md section 13: the program is the source. |
| 6 | plausible ranges in a table | kept | Part 2 (the parameter search) uses it; part 1 has no rule on it. |
| 7 | expressions over events | kept | `swing[2].time - swing[1].time` is an expression (rule G16, S21). |
| 8 | no loops and no conditionals | kept, with the reason stated as totality, and `sweep` and `include` added as finite expansions | rules S40 to S47; review 8 and 11, item 4 (Dhall). |
| 9 | variants `with ... off` | kept | rule G13, S24. |
| 10 | the compiler in `simulation/language/` | kept | The writer's import of `simulation.presets` moves out of the package at the cutover (review 12); part 2 places it. |

### 0.2 The decisions of this specification

Each decision below is recorded under the coordinator's decision rule (owner item 94): the coordinating session takes
the best decision by the project's rules and the owner's earlier answers, records it with its reason, and proceeds;
the owner may overrule any of them. The decisions marked "owner-level" change what a person may write, and the
coordinator's notes (`docs/project/plans/owner_notes_2026-10-11.md`) receive them with this specification's merge.

| Id | Decision | Reason | Owner-level |
|---|---|---|---|
| D1 | A program's first line states its version: `language 1`. A program without it is refused (E101). | A program must state the language it is written in (F22). A later version that adds a unit or a keyword reserves a name (rule L9); the version line keeps an older program's meaning. A default version would let a later compiler read an old file under new rules unseen. | yes |
| D2 | The extension is `.scene` (section 0.1, decision 2). | review 12 | yes |
| D3 | A bare name may not be a keyword, a unit of the version's table or a function's name; a quoted name may be any text. | Units and names shared one namespace, and `3 * m` beside `3 m` meant two things (F11, probes C1, C21). Python reserves its keywords for the same reason. The quotes keep a body called "A" or "C" possible. | yes |
| D4 | A unit takes at most one slash, and the part below it is one unit with its power or a parenthesised product: `m/s^2`, `J/(kg K)`, `1/(m s)`. `kg/m s` and `1/m s` are refused (E214). | `kg/m s` read as kg·s/m on `main` and `1/m s` as 1/(m·s) on `stop01/language` (F7, probe V5). The SI Brochure (BIPM, 9th edition, 2019, chapter 5) admits a solidus once in a unit, with brackets to remove any doubt. | yes |
| D5 | A reciprocal unit is written `1/s` after its number: `0.1 1/s`, `1 1/s`. The form `rate 1/s` with no number of its own is refused (E215). | With a number always before its unit the grammar stays LL(1) at the number (section 2.6); the alternative reads `1/s` two ways, a number divided by a unit or a unit. `stop01/language`'s `rate 1/s` becomes `rate 1 1/s`. | yes |
| D6 | An angle is a kind of its own: a type carries an angle exponent beside its dimension, so `rad`, `rad/s` and `1/s` are three types (rule S11). | F19, probes V6, V7, review 4.3. The SI counts the radian as dimensionless; the checker tracks it as a kind. Proposals to count plane angle as its own kind (P. Quincey and R. J. C. Brown, "Implications of adopting plane angle as a base quantity in the SI", Metrologia 53, 998, 2016) give the rules used here. | yes |
| D7 | A count is a type of its own: an integer literal with no unit, in a slot that counts (axes, kicks, places, a seed, a quantum number). `kicks 3.7` and `kicks 4.0` are refused (E412). | `kicks 3.7` was rounded to 4 by `int(round(...))` (review 4.3). | no |
| D8 | The Scene's constructs (settings and declarations, 155 building calls) share one generic form, a word followed by a phrase and an optional block. Each construct's form is a signature held as data in the construct table. | The presets make 155 distinct building calls of the Scene (section 2.8). A production per call would make a grammar of several hundred rules that each tier must edit; HCL (HashiCorp, the HCL native syntax specification) gives blocks one syntax and each block type a schema, and Smalltalk-80 (A. Goldberg and D. Robson, *Smalltalk-80: The Language and its Implementation*, 1983, chapter 5) names each argument by the word before it. The table also generates the manual (F20). | no |
| D9 | The checker is a pass of its own over the whole tree, before anything runs; the order of declarations carries no meaning. | F13, probes C4, C6, C24; language.md design goal 1. | no |
| D10 | One namespace holds every declared name except a force's, which is named per body, and an element's, named per table or bench. A name is declared once; a second declaration and shadowing are refused. | F5, F11, probes C5, C22. | no |
| D11 | The header is the `scene` line and an indented block of annotations (description, follow, view, show, strobe, stacked, steps, saved). An annotation changes no Scene call. The tier stays a statement of the model. | Modelica separates a model's annotations from its equations (Modelica Association, *Modelica Language Specification* 3.6, 2023, chapter 18); the preset's hints change nothing in the scene (`preset.py`). The tier refuses statements, so it belongs to the model. | no |
| D12 | `evidence` sets a reading beside a dataset record and judges it in standard uncertainties; `compare` sets two computed values side by side and judges them by the overlap of their ranges. | A measurement proves no range (`docs/guides/data.md`, A0.40); a comparison of two proven ranges is proven. Two verdicts of different standing take two constructs. | no |
| D13 | A dataset record is a primary: `dataset KEY "label"`. Where a value enters a scene, the record enters as its 3σ range (`Measurement.range`, A0.40); a record printed with no uncertainty is refused there (E713). | `docs/guides/data.md`: a figure's range spans 3σ either side where it enters a scene. The plan's `7.342e22 kg from dataset moon.mass` wrote the figure twice. | no |
| D14 | A tier label is one token (`13b`). A number touching a letter elsewhere is refused (`20m`, E106). A name followed by `(` is a call, whatever the space between. | F10, probes V10, C13. Whitespace separates tokens and decides nothing else. | no |
| D15 | Version 1's unit table spells the tonne `tonne`, the day `day` and the dalton `Da`; `t`, `d` and `u` stay names. | Rule D3 reserves each unit's name. `t` for a time and `u` for a speed are names a physics program uses; language.md 6.1 listed `t`, `d` and `u`. | yes |
| D16 | `degrees` stays a second spelling of `deg`, and the printer writes `deg`. The function `degrees(...)` is dropped. | The programs on `main` write `45 degrees`; a unit's name is reserved and cannot also name a function (D3). | no |
| D17 | Every error found is reported, up to 50 a program, each with a code, a span and a help line; parsing recovers at the next line. | F15, probe C2; Elm and Rust (review 11, item 5); panic mode (A. V. Aho, M. S. Lam, R. Sethi and J. D. Ullman, *Compilers*, 2nd edition, 2006, section 4.1.4). | no |
| D18 | A statement is one line. There is no continuation line. | A bracket left open would swallow the rest of the file and defeat recovery at the next line (D17). | no |
| D19 | A program needs exactly one `stop` (E604). | An empty program ran 2 000 000 steps (probe C14, `RUN_STEP_LIMIT`). language.md 6.2 refuses a question no stop reaches; a program is the record of a run, and a run ends where the program says. A part (rule G3) has no stop. | yes |
| D20 | `include` names a part by path and pins it by its SHA-256 hash, which is required. | review 11, item 4 (Dhall's pinned import): a part's text cannot change under a program unseen, so a program and its record reproduce the run bit for bit (language.md 6.3). `tools/world.py` writes the hash (part 2). | yes |
| D21 | A sweep has at most 1000 members (E733). | Each member is a run of up to 2 000 000 steps (A0.33). The bound is a stated limit of the compiler, raised in a later version where a sweep needs more. | yes |
| D22 | `bend A7.6 0 to 2` writes a bent range with `to`; the pair `(0, 2)` is refused there (E421). | A pair is a vector of two components; a range has two ends. One spelling for each. The writer's `bend A7.6 (0, 2)` becomes `0 to 2`. | no |
| D23 | `find` reads `find angle where range = 35 m within 1 cm`. | One reserved word, `where`, in place of the two words `so that`. | no |
| D24 | The extremes of a reading over the run are `max` and `min` after it (`Proton.y max`); `at` after a reading samples it at a moment and binds tighter than `*` and `/`. | language.md 3.10 and 3.12 write `Electron.x.x at 1 us / 1 us` and `exp(-Muon.proper_time at arrival / Muon.lifetime)`, both read with the sample first. | no |
| D25 | `ask angle between A.v and B.v` becomes the function `angle(A.v, B.v)`. | A function needs no reserved words of its own; `between` and `and` stay connectives of the generic form. | no |

### 0.3 What carries over from `stop01/language`

The branch adds statements and units to the present parser. Each carries over with the form below; the build sprints
rewrite the front end and keep the lowering.

| On `stop01/language` | Version 1 | Change |
|---|---|---|
| `1/s`, `0.1 1/s` (a slash takes one product after `1/`) | `0.1 1/s`, `1/(m s)` | `1/m s` is refused (D4); the printer writes `1/(m s)`. |
| `rate 1/s` | `rate 1 1/s` | D5. |
| `mph` (0.44704 m/s, exact) | the same | none |
| `path NAME` with a block of `kind` and quantities | the same, a construct of the table (section 2.8) | none |
| `accelerate BODY by V from T [to T2]` | the same | none |
| `clock register TICK places N` | the same | `places` takes a count (D7). |
| `bend A1.5 0.1 1/s`, `bend A0.44 nearest` | the same | none |
| the five silent errors the review found (F1 to F5) | rules S50 to S56 (F5), L11 and S12 (F2, F3), part 2 (F1, F4) | none for the builder: each is a rule of the checker or of the printer. |

## 1. The lexical grammar

### 1.1 Characters and lines

L1. A program is a text in UTF-8. Its first line that holds a token is the version line, `language 1` (D1); the
lexer reads the version and takes the keyword set and the unit table of that version (rules L8, L9).

```
language 1
scene "A fall"
```

accepted. Refused:

```
scene "A fall"
```

```
fall.scene:1:1-6: error E101: the program does not state its version.
  help: write "language 1" as its first line.
```

L2. Outside strings and comments a program holds the printable ASCII characters (U+0020 to U+007E), the space and the
line end. A line ends at LF; CR LF is read as LF; a CR alone is refused. A byte order mark at the start of the file is
skipped. A string or a comment may hold any character but a line end.

```
...
body Grain
  radius 3 um        # 3 µm, written with the ASCII prefix u
```

accepted (the comment may hold µ). Refused:

```
...
body Grain
  radius 3 µm
```

```
grain.scene:4:12-12: error E102: the character 'µ' (U+00B5) is not part of the language outside a string or a comment.
  help: write the micro prefix as u: 3 um.
```

L3. A comment runs from `#` to the end of its line. A line that holds only a comment, or only spaces, is a blank line:
it opens and closes no block. The lexer keeps each comment as trivia attached to the token after it (or to the line
before it, at the end of a block), so the printer can write it back (F17); the parser does not see trivia.

L4. Indentation is by spaces. A tab anywhere outside a string or a comment is refused at its column (E103), the
indentation included (the fix of F9: the check reads the line as written).

```
...
body Ball
  x 20 m
```

accepted. Refused (a tab before `x`):

```
...
body Ball
	x 20 m
```

```
ball.scene:4:1-1: error E103: a tab is not whitespace in this language.
  help: indent with spaces; the block's lines start at one column.
```

L5. The indentation of a line is the number of spaces before its first token. The lexer keeps a stack of open
indents, starting at 0, and follows Python's rule (*The Python Language Reference*, section 2.1.8): a line indented
deeper than the top of the stack pushes its indent and emits INDENT; a line indented less pops every deeper indent,
emitting one DEDENT for each, and must then match the new top (E104). At the end of the file the lexer emits NEWLINE
if the last line lacked one, a DEDENT for each open indent, and EOF.

```
...
body Ball
  x 20 m
  v 0 m/s
```

accepted. Refused:

```
...
body Ball
    x 20 m
  v 0 m/s
```

```
ball.scene:5:3-3: error E104: this line's indent, 2 spaces, matches no open block (the blocks open at 0 and 4).
  help: indent it to 4 spaces, as the block's first line, or to 0 to close the block.
```

L6. A statement is one line (D18): every line that holds a token ends with a NEWLINE token. A bracket left open at
the end of a line is refused at the bracket (E210).

### 1.2 Tokens

L7. The tokens are read by maximal munch: at each place the lexer takes the longest text any token class matches, and
where two classes match texts of one length, the class first in this list wins.

| Class | Form (a regular expression over ASCII) | Examples |
|---|---|---|
| ASSUMPTION | `A[0-9]+[a-z]?(\.[0-9]+)+` | `A5.27`, `A13a.1.1` |
| NUMBER | `([0-9]+(\.[0-9]*)?\|\.[0-9]+)([eE][+-]?[0-9]+)?` | `20`, `9.80665`, `.5`, `6.674e-11` |
| LABEL | `[0-9]+[a-z][a-z0-9]*` | `13b`, `11a` |
| identifier | `[A-Za-z_][A-Za-z0-9_]*` | `Ball`, `surface_pull`, `m` |
| STRING | `"([^"\\\n]\|\\"\|\\\\)*"` | `"Cue ball"`, `"the \"long\" plank"` |
| operator | `+-` `+` `-` `*` `/` `^` `(` `)` `[` `]` `,` `:` `.` `=` | |
| COMMENT | `#[^\n]*` (trivia) | |

An identifier is then classed: a KEYWORD if it is in the version's keyword set (L9), a UNIT if it is in the version's
unit table (L10), and a NAME otherwise. NEWLINE, INDENT, DEDENT and EOF come from the line rules (L5, L6).

Ties and their outcomes: `1e3` matches NUMBER and LABEL with three characters each, and is a NUMBER; `14e` matches
LABEL with three characters and NUMBER with two, and is a LABEL; `A5.27` is an ASSUMPTION, longer than the identifier
`A5`; `A5.x` is the identifier `A5`, the operator `.` and the identifier `x`.

L8. A NUMBER is kept as the text written, so the checker reads it exactly as a decimal (A0.6). It has no sign: `-2`
is the operator `-` and the number `2`. A NUMBER with no `.` and no exponent is an integer literal; in a counting slot
it is a count (D7, rule S14).

L9. The keywords of version 1 are reserved: a bare name may not be one (D3, rule S2).

```
language scene part tier let param sweep include bend model watch stop ask evidence compare find laws
on off from to at when with as by in over where within reaches meets max min each between and against
dataset sha256 quoted
```

The words that begin the Scene's constructs (`body`, `mass`, `planet`, `spring` and the rest of the construct table,
section 2.8) are names. The construct table grows with the tiers and its words stay free; a program may name a let
`spring`, and the checker reads the word at a line's start against the table and a word inside a phrase against the
construct's signature (rule G19).

L10. A STRING is written on one line between double quotes. Inside it `\"` is a quotation mark and `\\` a backslash;
any other backslash is refused (E105), so a later version may give escapes a meaning.

```
...
param tilt = 1 deg in [0 deg, 5 deg] as "the plank's \"lift\""
```

accepted. Refused:

```
...
param tilt = 1 deg in [0 deg, 5 deg] as "the plank\'s lift"
```

```
plank.scene:3:51-52: error E105: \' is no escape of a string; a string knows \" and \\.
  help: write the apostrophe as it is: "the plank's lift".
```

L11. A LABEL names a tier, and stands in a tier line alone (rule G4). Anywhere else it is a number written against a
letter, refused (E106): the SI Brochure (9th edition, section 5.4.3) puts a space between a number and its unit.

```
...
tier 13b
```

accepted. Refused:

```
...
body Ball
  x 20m
```

```
ball.scene:4:5-7: error E106: "20m" joins a number to a letter.
  help: put a space between the number and its unit: 20 m.
```

### 1.3 Units

L12. A unit is a UNIT token or a product of them, written after a number or a vector (rule G18). The unit table of a
version is data, one row a unit: its name, its dimension (the engine's `Dimension` over mass, length, time, current
and temperature), its angle exponent (rule S11), its scale to SI and the source of the scale. A scale is an exact
rational number, or a proven enclosure where the factor is irrational (the degree, π/180, through the engine's
`angles.degrees`, A1.5), or a measured figure with its range (the dalton, CODATA 2022). Version 1's table:

| Unit | Dimension | Angle | Scale to SI | Source of the scale |
|---|---|---|---|---|
| `m`, `km`, `cm`, `mm`, `um`, `nm` | length | 0 | 1, 10³, 10⁻², 10⁻³, 10⁻⁶, 10⁻⁹ | the SI prefixes, exact |
| `s`, `ms`, `us`, `ns`, `ps` | time | 0 | 1, 10⁻³, 10⁻⁶, 10⁻⁹, 10⁻¹² | exact |
| `min`, `h`, `day` | time | 0 | 60, 3600, 86 400 | the SI Brochure's table 8, exact |
| `kg`, `g`, `tonne` | mass | 0 | 1, 10⁻³, 10³ | exact |
| `Da` | mass | 0 | 1.660 539 068 92 × 10⁻²⁷ with σ 0.000 000 000 52 × 10⁻²⁷ | CODATA 2022, measured; enters as its 3σ range (D13) |
| `N`, `J`, `W` | kg m s⁻², kg m² s⁻², kg m² s⁻³ | 0 | 1 | exact |
| `eV` | kg m² s⁻² | 0 | 1.602 176 634 × 10⁻¹⁹ | exact since the SI of 2019 |
| `C`, `A`, `V`, `T` | A s, A, kg m² s⁻³ A⁻¹, kg s⁻² A⁻¹ | 0 | 1 | exact |
| `K` | temperature | 0 | 1 | exact |
| `rad` | none | 1 | 1 | exact |
| `deg`, `degrees` | none | 1 | π/180 | a proven enclosure, `angles.degrees` (A1.5) |
| `mph` | length / time | 0 | 0.447 04 | the mile of 1609.344 m over 3600 s, exact |
| `c` | length / time | 0 | 299 792 458 | exact by the SI's definition of the metre |

A row is added by the version that needs it; a version adds rows and removes none, so a program of an earlier version
reads the same units (D1). The table holds no `t`, `d` or `u` (D15).

L13. The scale of a written unit is the product of its parts' scales raised to their powers. The checker computes the
rational part exactly (as a fraction: `km/h` is 5/18) and applies it to the number's text once: a power of ten shifts
the decimal point and adds no rounding; another rational multiplies the decimal by the engine's arithmetic, whose
rounding enters the range (probe V15: 10 km/h is 2.7777777777777777 m/s with radius 4.4 × 10⁻¹⁶ m/s). The irrational
and measured parts multiply after, each once, with their ranges. `1 deg/s` is π/180 rad/s, an angular speed (the fix
of F3, probe V7); `1 deg^2` is (π/180)² rad², an angle squared (probe V6).

```
...
body Wheel
  mass 2 kg
  shape disc 0.3 m
  omega 90 deg/s
```

accepted: the omega is 1.5707963267948966 rad/s with its range. Refused, on `main` read as an angle with no rate (V7):

```
...
body Wheel
  mass 2 kg
  shape disc 0.3 m
  omega 90 deg
```

```
wheel.scene:6:9-14: error E401: an omega is in rad/s (an angle over a time), and Wheel's omega, 90 deg, is an angle.
  help: write the angular speed with its time: 90 deg/s.
```

L14. A literal's value, scaled to SI, must lie in binary64's finite range (IEEE 754-2019, section 3.4): its
magnitude at most 1.7976931348623157 × 10³⁰⁸, and either zero or at least 4.9406564584124654 × 10⁻³²⁴, the least
subnormal (E107). The engine raised an `OverflowError` with no line on `1e400 m` (probe V14, F8).

```
...
let far = 1e300 m
```

accepted. Refused:

```
...
let far = 1e400 m
```

```
far.scene:3:11-17: error E107: 1e400 m is beyond binary64's largest number, 1.7976931348623157e308 m (A0.2).
  help: write a value within binary64's range; space and time hold no infinite values.
```

L15. An uncertainty is written after a number and its unit: `+- NUMBER [unit]`, a radius, or `(quoted)`, half a unit
in the last place written. The radius of `(quoted)` is computed in the written unit and scaled with it, so `45 deg
(quoted)` has radius 0.5° = 0.008726646259971648 rad (the fix of F2; probe V1 gave 0.5 rad). The radius of `+-` takes
the value's unit where it states none, and must have the value's type where it states one (E402).

```
...
let swing = 45 deg (quoted)
```

accepted: 0.7853981633974483 rad with radius 0.008726646259971648 rad, rounded outward. Refused:

```
...
let mass = 0.17 kg +- 0.5 m
```

```
mass.scene:3:12-27: error E402: the radius 0.5 m is a length, and the value 0.17 kg is a mass.
  help: give the radius in the value's dimension: 0.17 kg +- 0.5 g.
```

## 2. The syntactic grammar

### 2.1 Notation

The grammar is written in the EBNF of ISO/IEC 14977: `=` defines, `|` separates alternatives, `[ ]` is optional,
`{ }` repeats zero or more times, `(* *)` is a comment, and items in sequence stand side by side. A terminal in double
quotes is a reserved keyword or an operator (`"on"`, `"("`); a terminal in single quotes is a name with that text,
which the grammar expects at that place and the lexer leaves unreserved (`'error'`). NAME, UNIT, NUMBER, LABEL,
STRING, ASSUMPTION, NEWLINE, INDENT, DEDENT and EOF are the tokens of section 1; INTEGER is a NUMBER with no `.` and no
exponent, and ONE is a NUMBER whose text is `1`.

The grammar has two levels. Level 1, sections 2.2 to 2.6, is what the parser accepts: the language's own statements
in full, and one generic form for every construct of the Scene. Level 2, section 2.8, is the construct table: each
construct's signature, a production over words and typed holes that the checker matches against the generic form's
phrase. The parser accepts every program that level 1 derives; the checker refuses a phrase that no signature of its
word derives (E220).

### 2.2 Programs and statements

```ebnf
file          = version ( scene_file | part_file ) EOF ;
version       = "language" INTEGER NEWLINE ;
scene_file    = header { statement } ;
part_file     = "part" STRING NEWLINE { statement } ;
header        = "scene" STRING NEWLINE [ block ] ;          (* the block holds the annotations, section 2.7 *)

statement     = tier | let | param | sweep | include | bend | model_error | laws
              | watch | stop | ask | evidence | compare | find
              | construct ;

tier          = "tier" ( INTEGER | LABEL ) NEWLINE ;
let           = "let" NAME "=" expr NEWLINE ;
param         = "param" NAME "=" expr "in" "[" expr "," expr "]" [ "as" STRING ] NEWLINE ;
sweep         = "sweep" NAME "over" expr ( { "," expr } | "to" expr "by" expr ) NEWLINE ;
include       = "include" STRING "sha256" STRING [ "with" binding { "," binding } ] NEWLINE ;
binding       = NAME "=" expr ;
bend          = "bend" ASSUMPTION phrase NEWLINE ;
model_error   = "model" 'error' STRING expr "by" STRING "from" STRING NEWLINE ;
laws          = "laws" NAME { NAME } NEWLINE ;
```

G1. A file is a scene or a part. A scene file is a whole world: its header, its statements, its stop. A part file is a
piece a scene includes (rule S44): its statements, with no header, no tier and no stop.

G2. A scene file's first statement after the version is its header, `scene STRING`, with an optional block of
annotations (section 2.7).

```
language 1
scene "Ball dropped from 20 m"
  view vertical
  follow Ball
tier 0
```

accepted. Refused (the tier before the header):

```
language 1
tier 0
scene "Ball dropped from 20 m"
```

```
drop.scene:2:1-4: error E201: a scene file opens with its header, scene "title", after the version line; found tier.
  help: move the scene line to line 2.
```

G3. A part file opens with `part STRING` and holds no `scene`, `tier`, `stop`, `sweep`, `include` or annotation
(E202). A part is a template whose `param`s are its arguments (rule S44).

```
language 1
part "The Earth, a body of the solar system"
param place = (1.496e11, 0) m in [(1.4e11, 0) m, (1.6e11, 0) m]
body Earth
  gm 3.986004418e14 m^3/s^2 +- 8e5 m^3/s^2
  x place
```

accepted. Refused:

```
language 1
part "The Earth"
stop at 1 day
```

```
earth.scene:3:1-4: error E202: a part holds no stop; the scene that includes it says when it ends.
  help: remove the stop line from the part.
```

G4. A tier line names a tier of the ladder (`physics/tiers.py`, `LABELS`) by an INTEGER or a LABEL (L11): `tier 5`,
`tier 13b`. Rule S30 checks the label against the ladder.

### 2.3 Watches, the stop, questions and evidence

```ebnf
watch         = "watch" ( NAME watch_rest | STRING reading_tail condition ) NEWLINE ;
watch_rest    = ":" target reading_tail condition       (* the watch's label, then what it watches *)
              | reading_tail condition ;                (* no label: the NAME began the reading *)
target        = NAME | STRING ;
reading_tail  = { "." NAME | "[" INTEGER "]" } ;
condition     = "reaches" expr | "meets" target [ "on" NAME ] | "max" | "min" ;
stop          = "stop" ( "at" expr | "when" NAME ) NEWLINE ;

ask           = "ask" ask_body [ "as" STRING ] [ variant ] NEWLINE ;
ask_body      = NAME ( "=" expr | expr_after_name ) | expr_not_name ;
variant       = "with" NAME ( "on" | "off" ) ;
evidence      = "evidence" STRING ":" expr "against" record [ "with" "model" STRING ] NEWLINE ;
compare       = "compare" expr "with" expr [ "as" STRING ] NEWLINE ;
find          = "find" NAME "where" expr "=" expr "within" expr NEWLINE ;
```

G5. A watch is a question the run asks as it goes. It may carry a label before a colon; `stop when LABEL` and a moment
`at LABEL` name it. Its condition is a crossing (`reaches`), a meeting of two bodies (`meets`, on an axis), or an
extreme (`max`, `min`).

```
...
body Ball
  x 20 m
  a -9.8 m/s^2
watch landing: Ball.x reaches 0 m
stop when landing
```

accepted. Refused:

```
...
watch landing Ball.x reaches 0 m
```

```
drop.scene:3:15-18: error E203: in a watch, a label is followed by a colon; found Ball after the label landing.
  help: write watch landing: Ball.x reaches 0 m.
```

G6. An `ask` names a value the run gives, with an optional label before `=`, an optional text after `as` and an
optional variant, `with SWITCH on|off`, which asks it again of the scene with one switch changed (language.md decision
9).

G7. `evidence "THEORY": PREDICTION against RECORD` sets a prediction beside a measurement (D12, rule S25). `compare A
with B` sets two computed values side by side (rule S26). `find P where E = TARGET within TOL` asks the inverse search
for the values of the param P that meet the goal (rule S27).

```
...
evidence "Newton's inverse square": Moon.a.x at 0 s against dataset NEWTON_MOON_TEST "the Moon's fall in one second"
```

accepted where the dataset holds that label (rule S25). Refused:

```
...
evidence "Newton's inverse square": Moon.a.x at 0 s against 0.0027 m/s^2
```

```
moon.scene:3:61-72: error E204: evidence sets a prediction against a dataset record; found a value.
  help: write the record, dataset KEY "label", or use compare for two computed values.
```

### 2.4 The generic form of the Scene's constructs

```ebnf
construct     = NAME phrase NEWLINE [ block ] ;
block         = INDENT construct { construct } DEDENT ;
phrase        = { item } ;
item          = NAME expr_after_name         (* a word when nothing after the NAME continues an expression *)
              | expr_not_name
              | connective | "," | "=" ;
connective    = "on" | "off" | "from" | "to" | "by" | "between" | "and" | "with" | "in" | "over" ;
```

G8. A construct is a line that begins with a NAME, the construct's word, followed by a phrase: a sequence of words,
connectives, commas, `=` and expressions. A block under the line holds the construct's properties, each a construct of
its own. The phrase's meaning comes from the signature of the word (section 2.8).

```
...
force push on Cart = (200, 0) N from 0 s to 2 s
spring Leash between Dog and Post
  stiffness 40 N/m
  rest_length 1.5 m
clock register 0.1 s places 23
integrator velocity verlet
```

Each line is a construct: `force` with the phrase [push, on, Cart, =, (200, 0) N, from, 0 s, to, 2 s];
`integrator` with the phrase [velocity, verlet].

G9. A NAME in a phrase is a word when the token after it does not continue an expression; it begins an expression
when the token after it is `(`, `.`, `[`, `^`, `*`, `/`, `+`, `-`, `at`, `max` or `min`. `polar(20 m/s, 45 deg)` and
`Rod.end` are expressions; `velocity` and `verlet` are words. A lone word in a slot that takes a value is a reference
to a name (a let, a param or a body); in a slot that takes a word it is that word (rule S3).

G10. An expression in a phrase extends as far as it can (section 2.10, place 9). Two expressions in a row are refused:
a word, a connective or a comma separates them (E216, or E215 where the second begins with a number).

```
...
clock register 0.1 s places 23
```

accepted. Refused:

```
...
clock register 0.1 s 23
```

```
clock.scene:3:22-23: error E215: a number after a quantity begins its reciprocal unit, as in 1/s; found 23.
  help: separate the two values with the signature's word: clock register 0.1 s places 23.
```

### 2.5 Expressions, readings and records

```ebnf
expr          = term { ( "+" | "-" ) term } ;
term          = unary { ( "*" | "/" ) unary } ;
unary         = "-" unary | power ;
power         = postfix [ "^" exponent ] ;
exponent      = [ "-" ] INTEGER ;
postfix       = primary reading_tail [ sample ] ;
sample        = "at" moment | "max" | "min" ;
moment        = "each" NAME | primary reading_tail ;
primary       = NUMBER [ unit ] [ uncertainty ]                  (* a number, or a quantity *)
              | NAME [ arguments ]                              (* a name, or a call *)
              | STRING                                         (* a quoted name *)
              | "(" expr { "," expr } ")" [ unit ]              (* a parenthesis, or a vector *)
              | record ;
arguments     = "(" [ argument { "," argument } ] ")" ;
argument      = NAME ( "=" expr | expr_after_name ) | expr_not_name ;
record        = "dataset" NAME STRING ;
uncertainty   = "+-" NUMBER [ unit ] | "(" "quoted" ")" ;

(* The left-factored forms the parser uses where a NAME has been read (section 2.10). *)
expr_after_name = [ arguments ] reading_tail [ sample ] [ "^" exponent ]
                  { ( "*" | "/" ) unary } { ( "+" | "-" ) term } ;
expr_not_name = expr ;                                          (* an expr whose first token is not a NAME *)
```

G11. The operators bind, tightest first: a call's arguments, `.` and `[ ]` (a reading's path), `at`, `max` and `min`
(a sample), `^` (with an integer exponent that may be negative: `(2 m)^-1` is 0.5 m⁻¹, the fix of probe V9), unary
`-`, then `*` and `/`, then `+` and `-`, each pair left to right. `-2^2` is −4, the convention of mathematics (probe
V8). An exponent is a literal, so `2^3^2` is refused (E217).

G12. A parenthesis holding one expression is a grouping; holding two or more, separated by commas, it is a vector. A
unit after the closing parenthesis multiplies every component (`(3, 4) m`). The language has no vector of one
component: `(3)` is the number 3.

G13. A call is a NAME followed by `(`, whatever the space between (D14): `polar (20 m/s, 45 deg)` is the call
`polar(20 m/s, 45 deg)` (the fix of probe V10). An argument may be named, `NAME = expr`, where the function's
signature names it (the laws of the calculators, section 2.9).

G14. A reading is a name followed by a path of members and indexes: `Ball.v.y`, `swing[2].time`, `"Cue ball".v`. A
sample reads it at a moment (`Ball.v at landing`, `Electron.x.x at 1 us`), at each occurrence of an event (`Ball.y at
each top`), or at its extreme over the run (`Proton.y max`). The sample binds tighter than `*` and `/` (D24):
`Electron.x.x at 1 us / 1 us` is the reading at 1 μs divided by 1 μs.

G15. A record names a measurement of `simulation/datasets`: `dataset KEY "label"`, the dataset's key and the
measurement's label as the dataset prints it (D13).

### 2.6 Units

```ebnf
unit          = unit_product [ "/" unit_below ]
              | ONE "/" unit_below ;                            (* the reciprocal: 1/s, 1/(m s) *)
unit_product  = unit_power { unit_power } ;
unit_below    = unit_power | "(" unit_power { unit_power } ")" ;
unit_power    = UNIT [ "^" [ "-" ] INTEGER ] ;
```

G16. A unit is a product of unit powers, with at most one slash, below which stands one unit power or a parenthesised
product (D4). A reciprocal unit is `1/` and the part below the slash (D5). A unit follows a number or a vector; a unit
anywhere else is refused (E218).

```
...
let c_p = 4186 J/(kg K)
let k = 0.1 1/s
```

accepted. Refused:

```
...
let mu = 1 kg/m s
```

```
mu.scene:3:12-17: error E214: kg/m s reads two ways, kg s/m or kg/(m s).
  help: write kg/(m s), or kg s/m; a slash takes the one unit or the parenthesised product after it.
```

### 2.7 The header's annotations

The header's block holds annotations, each a construct of the form of section 2.4 matched against these signatures.
An annotation changes no Scene call (D11); it tells the sandbox, the explainer and the films how to show the run.
Each maps to a field of `simulation/presets/preset.py`'s `Preset`.

| Annotation | Signature | `Preset` field |
|---|---|---|
| description | `description <text>` | `description` |
| follow | `follow <body>` | `focus` |
| view | `view <word: vertical \| horizontal \| plane \| solid \| systems>` | `view` (`VIEWS`) |
| show | `show <word> { , <word> }`, each of `position`, `displacement`, `velocity`, `acceleration`, `forces`, `components`, `time_graphs`, `orbit`, `handedness` | `shows` (`SHOWS`; "time graphs" is written `time_graphs`) |
| strobe | `strobe <time>` | `strobe` |
| stacked | `stacked` | `stacked` |
| steps | `steps <time> { , <time> }` | `compare`, the step sizes run side by side |
| saved | `saved <text>` | `saved`, the key of a saved run in `simulation.presets.saved_runs` |

The preset's `tier` is the program's tier (rule S30); its `evidence` is the program's `evidence` lines (rule S25); its
`key` is the file's name without `.scene`; its `explainer` is found by the key, as now. The default of each annotation
is the `Preset` constructor's default; `view` has none there, and the checker fills it from the axes (rule S34).

### 2.8 The construct table

Each row is a construct of the Scene: its word, its signature, the tier it needs (rule S30), and the Scene call it
lowers to. The table is data in `simulation/language/` (part 2 gives its file), and the manual's section on the
constructs is generated from it (F20).

A signature is written with the construct's word first, then its phrase: plain words are words of the phrase;
`<name>` declares a new name; `<body>`, `<field>`, `<system>`, `<grid>`, `<string>` refer to a declared name of that
kind; `<time>`, `<length>`, `<mass>` and the like are quantities of that dimension; `<vector X>` is a vector of the
scene's axes in X's dimension, or a scalar on a line; `<count>` is a count (D7); `<switch>` is `on` or `off`; `<word:
a | b>` is one of the words listed; `[ ]` is optional and `{ }` repeats. A construct with a block lists its properties
after "with": each property is itself a signature. A slot without a stated type takes the type of the Scene parameter
it fills, as the Scene validates it; the table's file records each.

The tier column is the earliest tier among the presets that make the call, read from `simulation/presets/tier*.py` on
2026-11-30 (155 distinct building calls), and the tier of `FEATURE_TIERS` in `compile.py` where the two differ; the
build sprint of each tier checks its rows against the tier's registry (`physics/assumptions`), so each tier in the
table is an estimate until that sprint.

Tiers 0 to 2: bodies, settings, schedules.

| Word | Signature | Tier | Scene call |
|---|---|---|---|
| axes | `axes <count>` | 0; 1 above one axis (A1.14) | `set_axes` |
| step | `step <time>` | 0 | `set_step_size` |
| integrator | `integrator <word: explicit euler \| symplectic euler \| velocity verlet>` | 0; 5 for the last two (A5.7) | `set_integrator` |
| planet | `planet <word: a planet of uniform_field.PLANETS \| none>` with `turning <switch>`, `latitude <angle>`, `centred <switch>`, `oblateness <count>` | 0 (A5.27) | `set_planet`, `set_oblateness` |
| body | `body <name>` with `x <vector length>`, `v <vector speed>`, `a <vector acceleration>`, `mass <mass>`, `gm <m^3/s^2>`, `radius <length>`, `rate <1/s>`, `charge <charge>`, `shape <shape>`, `angle <angle>`, `omega <angle/time>`, `lifetime <time>`, `surface <word>`, `drag`, `air_drag`, `stokes_drag`, `colour <word>` | 0; each property its own (rule S31) | `add_object`, `add_body`, `add_rigid_body` or `add_rate_object` (rule S32), then `set_charge`, `set_lifetime`, `set_surface`, `set_drag`, `set_air_drag`, `set_stokes_drag`, `set_color` |
| static | `static <name>` with `x <vector length>`, `shape <shape>`, `angle <angle>` | 7 (A7.1) | `add_static_body` |
| shape | `shape disc <length>` \| `shape box <length> by <length>` \| `shape dumbbell <length>` \| `shape ring <length>` (a property) | 6 (A6.1) | the `shapes` argument |
| accelerate | `accelerate <body> by <vector acceleration> from <time> [ to <time> ]` | 0 (A0.26) | `schedule_acceleration` |
| clock | `clock register <time> places <count>` | 0 (A0.44, A0.46) | `set_clock_register` |
| path | `path <name>` with `kind <word: circle \| constant_acceleration \| cycloid \| sine \| helix \| polygon>` and the kind's quantities (`centre`, `radius`, `phase`, `rate`, `rate_change`, `x`, `v`, `a`, `start`, `speed`, `amplitude`, `wavenumber`, `climb`, `kicks <count>`, `period`, `pole`) | 1 (A1.20, A1.25) | `add_path` |
| metric | `metric <word>` | 1 (A1.3) | `set_metric` |
| force | `force <name> on <body> = <vector force> [ from <time> [ to <time> ] ]` | 2 (A2.12) | `set_force`, `schedule_force` |
| pair | `pair <name> between <body> and <body> = <vector force> [ from <time> [ to <time> ] ]` | 2 (A2.18) | `set_force_pair`, `schedule_force_pair` |
| third_law | `third_law <switch>` | 2 (A2.18) | `set_third_law` |
| frame | `frame <body> [ turning <switch> ]` | 2 (A2.20) | `set_frame` |

Tiers 3 to 7: fields, collisions, gravitation, rotation, contact.

| Word | Signature | Tier | Scene call |
|---|---|---|---|
| gravity | `gravity <vector acceleration>` | 3 | `set_gravity` |
| switch | `switch <field> <switch> [ from <time> ]` | 3 (A5.15) | `set_field_on`, `schedule_field` |
| unregister | `unregister <body> from <field>` | 3 | `unregister` |
| heat_bath | `heat_bath <capacity>` | 3 | `set_heat_bath` |
| collisions | `collisions <word: elastic \| stick \| contact \| none>` | 4 for elastic and stick (A4.8), 7 for contact (A7.1) | `set_collisions` |
| restitution | `restitution <number>` \| `restitution between <body> and <body> <number>` | 7 (A7.9); 4 for a pair | `set_restitution`, `set_pair_restitution` |
| gravitation | `gravitation <switch>` | 5 when on (A5.1) | `set_gravitation` |
| rocket | `rocket <name>` with `x`, `v`, `payload <mass>`, `direction`, `radius`, `stage` (with `dry_mass`, `propellant`, `flow`, `exhaust_speed`), `thrust_turning <angle> by <angle/time>` | 4 | `add_rocket`, `add_stage`, `set_thrust_turning` |
| spring | `spring <name> between <body> and <body or anchor>` with `stiffness`, `rest_length <length>` | 5 | `add_spring` |
| remove_spring | `remove_spring <name> [ from <time> ]` | 5 | `remove_spring` |
| formulation | `formulation <field> <word>` | 5 | `set_formulation` |
| body_in_space | `body_in_space <name>` with `mass`, `moments`, `omega`, `sub_step <time>`, `orientation` | 6 | `add_body_in_space` |
| torque | `torque <name> on <body> = <torque>` | 6 | `set_torque` |
| friction | `friction between <body> and <body>` with `static <number>`, `kinetic <number>`, `repose <angle>` | 7 | `set_friction` |
| solver | `solver <word>` | 7 | `set_solver` |

Tiers 8 to 10: constraints, oscillation and waves on bodies, analytical mechanics.

| Word | Signature | Tier | Scene call |
|---|---|---|---|
| joint | `joint <name> distance between <anchor> and <anchor>` \| `joint <name> hinge between <anchor> and <anchor>` | 8 | `add_distance_joint`, `add_revolute_joint` |
| rope | `rope <name> between <anchor> and <anchor>` with `length` | 8 | `add_rope` |
| pulley | `pulley <name> between <anchor> and <anchor>` with `axle <vector length>`, `radius <length>` | 8 | `add_pulley` |
| iterations | `iterations <count>` | 8 | `set_iterations` |
| warm_starting | `warm_starting <switch>` | 8 | `set_warm_starting` |
| position_correction | `position_correction <word>` with `fraction <number>`, `slop <length>` | 8 | `set_position_correction` |
| rest_age | `rest_age between <body> and <body> <time>` | 8 | `set_rest_age` |
| error_frame | `error_frame <word>` | 8 | `set_error_frame` |
| chain | `chain <name>` with `count <count>`, `start`, `end`, `mass`, `stiffness`, `ends <word>`, `rest_length` | 9 | `add_chain` |
| slinky | `slinky <name>` with `mass`, `stiffness`, `count <count>`, `top` | 9 | `add_slinky` |
| contact_spring | `contact_spring <name> on <body> [ and <body> ]` with `reach <length>` | 9 | `add_contact_spring` |
| dashpot | `dashpot <name> on <body> [ and <body> ]` with `damping` | 9 | `add_dashpot` |
| drive | `drive <name> on <body>` with `amplitude <force>`, `angular_frequency <angle/time>`, `phase <angle>` | 9 | `set_driving_force` |
| string | `string <name>` with `length`, `cells <count>`, `wave_speed`, `ends <word> and <word>`, `courant <number>` | 9 | `add_string` |
| pluck | `pluck <string>` with `place <length>`, `width`, `height` | 9 | `pluck` |
| system | `system <name> <word>` with `start`, `parameters`, `integrator <word>`, `step <time>` | 10 | `add_lagrangian_system`, `set_system_integrator` |
| twin | `twin <name> of <system>` with `coordinate <count>`, `offset` | 10 | `add_twin` |
| phase_cloud | `phase_cloud <name> of <system>` with `spread_q`, `spread_p`, `count <count>`, `coordinate <count>` | 10 | `add_phase_cloud` |
| section | `section <name> of <system>` with `coordinate <count>`, `value`, `upward <switch>`, `period` | 10 | `add_section` |

Tiers 11a to 11d: electromagnetism and optics.

| Word | Signature | Tier | Scene call |
|---|---|---|---|
| electrostatics | `electrostatics <switch>` | 11a (A11.3) | `set_electrostatics` |
| charge_magnetism | `charge_magnetism <switch>` | 11a | `set_magnetism_between_charges` |
| share_charge | `share_charge between <body> and <body>` | 11a | `share_charge` |
| electric_field | `electric_field <name> = <vector V/m>` | 11a | `add_uniform_electric_field` |
| magnetic_field | `magnetic_field <name> = <field T>` (a scalar out of the plane in two axes) | 11a | `add_uniform_magnetic_field` |
| point_charge, shell, wire, loop, magnet, monopole | `point_charge <name>` with `place`, `charge`; `shell <name>` with `centre`, `radius`, `charge`; `wire <name>` with `start`, `end`, `current`, `radius`; `loop <name>` with `centre`, `radius`, `current`, `axis`; `magnet <name>` with `place`, `moment`; `monopole <name>` with `place`, `strength` | 11a | `add_point_charge`, `add_shell`, `add_wire`, `add_loop`, `add_magnet`, `add_monopole` |
| bar_on_rails, copper_tube, ring, carry_magnet | each `<word> <name>` with its parameters (`body`, `length`, `field`, `resistance`, `axis`; `magnet`, `inner`, `outer`, `conductivity`, `extent`; `centre`, `radius`, `wire_radius`, `resistivity`; `moment`, `carried_by <body>`) | 11b | `add_bar_on_rails`, `add_copper_tube`, `add_ring`, `carry_magnet` |
| lenz_sign | `lenz_sign <number>` | 11b | `set_lenz_sign` |
| field_grid, field_source, probe | `field_grid <name>` with `cells <count>`, `cell <length>`, `courant`, `boundary <word>`; `field_source <name> on <grid>` with `kind <word>`, `place`, `component <count>`, `amplitude`; `probe <name> on <grid>` with `place` | 11c | `add_field_grid`, `add_field_source`, `add_probe` |
| moving_charge, driven_charge | `<word> <name>` with `charge`, `path` | 11c, 11d | `add_charge`, `add_driven_charge` |
| field_formulation | `field_formulation <word>` | 11c | `set_field_formulation` |
| speed_of_light | `speed_of_light <speed>` | 11c | `set_speed_of_light` |
| optical_table | `optical_table <name>` with `axes <count>`, `ambient <word>`, `size`, and the elements `ray`, `beam`, `lens`, `mirror`, `prism`, `slab`, `drop`, `hot_road`, `fermat_path`, each `<word> <name>` with its parameters, and `what_if <word> <switch>` | 11d | `add_optical_table`, `add_ray`, `add_beam`, `add_lens`, `add_mirror`, `add_prism`, `add_slab`, `add_drop`, `add_hot_road`, `add_fermat_path`, `set_optics_what_if` |
| wave_bench | `wave_bench <name>` with the elements `slit`, `double_slit`, `disc`, `gap`, `plates`, `film_wedge`, `newtons_rings`, `coating`, each `<word> <name>` with its parameters | 11d | `add_wave_bench`, `add_slit`, `add_double_slit`, `add_disc`, `add_gap`, `add_plates`, `add_film_wedge`, `add_newtons_rings`, `add_coating` |

Tiers 12 to 18a: matter in bulk, fluids, relativity, quanta, cosmology.

| Word | Signature | Tier | Scene call |
|---|---|---|---|
| gas | `gas <name>` with `count <count>`, `size`, `temperature`, `mass`, `diameter`, `seed <count>`, `low`, `wall <word> <word>`, `hole` (with `wall`, `low`, `high`), `piston` (with `wall`, `stretches`), `snapshots <time>` | 12 | `add_gas`, `set_gas_wall`, `set_gas_hole`, `set_gas_piston`, `set_gas_snapshots` |
| brownian_grains, einstein_pairs, einstein_solids, heat_engine, kac_ring, spin_lattice, szilard_engine, urns, van_der_waals | each `<word> <name>` with its parameters, and `seed <count>` where it draws | 12 | `add_brownian_grains`, `add_einstein_pairs`, `add_einstein_solids`, `add_heat_engine`, `add_kac_ring`, `add_spin_lattice`, `add_szilard_engine`, `add_urns`, `add_van_der_waals` |
| reverse_gas, reverse_ring, drive_ring, release_field, ramp_spin_field, paint_field, show_phase_patch, start_packet | `<word> <name> [ from <time> ]` with its parameters | 12 to 14a | the Scene method of that name |
| grid_field | `grid_field <name>` with `profile`, `dx <length>`, `dt <time>`, `diffusivity`, `speed`, `scheme <word>` | 13a | `add_field` |
| flow | `flow <name>` with `kind <word>`, `n <count>`, `Re <number>`, `lid`, `dt`, `nu`, `diameter` | 13a | `add_flow` |
| relativity | `relativity <switch>` | 13b (A13.19) | `set_relativity` |
| gravity_at_light_speed | `gravity_at_light_speed <switch>` | 13b | `set_gravity_at_light_speed` |
| event | `event <name>` with `time <time>`, `place <vector length>` | 13b | `add_event` |
| light_clock | `light_clock <name>` with `place`, `across <length>`, `velocity` | 13b | `add_light_clock` |
| wave_function | `wave_function <name>` with `mass`, `origin`, `spacing`, `points <count>`, `step`, `shape <word>` and the shape's parameters | 14a | `add_wave_function` |
| ghz_triples, spin_beam, spin_pairs | `<word> <name>` with `count <count>`, `seed <count>` and the model's settings | 14c | `add_ghz_triples`, `add_spin_beam`, `add_spin_pairs` |
| universe | `universe <name>` with `H0`, `Omega_m`, `Omega_Lambda`, `Omega_r`, `start_redshift` | 18a | `add_universe` |
| comoving_galaxy | `comoving_galaxy <name>` with `place` | 18a | `add_comoving_galaxy` |

Three building calls of the presets have no row: `set_mass`, `set_position` and `set_velocity` change a body made
earlier in the build, and a program writes the body's property once. Two presets call `run` inside their build to
prepare a state (a gas run forward before it is reversed); the program writes the action with `from <time>`, and part
2 gives its lowering (run to the time, then make the call).

### 2.9 The constructs of the presets outside the Scene, in outline

The 59 presets that the coverage run counts as outside the Scene (`docs/lab/language_coverage.md`, 2026-11-29) are
calculators: each scene holds one body at rest, and the preset's numbers come from closed forms in its evidence
function (`simulation/presets/tier14b.py`, tier14e.py, tier16b_fine_structure.py, tier17b.py, tier19_stars.py: "the
scene holds one body at rest"). Their programs need the constructs below. Each is built at the stop of its tier
(`docs/project/plans/roadmap.md`, M4: Stops 10 to 16 are general relativity, fluids, the quanta, the stars,
relativistic quanta, fields and cosmology).

| Tiers (presets) | Stop | What the programs need |
|---|---|---|
| 14a waves of matter (5), 14b the atom (17), 14d quantum statistics (4), 14e nuclei (9) | 12, the quanta | the laws as functions with named arguments, `hydrogen_level(n = 2, l = 1)`, read from a table of the named laws of `physics/` with each argument's type; quantum numbers as counts; a `sweep` over a count for a series of lines (Lyman, Balmer); a curve, a law sampled over a sweep, and its figure; `evidence` between a curve and a dataset's table (the FIRAS spectrum) |
| 19 stars (3) | 13, the stars | the laws as functions (the polytrope, the Eddington luminosity, the Saha populations); a solved equation's value (the polytrope's first zero) as a function's result with its range |
| 16a relativistic waves (5), 16b fine structure (3), 16c Thomas precession (2) | 14, relativistic quanta | the laws as functions; complex numbers and spinors as types beside the quantity (`mathematics_advanced.md`) |
| 17b quantum electrodynamics as calculators (5), 17d the standard model as calculators (6) | 15, fields | the laws as functions; matrices as a type (the quark mixing matrix); a running coupling as a function of a scale; precomputed predictions read by key (`simulation/predictions.py`) as a primary, `prediction KEY "label"` |

The outline adds no syntax beyond named arguments (rule G13) and the primary `prediction`: a law is a call, a curve is
a sweep's family, a matrix is a value. Each stop adds types (section 3.2) and rows to the function table.

### 2.10 The class of the grammar

The grammar is LL(1) at every decision but one, the slash after a unit, where the parser reads up to two tokens past
the slash (LL(3) at that place). An expression in a phrase extends as far as it can, the resolution a parser gives the
dangling `else` (Aho, Lam, Sethi and Ullman, section 4.8.2). A parser of the grammar needs no parse table, no
backtracking, and no table of units or constructs to choose a production: the lexer classes a UNIT and a KEYWORD by
the version's fixed lists (L9, L12), and the construct table is read by the checker alone.

The FIRST sets of the alternatives that share a prefix, and how each is decided:

| Place | Alternatives | Decided by |
|---|---|---|
| 1. `statement` | 14 keyword statements; `construct` | the first token: each keyword begins its own statement, and NAME begins `construct`. The FIRST sets are disjoint. |
| 2. `file` | `scene_file`; `part_file` | `"scene"` or `"part"` after the version line. |
| 3. `watch`, after `"watch"` NAME | a label; a reading | `":"` gives the label; FIRST(`reading_tail condition`) = {`"."`, `"["`, `"reaches"`, `"meets"`, `"max"`, `"min"`}, disjoint from {`":"`}. The review's LL(2) place, left-factored. |
| 4. `ask`, after `"ask"` NAME | a label; an expression | `"="` gives the label; FIRST(`expr_after_name`) ∪ FOLLOW(`ask_body`) = {`"("`, `"."`, `"["`, `"at"`, `"max"`, `"min"`, `"^"`, `"*"`, `"/"`, `"+"`, `"-"`, `"as"`, `"with"`, NEWLINE} holds no `"="`. Left-factored. |
| 5. `argument`, after NAME | named; positional | `"="` against FIRST(`expr_after_name`) ∪ {`","`, `")"`}. Left-factored. |
| 6. `primary`, NAME | a call; a name | `"("` gives the call (D14). |
| 7. `primary`, NUMBER | a unit; an uncertainty; the end | FIRST(`unit`) = {UNIT, ONE}; FIRST(`uncertainty`) = {`"+-"`, `"("`}. No UNIT, ONE, `"+-"` or `"("` follows a quantity elsewhere in the grammar, so one token decides. The review's LL(3) for `(quoted)` is LL(1). |
| 8. `unit`, after `unit_product` and `"/"` | the unit's slash; a division | the token after the slash: UNIT gives the unit; `"("` followed by UNIT gives the unit; any other token gives a division, since no expression begins with a UNIT. LL(3) at this place. |
| 9. a phrase, after an expression | the expression goes on; a new item | the expression goes on wherever its grammar allows (`"-"`, `"("` after a name or a number, ONE after a number); two expressions in a row are refused (G10). |
| 10. a phrase, after NAME | a word; an expression | FIRST(`expr_after_name`) without the empty string = {`"("`, `"."`, `"["`, `"at"`, `"max"`, `"min"`, `"^"`, `"*"`, `"/"`, `"+"`, `"-"`}; any other token ends the word. |
| 11. `sweep`, after the first value | a list; a range; the end | `","`, `"to"` or NEWLINE. |
| 12. `moment` | `"each"` NAME; a primary | `"each"` against FIRST(`primary`) = {NUMBER, NAME, STRING, `"("`, `"dataset"`}. |
| 13. `condition` | four forms | `"reaches"`, `"meets"`, `"max"`, `"min"`. |

The review's seven places (review 3.2) are decided as follows: the watch's and the ask's labels by left factoring
(places 3 and 4); `(quoted)` by one token (place 7); a unit after a number by the token's class, which the lexer gives
from the version's fixed table (place 7); the slash by LL(3) (place 8); a call and a tier label by tokens with no
column test (place 6 and rule L11).
