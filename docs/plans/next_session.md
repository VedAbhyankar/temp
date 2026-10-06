# The next session: the prompt, the estimate, the ideas

Written 2026-10-06 by the coordinating session, at the owner's request: a prompt to open a new session with,
covering every facet of the project (the sandbox, the simulation, the code, the lessons, the documents, the
presets), the estimate of how long the remaining work takes, and the ideas that give the project more force.

## Using it

Open a new cloud session on `VedAbhyankar/temp`, branch `main`, and paste the prompt below. If agents of an earlier
session are still pushing (`HANDOVER.md`, section 8, lists every branch), the new session resumes their branches
where they stopped; agents of both sessions merge into `main` by the same protocol, so they can run side by side.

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
5. Once Tier 13b's code is on main: the restructuring into a mathematics engine, a physics engine and a simulation
   and UI engine (docs/plans/architecture.md); the scene language, its compiler and the parameter search that finds
   the least a user must state (docs/plans/language.md); the platforms (docs/plans/platforms.md). The language's
   front end may start earlier, compiling to today's Scene calls.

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

The basis: Tiers 0 to 7 took about two days of sessions (2026-10-05 and 06), much of it rework; on 2026-10-06 up to
twenty agents ran at once, and a tier's agent landed its core in under a day. The binding constraint is the
account's spend and rate limits: on 2026-10-06 the agents stopped three times and waited for the reset, and each
stop costs its wait. The times below assume agents running through the day.

| Milestone | Agent-days | Wall clock |
| --- | --- | --- |
| Tiers 8 to 10 on main, rich | 4 to 6 | 1 to 2 days (running now) |
| Tiers 11a to 11d and 12 on main, rich | 8 to 12 | 3 to 5 days (11a gates 11b and 11c; 11c gates 11d's waves) |
| Tier 13b on main | 2 to 3 | 4 to 7 days from now (needs 11c and 12) |
| The sandbox giving every tier a home, and the QA passes | 3 to 4 | alongside the tiers |
| The book: 24 chapters, 5 interludes, the epilogue, the appendices | 15 to 25 | 2 to 3 weeks, each part a few days behind its tiers |
| Tier 14a to 14c (quantum mechanics) | 5 to 8 | 1 week after 13b; 14a can start once 11c's grid is on main |
| Tier 15a to 15c (general relativity) | 4 to 6 | beside Tier 14 |
| The restructuring into three engines | 5 to 8 | 1 to 2 weeks, after 13b |
| The scene language, its compiler, the parameter search | 6 to 10 | 1 to 2 weeks; the front end can start before the restructuring |
| The browser, the server, the container | 4 to 6 | 1 week, after the restructuring |

In sum: every tier through 13b in code in one to two weeks; with the book, two to three weeks; with Tiers 14 and
15, the restructuring, the language and the platforms, five to eight weeks.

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
