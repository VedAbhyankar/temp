# The next session: the prompt, the estimate, the ideas

Written 2026-10-06 by the coordinating session, at the owner's request: a prompt to open a new session with,
covering every facet of the project (the sandbox, the simulation, the code, the lessons, the documents, the
presets), the estimate of how long the remaining work takes, and the ideas that give the project more force.

## Using it

Open a new cloud session on `VedAbhyankar/temp`, branch `main`, and paste the prompt below.

Agents keep in step through git alone. Within a session, the coordinator gives each agent its own worktree and
`wip/` branch, and every agent merges into `main` by the protocol in the prompt; a conflict is resolved at the
merge by the agent that meets it. Two sessions share only the repository: neither knows the other's agents, and
both would read the same list of workstreams in `HANDOVER.md`. So one session coordinates at a time. When an
earlier session's agents may still be running, the new session takes only workstreams no live session has claimed:
the claims are the "Session" column of the workstream table in `HANDOVER.md`, section 8, and a claim is made by
committing the session's id there and pushing it to `main` before an agent starts. A push refused because `main`
moved means fetch, re-read the table, and claim again, so two sessions cannot claim the same row. An agent of a
session whose container has ended stops; its pushed commits stay on its branch, and the next session resumes from
them.

Three plans the prompt relies on are being written on branch `wip/architecture-plan`, to land on `main`:
`docs/plans/architecture.md` (the three engines), `docs/plans/language.md` (the scene language, its compiler, the
parameter search) and `docs/plans/platforms.md` (the browser, the server, containers, the desktop app, and the
other ideas ranked by value per unit of effort).

## The prompt

```text
You are the coordinating session of "Physics Engine From Scratch" (repository VedAbhyankar/temp, branch main): a
physics engine built from scratch in pure Python, tier by tier, each tier opened by a measurement the previous one
could not meet, with a sandbox, presets, per-tier lessons, a guide, and a book, "Motion, Measured". Take it to its
goal and give it the finish of a product.

The goal, in order of priority, run in parallel wherever the work is independent:
1. Every tier through 13b on main in code, rich: engine, the Scene's support in its own module, readings, sandbox
   panels, many presets (historical with real data, everyday, wacky, alternate universes), explainers with numbers
   read from runs, the lesson docs/tier_notes/tierN.md, a walkthrough, a guide page for the hardest part, and the
   trigger to the next tier against real historical data with each theory's prediction beside it.
2. The book complete, by docs/book/STYLE.md and docs/book/OUTLINE.md.
3. Tier 14 (quantum mechanics: 14a waves of matter, 14b the atom, 14c spin, measurement and entanglement) in full,
   and Tier 15a to 15c (general relativity) beside it, by docs/plans/beyond_tier_13.md.
4. A finish across every facet (below).
5. At the end, once 1 to 4 are on main, and on top of that final state: the restructuring into a mathematics
   engine, a physics engine and a simulation and UI engine (docs/plans/architecture.md), as one phase of commits
   each leaving main running; then the scene language, its compiler and the parameter search that finds the least
   a user must state (docs/plans/language.md), built on the three engines; then the platforms
   (docs/plans/platforms.md). Nothing before the end is shaped toward the restructuring: the tiers keep today's
   layout.

Two sessions at once. Before launching an agent, claim its workstream: write this session's id in the "Session"
column of the workstream table in HANDOVER section 8, commit, and push to main; if the push is refused, fetch,
re-read the table, and claim again. Take only rows no live session holds. Resume a stopped row from its branch.

Read first, in this order: CLAUDE.md; HANDOVER.md (all; section 8 lists every workstream and branch); the spec at
the repository root; docs/plans/decisions.md; docs/plans/next_session.md; docs/plans/architecture.md, language.md
and platforms.md; docs/STYLE.md; docs/book/STYLE.md with docs/reference/; docs/DATA.md; docs/UNIVERSES.md; the
tier plans in docs/plans/. Then set up (HANDOVER section 3), run the suite, every preset (tools/run_preset.py), the
sandbox offscreen with presets from every tier (tools/screenshot.py), the guide and the book's builds, and write
down what is broken before starting anything.

How to work. You coordinate; agents build. One agent per workstream, each in its own worktree on a wip/ branch,
with a full brief: the files to read, the scope, the rules below, the integration protocol. Each agent commits
after every step, pushes its branch, and merges each finished step into main itself: fetch main, merge, re-run
what it touched plus tests/test_architecture.py and tests/test_style.py, push to main, retry if main moved. main
must always run: the owner pulls it to try the project. After each merge one QA agent checks main end to end
(HANDOVER section 8) and fixes and upgrades what it finds; one QA pass at a time. An agent stopped by a limit
leaves a commit marked "work in progress" on its branch and is relaunched from it. You keep HANDOVER sections 4
and 8 current on main, and give the owner a short update at each milestone: what landed, what to pull and try,
what is next. Throughput counts: the most finished work per unit of time.

The rules (CLAUDE.md holds them in full). Rigour first: every number a proven range, every assumption registered,
enforced on the line of its check with its id, and tested; every simplified formula derived from the general law
and shown to agree within the ranges; real data with its source and uncertainty (docs/DATA.md), agreement within
3 sigma and disagreement beyond 5, labelled statistical. A relaxed assumption, for a tier or an alternate
universe, changes the code that enforces it, in a logged re-opening. Where A5 (forces act at once) is relaxed,
every force so far is shown at its finite speed: sound in a chain, the falling slinky, gravity at c, retarded
fields. Statistical mechanics, thermodynamics, electromagnetism and optics exhaustive, with 2D and 3D. The standard
library only in engine/; a tier never imports a later tier; vector notation; dt small enough that the integrator's
error does not move a result. Commits in CLAUDE.md rule 6 format, granular and complete. The word style of
docs/STYLE.md, with no emphasis markers; tools/style.py scan reports 0 hits. Dark text on white. Assets are local
files in the repo built by scripts. Substance first: physics, simulation, presets and explanations; tests follow.
Where a question is open, decide as you judge best and record it in docs/plans/decisions.md.

The finish, facet by facet:
- The sandbox. It opens on a gallery of presets with thumbnails drawn from runs, grouped by tier and by kind
  (history, everyday, wacky, alternate universes); one click runs one. The world view is large and smooth at any
  run speed (the engine steps in a worker, the view draws interpolated frames), with trails, force and velocity
  arrows with a legend, field lines and intensity maps, a 3D camera, and measuring tools (ruler, protractor,
  stopwatch) that read proven ranges. Bodies are dragged, flicked to throw, edited in place with units; walls and
  ramps are drawn; undo and redo; scenes saved and loaded. A Universe switcher bends a law with a slider and shows
  the run beside our universe's. Theories run side by side, each prediction a band over the measured data. A run
  can be scrubbed and branched from any step, and exported as an image or an animation.
- The simulation. Explainers computed from runs ({{run:KEY t=10 x.y}} placeholders filled by a build script and
  checked by a test). A scene fuzzer checking the invariants. Real orbits from JPL Horizons under simulated ones.
  The contact's moment found within the step. Speed: a profile-led fast path in Quantity, PyPy for headless runs.
- The code. Readable modules (short docstrings, derivations in the notes); scene.py and readings.py split by
  tier; the suite fast enough to run on every merge.
- The lessons. Each tier's lesson says why each law must be so, runs the "what if" in the sandbox with its numbers,
  sets theory beside historical data, shows the alternate universe where the law fails, and carries figures and
  interactive elements an undergraduate or graduate course would use.
- The presets. Many per tier, each with an explainer, its evidence rows, and its assumptions; later, each a
  program in the scene language.
- The documents. The README as a front door, with images and animations from runs; the guide; the book with its
  apparatus (notes, bibliography, glossary, chronology, indexes, dossiers); HANDOVER current.

Done means: every tier through 13b and Tier 14a to 14c on main, rich; the book built whole; the three engines in
place with the architecture test enforcing them; a scene file compiled and run from the command line and in the
browser, with the parameter search naming what the user must state; and the full suite, every preset, the sandbox,
the guide and the book passing the QA pass on main.
```

## The estimate

Measured on 2026-10-06 between 15:00 and 20:45 UTC, from the agents' own transcripts and the repository: 57 agent
runs logged 29.5 agent-hours of activity, and all branches gained 170 commits (merges aside) and 58,700 inserted
lines, 18,400 deleted (rework included): about 6 commits and 2,000 lines an agent-hour, the plans' prose included.
Twenty agents were launched, yet on average about five were working at any moment; the rest waited on the
account's rate and spend limits, which stopped every agent three times that day.

Where an agent's time goes, measured over all 57 runs:

| Task | Share of agent time |
| --- | --- |
| the model reading, reasoning and writing | 48 % |
| running tests | 15 % |
| other shell work (setup, searches, scripts written for one check) | 14 % |
| running presets and checks in Python | 8 % |
| builds (the guide, the book, the assumptions tables) | 5 % |
| web research for sources | 4.5 % |
| formatting, the style scan, git, screenshots | 4.5 % |

By workstream, in agent-hours that day: tier builds 12.6 (43 %), lessons 5.0 (17 %), engine work across tiers
(Newton's laws, alternate universes, the World's error model, the Earth's presets) 4.6 (16 %), the sandbox 2.5
(8 %), readability 2.4 (8 %), the book 1.6 (5 %), the QA pass and the plans 0.8 (3 %). The model's share is what
the spend limit counts; tests and runs cost container time, and a faster suite (a fast path in `Quantity`, the
suite split across processes) buys back much of the 15 %.

The work left, in agent-hours, estimated from that rate:

| Work | Agent-hours |
| --- | --- |
| Tiers 8 to 13b on main, rich (nine sub-tiers, 6 to 10 each) | 55 to 90 |
| The sandbox's home for each tier, the QA passes and their fixes | 15 to 25 |
| The book (24 chapters, 5 interludes, the epilogue, the appendices, the apparatus) | 50 to 80 |
| Tiers 14a to 14c and 15a to 15c | 35 to 60 |
| At the end: the restructuring | 10 to 15 |
| At the end: the scene language, its compiler, the parameter search | 15 to 25 |
| At the end: the platforms | 10 to 20 |
| Total | 190 to 315 |

Wall clock is the agent-hours divided by the agents working at once, with a floor set by the chain of
dependencies (11a, then 11c, then 11d and 13b, then Tier 14, then the restructuring, the language and the
platforms in turn). At five agents working at once: every tier through 13b in code in about one day, the book
alongside in one to two, Tiers 14 and 15 a day more, and the end phase about a day and a half: three to four days
running round the clock. More agents at once shorten the first parts; the chain sets the floor. Each stop on a
limit adds its wait.

Quantum mechanics is Tier 14 (14a waves of matter, 14b the atom, 14c spin, measurement and entanglement, 14d
quantum statistics); general relativity is Tier 15 (15a clocks in gravity, 15b geodesics in the Schwarzschild
metric, 15c light and time delay, 15d gravitational waves); Tier 16 is a sketch of relativistic quantum mechanics
and fields (`docs/plans/beyond_tier_13.md`).

## The ideas

Ranked by value per unit of effort; `docs/plans/platforms.md` gives each its cost and its order.

1. The browser, with nothing to install. The engine is standard-library Python, so Pyodide runs it unchanged: a
   static site with the sandbox, the lessons, the guide and the book, every applet on the real engine in place of
   the JavaScript port. The rule that kept numpy out of the engine pays for itself here.
2. The scene language as the project's interface. A preset, a book problem, a student's experiment and a program
   written by Claude from a plain description are all the same kind of file, checked for dimensions before it
   runs.
3. The parameter search as the language's companion. The World's sensitivities (A5.23 to A5.26) say which unstated
   parameters move the asked-for answer beyond its tolerance; the interval arithmetic proves the rest irrelevant.
   The user is asked for those few, and everything else takes a stated default with its range and assumption id.
   For a goal ("the angle for a range of 100 m within 1 cm"), a search on intervals returns the answer with a proof.
4. A run's certificate. Inputs, the assumptions in force, the universe's bends, every check and its range, written
   by the run and re-verified by an independent checker: the project's rigour made into something a reader holds.
5. A server and a container. A command-line runner (a scene file in, readings and an animation out) and an HTTP
   service (a program in; frames, readings, verdicts and the certificate out), runs cached by content hash and
   seeded; one container image for the service and the headless renderer.
6. Theories side by side over real data, and the Universe switcher's comparison with our universe.
7. Time travel: a run scrubbed and branched from any step, the branches compared.
8. The book's problems as programs, a reader's answer run and judged with its range.
9. Classroom playlists: a teacher's sequence of presets and questions, run in the browser.
10. The desktop app packaged, for a reader with no Python.

## The forms it can ship in

Each form is built at the end, on the three engines, by a script in the repository; where it is hosted or
published is the owner's choice. The engine needs only Python's standard library, which keeps every form small.

1. A website that runs offline. One folder of static files, `site/`, built by `tools/build_site.py`. It opens on
   the gallery of presets; a click opens the sandbox drawn on a canvas (WebGL for 3D), with the inspector at the
   side, the run strip below, and the lessons and the book a tab away, every figure live. The engine runs in the
   browser under Pyodide, unchanged; nothing is sent to a server. Installable on a phone or tablet as a web app
   that works without a network. The first visit downloads about 10 MB; runs are two to three times slower than
   on the desktop, enough for every lesson and too slow for the largest gases and grids, which the server
   (form 4) runs.
2. A desktop app: an `.exe` for Windows, an `.app` for macOS, an AppImage for Linux. Today's PySide6 sandbox frozen
   by PyInstaller or Briefcase, about 100 to 150 MB with Qt, built for each system by the CI. A double click opens
   the sandbox with every preset, the lessons and the book, offline. Signing the installers avoids the systems'
   warnings and needs the owner's developer accounts.
3. Worlds: small games, each a subset of the engine around one idea, with a goal and levels. A world names the
   tiers it needs, and because no tier imports a later one, its build ships only those modules: a Tier 5 world
   carries Tiers 0 to 5 and nothing else. Each world is one page of the website and also a single HTML file to
   send to someone. Examples: "The Moon test", where the player sets the Moon's fall from the apple's and is
   scored on the 1/3600 within its range; "Billiards in another universe", restitution 1.2 and negative mass;
   "The slinky", predicting when the bottom moves; "Rendezvous", catching a satellite by braking; "The bridge",
   loading constraints until a joint fails; "Maxwell's demon", sorting molecules and paying for it in entropy;
   "Michelson on a moving Earth". The levels follow the tiers: a level ends when the player finds the scenario the
   tier cannot handle, the project's own trigger made into the game's way forward. A score is a verdict on proven
   ranges: the shot lands in the hoop for every value the inputs allow.
4. A server in a container. One image runs the service (a scene program in; frames, readings, verdicts and the
   run's certificate out, as JSON), the website from form 1, and a worker for long runs under PyPy. A classroom
   runs it on one machine; heavy scenes run there and stream to the browser.
5. A command-line tool installed by pip: `mm run fall.mm --until 3s --render fall.gif`, `mm check run.cert`,
   `mm lessons`. The smallest form, and the one the others call.
6. An editor and a notebook for the language: an extension for VS Code with the scene language's colours,
   dimension errors underlined as one types, and a preview pane; a `%%scene` cell in Jupyter, and JupyterLite
   (Pyodide again) for the book's problems as notebooks in the browser.
7. A web component to embed: `<motion-scene src="fall.mm">` on any page, the book's applets made available to
   anyone writing about physics.

Recommended: the website first (it covers the desktop, the phone and the classroom in one build, and the worlds
and the embed are pages of it), the worlds next, the server when a scene outgrows the browser, the desktop app
last.
