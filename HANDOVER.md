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
| 0 | Scalar kinematics, quantities with dimensions and proven ranges | Closed. 15 presets. |
| 1 | Vectors, angles with proven series ranges, the metric of space | Closed; re-opened for the dot product, the flat cross product, the metric, and vector notation (`Vector.zero`, `nominal`, `radii`, `axis_sizes`). 18 presets. |
| 2 | Newtonian dynamics, forces and mass | Closed. 16 presets. |
| 3 | Work and energy | Closed. 17 presets. |
| 4 | Momentum and closed-form collisions | Closed. 18 presets. |
| 5 | Gravitation, three integrators, potentials; the environment | Closed; re-opened for the environment (fields with members, force or potential formulation, the laws checked), vector calculus by dual numbers (gradient, divergence, curl), the uniform field derived, the planet's real pull. 19 presets plus `UNIFORM_FIELD_FROM_NEWTON`. |
| 6 | Rotation and rigid bodies in a plane | Closed. 5 presets. |
| 7 | Collision detection and impulse-based resolution | In progress on branch `wip/tier7-contacts`: the engine (merged on the session branch) and, on the branch, the solver split by concern, static bodies, contact mode and restitution in the Scene, Tier 6's spinning boxes passing, Tier 8's stack recorded, five acceptance presets (last commit unreviewed). Notes, overlay, walkthrough and guide page to do. See section 8. |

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

Updated 2026-10-06 (cloud session). The working branch is `claude/gallant-bardeen-orf5fm`, pushed; `main` is the
state before it. Work in progress lives on pushed `wip/` branches, each built on the working branch; a commit whose
message says "work in progress, stopped mid-step" is unreviewed and untested.

**Done on the working branch this session.**
- The guide builds the same under Python 3.12+ (f-string tokens); `quoted()`'s 10^place is now correctly rounded on
  every machine (Tier 0 re-opening 4); the full suite passed apart from those and one timing-dependent viz test.
- `docs/STYLE.md` gained "Code" (short docstrings, derivations in the notes, short modules) and a new shape for the
  tier notes (each law earned: why it must be so, a "what if" run in the sandbox, the numbers; reference at the end).
- Measured data (`docs/DATA.md`, `simulation/data.py`, `simulation/datasets/`, A0.40, Tier 0 re-opening 5): every
  trigger and lesson is to be set against real, historical measurements, each figure with its source; a theory's
  proven prediction is compared in standard uncertainties, agreeing within 3σ, disagreeing beyond 5σ, labelled
  statistical. A preset's `evidence` gives the rows, `readings.evidence` reads them.

**In order of priority.**
1. **Tier 7**, branch `wip/tier7-contacts` (an agent is finishing it): acceptance presets checked, notes as a lesson,
   the overlay (`viz/contact_overlay.py`), walkthrough, guide page `tier7_contacts.html`, inventive presets. Then
   merge into the working branch.
2. **The World's error model**, branch `wip/world-error-rebased` (an agent is finishing it): rebased on the working
   branch; `test_every_step_encloses_the_true_circular_orbit` to fix at its root cause; rounding and second-order
   bounds (`enclosure.py`, `slopes.py` started, unreviewed); A5.23 to A5.26; notes; guide page `tier5_world.html`.
3. **Earth presets**, branch `wip/earth-presets` (old base): after item 2, every preset near the ground on
   `set_planet("earth")`, its explainer, notes table, walkthrough and test regenerated by `tools/run_preset.py`.
4. **Newton's laws made explicit.** The first (A2.6) and second (A2.3) laws are registered and enforced; the third
   is only made by construction (A2.15, Tier 4's collisions, Tier 5's pairs, Tier 7's impulses). Register it (a
   Tier 2 re-opening), cite it where each interaction is made, check every pair each step, add a third-law toggle
   (a one-sided push that drives a pair along, the Laws table flagging momentum). Give the inertial frame (A2.10) a
   check that can fail: a scene seen from an accelerating frame (Tier 2) or a rotating one (Tier 6 re-opening),
   where the first law fails until the fictitious forces are counted.
5. **The sandbox redesign**, branch `wip/sandbox-redesign` (2 reviewed commits: the space view split, the field
   tests waiting on their condition; then a large unreviewed WIP commit of the new layout). The owner finds the
   sandbox cluttered and unintuitive: the world view small among forms and wide tables. Goal: the view central, one
   contextual inspector, one section per environment property (HANDOVER's old item 5), run controls in one strip,
   a preset gallery, readable lessons window.
6. **Lessons and thought experiments**, branch `wip/lessons-tiers-0-6`: Tiers 0 and 1 rewritten as lessons with
   new presets (Achilles, a chase on a moving deck, Galileo's ship on rails); presets for Tiers 2-5 started
   (FALLING_ELEVATOR, HAMMER_AND_FEATHER, THIRD_LAW_SWITCHED_OFF, unreviewed). Continue Tiers 2-6: each law earned,
   each conservation law tied to its symmetry with a toggle that breaks it, historical data via `simulation.data`.
7. **Readability**, branch `wip/readability`: Tier 0's docstrings shortened (unreviewed); continue Tiers 1-6, then
   `scene.py` (2,300 lines) and `readings.py` split by concern once items 1 and 2 are merged.
8. **Plans**, branch `wip/plans-tiers-8-13`: a large draft, `docs/plans/tiers_8_to_13.md` and per-tier files
   (Tier 8 to 13b; a proposed split of Tier 11 into static fields, induction, Maxwell's equations on a grid and
   optics, which relaxes the spec's A5; relativity forced by Maxwell; the spec's A1-A9 mapped to the code; older
   models kept as limits with bounded errors). Unreviewed; finish it with real historical data for each trigger
   (Mercury's perihelion, Lummer and Pringsheim's black body, Millikan, Michelson and Morley, the muon). A plan
   beyond Tier 13 (quantum mechanics, general relativity) was asked for and not yet written.

**Decided by the owner (2026-10-06).** Measured ranges at 3σ, agreement within 3σ, disagreement beyond 5σ
(A0.40; G and the planets' G M brought to it, Tier 5 re-opening 6). The Tier 11 split (static fields, induction,
Maxwell's equations on a grid, optics), relaxing the spec's A5. Real, historical data in every trigger.

**Plans.** Finished and merged on the working branch, one agent per tier, each in Tier 8's form (trigger and data
register, physics and why, methods and their declared error, engine additions, assumptions, re-openings, older
models as limits, presets, a book chapter, commits, risks, the owner's decisions): `docs/plans/tier8.md`,
`tier9.md`, `tier10.md`, `tier11.md` (an index of `tier11a.md` to `tier11d.md`), `tier12.md`, `tier13b.md`, the
overview `tiers_8_to_13.md`, and `beyond_tier_13.md` (quantum mechanics, general relativity). Web fetches were
blocked for the agents: many figures are marked "verify" or "to read" and stay out of the datasets until traced.
Each plan ends with the owner's decisions (Tier 8: 14; Tier 10: 15; Tier 12: 16; Tier 13b: 15; others in their
files), none taken yet. Findings: Tier 9's frequency checks carry the amplitude correction (A9.23, A9.24); a reversed
gas returns only within about 3 collisions per disc; historical figures without a stated uncertainty take sigma
from a cited source or the scatter (`docs/DATA.md`); their printed digits measure no precision.

**Workstreams running (2026-10-06, about 18:00 UTC), each pushing to its branch after every commit.** Tier 7
(`wip/tier7-contacts`), the World's error model (`wip/world-error-rebased`), the interactive book (`wip/book`:
`tools/build_book.py` turning each tier's notes into `docs/book/chapterN.html`; figures in
`tools/book_figures/tierN.py`, applets in `docs/book/applets/tierN.js`), the Tier 2-6 lessons
(`wip/lessons-tiers-0-6`), the sandbox redesign (`wip/sandbox-redesign`), readability of Tiers 2-4 and 6
(`wip/readability`). A stopped workstream resumes from its branch; a commit marked "work in progress" is unreviewed.

**Upgrades proposed (not yet built).**
- *Explainers computed from runs.* An explainer's numbers written as placeholders, `{{run:KEY t=10 x.y}}`, filled
  by a build script from `tools/run_preset.py` and checked by a test, as the guide's `{{session}}` is. A change to
  the physics (the World's error model, the 3σ ranges, the Earth's pull) would then regenerate every explainer,
  notes table and walkthrough at once, where today each is regenerated by hand.
- *Theories side by side.* A scene run under several theories at once (a uniform g, Newton's 1/r², the
  relativistic correction; a classical and a quantum packet), each prediction a band drawn over the measured data
  with its error bars: the trigger to the next tier seen as the moment a band leaves the data.
- *Real orbits under simulated ones.* JPL Horizons ephemerides saved as datasets and drawn beneath a run.
- *Speed.* The suite takes 34 minutes. A profile of SPINNING_BATON (3.7 s) puts the time in `Quantity.__mul__`'s
  bookkeeping and in making results (`_make`, `_set`'s three `object.__setattr__` calls, `isinstance` checks), with
  Dekker's TwoProduct at 0.09 s: `math.fma` would gain under 3 %, setting the slots through their descriptors and a
  leaner `_make` more. A Tier 0 re-opening, after the readability branch merges.
- *A scene fuzzer.* Random scenes built from the Scene's public calls, run, and checked for the invariants (ranges
  that agree with the calculator, laws the environment promises): the differential tests that found the 10²³
  rounding, extended to the whole simulation.
- *The contact's moment within a step.* Tier 7 declares the lag of a contact found at the end of a step; finding
  the moment of first touch by root-finding within the step (conservative advancement) would remove most of it.

**Continuous integration.** `.github/workflows/tests.yml` runs the suite on every push in four groups side by side.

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
