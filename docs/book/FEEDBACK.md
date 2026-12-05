# The book's ledger of feedback

Every fix, complaint, comment and rule the owner has given on the book, gathered from every note and from the
documents of the sessions that wrote it (owner item 113, `docs/project/plans/owner_notes_2026-10-11.md`;
`docs/project/plans/archive/consolidation.md`, section 3). Each entry gives its source, what it asks, and its state in the text on
`main` at `aea1e7dd` (2026-10-17): met, partly, or unmet, with a place that shows the state. The chapters are
rewritten against this ledger, Chapter 1 first; a rewrite updates the state of each entry it meets, in the commit
that meets it.

Read this file with `docs/book/STYLE.md` (the style sheet), `docs/book/OUTLINE.md` (the architecture),
`docs/book/README.md` (the build's directives) and `docs/book/SPEC.md` on `wip/book-spec` (9d9099b9, unmerged), the
book session's restructuring of the notes up to item 61 into checkable rules B1.1 to B8.3. The ledger takes every
SPEC rule in, cites it, and adds what came after it: items 72 to 113, the relay of the sweep, the owner's judgement
of 2026-10-16 and the faults counted on the present text.

## Sources and their keys

| Key | Source |
| --- | --- |
| 07.k | `docs/project/plans/owner_notes_2026-10-07.md`, "The book", item k (1 to 5) |
| 07w.k | the same file, "Later the same day", item k (6 to 11) |
| 07i.k | the same file, "The nature of interactions", item k (1 to 5) |
| 07h.k | the same file, "Every historical example a preset", item k (1, 2) |
| 07g | the same file, "The guide" |
| 07m | the same file, "Measurement" (the profile for Appendix A) |
| 08s.k | `docs/project/plans/owner_notes_2026-10-08.md`, "The book: self-contained", item k (1 to 6) |
| 08.k | the same file, the numbered series, item k (1 to 24) |
| 09.k | `docs/project/plans/owner_notes_2026-10-09.md`, item k (25 to 57) |
| 11.k | `docs/project/plans/owner_notes_2026-10-11.md`, item k (58 to 113) |
| CL | `CLAUDE.md`, "The owner's standing directives", the book's lines |
| ST | `docs/guides/project-style.md` |
| BS | `docs/book/STYLE.md`, by section |
| OL | `docs/book/OUTLINE.md` |
| RW.k | `docs/book/REWORK.md`, step k |
| RM | `docs/book/README.md` |
| LA | `docs/book/LAYOUT_AUDIT.md`, by section or row |
| SP | `docs/book/SPEC.md` on `wip/book-spec`, by rule |
| REL | `docs/project/plans/book_relay.md`, by date and row |
| DC | `docs/project/plans/discrete_to_continuous.md`, section 4 |
| HR | `docs/project/plans/history_roadtree.md` |
| CO | `docs/project/plans/archive/consolidation.md`, section 3 (the owner's judgement of 2026-10-16) |
| RV | the review record in `.claude/skills/delegation/SKILL.md`, by date and task |
| HO | `HANDOVER.md`, the book's rows |

## 1. Structure and argument

| Id | Source | What it asks | State | Where |
| --- | --- | --- | --- | --- |
| S1 | CO; 11.111; 11.113 | A chapter is one argument that runs from its opening question to its answer; each section takes up what the last left open. The owner's words of 2026-10-16: "a disjointed set of technical explanations grouped under a farce of a chapter" | unmet | Chapter 1: ten sections set side by side (the number line, base two, four forms, binary64, the reals, interval arithmetic, scalars, dimensions, measured numbers, dependency), joined by no question; Section 1.6 on the reals answers nothing the chapter has asked |
| S2 | 09.49; SP B2.19; SP B6.14 | Each idea built on what came before it, with the link that joins them; each concept gets motivation, definition, derivation or measurement, and a worked number before the next | unmet | Chapter 14, Section 14.1: superposition, wavenumber, dispersion, phase and group speed in two paragraphs; Chapter 19, Section 19.2 |
| S3 | 09.33; SP B2.2 | Every section motivated in place: the problem first, then its history, then its mathematics | partly | Chapter 1, Section 1.3 "Base two" opens on "A computer counts in base two", a fact with no problem behind it |
| S4 | BS Structure; SP B2.1 | The opening: an experiment, measurement, problem or failure the record shows, posed so the reader wants the answer, then the order the chapter follows | partly | Chapter 1 opens on the Patriot (met); its third paragraph lists the sections in turn, which is padding (SP B6.13) |
| S5 | 11.59; SP B1.5; SP B2.16; SP B6.13 | No per-chapter template: no thread paragraph, no "what we gain", no closing formula repeated chapter by chapter | unmet | "What … establishes" closes Chapters 1 to 6, 10, 11, 13, 14, 17, 19, 22 and Interlude A; "Three threads of the book run through it" (Chapter 13, ¶2); "Four threads of the book meet here" (Chapter 22, ¶3) |
| S6 | 11.59; OL; DC | The six threads (what we can know; invariance and conservation; action at a distance; integration; history; discrete to continuous) are the book's unity, taken up where the argument reaches them | partly | Thread 6 (discrete to continuous) is absent from Chapter 1's real line and float, where OUTLINE places its first passage |
| S7 | 07w.7; 09.50; SP B2.15 | Few forward references: a chapter complete in itself; a result used before its chapter is moved earlier or derived where used; a pointer ahead once, by chapter, where the argument does not rest on it | partly | Chapter 1, Example 1.2 rests on t = √(2h/g), "derived in Chapter 2"; Chapter 3, Section 3.6 points to Chapter 7 and Part VI |
| S8 | 09.53; SP B2.20 | Chapters divided where the logic divides; a topic may take several chapters; the count follows | unmet | Chapter 10 (rotation) holds the plane and three dimensions in one chapter |
| S9 | 09.55; SP B1.16; SP B2.21 | The book alone is clear; tests, presets and exercises add and replace nothing; exercises at the end test what the chapter taught | partly | Every chapter carries problems of the four kinds; Chapter 1's problem "dirichlet" tests a detail, the arithmetic of ranges goes untested past one problem |
| S10 | 11.61; 11.60; HR; SP B1.13 to B1.15 | The book becomes the history of physics told as a university physics book, from its reliable beginning (Mesopotamian astronomy) to the present, along the road-tree's nodes | unmet | The book begins at Galileo (`book.md`); OUTLINE is still the tiers' order; the restructured OUTLINE waits on the road-tree's skeleton (HO) |
| S11 | 11.60; SP B1.14 | Worldwide, the less-cited contributions (India, China, the Islamic world) on the same footing | unmet | No chapter names Āryabhaṭa, the Kerala school, the Mohists, al-Bīrūnī or Ibn al-Haytham's optics |
| S12 | 11.63; 11.67; 08.4 | The direction is ever more advanced physics: relativity, quantum mechanics, fields, cosmology | unmet | Chapters 23 and 24 (relativity) and Parts X to XII are unwritten (OL; decisions 2026-10-12) |
| S13 | 08.2; 09.27; SP B1.11 | Many scenarios, each adding something; partial solutions as complete scenarios; no redundant case | partly | Chapter 7's capture into orbit (08.3) is absent |
| S14 | 08.6; SP B1.10 | The same scenario under two regimes side by side (Newton and Einstein, classical and quantum, rigid and elastic, instant and retarded) | partly | Chapter 19 looks back on every force at finite speed; no Newton-against-Einstein pair is drawn |
| S15 | CL; SP B1.9 | Alternate universes: each law bent on a Scene switch, run and explained, to show why our laws are what they are | partly | Chapter 3's taxicab space (met); Chapter 1 has no bent world (a format with chopping, a world with no subnormals) |
| S16 | CL; SP B1.8 | Every idealization named with its limit at first use (rigid body, instant action, point mass, continuum) | partly | Chapter 11 names the rigid body as the infinite speed of sound; Chapter 1 uses no idealization |
| S17 | 08s.4; 07i.1 to 07i.5; SP B2.7 | Each leap of perspective worked at length where it arises: the kinds of mass; force and potential; forces and fields; conservation from laws and laws from conservation; absolute and relative motion; determinism and statistics | partly | Chapter 4 tells Newton's pendulums, Eötvös and MICROSCOPE (met in part); no chapter sets m ẍ = −∇U beside gradient descent ("overdamped" appears nowhere) |
| S18 | 07w.6; RW.7 | Work and energy general then specific: work as ∫ F · dr, the work–energy theorem for any force, conservative forces by path independence, U from work, the history of vis viva; each chapter says its order | partly | "line integral" appears nowhere in the book; vis viva in Chapter 5 only |
| S19 | 07.5; RW.4b | Circular and curvilinear motion after vectors: a = (dv/dt) T + (v²/ρ) N, polar components, Huygens's v²/r and evolutes | unmet | Chapter 3 holds no tangent, normal, radius of curvature or evolute |
| S20 | 07.4; RW.4 | Chapter 3 richer on vectors: why position and velocity are vectors, an origin, Newtonian addition and its failure, 1D to 3D, frames drawn, the Euclidean norm from Pythagoras and rotation | partly | Section 3.1 "Why a position is a vector" (met); x-t graph against x-y path absent |
| S21 | 09.36; SP section 7 | Chapter 10 much expanded: diagrams of every vector operation and change of axes, the moments as one family, every equation with its steps | unmet | Chapter 10 has five figures |
| S22 | 08.3 | Capture into orbit made exact: no two-body capture; a third body or dissipation; tidal circularization | unmet | Chapters 7 and 8 |
| S23 | 09.52 | Charge and electrostatics with the rigour given to mass and gravity: Coulomb's balance, the null tests, field to potential at length | partly | Chapter 17 tells Coulomb's balance and its data (RV 2026-10-07); the null tests of Cavendish and Maxwell are absent |
| S24 | 11.86; DC; SP B3.5 | From discrete to continuous as part of the argument, everywhere: the real line and the float, the derivative and the step, the rigid body, the string, charge density, the thermodynamic limit | unmet | Chapter 10, "the sum becomes an integral" with no bound; Chapter 1 leaves the float as a grid and the real line as a continuum unjoined |

## 2. Voice

| Id | Source | What it asks | State | Where |
| --- | --- | --- | --- | --- |
| V1 | 07.1; BS Voice; SP B1.1 | A physics book: the main text never narrates the project ("the engine", "the tier", "the code") | partly | Four documents reworked (`reworked.txt`: Chapters 1, 13, 14, Interlude A); "the engine" stands 13 to 32 times in each of Chapters 2 to 11, 17, 19, Interludes B and E, Appendices A to C; the book's own opening, "This book follows a physics engine as it is built" (`book.md`) |
| V2 | CL; BS Voice; 07.1 | The voice of a veteran professor: the experience shown in the choices of example, step and measurement | partly | Chapter 1's Patriot and Archimedes passages (met); Chapter 1, Section 1.8 on scalars is one paragraph of assertions with no number |
| V3 | ST Word style; 07.1 | No staged framing, no definition by negation, no foil set beside a statement, no intensifiers (the lists of `docs/guides/project-style.md`) | met | `tools/style.py scan` reports 0 hits on `main` |
| V4 | 08.15; ST Back-references | No sentence that closes on a word pointing back at a clause (the closers `docs/guides/project-style.md` lists) | met | The scan's BACKREF rule, 0 hits |
| V5 | ST Emphasis | No bold, no run-in labels, no callouts; italics for a defined term, a title, a symbol | partly | Chapter 1, Section 1.5's paragraphs open on run-in labels in plain text ("The widths.", "Rounding to nearest, ties to even.", "Subnormal numbers.") |
| V6 | ST Voice; BS Voice | Classic style, concrete, moderate sentences with one job each; no padding, no summary of what was just read | partly | Chapter 1's closing section repeats the chapter in one paragraph (SP B6.13) |
| V7 | 08.19; SP B3.8 | Once ranges are explained, results are ordinary calculations; "proven" returns only where the guarantee is the subject | partly | Chapter 8 has 14 uses of "proven" and its kin, Appendix B 36 (SP section 0) |
| V8 | 09.34; SP B1.3 | Written for a reader at the start of an undergraduate course: every named result, symbol and step given | partly | Chapter 1 uses "Cauchy sequences" and "normal distribution" with no account of either |
| V9 | 07w.11; 07w.10; SP B2.14 | Once vectors exist, the terms follow the vector model throughout | partly | Chapter 10's torque in the plane written equal to a scalar (SP B6.1) |
| V10 | ST Terms; BS apparatus | One term per concept (range, agrees, the calculator, the declared error), used everywhere | partly | Chapter 1 defines "range" and "agrees"; Chapter 1 also says "bracket", "stretch" and "interval" for the same object |
| V11 | 09.41; 11.113; CO | The book is written by an Opus lane at high effort, in this session, chapter after chapter | met | This lane (2026-10-17) |

## 3. History

| Id | Source | What it asks | State | Where |
| --- | --- | --- | --- | --- |
| H1 | CO; 11.61; SP B1.13 | The history told as how the question was answered: the order of the argument | unmet | Chapter 1, Section 1.6 tells Eudoxus to Dedekind as a survey after the float, answering no question the chapter has posed |
| H2 | 08s.2; BS Voice; SP B2.4 | Every historical result told in full before its modern form: question, apparatus drawn with dimensions, procedure, numbers as recorded in a table, reduction, result with uncertainty as given and as we would give it, what limited it, then the modern form | partly | Chapter 2's folio 107v has its table and reduction (met in part: `tools/book_figures/ch02.py` draws no inclined plane with its dimensions); Archimedes in Chapter 1 has the polygons and the numbers, without his table of the doublings |
| H3 | 07.3; BS Voice; SP B2.5 | A historical law displayed in its own form and geometry, mapped term by term (what carries over, what was reinterpreted, what was added) | partly | Chapter 1's Archimedes table (met); Chapter 1's Eudoxus has the mapping and no figure in Euclid's geometry |
| H4 | 07.2 | The history of ranges joined to the reals: Eudoxus and Archimedes, Dedekind, Cantor and Weierstrass, interval arithmetic (Sunaga 1958, Moore 1966); Dirichlet's part said exactly | met | Chapter 1, Sections 1.6 and 1.7 (RV 2026-10-07: pass, Méray added) |
| H5 | 08s.3; SP B2.6 | No quantity without how it was found: the Moon's distance (Aristarchus to laser ranging), g, G, the AU, c, e, the planets' masses, Avogadro's number | partly | "Aristarchus" and "Hipparchus" appear nowhere; Chapter 17 tells Millikan; Chapter 1 quotes G and g₀ with no account of their measurement |
| H6 | 11.59 | The philosophy of conserved quantities, and the decisions that gave a mathematical quantity physical standing (Planck's elements, relativistic momentum, spin, Dirac's delta, the displacement current, vis viva) told with what the evidence later showed | partly | Chapter 19 tells the displacement current; the rest wait for their chapters |
| H7 | 07i.5; 07w.6 | The history of potentials and of momentum and vis viva: Newton, Lagrange, Laplace, Green, Gauss, Hamilton, Noether; Descartes, Huygens, Wallis and Wren, Leibniz, 's Gravesande, du Châtelet, Coriolis, Helmholtz | partly | Chapter 5 names vis viva; Green's "potential function" and Coriolis's "travail" are absent |
| H8 | 07h.1; SP B1.12 | Every historical example has a preset of that example as it was | partly | `docs/project/plans/archive/historical_presets.md`; Chapter 1's Patriot and Archimedes have none |
| H9 | BS Evidence; SP B5.1 | A story the sources do not support (Pisa, the apple) told as the story it is, with its origin | partly | Chapter 2 |
| H10 | 08s.6 | The story told with the people and the stakes | partly | Chapter 1's Patriot and Mars Climate Orbiter (met); Dedekind's Zürich lecture of 1858 (met) |

## 4. Mathematics and proofs

| Id | Source | What it asks | State | Where |
| --- | --- | --- | --- | --- |
| M1 | 09.34; 09.51; 11.74; SP B2.3; SP B3.1 | Every named result introduced and proved in the book before use; each chapter a mathematics section of its own, one click from each use | unmet | No chapter has a mathematics section; Chapter 1 uses Cantor's nested-interval principle and the normal distribution's 0.27 % unproved |
| M2 | 11.74; CL | The book a complete record of all the mathematics with its proofs, rigorous, exhaustive, self-contained (calculus, analysis, sets, complex numbers, linear algebra, Fourier, groups) | unmet | `docs/project/plans/mathematics_advanced.md`; the book has no account of complex numbers or matrices |
| M3 | 07w.8; RW.8; SP B3.4 | The calculus with rigour: the derivative as a limit, the definite integral as a limit of sums, the antiderivative, the fundamental theorem, v dv by the chain rule, vectors in integrals, the line integral on numbers | unmet | Chapter 2 states no derivative as a limit; "line integral" appears nowhere |
| M4 | 08.12; SP B3.3 | Mathematics shown geometrically wherever it can be (the Jacobian as area change, kick-drift-kick as shears), drawn from the sandbox; else every step written | partly | Chapter 1's product drawn as an area (met); Chapter 8's Jacobian has no picture |
| M5 | 08.20; SP B3.7 | A quoted theorem gets its proof, in place or in an appendix | unmet | Chapter 8: Bruns 1887 quoted; Chapter 8's modified Hamiltonian "proved in Hairer" |
| M6 | 09.35; SP B6.1 to B6.3 | Defects: a cross product written equal to a scalar; fields and potentials without their structure; dual numbers unexplained | unmet | Chapter 10, `eq:cross-plane`; Chapter 9, "Slopes without a step: dual numbers" |
| M7 | 09.34; SP B6.4 | Taylor's theorem with Lagrange's remainder proved (from Rolle and the mean value theorem) where first used | unmet | Chapters 3, 8, 13 and Interlude B bound remainders unproved |
| M8 | 09.34; SP B3.2; SP B6.5 | Every symbol and referent named: "the quotient", "the slope", "the ratio" said of what | partly | Chapter 1 names its ratios (met); the later chapters are unchecked |
| M9 | 08.23; 09.28; 11.86; SP B3.5 | No silent passage between discrete and continuous: the limit, its conditions, the error of stopping short | unmet | Chapter 10, "For mass spread evenly over a shape the sum becomes an integral"; Chapter 9's Newton's mountain of cubes |
| M10 | CL; BS Mathematics; SP B3.6 | Every simplified formula derived from the general law and shown to agree within the ranges, with its bound and domain | partly | Chapter 7's uniform field as the limit of the real pull (met); Chapter 1's dimensional argument leaves C to Chapter 2 |
| M11 | 07.2; BS Voice; SP B2.13 | Every method and standard justified where first used, with a worked example (binary64, outward rounding, each integrator, each grid) | partly | Chapter 1, Section 1.5 justifies binary64 (met); outward rounding's margin 1 + 2⁻⁵⁰ is asserted, its reason left to Interlude A |
| M12 | 08.18; SP B3.9 | The numerical methods in full, with proofs, examples and diagrams | partly | Appendix B; Interlude A proves TwoSum (RV 2026-10-07); Interludes C and D unwritten |
| M13 | 09.42; SP B3.10 | A range whose radius dwarfs its midpoint printed as a bound, \|x\| ≤ b; a zero claim states its bound and scale | partly | Chapter 1 prints none of this kind; the later chapters are unchecked |
| M14 | 08.16; SP B3.11; CL | The converged run decides; dt small enough that the integrator's error leaves the printed digits alone | partly | Chapter 1, Example 1.2's sim block quotes BALL_DROP at a 1 ms step without a halving |
| M15 | 11.75; 11.76; 11.77; 11.104; REL 2026-10-15 | The arithmetic as it now stands: a quantity holds its value and both proven ends; products and quotients from the four corners, rounded outward by TwoProduct's sign; ranges written by the GUM's two digits; a point written as its shortest round-trip decimal | unmet | Chapter 1, equations (1.13) and (1.15) to (1.17) state the old radius formulas r = \|e\| + r_a + r_b and the product's four-term radius |
| M16 | 07.2 | ulp and fl(x) each introduced on a number they act on; one number carried through real, decimal, float and quantity before any is used | met | Chapter 1, Section 1.4 on 9.80665 |
| M17 | 07.2 | Where scalars sit when they later multiply vectors | partly | Chapter 1, Section 1.8 is one paragraph, with no number |
| M18 | 11.106 | An integer binary64 cannot hold (2⁵³ + 1) is a range that holds it | unmet | Chapter 1 shows 2⁵³ + 1 rounding to 2⁵³ and leaves unsaid what the quantity holds |

## 5. Figures and interactivity

| Id | Source | What it asks | State | Where |
| --- | --- | --- | --- | --- |
| F1 | 09.54; SP B4.10 | Figures explain: one idea each; the caption says what to look at and names every mark; the text cites it where needed | partly | Figure 19.3, the owner's example of failure (SP B4.10); Chapter 1's captions name marks by colour words alone ("blue", "pink", "amber") |
| F2 | 09.32; SP B4.4; SP B4.5 | The rules of a teaching figure: no overlapping labels, arrows with clear origins, exaggeration marked on the figure, scale bars, colour with meaning | partly | Figure 9.1, the owner's example; LAYOUT_AUDIT lists seven Chapter 1 figures with labels crossed or overlapping (1.1, 1.4, 1.10, 1.12, 1.15, 1.17, 1.18) |
| F3 | 07w.9; LA; SP B4.9 | Layout checked at 1280 and 390 px, every figure, table, equation and applet; defects fixed | partly | LA section 3 repaired the shared causes; LA section 4 (N1 to N4) and the per-page LEFT rows open |
| F4 | 07.2 | Chapter 1: the number line with a range; fractions as ticks; a logarithmic scale; the ruler whose ticks halve | met | Chapter 1, Figures 1.2 to 1.5 |
| F5 | 07.2; RW.2 | An applet in which intervals grow through a computation step by step | unmet | Figure 1.15's caption: "An interactive version ... will take this figure's place" |
| F6 | 08s.6; 08.1; 08.11; 09.37; SP B4.1; SP B4.2 | Many more figures, accurate, from the sandbox and runs by preference, by scripts per preset; every apparatus drawn with its dimensions | partly | Chapter 1 has 18 figures from `tools/book_figures/ch01.py` (met); Chapter 2 draws no inclined plane |
| F7 | 07h.2; RW.12; SP B2.11 | Snapshots of the simulation at chosen moments, captioned with preset, time and numbers | unmet | `tools/build_book.py` has no `{{snapshot:…}}` directive |
| F8 | 08.7; 08.5; SP B4.8 | Every vector in a system shown evolving together where motion teaches (the ellipse with its eccentricity vector); fields drawn | unmet | Chapter 7 |
| F9 | 09.30; 09.31; SP B4.6; SP B4.7 | Colour is magnitude, with a labelled bar; a height view for every potential | unmet | Chapter 9's fields |
| F10 | 09.32; SP B4.3 | One shapes library for every figure | partly | `tools/book_figures/_draw.py` serves the book; arrows with marked tails, dimension lines and exaggeration marks are absent |
| F11 | 09.43; 08.9 | The Python engine in the browser (Pyodide); presets that open and run beside the page | unmet | End of the project (`docs/project/plans/platforms.md`) |
| F12 | LA N1 | Plain subscripts in prose print as an underscore; write formulas in `$…$` | partly | 663 occurrences in 18 documents (LA, 2026-10-08); Chapter 1 has few |
| F13 | LA N3; LA N4 | Long equations and wide drawings on a phone: split equations, place legends under plots | unmet | Chapter 1's 16 drawings scroll at 390 px |
| F14 | 07.4 | Every change of representation said and drawn (an x-t graph against an x-y path; components against vectors; frames, in 3D where it helps) | partly | Chapter 1 says each change between real, decimal, float and quantity (met); Chapter 3 has no x-t against x-y figure |

## 6. Simulation blocks and the project's apparatus

| Id | Source | What it asks | State | Where |
| --- | --- | --- | --- | --- |
| B1 | 07.1; RM "In the simulation"; RW.1 | Each implemented passage followed by a collapsed "In the simulation" block: module and function, assumption ids, preset, run numbers | partly | Blocks in Chapters 1, 13, 14, 19, 22, Interlude A and Appendix A; none in Chapters 2 to 11 |
| B2 | 09.26; SP B2.8 | A block names the tiers a preset draws on and a command that reproduces its numbers | partly | Chapter 1's BALL_DROP block gives `python tools/run_preset.py BALL_DROP --at 1 2 2.02` (met); others name no command |
| B3 | 09.39; SP B2.9 | Inline code boxes: the first use of a term with a code form opens a small box showing the class or function | unmet | No `{{codeword:…}}` directive in `tools/build_book.py` |
| B4 | 09.40; SP B1.4 | The book is the proxy for the engine's quality: an AI could rebuild each function from the text and its blocks | partly | Chapter 1 and Interlude A specify `Quantity`'s old arithmetic; its ends (M15) are missing |
| B5 | CL; 08s.6; SP B3.14 | Every figure from the runs read from a run as the book is built | partly | Chapter 1's figures are built from the engine (met); Chapter 1's prose numbers (8.1 × 10⁻¹⁶ s², 6.2 × 10⁻¹⁶ s) are typed, and stale after F12 |
| B6 | 08.13; SP B3.13 | Every simulation runs; a case outside a proof is flagged with its reason | partly | Chapter 8 |
| B7 | 07g; 09.56 | The guide is the code-level companion the blocks point to, under the same rules | partly | `docs/lab/guide/` pages; to become the lab (CO section 2) |
| B8 | 07m | Appendix A carries the profile of checking against computing, with its table | unmet | Appendix A |

## 7. Data and uncertainty

| Id | Source | What it asks | State | Where |
| --- | --- | --- | --- | --- |
| D1 | CL; BS Mathematics; SP B1.6 | Real data, historical above all, each figure with its source and uncertainty; predictions in standard uncertainties, 3σ agree, 5σ disagree | partly | Chapter 1's GAO table and MCO altitudes (met); Chapter 1's verdict figure "holds no measured figure" |
| D2 | 08.17; SP B3.12 | A figure without a printed σ used with caution, its treatment said | partly | Chapter 1's Boyle remark (met in one sentence); the GAO table's printed digits are given no σ |
| D3 | 11.72; CL | A truncated theory carries its model error beside its range | partly | Chapter 7's Mercury rows (11.102) wait for the chapter's rework |
| D4 | REL 2026-10-15 | The 2022 CODATA figures with their standard uncertainties and the edition named | unmet | Chapter 1, equation (1.23) quotes G "as CODATA recommended it in 2018"; Chapters 17 and 19 quote CODATA 2018's μ₀, ε₀, k |
| D5 | REL 2026-10-15 | The agm bracket b_n ≤ M ≤ a_n and the narrowest hull | unmet | Chapters 10 and 13 |
| D6 | REL 2026-10-15 | A carried magnet's field −v × B, the dipole v × m/c² | unmet | Chapter 17 |
| D7 | REL 2026-10-15; 11.105 | Szilard's runs at the 2022 dalton, each named as one seeded draw | unmet | Chapter 22 quotes 0.884 and 0.996 |
| D8 | CL; SP B1.7 | No uniform gravity: the planet's real pull near the ground, the uniform field as its limit with the bound | partly | Chapter 1's sim block cites BALL_DROP "under −9.8 m/s²", a uniform field with no bound |
| D9 | 11.107 | Every GM with its time scale (TT, TDB) | unmet | Chapter 7 |

## 8. Citations and sources

| Id | Source | What it asks | State | Where |
| --- | --- | --- | --- | --- |
| C1 | 08s.5; RW.17; SP B5.3 | A citation reaches its source in one click | unmet | Chapter 1's notes link `bibliography.html#ref-…`; `wip/book-refs-one-click` is unmerged; 48 of 211 works carry no URL or DOI |
| C2 | 09.38; SP B5.2 | No Wikipedia or work derived from it; Wikisource a reading copy beside a scan | partly | `references.json`, Interlude E and the dossiers of Chapters 2, 4, 5, 6, 10, 14 and Interludes A and E mention wiki |
| C3 | BS Evidence; SP B5.1 | Every quotation, date and datum rests on a source in the chapter's dossier | met | `docs/book/dossiers/01.md` and twenty more |
| C4 | 09.38; SP B5.4 | A review of every source: corrections, additions | partly | Parts I to IV traced (RV 2026-10-07, three tasks); no review since |
| C5 | BS Notes | Chicago notes and bibliography; primary sources by their own divisions | met | Chapter 1's notes |

## 9. Where the notes pull apart, and the reading taken

1. `docs/book/STYLE.md`, Structure, asks the throughline "present in every chapter" and each chapter to close "on what it has established"; item 59 forbids a per-chapter form. Item 59 is later and governs: a chapter ends where its argument ends (SP B2.16).
2. Item 1 of 2026-10-08 lets mathematics be cited; items 34, 51 and 74 ask every result used to be proved in the book. The later items govern (SP B3.1, the owner's item 74).
3. Item 7 of 2026-10-07 allows a forward reference where a later chapter carries a result; item 50 asks the result moved or derived where used. Item 50 governs for any result the argument rests on (SP B2.15).
4. Item 111 handed the book to another writer; item 113 overrules it: this session writes it.
5. REWORK step 2 placed Chapter 1's history of the reals as a section; the owner's complaint of 2026-10-16 asks the history told as the answering of the chapter's question. The history moves into the argument where the question needs it.

## 10. The ten faults that matter most for readability, ranked

1. A chapter is a list of topics. Sections stand side by side with no question carried from one to the next (S1, S2, H1). Chapter 1's ten sections are the owner's example.
2. Concepts arrive without their links or derivations, most of all in the later chapters, where several new terms share one paragraph (S2; Chapters 13, 14, 17, 19, 22).
3. The project narrates the main text. Sixteen of twenty-two documents name "the engine" between 12 and 32 times, and the book's opening describes a program (V1).
4. Mathematics is used before it is built, or never proved: no derivative as a limit, no chapter's mathematics section, quoted theorems, unexplained dual numbers and Jacobians (M1, M3, M5 to M7).
5. Figures do not explain: overlapping labels, marks named by colour alone, two ideas in one figure (F1, F2; Figures 9.1 and 19.3; seven of Chapter 1's).
6. The same formula in every chapter: a section of contents in the opening, thread paragraphs, a "What … establishes" ending (S4, S5).
7. History named or surveyed, and seldom told as the answering of the question: experiments without apparatus drawn, constants without their measurement (H1, H2, H5).
8. Text and engine have drifted: the arithmetic of ranges as printed in Chapter 1 is the one the engine replaced on 2026-10-15, with stale figures typed into the prose (M15, B5, D4).
9. Representations change without being said or drawn, and vectors stay thin where they are introduced (F14, S19, S20).
10. Citations reach their source in two clicks, and 48 works have no link at all (C1).

## 11. Chapter 1 rewritten (`book/ch01`, 2026-10-17)

The states above are those of `main` at `aea1e7dd`. Chapter 1's rewrite changes them for that chapter as follows.

Met in Chapter 1: S1 (one question, from the Patriot's clock to its answer at the end of Section 1.10, each section opening on what the last left open), S3, S4 (the opening states the question and the course of the argument in one sentence; no list of sections), S5 (no "What … establishes" ending, no thread paragraph), S7 (one forward pointer, to Chapter 2 for the law of fall, on which the argument does not rest), S24 and M9 for the real line and the float (the floats of growing precision as nested brackets, the error at p = 53 bounded), V5 (no run-in labels in Section 1.5), H1 (the history of the reals told as the answer to Section 1.5's question), M1 (Section 1.11, and every result proved in place or there: the tick lemma, 1/10 on no binary ruler, the standard model, the accumulation bound, the nested-interval theorem from Dedekind's continuity, outward rounding, the corner rule, the written range), M11 (outward rounding justified in place), M15 (the quantity by its two ends, corners for products and quotients, the GUM's written form), M16, M17 (a scalar times a velocity, with the engine's numbers), M18, B5 (every computed number read by `{{eval}}` from `tools/book_figures/ch01.py`; the Patriot's figures from its record), H8 (PATRIOT_CLOCK and MARS_CLIMATE_ORBITER in sim blocks), D2 (the GAO's figures treated as statements, their digits checked), D4 (G by CODATA 2022), D8 (no uniform-field preset; g₀ named as a convention).

Partly met in Chapter 1: F1 and F2 (captions name every mark by what it is; the label overlaps of LAYOUT_AUDIT's LEFT rows remain in the drawings), S15 (no bent world of arithmetic yet, such as a format that chops), H2 (Archimedes's table of doublings and Euclid's figure of equimultiples are still to be drawn), F5 (the applet that steps a range through a computation is still a still figure).

Left for later documents: Interlude A's section on intervals, which still states the midpoint-and-radius rules of Chapter 1's earlier form; C1 (one-click citations, a build task); every entry of other chapters.

## 12. The owner's notes of 2026-11-15 (owner note 138)

| Id | What it asks | State |
| --- | --- | --- |
| N1 | The voice of a university book writer in the manner of Griffiths: intuition first, every step shown with its reason, worked examples numbered with their figures, direct address, footnotes for asides, graded problems (STYLE.md, "Voice"). | unmet: the voice rule was rewritten on 2026-11-15; no chapter yet written to it |
| N2 | A figure wherever there is an object, an example or an equation about space or time: free-body diagrams for every body a force acts on, graphs of every function a result depends on, the apparatus of every experiment, energy levels, cycles. | unmet: 31 chapters carry 1 to 16 figures each (Chapter 27 one figure in 6,742 words, Chapter 28 two in 9,152); no free-body diagram is generated anywhere in the repository |
| N3 | Figures aligned and legible; the thermodynamics figures are misaligned (`LAYOUT_AUDIT.md`). | partly: the audit lists the overlaps; none fixed since |
| N4 | Rich and rigorous: every guideline, note and criticism of the owner applied to the book, the lessons and the presets alike. | this ledger and `docs/lab/FEEDBACK.md` |
| N5 | The book is the world book: self-contained, as rigorous as possible, accessible to anyone who wants to build the universe from scratch, with everything explained, at full depth and with full clarity and readability; heavy but not dense, vast but not opaque (STYLE.md, "What the book is"; note 139). | partly: rigour and self-containment are the book's stated aims since 2026-10-08; clarity and density judged chapter by chapter |


## 13. Chapter 1 rewritten as the world book's ground (`book/ch01-world`, 2026-11-22)

The owner's note of 2026-11-22 sets Chapter 1's order: a physical quantity, measurement and the least count,
dimensions and dimensional analysis, ranges through arithmetic, the computer as an instrument, the decision rule
(`docs/book/maps/ch01.md`). The first sprint rewrote Sections 1.1 to 1.6 and changes the states for this chapter:

Met in Sections 1.1 to 1.6: N1 (intuition before each proof, every step with its reason, five numbered examples,
"you" where the reader acts or would misjudge, a footnote for the aside on the equivalence of masses), N2 (a figure
for the apparatus, the scale and its least count, the readings as ranges, the fall law against the data, ranges
added, the product's area, a falling function carrying a range), S1 and S2 (one experiment, St Paul's in 1710, carries
every section; each section opens on what the last left open), S4, H2 (Exper. 13 told with its apparatus drawn, its
table as printed, the reduction and what limited it), M1 and V8 (the set, the real line, absolute value, the closed
interval, a function, a rising function, the triangle inequality, each introduced where needed and proved there),
M10 (t = C √(h/g) derived from the invariance of a law under a change of units, with no power law assumed), S16 (the
air left out, named, and its limit shown by the globes of air), D1 and D2 (Newton's figures with their source and
least count; his 193⅓ inches and 18 thirds said to carry no stated range), M15 (ranges by their ends throughout).

Partly met: H5 (g enters through Newton's own figure for the first second; its measurement is told in Chapter 2),
S15 (no bent world yet in Chapter 1), F3 (the new figures checked at the column's width; the phone width not yet).

The second sprint (2026-11-22) rewrote Sections 1.7 to 1.11 to the map and added the problems. For the whole
chapter the states are now:

Met: N1 (twelve numbered examples, among them the six globes as repeated readings, Kater's runs, a tenth in binary,
the height on eight bits by hand, the clock as a range, Archimedes's table, outward rounding by hand and Exper. 13
judged), N2 (a figure for every new object: readings over a least count, Kater's runs, the eight-bit ruler, the
outward range, the decision rule, the verdict on 1710), S1 and S2 (St Paul's carries the second half too: the six
globes are the repeated readings of 1.7, the height is the number stored in 1.8, Galileo's time is the outward
example of 1.10, and 1.11 judges the record), S4, S5 (the chapter ends on the question it hands Chapter 2, the
constant C), S7 (one pointer ahead, to Chapter 2, on which nothing rests; Problem 1.12 names Chapters 2 and 13 for
the constants it compares), M1 and V8 (the mean, the experimental variance, the sums of the first N whole numbers
and of their squares, the rectangular variance as the limit of evenly spread values, place value in base two, the
ending of binary expansions, the decision rule for x < y and for equality, each proved in place; the n − 1 in a
footnote by the identity it rests on), M11 (binary64 and outward rounding justified where used, with worked
numbers), M15, M16, M18, D1 and D2 (Kater's runs with their source and scatter; Newton's 193⅓ in and 18‴ and the
GAO's figures held as statements without σ), H1 (the reals told as the answer to how a number is known by its
bounds), H2 (Archimedes's table of doublings as an example), S9 (thirteen graded problems across the chapter, one to
three stars, every numerical answer read by `{{eval}}` from `ch01.answers` as the book is built), S24 and M9 (the
floats of growing precision as nested brackets).

Partly met: S15 (no bent world of arithmetic in the chapter; the eight-bit ruler is a toy format, and a world that
chops is the Patriot's register), H5 (g enters through Newton's own figure; its measurement is told in Chapter 2),
F5 (the clock applet steps a computation; an applet that steps a range through the fall's chain is still to come),
H8 (St Paul's, the Patriot and the orbiter have presets; Kater's runs are a record without a preset in this
chapter), D4 (G by CODATA 2022 through `mohr2025codata`; the dossier still names `tiesinga2021codata` for the 2018
figure it once quoted).

Left: Interlude A's section on intervals, which still states the midpoint-and-radius rules of Chapter 1's earlier
form; C1 (one-click citations, a build task).

Review of 2026-11-22 (Opus, at f8abcadd). Fixed in the text: Newton's 18‴ is the difference 4″ − 3″ 42‴ itself, so the
agreement after the correction is by construction and now said to test nothing (1.5, 1.6, 1.11); the mean's σ is a
model, stated with its alternative (one shared error of reading, 0.072 s, 4.4σ, in tension); "0.2 s or 0.4 s, in
tension either way" removed (0.4 s gives 2.9σ, which agrees); proofs completed where a step was missing (fractional
powers, the sum of squares simplified, the variance of the mean in the n − 1 footnote, (1 + u)ⁿ without e, √2
irrational by halving, Dedekind's y, Archimedes's diameter 2017¼); the cotangent defined and the table set in
degrees; the normal distribution named for what it is; the mass's place in the list with air; Boyle's 7 to 8σ pointed
to Chapter 21; Problem 1.4's repeating block. Left: the scalar-times-vector paragraph of 1.10 uses components before
Chapter 3 defines them; the sine's series in 1.4 is stated without its derivation; the phone-width figures not rechecked by the
reviewer (headless Chrome will not lay out at 390 px); Kater's page.

## 14. Chapter 2 rewritten as the world book's (`book/ch02-world`, 2026-11-22)

The map is `docs/book/maps/ch02.md`. The first sprint wrote Sections 2.1 to 2.7 (the folio, the average speed, the
speed at an instant, the derivative, the mean value inequality, distance as an area, the mean speed theorem) and kept
the old text of the later sections in place, its proofs moved onto the mean value inequality.

Met in Sections 2.1 to 2.7: N1 (eight numbered examples, each with its figure or table: the folio's ranges, its
average speeds, Zeno's stages, the speed at one second, the folio's rates, the speedometer, the sums of a 2 s fall,
the ball thrown down; "you" where the reader would assume a rate bounds a change without proof), N2 (a figure for the
apparatus, the position-time graph with its chords, the race, the chords closing on a tangent, the square and its
slopes, the bisection, the rectangles shrinking, the trapezium and its mean-speed rectangle), M1, M3 and V8 (the
average velocity, the limit of a sequence and of a quotient, the derivative, the limit of a sum and of a multiple,
the derivatives of 1, t and t², the weighted mean of chords, the mean value inequality, a zero derivative gives a
constant, the left and right sums and their gap, the definite integral as the one number in nested ranges of sums,
the fundamental theorem for a monotone rate, the mean speed theorem twice, the geometric sum, each proved where it
is first needed; the results used before proof in the old text, Rolle's theorem and the extreme value theorem, are
no longer used), M9 and S24 (the sums to the integral with the error of stopping short, Zeno's stages as nested
ranges), M10 (C = √2 found, Chapter 1's constant), F14 (the position-time graph and the speed-time graph each said as
a change of representation), H3 (Galileo's definition and Theorem I mapped term by term), D1 and D2 (the folio's
least count from Drake's rule, and the record shown to scatter beyond it, so that ranges from the least count are
not taken to hold the truth), S1 and S2 (the folio carries every section; each opens on what the last left open).

Partly met: H2 (the folio's apparatus is Drake's inference, told as his, beside the apparatus of 1638 drawn; the
folio's own apparatus is unknown), H5 (Oresme's figure and date rest on MacTutor; Clagett's edition is unread).

The second sprint (2026-11-28) wrote 2.8 to 2.14 and the problems. Met there: N1 (six more numbered examples, each
with its figure or table: the folio's units against the odd numbers, the folio judged under three models, Kater's g,
the ball thrown up, three Euler steps by hand, the car at seven steps with Richardson's extrapolation; "you" where the
reader would take the odd numbers for a second law, or trust an exact formula done in floats), N2 (new figures: the
odd numbers as L-shaped strips, the residuals under three models, the pull on the plane split along and into it, the
pull against height with its bounds, the two roots of the ball thrown up), M1 and V8 (n² − (n − 1)² = 2n − 1 and the
sum of the odd numbers proved, with the figure; the converse shown to hold at the marks only and the law at every
time from every unit by nested ranges; v² = v₀² + 2a(x − x₀) derived; weighted least squares for one constant and for
a line derived by completing the square; the variance of a weighted sum of independent errors in a footnote; the
quadratic formula by completing the square and the product of its roots; Euler's lag from the sum of 0 to n − 1;
Richardson's extrapolation derived, with its limit), the Chapter 1 review's lesson on 2.9 (each σ said how it is
formed, what it assumes and what it can test; the σ from the scatter said to test nothing of the law it was read
about; verdicts reported with the reading of the first distance; agreement under the narrowest σ and disagreement
under the widest each said to survive the change of model), D1 and D2 (the tenth of a pulse-beat carried to distance
with its assumption stated; Kater's scale error carried beside the scatter it exceeds), S7 (the rolling fractions
deferred by name to Chapters 12 and 10, nothing resting on their values; the pendulum's period and Huygens's theorem
to Chapter 13), S9 (thirteen graded problems, one to three stars, every numerical answer read by `{{eval}}` from
`ch02.answers`), S5 (the chapter ends on the line and hands Chapter 3 the ball thrown at an angle).

Changed from the earlier text: the power of the time fitted in logarithms is gone, since the book defines no
logarithm before it; the sharp test is the drift of d/n², linear in the readings. Settle's rebuilding is stated without
its result, the paper being unread. The "tenth of a pulse-beat" moved from 2.10 to 2.9, where it forms a model.

Partly met: H2 (the reversible pendulum told by its principle; Kater's apparatus not drawn), F3 (the new figures
checked at the column's width only), the two ways of measuring g (the modern falling-corner-cube gravimeter is left
out for want of a source read).

## 15. The owner's note of 2026-11-29 (owner note 144)

| Id | What it asks | State |
| --- | --- | --- |
| N6 | The book and the presets rely on the primary papers, read in the original or an accurate reproduction (Einstein's, Planck's, de Broglie's and the rest); the owner is told of any that cannot be reached. | partly: Chapters 1 and 2 cite Newton's Principia, Galileo's folio and Kater's paper as read; Galileo 1914 and Drake 1990 could not be reached by the Chapter 2 review |
| N7 | Physics taught in its historical development, kept inside the logical, conceptual divisions of the book's presentation. | STYLE.md, "the structure of a chapter"; to be judged chapter by chapter |


## 16. Interlude A rewritten as the world book's (`book/interlude-a`, 2026-12-02)

The last book piece of Stop 1 apart from Chapter 3's end. The states for this document:

Met: N1 (twelve numbered examples, each with its figure or table: the step lost at 1 au, an addition in four bits, 0.1 +
0.2, a product in four bits and the tenth squared, Sterbenz's lemma on a ruler, Fast2Sum and its failure, TwoSum in
the order that defeated Fast2Sum, the tenth split, the crawling ball carried, the sign of r · v, 0.1 + 0.2 enclosed,
a range through four operations; "you" kept to the problems), N2 (sixteen figures, seven new: the binary64 numbers
near 1 au, the ball held four ways, Sterbenz's ruler, TwoSum's six operations as a flow, 0.1 + 0.2 enclosed, the turned
length, the bits of a product that cancels), S1 and S2
(one problem carries the interlude: Chapter 3's displacement, origin-free in the reals, loses its step at 1 au in
binary64; each section opens on what the last left; the interlude ends on rounding bounded and hands Part II the
question of what changes a velocity), S5 (no "What … establishes" ending, no thread paragraph), H2 and H3 (Dekker's
paper told from the paper: the report, the machines, his definitions, his ALGOL formula and theorem with its
hypotheses, mapped term by term to Fast2Sum, with what IEEE 754 added; Sterbenz's Theorem 4.3.1 quoted in his
notation and mapped), M11 (outward rounding's sharper rule, the directed roundings from TwoSum, proved and worked on
0.1 + 0.2; the margin 1 + 2⁻⁵⁰ proved in its own subsection), M12 (Fast2Sum, TwoSum, the split, TwoProduct, Kahan's
sum and Dot2, each with its proof or its source's), S9 (thirteen graded problems, one to three stars, the numerical
answers read by `{{eval}}` from `inta.answers` and the run functions), D1 and D2 (1 au with its source and its 2009
uncertainty; the run's figures computed), the item left by section 11 and 13 above: the section on intervals now
states the ranges by their ends, as Chapter 1 does, with the midpoint-and-radius form named as Rump's alternative.

Partly met: N6 (Dekker, Goldberg, Ogita et al., Boldo et al. and the IAU resolution read; Møller 1965 and Kahan 1965
unreachable again, cited at second hand; Knuth and Higham unread; `dossiers/IA.md`), C1 (DOIs and links added for
Ogita et al., Kahan, Sterbenz, Higham, Rump, IEEE 754-2019 and the IAU; Knuth's volume has none: a link to the author's page waits for a pass on Appendix A, whose page it would change), F3 (the new figures
checked at the column's width with the label check; the phone width not checked), F5 (the TwoSum applet reads typed
numbers; no applet steps the crawling ball).
