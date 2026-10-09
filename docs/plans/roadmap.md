# Roadmap from 2026-10-09: lanes, order, estimates, delegation

Written by the coordinating session (session_01YRRJ5iJAMbo9JD1TUk77Rt) from the owner's notes of 2026-10-07, 08 and
09 (`owner_notes_2026-10-08.md` items 1 to 24, `owner_notes_2026-10-09.md` items 25 to 46). The working system comes
first (item 24); the book follows tier by tier once a tier is stable (item 41).

## Lanes (ten agents at once)

| Lane | Slots | What | Order |
| --- | --- | --- | --- |
| A. Frontier engine and presets | 4 | Tiers 3 to 10 breadth first: the open capabilities (rolling contact, quadratic drag, a pulley, friction that grows with rest, restitution that falls with speed, a free surface), the history batches (B3b Maupertuis, B6, B7), capture and the eccentricity vector, the integrators drawn, A5.32 on hyperbolas, regularization (Kustaanheimo-Stiefel), then 11b to 11d, 12, 13b, 14a | tier order; within a tier by dependency |
| B. The mission | 1 to 2 | `mission.md`: burning mass (Tier 4), J2 and the turning Earth (Tier 5), the atmosphere (Tiers 3, 5), the Sun and Moon from an ephemeris (Tier 5), guidance (a Scene component); presets smallest first, each stage also as a scenario of its own (item 27) | each capability under its own tier as it passes |
| C. Views and graphics | 1 | the shapes library and figure conventions (item 32), the figures directory with scripts per preset (stills, animations, sound), colour as magnitude, height views and projections (items 30, 31), the right-hand rule in Tier 1 (item 29), printing of ranges larger than their midpoint (item 42) | shapes library first, everything else on it |
| D. The book | 1 to 2 | `docs/book/SPEC.md` (item 41: every book note restructured and sharpened), then the rework of stable tiers' chapters (Tiers 0 to 6 first), each with its mathematics section (item 34), motivated sections (33), the defects of item 35, Chapter 10 (36), the source review (38), the discrete and the continuous (23, 28); then the inline code boxes (39) | after SPEC; one chapter per task |
| E. Review | 2 | every branch before `main`; Opus for rung 4 and history, Sonnet for half the rest (below) | as reports arrive |
| F. Small fixes | batched | Haiku: style sweeps, stale numbers, test registration, links | one agent, many items |

The end phase (after Tier 13b and the book's stable chapters): the Pyodide engine in the browser replacing the
JavaScript port (item 43, a spike earlier), composable live-editable causes (45), the dependency map of great
achievements (44), the separated engines and the mathematics library (46), idealized objects and queued events (21),
the history's commit messages (25), the restructuring, the scene language, the platforms.

## Feasibility

| Item | Verdict | How, and the cost |
| --- | --- | --- |
| 45, causes set live ("god mode") | feasible | A `Cause` (a named parameter: a body's mass, a charge, G, a field's strength, the norm of distance) owned by its tier, with one validated setter callable mid-run; a change is an event: the step after it starts a new error frame, so every range stays honest across the jump. `scene.bend` already does this for assumptions; the generalization is one abstraction in `simulation/` and a migration of the existing setters (about 4 builder tasks, end phase; a prototype earlier). Effects (velocity, position) are not causes and are not set. |
| 31, height views and projections | feasible | readings already sample fields on grids (Tiers 5, 11); the 3D view exists (frame views). A height surface from a grid, vectors raised by magnitude, three coordinate-plane projections of a 3D scene each with its height view: about 3 Haiku-max tasks after the shapes library. |
| 30, colour as magnitude | small | one colour scale in viz with its legend; 1 task. |
| 39, inline code boxes | feasible | a marker in the book source (`[[code: engine.tier5.fields.gravity]]`) resolved by `tools/build_book.py` at build time to a collapsed box holding that function's source; 1 task. |
| 43, Python in the browser | feasible | the engine is standard library only, so Pyodide loads it unchanged; about 10 MB once, start-up 2 to 4 s, runs 1.5 to 3 times slower than CPython, ample for applets; one implementation then serves sandbox, book and guide, and the bit-for-bit port test retires. A spike: one preset in a page under Pyodide (1 task). |
| 37, sound | feasible | the standard library's `wave` writes a run's signal (a string's tone, a bell) to WAV; embedded with `<audio>`. |
| 44, the dependency map | feasible, end phase | a data file of concepts, their tiers and presets, and a generated graph page. |

## Estimates (from the observed rates of 2026-10-08 and 09)

Observed: about 30 branches merged in about 16 hours of agent time; an Opus build task 60 to 90 minutes, a review 10
to 20; a usage limit about every 5 hours of full load, lifting after 3 to 5; Opus history and physics builders
finishing a third to a half of a large brief (B3 1 of 4, B5 2 of 7, B2 1 of 6).

| Block | Tasks (build + review) | Agent hours | Calendar, with the limits |
| --- | --- | --- | --- |
| Tiers 3 to 10 complete (lane A) | about 35 | about 45 | 2 to 3 days |
| The mission, capabilities and presets (B) | about 12 | about 15 | inside the same days |
| Views and graphics (C) | about 10 | about 10 | inside the same days |
| Tiers 11a to 13b complete | about 20 | about 25 | 1 to 2 days after |
| The book: SPEC and the rework of Chapters 1 to 12 (D) | about 15 | about 25 | in parallel, 3 to 4 days |
| Tiers 14a to 14c with 15a to 15c | about 30 | about 45 | 3 to 4 days after 13b |
| The end phase | about 40 | about 60 | 1 to 2 weeks |

## Delegation, sharpened by the record

1. Smaller briefs: two or three presets per history task, one capability per engine task, so a task finishes
   inside its budget and the reviewer judges a whole (saves the restarts and the context each restart rebuilds).
2. The Sonnet reviewer share for work below rung 4 rises from one in three to one in two: of five Sonnet reviews,
   four sound passes and one real defect caught, the same as the Opus record.
3. Haiku at rung 2 for sandbox views, figure scripts, test registration, stale numbers and exact-spec fixes: eight
   of eight such tasks passed review. Physics, history and the book stay on Opus.
4. Re-reviews by the same reviewer, resumed with the builder's answer (it keeps its context); fixes by the same
   builder, resumed.
5. At every usage limit, `tools/save_worktrees.sh` (to add: the coordinator's save loop as a script) pushes every
   worktree to `wip/saved/` before anything else.
6. No agent runs the full suite (item 22); reviewers run the architecture and style tests and name the rest for the
   owner's local run.
