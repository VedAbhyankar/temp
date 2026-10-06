# Style

This sheet fixes how the project is written: the tier notes, the walkthroughs, the explainers, the README, the
sandbox's own words, docstrings, comments and commit messages. It follows the style rules of UniverseBuilder, the
sister project (`~/Desktop/UniverseBuilder`, its `CLAUDE.md` §Word style and `book/STYLE.md`), which draw on Steven
Pinker's *The Sense of Style* (classic style, the curse of knowledge) and Helen Sword's *Stylish Academic Writing*
(concreteness). `tools/style.py scan` enforces the word style, and `tests/test_style.py` runs it.

## Word style

Followed everywhere, with no exception. State what a thing is. Never define it by what it is not:

- no "X, not Y", "not X but Y", "X — not Y", "not because X but because Y";
- no "rather than" and no "instead of";
- no "not just", "not only", "not merely";
- no intensifiers: "actually", "genuinely", "genuine", "really", "simply", "truly", "honestly", "merely";
- no foil set beside a statement: "X, never Y", "its A, never B", "A and never B". A "never" stays where it is
  itself the fact: a rule ("energy never drives a step"), a refusal, a conserved quantity.

The one exception is a quotation: a source's words keep their form. `tools/style.py` lists every exception it
allows, each with its reason.

Rewrite by saying the positive fact. "Estimated, not proven" becomes "estimated; the bound is unproven", or better,
says what the estimate is: "estimated from a run at half the step". "A force, not a field" becomes "a force between
two bodies". "Rather than accumulate, it computes" becomes "it computes the place directly from the time".

## Voice

- **Classic style.** The writer has seen what the simulation does and shows it to the reader: this body, at this
  moment, at this place, for this reason. The reader is intelligent and has not seen it yet. Every term, symbol and
  step the reader needs is given where it is first needed; what a specialist would skip is explained.
- **Plain English order.** Subject, verb, object. A sentence of moderate length, with an active verb and a concrete
  subject: "The ball lands at 2.02 s", "Euler's car lags 1 m behind the true one at 10 s". No chains of appositive
  clauses ("Two bodies that touch, their centres no farther apart than..., while closing collide"): split them into
  sentences, each with one job.
- **Concrete.** Ideas are carried by things and numbers: the 0.17 kg billiard ball at 2 m/s, the 48.02 J Euler gains
  in 10 s. Each abstraction is followed by its example, worked.
- **Formal and modern.** Precise and measured, without colloquialism or rhetoric. The "we" of a derivation ("we can
  now add the two steps") is the only "we".
- **No padding.** No restatement for its own sake, no summary of what was just read, no announcement of what a section
  will do in place of doing it. A paragraph has one job and ends when it is done.
- **Assumption ids** (A0.29, A5.4) go in parentheses after the statement they support, as references. They are never
  the subject of a sentence and never stand in for the statement.

## Terms

One term per concept, used everywhere. Each tier's notes and walkthrough define a term at its first use; the explainers use the terms plainly, with no gloss repeated from one explainer to the next, since each is read beside the sandbox and its walkthrough. These are fixed:

| Term | Meaning |
|---|---|
| **the simulation** | the scene stepped forward, step by step, by an integrator |
| **the calculator** | the closed-form answer the scene works out beside the simulation for each body, from the formulas (x = x₀ + v₀t + ½at² and its kin); a body's simulated state is checked against it every step |
| **a range** | the interval every number carries, value ± radius, holding every value its inputs allow, rounding included |
| **agrees** | two ranges overlap |
| **a step**, **dt** | one advance of the clock, and its length |
| **the declared error** | what an integrator leaves out of a step (its truncation), added to the ranges so that they still hold the true motion |
| **a watch** | a question the scene asks as it runs: when does a body reach a place or a speed, when do two meet |
| **an event**, **its window** | a watch's answer, noticed in a step, and the stretch of time it surely lies in |
| **validated** | an event whose window holds the calculator's moment for it |
| **a body without a mass** | Tier 0 and Tier 1's body: its acceleration is given directly |
| **a body with a mass** | Tier 2's body: its acceleration is the net force over its mass |
| **a preset**, **its explainer** | a ready-made scene, and the page that explains it |
| **the sandbox**, **the lessons window** | `python3 -m viz` and `python3 -m viz.lessons` |

## Mathematics

Every rule stated in words is also given as an equation in modern notation, every symbol defined, and worked on the
scene's own numbers. A derivation is given where the reader needs it to follow the argument; a table of computed values
where a computation has many steps. Units are written with every number.

## The tier notes (`docs/tier_notes/tierN.md`)

A tier's notes are its lesson. They open with the scene the previous tier could not handle, posed so the reader wants
the answer; then the necessary background, no more; then the body in numbered sections whose titles say what each
does (the mathematics, the physics, the simulation); then the tier's limit, the trigger to leave; then a table that
maps each concept to its formal role and to its code and layer. Every preset the notes discuss is linked
(`[Name](preset:KEY)`). Sources follow the spec's Literature Map: course, instructor, lecture number.

## The walkthroughs (`docs/walkthrough/tierN.md`)

A walkthrough takes the reader through the tier in the sandbox, preset by preset, at the granularity of the
`EULER_ERROR_GROWS` explainer: which preset to load, what to press, and at each moment that matters what the views,
the readings and the graphs show, every number worked by hand beside the number the sandbox prints. It covers every
concept the tier adds and every control it adds, in an order where each step builds on the last, and closes with the
tier's limit shown in the sandbox. Each tier's commits carry its walkthrough, kept current with them.

## The explainers (`simulation/presets/explainers/NAME.md`)

Each explainer keeps its sections: **The question.** **The calculator's answer.** **In the scene.** the moments
(*t = …*), **What it shows.** **Try.** **Build it yourself.** **Sources.** The moments give the numbers the sandbox
shows at that moment, each one checked by running the preset.

## The sandbox's words

Labels name the thing in the terms above: "Velocity", "Mass", "Add a body with a mass". A status message says what
happened and, for a refusal, why, in one sentence. A tooltip says what a control does.

## Commit messages

The format of `CLAUDE.md` rule 6, in the word style: `tier<N>: <capability>`, then `Failure:`, `Adds:`, `Excludes:`,
`Ref:`.
