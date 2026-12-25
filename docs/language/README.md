# The scene language

The scene language describes a world as text: its tier, its bodies with their quantities and units, its laws, its
watches, its questions and its stop. The compiler checks a program and lowers it to Scene calls. There is one
language; a program states no version.

| Document | Contents |
|---|---|
| [specification.md](specification.md) | The language: lexical structure, grammar, each statement (syntax, semantics, constraints, example), values and types, stages, errors. |
| [stages.md](stages.md) | The six stages and lint: the input and the output of each, with the output of a real run. |
| [pipeline.html](pipeline.html) | The eight stages as a page: click a stage to see its real output for two programs, hover a column to read its meaning, click a program line to see the rows it made. Generated. |
| [tutorial/](tutorial/README.md) | Nine chapters, from a dropped ball to a world written as an action. Each output is from a real run. |
| [reference/constructs.md](reference/constructs.md) | Each construct: syntax, semantics (Scene calls), constraints (slots, tier, assumption), example. Generated. |
| [reference/grammar.md](reference/grammar.md) | The EBNF productions and the token classes. Generated. |
| [reference/functions.md](reference/functions.md) | Each function and its signature. Generated. |
| [reference/units.md](reference/units.md) | Each unit, its dimension and its factor to SI. Generated. |
| [reference/errors.md](reference/errors.md) | Each error code with its phase, rule, message and help. Generated. |
| [reference/tools.md](reference/tools.md) | The commands of `tools/world.py`. Generated. |
| [tools/toolchain.md](tools/toolchain.md) | `FILE.world`: its externals, its format and the commands that run it. |

## Commands

```console
python tools/world.py build FILE ...      lex, parse, link, check, lower; write FILE.world
python tools/world.py lint FILE ...       format, default and unused findings
python tools/world.py link FILE           the parts and the names
python tools/world.py run FILE            run to the stop: watches and answers
python tools/world.py fmt FILE ...        rewrite in the canonical form
python tools/world.py stage NAME FILE     the output of one stage
```

## Generated pages

`python tools/language_docs.py` writes `reference/`. `python tools/language_stages.py` writes `stages.md`. `python tools/build_pipeline_page.py` writes `pipeline.html`.
`python tools/language_tutorial.py refresh` writes the programs and the outputs into the tutorial. Each tool takes
`--check` (the tutorial tool: `check`) and exits 1 when a page is not current.

The design record, with the reason for each decision, is `docs/project/plans/language_spec.md`. The compiler and the
list of removed parts are in `simulation/language/README.md`.
