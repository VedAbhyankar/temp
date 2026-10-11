# Handover

Written on 2026-10-06 for the Claude session that takes this project over, in the cloud or elsewhere, and for the
project's owner. Read `CLAUDE.md` first (the operating rules, loaded into every session), then this file, then the
spec, `Physics Engine From Scratch — Tiered Build Specification.md`. The spec is the source of truth for each tier's
scope.

## 1. What the project is

A physics engine built from scratch in Python, one tier at a time. Each tier is forced by a scenario the tier before
could not handle, starts with a failing test, and ends when its scenarios pass. There are three layers:

- `engine/`: the physics, standard library only (`math`), one package per tier (`tier0_kinematics_scalar` …
  `tier7_collision`). A tier never imports a later tier.
- `simulation/`: the `Scene` (bodies on one clock, the calculator that checks every step, watches and events, the
  environment's fields, the laws checked), `readings` (everything the sandbox shows, as plain data), the presets
  with their explainers, and the assumption registries.
- `viz/`: the PySide6 sandbox (`python -m viz`) and the lessons app (`python -m viz.lessons`). It draws what
  `simulation.readings` gives it and computes no physics; it imports nothing from `engine/` (a rule the architecture test checks).

Every number is a `Quantity`: a binary64 midpoint with a radius that provably holds the exact value, every rounding
counted, and a dimension checked on every operation. Every numerical method declares its truncation. A body's
simulated range must overlap its calculator's range at every step, or the step fails with a `ValidationError`.
Every assumption is stated in a registry, enforced by code that cites its id, and checked by a test.

## 2. Where things are

| Path | What it holds |
|---|---|
| `CLAUDE.md` | The operating rules and the user's standing directives. |
| `HANDOVER.md` | This file. |
| `README.md` | What the project is, how to run it, each tier's status. |
| `Physics Engine From Scratch — Tiered Build Specification.md` | The spec: every tier's scope, math, forbidden items, acceptance scenarios, literature. |
| `docs/tier_notes/tierN.md` | Each tier's lesson: scope, mathematics with derivations, physics, simulation, every scenario and its preset, assumptions, measured results, what was left out, departures from the spec, the trigger to leave, literature, re-openings. |
| `docs/walkthrough/tierN.md` | Each tier walked through in the sandbox, moment by moment, quoting what the sandbox prints. |
| `docs/guide/` | The guides: HTML pages built from the engine (`tools/build_guide.py`), one for dimensions and error ranges and one for each tier's hardest parts. Start at `docs/guide/index.html`. |
| `docs/ASSUMPTIONS.md` | How assumptions are named (`A<tier>.<n>`, append-only), and the table of every one, written by `tools/assumptions_table.py`. |
| `docs/STYLE.md` | The word style and voice, enforced by `tools/style.py scan`. |
| `simulation/presets/tierN.py` | The presets, each built by the Scene's public calls alone; `explainers/<KEY>.md` is each one's explainer. |
| `tests/` | One test module per tier and layer, scenario-named, plus the registry, architecture, style, guide and notes checks. |
| `tools/` | The working scripts, each described in `tools/README.md`. |

## 3. Running it

Python 3.11 or later. The engine and the simulation need nothing beyond the standard library; the sandbox needs
PySide6 6.11.2, the tests pytest 9.1.1 (`pyproject.toml` lists both). On the original machine the environment is
`/opt/anaconda3/envs/physics-engine`; in a fresh environment:

```sh
python -m pip install "pyside6==6.11.2" "pytest==9.1.1" black
QT_QPA_PLATFORM=offscreen python -m pytest -q          # or tools/test.sh with PYTHON set
python -m viz                                          # the sandbox (needs a display)
python -m viz.lessons                                  # the lessons: each tier's notes with its presets
python tools/build_guide.py                            # rebuild every guide page
python tools/style.py scan                             # the word style: must report 0 hits
```

The whole suite takes about 20 minutes on the original machine; a few tests are skipped without Deno (the guide's
JavaScript port is compared with the engine under Deno). `tools/screenshot.py guide …` needs Google Chrome; without
it, read the built HTML. The sandbox runs headless with `QT_QPA_PLATFORM=offscreen`, and `tools/screenshot.py
sandbox KEY` draws it to a PNG.

## 4. Status

| Tier | Subject | State |
|---|---|---|
| 0 | Scalar kinematics, quantities with dimensions and proven ranges | Closed. 15 presets. |
| 1 | Vectors, angles with proven series ranges, the metric of space | Closed; re-opened for the dot product, the flat cross product, the metric, and vector notation (`Vector.zero`, `nominal`, `radii`, `axis_sizes`). 18 presets. |
| 2 | Newtonian dynamics, forces and mass | Closed. 16 presets. |
| 3 | Work and energy | Closed. 17 presets. |
| 4 | Momentum and closed-form collisions | Closed. 18 presets. |
| 5 | Gravitation, three integrators, potentials; the environment | Closed; re-opened for the environment (fields with members, force or potential formulation, the laws checked), vector calculus by dual numbers (gradient, divergence, curl), the uniform field derived, the planet's real pull. 19 presets plus `UNIFORM_FIELD_FROM_NEWTON`. |
| 6 | Rotation and rigid bodies in a plane | Closed. 5 presets. |
| 7 | Collision detection and impulse-based resolution | In progress: the engine (`engine/tier7_collision/`: broad phase, the separating axis test, the contact manifold, impulses at contact points, static bodies) is built with 18 tests; the simulation, sandbox, presets and notes are not. See section 8. |

## 5. Ideas a newcomer must hold

- **The calculator.** For every body with a closed form, the Scene keeps phases, stretches of constant
  acceleration in closed form, and checks the simulated body against them every step. A change of force, an edit
  by hand or a field turned on or off starts a new phase. Under gravitation between bodies there is no closed form:
  the system's momentum, energy and angular momentum are checked instead (A5.9, A5.10).
- **The World.** Bodies whose force depends on where they are (gravitation, a taxicab potential) are stepped by
  Tier 5's `World` under the scene's integrator, with an estimate of its error from a run at half the step (A5.6).
- **The environment.** The uniform field, a planet's pull and gravitation are fields of the environment, each with
  the set of bodies registered to it, turned on or off at any moment or at a scheduled one, each written as a force
  (the cause) or as a potential φ whose negative gradient is the field, g = −∇φ, F = m g = −∇U. The metric of space
  (Euclidean, Manhattan, Chebyshev) is the scene's choice. In taxicab space the potential keeps energy and loses
  angular momentum, the force law the reverse; the Laws table shows which, and a force law's computed curl decides
  whether it has a potential (A5.11–A5.19).
- **No uniform gravity.** `scene.set_planet("earth")` is the Earth's real pull, G M / r² toward its centre straight
  below the origin, 9.82022 m/s² at the ground. A calculator still follows each body, with a model error bounded each
  step by the pull's variation (A5.27, A5.28). The uniform field remains as an idealisation typed by hand, and
  `docs/guide/tier5_earth.html` shows for which flights it is within the run's tolerance.
- **The laws.** Energy, momentum and angular momentum are checked at every step against their totals when the
  present stretch began (the start, or the last change of environment or edit by hand). A law the environment
  promises and the run breaks is BROKEN, in red. A watched law (Run menu or the Environment panel) pops up a warning
  for a setting that does not promise it, and pauses a run at the step that breaks it (A5.16, A5.22).
- **Refusals name their assumption.** A refused call or a failed check names the assumption cited where it was
  raised, and the Assumptions panel flags it with the moment (A0.39, `readings.assumptions_behind`).

## 6. How the user works, and what they expect

These are the owner's standing directives, gathered over the sessions that built Tiers 0–7. They hold for every
tier.

- **Rigour first.** Strict error ranges on every calculation; a phenomenon is validated only within its derived
  range. Use the exact mathematical and physical terms, and correct the owner when they slip (they asked for it).
  Derive every simplified formula from the general law and show, within the ranges, that the two agree.
- **Every assumption** is documented, enforced in code that cites its id, and tested; failing conditions are shown
  in the simulation (flags, the Laws table, warnings), and in tests.
- **Vector notation** once vectors exist: a scalar times a vector, and each vector operation written as one; a vector is built from components only inside the vector operations' own definitions.
- **The simulation is first class**, modelled on the sister project `~/Desktop/UniverseBuilder` (not in this repo):
  every choice is available both as a Python call on the Scene and as a control in the sandbox; presets cover every
  scenario a tier names; per-object properties are editable; objects can be dragged in the views; dark text on a
  white background.
- **Substance over tests.** Physics, simulation, presets, explanations first; tests come later and are not the
  measure of progress. Do not run the full suite after every change.
- **Explanations.** Each tier has notes (a lesson), a granular walkthrough committed with the tier, explainers for
  every preset with numbers read from runs, and a guide page for its hardest parts. Write in the style of
  `docs/STYLE.md`.
- **Assets are local files.** HTML pages and other assets are saved in the repo (`docs/guide/`, built by a
  script), for the owner to open directly.
- **Keep dt small** enough that the integrator's error does not affect the results a preset shows.
- **Delegate and parallelise** large work to agents in separate worktrees, each with a complete brief, and merge
  their branches; keep commits granular.
- **Commits** follow CLAUDE.md's format: `tier<N>: <capability>`, then Failure, Adds, Excludes, Ref, and the
  co-author line. A change to a closed tier is a logged re-opening in that tier's notes.

## 7. Conventions in practice

- Assumption ids are `A<tier>.<n>`, append-only, shared between the engine's and the simulation's registries of a
  tier; the next free ids are listed by `tools/assumptions_table.py` (run it after adding one). The enforcer must cite
  the id on the line of the check, so that a refusal can name it.
- After changing an assumption, the guide or a tier's notes: `python tools/assumptions_table.py`,
  `python tools/build_guide.py`, `python tools/style.py scan`.
- An explainer's "Build it yourself" is the preset's build function exactly; a test checks it builds the same scene.
- A preset that changes needs its explainer, its tier's notes (Measured tables) and its walkthrough regenerated:
  `python tools/run_preset.py KEY --at …` prints what the sandbox shows.

## 8. Open work and known issues

Work stopped on 2026-10-06 when the account's usage limit ended the agents doing it. The last full test run (1129 passed, 7 xfailed) was before the final merges of the guide pages and Tier 7's engine; the tests those touch pass, and a full run (`tools/test.sh`) is the first thing to do. In order of priority:

1. **Finish Tier 7.** The engine is merged (`engine/tier7_collision/`, `tests/test_tier7_contacts.py`, its own
   registry `engine/tier7_collision/assumptions.py`, which `simulation.readings.assumptions_held` does not yet
   gather). Still to build: the Scene's contact mode, restitution and static bodies; `Scene.laws` withdrawing energy
   where contacts with e < 1 can occur; readings of contacts; the sandbox's contact overlay; presets with explainers
   for the spec's four acceptance scenarios (the bouncing ball at e = 1 and 0.5, the box falling corner first, two
   circles colliding off centre, the three-box stack measured as Tier 8's trigger, a strict xfail in Tier 8's
   vocabulary); Tier 6's spinning-boxes trigger made to pass; `docs/tier_notes/tier7.md`, `docs/walkthrough/tier7.md`,
   a guide page `docs/guide/pages/tier7_contacts.html`, the README's status, the window's title for Tier 7.
2. **Branch `wip/world-error-model`**: the World (A5.6) carrying G's, G M's, g's and the masses' ranges through each
   step as first-order sensitivities by dual numbers (`engine/tier5_gravitation/sensitivity.py`). The found case
   now validates (a ball in a uniform field with g exactly 9.8 under Verlet, which failed at t = 0.43 s), and a
   planet's pull carries G M's range; but `tests/test_tier5_gravitation.py::test_every_step_encloses_the_true_
   circular_orbit` fails, and the rounding bound, the second-order bound, the registry (new ids A5.23–A5.26), the
   notes and the guide page `tier5_world.html` are not done. Rebase it on main, fix, finish.
3. **Branch `wip/earth-presets`**: the presets of Tiers 2–6 moved from a uniform 9.8 m/s² field to
   `scene.set_planet("earth")`; Tier 2's explainers and notes partly regenerated, Tiers 3–6's not. Every changed
   preset's explainer, its tier's Measured table, its walkthrough moments and the preset tests must be regenerated
   from runs (`tools/run_preset.py`). Do it after item 2, since it moves the quoted ranges of presets stepped by the
   World.
4. **A guide page for the World's error estimate** (Tier 5), with item 2.
5. **The sandbox toolbar** still carries the field and gravitation controls beside the Environment panel; the owner
   wants each environmental property to have its own panel, and the toolbar's controls to move there.
6. **Tier 8** next: constraints, joints, friction, stacking stability, opened by Tier 7's three-box stack.

## 9. Moving to the cloud

The repository has no remote. To work on it from a cloud session: create an empty GitHub repository, then

```sh
git remote add origin git@github.com:<owner>/<repo>.git
git push -u origin main --tags
```

and open the cloud session on that repository. Install the packages of section 3 in the cloud environment; the
sandbox runs there only offscreen. The local Claude memory of the original machine does not travel: everything in it
that matters is in `CLAUDE.md` and in section 6 of this file. The sister project UniverseBuilder, referred to for the
sandbox's design, stays on the original machine.
