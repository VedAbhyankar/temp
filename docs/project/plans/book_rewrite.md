# The book, rewritten (owner note 175, 2026-12-12)

The owner read the front matter, Chapters 1 to 3 and Interlude A and judged them unreadable. This plan rewrites the
whole book on the bones of the current version, realigned to the roadmap and paper map in
`~/Desktop/book suggestions/` (the 9-period roadmap and "physics book realignment.docx"). It replaces the outline's
structure; `docs/book/STYLE.md` is rewritten to match.

## 1. What is wrong now

1. Density in the wrong places: prose where a formula is clearer, bare numbers where an explanation is needed.
2. Terms used before they are defined, and two terms for one concept.
3. Lists described in sentences instead of shown as lists.
4. Mathematics that leaks raw `$` signs; derivations with missing steps, worst where numbers have many digits.
5. Chapters read as a set of mini-essays joined by a recurring device; themes inserted like items on a checklist.
6. Staged framing ("x is defined, y analysed", "this needs defining") and narrated history ("historically, ...").

## 2. What the book is

A university physics book that shows physics' concepts developing in historical order. It is not a history of
physics. The concepts, frameworks and domains emerge in the order they arose, each from the problem the previous
stage left, with the mathematics and physics as exact as the engine.

- **History is the order, not a commentary.** A chapter begins where the last one left a problem. No sentence of the
  form "historically, ..." is needed: the sequence is the history.
- **Exact mapping to the period.** Each result is derived with the means its discoverer had. Galileo works with
  ratios and Euclidean proportion, not calculus. Newton works with the Principia's geometric limits. Calculus enters
  with Leibniz, the Bernoullis and Euler. Modern notation is allowed as a faithful transcription, with the original
  form shown beside it (a toggle between the original and the modern form).
- **Repainting.** As frameworks arrive, earlier concepts are restated in the new light where the argument needs it.
  Momentum, for example: Buridan's impetus, Descartes' quantity of motion, Newton's mv, the vis viva dispute,
  Lagrange's p = ∂L/∂q̇, Hamilton's canonical p, Einstein's γmv, the canonical p = mv + qA, the operator −iħ∇, the
  field momentum T⁰ⁱ. The same holds for energy, action, symmetry, field, probability, measurement and geometry.
  A thread appears where the argument reaches it. It is never a fixed section or a checklist.
- **Exhaustive and rigorous as each topic demands.** If the argument reaches statistical mechanics, it is done in
  full: ensembles, the H-theorem and its paradoxes, fluctuation, the thermodynamic limit. The same goes for group
  theory, differential geometry, Hilbert space and the rest.
- **The mathematics arrives historically too**, with full proofs, collapsible where long: Euclidean proportion,
  Descartes' coordinates, Newton's limits, the calculus, the calculus of variations, Fourier series, probability,
  complex analysis, quaternions and vector analysis, matrices, groups (Galois, Lie, Klein, Wigner, Weyl), tensors and
  Riemannian geometry, Hilbert space and spectral theory, distributions, fibre bundles.

## 3. Structure: the roadmap's nine periods as parts

Parts follow the roadmap. Within a part, chapters are clustered by domain and kept as separate as the history allows.
Cross-period routes from the map (Hamiltonian mechanics → statistical mechanics → quantum mechanics; Fourier →
electromagnetic waves → wave mechanics; Faraday and Maxwell → Lorentz and Einstein; spectroscopy → old quantum
theory → quantum mechanics; molecular theory → Brownian motion; quantum mechanics → QED) are the book's long arcs.

| Part | Period | Domains | From the current book |
|---|---|---|---|
| Prologue | Number and measure | Babylonian and Greek number, ratio, Eudoxus, Archimedes; measurement and its error | Ch 1 (cut hard: what the reader needs, no computing) |
| I | Mathematical nature | ancient astronomy, Copernicus, Tycho, Kepler, Galileo, Huygens, Newton | Ch 2, 3, 4, 6, 7, parts of 5 |
| II | Mechanics becomes analytical | Euler (rigid bodies, fluids), the Bernoullis, d'Alembert, Maupertuis and Euler (least action), Lagrange, Laplace (celestial mechanics, potential), Coulomb's friction, waves and oscillation, Hamilton, Jacobi | Ch 5, 8, 9, 10, 11, 12, 13, 14, 15, 16, 30 |
| III | Heat and energy | Fourier, Carnot, Clapeyron, Mayer, Joule, Helmholtz, Clausius, Kelvin | Ch 21, 22 (thermodynamic part) |
| IV | Molecules and probability | Bernoulli, Herapath, Waterston, Krönig, Clausius, Maxwell, Boltzmann, Loschmidt and Zermelo, Gibbs, Einstein, Smoluchowski, Perrin | Ch 22 (statistical part), 29 |
| V | Fields, waves and matter | Coulomb, Ørsted, Ampère, Ohm, Faraday, Maxwell, Hertz; Young, Fresnel; Dalton to Moseley; Lorentz's electron | Ch 17, 18, 19, 20 |
| VI | Relativity and early quanta | the ether experiments, Lorentz, Poincaré, Einstein, Minkowski, general relativity; the black body from Kirchhoff to Planck, Einstein, specific heats, Bohr, Sommerfeld | Ch 23–28, 31 |
| VII | Quantum mechanics | de Broglie, Heisenberg, Born, Jordan, Schrödinger, Pauli, spin, Fermi and Bose statistics, Dirac 1927, von Neumann | new (engine Tier 14) |
| VIII | Relativistic and quantum fields | Dirac 1928, Klein–Gordon, Heisenberg–Pauli, Fermi's β decay, Yukawa, Tomonaga, Schwinger, Feynman, Dyson, Yang–Mills | new (Tiers 16–17) |
| IX | Modern physics | the Standard Model, symmetry breaking, quarks, electroweak theory, QCD and asymptotic freedom, lattice gauge theory; band theory, BCS, the renormalisation group; cosmology; stars; open problems | new (Tiers 17–19) |

The computing interludes stay as a parallel thread (section 5a), rewritten to the same standard. Each implemented
passage also keeps a collapsed "In the simulation" block.

## 4. Papers

The docx's node register is the spine. Every installment expands it with precursors, correspondence, instruments,
experimental reports, alternative theories and minor stepping-stone papers, from 1900 onward above all, without
slacking before. Examples of the minor papers meant:
- the black body: Wien 1893 and 1896, Rayleigh 1900, Planck's October and December 1900 papers, Jeans 1905;
- specific heats: Einstein 1907, Nernst 1911, Debye 1912, Born–von Kármán 1912;
- the old quantum theory: Ehrenfest's adiabatic invariants 1916, Einstein's A and B coefficients 1916–17, Kramers'
  dispersion 1924, Bohr–Kramers–Slater 1924;
- relativity's prehistory: Voigt 1887, FitzGerald 1889, Larmor 1900, Lorentz 1904, Kaufmann's and Bucherer's
  measurements.

Data: `docs/book/papers.json`, one record per paper: citation, link to the original, what it established, its
numbers, and the papers it takes up and passes on (solid arrows for a documented uptake, dashed for a mathematical
connection, as in the map). It drives the book's citations (one click to the source) and an interactive paper map.
The existing dossiers (`docs/book/dossiers/`) fold into it.

## 5. How it reads (revised 2026-12-12, owner: "be natural", not formulaic)

The book is written the way the best physics books are written, not to a checklist. No device recurs because a rule
asks for it. Consistency of terms and notation is an editor's job done quietly in review; it never shapes the prose.

**Models to learn from**, read by the writer before each chapter, at the matching topic:
- Feynman's Lectures, for physical insight stated plainly and the sense of discovery.
- Weinberg (*Gravitation and Cosmology*, and his historical writing), for history and rigour together, every
  derivation complete, the reasons behind each step given.
- Longair's *Theoretical Concepts in Physics*, the closest model: theory developed through historical case studies.
- Griffiths, Purcell and Kleppner–Kolenkow, for clarity, worked examples and pacing.
- Shankar (*Principles of Quantum Mechanics*), for preparing the mathematics before the physics needs it.
- Carroll and Arnold, for geometry as the way to see the physics.
- Abbott, Tao and Axler, for how a proof is motivated, set out and finished.

Local copies are in `~/Desktop/Windows Desktop/PDFs/` (Physics, Calculus, Topology, Abstract and Linear Algebra) and
`~/Downloads/shankar_principles_of_quantum_mechanics.pdf`. Others are read where available. Their clarity is learned
from; their text is never copied.

**What the reader gets:**
- Each idea explained once, clearly, at the point it is needed. Nothing repeated in other words, nothing dumped all
  at once.
- Prose where an idea is qualitative, mathematics where it is quantitative, and lists and tables where the content
  is a list or a table.
- Every computation's working in full, in proper notation, collapsible when long. The build fails on a leaked `$`.
- One continuous argument in a veteran professor's voice. History is the order of the argument, never a commentary
  on it.

## 5a. The computing thread

The interludes stay. They show, alongside the physics, how each piece is computed:
- numbers in a machine;
- outward rounding;
- each integrator and why it suits its problem;
- contact solving;
- fields on grids;
- the compiler from the action to native code.

They meet the same bar as the chapters: a clear exposition, each fact once, worked examples with every step shown,
and figures. They are placed where the physics has just made them needed.

## 6. Visuals: the book is not a print book

Geometry carries the physics. Every concept gets its picture, and changes of viewpoint are drawn as changes of
viewpoint: frames, coordinates, phase space, configuration space, the Lagrangian's level sets, Hamiltonian flow,
symplectic area, Minkowski diagrams, curvature, gauge connections and holonomy, fibre bundles, Hilbert-space
geometry, the Bloch sphere, renormalisation-group flow. Pages use:
- interactive applets: a slider over a parameter, a dragged initial condition, a frame boosted live;
- embedded runs of the engine's presets, and the films;
- 3D figures that rotate;
- toggles between the historical and the modern notation;
- collapsible derivations;
- hover definitions from the term ledger.
Every figure is checked by a screenshot read before it lands.

## 7. The book drives the engine

Each chapter lists the presets it needs, the historical apparatus and the simulations its arguments call for. Those
go to the language and engine lanes as new presets, and as new core or derived parts where the language lacks them.
A chapter is finished when its presets run.

## 8. How it is built

- **Phase 0, foundations (first):**
  - the new OUTLINE (parts, chapters, sections);
  - a notation table and a list of terms, kept by the editor for consistency (never a writing device);
  - papers.json seeded from the docx and the dossiers;
  - the thread map: where each thread appears and is repainted;
  - STYLE.md rewritten to section 5;
  - a build check for leaked `$` and broken math.
- **Phase 1:** the Prologue and Part I, chapter by chapter, on the bones of Chapters 1–8. One Opus lane per chapter
  (the book stays ours, Opus at high effort). Each chapter goes through four steps:
  1. research (sources, papers.json, our dossiers);
  2. a draft;
  3. figures and applets;
  4. a review against the rules, with the checkers and a screenshot read of every page.
  Each chapter goes to the owner when its part is done.
- **Phases 2 to 9:** the parts in order. Parts VII to IX are new writing and are the largest.

**Cost and pace, honestly:** this is the largest item in the project. At the current usage limits, expect about one
chapter a day, so months for the whole book, in parallel with Track A of the product plan. Part I comes first and is
shown before the rest proceeds.

## 9. Engine questions raised with this plan

- **Bodies with extent.** The engine has:
  - point particles;
  - rigid bodies with shapes (disc, ball, ring, box, dumbbell, lumped rod; in 3D, ellipsoids with inertia tensors and
    quaternion orientation);
  - contact between boxes and balls;
  - continua on grids (fluids, fields);
  - spring lattices.

  It lacks arbitrary geometry, deformable solids, and contact between arbitrary shapes. Plan, in the action form:
  - a `shape` row with constructive solid geometry (union, intersection and difference of primitives, extrusion,
    revolution, polygons and meshes);
  - material properties (density, possibly varying; elastic moduli; μ; e; charge density);
  - the compiler computes mass, centroid and inertia tensor by exact integration in intervals;
  - contact between convex pieces (GJK and EPA, with margins that keep the enclosure proven);
  - deformable bodies as an elastic Lagrangian density on a finite-element mesh, with the rigid body as its limit
    (the idealization edge c_sound → ∞).
- **Advanced simulation for gauge theories and the Standard Model.** What can be built honestly:
  - lattice gauge theory with Wilson's action for U(1), SU(2) and SU(3) on small lattices: Monte Carlo, Wilson loops,
    the string tension and confinement;
  - gauge–Higgs models (the Higgs mechanism on a lattice);
  - classical real-time Yang–Mills on a lattice;
  - symmetry breaking as a field rolling in a Mexican-hat potential;
  - tree-level calculators (e⁺e⁻ → μ⁺μ⁻, the Schwinger term of g−2, running couplings, W and Z masses from the
    electroweak parameters);
  - three-flavour neutrino oscillation.

  Hadron masses from first principles are beyond a from-scratch lattice on one machine; the book says so and shows
  the method on toy lattices. Gauge fields are drawn as connections, with holonomy round plaquettes.
