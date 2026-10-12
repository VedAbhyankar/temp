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
| `docs/plans/README.md` | The index of the plans and the owner's notes (`owner_notes_2026-10-11.md` is the latest), each file with its state: live, record or archived. |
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
| 2 | Newtonian dynamics, forces and mass | Closed. 23 presets, four of them thought experiments; lesson with Newton's pendulums, the Apollo 15 hammer and feather and MICROSCOPE as data. |
| 3 | Work and energy | Closed. 20 presets, three of them thought experiments. |
| 4 | Momentum and closed-form collisions | Closed; re-opened for a collision's pair as a bend of the universe. 25 presets, six of them thought experiments; lesson with Newton's pendulums against Descartes. |
| 5 | Gravitation, three integrators, potentials; the environment | Closed; re-opened for the environment (fields with members, force or potential formulation, the laws checked), vector calculus by dual numbers (gradient, divergence, curl), the uniform field derived, the planet's real pull. 24 presets, `UNIFORM_FIELD_FROM_NEWTON`, the inverse-cube universe and four thought experiments among them; lesson with Kepler's third law derived and set beside Kepler's and Boulliau's planets, and Cavendish's density. |
| 6 | Rotation and rigid bodies in a plane | Closed; re-opened for a frame that turns (A6.13) and the rigid body stated (A6.14). 10 presets, three of them thought experiments; lesson derives the laws of turning from Newton's, with Foucault at Blumenau as data. |
| 7 | Collision detection and impulse-based resolution | Closed (2026-10-06): static bodies, contact mode and restitution in the Scene; 12 presets: the four acceptance ones, the stack, four inventive ones and three cases of the impulse along a normal (a wall, a rod, a corner); Tier 8's stack trigger (strict xfail); the rigid body as the infinite-sound-speed limit (A7.21); lesson, walkthrough, guide page `tier7_contacts.html`, contacts in the sandbox. Open: a sandbox control for a pair's own restitution; an applet on the guide page; sources to verify (flagged in the notes). |
| 9, 10, 11a, 11b, 11d, 13b | Oscillation; analytical mechanics; charge; induction; optics; special relativity | Being built on their own branches and merged as they go: engine packages (`engine/tier9_oscillation`, `tier10_analytical`, `tier11a_charge`, `tier11d_optics`, `tier13b_relativity`) and their tests on main, Tier 11b's measured data alone; no lessons in `docs/tier_notes/` or presets yet. Plans in `docs/plans/`. |

## 5. Ideas a newcomer must hold

- The calculator. For every body with a closed form, the Scene keeps phases, stretches of constant
  acceleration in closed form, and checks the simulated body against them every step. A change of force, an edit
  by hand or a field turned on or off starts a new phase. Under gravitation between bodies there is no closed form:
  the system's momentum, energy and angular momentum are checked instead (A5.9, A5.10).
- The World. Bodies whose force depends on where they are (gravitation, a taxicab potential) are stepped by
  Tier 5's `World` under the scene's integrator, with an estimate of its error by Richardson's table from runs at half and a quarter of the step (A5.6).
- The environment. The uniform field, a planet's pull and gravitation are fields of the environment, each with
  the set of bodies registered to it, turned on or off at any moment or at a scheduled one, each written as a force
  (the cause) or as a potential φ whose negative gradient is the field, g = −∇φ, F = m g = −∇U. The metric of space
  (Euclidean, Manhattan, Chebyshev) is the scene's choice. In taxicab space the potential keeps energy and loses
  angular momentum, the force law the reverse; the Laws table shows which, and a force law's computed curl decides
  whether it has a potential (A5.11–A5.19).
- No uniform gravity. `scene.set_planet("earth")` is the Earth's real pull, G M / r² toward its centre straight
  below the origin, 9.82022 m/s² at the ground. A calculator still follows each body, with a model error bounded each
  step by the pull's variation (A5.27, A5.28). The uniform field remains as an idealisation typed by hand, and
  `docs/guide/tier5_earth.html` shows for which flights it is within the run's tolerance.
- The laws. Energy, momentum and angular momentum are checked at every step against their totals when the
  present stretch began (the start, or the last change of environment or edit by hand). A law the environment
  promises and the run breaks is BROKEN, in red. A watched law (Run menu or the Environment panel) pops up a warning
  for a setting that does not promise it, and pauses a run at the step that breaks it (A5.16, A5.22).
- Refusals name their assumption. A refused call or a failed check names the assumption cited where it was
  raised, and the Assumptions panel flags it with the moment (A0.39, `readings.assumptions_behind`).

## 6. How the user works, and what they expect

These are the owner's standing directives, gathered over the sessions that built Tiers 0–7. They hold for every
tier.

- Rigour first. Strict error ranges on every calculation; a phenomenon is validated only within its derived
  range. Use the exact mathematical and physical terms, and correct the owner when they slip (they asked for it).
  Derive every simplified formula from the general law and show, within the ranges, that the two agree.
- Every assumption is documented, enforced in code that cites its id, and tested; failing conditions are shown
  in the simulation (flags, the Laws table, warnings), and in tests.
- Vector notation once vectors exist: a scalar times a vector, and each vector operation written as one; a vector is built from components only inside the vector operations' own definitions.
- The simulation is first class, modelled on the sister project `~/Desktop/UniverseBuilder` (not in this repo):
  every choice is available both as a Python call on the Scene and as a control in the sandbox; presets cover every
  scenario a tier names; per-object properties are editable; objects can be dragged in the views; dark text on a
  white background.
- Substance over tests. Physics, simulation, presets, explanations first; tests come later and are not the
  measure of progress. Do not run the full suite after every change.
- Explanations. Each tier has notes (a lesson), a granular walkthrough committed with the tier, explainers for
  every preset with numbers read from runs, and a guide page for its hardest parts. Write in the style of
  `docs/STYLE.md`.
- Assets are local files. HTML pages and other assets are saved in the repo (`docs/guide/`, built by a
  script), for the owner to open directly.
- Keep dt small enough that the integrator's error does not affect the results a preset shows.
- Delegate and parallelise large work to agents in separate worktrees, each with a complete brief, and merge
  their branches; keep commits granular.
- Commits follow CLAUDE.md's format: `tier<N>: <capability>`, then Failure, Adds, Excludes, Ref, and the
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

Status at 15:30 UTC, 2026-10-11 (coordinating session session_01VY74ta6zghaePx228pSmQu). Read first:
`docs/plans/README.md` (the index of plans), `docs/plans/roadmap.md`, the owner's notes (`owner_notes_2026-10-08.md`
items 1 to 24, `owner_notes_2026-10-09.md` 25 to 57, `owner_notes_2026-10-11.md` 58 and 59),
`.claude/skills/delegation/SKILL.md` (Opus at high only, for key reviews and the book; Haiku at high at most for every
other task; no Sonnet; no agent runs the full suite). The statuses of 2026-10-08 to 10 are archived in
`docs/plans/archive/handover_2026-10-10.md`.

Merged on 2026-10-11: the owner's notes 58 and 59; the delegation rule of 2026-10-11; the profile fix (each
whole-system acceleration read once per step, readings unchanged); the figures library (`figures/`, owner notes 32,
37, 54); the cleanup of plans and tools (`docs/plans/README.md`, `docs/plans/archive/`, `tools/long_runs.py tides`
and `einstein`).

Open, in merge order (a branch waits for every earlier tier's open branch). Merged since the morning: Tier 0's
scheduled changes that superpose and its ranges printed as |x| ≤ r rounded up; the style back-reference rule.

| Tier | Branch | State | Next |
| --- | --- | --- | --- |
| 1, 4, 5, 6 | `wip/tier1-handedness`, `wip/tier4-rocket`, `wip/tier4-descartes`, `wip/tier5-j2`, `wip/a532-hyperbolas`, `wip/sandbox-views` | all passed Opus review | a Haiku merge train merges them in this order |
| 7 | `wip/tier7-restitution-speed` | built (Haiku): restitution as a law of impact speed, Saturn's ice | Opus review, merge |
| 8 | `wip/tier8-pulley` | built (Haiku): rows with one direction per body, the pulley, Atwood, Amontons | Opus review, merge |
| 8 | `wip/tier8-repose` | built (Haiku): static friction growing with rest (Coulomb 1785, the single-timescale law rejected beyond 5σ); COULOMBS_REPOSE in progress | finish, Opus review |
| 8 | `wip/tier8-folio-shelf` | the leave-the-edge rule (A8.25) and the calculator's switch; the floor landing and the preset with Opus (`builder-high`, after two Haiku attempts) | finish, Opus review |
| 14a | `wip/tier14a` | started (Haiku): the Schrödinger equation in 1D by Crank–Nicolson, the free packet, the box | Opus review |
| 15a | `wip/tier15a` | started (Haiku): clocks in gravity, Pound–Rebka, GPS | Opus review |
| history | `wip/history-roadtree-build`, `wip/history-exemplars` | the road-tree's builder and page (Haiku); six exemplar surveys (Opus) | Phase 1, the skeleton (`docs/plans/history_roadtree.md`) |

The status tier by tier and the plans to the end are in `docs/plans/status.md`; the road-tree of physics and the
book's new form (owner items 60 to 65) in `docs/plans/history_roadtree.md`, relayed to the book session.

Next to start, in roadmap order: the Pyodide spike (item 43); B3b Maupertuis; the FOLIO_116V shelf; a pulley,
friction that grows with rest, restitution that falls with speed, a free surface; B6 and B7 (saves `-1008c`); the
11b, 11c and B11 reviews (saves `-1008b/c`, `-1009a`); Tier 13b batch 3; the 14a plan; B10, B12, B13, grid optics; the
sandbox redesign (`wip/saved/sandbox-w2-1008c`); the right-hand rule's book passage (the book session).

Cleanup (2026-10-11). Removed 189 old worktrees (the 40 with unpushed work saved first to
`wip/saved/<branch>-<id>-1011a`). About 246 remote branches are fully merged into `main`; this session's GitHub proxy
refuses branch deletion (403), so they stay until the owner deletes them (the command is in the coordinator's
message of 2026-10-11 evening). `simulation/datasets/files/jupiter_trojans_2026-10-07.txt` stays: it is the provenance note the
dataset cites.

For the owner's local full-suite run: `main` at its head; the tests reviewers named are in the record lines of
`.claude/skills/delegation/SKILL.md`.

Rows other sessions own (they may resume at their check-ins of 2026-10-11 09:10 UTC on the first account):

| Workstream | Branch | Left |
| --- | --- | --- |
| Book | running (2026-10-11 19:50 UTC): `wip/book-spec` (SPEC.md: every book note restructured, with items 59–61: the book as a history of physics told as a university physics book, on the road-tree of item 60), the review of the two build fixes (`wip/book-math-unit`, `wip/book-refs-one-click`), Chapters 20 and 21 finishing, the review of Interlude E's matched layer; held until SPEC lands: Chapter 2's and Chapter 3's reworks | On main: Part V (Chapters 13, 14); Chapters 1 and Interlude A rebuilt; Chapters 17, 19, 22; Interlude E; Appendices B and C; the sim block; the layout pass; the index of people. Order: SPEC.md; then the restructured OUTLINE on the road-tree's skeleton (`docs/plans/history_roadtree.md`, built by the coordinating session; parts by era, chapters along paradigm nodes, new parts before Galileo and after Tier 13b); then the rework of stable tiers' chapters into that frame, one chapter per task; merges in tier order. Later: Chapter 12 and Interlude C after Tier 8, 15, 16 and Interlude D after Tier 10, 18 after 11b, 23 and 24 after 13b; epilogue; Appendices D and E. Session session_014Z4Ea87WCGPedjh4JR8MVP |
| Speed | `wip/review-sum-fma` (13dbb507), `wip/speed-baseline` (its README merge and a partial re-record on `wip/saved/speed-baseline`) | Merged: PyPy option (`4e1bfcb`), the suite in 8 shards with slow jobs (`6749f6b`), the lessons' link-click slow mark (`c0baa7f`). Sum/fma: reviewed, every check passed but the long presets; TAXICAB_ORBIT_BY_FORCE, TAXICAB_ORBIT_BY_POTENTIAL and EUCLIDEAN_ORBIT are covered by an AST proof (33 of 35 changed files identical to main once `compensated_sum` reads `sum` and `math.fma` reads `fma`; the registry and one hoisted temporary in tier7 declared.py the rest; on CPython the helpers are the builtins). Left: a reviewer confirms the proof and merges 13dbb507 into main (the guide pages conflict: rebuild them). Baseline: merge main (README keeps both sections), re-record the reference on main, check once, push, review. Then the measurement row, the Quantity fast path (vector code stays Vector operations), the hot spots, the run cache |
| End-phase plans | none | `docs/plans/architecture.md`, `language.md`, `platforms.md`, written before the end phase |

Wave 2 rows (Tier 11d, Tier 12 core, Tier 13b, universes, Newton's laws, emphasis, lessons 2 to 6, evidence, leftovers, readability): session session_01FJHgC4uHzZd1Ef3ni2vaCc until 2026-10-08; free since (the table below).

Wave 2 rows claimed (2026-10-08, 10:15 UTC) by session_01YRRJ5iJAMbo9JD1TUk77Rt: every row of the table below is that

Decided by the owner. Measured ranges at 3σ, agreement within 3σ, disagreement beyond 5σ (A0.40). The Tier 11 split.
Real, historical data in every trigger. The restructuring, the language and the platforms once, at the end. Opus
5.5 throughout, Fable not used. Every other plan question decided by the coordinating session
(`docs/plans/decisions.md`).

Plans. One per tier in `docs/plans/` (`tier8.md` to `tier13b.md`, `tier11a.md` to `tier11d.md`), the overview
`tiers_8_to_13.md`, and `beyond_tier_13.md` (quantum mechanics, general relativity).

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
