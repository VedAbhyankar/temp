# Handover

> The goal (2026-12-25, the owner's word): a general physics world simulator and solver from first principles,
> evolved to include numerical methods; not replicating known experiments or implementing just enough for known
> phenomena. It binds this file and every plan: `docs/project/GOAL.md`. The engine is mapped onto it in
> `docs/project/plans/general_solver_rework.md`. Where this file differs, the goal wins.

This file is for a session that takes over the project, and for the owner. Read `CLAUDE.md` first. Then read this
file and the specification, `Physics Engine From Scratch — Tiered Build Specification.md`. The specification gives
the scope of each tier.

## 1. What the project is

The project builds a physics engine in Python, one tier at a time. A scenario that the tier before cannot do opens
each tier. Each tier starts with a failing test and closes when its scenarios pass.

The scope goes past the
specification's Tier 13b to Tier 19 (`docs/project/plans/tier15_onward.md`). Phase A carries the first design to its
limits. Phase R restructures the engine. Phase B is the physics that only the restructured engine can do.

Four parts grow around the engine. They are the book (`docs/book/`), the simulation and its presets, the scene
language (`docs/language/`), and the history of physics (`docs/project/plans/history_roadtree.md`).
`docs/project/plans/roadmap.md` tells what each part is for.

## 2. Where things are

`README.md` gives the layout of the repository. `docs/README.md` is the map of the documents. `tools/README.md`
lists each script. The plans, the decisions and the owner's notes are in `docs/project/plans/` (`README.md` is the
index).

## 3. Running it

`README.md` tells how to install and run the engine, the sandbox and the tests. The sandbox also runs with no
display: set `QT_QPA_PLATFORM=offscreen`. `tools/screenshot.py sandbox KEY` draws a preset to a PNG file. A run
that takes more than a minute goes in a detached script with a log in `logs/` (`docs/guides/agent-operations.md`).

## 4. Status

`docs/project/plans/status.md` gives the state of each tier, the work in hand, the open work and the scoreboard.
`tools/scoreboard.py` writes the scoreboard.

## 5. Ideas to know

- The quantity. Each number is a `Quantity`: a binary64 midpoint with a radius that holds the exact value, and a
  dimension. Each operation counts its rounding and checks the dimension.
- The calculator. For a body with a closed form, the Scene keeps the stretches of constant acceleration in closed
  form. At each step, the simulated range of the body must overlap the range of the calculator. If it does not, the
  step fails with a `ValidationError`. With gravitation between bodies, the Scene checks the momentum, the energy and
  the angular momentum of the system (A5.9, A5.10).
- The World. Tier 5's `World` steps the bodies whose force depends on their place. Richardson's table, from runs at a
  half and a quarter of the step, estimates its error (A5.6).
- The environment. The uniform field, the pull of a planet and gravitation are fields of the environment. A scene
  can turn each field on or off at any moment. The metric of space (Euclidean, Manhattan, Chebyshev) is a choice of
  the scene (A5.11 to A5.19).
- No uniform gravity. `scene.set_planet("earth")` gives the real pull of the Earth. The uniform field is an
  idealization, and `docs/lab/guide/tier5_earth.html` shows where it holds (A5.27, A5.28).
- The laws. At each step the Scene checks the energy, the momentum and the angular momentum against their totals
  at the start of the stretch. A law that the environment promises and that the run breaks shows as BROKEN, in red
  (A5.16, A5.22).
- Refusals. A refused call names the assumption that the check cites. The Assumptions panel shows it with the moment
  (A0.39).
- The standard of rigour (item 74, `docs/project/plans/rigor_sweep.md`, section 1). Each number is a proven enclosure
  or an estimate with a label. Each mathematical object is a type, and each operation is a named function. Each
  measured figure comes from a dataset record (`simulation/datasets/`).
- The model error. A truncated theory carries its model error: the first omitted term, or an estimate from a
  source. A comparison with data adds it to the measured σ. Within 3σ the two agree. Beyond 5σ they disagree
  (`docs/guides/data.md`, item 72).
- Bends. An alternate universe bends one named assumption (`simulation/bends.py`, `docs/notes/UNIVERSES.md`). The
  check on the line of that assumption changes with the bend.
- Grids and seeds. A scheme on a grid states its truncation and its limit of stability. A random outcome comes from
  a recorded seed, so a run gives the same result each time.

## 6. How the owner works

`CLAUDE.md` gives the owner's standing directives. The owner's notes (`docs/project/plans/owner_notes_*.md`) give
each decision with its date. Read the latest items first.

## 7. Conventions

- An assumption id is `A<tier>.<n>`. Ids are not used again. `tools/assumptions_table.py` gives the next free id.
  The code that enforces an assumption cites its id on the line of the check.
- After you change an assumption, a guide page or a lesson, run `python tools/assumptions_table.py`,
  `python tools/build_guide.py` and `python tools/style.py scan`.
- When a preset changes, write its explainer, its lesson and its walkthrough again from the run.
  `python tools/run_preset.py KEY --at …` prints what the sandbox shows.
- A commit has the form that `CLAUDE.md` gives. A change to a closed tier is a re-opening, with a log in the notes
  of that tier.

## 8. Open work

`docs/project/plans/status.md` lists the open work in its order. Keep that list current at each stop.
