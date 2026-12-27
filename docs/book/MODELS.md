# The model books

The owner, 2026-12-27: "writing style content guide and scope citation style etc everything can be referred to from
these books. use them as such extensively." This file holds the models. STYLE.md applies them; where the two differ,
the models win. Before writing a section, read the model passage named for that kind of writing. Read the passage
itself, in the book, every time; the short excerpts below only point to it.

The books are local copies in `~/Desktop/Windows Desktop/PDFs/` (only the subject folders listed here; the rest of
that folder is private and is not opened). For a text search, extract a book with
`pdftotext -layout BOOK.pdf OUT.txt`. Weinberg is a scan with no text layer: render pages with
`pdftoppm -r 200 -gray -png` and read them, or run `tesseract` on them.

| Short name | Book | File | Model for |
|---|---|---|---|
| Weinberg | S. Weinberg, *Gravitation and Cosmology* (Wiley, 1972) | `Physics/Steven Weinberg - Gravitation and Cosmology_ … (1).pdf` | the author's voice; history set beside physics; notes and bibliography |
| Griffiths | D. Griffiths, *Introduction to Elementary Particles* (Wiley, 1987) | `Physics/Griffiths Introduction to Elementary Particles.pdf` | the preface; the historical chapter; problems; references with opinions |
| Young–Freedman | H. D. Young and R. A. Freedman, *University Physics*, 13th ed. (Addison-Wesley, 2011) | `Misc/Hugh-D.-Young-…-13th-Edition-….pdf` | the scope of each topic; worked examples; figures and captions; units on the page |
| MTW | C. W. Misner, K. S. Thorne and J. A. Wheeler, *Gravitation* | `Misc/Gravitation.pdf` (scan) | geometric figures; boxes beside the main line; two tracks of depth |
| Nahin | P. J. Nahin, *An Imaginary Tale* (Princeton) | `Calculus/Paul J. Nahin - An Imaginary Tale … .pdf` | history of mathematics told with its working; a person, a date and a claim |
| Strogatz | S. Strogatz, *Infinite Powers* | `Calculus/Infinite Powers.pdf` | Archimedes and the calculus told to a reader with no calculus; anecdotes with their sources |
| Davenport | H. Davenport, *The Higher Arithmetic* (Cambridge) | `Number Theory/The Higher Arithmetic.pdf` | plain statement; the concrete before the general; chapter notes |
| Hardy–Wright | G. H. Hardy and E. M. Wright, *An Introduction to the Theory of Numbers* (Oxford) | `Number Theory/An Introduction to the Theory of Numbers.pdf` | "Notes on Chapter N": where each result first appears |
| Tao | T. Tao, *Analysis I* | `Calculus/TerenceTao_Analysis I.pdf` | building numbers from nothing; a proof with its motive |
| Axler | S. Axler, *Linear Algebra Done Right* | `Linear Algebra/Linear Algebra Done Right.pdf` | notation brought in with its reason, in passing; margin asides |
| Stein–Shakarchi | E. M. Stein and R. Shakarchi, *Fourier Analysis* (Princeton) | `Calculus/Fourier Analysis 1.pdf` | a chapter that opens on the physics that forced the mathematics; the epigraph |
| Riley–Hobson–Bence | *Mathematical Methods for Physics and Engineering* | `Misc/Mathematical.pdf` | the mathematics a physicist uses, stated with care |

## 1. Voice

**Weinberg, Chapter 1, opening.** The author takes a position and argues for it in the first person. "Physics is
not a finished logical system. Rather, at any moment it spans a great confusion of ideas …" Then, two paragraphs
later, he says what this book does about it and why: "This book sets out the theory of gravitation according to what I
think is its inner logic …". The voice is one person's judgement, and the reasons are given.

**Griffiths, Preface.** He names who the book is for and what they must already know, by naming the books they will
have used ("a semester of quantum mechanics (at the level of Park)"). He tells the teacher how he uses the book
himself, chapter by chapter. He disagrees with colleagues and says why: "Ten years ago I would have agreed. But …".
No sentence describes the book's virtues.

**Davenport, §1.1.** Plain declarative sentences. The concrete comes first ("We learn arithmetic experimentally in
early childhood by playing with objects such as beads or marbles"), and the general statement after it.

What the models never do: stack lists of three for rhythm; set "X, not Y" contrasts as a habit; open a paragraph with
a summary of what it will show; close a chapter with a paragraph restating it; describe their own method in the
running text. Where our draft has one of these, compare the model passage and rewrite.

## 2. History

**Nahin, §1.1, "The Cubic Equation".** The first sentence gives a book, a date, a person with life dates, and the
claim he made, in his words: Pacioli in 1494 declared the cubic "as impossible at the present state of science as the
quadrature of the circle." The next paragraph says he was wrong, and who proved it and when. The mathematics then
follows in the text, and each step carries its reason in the same sentence ("which we can always do unless it is
zero—but then the equation isn't really a cubic"). When the step cannot be motivated, Nahin says so, and quotes Kac
on the "magician genius" instead of inventing a motive.

**Griffiths, Chapter 1, opening.** He tells the reader that this history is "folk history", the main track without
the false starts, and why that is misleading. The narration is a chain of cause: "Thomson knew that … This suggested
that … in fact … It seemed, therefore, that …". Analogies are physical and exact (the bullet through sawdust).

**Strogatz, the Archimedes chapter.** Every anecdote is given to its teller ("the historian Plutarch tells us",
"According to the Roman architect Vitruvius"). The story leads to the mathematics; it does not stand in for it.

**Weinberg, Chapter 1.** The primary source is quoted at length, set off, in a good translation (Euclid's fifth
postulate in full). "The great thing is not to confuse physics with history, or history with physics."

## 3. Openings of chapters and sections

**Stein–Shakarchi, Chapter 1.** An epigraph from the primary source (Fourier, 1808–9). Then one paragraph on the
physical problem that forced the mathematics, and a short plan. They say plainly how rigorous the chapter is and
where the rigour comes later.

**Davenport, Chapter I.** The first sentence says what the subject is for. The second gives two examples of its
results, by name and by statement.

A plan of the chapter, when given, is short and concrete (Stein–Shakarchi); it never praises the chapter.

## 4. Mathematics on the page

**Nahin, §1.1.** Every manipulation is a sentence of prose with the formula inside it, and every step has its
reason.

**Davenport, §1.1.** Laws are displayed one to a line, each named in parentheses at its right.

**Axler, §1.A.** Notation arrives with its reason, in the paragraph that uses it ("Often the mathematics of Fⁿ
becomes cleaner if we use a single entity to denote a list …"). There is no separate announcement of conventions.

**Tao, Chapters 2–5.** A definition is motivated before it is stated, and a proof says at its start what it will do.

**Young–Freedman, throughout.** Bold for vectors and nothing else; italic for symbols; units on every number.

## 5. Worked examples and problems

**Young–Freedman, Example 2.1.** A numbered example with a title. The situation in one paragraph with all its numbers
and units; a sketch; then the solution, from the quantities and the equations used to the numbers, with units at
every line, and a check that the answer is reasonable.

**Griffiths, problems to Chapter 1.** A problem carries a little physics of its own, sometimes a paragraph of
setting (Problem 1.2, Yukawa's estimate), and asks for a number or a derivation the reader can check.

## 6. Figures and captions

**Young–Freedman, Fig. 2.6.** A caption says what is drawn and what is not to scale; panels are labelled (a), (b),
(c) and named. **MTW** draws the geometry itself and puts long digressions in boxes beside the main line, which our
"In the simulation" blocks resemble.

## 7. Citations, notes and references

**Weinberg.** Superscript note numbers in the text; the references are gathered at the end of the chapter, with a
bibliography by topic. The running text names people and works in words.

**Griffiths, "References and Notes".** Numbered notes with full bibliographic data, and the author's judgement in
them: "My own favorite is a delightful little book by C. N. Yang …".

**Hardy–Wright, "Notes on Chapter I".** Notes keyed to sections, after the chapter. Each one says where a result first
appears ("Theorem 3 is Euclid vii. 30"), who stated it first, and how good a source or a table is.

**Davenport, notes at the end of the book.** Keyed to sections ("§1. The main difficulty …"), with the author's view
of the difficulty.

Our practice, from these: the text names the person, the work and the year in words; a superscript note gives the
exact place (book, proposition, page); each chapter ends with notes keyed to its sections, in the manner of
Hardy–Wright and Griffiths, which say where each result first appears, what was read in the original, and which
secondary accounts are good and why.

## 8. Scope

**Young–Freedman** is the floor: every topic a university physics course covers in a chapter is covered here, with
its worked examples and problems. **Weinberg**, **Griffiths** and **MTW** set the depth above that floor, and
**Hardy–Wright**, **Davenport** and **Tao** set it for the mathematics the Prologue and the interludes build.
**Nahin** and **Strogatz** set how much history a mathematical idea carries with it, and how it is told.
