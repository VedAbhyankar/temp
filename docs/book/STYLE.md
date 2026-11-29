# The book: style sheet

This sheet fixes how the book, *Motion, Measured*, is written. It follows the owner's style sheet for UniverseBuilder
(`docs/project/reference/universebuilder_book_STYLE.md`), adapted from a history of science to a physics textbook, and the
standard guides that sheet draws on: *The Chicago Manual of Style* (the notes-and-bibliography system), Steven
Pinker's *The Sense of Style* (classic style and the curse of knowledge), Helen Sword's *Stylish Academic Writing*
(concreteness and engagement), and William Germano's *From Dissertation to Book* (the throughline, chapter
architecture, the discipline of notes). For the mathematics it adds N. David Mermin's "What's wrong with these
equations?" (Physics Today 42, no. 10, 1989) and Nicholas Higham's *Handbook of Writing for the Mathematical
Sciences* (SIAM, 1998); for figures, Edward Tufte's *The Visual Display of Quantitative Information* (1983). The
project's word style (`docs/guides/project-style.md`, after `docs/project/reference/universebuilder_word_style.md`) holds throughout. The
book's architecture is `docs/book/OUTLINE.md`, its throughline.

## What the book is

The book is the world, built from nothing and told in full (owner, 2026-11-15, note 139). A reader who wants to build
the universe from scratch, with no physics or mathematics beyond school arithmetic assumed, finds everything here: every
term defined where it is first needed, every piece of mathematics introduced where the argument needs it and proved
there, every experiment told with its apparatus and numbers before its law, every number with how it was measured. It
is self-contained: nothing is sent elsewhere to be learnt. It is as rigorous as the subject allows, at full
depth; it stays clear and readable by explaining more where the matter is hard. Heavy but not dense, vast
but not opaque: long where the matter is long, each paragraph carrying one step, each step shown.

## Voice

The model is David Griffiths (*Introduction to Electrodynamics*, *Introduction to Quantum Mechanics*), as the owner
set on 2026-11-15 (owner note 138): a university physics text that a student reads alone and understands. Its moves:

- Intuition first, then the mathematics, then what the mathematics says about the picture. A law is met as an answer
  to a question the reader can see.
- Every step of a derivation shown, with the reason for the step beside it; nothing "is easily shown". Where a step
  is long, it is set as a worked example, numbered (Example 5.3), with its figure.
- Direct address. The reader is "you" where the reader does something or is about to make a mistake ("you might
  expect the tension to be mg; it is less"); the authorial "we" walks through a derivation. The tone is that of a
  teacher at the board: plain, warm, exact, honest about what is subtle and what is still open.
- Footnotes for the aside that would break the line of the argument: a historical note, a deeper result, a
  caution.
- Problems at each section's end, graded, with the answer to every numerical one checked against a run.
- A figure wherever there is an object, an example, or an equation that says something about space or time
  (owner note 138): the free-body diagram of every body a force acts on, the graph of every function a result
  depends on, the apparatus of every experiment, the energy levels of every quantum system, the cycle of every
  engine. A passage with an object and no figure is unfinished.

The project's word rules hold beside it (`docs/guides/style-guide.md`, `docs/guides/project-style.md`): no bold, no
intensifiers, no staged framing, no rhetorical question left unanswered in the next sentence. The main text never
narrates the project.

The author is a physicist and mathematician who has taught this material for decades. The experience shows in what
the author chooses: the example that makes a law visible, the step a student stumbles on and the sentence that
closes the gap, the measurement that settled a dispute. The reader is intelligent and does not yet know the matter;
every term, symbol and step the reader needs is given where it is first needed. The test is the curse of knowledge:
what a specialist would skip, the book explains.

Concrete. Ideas are carried by things and numbers: the 0.17 kg billiard ball at 2 m/s, the 22.5 m tower at Harvard,
Andrews's isotherm at 31.1 °C. Each abstraction is followed by its example, worked.

Sentences vary in length; most are of moderate length, with active verbs and concrete subjects. A paragraph has one
job and ends when the job is done.

A physics book. The book teaches physics, its mathematics and its history; the simulation is one of its instruments,
the way a laboratory is. The main text never narrates the project: no "the engine", "the project", "the tier", "the
code" in the body. Where a passage is implemented in the simulation, the implementation goes in a collapsed block
beside the passage (a `::: sim` … `:::` block, rendered as a closed `<details>` titled "In the simulation"; `docs/book/README.md`): the module and
function, the assumption ids it enforces, the preset that shows it, and the numbers a run gives. A reader who never
opens one reads a complete physics book.

Every choice of method or standard is justified where it is first used: why IEEE 754 binary64 and what it fixes that
"floating-point numbers in binary" leaves open (the width of the significand and exponent, rounding to nearest with
ties to even, subnormals, the same result on every conforming machine); why outward rounding; why this integrator
over its rivals; why this grid. The reason comes with a worked numerical example.

Every representation is distinguished by worked numbers before it is used: the exact real number, the decimal
written on the page, the binary64 float the machine stores (with its bits for one example), and the quantity (a
float range with a unit, the true value proven inside it). A notation (ulp, fl(x)) is introduced with a number it
acts on, and every later use can be traced to that example. Where scalars meet vectors (a scalar times a vector,
the length of a vector) the same distinctions carry over and are shown.

History is shown in its own form and mapped to the modern one. A law quoted in its author's words (Kepler's
proportion, Galileo's odd numbers, Newton's Proposition, Huygens's rule) is displayed as it was written, beside a
figure in the author's own geometry, and then mapped term by term to the modern equation, saying what carries over
unchanged, what was reinterpreted, and what the modern form adds.

The general before the particular, or the history before its organised account; each chapter says which order it
follows. A law is stated and derived in its general form (the work of any force along any path) and each instance is
then shown as a case of it (weight, a spring, gravitation between bodies). Forward references are rare: a chapter is
complete in itself, and points ahead once, by chapter, only where a later result is used here.

The calculus is rigorous and explicit. Derivatives and integrals are stated as limits where first used; a definite
and an indefinite integral are told apart, and each passage from one to the other is said; v dv is the chain rule
dv/dt = v dv/dx, and the change of variable it licenses is shown; a vector inside an integral is integrated
componentwise in a fixed basis, and a moving basis is differentiated; a line integral is parameterised and worked on
numbers.

Once vectors are introduced, the terms follow the vector model throughout: a vector, its magnitude, a unit vector,
its component along a unit vector, the dot and cross products, scalar times vector. A quantity that is a vector is
named and written as one (bold or arrowed, by the convention the chapter states), and a scalar equation stands only
where it is the component of a vector one, said as such.

The book is self-contained. Everything that can be learned about the physics is in it; the reader leaves it only
to check a reference or read further. A historical result is told in full before its modern form: the question, the
setup and apparatus drawn with dimensions, the procedure, the numbers as recorded (a table from the source), the
reduction to the result, the result with its uncertainty, what limited it, then the modern form mapped term by term.
No quantity is used without how it was found (the distance to the Moon with Aristarchus, Hipparchus, parallax and
laser ranging; g, G, c, e, the astronomical unit, each with its measurements). A leap of perspective is worked out at
length where it arises: the kinds of mass (inertial, gravitational, and why charge is the electric analogue while a
spring has no "mass" of its own), forces against potentials, forces against fields, conservation laws derived from
force laws against force laws derived from conservation (`docs/project/plans/owner_notes_2026-10-08.md`). A citation reaches
its source in one click.

Paradigms change with care. When the book moves between representations (a number line and an interval, a graph
of x against t and a path in the x-y plane, components and a vector, one frame and another), it says what changes:
an x-y path hides its time parameter, which an x-t graph shows on an axis; a position vector needs an origin, and a
displacement does not; velocities add as vectors in Newton's world and do not in Einstein's. Frame changes are
drawn, in three dimensions where the perspective helps.

## Structure

The throughline (`OUTLINE.md`, its six threads) is present in every chapter. Each chapter opens on its
problem and why it matters to the whole, and closes on what it has established and the problem it leaves for the next.

A chapter opens with an experiment, a measurement, a problem or a failure the record shows, posed so that the reader
wants the answer; then the necessary background, no more; then the body in numbered sections with titles that say
what each section does; then a short conclusion; then the problems and the further reading. Chapters differ in the
weight and the order of their parts as their material asks: one is built around a single experiment, another around
a derivation, another around a numerical method and its failure. Physics is taught as it was developed (owner note
144): each idea arrives as the answer its discoverers gave to the question in front of them, with the experiment, the
paper and the reasoning of the time, and the book's conceptual divisions (the parts, the chapters, the interludes of
mathematics) are kept as the frame the history moves through. Where the historical order and the logical order part,
the logical order sets the sections and the history is told inside them; the chapter says which it is doing.

Interludes between parts take up mathematics or numerical methods at length, with their proofs.

Signposting is brief and exact: where the chapter is going, where the reader has arrived. Cross-references name the
chapter and section ("see Chapter 8, §3"), the equation ("equation 5.3"), the figure ("Figure 11.2").

## Mathematics

Every law stated in words is given also as an equation, every symbol defined where it first appears, and worked on
numbers. Displayed equations are numbered by chapter, punctuated as part of their sentence, and referred to by number
and by name ("the energy equation, 5.3"). A derivation is given in full wherever the reader needs it to follow the
argument; a table of computed values where a computation has many steps.

An approximation is a result in its own right: derived from the general law, its error bounded, its domain stated.
The older model is kept as the limit of the newer one, with the bound.

Every measured number carries its uncertainty and its source (`docs/guides/data.md`); every computed number carries its range
as the engine gives it. A comparison of a theory with a measurement is stated in standard uncertainties and labelled
statistical.

## Figures, tables and interactive elements

A figure accompanies every geometric construction, every process in space or time, every argument with more than two
turns (as an argument map), every comparison of a theory with data, and the chronology of the people and experiments
a chapter treats. Figures are numbered by chapter, captioned with a full sentence that says what the reader should
see, and referred to in the text. They are made by scripts in `tools/book_figures/chNN.py` from the engine's own
numbers or from the sources' data; uncertainty is drawn as a band or a bar.

An interactive element (an applet on the engine's arithmetic, `docs/book/applets/chNN.js`, or a preset to load in the
sandbox) is used where moving a parameter teaches more than a page; its caption says what to try and what to look for.

Tables are used for data, for comparisons of theories, and for computed values; prose is used for argument.

## Notes, references and the apparatus

The notes-and-bibliography system of *The Chicago Manual of Style*, with shortened notes: each citation is a footnote,
made by the build from the citation key (`[@key, locus]`); the bibliography at the end gives every work in full.
Primary sources are cited by their own divisions (the Principia by book, proposition and scholium; a paper by volume
and page; a table by its number), and studies by page.

The book and the presets rest on the primary papers (owner note 144): the paper itself, in its original or in a
translation or reproduction known to be accurate (a scholarly edition, a collected-papers volume, a standard
translation), read in full. Einstein's papers of 1905 in Annalen der Physik and their standard translations, Planck's
of 1900 and 1901, de Broglie's thesis of 1924, and the rest are cited from what was read in them; a
textbook's retelling is a secondary source and cited as one. A source that cannot be reached is marked "to read" in the chapter's dossier and in
`docs/project/sources/TO_READ.md` with where a copy might be had, and the owner is told, so the owner can supply
it (`docs/project/sources/library/`, kept out of git, item 129).

Discursive footnotes are kept for what a careful reader needs and the main text does not: a variant reading of an
experiment, a point where historians differ, a technical aside. A note that grows past a short paragraph belongs in
the text or in an appendix.

The glossary at the end gives every technical term once: the term the book uses, its definition, its symbol and unit,
the engine's name for it, and the chapters where it matters. The terms are a controlled vocabulary (`docs/guides/project-style.md`,
Terms): one term per concept, used everywhere.

The chronology gives the people, experiments and publications with their dates as the sources give them; a contested
date appears as a range with the positions in a note.

The indexes: experiments and data sets cited, and a general index.

## Evidence

Every quotation, date, figure of data and attribution rests on a source recorded in the chapter's research dossier
(`docs/book/dossiers/NN.md`): the work, the edition, the page or table, and where the file or scan is held. A
contested matter is presented as contested, with the positions and their sources. A story the sources do not support
(Galileo dropping balls from the tower of Pisa; Newton's apple as an event) is told as the story it is, with what is
known of its origin.

The book reports what nature was measured to do, what the theories predict, and what scientists and historians have
argued; where the book takes a position, it states that position and gives its reasons.

## Problems

Each chapter closes with problems, graded: questions of understanding, derivations, estimates, and computations done
in the sandbox or by script, each saying what a complete answer shows.

## Words and forms to avoid

The project's word style, with every construction it bans: definition by negation and its variants, the foil set
beside a statement, and the intensifiers. No emphasis markers: no bold or italic for emphasis, no bolded run-in
labels; italics for a term at its definition, for titles of works, and for symbols. No formulaic labels in place of
exposition ("Key idea:", "Note:", "Takeaway"): a point is made in a sentence, and a long exchange is carried by an
argument map. No padding: no restatement for its own sake, no summary of what the reader has just read, no
announcement of what a section will do in place of doing it.
