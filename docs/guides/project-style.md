# Style

The general rules are `style-guide.md` in this folder; this sheet adds the project's own. It fixes how the project is written: the tier notes, the walkthroughs, the explainers, the README, the
sandbox's own words, docstrings, comments and commit messages. It follows the style rules of UniverseBuilder, the
sister project (`~/Desktop/UniverseBuilder`, its `CLAUDE.md` §Word style and `book/STYLE.md`), which draw on Steven
Pinker's *The Sense of Style* (classic style, the curse of knowledge) and Helen Sword's *Stylish Academic Writing*
(concreteness). `tools/style.py scan` enforces the word style, and `tests/test_style.py` runs it.

## Word style

The rule is UniverseBuilder's, the owner's own (`docs/project/reference/universebuilder_word_style.md`). Followed everywhere,
with no exception: lessons, the book, README, guides, docs, code comments, docstrings, UI text and commit messages. State what a thing is. Never define it by what it is not:

- no "X, not Y", "not X but Y", "X — not Y", "not because X but because Y";
- no "rather than" and no "instead of";
- no "not just", "not only", "not merely";
- no intensifiers: "actually", "genuinely", "genuine", "really", "simply", "truly", "honestly", "merely";
- no foil set beside a statement: "X, never Y", "its A, never B", "A and never B". A "never" stays where it is
  itself the fact: a rule ("energy never drives a step"), a refusal, a conserved quantity.
- no staged framing around a statement: "it is X, and this is what Y's it", "it is for exactly this reason",
  "for precisely this reason", "it has one and only one purpose", "this answers this question", "this answers exactly
  this question", "the range answers exactly one question", "this is exactly why". State the fact; where a motivation
  matters, give it in its own plain sentence ("Rounding moves each result by up to half a unit in the last place, so
  the engine carries a range"), and where it does not, leave it out.

The one exception is a quotation: a source's words keep their form. `tools/style.py` lists every exception it
allows, each with its reason.

Rewrite by saying the positive fact. "Estimated, not proven" becomes "estimated; the bound is unproven", or better,
says what the estimate is: "estimated from a run at half the step". "A force, not a field" becomes "a force between
two bodies". "Rather than accumulate, it computes" becomes "it computes the place directly from the time".

## Back-references

No sentence closes on a word that points back at a clause: "says so", "does so", "does it so", "noted so" and "now does it" send the reader back to find what the sentence means. The sentence names that content where the closer stood. "The ball lands at 2.02 s, and the explainer says so" becomes "The ball lands at 2.02 s, and the explainer gives 2.02 s from the calculator". "The step of 0.01 s keeps the error under 1 mm, and the lesson does it so for the drop too" becomes "The step of 0.01 s keeps the error under 1 mm, and the lesson keeps the drop's error under 1 mm too". `tools/style.py scan` flags each closer in prose; code blocks and code spans are not read.

## Emphasis

Structure is carried by headings, lists and sentences. Typography adds no emphasis:

- no bold anywhere, tables and lists included, and no italics for emphasis;
- no run-in label, bold, italic or plain, at the head of a paragraph or a list item: a label that heads a section is
  a heading of the right level, and every other label is rewritten as a sentence that says what the item is;
- no callouts: no line opens on "Note:", "Important:", "Key point", "Warning:" or "Tip:";
- no emoji and no exclamation marks.

Italics have three uses. A term at its definition may be set in italics once ("*a range* is the interval a number
carries"). The title of a work is in italics (*Two New Sciences*). A symbol may be in italics where prose names it
(*m*, *dt*). Words that read on screen, a control's name, a menu path or a table's reading, are in double quotes as
they read: press "Run to stop", choose View > "Track upright", the Laws table reads "kept". An explainer's moment is a
sentence that opens on its time: "At t = 2.021 s, the step ending here takes the ball below zero." An assumption's id
in a table is plain text, `A0.29`. `tools/style.py scan` flags bold, an italic or bold label at the head of a
paragraph or a list item, italics around lowercase words outside a definition, `<strong>` or `<b>` in a guide
template or a book applet, and a callout word at the start of a line. Its count is 0 when no emphasis marker remains
in the prose; math, code, list bullets and table syntax are not markers. `tools/strip_emphasis.py` removes by rule
what the scan finds; run it after merging main.

## Voice

- Classic style. The writer has seen what the simulation does and shows it to the reader: this body, at this
  moment, at this place, for this reason. The reader is intelligent and has not seen it yet. Every term, symbol and
  step the reader needs is given where it is first needed; what a specialist would skip is explained.
- Plain English order. Subject, verb, object. A sentence of moderate length, with an active verb and a concrete
  subject: "The ball lands at 2.02 s", "Euler's car lags 1 m behind the true one at 10 s". No chains of appositive
  clauses ("Two bodies that touch, their centres no farther apart than..., while closing collide"): split them into
  sentences, each with one job.
- Concrete. Ideas are carried by things and numbers: the 0.17 kg billiard ball at 2 m/s, the 48.02 J Euler gains
  in 10 s. Each abstraction is followed by its example, worked.
- Formal and modern. Precise and measured, without colloquialism or rhetoric. The "we" of a derivation ("we can
  now add the two steps") is the only "we".
- No padding. No restatement for its own sake, no summary of what was just read, no announcement of what a section
  will do in place of doing it. A paragraph has one job and ends when it is done.
- Assumption ids (A0.29, A5.4) go in parentheses after the statement they support, as references. They are never
  the subject of a sentence and never stand in for the statement.

## Terms

One term per concept, used everywhere. Each tier's notes and walkthrough define a term at its first use; the explainers use the terms plainly, with no gloss repeated from one explainer to the next, since each is read beside the sandbox and its walkthrough. These are fixed:

| Term | Meaning |
|---|---|
| the simulation | the scene stepped forward, step by step, by an integrator |
| the calculator | the closed-form answer the scene works out beside the simulation for each body, from the formulas (x = x₀ + v₀t + ½at² and its kin); a body's simulated state is checked against it every step |
| a range | the interval every number carries, value ± radius, holding every value its inputs allow, rounding included |
| agrees | two ranges overlap |
| a step, dt | one advance of the clock, and its length |
| the declared error | what an integrator leaves out of a step (its truncation), added to the ranges so that they still hold the true motion |
| a watch | a question the scene asks as it runs: when does a body reach a place or a speed, when do two meet |
| an event, its window | a watch's answer, noticed in a step, and the stretch of time it surely lies in |
| validated | an event whose window holds the calculator's moment for it |
| a body without a mass | Tier 0 and Tier 1's body: its acceleration is given directly |
| a body with a mass | Tier 2's body: its acceleration is the net force over its mass |
| a preset, its explainer | a ready-made scene, and the page that explains it |
| the sandbox, the lessons window | `python3 -m viz` and `python3 -m viz.lessons` |

## Mathematics

Every rule stated in words is also given as an equation in modern notation, every symbol defined, and worked on the
scene's own numbers. A derivation is given where the reader needs it to follow the argument; a table of computed values
where a computation has many steps. Units are written with every number.

## The tier notes (`docs/notes/tier_notes/tierN.md`)

A tier's notes are its lesson, and a lesson is a story with a question in it. It opens on the scene the previous
tier could not handle, posed so the reader wants the answer. Then, for every law the tier adds:

- Why it must be so. The thought experiment or the symmetry that forces the law: Galileo's ship for inertia,
  two equal pucks for the third law, Noether's link between a symmetry and the quantity it keeps. A law is earned
  before it is used.
- What breaks without it. A "what if" the sandbox can run: switch the law off, or bend it, and watch the
  world go wrong in a way the reader can see and measure (a pair of bodies that pushes itself along, orbits that
  never close, a universe where heavy things fall faster).
- The numbers. The law worked on the scene's own numbers, beside what the sandbox prints.

Wacky scenarios are welcome and wanted: they make a law vivid by showing the world without it. Each one is a preset
with an explainer, and its numbers are read from runs.

The reference material closes the notes, after the story: the assumptions table, the measured results, what was
left out, departures from the spec, the trigger to leave, the concept-to-code table, and the literature (course,
instructor, lecture number, per the spec's Literature Map). Every preset the notes discuss is linked
(`[Name](preset:KEY)`).

## The walkthroughs (`docs/lab/walkthrough/tierN.md`)

A walkthrough takes the reader through the tier in the sandbox, preset by preset, at the granularity of the
`EULER_ERROR_GROWS` explainer: which preset to load, what to press, and at each moment that matters what the views,
the readings and the graphs show, every number worked by hand beside the number the sandbox prints. It covers every
concept the tier adds and every control it adds, in an order where each step builds on the last, and closes with the
tier's limit shown in the sandbox. Each tier's commits carry its walkthrough, kept current with them.

## The explainers (`simulation/presets/explainers/NAME.md`)

Each explainer keeps its sections: The question. The calculator's answer. In the scene. the moments
(*t = …*), What it shows. Try. The program (shown by the Guide from the preset's worlds file once its tier is cut over). Sources. The moments give the numbers the sandbox
shows at that moment, each one checked by running the preset.

## The sandbox's words

Labels name the thing in the terms above: "Velocity", "Mass", "Add a body with a mass". A status message says what
happened and, for a refusal, why, in one sentence. A tooltip says what a control does.

## Code

Code is read far more often than it is written, and a docstring is part of the code. The derivation belongs in the
tier notes and the guide pages; the code says what it does and points there.

- Names carry the meaning. `closing_speed`, `effective_mass`. A formula's own symbol (`u`, `K`) is fine inside
  a short function whose docstring writes the formula out.
- A module docstring is one summary line, then at most a short paragraph on what the module holds and where its
  derivation is written: `Derivation: docs/notes/tier_notes/tier7.md, "The impulse at a point".`
- A function's docstring is one line saying what it returns or does. Add only what the reader cannot see in
  the signature: the formula, set on its own indented line; a parameter whose meaning is not obvious, as
  `name: meaning`; the assumptions it enforces, in parentheses at the end. Eight lines at most.
- One idea per sentence. No chains of clauses joined by colons and semicolons. A list beats a paragraph when
  there are three or more parts.
- A comment says why, in one line. The assumption id stays on the line of the check that enforces it, so a
  refusal can name it (A0.39).
- The code follows the theory's abstractions. A quantity the theory treats as a vector is a `Vector` in the code,
  and its operations are the vector's: scalar times vector, the dot product, the magnitude. Component arithmetic cast
  back to a vector is a defect. When the theory needs an operator (a derivative, an integral, a gradient), the code
  gives it one named function that every caller uses, so the code reads as the derivation does.
- Short functions, short modules. A function that needs a paragraph to explain is split. A module past about
  600 lines is split by what its parts do.

## Commit messages

The format of `CLAUDE.md` rule 6, in the word style: `tier<N>: <capability>`, then `Failure:`, `Adds:`, `Excludes:`,
`Ref:`.

## Simplified Technical English

Every Markdown file outside `docs/book/` follows ASD-STE100. The records keep their text as written: the owner's notes,
the files in an `archive/` folder and the reference style guides in `docs/project/reference/`. Run `python tools/style.py ste PATH...` to list each
sentence that breaks a rule that a tool can measure. Add `--summary` for the counts per rule and per directory.
Fix only the sentences the tool lists.

The rules:

- A procedural sentence has 20 words or fewer. A descriptive sentence has 25 words or fewer.
- A paragraph has 6 sentences or fewer.
- Use the active voice. Write "The wall pushes the body", not "The body is pushed by the wall".
- Use one approved word for one meaning. The table below shows the changes.
- Do not write filler: `basically`, `simply`, `just`, `note that`, `it is important to`, `in fact`, `of course`,
  `clearly`, `obviously`, `essentially`, `actually`.
- Do not stack more than 3 nouns. Write "the force on the body", not "the body surface contact force".

| Do not write | Write |
|---|---|
| `utilize` | `use` |
| `in order to` | `to` |
| `prior to` | `before` |
| `subsequently` | `then` |
| `commence`, `terminate` | `start`, `stop` |
| `approximately` | `about` |
| `additionally`, `in addition` | `also` |
| `however`, `whereas` | `but` |
| `therefore` | `so` |
| `require`, `obtain` | `need`, `get` |
| `demonstrate`, `indicate` | `show` |
| `regarding`, `with respect to` | `about` |
| `a number of`, `numerous` | `some`, `many` |
| `due to the fact that` | `because` |
| `in the event that` | `if` |

Technical terms of physics are approved words (`momentum`, `Lagrangian`, `restitution`). So are the project's own
named terms (`Scene`, `World`, `Tier`, `preset`). The tool does not read code blocks, code spans, math, tables,
quotations and front matter. A participle that names a state ("a closed system", "a fixed point") is an adjective.
The noun-cluster rule is an estimate: the tool flags a run of 4 nouns. It does not count function words, verbs,
numerals, unit symbols, single letters, possessives, paths and links. A run of capitalized words inside a sentence
is one name. A named term of several words is one noun.

Named terms (the noun-cluster rule counts each as one word): `kinetic energy`, `potential energy`,
`mechanical energy`, `total energy`, `energy drift`, `angular momentum`, `linear momentum`, `moment of inertia`,
`centre of mass`, `coefficient of restitution`, `spring constant`, `free fall`, `escape speed`, `orbital speed`,
`time step`, `step size`, `rigid body`, `point mass`, `inertial frame`, `reference frame`, `gravitational field`,
`electric field`, `magnetic field`, `speed of light`, `speed of sound`, `harmonic oscillator`,
`simple harmonic motion`, `phase space`, `equation of motion`, `Hubble constant`, `dark energy`, `dark matter`,
`black hole`, `event horizon`, `special relativity`, `general relativity`, `quantum mechanics`, `wave function`,
`proven enclosure`, `least count`, `standard uncertainty`, `model error`, `rigour sweep`, `sliding window`,
`Laws table`, `tier notes`, `owner notes`, `owner note`, `sandbox control`, `world language`, `Phase A`, `Phase R`,
`Phase B`, `Lewin Lecture`, `momentum`, `Lagrangian`, `restitution`, `Scene`, `World`, `Tier`, `preset`, `sandbox`.
