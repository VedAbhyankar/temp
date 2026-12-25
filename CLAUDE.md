# Physics Engine From Scratch — Project Instructions

## THE GOAL (2026-12-25, the owner's word; read before anything else)

> "goal isn't to replicate known experiments or to implement just enough to simulate known phenomenon. it's a general
> physics solver or simulator from first principles evolved to include numerical methods"
>
> "rework existing project as needed if needed but the general physics world simulation and solver is the goal."
>
> "if physics defines it and is known then you implement it"

This binds every session on this repository, the owner's Mac session included. Where any rule below, any plan, the
spec or a past decision differs, the goal wins. The full text is `docs/project/GOAL.md`; the plan that maps the engine
onto it is `docs/project/plans/general_solver_rework.md`. In short:

- Theories enter as actions, Lagrangian densities, Hamiltonians, Euclidean actions, or field equations where no action
  exists. The engine derives the equations (symbolic or automatic differentiation) and evolves them.
- Arbitrary worlds: any initial and boundary conditions, any number of bodies, fields and species. Nothing in the core
  knows the name of an experiment.
- Matter and fields couple both ways. One-way couplings are labelled limits with their model error.
- Numerical methods are the general path. Closed forms and presets are opt-in specialisations and checks over it,
  never the base.
- Known experiments are checks, not targets. A preset is a world written in the language that runs through the general
  path, its historical figure printed beside the run as a check.
- Two layers (the owner, 2026-12-25: "the plug and play physics is fine ... but the default most general system or
  setting has to be the physics solver"; "not (just?) the presets but the theories and heirarchies"; "the general
  solver is the general solver. that shouldn't default to predefined theories"). The general solver is the default,
  always, and never falls back to a predefined theory, rung or case on its own. The opt-in granular layer holds the
  tree of theories and its hierarchies (`physics/theories/tree.py`), the hand-off between chosen rungs by their
  errors (`theory adaptive`, `simulation/handover.py`), the named constructs and systems, and the presets. It stays,
  for control over the level of detail and for teaching, is used only when a program chooses it explicitly, and
  reports its limit and the error that limit accepts.
- If physics defines a theory's action or equations and they are known, implement and evolve them. The rule "the
  world's own theory states the tier's action, or the reason for no action" (A11.23, A12.4) is withdrawn; a law with no
  action in time is implemented as what it is (a minimizer, a rate equation, a sampler), never left as text.
- No calculator worlds: no marker body at rest whose figures are closed forms of the expected result.
- Tests are lean and serve the physics (laws, conservation, convergence, agreement with measurement). Test counts and
  scenario lists never drive what gets built.
- The project's rigour stays (ranges, units, assumptions on their lines, model errors); it applies to the general solver
  and does not shrink it to what is easy to prove.

Full spec (tier-by-tier physics scope, math additions, forbidden items, acceptance
scenarios, literature citations, assumptions registry, telemetry layer):
`Physics Engine From Scratch — Tiered Build Specification.md` at the repository root
(a copy of the live Claude Doc https://claude.ai/artifact/4FwgEd1rBnA18yCN7kQQN4).

Read that doc in full before writing any code. It is the source of truth; this file
is just the distilled operating rules so you don't have to re-fetch it every turn.

## The guides

Every instruction that binds the whole project is in `docs/guides/` (its `README.md` is the index): agent
operations, delegation, research, the word style, the project's style and the measured data. This file holds the
project's own rules and wins where a general guide differs; folders keep only notes of their own.

## Non-negotiable rules

1. Three packages hold the engine, in one order: `mathematics/` imports `math` and itself;
   `physics/` imports `math`, `mathematics/` and itself; `simulation/` imports the standard
   library, `mathematics/`, `physics/` and itself. `viz/` and `tools/` read `simulation/` and
   the standard library (and PySide6, in `viz/`). The reference engine stays in the standard
   library: no `numpy`, `scipy` or other third-party numerics in it; the numeric backend of
   Phase R stage 2 may use numpy, behind the same functions, and waits for the owner's word (item 142). `viz/` only reads state, never
   computes physics, never gets imported by the engines. `tests/test_architecture.py` checks it.
2. (Read with THE GOAL: the general structures the solver needs, a world state of particles and fields, a term
   interface, a discretizer, an integrator interface, have the goal as their triggering failure.)
   No abstraction before its triggering failure, with ONE stated exception: `Vector`
   is dimension-parametric from Tier 1 onward (2D/3D is a config choice, not a later
   refactor) — this is Rule 8 in the spec, an explicit foundational assumption, not
   premature engineering. Every other class/concept waits for a failing test.
3. One physics concept per tier. Every module of `mathematics/` and `physics/` declares
   `TIER = (n, "letter")`, the tier that introduced it, and never imports a module of a later
   tier. Check this before writing code for tier N.
4. (Read with THE GOAL: a tier adds a theory to the general solver; it starts from a world the solver cannot compute
   and closes when the theory runs through the general path for arbitrary worlds, the trigger among its checks. The
   minimum code is the minimum general code, never a special case; the test is not the deliverable.)
   Every tier starts with a failing test, written in the *current* tier's vocabulary,
   that encodes the tier's "trigger to leave" scenario from the spec. Only then write
   the minimum code to pass it.
5. A tier is closed once its scenarios pass. Don't pre-emptively generalize a closed
   tier while working on a later one — if tier N+2 needs tier N's class extended,
   that's a new, logged, deliberate re-opening of tier N (its own commit).
6. Commit format:
   ```
   tier<N>: <capability this adds>

   Failure: <the exact scenario tier N-1 could not handle>
   Adds: <new class/function, named explicitly>
   Excludes: <what was deliberately NOT added even though tempting>
   Ref: <literature source + lecture/section>
   ```
7. Cite the literature (course, instructor, lecture number) in `docs/notes/tier_notes/tierN.md`
   for every tier, per the Literature Map in the spec.
8. If a tier boundary turns out wrong while implementing, say so explicitly with the
   concrete code-level reason — don't quietly reorder tiers.
9. When genuinely unsure about a tolerance, numerical method, or scope call (e.g.
   "does this need Vector3 yet"), stop and ask rather than guessing.

## Repo layout

```
mathematics/          what is true of numbers, vectors and functions, whatever they measure
physics/              the laws by subject: kinematics, dynamics, energy, momentum, gravitation, rotation,
                      collision, constraints, oscillation, analytical, electromagnetism/{charge,induction,
                      fields_that_move,optics}, thermodynamics, continuum, relativity/{special,general},
                      quantum/..., fields/..., cosmology/..., stars; assumptions/ (one registry a tier);
                      tiers.py (the tiers' order)
simulation/           the Scene, the World (world.py), readings, presets, data, the language
tests/                mirrors the tiers, one test module per tier, scenario-named
viz/
docs/
  tier_notes/<tierN>.md
```

## Start here

Read `HANDOVER.md`: where the project stands (every tier, 0 to 19, on `main` since 2026-10-17,
section 4), how to run it, the ideas a newcomer must hold, the open work, and how the
owner works. The documents at the top of the repository (this file, `HANDOVER.md`, `README.md`,
`docs/project/plans/status.md`) describe the whole scope, every tier at the same depth; a tier that lands
or changes is written into each of them at the same stop. The tools are described
in `tools/README.md`.

## FIRST: the rigour sweep (2026-10-13, owner item 74)

All work stops except the rigour sweep (`docs/project/plans/rigor_sweep.md`) until its gate passes, and the front's work of
item 111 (the branch tiers, merged into `main` by the gate of owner item 110 by 2026-10-17, and the rest of Phase A,
`docs/project/plans/archive/phase_a_rest.md`). Rigour, accuracy,
precision, error tracking, least counts and dimensional accuracy are paramount; no deviation without the owner's
explicit approval after a detailed inquiry, or a source that itself gives no uncertainty. Every number a proven
enclosure or a labelled estimate, in every tier from 0 to 19 and every layer (`rigor_sweep.md` section 7); every mathematical object a type and every operation a named function, built here
with its proof (calculus, analysis, sets, complex numbers, linear algebra, Fourier, groups, fields: `docs/project/plans/
mathematics_advanced.md`); every physical law a named function; every historical figure in a dataset record with its
source and least count, read by the code; every assumption enforced as an exception on the line of its check where a
check is possible; every tolerance derived; the book records all the mathematics with full proofs.

## The owner's standing directives

Gathered since the sessions that built Tiers 0-7 and at every session since; they hold for every tier of the scope,
0 to 19 and the phases after it (details in HANDOVER.md, section 6):

- Rigour first: strict ranges on every calculation, exact terms (correct the owner
  when they slip), every simplified formula derived from the general law and shown
  to agree within the ranges. There is no uniform gravity: near the ground use the
  planet's real pull (`scene.set_planet("earth")`).
- Every assumption documented, enforced in code that cites its id on the line of
  the check, and tested; failing conditions shown in the simulation as well.
- Vector notation once vectors exist: scalar times vector, never component
  operations cast to a vector.
- The simulation is first class, like ~/Desktop/UniverseBuilder: every choice a
  Scene call and a sandbox control; presets for every scenario, explainers with
  numbers read from runs; editable, draggable objects; dark text on white.
- Substance over tests: physics, simulation, presets and explanations first; tests
  later, and not the measure of progress.
- Each tier gets notes, a granular walkthrough, explainers, and a guide page for its
  hardest parts (docs/lab/guide/pages/), in the word style of docs/guides/project-style.md
  (`python tools/style.py scan` reports 0 hits).
- Assets (HTML pages and the like) are local files in the repo, built by a script,
  never published as links.
- Keep dt small enough that the integrator's error does not affect results.
- Delegate and parallelise large work to agents in worktrees; granular commits.
- Real data in every trigger and lesson, historical above all, each figure with its source and uncertainty
  (`docs/guides/data.md`); each theory's prediction set beside it in standard uncertainties (3σ agree, 5σ disagree).
- The lessons are per-tier documents (`docs/notes/tier_notes/tierN.md`). The book is a book (`docs/book/`): authored in
  the voice of a veteran professor, in parts whose chapters run into one another along shared arcs, chapters of
  differing shape, rigorous, richly illustrated and interactive, with history and numerical methods in depth
  (`docs/book/STYLE.md`, `docs/book/OUTLINE.md`).
- The goal: every tier through 13b built in code, then Phase A of `docs/project/plans/tier15_onward.md` (Tiers 13a, 14a to 14e,
  15a to 15d, 16 to 19) to the initial design's limits, the restructuring (Phase R, numpy allowed in its numerical
  backend), then Phase B; and the book complete. Substance first: the physics, the
  simulation, the presets, the lessons and the book are the measure of progress, the test count is no measure.
- Every idealization is named with its limit: a rigid body moves at once (infinite speed of sound); forces act at a
  distance at once (spec A5). When A5 is relaxed, show its effect on every force so far: contact forces at the
  speed of sound (the falling slinky), gravity at the speed of light, electromagnetism by retarded fields.
- Throughput: the most done per unit time; commit and push often; HANDOVER current at every stop.
- Rich: every tier with many scenarios and cases, presets for each, lessons that are full. Alternate universes:
  laws bent or replaced (restitution above 1, negative mass, inverse-cube gravity, a space of four axes, collisions
  that break momentum), each a Scene switch on the assumption it bends, run and explained, so the reader sees why
  our universe's laws are what they are.
- An assumption relaxed or bent is relaxed in the code that enforces it, in a logged re-opening: the check on its
  line changes with it, and nothing in the code still enforces the old rule silently.
- The book is a physics book: the main text never narrates the project; each implemented passage gets a collapsed
  "In the simulation" block. Every method or standard (binary64, outward rounding, each integrator) is justified
  where first used, with a worked example; representations (real, decimal, float, quantity, vector) are told apart
  with numbers; historical statements are shown in their own form and mapped to the modern one; every change of
  representation (x-t graph against x-y path, components against vectors, frames) is said explicitly and drawn.
- No staged framing in any text ("for exactly this reason", "this answers this question", "one and only one
  purpose"): state the fact, and the motivation in its own sentence where it matters (`docs/guides/project-style.md`).
- More control in the simulation: vectors toggled on and off, vector and Cartesian views side by side, the norm of a
  vector a Scene choice apart from the distance between bodies, each with its wacky world, live in the sandbox.
- Merge work as it passes review, in dependency order. The owner's notes come from whatever `main` they last pulled
  (`docs/project/plans/owner_notes_*.md`).
- The code follows the architecture and the theory's abstractions: vectors in the theory are `Vector`s in the code,
  with vector operations; operators the theory uses (differentiation, integration, the gradient) are named functions
  used everywhere they apply, once added (`docs/guides/project-style.md`, Code).
- Delegation (2026-10-11, amended 2026-10-14 by item 87): Opus 5.5 and Haiku 5.5, with Sonnet 5.5 at high effort as a
  trial rung. Haiku at high effort at most builds everything outside the book, engine physics included; Opus at high
  effort only, for the key reviews, the book and the orchestration; where a kind of task fails often on Haiku, the
  next task of that kind goes to Sonnet with chance one half, and Haiku's outcomes are tallied by kind
  (`.claude/skills/delegation/SKILL.md`).
- The book is self-contained: every historical experiment told in full (setup drawn, numbers as recorded, reduction,
  uncertainty) before its modern form; no quantity without how it was measured; every leap of perspective (the kinds
  of mass, forces and potentials, forces and fields, conservation and force laws) worked out at length; a citation
  reaches its source in one click (`docs/project/plans/owner_notes_2026-10-08.md`).
- Merges into `main` go in tier order (0, 1, 2, ... 11a, 11b, 11c, 11d, 12, 13b), within a tier in dependency order.
- At most seven agents at once in a session, all kinds together (2026-10-12); every task a granular sprint of 5 to
  10 minutes with one checkable result, committed and pushed at its end (`.claude/skills/delegation/SKILL.md`).
- Scheduled changes superpose (2026-10-11): a change scheduled in a preset or the sandbox adds to the preset's
  settings (6 m/s² at t = 3 s acts on top of a preset's −9.8 m/s²), with its own start and end
  (`docs/project/plans/owner_notes_2026-10-11.md`, item 58).
- The book's themes without a template (2026-10-11): the threads are the book's unity, taken up where the argument
  reaches them, never a set per-chapter form ("five threads" paragraphs, "what we gain"); conserved quantities,
  invariants and the philosophy of their treatment handled with care, and the historical choices that gave a
  mathematical quantity physical standing on heuristic, aesthetic or analogical grounds told with what the
  evidence later showed (item 59).
- The history of physics (2026-10-11, items 60 to 65): a worldwide road-tree of physics from its reliable beginning
  to the present, every node a paradigm with a full literature survey, the less-cited contributions (India, China and
  others) given their due (`docs/project/plans/history_roadtree.md`); the book becomes that history told as a university physics
  book; the direction is ever more advanced physics (general relativity, quantum and beyond); reports stay at the level
  of capabilities and plans.
- Worlds (2026-10-12, item 69): a preset is a world first, with the proof's minimal model inside it as a check; each
  topic a family of presets (base case, historical apparatus, sweep, coupled effect, breakdown, alternate universe);
  each lesson built around its runs, told stage by stage with figures read from the run; render time does not matter.
  At the end: worlds written in a total world language, measured by benchmark worlds (`docs/project/plans/worlds.md`).
- The sliding window (2026-10-15, item 100): every agent works in a window of three consecutive groups of tiers, deep,
  then the window slides by one; at the end of the scope it wraps to Tier 0 (`docs/project/plans/archive/window.md`).
- Two speeds (2026-10-16, item 111): four agents at the front merge the branch tiers and build the scope forward,
  writing to the sweep's standard as they go; three at the rear run the sliding window from Tier 0, sprints by
  severity. The documents in five families (book, lab, tier notes, history, the project's own); the book written by an
  Opus lane chapter by chapter against a ledger of every note on it (item 113; `docs/project/plans/archive/consolidation.md`).
- Decisions (2026-10-15, item 94): the coordinating session takes the best decision itself wherever it would ask the
  owner, by the project's rules and the owner's earlier answers as precedent, records it with its reason in the
  owner's notes, and proceeds; the owner may overrule.
- Model error (2026-10-12, item 72): a truncated theory (leading order, tree level, a cut series, a fitted model) carries
  its model error, the first omitted term or a sourced estimate of it, beside its numerical range; comparisons combine it
  with the measured σ; refusal only where the expansion breaks down (`docs/guides/data.md`).
