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

## How the work proceeds

The coordinator runs the work as six lanes and one gate. Each lane is a loop with a number that measures it, and the
numbers stand on HANDOVER's scoreboard, updated at every stop. Builders are the cheapest model that does the work to
the standard. Every branch that changes logic, a figure, a claim or a text a reader sees passes an Opus review
before it reaches `main`. The pace is set by the usage budget: two builders and one review at a time.

The tier pass (lane A) visits each tier once and leaves it finished. It gives each topic its family of worlds and
the sandbox controls they need. It passes the tier through the rigour gate, closing the backlog items and the
failing tests that belong to it; a failing test is fixed where it shows the physics wrong and updated where it pins
an old number, and no test is added for its own sake. It makes the tier's text clear: docstrings of about six lines
with their proofs moved whole into the notes, the lesson's prose to the book, the lab page built from runs. Tier 13a
goes through its gate and clarity next, then Tiers 13b to 19, then 0 to 12.

The rolling window (lane E) runs behind it, slowly. One Opus reviewer walks up from Tier 0 through everything a
tier owns, its code, presets, explainers, lesson and the book's passages on it, against both ledgers and the rigour
gate. It fixes small things where it finds them and files the rest for the tier pass. Tiers 0 to 12, which the tier
pass reaches last, are reviewed from the start.

The figures (lane F) start with a library built once: vectors, labels, axes, scale bars, angle arcs, free-body
diagrams, graphs, apparatus, energy levels, cycles and wave functions. Every figure is drawn from a run by a script,
so its alignment is computed. An audit then finds every passage in the book, the lessons, the explainers and the lab
pages where an object, a worked example or an equation about space or time appears without a figure; that count is
the lane's measure. The figures follow, quantum mechanics and thermodynamics first.

The language (lane B) improves against its own census. `tools/language_coverage.py` writes every preset as a program
and compiles it back. Each sprint takes what blocks the most presets, adds it to the grammar, the compiler and the
writer, and runs a round trip on one preset per new construct to check that the program builds the same scene. What
the presets show about the format changes the grammar in the same sprint. The 59 presets outside the Scene need a
construct for runs, wave functions, spectra and lattices; its design comes after the calls the census lists next.

Structure (lane C) takes one-off steps at quiet points. The three-engine split comes first: `mathematics/`,
`physics/` in packages named for the subject, and `simulation/`, with each module carrying its tier as a constant.
It is a scripted move, checked by snapshots of every preset's readings taken before and after, which must agree bit
for bit. The test suite's time follows. A default suite of the fast files should run in about fifteen minutes; the
previews, saved runs and long sweeps go to a nightly job, and the memory leak in the sandbox's tests is found and
fixed. Then the rest of the restructuring: a numerical backend beside the reference one, with its error bounded by rounding analysis or verified enclosures so every float carries its error; algorithms of better order (the FFT, multigrid,
Barnes–Hut, Krylov propagators, cluster updates); benchmarks per tier; Pyodide; and a live runtime with a frame
budget. A port to a compiled language, with dimensions in its type system and the Python engine as its oracle, comes
after.

Speed (lane D) measures before it changes anything. `tools/frame_profile.py` times every preset's frame with stepping
and drawing apart and profiles the slowest. Each sprint then removes the largest hot spot and measures again, toward
sixty frames a second. A fix may cache what has not changed, recompute a field only when its sources move, draw once
into an image, or refresh a slow panel less often. It may never drop or narrow a range the reader reads. The fixes
land on the split's layout.

The finish of the simulation is judged against the polished space simulations and games the owner names
(note 140), and so is everything else a reader sees. Speed is the first half of that bar. The second half is the
look and the feel. Bodies drawn with depth, light and shading in a real 3D view. A camera that orbits, zooms and
follows smoothly. Trails, glow and motion that interpolate between steps, so a slow step never shows as a stutter.
A heads-up display that shows the readings that matter and keeps the rest a click away. Controls that respond at
once and explain themselves. A first minute in which a new reader loads a world and understands it. Lane D carries
both halves: each sprint after the worst hot spot takes one family of presets and brings its look and feel to the
bar, judged side by side with the reference. The references are Universe Sandbox, Kerbal Space Program and SpaceEngine
(the owner, 2026-11-15). The finish is built on the rigour and keeps all of it: the rendering stays inside
`viz/`, with PySide6's own OpenGL widgets, draws only what the simulation reports, and shows every reading with its
range; a smooth picture between steps is labelled as drawing, and no number on screen comes from it.

The renderings take a builder whenever another lane waits on a review. The five films made so far are reviewed
against the owner's notes, then flagships 2 and 4 to 12 are made from `renderings.md`, and new ideas are added there
as they come.

The book itself waits for the figures and the voice. It then resumes at Chapter 32, written chapter by chapter by an
Opus writer against `docs/book/FEEDBACK.md`, and Chapters 1 to 31 get a pass against the same ledger. The owner's own
sources (item 129) are read into a map by chapter and cited by locator. The history's road-tree and the project's
tier-by-tier history follow the book.

After the restructuring comes what only the new engine can reach (Phase B). That means fluids in two and three
dimensions and turbulence, many-body quantum mechanics, small lattice gauge theory, numerical relativity, the
microwave background's spectrum, and plasmas. After them come the advanced worlds of item 133: wind and weather, air
on bodies, water, fire, the solid Earth, soft matter, climate and life's physics, each judged against a measurement.
The worlds of `worlds.md`, written in the finished language and measured by the benchmark worlds W1 to W8, close the
project.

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
