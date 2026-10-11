# The book's specification

*Motion, Measured* is written and reworked to this specification. It merges every note the owner has given on the
book into one set of rules, each written so that a reviewer can check it on a chapter, and it fixes the order of the
checklist a chapter passes before it merges. It was written on 2026-10-10 from `main` at `ef0ffa6a` (the owner's
item 41, `docs/plans/owner_notes_2026-10-09.md`) and revised on 2026-10-11 for items 49 to 65 and the answers to its
questions (Section 14). It is a living record: revised as notes arrive, and in full at the end-of-project pass of item 8
of 2026-10-08 (answered by the coordinating session, 2026-10-11).

The other book files keep their roles. `docs/book/STYLE.md` is the style sheet (voice, structure, apparatus) and
`docs/book/OUTLINE.md` the architecture (parts, threads, chapters); `docs/book/README.md` documents the build's
directives; `docs/DATA.md` the convention for measured data. `docs/book/REWORK.md` holds the order of the work and its
state; its former steps 1 to 18 are absorbed here (Section 13 maps them). Where this
specification and an older file differ, this specification governs, and the older file is brought into line in the
same commit that finds the difference.

## 0. How to read it

Each rule has an identifier (B2.3 is rule 3 of Section 2), a statement, and a check: what a reviewer looks at to
decide that a chapter keeps the rule. The sources of each rule are given in brackets, by the owner's notes:

| Key | Source |
| --- | --- |
| 07.k | `owner_notes_2026-10-07.md`, "The book", item k |
| 07w.k | the same file, "Later the same day", item k (work and energy, the calculus, layout) |
| 07i.k | the same file, "The nature of interactions", item k |
| 07h.k | the same file, "Every historical example a preset", item k |
| 08s.k | `owner_notes_2026-10-08.md`, "The book: self-contained", item k (1 to 6) |
| 08.k | the same file, the afternoon list and the notes of 2026-10-09 morning, item k (1 to 24) |
| 09.k | `owner_notes_2026-10-09.md`, item k (25 to 57; items 49 to 57 are dated 2026-10-10) |
| 11.k | `owner_notes_2026-10-11.md`, item k (58 to 65) |
| Q.k | the answer of 2026-10-11 to question k of this file's first version (Section 14) |
| CL | `CLAUDE.md`, "The owner's standing directives" |

The items 1 to 57 form one numbered series across the files of 2026-10-08 and 2026-10-09 (1 to 11 the afternoon of
2026-10-08, 12 to 24 its evening, 25 to 57 the next file); the morning list of 2026-10-08, "The book: self-contained",
is numbered 1 to 6 on its own and is cited 08s.k so that its items do not collide with the series. A rule marked
"decided" settles a note that admitted two readings; the decision and its reason are in the rule, and Section 14 lists
every decision, every conflict between notes with its resolution, and the answers the owner's notes and the
coordinating session gave on 2026-10-11.

### The state on 2026-10-10

Counted on the sources in `docs/book/src/` (the main text and the blocks together, so the first column overstates
the narration in the four reworked documents):

| Document | Tier | Reworked (`reworked.txt`) | "the engine" | "proven", "proves", "proved" | `::: sim` blocks | figures |
| --- | --- | --- | --- | --- | --- | --- |
| Chapter 1 | 0 | yes | 0 | 16 | 8 | 18 |
| Chapter 2 | 0 | no (a rework saved on `wip/saved/book-ch02-rework`) | 13 | 8 | 0 | 6 |
| Chapter 3 | 1 | no | 14 | 3 | 0 | 7 |
| Interlude A | 0 | yes | 3 | 5 | 5 | 9 |
| Chapter 4 | 2 | no | 22 | 1 | 0 | 5 |
| Chapter 5 | 3 | no | 16 | 2 | 0 | 5 |
| Chapter 6 | 4 | no | 14 | 0 | 0 | 5 |
| Chapter 7 | 5 | no | 16 | 2 | 0 | 6 |
| Chapter 8 | 5 | no | 12 | 14 | 0 | 6 |
| Chapter 9 | 5 | no | 18 | 2 | 0 | 4 |
| Interlude B | 5 | no | 14 | 13 | 0 | 3 |
| Chapter 10 | 6 | no | 25 | 1 | 0 | 5 |
| Chapter 11 | 7 | no | 28 | 1 | 0 | 4 |
| Chapter 13 | 9 | yes | 2 | 2 | 9 | 7 |
| Chapter 14 | 9 | yes | 1 | 1 | 4 | 6 |
| Chapter 17 | 11a | no | 17 | 4 | 0 | 10 |
| Chapter 19 | 11c | no | 25 | 6 | 7 | 10 |
| Interlude E | 11c | no | 32 | 22 | 0 | 6 |
| Chapter 22 | 12 | no | 1 | 13 | 13 | 10 |
| Appendix A | 0 | no | 21 | 2 | 1 | 2 |
| Appendix B | all | no | 18 | 36 | 0 | 3 |
| Appendix C | all | no | 27 | 13 | 0 | 4 |

Chapters 12, 15, 16, 18, 20, 21, 23 and 24 and Interludes C and D are unwritten on `main`; Chapters 20 and 21 have
drafts saved on `wip/saved/book-ch20` and `wip/saved/book-ch21`. The bibliography holds 211 works, 48 of them with
no URL and no DOI.

## 1. What the book is

The book is the history of physics told as a university physics book: each era's physics with its proofs, its
mathematics and its evidence, in the order in which the ideas were found and forced on their finders by what they
measured (11.61). Its backbone is the road-tree of the history of physics (11.60, `docs/plans/history_roadtree.md`,
built by the coordinating session into `docs/history/`): parts by era, chapters along the paradigm nodes, from the
earliest reliable record (Mesopotamian astronomy) to quantum field theory, the standard model and cosmology. Today
the book begins at Galileo's time and runs with the engine's tiers; the parts before Galileo and after Tier 13b's
physics are added as the road-tree's skeleton lands (REWORK, next step). Its reader starts an undergraduate course
(B1.3) and needs nothing outside it (B1.2). It is also the proxy for the engine's quality (B1.4): what a reference
book is to a human reader, the codebase with its book is to an AI.

B1.1. A physics book. The book teaches physics, its mathematics and its history. The main text never narrates the
project: the words "the engine", "the tier(s)", "the code(s)", "the simulation's code", a module, a function, an
assumption id or a Scene call appear in it only inside quotation marks or code spans used as examples of notation.
The project's part goes into the apparatus: "In the simulation" blocks (B2.8), inline code boxes (B2.9), the
captions' run lines (B4.4). A reader who opens none of them reads a complete physics book. [07.1, CL] Check:
`tests/test_book.py::test_a_reworked_document_names_the_project_only_in_simulation_blocks` passes with the document
listed in `docs/book/reworked.txt`; a read of the main text finds no assumption id, module or Scene call.

B1.2. Self-contained in physics. Everything that can be learned about the physics is in the book; the reader leaves
it only to check a reference or read further. Physics is never cited in place of an account, and every use of
mathematics is defined and derived somewhere in the book (B3.1); no appeal to outside knowledge (a theorem, a method, a
constant's measurement) stands without its content in the book. [08s.1, 09.50, 09.51, Q6] Check: each physical law,
constant, experiment, theorem and method the chapter uses is stated, derived or told in this book, in this chapter or
in an earlier one it names by number.

B1.3. The reader. A reader at the start of an undergraduate course in physics or mathematics: school algebra,
trigonometry and the idea of a function; the calculus, vectors, matrices and every named result beyond them are
built in the book as they are needed (B3.1). The author is a veteran professor (`docs/book/STYLE.md`, Voice).
[09.34, CL] Check: a term or result beyond that level has its introduction in the book before its first use.

B1.4. The book is the proxy for the engine's clarity. The codebase is to an AI what a reference book is to a human,
and the book is its explanation: an AI with the book alone could build its own universe. For every capability the
chapter's tiers implement, the book gives the law with its equation and assumptions, the representation (what
quantity is what kind of object), and the algorithm in enough detail to reimplement it: each integrator's step as
equations, each solver's iteration, each bound's formula, with the limits of each. [09.40] Check, the rebuild
test: the reviewer picks two `::: sim` blocks of the chapter and confirms that the main text, the chapter's
mathematics section, the interludes and Appendix B together specify the function each names, with nothing left to
guess from the code.

B1.5. Parts, arcs and chapters. The book follows the tiers in the order the ideas became necessary; its chapters are
cut by the argument, so a tier may give two chapters and two tiers one, and a topic may take several chapters
(`OUTLINE.md`, B2.20). Each part is an arc whose chapters run into one another. The threads of `OUTLINE.md` are the
book's underlying unity and no template: a theme is taken up where the argument reaches it, at the length it needs
there, and the reader sees it recur because the physics recurs (Section 9). Chapters differ in shape as their
material asks (one built on an experiment, one on a derivation, one on a method and its failure), and no formula is
repeated chapter by chapter. [CL, 09.53, 11.59] Check: the opening takes up a problem the record or the previous
chapter left; no paragraph exists to tick a thread, and no heading or closing formula recurs from chapter to chapter
(B6.13).

B1.6. Real data, historical above all. Every figure of data carries its source and uncertainty (`docs/DATA.md`);
every theory's prediction is set beside it in standard uncertainties, labelled statistical: within 3σ the two
agree, beyond 5σ they disagree, between the two the text says "in tension". [CL] Check: each measured number has a
citation and a σ (or the B3.12 treatment); each comparison prints its σ count.

B1.7. The real pull at the ground. A body near the Earth falls under the Earth's real pull at its place
(9.820 m/s² at the surface as `set_planet("earth")` gives it, quoted with its source in the block); a uniform field
appears only as the limit of the real pull, with the bound on the difference over the heights in play. [CL] Check:
every g in an example is the planet's pull at the place, or a uniform field introduced as a limit with its bound.

B1.8. Every idealization named with its limit. A rigid body moves at once (the infinite speed of sound); forces act
at a distance at once (spec A5); a point mass, a massless string, a frictionless track, a continuum (B3.5). Where an
idealization first appears the text names it, says which physical speed or scale it sets to infinity or zero, and
where a later chapter relaxes it (the falling slinky, gravity at c, retarded fields), naming that chapter once.
[CL] Check: each idealization in the chapter is named with its limit at first use.

B1.9. Alternate universes. A law bent or replaced (restitution above 1, negative mass, inverse-cube gravity, four
axes of space, collisions that break momentum, the Manhattan norm of a vector) is run as a preset on a Scene switch,
and the chapter that owns the law shows what breaks and why our universe's law is the one it is. [CL, 07.4] Check:
each law the chapter introduces has at least one bent world discussed, with its preset and its numbers, or the
chapter says why none teaches anything.

B1.10. Regimes side by side. Where a pair exists, the same scenario is shown under both: Newtonian and Einstein
(Mercury's orbit, light bent by the Sun, a fast collision), classical and quantum (an oscillator, a box against a
ball between walls), rigid and elastic, instant and retarded. Historical cases first, everyday cases after. [08.6]
Check: each pair the chapter's subject belongs to appears, with a figure that sets the two runs side by side.

B1.11. Scenarios rich and distinct. The chapter carries many scenarios, each adding a fact or a facet the others
lack; a scenario that repeats another's lesson is cut. Partial solutions of a larger problem appear as complete
scenarios of their own (the gravity turn alone, the Hohmann transfer alone, the entry corridor alone). [08.2, 09.27,
CL] Check: the reviewer can state in one line what each scenario adds.

B1.12. Every historical example has its preset. Each historical example the chapter tells is shown by a preset of
that example as it was (its apparatus, numbers and dates), named in a `::: sim` block, and listed in
`docs/plans/historical_presets.md`; an example with no preset yet is reported to the coordinating session and
marked in the block as awaiting its preset. [07h.1] Check: each historical example has a block naming its preset or
the audit row that awaits it.

B1.13. A history of physics, told as physics. A chapter tells the physics of its node (a paradigm, viewpoint or
worldview of the road-tree) as its practitioners held it, in their own form and geometry (B2.5), then proves it in
modern form with every step (Section 3), sets it against the measurements of its time and of ours (B1.6, B2.4), and
shows what forced the next node: the failed prediction, the new measurement or the inconsistency. The history is the
order of the argument, and every era's physics gets the proofs, mathematics and evidence a university course gives
it. [11.61] Check: the chapter names its node and era (once the road-tree's skeleton exists), tells the node's
physics in its own form before the modern proof, and ends on what the node could not meet where that leads on.

B1.14. Worldwide, with its sources. The chapters along the road-tree tell every definitive contribution to their
node, from wherever it came: the less-cited ones (India, ancient, the Kerala school and the twentieth century; China;
the Islamic world; and every other region that contributed) on the same footing and the same standard of evidence as
the European ones: told in full (B2.4), in their own form (B2.5), on sources read (Section 5), with the scholarship's
present view and any dispute of priority or transmission presented as disputed (B5.1). A contribution enters where
its node's argument reaches it, at the length its physics warrants. [11.60] Check: the node's survey in
`docs/history/` is consulted, and each contribution it lists for the node is told or its omission reasoned in the
dossier.

B1.15. Chapters beyond the engine's reach. A node the engine does not compute (the physics before Galileo told in
the source's own scheme; quantum field theory proper, the standard model, cosmology beyond the Friedmann equations)
is told with the demonstrations a small engine can give, each in a `::: sim` block saying what it computes and what it
leaves out: the source's own computational scheme run on its numbers (a Babylonian step function for a planet's
motion, a Ptolemaic epicycle against an ephemeris), a toy lattice, the Friedmann equations for an expanding universe,
a fit of ΛCDM's parameters to supernova distances (`docs/plans/status.md`, "Quantum mechanics and after"). Where no
demonstration exists, the chapter says in one sentence where the small engine stops and why, and the physics stands
on its proofs and its data. The engine-built chapters keep their `::: sim` blocks (B2.8) and their presets; a chapter
of either kind obeys every other rule of this specification. [11.60, 11.61] Check: each demonstration's block states
its reach; no passage implies a computation the engine does not make.

B1.16. The book alone is clear. Tests, presets, applets and exercises add to the teaching and replace none of it.
Each concept is motivated (from experiment, observation, metaphysics, theory or modelling), then formalized, then
tried in different scenarios. [09.55] Check: a reading with every `::: sim` block, applet and problem left closed
loses no step of the argument.

## 2. The structure of a chapter

B2.1. The opening. A chapter opens on an experiment, a measurement, a problem or a failure the record shows, posed
so that the reader wants the answer, then gives the background it needs and no more, and says in one sentence which
order it follows: historical (the history carries the argument) or logical (the general law, then its instances,
each historical instance mapped to it). [07w.6, STYLE] Check: the first three paragraphs hold the problem and the
order.

B2.2. Every section motivated in place. Each numbered section opens on its problem or sub-problem in physical terms,
then its history where the history bears on it, then its mathematics, with no loss of rigour. A section that opens
on an equation or a definition fails. [09.33] Check: the first paragraph of every `##` section poses a question or a
difficulty before its first displayed equation.

B2.3. A mathematics section in every chapter (decided). Each chapter gains a numbered section, the last before
"Problems", titled for its contents (for Chapter 10, "The mathematics of turning: cross products, rotations and
symmetric matrices"), holding every proof and explanation the chapter's mathematics needs and that is too long to
stand in place: each named result stated, proved and drawn, with interactive 2D or 3D diagrams where they help. It
is separate from the interludes, which take up mathematics and numerical methods shared by several chapters. The
body introduces each result where it is first used (its statement, its symbols named, its idea in a sentence or a
picture) and links its proof in the mathematics section; a proof of ten lines or fewer stands in place. A proof in
the mathematics section uses only results proved before it, in that section, an earlier chapter or an interlude.
A result proved in an earlier chapter or interlude is linked, never proved twice. [09.34] Check: every named result
of the chapter is either proved in place, or proved in the mathematics section and linked from its first use, or
linked to its proof elsewhere in the book.

B2.4. History told in full before its modern form. A historical result is never named and then replaced by its
modern form. It is told in eight parts: the question; the setup and apparatus, drawn, with the dimensions the source
gives; the procedure; the numbers as recorded, in a table from the source; the reduction from the numbers to the
result, worked; the result with its uncertainty as the author gave it and as we would give it; what was wrong or
what limited it; then the modern form. [08s.2] Check: each historical result the chapter relies on has the eight
parts, the table and the drawing.

B2.5. History in its own form, mapped term by term. A law quoted in its author's words (Kepler's proportion,
Galileo's odd numbers, Newton's proposition, Huygens's rule) is displayed as written, in translation with the
original where the wording matters, beside a figure in the author's own geometry; it is then mapped term by term to
the modern equation, saying what carries over unchanged, what was reinterpreted, and what the modern form adds.
[07.3, CL] Check: each quoted law has the display, the figure and the three-part mapping.

B2.6. No quantity without how it was found. Each constant and datum the chapter's argument rests on is told with its
measurements in sequence, each with its numbers and uncertainty, in the chapter where it first matters; a later
chapter links that account. The assignments: the Moon's distance (Aristarchus and Hipparchus by eclipse geometry,
Ptolemy's parallax, the parallaxes of the 17th to 19th centuries, radar, lunar laser ranging) in Chapter 7; G in
Chapter 7; the astronomical unit in Chapters 7 and 8; g in Chapter 2; e in Chapter 17; c in Chapters 19 and 20; the
masses of the planets in Chapters 7 and 8; Avogadro's number in Chapters 21 and 22. Decided: a datum used in
passing (a rock's density, a ball's mass) carries its source and σ from `docs/DATA.md` and needs no history. [08s.3]
Check: each constant in the list above has its account in the chapter assigned, and each other datum a source and σ.

B2.7. Leaps of perspective worked out at length, where each arises. Each takes at least a section, with both views
in their strongest form, the evidence that separates or joins them, and the passage from one to the other drawn.
[08s.4, 07i.1 to 07i.5]

| Leap | Chapter |
| --- | --- |
| absolute and relative motion; Galileo's ship | 3, 4, 23 |
| the kinds of mass: inertial, gravitational, why a spring has no mass of its own while charge is the electric analogue of gravitational mass with no equivalence to inertia; the equivalence measured (Newton's pendulums, Bessel, Eötvös, MICROSCOPE) and taken as a principle | 4 |
| force as the cause of change of motion, and force as minus the gradient of a potential; the equivalences of B6.2; m d²x/dt² = −∇U against gradient descent dx/dt = −∇U, the overdamped limit under Stokes drag, both run on one bowl | 4, 5, 9 |
| the limits of the potential view: friction and drag, the magnetic force's velocity-dependent potential, time-dependent potentials, fields that carry energy (A5) | 5, 9, 17, 19 |
| forces and fields | 9, 17 |
| conservation from the force laws, and force laws from conservation (symmetries, Noether 1918) | 5, 6, 16 |
| instantaneous action and fields at a finite speed | 14, 19 |
| determinism and statistics | 21, 22 |

The history of each runs with it: Newton 1687; Lagrange 1773 to 1777; Laplace 1782; Green 1828; Gauss 1840;
Hamilton 1834 to 1835; Noether 1918; for momentum and vis viva, Descartes's quantity of motion, Huygens, Wallis and
Wren (1668), Newton, Leibniz and the controversy, 's Gravesande's and du Châtelet's experiments, Coriolis's
"travail" (1829), Helmholtz (1847). [07w.6, 07i.5] Check: the chapter's rows of the table are each a section, with
both views and the evidence.

B2.8. "In the simulation" blocks. Each passage the simulation implements is followed by a `::: sim` block
(`docs/book/README.md`): the module and function; the assumption ids it enforces; the preset that shows it, with the
tiers whose physics the preset draws on; and the numbers a run gives, produced by `python tools/run_preset.py KEY`
or an `{{eval:…}}`, with the command in the block. Where the passage's case lies outside a proof (B3.13), the block
says so and gives the reason. [07.1, 09.26] Check: each implemented passage has a block; each block names a command
that reproduces its numbers.

B2.9. Inline code boxes (decided). The first time a term with a code representation appears (velocity, a quantity, a
field, an integrator, a constraint row, a scene component), the word itself opens a small collapsed box showing how
the code represents it: the class or function and its few lines. The box recurs only where the context or the
representation changes (velocity as a `Vector` of floats in Chapter 3, as a `Vector` of quantities with ranges in
Chapter 3's later section, as a generalized velocity in Chapter 15). Decided: the box is apparatus like a sim block,
closed by default, and the word stays a physics word in the sentence. The directive, `{{codeword:WORDS|FILE:NAME}}`
on the model of `{{code:FILE:NAME}}`, is a build task; chapters reworked before it lands carry a list of their box
sites in the chapter's dossier, and a later pass adds the markers. [09.39] Check: once the directive exists, each
term in the chapter's list of first uses has its box, and no box repeats without a change of context.

B2.10. Worked examples. Each abstraction is followed by its example, worked on numbers: the question, the strategy,
the solution with every number, and what the result signifies (`::: example`). Units are written with every number.
[STYLE, 08s.6] Check: each law and method of the chapter has a worked example.

B2.11. Snapshots of the simulation. The chapter carries screenshots of chosen presets at chosen moments, each making
the point of its passage (the ball at the top of its arc with its vectors drawn; the Euler orbit after one turn
beside the true one), built by a script from the preset at the stated time, stored as local files in the
repository, captioned with the preset, the time and the run's numbers. [07h.2, 08s.6, 08.1] Check: each snapshot's
file exists and its caption's numbers match a run of its preset.

B2.12. Every change of representation said and drawn. Where the text passes between representations (a number line
and an interval; an x-t graph and an x-y path, which hides its time parameter; components and a vector; a position
vector, which needs an origin, and a displacement, which does not; one frame and another; a sum of bodies and a
continuum, B3.5), it says what changes, in words, and draws the two side by side; frames in three dimensions where
the perspective helps. [07.4, CL] Check: each change of representation has its sentence and its figure.

B2.13. Each method and standard justified where first used. IEEE 754 binary64 (what it fixes that "floats in binary"
leaves open: widths, rounding to nearest with ties to even, subnormals, the same result on every conforming
machine), outward rounding, each integrator, Richardson's estimate, each grid and solver: the reason for the choice
against its rivals, with a worked numerical example. [07.2, CL] Check: each method's first use has its reason and its
example.

B2.14. The vector model. Once Chapter 3 introduces vectors, a quantity that is a vector is named and written as one,
by the convention the chapter states; its operations are a vector's (a sum, scalar times vector, the dot and cross
products, the magnitude); a scalar equation stands only as the component of a vector one along a named unit vector,
said as such. Position from an origin, displacement, velocity and acceleration are vectors from Chapter 3 on; the
right-hand rule and the orientation of axes (handedness, the cross product's direction, what a reflection does) are
drawn in Chapter 3, with the sandbox's view of them. [07w.11, 07.4, 09.29, CL] Check: no component arithmetic cast to
a vector; every scalar equation named as a component; B6.1 holds.

B2.15. No forward reference without its content. A chapter is complete in itself. A result it uses is proved in it
or in an earlier document; a result now placed in a later chapter is moved earlier or stated and derived where it is
used. A pointer ahead stands only where the argument here does not rest on it (a later chapter relaxes an
idealization this one makes, B1.8; a later chapter continues the subject), once per subject, naming the chapter.
[07w.7, 09.50; the conflict is C2 of Section 14] Check: each forward reference names its chapter, and removing it
leaves the chapter's argument whole.

B2.16. The end, the problems and the reading. The argument ends where it ends, in the shape the chapter's material
gives it: on a measurement it leaves unexplained, a limit it reaches, a question the next chapter takes up. No set
closing formula ("What X establishes", "what we gain", a summary of the sections) recurs from chapter to chapter.
Then the problems (B2.21), then further reading. [STYLE, 11.59] Check: the end is the argument's; the problems and
the reading are present.

B2.17. Cross-references by number. A reference names the chapter and section, the equation, the figure or the
example by its number through the build's `{{ref:…}}`. [STYLE] Check: the build reports no unresolved reference.

B2.18. The word style. `docs/STYLE.md` holds in full: no definition by negation, no foil, no intensifiers, no
staged framing, no emphasis markers, no callouts, no padding, and no closing back-reference (a sentence that points
back at itself or at a change instead of stating the content). `python tools/style.py scan` reports 0 hits on the
chapter. [CL, 08.15] Check: the scan, and a read for closing back-references, which the scan finds only in part.

B2.19. The chapter is an argument. Each idea is built on what came before it, in order, and nothing is placed beside
its neighbours without the link that joins them: a paragraph states, or plainly continues, the earlier sentence it
builds on (a consequence, a case, a measurement that tests it, a difficulty it raises). Each new concept (a defined
term, a named quantity, a law) gets its motivation, its definition with its symbols, its derivation or measurement,
and a worked number before the next concept is introduced. Density is cured by adding the links and the derivations;
the substance stays (B1.11). The failure the owner names is the later chapters (oscillators, waves, harmonics): in
Section 14.1 of the current text, superposition, the wavenumber, the dispersion relation, the phase speed and the
group speed arrive in two paragraphs; the group speed is asserted as the derivative dω/dq with no account of why a
pulse moves at it; the bound on the long waves' shortfall uses the alternating series' remainder unproved. In
Section 19.2, "the divergence of a curl is zero for any field" is used unproved. [09.49, 09.33] Check: the reviewer
names, for each paragraph, the earlier sentence it builds on; each defined term of the chapter has its four parts
before the next is introduced.

B2.20. Chapters divided where the logic divides. A chapter whose argument has two openings (two problems, neither
needed to pose the other) is divided, and a topic takes as many chapters as its logic asks; the count follows. The
renumbering is accepted: the author proposes the division in the task's report with the new numbering, and one
renumbering task moves the files, `book.md`, every `{{ref:ch:…}}` and `{{ref:KIND:N/LABEL}}`, the figure and applet
modules and the dossiers, merged before the divided chapters' reworks. [09.53, Q2, Q5; C3 of Section 14] Check: the
chapter has one opening problem, and every section serves it.

B2.21. Exercises at the end, testing what the chapter taught. The chapter's problems (`::: problem`, README) stand at
its end and test what it taught: each draws only on this chapter and earlier ones; every concept the chapter defines
is tested by at least one problem; each `::: shows` says what a complete answer shows. They are graded:
understanding, derivation, estimate, and computation in the sandbox or by script, whose answer the chapter's text
lets the reader check. [09.55, STYLE] Check: at least one problem of each kind; the concepts of the chapter's
`{{define:}}` marks each appear in a problem; no problem needs a later chapter.

B2.22. The same rules in the lessons and the guide. The rules on rigour (B3.3, B3.5) and on the discrete and the
continuous hold across the lessons, the guide and the book (08.12, 08.23); the guide's own rules are Section 10.

## 3. Rigour

B3.1. Every named result introduced and proved before use. A theorem, a rule or a named object (the mean value
theorem, Taylor's theorem with Lagrange's form of the remainder, a Jacobian and its determinant, dual numbers, the
divergence theorem, the spectral theorem for symmetric matrices) is introduced (stated, every symbol named, its idea
shown) before the text relies on it, and proved in the book: in place, in the chapter's mathematics section at the
chapter's end, one click from its first use, or in an earlier document or an appendix, linked. Every result the text
uses is derived in the book. [09.34, 09.51, Q1, Q6] Check: list the chapter's named results; each has its statement
before or at its first use and a link from there to its proof.

B3.2. Every symbol and every referent named. Each symbol is defined where it first appears and worked on numbers.
"The quotient", "the slope", "the ratio", "the difference", "the remainder" never stand alone: the text says of what
(the slope of the chord of φ between x and x + h; the quotient of the change in φ by the step h). [09.34] Check: each
use of these words names its numerator and denominator, its curve and point, or its function and order.

B3.3. Every step written; geometry where it can be shown. A derivation gives each step, one operation per line where
the step is not obvious to the reader of B1.3, with the reason for each (the rule applied, the cancellation, the
limit). Mathematics is shown geometrically wherever it can be: the Jacobian as the factor by which a small cell's
area changes; the leapfrog's kick-drift-kick K(½) D K(½) as a vertical shear, a horizontal shear and a vertical shear
of phase space, each keeping area, so their product keeps it, which a Jacobian determinant of 1 says; drawn from the
sandbox where it can be (a phase-space view of a run, a cell of starting states carried by the map), with the engine
extended where a small addition makes the picture possible. Where no picture serves, the full derivation, in the
text or in an appendix where it would break the line of the argument. [08.12, 09.34] Check: each derivation's steps
can be followed with pencil alone; each result with a geometric reading has its figure.

B3.4. The calculus explicit. The derivative is stated as a limit where first used; the definite integral as a limit
of sums, the indefinite integral as an antiderivative, the fundamental theorem joining them, and each passage from
one to the other said where the text makes it; v dv as the chain rule dv/dt = v dv/dx with the change of variable it
licenses; a vector inside an integral integrated componentwise in a fixed basis, a moving basis differentiated; the
line integral parameterised and worked along two paths on numbers. Placement: Chapter 2 the derivative, the definite
and indefinite integrals and the fundamental theorem; Chapter 3 vectors inside derivatives and integrals and the
moving basis; Chapter 5 the chain rule's change of variable and the line integral. [07w.8, REWORK 8] Check: each
calculus operation the chapter performs is either defined there or linked to its definition.

B3.5. The discrete and the continuous. No silent passage between them: a sum becoming an integral, a difference
becoming a derivative, a chain of masses becoming a rod, a step map becoming a flow, a lattice becoming a field.
Each passage states the limit taken, its conditions, and a bound on the error of stopping short. Every integral the
engine evaluates over matter is a model, since the engine's matter has a least object (a body, a cell, a particle):
either a continuous density standing for discrete bodies, or a quadrature standing for an integral. Each use says
which, states the scale at which the continuum holds, and bounds the error of the replacement. [08.23, 09.28]

The worked pattern, for the reviewer's reference. A uniform rod of mass m and length L modelled as N equal masses
m/N at the midpoints x_k = −L/2 + (k − ½) L/N of N equal segments has the moment of inertia about its middle
I_N = Σ (m/N) x_k². On one segment of width h = L/N centred at c, the exact second moment is
∫ x² dx = c² h + h³/12 over the segment, while the midpoint mass gives c² h; the deficit per segment is h³/12 times
the density m/L. Summing over N segments, I_N = m L²/12 − N (m/L) (L/N)³/12 = (m L²/12)(1 − 1/N²). The continuum
value m L²/12 is the limit N → ∞, and stopping at N masses errs by the relative amount 1/N², exactly. Newton's
mountain summed from 3604 cubes carries the same kind of statement for its quadrature; a mountain of rock grains
carries the bound on the effect of its granularity. Check: each passage in the chapter has its limit, its conditions
and its error bound, in place or in the mathematics section.

B3.6. Approximations derived and bounded. A simplified formula is derived from the general law and shown to agree
within the ranges, with its error bounded and its domain stated; an older model stays as the limit of the newer one,
with the bound. [CL, STYLE] Check: each approximation has its derivation, its bound and its domain.

B3.7. A quoted theorem gets its proof. A result quoted from the literature (Bruns's theorem on the integrals of the
three-body problem, Noether's theorem, Liouville's theorem, Earnshaw's theorem, and every such quotation) gets its
proof: a full, cleaned-up modern proof in place or in the chapter's mathematics section; where the proof is long, an
outline in place (each step and the result each step uses) and the full proof in an appendix. Where even an appendix
cannot hold it (the KAM theorem), the outline stands with the source's own proof linked, and the text says so in one
sentence. [08.20, Q4] Check: each quoted theorem in the chapter has its proof, or its outline with the appendix, or,
for a proof no appendix holds, its outline, its link and the sentence.

B3.8. "Proven" where the numerical side is the point. Once Chapter 1 and Interlude A have explained a proven range
and a validated calculation, the text speaks of results as ordinary calculations ("the run gives 4811.7870 ± 0.0001
J"). "Proven", "proves", "validated" and their kin appear where the guarantee is itself the subject: Chapter 1,
Interludes A, B and E, Appendices A and B, and any passage about a bound, its reach or its failure (a step bound, the
edge of a proof, a case outside it). [08.19] Check: each use of the words in the chapter sits in such a passage.

B3.9. The numerical methods in full (decided on their place). Every method the engine uses gets an exposition with
proofs, worked examples and diagrams, at the depth of the book's treatment of error propagation and dimensions:
forward Euler, symplectic Euler, velocity Verlet and leapfrog, the higher-order integrators, interval arithmetic and
outward rounding, error-free transformations, Richardson's estimate, the step bounds (A5.32 and its kin), sequential
impulses and projected Gauss-Seidel, the Yee scheme and the Courant condition, event-driven stepping. Decided: each is
placed where first used (its chapter's sections and mathematics section) and in the interludes (A for arithmetic, B
for truncation and the declared error, C for many contacts, D for the geometry of integration, E for grids), with
Appendix B the compendium that gathers every method's statement, order, stability and proof references in one place.
Where the material outgrows its interlude, it becomes a chapter of its own (08.18), under B2.20's renumbering.
[08.18, CL, Q2] Check: each method the chapter's runs use has its exposition with a proof, an example and a figure, or a
link to it.

B3.10. Ranges printed as what they are. A number whose radius is at least its midpoint's magnitude is printed as a
bound on its magnitude, |x| ≤ b with b = |midpoint| + radius rounded up to the digits shown: "1.38778e-17 ± 1.2e-05"
is printed |x| ≤ 1.2e-05. A claim that a quantity is zero states the bound it proves and checks that bound against
the scale of the problem ("|Δp| ≤ 1.2e-05 kg m/s, against a momentum of 3 kg m/s"), so a loose range cannot pass as a
zero. [09.42] Check: no printed range in the chapter has a radius at least its midpoint's magnitude; each zero claim
has its bound and its scale.

B3.11. The converged run decides. A verdict that changes as the step shrinks is decided by the converged run; the
text gives the converged result and explains what the coarse run got wrong and why. Every number in the text comes
from a run whose step is small enough that the integrator's error does not affect the digits printed. [08.16, CL]
Check: each verdict names the step it was converged at, or the halving that shows the digits stable.

B3.12. A figure without a printed σ. A number that matters historically, scientifically or mathematically and has no
printed uncertainty is used, with caution, and the text says how its uncertainty is judged and why (a stated maximum,
the printed digits, the spread of sources). The lack of a printed σ alone keeps no figure out. [08.17] Check: each
such number has its sentence of treatment.

B3.13. Every simulation runs. Where a proof of a bound does not reach a case (the step bound of A5.32 on a hyperbola,
a near-radial fall), the run goes on, flagged as outside the proof with the reason; the text says so and says what
holds instead (an estimate, a convergence study). [08.13] Check: each case outside a proof is named as such with its
reason.

B3.14. Numbers reproducible. Every computed number in the text comes from a named run (a preset with
`tools/run_preset.py`, an `{{eval:…}}`, a figure script) and every measured number from the dossier; none is typed by
hand from memory. [CL] Check: the reviewer reproduces three numbers of the chapter from their commands.

## 4. Figures

B4.1. A figure wherever one teaches. A figure accompanies every geometric construction; every process in space or
time; every argument of more than two turns (as an argument map); every comparison of a theory with data; every
apparatus (drawn, with the dimensions the source gives); every vector operation and every change of axes; every
field and potential (field lines, equipotentials, potential surfaces, flux; the field of a moving charge and
curvature where those chapters need them); and the chronology of the people and experiments the chapter treats. 2D
and 3D views of a system appear wherever each shows something the other hides. [STYLE, 08s.6, 08.1, 08.5, 08.11,
09.36] Check: each item of the list in the chapter has its figure.

B4.2. Physical phenomena from the sandbox, by scripts in a directory of their own. A figure of a physical phenomenon
is generated by preference from a sandbox run (`tools/screenshot.py sandbox KEY`, or a drawing from
`simulation.readings`) by a script kept in a directory of its own per preset, which writes the figure as a still,
as an animation where motion teaches, and as sound where the phenomenon has one (a string's tone, a bell; WAV through
the standard library's `wave`, embedded with `<audio>`). The caption names the run that made it (preset, time, step).
Figures of mathematics and of historical apparatus are drawn by `tools/book_figures/chNN.py` from the engine's own
numbers or the source's data. Decided: the directory's path and the script's interface are fixed by the views and
graphics lane's task (item 32), with the shapes library; until it lands, a chapter's new figures of phenomena are
drawn from runs in `tools/book_figures/chNN.py` and moved when it lands. [09.32, 09.37, 08.1] Check: each phenomenon's
figure names its preset and is rebuilt by its script.

B4.3. One shapes library. A graphics library of shapes and conventions, built once and used by every figure of the
book, the guide and the sandbox: arrows (with a marked tail at the point of application), labels placed clear of
lines and of each other, scale bars, exaggeration marks, dimension lines, angle arcs, axes with units, the colour
scales of B4.6. A figure that draws one of these by hand once the library exists fails review. [09.32] Check: the
figure's script imports its shapes from the library.

B4.4. The rules of a teaching figure.

1. No label overlaps another label, a line, an arrow or a body; a label that cannot be placed clear is moved to a
   leader line.
2. Every arrow's origin is clear: its tail sits on its point of application or its base point, marked with a dot;
   two arrows from one point are drawn from that point, each labelled at its head.
3. An exaggeration is marked on the figure itself, at the exaggerated element, with its factor ("angle × 400"), and
   the true-scale picture is given beside it as an inset where it can be drawn; a footnote or the caption alone does
   not suffice.
4. Lengths carry a scale bar or a dimension line in units; axes carry their quantity and unit.
5. Colour carries meaning: one colour per kind of quantity across the book (`docs/book/book.css` and the shapes
   library), magnitude by the scales of B4.6, uncertainty as a band or a bar.
6. Dark text on white; legible at the phone width of 390 px and the desktop width of 1280 px.
7. The caption is a full sentence saying what the reader should see, then the numbers and the run that made it.
8. One figure, one point: a figure that makes two points is split.

[09.32, 07w.9, CL] Check: each figure of the chapter passes the eight rules, looked at at both widths.

B4.5. The owner's bad example. Figure 9.1, the plumb line at the foot of Newton's hemispherical mountain
(`tools/book_figures/ch09.py`, `plumb_line`), is what a figure must not be: labels overlapping one another and the
lines; an arrow pair with no clear origin (the Earth's field and the mountain's, drawn so the reader cannot tell which
point they act at); and an exaggeration of the 76.6″ angle stated only in the caption ("the drawing exaggerates the
angle"). Its rework applies B4.4: the bob marked and both field arrows drawn from it, with their sum; labels on
leader lines; the angle drawn with an angle arc and marked "× 400" (or the factor used) beside it, and a true-scale
inset; the mountain summed from 3604 cubes shown with its quadrature's error bound (B3.5). [09.32, 09.28] Check: the
reworked Figure 9.1 passes B4.4.

B4.6. Colour is magnitude. Where a view has as many dimensions as the space it shows (a 2D figure of a 2D field), a
vector's length and a scalar field's value are shown by colour: arrows drawn at legible lengths and coloured by
magnitude on one sequential scale; a scalar field as a colour map; a signed quantity on a diverging scale centred at
zero; each scale with a labelled bar in units. The scales are the sandbox's (one colour scale in `viz` with its
legend), shared by the book. [09.30] Check: each field figure has its colour bar and the shared scale.

B4.7. Height views. For a 2D scene, a 3D view in which a scalar field or potential is height and each vector's
magnitude rises from its base point; for a 3D scene, the projections onto the three coordinate planes, each with its
own height view. The book uses them wherever a potential or a field is discussed (the potential well of a planet, the
bowl of B2.7's two dynamics, the energy surface of an oscillator). [09.31] Check: each potential the chapter discusses
has a height view.

B4.8. Interactive in 2D and 3D. Where moving a parameter or turning a view teaches more than a page (frames, the
right-hand rule, an inertia tensor's ellipsoid, phase-space cells under a map), the figure is an applet
(`docs/book/applets/chNN.js`, on the engine's port, or on the Python engine through Pyodide once item 43 lands), with
a still for print, and a caption saying what to try and what to look for. Every vector in the system evolving together
is shown, animated or interactive, where a moving picture teaches what the text cannot: the ellipse with position,
velocity, acceleration, angular momentum and the eccentricity vector (fixed in the Kepler problem, turning under a
perturbation, Mercury's 43″ a century drawn as that vector turning). [08.7, 09.34, 09.43, 07.2] Check: each applet runs
in the built page, has a still and a caption with "try".

B4.9. Every figure rendered and looked at. The chapter's pages are rendered in Chromium at 1280 px and 390 px, and
every figure, table, display equation and applet is looked at; defects are fixed in the chapter's task. [07w.9]
Check: the task's report lists the two renders and the defects fixed.

B4.10. Figures explain. A figure shows one idea; its caption says what to look at and what it shows; the text refers to
it at the point where the reader needs it; and every mark on it is named. In order: the caption's first sentence
states what the figure shows; the next sentences direct the eye to the feature that carries it ("the kink at the rim")
and name each mark (line, dot, band, arrow, colour, label) by what it is; the run or source that made it closes. The
text cites the figure in the sentence that needs it, and the figure stands right after that paragraph. Several panels
are one figure only when they show one idea from several sides (one quantity in two representations, a theory beside
its data), each panel named in the caption; two ideas make two figures. [09.54, STYLE]

The owner's example of the failure is Figure 19.3, the charging capacitor (`tools/book_figures/ch19.py`,
`capacitor`), and with it most of Chapter 19's drawings, unreadable against their captions and the text around them.
In Figure 19.3: two ideas share one figure (one loop bounds two surfaces with equal circulation; the field's profile
inside and beyond the plates); the label of S₁ sits far below the dashed line it names; the legend calls the blue
curve "in the gap" while the curve runs on past the rim, under the dashed pink one; the loop, drawn edge-on as an
ellipse, has no arrow for its sense of circulation, so the sign of the circulation cannot be read; the rim's value is
a dot with a label and no tick on the axis; the caption names marks by colour words ("green", "amber") for a reader
who may not tell them apart. Its rework splits it in two, applies B4.4 and this rule, and is the model for Chapter
19's other figures. Check: each figure of the chapter shows one idea; each caption opens on what it shows and names
every mark; each figure is cited at the sentence that needs it.

## 5. Sources

B5.1. Every claim rests on a recorded source. Every quotation, date, figure of data and attribution rests on a source
recorded in the chapter's dossier (`docs/book/dossiers/NN.md`): the work, the edition, the page or table, and where
the file or scan is held. A contested matter is presented with its positions and their sources; a story the sources
do not support (Galileo at Pisa, Newton's apple as an event) is told as the story it is, with what is known of its
origin. [STYLE] Check: three claims of the chapter traced to their dossier rows and their sources.

B5.2. No Wikipedia (decided on its kin). No citation, dossier row, figure of data or reading rests on Wikipedia or a
work derived from it (a mirror, an aggregator, a text that cites Wikipedia for its fact). Decided: a Wikisource
transcription is a Wikimedia text and is held to the same rule for citation: a quotation is checked against a scan of
the edition cited (the publisher's DOI, the Biodiversity Heritage Library, archive.org, Gallica, e-rara, HathiTrust,
the Royal Society's archive), and the scan is the link; Wikisource may stay in the dossier as the reading copy
(answered Q3). On
2026-10-10 six entries mention a Wikimedia text (`leibniz1686`, `maxwell1862`, `maxwell1865`, `newton1729`,
`newton1846principles`, `noether1918`) and Interlude E's note `first-correct` cites a Wikipedia article. [09.38]
Check: `grep -i wiki` over the chapter, its dossier and its references finds only reading copies beside a scan.

B5.3. One click to the source. A citation's note links the source's own URL or DOI, and the bibliography entry keeps
it too; a print-only work links its publisher's catalogue page or a library record (WorldCat) and says it is
print-only. Primary sources are cited by their own divisions (the Principia by book, proposition and scholium; a paper
by volume and page) and the link reaches the page where the scan allows. On 2026-10-10, 48 of the 211 works have no
link. [08s.5, REWORK 17] Check: each work the chapter cites has a link; three are followed and reach the work.

B5.4. A review of every source. Each chapter's rework reviews its sources: corrections (a wrong page, edition or
date), additions (a primary source where only a study is cited; a measurement's original paper), and removals under
B5.2. [09.38] Check: the chapter's dossier records the review's date and its changes.

## 6. Known defects to fix everywhere

Each rework searches its document for these and fixes every occurrence. The commands find candidates; the reviewer
reads each.

B6.1. A cross product written equal to a scalar. In 2D, r × F is a vector along the third axis; its single component
along that axis, r_x F_y − r_y F_x, is a scalar. The text writes τ = r × F = (r_x F_y − r_y F_x) ẑ, names
τ_z = r_x F_y − r_y F_x as the component, and says which is meant wherever a scalar torque or angular momentum
appears. Found in Chapter 10, Section 10.1 ("In a plane the cross product … is one number", equation
`eq:cross-plane`). [09.35] Find: `grep -n -i "cross product\|× F\|× p\|× v" docs/book/src/*.md`.

B6.2. Fields and potentials without their structure. A field is reasoned to from the force law: the force on a test
body is proportional to its gravitational mass (or charge) and depends on its place; dividing out the test body's
property leaves a property of the place, the field; superposition makes it a sum over sources, and linear. Its
structure is then shown: a vector field; for a conservative force, a scalar potential with F = −∇U, and the
equivalences path independence of work ⇔ F = −∇U ⇔ zero curl in a simply connected region, each proved; field lines
perpendicular to equipotentials; flux and Gauss's law; and a pair potential U(|r₁ − r₂|) giving equal and opposite
central forces, so the third law and the conservation of momentum and angular momentum follow from translation and
rotation symmetry. Chapter 9 carries the whole; Chapters 4 to 6 set the two views side by side where each first
appears. [09.35, 07w.6, 07i.2] Find: the first use of "field" and "potential" in each chapter.

B6.3. Dual numbers unexplained. Where dual numbers first appear (Chapter 9, "Slopes without a step: dual numbers"),
the text motivates them (the difference quotient's truncation error falls with h while its rounding error grows as
1/h, with numbers), defines the pairs a + bε with ε² = 0, proves that a polynomial p satisfies
p(a + bε) = p(a) + p′(a) b ε from the binomial expansion, extends the rule to the functions the engine uses (by their
Taylor series with remainder, or by the chain rule applied to each elementary operation), draws the picture (the
ε part carries the tangent line's slope along with the value), and works one example by hand against the difference
quotient. Appendix B's and Chapter 8's later uses (a step's Jacobian in dual numbers) link it. [09.34, 09.35] Find:
`grep -n -i "dual" docs/book/src/*.md`.

B6.4. Lagrange's form of the remainder unexplained. Taylor's theorem with Lagrange's form of the remainder,
f(x) = Σₖ₌₀ⁿ f⁽ᵏ⁾(a)(x − a)ᵏ/k! + f⁽ⁿ⁺¹⁾(ξ)(x − a)ⁿ⁺¹/(n + 1)! for some ξ between a and x, is proved (from Rolle's
theorem and the mean value theorem, which are proved first) in the mathematics section of the first chapter in reading
order that bounds a Taylor remainder: on the current text Chapter 3 (the ranges of sines and cosines). Later uses
(Chapter 8's step bounds, Chapter 13's potential near a minimum, Interlude B's local error) link it. [09.34] Find:
`grep -n -i "taylor\|remainder" docs/book/src/*.md`.

B6.5. "What quotient, what slope". Each "the quotient", "the slope", "the ratio", "the difference", "the remainder" is
said of what (B3.2). [09.34] Find: `grep -n -i "the quotient\|the slope\|the ratio\|the remainder" docs/book/src/*.md`.

B6.6. The project narrated in the main text. Counts in Section 0. Each sentence moves into a `::: sim` block or is
rewritten as physics (B1.1); a Scene call quoted in an example ("9.820 m/s² as the engine's `set_planet("earth")`
gives it", Chapter 10's example of the rod) becomes the physical statement with its source, the call going into the
block. Find: `grep -n -i "the engine\|the tier\|the code" docs/book/src/NN-*.md`.

B6.7. Silent passages from the discrete to the continuous (B3.5). Chapter 10's "For mass spread evenly over a shape the
sum becomes an integral"; Chapter 9's Hutton's sum and Newton's mountain of cubes; Chapter 14's chain of masses and its
continuum; Chapter 2's step and its limit; Chapter 8's step map and the flow. Find: `grep -n -i "becomes an integral\|in
the limit\|continuum\|tends to" docs/book/src/*.md`.

B6.8. A Jacobian used before it is introduced. Chapter 8 introduces "Its Jacobian matrix, the matrix of partial
derivatives" inside an argument; the Jacobian and its determinant are introduced with partial derivatives, the
determinant proved to be the factor of area change of a small cell, and drawn (B3.3), before Chapter 8 relies on them.
[08.12, 09.34] Find: `grep -n -i "jacobian" docs/book/src/*.md`.

B6.9. A theorem quoted without its proof (B3.7). Chapter 8's Bruns (1887) is the owner's example. Find:
`grep -n -i "proved in\|theorem" docs/book/src/NN-*.md`, each named theorem checked.

B6.10. "Proven" outside its place (B3.8). Counts in Section 0.

B6.11. A range printed with a radius at least its midpoint (B3.10). Find: the chapter's printed "±" values, each with
its midpoint compared.

B6.12. An exaggeration stated only in a caption (B4.4, rule 3). Find: `grep -n -i "exaggerat" docs/book/src/*.md`.

B6.13. A formula repeated chapter by chapter (B1.5, B2.16, Section 9). The closing sections titled "What … establishes"
(Chapters 1 to 6, 10, 11, 13, 14, 17, 19 and 22, and Interlude A's "What the arithmetic rests on") are one formula
across the book; each chapter's end is rewritten to fit its own argument, and the heading, where one stays, says
what that section does. An opening paragraph that lists the chapter's sections one by one (Chapter 1's third
paragraph) is padding under the same rule. Find: `grep -n "^## What" docs/book/src/*.md`.

B6.14. Concepts set side by side without their links (B2.19). The later chapters above all (13, 14, 17, 19, 22). Find:
the `{{define:` marks per section; a section with three or more is read for B2.19's four parts per term.

## 7. Chapter 10's expansion

Chapter 10 (rotation, Tier 6) is much expanded: diagrams for every vector operation and every change of axes; the
moments and the moment of inertia reinforced as concepts; many more equations with their intermediate steps. [09.36]
Its rework holds, in addition to every rule above:

B7.1. Every vector operation drawn, each with its diagram and a worked example on numbers: the sum and the scalar
multiple (recalled from Chapter 3); the dot product as projection; the cross product as the oriented parallelogram,
its magnitude |a||b| sin φ, its direction by the right-hand rule, in 3D first and then in the plane as a vector
along the third axis (B6.1); the four equal forms of a torque (components, |r||F| sin φ, force times lever arm, r
times the perpendicular component of F), each derived; ω × r as the velocity field of a turning body; the scalar
triple product as a volume; a matrix acting on a vector (I ω giving L, and L not parallel to ω, drawn in 3D).

B7.2. Every change of axes drawn: a rotation as a change of basis, its matrix derived from the components of the new
axes, RᵀR = 1 and det R = 1 proved; the body frame and the space frame side by side; the transport theorem
(d/dt)_space = (d/dt)_body + ω × derived step by step; the inertia tensor's change I′ = R I Rᵀ derived; the parallel-
axis theorem as a shift of origin, drawn; principal axes as the eigenvectors of the symmetric tensor, with the
spectral theorem for 3 × 3 symmetric matrices (real eigenvalues, orthogonal eigenvectors) proved in the mathematics
section; an interactive 3D view of a body with its principal axes, its ω and its L.

B7.3. The moments as one family of concepts, each with its picture and number: the first moment Σ mᵢ rᵢ and the
centre of mass; the moment of a force (the torque); the moment of momentum (angular momentum L = Σ rᵢ × pᵢ); the
second moment Σ mᵢ ρᵢ² (the moment of inertia) and the radius of gyration; the word's history, from Archimedes's
lever through Galileo's momento to Euler's moment of inertia (Theoria motus corporum solidorum, 1765), each checked in
the dossier and shown in its own form (B2.5).

B7.4. The moment of inertia reinforced: as the resistance to angular acceleration, by the one-torque-three-shapes
preset with its numbers; the sum and the integral as a model, with the rod from N masses and its 1/N² error worked
(B3.5); the perpendicular-axis theorem for a lamina, proved and drawn; the parallel-axis theorem proved with every
step; the four shapes' moments each integrated with every step.

B7.5. Euler's equations derived from the transport theorem, every step written; the intermediate axis's instability
by linearization, every step; the tennis racket and Dzhanibekov's nut; Toutatis's tumble and the Moon's locked face as
the chapter's two arcs, each told under B2.4; Explorer 1 as the experiment that showed energy loss turns a spin to the
axis of largest moment.

B7.6. Equations with their intermediate steps: each derivation in Chapter 10 writes one operation per line (B3.3),
and the chapter's mathematics section holds the cross product's properties (bilinearity, antisymmetry, Lagrange's
identity |a × b|² = |a|²|b|² − (a · b)²), rotation matrices, the spectral theorem, the transport theorem and the two
axis theorems.

Check for B7: each of B7.1 to B7.6 present, with its figure and its steps; the chapter's figure count grows from 5 to
cover every operation and change of axes listed.

The chapter divides where its logic divides (B2.20): the expansion is likely to give two chapters, rotation about a
fixed axis in the plane and the inertia tensor with rotation in three dimensions; the division and the renumbering are
proposed in the first task's report and decided there.

## 8. The order of the rework

B8.1. Stable tiers first (decided on "stable"). A tier is stable when no open branch in `HANDOVER.md` section 8
changes its engine package or its lesson, and its last such change merged at least a day before the chapter's task
starts. A chapter's rework starts once every tier it draws on is stable. [09.41] Check: the brief names the tiers and
their last change.

B8.2. The order. One Opus agent at high effort per document, one or two at a time (roadmap lane D); a document larger
than one budget is split into successive tasks resumed in the same agent. Merges go into `main` in tier order, within a
tier in dependency order. [09.41, 08.10, CL]

| Step | Document | Tier | What the task is |
| --- | --- | --- | --- |
| 0 | build prerequisites | all | the snapshot directive (REWORK 12), one-click citations (B5.3) if not complete, the `{{codeword:…}}` directive (B2.9), the shapes library and figure directory (B4.2, B4.3, lane C) |
| 1 | Chapter 1, Interlude A | 0 | a pass to this specification (reworked under REWORK): mathematics section, B3.8's "proven", B5, B4.4 |
| 2 | Chapter 2 | 0 | full rework, from `wip/saved/book-ch02-rework`; the calculus of B3.4; g's history (B2.6) |
| 3 | Appendix A | 0 | full rework; the profile of checking against computing (owner notes 2026-10-07, "Measurement") |
| 4 | Chapter 3 | 1 | full rework; vectors (B2.14), the right-hand rule, curvilinear motion (REWORK 4b), Taylor's theorem (B6.4) |
| 5 | Chapter 4 | 2 | full rework; the kinds of mass (B2.7) |
| 6 | Chapter 5 | 3 | full rework; work and energy general then specific, the line integral, both views |
| 7 | Chapter 6 | 4 | full rework; momentum's history, the third law from a pair potential |
| 8 | Chapters 7, 8, 9, Interlude B | 5 | four tasks; Chapter 9 carries B6.2, B6.3 and B4.5; Chapter 8 B6.8, B6.9 and the eccentricity vector |
| 9 | Chapter 10 | 6 | full rework and Section 7's expansion, in two successive tasks |
| 10 | Appendices B, C | all | Appendix B as the compendium of B3.9; Appendix C to B3.10 and B5 |
| 11 | Chapter 11, then Chapter 12 (new) | 7, 8 | once Tiers 7 and 8 are stable |
| 12 | Chapters 13, 14 | 9 | a pass to this specification (reworked under REWORK) |
| 13 | Chapters 15 onward, Interludes C to E | 10 to 13b | each new chapter written to this specification from the start; Chapters 17, 19, 22 and Interlude E reworked; the saved drafts of Chapters 20 and 21 brought to it before review |
| 14 | inline code boxes | all | a pass per Part adding the `{{codeword:…}}` markers listed in the dossiers (B2.9) |

B8.3. The brief of each task attaches this specification's Section 9 as its done-when, names the chapter's rules of
Sections 6 and 7 that apply, and states the budget (`.claude/skills/delegation/SKILL.md`). The builder adds the
document's line to `docs/book/reworked.txt` in the commit that finishes it.

## 9. The acceptance checklist

A reviewer applies these 42 checks to each reworked or new document. Each is passed, failed with the place named, or
marked not applicable with the reason.

What the book is

1. The main text names no project item (B1.1); the reworked-documents test passes.
2. Every law, constant and experiment used is told in the book (B1.2), and every term beyond the reader's level is
   introduced before use (B1.3).
3. The rebuild test passes on two `::: sim` blocks (B1.4).
4. The opening and the close link the chapter to its neighbours (B1.5, B2.1, B2.16).
5. Every measured number has a source and a σ; every comparison prints its σ count and verdict (B1.6).
6. Every g is the planet's pull at the place, or a uniform field as a limit with its bound (B1.7).
7. Every idealization is named with its limit at first use (B1.8).
8. Each law has its bent world or a reason why none teaches (B1.9); each regime pair is shown side by side (B1.10).
9. Each scenario adds something the others lack (B1.11); each historical example has its preset or audit row (B1.12).

Structure

10. The opening states the problem and the chapter's order (B2.1).
11. Every section opens on its problem before its first equation (B2.2).
12. The mathematics section exists and every named result is proved in place, there, or by link (B2.3, B3.1).
13. Every historical result is told in its eight parts with its table and drawing (B2.4).
14. Every quoted law is displayed in its own form and mapped term by term (B2.5).
15. Each constant assigned to the chapter has its account of measurements (B2.6).
16. Each leap of perspective assigned to the chapter has its section with both views (B2.7).
17. Each implemented passage has its sim block with a reproducing command and its tiers (B2.8).
18. Inline code boxes are present, or their sites are listed in the dossier (B2.9).
19. Each law and method has a worked example (B2.10); snapshots exist and match their runs (B2.11).
20. Each change of representation is said and drawn (B2.12).
21. Each method or standard is justified at first use with an example (B2.13).
22. The vector model holds; no cross product equals a scalar (B2.14, B6.1).
23. Forward references are few, each naming its chapter (B2.15); cross-references resolve (B2.17).
24. Problems of the four kinds and further reading are present (B2.16).
25. `python tools/style.py scan` reports 0 hits, and no closing back-reference remains (B2.18).

Rigour

26. Every symbol is defined; every "quotient", "slope", "ratio", "remainder" is said of what (B3.2, B6.5).
27. Every derivation can be followed step by step; every result with a geometric reading has its figure (B3.3).
28. The calculus operations are defined or linked (B3.4).
29. Every passage between discrete and continuous has its limit, conditions and error bound (B3.5, B6.7).
30. Every approximation is derived, bounded and given its domain (B3.6).
31. Every quoted theorem has its proof or its outline and link (B3.7, B6.9).
32. "Proven" and its kin appear only where the guarantee is the subject (B3.8).
33. Every numerical method used has its exposition with proof, example and figure, or a link to it (B3.9).
34. No printed range has a radius at least its midpoint; every zero claim has its bound and scale (B3.10).
35. Verdicts come from converged runs, with the coarse run explained where it differs (B3.11); each number without a
    printed σ has its treatment (B3.12); each case outside a proof is flagged with its reason (B3.13).
36. Three numbers reproduced from their commands (B3.14).

Figures

37. Every item of B4.1's list has its figure; phenomena come from sandbox runs by their scripts (B4.1, B4.2).
38. Every figure uses the shapes library and passes the eight rules of a teaching figure (B4.3, B4.4).
39. Colour is magnitude with a labelled bar on the shared scale; each potential has its height view (B4.6, B4.7).
40. Applets run, have a still and a caption that says what to try (B4.8); the pages were rendered and looked at at
    1280 px and 390 px (B4.9).

Sources

41. Three claims traced to dossier rows and sources; no Wikipedia or work derived from it; every cited work one click
    from its source; the dossier records the source review (B5.1 to B5.4).

The chapter's own

42. The known defects of Section 6 are searched and fixed; for Chapter 10, Section 7 holds in full.

## 10. Traceability

Every book-related note and where it is ruled. A reviewer can check coverage from this table.

| Note | Rules |
| --- | --- |
| 07.1 | B1.1, B2.8 |
| 07.2 (Chapter 1 and Interlude A) | B2.12, B2.13, B4.8; B8.2 step 1 |
| 07.3 | B2.5 |
| 07.4, 07.5 (vectors, curvilinear motion) | B2.12, B2.14, B1.9; B8.2 step 4 |
| 07w.6 (work and energy) | B2.1, B2.7, B6.2; B8.2 step 6 |
| 07w.7 | B2.15 |
| 07w.8 | B3.4 |
| 07w.9 | B4.4, B4.9 |
| 07w.10, 07w.11 | B1.1, B2.14 |
| 07i.1 to 07i.5 | B2.7, B6.2 |
| 07h.1, 07h.2 | B1.12, B2.11 |
| the measurement profile (07) | B8.2 step 3 |
| 08s.1 | B1.2, B3.7 |
| 08s.2 | B2.4 |
| 08s.3 | B2.6 |
| 08s.4 | B2.7 |
| 08s.5 | B5.3 |
| 08s.6 | B2.10, B2.11, B4.1 |
| 08.1, 08.11 | B4.1, B4.2 |
| 08.2 | B1.11 |
| 08.3 (capture into orbit) | B1.11; Chapter 7 and 8's scenarios, B8.2 step 8 |
| 08.5 | B4.1 |
| 08.6 | B1.10 |
| 08.7 | B4.8 |
| 08.8 | Section 11 (a second pass at the end) |
| 08.9 (book and presets integrated) | B4.8; the end phase, `docs/plans/platforms.md` |
| 08.10 | B8.2 |
| 08.12 | B3.3, B6.8 |
| 08.13 | B3.13 |
| 08.15 | B2.18 |
| 08.16 | B3.11 |
| 08.17 | B3.12 |
| 08.18 | B3.9 |
| 08.19 | B3.8 |
| 08.20 | B3.7, B6.9 |
| 08.23 | B3.5, B6.7 |
| 08.24 | B8.1 (the working system before book fixes) |
| 09.26, 09.27 | B2.8, B1.11 |
| 09.28 | B3.5, B4.5 |
| 09.29 | B2.14 |
| 09.30, 09.31 | B4.6, B4.7 |
| 09.32, 09.37 | B4.2 to B4.5 |
| 09.33 | B2.2 |
| 09.34 | B2.3, B3.1 to B3.3, B6.3 to B6.5, B6.8 |
| 09.35 | B6.1 to B6.3 |
| 09.36 | Section 7 |
| 09.38 | B5.2 to B5.4 |
| 09.39 | B2.9 |
| 09.40 | B1.4 |
| 09.41 | B8 |
| 09.42 | B3.10 |
| 09.43 | B4.8 |
| REWORK 1 to 18 | 1: B1.1; 2: B8.2 step 1; 3: B8.2; 4, 4b: B2.14, B8.2 step 4; 5: the guide, outside this specification; 6: B8.2 step 13; 7: B2.7, B6.2; 8: B3.4; 9: B4.9; 10: B2.14; 11: B2.7, B6.2; 12: B2.11; 13: B1.12; 14: B2.4; 15: B2.6; 16: B2.7; 17: B5.3; 18: B4.1, B2.11 |

## 11. Decisions taken here, and questions for the owner

The decisions, each with its reason in its rule:

1. The mathematics section is the last numbered section of each chapter, and "proved before use" is kept by a link
   from the first use to the proof (B2.3). The alternative, the section at the chapter's start, would put the
   mathematics before the problem that motivates it (item 33).
2. The numerical methods live in the chapters, the interludes and Appendix B, with no new chapter (B3.9).
3. Wikisource is a reading copy beside a scan, and the scan is the link (B5.2).
4. A theorem whose proof exceeds about five pages gets an outline in place and its full proof in an appendix where
   it can be cleaned up to the book's level (B3.7).
5. Only the constants listed in B2.6 and those an argument rests on get their history of measurement; a datum used in
   passing carries its source and σ.
6. Inline code boxes use a `{{codeword:…}}` directive built later; earlier reworks list their sites (B2.9).
7. The figures directory and the shapes library are lane C's; the book's figures of phenomena move there when it
   lands (B4.2).
8. A tier is stable when no open branch touches it and its last change is a day old (B8.1).
9. Chapter 10 stays one chapter, expanded (Section 7).

Questions for the owner:

1. The mathematics section's place (decision 1): at the end of each chapter, linked from each first use, or at its
   start, after the opening problem?
2. Should the numerical methods (item 18) have a chapter of their own after all, at the cost of renumbering
   Chapters 4 to 24?
3. Is Wikisource acceptable as a reading copy in the dossiers, with the scan as the citation's link (decision 3)?
4. Which theorems may stand as an outline with the source's proof linked: Bruns 1887, KAM, the general case of
   Noether's theorem (decision 4)?
5. Should Chapter 10 split into two chapters (rotation in the plane; the inertia tensor and rotation in three
   dimensions), renumbering Chapters 11 to 24?
6. Item 1 of 2026-10-08 lets mathematics be cited; item 34 asks every named result proved in the book. This
   specification follows item 34 for every result the text uses (B3.1). Is that the intended reading?
7. Item 8 of 2026-10-08 plans a second pass of the notes at the end: should this specification be revised then, or
   kept as the record with a successor written beside it?
