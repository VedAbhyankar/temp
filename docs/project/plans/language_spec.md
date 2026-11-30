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
| D8 | The Scene's constructs (settings and declarations, about 150 calls) share one generic form, a word followed by a phrase and an optional block. Each construct's form is a signature held as data in the construct table. | The presets make 157 distinct Scene calls (section 2.8). A production per call would make a grammar of several hundred rules that each tier must edit; HCL (HashiCorp, the HCL native syntax specification) gives blocks one syntax and each block type a schema, and Smalltalk-80 (A. Goldberg and D. Robson, *Smalltalk-80: The Language and its Implementation*, 1983, chapter 5) names each argument by the word before it. The table also generates the manual (F20). | no |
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
