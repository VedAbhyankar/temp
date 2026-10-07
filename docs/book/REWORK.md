# The book's rework after the owner's notes of 2026-10-07

The owner read the book and asked for a physics book (`docs/plans/owner_notes_2026-10-07.md`, sections "The book" and
"The guide"; the rules are in `docs/book/STYLE.md`, Voice, and `docs/STYLE.md`, no staged framing). This file is the
plan the book's session (session_014Z4Ea87WCGPedjh4JR8MVP) works from. Each step is one task under the ladder
(`.claude/skills/delegation/SKILL.md`), reviewed by a `reviewer` before `main`; a step that builds on another merges
after it.

## Order

1. The `{{sim:...}}` block in the build (rung 2, `worker-high`; build code). `tools/build_book.py` and
   `tools/book_markdown.py` render `::: sim` … `:::` (or `{{sim:…}}` as the notes name it; one form, documented in
   `docs/book/README.md`) as a closed `<details>` titled "In the simulation", holding the module and function, the
   assumption ids, the preset and the run's numbers; `{{eval:…}}` works inside it; `book.css` styles it; the list of
   figures, the indexes and the contents ignore it; `tests/test_book.py` checks that it renders closed and that no
   main-text paragraph of a reworked document names "the engine", "the tier" or "the code" (a list of reworked
   documents the test reads, so the check grows as chapters are reworked). Everything below waits for this.
2. Chapter 1 and Interlude A rebuilt (rung 3, `builder`, one task each, run side by side), to the notes' list: the
   number line with a range drawn; fractions and spacings as ticks; a logarithmic scale drawn and read; the ruler
   whose ticks halve; one number carried through exact real, written decimal, binary64 float (its bits) and quantity
   before any is used; ulp and fl(x) each introduced on a number; why IEEE 754 binary64 (widths, round to nearest
   ties to even, subnormals, reproducibility), with a worked example; where scalars sit when they multiply vectors;
   the history of ranges and the reals (Eudoxus and Archimedes's bounds, Dedekind's cuts, Cantor's and Weierstrass's
   nested intervals; Dirichlet's actual part, if any, said exactly) and interval arithmetic (Sunaga 1958, Moore 1966).
   The applet of intervals growing through a computation step by step is its own task (rung 2, `worker-high`).
3. Chapters 2 to 11, 17 and 19, Interludes B and E, Appendices A to C reworked (rung 3, one per document, three to
   five at a time, Part by Part): the project's narration moved into "In the simulation" blocks; the freed space
   given to history, physics and mathematics with worked numerical examples; each historical statement shown in its
   own words and geometry beside the modern equation, mapped term by term (Kepler, Galileo, Huygens, Newton and the
   rest); every method and algorithmic choice justified with a worked example; every change of representation said
   in words and drawn.
4. Chapter 3 enriched on vectors (inside step 3's Chapter 3 task, at rung 3): why position and velocity are vectors
   (an origin; a displacement needs none); Newtonian addition of velocities and its failure in relativity (a forward
   pointer to Part IX); the kinematic equations in vector form mapped from their components; 1D, 2D and 3D; the x-t
   graph against the x-y path and its hidden time parameter; frames drawn, in 3D where perspective helps; the
   Euclidean norm from Pythagoras and rotation invariance, and what the Manhattan and max norms do (the wacky world).
4b. Circular and curvilinear motion (the owner's note 5), as sections of Chapter 3 after the vectors and before
   Part II's forces: the general acceleration a = (dv/dt) T + (v²/ρ) N with the tangent, the normal and the radius of
   curvature; the polar components; uniform circular motion as the special case; Huygens's v²/r (De vi centrifuga,
   written 1659, published 1703) and his evolutes (Horologium oscillatorium, 1673) shown in his own form and mapped
   term by term to the modern one. Sections of Chapter 3 and not a chapter of their own: a new chapter would renumber
   Chapters 4 to 24 with every figure, equation and cross-reference label in the written chapters, for no gain in the
   argument, since Part I is the kinematics and Chapter 3 is its chapter of space. Written from the Tier 1 lesson once
   `wip/tier1-curvilinear` lands (the coordinating session tells the book's session), inside the Chapter 3 rework task
   or as its own rung-3 task if Chapter 3's rework has merged by then.
5. The guide (`docs/guide/pages/`) as the companion the "In the simulation" blocks point to (rung 2 per page, after
   the chapter it serves): granular, code-level, keeping the physics, mathematics and history context each page needs.
6. New chapters are written in the new form from the start (Chapter 22 and Chapter 19's look-back passages, in
   progress on `wip/book-ch22` and `wip/book-ch19-b`, are brought to it before review; Chapter 17's AURORA rewrite on
   `wip/saved/book-ch17-aurora` likewise).

## Checks every reworked document passes

The style sheet in full, with the new Voice rules; `tools/style.py scan` 0 hits (it now scans for staged framing);
the main text free of the project's narration; every quotation, date and figure resting on a source in the dossier;
derivations correct; figures and applets built by the build; `tests/test_book.py` and `tests/test_style.py`.
