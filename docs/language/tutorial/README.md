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
   `stop when` and `stop at`; `ask ... at`, `at each`; and `world.py ask`.
5. [Params and sweeps](05_params_and_sweeps.md): `param`, `sweep` and `find`, for the launch angle of a range.
6. [Tiers, assumptions, defaults and bends](06_tiers_assumptions_and_bends.md): what a tier is, the defaults that
   `check` and `explain` report, the model error, bending an assumption and the universe it gives.
7. [Evidence](07_evidence.md): expressions over readings, `compare`, and `evidence` against a historical record, with
   the verdict.
8. [Films](08_films.md): `film`, `shot`, `caption` and `still`, the layouts, `world.py render`, and the refusals of
   E413, E428, E429, E430, E431 and E611.
9. [The action](09_the_action.md): a world as mechanics writes it: `theory`, `particle`, `anchor`, `coordinate`,
   `constraint`, `potential`, `lagrangian` and `dissipation`; the principles report (`world.py principles`); a pendulum
   made by a rod, a bead on a turning hoop (the Jacobi integral kept while E moves), a damped oscillator; E440 to E447.

## How to run a program

Every command runs from the repository's root with the project's interpreter.

```console
python tools/world.py check FILE      the program's errors, or its record
python tools/world.py run FILE        run to the stop and print the watches and the answers
python tools/world.py ask FILE EXPR   answer one expression on one run
python tools/world.py explain FILE    the program read back in sentences
python tools/world.py explain CODE    an error code's page
python tools/world.py fmt FILE        the canonical form
python tools/world.py bends [ID]      the assumptions a scene may bend
python tools/world.py run FILE        a sweep: every member run, its answers in a table, a row a member
python tools/world.py render FILE --out DIR   the program's film: film.mp4, stills, README
python tools/world.py find FILE       the search of a program's find statement, its cells in a record
python tools/language_tutorial.py sweep FILE   every member of a program with sweeps, one run each, in sentences
python tools/language_tutorial.py find FILE    the same search as world.py find, in the tutorial's form
```

## Where the programs and the outputs come from

Each program quoted in a chapter is a file in `tests/language/tutorial/`, named by its chapter and its subject. A
file with `_error_` in its name holds the error the chapter shows, and a file ending `_answer` answers an exercise.
Every output quoted in a chapter is the output of the command printed above it.

`tools/language_tutorial.py refresh` rewrites the quoted programs and outputs of the chapters from the files and the
runs. `tools/language_tutorial.py check` lists the quotations that differ from their runs. `tests/test_language_tutorial.py`
runs every program of the folder and compares every quotation with its run.

## What the tutorial leaves out

The specification describes constructs whose compiler support is not complete, and the tutorial teaches only what runs.
The one known limit is an interval dependency, shown in chapter 2: a mass range that widens the landing window although
the mass cancels is reported as a wider window.
