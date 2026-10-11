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
| `docs/book/` | The book: each tier's notes built into a chapter (`tools/build_book.py`), with numbered equations in MathML, figures drawn from the engine (`tools/book_figures/tierN.py`), applets on the port of the arithmetic (`docs/book/applets/tierN.js`) and a card for every preset. Start at `docs/book/index.html`; `docs/book/README.md` says how to write a chapter. |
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

In a cloud container (Ubuntu, Python 3.13, as on 2026-10-06): Qt needs `apt-get install -y libegl1 libgl1
libxkbcommon0 libfontconfig1 libdbus-1-3`; make a venv (`python3 -m venv /home/user/venv`) and install the packages
above plus `deno` (on PyPI); run the tests with `PATH=/home/user/venv/bin:$PATH PYTHON=/home/user/venv/bin/python
tools/test.sh`. With Deno on the PATH the guide's JavaScript port test runs too. The full suite took 34 minutes there.

## 4. Status

| Tier | Subject | State |
|---|---|---|
| 0 | Scalar kinematics, quantities with dimensions and proven ranges | Closed. 18 presets. |
| 1 | Vectors, angles with proven series ranges, the metric of space | Closed; re-opened for the dot product, the flat cross product, the metric, and vector notation (`Vector.zero`, `nominal`, `radii`, `axis_sizes`), and for angles reduced by whole turns (`angles.reduced`, Tier 9's spring phase). 21 presets. |
| 2 | Newtonian dynamics, forces and mass | Closed. 18 presets. |
| 3 | Work and energy | Closed. 17 presets. |
| 4 | Momentum and closed-form collisions | Closed. 18 presets. |
| 5 | Gravitation, three integrators, potentials; the environment | Closed; re-opened for the environment (fields with members, force or potential formulation, the laws checked), vector calculus by dual numbers (gradient, divergence, curl), the uniform field derived, the planet's real pull. 18 presets plus `UNIFORM_FIELD_FROM_NEWTON`. |
| 6 | Rotation and rigid bodies in a plane | Closed. 5 presets. |
| 7 | Collision detection and impulse-based resolution | Closed (2026-10-06): static bodies, contact mode and restitution in the Scene; 12 presets: the four acceptance ones, the stack, four inventive ones and three cases of the impulse along a normal (a wall, a rod, a corner); Tier 8's stack trigger (strict xfail); the rigid body as the infinite-sound-speed limit (A7.21); lesson, walkthrough, guide page `tier7_contacts.html`, contacts in the sandbox. Open: a sandbox control for a pair's own restitution; an applet on the guide page; sources to verify (flagged in the notes). |
| 9, 10, 11a, 11b, 11d, 13b | Oscillation; analytical mechanics; charge; induction; optics; special relativity | Being built on their own branches and merged as they go: engine packages (`engine/tier9_oscillation`, `tier10_analytical`, `tier11a_charge`, `tier11d_optics`, `tier13b_relativity`) and their tests on main, Tier 11b's measured data alone; no lessons in `docs/tier_notes/` or presets yet. Plans in `docs/plans/`. |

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

Updated 2026-10-06, 20:40 UTC (cloud session). `main` is the integration branch the owner pulls to try the project;
the session's working branch `claude/gallant-bardeen-orf5fm` follows it. Work in progress lives on pushed `wip/`
branches; a commit whose message says "work in progress" is unreviewed and untested.

The goal (the owner, 2026-10-06). Every tier through 13b built in code, rich, and the book complete; then Tier 14
(quantum mechanics), the restructuring into a mathematics engine, a physics engine and a simulation and UI engine,
the scene language with its compiler and parameter search, and the platforms (browser, server, container).
`docs/plans/next_session.md` holds the prompt to open a new session with, the estimate, and the ideas. The lessons
are per-tier documents (`docs/tier_notes/tierN.md`); the book is a separately authored book (`docs/book/STYLE.md`,
on the owner's UniverseBuilder style sheet kept verbatim in `docs/reference/`; `docs/book/OUTLINE.md`). Every plan
decision is taken (`docs/plans/decisions.md`).

Integration. Each agent works on its own `wip/` branch, pushes after every commit, and merges each finished step
into `main` itself (fetch main, merge, re-run the tests it touched plus `tests/test_architecture.py` and
`tests/test_style.py`, push to main; retry if main moved). `main` must always run. A tier's Scene support lives in
its own module, held by the Scene as a component (the pattern of `simulation/contacts.py`). An agent stopped by a
limit leaves a commit marked "work in progress" on its branch and is relaunched from it.

An end-to-end check after every merge (the owner, 2026-10-06). When an agent's work lands on `main`, a QA agent
checks `main` end to end and fixes what it finds: the full suite; every preset run by `tools/run_preset.py`; the
sandbox drawn offscreen (`tools/screenshot.py sandbox KEY`) with presets from every tier; the guide and the book
built; README, HANDOVER and the lessons against the code. It fixes what is broken and makes the upgrades it judges
worth making, each its own commit to `main`. One QA pass at a time; merges that land together share one pass.

Rich, with alternate universes (the owner, 2026-10-06). Every tier carries many scenarios and cases, and alternate
universes: an enforced assumption becomes a Scene switch (`scene.bend`, `docs/UNIVERSES.md`), the check on its line
applies the bent rule, the Laws table and the Assumptions panel flag it, and presets show each universe (collisions
above all: restitution above 1, negative mass, momentum broken). Relaxing an assumption, for a tier or a universe,
changes the code that enforces it, in a logged re-opening. Statistical mechanics, thermodynamics, electromagnetism
and optics are covered exhaustively, with 2D and 3D scenes.

Workstreams running (2026-10-06, 20:40 UTC), one agent each. The Session column is the claim: a session takes a row
by writing its id there and pushing to `main` before its agent starts, and takes no row a live session holds
(`docs/plans/next_session.md`, "Using it").

| Workstream | Branch | Session |
| --- | --- | --- |
| Tier 8, constraints and friction | `wip/tier8` | `session_01VY74ta6zghaePx228pSmQu` |
| Tier 9, oscillation and waves | `wip/tier9` | `session_01VY74ta6zghaePx228pSmQu` |
| Tier 10, analytical mechanics | `wip/tier10` | `session_01VY74ta6zghaePx228pSmQu` |
| Tier 11a, charges, static fields, the Lorentz force | `wip/tier11a` | `session_01VY74ta6zghaePx228pSmQu` |
| Tier 11b, induction and circuits | `wip/tier11b` | `session_01VY74ta6zghaePx228pSmQu` |
| Tier 11c, Maxwell's equations on a Yee grid | `wip/tier11c` | `session_01VY74ta6zghaePx228pSmQu` |
| Tier 11d, optics (rays first, waves on 11c's grid) | `wip/tier11d` | `session_01VY74ta6zghaePx228pSmQu` |
| Tier 12, the gas's engine core | `wip/tier12` | `session_01VY74ta6zghaePx228pSmQu` |
| Tier 12 in full (cycles, entropy, phases, transport, on the core) | `wip/tier12-full` | `session_01VY74ta6zghaePx228pSmQu` |
| Tier 13b, special relativity | `wip/tier13b` | `session_01VY74ta6zghaePx228pSmQu` |
| Alternate universes (`scene.bend`) | `wip/universes` | `session_01VY74ta6zghaePx228pSmQu` |
| Newton's laws made explicit (the third law checked and bendable; non-inertial frames) | `wip/newton-laws` | `session_01VY74ta6zghaePx228pSmQu` |
| The lessons of Tiers 2 to 6 | `wip/lessons-tiers-0-6` | `session_01VY74ta6zghaePx228pSmQu` |
| The Earth's presets on its real pull | `wip/earth-presets-2` | `session_01VY74ta6zghaePx228pSmQu` |
| The sandbox redesign | `wip/sandbox-redesign` | `session_01VY74ta6zghaePx228pSmQu` |
| Emphasis markers removed, the rule enforced | `wip/no-emphasis` | `session_01VY74ta6zghaePx228pSmQu` |
| The book's build and apparatus | `wip/book` | `session_01VY74ta6zghaePx228pSmQu` |
| The book, Part I (Chapters 1 to 3) | `wip/book-part1` | `session_01VY74ta6zghaePx228pSmQu` |
| The book, Part II (Chapters 4 to 6) | `wip/book-part2` | `session_01VY74ta6zghaePx228pSmQu` |
| The QA pass on main | `wip/qa` | `session_01VY74ta6zghaePx228pSmQu` |
| The plans for the three engines, the scene language, the platforms | `wip/architecture-plan` | `session_01G7LmZVMQ358iQK7NFRUzch` |

Next, as prerequisites land on main: the book's Parts III to IX as their tiers land; readability of Tiers 5 and 7,
`scene.py` and `readings.py`; Tier 14a once 11c's grid is on main; the restructuring once 13b's code is on main.

Decided by the owner (2026-10-06). Measured ranges at 3σ, agreement within 3σ, disagreement beyond 5σ (A0.40; G
and the planets' G M brought to it, Tier 5 re-opening 6). The Tier 11 split (static fields, induction, Maxwell's
equations on a grid, optics), relaxing the spec's A5. Real, historical data in every trigger. Every other plan
question decided by the coordinating session (`docs/plans/decisions.md`).

Plans. One per tier, each in Tier 8's form (trigger and data register, physics and why, methods and their declared
error, engine additions, assumptions, re-openings, older models as limits, presets, a book chapter, commits, risks,
decisions): `docs/plans/tier8.md`, `tier9.md`, `tier10.md`, `tier11.md` (an index of `tier11a.md` to `tier11d.md`),
`tier12.md`, `tier13b.md`, the overview `tiers_8_to_13.md`, and `beyond_tier_13.md` (quantum mechanics, general
relativity). Figures marked "verify" or "to read" stay out of the datasets until traced (`docs/sources/TO_READ.md`).

Upgrades proposed (not yet built; `docs/plans/next_session.md` ranks more).
- Explainers computed from runs. An explainer's numbers written as placeholders, `{{run:KEY t=10 x.y}}`, filled by
  a build script from `tools/run_preset.py` and checked by a test, as the guide's `{{session}}` is. A change to the
  physics would then regenerate every explainer, notes table and walkthrough at once.
- Theories side by side. A scene run under several theories at once, each prediction a band drawn over the
  measured data with its error bars: the trigger to the next tier seen as the moment a band leaves the data.
- Real orbits under simulated ones. JPL Horizons ephemerides saved as datasets and drawn beneath a run.
- Speed. The suite takes 34 minutes. A profile of SPINNING_BATON (3.7 s) puts the time in `Quantity.__mul__`'s
  bookkeeping and in making results (`_make`, `_set`'s three `object.__setattr__` calls, `isinstance` checks), with
  Dekker's TwoProduct at 0.09 s: `math.fma` would gain under 3 %, setting the slots through their descriptors and a
  leaner `_make` more. A Tier 0 re-opening.
- A scene fuzzer. Random scenes built from the Scene's public calls, run, and checked for the invariants.
- The contact's moment within a step, found by root-finding (conservative advancement), removing most of the lag
  Tier 7 declares.

Continuous integration. `.github/workflows/tests.yml` runs the suite on every push in four groups side by side.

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
