# The scene language: the compiler

A program is a text file (`.scene`). It names its tier, its bodies with their quantities and units, its laws, its
watches, its questions and its stop. The compiler checks the program and lowers it to Scene calls. It computes no
physics. There is one language. A program has no version line.

- Reader documentation: `docs/language/` (tutorial, reference, `stages.md`).
- Specification: `docs/language/specification.md`. Design record: `docs/project/plans/language_spec.md`.
- Command line: `tools/world.py`.

## Stages

| Stage | Input | Output | Modules |
|---|---|---|---|
| lex | text | tokens, E102 to E108 | `lexer.py`, `syntax.py` |
| parse | text | syntax tree, E200 to E218 | `parser.py`, `expressions.py` |
| link | tree | parts in place (checked against `worlds/scene.lock`), names resolved, E301 to E310, E701 to E705 | `expand.py`, `names.py` |
| check | linked program | errors of types, units, slots, tiers, assumptions, counts, records, in one walk | `check.py`, `statements.py`, `stance.py`, `defaults.py`, `signatures.py`, `evaluate.py`, `types.py`, `units.py`, `numbers.py`, `records.py` |
| lower | checked program | the form (Scene calls in six phases); Tiers 0 and 1 through the action IR | `lower.py`, `form.py`, `action.py`, `engine_values.py` |
| run | form | the run to the stop, the answers | `run.py`, `answers.py` |
| lint | program with no error | format, default and unused findings | `pipeline.py` |

## The check stage: one walk (2026-12-05)

The check stage walks the linked tree one time. It visits the header's annotations, then each statement in the order
of the program. It sends each node to four jobs. It sends each primary below the node to the jobs that read
primaries.

| Job | Module | Per node | At the end |
|---|---|---|---|
| names | `names.py` (link stage) | not repeated: the check stage reads the link's resolution | - |
| tiers and assumptions | `stance.py`, `Tiers` | the tier of each construct, word, property, function and bend; E501, E503, E504; the vectors; the stated axes; the planet | E502 against the stated tier; E419, E420 (the axes); E422 (the views) |
| types and units | `check.py`, `Slots` | the type and the unit of each slot value; E401, E402, E412, E413, E418, E222, E225, E423, E427; E425, E426 at each call | the vector slots against the axes |
| statements | `statements.py`, `Statements` | the readings, the moments, the watches, the stop, the asks, compare, evidence, the model errors, the laws, the shots; E401, E407 to E409, E413 to E415, E417, E428 to E430 | E431 (the captions and stills against the film's length) |
| counts | `defaults.py`, `Counts` | E602, E603, E605, E606, E607, E610, E611; the forces' spans | E604 (no stop); E608 (overlapping forces) |
| lint findings | `pipeline.lint` | not in the walk: lint reads a program with no error | - |

A job that needs a fact of the whole program (the stated tier, the axes, the stop, the film's length) records the
node and judges it at the end. The values of the lets and params are found before the walk, each when its names
have values. The action's rows are checked by `action.py` after the walk.

Each stage hands one record to the next stage:

| From | To | Record | Fields |
|---|---|---|---|
| link | check | `pipeline.Linked` | the flat text, the origin of each line, the parts, the parse, the resolution (with the axes line's count), the errors |
| check | lower | `check.Checked` | the errors, the values (env), the names whose value is undecided, the axes, the tier needed and the tier stated, the action's world |
| lower | run | `form.Form` | the calls, the watches, the questions, the defaults, the film |
| run | answers | the run and `form.questions` | `answers.answer` reads each `form.Question` (its kind and its arguments) as it is |

The lower stage does not check again. It refuses a program with an undecided value (`NotLowered`).

`pipeline.py` defines the stages (`lex_stage` to `lower_stage`, `lint`) and `check`, which runs lex to lower in one
call. `printer.py` writes the canonical form. `toolchain.py` writes and reads `FILE.world`. `table.py` formats the
output of the tools. The tables are TOML files in `tables/`: the lexicon, the units, the functions, the readings, the
constructs of each tier (`tables/constructs/`) and the error codes (`tables/codes.toml`).

## Commands

| Command | Does |
|---|---|
| `world.py build FILE ...` | lex to lower; resolves the externals; writes `FILE.world` |
| `world.py lint FILE ...` | reports format, default and unused findings |
| `world.py link FILE` | prints the parts and the names |
| `world.py run FILE` | runs to the stop; prints the watches and the answers |
| `world.py fmt FILE ...` | rewrites in the canonical form |
| `world.py stage NAME FILE` | prints the output of one stage |
| `world.py pin` | writes `worlds/scene.lock` |
| `world.py open FILE` | opens the sandbox with the program |
| `world.py render FILE --out DIR` | renders the film |
| `world.py theory FILE` | the theory of the tree that the run fits |
| `world.py principles FILE` | the principles report of the action |

## Removed (2026-12-04, owner: a lean language)

| Removed | Reason |
|---|---|
| the `language 1` line, E101, E109, the `since` column of every table, the form's `version` key, the artifact's `format` key | One language. Every program runs in the current language. |
| `check`, `compile`, `lower` commands | Replaced by `build`, `stage check`, `stage lower`. |
| the object file (`FILE.form.json`) and the `link FILE.form.json` command | `build` links in memory. `link` is now the link stage. |
| `fmt --check`, `fmt --diff` | `lint` reports the format finding. |
| `explain.py` (compiler and command), `docs/language/reference/errors/` (about 100 pages) | Decorative. Each code keeps its message and help in `tables/codes.toml` and one table in `docs/language/reference/errors.md`. |
| the `say` and `slot_say` columns of the construct tables | Used only by the explainer. |
| `ask` command | `run` prints every answer. |
| `bends` command | The assumptions registry (`physics/assumptions/`) lists each bend. |
| `builders.py` | Merged into `engine_values.py` (one module of builders). |
| `sweep` and `find` (statements; keywords `sweep`, `find`, `where`, `within`), `search.py`, `world.py find`, the family of forms (`lower_family`, the form's `member` key), E416, E732 to E736 | No preset used them. A series of runs is a series of programs. A param stays a named value with its range. `tools/sandbox_sweep.py` is a developer tool outside the language. |

## Decisions (item 94)

| Decision | Reason |
|---|---|
| The stage functions have the suffix `_stage`; `pipeline.check` keeps its name and runs lex to lower. | `check` is called by the sandbox, the presets and the principles report. |
| Link holds the include expansion and the name resolution; dataset records and functions resolve at build. | Link needs only the tree and the lock. Records need the datasets, which a `.world` carries. |
| Lint reports `default` findings but they do not set exit status 1. | Most programs leave the integrator to the Scene. The finding is information. |
| The run output prints a range's value and ends to the place of the radius's leading figure (`table.span`, the rule of `viz/formatting.py`); the evidence label is the last column, in full. | The ends are then told apart in few digits. The full binary64 ends stay in the run and in `--json` of the form. |
| The check stage is one walk over the tree. It takes the names from the link stage. The lower stage takes the check's record. | Before, the checker walked the tree in five passes, resolved the names two times, and the lower stage ran all checks again. |
| `answers.py` reads the form's questions. Its own classes of questions are removed, with the variant (W7). | The classes copied `form.Question`. The variant is not lowered, so no form holds one. |
