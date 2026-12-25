# The roadmap

> The goal (2026-12-25, the owner's word): a general physics world simulator and solver from first principles,
> evolved to include numerical methods; not replicating known experiments or implementing just enough for known
> phenomena. It binds this file and every plan: `docs/project/GOAL.md`. The engine is mapped onto it in
> `docs/project/plans/general_solver_rework.md`. Where this file differs, the goal wins.

Written 2026-11-14 and rewritten 2026-11-15 by the coordinating session, at the owner's order, as the one plan of the
work left. It says what the project is building, where each part of it stands, and how the work proceeds. The lists
it rests on live elsewhere and are named where they matter: the owner's notes (`owner_notes_2026-10-11.md`, items 1
to 138), the ledgers of the owner's criticisms (`docs/book/FEEDBACK.md`, `docs/lab/FEEDBACK.md`), the rigour gate and
its backlog (`rigor_sweep.md`, sections 7 and 8), and the live state with its scoreboard (`HANDOVER.md`, section 8).

## What is being built

The project builds the physical world from nothing. It starts with a number that knows its own uncertainty and a
quantity that knows its dimension, and climbs one concept at a time, through vectors, forces, energy, gravitation,
rotation, contact, waves, fields, light, heat, fluids and relativity, to the quantum, the fields of the Standard Model,
the expanding universe and the stars. Each step, a tier, is opened by a scenario the step before cannot handle. Every
number the code produces is a proven range or an estimate that says it is one. Every assumption is checked on the line
where it could fail.

Every law is set against what was measured, in standard deviations. The code uses the standard library alone, so nothing
is borrowed: the arithmetic of ranges, the vector, the series for the sine, the integrators and the Fourier transform
are each built here, with their proofs.

Four things grow around that engine, and they carry equal weight.

The first is the book. It is the whole construction told so that anyone who wants to build the universe from scratch can
follow it, with everything explained: the mathematics where the argument needs it, proved there. Every experiment told
in full before its law. Every leap of perspective worked out. Every number with how it was measured.

It does not simplify, and it does not hide behind density. It reads as a university text in the manner of Griffiths:
heavy and not dense, vast and not opaque.

The second is the simulation. Every scenario is a world the reader can load, change and break in the sandbox. Every
choice is a call on the Scene and a control on the screen, and every figure an explainer quotes is read from the
run. A topic comes as a family of worlds: the base case, the historical apparatus, a sweep, the effect the next tier
adds, the breakdown, and an alternate universe in which the law is bent, so the reader sees why ours is what it is.

The third is the language. A world is a short program the reader can write: bodies, fields, laws watched, a stop,
questions asked of the run. The compiler checks dimensions and tiers at the line where they fail and makes the
Scene's calls. Every preset becomes such a program, tier by tier at each stop (the cutover, `archive/language.md` section 13): the
program is the preset's source and the Python build function is deleted. At the end every world, film and problem is
written in it and measured against benchmark worlds.

The fourth is the record: the history of physics as a worldwide road-tree, and the project's own history kept
readable.

## Where it stands, 2026-11-15

All 38 tiers, Tier 0 to Tier 19 with their lettered sub-tiers, are built and on `main`, one commit since the squash
of 2026-11-14. There are 558 presets. Tier 13a, the first tier given full families, has them merged. Its three
alternate universes are diffusion run backwards, a fluid without its pressure projection, and a cavity of negative
viscosity, each bending its assumption in the code that enforces it.

The book has Chapters 1 to 31 and Interludes A to F, from numbers through mechanics, fields, light, heat, relativity
and curvature to the black body. Chapters 32 to 46 and the epilogue remain: matter waves, the atom, spin, the nucleus,
the stars, relativistic quanta, quantum fields and the cosmos. The text written so far falls short of the owner's
standard in places the ledger records: figures are too few and sometimes misaligned, quantum mechanics has none, and
the voice is not yet the one STYLE.md now asks for.

The scene language writes 162 of the 558 presets whole, 314 in part, and cannot yet express 59 from Tiers 14a to 19,
whose physics runs outside the Scene's calls.

The sandbox lags, worst in the charges, light and thermodynamics presets. The test suite takes 13 CPU hours, ten of
its 441 files holding 9.5 of them, and 48 tests fail for causes HANDOVER lists. No tier has yet passed the rigour
gate.

## How the work proceeds (the plan approved 2026-11-29, owner note 146)

The owner's recurring judgement was that the work came out thin. The causes were structural: the engine was built
breadth first to proof-minimal depth, so no topic had ever reached the bar and no example of the bar existed; "done"
meant correct, and reviews never checked richness; "rich" was never defined, so each builder met the checks it was given
and stopped. The work was spread over six lanes, each moving a little. And the coordinator's reports measured process.
The plan answers each cause.

Depth is defined for every kind of artifact as checkable criteria (`docs/project/depth.md`). One stop is built to those
criteria first, as the exemplar, and the owner signs off on it as the bar before the rest scales. A stop is finished
when every artifact in it meets its criteria, and the reviewer checks depth as well as correctness. One procedure
governs every stop (`docs/project/stop.md`).

The march visits the tiers once each, in the book's reading order, and writes the chapters on a tier right after it:
sixteen stops, from Tiers 0 and 1 with Chapters 1 to 3 to Tier 18 with the cosmos and the epilogue. Inside a stop the
rolling window, the tier pass, the lab pages, the clarity rules, the conversion to the project's own mathematics, the
rigour backlog, the experiments and the language's coverage all happen in one visit.

The milestones, in order:

| Milestone | What it delivers | Ends when |
| --- | --- | --- |
| M0, the foundations | the second speed sprint (the drawing's cost, the single steps past the frame budget); the figure library and `tools/build_lab.py`; the master list of experiments, `docs/lab/experiments.md`, with each primary paper marked read, open online, or behind a paywall (the last listed for the owner); the language joined to the sandbox (programs open and save there, the writer records the author's intent, the examples regenerated, the electrostatics setting, `MANUAL.md`); the depth criteria turned into the reviewer's checklist; the map of the mathematics, `docs/project/mathematics_map.md`: every mathematical object and operation the book's theory uses (the real line and its ranges through vectors, complex numbers, linear operators, commutators, Poisson brackets, Lagrangians and Hamiltonians, tensors, groups and their Lie algebras, SO(3), SU(2), the Lorentz group, U(1), SU(3), and the rest), each with the module that builds it, its proof, and the stop that needs it | each tool works on a test tier |
| M1, the golden slice | Stop 1: Tiers 0 and 1, Chapters 1 to 3 and Interlude A, every artifact at the depth criteria | the owner signs off on it as the bar |
| M2, Release 1, "Mechanics, from first principles" | Stops 2 and 3 (Tiers 2 to 5, Chapters 4 to 9, Interlude B) to the bar, with the product's core: the sandbox opening programs and playing smoothly, a headless API in a container, the natural-language prototype on these tiers, two films; and the problems of a first course in mechanics solved: a benchmark of standard textbook problems (kinematics, free-body diagrams on slopes, ropes and pulleys with friction, energy, momentum, circular motion and orbits), from an openly licensed text such as OpenStax's University Physics, each written as a program that states the problem, asks for the unknown and gets it back with its range and its free-body diagram drawn, and then each posed in plain words to the natural-language front end | a release someone can install, read and play, and that solves the benchmark's problems |
| M3, the classical march | Stops 4 to 9: rotation, contact, waves, analytical mechanics, electromagnetism, heat, special relativity | each stop at the bar |
| M4, the modern march | Stops 10 to 16: general relativity, fluids, the quanta, the stars, relativistic quanta, fields, cosmology | each stop at the bar |
| M5, beyond | Phase R stages 2 to 7 (numpy on the owner's word), the web and the app, Phase B, worlds and the benchmark worlds, the advanced simulations, the compiled port, the history road-tree and the tier-by-tier history | as planned |

The estimate, in sprints of one agent task each: M0 about 12, M1 about 30, M2 about 60, M3 about 180, M4 about 250. At
one agent and three to five sprints a day, Release 1 comes in about six weeks and the end of the march in seven to nine
months. Three agents would take about a third of that. The pace is set by usage. Rigour holds at every pace.

The landscape the project sits in (surveyed 2026-11-29): Universe Sandbox (polished N-body gravity, no curriculum or
proofs), Kerbal Space Program (orbital mechanics as a game), SpaceEngine and Celestia (visualisers), Algodoo (a 2D
classroom sandbox), PhET (single-concept simulations refined by student interviews), myPhysicsLab, VPython and
GlowScript, Open Source Physics and EJS (open-source simulations and authoring), Matter & Interactions (a text built on
students writing VPython models), explorable explanations and the Augmented Physics prototype. None joins one engine
across all of physics, proven ranges on every number, bendable idealisations, a first-principles historical text and a
world language. The plan borrows from them: PhET's test with a real learner (the owner's read is the gate), Matter &
Interactions' reader who writes the model (the language), Universe Sandbox's and Kerbal's finish, Algodoo's direct
manipulation, and the explorable explanation's simulation inside the text.

The project's history and its methods are also scholarship in their own right (owner note 150). The readings of the
primary papers (`docs/lab/experiments/`), the re-analyses they make possible and the history road-tree are the material
of papers of the kinds academia publishes: literature surveys of a development (how the value of G was measured from
Cavendish to today), histories of a specific development told from the sources, and re-analyses of historical data with
modern uncertainty (Galileo's folio 107v under stated models of its σ; Newton's St Paul's drops and a correction fitted
to the same data; the provenance of Kater's figures), the last of a kind that teaching journals such as the American
Journal of Physics and the European Journal of Physics print. The software's own ideas are papers too: a simulation in
which every number is a proven range, used for teaching. And the natural-language front end whose compiler checks
dimensions, tiers and assumptions. Candidates are listed in `docs/project/plans/papers.md` as the stops produce them.
Each is written when its material is complete, and the owner decides which to pursue.

The product (owner note 145) grows from the language. `docs/project/plans/platforms.md` already plans the command-line
runner, an HTTP service and containers. The engine needs only the standard library, so a container is small and an API
that takes a program and returns its readings with their ranges is a thin layer. On top of it sits a natural-language
front end: a person describes a world in words, a small language model running on a CPU proposes a program in the scene
language, and the project's own compiler judges it. The model never decides anything the compiler can check: its output
is constrained to the grammar while it is generated, the compiler refuses a wrong dimension, tier or assumption at its
line, the refusal goes back to the model for a repair, and every number in the program must trace to the person's words
or to a default the compiler names. What compiles is then shown back: the program, its defaults, a sentence-by-sentence
reading of it in plain words, and a preview run, for the person to confirm before it counts.

The presets supply the training pairs, each preset's explainer and its program written by `tools/world.py write`. A
prototype of this loop can be built once the language says most presets whole. The product around it comes with Phase
R's platforms.

After the march come the rest of Phase R (its numpy backend on the owner's word), Phase B, the worlds and the
advanced simulations, the compiled port, and the history road-tree with the project's tier-by-tier history.

The pace is set by usage. One agent at a time. Scripts do every check, count and run, detached. Opus is spent on the
book, the stop reviews and the hardest physics; Haiku builds the rest, Sonnet where Haiku has failed a kind twice.
Briefs point to `stop.md` and the worklist; an agent retires near 200,000 tokens of context. The coordinator reports
once a stop, and at once when something breaks.

## The standards every lane carries

The mathematics and the physics are built here, so new code uses the project's own types and named functions: the
quantity with its range and dimension, the vector and its operations, the interval functions, the named laws. Where
a type or a function is missing, it is added with its proof. Nothing computes on bare floats beside them, in the
engine, the simulation, the language or the tools that quote figures.

Text comes in two registers (`docs/guides/README.md`). Technical text is tight, transparent and maintainable.
Teaching text is rich and rigorous, in the manner `docs/book/STYLE.md` sets after Griffiths, and has a figure for
every object, example and equation.

A sequence the owner has confirmed is kept; when a step stalls, the coordinator stops and asks. Runs longer than a
minute go detached with one watcher. Every figure is read from a source or marked "to read". A capability is
reported with the count it was tested on. Decisions the rules settle are taken and recorded in the owner's notes.
