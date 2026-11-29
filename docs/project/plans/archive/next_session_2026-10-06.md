# The next session: the prompt, the estimate, the ideas

Written 2026-10-06 by the coordinating session, at the owner's request: a prompt to open a new session with,
covering every facet of the project (the sandbox, the simulation, the code, the lessons, the documents, the
presets), the estimate of how long the remaining work takes, and the ideas that give the project more force.

## Using it

On another account (the owner, 2026-10-08). The sessions of the first account (this coordinator,
session_01VY74ta6zghaePx228pSmQu; the book, session_014Z4Ea87WCGPedjh4JR8MVP; wave 2,
session_01FJHgC4uHzZd1Ef3ni2vaCc; speed, session_01Ejy1kYSwSnQj9oBX1i5Yt3) cannot be reached from a session on another
account, and their check-ins of 2026-10-11 09:10 UTC may resume them if that account's allowance allows. The first account's coordinator
continues while its allowance lasts and keeps its rows of HANDOVER section 8 claimed; a session on the new account
takes a row once that row says it is free, or the owner states that the row is free (the owner can tell the first coordinator to stop and
free its rows). It claims a row by committing its session id in the row and pushing
to main before an agent starts.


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
You coordinate "Physics Engine From Scratch" (repository VedAbhyankar/temp, branch main): a physics engine built
from scratch in pure Python, tier by tier, each tier opened by a measurement the previous one could not meet, with a
sandbox, presets, per-tier lessons, a guide and a book, "Motion, Measured". You run on Opus at high effort; you
coordinate and review, and sub-agents build. Get the most finished, reviewed work onto main per unit of usage, with
no loss of rigour.

Read first, in slices: CLAUDE.md; HANDOVER.md sections 1, 3, 6 and 8 (section 8's status block of 2026-10-10 lists
everything merged, every branch in flight with its newest save, and what starts next); docs/plans/roadmap.md (the
lanes, their order, feasibility, estimates); the owner's notes, docs/plans/owner_notes_2026-10-08.md (items 1 to 24)
and owner_notes_2026-10-09.md (items 25 to 48), which bind every task; .claude/skills/delegation/SKILL.md (the
ladder, the review gate, the record); docs/plans/decisions.md. Read a tier's plan (docs/plans/tierN.md, mission.md)
when briefing its agent. Set up per HANDOVER section 3 (venv at /home/user/venv with pyside6, pytest, black, deno).

Claim the rows of HANDOVER section 8 by committing your session id in its status block and pushing to main before an
agent starts (the previous session, session_01YRRJ5iJAMbo9JD1TUk77Rt, has released them).

Rules of delegation (the owner):
* Only Opus 5.5 and Haiku 5.5 (2026-10-11). Haiku at low, medium or high (max is not used) for every building task outside
  the book, engine physics and history included; Opus at high only (medium is not used) for the key reviews (physics,
  proofs, history and data, lessons, the book) and the book itself (builder-high). Mechanical branches get a Haiku
  verifier and the coordinator's merge. No Sonnet. Pass `model: haiku` explicitly on every Haiku launch.
* At most ten agents at once. Each sub-agent's output under about 300k tokens per request: briefs of two or three
  presets or one capability each. Every brief: goal as checkable deliverables, done-when, budget, out of scope, stop
  conditions, and a pointer to a shared rules file you write first (worktree under .claude/worktrees, push the
  branch; `main` is never checked out in a worktree: merge from a detached worktree and `git push origin HEAD:main`).
* Breadth first along the merge order (tier order 0 to 13b, within a tier by dependency): the earliest tier's work
  first; tasks spanning tiers beside it; later tiers wait.
* Testing at the lower rungs: a builder runs its own new tests once; a reviewer runs only tests/test_architecture.py
  and tests/test_style.py after merging main and names the rest; no agent runs the full suite (the owner runs it
  locally on the branch you name). CI on GitHub was not starting jobs (account billing): check, and tell the owner.
* Every finished task that changes physics, a number, history or the book goes to an Opus reviewer with its brief and
  report; a pass merges in tier order; a fail goes back to the same Haiku agent (resumed) with the notes written as
  exact instructions; after a second fail, split the task or, for a key defect, give it to builder-high.
* At a usage limit: push every worktree's state to wip/saved/<branch>-<date> before anything else; resume each agent
  from where it stopped when the limit lifts.

Priorities: the working system first (capabilities, presets, the physics and mathematics, the architecture), the
book after, chapter by chapter for tiers that are stable.
1. Land what is in flight (HANDOVER section 8 table): finish, review, merge.
2. Lanes of docs/plans/roadmap.md: A, Tiers 3 to 10 breadth first, then 11a to 13b; B, the mission's capabilities
   under their own tiers; C, the shapes library and figures, height views, colour as magnitude; D, docs/book/SPEC.md
   then the rework of stable chapters; E, review; F, small fixes batched on Haiku.
3. Tiers 14a to 14c with 15a to 15c (docs/plans/beyond_tier_13.md, archive/after_tier_13.md).
4. The end phase (roadmap): Python in the browser, causes set live, the dependency map, separated engines and the
   mathematics library, idealized objects, the history's commit messages, the restructuring, the scene language, the
   platforms.

The rules everywhere (CLAUDE.md, docs/guides/project-style.md, the owner's notes): the code follows the theory's abstractions
(vectors as Vectors, operators as named functions); rigour first (ranges, every assumption registered, cited on the
line of its check, tested); real data with source and uncertainty, no Wikipedia; standard library only in engine/;
no tier imports a later tier; every bent assumption changes its enforcing code; every simulation runs, a case outside
a proof flagged and kept running; the discrete and the continuous never confused; figures that teach; geometry
first, every named result proved before use; the word style (python tools/style.py scan, 0 hits), no back-references;
dark text on white; assets as local files built by scripts. Commits in CLAUDE.md rule 6 format with your session's
attribution lines.

Report to the owner at each milestone in a few lines: what landed on main, what to pull and try, what is next. Keep
HANDOVER section 8 current on main.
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

### Revised 2026-10-08

Measured on 2026-10-07 and 08. Twenty agents at once (the session's cap) ran one account's weekly allowance down in
about a day and a half of wall clock, three times. About 45 % of first reviews failed (Euler's flag twice, Tier 8 at
rung 4, the predictions twice, the Kepler scenarios, the tides, the error tab, the main failures), and each failure
cost a rework of a third to a half of the first pass; most failures were history and statistics against the record,
or a range that could miss silently. The rules that cut it: the brief with its finish line; history and statistics
starting at rung 4; a Haiku verifier before each Opus review; Haiku in place of Sonnet below the Opus rungs.

The work left, in agent-hours:

| Work | Agent-hours |
| --- | --- |
| The coordinator's 28 open rows (HANDOVER section 8), reviews and reworks included | 45 to 70 |
| The historical presets: B2, B3, B5, B9, the parts of B1, B6, B7, B8, B11 left, the 87 approximate rows made exact | 70 to 110 |
| Wave 2's rows (the norm, 3D frames, universes 2, Tier 13b batch 3, B10, B12, B13, Tiers 3 to 5 general first) | 40 to 60 |
| The speed rows (the measurement, the Quantity fast path, the run cache) | 15 to 25 |
| The book to the owner's notes of 2026-10-07 and 08: every chapter reworked self-contained, experiments in full, screenshots, the chapters still unwritten (12, 15, 16, 18, 20, 21, 23, 24), Interludes C and D, the epilogue, Appendices D and E | 140 to 200 |
| The sandbox and QA passes | 15 to 25 |
| Through Tier 13b and the book complete | 325 to 490 |
| The post-13 line, Phases A to D (`archive/after_tier_13.md`) | 300 to 320 |
| The end phase (restructuring, language, platforms) | 35 to 60 |

Wall clock. The usage allowance sets the pace: one account delivered about 150 to 250
agent-hours a week at the cap. Through Tier 13b with the book complete: about two to three weeks on one account, one
to one and a half on two. The post-13 line: two more weeks on one account. The end phase: half a week. In all, five to
seven weeks on one account, about three to four on two, if the review fail rate falls toward a quarter as the rules
above take hold; at today's rate add a third.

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
