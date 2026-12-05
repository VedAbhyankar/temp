# Handover

> First, before anything else (2026-10-13, owner item 74). All work stops except the rigour sweep:
> `docs/project/plans/rigor_sweep.md`. The owner found that the advanced tiers (14a onward) used Python's `complex`, ad hoc
> matrices, private Fourier transforms and bare tolerances, below the rigour every earlier tier keeps, and ruled
> that rigour, accuracy, precision, error tracking, least counts and dimensional accuracy are paramount, with no
> deviation unless the owner approves it explicitly after a detailed inquiry. The sweep builds the mathematics as
> types with proofs (`docs/project/plans/mathematics_advanced.md`), enforces every assumption as an exception, puts every
> historical figure in a dataset record, and records all the mathematics and its proofs in the book. Only after the
> sweep's gate passes does other work resume, with one exception (2026-10-16, owner item 110): the branch tiers
> merge into `main` one at a time in tier order, each by its own merge gate (`owner_notes_2026-10-11.md`, item 110).
> That exception has run its course: by 2026-10-17 every tier from 0 to 19 is on `main`, and the front builds the rest
> of Phase A (`docs/project/plans/archive/phase_a_rest.md`) while the rear sweeps from Tier 0 (item 111).

Written on 2026-10-06 for the Claude session that takes this project over, in the cloud or elsewhere, and for the
project's owner. Read `CLAUDE.md` first (the operating rules, loaded into every session), then this file, then the
spec, `Physics Engine From Scratch — Tiered Build Specification.md`. The spec is the source of truth for each tier's
scope.

## 1. What the project is

A physics engine built from scratch in Python, one tier at a time. Each tier is forced by a scenario the tier before
could not handle, starts with a failing test, and ends when its scenarios pass. There are three layers:

- `mathematics/` and `physics/`: the engines, standard library only (`math`), since Phase R stage 1 (2026-11-15;
  `docs/project/plans/architecture.md` section 11). `mathematics/` holds what is true of numbers, vectors and functions
  (`quantity.py`, `vector.py`, the series and the enclosures); `physics/` the laws by subject (`kinematics/`,
  `gravitation/`, `electromagnetism/charge/`, `quantum/atom/`, ...), with the assumptions registries in
  `physics/assumptions/` and the tiers' order in `physics/tiers.py`. Every module declares `TIER`, the tier that
  introduced it (Tiers 0 to 19), and imports modules of its own tier or earlier ones alone.
- `simulation/`: the `Scene` (bodies on one clock, the calculator that checks every step, watches and events, the
  environment's fields, the laws checked), `readings` (everything the sandbox shows, as plain data), the presets
  with their explainers, and the assumption registries.
- `viz/`: the PySide6 sandbox (`python -m viz`) and the lessons app (`python -m viz.lessons`). It draws what
  `simulation.readings` gives it and computes no physics; it imports nothing from `mathematics/` or `physics/` (a rule the architecture test checks).

Every number is a `Quantity`: a binary64 midpoint with a radius that provably holds the exact value, every rounding
counted, and a dimension checked on every operation. Every numerical method declares its truncation. A body's
simulated range must overlap its calculator's range at every step, or the step fails with a `ValidationError`.
Every assumption is stated in a registry, enforced by code that cites its id, and checked by a test.

The scope runs past the specification's Tier 13b (`docs/project/plans/tier15_onward.md`): Phase A carries the initial design
(pure Python, proven ranges) through Tiers 13a, 14a to 14e (quantum mechanics), 15a to 15d (general relativity), 16
(relativistic quantum mechanics), 17 (quantum fields), 18 (cosmology) and 19 (stars); Phase R restructures the engine
when scenarios are blocked by speed (a numerical backend, numpy allowed there, beside the reference engine); Phase B
is what only the restructured engine reaches. Beside the tiers run the book (`docs/book/`), the history of physics as
a road-tree (`docs/project/plans/history_roadtree.md`) and the worlds (`docs/project/plans/worlds.md`). Everything above holds for
every tier of that scope, and the rigour sweep (`docs/project/plans/rigor_sweep.md`) is checking that it does, tier by tier.

## 2. Where things are

| Path | What it holds |
|---|---|
| `CLAUDE.md` | The operating rules and the user's standing directives. |
| `HANDOVER.md` | This file. |
| `README.md` | What the project is, how to run it, each tier's status. |
| `Physics Engine From Scratch — Tiered Build Specification.md` | The spec: every tier's scope, math, forbidden items, acceptance scenarios, literature. |
| `mathematics/`, `physics/`, `simulation/` | The engines (Phase R stage 1, 2026-11-15; `docs/project/plans/architecture.md`, "The layout as built"): `mathematics/` holds what is true of numbers, vectors and functions; `physics/` the laws by subject, one package per tier or group of tiers, each module declaring `TIER`; `physics/assumptions/` one registry module per tier; `physics/tiers.py` the tiers' order; `simulation/world.py` the World. `engine/` is gone. `python tools/split_layout.py` rewrites a branch cut before the move (it moves nothing twice); `tools/split_layout.py --table` lists every old path with its new one. |
| `docs/notes/tier_notes/tierN.md` | Each tier's lesson (on main for every tier from 0 to 13b but 11b; on each branch for 14a to 19): scope, mathematics with derivations, physics, simulation, every scenario and its preset, assumptions, measured results, what was left out, departures from the spec, the trigger to leave, literature, re-openings. |
| `docs/lab/walkthrough/tierN.md` | Each tier walked through in the sandbox, moment by moment, quoting what the sandbox prints. |
| `docs/book/` | The book: each tier's notes built into a chapter (`tools/build_book.py`), with numbered equations in MathML, figures drawn from the engine (`tools/book_figures/tierN.py`), applets on the port of the arithmetic (`docs/book/applets/tierN.js`) and a card for every preset. Start at `docs/book/index.html`; `docs/book/README.md` says how to write a chapter. |
| `docs/lab/guide/` | The guides: HTML pages built from the engine (`tools/build_guide.py`), one for dimensions and error ranges and one for each tier's hardest parts. Start at `docs/lab/guide/index.html`. |
| `docs/project/plans/README.md` | The index of the plans and the owner's notes (`owner_notes_2026-10-11.md` is the latest), each file with its state: live, record or archived. |
| `docs/notes/ASSUMPTIONS.md` | How assumptions are named (`A<tier>.<n>`, append-only), and the index of the tiers; the table of each tier is in `docs/notes/assumptions/tier<N>.md`, written by `tools/assumptions_table.py`. |
| `docs/guides/project-style.md` | The word style and voice, enforced by `tools/style.py scan`. |
| `simulation/presets/tierN.py` | The presets, each built by the Scene's public calls alone; `explainers/<KEY>.md` is each one's explainer. |
| `tests/` | One test module per tier and layer, scenario-named, plus the registry, architecture, style, guide and notes checks. |
| `tools/` | The working scripts, each described in `tools/README.md`. |
| `docs/project/plans/rigor_sweep.md` | The rigour sweep: the standard as checkable rules, the order of the fixes, the gate, and (section 7) the coverage of every tier from 0 to 19, layer by layer. |
| `docs/notes/RIGOR_AUDIT.md` | The audit tool's report (`tools/rigor_audit.py scan`; `--all-refs` scans main and every open branch): one row per finding, by rule R1 to R6, counted by package. |
| `docs/notes/rigor/` | The Opus audits, each with its findings and ordered fix sprints: Tier 0's `Quantity`, the elementary functions in every tier, Tier 1, Tier 5's calculus, Tier 5's Lohner enclosures; the inventory of every mathematical operation (`operators_inventory.md`). |
| `docs/project/plans/mathematics_advanced.md` | The mathematics the advanced tiers need, built as types with proofs: complex discs, linear algebra and operators, the Fourier transform, groups, fields on grids, gauge links. |
| `docs/guides/data.md`, `simulation/datasets/` | The uncertainty convention (3σ agree, 5σ disagree; a model's own error) and the dataset records every measured figure is read from, each with its source, least count and convention. |
| `docs/project/plans/tier15_onward.md`, `status.md` | Phase A (Tiers 13a to 19), Phase R and Phase B; the status of every tier, at the level of capabilities. |
| `docs/project/plans/history_roadtree.md`, `worlds.md` | The history of physics as a road-tree of paradigms; worlds as the form of a preset. |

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

Every tier, as of 2026-10-24: all on `main`, 545 presets. The counts are taken from `simulation.presets.ALL` at `main`'s head (`20d0d1f4`), each preset grouped by the `tier` it carries, one count per tier in the order of `viz/tiers.py`. Phase A is complete: all 28 slices of `docs/project/plans/archive/phase_a_rest.md` are merged (slice 1 as `build/phase-a-m1`, slices 2 to 28 as `build/phase-a-s2` to `build/phase-a-s28`, each by its merge commit on `main`). The column "Sweep" is the state in `docs/project/plans/rigor_sweep.md` section 7; a tier with no row there is noted as having none. `docs/project/plans/status.md` gives each tier's capabilities and data.

| Tier | Subject | Where | State | Sweep |
|---|---|---|---|---|
| 0 | scalar kinematics | main | Closed, re-opened for scheduled changes that add (item 58). 22 presets. | Opus audit done (`docs/notes/rigor/archive/tier0_quantity_audit.md`); F1 to F12 on main; open: F11 (waits on the unified exponential module), P4, P7 to P12, P15, P16 |
| 1 | vector kinematics | main | Closed; re-opened for the dot and cross products, the metric, vector notation, angles reduced by whole turns. 38 presets. | Opus audit done (`docs/notes/rigor/archive/tier1_vectors_audit.md`); sprints 1 to 7 on main; 8 to 12 not checked; open: P12, P13, P19 |
| 2 | Newtonian dynamics | main | Closed, with alternate universes. 26 presets. | Opus audit done (`docs/notes/rigor/archive/tier2_4_audit.md`, shared with 3 and 4); sprints 1 to 6, 8 to 11, 13, 14 on main; open: 7, 12, 15, 16, 17 |
| 3 | work and energy | main | Closed. 22 presets. | Opus audit done (`docs/notes/rigor/archive/tier2_4_audit.md`); the same open sprints as 2 |
| 4 | momentum and collisions | main | Closed, with Descartes's rules. 33 presets. | Opus audit done (`docs/notes/rigor/archive/tier2_4_audit.md`); the same open sprints as 2 |
| 5 | gravitation and integrators | main | Closed; re-opened for the environment, dual-number calculus, the World's error, capture into orbit. 64 presets. | Opus audits done (calculus S1 to S15, Lohner L1s to L8s, `docs/notes/rigor/archive/tier5_calculus_audit.md`, `tier5_lohner_audit.md`); S2 and S13 merged; P1 to P39 open |
| 6 | rotation and rigid bodies | main | Closed. 18 presets. | Opus audit done (`docs/notes/rigor/archive/tier6_audit.md`); sprints 1, 4, 5 merged; 2, 3, 6 to 12 open; D2 decided by item 82 |
| 7 | collisions and contacts | main | Closed. 22 presets. | Opus audit done (`docs/notes/rigor/archive/tier7_audit.md`); sprints 1 to 14 open; decided by items 89 to 91 |
| 8 | constraints, joints and friction | main | Complete. 23 presets. | Opus audit done (`docs/notes/rigor/archive/tier8_audit.md`); 1 to 18 open, 16 after Tier 5's L2s to L6s; the numbering failure fixed (`f6bfcf29`) |
| 9 | oscillation and waves | main | Built, lesson on main. 27 presets. | Opus audit done (`docs/notes/rigor/archive/tier9_audit.md`); functions S5 merged, S11 later; 1 to 17 open |
| 10 | analytical mechanics | main | Built, lesson on main. 11 presets. | Opus audit done (`docs/notes/rigor/archive/tier10_audit.md`); functions S4 merged, S11 later; 1 to 18 open; questions to the owner |
| 11a | charges and the Lorentz force | main | Built, lesson on main. 23 presets. | Opus audit done (`docs/notes/rigor/archive/tier11a_audit.md`); functions S1 merged, S12; sprint 1 in review; 2 to 21 open |
| 11b | induction | main | Engine, measured data and six presets (2026-10-18: the ring, Faraday's ring, the copper pipe and its stacks, the bar on rails, Lenz reversed); no lesson. | Opus audit done (`docs/notes/rigor/archive/tier11b_audit.md`); 2 (a moving magnet's field) in review; 1, 3 to 17 open; the lesson missing |
| 11c | fields that move | main | Built, lesson on main. 13 presets. | Opus audit done (`docs/notes/rigor/archive/tier11c_audit.md`); functions S3 merged; 1 to 19 open |
| 11d | optics | main | Built, lesson on main. 23 presets. | Opus audit done (`docs/notes/rigor/archive/tier11d_audit.md`); functions S12, S18, S19; ordered sprints open |
| 12 | thermodynamics and statistical mechanics | main | Built, lesson on main. 52 presets. | Opus audit done (`docs/notes/rigor/archive/tier12_audit.md`); functions S13; ordered sprints open (the largest tool count, 351) |
| 13a | continuum mechanics and fluids | main | Slices 13a.0 to 13a.2.2 and the flows as Scene systems on main (merged 2026-10-16, item 110). 12 presets. | Opus audit done (`docs/notes/rigor/archive/tier13a_audit.md`); B1 to B4 open (section 6.1); the outflow fix of 13a.3 merged (`186d6968`) |
| 13b | special relativity | main | Built, lesson on main. 17 presets. | Opus audit done (`docs/notes/rigor/archive/tier13b_audit.md`); functions S6 merged, S13; ordered sprints open |
| 14a | waves of matter | main | On main (2026-10-16, item 110), with its tunnelling and the complex discs of `mathematics_advanced.md` 2.1 (M1, `build/phase-a-m1`). Runs in `simulation/wave_runs.py`. 7 presets. | Opus audit done (`docs/notes/rigor/archive/tier14a_audit.md`, D1 to D20); the records and the estimate labels done at the merge; the rest open |
| 14b | the atom | main | On main (2026-10-16, item 110): the radial equation, the Balmer lines, the Zeeman effect, the orbitals and H₂⁺. 17 presets. | Opus audit done (`docs/notes/rigor/archive/tier14b_audit.md`, D1 to D15); D1, D2's label, D3, D6, D7's label done at the merge; the rest open, D2's proven enclosure first |
| 14c | spin and entanglement | main | On main (2026-10-16, item 110). 4 presets. | Opus audit done (`docs/notes/rigor/archive/tier14c_audit.md`, D1 to D18); D6, the labels of D3, D11 to D13 and the registry rows done at the merge; the rest open |
| 14d | quantum statistics | main | On main (2026-10-16, item 110), gate-reviewed by review lane B. 4 presets. | Opus audit done (`docs/notes/rigor/archive/tier14d_audit.md`); its gate review's fixes in; the rest open |
| 14e | nuclei | main | On main (2026-10-16, item 110), gate-reviewed by review lane B. 9 presets. | Opus audit done (`docs/notes/rigor/archive/tier14e_audit.md`); its gate review's fixes in; the rest open |
| 15a | clocks in gravity | main | On main (2026-10-17, item 110), with 13b's A13.16 re-opened (item 112). 2 presets. | Partial Opus audit (`docs/notes/rigor/archive/tier15a_audit.md`); D1, D7, D8 done at the merge; D9 first |
| 15b | geodesics | main | On main (2026-10-17, item 110). 2 presets. | Partial Opus audit (`docs/notes/rigor/archive/tier15b_audit.md`); D5, D7, D12 done at the merge; Sprint 5 first |
| 15c | light in gravity | main | On main (2026-10-17, item 110). 2 presets. | Partial Opus audit (`docs/notes/rigor/archive/tier15c_audit.md`); D1 fixed, D3 and D14 by the foundations lane; D5, D7, D8 labelled; the rest open |
| 15d | gravitational waves | main | On main (2026-10-17, item 110). 3 presets. | Gate audit from the tool's rows (`docs/notes/rigor/archive/tier15d_audit.md`); section 3 open; Opus audit queued |
| 16a | relativistic waves | main | On main (2026-10-17, item 110). Engine, tests and 5 presets (zitterbewegung, Klein's step, its sweep, the Klein–Gordon lattice, muon zitterbewegung). | Gate audit from the tool's rows (`docs/notes/rigor/archive/tier16a_audit.md`); the registry rows, the edition and the labels done at the merge; 2.1 and 2.3 first |
| 16b | hydrogen's fine structure | main | On main (2026-10-17, item 110), gate-reviewed by lane B. 3 presets. | Gate audit (`docs/notes/rigor/archive/tier16b_audit.md`); the levels, the Lamb shift and the anomaly read from records at the merge; the rest open |
| 16c | Thomas precession and the spin–orbit coupling | main | On main (phase-a slice 11, `build/phase-a-s11`, merged after its review fixes). 2 presets (the Thomas doublet, the Wigner sweep). | No row in section 7 yet |
| 17a | a field on a lattice | main | On main (2026-10-17, item 110), gate-reviewed by lane B; the sphere–plate sum merged (`build/phase-a-s24`). 1 preset. | Gate audit (`docs/notes/rigor/archive/tier17a_audit.md`); Casimir and Lamoreaux as records; the force points of Lamoreaux 1997 open |
| 17b | quantum electrodynamics as calculators | main | On main (2026-10-17, item 110), gate-reviewed by lane B. 5 presets. | Gate audit (`docs/notes/rigor/archive/tier17b_audit.md`); the registry rows at the merge; the rest open |
| 17c | lattice Monte Carlo | main | On main (2026-10-17, item 110); the notes and two presets added after the merge (`e852dc31`); the φ⁴ and U(1) slices merged (`build/phase-a-s27`). 7 presets. | Gate audit (`docs/notes/rigor/archive/tier17c_audit.md`); the rest open |
| 17d | the standard model as calculators | main | On main (2026-10-17, item 110), gate-reviewed by lane B; 17d.2 merged 2026-10-19. 6 presets. | Gate audit (`docs/notes/rigor/archive/tier17d_audit.md`); the octet's model error (17d.3, section 8) and the rest open |
| 18a | cosmology | main | On main (2026-10-17, item 110), gate-reviewed by lane B. 7 presets. | Gate audit (`docs/notes/rigor/archive/tier18a_audit.md`); the age from the right column; the rest open |
| 18b | the first minutes | main | On main (merged 2026-10-19, item 130; `physics/cosmology/nucleosynthesis`, slice 8). Its lesson is `docs/notes/tier_notes/tier18b.md`. 0 presets. | No row in section 7 yet |
| 18c | recombination | main | On main (merged 2026-10-19, item 130; slice 9). 2 presets. | No row in section 7 yet |
| 18d | the growth of structure | main | On main (slice 15, `build/phase-a-s15`). 2 presets (the growth base, the Jeans decoupling). | No row in section 7 yet |
| 19 | stars | main | On main (2026-10-17, item 110), gate-reviewed by lane B. 3 presets. | Gate audit (`docs/notes/rigor/archive/tier19_audit.md`); the records and labels at the merge; the rest open |

Phase R and Phase B (`docs/project/plans/tier15_onward.md`) are not begun. The advanced simulations of Phase B are listed there (owner note 133).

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
  `docs/lab/guide/tier5_earth.html` shows for which flights it is within the run's tolerance.
- The laws. Energy, momentum and angular momentum are checked at every step against their totals when the
  present stretch began (the start, or the last change of environment or edit by hand). A law the environment
  promises and the run breaks is BROKEN, in red. A watched law (Run menu or the Environment panel) pops up a warning
  for a setting that does not promise it, and pauses a run at the step that breaks it (A5.16, A5.22).
- Refusals name their assumption. A refused call or a failed check names the assumption cited where it was
  raised, and the Assumptions panel flags it with the moment (A0.39, `readings.assumptions_behind`).

- The rigour sweep's standard (item 74, `docs/project/plans/rigor_sweep.md` section 1). Every number is a proven enclosure
  or a labelled estimate that says why it is one and how large it can be; every mathematical object the theory uses is
  a type and every operation a named function used everywhere it applies (the vector since Tier 1; complex discs,
  operators, the Fourier transform, groups and grid fields next, `mathematics_advanced.md`); every physical law a named
  function; every tolerance derived on its line; every measured figure read from a dataset record. The owner's
  decisions on the `Quantity` itself are items 75 to 77: it stores its value and both proven ends, comparisons decide
  by the ranges (true, false, or refused under A0.11), and ranges are written by the GUM's digits.
- A theory's own error. A truncated theory (leading order, tree level, a cut series, a fitted model) carries its model
  error, the first omitted term or a sourced estimate of it, beside its numerical range, and comparisons with data
  combine it with the measured σ: within 3σ agree, beyond 5σ disagree (`docs/guides/data.md`, item 72, A0.40).
- Bends. An alternate universe bends one named assumption (`simulation/bends.py`, `docs/notes/UNIVERSES.md`): restitution
  above 1, negative mass, inverse-cube gravity, a space of four axes, collisions that break momentum. The check on the
  assumption's line changes with the bend; nothing still enforces the old rule silently.
- Grids and seeds, from Tier 9 on. Waves, fields and flows on grids (Tier 9's string, 11c's Yee grid, 13a's flows,
  14a's wave function) state their truncation and, for an explicit scheme, its stability limit (the Courant number); random outcomes (Tier
  12's gases, 14c's measurements) come from a recorded seed, so a run repeats bit for bit.

## 6. How the user works, and what they expect

These are the owner's standing directives, gathered since the sessions that built Tiers 0–7 and extended at every
session since (CLAUDE.md lists them all, with the latest decisions in `docs/project/plans/owner_notes_*.md`). They hold for
every tier of the scope, 0 to 19 and the phases after it.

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
  measure of progress. A change is tested within its own scope only; no full suite runs until the owner says the
  project is where they like it (2026-12-02, note 167).
- Explanations. Each tier has notes (a lesson), a granular walkthrough committed with the tier, explainers for
  every preset with numbers read from runs, and a guide page for its hardest parts. Write in the style of
  `docs/guides/project-style.md`.
- Assets are local files. HTML pages and other assets are saved in the repo (`docs/lab/guide/`, built by a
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
- An explainer of a tier not yet cut over ends with "Build it yourself", the preset's build function exactly; a test checks
  it builds the same scene. A cut-over tier's explainer has no such section: the Guide and the lab pages show the preset's
  program under "The program" before Sources (`viz/program_section.py`).
- A preset that changes needs its explainer, its tier's notes (Measured tables) and its walkthrough regenerated:
  `python tools/run_preset.py KEY --at …` prints what the sandbox shows.

## 8. Open work and known issues

The order of all the work left and the way it runs are in `docs/project/plans/roadmap.md` (sections 2 and 2a); this section
holds the live state.

Resumed 2026-11-22 (owner note 141): the book first, rewritten from Chapter 1 in reading order to the world-book
standard, one agent at a time in a round robin led by the book. Chapter 1's first sprint is running
(`book/ch01-world`). The three-engine split is on `main` (f97c519c, 2026-11-22): its whole suite showed the known failures and two
Tier 13a checks that fail on `main` as well, and compare_runs found 0 differences over 558 presets. The scene
language's sprint 3 takes the next non-book slot.

The scoreboard, each figure read from the repository or a run and brought up to date at every stop:

| Measure | Value | Date | Read from |
| --- | --- | --- | --- |
| Tiers through the tier pass (families, gate, clarity) | 0 of 38; Tier 13a's families merged (65394c44), its gate and clarity next | 2026-11-15 | `roadmap.md` section 2, lane A |
| Presets | 558 | 2026-11-29 | `simulation.presets.ALL` |
| Sandbox frame time (target 16.7 ms) | median 58.8 ms; 159 of 540 presets within 16.7 ms; worst ISING_CRITICAL_SLOWING_DOWN 163 s a frame (a shared machine: upper bounds, good to about 2x) | 2026-11-15 | `docs/lab/performance.md` |
| Presets the scene language says whole | 186 of 558 (288 partly, 4 does not compile, 21 writer fails) | 2026-11-29 | `docs/lab/language_coverage.md`, by `tools/language_coverage.py` |
| Failing tests known | 9 files not passing, of 441 run | 2026-10-25 | the list below |
| The suite | 441 files, 13.2 CPU hours | 2026-10-25 | `logs/night_20261025_135246/` |
| Docstrings past six lines | 507 | 2026-11-29 | `tools/worklist.py --json` |
| The book | 2 chapter maps on main, rewritten in the owner's order, of 46 chapters and 7 interludes | 2026-11-29 | `git ls-files docs/book/maps` (the chapter maps) |
| Films | 5 made, of 12 flagships and one or more a tier | 2026-10-19 | `docs/project/plans/films.md` |
| Lab ledger | 10 met, 32 partly, 12 unmet of 54 notes | 2026-11-14 | `docs/lab/FEEDBACK.md` |
| Bare `math` calls | 658 plain floats, 51 inside a proven bound | 2026-11-29 | `tools/worklist.py --json` |
| Explainers missing a template section | 74 | 2026-11-29 | `tools/worklist.py --json` |
| Presets with no moment line | 108 | 2026-11-29 | `tools/worklist.py --json` |
| Presets with a literal 9.8 or 9.81 | 8 | 2026-11-29 | `tools/worklist.py --json` |
| Presets not linked from their lesson | 11 | 2026-11-29 | `tools/worklist.py --json` |
| Lesson passages with no figure (heuristic) | 823 | 2026-11-29 | `tools/worklist.py --json` |
| Rigour backlog items naming a tier | 16 | 2026-11-29 | `tools/worklist.py --json` |

Known failing tests at the squash (the whole suite run 2026-10-25 on `dfa2d0ff` by `tools/night_suite.py`, 441 files,
13.2 CPU hours; every file finished or was killed; `logs/night_20261025_135246/summary.md` has the record):

- `tests/test_lessons.py`: 38 of 1,603 fail. 16 Phase A presets have no link from their tier's lesson
  (ALPHA_S_RUNNING, the CYLINDER_DRAG family and CYLINDER_BLOCKAGE_EIGHTH, FIRST_ROW_UNITARITY, GW150914_TRACK, the
  three HIGGS presets, OCTET_GMO_RESIDUAL, PHI4_CORRELATION_LENGTH, PHI4_CRITICAL_COUPLING, TUNNELLING_THROUGH_A_BARRIER,
  WAVE_PACKET_SPREADS): the lessons need the links and their text. 22 lesson links fail "loads that very scene"
  (BLACK_HOLE_ORBITS, MERCURY_PERIHELION, SUN_BENDS_LIGHT, SHAPIRO_DELAY_CASSINI, the four EXPANDING presets,
  STACK_WITHOUT_MEMORY, UNIFORM_CIRCLE, MOON_CENTRIPETAL and its Newton twin, NEWTONS_POLYGON, PROJECTILE_DECOMPOSED,
  CAR_THROUGH_A_BEND, S_BEND, CYCLOID_CUSP, MIRROR_HELIX, LEFT_HANDED_WORLD, RIGHT_HAND_WHEEL, WHEEL_SPUN_UP,
  HALPHA_ALLOWED_COMPONENTS): the check counts objects, systems, gases, strings and Lagrangian systems only, so a scene
  held in a newer kind of system reads as empty; verify before changing the check or the presets.
- `tests/test_viz_sandbox.py`: was killed at 8.3 GB after 120 of 567 tests and 3.4 hours. Fixed 2026-11-29: the
  `SandboxWindow`s of a test are closed, deleted and collected when it ends (`tests/conftest.py`); the memory stays
  between 223 and 290 MB over the first 40 tests, where it rose from 210 to 744 MB over 19.
- `tests/test_viz_plane.py` (3), `tests/test_viz_vector_views.py` (2), `tests/test_viz_energy.py` (1),
  `tests/test_viz_momentum_and_gravitation.py` (1, time radius 2.2e-19 against 1.1e-19), `tests/test_simulation_surface.py`
  (1, radius 0.00216 against 0.0029), `tests/test_tier2_presets.py` (1, launched masses 4.6e-15 against 1e-15): stale
  tolerances and display checks.
- First reached by the default run of 2026-11-29 (the night run died before them or predates them): `tests/test_viz_sandbox.py`
  (`test_a_broken_error_bound_stops_play_and_is_reported`, `test_a_later_tiers_page_and_overlay_join_the_sandbox`; both fail on
  `main`'s conftest too), `tests/test_tier13a_cylinder_presets.py` (1), `tests/test_tier13a_flow_presets.py` (1),
  `tests/test_tier17c_phi4_runs.py` (1, the saved record against the code's hash): to look at.
- `tests/test_suite_shards.py`: passes since 2026-11-29 (it reads the night's runner and the two tables of what goes to
  the night); the CI workflow change is written in `docs/project/plans/ci_workflow_change.md`, for the owner, since the
  push token cannot write the workflow file (no `workflow` scope).

The suite's time (owner, 2026-10-24: a suite of this length is unsustainable). The whole suite was 441 files and 13.2
CPU hours; 377 files ran under a minute and ten files held 9.5 hours. Since 2026-11-29 it is two sets
(`tools/README.md`, "The suite by day and by night"):

- the default suite, `tools/test.sh --parallel 8 -m "not slow"`: 4,798 of the 6,583 tests in 444 files, 5,237 CPU
  seconds (87 minutes) against 13.2 hours. Measured 2026-11-29 on 8 processes: 26.8 minutes of wall with the machine shared
  with other agents (load 40 to 60); the CPU total over 8 cores is 11 minutes, and the longest shard took 832 s of CPU, so
  about 14 minutes on 8 free cores;
- the nightly set, `tools/night_suite.py -m slow`, detached: the rest, every test once (the lessons' previews and link
  clicks outside a sample of one in twelve, the saved runs' re-runs, the Tier 14a sweeps, the sandbox's presets outside
  a sample of one in twenty, and the longest checks), which `tests/conftest.py` marks by two tables (`NIGHTLY_SAMPLE`,
  by CRC-32 of the node id, so the sample does not change; `NIGHTLY_TESTS`, whole functions).

`tools/test_durations.json` is the default suite's per-file CPU seconds (`--record -m "not slow"`) and
`tools/night_durations.json` the whole run of 2026-10-25 (`logs/night_20261025_135246/durations.json`).

Standing facts about the code:

- Registries split per tier (2026-10-16, `infra/registry-split`, owner item 111): each tier's assumptions are its own module (`physics/assumptions/tier<N>.py` since Phase R stage 1, `simulation/tier_assumptions/tier<N>.py`), found by `simulation/registry.py`; datasets are found by module. A new tier adds its own files only.

Runs are cached by code hash (`simulation/run_cache.py`, `.cache/runs/`, `RUN_CACHE=0` to turn off, `RUN_CACHE=verify` to compare bit for bit); `tests/test_simulation_presets.py` and `tools/run_preset.py` read through it.

Read first, in order: the banner at the top of this file; `docs/project/plans/rigor_sweep.md`; `docs/project/plans/mathematics_advanced.md`; `docs/project/plans/owner_notes_2026-10-11.md`, items 126 to 133 (the latest decisions, with items 58 to 74 before them); `docs/guides/data.md` (the uncertainty convention and "A model's own error"); `.claude/skills/delegation/SKILL.md`; then `docs/project/plans/status.md`, `docs/project/plans/archive/consolidation.md` (the two speeds, item 111), `docs/project/plans/archive/phase_a_rest.md` and `docs/project/plans/tier15_onward.md`.

The work that stands, in the order it is to be taken up. Done items are cut from this list; each was checked against the history of `main` and the files named.

1. The sunset (owner note 126, `docs/project/plans/owner_notes_2026-10-11.md`). Its steps: (a) tag `main`'s tip as `archive/main-full-history`, a tag never deleted (the tag does not exist yet); (b) squash `main` into one root commit holding its tree. That rewrites `main`, so it goes to `main` only with the owner's explicit go, after the review queues drain; (c) build `history/tiered` from the archive, one or a few commits per tier in tier order, each tier's capability, assumptions, presets and notes together, with no Co-Authored-By line in any message; its final tree must equal the squashed `main`'s, checked with `git diff`. Going on past step (b) waits on the owner's approval.
2. Phase R, stage 1 (`docs/project/plans/tier15_onward.md`, Phase R; owner note 126): the three engines, done before the sunset by owner item 135: `phase-r/split` merged on 2026-11-15 (`docs/project/plans/architecture.md` section 11), checked by `tools/compare_runs.py`, every preset's readings equal bit for bit. Stage 2 (the merges of section 6) is next of this item. Stage 1 came before stage 4 (the numerical backend; numpy is allowed there).
3. The rigour sweep from behind (`docs/project/plans/rigor_sweep.md`), on short branches cut from the squashed `main`, each fix sprint on its own branch and merged in tier order. The backlog of section 8 of that file, as it stands:
   - The switch between a plane and space (owner note 128): every preset family switched both ways (A1.14), its readings and views checked, and the 3D view judged against the 2D one.
   - `tests/test_viz_sandbox.py::test_the_ball_drop_built_by_hand_lands_exactly_as_the_presets_does` fails on main as recorded on 2026-10-19 (BALL_DROP now falls along y); not rechecked since.
   - `tests/test_tier11d_bench_presets.py::test_a_charge_at_eight_tenths_c_in_n_2_leaves_a_cone_and_at_four_tenths_none` fails as recorded on 2026-10-19; not rechecked since.
   - The 14a tests take 76 minutes; a case for the restructuring's numerical backend, measured first.
   - Every tier's audit gains the question of `docs/project/plans/discrete_to_continuous.md` section 2 (owner item 86): on main only A0.2 (Tier 0) is enforced; the table's other twelve passages are open.
   - Tier 14d.2: the box's sum over states taken as an integral has no named criterion or model error; the trap's finite-size shift is the model to follow.
   - Explainers whose "At t =" lines fail the phrasing check: NEWTONS_DROPS, NEWTONS_BLADDERS, SKYDIVER; and a Tier 0 explainer's "At t = 3.001 s" against a run that notices the return at 2.995 s.
   - Two tests call `math.fma`, which Python 3.13 has and the project's 3.11 lacks: guard them or replace the call.
   - Tier 14b.4 (helium): the 1.516 eV gap is carried as the model's own error, which `docs/guides/data.md` excludes; replace it with a sourced estimate of the correlation energy and judge the gap against that.
   - Tier 14a.3: the run's tunnelling transmission sits 5.5e-9 below the lattice's exact 0.1958371269; a run to 3 t_s would test the inside weight as the likely cause.
   - A body on an orbit in the relativistic Scene (15a.2's GPS satellite): the declared range grows from 9.3 m at 60 s to 1e6 m after 25 steps; the orbit needs Lohner's enclosure (`docs/notes/rigor/archive/tier5_lohner_audit.md`) before a day-long run can carry its range.
   - Tier 17d.3: the octet's model error takes Λ_χ = 1.2 GeV as a labelled estimate with no source read; read a source for the chiral scale, or derive the error from the octet's own SU(3)-breaking parameter.
   - Tier 17a: the record `CASIMIR` holds no force points from Lamoreaux 1997; read the paper's figure or table and enter the points with their σ and his ± convention.

   Cut as done (checked against `main`): Tier 1's sine of an interval (`1dc6df66`); the Jupiter figures of the Tier 0 thought presets, now read from the planet record (`eb52c1d1`); `tests/test_tier1_families.py` and the Tier 1 families table (`b18cb1ed`); Tier 13a.3's outflow corrector (`186d6968`); VLBI's γ, cited to Shapiro et al. 2004 (`eb52c1d1`, Chapter 27's `3f10ea88`).
3a. Phase R stage 1's follow-up (review of 2026-11-15): `tools/` imports the engines directly in 53 files (279 import
   lines, nearly all the guide's and the book's figure scripts); section 2 of `docs/project/plans/architecture.md` has
   interfaces read `simulation/` alone. Reroute them when stage 2 moves the figures to `figures/`, which the
   architecture test holds to `simulation/`; until then `docs/project/plans/architecture.md` section 11 records the exception.
4. The book lane (`docs/book/QUEUE.md`, the Opus lane of item 113): next is Chapter 32, waves of matter (G11), after G10 (Chapter 31, `ab35a853`, merged as `f5890473`); G9 (Interlude F) is on `main`. Every task carries the thread from discrete to continuous (`docs/project/plans/discrete_to_continuous.md`, section 4).
5. The lab lane (owner note 132; `docs/project/plans/archive/consolidation.md` section 3a). Its ledger, `docs/lab/FEEDBACK.md`, is on `main` (2026-11-14): 54 notes, 10 met, 32 partly, 12 unmet, with the per-tier table and the largest gaps. Then the presets and their texts reworked tier by tier from Tier 0's first preset, the lab page built by `tools/build_lab.py`.
6. The advanced simulations (owner note 133; `docs/project/plans/tier15_onward.md`, Phase B, "Advanced simulations"): wind and weather, air on bodies, water, fire, the solid Earth, soft matter, plasmas, the sky at scale, climate, and life's physics, each judged against the measurement its plan names. Each waits for the restructured engine to reach it.
7. The guides (owner note 134, `docs/guides/README.md`), work they open: (a) `tools/guard.sh`, a memory guard with
   the lock classes `suite`, `render` and `scratch`, used for the test shards, the films and agents' runs; (b) the
   long runs (the full suite in shards, the Tier 14a suite, the films) as detached scripts in `tools/` with logs in
   `logs/` and one watcher each, every script listed in `tools/README.md`; (c) the sources cited from an abstract
   alone (Fixsen 2009 in Chapter 31, Shapiro et al. 2004 in Chapter 27 and SUN_BENDS_LIGHT) read in full or marked
   "not read", and the dossiers checked for any other; (d) `.claude/skills/delegation/SKILL.md` cut to the project's
   ladder and record, the general rules left to `docs/guides/agent-delegation.md`; (e) every brief and review
   checks `research-guide.md`'s rules: sources in full, a reading log per dossier, claims with their kind, gaps
   tested against a search.

Two speeds run at once (owner item 111, `docs/project/plans/archive/consolidation.md`): the front merges and builds the scope forward; the rear runs the rigour sweep from Tier 0. Each stage is committed and pushed, and this section is brought up to date at the same stop.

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
