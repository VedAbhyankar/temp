# Plan: where the project runs, and what gives it force

Written on 2026-10-06 for the owner, and for the session that will build it commit by commit. It plans the places the
engine runs beyond the sandbox on one machine: the browser, a command-line runner and an HTTP service, container images,
the packaged desktop app, and the speed those need. Then the ideas that give the project force beyond running, each with
its value, its cost and its place in the order. It assumes the packages of `docs/project/plans/architecture.md` and the
language of `docs/project/plans/archive/language.md`, and says where it does.

The one fact that makes most of this cheap: `engine/` and `simulation/` run on the standard library alone
(`pyproject.toml`: `dependencies = []`; `tests/test_architecture.py::test_the_mathematics_runs_on_the_math_module_alone`
and `test_the_simulation_runs_on_the_standard_library_and_the_engine`). Only `viz/` needs PySide6. So the physics
runs wherever Python runs: in the browser under Pyodide, on a server, in a container, under PyPy, unchanged.

## 1. The browser

### 1.1 What exists

The guide's applets run a JavaScript port of the arithmetic, `docs/lab/guide/quantity.js` (1230 lines: `Dimension`,
`Quantity`, TwoSum, Dekker's TwoProduct, the upward-rounded radii, `sqrt`, `agrees`, `decimal`, `quoted`,
`Particle1D.step`, the closed forms and one position watch) and `docs/lab/guide/applets.js` (1587 lines), held to the
engine bit for bit by `tests/test_guide.py` under Deno. The book (`wip/book`) extends the port with
`docs/book/port/tier1.js` and `tier7.js`. The port is exact and it is a second implementation, which grows with
every tier the book reaches and must be held equal to the engine by test for every function it ports.

### 1.2 The engine itself in the browser

Pyodide runs CPython compiled to WebAssembly in the browser, with the standard library. The engine needs nothing
else, so it runs there unchanged: a page loads Pyodide, loads the `mathematics/`, `physics/` and `simulation/`
packages as a wheel built by `tools/build_site.py`, and calls `simulation.presets.load`, `Scene.step` and
`simulation.readings.snapshot` from JavaScript, which draws. Every number on the page is then the engine's own,
and the port is kept for what it does well: a few instruments that must run before Pyodide's load (about 10 MB,
some seconds) finishes, and the exact-fraction checks of `applets.js`.

The static site, `site/`, built by `tools/build_site.py` into local files (the owner's directive: assets are
files in the repository, built by a script; where they are hosted is the owner's choice):

| Part | Holds | Built from |
|---|---|---|
| `site/index.html` | the project's front page: the tiers, the sandbox, the lessons, the guide, the book | `README.md` and the preset tables |
| `site/sandbox.html` | the sandbox in the browser: a canvas for the plane and the track, panels for the readings, the Laws table, the Assumptions panel, the Events, the Explainer; every control one Scene call made through Pyodide; the gallery of presets; the program editor (`docs/project/plans/archive/language.md`) | `viz/`'s panel definitions read as data, since `viz/` draws from `simulation.readings` already; the drawing redone in JavaScript on `<canvas>` (WebGL for the solid view, later, decision 3) |
| `site/lessons/tierN.html` | each tier's lesson with its presets loadable beside the text, as the lessons window does | `docs/notes/tier_notes/tierN.md` through `tools/book_markdown.py` |
| `site/guide/` | the guide pages with the applets switched to the engine under Pyodide where the page asks for it (`{{applet:...}}` gains `engine=true`) | `tools/build_guide.py` |
| `site/book/` | the book with live applets and runnable problems | `tools/build_book.py` |
| `site/engine-<commit>.whl` | the three packages as a wheel, versioned by commit | `python -m build` on `pyproject.toml`, or a zip the page imports |
| `site/pyodide/` | Pyodide itself, copied in so the site needs no network once opened (about 10 MB for the core plus the standard library) | downloaded once by the build script, pinned by version and hash, kept out of git if the owner prefers (decision 2) |

The sandbox page is the real work. `viz/app.py` (1982 lines) and `viz/panels.py` (1529), redesigned on
`wip/sandbox-redesign` into `viz/scene_calls.py`, `viz/readings_panels.py`, `viz/inspector.py`, `viz/gallery.py`
and the rest, define what a panel shows and which Scene call a control makes. The browser sandbox reads the same
definitions: `viz/scene_calls.py`'s `SETTERS` and `READINGS` tables and the panels' row lists become a JSON
description (`tools/build_site.py --panels`) that the page renders, so the two sandboxes stay one design and a new
reading added to `simulation/readings.py` appears in both. The drawing (`viz/space_view.py`, `viz/plane_view.py`,
`viz/track_view.py`, `viz/field_overlay.py`, `viz/contact_overlay.py`) is redone once in JavaScript on `<canvas>`,
following the Python's projection (`viz/projection.py`) line for line, and checked by a screenshot test against
`tools/screenshot.py sandbox KEY` for a dozen presets (pixel comparison within a tolerance, Chromium headless, which
the cloud environment has).

Speed in the browser: Pyodide runs CPython at about a third to a half of native speed. `Quantity` arithmetic
dominates (HANDOVER, "Speed": `__mul__`'s bookkeeping, `_make`, `_set`'s three `object.__setattr__` calls). A preset
that takes 3.7 s on the original machine (SPINNING_BATON) takes about 10 s in the browser; `BALL_DROP` (2021 steps)
well under a second. The sandbox steps in a Web Worker so the page stays live, draws every N steps, and the fast path
of section 5 helps both sides at once.

### 1.3 Commits

| Commit | Title | What it does |
|---|---|---|
| B1 | `tier0: the engine as a wheel` | `tools/build_site.py` builds `site/engine-<commit>.whl` from the three packages; a test imports the wheel in a fresh interpreter and runs `BALL_DROP`. |
| B2 | `tier0: the engine runs under Pyodide` | `site/pyodide/` fetched and pinned; `site/smoke.html` loads the wheel and prints `BALL_DROP`'s end reading; `tests/test_site.py` runs it in headless Chromium and compares with `tools/run_preset.py`. |
| B3 | `tier0: the track and the plane drawn on a canvas` | `site/draw.js` after `viz/projection.py`; the screenshot comparison for Tier 0 and Tier 1 presets. |
| B4 | `tier0: the panels described as data` | `tools/build_site.py --panels`; `site/panels.js` renders them; the Readings, Laws, Events, Assumptions and Explainer panels. |
| B5 | `tier0: the sandbox page` | `site/sandbox.html`: the gallery, the controls, the run bar, a Web Worker for the steps. |
| B6 | `tier5: fields and the solid view in the browser` | the field overlay; the solid view on `<canvas>` with the Python's projection (WebGL later). |
| B7 | `tier7: contacts drawn in the browser` | the contact overlay. |
| B8 | `tier0: the lessons, the guide and the book on the site` | the three builds write into `site/`; the guide's applets take `engine=true`. |
| B9 | `tier0: programs in the browser` | the editor with errors at their lines; `docs/project/plans/archive/language.md` commit 13's twin. |

## 2. A server

### 2.1 The command-line runner

`python -m simulation.language FILE` (the language plan's commit 4) runs a program to its stop and prints the result.
Installed by pip it is the tool `mm` (a console script in `pyproject.toml`, the name `docs/project/plans/archive/next_session.md`
gives it: `mm run fall.mm --until 3 s --render fall.gif`, `mm check run.cert`, `mm lessons`), the smallest form of
the project and the one the others call. The runner adds what a server and a build need: `--until 2.3 s` stops at a time; `--frames 50 Hz` writes the
readings at that rate; `--render out.svg` or `out.png` draws the final frame or a strip of frames
(`tools/guide_figures.py` already draws SVG from the engine's numbers; a PNG by the pure-Python writer of section 6);
`--json out.json` writes the result and the record; `--certificate out.cert.json` writes the certificate (section
6). A preset runs as `--preset KEY`, which `tools/run_preset.py` keeps doing for the explainers.

### 2.2 The HTTP service

`tools/serve.py`, on the standard library's `http.server` with `ThreadingHTTPServer` (no framework; decision 4):

| Method and path | Takes | Returns |
|---|---|---|
| `POST /compile` | a program | the record (the Scene calls, the defaults, the tier, the assumptions), or the errors with lines and columns |
| `POST /run` | a program, or a preset key, with `until`, `frames`, `asks` | a run id; the result when done: frames (readings at the asked rate), the answers with ranges, the verdicts (laws, events validated, calculator agreement), the record |
| `GET /run/<id>` | | the result, or its progress (steps taken, the clock) |
| `POST /search` | a partial program and a question with a tolerance | the parameters the answer depends on, the proofs of irrelevance for the rest (`docs/project/plans/archive/language.md`, section 7) |
| `POST /find` | a program with a goal | the cells that meet it, with proofs (section 8 of the language plan) |
| `GET /presets`, `GET /presets/<KEY>` | | the gallery's data; a preset's program, explainer and evidence |
| `GET /certificate/<id>` | | the run's certificate |

Runs are cached by content hash: the hash of the program's text after formatting (`format.py`, so two spellings of one
scene share a run), the engine's commit and the seed. A hit returns the stored result. A miss runs in a worker process
from a pool (`concurrent.futures.ProcessPoolExecutor`, the standard library), under the run-time budget (two minutes a
preset, decision 6 of `docs/project/plans/decisions.md`; a longer run is refused with the budget named). Every run is
seeded (`A8`: the engine draws nothing; the simulation draws from `random.Random(seed)`), so a cached result is the
result any machine gives, bit for bit, since the arithmetic is binary64 everywhere (`docs/lab/guide/quantity.js`'s
header says why).

### 2.3 Containers

Two images, built from one `Dockerfile` with two targets:

- `physics-server`: `python:3.13-slim`, the three packages and `tools/serve.py`, nothing else; about 60 MB. Runs
  the service on a port; the cache in a mounted volume.
- `physics-renderer`: the server image plus the headless renderer: PySide6 offscreen (`QT_QPA_PLATFORM=offscreen`,
  the libraries `HANDOVER.md` section 3 lists) for `tools/screenshot.py sandbox KEY`, and Chromium for the guide and
  book pages; about 900 MB. Renders frames and pages to files on request, `POST /render`.

`compose.yaml` runs both with the cache shared. `.github/workflows/tests.yml` gains a job that builds the server
image and runs `BALL_DROP` through `POST /run` against the committed reading.

### 2.4 Commits

| Commit | Title | What it does |
|---|---|---|
| S1 | `tier0: the runner's frames, renders and JSON` | the flags of 2.1 on the language's `__main__` |
| S2 | `tier0: the service` | `tools/serve.py` with `/compile`, `/run`, `/presets`; `tests/test_serve.py` runs it on a free port |
| S3 | `tier0: runs cached by content hash` | the cache, the pool, the budget |
| S4 | `tier0: the server image` | `Dockerfile`, `compose.yaml`, the CI job |
| S5 | `tier0: the headless renderer` | the renderer target and `/render` |
| S6 | `tier0: search and find served` | `/search`, `/find`, `/certificate` once the language's commits 14 and 15 land |

## 3. The desktop app

The sandbox and the lessons window run today as `python -m viz` and `python -m viz.lessons` with PySide6 6.11.2
installed. Packaged with PyInstaller (one command per platform, `tools/package.py`), each becomes an application a
person opens without Python: on macOS a `.app` in a `.dmg`, on Windows an installer, on Linux an AppImage. The
package carries the presets, the explainers, the lessons, the guide and the book as files beside the executable,
since the lessons window reads `docs/notes/tier_notes/` and the book view reads `docs/book/` (`viz/book_view.py` on
`wip/sandbox-redesign` uses QtWebEngine for the book, which the package must include where the owner wants the book
inside the app: about 150 MB more; decision 5).

| Commit | Title | What it does |
|---|---|---|
| D1 | `tier0: the sandbox packaged` | `tools/package.py` with PyInstaller specs for the three platforms; the files carried listed in one table; a CI job builds the Linux AppImage and opens it offscreen to a screenshot |
| D2 | `tier0: the lessons window and the book packaged` | the second entry point; QtWebEngine included where asked |
| D3 | `tier0: programs opened from the file manager` | `.scene` files open in the sandbox |

The owner chose a Python app with PySide6 and a web build beside it over a web-technology desktop shell. The plan keeps
that: one codebase for the desktop, the browser for everyone else.

## 4. Speed

Three measures, in order of value per effort. Each is measured by `tools/compare_runs.py` (the architecture plan's
commit 0.1), which times every preset, and none changes a single bit of any reading, which the same tool proves.

1. PyPy for headless runs. The engine and the simulation are pure Python, so PyPy runs them unchanged. A run of
   `tools/run_preset.py` under PyPy is a measurement away (the cloud container can install it). The JIT helps most where
   the code is hot and regular, which `Quantity.__mul__` is. Expected: three to eight times faster for long runs.

   Nothing for the sandbox, which needs PySide6 (CPython). The server image gets a `pypy` variant for the worker
   processes if the measurement bears it out. One caveat to measure first: PyPy's floats are binary64 and its `math` is
   C's, so results should be bit for bit the same; `tools/compare_runs.py --against` checks every preset.
2. A profile-led fast path in `Quantity` (HANDOVER, "Speed", a Tier 0 re-opening after `wip/readability` merges).
   `_make` and `_set` with their three `object.__setattr__` calls, the `isinstance` checks in `_coerce`, and the
   `__mul__` bookkeeping are the cost. Dekker's TwoProduct is 0.09 s of SPINNING_BATON's 3.7 s. Setting the slots
   through their descriptors, a leaner `_make`, and `math.fma` (Python 3.13) for TwoProduct gain under 3 % each and
   perhaps 30 % together. The readings' bits are unchanged by construction and the comparison tool proves it.
3. Floats in the run, quantities at every reading, where a tier's plan already chose it: Tier 10's two arithmetics
   (`mathematics/numbers.py` on `wip/tier10`: floats for the run, proven quantities for every reading), Tier 11c's grid
   in floats with one proven rounding bound from its discrete energy (D11), Tier 12's gas (`set_gas_arithmetic`). The
   pattern is a Scene choice per component and shows in the record. The Laws table labels the ranges it affects as the
   plans say.

Not planned: C extensions, Cython, `numpy`. Rule 1 forbids them in the engine, and the browser build would lose
them.

## 5. The ideas beyond running

Each with what it is worth, what it costs (in commits of the size this project makes, about a day of agent time
each), and what it needs first.

### 5.0 The book and the presets as one (the owner, 2026-10-08)

At the end of the project, with the restructuring: every preset the book discusses opens from its page, there and then,
running in place beside the text, its controls live. The book's figure is the same run, drawn from the same seed, so the
reader's run and the printed one agree. It rests on the engine in the browser (section 1.2) or the HTTP service (section
2.2), and on each preset's key already named in the book's "In the simulation" blocks.

### 5.1 A run's certificate, re-verified by an independent checker

What: the record (`simulation/record.py`) after a run holds the program, every Scene call, every default with its range
and licensing assumption, every assumption in force, every bend, the seed, the engine's commit, and every check with its
range: at each step the simulated range and the calculator's range and that they overlap (A0.29), the laws' totals
against their start, each event's window and the calculator's moment inside it. The certificate is that record written
out, and `tools/check_certificate.py` re-verifies it without the engine: it reads each step's two ranges as decimal text
and checks they overlap, each law's two totals and the kept flag, each event's window and moment, in Python's
`fractions.Fraction`, so the checker trusts no float and shares no code with the engine (it imports `mathematics` for
nothing). What it cannot re-verify, it says: that the ranges were computed correctly is the engine's claim, held by its
tests. What the checker proves is that the record is consistent and that every check the run claims to have passed, it
passed on the numbers recorded.

Value: the book's problems and the server's results carry a proof a reader can check with a 200-line script. The gas's
and the World's "estimated" labels appear in the certificate where the ranges are estimates, so no certificate claims
more than the engine does. Cost: 3 commits. Needs: the record (architecture plan, commit 0.4).

### 5.2 Natural language to a program through the Claude API

What: `tools/describe.py "a 0.5 kg ball dropped from 20 m onto a floor, how high does it bounce back"` sends the
description with the language's grammar, the unit table, the defaults table and three example programs to the Claude API
(`claude-sonnet-5-5` by default; `claude-fable-5-1` for a hard description, by a flag), receives a program, compiles it,
and feeds the errors back for one more round. The parameter search then asks the person for what the description left
out ("the restitution: the bounce height depends on it, and the description gives none; the default is 1, elastic"), and
the run answers. The API key comes from the environment. The tool is in `tools/`, so the engines never import a network
library (rule P1 to P3).

Value: a person who has never seen the language gets a checked scene from a sentence, and the compiler and the search
close every gap. The book's problems can be drafted this way and checked the same way. Cost: 2 commits plus the prompt's
examples, which are the programs of `simulation/programs/`. Needs: the language through commit 14.

### 5.3 Theories side by side over real data

What: the `with ... off` variant of the language (section 3.12 of the language plan) generalized: a scene run under
several models at once (uniform g beside the planet's pull beside Newton's gravitation; Galilean beside Lorentz velocity
addition; Maxwell–Boltzmann beside Maxwell–Jüttner; Newton beside Einstein for Mercury's perihelion), each prediction a
band with its range drawn over the measured data with its σ, and `readings.evidence`'s verdict for each (A0.40: agrees
within 3σ, disagrees beyond 5σ). The sandbox gains a Theories panel. The record names each model. HANDOVER lists it
under "Upgrades proposed".

Value: the owner's directive in one view: each theory's prediction set beside the data in standard uncertainties, and
the trigger to the next tier seen as the moment a band leaves the data. Cost: 4 commits (the Scene's model switches
as a list, the readings, the panel, the site). Needs: the datasets of each tier (the data registers in the tier plans,
`docs/guides/data.md`).

### 5.4 Time travel: scrub a run, branch it from any step

What: the `Trace` (`simulation/scene.py`, a sample at each step boundary for every body) and `Scene.copy` (a deep copy,
records and all) already hold what this needs. A run's frames are kept. The sandbox's time bar scrubs them (drawing from
the traces); "Branch here" copies the scene at that step and lets the person edit and run on, with the branch drawn
beside the original. Determinism (A8) makes a branch reproducible from its record: the original's record plus the step
and the edit.

Value: the sandbox becomes a place to ask "what if I had pushed here", which is how a student learns a law. The "what
if" presets of every lesson become a gesture. Cost: 3 commits (keeping frames, the scrub, the branch; the browser twin
one more). Needs: nothing new; the record for saving a branch.

### 5.5 The book's problems as programs checked by the engine

In the language plan (section 10 and commit 16): each problem a program the build runs. The answer in the text is the
engine's with its range; `tests/test_book.py` fails when they diverge. The reader runs and edits the problem in the
browser. Cost: 2 commits after the language's commit 11. Needs: the language.

### 5.6 Exports to GIF or video by a pure-Python writer

What: `simulation/export.py` writes a run's frames as an animated GIF (LZW encoding in pure Python, about 250 lines; the
standard library's `zlib` is not needed) or as an uncompressed AVI or an MJPEG stream (each frame a JPEG, which needs an
encoder: a baseline JPEG writer is about 400 lines, or the frames are PNGs through `zlib`, which the standard library
has, inside an APNG). Frames come from the canvas drawing (the site) or from the sandbox offscreen
(`tools/screenshot.py`). Recommended: APNG first (the standard library's `zlib` and `struct` suffice, lossless, every
browser plays it), GIF second for the places that want it. Video left to the owner's tools from the frames.

Value: a preset's run as a file for a lesson, a talk or the book's web pages. Cost: 2 commits. Needs: the frames.

### 5.7 A scene fuzzer

What: `tools/fuzz.py` builds random scenes from the Scene's public calls (bodies with random masses, positions,
velocities, shapes; fields on and off; collisions; watches), seeded, runs each a short way, and checks the invariants
every run must keep: the simulated ranges agree with the calculator's at every step (A0.29). The laws the environment
promises are kept (A5.16). Every event's window holds the calculator's moment. No refusal fires without citing an
assumption (A0.39). And a scene rebuilt from its record gives the same readings.

A failure is saved as a program (`format.py`) in `tests/fuzz_found/` with the seed, and becomes a regression test.
HANDOVER lists it among the upgrades. The differential tests of the arithmetic found the 10²³ rounding this way.

Value: the whole simulation under the differential testing only the arithmetic has today. Cost: 2 commits, then a CI
job on a timer. Needs: the record and `format.py`.

### 5.8 Classroom playlists of presets and questions

What: a playlist is a file, `docs/playlists/<name>.md`, listing presets or programs in order, each with a question
(`ask`) and the answer the engine gives. The lessons window and the site show a playlist as a sequence with a "next". A
teacher writes one by hand or from the gallery. The answers are checked by the build as the book's problems are.

Value: a lesson plan that runs. Cost: 2 commits. Needs: the language's `ask`.

### 5.9 Worlds: small games, each a subset of the engine around one idea

What: `docs/project/plans/archive/next_session.md` (form 3) names them: a world is one page of the site and one HTML
file to send, built around a goal and levels ("The Moon test": set the Moon's fall from the apple's and be scored on the
1/3600 within its range; "Billiards in another universe"; "The slinky"; "Rendezvous"; "The bridge"; "Maxwell's demon";
"Michelson on a moving Earth"). A world declares the tier it needs, and because no tier imports a later one the build
ships those modules alone (a Tier 5 world carries Tiers 0 to 5). After the restructuring, the `TIER` constants select
them. A level ends when the player finds the scenario the tier cannot handle, the project's own trigger made into the
game's way forward. A score is a verdict on proven ranges.

Value: the lessons' "what if" turned into play, and the triggers felt before they are read. Cost: 3 commits for the
first world and the build that cuts a tier's subset; 1 to 2 per world after. Needs: the browser sandbox (B1 to B5)
and the language, since a level is a program with a goal.

### 5.10 An editor and a notebook for the language

What: an extension for VS Code (the language's colours from the grammar, dimension errors underlined as one types by
`simulation.language.compile` run on each change, a preview pane showing the run) and a `%%scene` cell for Jupyter,
with JupyterLite (Pyodide again) for the book's problems as notebooks in the browser (`docs/project/plans/archive/next_session.md`,
form 6). Value: the language where people already write. Cost: 3 commits (the extension's grammar file is generated
from `parser.py`'s keyword tables; the cell magic is forty lines). Needs: the language through commit 11 and the
wheel (B1).

### 5.11 A web component to embed

What: `<motion-scene src="fall.mm">` on any page loads the engine under Pyodide and draws the scene with the site's
canvas, so the book's applets are available to anyone writing about physics (`docs/project/plans/archive/next_session.md`, form 7).
Value: the engine on other people's pages. Cost: 1 commit after B5 (the sandbox page's drawing and worker as a
custom element). Needs: B1 to B5.

### 5.12 Ranked by value per unit of effort

| Rank | Idea | Value | Cost (commits) | Needs first |
|---|---|---|---|---|
| 1 | The certificate and its checker (5.1) | a proof with every result; small | 3 | the record |
| 2 | Time travel (5.4) | the sandbox as a place to ask what if; the traces exist | 3 | the record |
| 3 | The book's problems as programs (5.5) | every problem checked, runnable | 2 | the language to commit 11 |
| 4 | The scene fuzzer (5.7) | finds what no preset does | 2 | the record, `format.py` |
| 5 | Theories side by side (5.3) | the owner's directive in one view | 4 | the datasets |
| 6 | The browser sandbox (section 1) | the project for everyone, no install | 9 | the architecture's packages help; not required |
| 7 | The command-line runner and the service (section 2) | the engine as a service; cached, seeded | 6 | the language |
| 8 | Natural language to a program (5.2) | a scene from a sentence | 2 | the language to commit 14 |
| 9 | PyPy and the fast path (section 4) | runs three to eight times faster; measured first | 3 | `wip/readability` merged |
| 10 | Playlists (5.8) | lesson plans that run | 2 | the language's `ask` |
| 11 | GIF and video (5.6) | files for talks and pages | 2 | frames |
| 12 | The desktop app packaged (section 3) | an app without Python | 3 | nothing |
| 13 | Containers (2.3) | the service deployed anywhere | 2 | the service |
| 14 | A web component (5.11) | the engine on any page | 1 | B1 to B5 |
| 15 | An editor and a notebook (5.10) | the language where people write | 3 | the language, B1 |
| 16 | Worlds (5.9) | the triggers as play; wide reach | 3 + 1 to 2 each | B1 to B5, the language |

The browser sandbox ranks sixth by this measure and first by reach, and `docs/project/plans/archive/next_session.md`
("The forms it can ship in") recommends the website first, the worlds next, the server when a scene outgrows the
browser, the desktop app last. The two orders agree once the certificate, time travel and the fuzzer (eight commits that
need the record alone) are read as the end phase's first week, before the browser's nine. Decision 1 puts it to the
owner.

## 6. The order, as one sequence

After the architecture's stage 0 (the record) and the language's commits 1 to 12:

1. The certificate and its checker (5.1).
2. Time travel (5.4).
3. The scene fuzzer (5.7), on a CI timer.
4. The browser: B1 to B5, then B8 and B9; B6 and B7 as the tiers' overlays are wanted.
5. The book's problems as programs (5.5); theories side by side (5.3) as datasets land.
6. The runner and the service, S1 to S3; the containers, S4 and S5; S6 with the searches.
7. Natural language to a program (5.2).
8. PyPy measured; the fast path; the floats-in-the-run pattern where the plans chose it.
9. Worlds, the web component, the editor and the notebook.
10. Playlists, exports, the desktop packages.

## 7. Risks

| Risk | Mitigation |
|---|---|
| Pyodide's size and load time (about 10 MB, seconds) | the port's applets run first; the engine loads in a worker and takes over; the site is served with the files cached by the browser |
| The browser sandbox diverging from the desktop one | the panels described as data from `viz/`'s tables; the screenshot comparison for a dozen presets in CI |
| A second drawing implementation (JavaScript) | one projection, `viz/projection.py`, ported line for line and checked by screenshots; the port is of geometry alone, no physics |
| PyPy giving different bits | `tools/compare_runs.py --against` over every preset before any PyPy worker is used; PyPy's floats are binary64 and its `math` is C's |
| The service abused as compute | the run-time budget, the cache, a request size limit, no shell access; the owner hosts it or not |
| The desktop package's size with QtWebEngine | the book inside the app is optional (decision 5); the lessons window without it is about 150 MB smaller |
| The Claude API in a tool | `tools/` alone, outside the engines; the key from the environment; the output compiled and checked before it runs anything |
| The certificate claiming more than the engine proves | the checker copies the engine's "proven" and "estimated" labels into every line and verifies only consistency, as 5.1 says |

## 8. Decisions for the owner

| Id | Decision | Recommendation |
|---|---|---|
| 1 | The order: the browser first (reach), or the certificate, time travel and the fuzzer first (value per effort) | The three small ones first (about eight commits), then the browser: they need the record alone, and the browser needs the architecture's packages to build a clean wheel. |
| 2 | Pyodide in the repository (`site/pyodide/`, about 10 MB) or fetched by the build script and kept out of git | Fetched and pinned by version and hash, out of git; the directive asks for assets built by a script and kept as local files, which a pinned fetch satisfies, and the repository stays small. |
| 3 | The solid view in the browser on `<canvas>` (the Python's projection) or WebGL | Canvas first, line for line with `viz/projection.py`; WebGL when a scene has more bodies than a canvas draws smoothly (Tier 12's 400 discs). |
| 4 | The service on the standard library's `http.server`, or a framework | The standard library: the service is small, and the engines' rule of no third-party packages extends naturally to the one tool that serves them. |
| 5 | The book inside the desktop app (QtWebEngine, about 150 MB) or opened in the system's browser from the app | Opened in the system's browser by default; a flag of `tools/package.py` includes QtWebEngine for an offline classroom. |
| 6 | PyPy as the server's worker interpreter | Measure first (one commit); adopt if every preset's readings match bit for bit and the gain is at least three times. |
| 7 | Hosting the site and the service | The owner's; the plan builds files and images and publishes nothing. |
| 8 | Exports: APNG first, GIF second, video left to the owner's tools | Accept. |
| 9 | The Claude API model for descriptions | `claude-sonnet-5-5` by default, `claude-fable-5-1` by flag; the compiler and the search check the output either way. |
| 10 | A CI job for the fuzzer on a timer, with failures saved as programs | Accept: nightly, two minutes, seeds recorded. |
