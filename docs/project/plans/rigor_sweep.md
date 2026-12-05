# The rigour sweep

Written 2026-10-13 by the coordinating session from the owner's order of that night (`owner_notes_2026-10-11.md`,
item 74). The sweep comes before every other piece of work. No tier, preset, lesson, road-tree node, world or merge
of an unswept branch proceeds until the sweep's gate (section 5) passes for the code it touches.

## 1. The standard

The owner's words: the rigour, accuracy and precision of the mathematics and physics, and the project's paradigms on
error tracking, least counts and dimensional accuracy, are paramount. No deviation is tolerated unless the owner
approves it explicitly after a detailed inquiry, or a historical source itself gives no uncertainty (then the entry states that, with the source).

Stated as checkable rules:

1. Every number the engine computes is a proven enclosure (a `Quantity` with its range, or the type the theory's
   object needs: a complex disc, a vector, an operator) or a labelled estimate whose label names why it is an
   estimate and how large it can be. No bare `float` crosses a function boundary in `engine/` or `simulation/` as a
   physical or mathematical result.
2. Every quantity carries its dimension, checked at each operation.
3. Every measured figure carries its source, its least count or printed uncertainty, and the convention of that
   uncertainty, in a dataset record in `simulation/datasets/` (historical data above all), and the code reads it
   from there.
4. Every mathematical object the theory uses is a type, and every operation the theory uses is a named function,
   used everywhere it applies: sets and intervals, the real line with outward rounding, limits, series with their
   remainder bounds, derivatives, integrals with their error bounds, ordinary and partial differential equations with
   their error analysis, complex numbers, vectors, tensors, linear operators and their spectra, the Fourier transform,
   groups and their representations, fields on grids, probability, statistics and the random streams.
5. Every physical law is a named function or a typed object, with the assumptions it stands on.
6. Every assumption is enforced in code on the line of its check, citing its id, and raises an exception that names the
   assumption when it fails, wherever a check is possible. Where no check is possible, the registry says why. The check
   is the one named function `enforce` (`creative_mode.md`, sections 1 and 5): in our universe it raises. In creative
   mode a check whose kind is not `HELD` is recorded and shown, and the run goes on.
7. Every truncated theory carries its model error (`docs/guides/data.md`, "A model's own error").
8. Every tolerance in the code is derived (from a proven bound, a rounding analysis or a stated model error) and names
   its derivation on its line. A bare `1e-12` is a defect.
9. The book records all of it: every piece of mathematics the engine uses, with its definitions, theorems and proofs
   in full, however long (the Fourier transform and its inversion, the error bounds of each quadrature and integrator,
   the spectral theorem, the exponential map of a Lie group), so the book is complete in itself.

## 2. The inventory (the sweep's first sprints)

A tool, `tools/rigor_audit.py`, built first, scans `engine/` and `simulation/` on `main` and on every open branch and
writes `docs/notes/RIGOR_AUDIT.md`, one row per finding, by rule:

- bare floats: arithmetic on `float`, `complex`, `math.*` results returned from engine functions without an enclosure;
  `complex` used anywhere; `math.cos`, `math.exp` and kin outside the mathematics types' own implementations;
- tolerances: numeric literals used in comparisons (`< 1e-12`, `abs(x) > tol`) without a derivation comment;
- data: numeric literals of physical figures in code outside `simulation/datasets/`; dataset entries lacking a
  source, an uncertainty or its convention;
- assumptions: `# A` citations whose line does not raise or refuse; registry entries with no enforcing line;
- operators: duplicated implementations of one operation (DFTs, gradients, quadratures, root-finders) across tiers;
- units: functions taking or returning plain numbers for dimensioned quantities.

Its output is the sweep's backlog. The audit tool's own rules are reviewed by Opus before the backlog is trusted.

## 3. The order of the fixes

1. The mathematics, from the bottom: the real line and intervals (Tier 0's `Quantity`, audited first: its outward
   rounding, its functions, the special functions it lacks), then calculus and analysis (named derivative, integral,
   series and root-finding operators with proven bounds, each replacing every ad hoc copy), then complex numbers
   (`mathematics_advanced.md` 2.1), linear algebra and operators (2.2), the Fourier transform with its proof (2.3),
   differential equations (the integrators' error bounds stated and enforced), probability and statistics (the random
   streams, σ, χ², the jackknife, each a named function with its derivation), groups (2.4), fields (2.5), gauge
   links (2.6).
2. The physics, tier by tier from 0 upward on `main`, then the open branches 14a to 19 before any of them merges:
   each finding of the inventory fixed, each law a named function, each assumption raising.
3. The data: every historical figure moved into a dataset record with source, least count and convention, and read
   from there.
4. The lessons and the book: every passage that states mathematics records it in full, with its proof. The book's
   appendices hold the mathematics the chapters use (the book session owns `docs/book/`; the coordinator relays the
   list).

## 4. How the work is done

Sprints of 5 to 10 minutes, at most seven agents, as before (`.claude/skills/delegation/SKILL.md`), with two changes for
the sweep: every mathematics sprint is reviewed by Opus with the proof checked line by line. And every fix lands with a
test that would have caught the defect.

Refusals (owner items 81, 88 and 89; `creative_mode.md`). Once `creative_mode.md` C1 lands, every new refusal in
`engine/` and `simulation/`, in a fix sprint or a new tier, is written as one call `enforce(id, holds, message, error,
lift=kind)`. A bare `raise` is a defect:

- `id` is a string literal naming a registered assumption; `holds` is True, False or `UNDECIDED`, from `decide(a,
  relation, b)` (C2) wherever a range decides the condition, and a plain boolean where a setting, a count or a type
  decides it; `error` is the class the refusal raises in our universe. A line that tests two conditions is two calls.
- The kind is named on each line, by the criterion of `creative_mode.md` section 2, and the review checks it: `HELD`
  where the check protects a dimension or the vector shape that carries one, where the proof of a range computed past
  the line uses the condition, or where the computation past the line has no meaning for a refused value (a division by
  a range holding zero). Else `INPUT`, `PRECONDITION` or `EVENT` (section 3 of that plan).
- A bend's allowed values follow item 88 (4): a limit that comes from an assumption, a law or a model is a call of kind
  `INPUT` or `PRECONDITION` and goes when its assumption is lifted. A limit that protects a proven range, a dimension or
  a computation with meaning is a `HELD` call and holds in every mode.
- A branch the ranges leave undecided (contact or none, stick or slip) follows item 89: the step is subdivided and
  decided again. Where the inputs' own ranges still leave it open, the run carries every outcome under the range that
  covers them all, in every mode. `enforce(id, UNDECIDED, ...)` is written only where no covering range has meaning.
- The `liftable` slot of each id is set by its tier's classification sprint (C14); the sprint that routes the
  refusal leaves it.

The sweep's eight "ids on every refusal" sprints are written in this form and wait for C1 and C2: Tier 1's Sprint
9, Tiers 2 to 4's Sprint 1, Tier 6's Sprint 2, Tier 7's Sprint 1, Tier 8's Sprint 1, Tier 9's Sprint 3, and the
functions' S7 and S8 (`creative_mode.md`, section 5). The audits of Tiers 10 to 19 write theirs in this form from the
start.

## 5. The gate

A tier's code passes the sweep when `tools/rigor_audit.py` reports no open finding for it, or each remaining finding
carries the owner's written approval (in `docs/project/plans/owner_notes_*.md`, by item number) or the note that the source
gives no uncertainty. The branch tiers (13a's later slices, 14a to 19) merge into `main` before this gate, each by
its own merge gate in tier order (owner item 110): the first rule of section 1 kept for every number shown, its audit's
findings open sprints on `main`.

## 6. What waits

Everything else: new tiers and slices, the worlds plan's rules and pilots, the road-tree's lanes, the merge train
past Tier 13a. The book session's work on chapters waits on the mathematics appendices the sweep defines.

## 7. Coverage: every tier, every layer

The order of the work across this table is the sliding window of `archive/window.md` (item 100).

Added 2026-10-13 (afternoon) at the owner's word: the sweep covers the whole scope, Tiers 0 to 19 and every layer of
each, and none is dropped. A tier passes the gate (section 5) only when every layer below is swept for it. The tool
counts are `docs/notes/RIGOR_AUDIT.md`'s on `main` (R1 to R6 together); the branches' counts come from `--all-refs`.

The layers of a tier: its engine package; the simulation code that enforces its assumptions and builds its systems. Its
presets and explainers; its dataset records. Its lesson (`docs/notes/tier_notes/`), walkthrough and guide page. Its
chapters of the book (the book session's, relayed).

| Tier | Engine (tool findings on main) | Opus audit | Fix sprints | Other layers |
| --- | --- | --- | --- | --- |
| 0 | 60 | `docs/notes/rigor/archive/tier0_quantity_audit.md` | F1 to F12: all on main (F12c merged, checked 2026-10-19); P1 merged 2026-10-19 (`5f975aff`, the kinematics' soundness run holds on 300 boxes, no defect); open: F11 (kind 2: Q37, Q38 refuse valid inputs; the unified exponential module of section 5 of `elementary_functions_audit.md` is not yet on main: F11 waits on it), P2 merged 2026-10-19 (`9b977c15`, the five kinematics refusals through `enforce`; the simulation's A0.22 to A0.47 lines open); P3 merged 2026-10-19 (A0.17 liftable on its proof, and the rate law's bound made sign-safe, a kind 1 defect the lifted case would have hit); P4, P15 and P16 found on main (checked 2026-10-19: the uniform field's model error, `compare`'s model error, the reading `model_errors`); P5 merged 2026-10-19 (`rigor/g0-p5r`, the nine `-9.8` literals of `tier0.py` the Earth's pull, one object per scene (A0.20), each fall with the uniform field's model error; the older `rigor/g0-p5` superseded); open: P6 merged 2026-10-19 (A0.2 in the form of `discrete_to_continuous.md` section 1, enforced by both steps; the notes' passages table), P13 merged 2026-10-19 (the notes' measured rows and cost line re-read from the runs), P14 merged 2026-10-19 (`rigor/g0-p14r`, every Tier 0 explainer's figures re-read from its runs, the Earth's and the Moon's pulls from the planet record in the thought presets; Jupiter's −24.79 m/s² stays a literal, no Jupiter record), P7 to P10 and P12 (kind 3), P11 (kind 3: the applet's radius table is an enclosing sum, and its range is right) | not begun |
| 1 | 50 | `docs/notes/rigor/archive/tier1_vectors_audit.md` | 1 to 7 and the G8 matrix sprints on main (checked 2026-10-19: 1 to 4, 5, 6, 7 in code); 8 to 10, 11, 12 not checked; Pass 1 P1 to P19 mostly on main; open: P12 (kind 2), P13, P19 | not begun |
| 2, 3, 4 | 31, 15, 27 | `docs/notes/rigor/archive/tier2_4_audit.md` | 1 to 17: 1 to 6, 8 to 11, 13, 14 on main (checked 2026-10-19); open: 7 (registry, kind 2), 12 (the contact's model error, reverted once, kind 2), 15 (the bath's model error, kind 2), 16 (kind 2: the rocket's log sits in `simulation/`), 17 (kind 2); Pass 1 P5 partly done 2026-10-19 (`simulation/datasets/robins.py`: the deduced speed 1641 ft/s, least count; the ball and pendulum figures wait for the page images) | not begun |
| 5 | 203 | `tier5_calculus_audit.md`, `tier5_lohner_audit.md`; pass 1 `tier5_pass.md` | S1 to S15, L1s to L8s; S2, S13 merged; P1 to P39 | not begun |
| 6 | 75 | `docs/notes/rigor/archive/tier6_audit.md` | 1 to 12; 1, 4, 5 merged; D2 decided by item 82 | not begun |
| 7 | 76 | `docs/notes/rigor/archive/tier7_audit.md` | 1 to 14; decided by items 89 to 91 | not begun |
| 8 | 152 | `docs/notes/rigor/archive/tier8_audit.md` | 1 to 18; decided by items 89, 91; 16 after Tier 5's L2s to L6s; the numbering failure on main (A8.24 out of order in the engine registry) fixed, merged 2026-10-19 (`f6bfcf29`) | not begun |
| 9 | 110 | `docs/notes/rigor/archive/tier9_audit.md`; functions S5 merged, S11 later | 1 to 17; decided by item 92 | not begun |
| 10 | 94 | `docs/notes/rigor/archive/tier10_audit.md`; functions S4 merged, S11 later | 1 to 18; questions to the owner | not begun |
| 11a | 100 | `docs/notes/rigor/archive/tier11a_audit.md`; functions S1 merged, S12 | 1 to 21; 1 in review; questions to the owner | not begun |
| 11b | 77 | `docs/notes/rigor/archive/tier11b_audit.md` | 1 to 17 and on; 2 (a moving magnet's field, D1) in review | the lesson missing on main; six presets (2026-10-18) |
| 11c | 125 | `docs/notes/rigor/archive/tier11c_audit.md`; functions S3 merged | 1 to 19; questions to the owner | not begun |
| 11d | 172 | `docs/notes/rigor/archive/tier11d_audit.md`; functions S12, S18, S19 | ordered sprints; questions to the owner | not begun |
| 12 | 351 | `docs/notes/rigor/archive/tier12_audit.md`; functions S13 | ordered sprints; questions to the owner | not begun |
| 13a | 41 | `docs/notes/rigor/archive/tier13a_audit.md` | ordered sprints; questions to the owner; the branch merged 2026-10-16 (item 110) with Ghia in a record and the flows labelled estimates, B1 to B4 open (section 6.1) | not begun |
| 13b | 77 | `docs/notes/rigor/archive/tier13b_audit.md`; functions S6 merged, S13 | ordered sprints; questions to the owner | not begun |
| 14a | main (2026-10-16) | `docs/notes/rigor/archive/tier14a_audit.md`, D1 to D20 | the records (D9, D10's voltage) and the estimate labels done at the merge; the rest open, the Complex type (2.1) first | not begun |
| 14b | main (2026-10-16) | `docs/notes/rigor/archive/tier14b_audit.md`, D1 to D15 | D1, D2's label, D3, D6's lines, D7's label done at the merge; the rest open, D2's proven enclosure first | not begun |
| 14c | main (2026-10-16) | `docs/notes/rigor/archive/tier14c_audit.md`, D1 to D18 | D6, the labels of D3, D11, D12, D13 and the registry rows done at the merge; the rest open | not begun |
| 14d | main (2026-10-16) | `docs/notes/rigor/archive/tier14d_audit.md` | its gate review's fixes in (lane B); the rest open | not begun |
| 14e | main (2026-10-16) | `docs/notes/rigor/archive/tier14e_audit.md`, decided by items 96 to 99 | its gate review's fixes in (lane B); the rest open | not begun |
| 15a | main (2026-10-17) | `docs/notes/rigor/archive/tier15a_audit.md`, partial | D1, D7's label and D8's wording done at the merge; the rest open, D9 first | not begun |
| 15b | main (2026-10-17) | `docs/notes/rigor/archive/tier15b_audit.md`, partial | D5's and D7's labels and D12's records done at the merge; the rest open, Sprint 5 first | not begun |
| 15c | main (2026-10-17) | `docs/notes/rigor/archive/tier15c_audit.md`, partial | D1 fixed, D3 and D14's registry by the foundations lane; D5, D7, D8 labelled at the merge; the rest open | not begun |
| 15d | main (2026-10-17) | `docs/notes/rigor/archive/tier15d_audit.md`, the tool's rows | the figures moved into the record at the merge; section 3 open; Opus audit queued | not begun |
| 16a | main (2026-10-17) | `docs/notes/rigor/archive/tier16a_audit.md`, the tool's rows | the registry rows, the edition and the labels done at the merge; 2.1 and 2.3 first | not begun |
| 16b | main (2026-10-17) | `docs/notes/rigor/archive/tier16b_audit.md` | lane B's labels; the records (levels, Lamb shift, anomaly) at the merge; the rest open | not begun |
| 17a | main (2026-10-17) | `docs/notes/rigor/archive/tier17a_audit.md`, the tool's rows | lane B's labels and records; the rest open | not begun |
| 17b | main (2026-10-17) | `docs/notes/rigor/archive/tier17b_audit.md`, the tool's rows | lane B's labels and records, the registry row at the merge; the rest open | not begun |
| 17c | main (2026-10-17), engine and tests | `docs/notes/rigor/archive/tier17c_audit.md`, the tool's rows | the notes and presets a sprint; the rest open | not begun |
| 17d | main (2026-10-17) | `docs/notes/rigor/archive/tier17d_audit.md`, the tool's rows | lane B's model errors and records; the tree-level Γ_inv row's model error and the rest open | not begun |
| 18a | main (2026-10-17) | `docs/notes/rigor/archive/tier18a_audit.md`, the tool's rows | lane B's age record and labels; the rest open | not begun |
| 19 | main (2026-10-17) | `docs/notes/rigor/archive/tier19_audit.md`, the tool's rows | lane B's records and labels; the rest open | not begun |
| `simulation/` (shared) | 1260 | queued, split by module after the tier audits name their enforcing lines | | |
| `simulation/datasets/` | 122 | `wip/rigor-datasets` (St Paul's) waiting; the rest queued | | |
| `simulation/presets/` | 289 | queued, tier by tier with each tier's audit | | |

The elementary functions are audited across every tier at once (`docs/notes/rigor/archive/elementary_functions_audit.md`, S1 to
S24), and every mathematical operation is located in `docs/notes/rigor/archive/operators_inventory.md`.

Rear lane, 2026-10-19 (window round 1, groups 0 | 1 | 2 to 4): the kind 1 findings reachable in these groups are closed (the Tier 0 quantity and calculator defects, the Tier 1 range fixes, the Tier 2 to 4 dimension and log checks), with two exceptions, the Robins record (P5, merged in part) and the Tier 4 preset's 500 m/s, 0.02 m/s below the record's range, which is a preset change awaiting its explainer. The window does not slide: group 0 still has sprints it can do (F11, P2 to P16).

The order. Opus audits run in tier order into the free agent slots beside the mathematics fixes, since an audit only
reads. Each audit's fix sprints then wait for the mathematics they stand on (section 3, item 1) and run in tier order.
The branches 14a to 19 are audited after 13b, and their fixes land on their branches before any of them merges.

Parallel work. Audits only read, so they run across tiers at once. Fix sprints in different tiers run at once when they
touch different files. They wait where they share one: Tier 0's `quantity.py` (F12 changes the representation every tier
stands on, so F12 runs alone in its stages), the shared registries and `simulation/scene.py`, and the function families
of the unification (S9 onward). Merges go in tier order. The limit is seven agents at once (the owner's rule of
2026-10-12).

## 8. The backlog gathered on 2026-10-19

Taken by the rear lane in the window's order, each a sprint of its own:

- The switch between a plane and space (owner note 128): every preset family switched both ways (A1.14), its
  readings and views checked, and the 3D view judged against the 2D one.
- `tests/test_viz_sandbox.py::test_the_ball_drop_built_by_hand_lands_exactly_as_the_presets_does` fails on main:
  BALL_DROP now falls along y on the planet's pull (P4), and the hand-built ball still falls along x.
- The 14a tests take 76 minutes since every preset carries its step's bound through disc arithmetic: a case for the
  restructuring's numerical backend, measured here first.
- Every tier's audit gains the question of `discrete_to_continuous.md` section 2 (owner item 86): each passage from
  discrete to continuous named as an assumption, its criterion computed on the line of its check, its model error
  carried. On main on 2026-10-19 only A0.2 (Tier 0) is enforced. The table's other twelve passages are open.
- Tier 14d.2: the box's sum over states taken as an integral has no named criterion or model error (the review of 14d.2,
  2026-10-19). The trap's finite-size shift is the model to follow.
- Explainers on main whose "At t =" lines fail the phrasing check: NEWTONS_DROPS, NEWTONS_BLADDERS, SKYDIVER (Tier 9's presets, simulation/presets/tier9_drag.py).
- Two tests call `math.fma`, which Python 3.13 has and the project's 3.11 lacks: guard them or replace the call.
- The record SUN_BENDS_LIGHT and docs/book/OUTLINE.md give VLBI's γ as 0.99983 ± 0.00045 from Lambert 2009; the
  figure is not in that paper's accepted text (the book lane's reading of 2026-10-20). Trace the figure to its
  source or replace it with Lambert's Table 1, and rerun the comparisons that use it.
- Tier 14b.4 (helium): the 1.516 eV gap between the product-of-orbitals estimate and NIST's total binding energy is
  carried as the model's own error, which docs/guides/data.md excludes (a residual cannot be the source of the error it is
  judged against; the review of 14b.4, 2026-10-20). Replace it with a sourced estimate of the correlation energy
  (Hylleraas's or a modern variational value, read) and judge the gap against that.
- Tier 14a.3: the run's tunnelling transmission sits 5.5e-9 below the lattice's exact 0.1958371269. The residue is
  unexplained (the inside weight left at the run's end, 3.98e-9, is the likely cause; a run to 3 t_s would test it).
- A body on an orbit in the relativistic Scene (15a.2's GPS satellite): the per-step declared error is carried
  forward as a plain range and grows from 9.3 m at 60 s to 1e6 m after 25 steps, the wrapping effect. The orbit
  needs the enclosure Tier 5 uses for its orbits (Lohner's method, `tier5_lohner_audit.md`) before a day-long run
  can carry its range.
- Tier 17d.3: the octet's model error takes Λ_χ = 1.2 GeV as a labelled estimate with no source read, short of
  docs/guides/data.md's sourced-estimate rule (the review of 17d.3, 2026-10-20). Read a source for the chiral scale, or
  derive the error from the octet's own SU(3)-breaking parameter.
- Tier 13a.3 (the Poiseuille channel): the outflow corrector places the Dirichlet ghost a full place from the cell
  centre where it sits half a place away, leaving a divergence (0.026 per second at Re 5 in the cylinder's run). Fixed
  in 13a.5's cylinder. The channel needs the same fix in a logged re-opening of 13a.3, its figures rerun.
- Tier 17a: the record CASIMIR holds no force points from Lamoreaux 1997, so 17a.2's sphere–plate force has no
  measurement beside it. Read the paper's figure or table and enter the points with their σ and his ± convention.

## 9. Closed at stop 1 (2026-11-30), with the evidence

- Tier 1's sine of an interval (closed at stop 1, 2026-11-30): `angles.sin` over [1.0135, 1.7948] returns [0.84868817, 1.0], the monotone pieces and the extremum (tier1.md re-opening of 2026-10-21). Evidence: the Tier 0 and 1 run of 2026-11-30, tests/test_tier0_* and tests/test_tier1_* (-m "not slow"): 429 passed, 2 xfailed, including tests/test_tier1_vectors.py.
- tests/test_tier11d_bench_presets.py::test_a_charge_at_eight_tenths_c_in_n_2_leaves_a_cone (validated at stop 1, 2026-11-30): the test passes on the stop's branch (1 passed in 1.17 s). Its earlier failure is no longer reproduced; the cause's commit is not recorded.
- Jupiter's −24.79 m/s² (closed at stop 1, 2026-11-30): `ONE_MEETING_ON_THREE_WORLDS` takes Jupiter's pull from the record, `surface_pull("jupiter")` = 24.7865 ± 0.0084 m/s² (simulation/uniform_field.py, with JUPITER_GM_KM3 and JUPITER_RADIUS_KM in simulation/datasets/galileo_moons.py, NASA's fact sheet). The tier0.md figure −24.79 is that value rounded.
- Tier 0 explainer's "At t = 3.001 s" (closed at stop 1, 2026-11-30): no explainer carries it; THROWN_UP.md reads "At t = 2.995 s", the step that notices the return.
- tier1.md's family table, CANNON_RANGE_TABLE (validated at stop 1, 2026-11-30): tests/test_tier1_families.py passes, and the table names the family as planned with no preset built, so the notes match the code. The preset itself is not built, and the family stays planned.
