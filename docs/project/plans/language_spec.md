# Specification: the scene language, version 1

Written 2026-11-30 and 2026-12-01 on branch `language/design` (owner notes 153, 154 and 157), in three parts. Part 1
(sections 0 to 5) holds the lexical grammar, the syntactic grammar, the static semantics and the error model. Part 2a
(sections 6 to 8) holds the intermediate form, the lowering with the answers read from the run, and the canonical
printer. Part 2b (sections 9 to 12) holds the tools, the tests, the migration with the cutover, and the build plan
(section 5 lists what part 2 covers).

The sources are the review `docs/project/plans/archive/reviews/language_2026-11-30.md` (its findings F1 to F22 and its probes V, C,
P and H, run by `logs/language_review/probe.py` on `a5018e1d`), the plan `docs/project/plans/archive/language.md` (sections 2,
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
6. The intermediate form (part 2a)
7. The lowering, and the answers from the run (part 2a)
8. The canonical printer (part 2a)
9. The tools (part 2b)
10. The tests (part 2b)
11. The migration and the cutover (part 2b)
12. The build plan (part 2b)

## How to read the rules

Every rule of part 1 has an id (L for the lexical grammar, G for the syntax, S for the static semantics, E for an error
code), a statement, one program the rule accepts and one it refuses, and the error the refusal reports. Part 2's rules
carry I (the intermediate form), W (the lowering and the run's answers), K (the printer), T (the tools), Q (the tests)
and M (the migration and the cutover). A build sprint carries B. A program in an example is a whole file unless it
begins with `...`, which stands for the lines `language 1` and `scene "Example"` that every program needs (rules L1 and
G2). An error is shown as the checker prints it (rule E1):

```
FILE:LINE:COLUMN-COLUMN: error CODE: what is wrong.
  help: the fix.
```

A term is defined at its first use and kept. A program is the text of one `.scene` file. A construct is any form the
grammar has a production for: a statement, a property, a function, a unit. A slot is a place in a construct's form
that takes a value (the mass in `mass 0.5 kg`). The checker is the static pass of section 3; the lowering turns a
checked tree into the Scene's calls (part 2).

## 0. Decisions

### 0.1 The decisions of archive/language.md section 12

| Id | archive/language.md's decision | Here | Reason |
|---|---|---|---|
| 1 | indentation blocks | kept | The lexer's rule is sound (review 2, item 2); the tab check is fixed by rule L4 (F9, probe C17). |
| 2 | the extension `.mm` | changed to `.scene` | Every program built on `main` and on `stop01/language`, `tools/world.py` and the sandbox's dialogs use `.scene`; editors read `.mm` as Objective-C++ (review 12). |
| 3 | units beyond SI, converted exactly | kept, with the table as data, exact rational scales and units reserved from names | review 3.3 and 11, item 3 (Frink's table); rules L8 to L11. |
| 4 | a program with no tier stands on the greatest tier needed | kept, recorded as a default | rule S30. |
| 5 | the program derived from the preset | superseded | Owner note 153 and archive/language.md section 13: the program is the source. |
| 6 | plausible ranges in a table | kept | Part 2 (the parameter search) uses it; part 1 has no rule on it. |
| 7 | expressions over events | kept | `swing[2].time - swing[1].time` is an expression (rules G14, S21). |
| 8 | no loops and no conditionals | kept, with the reason stated as totality, and `sweep` and `include` added as finite expansions | rules S40 to S47; review 8 and 11, item 4 (Dhall). |
| 9 | variants `with ... off` | kept | rule G13, S24. |
| 10 | the compiler in `simulation/language/` | kept | The writer's import of `simulation.presets` moves out of the package at the cutover (review 12); part 2 places it. |

### 0.2 The decisions of this specification

Each decision below is recorded under the coordinator's decision rule (owner item 94): the coordinating session takes
the best decision by the project's rules and the owner's earlier answers, records it with its reason, and proceeds. The
owner may overrule any of them. The decisions marked "owner-level" change what a person may write, and the coordinator's
notes (`docs/project/plans/owner_notes_2026-10-11.md`) receive them with this specification's merge.

| Id | Decision | Reason | Owner-level |
|---|---|---|---|
| D1 | There is one language, the current one. A program states no version, and every program runs in the current language (owner, 2026-12-04; the `language 1` line of the first draft is removed). | Two versions of one language would give two readings of one file. A change of the language migrates every program with it. | yes |
| D2 | The extension is `.scene` (section 0.1, decision 2). | review 12 | yes |
| D3 | A bare name may not be a keyword, a unit of the version's table or a function's name; a quoted name may be any text. | Units and names shared one namespace, and `3 * m` beside `3 m` meant two things (F11, probes C1, C21). Python reserves its keywords for the same reason. The quotes keep a body called "A" or "C" possible. | yes |
| D4 | A unit takes at most one slash, and the part below it is one unit with its power or a parenthesised product: `m/s^2`, `J/(kg K)`, `1/(m s)`. `kg/m s` and `1/m s` are refused (E214). | `kg/m s` read as kg·s/m on `main` and `1/m s` as 1/(m·s) on `stop01/language` (F7, probe V5). The SI Brochure (BIPM, 9th edition, 2019, chapter 5) admits a solidus once in a unit, with brackets to remove any doubt. | yes |
| D5 | A reciprocal unit is written `1/s` after its number: `0.1 1/s`, `1 1/s`. The form `rate 1/s` with no number of its own is refused (E215). | With a number always before its unit the grammar stays LL(1) at the number (section 2.6); the alternative reads `1/s` two ways, a number divided by a unit or a unit. `stop01/language`'s `rate 1/s` becomes `rate 1 1/s`. | yes |
| D6 | An angle is a kind of its own: a type carries an angle exponent beside its dimension, so `rad`, `rad/s` and `1/s` are three types (rule S11). | F19, probes V6, V7, review 4.3. The SI counts the radian as dimensionless; the checker tracks it as a kind. Proposals to count plane angle as its own kind (P. Quincey and R. J. C. Brown, "Implications of adopting plane angle as a base quantity in the SI", Metrologia 53, 998, 2016) give the rules used here. | yes |
| D7 | A count is a type of its own: an integer literal with no unit, in a slot that counts (axes, kicks, places, a seed, a quantum number). `kicks 3.7` and `kicks 4.0` are refused (E412). | `kicks 3.7` was rounded to 4 by `int(round(...))` (review 4.3). | no |
| D8 | The Scene's constructs (settings and declarations, 155 building calls) share one generic form, a word followed by a phrase and an optional block. Each construct's form is a signature held as data in the construct table. | The presets make 155 distinct building calls of the Scene (section 2.8). A production per call would make a grammar of several hundred rules that each tier must edit; HCL (HashiCorp, the HCL native syntax specification) gives blocks one syntax and each block type a schema, and Smalltalk-80 (A. Goldberg and D. Robson, *Smalltalk-80: The Language and its Implementation*, 1983, chapter 5) names each argument by the word before it. The table also generates the manual (F20). | no |
| D9 | The checker is a pass of its own over the whole tree, before anything runs; the order of declarations carries no meaning. | F13, probes C4, C6, C24; archive/language.md design goal 1. | no |
| D10 | One namespace holds every declared name except a force's, which is named per body, and an element's, named per table or bench. A name is declared once; a second declaration and shadowing are refused. | F5, F11, probes C5, C22. | no |
| D11 | The header is the `scene` line and an indented block of annotations (description, follow, view, show, strobe, scale, stacked, steps, saved). An annotation changes no Scene call. The tier stays a statement of the model. | Modelica separates a model's annotations from its equations (Modelica Association, *Modelica Language Specification* 3.6, 2023, chapter 18); the preset's hints change nothing in the scene (`preset.py`). The tier refuses statements, so it belongs to the model. | no |
| D12 | `evidence` sets a reading beside a dataset record and judges it in standard uncertainties; `compare` sets two computed values side by side and judges them by the overlap of their ranges. | A measurement proves no range (`docs/guides/data.md`, A0.40); a comparison of two proven ranges is proven. Two verdicts of different standing take two constructs. | no |
| D13 | A dataset record is a primary: `dataset KEY "label"`. Where a value enters a scene, the record enters as its 3σ range (`Measurement.range`, A0.40); a record printed with no uncertainty is refused there (E713). | `docs/guides/data.md`: a figure's range spans 3σ either side where it enters a scene. The plan's `7.342e22 kg from dataset moon.mass` wrote the figure twice. | no |
| D14 | A tier label is one token (`13b`). A number touching a letter elsewhere is refused (`20m`, E106). A name followed by `(` is a call, whatever the space between. | F10, probes V10, C13. Whitespace separates tokens and decides nothing else. | no |
| D15 | Version 1's unit table spells the tonne `tonne`, the day `day` and the dalton `Da`; `t`, `d` and `u` stay names. | Rule D3 reserves each unit's name. `t` for a time and `u` for a speed are names a physics program uses; archive/language.md 6.1 listed `t`, `d` and `u`. | yes |
| D16 | `degrees` stays a second spelling of `deg`, and the printer writes `deg`. The function `degrees(...)` is dropped. | The programs on `main` write `45 degrees`; a unit's name is reserved and cannot also name a function (D3). | no |
| D17 | Every error found is reported, up to 50 a program, each with a code, a span and a help line; parsing recovers at the next line. | F15, probe C2; Elm and Rust (review 11, item 5); panic mode (A. V. Aho, M. S. Lam, R. Sethi and J. D. Ullman, *Compilers*, 2nd edition, 2006, section 4.1.4). | no |
| D18 | A statement is one line. There is no continuation line. | A bracket left open would swallow the rest of the file and defeat recovery at the next line (D17). | no |
| D19 | A program needs exactly one `stop` (E604). | An empty program ran 2 000 000 steps (probe C14, `RUN_STEP_LIMIT`). archive/language.md 6.2 refuses a question no stop reaches; a program is the record of a run, and a run ends where the program says. A part (rule G3) has no stop. | yes |
| D20 | `include` names a part plainly, `include earth`. `tools/world.py pin` writes each part's SHA-256 hash to a lock file beside the programs, `worlds/scene.lock`, and the compiler refuses a part whose content differs from its lock entry, naming both hashes (E702). Revised by the coordinator on accepting part 1 (item 94): the first form wrote the hash in the program. | review 11, item 4 (Dhall's pinned import): a part's text cannot change under a program unseen, so a program and its record reproduce the run bit for bit (archive/language.md 6.3). The lock file keeps the pin exact, and the person writing a program never types a hash, as package managers lock their dependencies. | yes |
| D21 | Removed with `sweep` (2026-12-04). | | |
| D22 | `bend A7.6 0 to 2` writes a bent range with `to`; the pair `(0, 2)` is refused there (E504). | A pair is a vector of two components; a range has two ends. One spelling for each. The writer's `bend A7.6 (0, 2)` becomes `0 to 2`. | no |
| D23 | Removed with `find` (2026-12-04). | | |
| D24 | The extremes of a reading over the run are `max` and `min` after it (`Proton.y max`); `at` after a reading samples it at a moment and binds tighter than `*` and `/`. | archive/language.md 3.10 and 3.12 write `Electron.x.x at 1 us / 1 us` and `exp(-Muon.proper_time at arrival / Muon.lifetime)`, both read with the sample first. | no |
| D25 | `ask angle between A.v and B.v` becomes the function `angle(A.v, B.v)`. | A function needs no reserved words of its own; `between` and `and` stay connectives of the generic form. | no |
| D26 | `watch W: R max` and `watch W: R min` are built. A logged re-opening of Tier 0 adds the Scene call `watch_extremum`, an event located inside the step by the step's own rule, as the watches locate their crossings; build sprints B6 and B33 (section 12) make the call and the row. Recorded by the coordinator on 2026-11-30 (item 94); part 2a's W3 and W11 refused the construct with E224 until this decision. | The top of a throw and the turning point of a swing are the first questions of Tiers 0 and 1 (archive/language.md 3.10). A watch on the velocity's zero finds the moment of a top, and the height there is a second reading at that moment; an extremum of a velocity component lies where the acceleration changes sign, which no watch of the Scene locates. The extremum's event carries the extreme value with its range in one reading. | no |
| D27 | The calls inside a phase follow the printer's groups (I3, K5), and the cutover's bit-for-bit gate decides tier by tier whether they keep each preset's readings. A preset whose readings change is listed in its tier's cutover record, and its order is kept as the preset's (M15). Recorded by the coordinator on 2026-11-30 (item 94). | One order makes the form a function of the program (I3). The gate is the measurement that shows where an order matters to the bits, and the preset's run is the record the program must reproduce (archive/language.md 13). | no |
| D28 | The construct table is a folder, `simulation/language/tables/constructs/`, one file a tier (`tier00.toml`, `tier11a.toml`), where part 2a's I6 named one file. A row lives in the file of the earliest tier it needs. | The build sprints of different tiers then edit different files and run in parallel (section 12). | no |
| D29 | `world.py explain` takes a code or a program: an argument of the letter E and three digits is a code, read as E2 gives; any other argument is a file, read back in sentences, one a line (T4). | One command answers "what does this mean", for a refusal and for a program. A file named `E401` with no extension is read as a code; a path with a folder or an extension is a file. | no |
| D30 | The new compiler is built beside the present one, in `simulation/language_next/`, and replaces it in one commit, the switch (M8), once it passes the corpus. The presets' programs are written as files by the present writer and migrated before the switch. | `simulation/language/` keeps the sandbox's File > Open program... and the coverage run working while the new compiler grows; the switch is one commit so no state holds two compilers that read one file two ways. | no |
| D31 | A program migrated from a preset that has no stop receives no stop the migration invents. The migration lists it, its file is refused with E604 until its tier's cutover writes the stop its lesson reads, and the corpus counts it as "no stop" (M5, M13). | A stop is a fact of the world the program records (D19). A preset with no stop runs in the sandbox until the person pauses it, and in `tools/run_preset.py` to the run's limit of 2 000 000 steps (A0.33); neither is a stop a lesson states. | no |
| D32 | A name that version 1 reserves (D3) is quoted where it names a body, and renamed with the digit 0 appended where it names a let, a param or a label, by the migration (M3). `body A` becomes `body "A"` (`TWO_NORMS_AT_ONCE`, the ampere) and `let g` becomes `let g0` (`LONG_SHOT`, the gram). | A quoted name and a bare name are one name (S2), so quoting keeps every reference. A let, a param and a label take a bare name alone (section 2.2), so the migration renames them, and each rename is listed in its record. | no |
| D33 | Version 1 spells the minute `minute`; `min` is the keyword of the extreme (D24). Found in writing part 2b: part 1 listed `min` both among the keywords (L9) and in the unit table (L12), and L7 classes a keyword first, so `5 min` read as the least value of the number 5. | A token's class comes from the version's fixed lists (section 2.10); one spelling cannot be a unit after a number and a sample after a reading without a rule that reads the token before it. No program of `worlds/` on `main` or on `stop01/integration` writes the minute, and the present writer writes times in seconds, so the migration has no `min` to rewrite. D15 renamed the tonne and the day for the same reason. | yes |
| D34 | Every word of the scene language is one token: a word slot's value is one identifier, `velocity_verlet`, `explicit_euler`, `symplectic_euler` (owner's ruling, note 161). The two-word spelling `velocity verlet` is refused (E225). The engine keeps its strings: the lowering maps a word to the Scene's string through the construct table's `engine` column. | An identifier is one token in every position, so a word slot reads as the lexer gives it, with no phrase matched across tokens. A word of two words was the one case where a slot took more than one token, and it was the only place the grammar's phrase needed a rule of its own. | yes |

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
| the five silent errors the review found (F1 to F5) | rules S50 to S56 (F5), L13 and L15 (F2, F3), part 2 (F1, F4) | none for the builder: each is a rule of the checker or of the printer. |

## 1. The lexical grammar

### 1.1 Characters and lines

L1. A program is a text in UTF-8. Its first line that holds a token is its header, `scene "title"` or `part "title"`.

```
scene "A fall"
```

accepted.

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
grain.scene:3:12-12: error E102: the character 'µ' (U+00B5) is not part of the language outside a string or a comment (rule 3.1).
  help: write the micro prefix as u: 3 um.
```

L3. A comment runs from `#` to the end of its line. A line that holds only a comment, or only spaces, is a blank line:
it opens and closes no block. The lexer keeps each comment as trivia attached to the token after it (or to the line
before it, at the end of a block), so the printer can write it back (F17). The parser does not decide on trivia, and it
carries each comment into the tree on the node its token begins (a `comments` field, compared by K2). Spaces and blank
lines are not kept in the tree.

L4. Indentation is by spaces. A tab anywhere outside a string or a comment is refused at its column (E103), the
indentation included (the fix of F9: the check reads the line as written).

```
...
body Ball
  place 20 m
```

accepted. Refused (a tab before `x`):

```
...
body Ball
	x 20 m
```

```
ball.scene:3:1-1: error E103: a tab is not whitespace in this language (rule 3.3).
  help: indent with spaces; the block's lines start at one column.
```

L5. The indentation of a line is the number of spaces before its first token. The lexer keeps a stack of open indents,
starting at 0, and follows Python's rule (*The Python Language Reference*, section 2.1.8): a line indented deeper than
the top of the stack pushes its indent and emits INDENT. A line indented less pops every deeper indent, emitting one
DEDENT for each, and must then match the new top (E104). At the end of the file the lexer emits NEWLINE if the last line
lacked one, a DEDENT for each open indent, and EOF.

```
...
body Ball
  place 20 m
  velocity 0 m/s
```

accepted. Refused:

```
...
body Ball
    x 20 m
  velocity 0 m/s
```

```
ball.scene:4:3-10: error E104: this line's indent, 2 spaces, matches no open block (the blocks open at 0 and 4) (rule 3.3).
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
unit table (L12), and a NAME otherwise. NEWLINE, INDENT, DEDENT and EOF come from the line rules (L5, L6).

Ties and their outcomes: `1e3` matches NUMBER and LABEL with three characters each, and is a NUMBER; `14e` matches
LABEL with three characters and NUMBER with two, and is a LABEL; `A5.27` is an ASSUMPTION, longer than the identifier
`A5`; `A5.x` is the identifier `A5`, the operator `.` and the identifier `x`.

L8. A NUMBER is kept as the text written, so the checker reads it exactly as a decimal (A0.6). It has no sign: `-2`
is the operator `-` and the number `2`. A NUMBER with no `.` and no exponent is an integer literal; in a counting slot
it is a count (D7, rule S14).

L9. The keywords are reserved: a bare name may not be one (D3, rule S2).

```
scene part tier let param include bend model watch stop ask evidence compare laws film shot caption
on off from to at when with as by in over reaches meets max min each between and against
dataset quoted exactly
```

`still` is a contextual keyword: it acts as a keyword only in `still at T` (the film's still), and as a name elsewhere
(docs/language/specification.md, rule 3.6).

The words that begin the Scene's constructs (`body`, `mass`, `planet`, `spring` and the rest of the construct table,
section 2.8) are names. The construct table grows with the tiers and its words stay free. A program may name a let
`spring`, and the checker reads the word at a line's start against the table and a word inside a phrase against the
construct's signature (rule G19).

L10. A STRING is written on one line between double quotes. Inside it `\"` is a quotation mark and `\\` a backslash. Any
other backslash is refused (E105), so a later version may give escapes a meaning.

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
plank.scene:2:51-52: error E105: \' is no escape of a string; a string knows \" and \\ (rule 3.8).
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
  place 20m
```

```
ball.scene:3:9-11: error E106: "20m" joins a number to a letter (rule 3.5).
  help: put a space between the number and its unit: 20 m.
```

### 1.3 Units

L12. A unit is a UNIT token or a product of them, written after a number or a vector (rule G18). The unit table of a
version is data, one row a unit: its name, its dimension (the engine's `Dimension` over mass, length, time, current
and temperature), its angle exponent (rule S11), its scale to SI and the source of the scale. A scale is an exact
rational number, or a proven enclosure where the factor is irrational (the degree, π/180, through the engine's
`angles.degrees`), or a measured figure with its range (the dalton, CODATA 2022). Version 1's table:

| Unit | Dimension | Angle | Scale to SI | Source of the scale |
|---|---|---|---|---|
| `m`, `km`, `cm`, `mm`, `um`, `nm` | length | 0 | 1, 10³, 10⁻², 10⁻³, 10⁻⁶, 10⁻⁹ | the SI prefixes, exact |
| `s`, `ms`, `us`, `ns`, `ps` | time | 0 | 1, 10⁻³, 10⁻⁶, 10⁻⁹, 10⁻¹² | exact |
| `minute`, `h`, `day` | time | 0 | 60, 3600, 86 400 | the SI Brochure's table 8, exact; the minute spelled `minute` (D33) |
| `kg`, `g`, `tonne` | mass | 0 | 1, 10⁻³, 10³ | exact |
| `Da` | mass | 0 | 1.660 539 068 92 × 10⁻²⁷ with σ 0.000 000 000 52 × 10⁻²⁷ | CODATA 2022, measured; enters as its 3σ range (D13) |
| `N`, `J`, `W` | kg m s⁻², kg m² s⁻², kg m² s⁻³ | 0 | 1 | exact |
| `eV` | kg m² s⁻² | 0 | 1.602 176 634 × 10⁻¹⁹ | exact since the SI of 2019 |
| `C`, `A`, `V`, `T` | A s, A, kg m² s⁻³ A⁻¹, kg s⁻² A⁻¹ | 0 | 1 | exact |
| `K` | temperature | 0 | 1 | exact |
| `rad` | none | 1 | 1 | exact |
| `deg`, `degrees` | none | 1 | π/180 | a proven enclosure, `mathematics.angles.degrees` |
| `mph` | length / time | 0 | 0.447 04 | the mile of 1609.344 m over 3600 s, exact |
| `c` | length / time | 0 | 299 792 458 | exact by the SI's definition of the metre |

A row is added by the version that needs it. A version adds rows and removes none, so a program of an earlier version
reads the same units (D1). The table holds no `t`, `d` or `u` (D15), and no `min`, a keyword (D33).

L13. The scale of a written unit is the product of its parts' scales raised to their powers. The checker computes the
rational part exactly (as a fraction: `km/h` is 5/18) and applies it to the number's text once: a power of ten shifts
the decimal point and adds no rounding. Another rational multiplies the decimal by the engine's arithmetic, whose
rounding enters the range (probe V15: 10 km/h is 2.7777777777777777 m/s with radius 4.4 × 10⁻¹⁶ m/s). The irrational and
measured parts multiply after, each once, with their ranges. `1 deg/s` is π/180 rad/s, an angular speed (the fix of F3,
probe V7); `1 deg^2` is (π/180)² rad², an angle squared (probe V6).

```
...
body Wheel
  mass 2 kg
  shape disc 0.3 m
  angular_velocity 90 deg/s
```

accepted: the omega is 1.5707963267948966 rad/s with its range. Refused, on `main` read as an angle with no rate (V7):

```
...
body Wheel
  mass 2 kg
  shape disc 0.3 m
  angular_velocity 90 deg
```

```
wheel.scene:5:9-14: error E401: an omega is in rad/s (an angle over a time), and Wheel's omega, 90 deg, is an angle (rule 5.5).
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
far.scene:2:11-17: error E107: 1e400 m is beyond binary64's largest number, 1.7976931348623157e308 m (A0.2) (rule 3.7).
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
mass.scene:2:12-27: error E402: the radius 0.5 m is a length, and the value 0.17 kg is a mass (rule 5.5).
  help: give the radius in the value's dimension: 0.17 kg +- 0.5 g.
```

## 2. The syntactic grammar

### 2.1 Notation

The grammar is written in the EBNF of ISO/IEC 14977: `=` defines, `|` separates alternatives, `[ ]` is optional, `{ }`
repeats zero or more times, `(* *)` is a comment, and items in sequence stand side by side. A terminal in double quotes
is a reserved keyword or an operator (`"on"`, `"("`). A terminal in single quotes is a name with that text, which the
grammar expects at that place and the lexer leaves unreserved (`'error'`). NAME, UNIT, NUMBER, LABEL, STRING,
ASSUMPTION, NEWLINE, INDENT, DEDENT and EOF are the tokens of section 1. INTEGER is a NUMBER with no `.` and no
exponent, and ONE is a NUMBER whose text is `1`.

The grammar has two levels. Level 1, sections 2.2 to 2.6, is what the parser accepts: the language's own statements
in full, and one generic form for every construct of the Scene. Level 2, section 2.8, is the construct table: each
construct's signature, a production over words and typed holes that the checker matches against the generic form's
phrase. The parser accepts every program that level 1 derives; the checker refuses a phrase that no signature of its
word derives (E220).

### 2.2 Programs and statements

```ebnf
file          = ( scene_file | part_file ) EOF ;
scene_file    = header { statement } ;
part_file     = "part" STRING NEWLINE { statement } ;
header        = "scene" STRING NEWLINE [ block ] ;          (* the block holds the annotations, section 2.7 *)

statement     = tier | let | param | include | bend | model_error | laws
              | watch | stop | ask | evidence | compare
              | film | shot | caption | still
              | construct ;

tier          = "tier" ( INTEGER | LABEL ) NEWLINE ;
let           = "let" NAME "=" expr NEWLINE ;
param         = "param" NAME "=" expr "in" "[" expr "," expr "]" [ "as" STRING ] NEWLINE ;
include       = "include" NAME [ "with" binding { "," binding } ] NEWLINE ;
binding       = NAME "=" expr ;
bend          = "bend" ASSUMPTION phrase NEWLINE ;
model_error   = "model" 'error' STRING expr "by" STRING "from" STRING NEWLINE ;
laws          = "laws" NAME { NAME } NEWLINE ;

film          = "film" [ 'fps' INTEGER ] [ 'size' INTEGER 'x' INTEGER ] NEWLINE ;
shot          = "shot" 'layout' NAME "from" expr "to" expr 'seconds' NUMBER NEWLINE ;
caption       = "caption" "at" expr STRING NEWLINE ;
still         = "still" "at" expr NEWLINE ;
```

G1. A file is a scene or a part. A scene file is a whole world: its header, its statements, its stop. A part file is a
piece a scene includes (rule S44): its statements, with no header, no tier and no stop.

G2. A scene file's first statement after the version is its header, `scene STRING`, with an optional block of
annotations (section 2.7).

```
scene "Ball dropped from 20 m"
  view vertical
  follow Ball
tier 0
```

accepted. Refused (the tier before the header):

```
tier 0
scene "Ball dropped from 20 m"
```

```
drop.scene:1:1-4: error E201: a scene file opens with its header, scene "title"; found tier (rule 4.3).
  help: move the scene line to the top.
```

G3. A part file opens with `part STRING` and holds no `scene`, `tier`, `stop`, `sweep`, `include` or annotation
(E202). A part is a template whose `param`s are its arguments (rule S44).

```
part "The Earth, a body of the solar system"
param place = (1.496e11, 0) m in [(1.4e11, 0) m, (1.6e11, 0) m]
body Earth
  gm 3.986004418e14 m^3/s^2 +- 8e5 m^3/s^2
  place place
```

accepted. Refused:

```
part "The Earth"
stop at 1 day
```

```
earth.scene:2:1-4: error E202: a part holds no stop; the scene that includes it says when it ends (rule 4.3).
  help: remove the stop line from the part.
```

G4. A tier line names a tier of the ladder (`physics/tiers.py`, `LABELS`) by an INTEGER or a LABEL (L11): `tier 5`,
`tier 13b`. Rule S30 checks the label against the ladder.

G17. The film statements, `film`, `shot`, `caption` and `still`, say how a run is shown (section 3.9). `fps`, `size`,
`x`, `layout` and `seconds` are names with those texts that the grammar expects at their places, and stay unreserved.
A part file holds none (E202), as it holds no stop: the scene that includes it says how it is shown.

```
...
body Ball
  place 20 m
  acceleration -9.8 m/s^2
film fps 30 size 1280 x 720
shot layout plane from 0 s to 2.02 s seconds 8
stop at 2.02 s
```

accepted.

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
```

G5. A watch is a question the run asks as it goes. It may carry a label before a colon; `stop when LABEL` and a moment
`at LABEL` name it. Its condition is a crossing (`reaches`), a meeting of two bodies (`meets`, on an axis), or an
extreme (`max`, `min`).

```
...
body Ball
  place 20 m
  acceleration -9.8 m/s^2
watch landing: Ball.x reaches 0 m
stop when landing
```

accepted. Refused:

```
...
watch landing Ball.x reaches 0 m
```

```
drop.scene:2:15-18: error E203: in a watch, a label is followed by a colon; found Ball after the label landing (rule 4.4).
  help: write watch landing: Ball.x reaches 0 m.
```

G6. An `ask` names a value the run gives, with an optional label before `=`, an optional text after `as` and an
optional variant, `with SWITCH on|off`, which asks it again of the scene with one switch changed (archive/language.md decision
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
moon.scene:2:61-72: error E204: evidence sets a prediction against a dataset record; found a value (rule 4.4).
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
axes 2
force push on Cart = (200, 0) N from 0 s to 2 s
spring Leash between Dog and Post
  stiffness 40 N/m
  rest_length 1.5 m
clock register 0.1 s places 23
integrator velocity_verlet
```

Each line is a construct: `force` with the phrase [push, on, Cart, =, (200, 0) N, from, 0 s, to, 2 s];
`integrator` with the phrase [velocity_verlet].

G9. A NAME in a phrase is a word when the token after it does not continue an expression. It begins an expression when
the token after it is `(`, `.`, `[`, `^`, `*`, `/`, `+`, `-`, `at`, `max` or `min`. `polar(20 m/s, 45 deg)` and
`Rod.end` are expressions; `velocity_verlet` is a word. A lone word in a slot that takes a value is a reference to a
name (a let, a param or a body). In a slot that takes a word it is that word (rule S3).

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
clock.scene:2:22-23: error E215: a number after a quantity begins its reciprocal unit, as in 1/s; found 23 (rule 4.4).
  help: separate the two values with the signature's word: clock register 0.1 s places 23.
```

### 2.5 Expressions, readings and records

```ebnf
expr          = term { ( "+" | "-" ) term } ;
term          = unary { ( "*" | "/" ) unary } ;
unary         = "-" unary | power ;
power         = postfix [ "^" exponent ] ;
exponent      = [ "-" ] NUMBER | "(" [ "-" ] NUMBER [ "/" NUMBER ] ")" ;
postfix       = primary reading_tail [ sample ] ;
sample        = "at" moment | "max" | "min" ;
moment        = "each" NAME | primary reading_tail ;
primary       = NUMBER [ unit ] [ uncertainty ]                  (* a number, or a quantity *)
              | NAME [ arguments ]                              (* a name, or a call *)
              | STRING                                         (* a quoted name *)
              | "(" component { "," component } ")" [ unit ]   (* a parenthesis, or a vector *)
              | record ;
arguments     = "(" [ argument { "," argument } ] ")" ;
argument      = NAME ( "=" expr | expr_after_name ) | expr_not_name ;
record        = "dataset" NAME STRING ;
component     = expr [ "to" expr ] ;                            (* a component of a vector; the ends form (parity cause B) *)
uncertainty   = "+-" NUMBER [ unit ] | "(" ( "quoted" | "exactly" | NUMBER "to" NUMBER ) ")" ;   (* K3 *)

(* The left-factored forms the parser uses where a NAME has been read (section 2.10); they build the nodes of the
   productions above and have no node of their own. *)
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
mu.scene:2:12-17: error E214: kg/m s reads two ways, kg s/m or kg/(m s) (rule 4.4).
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
| show | `show <word> { , <word> }`, each of `position`, `displacement`, `velocity`, `acceleration`, `forces`, `components`, `time_graphs`, `orbit`, `handedness`, `error_graph`, `compare_steps` | `shows` (`SHOWS`; "time graphs" is written `time_graphs`) |
| strobe | `strobe <time>` | `strobe` |
| scale | `scale y <number>` | `y_scale`, the plane view draws y that many times taller than x (a 50 m fall beside kilometres); the numbers stay in metres |
| stacked | `stacked` | `stacked` |
| steps | `steps <time> { , <time> }` | `compare`, the step sizes run side by side |
| saved | `saved <text>` | `saved`, the key of a saved run in `simulation.presets.saved_runs` |
| no evidence | `no_evidence <text>` | `no_evidence`, the reason a preset with no `evidence` line has none (§12.5, B40b) |

The preset's `tier` is the program's tier (rule S30). Its `evidence` is the program's `evidence` lines (rule S25). Its
`key` is the file's name without `.scene`. Its `explainer` is found by the key, as now. The default of each annotation
is the `Preset` constructor's default; `view` has none there, and the checker fills it from the axes (rule S34).

### 2.8 The construct table

Each row is a construct of the Scene: its word, its signature, the tier it needs (rule S30), and the Scene call it
lowers to. The table is data in `simulation/language/` (part 2 gives its file), and the manual's section on the
constructs is generated from it (F20).

A signature is written with the construct's word first, then its phrase: plain words are words of the phrase; `<name>`
declares a new name; `<body>`, `<field>`, `<system>`, `<grid>`, `<string>` refer to a declared name of that kind;
`<time>`, `<length>`, `<mass>` and the like are quantities of that dimension; `<vector X>` is a vector of the scene's
axes in X's dimension, or a scalar on a line; `<count>` is a count (D7); `<switch>` is `on` or `off`; `<word: a | b>` is
one of the words listed; `[ ]` is optional and `{ }` repeats. A construct with a block lists its properties after
"with": each property is itself a signature. A slot without a stated type takes the type of the Scene parameter it
fills, as the Scene validates it. The table's file records each. In the table's file (I6) a hole names its slot
(`<start>`) and the slot's type stands in `slots` (`slots.start = { type = "quantity s" }`).

The signatures in this section and in the manual write each hole by its slot's type (`<time>`), as the manual is
generated from the rows (T10). The matcher binds a hole to the slot it names.

The tier column is the earliest tier among the presets that make the call, read from `simulation/presets/tier*.py` on
2026-11-30 (155 distinct building calls), and the tier of `FEATURE_TIERS` in `compile.py` where the two differ. The
build sprint of each tier checks its rows against the tier's registry (`physics/assumptions`), so each tier in the table
is an estimate until that sprint.

Tiers 0 to 2: bodies, settings, schedules.

| Word | Signature | Tier | Scene call |
|---|---|---|---|
| axes | `axes <count>` | 0; 1 above one axis (A1.14) | `set_axes` |
| step | `step <time>` | 0 | `set_step_size` |
| integrator | `integrator <word: explicit_euler \| symplectic_euler \| velocity_verlet>` | 0; 5 for the last two (A5.7) | `set_integrator` |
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
| restitution | `restitution <number>` \| `restitution between <body> and <body> with <number>` | 7 (A7.9); 4 for a pair | `set_restitution`, `set_pair_restitution` |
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
| spacetime | `spacetime <name>` with `theory general_relativity`, `tolerance` | 15b | `set_spacetime` |
| source | `source <name>` with `mass`, `place`, `spin`, `charge`, `radius` | 15b | `add_source` |
| geodesic | `geodesic <name>` with `place`, `velocity` | 15b | `add_geodesic_body` |
| light_ray | `light_ray <name>` with `place`, `direction` | 15b | `add_light_ray` |

Three building calls of the presets have no row: `set_mass`, `set_position` and `set_velocity` change a body made
earlier in the build, and a program writes the body's property once. Two presets call `run` inside their build to
prepare a state (a gas run forward before it is reversed). The program writes the action with `from <time>`, and part 2
gives its lowering (run to the time, then make the call).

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
| 1. `statement` | 18 keyword statements; `construct` | the first token: each keyword begins its own statement, and NAME begins `construct`. The FIRST sets are disjoint. |
| 2. `file` | `scene_file`; `part_file` | `"scene"` or `"part"` after the version line. |
| 3. `watch`, after `"watch"` NAME | a label; a reading | `":"` gives the label; FIRST(`reading_tail condition`) = {`"."`, `"["`, `"reaches"`, `"meets"`, `"max"`, `"min"`}, disjoint from {`":"`}. The review's LL(2) place, left-factored. |
| 4. `ask`, after `"ask"` NAME | a label; an expression | `"="` gives the label; FIRST(`expr_after_name`) ∪ FOLLOW(`ask_body`) = {`"("`, `"."`, `"["`, `"at"`, `"max"`, `"min"`, `"^"`, `"*"`, `"/"`, `"+"`, `"-"`, `"as"`, `"with"`, NEWLINE} holds no `"="`. Left-factored. |
| 5. `argument`, after NAME | named; positional | `"="` against FIRST(`expr_after_name`) ∪ {`","`, `")"`}. Left-factored. |
| 6. `primary`, NAME | a call; a name | `"("` gives the call (D14). |
| 7. `primary`, NUMBER | a unit; an uncertainty; the end | FIRST(`unit`) = {UNIT, ONE}; FIRST(`uncertainty`) = {`"+-"`, `"("`}. No UNIT, ONE, `"+-"` or `"("` follows a quantity elsewhere in the grammar, so one token decides. The review's LL(3) for `(quoted)` is LL(1): after `"("`, `"quoted"`, `"exactly"` or NUMBER (the ends form, K3) decides. |
| 8. `unit`, after `unit_product` and `"/"` | the unit's slash; a division | the token after the slash: UNIT gives the unit; `"("` followed by UNIT gives the unit; any other token gives a division, since no expression begins with a UNIT. LL(3) at this place. |
| 9. a phrase, after an expression | the expression goes on; a new item | the expression goes on wherever its grammar allows (`"-"`, `"("` after a name or a number, ONE after a number); two expressions in a row are refused (G10). |
| 10. a phrase, after NAME | a word; an expression | FIRST(`expr_after_name`) without the empty string = {`"("`, `"."`, `"["`, `"at"`, `"max"`, `"min"`, `"^"`, `"*"`, `"/"`, `"+"`, `"-"`}; any other token ends the word. |
| 11. `sweep`, after the first value | a list; a range; the end | `","`, `"to"` or NEWLINE. |
| 12. `moment` | `"each"` NAME; a primary | `"each"` against FIRST(`primary`) = {NUMBER, NAME, STRING, `"("`, `"dataset"`}. |
| 13. `condition` | four forms | `"reaches"`, `"meets"`, `"max"`, `"min"`. |

The review's seven places (review 3.2) are decided as follows: the watch's and the ask's labels by left factoring
(places 3 and 4); `(quoted)` by one token (place 7). A unit after a number by the token's class, which the lexer gives
from the version's fixed table (place 7). The slash by LL(3) (place 8). A call and a tier label by tokens with no column
test (place 6 and rule L11).

## 3. The static semantics

### 3.1 The checker

S1. The checker reads the whole tree before anything runs (D9), in five passes, each over every statement:

1. Expansion: each `include` is replaced by its part's statements with the bindings applied (S44). Each `sweep` is
   recorded with its members, and the checker checks the program once for its first member and once for each member
   whose values change a type, a count or a tier (S41).
2. Declarations: every name the program declares enters its namespace (S4).
3. References and types: every name used is resolved (S3, S5), every expression is typed bottom-up (S10 to S19), and
   every construct's phrase is matched against its signatures (E220).
4. Axes, tiers and bends: the scene's axis count (S34), the tier each construct needs against the program's (S30 to
   S33).
5. Counts and defaults: the repeated-statement rules (S50 to S56), then a default record for every slot left unstated
   (S35, S36).

A pass reports every error it finds and goes on (section 4). The lowering runs only on a program with no error. The
order of statements in the file changes no check; it orders the Scene's calls where time orders them (part 2).

A program in this section's examples is refused by the rule it illustrates alone; its other lines are correct.

### 3.2 Names and scope

S2. A bare name may not be a keyword (E302), a unit of the version's table (E303) or a function's name (E304), so `3
m` and `3 * m` cannot mean two things (D3, F11, probes C1 and C21). A quoted name may be any text, and a quoted name
and a bare name with the same text are one name: `"Ball"` is `Ball`.

```
...
let g0 = surface_pull(earth)
body "A"
  place 0 m
```

accepted. Refused:

```
...
let g = 9.8 m/s^2
```

```
g.scene:2:5-5: error E303: g is the symbol of the gram, a unit, and cannot name a let (rule 3.6).
  help: choose another name, such as g0 or pull; a unit's symbol is reserved in the language.
```

S3. A name used in an expression, or alone in a slot that takes a value, refers to a name the program declares
anywhere in the file (D9): a name may be used above its declaration (the fix of probe C4). A lone word in a slot that
takes a word is that word, checked against the slot's list (E413). A name the program does not declare is refused
(E305), with the nearest declared name by edit distance where one lies within two edits.

```
...
axes 2
force push on Cart = (200, 0) N from 0 s to 2 s
body Cart
  mass 20 kg
  place (0, 0) m
```

accepted: the force names the body declared below it. Refused (probe C6):

```
...
ask Nobody.v at 3 s
```

```
nobody.scene:2:5-10: error E305: Nobody is no name this program declares (rule 5.3).
  help: declare a body Nobody, or name one the program declares: Cart.
```

S4. One namespace holds every name a program declares: bodies and every construct that declares a `<name>`, watch
labels, ask labels, lets and params (D10). Two namespaces are kept per owner: a force's, a torque's and a drive's names
are per body, so `force push on Cart` and `force push on Car` are two forces (archive/language.md 3.4). An element's
name is per optical table or wave bench. A name declared twice in one namespace is refused at its second declaration,
with the first as a secondary span (E301): a duplicate watch label (probe C5), a let redefined (probe C22), a body named
as a let.

The language has no nested scope. A part's names join the including program's namespace (S44), so nothing can shadow a
name.

```
...
axes 2
watch top: Ball.v.y reaches 0 m/s
watch landing: Ball.y reaches 0 m
```

accepted. Refused (probe C5):

```
...
axes 2
watch landing: Ball.y reaches 0 m
watch landing: Ball.y reaches 1 m
```

```
twice.scene:4:7-13: error E301: landing is declared twice, as a watch at line 3 and as a watch at line 4 (rule 6.1.5).
  3 | watch landing: Ball.y reaches 0 m
    |       ------- first declared here
  help: give the second watch its own label, such as landing_1m.
```

S5. A reference must name a declaration of the kind its slot takes: a body where a force acts, a watch where a stop
waits, a param where `find` and `sweep` search, a system where a twin stands (E306).

```
...
axes 2
watch landing: Ball.y reaches 0 m
stop when landing
```

accepted. Refused:

```
...
stop when Ball
```

```
stop.scene:2:11-14: error E306: stop when waits for a watch, and Ball is a body (rule 6.1.5).
  help: name a watch's label: watch landing: Ball.y reaches 0 m, then stop when landing.
```

S6. A reading's head is a body, an event (a watch's label, or an `event` of Tier 13b) or a system. Its members are the
reading table's for that kind. For a body: `x`, `v` and `a` (vectors, or scalars on a line), each followed by an axis
name `x`, `y` or `z` of the scene's axes, `mass`, `charge`, `proper_time` (Tier 13b) and `lifetime` (Tier 13b). For an
event: `time`, and an index `[k]`, the k-th occurrence from 1.

A member the kind lacks is refused, with the members it has (E307). An axis beyond the scene's is refused (E308). The
review found `Ball.v.y` resolved by text comparison, with no check of the axis (review 4.2).

```
...
axes 2
body Ball
  place (0, 20) m
watch landing: Ball.y reaches 0 m
```

accepted. Refused (the scene has two axes):

```
...
axes 2
body Ball
  place (0, 20) m
watch landing: Ball.z reaches 0 m
```

```
ball.scene:5:21-21: error E308: z is no axis of this scene, which has two axes, x and y (A1.14) (rule 5.3).
  help: watch Ball.y, or give the scene three axes.
```

S7. A reading is a value of the run. It may stand in an `ask`, a `compare`, an `evidence`, a `find` and a watch's
condition. In a slot of the model (a body's property, a let, a param, a force) it is refused (E309), since the model is
fixed before the run.

```
...
ask period = 2 * (swing[2].time - swing[1].time)
```

accepted. Refused:

```
...
let period = 2 * (swing[2].time - swing[1].time)
```

```
period.scene:2:19-31: error E309: swing[2].time is known after the run, and a let holds a value fixed before it (rule 5.3).
  help: ask for it: ask period = 2 * (swing[2].time - swing[1].time).
```

S8. A let's value may use other lets, in any order; the lets form a graph with no cycle (E310). The checker evaluates
them in an order that puts each after the lets it uses.

```
...
let reach = 2 * height
let height = 20 m
```

accepted. Refused:

```
...
let a = b + 1 m
let b = a
```

```
cycle.scene:2:9-9: error E310: the lets a and b are defined through each other: a uses b, b uses a (rule 5.4).
  help: give one of them a value that uses neither.
```

### 3.3 Types

S10. Every expression has a type, found bottom-up from its leaves with no unknowns to solve: the language has no user
functions, so Kennedy's inference by unification (A. Kennedy, "Dimension types", ESOP 1994, LNCS 788) reduces to
synthesis. The types of version 1:

| Type | Values | Written |
|---|---|---|
| Q(D, k) | a quantity: a range with dimension D and angle exponent k | `20 m`, `45 deg`, `0.1 1/s` |
| V(n, D, k) | a vector of n components, each a Q(D, k) | `(3, 4) m`, `polar(20 m/s, 45 deg)` |
| Count | a whole number that counts | `23` in `places 23` |
| Switch | on or off | `on` |
| Word(S) | one of the words of the set S | `elastic` |
| Ref(K) | a declared name of kind K | `Cart` in `on Cart` |
| Text | a string | `"the plank"` |
| Record(D, k) | a measurement of a dataset, with its σ | `dataset BALMER_1885 "Balmer's constant b"` |
| Event | a watch's occurrences, or one of them | `landing`, `swing[2]` |
| Error | the type of an expression already refused; it absorbs every operation, so one fault is reported once | |

D is an element of the free abelian group on the engine's five base dimensions (`mathematics.quantity.Dimension`:
length, time, mass, temperature, current), written multiplicatively. K is an integer.

S11. The operations on quantities, with D₁, D₂ dimensions, k₁, k₂ angle exponents and n an integer literal:

| Expression | Requires | Type |
|---|---|---|
| a + b, a − b | a, b : Q(D, k) | Q(D, k) |
| a · b | a : Q(D₁, k₁), b : Q(D₂, k₂) | Q(D₁D₂, k₁ + k₂) |
| a / b | a : Q(D₁, k₁), b : Q(D₂, k₂) | Q(D₁/D₂, k₁ − k₂) |
| a ^ n | a : Q(D, k) | Q(Dⁿ, nk) |
| −a | a : Q(D, k) | Q(D, k) |

A sum of two types that differ is refused at the operator, both operands named with their units (E409; probe V13).
An angle is a kind of its own (D6): `rad` and `deg` give k = 1, so 3 rad/s is Q(s⁻¹, 1) and 0.1 1/s is Q(s⁻¹, 0), two
types. An angle exponent is removed only by a division the program writes, by a quantity of an angle's unit: the
speed of a point on a wheel is `omega * r / 1 rad`, which states the step v = ωr takes when it reads the radian as
one.

```
...
axes 2
let omega = 3 rad/s
let r = 0.3 m
body Rim
  velocity (omega * r / 1 rad, 0 m/s)
```

accepted: v is 0.9 m/s. Refused:

```
...
axes 2
body Rim
  velocity (omega * r, 0 m/s)
```

```
rim.scene:4:5-22: error E403: the components of this vector differ in type: omega * r is m rad/s, an angular speed
  times a length, and 0 m/s is m/s (rule 5.3).
  help: divide by the radian to read the angle as a number: omega * r / 1 rad.
```

S12. A unit's type is its row's dimension and angle exponent (L12), raised and multiplied as written. A quantity with
an uncertainty has the type of its value, and the radius must have that type (E402, rule L15). The type of `(quoted)`
is the value's.

S13. A vector literal of n ≥ 2 components has type V(n, D, k) where every component has type Q(D, k) once the unit after
the parenthesis multiplies it. Components of different types are refused (E403). The operations on vectors:

| Expression | Requires | Type |
|---|---|---|
| u + w, u − w | u, w : V(n, D, k) | V(n, D, k) |
| a · u, u · a | a : Q(D₁, k₁), u : V(n, D₂, k₂) | V(n, D₁D₂, k₁ + k₂) |
| u / a | as above | V(n, D₂/D₁, k₂ − k₁) |
| −u | u : V(n, D, k) | V(n, D, k) |

A product or quotient of two vectors, a quantity over a vector and a vector's power are refused (E404): `dot`,
`cross` and `norm` say which product is meant (S17). Two vectors of different n in one operation are refused (E410).

```
...
axes 2
let p = (3, 4) m
let d = norm(p)
```

accepted: d is 5 m. Refused:

```
...
axes 2
let p = (3, 4) m
let d = p * p
```

```
p.scene:4:11-11: error E404: this product of vectors has no single meaning: p is a vector of 2 components in m (rule 5.3).
  help: write dot(p, p) for the scalar product, or cross(p, p) in three axes.
```

S14. A count is an integer literal with no unit (L8), or a let or a param whose value is a count. A slot marked
`<count>` takes a count alone (D7); a decimal, a quantity or an arithmetic expression is refused there (E412). A
count may stand where a dimensionless quantity is wanted, as Q(1, 0); the reverse is refused.

```
...
axes 2
path Wheel
  kind polygon
  centre (0, 0) m
  radius 1 m
  period 2 s
  kicks 8
```

accepted. Refused (the review's `kicks 3.7`, rounded to 4 on `main`):

```
...
  kicks 3.7
```

```
wheel.scene:8:9-11: error E412: kicks is a count, and 3.7 is a decimal (rule 5.5).
  help: write a whole number of kicks, such as 4.
```

S15. A switch slot takes `on` or `off` (E418). A word slot takes a word of its set, which the error lists (E413).

```
...
collisions elastic
```

accepted. Refused:

```
...
collisions bouncy
```

```
c.scene:2:12-17: error E413: collisions takes one of elastic, stick, contact and none; found bouncy (rule 5.5).
  help: write collisions elastic for a bounce that keeps the energy.
```

S16. A record `dataset KEY "label"` has type Record(D, k), D the measurement's dimension and k its angle exponent
(0 unless the dataset states an angle's unit). The key must name a dataset of `simulation/datasets` (E711) and the
label a measurement in it, the error listing the labels (E712). In `evidence` a record stays a Record. In a slot
that takes a quantity it enters as its 3σ range (`Measurement.range`, A0.40; D13): a measurement printed with no
uncertainty has no range there (E713), and an upper limit is refused there (E714).

```
...
body Electron
  mass dataset CODATA_2022 "electron mass"
```

accepted where the dataset holds that label with its σ. Refused, a historical statement with no σ as a mass:

```
...
body Moon
  mass dataset NEWTON_PRINCIPIA "the Moon's mass, Book III"
```

```
moon.scene:3:8-59: error E713: the measurement "the Moon's mass, Book III" was printed with no uncertainty, and a
  value that enters a scene needs its range (A0.40) (rule 6.6.4).
  help: use a measurement with its σ, or write the value with a range the program states: 7.3e22 kg +- 0.1e22 kg.
```

S17. A call's arguments are typed against the function's signature in the function table, and the call takes the
result's type. Version 1's functions:

| Function | Arguments | Result | Tier |
|---|---|---|---|
| `polar(r, θ)` | r : Q(D, k), θ : Q(1, 1) | V(2, D, k) | 1 (two axes) |
| `sqrt(a)` | a : Q(D, k), every exponent of D and k even | Q(D^½, k/2) | 0 |
| `sin(θ)`, `cos(θ)`, `tan(θ)` | θ : Q(1, 1) | Q(1, 0) | 0 |
| `exp(a)`, `log(a)` | a : Q(1, 0) | Q(1, 0) | 0 |
| `norm(u)` | u : V(n, D, k) | Q(D, k) | 1 |
| `dot(u, w)` | u : V(n, D₁, k₁), w : V(n, D₂, k₂) | Q(D₁D₂, k₁ + k₂) | 1 |
| `cross(u, w)` | u, w as for `dot`, n = 3 | V(3, D₁D₂, k₁ + k₂) | 6 |
| `angle(u, w)` | u : V(n, D₁, k₁), w : V(n, D₂, k₂) | Q(1, 1) | 11d |
| `surface_pull(p)` | p : Word(the planets of `uniform_field.PLANETS`) | Q(m s⁻², 0) | 0 (A5.27) |

A constant is a row with no arguments and `constant = true`, and with a `source`. Write its name without parentheses;
the parser reads a bare constant as a call with no arguments. A unit follows a number only, so `pi * 1 rad/s`
is an angular speed. Version 1 has one constant:

| Constant | Result | Value | Source |
|---|---|---|---|
| `pi` | Q(1, 0) | binary64 `math.pi`, ± half an ulp: the range holds π | `mathematics.angles.PI` |

A wrong argument is refused with the argument's span and the type wanted (E405): the review's `sqrt(2 m)` and
`cos(2 m)` received a fix about positions (probes V11, V12). A trigonometric function of a dimensionless number is
refused, since its argument is an angle (D6).

```
...
let rise = 20 m/s * sin(45 deg)
```

accepted. Refused:

```
...
let rise = 20 m/s * sin(0.785)
```

```
rise.scene:2:25-29: error E405: sin takes an angle, and 0.785 is a number with no unit (rule 5.3).
  help: write the angle with its unit: sin(0.785 rad), or sin(45 deg).
```

S18. Each slot of a signature has a type (section 2.8), and the value written there must have it (E401), reported at the
value's span with both types written as units. A vector slot of an n-axis scene takes V(n, D, k). On a line, Q(D, k). In
a scene of two or three axes it also takes Q(D, k), the place along x (a line's bodies lie along x of a plane or of
space, re-opening 35 of Tier 0). The checker makes these checks that the Scene made at lowering on `main`, at column 1
of the statement with a fix about units and names (probes C11, C12).

```
...
restitution 0.9
```

accepted. Refused (probe C11):

```
...
restitution 2 m
```

```
e.scene:2:13-15: error E401: a restitution is a number with no unit, and 2 m is a length (rule 5.5).
  help: write the coefficient as a number, such as 0.9.
```

S19. The checker evaluates every expression of the model (lets, params, the values of slots) by the engine's own
arithmetic (`mathematics.quantity`, `mathematics.vector`, `mathematics.angles`), so every value is a proven enclosure
before the lowering (A0.6). An evaluation the arithmetic refuses (a division by a range that holds zero, the square
root of a range below zero) is refused at the expression (E406), with the engine's message.

A literal in degrees to the first power, `45 deg`, evaluates by `mathematics.angles.degrees` applied to the literal's
value, with one rounding, as a preset computes `degrees(decimal("45"))` (§12.5, the degree literal). A power of the unit
other than the first multiplies by the same power of the factor `degrees(1)`.

```
...
let gap = 2 m - 2 m +- 1 mm
let ratio = 1 m / (gap + 1 m)
```

accepted. Refused:

```
...
let gap = 2 m - 2 m +- 1 mm
let ratio = 1 m / gap
```

```
gap.scene:3:13-21: error E406: 1 m / gap divides by gap, whose range, -0.001 m to 0.001 m, holds zero (rule 5.4).
  help: give gap a range that excludes zero, or divide by another quantity.
```

S20. A watch's condition: `reaches` takes a target of the reading's type (E401 at the target, the fix of probe C12);
`meets` takes two bodies, and an axis of the scene after `on` (E308); `max` and `min` take a reading whose type is a
quantity.

```
...
axes 2
watch landing: Ball.y reaches 0 m
```

accepted. Refused:

```
...
axes 2
watch landing: Ball.y reaches 1 s
```

```
w.scene:3:31-33: error E401: Ball.y is a length, and the target 1 s is a time (rule 5.5).
  help: watch for a place: Ball.y reaches 0 m.
```

S21. A moment after `at` is a time (Q(s, 0)), an event, or an event's k-th occurrence (E407). `at each EVENT` stands
at the top of an `ask` alone, since it gives a list (E408). An expression over events, `swing[2].time -
swing[1].time`, is typed as any other: each `time` is Q(s, 0).

```
...
axes 2
ask Ball.y at each top
ask period = 2 * (swing[2].time - swing[1].time)
```

accepted. Refused:

```
...
ask Ball.v at 3 m
```

```
m.scene:2:15-17: error E407: a moment is a time or an event, and 3 m is a length (rule 6.6.3).
  help: write a time, such as 3 s, or a watch's label.
```

S22. `stop at` takes a time; `stop when` takes a watch (S5).

S23. An `ask` takes an expression of any type but Error. Its label is declared in the namespace (S4), and other asks,
compares and finds may use it.

S24. A variant `with NAME on|off` names a construct of the construct table whose signature is `<word> <switch>`
(`relativity`, `gravitation`, `electrostatics`, `third_law`) (E414).

```
...
ask Muon.proper_time at arrival with relativity off
```

accepted. Refused:

```
...
ask Muon.proper_time at arrival with step off
```

```
mu.scene:2:38-41: error E414: step is no switch, so the variant cannot turn it off (rule 6.6.3).
  help: name a switch: relativity, gravitation, electrostatics or third_law.
```

S25. `evidence "THEORY": P against R`: the prediction P has a quantity's type, the record R a record's of the same
dimension and angle exponent (E415). The theory's text is not empty. The verdict is the data module's (`simulation.data
.compare`): the separation in R's standard uncertainties, agreeing within 3 and disagreeing beyond 5 (A0.40). A `with
model "LABEL"` clause names a `model error` line of the program whose size has P's type, and the verdict combines the
model error with σ (`docs/guides/data.md`, owner item 72).

S26. `compare A with B`: A and B have one type, quantities or vectors of one n (E409). The verdict is proven: the two
ranges overlap, or they do not.

S27. Removed (2026-12-04): `find`, the inverse search. No preset used it.

### 3.4 Tiers and bends

S30. Each construct carries the tier it needs and the assumption that introduces it: each keyword statement, each row of
the construct table (section 2.8), each property, each word of a word slot where the words differ (`collisions elastic`
needs 4, `collisions contact` 7), each function (S17) and each bend (S33). The tiers are the labels of the ladder in
their order (`physics/tiers.py`, `LABELS` and `position`). The tier a program needs is the latest tier any of its
constructs needs. A stated tier must be a label of the ladder (E501).

Each construct above it is refused at its span, all of them reported (E502; probes C3, C9). A stated tier above the one
needed is accepted, and the record notes both. With no tier line, the program stands on the tier it needs, recorded as a
default (S36; archive/language.md decision 4).

```
...
tier 7
collisions contact
```

accepted. Refused:

```
...
tier 5
collisions contact
```

```
c.scene:3:12-18: error E502: this scene stands on Tier 5, and collisions contact needs Tier 7 (contacts, A7.1) (rule 6.1.1).
  help: write tier 7, or leave contacts out.
```

S31. A scene that stands on a planet (`planet` with a planet other than `none`) needs no tier for the mass of the
bodies the planet pulls and for their vectors: the planet's pull is the ground every tier stands on (A5.27; the
review's decision of 2026-11-15, archive/language.md "Built"). `BALL_DROP` reads `tier 0` with a planet.

S32. A `body`'s properties choose its Scene call: `rate` gives `add_rate_object` (A0.45); `mass` and `shape` give
`add_rigid_body`; `mass` or `gm` without a shape gives `add_body`. None of them gives `add_object`, moved by its `a`.
The combinations the Scene cannot take are refused at the second property (E423): `mass` with `gm` (A5.43); `a` with
`mass`, `gm` or `rate`; `gm` with `shape`; `angle` or `omega` without `shape`; `radius` without `mass` or `gm`.

```
...
axes 2
body Ball
  mass 0.5 kg
  place (0, 1.1) m
```

accepted: `add_body`. Refused:

```
...
axes 2
body Ball
  mass 0.5 kg
  acceleration (0, -9.8) m/s^2
```

```
ball.scene:5:3-14: error E423: Ball has a mass, and a body with a mass is moved by its forces and fields (rule 6.2.3).
  help: leave the acceleration out and write a force, or leave the mass out; a body without a mass takes an acceleration.
```

S33. A `bend` names an assumption the Scene may bend (`simulation.universe.BENDS`, each tier's bends registered with
their rules by `register_bend`) (E503, which lists the bendable ids; probe C15). Its phrase is matched against that
assumption's bend signature (E504): A7.6 takes a range, `0 to 2` (D22); A1.14 a count; A2.2 a switch; A0.44 a word. A1.5
a rate in 1/s. A bend needs the tier of its assumption, read from the id (`A11.3` needs 11a), since the bent law is that
tier's (the review found `bend A11.3 off` in a Tier 0 program, review 4.4).

```
...
tier 7
bend A7.6 0 to 2
```

accepted. Refused:

```
...
bend A99.1 on
```

```
bend.scene:2:6-10: error E503: A99.1 is no assumption a scene may bend (rule 6.5.2).
  help: the bendable assumptions are A0.2, A0.8, A0.17, A0.44, A1.3, A1.5, ...; physics/assumptions/ lists
  each with its statement and its value.
```

### 3.5 Axes and the view

S34. The scene's axis count N is the n of every vector type in a slot of the model, a `polar` call's included (the fix
of probe C19). A program with no vector has N = 1. Vectors of two counts are refused, each at its own span (E419; on
`main` the error stood at line 1, probe C10). A stated `axes` must equal N where the program writes a vector (E420).

A bend of A1.14 admits N = 4. The `view` annotation's default is `vertical` for N = 1, `plane` for 2 and `solid` for 3
(`Preset.from_program`). A stated view must suit N: `vertical` and `horizontal` for 1 or 2, `plane` for 2, `solid` for
3, `systems` for any (E422; the line views of a plane scene are B40b's ruling, section 12.5).

```
...
axes 2
body Ball
  place (0, 0) m
  velocity polar(20 m/s, 45 deg)
```

accepted: N = 2. Refused:

```
...
axes 3
body Ball
  place (0, 0, 0) m
  velocity polar(20 m/s, 45 deg)
```

```
ball.scene:4:9-19: error E419: the program's vectors have different counts of components (rule 5.5).
  4 |   place (0, 0, 0) m
    |         ----------- 3 components
  5 |   velocity polar(20 m/s, 45 deg)
    |            --------------------- 2 components
  help: write every vector with the scene's axes: (0, 0) m in a plane, or a vector of 3 for space.
```

### 3.6 Defaults

S35. A slot a signature marks with a default and that the program leaves unstated receives the default, and the checker
writes a default record for it: the construct and the slot, the value with its range, the assumption that licenses it,
and a sentence a reader can check (archive/language.md 6.2, F16). The records are data, kept in the program's record
(part 2) and printed by `tools/world.py check`. On `main` a default was a line of free text with no range and, in nine
of twelve lines, no assumption (probe C26).

S36. The defaults of version 1:

| Construct, slot | Default value | Range | Licensed by | Record's sentence |
|---|---|---|---|---|
| tier | the tier the program needs (S30) | exact | archive/language.md decision 4 | "tier 5, needed by planet earth at line 6" |
| axes | N from the vectors (S34); 1 with none | exact | A1.14 | "axes 2, from the vector at line 7" |
| step | 0.01 s (`DEFAULT_STEP_SIZE`) | exact | A0.15 | "step 0.01 s, the Scene's default" |
| integrator | explicit_euler | exact | A5.7 | "integrator explicit_euler, the Scene's default" |
| metric | euclidean | exact | A1.3 | "metric euclidean" |
| collisions | none | exact | A4.8 | "no collisions" |
| restitution | 1 (`ELASTIC`) | exact | A7.14 | "restitution 1, elastic" |
| gravitation | off | exact | A5.1 | "no pull between bodies" |
| planet | none | exact | A5.27 | "no planet; each body's acceleration is its own" |
| relativity | off | exact | A13.19 | "Newton's mechanics" |
| electrostatics | on | exact | A11.3 | "charges push one another by Coulomb's law" |
| a body's `x`, `v` | zero, in the scene's axes | exact | the language's choice of origin and rest, reported | "Ball.v 0 m/s, at rest" |
| a body's `a` (no mass) | zero | exact | the language's choice, reported | "Ball.a 0 m/s^2" |
| an annotation | the `Preset` constructor's default; `view` from N | | D11 | "view plane, from 2 axes" |

The table holds a slot only where a default exists. A slot with no default and no value is refused (E605): a force's
value, a spring's stiffness, a gas's seed (archive/language.md 6.2: "refused where anything random is asked").

### 3.7 Params and parts

S40. `param NAME = V in [LOW, HIGH]`: V, LOW and HIGH have one type (E409), LOW's range lies below HIGH's, and V's
range lies within [LOW, HIGH], ends included (E731). The param's value in the program is V; the sandbox shows it as a
control over [LOW, HIGH] (part 2). On `main` a param was parsed and refused
(probe C25).

```
...
param elevation = 45 deg in [10 deg, 80 deg]
```

accepted. Refused:

```
...
param elevation = 85 deg in [10 deg, 80 deg]
```

```
elevation.scene:2:19-24: error E731: elevation's value, 85 deg, lies outside its range, 10 deg to 80 deg (rule 6.1.3).
  help: give a value within the range, or widen the range.
```

S41 to S43. Removed (2026-12-04): `sweep`, the family of worlds. No preset used it; a series of runs is a series of programs.

S44. `include PART with NAME = V, ...` reads the part `PART.scene`, from the including file's folder, then from
`worlds/parts/`. The first found is the part (E701 where neither holds it). The part's statements join the program. Its
names join the program's namespace (S4), so a name in both is refused (E301) and a part included twice is refused at the
second include by its names. Each binding names a param of the part (E704) and sets its value, which must lie in the
param's range (E731).

A param with no binding keeps the part's value. The part's tier needs join the program's (S30).

S45. The lock file `worlds/scene.lock` holds one line a part, its path from the repository's root and the SHA-256
hash of its bytes (FIPS 180-4), written by `tools/world.py pin`. The hash of the part read must equal its entry
(E702), and a part with no entry is refused (E705). A part cannot change under a program unseen (D20).

```
...
axes 2
include earth with place = (1.5e11, 0) m
```

accepted where `worlds/scene.lock` holds `worlds/parts/earth.scene` with the hash of its bytes. Refused, after the
part was edited and not pinned again:

```
solar.scene:3:9-13: error E702: the part worlds/parts/earth.scene hashes to 4f1c...e2a0, and worlds/scene.lock pins
  9b07...31d5 (rule 6.1.4).
  help: read the change to the part, then run python tools/world.py pin to pin it again.
```

S46. The include graph has no cycle (E703); a part includes no part in version 1 (G3), so the graph's depth is one.

S47. Every program of version 1 lowers to a finite list of Scene calls in one pass. Proof: the grammar has no loop, no
recursion and no user function (archive/language.md decision 8). A let graph is acyclic (S8), so its evaluation visits
each let once. An include is expanded once and its graph has depth one (S46).

A sweep's product is finite and at most 1000 (S43). The program's statements are finite, each lowers to a finite number
of calls (part 2), so the list is finite, and the checker visits each statement a bounded number of times. The run is
bounded by `RUN_STEP_LIMIT` (2 000 000 steps, A0.33) and by the program's stop (D19).

### 3.8 Repeated and required statements

The review found five statements accepted twice with no word (F5): a duplicate watch label, a second stop, a second
header, a second tier line and a redefined let (probes C5, C7, C8, C9, C22). The rules below refuse each at its second
occurrence, with the first as a secondary span.

S50. A scene file has one header; a second `scene` line is refused (E601; probe C8).

S51. A program has at most one tier line (E602; probe C9, where the first of two won).

S52. A scene file has exactly one `stop` (D19): a second is refused (E603; probe C7, where the second won), and a
program with none is refused at its last line (E604; probe C14).

```
...
body Ball
  place 20 m
  acceleration -9.8 m/s^2
stop at 3 s
```

accepted. Refused:

```
...
body Ball
  place 20 m
  acceleration -9.8 m/s^2
```

```
ball.scene:4:1-25: error E604: the program has no stop, so its run would go on to the run's limit of 2 000 000 steps
  (A0.33) (rule 6.6.2).
  help: write stop at a time, such as stop at 3 s, or stop when a watch fires.
```

S53. A setting the construct table marks as once (`step`, `axes`, `integrator`, `planet`, `metric`, `collisions`,
`restitution` without `between`, every switch) is stated at most once:
a second is refused (E606).

S54. A property is stated once in its block (E607), as `main` refuses already for a body.

S55. A watch label, an ask label, a let and a param are declared once (S4, E301; probes C5, C22).

S56. One force of one body (its body and its name) may have several lines when their spans of time do not overlap:
`force push on Cart = 200 N from 0 s to 2 s` and `force push on Cart = 100 N from 2 s to 3 s` are one force that changes
at 2 s. Spans that overlap are refused (E608). A force's start written with a range keeps its range: `from 0 s +- 1 ms`
is a start that may lie in −1 ms to 1 ms, and the checker refuses it where the Scene cannot take a start before 0 s
(E801 at lowering, part 2). On `main` the range was dropped and the force acted from the start (probe C23, F6).

```
...
axes 2
force push on Cart = (200, 0) N from 0 s to 2 s
force push on Cart = (100, 0) N from 2 s to 3 s
```

accepted. Refused:

```
...
axes 2
force push on Cart = (200, 0) N from 0 s to 2 s
force push on Cart = (100, 0) N from 1 s to 3 s
```

```
push.scene:4:33-47: error E608: Cart's force push is set twice from 1 s to 2 s: at line 3 from 0 s to 2 s, and here
  from 1 s (rule 6.2.3).
  help: give the second force another name to add the two, or start it at 2 s to change the first.
```

### 3.9 Films

A film is how a run is shown, and it is no physics: the statements below change no Scene call, and the run is the same
with them and without them. Like the header's annotations (section 2.7) they need no tier. Owner's rule (note 153):
every preset, scene and film is written in the language and in nothing else. A film that was a Python script of
`tools/film.py` (a preset's key or a `build(scene)`, and a `SHOTS` dict) is a program with these statements.

| Statement | Signature | Form field |
|---|---|---|
| film | `film [ fps <count> ] [ size <count> x <count> ]` | `film.fps`, `film.size` |
| shot | `shot layout <word: a layout of viz/film> from <time> to <time> seconds <number>` | `film.shots` |
| caption | `caption at <time> <text>` | `film.captions` |
| still | `still at <time>` | `film.stills` |

A shot runs the scene's clock from its `from` to its `to`, both times of the scene, in the film time its `seconds`
gives (a bare number: the word carries the unit, as `stop at` carries it in `at`). A caption and a still stand at a time
of the film, from its first frame. The layout is one identifier: the layouts of `viz/film/layouts.py` with their
spaces as underscores (`plane`, `clock`, `heat_engine`, `gas_blast`, `light`, `reversed_gas`, `slinky`,
`slinky_weight`), listed in `simulation/language/film.py`. A frame rate and a size default to 30 frames a second and
1920 by 1080 pixels. A program with no shot is shown by one `plane` shot over the whole run, 10 s of film.

S60. A shot's `from` and `to` are times of the scene (E401), and its `from` is before its `to` (E428). Its layout is
a word of the list (E413).

```
...
body Ball
  place 20 m
  acceleration -9.8 m/s^2
shot layout plane from 1 s to 2 s seconds 4
stop at 2 s
```

accepted. Refused:

```
...
body Ball
  place 20 m
  acceleration -9.8 m/s^2
shot layout plane from 2 s to 1 s seconds 4
stop at 2 s
```

```
film.scene:5:24-26: error E428: the shot runs the clock from 2 s to 1 s, and 2 s is not before 1 s (rule 6.7.1).
  help: write the shot's from before its to
```

S61. A film runs its clock forward: a shot starts at or after the end of the shot before it (E429), since the scene
runs forward only.

```
...
body Ball
  place 20 m
  acceleration -9.8 m/s^2
shot layout plane from 0 s to 2 s seconds 4
shot layout plane from 1 s to 3 s seconds 4
stop at 3 s
```

```
film.scene:6:24-26: error E429: the shot starts at 1 s, before the shot before it ends at 2 s (rule 6.7.1).
  help: start the shot at 2 s or later: a film runs its clock forward.
```

S62. A frame rate, a width, a height and a shot's seconds are above zero (E430).

```
...
body Ball
  place 20 m
  acceleration -9.8 m/s^2
film fps 0
stop at 2 s
```

```
film.scene:5:10-10: error E430: the film's frame rate is not above zero (rule 6.7.1).
  help: write a frame rate above zero.
```

S63. A caption and a still stand at a time of the film (E401), from 0 s to the film's length, the sum of its shots'
seconds, or 10 s where it has no shot (E431).

```
...
body Ball
  place 20 m
  acceleration -9.8 m/s^2
shot layout plane from 0 s to 2 s seconds 8
caption at 9 s "The ball has landed"
still at 8 s
stop at 2 s
```

```
film.scene:6:12-14: error E431: the caption at 9 s lies outside the film, which lasts 8 s (rule 6.7.1).
  help: put the caption from 0 s to 8 s of the film's time.
```

S64. A program has at most one `film` line (E611); its shots, captions and stills are any number.

```
...
body Ball
  place 20 m
  acceleration -9.8 m/s^2
film fps 30
film fps 24
stop at 2 s
```

```
film.scene:6:1-11: error E611: the program has a second film line (rule 6.7.1)
  help: keep one
```

## 4. The error model

### 4.1 An error

E1. An error is a record with six fields: its code; its primary span, the file, the line and the first and last columns
of the text at fault (columns counted in characters from 1, both ends included). Its message, one sentence that says
what is wrong and names what was found and what was wanted. Its help, one sentence that gives the fix. Its secondary
spans, each a span with a short label (the first declaration of a name declared twice, the other vector of a mismatch),
the primary span carrying a label of its own where the error compares two things (E419's "3 components").

And its phase, one of the twelve the table of section 4.4 uses (lexical, syntax, names, types, tiers, counts, parts,
data, params, lowering, run, compiler). It prints in the shape of Elm's and Rust's errors (review 11, item 5), the
source lines shown under the first line where a secondary span exists:

```
FILE:LINE:FIRST-LAST: error CODE: message
  LINE | the source line
       |   ------ label
  help: the fix
```

On `main` an error carried a line and a column with no end, no code and a fix chosen by the phase that caught it
(review 6, items 1 to 6).

A message is its code's template from the table of section 4.4, then, after a colon, the details of the case (the types
named in words, the operands as written), as the examples show. The table's text is the message's head. E409 covers
every sum or comparison whose two sides differ in type: a dimension, an angle's exponent (`1 rad + 1`), a quantity
against a vector, two vectors of different types. A vector whose components differ is E403. In a type's text the radian
follows the base units (`m rad/s`).

E2. A code is the letter E and three digits. The first digit names the family of phases: 1 lexical, 2 syntax, 3 names, 4
types, 5 tiers, 6 counts, 7 the expansions (70x parts, 71x data, 73x params), 8 lowering and the run (E801 lowering,
where the Scene refuses a value; E802 run, the run's answers), 9 compiler. A code keeps its meaning across versions: a
later version adds codes and retires none. `python tools/world.py explain CODE` prints the code's page, generated from
the table of section 4.4, with the rule it enforces and its two examples (part 2).

### 4.2 Errors reported together

E3. The checker reports every error it finds, in the order of their primary spans, up to 50 a program. Beyond 50 it
reports the count of the rest (D17). Each phase runs on what the phase before it produced:

1. The lexer reads every line. A character outside the language, a tab, a bad escape or a number against a letter is
   reported, and the lexer takes the next character. The line's other tokens stand.
2. The parser reads every statement. A syntax error is reported and the parser recovers (E4); the statement is left
   out of the tree.
3. The checker's passes (S1) run on the tree of the statements that parsed, each pass on every statement.
4. The lowering runs on a program with no error, and the run on a program the lowering built.

A program with an error in phases 1 to 3 is reported whole. Phases 4 and 5 report their first refusal, since each Scene
call changes the Scene the next call meets.

E4. The parser recovers by panic mode (Aho, Lam, Sethi and Ullman, section 4.1.4), synchronised at two tokens. At a
syntax error inside a statement it skips to the NEWLINE that ends the statement's line, then past a block that the line
opens (an INDENT and every token to its matching DEDENT), and reads the next statement. At a syntax error inside a block
it skips to the NEWLINE of the property's line and reads the block's next property. A DEDENT ends the block. Since a
statement is one line (D18), no error reaches past its line, except the block a broken line opens.

E5. A fault is reported once. A statement left out by a syntax error still declares its name where the parser read
the name before the fault (`body Ball` with a broken property declares Ball), so the uses of the name raise no E305. An
expression that is refused takes the type Error (S10), and every operation on Error gives Error with no report, as a
compiler's error type does (rustc's `{type error}`). A construct whose phrase matches no signature (E220) is checked no
further.

```
...
body B
  mass 2 s
  place 3 kg
```

reports both faults where `main` reported the first (probe C2):

```
c2.scene:3:8-10: error E401: a mass is in kg, and 2 s is a time (rule 5.5).
  help: write the mass in kilograms, such as 2 kg.
c2.scene:4:9-12: error E401: a place is in m, and 3 kg is a mass (rule 5.5).
  help: write the place in metres, such as 3 m.
```

### 4.3 Refusals at the lowering and faults of the compiler

E6. A Scene call the lowering makes may be refused by the Scene's own validation where the checker cannot decide
(a stability bound on a step that depends on a grid, a Courant number). The refusal is the person's error E801: its
message is the Scene's, its help names the assumption behind it (`readings.assumptions_behind`, A0.39), and its span
is the value that filled the parameter at fault, since each argument of a call carries the span of the item that made
it (part 2). On `main` such a refusal pointed at column 1 of its statement (probes C11, C12, C15).

E7. An exception of the compiler's own, or of the engine outside its refusals (a `KeyError`, a `TypeError`, an
`OverflowError`), is a fault of the compiler, E901, reported as the compiler's with the exception's name and the
statement it was lowering: "the compiler failed on this line; report it". On `main` the compiler turned every
`TypeError` and `ValueError` into the person's error (review 5.2, F8). The checker's rules leave the engine no input it
refuses for a reason the checker can see. Each E901 found is a missing rule.

### 4.4 The codes of version 1

| Code | Phase | Rule | Message (the template) | Help |
|---|---|---|---|---|
| E102 | lexical | L2 | the character C is not part of the language outside a string or a comment | the ASCII spelling (µ as u) |
| E103 | lexical | L4 | a tab is not whitespace in this language | indent with spaces |
| E104 | lexical | L5 | this line's indent matches no open block | the indents of the open blocks |
| E105 | lexical | L10 | X is no escape of a string | write \" or \\, or the character itself |
| E106 | lexical | L11 | "20m" joins a number to a letter | put a space between the number and its unit |
| E107 | lexical | L14 | V is beyond binary64's range (A0.2) | a value within the range |
| E108 | lexical | L10 | the string has no closing quotation mark on its line | close it on the line |
| E200 | syntax | section 2 | in RULE, expected one of {...}, found T | the form of RULE |
| E201 | syntax | G2 | a scene file opens with its header | move the scene line to the top |
| E202 | syntax | G3 | a part holds no S | remove S from the part |
| E203 | syntax | G5 | a watch's label is followed by a colon | watch LABEL: READING ... |
| E204 | syntax | G7 | evidence sets a prediction against a dataset record | dataset KEY "label", or compare |
| E210 | syntax | L6 | the bracket opened here is not closed on its line | close it; a statement is one line |
| E214 | syntax | G16, D4 | the unit reads two ways | kg/(m s), or kg s/m |
| E215 | syntax | G10, D5 | a number after a quantity begins its reciprocal unit | separate the values with a word, or write 1 1/s |
| E216 | syntax | G10 | two values stand in a row | join them with the signature's word or a comma |
| E217 | syntax | G11 | an exponent is an integer literal | write the power as one integer |
| E218 | syntax | G16 | a unit stands after a number or a vector | 1 s, or (a, b) s |
| E220 | syntax | section 2.8 | the phrase matches no form of WORD | WORD's forms, from the construct table |
| E221 | syntax | section 2.8 | WORD is no construct of the language | the nearest construct word |
| E222 | syntax | section 2.8 | a WORD has no property P | WORD's properties |
| E224 | syntax | W3, W11 | C is in the language, and its lowering is not built | the re-opening that builds it |
| E225 | syntax | section 2.8, note 161 | WORD takes W as one word; found the two words of the old spelling | write WORD with the word as one identifier |
| E226 | syntax | specification A.3 | K is not a word of the language; the construct or line is spelled W | write W |
| E301 | names | S4 | NAME is declared twice | another name for the second |
| E302 | names | S2 | NAME is a keyword and cannot name a K | another name, or quote it |
| E303 | names | S2 | NAME is the symbol of a unit and cannot name a K | another name, or quote it |
| E304 | names | S2 | NAME is a function and cannot name a K | another name |
| E305 | names | S3 | NAME is no name this program declares | the nearest declared name |
| E306 | names | S5 | SLOT takes a K, and NAME is a K' | a name of kind K |
| E307 | names | S6 | a K has no member M | the members of K |
| E308 | names | S6, S20 | AXIS is no axis of this scene of N axes (A1.14) | an axis the scene has |
| E309 | names | S7 | a reading is known after the run | ask for it |
| E310 | names | S8 | the lets L1 ... Ln are defined through each other | give one a value that uses none of them |
| E401 | types | S18, S20 | a SLOT is in U, and V is in U' | write V in U |
| E402 | types | L15 | the radius is in U', and the value in U | the radius in the value's dimension |
| E403 | types | S11, S13 | the components of this vector differ in type | one type for every component; / 1 rad where an angle is read as a number |
| E404 | types | S13 | this product of vectors has no single meaning. | write the dot product, the cross product or the norm instead. |
| E405 | types | S17 | F takes T, and the argument is T' | the argument F takes |
| E406 | types | S19 | the engine's arithmetic refuses this expression: its message | a range that excludes the fault |
| E407 | types | S21 | a moment is a time or an event | a time, or a watch's label |
| E408 | types | S21 | at each stands at the top of an ask | ask READING at each EVENT |
| E409 | types | S11, S13, S26, S40 | the two sides differ in type: U and U' | one type for both; / 1 rad where an angle is read as a number |
| E410 | types | S13 | the vectors have N and N' components | vectors of the scene's axes |
| E412 | types | S14 | SLOT is a count, and V is not a whole number | a whole number |
| E413 | types | S15, S29 | SLOT takes one of WORDS; found W | a word of the list |
| E414 | types | S24 | NAME is no switch | the switches |
| E415 | types | S25 | the prediction is in U, and the record in U' | a prediction of the record's dimension |
| E417 | types | S28 | B is no basis of a model error | first omitted term, sourced estimate, fit residual |
| E418 | types | S15 | SLOT is on or off | on, or off |
| E419 | types | S34 | the program's vectors have different counts of components | one count, the scene's axes |
| E420 | types | S34 | the program states N axes, and its vectors have N' | the axes the vectors have |
| E422 | types | S34 | the view V does not show a scene of N axes | the views for N axes |
| E423 | types | S32 | a body with P cannot also have P' (the assumption) | leave one out |
| E424 | types | K3 | the value V lies outside its own ends, L to U | ends that hold the value |
| E425 | types | S17 | F takes N arguments, and this call gives M | the arguments F's signature lists |
| E426 | types | S17 | F has no argument named A | one of the names F's signature lists |
| E427 | types | K3 | the ends of R are written backwards: LOW is above HIGH | the lower end first, then the upper: LOW to HIGH UNIT, with LOW at most HIGH |
| E428 | types | S60 | the shot runs the clock from F to T, and F is not before T | write the shot's from before its to |
| E429 | types | S61 | the shot starts at S, before the shot before it ends at E | start the shot at E or later: a film runs its clock forward |
| E430 | types | S62 | the film's N is not above zero | write N above zero |
| E431 | types | S63 | the C at T lies outside the film, which lasts L s | put it inside the film, from 0 s to L s |
| E440 | types | action A1 | NAME is no particle, anchor, coordinate or function of an action's expression | name a particle, an anchor, a coordinate, t or a function of the action |
| E441 | types | action A1 | the term NAME has the dimension D where an energy or a power is needed | a potential and a lagrangian are energies, J; a dissipation is a power, W |
| E442 | types | action A1, A10.15 | a potential, a constraint or a place depends on the places and t alone (velocity forbidden) | a velocity enters a lagrangian term or a dissipation |
| E443 | types | action A1 | the particle NAME needs a place or a place_by, one of them | write place and velocity, or place_by |
| E444 | types | action A1 | the particle does not start on its constraint | start it at the rod's length, moving across the rod |
| E445 | types | action A1 | no rule eliminates this constraint yet | distance(P, A) = l in a plane, or a place_by of a coordinate |
| E446 | types | action A1, A2.2 | a negative mass: the kinetic term is not positive definite (ill-posed) | a positive mass, or bend A2.2 |
| E447 | types | action A1 | an action's expression holds a sample, a record or a member other than v and the axes | one expression of the places, velocities and t |
| E448 | types | action A4 | an adaptive world needs its precision, the share of its quantities the run resolves | `theory adaptive` with a block `precision 1e-3` |
| E449 | types | action A8.7 | a coordinate's rate is not in its start's unit per second | the start in rad or m, the rate in rad/s or m/s |
| E450 | types | action A9.1 | a turning frame needs its rate, and a latitude on a planet's ground in three axes | `rate` in rad/s or a planet; a latitude in three axes |
| E451 | types | specification 6.3.3 | the term NAME is of degree D in the velocities, so it belongs to K (written as K') | write K NAME = ... |
| E452 | types | specification 6.3.8 | NAME has no term in a world of laws, which would leave it out of the run | write it as a term of the action |
| E453 | types | specification 6.3.10 | a gravitational mass apart from the inertial mass: in our universe they are equal | give one value, or bend A5.48 |
| E501 | tiers | S30 | T is no tier of the ladder | the nearest labels |
| E502 | tiers | S30 | this scene stands on Tier T, and C needs Tier T' (A) | tier T', or leave C out |
| E503 | tiers | S33 | the id written is no assumption a scene may bend. | the bendable ids, physics/assumptions/ |
| E504 | tiers | S33, D22 | the bend of A takes F; found F' | A's bend form |
| E601 | counts | S50 | the program has a second header | remove it |
| E602 | counts | S51 | the program has a second tier line | keep one |
| E603 | counts | S52 | the program has a second stop | keep one |
| E604 | counts | S52, D19 | the program has no stop (A0.33) | stop at a time, or when a watch fires |
| E605 | counts | S36 | SLOT of C has no value and no default | the value |
| E606 | counts | S53 | the setting S is stated twice | keep one |
| E607 | counts | S54 | NAME has two P lines | keep one |
| E608 | counts | S56 | the force F of B is set twice over one span of time | another name, or spans that do not overlap |
| E610 | counts | S28 | the model error "L" is stated twice | one line a label |
| E611 | counts | S64 | the program has a second film line | keep one |
| E701 | parts | S44 | no part PART.scene in this file's folder or in worlds/parts/ | the part's name |
| E702 | parts | S45, D20 | the part PATH hashes to H', and worlds/scene.lock pins H | read the change, then `world.py pin` |
| E703 | parts | S46 | the parts include one another: P1 ... Pn | break the cycle |
| E704 | parts | S44 | the part has no param NAME | its params |
| E705 | parts | S45 | the part PATH has no entry in worlds/scene.lock | `world.py pin` |
| E706 | parts | section 12.1 (link) | the part PATH was compiled at H, and worlds/scene.lock holds H' | compile the program again, or `world.py pin` the part |
| E707 | parts | section 12.1 (link) | the function NAME is not in the engine's function table | link with the engine the object was compiled for, or compile the program again |
| E711 | data | S16 | KEY is no dataset of simulation/datasets | the nearest keys |
| E712 | data | S16 | the dataset KEY has no measurement "L" | its labels |
| E713 | data | S16, D13 | the measurement "L" was printed with no uncertainty (A0.40) | a measurement with its σ, or a stated range |
| E714 | data | S16 | the measurement "L" is an upper limit | a measurement with its σ |
| E715 | data | section 12.1 (link) | the record dataset KEY "L" is not in simulation/datasets | name a dataset and a label that simulation/datasets holds, then compile again |
| E731 | params | S40, S44 | NAME's value V lies outside its range | a value within the range |
| E801 | lowering | E6 | the Scene refuses this value: its message | the assumption behind the refusal |
| E803 | lowering | A15b.5 | the theory T gives no spacetime | `theory general_relativity` in the `spacetime` block |
| E804 | lowering | A15b.5 | a source or a geodesic comes before the spacetime | `spacetime` with `theory general_relativity` first |
| E805 | lowering | A15b.5 | a source comes after the metric was made from the sources | every source before the first reading of a geodesic |
| E806 | lowering | A15b.5 | a source has a mass that is not positive | a positive mass in kg |
| E807 | lowering | A15b.5 | the sources give no metric: no source, or the field of several sources is too strong | one source, or sources with |Phi|/c^2 at most 0.1 at their surfaces |
| E808 | lowering | A15b.6 | a start that the metric does not allow: no horizon, a velocity not timelike, no direction | a^2 + q^2 at most m^2; a speed below the local speed of light; a direction not zero |
| E809 | lowering | A15b.5 | the field equations cannot be evolved for this world: matter not described, a charge at or past the mass, a grid past the budget | black holes (radius 0), or `theory tree` (a limit) |
| E802 | run | W6 | the run cannot answer this question: the reason | the stop, the event or the index to change |
| E901 | compiler | E7 | the compiler failed on this line: the exception | report it; the program may be correct |

## 5. What part 2 must cover

Part 2 builds on the rules above and holds the rest of the specification.

1. The intermediate form (F14): the list of Scene calls as data, each call a name and its arguments, each argument a
   value with its range and the span of the item that made it (E6). The record of a run (archive/language.md 6.3), its
   defaults (S35), its bends, its seed, its tier needed and stated. The file of the construct table (section 2.8) with
   each slot's type and default, and of the unit table (L12) and the function table (S17).
2. The lowering of every construct of section 2.8, the language's statements (watch, stop, ask, evidence, compare,
   find, model error, bend first, A0.43), the order of the calls where time orders them, the expansion of `sweep` and
   `include`, the actions written with `from <time>` (run to the time, then the call), a force's ranged start (S56),
   and the dynamic semantics of `ask` (samples, `at each`, extremes), `evidence`, `compare`, the variants and `find`.
3. The canonical printer (F17): a printer of the tree, with print(parse(t)) = t and parse(print(t)) = t; comments kept
   (L3). One layout (the header, the tier, the settings, the bodies, the schedules, the watches, the stop, the
   questions); `deg` for `degrees` (D16), `1/(m s)` (D4). Causes printed, derived values left to the run. A number
   printed as the shortest decimal that reads back to the same range ends, both ends (the coordinator's note of
   2026-11-30: the builder's fix of the print-and-read widening, F4, left some numbers printing as long decimals). The
   fixed points of `scene_program` and `program_of` (F1, F4, probes P2, P3). The writer moved out of the package
   (decision 10).
4. The tooling (F20): the formatter (`world.py fmt`), `world.py explain CODE` (E2), `world.py bends`, `world.py pin`
   (D20), an editor grammar generated from the grammar and the tables, a command that runs one reading of a program,
   and the manual generated from the construct table.
5. The testing (F21): tests of the lexer and the parser by themselves. A golden file of every error code of section 4.4
   with its two examples from this part. Programs generated from the grammar (QuickCheck and grammar-based fuzzing,
   review 11, item 6) printed, parsed and compared. The bit-for-bit round trip of the cutover's gate
   (archive/language.md 13). A test that the parser accepts what level 1 derives and the checker what level 2 derives.
6. The migration: version lines on every program of `worlds/` and the examples. The changes of section 0.3 for
   `stop01/language`'s programs (`rate 1 1/s`, `1/(m s)`); `bend A7.6 0 to 2`; `find ... where`; `angle(A.v, B.v)`.
7. The build plan: sprints of 5 to 10 minutes, each with one checkable result, in the order the cutover needs them
   (Tiers 0 and 1 first, archive/language.md 13): the lexer, the parser, the checker's passes one by one, the error
   records, the intermediate form, the lowering, the printer, the tools. The measure, the count of presets whose source
   is a program, by tier, in `docs/lab/language_coverage.md`.

## 6. The intermediate form

Part 2a begins here. Its rules carry the ids I (the intermediate form), W (the lowering and the run's answers) and K
(the canonical printer).

### 6.1 The form

I1. A checked program lowers to one object, the intermediate form, plain data with no Scene in it (F14). It is the
object the review found missing (review 5.1): the meaning of a program is the list of Scene calls it holds, made in its
order on a fresh Scene. Its fields:

| Field | What it holds |
|---|---|
| `version` | the language version, 1 |
| `source` | the program's path and the SHA-256 hash of its text; each part's path and hash, as `worlds/scene.lock` pins them (D20) |
| `header` | the annotations of section 2.7, each a value, defaults filled (S36) |
| `tier` | the tier stated (or none), the tier needed, and each construct that needs a tier above 0 with its span, its tier and its assumption |
| `axes` | the scene's axis count N (S34) |
| `params` | each param: its name, its value, its range, its text after `as` |
| `member` | for a member of a sweep's family, the value of each swept param (W3); empty otherwise |
| `calls` | the Scene calls, in the order they are made (I3) |
| `watches` | each watch's label and the index of the call that made it |
| `questions` | each `ask`, `compare`, `evidence` and `find`, as its checked tree with its types (W6 to W10) |
| `defaults` | the default records (S35), each the construct and slot, the value, the assumption, the sentence |
| `film` | the film statements (section 3.9), presentation only and no Scene call: `fps`, `size`, `shots` (layout, `from`, `to`, `seconds`, span), `captions` (`at`, text, span), `stills` (`at`, span); `null` where the program has none |

I2. A call is a method of the Scene's public interface and its arguments by parameter name. Each argument holds:

- its value, one of the values of I4;
- its cause, the checked expression the program wrote for it (`polar(20 m/s, 45 deg)`, `surface_pull(earth)`,
  `0.17 kg +- 0.5 g`), or none where the value has no written cause (a default; a value set by a drag in the sandbox);
- its span in the program, so a refusal at lowering points at the value (E6, E801);
- for a default, the index of its default record.

A call also holds its construct's word and the span of its statement. The calls carry the causes so the printer can
write the program the author wrote (K5), and the explainer's "Build it yourself" block can show the Python of each
call.

I3. The calls stand in six phases, made in this order: 1, the bends (A0.43: an assumption is bent before anything leans
on it); 2, the scene's frame, the settings the Scene takes before any body (`set_axes`, which A1.14 admits while the
scene holds no body, then the settings of the construct table marked for this phase); 3, the declarations, each
construct that makes a named thing (`add_body`, `add_spring`, `add_optical_table`); 4, the settings of things already
made (`set_charge`, `set_force`, `set_friction`); 5, the schedules and the watches (`schedule_force`,
`schedule_acceleration`, `watch_position`); 6, the stop. Each row of the construct table names its phase (I6). Within a
phase the calls follow the printer's groups (K5) and, within a group, the program's order, except that a call moves
after the calls that make the names it refers to, and no further (a stable topological order). So a force written above
its body is made after the body (D9), and a program in canonical order whose lines respect the references lowers in its
own order.

A bend that leans on the scene's axes (A2.21's mass tensor; `lower.AXES_BENDS`) is made after `set_axes`, in phase 2,
since the Scene refuses it in one axis (2026-12-02). The phases and the stable order make the list one function of the
program: two programs that differ in the order of their lines across phases lower to one list. The cutover's gate
measures, tier by tier, whether this order keeps each preset's readings bit for bit. Where it changes one, the preset
keeps its own order (D27, M15).

I4. A value in the form is exact: it records the binary64 numbers the engine holds, bit for bit.

| Value | Fields |
|---|---|
| quantity | `value`, `lower`, `upper`, three binary64 numbers, each written as Python's `repr` writes it (the shortest decimal that rounds to the number, which reads back to the same number: *The Python Language Reference*, `float.__repr__`); `dimension`, the five integer exponents (length, time, mass, temperature, current); `angle`, the integer exponent of S11 |
| vector | its components, each a quantity |
| count | an integer |
| switch | `on` or `off` |
| word | the word, one identifier as the construct table spells it (`velocity_verlet`); the lowering passes the Scene's string, from the table's `engine` column (`velocity verlet`), to the call |
| reference | the kind and the name; the lowering turns it into the Scene's object id when it makes the call |
| text | a string |
| record | the dataset's key and the measurement's label, beside the quantity it enters as (D13) |

A quantity read from the form is `Quantity.from_ends(value, lower, upper, dimension)`, the same three numbers, so a
program, its form and its record reproduce the run bit for bit (archive/language.md 6.3).

I5. The form prints as JSON, one object, keys in the order of I1, with the floats as `repr` strings; `tools/world.py
lower FILE` prints it (part 2b). The JSON is the record's first part. The run adds its readings (W5). In the JSON a
call's keys are `method`, `phase`, `word`, `span`, `args`, in that order.

A span is its text, `FILE:LINE:FIRST-LAST` (E1). A quantity is `{"quantity": [value, lower, upper], "dimension": [...],
"angle": n}`, the three numbers in that order. Two forms are equal when their parsed JSON is equal: the layout below is
for reading, and `world.py lower` prints with an indent of two. The `questions` field holds the checked trees of W6 to
W10, which their sprint (B25) writes to JSON. Until then a form's round trip is checked with no questions.

```
{"method": "add_body", "phase": 3, "word": "body", "span": "drop.scene:5:1-9",
 "args": {"name": {"value": {"text": "Ball"}},
          "x": {"value": {"quantity": ["20.0", "20.0", "20.0"], "dimension": [1, 0, 0, 0, 0], "angle": 0},
                "cause": "20 m", "span": "drop.scene:6:5-8"},
          "v": {"value": {"quantity": ["0.0", "0.0", "0.0"], "dimension": [1, -1, 0, 0, 0], "angle": 0},
                "cause": null, "default": 3},
          "mass": {"value": {"quantity": ["0.5", "0.5", "0.5"], "dimension": [0, 0, 1, 0, 0], "angle": 0},
                   "cause": "0.5 kg", "span": "drop.scene:7:8-13"}}}
```

### 6.2 The tables as data

The three tables live in `simulation/language/tables/` as TOML files, read with the standard library's `tomllib` (Python
3.11, the project's interpreter). A table is data: a tier's build sprint adds its rows, and the manual's sections on
constructs, units and functions are generated from the rows (F20). A row's `since` is the language version that added
it. A version adds rows and removes none (L12).

I6. `constructs/`, the construct table of section 2.8, one file a tier (`constructs/tier00.toml` to
`constructs/tier18a.toml`), each row in the file of the earliest tier it needs (D28). A row's fields:

| Field | Meaning |
|---|---|
| `word` | the construct's word |
| `forms` | its signatures, in the notation of section 2.8; the checker tries them in order, and the first that derives the phrase is the construct's form (each form begins with a word or a hole the others lack, so at most one derives a phrase) |
| `slots` | each hole by name: its type (a type of S10 written as text: `vector N`, `quantity rad/s`, `count`, `switch`, `word: elastic stick contact none`, `ref body`, `text`), whether it is required, and its default with the default's assumption |
| `block` | the words of its properties, each a row of its own with `owner` naming this row |
| `phase` | 1 to 6, as in I3 |
| `once` | whether the construct may be stated once (S53) |
| `tier`, `assumption` | the tier it needs and the assumption that introduces it; a slot may carry its own (`collisions contact` needs 7) |
| `calls` | the lowering's templates (W1): each a Scene method, its arguments as slot names or constants, and the condition under which it is made |
| `since` | the language version |
| `say` | the sentence `world.py explain` reads the construct back in, its slots in braces (T4; added by part 2b) |
| `example` | a program that uses the construct, which the manual prints and the tests check (T10, Q9; added by part 2b) |
| `built` | false where the row's Scene call is still to be made, so the checker refuses the construct with E224 (W11); true when left out |

One row:

```toml
[[construct]]
word = "force"
forms = ["force <name> on <body> = <value> [ from <start> [ to <end> ] ]"]
slots.name = { type = "name force per body", required = true }
slots.body = { type = "ref body", required = true }
slots.value = { type = "vector N", required = true }
slots.start = { type = "quantity s" }
slots.end = { type = "quantity s" }
phase = 4
once = false
tier = "2"
assumption = "A2.12"
since = 1
calls = [
  { method = "set_force", args = { object_id = "body", name = "name", force = "value" }, unless = "start" },
  { method = "schedule_force", args = { object_id = "body", time = "start", name = "name", force = "value" }, when = "start" },
  { method = "schedule_force", args = { object_id = "body", time = "end", name = "name", force = "none" }, when = "end" },
]
```

The force's start keeps its range: a `from 0 s +- 1 ms` start is a slot with a value and lowers to `schedule_force` with
that range, which the Scene takes or refuses at its line (E801). The lowering on `main` tested `start.value == 0.0` and
dropped the range (probe C23, F6). A force written with no `from` acts from the start, by `set_force`.

I7. `units.toml`, the unit table of L12. A row's fields: `name`; `dimension`, the five exponents; `angle`, the angle
exponent; `scale`, an exact rational written `"p"` or `"p/q"` in integers, where `kind` is `exact`; `kind`, one of
`exact`, `enclosure` (an irrational factor, with `by`, the engine function that encloses it) and `measured` (with
`dataset` and `label`, entering as its 3σ range, D13); `source`; `since`.

```toml
[[unit]]
name = "mph"
dimension = { length = 1, time = -1 }
angle = 0
scale = "1397/3125"       # 0.44704 = 1609.344 m / 3600 s, exact
kind = "exact"
source = "the international mile of 1959, 1609.344 m, over the hour of 3600 s"
since = 1
```

I8. `functions.toml`, the function table of S17. A row's fields: `name`; `args`, each with its name (for a named
argument, G13) and its type; `result`, its type, written with the arguments' dimensions as variables where it depends
on them (`polar`'s result is `vector 2 of r`); `by`, the dotted path of the engine function that computes it, which
the checker calls on the arguments' values (S19); `tier`, `assumption`, `since`.

```toml
[[function]]
name = "polar"
args = [ { name = "r", type = "quantity any" }, { name = "theta", type = "quantity angle" } ]
result = "vector 2 of r"
by = "mathematics.angles.polar"
tier = "1"
assumption = "A1.14"
since = 1
```

## 7. The lowering, and the answers from the run

### 7.1 Expansion before the checker

W1. The parts and the sweeps are expanded before the checker's passes (S1, pass 1), so the checker and the lowering
see whole programs.

- An `include PART with NAME = V, ...` is replaced by the part's statements, after its hash is checked against
  `worlds/scene.lock` (S45). Each bound param of the part takes the binding's value, whose cause is the binding's
  expression. An unbound param keeps the part's value. The part's statements keep their spans in the part's file, so an
  error in a part points into the part, with the include as a secondary span.
- A program with sweeps stands for a family. The family's members are the product of the sweeps' members, the first
  sweep written varying slowest. Each member is the program with each swept param's value replaced by the member's
  value, whose cause is the member's text (`30 deg`). Each member is checked (S41 lets the checker reuse the first
  member's check where a member's values change no type, count or tier) and lowered to a form of its own, with the
  member's values in the form's `member` field (I1). A member is named by the program's key and its values:
  `LAUNCH_ANGLES[angle=30 deg]`.

### 7.2 The lowering of a construct

W2. A construct statement lowers by its row of the construct table (I6). The checker has matched its phrase to one
form and bound each hole to a slot; the lowering then:

1. takes each slot's value, computed by the checker (S19), with its cause and its span (I2). A slot left unstated takes
   its default, with the index of its default record;
2. makes, for each call template of the row whose condition holds, one call: `when = "slot"` holds where the slot has a
   value, `unless = "slot"` where it has none, `if = { slot = "word" }` where the slot holds that word. The template's
   arguments are slot names, constants of the row, or `"none"` for Python's `None`;
3. puts each call in the row's phase (I3).

A block's properties are slots of their owner where the owner's templates name them (a body's `mass` and `shape`
choose its call, S32), and rows of their own otherwise (a body's `charge` lowers to `set_charge` in phase 4, with the
body's reference as `object_id`).

W3. The language's own statements lower as follows.

| Statement | Calls | Phase |
|---|---|---|
| `bend A V` | `bend(A, V)`, V converted by the bend's signature: a range `0 to 2` to a pair of quantities, a count to an integer, a switch to a boolean, a word to its text, a quantity to itself | 1 |
| `tier` | none; the form's `tier` field | |
| `let`, `param` | none; the value stands at each use with the name as its cause (`polar(20 m/s, angle)`) | |
| `model error` | `carry_model_error(label, size, basis, source)` | 2 |
| `laws L ...` | `set_law_check(L, True)` for each law | 2 |
| `watch W: B.x reaches X` (and `.y`, `.z`) | `watch_position(B, X, axis)`; on a line, `axis` is `None` | 5 |
| `watch W: B.v.y reaches V` (each axis) | `watch_velocity(B, V, axis)` | 5 |
| `watch W: A meets B [on AXIS]` | `watch_meeting(A, B, axis)` | 5 |
| `watch W: B.proper_time reaches T` | `watch_proper_time(B, T)` (Tier 13b, A13.20) | 5 |
| `watch W: B.displacement.y reaches D` | `watch_arrival(B, D, axis)` (Tier 9, A9.22) | 5 |
| `watch W: B.y max` (and `min`, and `B.v.y`) | `watch_extremum(B, reading, axis, kind)`, `reading` `"position"` or `"velocity"`, `kind` `"max"` or `"min"`: the call that the Tier 0 re-opening of D26 adds (build sprint B6). Until that sprint lands the row carries `built = false` and the checker refuses the construct with E224 | 5 |
| `stop at T`, `stop when W` | `stop_at_time(T)`, `stop_when(W's watch)` | 6 |
| `ask`, `compare`, `evidence`, `find` | none; the form's `questions` (W6 to W10) | |
| the header | none; the `Preset`'s fields (section 2.7) | |

`set_axes(N)` is made in phase 2 where N is not 1, the Scene's own count; N = 1 is a default record (S36).

W4. An example. The program

```
scene "Ball dropped from 20 m"
tier 0
step 1 ms
planet earth
body Ball
  mass 0.5 kg
  place 20 m
watch landing: Ball.x reaches 0 m
stop when landing
ask landing.time
```

lowers to five calls and six default records:

| Phase | Call | Arguments, with their causes |
|---|---|---|
| 2 | `set_step_size` | dt = 0.001 s (cause `1 ms`, an exact decimal shift, L13) |
| 2 | `set_planet` | planet = `earth` |
| 3 | `add_body` | name = `Ball`; x = 20 m (`20 m`); v = 0 m/s (default 1); mass = 0.5 kg (`0.5 kg`) |
| 5 | `watch_position` | object_id = Ball; x = 0 m (`0 m`); axis = None |
| 6 | `stop_when` | watch = landing |

The defaults: axes 1 (A1.14), Ball.v zero, integrator explicit_euler (A5.7), collisions none (A4.8), gravitation off
(A5.1), relativity off (A13.19); the questions hold `ask landing.time`.

### 7.3 The run

W5. The run builds a fresh Scene, makes the form's calls in order, each reference turned into the id its declaring call
returned, and runs the Scene to its stop (`Scene.run`, bounded by `RUN_STEP_LIMIT`, A0.33). The record is the form and
what the run gives: each watch's events with their windows and their validation against the calculator, the traces, the
Laws table's verdicts, and the answers of W6 to W10. A program's text, the hashes of its parts and the seed of each
construct that draws fix the form (I4). The Scene draws only from the seeds it is given (spec A8). So the record is a
function of the program and its parts, and a second run reproduces it bit for bit.

### 7.4 The answers

W6. An `ask` is evaluated after the run in the engine's arithmetic, its readings taken from the record:

- A reading at a time t is the state the integrator's own rule gives at t inside the step that holds t (A0.15: the
  acceleration is constant through a step, so the place inside a step is the step's quadratic in time), computed as a
  range, and widened by the step's declared error. At a step's end it is the step's state.
- A reading at an event is its hull over the event's window, the stretch of time the event surely lies in, by the
  same rule over the window: the velocity at landing of archive/language.md 3.1 carries the step's range.
- `at each E` gives the list of readings at each occurrence of E; `E[k].time` is the k-th occurrence's window as a
  range.
- `R max` and `R min` give the extreme of R over the run: over each step, the extreme of the step's quadratic over the
  step (at an end, or at its vertex where the vertex lies inside), taken as a range, widened by the declared error, and
  the extreme of those over the steps.
- An expression over readings is evaluated on their ranges, so its answer holds every value the readings allow. Where
  a reading's range is the World's estimate (A5.6) the answer is labelled estimated; elsewhere it is proven.

A question the run cannot answer (an event that never occurs, a k-th occurrence beyond the count, a moment past the
stop) is reported as E802 with the question's span. The other answers stand.

W7. A variant, `with S on|off`, lowers the form a second time with S's call set to the variant's value (the call
changed where the program states S, made in phase 2 where S was a default), runs it, and answers the ask on that run.
The record holds both runs, and the answer is labelled with its variant: "Newton's survival" beside the muon's
survival (archive/language.md 3.12).

W8. `compare A with B` evaluates both sides. Its verdict is proven: A and B agree when their ranges overlap (for
vectors, every component's), and disagree otherwise, with the gap between the nearest ends.

W9. `evidence "THEORY": P against dataset KEY "L" [with model "M"]` evaluates P as an ask, reads the measurement from
`simulation.datasets.find(KEY)` by its label, and the model error M from the program's `model error` line, and
returns `simulation.data.compare(THEORY, P, measurement, model_error)`: the separation in the measurement's standard
uncertainties, combined with the model error's (JCGM 100:2008, section 5.1.2), and the verdict of `VERDICTS`, agrees
within 3, disagrees beyond 5, in tension between, undecided where the measurement has no σ (A0.40). The program's
evidence lines are the preset's `evidence`, the (theory, prediction, measurement) rows the evidence functions give on
`main` (`preset.py`).

W10. `find P where E = T within TOL` runs the inverse search of archive/language.md section 8 on P's range. A cell is a
program in which P's value is the cell, a quantity whose ends are the cell's. Its run gives E over the whole cell, so f
= E − T over the cell holds f(p) for every p in it. A cell whose f excludes zero is discarded, with its f in the record.
A cell whose f holds zero is halved, until f lies within ±TOL (the cell meets the goal) or the cell is narrower than the
radius of P's own value (the search can go no finer).

The answer is each cell that meets the goal, with its f as the proof: "for every angle in [29.4°, 29.6°] the range lies
in [34.99 m, 35.01 m]". A proof whose runs carry the World's estimated ranges (A5.6) is labelled estimated. The search
runs at most 1000 programs, the bound of D21. At the bound it reports the cells still open. Newton's step on intervals,
where the derivative's range is known (archive/language.md 8.3), is part 2b's.

### 7.5 Refusals

W11. A call the Scene refuses is E801 (E6): the Scene's message, the assumption behind it, and the span of the argument
the refusal names, else of the statement. E802 is a question the run cannot answer (W6). E224 is a construct of the
language whose lowering is not built: its row carries `built = false`, and the checker refuses it at its line with the
re-opening that will build it. The watch extremes carry it until build sprint B6 adds their Scene call (D26). A row of a
later tier whose Scene call is still to be made carries it the same way.

| Code | Phase | Rule | Message | Help |
|---|---|---|---|---|
| E224 | syntax | W3, W11 | C is in the language, and its lowering is not built | the re-opening that builds it |
| E802 | run | W6 | the run cannot answer this question: the reason | the stop, the event or the index to change |

## 8. The canonical printer

K1. The printer writes a program from a tree (F17). Its input is a checked tree: a program parsed and checked, or a tree
the sandbox builds from its edits, in which every value carries its cause where it has one (I2, K5). The printer reads
no Scene, so it writes what the author set and leaves to the run what the Scene derives. The two writers on `main` read
a Scene and lost bends, model errors and relativity (`scene_program`, probe P2) or printed derived values to seventeen
digits (`program_of`, review 7.3). At the cutover, when the presets are programs, `program_of` is retired, and the
sandbox's Save writes its tree by this printer.

### 8.1 The round trip

K2. Trees are compared with their spans left out and their comments compared by text and by the node they attach to.
The printer's guarantees, for every checked tree t:

1. lower(parse(print(t))) = lower(t): the program printed lowers to the same form, bit for bit (I4).
2. print(parse(print(t))) = print(t): printing is idempotent.
3. parse(print(t)) = t for every tree in canonical order (K4). For any other tree, parse(print(t)) is t with its
   statements put in canonical order.

The argument: the printer writes each node by its production of section 2, the grammar derives each text by one tree (it
is LL(1) but at one place, section 2.10, so it is unambiguous), and the printer writes every number as text that reads
back to the same binary64 numbers (K3). So parsing the text gives the tree again. The canonical order moves a statement
only across groups whose calls the lowering orders by group first (I3), so the form is unchanged.

```
scene "One push"
body Cart
  mass 20 kg
  place 0 m
force push on Cart = 200 N from 0 s to 2 s
stop at 3 s
```

prints, with the block's properties in the signature's order (x before mass) and every other line as written:

```

scene "One push"

body Cart
  place 0 m
  mass 20 kg

force push on Cart = 200 N from 0 s to 2 s

stop at 3 s
```

### 8.2 Numbers

K3. A value prints by one of two rules.

- A value with a cause prints its cause, and the numbers in the cause print as the text the author wrote, kept in the
  tree (L8): `0.17 kg +- 0.5 g`, `2.02 s (quoted)`, `3750 mph`. The text reads back to the same numbers since it is
  the text they were read from.
- A value with no cause (a drag in the sandbox, a default the person made explicit) prints as the shortest decimals that
  read back to the same range ends. Its value prints as `repr` writes it, the shortest decimal that rounds to it. Where
  its range is the value alone and that decimal is exact, nothing follows. Where its range is the value alone and the
  decimal is not exact (the binary64 number nearest 0.1 is not 0.1), `(exactly)` follows: `0.1 (exactly)` reads back as
  that one binary64 number, with no width. The ends form would print its lower end above its upper end as text
  (`0.10000000000000001 to 0.1`).

  Otherwise its ends follow in the form `(L to U)`: L is the shortest decimal in [lower, next(lower)), the decimals that
  round down to lower. U is the shortest decimal in (previous(upper), upper], the decimals that round up to upper. Next
  and previous are the neighbouring binary64 numbers.

The ends form is added to the uncertainty of section 2.5: `uncertainty = "+-" NUMBER [ unit ] | "(" ( "quoted" |
"exactly" | NUMBER "to" NUMBER ) ")"`, still LL(1), since `"quoted"`, `"exactly"` and NUMBER decide after `"("`. Reading
`V (L to U)` gives the value nearest V, the lower end L rounded down and the upper end U rounded up, each by one
rounding from the exact decimal. L ≤ V ≤ U, else the literal is refused (E424).

The shortest decimal in each interval exists with at most 17 significant digits. For a positive normal binary64 x in
[10^e, 10^(e+1)), the decimals of 17 significant digits are spaced 10^(e−16) apart, at most 10⁻¹⁶·x. Ulp(x), the gap
from x to the next binary64, exceeds 2⁻⁵³·x ≈ 1.11 × 10⁻¹⁶·x. A spacing below the gap puts a 17-digit decimal in [x,
next(x)) and in (previous(x), x], and the printer tries 1, 2, ..., 17 digits and takes the first that lands inside. For
a subnormal x the gap is fixed at 2⁻¹⁰⁷⁴ and larger against x, so the bound holds there too.

The sum `0.1 + 0.2` set by a drag, with no cause, is 0.30000000000000004 with ends 0.29999999999999993 and
0.3000000000000001 (by `repr`); it prints as

```
0.30000000000000004 (0.29999999999999994 to 0.30000000000000009)
```

The upper end's `repr`, 0.3000000000000001, lies above the upper end, so it would read up to the next binary64. The
printer's U, 0.30000000000000009, lies in (previous(upper), upper]. A print and a read give the same three numbers, so a
cycle widens nothing: the review measured a growth of 3.5 × 10⁻⁴⁶ kg a cycle on the electron's mass, twice its ulp (F4,
probe P3). The language builder's first fix of that widening left some numbers printed as long decimals (the
coordinator's note of 2026-11-30). The shortest decimals above are the printer's rule.

K4. A value with no cause prints in the coherent SI unit of its slot's dimension, whose scale is 1, so no conversion
rounds it: the named unit where the dimension is one (`N`, `J`, `W`, `C`, `V`, `T`), otherwise the base units in the
order kg, m, s, A, K, the units with positive powers above one slash and the rest below it: a single unit below with no
parenthesis (`m/s^2`), several in a parenthesis (`kg/(m s^2)`), and `1/` where none stands above (`1/(m s)`) (D4). A
program may write negative powers (`kg m^-1 s^-2`). The printer writes the slash. An angle prints in `rad`.

### 8.3 Order and layout

K5. The canonical order of a program's statements, in groups separated by one blank line:

1. the version line;
2. the header, `scene "TITLE"`, and its annotations in the order description, follow, view, show, strobe, stacked,
   steps, saved, no_evidence, the words of `show` in the order of `SHOWS`;
3. the tier line;
4. the includes;
5. the lets, the params and the sweeps, each after the names it uses, otherwise in the program's order;
6. the bends;
7. the scene's settings (phase 2 of I3), in the order of the construct table's rows;
8. the model errors and `laws`;
9. the declarations (phase 3), in the program's order, each block's properties in the order its signature lists them;
10. the settings of things made and the schedules (phases 4 and 5 that are no watch), in the program's order;
11. the watches;
12. the stop;
13. the questions: `ask`, `compare`, `evidence`, `find`, in the program's order;
14. the film: the `film` line, then the shots, the captions and the stills, each in the program's order.

The lowering orders the calls of one phase by these groups first and by the program's order within a group (I3), so a
program and its printed form lower to one form. The order of declarations within group 9 is the program's: it fixes
the bodies' ids and the order the engine sums over them, which the cutover's gate compares bit for bit (archive/language.md
13).

K6. The layout: two spaces of indent a block level. One statement a line (D18). One space around the binary operators
`+`, `-`, `*`, `/` and around `=`; none around `^` and `.`. A call's parenthesis against its name, `polar(20 m/s, 45
deg)`.

One space after a comma. One space between a number and its unit. Unary minus against its operand. A name prints bare
where it is an identifier and no keyword, unit or function (S2), and quoted otherwise. A string prints with `\"` and
`\\` (L10).

A unit prints as the author wrote it, except `degrees`, which prints `deg` (D16).

K7. A comment stays with the statement it is attached to (L3), and moves with it when K5 moves the statement. A comment
at the end of a block stays at the end of that block.

K8. The printer writes the statements the tree holds. A default is no statement, so it is not printed: the program
stays what the author wrote, and the record lists the defaults (S35). Where the person sets a value in the sandbox
equal to its default, the sandbox's tree holds the statement, and the printer writes it.

### 8.4 Causes

K9. The printer writes the cause the author set for each value, and no value the Scene derives. A body's velocity
written `polar(20 m/s, 45 deg)` prints as written. Its two components, 14.142135623730951 m/s each with their ranges,
are the Scene's, in no statement of the tree. A param used in a value prints as its name: `v polar(20 m/s, angle)`.

A value a construct derives from its inputs (an electron's speed from its kinetic energy of 0.5 MeV, a rigid body's
moment of inertia from its shape, a planet's pull from its G M and radius) is the construct's to compute, and the
program states the inputs. The sandbox records a cause for each control (the text typed in a field, the word chosen in a
list), so its Save writes the person's own inputs. A value set by a drag has no cause and prints by K3.

The review found the writer printing `x (0.0, 0.30000000000000004) m`, `radius 6371000.0 m` for 6371 km and `step
3600.0 s` for 1 h (review 7.3). With the causes in the tree, the program prints `6371 km` and `1 h` as written.

| Code | Phase | Rule | Message | Help |
|---|---|---|---|---|
| E424 | types | K3 | the value V lies outside its own ends, L to U | ends that hold the value |

## 9. The tools

Part 2b begins here. Its rules carry the ids T (the tools), Q (the tests), M (the migration and the cutover) and B
(the build sprints).

### 9.1 The command

T1. `tools/world.py` is the language's command line. It imports `simulation.language` and the standard library
alone (CLAUDE.md rule 1: `tools/` reads `simulation/`), and runs from the repository's root with the project's
interpreter. Its commands:

| Command | What it does | Rule |
|---|---|---|
| `check FILE ...` | checks each program; prints its errors in the form of E1, or the summary of its record | T2 |
| `fmt FILE ...` | rewrites each program in the canonical form of section 8 | T3 |
| `explain FILE` | reads a checked program back in sentences, one a line | T4 |
| `explain CODE` | prints an error code's page | T5 |
| `bends [ID]` | lists the assumptions a scene may bend, or one of them | T6 |
| `pin [PART ...]` | writes `worlds/scene.lock`, the SHA-256 hash of each part | T7 |
| `lower FILE` | prints the intermediate form as JSON (I5) | T8 |
| `run FILE` | checks, lowers, runs to the stop, and prints the readings and the answers | T8 |
| `ask FILE EXPR` | runs the program once and prints the answer to one expression | T8 |
| `render FILE --out DIR` | runs the program and renders its film: `film.mp4`, `stills/`, `README.md`, `run.log` | T12 |
| `open FILE` | opens the sandbox with the program's Scene installed | T8 |
| `write KEY` | the present writer's command, kept until the switch | M2, M8 |

The exit status is 0 when every program checks and the command did its work, 1 when a program holds an error of the
person's (codes E101 to E802), and 2 when the compiler failed (E901) or the command line is malformed. Of the commands,
`fmt` writes the programs it is given and `pin` writes the lock file. Every other command reads.

### 9.2 Checking

T2. `check` prints each error as E1 gives it, in the order of the primary spans, up to 50 a program and then the line
`and N errors more` (E3). Then one summary line, `FILE: N errors.` A program with no error prints the summary of its
record: the version, the tier stated and needed, the axes, the count of calls by phase, the watches, the stop, the
questions, and each default record (S35) with its value, its range, its assumption and its sentence. Several files are
checked one by one, and the exit status is the worst of theirs.

The program of W4 prints:

```
$ python tools/world.py check worlds/tier0/BALL_DROP.scene
worlds/tier0/BALL_DROP.scene: language 1, 0 errors.
  tier 0, stated; the constructs need tier 0.
  axes 1; 5 calls: phase 2, 2; phase 3, 1; phase 5, 1; phase 6, 1.
  watches: landing. stop: when landing. questions: 1.
  defaults:
    axes 1 (exact; A1.14): axes 1, with no vector in the program
    Ball.v 0 m/s (exact; the language's choice of rest, reported): Ball.v 0 m/s, at rest
    integrator explicit_euler (A5.7): integrator explicit_euler, the Scene's default
    collisions none (A4.8): no collisions
    gravitation off (A5.1): no pull between bodies
    relativity off (A13.19): Newton's mechanics
```

The program of E5, with two faults, prints both and their count:

```
$ python tools/world.py check c2.scene
c2.scene:3:8-10: error E401: a mass is in kg, and 2 s is a time (rule 5.5).
  help: write the mass in kilograms, such as 2 kg.
c2.scene:4:9-12: error E401: a place is in m, and 3 kg is a mass (rule 5.5).
  help: write the place in metres, such as 3 m.
c2.scene: 2 errors.
```

`check --json` writes one JSON object a line for each error, with the fields of E1 (`code`, `phase`, `file`, `line`,
`first`, `last`, `message`, `help`, and `secondary`, a list of spans with their labels), then one object with the
summary. The sandbox's message area and the editor read this form. The text form is for a person at a terminal.

### 9.3 Formatting

T3. `fmt FILE ...` rewrites each program by the canonical printer (K1 to K9) and writes it back with LF line ends and
one newline at its end. `fmt --check` writes nothing, lists each program whose text differs from its canonical form,
and exits 1 where one does; `fmt --diff` prints the difference as a unified diff (the standard library's `difflib`).

A program with an error of phase 1 or 2 (lexical or syntax) is left as written and its errors are printed: the printer
needs the whole tree. A program whose errors are of later phases is formatted, since its tree holds every statement and
every cause, and its errors are printed. The guarantee lower(parse(print(t))) = lower(t) of K2 holds for a program that
checks. The formatter is idempotent by K2's second guarantee, so a second `fmt` changes no byte. The migration runs it
on every program (M4), and an editor may run it on save.

### 9.4 Reading a program back

T4. `explain FILE` reads a program back in plain sentences, line by line. It answers "what does this program say",
and it is the step at which a person confirms a program that a model wrote from their words (T11). Its rules:

1. Each line of the program that holds a statement, a property or an annotation gives one sentence, in the order of
   the lines, opened by the line's number. A comment line gives none.
2. A sentence is made from the checked tree and the intermediate form by the tables alone. A value is written by its
   cause as the author wrote it (K3). Where its unit is other than the slot's coherent SI unit, or it carries a range,
   the SI value and its range follow: `10 km/h, which is 2.7777777777777777 m/s with radius 4.4e-16 m/s`. A value whose
   range is the value alone is called exact.
3. Each row of the construct table carries its sentence, the field `say` (I6), with the slots in braces and an
   optional part in brackets: the body's `"A body named {name}."`, the mass's `"{owner}'s mass is {mass}."`, the
   force's `"A force named {name} acts on {body} with {value}[, from {start}][ to {end}]."`. The sentences of the
   language's own statements (tier, let, param, sweep, include, bend, model error, laws, watch, stop, ask, evidence,
   compare, find) are written in `explain.py`, one each.
4. After the lines come three paragraphs: the defaults, each record's sentence with its value, range and assumption
   (S35). The questions the run is asked. And the tier the program stands on, with the constructs that need it.
5. The explanation is a function of the program: the same program gives the same text. A program with an error is left
   unexplained. Its errors are printed and the exit status is 1, since a sentence for a refused line would state a
   meaning the program lacks.

The program of W4:

```
$ python tools/world.py explain worlds/tier0/BALL_DROP.scene
BALL_DROP.scene, written in language 1.
  line 2   The scene is called "Ball dropped from 20 m".
  line 3   The scene stands on Tier 0.
  line 4   Each step of the clock is 1 ms, which is 0.001 s, exact.
  line 5   The scene stands on the Earth: every body is pulled toward the Earth's centre by the Earth's own G M,
           with its range (A5.27).
  line 6   A body named Ball.
  line 7   Ball's mass is 0.5 kg, exact.
  line 8   Ball starts at 20 m along the scene's one axis, exact.
  line 9   A watch named landing fires when Ball's place along x reaches 0 m.
  line 10  The run stops when landing fires.
  line 11  The run is asked for the time of landing.
Left to the language:
  The scene has one axis, since the program writes no vector (A1.14).
  Ball starts at rest, 0 m/s, exact: the language's choice of rest, reported.
  The integrator is explicit Euler, the Scene's default (A5.7).
  Bodies pass through one another: no collisions (A4.8).
  No body pulls another: no gravitation between them (A5.1).
  The mechanics is Newton's (A13.19).
The run is asked one question: the time of landing, as the window the event surely lies in.
The scene stands on Tier 0, as stated; each construct it holds needs Tier 0.
```

T5. `explain CODE` prints the page of an error code from the code table (`tables/codes.toml`, section 4.4): the
code, its phase, the rule it enforces with the rule's statement, the message's template, the help, and the code's
golden case (Q3), the refused program with its output exactly as `check` prints it, beside the accepted program of the
same rule.

```
$ python tools/world.py explain E412
E412, types, rule S14: a slot marked <count> takes a count alone (D7).
  message: SLOT is a count, and V is not a whole number.
  help: a whole number.
Refused:
  scene "Example"
  axes 2
  path Wheel
    kind polygon
    centre (0, 0) m
    radius 1 m
    period 2 s
    kicks 3.7
  wheel.scene:8:9-11: error E412: kicks is a count, and 3.7 is a decimal.
    help: write a whole number of kicks, such as 4.
Accepted: the same program with kicks 8.
```

### 9.5 Bends and parts

T6. `bends` lists every assumption a scene may bend, read from `simulation.universe.BENDS` (each tier's bends,
registered by `register_bend`), in the order of the ladder (`physics/tiers.py`). Each row gives the id, the tier its law
belongs to (S33), the bend's title and the assumption's value in our universe, the values a bend may take, the form its
bend is written in (E504: a range `L to U`, a count, a switch, a word of a list, or a quantity of a named dimension),
and the programs of `worlds/` that bend it. `bends ID` prints one assumption at length, with the meaning the registry
gives a bent value. The help of E503 names the command, so a refused id leads to the list. The registry held 29 bendable
assumptions on 2026-12-01, the count of the review's probe C15. The command reads the count from the registry.

```
$ python tools/world.py bends A7.6
A7.6, Tier 7: Restitution's range.
  ours: e lies within 0, the points staying together, and 1, elastic.
  a bend may take: a lowest within -1 and 0 and a highest within 1 and 10.
  written: bend A7.6 L to U, such as bend A7.6 0 to 2 (D22).
  bent by: worlds/tier7/BALL_BOUNCES_HIGHER.scene, worlds/tier7/CRADLE_THAT_GAINS.scene
```

The fields are those `register_bend` records (`title`, `ours`, `allowed`, `meaning`, `kind`, `tier`). The two programs
are the presets of `simulation/presets/universes.py` that bend A7.6, once migrated (M2).

T7. `pin` writes the lock file of D20. It hashes the bytes of every part under `worlds/` (a file whose first
statement after the version line is `part`) by SHA-256 (FIPS 180-4; the standard library's `hashlib.sha256`) and
writes `worlds/scene.lock`: a comment line that names the command, then one line a part, its path from the
repository's root and its hash, sorted by path.

```
# worlds/scene.lock: the SHA-256 hash of each part's bytes, written by python tools/world.py pin (D20, E702).
worlds/parts/earth.scene sha256:9b07c1e5...31d5
worlds/parts/moon.scene sha256:5a11f0c2...0be4
```

The hashes above are shortened here. The file holds all 64 hexadecimal digits. `pin PART ...` pins the parts named and
keeps the other entries. For each entry it changes, `pin` prints the old and the new hash and the programs of `worlds/`
that include the part, so the person reads again the runs the change reaches. `pin --check` writes nothing and exits 1
where the lock and the parts differ: an entry with no part, a part with no entry, or a hash that differs. The compiler
reads the lock; `pin` is its one writer.

### 9.6 The run from the command line

T8. `lower FILE` prints the intermediate form as JSON (I5). For a program with sweeps it prints the first member's, and
`--member NAME=VALUE ...` names another. `run FILE` checks, lowers and runs to the stop (W5), then prints the readings
as `tools/run_preset.py`'s report prints them, each answer of W6 to W9 with its range and its label, proven or
estimated, and each E802 with its span. A program with sweeps runs every member, one process a member, in the order of
W1. `ask FILE EXPR` is the command that runs one reading of a program (section 5, item 4; review F20): it runs the
program once, types EXPR against the program's names by the checker (an expression of the grammar of `ask`, section
2.3), and prints its answer by W6; `ask FILE --each` reads expressions one a line from the standard input against the
same run, so a person questions one run for as long as they like. `open FILE` opens the sandbox, as on `main`.

T12. `render FILE --out DIR` checks and lowers the program, then renders its film (section 3.9) by the machinery of
`tools/film.py`: `viz/film/recorder.py` draws each frame from the scene's readings, ffmpeg writes `film.mp4`, `stills/`
holds a PNG at each still, and `README.md` and `run.log` record the run, as `tools/film.py` writes them. A program with
no film statement is shown by the default film. The rendering is one function of a form (`render_form` in
`tools/scene_tools/render.py`), which the toolchain's `render FILE.world` calls too. The command only reads its
arguments. A program with sweeps is refused (exit 2): a film shows one run.

### 9.7 The editor's grammar

T9. `tools/language_assets.py grammar` writes the editor's grammar, generated from the tables, to
`tools/editors/scene/`: `syntaxes/scene.tmLanguage.json`, a TextMate grammar; `language-configuration.json`, the line
comment `#`, the bracket pairs `()` and `[]`, and the quotation mark closed on typing. And `package.json`, which
declares the language `scene` with the extension `.scene` for Visual Studio Code and the editors that read TextMate
grammars. The folder is installed by a link from the editor's extensions folder; nothing is published. The grammar's
patterns, in the order they are tried, each with its scope:

| Pattern | Scope | Read from |
|---|---|---|
| `#` to the end of the line | `comment.line.number-sign.scene` | L3 |
| a string, with `\"` and `\\` as escapes and any other backslash marked | `string.quoted.double.scene`, `constant.character.escape.scene`, `invalid.illegal.escape.scene` | L10 |
| a tab, and a character outside ASCII outside a string or a comment | `invalid.illegal.scene` | L2, L4 |
| an ASSUMPTION | `constant.other.assumption.scene` | L7 |
| a LABEL after `tier` | `constant.numeric.tier.scene` | L7, L11 |
| a NUMBER | `constant.numeric.scene` | L7 |
| a keyword | `keyword.control.scene` | L9 |
| a function's name before `(` | `support.function.scene` | the function table |
| a unit or a product of units after a number or a `)` | `keyword.other.unit.scene` | the unit table, G16 |
| a construct's word at the start of a line, after its indent | `entity.name.type.construct.scene` | the construct table |
| a member after `.` | `variable.other.member.scene` | the reading table |

The lexer and the grammar read one list of keywords and one table of token forms, `tables/lexicon.toml` (the keywords of
L9 by version, the regular expressions of L7, the operators), so the colours an editor shows and the tokens the lexer
reads come from one source. Each pattern uses the syntax that Python's `re` and TextMate's Oniguruma library share (no
possessive quantifier, no `\h`), so a test compiles each with `re` and checks it on the spec's programs (Q9). The
grammar colours text. The checker decides what a program means, and the errors an editor underlines come from `check
--json` (T2).

### 9.8 The manual

T10. `tools/language_assets.py manual` writes `simulation/language/MANUAL.md`, generated from the grammar and the
tables. Its parts, in order: the introduction, how to run a program and how a program becomes a run, from short prose
files in `simulation/language/manual/` written by hand. The grammar, printed whole from `tables/grammar.ebnf`; the
header's annotations. The construct table, one section a tier, each construct with its forms, its slots (type, required,
default and the default's assumption), its tier and assumption, its Scene calls, its `example` program (I6) and that
program's explanation by `explain`; the reading members. The unit table with the source of each scale; the function
table.

And the error index, each code with its golden case (Q3). The page is generated whole: a test regenerates it and fails
where the file differs (Q9). On `main` the manual was written by hand and already differed from the parser (review 9).

### 9.9 The natural-language front end

T11. A description in words becomes a program through the Claude API (`docs/project/plans/platforms.md`, section 6;
archive/language.md section 10), in six steps:

1. The person describes a world in words.
2. A model writes a program in language 1.
3. `check --json` checks it. Its errors, each with its code, span and help, go back to the model, for at most three
   rounds.
4. `explain` reads the checked program back, and the sentences are shown beside the person's words, the defaults with
   them.
5. The person confirms, or corrects a sentence; a correction goes back to step 2 with the line it names.
6. On the person's confirmation the program runs, and the program is the record of what was asked.

The sentences are made from the checked program by the tables alone (T4), so the text the person confirms is the program
that runs, line for line, and no model stands between the program and its explanation. The defaults are listed because
each is a choice the description left open. The parameter search of archive/language.md section 7 asks the person for
those that change the answers to the questions.

## 10. The tests

### 10.1 The modules

Q1. The tests proper to a language (review 10, F21) are these modules, one or more a build sprint, so sprints that run
side by side write different modules (section 12). A module of the suite runs in under a minute. A run that takes longer
is a tool run detached, through `tools/queue_run.py`, with its log under `logs/`.

| Module | What it holds | Where it runs |
|---|---|---|
| `tests/test_language_tables.py`, `_errors.py`, `_syntax.py`, `_numbers.py`, `_form.py` | the tables (I6 to I8; `mph` is 1397/3125), the error records (E1 to E3), the tree, the shortest decimals (K3, K4), the intermediate form (I1 to I5) | the suite |
| `tests/test_language_lexer.py`, `_parser.py` | the lexer and the parser alone (Q2) | the suite |
| `tests/test_language_types.py`, `_literals.py`, `_evaluate.py`, `_records.py` | units, types, literals, the evaluation and the records (L12 to L15, S10 to S19, D13) | the suite |
| `tests/test_language_names.py`, `_signatures.py`, `_slots.py`, `_statements.py`, `_tiers.py`, `_defaults.py`, `_parts.py` | the checker's rules (S1 to S56), one module a sprint (section 12) | the suite |
| `tests/test_language_examples.py`, `_golden.py` | the specification's examples (Q4) and the golden diagnostics (Q3) | the suite |
| `tests/test_language_generated.py` | the programs generated from the grammar (Q5) | the suite, at the counts of Q5 |
| `tests/test_language_lower.py`, `_printer.py` | the lowering (W1 to W3) and the printer (K1 to K9) | the suite |
| `tests/test_language_run.py`, `_answers.py`, `_find.py` | the run (W5) and the answers (W6 to W10) | the suite |
| `tests/test_language_tools.py`, `_explain.py`, `_bends_pin.py`, `_run_ask.py` | the commands of `world.py` on programs of `tests/language/` (T1 to T8) | the suite |
| `tests/test_language_migration.py`, `_parity.py` | the rewrite rules of M3 and the parity of one preset (Q6) | the suite |
| `tests/test_language_conformance.py` | the specification against the tables and the code (Q9) | the suite |
| `tests/test_language_performance.py` | the compiler's time on 200 bodies (Q8) | the suite |
| `tests/test_language_corpus.py` | every program of `worlds/` checked, printed and lowered (Q7) | the suite |
| `tests/test_language_tierNN.py` | one module a tier: each construct row of the tier, its example checked and lowered to its calls (the K sprints of section 12) | the suite |
| `tools/language_parity.py` | the bit-for-bit round trip of every preset's program (Q6) | detached |
| `tools/language_corpus.py` | every program of `worlds/` run to its stop, and the generated programs at volume (Q7) | detached |

### 10.2 The lexer and the parser alone

Q2. The lexer's tests give a program's tokens, each with its class, its text and its span: the spec's accepted
programs, the ties of L7 (`1e3` a NUMBER, `14e` a LABEL, `A5.27` an ASSUMPTION, `A5.x` three tokens), the INDENT and
DEDENT of L5 at the end of a file with open blocks, and the comments as trivia on the token after them (L3). The
parser's tests give the tree of each production of sections 2.2 to 2.6, and each of the thirteen places of section
2.10 is decided both ways by a pair of programs: a watch's label and a watch's reading, a call and a name, the unit's
slash and a division, a word and an expression in a phrase.

### 10.3 Golden diagnostics

Q3. A golden case is a program and the output `world.py check` prints for it, exactly, in a pair of files of
`tests/language/golden/`: `E401_mass_in_seconds.scene` and `E401_mass_in_seconds.out`. The test checks every case and
compares the output's text with the `.out` file, character for character. A case whose name ends in `.run.out` is run as
well, for the codes the lowering and the run give (E801, E802).

1. Every code of section 4.4 with W11 and K3 has a case: 87 codes. The specification gives a refused program with its
   exact message for 41 of them (43 refused examples and the illustration of E5, extracted by Q4; E401 has four). Build
   sprint B31 writes a case for each of the other 46 from its rule's statement and the message template of the code
   table.
2. A case that needs a fixture holds it beside the program: a part and a lock file of its own for E701 to E705 (the
   checker takes the lock file's path as an argument, `worlds/scene.lock` by default), and a dataset named by its real
   key for E711 to E714, the measurement printed with no uncertainty for E713 and an upper limit for E714 chosen from
   `simulation/datasets` as it stands, with the key and the label in the case's first comment.
3. E901 has no program by design: each E901 is a missing rule (E7). Its test replaces an engine function the lowering
   calls by one that raises `KeyError`, and checks the output's form, `FILE:LINE:FIRST-LAST: error E901: the compiler
   failed on this line: KeyError: ...`, and the exit status 2.
4. A golden file changes by hand, in the commit that changes the message, with the reason in the commit's message. The
   harness has no option that rewrites the `.out` files, so a changed message is a decision someone read.
5. Each message and help line is checked by the word style's rule (`tools/style.py`), since the person reads them.

### 10.4 The specification's examples

Q4. `tools/language_examples.py` reads this specification and writes its examples as tests: each rule's accepted
program to `tests/language/accepted/RULE.scene`, and each refused program with its error block to a golden case,
`...` expanded to the lines `language 1` and `scene "Example"` and the file named as the error names it. An example
stated with a condition ("accepted where the dataset holds that label") carries its fixture. A test extracts the
examples again and compares them with the committed files, so a change to an example of the specification and a
change to its test land in one commit, and every accepted example checks with no error.

### 10.5 Programs generated from the grammar

Q5. The generator, `tests/language/generate.py`, makes programs by the standard library's `random.Random` from a seed,
so a run reproduces from its seed, in two levels (QuickCheck, K. Claessen and J. Hughes, ICFP 2000; grammar-based
fuzzing with code fragments, C. Holler, K.

Herzig and A. Zeller, USENIX Security 2012).

- Level 1 derives trees from `tables/grammar.ebnf`, bounded in depth: past depth 6 a nonterminal takes its shortest
  alternative. The leaves come from pools: names that avoid the reserved words, quoted names with both escapes,
  numbers in each form of L7 (an integer, a decimal, a leading point, a signed exponent), units of the table with
  products, powers, the one slash and the reciprocal, strings, assumption ids, and comments attached to statements.
  The statements stand in the canonical order of K5.
- Level 2 makes programs that check, from the construct table: rows the stated tier admits, each slot filled by its
  type (a quantity of the slot's dimension in a unit of that dimension chosen from the table, with its prefixes; a
  vector of N; a count; a word of the slot's list; a reference to a name declared anywhere in the program, above or
  below), watches on declared bodies, one stop, and questions.

The properties, for every generated program t:

1. parse(print(t)) = t, trees compared as K2 compares them.
2. print(parse(print(t))) = print(t).
3. The checker reports no error on a program of level 2.
4. lower(parse(print(t))) = lower(t) for a program of level 2, the forms compared as their JSON (I5), bit for bit.
5. A mutant (one token deleted, doubled, or replaced by a token of another class; one line's indent changed by one
   space; a fragment of another program spliced in) gives diagnostics whose spans lie inside the text, in the order of
   their spans, at most 50, with no exception and no E901. The lexer and the parser end on every input.

On a failure the harness shrinks the program, removing statements and block lines and replacing an expression by one of
its parts while the property still fails, and prints the seed and the shrunk program. The suite runs 300 programs of
level 1, 200 of level 2 and 300 mutants with the seeds 0 to 799. The detached corpus run (Q7) runs 10 000 of each kind
with a seed written to its log.

### 10.6 The bit-for-bit round trip of every preset

Q6. `tools/language_parity.py` takes each preset whose program in `worlds/` is whole (no `# not yet:` line, no error)
and compares the preset and its program in two ways.

1. The calls. The preset's build function runs on a recording proxy (the present writer's, moved to
   `tools/scene_recorder.py` at the switch, M8) and gives its calls. The program's intermediate form gives its calls.
   They are equal when the methods stand in one order and each argument is equal bit for bit: a quantity's value, lower
   and upper ends by `float.hex`, and its dimension. A vector component by component.

   A reference by the index of the call that declared its object. A count, a word, a switch and a text by equality.
   Before the comparison each list drops the calls that set a setting to the Scene's default for it (S36), such as
   `set_axes(1)`, since such a call leaves a fresh Scene's state as it was (M5).
2. The readings. The preset and the program are each built on a fresh Scene. Each gives the snapshot of
   `tools/compare_runs.py` after its 20 steps (floats by `float.hex`), and, for a scene with a stop, the record of its
   run to the stop (W5): each watch's events with their windows, every body's final state, the Laws table's verdicts and
   the evidence rows. The two are equal when their JSON is equal.

The verdict of each preset is one of equal, calls differ (the first call and argument that differ) and readings differ
(the first reading that differs), written to `parity.tsv` in the run's log. The tool runs detached, through
`tools/queue_run.py`, and takes `--tier T` for one tier's presets, the form the cutover's gate uses (M12). The round
trip of `tests/test_language.py` on `main` compares the bodies' places and velocities by the overlap of their ranges
(review 10). Q6 compares the bits.

### 10.7 The corpus

Q7. The corpus is every program of `worlds/`, parts included, and it is checked on every change to the language, its
tables, `worlds/` or the engine, in two parts.

1. `tests/test_language_corpus.py`, in the suite: each program checks with no error, or with E604 alone where the
   migration's record lists it with no stop (D31); `fmt --check` finds it canonical. It lowers to a form; `explain`
   reads it back with no exception. A part is checked as a part (G3). The build sprint that writes the test measures its
   time on the corpus. Above a minute, the test takes the programs changed since the base commit and the detached run
   takes the rest.
2. `tools/language_corpus.py`, detached: each program run to its stop, each member of a sweep, and its record (W5)
   compared with the record of the same program at the base commit. The base's records are made once a commit and shared
   by the worktrees, as `tools/base_snapshot.py` shares the snapshots of `compare_runs.py`, in
   `~/.cache/physics-engine-gates/language/<sha>.json`. Every reading that a change moves is listed with its program.
   The run adds the generated programs of Q5 at volume.

The verifier (`.claude/agents/verifier.md`) runs both parts for a branch that touches those paths, before the
reviewer merges it.

### 10.8 The compiler's time

Q8. The program of the test holds 200 bodies, each a block with a mass, a place `(k, 0) m` and a velocity `polar(20 m/s,
k deg)` with k from 0 to 199, so no two calls of `polar` share their arguments. A force on each body from 0 s to 1 s. A
watch on each body. And one stop: about 1 200 lines. The compiler (lexing, parsing, checking and lowering to the form;
the Scene's construction belongs to the run) takes under 1 s, the median of three runs, on the reference machine, the
owner's ten-core computer, where the test was measured.

The bound rests on a measurement of the present compiler, taken on 2026-12-01 on that machine with a program of 200
bodies, each with a mass, a place and `polar(20 m/s, k degrees)`: 1 006 lines parsed in 0.011 s to 0.015 s and compiled
in 0.85 s to 0.94 s over three runs. Under `cProfile`, `mathematics.angles.polar` held about nine tenths of the time in
600 calls, three a body, since the present compiler evaluates a value in its checks of the dimension and again to lower
it. Each call sums the series of the proven enclosures of sine and cosine, about 1.4 ms a call. The new checker
evaluates each expression once, its type and its value in one walk (S19), so the 200 calls of `polar` take about 0.3 s,
and the rest of the program has about 0.7 s, some forty times what the present parser takes to parse them. Calls of the
function table are kept on the exact values of their arguments, since each function is pure (S19), so a program that
writes `polar(20 m/s, 45 deg)` for every body evaluates it once.

A second case of 400 bodies takes under 2.2 times the first, so a pass whose time grows faster than n log n fails it:
the stable topological order of I3 and the resolution of names of S3 are each O(n log n) at most, and every other
pass visits each statement a bounded number of times (S47).

### 10.9 The specification against the code

Q9. `tests/test_language_conformance.py` holds the specification and the code to one another:

1. `tables/grammar.ebnf` equals the EBNF of section 2, with K3's form of the uncertainty, read from this file.
2. The unit table of L12, the function table of S17 and the code table of section 4.4, with the rows W11 and K3 add,
   equal the rows of `units.toml`, `functions.toml` and `codes.toml`.
3. The parser accepts every program level 1 derives, and the checker every program level 2 derives (Q5, properties
   1 and 3).
4. Every row of the construct table has a `say` and an `example`. Every slot of the row appears in its `say`. Each
   example checks with no error and lowers to calls of the row's methods.
5. Each Scene method a row's template names exists on the Scene, and each argument it names is a parameter of the
   method (`inspect.signature`).
6. `simulation/language/MANUAL.md` and the files of `tools/editors/scene/` equal their generator's output. Every
   keyword, unit, function and construct word of the tables appears in the editor's grammar. Each pattern compiles with
   Python's `re`, and on the spec's accepted programs it gives each token the class the lexer gives it.

## 11. The migration and the cutover

### 11.1 The programs

M1. The migration takes every program written in the present dialect to language 1. They are:

1. the 12 programs of `worlds/examples/` on `main`;
2. the programs written by hand at Stop 1, on `stop01/integration` at `45f44c07`: 17 in `worlds/tier0/` and 14 in
   `worlds/tier1/`;
3. the presets' programs, written by the present writer, `program_of` (M2). The coverage run of record on
   `stop01/language` (`docs/lab/language_coverage.md`, 2026-11-30) counted 567 presets: the writer writes 547 (216
   whole, 270 partly, 59 outside the Scene, 2 that the present compiler refuses) and fails on 20.

A preset with a program written by hand keeps that program, which holds the author's causes. The writer's text holds the
values the Scene derives (review 7.3). The counts at the migration are the migration's record's (M5), since the presets
grow with each stop.

### 11.2 The steps

M2. The presets' programs become files. `world.py write --all`, the present writer on the present compiler, writes
each preset's program to `worlds/tierT/KEY.scene`, T the preset's tier as the folders of Stop 1 name it (`tier0`,
`tier11a`), and skips a key whose file exists. A preset the writer fails on is listed with its exception and gets no
file.

M3. `tools/migrate_language.py` rewrites each program. It reads the program with the present lexer, whose tokens carry
their lines and columns, and rewrites the text at those columns. The text between the tokens, comments and blank lines
included, stays as written. The rules, each applied where its form occurs:

| Id | The present dialect | Language 1 | Rule |
|---|---|---|---|
| M3.1 | no version line | `language 1` as the first line | D1, L1 |
| M3.2 | a slash followed by a product, read on `main` as a quotient by the first unit alone: `kg/m s` is kg s/m, `J/kg/K` is J/(kg K) | the unit the present compiler reads, with one slash: `kg s/m`, `J/(kg K)` | D4, G16 |
| M3.3 | a reciprocal of a product, `1/m s`, read on `stop01/language` as 1/(m s) | `1/(m s)` | D4 |
| M3.4 | `1/UNIT` with no number before it, the value one in a reciprocal unit: `rate 1/s` | `rate 1 1/s` | D5 |
| M3.5 | the function `degrees(N)` of a number N | `N deg`; a call on any other argument is listed for a rewrite by hand | D16 |
| M3.6 | a body named by a word version 1 reserves (a keyword, a unit or a function): `body A` | `body "A"`, and every reference to it quoted: `"A".x`, `on "A"` | D32, S2 |
| M3.7 | a let, a param or a watch's label named by a reserved word: `let g = surface_pull(earth)` | the name with the digit 0 appended, every use renamed: `let g0`; where `g0` is taken, `g1`, and on | D32 |
| M3.8 | a bend's range written as a pair: `bend A7.6 (0, 2)` | `bend A7.6 0 to 2` | D22 |
| M3.9 | `ask angle between A.v and B.v` | `ask angle(A.v, B.v)` | D25 |
| M3.10 | `find P so that E = T within TOL` | `find P where E = T within TOL` | D23 |
| M3.11 | `ask E at M` where E holds more than one reading; the present parser samples the whole expression at M | listed for a rewrite by hand, each reading with its own `at` | D24 |
| M3.12 | `compare X with dataset NAME` | listed for a rewrite by hand as `evidence "THEORY": X against dataset KEY "label"`, since the theory's name is the author's | D12 |
| M3.13 | the units `t`, `d`, `u` and `min`, where a program writes them | `tonne`, `day`, `Da` and `minute` | D15, D33 |
| M3.14 | a program with no stop | no stop written; the program is listed (D31) | D19 |
| M3.15 | a `# not yet:` line of the writer | kept as it stands, a comment | L3 |

The corpus of Stop 1 holds a case of M3.6 and one of M3.7: `TWO_NORMS_AT_ONCE` names a body `A`, the ampere's symbol
in version 1, and `LONG_SHOT` names a let `g`, the gram's.

M4. Each rewritten program is formatted by `world.py fmt` (T3): the canonical order of K5, the layout of K6, and `deg`
for `degrees` (D16). The program `CLOCK_THAT_ROUNDS` of Stop 1,

```
scene "A clock that rounds"
axes 1
tier 0
bend A0.44 nearest
step 360.0 s
clock register 0.1 s places 23

body Scud
  place 0.0 m
  velocity 3750 mph
  acceleration 0.0 m/s^2

body "Range gate"
  place 0.0 m
  velocity 1676.400399684906 m/s +- 1.3642420526593924e-12 m/s
  acceleration 0.0 m/s^2

stop at 360000.0 s
```

becomes, by M3.1 and the formatter,

```
scene "A clock that rounds"

tier 0

bend A0.44 nearest

axes 1
step 360.0 s
clock register 0.1 s places 23

body Scud
  place 0.0 m
  velocity 3750 mph
  acceleration 0.0 m/s^2

body "Range gate"
  place 0.0 m
  velocity 1676.400399684906 m/s +- 1.3642420526593924e-12 m/s
  acceleration 0.0 m/s^2

stop at 360000.0 s
```

Every number keeps the text its author or the writer wrote (K3), so `360.0 s` stays `360.0 s` and the range gate's
velocity keeps its seventeen digits. A value the writer derived becomes a cause in its tier's cutover, where the
construct table holds the construct that states it (M13).

M5. The migration's check is the round trip of each program, in three parts:

1. The new compiler checks the program in language 1.
2. The calls of its intermediate form equal, bit for bit, the calls the present compiler makes for the program's
   present text, recorded on the present compiler's Scene by the writer's recording proxy and compared as Q6 compares
   them, the calls that set a setting to its default dropped: the writer writes `axes 1` for a preset that makes no
   `set_axes` call.
3. `fmt --check` finds the program canonical.

Each program receives one state in the record:

| State | Meaning |
|---|---|
| migrated | the three parts hold |
| no stop | the three parts hold, with E604 alone in part 1 (D31) |
| partly | the program holds `# not yet:` lines; the three parts hold for the rest of its calls |
| waiting | the new compiler refuses a word whose row is still to be built (E221, E222 or E224 on a construct of a later build sprint, which the record names) |
| by hand | a rule of M3 listed a line for a person (M3.5, M3.11, M3.12) |
| refused | the new compiler reports an error the rewrite did not foresee: a finding for this specification or for a rule of M3 |
| not written | the writer failed on the preset (M2) |

The record is `logs/language_migration_<stamp>/migration.tsv` (each program's path, key, tier, state, the rules
applied with their lines, the renames, the first error) and `summary.md`, the counts by state and by tier. A program
in the state waiting is checked again by the build sprint that builds its word, which runs `tools/migrate_language.py
--check --tier T`.

M6. The include lock. The migration makes the folder `worlds/parts/` with a README of three lines, and
`worlds/scene.lock` by `world.py pin`, which holds its comment line alone: no program of the present dialect includes
a part. A part enters when a sprint takes a piece several programs repeat (a planet's record, an apparatus) into a
part, a change with its own parity run (Q6).

M7. The 12 examples migrate in place, in `worlds/examples/`, and remain the manual's examples. Eleven of them name a
preset; each is checked against its preset by Q6 as any program is. `ELECTROSTATICS_OFF` names no preset (review 7.5)
and is checked by the corpus alone.

### 11.3 The switch

M8. The new compiler replaces the present one in one commit, the switch, made when the corpus (Q7) passes on the
migrated programs and the parity run (Q6) gives equal for every migrated program of Tiers 0 and 1. The commit holds:

1. the migrated programs written into `worlds/` (M2 to M4), with `worlds/parts/` and `worlds/scene.lock` (M6);
2. the present compiler's files deleted from `simulation/language/`, and `simulation/language_next/` moved into their
   place with its imports renamed (D30);
3. the writer's recording proxy moved to `tools/scene_recorder.py`, where Q6 and M5 read it; `program_of` and the
   `write` command retired (K1);
4. `scene_program`, the sandbox's Save as program..., kept as a builder of a tree from the Scene's start state whose
   values carry no cause, printed by the new printer (K3). The sandbox's tree of edits with their causes (K9) is a later
   sprint of the sandbox's own;
5. `tools/world.py`, `tools/language_coverage.py` and `viz/programs.py` reading the new package, and
   `tests/test_language.py`'s scenarios kept where they hold, as cases of Q6.

The commit's gate is the suite, the corpus (Q7), `tests/test_architecture.py`, the style scan, and the sandbox opening
a migrated program (`world.py open worlds/tier0/BALL_DROP.scene --screenshot`).

### 11.4 The cutover, tier by tier

M10. The cutover of archive/language.md section 13 runs tier by tier in the ladder's order, Tiers 0 and 1 first, each at its
stop's step 6. A tier's cutover starts when the switch (M8) and the build sprints of the tier's construct rows (section
12) have landed. On `stop01/language`'s coverage, every preset of Tiers 0 and 1 was written whole: 29 and 40.

M11. A preset of the tier is ready when its program is in the state migrated (M5). Each field of its `Preset` is an
annotation of the program (section 2.7: `description`, `focus` as `follow`, `view`, `shows`, `strobe`, `stacked`,
`compare` as `steps`, `saved`). And each of its evidence rows is an `evidence` line of the program (W9), or its evidence
function is listed to stay (M14).

M12. The gate, for each ready preset: `tools/language_parity.py --tier T` gives equal (Q6: the calls and the readings,
bit for bit, the evidence rows among them). The tier's record, `docs/lab/language_cutover.md`, lists each preset with
its verdict.

M13. The tier's cutover sprint writes into each program what the migration left: the stop of a program listed with no
stop, taken from the moment its explainer reads its last figure, with a stop of the same time made on the Python side
for the gate's run. And the causes of values the writer derived, where the construct table now holds the construct that
states them (an electron's kinetic energy of 0.5 MeV for its speed, `ELECTRONS_AT_THE_ULTIMATE_SPEED`; review 7.3), each
change gated by M12.

M14. The loader. `simulation/presets` builds each ready preset of the tier from its program, `Preset.from_program`
over `worlds/tierT/KEY.scene`: the title and description from the header, the tier, the annotations as the fields of
M11, the evidence from the evidence lines. The explainer and the saved run are found by the key, as now. An evidence
function that the program's evidence lines cannot state yet stays a Python function found by the key, listed in the
tier's record. The preset's build function is deleted in the commit that cuts its tier over. `tests/test_architecture.py`
gains the rule of archive/language.md 13, item 3: a preset of a tier cut over (the list `CUT_OVER` in
`simulation/presets/__init__.py`) with a Python build function fails.

M15. The call order (D27). Where the gate finds a preset whose readings differ, and its calls differ only in their order
inside one phase, the preset is listed in the tier's record with its first differing reading, and its order is kept as
the preset's. Where one order of the rows involved serves every preset of the tiers cut over, the construct table takes
that order (a change of the table, gated again over those tiers). Otherwise the preset keeps its build function, and the
coordinator decides (item 94).

M16. The measure. `tools/language_coverage.py` counts, by tier, the presets whose source is a program beside those
whose program is whole, in `docs/lab/language_coverage.md` (archive/language.md 13). After a tier's cutover its first count is
its presets less those its record lists, each with its reason.

## 12. The build plan

### 12.1 How the sprints are cut

B0. Each sprint below has one checkable result, the check that closes it, and is sized for a Haiku builder at high
effort (`.claude/skills/delegation/SKILL.md`): one stage of the compiler, or four to six constructs of the table. Each
names the files it writes, its tests and the programs it must handle. A sprint commits and pushes its branch at its end,
and the reviewer merges it (CLAUDE.md, the delegation rules). The sprints merge in the order of the table, and the
construct sprints of a tier before that tier's cutover.

Two sprints run at once only where they write no file in common. The column "After" gives the sprints whose results a
sprint reads, and section 12.4 gives the lanes that run side by side, at most seven agents at once.

The new compiler grows in `simulation/language_next/` (D30), written `next/` in the tables, with its tables in
`next/tables/`. The commands grow in `tools/world_next.py`, which runs the command `C` from the module
`tools/scene_tools/C.py`, so two commands are two files. At the switch `tools/world_next.py` becomes `tools/world.py`
(M8). The programs a sprint must handle are of three sets: `tests/language/accepted/` (the specification's accepted
examples, B4), `tests/language/golden/` (the refused ones and the cases of Q3), and `tests/language/corpus/tierT/` (the
migration's programs in language 1, B8, moved into `worlds/` at the switch).

Each sprint's tests are the ones it names, run alone (`python -m pytest tests/test_language_lexer.py`). The suite, the
corpus and the parity run are the verifier's before a merge (Q7).

### 12.2 The compiler

| Id | Result, the check that closes it | Files | Tests | Programs | After |
|---|---|---|---|---|---|
| B1 | `tables.load(1)` gives version 1's 41 keywords (L9), the token forms of L7, the 32 units of L12 with their scales as exact fractions (`mph` 1397/3125, `day` 86400) and their kinds, and the 12 functions of S17; a row with a field missing is refused with its file and line | `next/tables.py`, `next/tables/lexicon.toml`, `units.toml`, `functions.toml` | `tests/test_language_tables.py` | none | none |
| B2 | an error record of E1 with its six fields prints the examples of S4 (E301) and S34 (E419) exactly, in text and in JSON; errors sort by span and stop at 50 with the count of the rest; `codes.toml` holds the 87 codes of section 4.4, W11 and K3 | `next/errors.py`, `next/tables/codes.toml` | `tests/test_language_errors.py` | none | none |
| B3 | `next/tables/grammar.ebnf` equals the EBNF of section 2 with K3's uncertainty, read from this file (Q9, item 1) | `next/tables/grammar.ebnf` | `tests/test_language_conformance.py` | none | none |
| B4 | `tools/language_examples.py` writes the specification's accepted examples and its 43 refused examples (41 codes) with their outputs, the illustration of section 4.2 with them; extracting them again changes no file (Q4) | `tools/language_examples.py`, `tests/language/accepted/`, `tests/language/golden/` | `tests/test_language_examples.py` | this specification's examples | none |
| B5 | the tokens and the tree: a node a production of sections 2.2 to 2.6, spans and trivia left out of equality (K2); a test reads the productions from section 2 of this specification and finds a node for each | `next/syntax.py` | `tests/test_language_syntax.py` | none | none |
| B6 | the Tier 0 re-opening of D26: `Scene.watch_extremum(object_id, reading, axis, kind)` locates a reading's extremum inside the step by the step's own rule (A0.15: the place is the step's quadratic in time, so its vertex lies at t = t₀ − v₀/a), its window the stretch of time the vertex surely lies in from the ranges of v₀ and a, its value the hull of the reading over the window; a velocity component's extremum lies at a step's end where the acceleration changes sign. A ball thrown up at 20 m/s on the Earth's pull gives a top whose window holds the calculator's moment v₀/g_R and whose value holds v₀²/(2 g_R) | `simulation/scene.py`, the module that locates the watches' events, `physics/assumptions/tier0.py`, `docs/notes/tier_notes/tier0.md` | the Tier 0 test module of the watches | none | none |
| B7 | K3's shortest decimals: the sum 0.1 + 0.2 with no cause prints `0.30000000000000004 (0.29999999999999994 to 0.30000000000000009)`; for 10 000 random binary64 ranges, the printed ends read back to the same three numbers; K4's coherent units (`kg m^-1 s^-2`, `1/(m s)`) | `next/numbers.py` | `tests/test_language_numbers.py` | none | none |
| B8 | the migration's rewrite (M2, M3): the presets' programs written by the present writer (run detached through `tools/queue_run.py`), and every program rewritten by M3.1 to M3.15 into `tests/language/corpus/tierT/`, with the record of M5's states so far; each rule has a test on one line, and `LONG_SHOT` and `TWO_NORMS_AT_ONCE` give `let g0` and `body "A"` | `tools/migrate_language.py`, `tests/language/corpus/` | `tests/test_language_migration.py` | `worlds/examples/`, the programs of Stop 1, the presets' programs | none |
| B9 | the lexer of L1 to L11: the spec's accepted programs and the corpus lexed with no error; the ties of L7; INDENT and DEDENT of L5; trivia of L3; E101 to E106, E108, E109 at their spans | `next/lexer.py` | `tests/test_language_lexer.py` | accepted, corpus | B1, B2, B5 |
| B10 | the expressions and units of sections 2.5 and 2.6: precedence of G11 (`-2^2` is −4, `(2 m)^-1`), vectors of G12, calls of G13 with named arguments, readings and samples of G14, records, the uncertainty's three forms, the unit's slash at LL(3) (place 8 of section 2.10); E214, E215, E217, E218 | `next/expressions.py` | `tests/test_language_parser.py` (expressions) | accepted | B9 |
| B11 | the statements of sections 2.2 to 2.4 and 2.7 and the generic construct; the thirteen places of section 2.10, each decided both ways; E200 to E204, E210, E216; every accepted program and every corpus program parses | `next/parser.py` | `tests/test_language_parser.py` (statements) | accepted, corpus | B10 |
| B12 | the parser's recovery (E4, E5): the program C2 gives both its errors; a broken property inside a block skips its line and keeps the block; a statement left out by an error still declares its name | `next/parser.py` | `tests/test_language_parser.py` (recovery) | golden | B11 |
| B13 | the intermediate form of I1 to I5, as data with its JSON; the call of I5's example prints exactly as I5 gives it | `next/form.py` | `tests/test_language_form.py` | none | B5 |
| B14 | the types of units and quantities (L12, L13, S10 to S13): `km/h` scales by 5/18 exactly; `deg/s` is Q(s⁻¹, 1) and `1/s` is Q(s⁻¹, 0); `J/(kg K)`; the operations of S11 and S13, with E403, E404, E409, E410 decided as values | `next/units.py`, `next/types.py` | `tests/test_language_types.py` | none | B1, B5 |
| B15a | the literals: the scale applied once (L13: a power of ten shifts the decimal; another rational multiplies by the engine's arithmetic, rounding in the range); `+-` and `(quoted)` in the written unit (L15: `45 deg (quoted)` has radius 0.008726646259971648 rad); the ends form of K3 (E424); E107 on the scaled value; E402 | `next/evaluate.py` | `tests/test_language_literals.py` | accepted | B2, B14 |
| B15b | the expressions: every expression evaluated once, its type and value in one walk, by `mathematics.quantity`, `mathematics.vector` and `mathematics.angles` (S19); calls through the `by` of the function table, kept on their arguments' exact values (Q8); E405, E406 | `next/evaluate.py` | `tests/test_language_evaluate.py` | accepted | B15a |
| B15c | the records of D13: `dataset KEY "label"` as a Record, and as its 3σ range in a quantity's slot (`Measurement.range`, A0.40); E711 to E714 on real records of `simulation/datasets` | `next/records.py` | `tests/test_language_records.py` | golden | B14 |
| B16 | the names of S2 to S8: one namespace and the per-owner ones of S4; E301 to E310, with the nearest declared name within two edits; the lets ordered by their uses, E310 on a cycle | `next/names.py` | `tests/test_language_names.py` | accepted, golden | B2, B11 |
| B17 | the construct table's schema (I6, D28) and the matcher: a form of section 2.8 read into a production over words and typed holes; a phrase matched against a word's forms, its holes bound to slots; E220, E221 with the nearest word, E222 with the word's properties; tested on a fixture table of four rows | `next/signatures.py`, `next/tables.py` (the loader of `constructs/`), `tests/language/fixtures/constructs/` | `tests/test_language_signatures.py` | none | B1, B5 |
| B18a | the slots' types: S18 (E401 at the value's span, both types written as units), counts (S14, E412), switches and words (S15, E413, E418), calls (S17); the vector slot on a line and in a plane (S18) | `next/check.py` | `tests/test_language_slots.py` | accepted, golden | B15b, B16, B17 |
| B18b | the language's statements typed (S20 to S29: E407, E408, E414 to E417) and the readings of S6 from `next/tables/readings.toml` (E307, E308) | `next/statements.py`, `next/tables/readings.toml` | `tests/test_language_statements.py` | accepted, golden | B15b, B16 |
| B19 | the tiers, the bends and the axes (S30 to S34): the tier needed by each construct, word and function, read against `physics/tiers.py`; the bends against `simulation.universe.BENDS` and each bend's form; E419 to E422, E501 to E504 | `next/stance.py` | `tests/test_language_tiers.py` | accepted, golden | B18a, B18b |
| B20 | the counts and the defaults (S35, S36, S50 to S56): E601 to E608, E610, E605; a default record for each slot S36 lists; the force's spans of S56 | `next/defaults.py` | `tests/test_language_defaults.py` | accepted, golden | B18a, B18b |
| B21 | the params, the sweeps and the parts (S40 to S47, W1): a sweep's members exact from the decimals (S42), the product bounded at 1000; a part read and its hash checked against a lock (S45); E701 to E705, E731 to E736 | `next/expand.py` | `tests/test_language_parts.py` | golden, with the fixtures of Q3 | B18a, B18b |
| B22 | the printer of K1 to K9: the example of K2 printed exactly; the canonical order of K5, the layout of K6, comments kept (K7), names quoted where reserved (S2); print(parse(print(t))) = print(t) on every accepted program | `next/printer.py` | `tests/test_language_printer.py` | accepted | B5, B7, B17 |
| K1 | Tier 0's settings: `axes`, `step`, `integrator`, `planet`, `accelerate`, `clock`, each with its forms, slots, phase, `once`, tier, assumption, calls, `say` and `example` (I6) | `next/tables/constructs/tier00.toml` | `tests/test_language_tier00.py` | the corpus of Tier 0 | B17 |
| K2 | the `body` with its properties `x`, `v`, `a`, `mass`, `gm`, `radius`, `rate` and the call S32 chooses (E423), its template of `add_rigid_body` naming the slot `shape` whose row K8 adds (a body with a shape gives E222 until then); `metric` | `constructs/tier00.toml`, `constructs/tier01.toml` | `tests/test_language_tier00.py`, `tests/test_language_tier01.py` | the corpus of Tiers 0 and 1 | K1 |
| K3 | the `path`, its six kinds as six forms, each kind's quantities as slots | `constructs/tier01.toml` | `tests/test_language_tier01.py` | the corpus of Tier 1 | K2 |
| B23 | the lowering of W2 and W3 with the phases and the stable order of I3: W4's program lowers to its five calls and six default records exactly; a force written above its body is made after the body; a row with `built = false` gives E224 | `next/lower.py` | `tests/test_language_lower.py` | accepted, the corpus of Tiers 0 and 1 | B13, B19, B20, B21, K3 |
| B24 | the run of W5: a Scene made from the form, each reference turned into its object's id; E801 at the argument's span with the assumption behind the refusal (`readings.assumptions_behind`, A0.39); E901 for any other exception; `BALL_DROP`'s program and preset give one landing event, bit for bit | `next/run.py` | `tests/test_language_run.py` | the corpus of Tier 0 | B23 |
| B25 | the answers of W6 to W9: a reading at a time inside a step by A0.15's quadratic, a reading at an event as its hull over the window, `at each`, `max` and `min` over the steps, the variants of W7, `compare`, `evidence` through `simulation.data.compare`; E802 | `next/answers.py` | `tests/test_language_answers.py` | the corpus of Tiers 0 and 1 | B24 |
| B26 | the commands `check` (T2, text and JSON), `fmt` (T3, with `--check` and `--diff`) and `lower` (T8) | `tools/world_next.py`, `tools/scene_tools/check.py`, `fmt.py`, `lower.py` | `tests/test_language_tools.py` | accepted, golden, corpus | B22, B23 |
| B27 | `explain FILE` and `explain CODE` (T4, T5): W4's program reads back as T4 gives it; every construct row and statement has its sentence | `next/explain.py`, `tools/scene_tools/explain.py` | `tests/test_language_explain.py` | accepted, the corpus of Tiers 0 and 1 | B23 |
| B28 | `bends` and `pin` (T6, T7): A7.6's page as T6 gives it; the lock written, `--check` exiting 1 on a changed part | `tools/scene_tools/bends.py`, `pin.py` | `tests/test_language_bends_pin.py` | the fixtures of Q3 | B19, B21 |
| B29 | the editor's grammar and the manual generated (T9, T10), with Q9's items 4 to 6 for the rows built | `tools/language_assets.py`, `tools/editors/scene/`, `next/manual/`, `next/MANUAL.md` | `tests/test_language_conformance.py` (assets) | accepted | B2, B3, K1 |
| B30 | `run` and `ask` (T8), `ask FILE --each` on one run | `tools/scene_tools/run.py`, `ask.py` | `tests/test_language_run_ask.py` | the corpus of Tier 0 | B25 |
| B31a | the golden harness of Q3 and the cases of the codes E101 to E424 that the specification gives no example of | `tests/test_language_golden.py`, `tests/language/golden/` | the module itself | golden | B21, B26 |
| B31b | the cases of the codes E501 to E901 that the specification gives no example of, E801 and E802 run, E901 by an injected fault | `tests/language/golden/` | `tests/test_language_golden.py` | golden | B24, B31a |
| B32a | the generator of level 1 and the properties 1, 2 and 5 of Q5, with shrinking | `tests/language/generate.py` | `tests/test_language_generated.py` | generated | B12, B22 |
| B32b | the generator of level 2 and the properties 3 and 4 of Q5 | `tests/language/generate.py` | `tests/test_language_generated.py` | generated | B23, B32a |
| B33 | the watch extremes of D26 in the language: `watch W: R max` lowers to `watch_extremum` (W3), the row's `built = false` removed; the thrown ball's top read by `watch top: Ball.y max` | `next/lower.py`, `constructs/tier00.toml` | `tests/test_language_tier00.py` | a Tier 0 program of a throw | B6, B23, K3 |
| B34 | the compiler's time (Q8): 200 bodies under 1 s, 400 under 2.2 times that | `tests/test_language_performance.py` | the module itself | generated | B23 |
| B35 | the parity run of Q6: the recording proxy copied to `tools/scene_recorder.py`; `--tier 0` and `--tier 1` run on the corpus | `tools/language_parity.py`, `tools/scene_recorder.py` | `tests/test_language_parity.py` (one preset) | the corpus of Tiers 0 and 1 | B24 |
| B36 | the corpus of Q7: the fast part in the suite, the detached run with the base's records shared | `tests/test_language_corpus.py`, `tools/language_corpus.py` | the module itself | corpus | B26, B27, B35 |
| B37 | `find` (W10): `LAUNCH_45` with `find elevation where range = 35 m within 1 cm` gives both angles with their proofs, and a range of 45 m, above the flight's 40.8 m, gives the cells that excluded zero | `next/search.py` | `tests/test_language_find.py` | a Tier 1 program of a launch | B25 |
| B38 | the migration run again on the current `main` (M2 to M5): the programs formatted, checked and compared; Tiers 0 and 1 in the state migrated or listed, the later tiers in the state waiting; the record written | `tools/migrate_language.py`, `tests/language/corpus/` | `tests/test_language_migration.py` | corpus | B8, B26, B35, K3 |
| B39 | the switch of M8, one commit | M8's list | the suite, Q7, `tests/test_architecture.py`, the style scan | `worlds/` | B23 to B38 |
| B40 | the cutover of Tier 0 (M10 to M16): its presets built from their programs, their build functions deleted, the rule of M14 in `tests/test_architecture.py`, `Preset.from_program` reading the annotations of section 2.7 | `simulation/presets/` (Tier 0's modules, `preset.py`, `__init__.py`), `worlds/tier0/`, `tests/test_architecture.py`, `docs/lab/language_cutover.md` | `tests/test_language_tier00.py`, the parity run `--tier 0` | `worlds/tier0/` | B39, B33 |
| B41 | the cutover of Tier 1 | `simulation/presets/` (Tier 1's modules), `worlds/tier1/`, `docs/lab/language_cutover.md` | the parity run `--tier 1` | `worlds/tier1/` | B40 |

### 12.3 The constructs of Tiers 2 to 18a

Each sprint below writes the rows of the construct table it names into the file of each row's earliest tier (D28), each
row with its forms, slots, phase, `once`, tier, assumption, calls, `say` and `example`. Its test module checks each
example, its lowering to the row's calls, and the tier's programs, which move from the state waiting to migrated
(`tools/migrate_language.py --check --tier T`). Every sprint here comes after B23. The cutover of tier T comes after the
sprints of its rows and the cutover of the tier before it, in the ladder's order.

| Id | Rows | Files (`next/tables/constructs/`) | Tests | Programs |
|---|---|---|---|---|
| K4 | `force`, `pair`, `third_law`, `frame` | `tier02.toml` | `tests/test_language_tier02.py` | Tier 2 |
| K5 | `gravity`, `switch`, `unregister`, `heat_bath` | `tier03.toml` | `tests/test_language_tier03.py` | Tier 3 |
| K6 | `collisions` (with the tier of each word), `restitution` (both forms), `rocket` with its stages and `thrust_turning` | `tier04.toml` | `tests/test_language_tier04.py` | Tier 4 |
| K7 | `gravitation`, `spring`, `remove_spring`, `formulation` | `tier05.toml` | `tests/test_language_tier05.py` | Tier 5 |
| K8 | `shape` (four forms), `body_in_space`, `torque`; the body's `angle` and `omega` | `tier06.toml` | `tests/test_language_tier06.py` | Tier 6 |
| K9 | `static`, `friction`, `solver` | `tier07.toml` | `tests/test_language_tier07.py` | Tier 7 |
| K10 | `relativity`, `gravity_at_light_speed`, `event`, `light_clock`; the readings `proper_time` and `lifetime`; the watch of proper time (W3) | `tier13b.toml`, `readings.toml` | `tests/test_language_tier13b.py` | Tier 13b |
| K11 | `joint` (two forms), `rope`, `pulley`, `iterations`, `warm_starting`, `position_correction` | `tier08.toml` | `tests/test_language_tier08.py` | Tier 8 |
| K12 | `rest_age`, `error_frame`; `chain`, `slinky`, `contact_spring`, `dashpot` | `tier08.toml`, `tier09.toml` | `tests/test_language_tier08.py`, `tier09.py` | Tiers 8 and 9 |
| K13 | `drive`, `string`, `pluck`; `system`, `twin` | `tier09.toml`, `tier10.toml` | `tests/test_language_tier09.py`, `tier10.py` | Tiers 9 and 10 |
| K14 | `phase_cloud`, `section`; the watch of arrival (W3, A9.22) | `tier10.toml` | `tests/test_language_tier10.py` | Tier 10 |
| K15 | `electrostatics`, `charge_magnetism`, `share_charge`, the body's `charge`, `electric_field`, `magnetic_field` | `tier11a.toml` | `tests/test_language_tier11a.py` | Tier 11a |
| K16 | `point_charge`, `shell`, `wire`, `loop`, `magnet`, `monopole` | `tier11a.toml` | `tests/test_language_tier11a.py` | Tier 11a |
| K17 | `bar_on_rails`, `copper_tube`, `ring`, `carry_magnet`, `lenz_sign` | `tier11b.toml` | `tests/test_language_tier11b.py` | Tier 11b |
| K18 | `field_grid`, `field_source`, `probe`, `moving_charge`, `field_formulation`, `speed_of_light` | `tier11c.toml` | `tests/test_language_tier11c.py` | Tier 11c |
| K19 | `optical_table` with `ray`, `beam`, `lens`, `mirror`; `driven_charge` | `tier11d.toml` | `tests/test_language_tier11d.py` | Tier 11d |
| K20 | `prism`, `slab`, `drop`, `hot_road`, `fermat_path`, `what_if` | `tier11d.toml` | `tests/test_language_tier11d.py` | Tier 11d |
| K21 | `wave_bench` with `slit`, `double_slit`, `disc`, `gap`, `plates` | `tier11d.toml` | `tests/test_language_tier11d.py` | Tier 11d |
| K22 | `film_wedge`, `newtons_rings`, `coating` | `tier11d.toml` | `tests/test_language_tier11d.py` | Tier 11d |
| K23 | `gas` with its wall, hole, piston and snapshots; `brownian_grains`, `einstein_pairs`, `einstein_solids` | `tier12.toml` | `tests/test_language_tier12.py` | Tier 12 |
| K24 | `heat_engine`, `kac_ring`, `spin_lattice`, `szilard_engine`, `urns`, `van_der_waals` | `tier12.toml` | `tests/test_language_tier12.py` | Tier 12 |
| K25 | the actions written with `from <time>`: `reverse_gas`, `reverse_ring`, `drive_ring`, `release_field`, `ramp_spin_field`, `paint_field`, with their lowering, a run to the time and then the call (section 2.8) | the file of each row's earliest tier, from `tier12.toml` to `tier14a.toml` | the tier's module | Tiers 12 to 14a |
| K26 | `show_phase_patch`, `start_packet`, `grid_field`, `flow` | `tier13a.toml`, `tier14a.toml` | `tests/test_language_tier13a.py`, `tier14a.py` | Tiers 13a and 14a |
| K27 | `wave_function`, `ghz_triples`, `spin_beam`, `spin_pairs`, `universe`, `comoving_galaxy` | `tier14a.toml`, `tier14c.toml`, `tier18a.toml` | `tests/test_language_tier14a.py`, `tier14c.py`, `tier18a.py` | Tiers 14a, 14c and 18a |

The constructs of the presets outside the Scene (section 2.9: the laws as calls with named arguments, `prediction`
as a primary, complex numbers, spinors and matrices as types) are built at the stops of their tiers (Stops 12 to 15,
`docs/project/plans/roadmap.md`), each with its own sprints, and are outside this plan.

### 12.4 The lanes

At most seven agents run at once (CLAUDE.md, 2026-10-12). The compiler's sprints run in waves; inside a wave the
sprints write no file in common, so they run side by side.

| Wave | Sprints side by side | Waits for |
|---|---|---|
| 1 | B1, B2, B3, B5, B6, B7, B8 | nothing |
| 2 | B4, B9, B13, B14, B17 | wave 1 |
| 3 | B10, B15a, B15c, B22, K1 | wave 2 |
| 4 | B11, B15b, K2, B29 | wave 3 |
| 5 | B12, B16, K3 | wave 4 |
| 6 | B18a, B18b | B15b, B16, B17 |
| 7 | B19, B20, B21 | wave 6 |
| 8 | B23 | wave 7, B13, K3 |
| 9 | B24, B26, B27, B28, B32a, B34 | B23 |
| 10 | B25, B33, B35, B31a, B32b | wave 9 |
| 11 | B30, B37, B31b, B36, B38 | wave 10 |
| 12 | B39, the switch | wave 11 |
| 13 | B40, then B41 | B39 |

From wave 9 on the construct sprints of section 12.3 run beside
the compiler's waves, in six lanes, each lane in sequence since its sprints share files:

| Lane | Sprints, in order | Tiers |
|---|---|---|
| a | K4, K5, K6, K7 | 2 to 5 |
| b | K8, K9, K10 | 6, 7 and 13b |
| c | K11, K12, K13, K14 | 8 to 10 |
| d | K15, K16, K17, K18 | 11a to 11c |
| e | K19, K20, K21, K22 | 11d |
| f | K23, K24, K25, K26, K27 | 12 to 18a |

Waves 9 to 11 hold up to six compiler sprints, so the lanes share the seven places with them: in those waves one lane
runs at a time beside the compiler's sprints. The switch, B39, runs alone, since it moves every file of `next/`. The
lanes pause for it and go on after it in `simulation/language/`, all six beside B40 and B41. The cutover of each tier
after Tier 1 follows the last sprint of its rows, in the ladder's order (M10), one sprint a tier on the model of B40.

### 12.5 The measure

The measure of the plan is the count of presets whose source is a program, by tier, in `docs/lab/language_coverage.md`
(M16; archive/language.md 13), beside the count of programs in each state of M5. Before B40 it is 0 for every tier. Each
cutover sprint raises its tier's count to the tier's presets less those its record lists.

### 12.5 Rulings made while building

Each ruling the coordinator made on a build sprint's question, where the text above left a choice. The text above is
amended where the ruling changes it.

- B9: a printable character of no token class (`%`, `;`, `<`, `>`, `?`, `@`, `\`, a backquote, `{`, `|`, `}`, `~`, `!`,
  `$`, `&`) and a carriage return alone are E102 at their column. A tab is not counted in a line's indentation and is
  E103 at its column. E108's span runs from the opening quote to the line's end. E109's covers the number token, and its
  help is "write the number with at most 17 significant digits, or as the ends form". A comment before a DEDENT or the
  end attaches to the line before it. E104 leaves the indentation stack as it was.
- B15c: E711's nearest keys are the three dataset keys of least edit distance (Levenshtein). A record's error message is
  its code's template and then the case's details, as E1 says. The golden cases of E711, E712 and E714 are written by
  B31a.
- B15a: the tree's uncertainty node holds `exactly` as a field of its own. The ends form may follow a unit of any scale:
  each end is scaled by the unit's exact rational and rounded outward, the lower end down and the upper up. `(exactly)`
  follows a coherent unit only (scale 1, as the printer writes it, K4). After another it is E424.
- K1: the registry a build sprint checks its rows against is the two halves of the register, `physics/assumptions` and
  `simulation/tier_assumptions` (A0.26, A0.46, A5.7, A5.27 and A5.30 stand in the second). A row's `assumption` is the
  one id that introduces the construct. A default's assumption stands on its slot (S36), so `clock` carries A0.46 and
  its slot A0.44. A word slot whose words differ in tier lists them in `slots.<name>.words`, a table from each word to
  its `tier` and `assumption` (S30). K2 adds it to the `integrator` row (`symplectic_euler` and `velocity_verlet` at 5,
  A5.7), and B19 reads it. A condition on a slot's value (`axes` made only where N is not 1) and a word lowered to none
  (`planet none`) are W templates, decided by B23.
- B10: E215's help names the signature's word where the statement parser knows it (B11 passes the word down). The
  expression parser alone gives the table's help. E217's span runs from the caret through its exponent. E218's covers
  the unit. A unit follows a number or a vector only (G16): after a grouping of one expression (`(gap) s`) it is E218,
  and G12 is read so. A name is scaled by a product, `gap * 1 s`.
- B22: K5 holds, so the version line and the header are two groups with a blank line between (K2's example is amended).
  A name node holds its text without quotes (S2: `"Ball"` is `Ball`); the printer writes it bare where S2 allows and
  quoted otherwise, and a string (a title, a `say`, a dataset's label) always quoted. K4 rules a value with no cause
  only. A unit the author wrote prints as written (K6). A value with no cause is a number node with no source text,
  holding its three binary64 numbers, its text formed by K3 and its unit by K4.

  Sprint B22b adds the node and prints it. A block's node holds the comments at its end (`end_comments`), added by B11
  with the parser and printed by B22b. `angle` is a function (`mathematics.vector.angle`), so `param angle` is E304. The
  examples name the param `elevation`. A body is phase 3 (I3).
- B40a, the degree literal (S19): a literal in an enclosure unit (`deg`, `degrees`) to the first power evaluates by the
  unit's own function, `mathematics.angles.degrees`, applied to the literal's value (with its exact part, such as the
  `/s` of `30 deg/s`, already applied), with the one rounding of that function, as a preset computes
  `degrees(decimal("45", DIMENSIONLESS))`. The earlier reading multiplied the value by the enclosure `degrees(1)`,
  and the product rounded the range once more, so `45 deg` read one ulp wider than the preset's angle on each end. A
  power other than the first (`deg^2`) multiplies by the power of the factor `degrees(1)`, as before. `45 deg` and
  `degrees(45)` are one quantity, bit for bit.
- note 153 (the owner: every preset, scene and film uses only the language), the film statements of section 3.9: a film
  is the statements `film`, `shot`, `caption` and `still`, four keywords added to L9 (version 1 has 45). They are
  presentation, lower into the form's own `film` section, with no Scene call made of them, and need no tier, as the
  header's annotations need none (section 2.7). A shot's layout is one identifier (`heat_engine` for the layout "heat
  engine"), as note 161 spells the words of a slot. `seconds` is a bare number of film seconds; `at` takes a time with
  its unit. A film statement lies in a scene file only. The layout `plane` (a generic drawing of a scene's bodies on its
  axes, with their trails and readings) is added to `viz/film`, since the default film needs one. The codes are E428 to
  E431 and E611.
- B40b, the annotation `no_evidence` (section 2.7): Stop 1 added `Preset.no_evidence`, the reason a preset with no
  evidence has none (a thought experiment, an alternate universe, a method case), counted as lacking where it is None
  (item 94). It is the ninth annotation, `no_evidence <text>`, last in K5's order. A program with an `evidence` line
  states none (the preset constructor refuses both). The checker takes any word of `ANNOTATIONS` as the header's.
- B40b, a line view of a plane scene (S34): `vertical` and `horizontal` suit a scene of 1 or 2 axes, since the sandbox
  draws a plane scene's height or run as a line (`viz/app.py`, `track.set_vertical`), and BALL_DROP, a scene of 2 axes,
  has always carried the view `vertical`. The first reading allowed them for 1 axis only (E422), which refused the
  preset's own view. `plane` stays for 2, `solid` for 3, `systems` for any. E422's help for 2 axes lists the four.
- note 161 (owner's ruling, owner_notes_2026-10-11.md): every multi-word word of a word slot becomes one snake_case
  identifier in version 1: `explicit_euler`, `symplectic_euler`, `velocity_verlet`. The construct table's `words` take one
  identifier each with an `engine` column, which the lowering passes to the Scene (`velocity verlet`). The old two-word
  spelling is E225 (section 4.4, D34). The printer and the explainer may print the prose form in sentences.
- K2: W1's condition gains `unless_any` (a list of slots, the call made only where none of them is given), so
  `add_object` is made for a body with none of `mass`, `gm` and `rate`; B23 builds it. The matcher checks a block's
  properties against its owner's slots (B18a). A row's tier is the earliest tier of its calls in the presets (D28):
  `metric` stands in Tier 1 with `euclidean`, its other words at 5. A slot whose default rests on no assumption
  (`x` and `v` start at the zero vector by the program's own words) records none.
- B15b: E409 covers every sum whose two sides differ in type: two quantities that differ in dimension or in angle
  exponent, two vectors of one n whose components differ, a quantity and a vector. A vector's type is written `V(n, U)`.
  The function `angle(u, w)` is `mathematics.vector.angle`, built by a mathematics sprint as the arccos
  (`mathematics.trigonometric.acos`) of the dot product over the product of the norms, its argument's enclosure cut to
  [−1, 1]. Until it is built the evaluator leaves it undecided. A call's count of arguments and its named arguments are
  checked with the call slots by B18a (S17).
- B22b: the unit stands between the number and its ends, in the grammar's order (`0.3 m (0.29 to 0.31)`). K4 writes
  `rad` after the base units, above the slash for a positive exponent and below it for a negative one (`m rad/s`). A
  literal `-0.0` keeps its sign: the unary minus of zero gives −0.0, and the reader keeps it (B15a's reader is
  corrected with B16).
- B11: S13's examples name the length `d` (`s`, the second, is a unit, so `let s` is E303 by S2). A quoted text where
  the grammar takes a string (`description`, `scene`'s title, `say`, a dataset's label, `follow`'s caption) is a string
  node. A quoted text is a name only in a name's place (S2). A comment on the lines before a block's first property
  attaches to that property (L3). E215 names the signature's word wherever the statement's production has one.

  The statements without one give the table's help. The programs under `worlds/` that lack the `language 1` line are the
  migration's (M2).
- The function `angle(u, w)` is `mathematics.trigonometric.angle`, at Tier 11d: `mathematics/vector.py` is Tier 1
  and may not import the arccos of Tier 11d (rule 3), so the function stands in the earliest module that admits both,
  and the function table's row names that module and that tier.
- K3: the six forms of a path stand on its `kind` property, a row owned by `path`; on the path row they would collide.
  A template may name a builder and its arguments (`build`, `build_args`) beside a Scene call (W1). The defaults of
  `pole`, `phase` and `rate_change` are S36's, added with their assumptions by B20. A polygon takes phase zero only.
- B12: C2's two faults are type faults (E401), found by the checker. The parser's recovery is tested on C2 with a syntax
  fault put on each line, each reported once and in order. A statement left out by an error declares its name in the
  parse's `declared` list, which the names (B16) read, so a later use gives no second error. The declaring statements
  are `let`, `param`, `sweep`, `find` and each top-level construct (S4). An unexpected indent skips its block. An error
  is reported once for its primary span.
- B16: a scene has one axis unless an `axes` line says otherwise (S36, the Scene's own count), so an example that uses a
  second axis writes `axes 2` after its `...`. The examples are swept to that, and their spans move with them. An
  example that opens with `...` is a fragment: the names it uses and does not declare are declared by the lines `...`
  stands for, and the checker of the examples passes them as declared, so a golden case gives its own error only. The
  units table gives each unit its name (`name_text`: "the gram", "the second"), read by E303's message.
- B18a: a call with the wrong count of arguments is E425, an argument named that its function does not list E426 (S17).
  Both join the error table. A let or a param whose value is a count fills a count slot (S14), read through the names'
  table. A vector of the wrong count of components in a slot is E401 at the slot. The program-wide count of axes is
  B19's (E419, E420). The unit's words in a help (`kilograms per cubic metre`) come from the units table's `name_text`.
- B20: the parser takes a second `scene` header at the top level into the tree, and the counts report it (E601), so the
  error names the first header's line. An error's message and help are one unwrapped line each. A golden block wrapped
  in this text is read with its breaks folded. W4's six default records arrive as their rows are built (the collisions,
  gravitation and relativity rows of K5, K6 and later). Until then the records are those of the rows built. A program
  with no tier line has a tier record: the tier it needs, by S30, with the assumption "the tier read from the
  constructs" (S36), built by B19's `stance.py` and recorded by `defaults.py`.
- B19: E421 is unassigned; the tiers' sprint gives E419, E420 and E422. A bend's form is its register's
  (`register_bend`: a switch, a choice, a number), the register being the source (A2.2 is a choice). The bend examples
  follow the register's ids and forms. The count of axes a vector slot is checked against (E401, B18a) is the program's
  N as `stance.py` finds it, wired by B23.
- B21: a hash in a message prints its first 12 hexadecimal digits. E703's cycle is among part files, so its golden
  case is two fixture parts that include each other (Q3), written by B31a. E736 reads "find searches NAME, which a
  sweep varies". A range whose ends are in different units, and a param holding a vector, wait for their sprint.
- B23: the corpus under `tests/language/corpus` is the migration's output, so its faults are the migrator's to fix (M3):
  a bare number in an angle slot is written with `rad` (D6), and a slot's unit is the row's (S_BEND's `1/m`).
  `tools/language_examples.py` writes and removes only the files the specification names. A sprint's own golden cases
  (named in `SPRINT_CASES`) are left as they stand. A sprint's golden message is the code's template and then its
  details (E1), so E736's golden follows the table. `none` lowers to the word, and the run maps it to None. The tier
  letters, a bend's range, the includes and the sweeps lower in B23b.
- B25: a question's time or event past the run's stop is no answer the run gives: E802, naming the stop. The
  questions lower into the form (I5) as the statements do, so `ask` reads its program's own text; B25b builds it. A
  reading's label "estimated" is its own, from the reading's source, where the scene-level estimate covers several.
- The order to the cutover (the owner, 2026-12-01: Stop 1 waits on main until the language works; substance before
  tests): the switch (B39) needs the substance, B26 to B28, B30, B33 and B35 to B38. The golden harness and its new
  cases (B31a, B31b), the generated programs (B32a, B32b), the compiler's timing (B34) and the editor's assets and
  manual (B29) follow the cutover of Tier 1 (B41), before the cutover of Tier 2.
- Parity's cause B (the coordinator, 2026-12-01): a computed quantity's ends are not symmetric about a short decimal
  (outward rounding of 2 pi / T gives ends 1.8e-17 apart from any centre), so `V +- H` cannot carry them and the
  reader's symmetric widening moved 27 presets' readings. Two rules. (1) A ranged literal may be written by its ends,
  `LOW to HIGH UNIT` (D22's spelling, now a value anywhere a ranged value is), each end read as the binary64 its
  shortest decimal names and taken as it stands, with no widening. The printer writes this form where the ends are not
  those of a `V +- H` it can print, so every preset's ends survive the round trip. (2) A program states causes: where a
  preset derives a value from a dataset, a constant or a law of the function table, the program of `worlds/` writes that
  derivation (`rate 2 pi / moon.sidereal_period`), and the run evaluates it by the engine's own functions, giving the
  same ends.

  The ends form is the fallback for a value whose cause the language cannot yet state, and the record counts them,
  aiming at none (note 160's kernel, causes printed and derived values left to the run, section 5 item 3). The cutovers
  B40 and B41 write causes. The migration writes ends.
- Part 3's open decisions (the coordinator, 2026-12-01, item 94; part 3 is `language_part3_kernel.md` and
  `language_part3_solving.md`). (1) Part 3 is version 2: a program opening `language 2` takes its keywords (the nine of
  K's list, `unknown`, `equilibrium`, `spacetime`, `tau`, `lab`, `link`) and its defaults. A `language 1` program keeps
  version 1's words and defaults, so the cutovers of Tiers 0 and 1 and their parity stand. (2) The defaults part 3
  changes (the step derived by decades, velocity Verlet from Tier 5, no default seed, no default restitution under
  contact, the radiation density from its record) are version 2's. The derived step's bound is the owner's rule that the
  integrator's error must not affect a result: the step's estimated error stays below 10^-3 of the narrowest range a
  program asks for, recorded in the default's sentence and overridden by a stated `step`.

  (3) The spring keeps Hooke's law's tier, 9 (A9.1). A program of Tier 5's or 6's family that uses one needs Tier 9,
  which its covering writes, and its lesson names the law it borrows ahead. (4) The field grid's boundary has no default
  (a boundary changes the physics; E605). (5) A covering writes a bend only under `--bend`, since a bend changes the
  universe. (6) BK8 and BK10's new Scene calls are engine re-openings, logged as such when built.

  (7) A nonlinear unknown is solved by proven iteration (bisection or Krawczyk) inside the range its `unknown` line
  states. An unknown in a nonlinear system with no stated range is refused, with no default range. The owner may
  overrule any.
- One language (the owner, 2026-12-02, note 163): the scene language has one version at a time. This overrules item (1)
  and (2) of the ruling on part 3's open decisions above and item (3) of note 161 (editions). Part 3's constructs (the
  definition form, `unknown`, `equilibrium`, `spacetime`, shapes) enter the one language as they are built, and its
  changed defaults change the one language's defaults: each such change migrates every program of `worlds/` and of the
  corpus in the same commit, its parity run gated, a reading that moves recorded with its cause. The line `language 1`
  stays as the file's format mark. The rows of section 12.3 (K4 to K27) are the engine's calls. Where part 3's prelude
  later defines one of them in the language, the row stays as the definition's intrinsic under note 160's rule.
- A body's `displacement` (Tier 10's sprint K14, the watch of arrival W3, A9.22) is a member of the body (S6), a vector
  of the scene's axes in metres: `watch arrive: Bead.displacement reaches 0.5 m` is the moment the body first passes its
  place moved by 0.5 m (`Scene.watch_arrival`). It is read in a watch. An `ask` of it is no answer yet.
- Part 4's open decisions (the coordinator, 2026-12-02, item 94; part 4 is `language_part4_types.md`): P4.1 to P4.13 are
  taken as the document proposes them. `space`, `chart` and `symmetry` become keywords of the one language, each in the
  commit that builds it, with note 163's migration. The signature is (−, +, +, +), the one `mathematics/spacetime.py`
  holds (A13.2). An angle keeps its exponent through a tensor's components (the strict reading, T-28), so a moment of
  inertia stays in kg m². Automatic raising and lowering in index expressions records each metric it inserts. The
  imaginary unit is written as a suffix, `4i`.

  Each type enters at the tier the document names, and none before. The owner may overrule any.
