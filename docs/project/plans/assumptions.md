# Plan: the assumptions, documented, enforced and explored

Written 2026-11-30 for owner note 155. The registry (`physics/assumptions/`, one module a tier) holds 464 assumptions
in 40 files. Each has an id, a title, a statement, the code that enforces it and the tests that check it, and every
one names both. The owner's judgement is that the set reads as cluttered, unstandardised and scattered, and the
audit of 2026-11-30 agrees:

- the statements run to a median of 63 words and a maximum of 474, and 157 are over 80 words, because proofs and
  history sit in them;
- no field gives the kind of an assumption. An idealisation (a point mass) sits beside a numerical choice (the step
  size) and a limit of scope (no forces in Tier 0). A convention (right-handed axes) and an invariant (dimensions) sit
  there too;
- no assumption states its limit: where it stops holding, by how much and at what scale;
- the bends live apart from the assumptions, in `simulation/universe.py` (29 on `main`, 34 with Stop 1). Only one
  assumption has the mark that creative mode can lift it (`creative_mode.md`);
- the code outside the registry cites about 22 ids nowhere.

## 1. One record per assumption

| Field | What it holds |
|---|---|
| id | `A<tier>.<n>` as now; ids are never renumbered, since code, tests, notes and the book cite them |
| kind | one of: idealisation, numerical, scope, law, convention, invariant (section 2) |
| title | eight words or fewer |
| statement | one or two sentences, 40 words or fewer; proofs and history move to the tier's notes with a pointer |
| limit | where it stops holding, as a quantity the scene can read: the dimensionless margin (v/c, dt over the shortest time scale, the body's size over the distance) and the size of the error past it, with its source |
| enforced by | the code that checks it, each place citing the id on the line of the check (verified by the lint, section 3) |
| checked by | the tests |
| bend | none, with the reason; or the bend: its kind (number, range, choice, switch, per axis), our universe's value, the allowed range, when it may change; the registry of `simulation/universe.py` is read from these records |
| lift | held in every mode (an invariant: dimensions, ranges), or liftable in creative mode (`creative_mode.md`) |
| shown by | the presets that show it holding, bent and broken (the family's breakdown and alternate universe) |
| book | the section that introduces it |

## 2. The kinds

- Idealisation: a model simpler than the world, with a limit (point mass, rigid body, instant action, the uniform
  field). The sandbox shows its margin live.
- Numerical: a choice of method (step size, integrator, the arithmetic of ranges). Its limit is an error bound.
- Scope: what the tier leaves out and refuses (Tier 0 has no forces). A later tier lifts it.
- Law: a law taken as given (the inverse square, momentum kept). Bent in the alternate universes.
- Convention: a choice with no physical content (right-handed axes, the sign of work). Bending it changes no
  observable, and the sandbox states it.
- Invariant: dimensions and ranges. Held in every mode; not bent and not lifted.

## 3. The tools

- `tools/assumptions.py lint`: every record has every field in its form. Every `enforced by` place exists and cites the
  id on its line. Every id cited in the code has a record. Every bend in `simulation/universe.py` has its record. Zero
  findings is a gate of each stop.
- `tools/assumptions.py page`: builds `docs/lab/assumptions.html`, one page with a search and a filter by tier and kind.
  Each record has its limit, its bend and links to its presets, its code and its section of the book. A local file built
  by the script.
- The tier notes keep the long statements and proofs moved out of the records.

## 4. The sandbox: exploring the assumptions

One Assumptions panel (`viz/assumptions_panel.py` and `viz/universe_panel.py` together) shows the assumptions of the
scene in view. It reads the active set from the checks of the run (each `enforce` call records its id), and groups them
by kind.

Each row shows its state (holds, bent, lifted, failed at t = ...). It shows its limit with the live margin of
the scene (v/c = 3.3e-8, dt over the period = 1e-3). It has a control where it bends (a switch or a slider). It links to
its explainer and its section of the book. A bend there is the Scene call `scene.bend(id, value)`, and the program of
the scene records it (`bend A0.8 off`). Creative mode is one switch above the list.

## 5. The sprints, granular

1. The schema in `physics/assumptions/tier0.py` (the new fields of the `Assumption` class, with defaults that fail the
   lint). Then the lint, on Tier 0 only.
2. Tier 0's 27 records rewritten to the schema, long text moved to the tier notes, lint at zero for Tier 0. Read by
   the coordinator before the next tier.
3. Tier 1, then the tiers in groups of about three. Each group is a sprint, and ends with the lint at zero for its
   tiers.
4. `simulation/universe.py` reads its bends from the records; the duplicated fields go.
5. The page.
6. The sandbox panel: the active set, the states, the margins, the controls; the programs' `bend` line.
7. Creative mode's liftable classification, tier by tier, with the kinds deciding most of it.
