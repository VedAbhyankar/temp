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
6. Every assumption is enforced in code on the line of its check, citing its id, and raises an exception that names
   the assumption when it fails, wherever a check is possible; where no check is possible, the registry says why.
7. Every truncated theory carries its model error (`docs/DATA.md`, "A model's own error").
8. Every tolerance in the code is derived (from a proven bound, a rounding analysis or a stated model error) and names
   its derivation on its line; a bare `1e-12` is a defect.
9. The book records all of it: every piece of mathematics the engine uses, with its definitions, theorems and proofs
   in full, however long (the Fourier transform and its inversion, the error bounds of each quadrature and integrator,
   the spectral theorem, the exponential map of a Lie group), so the book is complete in itself.

## 2. The inventory (the sweep's first sprints)

A tool, `tools/rigor_audit.py`, built first, scans `engine/` and `simulation/` on `main` and on every open branch and
writes `docs/RIGOR_AUDIT.md`, one row per finding, by rule:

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
4. The lessons and the book: every passage that states mathematics records it in full, with its proof; the book's
   appendices hold the mathematics the chapters use (the book session owns `docs/book/`; the coordinator relays the
   list).

## 4. How the work is done

Sprints of 5 to 10 minutes, at most seven agents, as before (`.claude/skills/delegation/SKILL.md`), with two changes
for the sweep: every mathematics sprint is reviewed by Opus with the proof checked line by line; and every fix lands
with a test that would have caught the defect.

## 5. The gate

A tier's code passes the sweep when `tools/rigor_audit.py` reports no open finding for it, or each remaining finding
carries the owner's written approval (in `docs/plans/owner_notes_*.md`, by item number) or the note that the source
gives no uncertainty. Merges into `main` of unswept branches are frozen until their tiers pass.

## 6. What waits

Everything else: new tiers and slices, the worlds plan's rules and pilots, the road-tree's lanes, the merge train
past Tier 13a. The book session's work on chapters waits on the mathematics appendices the sweep defines.

## 7. Coverage: every tier, every layer

Added 2026-10-13 (afternoon) at the owner's word: the sweep covers the whole scope, Tiers 0 to 19 and every layer of
each, and none is dropped. A tier passes the gate (section 5) only when every layer below is swept for it. The tool
counts are `docs/RIGOR_AUDIT.md`'s on `main` (R1 to R6 together); the branches' counts come from `--all-refs`.

The layers of a tier: its engine package; the simulation code that enforces its assumptions and builds its systems;
its presets and explainers; its dataset records; its lesson (`docs/tier_notes/`), walkthrough and guide page; its
chapters of the book (the book session's, relayed).

| Tier | Engine (tool findings on main) | Opus audit | Fix sprints | Other layers |
| --- | --- | --- | --- | --- |
| 0 | 60 | `docs/rigor/tier0_quantity_audit.md` | F1 to F12; F1, F2, F3 merged; F12a listed, F12b in review | not begun |
| 1 | 50 | `docs/rigor/tier1_vectors_audit.md` | 1 to 12; 5, 7, 8, 10 merged | not begun |
| 2, 3, 4 | 31, 15, 27 | `docs/rigor/tier2_4_audit.md` | 1 to 17; 2 to 6 merged; 13, 14 decided by items 78, 79 | not begun |
| 5 | 203 | `tier5_calculus_audit.md`, `tier5_lohner_audit.md` | S1 to S15, L1s to L8s; S2, S13 merged | not begun |
| 6 | 75 | `docs/rigor/tier6_audit.md` | 1 to 12; 1, 4, 5 merged; D2 decided by item 82 | not begun |
| 7 | 76 | `docs/rigor/tier7_audit.md` | 1 to 14; questions to the owner | not begun |
| 8 | 152 | `docs/rigor/tier8_audit.md` | 1 to 18; 16 after Tier 5's L2s to L6s | not begun |
| 9 | 110 | `docs/rigor/tier9_audit.md`; functions S5 merged, S11 later | 1 to 17; questions to the owner | not begun |
| 10 | 94 | queued (functions S4 merged, S11) | | not begun |
| 11a | 100 | queued (functions S1 merged, S12) | | not begun |
| 11b | 77 | queued | | lesson and presets missing on main |
| 11c | 125 | queued (functions S3 merged) | | not begun |
| 11d | 172 | queued (functions S12, S18, S19) | | not begun |
| 12 | 351 | queued (functions S13) | | not begun |
| 13a | 41 | queued | | not begun |
| 13b | 77 | queued (functions S6 merged, S13) | | not begun |
| 14a to 14e | branches | queued; `mathematics_advanced.md` 2.1 to 2.3 replace `complex`, tuple matrices, private transforms | | not begun |
| 15a to 15d | branches | queued | | not begun |
| 16a, 16b | branches | queued; 2.3 (the private DFT) | | not begun |
| 17a to 17d | branches | queued; 2.6 (gauge links) | | not begun |
| 18a, 19 | branches | queued | | not begun |
| `simulation/` (shared) | 1260 | queued, split by module after the tier audits name their enforcing lines | | |
| `simulation/datasets/` | 122 | `wip/rigor-datasets` (St Paul's) waiting; the rest queued | | |
| `simulation/presets/` | 289 | queued, tier by tier with each tier's audit | | |

The elementary functions are audited across every tier at once (`docs/rigor/elementary_functions_audit.md`, S1 to
S24), and every mathematical operation is located in `docs/rigor/operators_inventory.md`.

The order. Opus audits run in tier order into the free agent slots beside the mathematics fixes, since an audit only
reads; each audit's fix sprints then wait for the mathematics they stand on (section 3, item 1) and run in tier order.
The branches 14a to 19 are audited after 13b, and their fixes land on their branches before any of them merges.

Parallel work. Audits only read, so they run across tiers at once. Fix sprints in different tiers run at once when
they touch different files; they wait where they share one: Tier 0's `quantity.py` (F12 changes the representation
every tier stands on, so F12 runs alone in its stages), the shared registries and `simulation/scene.py`, and the
function families of the unification (S9 onward). Merges go in tier order. The limit is seven agents at once (the
owner's rule of 2026-10-12).
