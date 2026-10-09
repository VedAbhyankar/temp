---
name: delegation
description: How the coordinating session assigns sub-agent work for this project: the ladder of model and effort, the starting rung by kind of task, the review gate before main, escalation on a failed review, and the record of which rung each kind of task needs. Read before launching any sub-agent.
---

# Delegation: the ladder, the review gate, the record

The owner's rules (2026-10-07, 2026-10-08): the coordinating, reviewing and orchestrating agent is Opus at high effort;
sub-agents use Haiku and Opus at the efforts the ladder sets, Haiku the default and Sonnet a fallback only (2026-10-08); each task goes to the cheapest configuration that does it to the project's
standard, found by escalation and recorded here. Quality and rigour do not drop: nothing reaches `main` before an
Opus reviewer passes it.

## The ladder

The owner's rules (2026-10-08): three models at the efforts that suit the work, to raise throughput; Haiku replaces
Sonnet wherever an effort level of Haiku does the work; Opus does the heavy work (corrections a lower rung failed,
engine upgrades, the book, the hardest physics) and the orchestration; the judge stays Opus at high effort.

| Rung | Agent type (`.claude/agents/`) | Model, effort | For |
| --- | --- | --- | --- |
| 0r | `scout` | Haiku, low | read-only lookups: where a thing is, what a branch changed, what a run printed |
| 0 | `clerk` | Haiku, medium | exact mechanical edits the brief spells out; regenerating pages with the repo's scripts |
| 0+ | `clerk-high` | Haiku, high | mechanical work across many files: scripted sweeps, generated-file conflicts, tests to a template |
| 1 | `worker` (the default) | Haiku, high | bounded, well-specified work with some judgement |
| 2 | `worker-high` | Haiku, max | presets and explainers, sandbox, datasets, Scene modules, QA |
| 2s | `worker-sonnet` | Sonnet, high | not used, save where an intermediate layer is needed: a task Haiku failed twice that does not need Opus (the owner, 2026-10-08: only Opus and Haiku otherwise) |
| 3 | `builder` | Opus, medium | engine physics, lessons, book chapters |
| 4 | `builder-high` | Opus, high | proven bounds, field solvers, relativity, quantum; a defect a lower rung failed twice |
| pre | `verifier` | Haiku, medium | before review: merge main into a copy, run the checks, rebuild generated pages, report failures |
| judge | `reviewer` | Opus, high | judges against the brief and the project's rigour; merges to `main` on pass |

Launch by `subagent_type`; a sub-agent's model and effort come from its type. Pass `model: haiku` (and the rung's effort) explicitly on every non-Opus launch, so no agent falls back to Sonnet. A new type loads when a session starts;
until then, launch the nearest existing type with the Agent tool's `model` and `effort` set to the rung's (a `scout` is
`Explore` with `model: haiku, effort: low`; a `clerk` or `verifier` is `worker` with `model: haiku`, its effort as the
table gives). A `verifier` pass runs before each
review of a branch over about 5 commits, so the Opus reviewer starts from a merged, green branch and spends its pass
on judgement. Haiku rungs change no physics, no number read from a run and no prose beyond what the brief spells out;
a Haiku agent that meets such a choice stops and reports.

## The starting rung by kind of task

The coordinator picks the starting rung from this table and may start higher for a task with a known trap. These are
the defaults until the record below shows otherwise.

| Kind of task | Start |
| --- | --- |
| A lookup: callers, definitions, a branch's diff, a run's output | 0r |
| Saving worktrees, regenerating guide and book pages, re-running a named script, link and citation fixes | 0 |
| A scripted sweep across files; conflicts in generated files; tests for existing behaviour to a given template | 0+ |
| Style and emphasis fixes that change wording; renames across code | 1 |
| Tests for existing behaviour (designed); walkthrough text from a written lesson | 1 |
| Presets and explainers on an existing engine, numbers read from `tools/run_preset.py` | 2 (moved from 1, 2026-10-07: rung-1 explainers misread the physics of their runs) |
| Sandbox panels and layout (viz reads `simulation.readings` only) | 2 |
| Datasets traced to their sources (`docs/DATA.md`) | 2 |
| A Scene module for an engine that exists; readings | 2 |
| The QA pass on main | 2 |
| A tier's lesson (rich, rigorous, history beside data) | 3 |
| A book chapter (`docs/book/STYLE.md`) | 3 |
| Engine physics: a new law, integrator, solver or Scene component with proven ranges | 3 |
| History and statistics judgements against the record (historical presets, fits, tests of significance) | 4 (2026-10-07: rung 3 failed Kepler's Mars) |
| Proven error bounds, interval methods, field grids, relativity, quantum; a defect a lower rung failed twice | 4 |

## The brief: a finish line for every agent

Every brief states, before any work:

- the goal, as the deliverables a reviewer can check: named files, presets, functions, numbers;
- done when: the concrete condition that ends the task (tests named, figures traced or labelled, style scan 0 hits,
  branch pushed), so an agent never runs on in search of more;
- the budget: about 8 commits or 90 minutes of work, whichever comes first; at the budget the agent commits, pushes,
  and reports what is done and what is left, even when the goal is not reached;
- out of scope: what the agent leaves alone, and which session or agent owns it;
- the stop-and-report conditions: a scope question (CLAUDE.md rule 9), a defect outside the brief, a run that does
  not finish in 5 minutes.

A large goal is split into tasks of that size, launched in parallel where they touch different files, or run as
successive tasks in the same agent (resumed with SendMessage, which keeps its context) where each builds on the last.
An agent resumed after a stop gets its remaining goal and budget restated.

## At most ten agents

The owner's rule (2026-10-08): no more than ten agents at once, all kinds together. Fill the ten with the branches
next in merge order and the critical path; batch the rest: one Haiku agent takes several small mechanical tasks in
turn (a stale hash, a port fix, a rebuild), and one reviewer judges several small branches in turn, each verdict
recorded. An agent whose report is in but whose background runs still hold a slot is stopped (TaskStop) once its work
is pushed.

## Merge order

Branches merge into `main` in tier order (0, 1, 2, ... 11a, 11b, 11c, 11d, 12, 13b), within a tier in dependency
order (the owner, 2026-10-08). A reviewer that passes a branch whose earlier-tier predecessors are not yet merged
commits its fixes to the branch and reports the verdict; the coordinator merges in order. The current order of open
branches is in `HANDOVER.md`, section 8.

Breadth first (the owner, 2026-10-08 evening): the agents go to the tasks next in that order (the earliest tier
with open work); tasks for later merges wait, paused if running, and start only when the earlier frontier has no
task left to start; tasks spanning tiers or touching merged work run beside the frontier.

## Escalation from the Haiku rungs

A task that fails review at rung 1 or 2 is relaunched at the same rung with the notes; a second fail goes to rung 2s
(Sonnet) for small, specific notes, or to rung 3 (Opus) where the notes call for physics, derivation or judgement.

## The review gate

Sub-agents push their `wip/` branch; only the reviewer pushes to `main`. When a sub-agent reports, the coordinator launches a `reviewer`
on the branch with the brief and the report. On "pass" the reviewer merges into main. On "fail", the coordinator
relaunches the task with the reviewer's notes: at the same rung when the notes are small and specific, one rung up
when the reviewer says so or when the same rung has failed once already. A task that fails at rung 4 goes to the
owner.

Review costs one Opus pass per task, which is the price of keeping rigour while the work itself runs cheaper. Batch
small tasks into one review where they touch the same files.

## Tests at the lower rungs (the owner, 2026-10-08 evening)

Opus builders and reviewers spend their time on physics, data and text, and test runs go to the lower rungs: a builder runs its new
tests once at the end; a reviewer runs only the architecture and style tests after merging main; Haiku `verifier`
agents run the suite (touched, slow and full) on branches before merge and on main after merges, and report
failures, which go back to the cheapest rung that can fix them.

## The Sonnet reviewer trial (the owner, 2026-10-08 evening)

To see whether review costs less without losing quality: each review of work below rung 4 goes to a `reviewer` run
on Sonnet (high effort) with probability one in three, drawn at launch (`python3 -c "import random; print(random.random() < 1/3)"`);
reviews of rung-4 work (proofs, history and statistics against the record) and the coordinator stay on Opus. Each
record line names the reviewer's model. A Sonnet-passed branch whose defect a later Opus pass finds is noted on the
Sonnet line; after ten Sonnet reviews the coordinator compares the two models' catch rates and reports to the owner.

## Calibration

For a kind of task not yet in the record, run one instance at its starting rung and, when it passes, one similar
instance a rung lower; when it fails, one a rung higher. Keep the cheaper rung that passes review. Each run's outcome
goes in the record.

## The record

One line per reviewed task: the date, the kind of task, the rung, the verdict, and a short note (what failed, or why
the rung was right). Update the starting-rung table above when three or more lines for a kind agree.

| Date | Kind of task | Rung | Verdict | Note |
| --- | --- | --- | --- | --- |
| 2026-10-06 | (all work so far) | 3 or 4 (Opus) | merged without a review gate | baseline: about $19 an agent-hour at API prices; defects found later by other agents: a style hit and a reserved word on main (Tier 10), a duplicated assumption id (A0.41), a test pinned to the book's sample (fixed), `cmath` in Tier 11d (caught by its own agent) |
| 2026-10-07 | QA fixes | 2 | fail | the preview stub hid STACK_WITHOUT_MEMORY's crash; Tacoma's phase misstated; rung 2 right for QA, sent back at 2 with notes |
| 2026-10-07 | a lesson written inside a QA pass | 2 | fail | thin, no uncertainties, derivations missing: lessons start at rung 3 |
| 2026-10-07 | A book appendix (Appendix C, data and uncertainty) | 3 | pass, merged (3454a05) | reviewer added the missing conclusion, reworded a Bessel sentence resting on an unread source, and listed the untraced items in TO_READ.md; substance and numbers sound |
| 2026-10-07 | Sources traced for a book part (Part II) | 2 | pass, merged (0d55cc5) | four corrections all confirmed against the sources; reviewer fixed one dossier word (talc for Talg) and carried the IERS table fix into the Tier 5 and 6 notes and a preset |
| 2026-10-07 | Tier 11c engine and grid | 4 | pass, merged | physics, ranges and data sound; reviewer fixed a lower bound rounded up (5.88 to 5.87 sigma), a preset line saying "exactly" of an estimated rate, a stale note; walkthrough, guide page, field layers, presets and the plan's re-openings of Tiers 3, 4, 7, 11a, 11b left open |
| 2026-10-07 | A book chapter (Chapter 17, charges) | 3 | pass, merged (8bf36d8) | Coulomb's pages, derivations and six presets' numbers confirmed; reviewer recited Heering and Millikan as secondary, fixed an applet caption and two numbers in tier11a.md |
| 2026-10-07 | Sources traced for a book part (Part I) | 2 | pass, merged (1417504) | worker's corrections sound; reviewer narrowed the Dekker attribution to what the paper says, marked Drake's reading as second hand, fixed two loci |
| 2026-10-07 | Sources traced for a book part (Parts III and IV) | 2 | pass, merged (606d2c0) | the new lunar gamma right but its quoted uncertainty omitted a systematic; reviewer gave both sigma figures (1125 and 52) and fixed a Principia proposition (76) and a page |
| 2026-10-07 | Tier 8 joints, stretches, panels, presets | 3 | fail | Q2 cap raised to fit the run where a derivation was owed; the wrapping claim unchecked (a 5 degree swing stops at one period); Tier 7 re-opening unlogged; Lohner remedy unnamed; escalated to rung 4 |
| 2026-10-07 | Tier 10 steps, panels, presets, lesson | 3 | fail | geodetic latitude used as geocentric on an unflattened sphere (0.15 % shown as the Earth's); about 8 min of new preset runs not marked slow; A5.27 text unamended; sent back at 3 |
| 2026-10-07 | Tier 11a assembly (panels, presets, walkthrough, guide; one engine re-opening) | 2 | pass, with fixes | the electric energy and K, E of a ranged m right and tested; fixed in review: the bottle's B_max read in a coil's plane (the axis's greatest lies 3 mm inside, ratio 4.00018, cone 29.9993°), AURORA's quarter bounce called a half, A11.10 not restating the re-opening; rung 2 right |
| 2026-10-07 | A book appendix (Appendix B, numerical methods) | 3 | pass, merged (82cc53d) | methods, numbers and figures confirmed against the engine; reviewer added Tier 11c's Yee scheme (landed meanwhile) and fixed a phase-error power in a problem; open: Figure B.2 hides one line under another |
| 2026-10-07 | Engine defect check (Tier 12 packing, the 4 percent) | 3 | pass, merged (72b4a1b) | the cause a cited wall effect; the middle density counted from the run; A12.35 and CROWDED_WALLS; rung 3 right |
| 2026-10-07 | Dataset traced (Tier 11d light speed) | 2 | fail | source reading careful; wrong counterpart chosen (Foucault's speed in vacuum set against c/n of air, inside the water preset); sent back at 2 |
| 2026-10-07 | Dataset traced (Tier 11d light speed), round 2 | 2 | fail | round 1 fixed; main moved under it (Tier 11c's own LIGHT_SPEED dataset); a group index unlabelled; escalated to 3 by the second-failure rule |
| 2026-10-07 | Dataset traced (Tier 11d light speed), round 3 | 3 | pass, merged | one dataset of speeds and one of apparatus figures; Tier 11c re-opened and logged; reviewer put the re-opening note in the numbered form |
| 2026-10-07 | Dataset traced (evidence rows, Tiers 2 to 7) | 2 | fail | figures from memory (lunar relief, water density) entered ranges; Newton's fractions of a line dropped; Kater's bound mislabelled; drag's bound missing; sent back at 2 |
| 2026-10-07 | Book apparatus: people in the general index | 1 | pass, merged (249e434) | invisible marks only, visible text unchanged; reviewer completed names (Streete, Wendelin, Zeno of Elea, Ptolemy) |
| 2026-10-07 | Book apparatus and a figure fix (Appendix B) | 1 | pass, merged (bcbc341) | marks only plus a caption clause; reviewer made the key's swatch match the dashed line and completed Kutta's name |
| 2026-10-07 | QA fixes, second pass | 2 | pass, merged | the notes were enough at rung 2: STACK_WITHOUT_MEMORY fixed where Tier 8's rows meet Tier 7's estimate, every linked preset previewed in four CI shards (two run here, clean); reviewer marked the 165 walkers unverified in the lesson and explainer; the worker said tier11d.md was on main, it never was |
| 2026-10-07 | Book apparatus: dropped Part I marks restored, Galileo in the chronology | 1 | pass, merged (987c756) | marks placed as first written; reviewer recorded the first editions read (1632 imprint gives no month, so February rests on MacTutor) |
| 2026-10-07 | Tooling: interpreter option and CI job (PyPy) | 2 | pass, merged | engine/ and simulation/ untouched; fma skips narrow (3 tests, 6 cases); PyPy 2.3 to 2.7 times faster, same 3 pre-existing failures; reviewer added the not-bit-identical warning to README and run_preset; rung 2 right |
| 2026-10-07 | A book interlude (Interlude E, fields on a grid) | 3 | pass, merged (f96b2a9) | proofs correct; reviewer stated how the 35% layer return was measured, generalised CFL to unequal cells, corrected the divergence proof's hypothesis and a sign in a problem; three Tier 11c engine defects confirmed |
| 2026-10-07 | Tier 8 joints, stretches, panels, presets | 3 | fail | Q2 cap raised to fit the run, with no derivation; the wrapping claim unchecked (a 5 degree swing stops at one period); Tier 7 re-opening unlogged; Lohner remedy unnamed; escalated to rung 4 |
| 2026-10-07 | Tier 10 steps, panels, presets, lesson | 3 | fail | geodetic latitude used as geocentric on an unflattened sphere (0.15 % shown as the Earth's); about 8 min of new preset runs not marked slow; A5.27 text unamended; sent back at 3 |
| 2026-10-07 | Tier 12 Brownian, transport, Ising, lesson | 3 | pass, with fixes | physics and derivations right, data traced; the reviewer fixed a factor of ten in the lesson's sigma for Perrin's series VII, labelled that sigma and the seven-series sigma as estimates in the dataset, and stated the chain's cut and the shortened Ising runs in their explainers; rung 3 was right |
| 2026-10-07 | Tier 0 notes row for a renumbered assumption | 1 | pass | reviewed by the coordinator: one table row and one log entry, statement copied from the registry, test passes |
| 2026-10-07 | Sandbox: merge, universe, tier homes | 2 | fail | own work sound; the charge overlay read engine particles; main's Tier 11a Charges page collides; sent back at 2 |
| 2026-10-07 | A book chapter updated to a completed tier (Chapter 17 to Tier 11a) | 3 | pass, merged (1d22a59) | derivations and six presets confirmed; reviewer tightened three sentences and a citation, found the AURORA explainer's bounce times wrong (36.78 for 36.84 us) |
| 2026-10-07 | Mechanical: emphasis sweep | 1 | fail | explainers rewritten but five tiers' explainer-parsing tests left on the old labels (40 failures); no number changed; sent back at 1 |
| 2026-10-07 | Mechanical: walkthrough sentences, Part I marks | 1 | pass, merged (182d6f6) | numbers checked against runs; the coordinator kept the book session's text where its index of people conflicted |
| 2026-10-07 | Relativity scenarios (Tier 13b batch 1) | 3 | fail | derivations, ids and the turnaround sound; four slips of number and wording; fixes sent to rung 1 |
| 2026-10-07 | Failing and slow presets | 3 | fail | Row fix and bit-for-bit refactor sound; orbits cut to 16 s left 73 s readings in lesson, walkthrough, book, guide and Try, and the taxicab orbit no longer shows it fails to close (decision 6 precomputed route unused); Tier 8 contact holds e to our range under a bend of A7.6; sent back at 3 |
| 2026-10-07 | Tier 11c Courant and coinciding sources | 4 | pass, merged | root cause found (kappa took 1 - S sqrt d in floats), kappa now from the exact gap (m^2 - n^2 d)/m^2; ulp tests in 2D and 3D; SourcePlaceError (A11.43) with superposition elsewhere; reviewer restored the upward rounding of kappa (two roundings, one nextafter was short), put kappa in the grid reading and run_preset, and made courant_limit(d) return the largest float the check accepts (the float nearest 1/sqrt 3 lies above it), the interlude E paragraph updated; rung 4 right |
| 2026-10-07 | Docstrings and comments (Tiers 5 and 7) | 2 | pass, merged (ddfeac0) | code identical by syntax tree; reviewer corrected five docstring claims (an order of error, a sign, an undefined d); rung 2 right |
| 2026-10-07 | Tier 5 error estimate fix | 4 (Opus, high) | pass, with a reviewer fix | the bug found and fixed at the root with a correct derivation and tests that failed before; the stated limit for forward Euler (half a radian a step) was wrong, the circle at 0.13 rad a step escaping in its ninth period, restated at review; rung 4 was right for a derivation-heavy re-opening |
| 2026-10-07 | Tier 11c re-openings of Tiers 3, 4, 7, 11a, 11b | 3 | fail | A11.26 bound proven for a charge only (a magnet errs 1.5 beta^2); the energy check zero by construction; proven bounds start at 4; escalated |
| 2026-10-07 | Lessons of Tiers 2 to 6 | 3 | fail | a bound read as a standard deviation in a new dataset where main holds it as an upper limit; a reaction wheel braked wrongly; two claims beyond their figures; Cavendish, Kepler and the runs checked sound; back to 3 |
| 2026-10-07 | Tier 11c field layers and look-back presets | 2 | pass, merged | viz, presets and explainers sound; reviewer traced both GRAVITY_SPEED figures in their sources (Laplace's 7e6 c is the speed that would make up the Moon's whole secular equation, his stated bound 1e8 c, his model a fluid's impulse, which a retarded pull meets by analogy), made the 4 pi v/c row 8 pi m1 m2 V/(M^2 c) for unequal masses and derived it in the lesson, labelled the share bar an estimate; the rod preset is slow in the sandbox (82 s), no marker on main yet |
| 2026-10-07 | Tier 11c walkthrough, guide page, simple presets | 1 | pass, with fixes | presets, links and numbers as run; reviewer fixed three misreadings: the pulse's probe value at light's time taken for its height (peak 9.7 and 27.4 ps late), a plane-wave 20.64 mW/m² called the dipole's flux, the cavity's cold spots zero at one clean moment only (up to 380 V/m at others); and the guide's "no wave grows" at the Courant limit; rung 1 too low for explainers that read physics from runs, start them at 2 |
| 2026-10-07 | AURORA's gap explained | 3 | pass, with fixes | the finite gyroradius, by the curvature drift's shift of the guiding centre's pitch angle; integral, drift, 36.94 deg and the far-side sign rederived; float Boris reproduced 16x field (0.153%), far side (-2.36%), dt/2; reviewer set the coefficient to 1.597 (not 1.598) and the line's tilt at the mirror to 14.69 deg; the chapter 17 rewrite (more than a number) left to the book session; rung 3 right |
| 2026-10-07 | A book chapter (Chapter 19, Maxwell and light) | 3 | pass, merged (e29f775) | Weber-Kohlrausch 2.50 sigma and six derivations confirmed; reviewer fixed two book-wide markup defects (doubled "equation" in 226 places, doubled defined terms in 38) with a guarding test, and one attribution of 310 740 km/s |
| 2026-10-07 | Sandbox panels (plane views drawn in a frame) | 2 | pass, with fixes | the inverse transformation right; reviewer kept a charge overlay out of a frame view's bounds and fixed a stale comment; rung 2 right |
| 2026-10-07 | Walkthrough text (Newton's laws presets) | 1 | pass, with a fix | seven numbers matched runs; one drift given as measured; rung 1 right |
| 2026-10-07 | Dataset traced (Foucault 1851) | 2 | pass, with fixes | the brief's premise wrong (no hourly rate printed); the one bound an observed mean, set as an upper limit; a description matched to the run; rung 2 right |
| 2026-10-07 | Mechanical fixes after review (Tier 13b batch 1) | 1 | merged | the four fixes checked by computation; the coordinator compared the diff with the reviewer's list |
| 2026-10-07 | Bug fix: a viz panel and test recovery (DIPOLE_FIELD_LINES lesson) | 2 | pass, with fixes | cause right (a Quantity in an == redraw key); (value, radius) loses nothing, the dimension always the coulomb (A11.1) and positions in the other half of the key; reviewer made the window build undo its patch when it fails and cited A0.9, A11.1; ISING_CRITICAL_SLOWING_DOWN explainer case fails on main as well; rung 2 right |
| 2026-10-07 | Test fix (a watched-law viz test that ran for minutes) | 2 | pass, merged | cause right: loading TAXICAB_ORBIT_BY_POTENTIAL previews 14600 steps (reviewer timed 90 ms a step); the stub skips only the horizon run, no assertion reads it; reviewer widened the comment's step time; rung 2 right, rung 1 would likely do |
| 2026-10-07 | Tier 10 fixes, second pass | 3 | pass, merged | the plumb line's latitude right: the sphere at the geocentric 48.748068° whose plumb line points to 48.8462°; 11.3166°/h and 1.2923 mm follow the plumb line's latitude, as on the real Earth, whose IERS-ellipsoid geocentric 48.655422° (0.190778° below) the sphere leaves out and names; reviewer added a CI job for the four slow sandbox presets (main's sandbox job skips them), renumbered the A5.30 re-opening to 13 in tier5.md after main's 12, labelled the Panthéon's 28 kg, 67 m and 48.8462° as untraced inputs (main's D10.1 found no Panthéon pendulum in the cited note), rebuilt guide and book; rung 3 right |
| 2026-10-07 | Sandbox panels (Tier 12 histogram and gauges) | 2 | pass, with a fix | viz draws only; the curve's normalisation and the Poisson band right; reviewer named the pressure σ's method on the board; rung 2 right |
| 2026-10-07 | Dataset traced (Miller and Kusch 1955) | 2 | pass, with fixes | ids renumbered off a collision; wording said the temperature drops out where the peaks fix it; hand-picked rows labelled; physics right; rung 2 right |
| 2026-10-07 | Review of another session's book passage (Chapter 17, AURORA) | judge | pass, merged (0225cdc4) | physics re-derived and rerun; reviewer fixed a coefficient (1.597), gave the derivation, cut a staged sentence, marked Jackson unread |
| 2026-10-07 | QA fixes (main failures: Ising lesson test, Blumenau calculator_state) | 2 | fail | as_read sound once it uses the renderer's pattern (reviewer's 7be5e01); the held body's latest-stretch refusal crashes calculator_samples, error_history and history_csv after any change during a run; history_csv raises for a body with no closed form; sent back at 2 |
| 2026-10-07 | QA fixes, second round (Blumenau: stretches of the held body's closed form) | 2 | pass, merged, with fixes | stretches kept and read by phase, sound; reviewer made set_force on a held body begin a new stretch (Blumenau with a 1 N push mid-run was refused by the A9.25 check two steps later), let the error history and samples read the stretch before a form ends, and moved history_csv's "#" line out (DictReader took it for the headings); rung 2 right |
| 2026-10-07 | A book chapter addition (Chapter 19, the look-back at finite speed) | 3 | pass, merged (59775154) | physics, reruns, GW170817 and Laplace confirmed in the sources; reviewer fixed a page, removed a narration link, corrected a sentence on Laplace's braking fluid; sim blocks wait in the dossier |
| 2026-10-07 | Tier 9 registry, presets, lesson | 3 | pass, with fixes | physics and data sound; the reviewer fixed A9.24 (reported registered, but absent: now registered and cited on the cubic-spring check, with a test), `run()` stepping 2 × 10⁶ steps on a stop at or before now (A0.33), the 80° period's last digit (2.28070 s), and rebuilt the stale guides (the build runs; the `Decimal` error was the agent's own script); no bell, left with its reason; rung right |
| 2026-10-07 | Book build code (the "In the simulation" block) | 2 | pass, merged (ba96ba8d) | reviewer made the narration check match across line breaks and in notes, skip quoted words, and fixed a CSS indent |
| 2026-10-07 | Newton's world: predictions (Halley, Neptune, Mercury, Cavendish, tides; Tier 5 long run A5.29) | 3 | fail | Halley run from an orbit fitted through the 1759 return; Le Verrier's and Adams's elements never run; Mercury's sigma omits the precession's 0.50; Cavendish's 4.88 read for 5.88; tides runnable on Tier 5; A5.29's estimate sound, a check against the World required; sent back at 3, Neptune and the tides split into their own builders |
| 2026-10-07 | Newton's world: Kepler (third law, inverse cube, Galilean moons, Rømer, Mars, Earth's shape) | 3 | fail | Mars: the equant 1.5' to 8.55' off at the oppositions, Tycho's residuals a sine in mean anomaly (systematic) undiscussed, chi-squared with sigma from the same residuals (F(12,12) p = 0.06); Rømer's 22 min unsourced and called agreeing; two descriptions off their scenes; the moons' range not falling as dt^2 unexplained; history-and-statistics judgement needs rung 4: relaunched there |
| 2026-10-07 | Engine physics (Tier 12 piston and sound) | 3 | pass, with fixes | the agent repaired four defects of the saved work; reviewer relabelled an estimate called proven and matched four figures to their runs; rung 3 right |
| 2026-10-07 | A book chapter (Chapter 22, entropy) | 3 | pass, merged (5b941fc4) | eight factual fixes by the reviewer (Perrin's series VII dated to Atoms, his excess 6 to 33%, a 2D share given as 3D, a combinatorial count, a mean, two numbers); Szilard and Landauer traced; a chapter heavy in history needed more checking than Chapters 17 and 19 |
| 2026-10-07 | Presets and explainers (the collisions catalogue: nine presets, Tiers 4, 7, 9 and a universe) | 3 | pass, with fixes | every checked figure matches its run (Hertz t_c, F_max, cradle shares, stack peaks, crumple g, Robins chord); untraced figures out of every comparison; A7.6 bent through scene.bend; test change keeps the checks; reviewer fixed a drop read as the chord (2h/R), a false "no collision keeps" Σ m\|v\|, the cradle striker's gap, a TO_READ merge conflict; billiards and two universes left, named; rung 3 right, rung 2 worth a trial |
| 2026-10-07 | Dataset traced (evidence rows, Tiers 2 to 7), round 2 | 2 | pass, with fixes | all five defects fixed; reviewer registered the regulation-ball assumption (A7.22) and dropped the branch's HANDOVER rows; rung 2 right |
| 2026-10-07 | Mechanical: emphasis sweep, round 2 | 1 | fail | merges lost paragraphs (tier11a, tier5), garbled a number (10.0**23) and left 14 conflicts as main moved; the book's tooltips lost through a parser; escalated to rung 2 |
| 2026-10-07 | A Scene module and presets (Tier 11d wave bench) | 2 | pass, with fixes | physics and ranges right; reviewer relabelled a Cherenkov angle, a round-trip evidence row and two estimates, matched an index to the code; rung 2 right |
| 2026-10-07 | Tier 5 estimate trust flag | 3 | fail | velocities unchecked (missed at 130, 226 before the flag); ½ unjustified; SATELLITE_EULER false flag unstated; re-opening number; sent back at 3 |
| 2026-10-07 | Tier 5 estimate trust flag, round 2 | 3 | fail | Verlet misses unflagged (e=0.95@200 step 196, e=0.9@50 step 49) when the first step at periapsis turns the body 3.9 to 5.5 rad; escalated to 4 |
| 2026-10-07 | Tier 8 at rung 4 (derived stack bound, widening fault, Lohner's QR) | 4 | fail | widening fix, sqrt(2g/L) growth and the in-step turn bound right; per-axis ranges for revolute joints, ropes, off-centre anchors and contact islands omit the in-step turn, unstated and unchecked; "the proof is the linearisation's" overstated (Jacobian at the nominal state: a first-order estimate); no sandbox controls (a rung-2 task); a rung-4 fail: to the owner |
| 2026-10-07 | Tier 11c review fixes (two citations, an upper limit's print, RETARDED_NEWS's r) | 2 | pass, with fixes | eq. (1), p. 6 and the bound with D at its 90% interval's lower end confirmed in arXiv 1710.05834; p. xxxix as the dossier read the scan; the confidence key leaves every comparison unchanged; the far-field estimate at the retarded R right (sums to the run with the velocity term); the reviewer made the run print each pair's t_r and R (readings.retarded_distances, tested) for the explainer to quote; rung 2 right |
| 2026-10-07 | A book chapter rebuilt to the owner's notes (Chapter 1) | 3 | pass, merged (7d4fbb71) | bits, ulp, rounding, Archimedes and Dedekind confirmed; reviewer fixed a wrong claim about the square root's radius, three problem answers, a citation, two clipped labels; traced binary64's name to 2008; added Meray |
| 2026-10-07 | A tier's lesson (Tier 11d), second round | 3 | pass, with fixes | the xfail lifted, 23 presets linked; reviewer quoted Newton's own words, corrected a breadth (0.55 to 0.48 degrees), named an index convention left open; rung 3 right |
| 2026-10-07 | Alternate universes (batch 1: A4.3 at contacts, negative mass) | 3 | pass, with fixes | citations verified; reviewer corrected the runaway's evidence range and an overstated claim about general relativity, moved a preset to Tier 5; rung 3 right |
| 2026-10-07 | Engine physics (Einstein's relation in the gas) | 3 | pass, with fixes | physics and precompute sound; reviewer counted the push's work in the energy books and added the reduced-mass factor; rung 3 right |
| 2026-10-07 | Relativity scenarios with data (Tier 13b batch 2) | 3 | pass, with fixes | papers read and figures matched; reviewer restored four lesson sections a commit had deleted; rung 3 right |
| 2026-10-07 | Error tab: the reason a body has no closed form | 1 | fail | "no current calculator" read as "never had a form" (wrong before the first step and between stretches); the cause written into the footnote where it should be read from state; the never-had-a-form causes (A9.12, A9.24, A9.1 bent, held to another body) unnamed; sent back at 1 |
| 2026-10-07 | A book interlude rebuilt to the owner's notes (Interlude A) | 3 | pass, merged (9814889b) | proofs checked by hand; reviewer fixed a case bound in the split proof, a sign in TwoSum, two vague bounds, two errors in Appendix A, four figures; the 0.1 + 0.2 tie confirmed exactly |
| 2026-10-07 | Tier 11c layer re-opening (matched loss, measured reflection, run_preset verdict) | 4 | pass, with fixes | matched loss, energy fall and two-sided Poynting account derived and tested; reviewer weighed the antenna gap by runs (260-cell grid with no return 81.76 V/m, the layer lowering it by 2.95 V/m, a 24-cell layer 78.34), labelled plane readings estimates, fixed a walkthrough claim (largest of 100 readings 79.67, not 77.2538), renamed `Drunk` to `Absorbed`; rung 4 right |
| 2026-10-07 | Test-suite sharding and CI groups | 2 | pass, with fixes | no test id dropped and every id in exactly one CI group (script over the shards and the -m slow splits); the reviewer resolved two conflicts with main, added a CI job for the slow tests main had marked in the sandbox, Tier 12 and vector-view files (the shard check caught them; main's CI never ran the vector-view ones), and made `--parallel` run only the test files named; the gas-preview TypeError not reproduced on main; timings left unmeasured; rung 2 right |
| 2026-10-08 | Slow mark on the lessons' link-click cases | 0+ | pass, merged | reviewed by the coordinator: one test moved below the previews' lists and parametrized by them; same ids, 47 slow, each slow case in one PREVIEW_SHARD job; shard, architecture and style tests pass; rung 0+ right |
| 2026-10-08 | Newton's world: Kepler, round 2 (Mars's test of the shapes, Tycho's solar error, Rømer's 22, Io's range) | 4 | pass, merged, with fixes | d·R/r rederived, 0.03584 Tycho's own (no fit), λ regression and 11 dof right, numbers recomputed; Bobis and Lequeux, Huygens and Fabricius's abstract checked; Io's ±4.3e5 m at 225 s, the 7.69 s period and the stop's range run (± 6.2e6 m, set in the text); reviewer moved the branch's planets.py to third_law.py where main's ORBITS took the name; rung 4 right for statistics against a historical record |
| 2026-10-08 | Newton's world: predictions, round 2 (Halley, Mercury, Cavendish, A5.29) | 3 | fail | Mercury 68 sigma, Cavendish (4.88 right, his averaging slipped; p. 520 read), A5.29's check against the World sound; Halley's run with the planets starts from the mean 76-year ellipse (a 366-day double count), where Clairaut's shoot from the 1607 perihelion is feasible (reviewer's trial: 1758 Dec 21.18); escalated to 4 by the second-failure rule |
| 2026-10-08 | A book chapter (Chapter 13, oscillators) | 3 | pass, merged (015b76a8) | reviewer made the AGM gap exact, added Q and the resonance width, corrected the bridge's damping to Dallard's measured 0.6-0.8%, fixed two answers; traced Dallard's 300 N s/m and stated his crowd limit's mode-shape factor |
| 2026-10-08 | Book: sim blocks placed and a section brought to fixed data (Chapter 19) | 2 | pass, merged (d5fadc5f) | diff bounded as briefed; the 68% wording confirmed for the delay alone; reviewer stated the momentum range in a block |
| 2026-10-08 | A book chapter (Chapter 14, waves and the speed of a push) | 3 | pass, merged (63be613d) | derivations, bounds and four reruns confirmed; reviewer fixed a claim on pushes above the cutoff, the Principia's edition, a band's naming; confirmed the STEEL_ROD_PUSHED length mismatch for Tier 9 |
| 2026-10-08 | Tier 12 defects from a book review (reversal horizon, lost-disc hand-over, a preset) | 3 | pass, with fixes | lost-disc fix sound and minimal (count bumped, binary64 switch re-predicts; binary64 runs unchanged), preset numbers and slope 6.985 ± 0.321 reproduced; reviewer supplied the reflection's factor 2 the derivation skipped, dropped an untraced nudged-copies figure (480; a rerun gives about 400), stated the 2.6-diameter margin with its reason, fixed KAC_RING_BACKWARDS's 'ten collisions'; Chapter 22's ranges figure and text left to rerun; rung 3 right |
| 2026-10-08 | Sandbox controls for a tier's Scene settings (Tier 8 Constraints section) | 2 | pass, merged | every Tier 8 Scene setting on main has a control through SceneCalls._attempt, 14 tests meaningful (spies on the Scene call, refusals change nothing); note: the panel locks passes a step after the first step while Scene.set_iterations allows a change mid-run under Tier 8's solver (A7.7 says fixed: a Scene follow-up); rung 2 right |
| 2026-10-08 | The tides (Tier 5: tidal field, equilibrium tide, spring and neap, Newton's ratio, two universes) | 3 | fail | remainder bound, 0.781 m spring range, Newton's figures and MN epoch sound; stations compared with the equator's range where H cos^2(phi) applies (Eastport 20.8 times its local range); two presets over 50 s unmarked and the month run over two minutes not precomputed; the month run's error +-0.17 m on 0.78 m; sent back at 3 |
| 2026-10-08 | Book layout audit and shared CSS fixes | 2 | pass, merged (88b43a90) | 15 pages compared before and after at both widths; sideways scroll gone, phone labels at least 9.8 px; 51 phone equations scroll in their box; the italic unit found to be a book_math.py defect |
| 2026-10-08 | Engine physics and its lesson (Tier 1 re-opening 9, curvilinear motion: paths, T/N and polar splits, central differences, eight presets, overlay, guide) | 3 | pass, with fixes | derivations, the finite-difference bounds (M3 h²/6, M4 h²/12, rounding outward), the circle's jerk and snap bounds and every preset number confirmed; reviewer fixed the Moon preset's description (1.0227 km/s and 2.721 mm/s² for the run's 1.02315 and 2.72333), the lesson's average over a quarter turn (0.524 s and 16.2 m/s², given as half a second and 17), stated ρ unbounded and infinite at an inflection with N undefined (A1.22, lesson, guide, walkthrough, S_BEND, run_preset), gave the cusp's one-sided tangents, relabelled 384 399 km a stated value untraced to Simon et al., added tests/test_viz_paths.py (the overlay had no viz test); rung 3 right |
| 2026-10-08 | Book: a chapter's numbers rerun after a tier fix (Chapter 22) | 2 (Haiku max) | pass, merged (8bcd372d) | every new number reproduced; reviewer corrected how the slope comparison was stated and removed a stale dossier bullet |
| 2026-10-07 | Sandbox panels (vector views, x-t graphs) | 2 | pass, with fixes | viz draws only; Preset.shows lets a preset set the views; reviewer gave every orbit figure its range and corrected G M; rung 2 right |
| 2026-10-08 | Historical presets with engine capabilities (B8, Tier 11a: COULOMBS_BALANCE, MILLIKANS_DROP_FALLING_AND_RISING; Stokes's drag with Cunningham's slip, charge shared on contact; three datasets) | 3 | pass, with fixes | 2 of 6 built, the 4 left with reasons; A11.88 and A11.89 cited, tested, failing tests first; Table II labelled a web transcription; reviewer read Millikan p. 143 ("estimated limits of uncertainty"), set ELECTRON's ± as a maximum (5.621σ, disagrees) through the lesson, both explainers, chapter 17, its dossier and experiments.json; dropped Coulomb's scatter-estimated evidence rows (fitted to the law they would test, DATA.md rule 3); listed the Millikan preview as slow (run_preset 98 s); rung 3 right for the build, the open questions it flagged were the history judgements the table starts at 4 |
| 2026-10-08 | Tier 6 re-opening, three-axis rotation and presets (B4) | 4 | pass, merged (1891fb1) | physics and closed forms confirmed; reviewer fixed the racket's 74 rad/s (run reads 12.49, 0, −10.60) and added the four terms closing precession to 0.015″ of IERS; open: walkthrough, guide page, a proven enclosure, the run's estimate letting the starting uncertainty grow near the middle axis |
| 2026-10-08 | The tides, round 2 | 3 | fail | local ranges, slow marks, precomputed month, ring and comment fixed; the ±0.17 m is an artefact: masses given as G M / G with the field multiplying by G again, so G's range enters twice where only G M acts; a Richardson estimate written as a bound; S2/M2 against an instantaneous ratio; escalated to 4 with a Tier 5 re-opening (pulls by G M) |
| 2026-10-08 | Alternate universes: A2.2 bendable at every check (negative mass: runaway, spring, ± collision, Forward drive, lesson) | 3 | pass, merged | runaway, spring (cosh 10t), collision (−3, −2 m/s) and Forward's limit 2.31 m/s checked by hand; MICROSCOPE, ALPHA-g 8.49σ, Schoen-Yau, Witten verified; no Tier 2 import of a later tier; reviewer merged main (Collision takes signs and A1.26's norm); rung 3 right |
| 2026-10-08 | Historical presets with engine capabilities (B1, Tier 0: PATRIOT_CLOCK, GALILEOS_FOLIO_107V, SPEED_PROPORTIONAL_TO_DISTANCE, LEIBNIZ_LIVING_FORCE, MARS_CLIMATE_ORBITER; chopped register A0.44, rate law A0.45 to A0.47) | as briefed (not in HANDOVER row) | pass, merged (08c2c0d1) | GAO Appendix II lags reproduced to the digit printed; MIB figures (226, 110, 80, 57 km; 4.45; 10-14 times; ~170 km) found in the linked PDF; Euler bound and exp enclosure checked; reviewer reframed 1 lbf s + 1 N s = 5.44822 kg m/s as a correct SI total, the wrong sum being of bare figures (2 N s for 5.44822), in the explainer and tier0.md; open: Leibniz 1686 height unit (feet or ulnae) unread in the Latin |
| 2026-10-08 | Tier 8 rework, second review (in-step turn per joint kind, Lohner labelled estimates) | 4 | pass, merged (d6e94e0b) | first review's notes met: within.py bounds derived and checked (x⁺ = x + v₀ dt confirmed in a run), five RK4 truth tests hold, A8.8/A8.21 say first-order estimates; reviewer fixed Row.reaction = 1 (A4.3), broken on main too by the Tier 7 bend; rung 4 right |
| 2026-10-08 | Tier 1, the norm of a vector a Scene choice (A1.26; MANHATTAN_SPEEDS) | 3 | pass, merged (ea48b9a3) | norm and metric apart, Metric.length the named norm, kinetic(m, v, norm), refusals cited, run matches explainer; reviewer renumbered A1.20 to A1.26 (main's curvilinear took A1.20 to A1.25), fixed "energy is lost" and the chebyshev diagonal figure; rung 3 right |
| 2026-10-08 | Lessons of Tiers 2 to 6, re-review | 3 | pass, merged (b0c4daba) | the four fixes checked sound; reviewer sized the planets' mutual pulls (Jupiter on Saturn 4.6 per mille at conjunction), merged main twice (negative mass, Leibniz, Mars Orbiter, 3D rotation, contact-point bend); open: STACKED_BALL_DROP at 1 ms Euler reads 13.2 ± 2.6 m/s and 9.17 ± 3.6 m (0.1 ms gives ± 0.31 m); rung 3 right |
| 2026-10-08 | The tides, round 3 | 4 | pass, merged (09cc8856) | re-opening 15 (A5.43) sound: pulls by G M (IERS/GRAIL ranges), month's end ±0.00053 m, Richardson an estimate, slow month test rerun and passed (16.5 min); reviewer fixed S2/M2: the omitted solar perturbation of the Moon's orbit carried as a 1 % estimate in the ratio's range (0.4643 ± 0.0046), verdicts unchanged (undecided, factors of 1.4 to 3); rung 4 was right for a re-opening across engine and scene |
| 2026-10-08 | Tier 5 estimate trust flag, round 3 (turn limit A5.31) | 4 | fail | earlier findings met (velocities read, ½ derived, SATELLITE_EULER's false flag stated, Verlet close passes flagged, the sweep a test: 147 runs, no miss before its flag; 32/92 false flags stated); tests pass; but tools/turn_radius.py samples 25 eccentricities and 8000 places in floats with golden-section refinement, no outward rounding and nothing between samples or at e → 1, while tier5.md and A5.31 state ρ ≥ 0.7591/κ as proven; the hyperbola's H = ±iψ + 2πik dropped unargued; Cauchy step needs h < ρ/2 strictly; merge with main conflicts in tier5.md and the guide; the third fail of the chain (rounds 1 and 2 at rung 3): to the owner |
| 2026-10-08 | Newton's world: predictions, round 3 (Halley as Clairaut made it, Mercury, Cavendish, A5.29) | 4 | pass, with fixes, merged (ca37ed4e) | earlier notes met (shoot to Halley's 1607, the 76-year set labelled the double count, Mercury in quadrature, Cavendish's slip); sigma 131.9 d sound as a labelled estimate (his 1607 errors vs SAO/1607 propagated through the shoot, node 2.05 deg carries 126 d) and now named a weak test (3 sigma = 396 d); Sagan and Druyan's 13 April labelled secondary, unread; the trial's 0.66 d stated open; the hindsight runs' missing sigma put on the fitted orbit; merged main twice (tides: the 'left for later tiers' section kept for the precession alone); open: A5.31 is now Halley's, so the trust-flag branch's turn limit must renumber; tier5.md treats Cavendish three times, to unify; rung 4 right |
| 2026-10-08 | Tier 5 Neptune, historical prediction and inverse problem | 4 | pass, with fixes, merged (7d8ea17c) | Galle's place reduced at Le Verrier's 33.06 AU explains the 5.6′ gap; four axes shown; FAMILY_STEP 0.011 to 0.042; drift 16.8°, remainder 3.3°, valley 0.461″; merged after the predictions, main merged in (datasets, presets, long_runs kept both) |
| 2026-10-08 | Tier 5 historical batch B3 (Newton's moon test, Schiehallion, Newton's mountain) | 4 | pass, with fixes, merged (f1f6cd01) | Prop. IV's Sun factor and the hemisphere's (2π/3) G ρ a checked; fixed: Hutton's 4½ rested on an exact-taken stone of no σ, now a statement (undecided), the measured ratio 1.792 ± 0.049 held and the deflection row the decided test (7.0σ at the nearest); 5.535 traced to 5513.39 kg/m³ over water 0 to 40 °C and written so in Schiehallion and Cavendish texts; rock asked 3076 ± 84 kg/m³ |
| 2026-10-08 | Vector audit 1 (rows 1-4, 35, 36, 47, 53; Vector.map, re-opening 11) | 2, reviewed by Sonnet | pass, merged | rewrites read as the theory; exceptions (rows 2, 3, 47) honest; propagation rows for 359 presets identical at displayed precision, the 1-ulp chain speed is the centre-of-mass jump in a .3g text, no range; long tests left to a Haiku verifier; rung 2 was right |
| 2026-10-08 | 3D views for frame changes (frame stack, merry-go-round and turntable Foucault stacked) | 2 (Haiku max), reviewed by Opus | pass, with a fix, merged (9805ddfd) | viz reads only simulation.readings (frame_axes, sample_times, frame_path); stack_axes A6.13 checked both ways; explainer numbers (x′ at 0.5 and 1.5 s, k = 28.64, ω₀ = 2.0227, bearings 94.06° and 188.11°, Coriolis 0.80 N) verified; screenshots show a straight ground world line, the spiral, the twisting sheet; fixed a doubled unit; open: labels overlap near the slice, Tier 2 elevator, Blumenau/Observatoire and Tier 7 not stacked; dynamics viz tests left to the verifier; rung 2 right |
| 2026-10-08 | Mechanical: emphasis sweep, round 3 | 2 | pass, with fixes, merged (2e98dc3a) | word diff against main shows only markers and the "At t = X s," moment; fixed: 24 test modules still read the old labels (round 1 repeated), the book subtitle turned into a ## part and the book not rebuilt, capitals after moments; strip_emphasis run on what main added since |
| 2026-10-08 | Presets and explainers (the collisions catalogue, Tiers 4, 7, 9 and a universe), merge after the sweep | 3 | merged (9226c2b2) | main merged in (about 330 commits): code conflicts additive (evidence.py, tier7.py, both sides kept), Tier 4's table took main's links plus the branch's two rows; NEWTONS_PENDULUMS renamed "Newton's ten-foot pendulums" apart from Tier 4's NEWTONS_PENDULUM_COLLISIONS; no substance changed |
| 2026-10-08 | Sandbox controls, Tier 8 Constraints section, merged after Tier 8's rework | 2 | pass, merged (81cbd40d) | resumed from the save; reviewer fixed a silent clash: two readings.constraints after merging the rework, the section's renamed constraint_settings; 14 control tests, Tier 8 readings, architecture and style pass; set_error_frame still to add as a control; rung 2 right |
| 2026-10-08 | Book port fix, Tier 7 reaction λ (row #12) | 2 (Haiku max), reviewed by Opus | pass, merged (36b67b7b) | port mirrors impulse.py's inverse_effective_mass and solver.py's apply_impulse term by term, λ over 0 to 2 in the Deno cases; test_book passes |
| 2026-10-08 | Preset correction, STEEL_ROD_PUSHED (row #17) | 2 (Haiku max), reviewed by Opus | pass after a reviewer rework, merged (73f81048) | the 1/19 m chain is a 1.053 m bar (departure 19.48 µm above the 1 m bar's ½aτ² = 18.49 µm), so the book was right and the brief's premise wrong; reviewer rebuilt the bar as 20 cells of 5 cm, k = EA/a exactly (far mass 188.46 ± 1.9 µs, departure 17.68 µm); for the book session: Ch. 14 l. 274 and dossier 14 and Ch. 19's aside (watch, crossing ratio 0.000202) now quote this run; a physics call like this needs rung 3 |
| 2026-10-08 | Data correction, Millennium Bridge on Dallard 2001 (row #18) | 2 (Haiku max), reviewed by Opus | pass, with fixes, merged (5aef8fee) | fixed: retrofit counts from sources read (37 viscous: Taylor Devices, Newland; TMDs "over 50", 26 pairs vertical: Manchester citing Dallard; lateral count dropped as untraced; "in excess of 20%" from the synopsis); crossing times named as the envelope's; a bold marker in DATA.md |
| 2026-10-08 | Preset correction, STACKED_BALL_DROP step to 0.1 ms | 2 (Haiku max), reviewed by Opus | pass, with fixes, merged (0772025b) | numbers checked by reruns (0.1 ms: 13.2181 ± 0.23 m/s, 9.15583 ± 0.31 m; 0.05 ms: 13.2172 ± 0.11, 9.15452 ± 0.15); the ± 0.31 m is Euler's 0.22 mm position range (not 0.3 mm) inflated by the range arithmetic counting d four times in the elastic formula, while the point value is converged to 1.3 mm; texts fixed to say so; open: a dependency-aware range for the line of centres (Tier 4 re-opening) would tighten the bound; reconciled with main's emphasis sweep; rung 2 right |
| 2026-10-08 | Tier 7 billiards and PUSHES_ON_TWO_LINES, merge (reviewed at 5c7c4013) | 3 | merged (e96b1b92) | A7.5 and A4.3 kept together in solver, declared, rows, contacts (each check cites its own id; k from the line's lever arms times λ); both bends' tests pass; Tier 6 and 7 re-openings renumbered (4) with their references; stale "negative mass colliding left for later" now points to NEGATIVE_MASS_COLLISION |
| 2026-10-09 | Small fixes on main: REVERSED_GAS moment, A7.22 row in tier7 notes (5397b826) | Haiku, reviewed by Opus | pass, merged (1d11e13b) | the 160 ps sentence restates the 80 ps row (4.82 meetings, 2.78 σ rms, 11.9 σ largest, 1 disc proven back), true of the run; the A7.22 row matches the registry word for word; rung right |
| 2026-10-09 | Tier 8 sandbox, set_error_frame drop-down (5032abf1) | Haiku, reviewed by Opus | pass, merged (33f3aea1) | viz makes the Scene call only, imports no engine; tooltip and labels say what Scene.set_error_frame's docstring says; the test checks the call, the reading, and the refusal after a run begins (A8.22); rung right |
