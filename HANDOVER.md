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
  Tier 5's `World` under the scene's integrator, with an estimate of its error by Richardson's table from runs at half and a quarter of the step (A5.6).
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

Updated 2026-10-07, 07:30 UTC. `main` is the integration branch the owner pulls to try the project. Every agent was
stopped at 00:30 UTC on 2026-10-07 by the account's weekly limit, which resets on 2026-10-11 at 09:00 UTC. Work
in progress lives on pushed `wip/` branches; a commit whose message says "work in progress" is unreviewed and
untested. Uncommitted work found in stopped agents' worktrees was committed unreviewed to `wip/saved/<name>`; two of
those commits hold unresolved merge conflicts (`wip/saved/sandbox-u`, one file; `wip/saved/tier11c-r`, four files).

The goal (the owner, 2026-10-06). Every tier through 13b built in code, rich, and the book complete; then Tier 14
(quantum mechanics); at the end, on the finished project, the restructuring into three engines, the scene language
with its compiler and parameter search, and the platforms. `docs/plans/next_session.md` holds the prompt for the next
coordinating session, the estimate, and the ideas.

Delegation (the owner, 2026-10-07). The coordinating, reviewing and orchestrating agent is Opus at high effort.
Sub-agents default to Sonnet at medium effort and climb a ladder (Sonnet high, Opus medium, Opus high) by kind of
task and on a failed review; nothing reaches `main` before an Opus `reviewer` passes it. The ladder, the starting rung
by kind of task, the review gate and the record of outcomes are in `.claude/skills/delegation/SKILL.md`; the agent
types in `.claude/agents/`; `.claude/settings.json` sets Sonnet as the default sub-agent model.

Integration. A sub-agent works on its own `wip/` branch in its own worktree and pushes it; the reviewer merges a
passed branch into `main` (fetch main, merge, re-run the touched tests plus `tests/test_architecture.py` and
`tests/test_style.py`, push; retry if main moved). `main` must always run. A tier's Scene support lives in its own
module, held by the Scene as a component (the pattern of `simulation/contacts.py`). One QA pass on main per
milestone.

Rich, with alternate universes (the owner, 2026-10-06). Every tier carries many scenarios and cases, and alternate
universes through `scene.bend` (`docs/UNIVERSES.md`); relaxing an assumption changes the code that enforces it, in a
logged re-opening. Statistical mechanics, thermodynamics, electromagnetism and optics are covered exhaustively, with
2D and 3D scenes.

What is on main (2026-10-07). Tiers 0 to 7 complete; Newton's laws explicit (the third law checked and switchable,
accelerating and turning frames, Foucault's plane); the Earth's presets on its real pull with the turning's bound;
alternate universes (`scene.bend`, three universes); the redesigned sandbox; Tier 8's triggers and friction; Tier 9's
springs, chain and falling slinky; Tier 10's engine, Scene support and six presets; Tier 11a's engine, Scene support,
lesson and fourteen presets; Tier 11b's engine and Scene support; Tier 11d's ray optics; Tier 12's gas core,
cycles, entropy, van der Waals and Szilard; Tier 13b's engine, Scene, ten presets and lesson; the book's build and
Parts I to III and Chapters 10 and 11.

Work left, by branch (resume each from its branch; the report lines are the agents' own):

| Workstream | Branch | Left |
| --- | --- | --- |
| Tier 8 | `wip/tier8` | joint ranges refuse at 0.268 s (find the root cause); held stretches (A8.19); readings and panels; universe presets; the assumptions test; guide page; a lesson note on the Q2 range limit (raised from 1e-5 to 4e-5 m) |
| Tier 9 | `wip/tier9` | contact springs; the string; the A9 registry; A6.13 and A6.14; the pendulum by the AGM; resonance against data; panels; presets; lesson, walkthrough, guide; trigger to 10 |
| Tier 10 | `wip/tier10` | plan steps 15 to 17, 19, 22, 23, 25, 26, 30; panels; presets; lesson, walkthrough, guide |
| Tier 11a | `wip/tier11a` | A0.41 is registered twice (renumber one); panels; seven presets; what-ifs onto `scene.bend`; walkthrough, guide |
| Tier 11b | `wip/tier11b` | the lesson, then register its eight presets; more presets; panels; walkthrough, guide; Tier 3 and 5 re-openings |
| Tier 11c | `wip/tier11c`, `wip/saved/tier11c-r` | resolve the saved merge; the plan's remaining commits |
| Tier 11d | `wip/tier11d`, `wip/saved/tier11d-s` | trace the OPTICS dataset; Scene support; presets; lesson; grid optics once 11c lands |
| Tier 12 core | `wip/tier12` | Miller and Kusch traced; piston; sound; Einstein's relation; histogram and gauge views |
| Tier 12 in full | `wip/tier12-full`, `wip/saved/tier12-full-s` | Brownian motion against Perrin; transport; Ising explainers; lesson; guide; trigger to 13b |
| Tier 13b | `wip/tier13b`, `wip/saved/tier13b-s` | light clock; twins; barn and pole; Bertozzi, Michelson-Morley, the muons with data; refusals of rigid bodies, springs, gravity |
| Universes | `wip/universes`, `wip/saved/universes-s` | the third-law switch through `scene.bend`; negative mass, four axes, direction-dependent inertia, growing G, Aristotle's universe |
| Newton's laws | `wip/newton-views`, `wip/newton-walkthroughs`, `wip/newton-foucault` | passed review with fixes; merged (079906f); left: the Tier 6 walkthrough's count of presets (eight) and a section for FOUCAULT_PENDULUM_AT_THE_OBSERVATOIRE; an added body at rest in a frame view |
| Sandbox | `wip/sandbox-redesign`, `wip/saved/sandbox-u` | resolve the saved merge; the Universe section; the turning label; homes for Tiers 9 to 13b |
| Emphasis markers | `wip/no-emphasis-final` | failed twice on merges (content lost, then 14 conflicts); round 3 at rung 2 resolving; the branch also fixes the book's lost assumption tooltips (tools/build_book.py) |
| Lessons, Tiers 2 to 6 | `wip/lessons-2-6-final` | the four fixes made (EQUIVALENCE gone; REACTION_WHEEL to 179.68 degrees; tier5.md about 1 per mille; Trojan 35.8 s); in re-review |
| Evidence rows | `wip/evidence-2` | passed review (A7.22, the regulation-ball assumption behind the drag bound); merged (05f89db7); left: Tiers 3, 4 and 6 have no new rows |
| QA | `wip/qa` | the Tier 6 guide page breaks `tools/build_guide.py`; about 15 presets unlinked from their lessons; `tests/test_lessons.py` too slow |
| Euler's estimate | `wip/euler-estimate` | a bug, fixed in Tier 5's re-opening 12 (Richardson's table to its second column, its margin on every axis); left: the presets' explainers and the Tier 5 walkthrough quote the former ranges; the same axis-by-axis two-run estimate in `simulation/charges.py` and `simulation/lagrangian_systems.py` (A10.10); a flag in the readings for a forward-Euler run that has left its orbit, where the estimate may miss (A5.6) |
| Small leftovers | none | a sentence on the planet's turning in each walkthrough; Part I's glossary, index and chronology marks |
| Book | awaiting review: `wip/book-sim-block` (REWORK step 1, the "In the simulation" block; first), `wip/book-ch19-b` (Chapter 19's look-back, §19.7); in progress: `wip/saved/book-ch22` (Chapter 22's text, 430 lines, unreviewed); not started (stopped at once): Chapter 1 and Interlude A rebuilds | On main (2026-10-07): Chapters 17 (with the AURORA passage) and 19, Interlude E, Appendices B and C, the Part I to IV sources traced, the index of people, the doubled-markup fix. The rework after the owner's notes is planned in `docs/book/REWORK.md` (the sim block; Chapter 1 and Interlude A; every document Part by Part; Chapter 3's vectors and curvilinear motion; the guide as companion). A check-in at 2026-10-11 09:10 UTC resumes all of this. Later: Interlude E's layer text when `wip/tier11c-layer` lands; Chapter 21 after Tier 12's gas core; 12 and Interlude C after Tier 8; 13, 14 after 9; 15, 16, Interlude D after 10; 18 after 11b; 20 after 11d; 23, 24 after 13b; epilogue; Appendices D and E. Session session_014Z4Ea87WCGPedjh4JR8MVP |
| Readability | `wip/readability` (cloud session "Readability of Tiers 5 and 7 (resumed)") | Tiers 5 and 7 docstrings |
| Speed | `wip/speed-baseline`, `wip/speed-suite`, `wip/speed-sum-fma`; reviews saved on `wip/saved/review-sum-fma`, `wip/saved/review-suite` | sum/fma finished (75 float sums on `compensated_sum`, A0.44; fma fallback A0.45; 259 of 270 presets match main bit for bit, the 11 longest unchecked; PyPy equals CPython on 40 of 43, three apart by `x ** 2`), its review stopped mid-way with fixes saved; suite finished (8 shards plus 4 slow-preview jobs, 47 previews slow-marked, timings unmeasured), its review stopped in a merge of main with conflicts in `tests.yml` and `test_lessons.py`; baseline: reference and timings committed (its reference predates main's 270 presets: record it again on main at merge), the double check and README left; then the measurement row (owner notes 2026-10-07), the Quantity fast path, the hot spots, the run cache. PyPy option merged (`4e1bfcb`) |
| End-phase plans | none | `docs/plans/architecture.md`, `language.md`, `platforms.md`, written before the end phase |

Wave 2 rows (Tier 11d, Tier 12 core, Tier 13b, universes, Newton's laws, emphasis, lessons 2 to 6, evidence, leftovers, readability): session session_01FJHgC4uHzZd1Ef3ni2vaCc.

Wave 2 status (2026-10-07, 22:20 UTC). The limit struck at about 20:50 and 22:00 UTC; after each, the agents' work was saved to `wip/saved/<branch>-u` or `-v` and the agents resumed. Each one's latest work is on `wip/saved/<branch>-u` (pushed at the stop); resume each agent by SendMessage, or a fresh agent from that branch.
Merged into main after review: the Tier 12 packing check (A12.35, CROWDED_WALLS), the Tier 11d light-speed data
(Foucault 1862 against c, FOUCAULT_SPEED_OF_LIGHT_1862, a Tier 11c re-opening), the leftovers (walkthrough sentences,
Part I marks). The coordinator merges a passed branch; the permissions refuse a reviewer's push to main. Left, by
branch (a `wip/saved/` branch holds unreviewed work saved at the stop; resume from it):

| Row | Branch | State |
| --- | --- | --- |
| Tier 11d lesson | `wip/tier11d-lesson` | passed review; merged; all 23 Tier 11d presets linked; open: whether the SCHOTT indices are against air or vacuum (the engine reads vacuum) |
| Tier 11d Scene | `wip/tier11d-scene` | passed review; merged: the wave bench, eleven presets (Newton's rings, Young, Poisson's spot, the narrowed slit, tunnelling, the waveguide, soap film, coating, Cherenkov, the lifeguard), A11.82 to A11.87; left for the grid: GLASS_SLAB_REFLECTS, SNELL_AT_30_DEGREES, DOUBLE_SLIT_FRINGES, RAYS_AGREE_WITH_WAVES, FARADAY_CAGE, BREWSTER_TWO_WAYS; the lesson to link the new presets |
| Tier 12 Miller and Kusch | `wip/tier12-miller-kusch` | passed review (ids A12.39, A12.40; both scales from the figure, the oven temperature untested; hand-picked rows labelled); merged |
| Tier 12 piston and sound | `wip/tier12-piston-sound` | passed review; merged; left: trace Newton's 968 ft/s (1687) against 979 (1713/1726); the measured sound front biased low by about 7 m/s (under 0.5 sigma), unaccounted; Derham 1708 untraced |
| Tier 12 Einstein's relation | `wip/tier12-einstein` | passed review; merged: D/(mu k T) = 1.059 +- 0.099; the drag 0.905 of Epstein's with the reduced mass, an open finding; left: the drift at a second force |
| Tier 12 views | `wip/tier12-views` | passed review (the pressure σ's method shown); merged |
| Tier 13b batch 1 | `wip/tier13b-batch1` | the four fixes made; merged |
| Universes batch 1 | `wip/universes-batch1` | passed review; merged (90ede81a): A4.3 at contacts, the glancing hit, A2.2 bendable, NEGATIVE_MASS_RUNAWAY with ALPHA-g; notes: the mass field's refusal does not point to the Universe panel; a shaped negative mass refused only at the first step |
| Newton's laws | `wip/newton-views`, `wip/newton-walkthroughs`, `wip/newton-foucault` | done; one review stopped before its verdict |
| Emphasis markers | `wip/no-emphasis-final`, `wip/saved/no-emphasis-final-s` | failed review: five tiers' explainer tests still parse bold labels; the saved branch is a merge of main with 18 files unresolved |
| Lessons, Tiers 2 to 6 | `wip/lessons-2-6-final` | review stopped before its verdict; check test_tier2_notes (A2.18) and the Moon's 655.720 h (from memory) |
| Evidence rows | `wip/evidence-2`, `wip/saved/evidence-2-s` | failed review; second round three of five fixes in (Apollo 17's site, Tanaka's water, Newton's fractions); left: Kater's σ, drag's bound on the bounces |
| Readability | `wip/readability-5-7` | passed review with five docstring corrections; merged (ddfeac0) |
| Tier 13b batch 2 | `wip/tier13b-batch2` | passed review; merged (4276656a): Bertozzi, Michelson and Morley, the muons, GPS (A13.29); open: NTS-2's uncertainty |
| Vector views (new, 2026-10-07) | none | toggles for each vector (position from the origin, displacement, velocity, acceleration, force); a vector view beside a Cartesian-component view of one motion; x-t and y-t graphs beside the x-y path; presets that use them (rung 2) |
| 3D frame views (new) | none | a 3D view for frame changes where it helps (Tier 3 frames, Tier 6 and 7 turning frames), beside the Newton's laws frame views (rung 2) |
| The norm of a vector (new) | none | Euclidean, Manhattan or max norm for vector lengths as a live Scene choice, apart from the metric between bodies; registered, cited on its check, bent through `scene.bend` in a logged re-opening; the universe with Euclidean distances and Manhattan lengths run, shown live, explained (a turn changes a speed; kinetic energy depends on direction); every metric control in the sandbox (rung 3) |
| Tiers 3 to 5, general then specific (new, after lessons 2 to 6 land) | none | owner_notes_2026-10-07.md, "The lessons and presets": work as the line integral of F along a path; the work-energy theorem for any force; conservative forces and potentials; weight one instance among springs, gravitation between bodies, a general potential; the calculus explicit (definite and indefinite integrals, v dv as the chain rule, vectors in integrals); presets past weight: work along a curved path, two paths under a conservative force and under friction, a spring, a general potential, a field with non-zero curl, the line integral from a run with its bound (rung 3) |
| The nature of interactions (new, with the Tiers 3 to 5 row) | none | owner_notes_2026-10-07.md, "The nature of interactions": interactions as forces and, for conservative ones, as F = -grad U, the equivalences proved, the potential's symmetries giving the third law and the conservation laws (Tier 2 and Tier 5 lessons); a preset: one bowl potential with Newton's ball (oscillating, K + U kept) beside an overdamped ball (dx/dt = -grad U / gamma, gradient descent), the limit derived from a drag term (rung 3) |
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
