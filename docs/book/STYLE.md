# How the book is written

This sheet governs `docs/book/` as a self-contained graduate+ physics monograph (revised 2026-12-28). `docs/book/` is exempt from `tools/style.py`'s technical-doc regexes so prose keeps natural scholarly cadence, rhetorical momentum, and mathematical precision. The models come first: `docs/book/MODELS.md` (Arnold, Weinberg, Landau–Lifshitz, MTW, Griffiths, Shankar, Tao, Stein–Shakarchi, Nahin).

## 0. The graduate+ monograph standard (non-negotiable)

1. **Mathematical depth without freshman filler.** Build the genuine mathematical architecture from first principles—manifolds, Banach contraction proofs, Grönwall stability, symplectic 2-forms, convex analysis, Cauchy stress, tensor calculus, spectral theory—rather than spending pages on elementary algebra or single-variable Calc I steps. Every theorem cited in an argument is proved self-contained or explicitly referenced to its proof earlier in the book.
2. **Natural, authoritative scholarly prose.** Write like a master physicist addressing a sharp graduate student—varied sentence rhythm, physical sharpness, clear intellectual tension, and zero robotic parataxis. Never sacrifice clarity or voice to mechanical phrase-ban regexes.
3. **Zero synthetic simulation padding in main prose.** The text must stand as a timeless monograph even if no software existed. Never interrupt exposition with "The world `FOO_BAR` sets up..." summaries or 6-digit synthetic run readouts. Computational notes, world file paths, and numerical verification details live strictly inside collapsed `::: sim` blocks and the dedicated computational interludes.
4. **Honest scholarship.** Cite primary texts only when read and verified; never invent parameters to work around garbled OCR, and state systematic measurement uncertainties plainly.
5. **Substantive worked examples and graduate problems.** Every chapter includes non-trivial worked `::: example` derivations and graduate-level `::: problem` sets testing genuine mathematical and physical mastery, followed by a concise `## Notes and references` section.

---

The earlier diagnostic notes below remain for reference on specific faults already identified in Chapters 1 to 3.

The models come first. `docs/book/MODELS.md` names the books on this machine that the owner set as the reference for
voice, history, openings, mathematics on the page, worked examples, figures, citations and scope (2026-12-27), with
the passage to read for each kind of writing. Read the model passage before writing; where this sheet and the models
differ, the models win.

The sheet does not give rules to be applied sentence by sentence. A rule applied that way becomes a pattern, and a
pattern repeated through a chapter is what the owner called formulaic. It shows instead how good books do the things
ours did badly, with passages from them and from our own chapters, so that a writer learns the judgement and not a
template.

## 1. What the book is

A university physics book in which the concepts arrive in the order they arose, each from the problem the previous
stage left. It is not a history of physics. Weinberg states the danger in the first paragraph of his *Gravitation and
Cosmology*:

> The author of a book on physics can impose order on this confusion by organizing his material in either of two
> ways: by recapitulating its history, or by following his own best guess as to the ultimate logical structure of
> physical law. Both methods are valuable; the great thing is not to confuse physics with history, or history with
> physics. (Weinberg 1972, p. 3)

Our book takes the first way and keeps his warning. The history is the order of the argument, so it needs no
commentary: no sentence of the form "historically, ...", no narrated chronology between results. Inside a chapter the
physics is stated as physics, exactly, with the means of the period (section 4), and later chapters restate it in the
light of later frameworks where the argument needs the new light.

## 2. The voice, learned from the models

Read the model at the matching topic before writing a chapter. Their clarity is learned from; their text is never
copied. Local copies: `~/Desktop/Windows Desktop/PDFs/` (Physics, Calculus, Topology, Abstract and Linear Algebra)
and `~/Downloads/shankar_principles_of_quantum_mechanics.pdf`.

What each model teaches, with the passage to look at:

- Griffiths, for telling an experiment so that the reasoning is the story. On Thomson's electron:
  > By passing the beam through crossed electric and magnetic fields, and adjusting the field strength until the net
  > deflection was zero, Thomson was able to determine the velocity of the particles (about a tenth the speed of light)
  > as well as their charge-to-mass ratio. (Griffiths 1987, pp. 11–12)

  One sentence holds the apparatus, the procedure, the measured result with its size, and what was learned. Nothing
  announces that an experiment is coming. Griffiths is also honest about the limits of a claim in the same plain
  voice: "It is always a little artificial to pinpoint such things, but I'd say that elementary particle physics was
  born in 1897" (p. 11).
- Shankar, for preparing the mathematics before the physics needs it, and saying why in one sentence: "It is the aim
  of this chapter to equip you with the necessary mathematical machinery" (Shankar 1994, p. 1). He then defines a
  vector space by its axioms, but keeps the picture: "it does not hurt at all to think of these generalizations in
  terms of arrows and to use the intuition to prove theorems or at the very least anticipate them" (p. 2). The
  abstraction and the intuition travel together.
- Weinberg, for history and rigour in one text, every derivation complete, the reason for each step given.
- Longair (*Theoretical Concepts in Physics*), the closest model: theory developed through historical case studies,
  each case worked with the original numbers.
- Feynman, for the physical idea said plainly before the formalism, and for the sense that the reader is finding the
  result. Purcell and Kleppner–Kolenkow, for pacing and worked examples.
- Carroll and Arnold, for geometry as the way to see: a phase portrait, a level set, a frame drawn.
- Abbott, Tao and Axler, for how a proof is motivated, set out and finished: the claim stated, the idea of the proof
  in a sentence, then the steps, each one justified.

The voice that results is a professor who has taught the subject for decades: plain, exact, warm toward the reader,
honest about what is subtle. The reader is intelligent and does not yet know the matter. "You" is the reader doing
something or about to go wrong; "we" walks through a derivation.

## 3. The faults of the current chapters, and how good books avoid them

Each fault is shown in a passage from our Chapters 1 to 3 or Interlude A, then rewritten. The rewrite shows one
way; others are as good.

### 3.1 Density in the wrong place

The current Chapter 1 proves, in one paragraph, that λᵃ = λᵇ forces a = b (`src/01-numbers.md`, line 132):

> The last step used a fact worth proving, because the argument of {{ref:sec:analysis}} rests on it: if λ > 1 and
> λᵃ = λᵇ, then a = b. It follows from the way the power λᵏ grows with k. A *function* is a rule that gives, for each
> number of some set, one number: here the rule k ↦ λᵏ ... For a whole number k > 0, λᵏ is a product of k factors
> each larger than 1, and so larger than 1; for a fraction k = p/q with p and q positive whole numbers, λᵏ is the
> positive number whose q-th power is λᵖ, and λᵏ > 1 too, since λᵏ ≤ 1 would give $λ^p = (λ^k)^q$ ≤ 1, against the
> whole-number case; a negative power ...

Four things are packed into one paragraph: a definition of "function" introduced in the middle of a proof, three
cases run together with semicolons, a lemma about rising functions, and the conclusion. The reader cannot see the
structure. The same chapter, elsewhere, spends sentences on what a formula would say at a glance.

The test is the content's own shape. A qualitative idea is prose. A quantitative relation is an equation. A case
analysis is a set of cases. A proof is set off, with its claim first:

> Claim. If λ > 1, then λᵃ = λᵇ only when a = b.
>
> The idea: k ↦ λᵏ rises, and a rising function never takes a value twice.
>
> Proof (collapsed). That λᵏ > 1 for every k > 0:
> - k a whole number: λᵏ is a product of k factors larger than 1;
> - k = p/q: if λᵏ ≤ 1, then λᵖ = (λᵏ)^q ≤ 1, against the whole-number case.
>
> Then for s < t, λᵗ = λˢ λ^{t−s} > λˢ, since λ^{t−s} > 1 and λˢ > 0.

"Function" is defined earlier, where the book first needs it, with an example.

### 3.2 Terms switched, and terms used before they are defined

Chapter 1 calls one object a "range", an "interval", and "v ± r with radius r" within a few paragraphs (lines 208 to
244), and Interlude A uses "ulp", "binade" and "the last kept place" before the reader has met them together. A
reader who meets a new word assumes a new thing.

Good books fix the word at the definition and keep it. Shankar defines a linear vector space once, by its axioms, and
every later use means exactly that. Our book does the same: one term per concept, defined where first needed, with
an example on numbers (`notation.md` keeps the list for the editor). When two descriptions of one object are both
useful, the second is introduced as a description of the first ("the interval [l, u], which we also write as its
midpoint and radius, v ± r with v = (l + u)/2 and r = (u − l)/2"), once.

### 3.3 Lists described in sentences

Interlude A, line 67:

> An addition of two binary64 numbers proceeds in four moves. The operand with the smaller exponent has its
> significand shifted right until the exponents match; the significands are added exactly; the sum is shifted to
> bring its leading 1 to the front, adjusting the exponent; and the result is rounded to p bits.

The content is a sequence of four steps, so it is shown as one:

> A machine adds two binary64 numbers in four steps:
> 1. shift the significand of the operand with the smaller exponent right until the exponents match;
> 2. add the significands exactly;
> 3. shift the sum until its leading 1 is in front, adjusting the exponent;
> 4. round to 53 bits.

The same holds for a set of cases, the parts of an apparatus, the assumptions of a model and the data of a table.
Prose is for argument: the "because" and "so" between the items.

### 3.4 Leaked `$`

Chapter 1 writes "|$e_a$ + $e_b$| ≤ |$e_a$| + |$e_b$|", and the page shows the dollar signs. The book's equations are
written in Unicode with the notation of `tools/book_math.py` (subscripts as e_a, powers as λ^{t−s}), and TeX delimiters do
not appear. `python tools/build_book.py` fails on a leaked `$` or a broken equation (section 8).

### 3.5 Too little working, worst where the numbers are long

Interlude A, line 67 again:

> The step 10 μm is 1.31 × 2⁻¹⁷ m, so its leading bit stands at the place 2⁻¹⁷; aligned to the exponent of 1 au,
> whose last kept place is 2⁻¹⁵, every one of its bits lies past the last place the sum may keep ...

Where 2⁻¹⁵ comes from is not shown. Every computation is worked in full, each step on its own line, with the reason:

> 1 au = 1.495 978 707 × 10¹¹ m.
> 2³⁷ = 1.374 × 10¹¹ and 2³⁸ = 2.749 × 10¹¹, so 2³⁷ ≤ 1 au < 2³⁸ and the exponent is e = 37.
> The spacing of binary64 numbers there is ulp = 2^{e−52} = 2⁻¹⁵ m = 30.5 μm.
> Rounding to the nearer number moves a result by at most half of that, 15.3 μm.
> The step, 10 μm, is less than 15.3 μm: added to 1 au, it rounds away.

A long working goes in a collapsed block, but it is there, complete. A table replaces the lines when the computation
repeats with different numbers.

### 3.6 Chapters as mini-essays joined by a device

The old style sheet asked every chapter to open on its problem "and why it matters to the whole", and to close on
"what it has established and the problem it leaves for the next"; the old outline asked "the six threads" to be
"present in every chapter". Written to those rules, each section restarted with its own opening and ended on a
moral, and the threads appeared as visits.

A good chapter is one argument. Each section starts from what the last one left unresolved, and the reader sees why
the next step is taken because the last step made it necessary. Some chapters are built around one experiment,
others around a derivation or a failure; their shapes differ because their arguments do. A chapter ends when its
argument ends.

### 3.7 Staged framing and narrated method

Chapter 2 opens its second paragraph with:

> This chapter reads the folio, and to read it builds what the folio's numbers demand: speed over a stretch of time,
> then speed at an instant, then the rate at which speed itself changes, then the passage back from a rate to the
> motion it produces.

It announces what the chapter will do and does none of it, describes a list in a sentence, and gives Galileo tools he did not
have. Chapter 1 has "a fact worth proving, because the argument of ... rests on it", Chapter 3 "it is worth knowing
for its own sake". Each sentence talks about the text.

Griffiths' Thomson sentence does the thing at once. The folio can be read the same way:

> Folio 107v gives eight distances, one for each of eight equal times: 33, 130, 298, 526, 824, 1192, 1620 and 2104
> punti. Divide each by the first. The quotients, 1, 3.9, 9.0, 15.9, 25.0, 36.1, 49.1 and 63.8, lie close to 1, 4,
> 9, 16, 25, 36, 49, 64, the squares of the times.

The motivation for a step, where the reader needs it, is a sentence of its own about the physics ("The quotients
leave a question: how close is close?"). A sentence about the book has no place there.

### 3.8 Themes inserted like items on a checklist

Momentum, energy, symmetry and the rest are repainted where the argument reaches them (`OUTLINE.md`, the table of
threads, which is for the editor). A repainting is part of the argument of its chapter: Lagrange's p = ∂L/∂q̇ appears
because the double pendulum needs it, and the reader is then shown that Newton's mv is the case of one Cartesian
coordinate. It never arrives as a paragraph that visits the theme because the theme is due.

## 4. The means of the period

Each result is derived with the mathematics its discoverer had:

- Galileo works with ratios and Euclidean proportion;
- Newton with the first and last ratios of the Principia;
- the calculus enters with Leibniz, the Bernoullis and Euler (Chapter 11), and every later chapter uses it.

Modern notation is allowed as a faithful transcription, shown beside the original through the page's toggle between
the historical and the modern form. The original is displayed as its author wrote it (Kepler's proportion, Newton's
proposition, Maxwell's (P, Q, R)), then mapped term by term to the modern form: what carries over, what was
reinterpreted, what the modern form adds. `notation.md` gives the original forms.

The mathematics arrives historically too, with full proofs, each collapsible when long: proportion, coordinates,
limits, the calculus, the calculus of variations, Fourier series, probability, complex analysis, quaternions and
vectors, matrices, groups, tensors, Hilbert space, distributions, fibre bundles (`OUTLINE.md` lists where each
enters). A proof is motivated before it starts and finished when it ends, as Abbott and Tao set theirs out.

## 5. Mathematics on the page

- An equation is part of its sentence and punctuated as such. A displayed equation that is referred to later is
  numbered by chapter; one that is not is not numbered.
- Every symbol is defined where it first appears, in words, with its unit.
- A computed number carries its range as the engine gives it; a measured number its standard uncertainty and its
  source (`docs/guides/data.md`). A comparison of a prediction with a measurement is stated in combined standard
  uncertainties: within 3σ they agree, beyond 5σ they disagree.
- An approximation is a result in its own right: derived from the general law, its error bounded, its domain stated.
- Vectors are written as vectors once the book has them (`notation.md`, conventions).

### 5a. Type on the page (owner, 2026-12-27)

Each typographic device has one job, the same in every chapter:

- Italic: a variable or a symbol (the math setting does it); a technical term in the sentence that defines it, and
  only there; the title of a book or a journal.
- Bold: a vector, in mathematics. Never bold in prose.
- Quotation marks: words quoted from a source, and a word mentioned as a word.
- No emphasis for effect, no bold lead-ins, no italic for stress.

A convention is never announced in the text. No sentence of the kind "from now on we write vectors in bold" or "every
chapter uses these consistently". The reader sees the convention by its use. The same holds for any change to the
book: the change shows in the writing, and the text never mentions it.

### 5b. An opening the reader can follow

The first paragraph of a chapter (and of the book) describes before it concludes. Give the object, the scene or the
measurement in plain sentences, one fact to a sentence. Use a notation the reader cannot yet read ("1 24 51 10")
only as something seen, and say at once in one plain sentence what it will turn out to be. A result that needs an
argument (such as "no ratio of whole numbers is exactly √2") comes where its argument is, not in the opening.

### 5c. Framings the owner has struck

Each of these was found in the book and struck by the owner (2026-12-27 and 28). Write the plain description the model
books write instead.

- A sentence that opens with "Each" or "Every" and states a general verdict before the reader has the cases: "Each is
  a statement of symmetry: …", "Every square root in the computation is replaced by …", "Each doubling uses one
  theorem …". Say who does what to which object: "Archimedes doubles the number of sides with one theorem of Euclid".
- A clause that repeats the sentence it belongs to: "The scribes counted in sixties, … and once the numbers are read
  that way they make sense."
- A trailing appositive that names a pattern or a moral: "…, the pattern of Eudoxus' definition and of Archimedes'
  polygons"; a closing line that generalises a section into a lesson: "Every measurement in this book has a limit of
  that kind."
- A dangling opening phrase: "Written in our digits the numbers look meaningless."
- Lists of three or pairs set up for rhythm ("A in B", "X and Y", "A, B and X, not D"), a colon that announces a
  verdict, and any sentence that tells the reader what a passage means instead of letting it show.

## 6. Figures

The book is not a print book. Geometry carries the physics, and every concept gets its picture: a frame drawn when
the frame changes, phase space, configuration space, level sets of the Lagrangian, Hamiltonian flow, Minkowski
diagrams, curvature, holonomy, the Bloch sphere, renormalization-group flow.

The owner's standard (2026-12-25): every figure is computed from geometry or from a run, drawn as SVG or as an applet
on the engine's arithmetic, plain and exact like a figure in a good journal or in Feynman, Purcell or Arnold.

- No bitmap images and no stock pictures. A historical apparatus is redrawn from its source's dimensions, as a line
  drawing.
- No decoration: no glows, gradients, drop shadows, decorative icons or colour used for mood. Colour distinguishes
  quantities and nothing else; dark lines on white.
- No generic diagrams. A figure shows this system with these numbers: the axes labelled with quantities and units,
  the data with their uncertainty drawn as bars or bands.
- An applet is used where moving a parameter teaches more than a page: a slider over a parameter, a dragged initial
  condition, a frame boosted live. Its caption says what to try and what to look for.
- A caption is a full sentence that says what the reader should see.
- Every figure is checked by reading a screenshot of it before it lands.

## 7. The computing thread and the simulation blocks

The computing interludes run beside the physics (`OUTLINE.md`, the ten marked [C]), each placed where the chapter
before it has made the computation needed: numbers in a machine, outward rounding, each integrator and why it suits
its problem, contact solving, fields on grids, ensembles and Markov chains, and the compiler from an action to native
code. They meet the same standard as the chapters: each fact once, worked examples with every step, figures.

A passage that the engine implements keeps a collapsed "In the simulation" block (`::: sim` … `:::`): the function,
the assumptions it checks, the preset that shows it, and the numbers a run gives. The main text never narrates the
project; a reader who never opens a block reads a complete physics book. Each chapter lists the presets and
historical apparatus its arguments call for, and a chapter is finished when they run.

## 8. Evidence, citations and the editor's pass

- Every quotation, date, datum and attribution rests on a source read in the original or a known-accurate
  translation, recorded in the chapter's dossier (`docs/book/dossiers/`) and in `papers.json`. A citation reaches its
  source in one click.
- A historical experiment is told in full before its modern form: the question, the apparatus drawn with its
  dimensions, the procedure, the numbers as recorded, the reduction, the uncertainty, and what limited it.
- A contested matter is presented as contested, with the positions and their sources. A story the sources do not
  support (the tower of Pisa, the apple) is told as the story it is.
- Notes follow Chicago's shortened form, made by the build from the citation key.

Consistency of terms and notation is the editor's job, done quietly in review against `notation.md`; it never shapes
the prose. The build checks the mechanics: `python tools/build_book.py` fails on a leaked `$`, on TeX left in the
text, and on an equation whose brackets do not balance.

## Sources quoted

- Weinberg, Steven. *Gravitation and Cosmology: Principles and Applications of the General Theory of Relativity*.
  New York: Wiley, 1972. Chapter 1, p. 3.
- Griffiths, David. *Introduction to Elementary Particles*. New York: Wiley, 1987. Section 1.1, pp. 11–12.
- Shankar, R. *Principles of Quantum Mechanics*. 2nd ed. New York: Plenum, 1994. Chapter 1, pp. 1–2.
