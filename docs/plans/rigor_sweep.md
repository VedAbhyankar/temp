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
