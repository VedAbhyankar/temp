# The scene language: a tutorial

A progressive guide to writing programs in the scene language. It starts from a ball dropped on the Earth and ends
with a prediction set against a historical record. Each chapter builds on the one before and ends with exercises, and
the answers to the exercises are programs.

The design specification is `docs/project/plans/language_spec.md`, and the reference pages, generated from the
compiler's tables, are in `docs/language/reference/`. This tutorial teaches the language in the order a newcomer
needs it, and the reference lists every construct, function, unit, tool and error.

## Contents

1. [A first program](01_a_first_program.md): a ball dropped on the Earth; `check`, `run`, `ask`, `explain` and `fmt`;
   what "2.019 s (2.0179999999999994 to 2.0200000000000009), proven" means; the first refusals.
2. [Quantities and units](02_quantities_and_units.md): numbers with units, exact values and ranges (`+-`,
   `(quoted)`, `LOW to HIGH UNIT`), angles as a kind of their own, and the refusals of E401, E402, E403, E106, E214,
   E405, E409 and E427.
3. [Bodies and motion](03_bodies_and_motion.md): `x`, `v` and `a`; `planet earth` against a stated acceleration;
   axes and vectors; `polar`; vectors in lets.
4. [Watches, stops and questions](04_watches_stops_and_questions.md): `watch ... reaches`, `meets`, `max` and `min`;
   `stop when` and `stop at`; `ask ... at`, `at each`; and `world_next.py ask`.
5. [Params and sweeps](05_params_and_sweeps.md): `param`, `sweep` and `find`, for the launch angle of a range.
6. [Tiers, assumptions, defaults and bends](06_tiers_assumptions_and_bends.md): what a tier is, the defaults that
   `check` and `explain` report, the model error, bending an assumption and the universe it gives.
7. [Evidence](07_evidence.md): expressions over readings, `compare`, and `evidence` against a historical record, with
   the verdict.

## How to run a program

Every command runs from the repository's root with the project's interpreter.

```console
python tools/world_next.py check FILE      the program's errors, or its record
python tools/world_next.py run FILE        run to the stop and print the watches and the answers
python tools/world_next.py ask FILE EXPR   answer one expression on one run
python tools/world_next.py explain FILE    the program read back in sentences
python tools/world_next.py explain CODE    an error code's page
python tools/world_next.py fmt FILE        the canonical form
python tools/world_next.py bends [ID]      the assumptions a scene may bend
python tools/language_tutorial.py sweep FILE   every member of a program with sweeps
python tools/language_tutorial.py find FILE    the search of a program's find statement
```

The last two commands call the compiler's library from the tutorial's tool, since `tools/world_next.py` reads one
world at a time and does not yet run a sweep or a `find`.

## Where the programs and the outputs come from

Each program quoted in a chapter is a file in `tests/language/tutorial/`, named by its chapter and its subject. A
file with `_error_` in its name holds the error the chapter shows, and a file ending `_answer` answers an exercise.
Every output quoted in a chapter is the output of the command printed above it.

`tools/language_tutorial.py refresh` rewrites the quoted programs and outputs of the chapters from the files and the
runs. `tools/language_tutorial.py check` lists the quotations that differ from their runs. `tests/test_language_tutorial.py`
runs every program of the folder and compares every quotation with its run.

## What the tutorial leaves out

The specification describes constructs whose compiler support is not complete. The tutorial teaches what runs. The
programs in `tests/language/tutorial/gaps/` hold the cases that do not run yet, each named for the feature it
exercises, and the gaps found while writing are listed in the report that came with this folder.
