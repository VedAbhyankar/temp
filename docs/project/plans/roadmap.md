# The roadmap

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
number the code produces is a proven range or an estimate that says it is one. Every assumption is checked on the
line where it could fail. Every law is set against what was measured, in standard deviations. The code uses the
standard library alone, so nothing is borrowed: the arithmetic of ranges, the vector, the series for the sine, the
integrators and the Fourier transform are each built here, with their proofs.

Four things grow around that engine, and they carry equal weight.

The first is the book. It is the whole construction told so that anyone who wants to build the universe from
scratch can follow it, with everything explained: the mathematics where the argument needs it, proved there; every
experiment told in full before its law; every leap of perspective worked out; every number with how it was measured.
It does not simplify, and it does not hide behind density. It reads as a university text in the manner of Griffiths:
heavy and not dense, vast and not opaque.

The second is the simulation. Every scenario is a world the reader can load, change and break in the sandbox. Every
choice is a call on the Scene and a control on the screen, and every figure an explainer quotes is read from the
run. A topic comes as a family of worlds: the base case, the historical apparatus, a sweep, the effect the next tier
adds, the breakdown, and an alternate universe in which the law is bent, so the reader sees why ours is what it is.

The third is the language. A world is a short program the reader can write: bodies, fields, laws watched, a stop,
questions asked of the run. The compiler checks dimensions and tiers at the line where they fail and makes the
Scene's calls. Every preset becomes such a program in time, and at the end of the project worlds are written in it
and measured against benchmark worlds.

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

## How the work proceeds (the march, owner notes 141 to 143)

Nearly every open task is work on a tier: its preset families and its experiments, its rigour gate and backlog,
its calls to the standard library's `math` that should be the project's own functions, its long docstrings, its
explainers and lab page, its presets written in the scene language, its figures, and the book's chapters on it. Done
as separate lanes, each re-read the same tier and needed its own review. The work now runs as one march through the
tiers in reading order, visiting each once, with the book's chapters on a tier written right after it, when its
presets and figures stand ready. The rolling window, the tier pass, the lab lane, the clarity rules, the `math`
audit, the rigour sweep's backlog and the language's coverage all happen inside the march's stops.

Before the march leaves Tier 1, six foundations are laid once, because every stop needs them. Chapter 2 is finished
and reviewed. The documents are reorganised into five places (`docs/book/`, `docs/lab/`, `docs/notes/`,
`docs/project/`, `docs/guides/`) by a re-runnable script, with a sitemap in `docs/README.md` and a README in every
top-level directory and every package of the three engines. `tools/worklist.py` prints any tier's worklist at no
token cost, and `tools/scoreboard.py` writes HANDOVER's scoreboard from it. The default test suite is cut to about
fifteen minutes, with the long files in a nightly job and the sandbox tests' memory leak fixed. The first speed
sprint gives every frame a time budget, caches the drawn curves and refreshes the gauges five times a second. The
figure library and `tools/build_lab.py` are built. And the master list of experiments, `docs/lab/experiments.md`,
is written: every experiment that shaped physics (Galileo's planes, Cavendish's balance, Rømer and Bradley and
Fizeau on light, Young's slits, Faraday's ring, Hertz's sparks, Michelson and Morley, Thomson's tube, Millikan's
drops, Rutherford, Geiger and Marsden's foil, Planck against Lummer and Pringsheim, Compton's scattering, Franck and
Hertz, Stern and Gerlach, Davisson and Germer, Chadwick, Anderson's positron, Hess's balloons, Kamerlingh Onnes,
Wu's cobalt, Reines and Cowan, Pound and Rebka, Hafele and Keating, Aspect, COBE and LIGO among them), each with the
experimenter, the year, what it measured, its primary source, its tier, and the state of its preset.

The march has sixteen stops: Tiers 0 and 1 with Chapters 1 to 3; 2 to 4 with 4 to 6; 5 with 7 to 9; 6 to 8 with 10
to 12; 9 with 13 and 14; 10 with 15 and 16; 11a to 11d with 17 to 20; 12 with 21 and 22; 13b with 23 and 24; 15a to
15d with 25 to 28; 13a with 29 and 30; 14a to 14e with 31 to 35; 19 and 14d with 36 to 38; 16 with 39 and 40; 17 with
41 to 44; 18 with 45, 46 and the epilogue; each with its interlude. A stop follows one procedure, written once in
`docs/project/stop.md`. The worklist script lists the stop's work. Build sprints convert its bare `math` calls to
the project's own functions (each reading's range shown to hold or tighten by `compare_runs`), complete its families
and alternate universes, build every experiment of the master list that belongs to it as a historical preset (the
apparatus as built, the numbers as recorded, the run beside them in σ, the story told in the explainer, the lab page
and the book as it unfolded, in the manner of the best science storytelling), fix its explainers, links, docstrings
and failing tests, build its lab page, and extend the scene language so its presets are written whole, each new
construct added to the language's manual. The chapters follow, by the Opus writer. One Opus review covers the stop,
then the merge, the scoreboard, and the stop's film if it has a flagship.

The product (owner note 145) grows from the language. `docs/project/plans/platforms.md` already plans the
command-line runner, an HTTP service and containers; the engine needs only the standard library, so a container is
small and an API that takes a program and returns its readings with their ranges is a thin layer. On top of it sits a
natural-language front end: a person describes a world in words, a small language model running on a CPU proposes a
program in the scene language, and the project's own compiler judges it. The model never decides anything the
compiler can check: its output is constrained to the grammar while it is generated, the compiler refuses a wrong
dimension, tier or assumption at its line, the refusal goes back to the model for a repair, and every number in the
program must trace to the person's words or to a default the compiler names. What compiles is then shown back: the
program, its defaults, a sentence-by-sentence reading of it in plain words, and a preview run, for the person to
confirm before it counts. The presets supply the training pairs, each preset's explainer and its program written by
`tools/world.py write`. A prototype of this loop can be built once the language says most presets whole; the
product around it comes with Phase R's platforms.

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
