# Two speeds, and the documents consolidated

Written 2026-10-16 by the coordinating session from the owner's note of that day (item 111): `main` stood at Tier 13b
for days while every agent did sweep sprints on the oldest tiers; the documents teach the same physics in four places;
the book does not read as a book. This plan sets how the agents are organised from now on, how the documents are cut,
and who writes the book.

## 1. Two speeds

### Why the single window was slow

The sliding window (`window.md`) put all seven agents on three groups of tiers at the front of the sweep. Every later
tier waited for the whole sweep: the branch tiers 14a to 19, built and reviewed on their physics since 2026-10-12,
were frozen (until item 110), and no new slice of any tier was built. A round of the window over 30 groups, at the
pace of 2026-10-13 to 2026-10-16 (groups 0 to 4 in three days, with Tier 0 still open), is weeks; the scope's front
moved by zero in that time. Inside the window much of the work was polish (a preset's pins, a figure's last digit), each
sprint correct and none visible to the owner.

### The two

- The front (four agents): moves the scope forward. First it merges the branch tiers into `main` in tier order
  (item 110's gate); then it builds the next slices of Phase A (`tier15_onward.md`) tier by tier, and on to Phase R.
  New code is written to the sweep's standard as it is written: every number a proven range or a labelled estimate,
  dimensions checked, every assumption enforced on the line of its check through `enforce`, historical figures in
  records, model errors carried. The standard costs little at the time of writing and much when retrofitted. The
  front's lanes: one Opus merge and review lane, three builders (Haiku at high effort, Sonnet where the tally says),
  each building or preparing the next tier in order.
- The rear (three agents): the rigour sweep, one group at a time from Tier 0, through every tier including those
  the front has merged. One builder, one Opus lane that reviews and makes the group's pass, one spare (verifier,
  clerk, rebuilds). It slides as `window.md` says, with a window of one group.

The rear's round is kept short by ordering each group's sprints by severity and taking only the first two kinds in a
round:

1. a defect in what is held in every mode: a range that fails to enclose, a dimension error, a meaningless
   computation, a figure shown as measured with no record;
2. a number shown with no label, proven or estimated; an assumption with no check on its line where a check is possible;
3. a gap: a range wider than it need be, a missing type or named function, a test, a pin, a document's wording.

Kind 3 waits for the round after, or for the front to reach the code in passing. A sprint of kind 3 that two rounds
have left open is closed as not worth its cost, with a line in the audit.

### When it is worth it, and how it is measured

The split pays where the front has work it can do without the rear: it has, for weeks (the merges, then every Phase A
slice). It costs where both touch the same lines: the shared registries (section 3, item 2, removes most of that). It is
measured weekly in HANDOVER section 8: the front by tiers and slices landed on `main`; the rear by groups passed and
sprints of kinds 1 and 2 closed. If the rear's kind-1 count in a group rises (new code arriving unswept), one front
builder moves to the rear until it falls.

### Seven agents, as of 2026-10-16

Front: the merge lane (13a, then 14a, 14b, ...), the prepare lane for 14b to 14e, the prepare lane for 15a to 15d,
review lane B (the contacts rebuild, then the front's second reviewer), the Tier 1 builder (blocked in the rear, so preparing 16a to 17d). Rear: the Tier 0 builder, the Tier 1 builder, review
lane A. When the merges are done, the prepare lanes become the front's builders.

## 2. The documents

### What there is

| Family | Where | Size on `main` | What it does |
| --- | --- | --- | --- |
| Tier notes | `docs/notes/tier_notes/` | 20 files, 268k words | a lesson in prose, then the engineering record: scope, assumptions, measured, left out, departures, trigger, literature, re-openings |
| Walkthroughs | `docs/lab/walkthrough/` | 17 files, 76k words | a tour of each tier's presets in the sandbox, figures copied from runs and worked by hand |
| Guide | `docs/lab/guide/` | 30 HTML pages | the hardest part of each tier, interactive |
| Explainers | in each preset | 429 | what one run shows, figures read from it |
| The book | `docs/book/` | 130 files, 230k words | the textbook |
| History | `docs/book/history/` | 4 files | the road-tree of the history of physics, data |
| Plans and audits | `docs/project/plans/`, `docs/notes/rigor/` | 41 and 20 files, 410k words | how the project is run |

### What is wrong with it

The same physics is taught three times, in the tier notes' lesson, the walkthrough and the book, and touched a fourth
time in the guide and a fifth in the explainers. Each is written by hand, each drifts as the code changes, and every
change of a figure in the engine (F12's ranges, the record's g₀) becomes a hunt through five places: the spare lane
stopped on 2026-10-16 before about 70 hand-copied figures in one walkthrough. A reader cannot tell which to read.

### The cut

Each family serves one reader with one question:

1. The book: what physics is and why, for a student. The only teaching prose (section 3).
2. The lab (the walkthrough, the guide and the explainers merged): what each run shows, for a reader at the
   sandbox. One page per tier, built by a script (`tools/build_lab.py`) from the presets' runs: each preset's
   explainer, its figures filled from the run by placeholders, the guide's interactive pieces placed where they belong.
   No figure in it is typed by hand. The walkthroughs are converted preset by preset; the guide's pages become its
   sections.
3. The tier notes: what the engine does and how far it can be trusted, for an engineer. The engineering record
   only: scope, assumptions with ids, methods with their proofs or bounds, the measured table (generated from runs),
   left out, departures, trigger, literature, re-openings. Each lesson's prose moves to the book's material.
4. The history: the road-tree stays as data the book draws on.
5. The project's own: `CLAUDE.md` (the rules, short), `HANDOVER.md` (the state), `status.md` (the owner's view),
   `docs/project/plans/` with only live plans (each finished plan to `archive/`, so the index fits a screen), and the audits.

The conversion is the rear's kind-3 work and the clerks' (it is scripted), one tier per sprint, after the merges.

## 3. The book

The owner judged the book on 2026-10-16: it reads as a set of technical explanations grouped under chapter titles,
and does not read as a book. On 2026-10-17 the owner ruled (item 113) that the coordinating session keeps the book and
writes it with the same rigour as the rest, giving its best version, which the owner then iterates on. The writing is
an Opus lane of its own (`builder-high`), resumed chapter after chapter:

1. A ledger first, `docs/book/FEEDBACK.md`: every complaint, fix, comment and rule the owner has given on the book, in
   every note and in other sessions' documents (`owner_notes_2026-10-07.md` to `owner_notes_2026-10-11.md`, items 59
   to 65, 86, 111 and 113; CLAUDE.md's book directives; `docs/book/STYLE.md`, `OUTLINE.md`, `REWORK.md`,
   `LAYOUT_AUDIT.md`; `book_relay.md`; the book session's records in HANDOVER), each with its source, what it asks,
   and its state in the present text (met, partly, unmet).
2. Then the text written in order against the ledger, as one continuous text over the whole arc of physics the
   project covers (item 118): the fault named on 2026-10-16 is the first thing it answers. Each stretch takes up what
   the text before it left open and prepares what comes after; the history is told as how each question was
   answered; the mathematics is introduced where the argument needs it and proved there. Headings are provisional
   marks; the cut into chapters, the exercises, the mathematical notes and the appendices come once the whole is
   built.
3. The physics and the runs the chapters draw on come from the tier notes, the audits, the datasets and the lab
   (section 2); `book_relay.md` keeps feeding the changes the sweep makes.

## 3a. The lab lane (item 132)

The presets and everything that teaches from them get the book's treatment: one lane, in tier order from the first
preset of Tier 0, against a ledger.

1. A ledger first, `docs/lab/FEEDBACK.md`: every note the owner has given on presets, explainers, lessons,
   walkthroughs, the guide pages and the sandbox (`owner_notes_2026-10-07.md` to `owner_notes_2026-10-11.md`, items
   57, 58, 69 and the rest; CLAUDE.md's directives on the simulation, worlds, alternate universes, vectors and the
   norm; `docs/project/plans/worlds.md`; `docs/guides/project-style.md`; the sessions' records in HANDOVER; the review notes in
   `docs/project/reviews/`), and the learnings of the sessions, each with its source, what it asks, and its state in the
   present presets (met, partly, unmet).
2. Then each tier in order: its presets made worlds with the proof's minimal model inside as a check (item 69); each
   topic a family (base case, historical apparatus, sweep, coupled effect, breakdown, alternate universe); the
   explainers told stage by stage with figures read from the run; the sandbox controls each preset needs; and the
   tier's lab page built by `tools/build_lab.py` from the runs (section 2), its lesson's prose moved to the book's
   material and the tier notes cut to the engineering record.
3. The rigour sweep's findings on a tier are taken up in the same pass. Tests are kept in proportion to the change;
   a tier is done when its presets and its lab page meet the ledger, checked by running them.

## 4. Other changes that raise throughput

1. Figures by placeholder everywhere. Explainers, the lab and the tier notes' measured tables take each figure from
   a run by name; a change in the engine is one rebuild.
2. Registries split per tier. The assumption registry rows, the readings rows and the generated tables conflict at
   every merge (two to four files in each trial merge of 2026-10-16). Each tier gets its own registry module and its
   own section of the generated tables, collected by import; merges stop touching the same lines.
3. Runs cached by code hash. The lesson and preset tests rerun every preset (ten minutes and more on this machine).
   A run is stored with the hash of the code it depends on and reused until that changes; tests and documents read
   the store.
4. The tally decides the rung. Haiku's outcomes by kind of task (`delegation/SKILL.md`) set the rung of the next
   task of that kind, as item 87 says; a kind that failed twice in a row goes to Sonnet at once.
5. A sprint shows its result. Each report names what changed for a reader of the simulation or the lab, or says
   that nothing visible changed; three invisible sprints in a row in one lane move that lane to the front.

## 5. Order

1. Now: the two speeds (section 1), with the lanes above.
2. With the merges: each tier's documents at the depth of the others (`README.md`, `status.md`, HANDOVER section 4,
   `docs/notes/UNIVERSES.md`, `docs/guides/data.md`, `docs/notes/ASSUMPTIONS.md` rebuilt).
3. After the merges: section 4's items 2 and 3 (one sprint each, front), then item 1 and the lab, tier by tier (rear).
4. The book's lane from now: the ledger, then Chapter 1 rewritten, for the owner to iterate on (item 113).
