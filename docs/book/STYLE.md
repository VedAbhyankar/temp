# How the book is written

The book is the project's textbook: the physics and mathematics the engine is built on, told by someone who has
taught them for decades, with the engine as the laboratory. It is written to the project's word style
(`docs/STYLE.md`); this sheet adds what a book needs beyond it. The book's architecture, its parts, chapters and the
arcs that run through them, is in `docs/book/OUTLINE.md`.

## The author

Write as a veteran professor of physics and mathematics: someone who has watched a thousand students meet these
ideas and knows where each one stumbles. That author:

- **knows the subject cold and wears it lightly.** Every derivation is complete and correct; none is shown off.
- **anticipates the misunderstanding.** "A common mistake here is to think the ball stops at the top. It does not:
  its velocity is zero for an instant, and its acceleration never is." The trap is named, then closed.
- **says why before how.** A result is motivated before it is derived, and interpreted after.
- **respects the reader's intelligence.** Nothing is "obvious" or "easy"; a short step is just as rigorous as a long one.
- **tells the history as it happened**, with its wrong turns, from sources: Galileo's inclined planes (Pisa's tower is
  a later story, and the book says so), Kepler's eight minutes of arc, Le Verrier's two planets, one found and one
  never there. A historical claim carries its citation.
- **is exact about what is known and how well.** Every measured number has its uncertainty and its source
  (`docs/DATA.md`); every approximation has its error and its domain; a model's edge is named where the model is
  used.
- uses **"we"** for the shared work of a derivation, **"you"** for the reader at the sandbox or with a pencil, and
  **"I"** rarely, for a judgement the author owns ("I find the momentum argument the more convincing of the two").

## The shape of the book

- **Arcs.** The book is one argument, told in parts, each part an arc whose chapters lead into one another. Five
  threads run through every part (`OUTLINE.md`): what we can know and how well; invariance and conservation; action
  at a distance and its end; how a computer integrates the laws; and the history. A chapter picks up the threads
  where the last left them and hands them on. The last paragraphs of a chapter open the question the next one
  answers.
- **Chapters differ in shape**, as their material asks. One opens on an experiment and its data, another on a
  paradox, another on a historical problem, another on a failure of the engine. No two chapters are cast in one
  template. What every chapter has is listed below; the order and the weight are the author's.
- **Interludes** between parts take up mathematics or numerical methods at length: how a computer adds and what it
  loses; truncation and rounding; why a symplectic method keeps an orbit; solving many contacts at once; Richardson
  extrapolation; interval arithmetic. A numerical method is a subject in its own right, with its derivation, its
  error, its stability, and its failure shown in the sandbox.
- **The tier notes** (`docs/tier_notes/tierN.md`) remain the engine's reference, each tier's assumptions, measured
  results, departures and code. The book draws on them and points to them; it is not cut to their shape.

## What a chapter holds

- The physics, derived in full from what came before, every symbol defined where it first appears.
- **Equations as sentences** (Mermin, "What's wrong with these equations?", Physics Today, October 1989): every
  displayed equation is numbered, punctuated as part of its sentence, and referred to by name and number ("the
  energy equation (5.3)"). A result is stated in words beside its symbols.
- **Worked examples** on real numbers, with the strategy said first, the arithmetic carried through with its
  ranges, and the meaning of the answer drawn out.
- **Figures** that teach, each with a caption that stands alone (Tufte, *The Visual Display of Quantitative
  Information*, 1983): drawn from the engine's own numbers, axes labelled with units, uncertainty shown as a band or
  a bar. Small multiples where a comparison is the point.
- **Interactive elements** where moving a parameter teaches more than a page: an applet on the engine's arithmetic,
  its ranges carried, or a preset to load in the sandbox.
- **Data beside theory**: the historical and modern measurements, each theory's prediction set beside them in
  standard uncertainties, and what the disagreement taught the people who found it.
- **Approximations as first-class objects**: each simplification derived from the general law, its error bounded,
  its domain stated; the older model kept as the limit of the newer.
- **Problems** at the chapter's end, graded: conceptual questions; derivations; estimates; and computational
  problems done in the sandbox or by script, each with what a correct answer must show.
- **Further reading**: the literature of the spec's Literature Map with lecture numbers, and the primary sources.

## Models to learn from

Read these for voice and craft: the Feynman Lectures on Physics (the physical argument first);
Crowell, *Light and Matter* (CC BY-SA, lightandmatter.com: history, self-checks, discussion questions); OpenStax,
*University Physics* (CC BY 4.0, openstax.org: worked examples in strategy, solution and significance); Sussman and
Wisdom, *Structure and Interpretation of Classical Mechanics* (MIT Press, open edition: code as mathematics);
Kleppner and Kolenkow, *An Introduction to Mechanics*; Taylor, *Classical Mechanics*; Arnold, *Mathematical Methods
of Classical Mechanics*; Trefethen, *Approximation Theory and Approximation Practice* (a book whose every figure is
computed as it is built, as ours are); Hairer, Lubich and Wanner, *Geometric Numerical Integration*. On writing
mathematics: Halmos, "How to Write Mathematics" (L'Enseignement Mathématique 16, 1970); Knuth, Larrabee and Roberts,
*Mathematical Writing* (MAA Notes 14, 1989); Higham, *Handbook of Writing for the Mathematical Sciences* (SIAM,
1998). The open texts can be read from this environment (OpenStax, Light and Matter, SICM); the Feynman Lectures'
site refuses automated reading.
