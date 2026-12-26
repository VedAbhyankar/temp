# The scene language: tutorial

This tutorial teaches the scene language in ten chapters. It starts with a ball dropped on the Earth. It ends with
a prediction compared with a historical record, a world written as an action, and fields written as a density. Each chapter ends with
exercises. The answer to each exercise is a program.

The reference (`docs/language/reference/`) lists each construct, function, unit, command and error code. The stages
of the compiler are in `docs/language/stages.md`.

## Contents

1. [A first program](01_a_first_program.md): a ball dropped on the Earth; `stage check`, `run`, `lint` and `fmt`; the
   range of an answer; a refused program.
2. [Quantities and units](02_quantities_and_units.md): numbers with units, exact values and ranges (`+-`,
   `(quoted)`, `LOW to HIGH UNIT`), angles, and the type errors.
3. [Bodies and motion](03_bodies_and_motion.md): `place`, `velocity` and `acceleration`; `planet earth` and a stated acceleration; axes and
   vectors; `polar`.
4. [Watches, stops and questions](04_watches_stops_and_questions.md): `watch ... reaches`, `meets`, `max` and `min`;
   `stop when` and `stop at`; `ask ... at` and `at each`.
5. [Params and parts](05_params_and_parts.md): `param`; a part, `include`, and `worlds/scene.lock`.
6. [Tiers, assumptions, defaults and bends](06_tiers_assumptions_and_bends.md): the tier, the defaults, the model
   error, and a bent assumption.
7. [Evidence](07_evidence.md): expressions over readings, `compare`, and `evidence` against a historical record.
8. [Films](08_films.md): `film`, `shot`, `caption` and `still`, and `world.py render`.
9. [The action](09_the_action.md): `theory`, `particle`, `anchor`, `coordinate`, `constraint`, `potential`,
   `kinetic`, `interaction` and `dissipation`; `world.py principles` and `world.py theory`.
10. [Fields from a density](10_fields.md): `grid`, `field` and `density`; a field at a body, `FIELD(BODY)`; the
   readings `spectrum` and `energy`.

## Commands

Run each command from the root of the repository.

```console
python tools/world.py stage check FILE   the errors of the program
python tools/world.py build FILE         lex to lower; write FILE.world
python tools/world.py run FILE           run to the stop; the watches and the answers
python tools/world.py lint FILE          format, default and unused findings
python tools/world.py fmt FILE           rewrite in the canonical form
python tools/world.py link FILE          the parts and the names
python tools/world.py render FILE --out DIR   the film of the program
```

## Programs and outputs

Each program in a chapter is a file in `tests/language/tutorial/`. A file with `_error_` in its name holds the error
that the chapter shows. A file that ends with `_answer` is the answer to an exercise. Each output in a chapter is the
output of the command above it.

`python tools/language_tutorial.py refresh` writes the programs and the outputs into the chapters again.
`python tools/language_tutorial.py check` lists each output that differs from its run.

## Known limit

Interval arithmetic does not know that two uses of one range are the same value. Chapter 2 shows a mass range that
makes the landing window wider, although the mass cancels.
