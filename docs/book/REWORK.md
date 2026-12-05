# The book's rework after the owner's notes of 2026-10-07

The owner read the book and asked for a physics book (`docs/project/plans/owner_notes_2026-10-07.md`, sections "The book" and
"The guide"; the rules are in `docs/book/STYLE.md`, Voice, and `docs/guides/project-style.md`, no staged framing). This file is the
plan the book's session (session_014Z4Ea87WCGPedjh4JR8MVP) works from. Each step is one task under the ladder
(`.claude/skills/delegation/SKILL.md`), reviewed by a `reviewer` before `main`; a step that builds on another merges
after it.

## Order

1. The `::: sim` block in the build (rung 2, `worker-high`; build code; done on `wip/book-sim-block`). The fence
   `::: sim` … `:::` (the notes write it `{{sim:…}}`; the fence is the one form, documented in `docs/book/README.md`,
   "In the simulation") renders as a closed `<details class="sim">` titled "In the simulation", holding the module and
   function, the assumption ids, the preset and the run's numbers; `{{eval:…}}` works inside it; `book.css` styles it
   and opens it for print; the contents and the glossary's "defined in" ignore it (a heading or a `{{define:}}` in
   one stops the build; `{{index:}}` is allowed); `tests/test_book.py` checks that it renders closed and that no
   main-text paragraph of a reworked document names "the engine", "the tier", "the code" or "the simulation's
   code". Everything below waits for this.

   The list of reworked documents is `docs/book/reworked.txt`: one source per line, `ch03-…` or
   `appendix-a-the-engines-arithmetic` (the file's name in `docs/book/src/`, without `.md`), `#` for a comment. The
   builder of a rework adds its document's line in the same commit that finishes the rework, and
   `tests/test_book.py::test_a_reworked_document_names_the_project_only_in_simulation_blocks` then holds it. The test
   reads every paragraph, heading, list item, table cell, example, problem, caption and written note outside
   `::: sim` blocks, code, sessions and quotations (`>`), with `code` spans and words in quotation marks left out,
   and fails on a match of `the engine`, `the tier(s)`, `the code(s)` or `the simulation's code`, in any case and
   across a line break. A line naming a source that
   does not exist fails too.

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
5. The guide (`docs/lab/guide/pages/`) as the companion the "In the simulation" blocks point to (rung 2 per page, after
   the chapter it serves): granular, code-level, keeping the physics, mathematics and history context each page needs.
6. New chapters are written in the new form from the start (Chapter 22 and Chapter 19's look-back passages, in
   progress on `wip/book-ch22` and `wip/book-ch19-b`, are brought to it before review; Chapter 17's AURORA rewrite on
   `wip/saved/book-ch17-aurora` likewise).

7. Work and energy reworked (the owner's note 6), inside the step-3 tasks for Chapters 4 to 7 and 9, one rung-3 task
   per chapter: the general law first and its instances after, or the history first and its organised account after,
   each chapter saying which it follows. Chapter 5 carries work as the line integral ∫ F · dr along a path (a curved
   path; a force at an angle to the motion); the work–energy theorem derived from Newton's second law for any force;
   conservative forces by path independence, shown equivalent to F = −∇U and, in a simply connected region, to zero
   curl; U defined from that work, so that K + U conserved is a theorem with stated conditions; non-conservative
   forces (friction, drag) and where their work goes. Weight is one instance among springs, gravitation between
   bodies and the electric force, with Chapter 9's fields and potentials as the general frame (Chapter 5 states what
   it needs of them; Chapter 9 gives the whole). The history of momentum and of vis viva across Chapters 4 to 6:
   Descartes's quantity of motion, Huygens, Wallis and Wren (1668), Newton, Leibniz's vis viva and the controversy,
   's Gravesande's and du Châtelet's experiments, Coriolis's "travail" (1829), Helmholtz (1847), each in its own form
   mapped to the modern one. The presets that go past weight are the wave 2 session's (its lessons row); the chapters
   link them as they land.
8. The calculus with rigour (the owner's note 8), in the chapters where each idea is first used, since a new
   interlude would reletter Interludes B to E and every label in them: Chapter 2 the derivative as a
   limit, the definite integral as a limit of sums, the antiderivative, the fundamental theorem joining them, and
   each passage between definite and indefinite said where the text makes it; Chapter 3 vectors inside derivatives
   and integrals (componentwise in a fixed basis; a moving basis differentiated, which the curvilinear sections need);
   Chapter 5 the chain rule dv/dt = v dv/dx and the change of variable it licenses, and the line integral
   parameterised and worked along two paths with numbers. Each inside that chapter's step-3 task.
9. Graphics, design and layout (the owner's note 9), run beside the rework because it touches other files
   (`docs/book/book.css`, the page templates in `tools/build_book.py`, `tools/book_figures/_draw.py`,
   `docs/book/applets/kit.js`): every page rendered in Chromium at desktop (1280 px) and phone (390 px) widths, each
   figure, table, display equation and applet checked; the layout defects listed with screenshots, then fixed in
   tasks of the brief's size (rung 2 for CSS and templates; a figure redrawn inside its chapter's task, or at rung 2
   where only the drawing changes). A chapter's own figures are improved in its step-3 task.
10. The book reads as a book; the guide is the implementation-level companion (notes 10 and 11): once Chapter 3
    introduces vectors, every later document uses the vector terms of `docs/book/STYLE.md` consistently (position,
    displacement, velocity as vectors; components named as components; the norm as the length); a rung-1 pass per
    Part checks the terms after its rework merges.

11. The nature of interactions in both views, side by side (the owner's later note), inside the Chapter 4 to 7 and 9
    rework tasks: force as the cause of change of motion with the usual derivations; and, for conservative forces,
    F = −∇U, the force along the steepest descent of the potential energy at the body's place, with the
    equivalences proved (path independence, F = −∇U, zero curl in a simply connected region), a pair potential
    U(|r₁ − r₂|) giving the third law, and momentum and angular momentum conserved from translation and rotation
    symmetry, as the bridge to Lagrange, Hamilton and Noether (Parts VI). Stated plainly: a body under −∇U obeys
    m d²x/dt² = −∇U, second order, and rolls through the bottom of a bowl; gradient descent, dx/dt = −∇U, is first
    order, the overdamped limit under Stokes drag, close to Aristotle's physics. The limits of the potential view:
    friction and drag, the magnetic force's velocity-dependent generalised potential, time-dependent potentials,
    fields that carry energy (spec A5). History: Newton 1687, Lagrange 1773–77, Laplace 1782, Green 1828, Gauss 1840,
    Hamilton 1834–35, Noether 1918, each traced. Chapter 9 carries the equivalences in full; Chapters 4 to 6 set the
    two views side by side where each first appears.
12. Snapshots of the simulation in the book (the owner's later note): `{{snapshot:PRESET@t|caption}}`, built by a
    script (rung 2, `worker-high`, beside the sim block's build code) that loads the preset, runs it to time t,
    renders the sandbox headless (`QT_QPA_PLATFORM=offscreen`, the path `tools/screenshot.py sandbox` already takes)
    and stores the PNG under `docs/book/snapshots/`; the book's build only reads the stored file and the run's
    numbers (so `tools/build_book.py` needs no Qt), checks that each snapshot file exists and is newer than its
    preset's module, and captions it with the preset, the time and the run's numbers. Chapters choose their
    moments in their rework tasks (a ball at the top of its arc with its vectors; the Euler orbit after one turn
    beside the true one).
13. Every historical example shown by a preset of that example exactly: the coordinating session's audit
    (`docs/project/plans/archive/historical_presets.md`) names the presets; each chapter's rework cites them in its sim blocks, and
    the book's session reports to the coordinating session each example the audit misses.

14. Self-contained, every experiment in full (the owner's notes of 2026-10-08, items 1 and 2), in every chapter's
    rework task: the physics wholly in the book (mathematics may be cited, physics may not); each historical result
    told in full before its modern form: the question; the setup and apparatus drawn with dimensions; the procedure;
    the numbers as recorded, in a table from the source; the reduction from the numbers to the result; the result
    with its uncertainty as the author gave it and as we would give it; what was wrong or limited it; then the modern
    form mapped term by term.
15. No quantity without how it was found (item 3): each constant and datum the book uses (the distance to the Moon,
    g, G, the astronomical unit, c, e, the planets' masses, Avogadro's number) told with its measurements in
    sequence, each with its numbers and uncertainty, in the chapter where the quantity first matters (the Moon's
    distance from Aristarchus and Hipparchus through Ptolemy's parallax to radar and lunar laser ranging in Chapter
    7; c in Chapters 19 and 20; e in Chapter 17; G in Chapter 7; the AU in Chapters 7 and 8; Avogadro's number in
    Chapters 21 and 22); a later chapter refers back to the account, it does not repeat it.
16. Every leap of perspective worked out at length where it arises (item 4): the kinds of mass in Chapter 4 (inertial;
    gravitational; why a spring has no mass of its own while charge is the electric analogue of gravitational mass,
    with no equivalence to inertia; the equivalence measured, Newton's pendulums, Bessel, Eötvös, MICROSCOPE, and
    taken as a principle); force against the gradient of a potential (step 11); forces against fields (Chapters 9
    and 17); conservation from the force laws against force laws from conservation (Chapters 5, 6 and 16); absolute
    against relative motion (Chapters 3, 4 and 23); instantaneous action against fields (Chapter 19); determinism
    against statistics (Chapters 21 and 22).
17. References in one click (item 5): a build task (rung 2) in `tools/build_book.py`, removing the two-step path from a
    citation through the bibliography's list to the source's link; a citation's note links the source's own URL or
    DOI, and the bibliography entry keeps it too; tested in `tests/test_book.py`. Runs beside the rework; it touches
    the build only.
18. More oomph (item 6): every apparatus drawn (inside each chapter task, with the dimensions the source gives);
    snapshots of the simulation (step 12); worked numbers; the people and the stakes told.

Merges go into `main` in tier order (the owner's notes of 2026-10-08): a book branch tied to a tier waits for every
passed branch of an earlier tier that is ready (Chapter 2 before Chapter 3 before Chapter 4 …; the build tasks first).

Every task's brief follows `.claude/skills/delegation/SKILL.md`, "The brief: a finish line for every agent": the goal
as checkable deliverables, done-when, a budget of about 8 commits or 90 minutes, out of scope, and the
stop-and-report conditions. A chapter whose rework is larger than one budget is split into successive tasks resumed in
the same agent.

## Checks every reworked document passes

The style sheet in full, with the new Voice rules; `tools/style.py scan` 0 hits (it now scans for staged framing);
the main text free of the project's narration; every quotation, date and figure resting on a source in the dossier;
derivations correct; the calculus explicit where used (limits, definite and indefinite integrals told apart);
forward references few, each naming the chapter that carries a result this one uses; vector terms consistent with
the vector model; figures and applets built by the build and looked at at desktop and phone widths;
`tests/test_book.py` and `tests/test_style.py`.
