# A stop of the march: the procedure

Every stop of the march (`docs/project/plans/roadmap.md`) follows these steps, in this order. A brief for any sprint
of a stop names the stop, the step, and this file; the worklist script says what the step holds. The criteria each
step's output must meet are in `docs/project/depth.md`.

1. The worklist. `python tools/worklist.py <tiers>` prints the work of the stop. It lists bare `math` calls, long
   docstrings, defects of explainers, presets with no link, and passages with no figure. It also lists backlog items,
   failing tests and the coverage of the language. Save it as `docs/project/stops/stopNN.md`, the stop's checklist.
2. The mathematics. Each bare `math` call outside a proven bound becomes the project's own function. Add each missing
   function to `mathematics/` with its proof. `tools/compare_runs.py` shows every reading's range holds or tightens.
3. The worlds. Each topic gets its family of six (depth.md). The alternate universes bend their assumption in the code
   that enforces it, in a logged re-opening.
4. The experiments. Every experiment of `docs/lab/experiments.md` that belongs to the stop's tiers, built from its
   primary paper.
5. The explainers. Narrated stage by stage, numbers read from the runs.
6. The language. Every preset of the stop written whole and as a person would write it. Each new construct in the
   grammar (`docs/project/plans/archive/language.md` section 4) and the manual (`simulation/language/MANUAL.md`). Then
   the cutover (`language_spec.md`, section 11). The program in `worlds/` becomes the preset. Delete its Python build
   function, and let `compare_runs` show that no reading changes.
7. The figures. From the library, for the lessons and the explainers.
8. The lab page. `python tools/build_lab.py <tiers>`.
9. The sandbox. The stop's families under the frame budget, with their controls and their first minute.
10. The rigour. The backlog items and the failing tests of the stop's tiers, each fixed at its cause or validated.
11. The text of the code. Docstrings to about six lines with their proofs in the notes; package READMEs.
12. The book. For each chapter, write its map, then the chapter in sprints of about half a chapter. Then check its
    figures by eye. Then write the interludes.
13. The reviews. One Opus review of the whole stop against depth.md and for correctness; then the owner reads the
    chapters.
14. The close. Merge in order; `python tools/scoreboard.py`; HANDOVER's state; the stop's film if it has a flagship.

Sprints are one agent task of one checkable result, committed and pushed at its end. Steps 2 to 11 touch different
files. So they can run in parallel when more than one agent can run. Step 12 follows the steps whose presets and figures
the chapters use.

## How a stop's building runs (2026-11-30, after the first family sprints)

The first family sprints built one preset each in 60 to 90 tool calls. The builder designed each world, read its
sources, built it, and ran each gate after each preset. The work is split instead.

1. A spec sprint (one capable builder) writes `docs/project/stops/stopNN_specs.md`. It gives a spec for each missing
   member of a family, experiment and alternate universe. A builder can follow the spec with no design work. The spec
   gives the physics and the law of the tier that it shows. The Scene calls with each number and its source.

   The source is a locator in a dossier, a record, or an assumption with a label and a range. The readings to quote and
   the expected values with their ranges; the explainer's stages; the program. The bend's assumption id and the check
   that changes, for an alternate universe.
2. Each build sprint builds four to six specs, on the cheapest rung that meets the spec. Several run in parallel on
   different presets. Each sprint runs the gates once at its end: `compare_runs` and the tests of the tier.
3. Each builder keeps its scratch files in its own worktree (`logs/` there), where no other builder writes.

