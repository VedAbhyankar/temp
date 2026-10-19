# Handover

> First, before anything else (2026-10-13, owner item 74). All work stops except the rigour sweep:
> `docs/plans/rigor_sweep.md`. The owner found that the advanced tiers (14a onward) used Python's `complex`, ad hoc
> matrices, private Fourier transforms and bare tolerances, below the rigour every earlier tier keeps, and ruled
> that rigour, accuracy, precision, error tracking, least counts and dimensional accuracy are paramount, with no
> deviation unless the owner approves it explicitly after a detailed inquiry. The sweep builds the mathematics as
> types with proofs (`docs/plans/mathematics_advanced.md`), enforces every assumption as an exception, puts every
> historical figure in a dataset record, and records all the mathematics and its proofs in the book. Only after the
> sweep's gate passes does other work resume, with one exception (2026-10-16, owner item 110): the branch tiers
> merge into `main` one at a time in tier order, each by its own merge gate (`owner_notes_2026-10-11.md`, item 110).
> That exception has run its course: by 2026-10-17 every tier from 0 to 19 is on `main`, and the front builds the rest
> of Phase A (`docs/plans/phase_a_rest.md`) while the rear sweeps from Tier 0 (item 111).

Written on 2026-10-06 for the Claude session that takes this project over, in the cloud or elsewhere, and for the
project's owner. Read `CLAUDE.md` first (the operating rules, loaded into every session), then this file, then the
spec, `Physics Engine From Scratch — Tiered Build Specification.md`. The spec is the source of truth for each tier's
scope.

## 1. What the project is

A physics engine built from scratch in Python, one tier at a time. Each tier is forced by a scenario the tier before
could not handle, starts with a failing test, and ends when its scenarios pass. There are three layers:

- `engine/`: the physics, standard library only (`math`), one package per tier. On `main`: `tier0_kinematics_scalar`
  to `tier13b_relativity` (Tiers 0 to 12, 13a and 13b), and beyond the specification `tier14a_waves_of_matter` to
  `tier14e_nuclei`, `tier15a_clocks_in_gravity` to `tier15d_waves`, `tier16a_relativistic`, `tier16b_fine_structure`,
  `tier17a_fields` to `tier17d_standard_model`, `tier18a_cosmology` and `tier19_stars`, merged on 2026-10-16 and 17
  (section 4). A tier never imports a later tier.
- `simulation/`: the `Scene` (bodies on one clock, the calculator that checks every step, watches and events, the
  environment's fields, the laws checked), `readings` (everything the sandbox shows, as plain data), the presets
  with their explainers, and the assumption registries.
- `viz/`: the PySide6 sandbox (`python -m viz`) and the lessons app (`python -m viz.lessons`). It draws what
  `simulation.readings` gives it and computes no physics; it imports nothing from `engine/` (a rule the architecture test checks).

Every number is a `Quantity`: a binary64 midpoint with a radius that provably holds the exact value, every rounding
counted, and a dimension checked on every operation. Every numerical method declares its truncation. A body's
simulated range must overlap its calculator's range at every step, or the step fails with a `ValidationError`.
Every assumption is stated in a registry, enforced by code that cites its id, and checked by a test.

The scope runs past the specification's Tier 13b (`docs/plans/tier15_onward.md`): Phase A carries the initial design
(pure Python, proven ranges) through Tiers 13a, 14a to 14e (quantum mechanics), 15a to 15d (general relativity), 16
(relativistic quantum mechanics), 17 (quantum fields), 18 (cosmology) and 19 (stars); Phase R restructures the engine
when scenarios are blocked by speed (a numerical backend, numpy allowed there, beside the reference engine); Phase B
is what only the restructured engine reaches. Beside the tiers run the book (`docs/book/`), the history of physics as
a road-tree (`docs/plans/history_roadtree.md`) and the worlds (`docs/plans/worlds.md`). Everything above holds for
every tier of that scope, and the rigour sweep (`docs/plans/rigor_sweep.md`) is checking that it does, tier by tier.

## 2. Where things are

| Path | What it holds |
|---|---|
| `CLAUDE.md` | The operating rules and the user's standing directives. |
| `HANDOVER.md` | This file. |
| `README.md` | What the project is, how to run it, each tier's status. |
| `Physics Engine From Scratch — Tiered Build Specification.md` | The spec: every tier's scope, math, forbidden items, acceptance scenarios, literature. |
| `docs/tier_notes/tierN.md` | Each tier's lesson (on main for every tier from 0 to 13b but 11b; on each branch for 14a to 19): scope, mathematics with derivations, physics, simulation, every scenario and its preset, assumptions, measured results, what was left out, departures from the spec, the trigger to leave, literature, re-openings. |
| `docs/walkthrough/tierN.md` | Each tier walked through in the sandbox, moment by moment, quoting what the sandbox prints. |
| `docs/book/` | The book: each tier's notes built into a chapter (`tools/build_book.py`), with numbered equations in MathML, figures drawn from the engine (`tools/book_figures/tierN.py`), applets on the port of the arithmetic (`docs/book/applets/tierN.js`) and a card for every preset. Start at `docs/book/index.html`; `docs/book/README.md` says how to write a chapter. |
| `docs/guide/` | The guides: HTML pages built from the engine (`tools/build_guide.py`), one for dimensions and error ranges and one for each tier's hardest parts. Start at `docs/guide/index.html`. |
| `docs/plans/README.md` | The index of the plans and the owner's notes (`owner_notes_2026-10-11.md` is the latest), each file with its state: live, record or archived. |
| `docs/ASSUMPTIONS.md` | How assumptions are named (`A<tier>.<n>`, append-only), and the index of the tiers; the table of each tier is in `docs/assumptions/tier<N>.md`, written by `tools/assumptions_table.py`. |
| `docs/STYLE.md` | The word style and voice, enforced by `tools/style.py scan`. |
| `simulation/presets/tierN.py` | The presets, each built by the Scene's public calls alone; `explainers/<KEY>.md` is each one's explainer. |
| `tests/` | One test module per tier and layer, scenario-named, plus the registry, architecture, style, guide and notes checks. |
| `tools/` | The working scripts, each described in `tools/README.md`. |
| `docs/plans/rigor_sweep.md` | The rigour sweep: the standard as checkable rules, the order of the fixes, the gate, and (section 7) the coverage of every tier from 0 to 19, layer by layer. |
| `docs/RIGOR_AUDIT.md` | The audit tool's report (`tools/rigor_audit.py scan`; `--all-refs` scans main and every open branch): one row per finding, by rule R1 to R6, counted by package. |
| `docs/rigor/` | The Opus audits, each with its findings and ordered fix sprints: Tier 0's `Quantity`, the elementary functions in every tier, Tier 1, Tier 5's calculus, Tier 5's Lohner enclosures; the inventory of every mathematical operation (`operators_inventory.md`). |
| `docs/plans/mathematics_advanced.md` | The mathematics the advanced tiers need, built as types with proofs: complex discs, linear algebra and operators, the Fourier transform, groups, fields on grids, gauge links. |
| `docs/DATA.md`, `simulation/datasets/` | The uncertainty convention (3σ agree, 5σ disagree; a model's own error) and the dataset records every measured figure is read from, each with its source, least count and convention. |
| `docs/plans/tier15_onward.md`, `status.md` | Phase A (Tiers 13a to 19), Phase R and Phase B; the status of every tier, at the level of capabilities. |
| `docs/plans/history_roadtree.md`, `worlds.md` | The history of physics as a road-tree of paradigms; worlds as the form of a preset. |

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

Every tier, as of 2026-10-17: all on `main`, 468 presets. Presets are counted from `simulation.presets.ALL` on `main`. Every tier's code is under the
rigour sweep: no tier is closed against the sweep's gate yet, and the column "Sweep" says where each stands (the
detail is `docs/plans/rigor_sweep.md`, section 7). `docs/plans/status.md` gives each tier's capabilities and data.

| Tier | Subject | Where | State | Sweep |
|---|---|---|---|---|
| 0 | Scalar kinematics; quantities with dimensions and proven ranges | main | Closed, re-opened for scheduled changes that add (item 58). 22 presets. | Opus audit done (F1 to F12); F1, F3 in review, F2 in build |
| 1 | Vectors, angles with proven series ranges, the metric, curvilinear motion, handedness | main | Closed; re-opened for the dot and cross products, the metric, vector notation, angles reduced by whole turns. 34 presets. | Opus audit done (sprints 1 to 12); 5, 7, 10 merged; 8 in build |
| 2 | Newtonian dynamics, forces and mass, with alternate universes | main | Closed. 26 presets. | Opus audit in progress (with 3 and 4) |
| 3 | Work and energy | main | Closed. 22 presets. | Opus audit in progress (with 2 and 4) |
| 4 | Momentum, collisions, rockets, Descartes's rules | main | Closed. 33 presets. | Opus audit in progress (with 2 and 3) |
| 5 | Gravitation, integrators, potentials, the environment, the Earth's pull, Newton's predictions | main | Closed; re-opened for the environment, dual-number calculus, the World's error, capture into orbit. 64 presets. | Opus audits done (calculus S1 to S15, Lohner L1s to L8s); S2 merged, S13 in build |
| 6 | Rotation and rigid bodies, turning frames, three-axis rotation | main | Closed. 17 presets. | tool findings only; Opus audit queued |
| 7 | Collision detection and impulse-based resolution | main | Closed. 22 presets. | tool findings only; Opus audit queued |
| 8 | Constraints, contact, friction, rolling, the pulley | main | Complete. 23 presets. | tool findings only; Opus audit queued |
| 9 | Oscillation and waves: springs, chains, the wave equation, drag | main | Built, lesson on main. 25 presets. | functions audit S5 open; Opus audit queued |
| 10 | Analytical mechanics: Lagrange, Hamilton, Noether, chaos | main | Built, lesson on main. 11 presets. | functions audit S4 in build; Opus audit queued |
| 11a | Charge, electrostatics, the Lorentz force | main | Built, lesson on main. 23 presets. | functions audit S1 merged; Opus audit queued |
| 11b | Induction | main | Engine, measured data and six presets (2026-10-18: the ring, Faraday's ring, the copper pipe and its stacks, the bar on rails, Lenz reversed); no lesson. | tool findings only; Opus audit queued |
| 11c | Fields that move: Maxwell's equations on a Yee grid, retarded fields | main | Built, lesson on main. 13 presets. | functions audit S3 merged; Opus audit queued |
| 11d | Optics: rays as a limit of waves, interference, diffraction | main | Built, lesson on main. 23 presets. | functions audit S18 to S19 later; Opus audit queued |
| 12 | Statistical mechanics and thermodynamics | main | Built, lesson on main. 52 presets. | functions audit S13 later; Opus audit queued (the largest tool count, 351) |
| 13a | Continuum mechanics: diffusion, advection, projection, the cavity | main | Slices 13a.0 to 13a.2.2 and the flows as Scene systems on main (merged 2026-10-16, item 110). 4 presets. | Opus audit done (`docs/rigor/tier13a_audit.md`); its sprints and the merged branch's B1 to B4 open |
| 13b | Special relativity | main | Built, lesson on main. 17 presets. | functions audit S6 open; Opus audit queued |
| 14a | Waves of matter: de Broglie, Davisson and Germer, Crank–Nicolson, tunnelling, the double slit | main | On main 2026-10-16 (item 110), with its tunnelling. Runs in `simulation/wave_runs.py`; 0 Scene presets. Preset family: preset family of five (FREE_PACKET_SPREADS, DAVISSON_GERMER_1927, ELECTRON_IN_A_BOX, BASEBALL_WAVELENGTH, PROTON_MASS_ELECTRON) on `build/tier14a-family`, awaiting review. | Opus audit done (`docs/rigor/tier14a_audit.md`, D1 to D20); the records and the estimate labels done at the merge, the rest open |
| 14b | The atom: the radial equation by Numerov, the levels, the Balmer lines against NIST | main | On main 2026-10-16 (item 110). 0 Scene presets. Preset family: preset family of five (BALMER_LINES, BALMER_1885, HYDROGEN_LEVELS_IN_N, MERCURY_1S, MUONIC_HYDROGEN) on `build/tier14a-family`, awaiting review. | Opus audit done (`docs/rigor/tier14b_audit.md`, D1 to D15); D1, D2's label, D3, D6's lines and D7's label done at the merge, the rest open |
| 14c | Spin and entanglement: Stern and Gerlach, spinors, the singlet, Bell's inequality | main | On main 2026-10-16 (item 110). 2 presets. | Opus audit done (`docs/rigor/tier14c_audit.md`, D1 to D18); D6, D3/D11/D13's labels, D12's label and the registry rows done at the merge, the rest open |
| 14d | Quantum statistics: Planck against Rayleigh–Jeans, FIRAS, the Fermi gas, white dwarfs | main | On main 2026-10-16 (item 110), gate-reviewed by review lane B. 2 presets. | Opus audit done (`docs/rigor/tier14d_audit.md`); its gate review's fixes in, the rest open |
| 14e | Nuclei: binding from AME 2020, Weizsäcker's formula, Gamow's alpha decay against NUBASE 2020 | main | On main 2026-10-16 (item 110), gate-reviewed by review lane B. 2 presets. | Opus audit done (`docs/rigor/tier14e_audit.md`); its gate review's fixes in, the rest open |
| 15a | Clocks in gravity: the weak field, Pound and Rebka, GPS | main | On main 2026-10-17 (item 110), with 13b's A13.16 re-opened (item 112). 2 presets. | partial Opus audit (`docs/rigor/tier15a_audit.md`); D1, D7's label and D8's wording done at the merge, the rest open |
| 15b | Geodesics: Mercury's perihelion, black-hole orbits, the plunge | main | On main 2026-10-17 (item 110). 2 presets. | partial Opus audit (`docs/rigor/tier15b_audit.md`); D5's label, D7's label and D12's records done at the merge, the rest open |
| 15c | Light: the Sun's deflection against 1919 and VLBI, the Shapiro delay against Cassini | main | On main 2026-10-17 (item 110). 2 presets. | partial Opus audit (`docs/rigor/tier15c_audit.md`); D1 fixed, D3 and the registry by the foundations lane, D5, D7, D8 labelled at the merge, the rest open |
| 15d | Gravitational waves: the Hulse–Taylor decay, GW150914's chirp | main | On main 2026-10-17 (item 110). 2 presets. | gate audit from the tool's rows (`docs/rigor/tier15d_audit.md`); the figures moved into the record at the merge; Opus audit queued |
| 16a | Klein–Gordon and Dirac: the relativistic dispersion, zitterbewegung, Klein's step | main | On main 2026-10-17 (item 110). Engine and tests; 0 presets. Preset family: preset family of five (ZITTERBEWEGUNG, KLEIN_STEP_1929, KLEIN_STEP_SWEEP, KLEIN_GORDON_LATTICE, MUON_ZITTERBEWEGUNG) on `build/tier14a-family`, awaiting review. | gate audit from the tool's rows (`docs/rigor/tier16a_audit.md`); the registry rows, the edition and the labels done at the merge; Opus audit queued |
| 16b | Hydrogen's fine structure: Dirac's levels, the anomaly, the Lamb shift as residual | main | On main 2026-10-17 (item 110), gate-reviewed by lane B. 3 presets. | gate audit (`docs/rigor/tier16b_audit.md`); the levels, the Lamb shift and the anomaly read from records at the merge, the rest open |
| 17a | A field on a lattice: the vacuum energy and the Casimir term | main | On main 2026-10-17 (item 110), gate-reviewed by lane B. 1 preset. | gate audit (`docs/rigor/tier17a_audit.md`); Casimir and Lamoreaux as records; the rest open |
| 17b | QED as calculators: the electron's anomaly, Klein–Nishina | main | On main 2026-10-17 (item 110), gate-reviewed by lane B. Engine and tests; 0 presets. Preset family: preset family of five (ELECTRON_ANOMALY, KUSCH_FOLEY_1948, KLEIN_NISHINA_SWEEP, THOMSON_BREAKDOWN, ALPHA_TEN_TIMES) on `build/tier14a-family`, awaiting review. | gate audit (`docs/rigor/tier17b_audit.md`); the registry rows at the merge; the rest open |
| 17c | Lattice Monte Carlo: the Ising critical point by Binder's crossing | main | On main 2026-10-17 (item 110); the notes and two presets added after the merge (e852dc31). 2 presets. | gate audit from the tool's rows (`docs/rigor/tier17c_audit.md`); the notes and presets sprint done |
| 17d | The standard model as calculators: the Z's widths, three neutrinos, the W's mass | main | On main 2026-10-17 (item 110), gate-reviewed by lane B. 3 presets. | gate audit (`docs/rigor/tier17d_audit.md`); lane B's model errors and records in; the rest open |
| 18a | Cosmology: the expansion's history | main | On main 2026-10-17 (item 110), gate-reviewed by lane B. 7 presets; galaxies as bodies leave Newton's domain, their model error shown. | gate audit (`docs/rigor/tier18a_audit.md`); Planck's age from the right column; the rest open |
| 19 | Stars: the Sun as a polytrope, Eddington's limit, Saha's Balmer peak | main | On main 2026-10-17 (item 110), gate-reviewed by lane B. 3 presets. | gate audit (`docs/rigor/tier19_audit.md`); Pecaut and Mamajek archived and read as a record, the Sun's figures as records; the rest open |

Phase R and Phase B (`docs/plans/tier15_onward.md`) are not begun.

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

- The rigour sweep's standard (item 74, `docs/plans/rigor_sweep.md` section 1). Every number is a proven enclosure
  or a labelled estimate that says why it is one and how large it can be; every mathematical object the theory uses is
  a type and every operation a named function used everywhere it applies (the vector since Tier 1; complex discs,
  operators, the Fourier transform, groups and grid fields next, `mathematics_advanced.md`); every physical law a named
  function; every tolerance derived on its line; every measured figure read from a dataset record. The owner's
  decisions on the `Quantity` itself are items 75 to 77: it stores its value and both proven ends, comparisons decide
  by the ranges (true, false, or refused under A0.11), and ranges are written by the GUM's digits.
- A theory's own error. A truncated theory (leading order, tree level, a cut series, a fitted model) carries its model
  error, the first omitted term or a sourced estimate of it, beside its numerical range, and comparisons with data
  combine it with the measured σ: within 3σ agree, beyond 5σ disagree (`docs/DATA.md`, item 72, A0.40).
- Bends. An alternate universe bends one named assumption (`simulation/bends.py`, `docs/UNIVERSES.md`): restitution
  above 1, negative mass, inverse-cube gravity, a space of four axes, collisions that break momentum. The check on the
  assumption's line changes with the bend; nothing still enforces the old rule silently.
- Grids and seeds, from Tier 9 on. Waves, fields and flows on grids (Tier 9's string, 11c's Yee grid, 13a's flows,
  14a's wave function) state their truncation and, for an explicit scheme, its stability limit (the Courant number); random outcomes (Tier
  12's gases, 14c's measurements) come from a recorded seed, so a run repeats bit for bit.

## 6. How the user works, and what they expect

These are the owner's standing directives, gathered since the sessions that built Tiers 0–7 and extended at every
session since (CLAUDE.md lists them all, with the latest decisions in `docs/plans/owner_notes_*.md`). They hold for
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

- Registries split per tier (2026-10-16, `infra/registry-split`, owner item 111): each tier's assumptions are its own module (`engine/tier<N>.../assumptions.py`, `simulation/tier_assumptions/tier<N>.py`), found by `simulation/registry.py`; datasets are found by module. A new tier adds its own files only.

Runs are cached by code hash (`simulation/run_cache.py`, `.cache/runs/`, `RUN_CACHE=0` to turn off, `RUN_CACHE=verify` to compare bit for bit); `tests/test_simulation_presets.py` and `tools/run_preset.py` read through it.

Status at 02:00 UTC, 2026-10-13 (coordinating session session_01VY74ta6zghaePx228pSmQu, first account, near its
weekly limit). The next session starts on another account from the prompt in `docs/plans/next_session.md`.

Read first, in order: the banner above; `docs/plans/rigor_sweep.md`; `docs/plans/mathematics_advanced.md`;
`docs/plans/owner_notes_2026-10-11.md` items 58 to 74 (the latest decisions); `docs/DATA.md` (the uncertainty
convention and "A model's own error"); `.claude/skills/delegation/SKILL.md`; then `docs/plans/status.md`,
`docs/plans/tier15_onward.md`, `docs/plans/worlds.md`, `docs/plans/history_roadtree.md`.

State of the work when it stopped:

- On `main`: every tier from 0 to 13b, Tier 13a (13a.0 to 13a.2, its last reviewed commit 5654ae0c), Tier 8 complete,
  the plans (worlds, mathematics_advanced, rigor_sweep), the unverified-sources list (`docs/sources/UNVERIFIED.md`).
- Open branches, all passed Opus review on their physics, all to be swept before they merge, in merge order:
  `wip/tier13a` (after 5654ae0c: the flow as a Scene system, its view and presets, unreviewed), `wip/tier14a`,
  `wip/tier14a-tunnel`, `wip/tier14b`, `wip/tier14c` (plus sandbox controls, unreviewed), `wip/tier14d`,
  `wip/tier14e`, `wip/tier15a`, `wip/tier15b`, `wip/tier15c`, `wip/tier15d` (slice 3, the post-Newtonian series and the
  model-error rule, was cut off: its save is `wip/saved/wip-tier15d-2dc616-1013a`), `wip/tier16a` (on 14a),
  `wip/tier16b` (on 16a and 14b), `wip/tier17a`, `wip/tier17b`, `wip/tier17c` (notes and preset cut off: save
  `wip/saved/wip-tier17c-9d8f51-1013a`), `wip/tier17d` (its review applying the model-error rule was cut off: save
  `wip/saved/wip-tier17d-3558cb-1013a`, which holds a local merge of main), `wip/tier18a` (the expanding universe's
  galaxies as bodies cut off), `wip/tier19` (on 14d), `wip/worlds-pilot-bridge` (the Millennium Bridge's walkers,
  unreviewed), `wip/history-skeleton` (155 nodes; three Opus review passes done).
- Saves of interrupted work: `wip/saved/*-1012a`, `-1012b`, `-1013a` (the list: `git branch -r | grep wip/saved`).
- The hourly auto-continue routine (trig_01UL21RxjQ8sezDQgQprFMZQ) is disabled.
- The sweep has begun in this session (2026-10-13, 02:10 UTC, until its weekly limit): `wip/rigor-audit` (the audit
  tool `tools/rigor_audit.py` and its first report `docs/RIGOR_AUDIT.md`, built by Haiku, its rules to be reviewed by
  Opus) and `wip/rigor-tier0` (Opus's audit of Tier 0's `Quantity`, `docs/rigor/tier0_quantity_audit.md`, with the
  ordered fix sprints). A new session takes both branches up from where they stand.
- The second account's coordinating session (2026-10-13). On main: the audit tool `tools/rigor_audit.py`, its rules
  reviewed by Opus (`--all-refs` scans main and 64 open branches, about 5.5 minutes); the Opus audits in `docs/rigor/`
  (Tier 0's `Quantity`, the elementary functions in every tier, Tier 1, Tier 5's calculus, Tier 5's Lohner
  enclosures), each with its ordered fix sprints; the inventory of every mathematical operation
  (`operators_inventory.md`, a locator: its bound column is what the code states, unverified); the owner's items 75
  to 77 (a Quantity stores its value and both ends; comparisons decide by the ranges; the GUM's digits); the
  coordinator's decisions recorded at the ends of the Tier 0 and functions audits. Merged fixes: Tier 1 sprints 5, 7
  and 10. In flight, each on its `wip/rigor-*` branch: Tier 0 F1 to F3, Tier 1 sprint 8, Tier 5 S13, function sprints
  S1 to S3 (S1 to S3 in Opus review), the scout list for F12. Waiting: `wip/rigor-datasets` (St Paul's under the
  half-beat bound, reviewed and corrected; merges at the data stage). Next by the audits' orders: Tier 0 F12 (the
  representation, in five stages) before F5, F11 and the unified functions (functions S9 onward); Tier 1 sprints 1 to 4
  after F12b; Tier 5 S1 to S15 and L1s to L8s as the audits order them.

- The second account's session after its limit reset (2026-10-13, afternoon). The six agents the limit stopped were
  saved first (`wip/saved/wip-rigor-{t0-f1,t0-f2,t5-s13,t1-s8,fn-s3,fn-s4}-<id>-1013b`), their saves pushed to their
  branches and their worktrees removed, then resumed: the Opus reviews of Tier 0 F1 then F3 and of functions S3; the
  Haiku builds of Tier 0 F2, Tier 1 sprint 8 and functions S4; Tier 5 S13 built and in Opus review; S3 passed and merged
  (3570c9fc); the Opus audit of Tiers 2 to 4 begun (`wip/rigor-tier2-4`). The operators
  inventory (`wip/rigor-operators`, reviewed) merged. The top-level documents brought to the whole scope: this file's
  sections 1, 2, 4 and 5, CLAUDE.md's "Start here", and README.md (`wip/docs-readme-scope`, a Haiku worker). The
  sweep's coverage of every tier from 0 to 19, layer by layer, is `docs/plans/rigor_sweep.md` section 7: an Opus audit
  for every tier not yet audited (2, 3, 4, 6 to 13b, then 14a to 19), queued in tier order into free slots.

- The same session, 2026-10-13 evening to 2026-10-14. Merged after Opus review: Tier 0 F1, F2, F3; Tier 1 sprint 8;
  Tier 5 S13; functions S3, S4; the README across every tier; the audits of Tiers 2 to 4 and Tier 6
  (`docs/rigor/tier2_4_audit.md`, `tier6_audit.md`); the guide and book rebuilt for A0.7 and A0.11. The owner's
  items 78 to 87 recorded (contacts, Descartes's equal, frames and negative mass, a creative mode, Tier 6's start
  range, typed run and measured racket, the port to C++ after Phase R, discrete to continuous, Sonnet as a trial rung).
  A session limit stopped seven agents at 2026-10-14 ~02:40 IST; saved: `wip/saved/wip-rigor-t6-s1-4-5-b9859d-1014a`
  (Tier 6 sprints 1 and 4 committed, 5 half done); the audits of Tiers 7, 8, 9 had written nothing and restart; the
  reviews of `wip/rigor-t2-4-s2-6`, `wip/rigor-fn-s5` and `wip/rigor-fn-s6` restart from their branches.

- 2026-10-14 to 15. Merged after review: Tiers 2 to 4 sprints 2 to 6, Tier 6 sprints 1, 4, 5, functions S5, S6; the
  audits of Tiers 7, 8, 9; the creative mode's plan (`docs/plans/creative_mode.md`). The owner's items 88 to 90. A
  second session limit stopped seven agents on 2026-10-14 evening; saved: `wip/saved/review-f12b-893a8a-1015a` (the
  Opus review of F12b, half done), `wip/saved/wip-fix-tier2-4-tests-f56476-1015a`; resumed on 2026-10-15 with the
  audits of Tiers 10, 11a, 11b, 11c and the creative mode's C0, all restarted from nothing.

- 2026-10-15, a new session after a third limit. Every agent's work had been pushed; none was lost. Merged: F12b (a
  quantity holds its value and both proven ends), the Tier 2 and 4 tests and notes, and the Opus audits of Tiers 10,
  11a, 11b, 11c, 11d, 12, 13a and 13b: every tier on main now has its audit and its ordered fix sprints. The owner's
  items 91 and 92. Running: the review of Tier 11a sprint 1 (atan), F12c (products from the corners), Tier 1 sprints
  1 to 4 (a Sonnet trial), and the audits of the branches 14a, 14b, 14c, 14d. The audits' questions for the owner
  (Tiers 10 to 13b, about fifty) are being put one by one.

- 2026-10-15, evening: the owner's item 100, the sliding window (`docs/plans/window.md`). Merged since the last entry:
  F12c (products and quotients from the corners), Tier 1 sprints 1 to 4, Tier 11a sprint 1, Tier 11b sprint 2 (a
  carried magnet's field is −v × B), the audits of 14a to 14e on their branches (items 96 to 99). Round 1's window is
  Tier 0 | Tier 1 | Tiers 2 to 4, in lanes: the Tier 0 build lane (F12d built and in review on `wip/rigor-t0-f12d`,
  F4 onward stacking on it), review lane A, the Tier 1 build lane (`wip/rigor-t1-lane`: sprints 6, 11, 12, the matrix
  type), the Tiers 2 to 4 build lane (`wip/rigor-t2-4-lane`: sprints 7 to 17), the pass lane (`wip/pass-t0-4`: pass 1
  over the three groups, new sprints appended to their audits). The audits of 15a to 15c stopped at a limit (saves
  `wip/saved/wip-rigor-tier15*-1015c`) and wait for the window.

- 2026-10-15, night. Merged in the window: F12d (the root, the hull and the written text from the ends), Tier 1 sprints 6
  and 12 to 16 and P1 (the matrix, its determinant, product, Cholesky; the Moon from its record), Tiers 2 to 4 sprints 7
  and 8; the passes over Tiers 5 to 11a written into their audits (items 102 to 104 decided). A limit stopped every lane;
  saves `wip/saved/*-1015d`; each lane resumed with its context: Tier 0 (F8's port, then P15, P16, F4, F5, F10), Tier 1
  (15b, a root-free LDLᵀ for dimensioned matrices), Tiers 2 to 4 (sprint 12 on), the foundations lane (`records.py` and
  CODATA 2022 in Tier 0), review lane A (F6, F9 and the pinned figures), the spare lane (the window's failing tests).

- 2026-10-16. Merged since the last entry: the records module and CODATA 2022 in Tier 0 (with the journal citation,
  Rev. Mod. Phys. 97, 025002), Tier 1 P2, P3, 15b, 15c (the root-free LDLᵀ, the 3×3 determinant's hull), Tiers 2 to 4
  sprints 9 to 11, audit 4.4 (a contact's model error derived). Items 105 to 108 decided (Tier 12's dalton; the
  written point; the Earth's GM and its time scale, read from IERS Conventions 2010 Table 1.1; item 89's subdivision
  re-steps the motion). Two limits and a session's end stopped the lanes; saves `wip/saved/*-1015e`, `*-1016a`; all
  seven resumed with their context: Tier 0 (F5, F10), Tier 1 (P7 on), Tiers 2 to 4's contacts rebuilt by an Opus
  builder on `wip/rigor-t2-4-contacts` (item 108; the Haiku lane paused), foundations (GRS80, Tier 5's P6 to P10), the
  spare lane (the ball drop on the planet's pull), review lanes A and B.
- 2026-10-16, later. The owner's item 110: the branch tiers merge into `main` now, in tier order, each by its own merge
  gate (the branch brought up to `main`, its tests and the style gates passing, every number shown proven or labelled
  an estimate, its audit's findings open sprints on `main`, an Opus review). A merge lane works beside the window,
  starting with 13a's slices 3 onward (a trial merge: no conflicts, 68 tests pass), then 14a with its tunnelling. A
  trial merge of every branch into `main` finds two to four conflicts each, all in registry rows and generated tables
  (`docs/ASSUMPTIONS.md`, `simulation/readings.py`, `tools/assumptions_table.py`). The Opus contact builder finished
  item 108 on `wip/rigor-t2-4-contacts` (837ffa71): contacts land at the exact touch, every collision preset runs;
  it goes to review lane B.
- 2026-10-16, two speeds (item 111, `docs/plans/consolidation.md`). Front: the merge lane (Opus; 13a, then 14a on),
  the prepare lanes for 14b to 14e (`prep/tier14b` ready at 98d5484f) and 15a to 15d, review lane B (contacts, then
  preparing 16a on). Rear: the Tier 0 and Tier 1 builders and review lane A. The book stays with this session and gets its
  own Opus lane (item 113).
- 2026-10-16, merge lane. Tier 13a's branch merged by the gate of item 110: Ghia's figures moved into the record
  `GHIA_1982` (UNVERIFIED, least counts 1e-5 and 1e-4), the flows' readings, view and explainers labelled estimates;
  open on `main`: B1 to B4 and Sprint 20's reading of Table I (`docs/rigor/tier13a_audit.md`, section 6.1).
- 2026-10-16, merge lane. Tier 14a merged with its tunnelling and its audit: Davisson and Germer's figures in the
  record `DAVISSON_GERMER_1927`, Tonomura's voltage in `TONOMURA_1989` (UNVERIFIED), every run figure labelled an
  estimate (`wave_runs.ESTIMATE`), the free packet's declared error given its sums' rounding (the branch's own test
  failed at t = 0 without it); open: the audit's D1 to D20 (`docs/rigor/tier14a_audit.md`, section 8).
- 2026-10-16, merge lane. Tier 14b merged from `prep/tier14b` with its audit: Numerov's first step restored
  (order 2 to order 4, D1), the scan's interval no longer called a proof (D2) and the levels labelled estimates
  (D3), NIST's lines read from the record `BALMER_AIR` (D6), the residuals labelled (D7), the notes rerun;
  open: the audit's other findings (`docs/rigor/tier14b_audit.md`, section 8).
- 2026-10-16, merge lane. Tier 14c merged from `prep/tier14c` with its audit: 14c's assumptions joined the registry
  (they were in no table), the joint draw no longer returns an outcome of probability zero (D6), 2√2 is Tier 0's
  range labelled the ideal model (D11, D12), the spin readings and views labelled statistical estimates (D3, D13);
  open: the audit's other findings (`docs/rigor/tier14c_audit.md`, section 8).
- 2026-10-16, merge lane. Tier 14d merged from `prep/tier14d` at 47b22405, gate-reviewed by review lane B (the
  n = 3/2 radius verdict withdrawn where the expansion breaks down, figures labelled); open: the audit's other
  findings (`docs/rigor/tier14d_audit.md`, "Gate review").
- 2026-10-16, merge lane. Tier 14e merged from `prep/tier14e` at d70b60e5, gate-reviewed by review lane B (Po-210
  against the line of the other fourteen, 7.85σ; figures labelled); `NUCLEI` joined the datasets' catalogue and
  `docs/DATA.md`; open: the audit's other findings. Tiers 14a to 14e are all on `main`.
- 2026-10-16, merge lane. Tier 14c's σ gaps moved from the view into the readings (`fix/tier14c-viz-sigma`).
- 2026-10-17, merge lane. Tier 15a merged from `prep/tier15a` (96651f04) with 13b's A13.16 re-opened: its
  truncation bounds moved outward past their roundings (D1); the GPS satellite labelled a clock on a straight
  line at the orbit's speed (D7); Pound and Rebka's flat row named undecidable by its range, with Tier 13b's
  Sprint 20 opened to narrow the clocks' width; open: the audit's other findings, D9 first.
- 2026-10-17, merge lane. Tier 15b merged from `prep/tier15b` (13a4a424): Clemence's figures read from the records
  in the trigger, the invented σ of Einstein's 42.98 removed, Mercury's GM read from DE440's record (D12); the run's
  width and the plunge's error labelled estimates (D5, D7); a duplicate `NUCLEI` in the datasets' catalogue, left
  by the 14e merge, removed; open: the audit's other findings, Sprint 5 first.
- 2026-10-17, merge lane. Tier 15c merged from `prep/tier15c` (88020c64): the null orbit's angle counted by the
  step's index (D1: the summed angle's rounding was ten times the declared estimate; the run's γ − 1 falls from
  2 × 10⁻⁷ to 3 × 10⁻¹⁰), the Sun's GM and Cassini's geometry labelled (D7, D8), the declared delay error labelled
  (D5), the two records joined the catalogue; open: the audit's other findings.
- 2026-10-17, merge lane. Tier 15d merged from `prep/tier15d` (51dacc9f), its audit the tool's rows: the pulsar's
  figures, held a second time as engine constants, now read from the record `HULSE_TAYLOR`
  (`engine/tier15d_waves/hulse_taylor.py` removed); open: `docs/rigor/tier15d_audit.md`, section 3.
- 2026-10-17, merge lane. Tier 16a merged from `prep/tier16a` (95ac5a3a): its assumptions joined the registry
  (they were in no table), the electron mass's edition named CODATA 2022 at `klein_gordon.py:28` and in 14a's
  constants, the lesson's float figures labelled; open: `docs/rigor/tier16a_audit.md`, its last section.
- 2026-10-17, merge lane. Tier 16b merged from `prep/tier16b` (c15dadb9, lane B's gate review): NIST's levels and
  Lundeen and Pipkin's Lamb shift moved from the engine's constants into the record `HYDROGEN_LEVELS`, the engine's
  functions taking them from the caller; the anomaly read from Tier 0's one record (Fan 2023), shared with 17b;
  open: the audit's other findings.
- 2026-10-17, merge lane. Tier 17a merged from `prep/tier17a` (6f4401a3, lane B's gate review: Casimir 1948 and
  Lamoreaux 1997 as records, the closed forms' figures labelled); open: `docs/rigor/tier17a_audit.md`.
- 2026-10-17, merge lane. Tier 17b merged from `prep/tier17b` (4f1681a6, lane B's gate review: each order with its
  model error, the QED terms as records, a_e the one record shared with 16b); its assumption joined the registry
  (it was in no table); open: `docs/rigor/tier17b_audit.md`.
- 2026-10-17, merge lane. Tier 17c merged engine-only from `prep/tier17c` (06e04146), as 11b went to `main`: its
  engine and tests pass; it declares TIER and LAYER for the registry's discovery (main's split, 2548d8d0) and the
  discovery fixture gains A17c.1; open: the notes and presets (`docs/rigor/tier17c_audit.md`, its last section).
- 2026-10-17, merge lane. Tier 17d merged from `prep/tier17d` (c126ab0d, lane B's gate review: tree Γ_Z with the full
  model's correction as its model error, the W and Γ_ℓℓ rows without a verdict, the records in `electroweak`); open:
  the tree-level Γ_inv row still gives a verdict with no model error, and the audit's other findings.
- 2026-10-17, merge lane. Tier 18a merged from `prep/tier18a` (97564162, lane B's gate review: Planck's age read from
  the column of its H₀ and Ω_m, 13.797 ± 0.023 Gyr); Tier 2's record of the same age (GROWING_G) names its column, the
  fit with BAO, 13.787 ± 0.020; A18.1 and A18.2 in the discovery fixture; open: `docs/rigor/tier18a_audit.md`.
- 2026-10-17, merge lane. Tier 19 merged from `prep/tier19` (e212663b, lane B's gate review): every branch tier is on
  `main` (17c engine and tests only); the item 110 merge line is done. Open: each tier's audit, its section on the merge.

The other sessions of the first account, all idle (the new account cannot reach them; the owner can):

| Session | Title | State and what it holds |
| --- | --- | --- |
| session_014Z4Ea87WCGPedjh4JR8MVP | Physics engine: the book | idle since 2026-10-11 19:50 UTC; owns `docs/book/`, SPEC.md, OUTLINE.md; was waiting for the road-tree's skeleton (`wip/history-skeleton`, now 155 nodes) to restructure OUTLINE as the history of physics; its open rows are in the book row below |
| session_01Ejy1kYSwSnQj9oBX1i5Yt3 | Physics engine: speed | idle, stopped at a limit on 2026-10-11; `wip/review-sum-fma` (13dbb507) and `wip/speed-baseline`, the row below |
| session_01FJHgC4uHzZd1Ef3ni2vaCc | Physics engine: wave 2 workstreams | completed; handed its rows over, holds nothing |

The book's next work, after the sweep defines the mathematics appendices: SPEC.md and the restructured OUTLINE on the
road-tree's eras and paradigm nodes; every chapter records its mathematics in full, with proofs, however long (the
Fourier transform, the integrators' error bounds, the spectral theorem, the groups).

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
Real, historical data in every trigger. The restructuring (Phase R) when the initial design reaches its limits (items 66 and 67). Opus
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
