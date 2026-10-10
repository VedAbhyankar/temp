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

Status at 02:45 UTC, 2026-10-10 (session_01YRRJ5iJAMbo9JD1TUk77Rt; the owner moves to a fresh session on another
account: every row below is free for that session to claim). Read first: `docs/plans/roadmap.md` (lanes, order,
feasibility, estimates), the owner's notes (`owner_notes_2026-10-08.md` items 1 to 24, `owner_notes_2026-10-09.md`
items 25 to 48), `.claude/skills/delegation/SKILL.md` (Opus and Haiku only; reviews on Opus; no agent runs the full
suite: the owner runs it locally on the branch named to him).

Merged into `main` by this session (2026-10-08 10:00 to 2026-10-10 02:45): vector norm; negative mass; B1 (Tier 0
history); Tier 8 rework, sandbox, error-frame control, #15 preset fixes, warm start fixed; lessons 2 to 6 and their
rework to the owner's notes; universes batch 2; the tides (G M, A5.43); Halley; Neptune; B3 (Moon test,
Schiehallion, Newton's mountain); Galileo's moons; the Euler/Verlet step bound proven by boxes (A5.32); B2 (Joule's
paddle); B5 (Leonardo, Euler's plane); B4 docs (walkthrough, guide page); the emphasis sweep; #4 collision
scenarios; collisions-2; Tier 7 port; steel rod; Millennium Bridge; stacked ball drop; Tier 4 line of centres (ranges
counted once); 3D frame views; the error tab; the vector audit (`docs/plans/vector_audit.md`) and its first fixes;
the mission plan (`docs/plans/mission.md`).

In flight (the newest state is the branch, or `wip/saved/<branch>-1010a` where it exists; take whichever is ahead):

| Lane | Branch | State | Next |
| --- | --- | --- | --- |
| A, Tier 5 | `wip/integrators-geometric` (c9b4909e) | built: phase-space patch view, five presets, Tier 5 section, guide page; the review was making edits | finish the review (Opus), merge |
| A, Tier 8 | `wip/rolling-disc-ranges` (6105af6b) | built: a round body's arm −R n (A8.23), Ring, ROLLING_RACE matches the closed forms; FOLIO_116V still refused at the shelf edge | review (Opus), merge; then the shelf transition |
| A, Tier 5 | `wip/a532-hyperbolas` (4f049ce6) | the hyperbolic step bound and the ESCAPE_SPEED false flag; was writing the notes | finish (Opus high), review |
| A, Tier 5 | `wip/capture` (8d1771df) | flyby, three-body capture, drag capture, tidal circularization, the eccentricity vector; in progress | finish, review |
| A, Tiers 3/9 | `wip/quadratic-drag` (9dbde333) | quadratic drag, St Paul's drops, the skydiver; was writing the lesson | finish, review |
| B, Tier 4 | `wip/tier4-rocket` (c26cfab4) | burning mass, Tsiolkovsky, staging, Goddard; the scene component in progress | finish, review |
| B, Tier 5 | `wip/tier5-j2` (b0ef6892) | J2, the turning Earth, SUN_SYNCHRONOUS_ORBIT, EAGLES_DESCENT_ORBIT; begun | finish, review |
| C, viz | `wip/sandbox-views` (save -1010a) | the four-axis projection view, the three-axis body view | finish (Haiku max), review |
| F | `wip/style-backref` (save -1010a) | the back-reference rule in STYLE.md and style.py, about 70 rewrites | finish (Haiku), review |
| F | `wip/profile-presets`, `wip/profile-fix` | profiling slow presets (Galileo's moons 129 s) | finish (Haiku), review |

Next to start, in roadmap order: `docs/book/SPEC.md` (Opus high; the book is this lane's now, item 41); the shapes
library and figures directory (item 32); ranges printed as |x| ≤ r (item 42); the Pyodide spike (43); the right-hand
rule in Tier 1 (29); `tools/save_worktrees.sh`; B3b Maupertuis; the FOLIO_116V shelf; a pulley, friction that grows
with rest, restitution that falls with speed, a free surface; B6 and B7 (saves `-1008c`); the 11b, 11c and B11
reviews (saves `-1008b/c`, `-1009a`); Tier 13b batch 3 (`wip/tier13b-batch3`, lesson left); the 14a plan
(`wip/plan-tier14a`, begun); B10, B12, B13, grid optics; the sandbox redesign (`wip/saved/sandbox-w2-1008c`).

For the owner's local full-suite run: `main` at its head; the tests reviewers named since 2026-10-08 are in the record
lines of `.claude/skills/delegation/SKILL.md`.

The history below (the state of 2026-10-08 and the rows as then listed) is superseded by the status above where they
differ.

Updated 2026-10-08, 09:00 UTC, by the coordinating session (session_01VY74ta6zghaePx228pSmQu). `main` is the
integration branch the owner pulls. The account's weekly limit stopped every agent at about 08:40 UTC on 2026-10-08
(it resets 2026-10-11, 09:00 UTC); the owner continues in a fresh session on another account. Every stopped agent's
work, committed or not, is pushed: a builder's branch is `wip/<name>` with its newest state on
`wip/saved/<name>-1008b` (take whichever is ahead); a reviewer's partial review (its merge of main and its fixes) is on
`wip/saved/review-<name>-1008b`. A commit whose message says "work in progress saved" is unreviewed.

The goal (the owner). Every tier through 13b built in code, rich, and the book complete to the owner's notes
(`docs/plans/owner_notes_2026-10-07.md`, `owner_notes_2026-10-08.md`); then the post-13 line
(`docs/plans/after_tier_13.md`); at the end the restructuring, the scene language and the platforms. The prompt for
the next coordinating session is in `docs/plans/next_session.md`.

Delegation (the owner, 2026-10-08). The coordinator and the reviewer are Opus at high effort. Sub-agents run on Haiku
wherever an effort level of Haiku does the work (scout, clerk, clerk-high, verifier, worker = Haiku high, worker-high =
Haiku max), Sonnet only as a fallback after two Haiku fails, Opus (builder, builder-high) for engine physics, proofs,
history and statistics, the book and heavy corrections. Every brief has a goal, a done-when, a budget (about 8 commits
or 90 minutes), out-of-scope and stop conditions. Nothing reaches `main` before an Opus reviewer passes it. All of it:
`.claude/skills/delegation/SKILL.md`, `.claude/agents/`, `.claude/settings.json`.

Merge order (the owner, 2026-10-08). In tier order, 0 to 13b, within a tier by dependency; a reviewer that passes a
branch ahead of its turn commits its fixes and reports, and the coordinator merges in turn.

Integration. A sub-agent works on its own `wip/` branch in its own worktree and pushes it; the reviewer merges a
passed branch into `main` (fetch main, merge, re-run the touched tests plus `tests/test_architecture.py` and
`tests/test_style.py`, push; retry if main moved). `main` must always run. CI splits the suite into 8 fast shards, 4
slow-preview jobs and a slow-runs job; a slow preset goes in `PREVIEW_SECONDS` or `NOT_MEASURED` in
`tests/test_lessons.py`; a preset over two minutes ships as a precomputed run with its seed (decision 6).

What landed on `main` on 2026-10-07 and 08 (this session's rows): Tier 9; Tier 10's second pass; Tier 11c's absorbing
layer (matched loss, reflection 35% to 2.2e-10) and citation fixes; AURORA's gap explained; the Kepler scenarios
(Mars against Tycho, with the systematic named and the right test; Rømer's provenance); circular and curvilinear motion (Tier 1 re-opening 9);
Tier 12's lost-disc fix and REVERSED_GAS; the main failures (Ising test, Blumenau, CSV export); the watched-law test
hang; DIPOLE_FIELD_LINES; the audit of historical examples (`docs/plans/historical_presets.md`); the owner's notes and
the style rules (no staged framing; a physics book; the code follows the theory's abstractions).

The coordinator's open rows (claimed 2026-10-08, 10:15 UTC, by session_01YRRJ5iJAMbo9JD1TUk77Rt on the owner's second
account, the owner freeing them from session_01VY74ta6zghaePx228pSmQu), in merge order (resume each from the branch named; the reviewer's notes are in the
delegation record, `.claude/skills/delegation/SKILL.md`, and in the transcript-free summaries below):

| # | Tier | Branch (newest save) | State | Next |
| --- | --- | --- | --- | --- |
| 1 | 0 | `wip/hist-b1` (`wip/saved/wip-hist-b1-1008b`) | B1: PATRIOT_CLOCK, GALILEOS_FOLIO_107V, SPEED_PROPORTIONAL_TO_DISTANCE, LEIBNIZ_LIVING_FORCE built; MARS_CLIMATE_ORBITER in progress (decided: show the dimension check passing lbf·s for N·s, the 4.448 scale error, MIB 1999 figures traced or labelled; tier0.md says a unit scale catches it); EULERS_1768 skipped (no figures); audit row: the v ∝ x rule is Sagredo's | finish MCO (builder, Opus), then review |
| 2 | 1 | none | merged | — |
| 3 | 2 | `wip/negative-mass` (`wip/saved/wip-negative-mass-1008b`) | A2.2 bendable from one helper, `checked_mass(mass, signs, meaning)`, every check (main's SpinningBody and propagation table included); presets NEGATIVE_MASS_RUNAWAY, _ON_A_SPRING, _COLLISION, FORWARD_DRIVE with explainers from runs; tier2.md's "Why a mass is positive" | review, merge |
| 4 | 4, 7, 9 | `wip/collision-scenarios` | passed review (fixes bce8256); merge waits on wave 2's emphasis sweep (`tools/strip_emphasis.py`) touching tier9.md | merge after the sweep |
| 5 | 6 | `wip/hist-b4` (`wip/saved/wip-hist-b4-1008b`) | B4: three-axis rotation engine (Tier 6 re-opening), tennis racket, Poinsot, Toutatis, Moon libration, precession of the equinoxes; was registering presets and running the racket | finish (builder-high), review |
| 6 | 5 | `wip/euler-escape-flag` (`wip/saved/wip-euler-escape-flag-1008b`) | rung 4 after two fails: a registered turn-per-step limit (A5.31) so no Verlet range misses unflagged; the reviewer's sweep (e 0–0.95, 25–2000 steps) as a test | finish (builder-high), review |
| 7 | 5 | `wip/newtons-world-predictions` | rung 4 done: Halley as Clairaut made it (shot to 1607; Jupiter and Saturn 1758 Dec 30.69, 72.4 days early); trace: Halley's 1682 angles carry the miss (all four fitted: Mar 14.87); sigma 131.9 days from his 1607 errors; verdicts Clairaut 1.03/1.79 sigma, runs 0.55/0.60, agree; reviewer's Dec 21.18 matched to 0.66 days (every planet, first guess, hours from midnight); Mercury 68σ, Cavendish, A5.29 kept | review, merge before #8 |
| 8 | 5 | `wip/neptune` (review save `wip/saved/review-neptune-1008b`) | built on #7: Le Verrier 0.89° behind Galle, Adams 1.84° and 2.56° ahead, the inverse problem's family; review in progress (like-with-like longitudes, the grid) | finish the review, merge after #7 |
| 9 | 5 | `wip/tides` (`wip/saved/wip-tides-1008b`) | failed: stations against the equator's range (H cos²φ: Eastport 20.8 times its local range), two presets unmarked slow, the month run precomputed, its ±0.17 m error, 513.4 m, a comment; builder fixing | finish (builder), review; then B3 |
| 10 | 5 | none | B3 (Newton's world, the rest: Moon test, Schiehallion, Newton's mountain, Galileo's moons 1610, Maupertuis) | after #9 |
| 11 | 7 | `wip/collisions-2` (review save `wip/saved/review-collisions-2-1008b`) | billiards (5/7, follow/stun/draw with wide ranges to explain, the break), PUSHES_ON_TWO_LINES (A7.5 bent); review in progress | finish review; merge after #4 |
| 12 | 7 | `wip/port-tier7` (`wip/saved/wip-port-tier7-1008b`) | the book's Deno port test fails on Tier 7 contact at solver.py:347; fix the port to the engine | finish (worker, Haiku max), review |
| 13 | 8 | `wip/tier8` | rework done at rung 4 (a99fc21, 5cf3819, 944562b): the in-step turn for every joint kind (engine/tier8_constraints/within.py) tested against RK4 beside the run; Lohner's ranges labelled first-order estimates; second review running | merge in turn on pass |
| 14 | 8 | `wip/tier8-sandbox` (review save `wip/saved/review-t8sandbox-1008b`) | Constraints section, 14 controls; review in progress | finish review; then add set_error_frame after #13 |
| 15 | 8 | `wip/preset-fixes` (`wip/saved/preset-fixes-2-1008b`) | the 73 s orbits and TAXICAB_ORBIT_BY_POTENTIAL (~22 min) as precomputed runs; Tier 8 contact `within` | finish (builder), review |
| 16 | 3, 8 | none | B2 (rolling and dissipation), B5 (friction history) | after #13 |
| 17 | 9 | `wip/steel-rod` (`wip/saved/wip-steel-rod-1008b`) | STEEL_ROD_PUSHED models a 1.053 m bar while quoting 1 m: masses 1/20 m apart; was re-reading the peak at step 301 | finish (worker), review |
| 18 | 9 | `wip/millennium-data` (`wip/saved/wip-millennium-data-1008b`) | Dallard 2001 corrections made; decided: the 165 row out of the dataset (DATA.md), MILLENNIUM_BRIDGE_AS_MEASURED added on Dallard's figures, the damper count checked | finish (worker), review |
| 19 | 9, viz | `wip/error-tab-reason` (review save `wip/saved/review-error-tab-1008b`) | second review in progress | finish review |
| 20 | 10 | `wip/hist-b6`, `wip/hist-b7` (saves `-1008b`) | B6 pendulums, B7 orbits (Hénon–Heiles, Newton's apsides, Kapitza, Hyperion, Laskar, Kirkwood) in progress | finish, review |
| 21 | 11a | `wip/hist-b8` (review save `wip/saved/review-b8-1008b`) | Coulomb's balance and Millikan's drop built; review in progress (Coulomb's third trial, Millikan's ±0.009 as a maximum and the ELECTRON verdict) | finish review; merge before #22; the four presets left are a follow-up |
| 22 | 11b | `wip/tier11b` (review save `wip/saved/review-tier11b-1008b`, its merge of main finished) | review in progress (the moving magnet's electric dipole v×m/c² registered in A11.25) | finish review, merge after #21; then B9 |
| 23 | 11c | `wip/tier11c-reopen` (review save `wip/saved/review-11c-r2-1008b`) | rung 4 work: point magnet bound proven, off-axis ring an estimate, independent energy check; review in progress (renumbering A11.82 to A11.88, the guide) | finish review, merge after #22 |
| 24 | 11c | `wip/hist-b11` (review save `wip/saved/review-b11-1008b`) | Fizeau's wheel, the charging capacitor, Courant blow-up (A11.36 bendable); review just started | review, merge after #23; three presets left |
| 25 | all | none | the audit of vectors and operators in the code (the owner's rule; Explore on Haiku), then fix tasks | launch |
| 26 | all | none | the book's Chapter 13, 14, 22 examples added to `docs/plans/historical_presets.md` (list in the book session's message of 2026-10-08 08:16: Hooke's anagram, d'Alembert, Euler and Bernoulli on the string, the Paris Academy's sound 1738, Hardy 1942, Clausius 1865, Boltzmann 1877, Bérut 2012) | launch (clerk) |
| 27 | guide | `wip/guide-rebuild` (save `-1008b`) | the guide rebuilt from main (clerk) | finish, verify, merge |
| 28 | sandbox | `wip/sandbox-redesign` (`wip/saved/sandbox-w2-1008b`) | the redesign merged onto main with the Charges page kept | finish, review |

Rows other sessions own (they may resume at their check-ins of 2026-10-11 09:10 UTC on the first account):

| Workstream | Branch | Left |
| --- | --- | --- |
| Book | stopped by the limit (2026-10-08 ~08:45 UTC), saved unreviewed on `wip/saved/`: `book-ch20` (Chapter 20, near done), `book-ch21` (Chapter 21, in progress), `book-ch02-rework` (Chapter 2's rework, begun), `book-inte-review` (the review of `wip/book-inte-layer`, Interlude E's matched layer, mid-way); lost: Chapter 3's vector rework (no worktree survived; relaunch) Awaiting Opus review (written on Haiku while the Opus limit held): `wip/book-math-unit` (the italic unit after a bracketed quantity; verified clean), `wip/book-refs-one-click` (REWORK step 17: a footnote's title links its DOI or URL; 48 of 211 works lack both). | On main: Part V (Chapters 13, 14); Chapters 1 and Interlude A rebuilt; Chapters 17, 19 (sim blocks placed, §19.7 on the fixed data), 22 (rerun on Tier 12's fix, REVERSED_GAS opening); Interlude E; Appendices B and C; the sim block; the layout pass (shared CSS); the index of people. Plan: `docs/book/REWORK.md` steps 1 to 18 (14 to 18 from the owner's notes of 2026-10-08: self-contained, every experiment in full, no quantity without how it was found, every leap of perspective at length, references in one click, apparatus drawn); book branches merge in tier order. Next: resume the four saved tasks; relaunch Chapter 3 (vectors, then curvilinear on f242bc3); fix the italic unit in tools/book_math.py `_unit_at` (a build defect); the rework Part by Part; Chapter 12 and Interlude C after Tier 8, 15, 16 and Interlude D after Tier 10, 18 after 11b, 23 and 24 after 13b; epilogue; Appendices D and E. A check-in at 2026-10-11 09:10 UTC resumes. Session session_014Z4Ea87WCGPedjh4JR8MVP |
| Speed | `wip/review-sum-fma` (13dbb507), `wip/speed-baseline` (its README merge and a partial re-record on `wip/saved/speed-baseline`) | Merged: PyPy option (`4e1bfcb`), the suite in 8 shards with slow jobs (`6749f6b`), the lessons' link-click slow mark (`c0baa7f`). Sum/fma: reviewed, every check passed but the long presets; TAXICAB_ORBIT_BY_FORCE, TAXICAB_ORBIT_BY_POTENTIAL and EUCLIDEAN_ORBIT are covered by an AST proof (33 of 35 changed files identical to main once `compensated_sum` reads `sum` and `math.fma` reads `fma`; the registry and one hoisted temporary in tier7 declared.py the rest; on CPython the helpers are the builtins). Left: a reviewer confirms the proof and merges 13dbb507 into main (the guide pages conflict: rebuild them). Baseline: merge main (README keeps both sections), re-record the reference on main, check once, push, review. Then the measurement row, the Quantity fast path (vector code stays Vector operations), the hot spots, the run cache |
| End-phase plans | none | `docs/plans/architecture.md`, `language.md`, `platforms.md`, written before the end phase |

Wave 2 rows (Tier 11d, Tier 12 core, Tier 13b, universes, Newton's laws, emphasis, lessons 2 to 6, evidence, leftovers, readability): session session_01FJHgC4uHzZd1Ef3ni2vaCc until 2026-10-08; free since (the table below).

Wave 2 rows claimed (2026-10-08, 10:15 UTC) by session_01YRRJ5iJAMbo9JD1TUk77Rt: every row of the table below is that
session's until it frees them here.

Wave 2 status (2026-10-08, 09:10 UTC). Every row below was free: the owner moves to a fresh session on another
account, and session_01FJHgC4uHzZd1Ef3ni2vaCc resumes only at its 2026-10-11 09:10 UTC check-in if no other session has
taken a row (a session that takes one writes its id on the row). The usage limit stopped every agent at about 23:10
UTC on 2026-10-07 and again at 08:20 UTC on 2026-10-08.

Merged after review, all on `main`: Tier 12's packing check, Miller and Kusch, views, piston and sound, Einstein's
relation; Tier 11d's light-speed data, Scene (the wave bench) and lesson; Tier 13b batches 1 and 2; universes batch 1;
Newton's laws (frame views, walkthroughs, Foucault 1851); vector views; the evidence rows; the readability of Tiers 5
and 7; the leftovers; the Tier 6 walkthrough's eighth preset.

Open, in tier order (the merge order of `docs/plans/owner_notes_2026-10-08.md`). A branch's latest work is the newer of
`wip/<branch>` and `wip/saved/<branch>-w` (or `-u`, `-v`); every one is unreviewed unless the row says otherwise.

| Tier | Row | Branch | State | Rung |
| --- | --- | --- | --- | --- |
| 1 | The norm of a vector, a Scene choice (owner notes 2026-10-07) | `wip/vector-norm` (8 commits), `wip/saved/vector-norm-w` | built, unreviewed; check the code follows the theory's abstractions (STYLE.md, Code) | builder |
| 1 to 7 | Emphasis markers | `wip/saved/no-emphasis-final-new-w` (the script `tools/strip_emphasis.py`, 2 commits); older `wip/no-emphasis-final` | round 3: rebuild from current main, run the script, carry the helper `tests/explainer_format.py`, the scan rule and the `tools/build_book.py` tooltip fix; a word diff shows only markers changed | clerk-high to run the script; reviewer |
| 2 to 6 | Lessons of Tiers 2 to 6 | `wip/lessons-2-6-final` (bdfc20c6) | the four fixes of the first review made; the re-review stopped twice by the limit, unfinished; then the owner's notes of 2026-10-08 (every experiment in full; how each quantity was measured; the kinds of mass) as a further task | reviewer, then builder |
| 2 to 5 | Universes batch 2: a growing G, direction-dependent inertia, Aristotle, four axes | `wip/saved/universes-batch2-w` (1 commit) | begun | builder |
| 3, 5 | Tiers 3 to 5 general then specific; the nature of interactions (owner notes 2026-10-07) | none | after the lessons of 2 to 6 merge | builder |
| 3, 6, 7 | 3D views for frame changes | `wip/frame-views-3d` (merged with main; unreviewed; not merged), `wip/saved/frame-views-3d-w` (the save it began from) | built for the two named presets, BALL_ACROSS_A_MERRY_GO_ROUND and FOUCAULT_PENDULUM_ON_A_TURNTABLE: the stack opens with the scene's own frame beside the ride on one scale (Frame tab, "beside the scene's own frame"), its arrows from the Show menu and the vector bar; screenshots in `docs/guide/frame_views/`; tests for the readings and the panes pass. Left: the Tier 2 elevator and the Blumenau and Observatoire presets in the stack, and the Tier 7 turning frame (none drawn yet) | worker-high |
| 11d | B10, the wave bench's historical presets (`docs/plans/historical_presets.md`) | none | not begun | builder-high |
| 11d | Grid optics, six presets | none | after Tier 11c's grid | builder-high |
| 12 | B12, many bodies' historical presets | none | not begun | builder |
| 13b | Batch 3: the refusals of rigid bodies, springs, instant gravity (A5 relaxed) | none (`wip/saved/tier13b-batch3-w` holds nothing) | not begun | builder |
| 13b | B13, special relativity's experiments | none | after batch 3 | worker-high |
| all | Open findings | none | the SCHOTT index convention (air or vacuum); NTS-2's uncertainty; Newton's 968 against 979 ft/s; the sound front's 7 m/s bias; the drift at a second force in Einstein's relation; Tiers 3, 4 and 6 without evidence rows; the mass field's refusal not pointing to the Universe panel; a shaped negative mass refused only at the first step | worker |

How this session ran its rows (for whoever picks them up): one brief per task with goal, done-when, a budget of about
8 commits or 90 minutes, out of scope, and stop conditions (`.claude/skills/delegation/SKILL.md`); each finished
branch to a `reviewer` with its brief and report; reviewers do not push to `main` (the permissions refuse it) but
push fixes to the branch; the coordinator merges a pass after merging `main` into it and running the touched tests,
`tests/test_architecture.py`, `tests/test_style.py` and `tools/style.py scan`, slow files in the background. At a usage
limit, every agent's worktree is committed to `wip/saved/<branch>-<letter>` and pushed before anything else.

The book's rows: session session_014Z4Ea87WCGPedjh4JR8MVP.
Speed rows: session session_01Ejy1kYSwSnQj9oBX1i5Yt3.

Scenarios (the owner, 2026-10-07). Every tier models its historical, everyday, wacky and other-universe scenarios
thoroughly, each against the data of its time and of ours, collisions above all (rigid and deformable, elastic and
inelastic): the catalogue is `docs/plans/scenarios.md`.
Newton's world, predictions (`wip/newtons-world-predictions`, awaiting review): Tier 5 re-opened for a long run in
floats (`engine/tier5_gravitation/long_run.py`, A5.29); presets HALLEYS_COMET_RETURNS, UNSEEN_PLANET_FOUND,
CAVENDISH_WEIGHS_THE_EARTH and MERCURYS_PERIHELION with runs precomputed by `tools/long_runs.py` and re-run by slow
tests; tides and the precession of the equinoxes named in `docs/tier_notes/tier5.md` as left for a shaped body and an
ocean; untraced figures (Clairaut's 13 April, the 618 days, Le Verrier's mass, Clemence's error type) in
`docs/sources/TO_READ.md`.

The owner's notes (2026-10-07), read from the `main` they last pulled: the book as a physics book with collapsed "In
the simulation" blocks, Chapter 1 and Interlude A rebuilt around pictures and worked numbers, method choices
justified, history mapped to modern form, vectors and representations made rigorous (book session); vector toggles,
vector and Cartesian views, x-t beside x-y, a 3D frame view, the norm of a vector as a Scene choice with its wacky
world (wave 2 session); the time spent checking and representing quantities, measured (speed session). Rows and
details: `docs/plans/owner_notes_2026-10-07.md`.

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
