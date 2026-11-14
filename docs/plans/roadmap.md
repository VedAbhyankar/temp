# The roadmap: everything to be done, in order

Written 2026-11-14 by the coordinating session at the owner's order, after the squash of `main` to one commit. This is
the one plan of the work left. Each item names its source (an owner note by number, a plan file, or the record that
found it) and its state. The detailed plans it points to stay where they are; when one of them and this file differ,
this file holds the order and the other holds the detail. `HANDOVER.md` section 8 holds the live state at each stop.

## 1. The vision, in one paragraph

A physics engine built from nothing in the standard library, one concept per tier, each tier opened by a scenario
the one before cannot handle, every number a proven range or a labelled estimate (CLAUDE.md). Around it, four things
of equal standing: a first-class simulation in which every choice is a Scene call and a sandbox control and every
scenario a world with its explainer read from the run (items 69 and 132); rigour enforced on the line of every check
and judged against measurement in standard deviations (item 74, `docs/guides/data.md`); a book that tells the
history of physics as a university text with every step proved (items 59 to 65, 113, 118); and, at the end, worlds
written in a world language and measured against benchmark worlds (items 57 and 69, `worlds.md`). The road: the
specification's Tiers 0 to 13 (done), Phase A to the design's limits (done 2026-10-22), Phase R the restructuring,
Phase B what only the restructured engine reaches, a compiled port, and the advanced simulations of item 133.

## 2. The order of work (owner, 2026-11-14)

One strand at a time, one builder at a time with an Opus review after each sprint, small items done by the
coordinator inline; the scene language runs beside as a second lane (note 135). The book and the history wait;
infrastructure is taken up only where a step needs it.

| Step | Strand | Section | Ends when |
| --- | --- | --- | --- |
| 1 | Simulation depth: the lab ledger, then Tier 13a | 3 | Tier 13a's families stand and are merged |
| 1a | Phase R stage 1, the three-engine split, at the quiet point after Tier 13a (note 135) | 6 | the suite passes on the new layout |
| 1b | Simulation depth continued: Tiers 13b to 19 one at a time | 3 | every topic of Tiers 13a to 19 has its family, its explainers from runs and its lesson link, and the 2D/3D switch holds for each family |
| alongside | The scene language (note 135), a second lane in `simulation/language/`: the compiler slice by slice from `language.md` section 3, a writer that turns a preset into a program, films' shots as its camera part | 9 | every preset has its program and the benchmark worlds are written in it |
| 2 | The rigour sweep's gate, tier by tier from 0 to 19, each backlog item and failing test closed when its tier comes | 4 | every tier passes the gate of `rigor_sweep.md` section 7 |
| 3 | Renderings: the five films reviewed and improved, the flagships made, new ones listed | 5 | the twelve flagships made |
| 5 | Phase R stages 2 to 7 | 6 | the numeric backend, the algorithms, the benchmarks and the platforms stand |
| 6 | The book to the epilogue, the ledger pass, the owner's sources | 7 | QUEUE.md is struck through |
| 7 | History: the road-tree; `history/tiered` | 8 | |
| 8 | Worlds and the scene language | 9 | the benchmark worlds W1 to W8 play |
| 9 | Phase B, then Phase R stage 8 (the compiled port), then the advanced simulations | 10 | |

## 3. Simulation depth (step 1)

Source: items 69 (worlds and families), 132 (the lab lane), 128 (the 2D/3D switch), 58 (scheduled changes
superpose), the directives on controls and views in CLAUDE.md; plan `consolidation.md` section 3a and `worlds.md`.

1. The ledger `docs/lab/FEEDBACK.md`: every owner note on presets, explainers, lessons, walkthroughs, guide pages and
   the sandbox, each marked met, partly or unmet against the repository. Done 2026-11-14: 54 notes, 10 met, 32 partly,
   12 unmet; the largest gaps are the lab pages (none built), walkthroughs and guide pages missing for 23 and 25 tiers,
   explainers without their moment lines (74) or with a literal 9.8 (43), and the sandbox's colour-by-magnitude,
   height view and norm control.
2. Tiers 13a to 19, in tier order, one tier a sprint: each topic a family (base case, historical apparatus, sweep,
   coupled effect, breakdown, alternate universe), each preset a world with the proof's minimal model inside as a
   check, explainers told stage by stage with figures read from the run, the sandbox controls the preset needs, the
   lesson's link and text. The counts on 2026-10-24: 13a 12, 13b 17, 14a 7, 14b 17, 14c 4, 14d 4, 14e 9, 15a 2,
   15b 2, 15c 2, 15d 3, 16a 5, 16b 3, 16c 2, 17a 1, 17b 5, 17c 7, 17d 6, 18a 7, 18b 0, 18c 2, 18d 2, 19 3.
3. The sixteen Phase A presets no lesson links to (HANDOVER section 8, `test_lessons.py`): ALPHA_S_RUNNING, the
   CYLINDER_DRAG family and CYLINDER_BLOCKAGE_EIGHTH, FIRST_ROW_UNITARITY, GW150914_TRACK, the three HIGGS presets,
   OCTET_GMO_RESIDUAL, PHI4_CORRELATION_LENGTH, PHI4_CRITICAL_COUPLING, TUNNELLING_THROUGH_A_BARRIER,
   WAVE_PACKET_SPREADS. Linked as their tiers come up.
4. The 2D/3D switch (item 128, `rigor_sweep.md` section 8): every family switched both ways (A1.14), the solid view
   drawn well, checked per family in its sprint; the cross-tier audit of the switch itself in step 2's Tier 1 pass.
5. The controls the directives name, where a tier lacks them: vectors toggled on and off, vector and Cartesian views
   side by side, the norm a Scene choice apart from the distance, editable and draggable bodies, scheduled changes
   that superpose with their own start and end.
6. The lab page per tier, built by `tools/build_lab.py` from the runs (`consolidation.md` section 2): the walkthrough,
   the guide page and the explainers merged, no figure typed by hand; the tier notes cut to the engineering record,
   each lesson's prose moved to the book's material. Built with each tier's sprint; the script written at Tier 13a.
7. Tiers 0 to 12 get the same pass as part of step 2.

## 4. The rigour sweep (step 2)

Source: item 74; plan `rigor_sweep.md` (section 7 the gate, section 8 the backlog); `window.md`. State: every tier
audited (Opus audits for 0 to 5, 13a, 14a to 14e; gate audits for the rest), no tier passed the gate.

The pass per tier, 0 to 19 in order: the audit's open findings closed; every number a proven range or a labelled
estimate; every assumption enforced on the line of its check and in the registry; every record with its source and
least count; every model's error named; the tier's presets, explainers, lesson and lab page to the ledger of
section 3; the tier's failing tests validated (fixed where physics, a preset or a figure is wrong, a stale pin
updated, no tests added for their own sake: the owner, 2026-10-24).

The backlog, placed by tier:

| Tier | Item | Source |
| --- | --- | --- |
| 0, 1 | `test_viz_energy` (the energy tab for Tier 0 and 1 scenes), `test_viz_plane` (3: the flat and solid views, the hand-built launch at 2.888 s against 2.882 s, the relative panel), `test_viz_vector_views` (2) | the suite of 2026-10-25 |
| 1 | the 2D/3D switch audit across every family (A1.14) | item 128 |
| 1, 5, 15, 18 | 22 lesson links fail "loads that very scene": verify whether the check (objects, systems, gases, strings, Lagrangian systems) misses the newer scene kinds, then fix the check or the presets | the suite of 2026-10-25 |
| 2 | `test_tier2_presets` launched masses, 4.6e-15 against 1e-15 (broke between e99683c6 and 39051845) | the suite |
| 3 | `test_simulation_surface`, radius 0.00216 against 0.0029 | the suite |
| 5 | `test_viz_momentum_and_gravitation`, time radius 2.2e-19 against 1.1e-19 | the suite |
| 8 | `test_viz_sandbox.py` leaks memory: 8.3 GB over 120 of 567 tests; find the leak (a cap is no fix) | the suite |
| 13a | the cylinder's drag at blockage 1/32 (an hour a run): the Phase R trigger, left to Phase B | `tier15_onward.md` |
| 14a | the tunnelling residue 5.5e-9 below the lattice's exact 0.1958371269 (a run to 3 t_s tests the cause); the three 14a files' 146 minutes (disc arithmetic per step) | `rigor_sweep.md` 8 |
| 14b | helium's model error: a sourced correlation energy (Hylleraas or a modern variational value, read) in place of the residual | `rigor_sweep.md` 8 |
| 14d | the box's sum over states as an integral: its criterion and model error | item 86, `rigor_sweep.md` 8 |
| 14d, 15c | sources cited from an abstract alone (Fixsen 2009; Shapiro, Davis, Lebach and Gregory 2004, in Chapter 27 and SUN_BENDS_LIGHT): read in full or marked "not read" | `docs/guides/research-guide.md`, note 134 |
| 15a | the relativistic orbit's enclosure by Lohner's method, so a day-long run carries its range | `rigor_sweep.md` 8 |
| 17a | Lamoreaux 1997's force points with σ and his ± convention, or the plain statement that none are printed | `rigor_sweep.md` 8 |
| 17d | Λ_χ = 1.2 GeV read from a source, or the octet's error from its own SU(3) breaking | `rigor_sweep.md` 8 |
| all | the discrete-to-continuous passages: twelve of thirteen open | item 86, `discrete_to_continuous.md` |
| all | `test_suite_shards`: the slow jobs in the CI workflow (needs the owner, or a token with `workflow`) | the suite |

## 5. Renderings (step 3)

Source: the owner (2026-10-19, 2026-11-14); plan `renderings.md` (twelve flagships, one or more per tier, the
cross-tier reels), `films.md` (the pipeline). Made: Stirling's engine, the point blast, light from a pair, time run
backwards, the falling slinky (`~/Desktop/renderings/`).

1. The five films reviewed against the owner's notes (the light film smooth with field and light told apart; the
   slinky a real spring with a weight, instant transmission against the speed of sound, the time to the ground
   computed both ways) and improved where they fall short.
2. Flagships 2 and 4 to 12 made in the plan's order: Saturn's rings, the two pendulums, the copper pipe, the racket,
   black-hole orbits, the dipole's light, the chirp with its sound, other universes, Ising domains, Neptune.
3. New ideas added to `renderings.md` as they come; the per-tier list and the three reels after the flagships.

## 6. Phase R, the restructuring (steps 4 and 5)

Source: item 126 (before further mathematics), item 85 (the compiled port); plans `tier15_onward.md` (Phase R),
`architecture.md`, `platforms.md`.

1. Stage 1, the split: `mathematics/`, `physics/`, `simulation/`, with `viz/` and `tools/` as interfaces and the tier
   a module constant; the tiers' order (13a before 13b, the lettered sub-tiers) in one place the simulation may
   import, which the scene language's compiler and viz/tiers.py both read (the language review of 2026-11-15 found
   the compiler ordering tiers by integer, so 13a and 13b compare equal); imports rewritten by script; the
   architecture test kept; CLAUDE.md rule 1 amended so the
   reference engine stays in the standard library and the numeric backend may use numpy. A code move with the suite
   as its check: a day or two (the owner, 2026-11-14). On branch `phase-r`, merged when the suite passes.
2. Stage 2, the backends: `reference` (today's code) and `numeric` (numpy; scipy's sparse solvers and FFT where they
   pay), one interface, a scene chooses, every numeric result tested against the reference on small cases.
3. Stage 3, rigour at scale: the numeric backend's error by rounding analysis (γ_n), verified enclosures (Rump) or
   residual bounds, or a labelled estimate; no silent float.
4. Stage 4, algorithms of better order: FFT and spectral methods, multigrid and conjugate gradients, Barnes–Hut and
   the fast multipole method, adaptive steps, high-order symplectic splitting, sparse matrices, Krylov propagators,
   Wolff cluster updates.
5. Stage 5, speed measured: a benchmark per tier, profiles kept, PyPy for the reference backend.
6. Stage 6, platforms: Pyodide, the scene language (section 9), a live runtime with a frame budget and rendering
   decoupled from the step.
7. Stage 8 (after Phase B's first scenarios): the compiled port, dimensions in the type system, ranges by directed
   rounding, the Python engine the oracle.

## 7. The book (step 6; waits)

Source: items 59 to 65, 86, 113, 118, 129; `docs/book/QUEUE.md`, `OUTLINE.md`, `STYLE.md`, `FEEDBACK.md`,
`consolidation.md` section 3. State: Chapters 1 to 31 and Interludes A to F on `main`.

1. G11 to G20: Chapters 32 to 46 (waves of matter, the atom, Interlude G, spin and entanglement, the nucleus, the
   stars, relativistic quanta, fields of quanta, the cosmos) and the epilogue, one Opus lane chapter by chapter.
2. The pass over Chapters 1 to 31 against `FEEDBACK.md`, with the standing discrete-to-continuous rule.
3. The owner's sources (item 129): the library folder `docs/sources/library/` (ignored by git), a reading map by
   chapter, citations by locator.
4. The two abstract-only citations (section 4) corrected in the text.

## 8. History (step 7; waits)

1. The road-tree of physics (items 60 to 65, `history_roadtree.md`): every node a paradigm with a literature survey,
   the less-cited contributions given their due; the book draws on it.
2. `history/tiered` (item 126): a readable history rebuilt tier by tier from `archive/main-full-history`, no
   Co-Authored-By lines, ending on the squashed tree.

## 9. Worlds and the scene language (step 8)

Source: items 57, 69, 115; plans `worlds.md`, `language.md`, `roam.md`, `spacetime_views.md`, `platforms.md`. The
film scripts of section 5 are the language's seed. Worlds written in a total world language, played by a local
player, measured by the benchmark worlds W1 to W8; the sandbox roamed in the first person (item 115); spacetime
diagrams for one, two and three space axes (item 103).

## 10. Phase B and the advanced simulations (step 9)

Source: `tier15_onward.md` (Phase B), item 133. Phase B: fluids in two and three dimensions and the cylinder at
blockage 1/32, turbulence against Kolmogorov's −5/3; Hartree–Fock, density functional theory, bands, BCS, quantum
circuits; quenched SU(3) on 8⁴ to 12⁴; spherical collapse and a head-on merger; the CMB spectrum against Planck and
structure against σ₈; particle-in-cell and Landau damping. Then item 133: wind and weather, air on bodies, water,
fire and smoke, the solid Earth, soft and granular matter, plasmas, the sky at scale, climate, life's physics, each a
world judged against a measurement.

## 11. Infrastructure (as a step needs it)

| Item | Source | When |
| --- | --- | --- |
| The test suite's length: 377 of 441 files run under a minute, ten files hold 9.5 of 13.2 CPU hours (`test_lessons.py` previews every linked preset, one preview 22 hours; `test_saved_runs.py` 98 minutes; Tier 14a's files 146 minutes; `test_viz_sandbox.py` 3.4 hours and the leak; `test_viz_plane.py` and `test_viz_dynamics.py` 28 minutes at 2 GB and 1.5 GB). The fix: a default suite of the fast files and the fast parts (about 15 minutes on 8 cores), the previews, saved runs and 14a sweeps in a nightly job, the leak fixed, `tools/test_durations.json` replaced from `logs/night_20261025_135246/durations.json`. | the owner, 2026-10-24 and 2026-10-25 | with step 2's Tier 8 pass (the leak) and before step 4 (the split's check) |
| CI: GitHub Actions stopped on billing; the workflow lacks the slow jobs; the push token lacks `workflow` | the review of 2026-10-24 | the owner |
| The memory guard `tools/guard.sh` with the classes `suite`, `render`, `scratch` | note 134 | before step 3's renders |
| Long runs as detached scripts with one watcher: done for the suite (`tools/night_suite.py`, `run_suite.sh`, `lessons_shards.sh`); films next | note 134 | step 3 |
| `.claude/skills/delegation/SKILL.md` cut to the project's ladder and record | note 134 | any quiet moment |
| HANDOVER, README and status kept at the same depth at every stop (CLAUDE.md) | standing | every stop |

## 12. The rules that bind every step

One builder at a time with an Opus review after each sprint; small jobs by the coordinator (`docs/guides/`). No
testmaxing: tests in proportion to the change, substance the measure (the owner, 2026-10-24). Runs longer than a
minute detached with one watcher. A sequence the owner confirmed is kept; a stalled step means stop and ask. Every
figure read from a source or marked "to read". Merges in tier order, a failed branch holding back only what depends
on it (ruling 130). Decisions the rules settle are taken and recorded in the owner's notes (item 94).
