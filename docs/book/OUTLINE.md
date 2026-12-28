# The book's outline (Phase 0 of the rewrite, owner note 175)

This is the working plan of the rewrite in `docs/project/plans/book_rewrite.md`. It replaces the outline of
2026-10-17. The structure is the roadmap of nine periods in `~/Desktop/book suggestions/` and the paper map of
"physics book realignment.docx". `docs/book/STYLE.md` says how the book reads. `docs/book/papers.json` holds every
paper named here, by its id; `docs/book/notation.md` holds the symbols and the terms.

How to read an entry:

- A chapter line gives its number, its title, the problem it opens on, and the current chapters it is built from.
- A section line gives what the section develops, then `P:` the papers (ids of `papers.json`), then `M:` the
  mathematics that enters there for the first time. `M: —` means no new mathematics.
- `[C]` marks a computing interlude. The computing thread runs beside the physics and each interlude stands where the
  chapter before it has made the computation needed.
- `↻` marks a repainting: an earlier concept restated in the new framework, where the argument needs it.

Figures (owner, 2026-12-25): every figure a chapter plans is computed from geometry or from a run and drawn as SVG
or as an applet, plain and exact as in a journal or in Feynman, Purcell or Arnold. No bitmap images, no stock
pictures, no decoration (glows, gradients, icons). A historical apparatus is redrawn from its source's dimensions.

Chapter numbers run through the whole book (1 to 66). The build keeps its current plan (`docs/book/src/book.md`)
until each rewritten chapter replaces its old pages.

## Counts

| | Chapters | Interludes [C] |
|---|---|---|
| Prologue | 2 | 0 |
| I Mathematical nature | 8 | 1 |
| II Mechanics becomes analytical | 11 | 4 |
| III Heat and energy | 4 | 1 |
| IV Molecules and probability | 5 | 1 |
| V Fields, waves and matter | 7 | 1 |
| VI Relativity and early quanta | 10 | 0 |
| VII Quantum mechanics | 6 | 1 |
| VIII Relativistic and quantum fields | 5 | 0 |
| IX Modern physics | 8 | 1 |
| Total | 66 | 10 |

## The long arcs (the map's cross-period routes)

| Arc | Leaves | Arrives |
|---|---|---|
| Hamiltonian mechanics → statistical mechanics → quantum mechanics | Ch 21 | Ch 29, 46, 49 |
| Fourier → electromagnetic waves → wave mechanics | Ch 22 | Ch 35, 44, 50 |
| Faraday and Maxwell → Lorentz and Einstein | Ch 34–35 | Ch 38–39 |
| Spectroscopy → old quantum theory → quantum mechanics | Ch 36 | Ch 46–50 |
| Molecular theory → Brownian motion | Ch 26 | Ch 30 |
| Quantum mechanics → QED and particles | Ch 52 | Ch 54–60 |
| Hamilton–Jacobi ↔ optics (dashed) | Ch 21 | Ch 48, 50 |
| Poisson brackets → commutators (dashed) | Ch 21 | Ch 49 |
| Classical probability → statistical physics (dashed) | Ch 27 | Ch 61–62 |

## The threads that are repainted

A thread is taken up where the argument reaches it. The table is for the editor; it is never a section.

| Concept | Repainted in |
|---|---|
| Momentum | impetus and Descartes' quantity of motion Ch 7; Newton's mv Ch 9; vis viva dispute Ch 13; ∂L/∂q̇ Ch 18; canonical p Ch 21; γmv Ch 39; mv + qA Ch 35, 54; −iħ∇ Ch 50; field momentum T⁰ⁱ Ch 40, 55 |
| Energy | vis viva Ch 13; potential Ch 19; conservation of energy Ch 24; Hamiltonian Ch 21; E = mc² Ch 39; Noether Ch 41; quanta Ch 44; zero-point energy Ch 45, 55 |
| Action | Maupertuis Ch 18; Hamilton's principal function Ch 21; quantum conditions Ch 46; Dirac–Feynman phase Ch 57; Wilson's lattice action Ch 61 |
| Symmetry | Galileo's ship Ch 6; Huygens' boat Ch 7; Noether Ch 41; groups in quantum mechanics Ch 51; gauge Ch 58; breaking Ch 60 |
| Field | lines of force Ch 34; Maxwell's field Ch 35; metric Ch 41; quantized field Ch 55; gauge connection Ch 58 |
| Probability | error law Ch 2, 19; Maxwell's distribution Ch 27; Boltzmann's W Ch 28; ensembles Ch 29; Born's rule Ch 50; lattice weights Ch 61 |
| Measurement | least count Ch 2; Tycho's arcminutes Ch 3; least squares Ch 19; σ verdicts throughout; von Neumann's measurement Ch 52; Bell tests Ch 65 |
| Geometry | Euclid Ch 1; conics Ch 4; Descartes' coordinates Ch 6; phase space Ch 21; Minkowski Ch 40; Riemann Ch 41; Hilbert space Ch 52; bundles Ch 58 |

## Prologue. Number and measure

From the current Chapter 1, cut hard: what the reader needs, no computing (the machine's numbers move to Interlude A).

### 1. Number and ratio

Opens on: a clay tablet that gives √2 to six decimal places, and a proof that no ratio of whole numbers gives it.
From: Ch 1 (the reals, in part); new.

- 1.1 Counting in sixties. Place value, reciprocal tables, the √2 of YBC 7289. P: neugebauer1945. M: place-value
  arithmetic, sexagesimal fractions.
- 1.2 The incommensurable. The diagonal and the side; the proof by even and odd. P: euclid_elements. M: proof by
  contradiction.
- 1.3 Eudoxus' proportion. Equal ratios defined for magnitudes that have no common measure. P: euclid_elements
  (Book V). M: the theory of proportion (Dedekind's cut is its modern form, shown in a collapsed proof).
- 1.4 Archimedes' circle. 3 10/71 < π < 3 1/7 by inscribed and circumscribed 96-gons: the first enclosure of a
  number between proven bounds. P: archimedes_circle. M: exhaustion; bounds.
- 1.5 The lever. Equilibrium of planes, the law of the lever from symmetry postulates. P: archimedes_planes. M: —

Written 2026-12-25: `docs/book/src/prologue-1-number-and-ratio.md` (built as Prologue 1, key P1, until the
renumbering makes it Chapter 1), figures `tools/book_figures/pro1.py`, research in `docs/book/dossiers/P1.md`.

Presets and worlds the chapter needs:

| World | What it shows | State |
|---|---|---|
| `worlds/book/ARCHIMEDES_LEVER.scene` | 3 kg at 2 m against 2 kg at 3 m on a weightless beam in the Earth's pull, the Lagrangian formed by the compiler from the places: the beam stays level | written, runs |
| `worlds/book/ARCHIMEDES_LEVER_TIPPED.scene` | the same with 3.03 kg: the heavier end falls 0.1 m at 2.261 514 7 s, against 2.261 517 0 s from the closed form for a uniform pull | written, runs |
| INCOMMENSURABLE_LEVER | weights √2 kg and 1 kg at arms 1 m and √2 m (Prop. 7): balances, and tips for any rational weight near √2 | to write |
| HEAVY_BEAM_LEVER | a beam with its own mass pivoted off its centre, the beam's weight acting at its centre of gravity (Props. 4 to 8) | to write |
| ARCHIMEDES_POLYGONS | the enclosure of π from inscribed and circumscribed n-gons, n = 6 to 6 × 2¹⁰, on the engine's outward-rounded arithmetic, beside Archimedes' figures | to write |

Primitives the language lacks for them:

- a pivot row for a body with extent (a hinge at a stated point of a rigid body, fixed to the ground), so that a lever
  or a beam balance is written without naming the angle coordinate by hand;
- a report of a quantity's extreme over a run (the largest |θ| of a beam that should stay level), in place of a watch
  that never fires;
- a program that computes and prints enclosures with no world (Archimedes' polygons, the side and diagonal numbers),
  or the rule that such a computation is a book figure and no world.

### 2. Measure and its error

Opens on: Eratosthenes' Earth, 250 000 stadia, and the question of how wrong it may be. From: Ch 1; Appendix C.

- 2.1 A quantity is a number and a unit. Units of length and time from the stadion to the SI of 2019. P: si2019.
  M: dimensional analysis.
- 2.2 The least count. An instrument's resolution and what it bounds. P: —. M: intervals.
- 2.3 Eratosthenes, Aristarchus, Hipparchus. Size of the Earth, distances to the Moon and Sun, with the errors of
  the method. P: aristarchus_sizes, eratosthenes_cleomedes. M: chords (Hipparchus' table).
- 2.4 Carrying an error through a computation. Bounds through sums, products, quotients; the standard uncertainty
  and its rules. P: gum2008. M: propagation by bounds; first-order propagation shown as a limit later (Ch 11).
- 2.5 The verdict. Agreement within 3σ, disagreement beyond 5σ, undecided between. P: —. M: —

Written 2026-12-25: `docs/book/src/prologue-2-measure-and-its-error.md` (Prologue 2, key P2), figures
`tools/book_figures/pro2.py`, research in `docs/book/dossiers/P2.md`. Section 2.3 is titled "The Earth, the Moon and
the Sun" and holds Eratosthenes, Aristarchus (Prop. 7, both bounds worked) and Hipparchus (through Pappus). The
standard uncertainty and the verdict are worked on Kater's twelve runs of 1818 (`KATER`), the one dataset with
repeated readings at hand; the chords of Hipparchus' table wait for Chapter 3, where Ptolemy's table is read.

Presets and worlds the chapter needs:

| World | What it shows | State |
|---|---|---|
| ERATOSTHENES_SHADOWS | the Sun and a spherical Earth, gnomons at Syene and Alexandria at noon on the solstice: the shadow angle 7.2° from an arc of 1/50, and its change with the Sun's finite distance | to write |
| HALF_MOON | the Sun, the Earth and the Moon run from an ephemeris; at each quarter the angle at the Earth, 89.85° on the mean, against Aristarchus' 87° | to write |
| HIPPARCHUS_ECLIPSE | the eclipse total at the Hellespont and four fifths at Alexandria: the Moon's distance from the two fractions | to write |
| KATER_PENDULUM | Kater's reversible pendulum: equal periods from the two knife edges give the length of the seconds pendulum; the record `KATER` as the check | to write |

Primitives the language lacks for them:

- light as straight rays from a distant source and the shadow a body with extent casts on a surface (a gnomon on a
  planet at a stated latitude, the shadow of a sphere on a sphere for an eclipse);
- initial conditions read from an ephemeris (JPL) for the Sun, the Earth and the Moon;
- a watch on an angle between three bodies (the Moon at quarter) and observer sites fixed on a turning planet;
- a pivot at a point of a rigid body (a knife edge) and a weight that slides along a body, for Kater's pendulum.

Interlude A (numbers in a machine, outward rounding) stays where this outline puts it, after Chapter 5: the Prologue's
argument uses enclosures in exact fractions and needs no machine. Until Interlude A is rewritten, the old Chapter 1
(`01-numbers.md`), whose machine-number sections it will absorb, stays in the build beside the Prologue.

## Part I. Mathematical nature (ancient astronomy to Newton)

### 3. The heavens before the telescope

Opens on: the planets' retrograde loops, and the 8 arcminutes that Ptolemy's model and Tycho's record disagree by.
From: new.

- 3.1 Ptolemy's models. Deferent, epicycle, equant; how well they fit. P: ptolemy_almagest. M: plane trigonometry by
  chords.
- 3.2 Copernicus' rearrangement. The Sun at the centre; the planets' order and relative distances follow from
  geometry. P: A1. M: —
- 3.3 Tycho's record. Instruments, a precision of about 1′–2′, the nova of 1572 and the comet of 1577. P: A2.
  M: —

Presets (written: `docs/book/src/03-the-heavens-before-the-telescope.md`). Each a world computed from its laws, the
closed form or the historical figure printed beside the run as a check:
- MARS_ELLIPSE_AND_EQUANT (runs): the Sun and Mars under gravitation from Tycho's opposition I; Kepler's twelve places.
- MARS_RETROGRADE_1580 (needed): the Sun, the Earth and Mars under gravitation, August 1580 to February 1581, Mars's
  direction seen from the Earth against the stars; the stations (11 October, 24 December) and the 17.4° arc as checks.
- PTOLEMY_MARS (needed, historical apparatus, opt-in kinematic layer): deferent, equant and epicycle with the
  *Almagest*'s numbers (R 60, e 6, r 39;30), set beside the gravitational run of MARS_RETROGRADE_1580; the best fit
  over 1580–1600 (rms 0.30°, largest 1.26°) as the check.
- TYCHO_NOVA_PARALLAX (needed): a star at the Moon's distance and one at the fixed stars, seen from Hven (56° N) over
  a day; the 57′ shift against Cassiopeia as the check.
- MURAL_QUADRANT (needed, historical apparatus): the quadrant of radius 194 cm with transversal dots, a star's
  meridian altitude read with refraction; 1′ = 0.564 mm on the limb.

### 4. Kepler's orbits and Galileo's telescope

Opens on: Mars' orbit, which no circle fits to Tycho's precision. From: Ch 7 (Kepler's laws, in part).

- 4.1 Astronomia nova. The war on Mars, the area law, the ellipse. P: A3. M: conic sections (Apollonius); area
  by triangles.
- 4.2 Harmonices mundi. The third law, T² ∝ a³, in Kepler's own proportion and in modern form. P: A3. M: —
- 4.3 Sidereus nuncius. Jupiter's moons, the Moon's mountains, the phases of Venus. P: A4, kepler1610. M: —
- 4.4 The Rudolphine Tables. The test of a theory by its predictions. P: A2. M: logarithms (Napier 1614, used by
  Kepler). P: napier1614.

Presets (written: `docs/book/src/04-keplers-orbits-and-galileos-telescope.md`):
- MARS_ELLIPSE_AND_EQUANT (runs): the equant's gap from the gravitational orbit, 6′–9′ at the octants.
- MERCURY_ELLIPSE (runs): equal areas from gravitation; r v the same at both apsides.
- KEPLER_THIRD_LAW (runs): the six planets under mutual gravitation beside Kepler's table of 1619.
- GALILEOS_MOONS_1610 (runs): Jupiter's moons from JPL's places of 7 January 1610 under Jupiter's gravitation.
  Needed: extended to 2 March 1610, so that every night of the *Sidereus nuncius* is checked, not only those to 16 January.
- EARTH_ORBIT_FROM_MARS (needed): Kepler's triangulation of the Earth's orbit from Mars at one point every 687 days.
- VENUS_PHASES_1610 (needed): the Sun, the Earth and Venus under gravitation, autumn 1610 to spring 1611; lit fraction
  and apparent diameter seen from the Earth, beside Ptolemy's epicycle (never half lit).
- LUNAR_MOUNTAIN_SHADOW (needed): a sunlit sphere with a peak of 5 miles in Galileo's units, rays traced; the lit
  summit 1/20 of the diameter beyond the terminator.
- MERCURY_TRANSIT_1631 (needed): the Sun, the Earth and Mercury under gravitation on 7 November 1631, Mercury's path
  across the Sun seen from Paris; Gassendi's report (Rudolphine 14′, Copernican tables 5°) as the check.

### 5. Falling

Opens on: folio 107v, a ball rolled down an inclined plane, distances in punti. From: Ch 2.

- 5.1 The mean-speed rule. Merton and Oresme, before Galileo. P: oresme_configurations. M: Oresme's diagram of a
  quality (area as distance).
- 5.2 The inclined plane. Galileo's data, the odd numbers, distances as the squares of times. P: galileo_ms72, A5.
  M: proportion only.
- 5.3 Discorsi, Day 3. The theorems on naturally accelerated motion, in Euclidean proportion. P: A5. M: —
- 5.4 Riccioli's drops. Pendulum-timed falls from towers. P: riccioli1651. M: —
- 5.5 The odd numbers as a difference table. The first and second differences of a sequence of distances. P: —.
  M: finite differences.

Presets (written: `docs/book/src/05-falling.md`; research `docs/book/dossiers/05.md`; figures
`tools/book_figures/part1_fall.py`). Each a world in `worlds/book/`, written from its laws, the closed form and the
historical figure beside the run:
- GALILEO_INCLINED_PLANE (runs): Drake's plane, 60 punti in 2100, a ball rolling without slipping from a coordinate
  and its spin energy; the eight folio distances passed at 0.556, 1.104, … 4.443 s, beside (5/14) g (h/l) t².
- GALILEO_CHORDS (runs): three beads on wires of a 2 m circle, diameter and chords at 30° and 60°; 0.638 218 s each,
  beside √(2D/g).
- RICCIOLI_ASINELLI (runs): 280 Roman feet at 0.296 m and 0.312 m; 24.65 and 25.31 strokes beside 26 ± 0.58.
- GALILEO_1638_PLANE (needed): the board of 12 cubits raised 1 and 2 cubits, the water clock as a draining vessel;
  the quarter channel in half the time as the check.
- GALILEO_NAIL_PENDULUM (needed): the pendulum of the Third Day with nails at E and F; every arc ending on CD, and
  the thread that leaps over a low nail.
- RICCIOLI_AIR (needed): the hollow 10-ounce and the solid 20-ounce ball from 280 feet with a drag term; the 15 feet
  of class IV as the check.

Primitives the chapter's worlds needed and the language lacks (found 2026-12-26):
- `ask` of a body of an action world at a time fails (KeyError in the trace); a coordinate cannot be read at a time
  ("reading with no axis"); the runs use watches on places instead.
- A moment in `ask` must be a literal time (E407), so "the time of the first beat times n" cannot be written.
- A step of 0.0005 s over 4.5 s on the rolling ball refuses with E801; 0.002 s runs.
- `step 1 / 6 s` reads as 1/(6 s) (E401); a step of a sixth of a second must be written as a decimal.
- ~~A run cannot hand its end state to another world (the ramp of folio 116v into the flight from the table).~~ Built
  (f8a46f747, `start from WORLD at MOMENT`, rule 6.4.6).
- A body named with a space cannot be reached by a line of an action world (E801); a prescribed `place = (… t …)` needs
  a `mass` although nothing uses it (E605).

[C] Interlude A. Numbers in a machine. Binary64, rounding to nearest, error-free transformations, outward rounding,
and the interval that holds the true value. A stepped fall checked against Galileo's rule. From: Interlude A; Ch 1
(the computer as an instrument); Ch 2 (the first integrator); Appendix A.

Written: `docs/book/src/interlude-a-numbers-in-a-machine.md` (2026-12-26; research `docs/book/dossiers/IA.md`;
figures `tools/book_figures/inta.py`, the new `stepped_fall_rounding` and four reused; runs
`tools/book_figures/inta_runs.py` into `inta_runs.json`). Sections: binary64 and the spacing (the tenth, 9.80665,
1 au + 10 μm), rounding to nearest (the four steps of an addition, 0.1 + 0.2 counted in spacings, the product g dt),
error-free transformations (the lemma, Dekker's Fast2Sum from his ALGOL, TwoSum, TwoProduct), outward rounding
(Sunaga, Moore; directed rounding from TwoSum's sign), the stepped fall (Chapter 5's recipe in binary64, exactly and
in enclosures, at 0.1 s and 1 ms; Kahan's compensated summation of the speed and the distance; the odd numbers; the
growing pull's first-order excess 12k, 60k, 168k). Left for a later pass: the dot product and the length (Ogita, Rump
and Oishi's Dot2), which the old interlude had.

Presets (each a world in `worlds/book/`):
- STEPPED_FALL (runs): a ball from rest 100 m up in the planet's pull, stepped at 1 ms with enclosures; the distances
  at 1 to 4 s and the quotients of each second's distance by the first, 3.000003083, 5.000015413, 7.000043157,
  beside Galileo's 3, 5, 7 and the first-order excess of a pull that grows with descent.
- STEPPED_FALL_FAR (needed): the same fall with the positions measured from an origin 1 au away, where each step's
  rounding is set by the spacing at 1 au; the world language has no switch for the origin of the numbers it stores.

Primitives the interlude's worlds needed and the language lacks (found 2026-12-26):
- A run cannot be told to step in plain binary64 without enclosures, so the recipe's plain arithmetic is shown by
  the figure module beside the run, not by a second run.
- An answer of `ask` reports the enclosure of the whole run (method and rounding together); the rounding's share
  cannot be asked for separately.

### 6. Space and projectiles

Opens on: folio 116v, balls launched from a table, the landing distances in punti. From: Ch 3.

- 6.1 Galileo's ship. Motion shared is no motion; the first statement of relativity. P: A5 (Dialogo). M: —
- 6.2 Composition of motions. Horizontal uniform, vertical accelerated; the parabola. P: A5 (Discorsi Day 4),
  galileo_ms72. M: the parabola as a conic.
- 6.3 Descartes' coordinates. A path as an equation; the x–t graph against the x–y path, said and drawn.
  P: descartes1637. M: coordinates; analytic geometry.
- 6.4 Position as a vector. Displacement, origin, the independence of axes; the metric of space and taxicab space as
  the alternate. P: —. M: vectors (as directed segments, with Stevin's parallelogram). P: stevin1586.

Presets (written: `docs/book/src/06-space-and-projectiles.md`; research `docs/book/dossiers/06.md`; figures
`tools/book_figures/part1_fall.py`):
- GALILEOS_FOLIO_116V_FLIGHTS (runs, `worlds/tier1/`): ten balls leave a table 828 punti high, a mid-motion start
  with the speeds of rolling and of sliding from the five heights; every ball at the floor in [0.3980, 0.3985] s;
  √(20hH/7) beside 800, 1172, 1328, 1340 and 1500 punti.
- GALILEO_SHIP_MAST (runs): a ship's place prescribed at 3 m/s, a stone let go from the masthead with the ship's
  velocity and one with none; deck at 1.427 s for both, the first over the foot of the mast to 1.8 μm (the planet's
  pull toward its centre), the second 4.281 m astern.
- TAXICAB_THROW (needed): the throw of 116v under `bend A1.26 manhattan` with the planet's pull, so that the bent
  length reaches a law of distance.
- GALILEO_116V_RAMP and GALILEO_116V_FLIGHT (runs): the throw from 1000 punti in two worlds, the second started from
  the first at its watch `leave` (rule 6.4.6); the ball leaves the edge at 3.6314 m/s against √(10 g h/7), falls
  828 punti in 0.398138 s and lands 1538.09 punti out, beside the closed form √(20 hH/7) = 1538.06 and Galileo's 1500.
  The ramp is one curve that ends level; a contact that carries the ball over the edge of a ramp of plane and table is
  still needed for the deflector's loss.

### 7. Collisions and the quantity of motion

Opens on: Descartes' seven rules of impact, six of them wrong. From: Ch 6.

- 7.1 Impetus and quantity of motion. Buridan's impetus; Descartes' size × speed. P: buridan_questions,
  descartes1644. M: — ↻ momentum.
- 7.2 The Royal Society's call of 1668. Wallis, Wren, Huygens. P: wallis1668, wren1668, huygens1669. M: —
- 7.3 Huygens' boat. The rule of impact from relativity: the collision seen from a moving boat. P: huygens1703motu.
  M: — ↻ symmetry.
- 7.4 What is conserved. Signed quantity of motion; vis viva in elastic impact (Huygens' rule). P: huygens1669.
  M: —

Presets (written: `docs/book/src/07-collisions-and-the-quantity-of-motion.md`; research `docs/book/dossiers/ch07.md`;
figures `tools/book_figures/part1_motion.py`, from runs reduced by `part1_motion_runs.py`). Each a world in
`worlds/book/`, written from its laws, the closed form beside the run:
- DESCARTES_RULES_BY_CONTACT (runs): Descartes's seven cases under a repulsion U = 1 J (0.1 m/r)¹²; Huygens's rule
  met to 3 × 10⁻¹³ m/s; Descartes's answers printed beside.
- HUYGENS_BOAT (runs): Proposition I as the boat and the bank see it, one law for both pairs.
- HUYGENS_INVERSE_SPEEDS (runs): Proposition VIII, 3 kg at 1 m/s against 1 kg at 3 m/s.
- HUYGENS_INTERPOSED (runs): Proposition XIII, 1.2 against 4/3 m/s through the mean proportional.
- WALLIS_SOFT_BODIES (runs): cohesion and a Rayleigh dissipation; C/(1 + m) = 1 m/s, 4 J dissipated.
- WREN_ROOKE_PENDULUMS (needed, historical apparatus): two balls hung as pendulums, released from measured arcs, the
  experiment the Society saw; no numbers survive in print, so the run is the check of the setup only.
- HUYGENS_BOAT_MOVING (needed): the same world written with a moving boat as a frame, once the language has frames.

Primitives the chapter's worlds needed and the language lacks (found 2026-12-26):
- `ask` on a body of an action world fails (KeyError in `simulation/answers._samples`); the runs are read from the
  action system's trajectory instead.
- `watch` cannot name a coordinate of an action world (E801); the C backend refuses `larger`.
- The planet's centred and oblate forms do not reach action worlds; Chapter 8 writes the Earth's potential itself.

### 8. Circular motion and the pendulum

Opens on: a pendulum clock that keeps time at sea only if its period does not depend on the swing. From: Ch 3
(curvature, v²/r, evolutes); Ch 13 (the pendulum, in part).

- 8.1 Centrifugal force. Huygens' v²/r, by geometry. P: huygens1703centrifuga. M: —
- 8.2 The cycloid is isochronous. Horologium oscillatorium, Part II. P: A6. M: tangent constructions.
- 8.3 Evolutes and curvature. The radius of curvature, Part III. P: A6. M: curvature of a plane curve (geometric).
- 8.4 The pendulum and g. Period of the simple pendulum; Richer's clock at Cayenne. P: A6, richer1679. M: —

Presets for Chapter 8 (2026-12-26), each a world in `worlds/book/`, written from its laws, the closed form beside the
run:
- HUYGENS_THEOREM_V (runs): a ball hung on a spring and a ball whirled on an equal spring at the speed of a fall
  through half the radius; equal stretches, g/k, to one part in a million.
- CYCLOID_AND_CIRCLE (runs): four bobs on a cycloid and four on a circle from 5 to 85 degrees; the cycloid's times
  equal to 4 × 10⁻⁸ s, the circle's on the elliptic integral.
- SECONDS_PENDULUM_{PARIS,CAYENNE}_{SPHERE,OBLATE} (runs): Huygens's length on the turning Earth, round and
  flattened (J₂), written in the frame of the stars; Paris less Cayenne 0.852 and 1.303 lines against Richer's 1.25.
- HUYGENS_CHEEKS (needed): a bob on a thread wrapping on two cycloidal cheeks, the thread's contact found by the
  solver from a one-sided constraint; the run's swing time against the cycloid's.
- HUYGENS_CLOCK_AT_SEA (needed, historical apparatus): a pendulum whose point of suspension rolls with a ship; the
  rate's change with the roll for a circle and for the cheeks.
- CONICAL_PENDULUM (runs, 2026-12-27): Huygens's conical pendulum of Part V, three bobs on circles of 0.1, 0.3 and
  0.6 m in the bowl y = (x² + z²)/(2p), p = 0.5 m: periods 1.417764740, 1.417764753 and 1.417764823 s against
  2π√(p/g) = 1.417764794 s (the spread of 6e-8 is the pull's fall with height); the three angles drawn as one curve.
- RICHER_IRON_RULE (needed, breakdown): the iron rule's expansion with temperature as a second law in the same world.

Primitives the chapter's worlds needed and the language lacks (found 2026-12-26):
- A constraint written as `constraint ... = ...` makes an action world step at 0.24 s a step; the worlds are written
  in coordinates with `place =` expressions.
- A world of eight coordinates steps at about 0.2 s a step by the fourth-order Runge–Kutta rule; the implicit midpoint
  rule did not converge in 30 minutes on the cycloid world.
- The implicit midpoint rule fails to converge when the ground moves at 460 m/s (the turning Earth); the runs choose
  the Runge–Kutta rule per system from Python, which the language cannot yet say.
- The planet's centred and oblate forms do not reach action worlds; the seconds-pendulum worlds write the Earth's
  potential, with J₂, themselves.
- A one-sided contact of a thread with a curve (the cheeks) is not yet a primitive.

### 9. Newton's laws

Opens on: a body left alone; what "alone" means. From: Ch 4; Ch 6 (third law).

- 9.1 Definitions and Axioms. Quantity of matter, quantity of motion, impressed force; the three laws as Newton wrote
  them. P: A7. M: — ↻ momentum (mv).
- 9.2 First and last ratios. Lemma I and the limits of the Principia. P: A7. M: Newton's geometric limits.
- 9.3 Mass, weight, and the pendulums of Book III. Equality of the two masses to 1 in 1000. P: A7. M: —
- 9.4 Frames. Corollary V (Galilean relativity); the rotating bucket; the frame that is not inertial and its
  fictitious forces. P: A7. M: —
- 9.5 The third law. A pair that cannot push itself along; Newton's collision experiments. P: A7. M: —

Presets (written: `docs/book/src/09-newtons-laws.md`; research `docs/book/dossiers/ch09.md`; figures
`tools/book_figures/part1_newton.py`, from runs reduced by `part1_newton_runs.py`). Each a world in `worlds/book/`,
written from its laws, the closed form and the historical figure beside the run:
- NEWTON_PENDULUMS_BOOK_III (runs): wood, gold, and gold with its weight 10⁻³ above its matter, on threads of 11 feet
  with an equal air drag; wood and gold keep one period, 3.672 127 s, to 2 × 10⁻⁹ s; the bent gold gains 1.8347 ms a
  going and returning, half a period in 61 minutes, Newton's thousandth.
- NEWTON_COLLISION_PENDULUMS, NEWTON_COLLISION_PENDULUMS_MEETING (runs, 2026-12-27): balls of wool on threads of 10
  feet with a contact spring and friction, the air, and a lone ball for Newton's fourth part of RV; 1.995 and 7.006
  parts against Newton's 2 and 7, −2.090 and 7.981 against −2 and 8; read by the chords, 2.23 and 7.08, inside his 3
  inches. Run by the emitted Runge–Kutta step on doubles (`tools/book_figures/emitted_runs.py`): the enclosed run
  stops in the stiff contact.
- TWO_GLOBES, TWO_GLOBES_TURNING (runs, 2026-12-27): the two globes of the scholium to the definitions, a cord of
  10 000 N/m turning at 1 and 2 rad/s; the stretch 5.000 25 × 10⁻⁵ m and 2.000 40 × 10⁻⁴ m against
  m ω² L/(2k − m ω²); in axes turning with the pair the globes stay at rest to 6 × 10⁻¹⁶ m.
- TURNTABLE_FREE_PUCKS (runs): two free pucks in axes that turn at 33⅓ turns a minute (`frame turning`); the one let
  go on the table runs straight among the stars to 2 × 10⁻¹⁴ m, r₀√(1 + ω²t²).
- NEWTON_BUCKET (needed): the vessel of the scholium to the definitions, water whose free surface the run finds,
  flat at first and concave once the water turns; needs a fluid with a free surface and a vessel that turns about its
  own axis in three axes.
- NEWTON_LODESTONE_AND_IRON (needed): the lodestone and iron floating in vessels on still water, a magnetic pull
  between them and the water's drag; the pair at rest at last.
- NEWTON_OVERTAKING_RELEASE and NEWTON_OVERTAKING (runs, 2026-12-27): the third case of the scholium, 14 parts
  overtaking 5: A swung alone until B's release (the difference of the quarter swings, 0.13897 s), then both, by a
  chained run (rule 6.4.6); after the blow A rises to the chord 5.0008 feet and B to 13.9997, against Newton's 5 and
  14 within his 3 inches.
- ACCELERATED_CABIN (needed): Corollary VI, a cabin whose every body is urged alike along parallel lines.

Primitives the chapter's worlds needed and the language lacks (found 2026-12-26):
- ~~`exp` of a large negative argument is refused (A9.5: e^−5465 lies beyond binary64), so a contact softened by
  log(1 + exp(x/s)) cannot be written; the worlds use the algebraic ramp (x + √(x² + s²))/2.~~ Fixed (3c93d08d1, rule 5.7).
- ~~A dissipation `1/3 * c * norm(B.v)^3` stops with a division by zero when a body is at rest (the derivative of the
  norm at zero); an exponent must be an integer (E217), so (𝐯·𝐯)^{3/2} cannot be written. The worlds start every
  pendulum with a rate of 10⁻⁹ rad/s.~~ Fixed (c3ad4bffb, rules 5.3 and 6.3.9); the emitted step still holds no corner at rest.
- ~~A body or coordinate named A, B, C or c collides with a unit or a constant (ampere, coulomb, the speed of light) and
  is refused with E200 messages that do not say so.~~ Fixed (aee237186, rule 3.6).
- `frame turning` turns in a plane (two axes) or with a planet's ground; a vessel turning about its own upright axis
  in three axes cannot be written with it.
- ~~A gravitational mass apart from the inertial mass has no slot; the pendulum world writes it into the potential.~~
  Fixed (rule 6.3.10, A5.48): `gravitational_mass`; EOTVOS_TORSION_BALANCE and NEWTON_PENDULUMS_BOOK_III use it.
- ~~A body cannot be held and let go at a later time (a pendulum released after another); the meeting world starts the
  struck ball part way up its swing, its state found from the elliptic integral.~~ Written with a chained run (rule
  6.4.6): NEWTON_OVERTAKING lets B go from the state of a world that swung A alone.
- A world of three angles with a contact steps at about 90 ms a step by the fourth-order Runge–Kutta rule on the
  reference engine; the emitted step does it in 0.2 s for 30 000 steps, but its run in intervals widens through the
  stiff contact (and through a stiff cord turning, TWO_GLOBES) until a root of a range below zero stops it.
- `frame turning` is not emitted (NotEmitted "the term turning frame"); TURNTABLE_FREE_PUCKS and TWO_GLOBES_TURNING
  run on the reference engine.

### 10. Universal gravitation

Opens on: the Moon falls 1/3600 of an apple's fall in its first second. From: Ch 7.

- 10.1 De motu and Hooke's letter. The problem as posed in 1679–84. P: hooke1679, newton1684demotu. M: —
- 10.2 Central forces sweep equal areas. Book I, Propositions 1–3. P: A7. M: — (geometric limits).
- 10.3 The ellipse needs the inverse square. Proposition 11. P: A7. M: —
- 10.4 The Moon test and the third law. Book III. P: A7. M: —
- 10.5 Spheres attract as points. Propositions 71 and 74. P: A7. M: —

Presets for Chapter 10 (written: `docs/book/src/10-universal-gravitation.md`; research `docs/book/dossiers/ch10.md`;
figures `tools/book_figures/part1_gravity.py`, from runs reduced by `part1_gravity_runs.py`). Each a world in
`worlds/book/`, every pull a term of the action, the historical figure or the closed form beside the run:
- MOON_TEST (runs): the Sun, the Earth, the Moon from JPL's states of 7 January 1610 and an apple at the Earth's
  radius; the apple's 4.910 m in a second, the Moon's 1.523 mm, the ratio 3223.0 against (r/R)² = 3246.3, the gap the
  factor 1 + m/M and the Sun.
- MOON_MONTH (runs): the same three bodies through a sidereal month; the mean fall in a minute 15.113 Paris feet
  against Newton's 15 1/12 and Huygens's 15.096; the Earth's pull alone over the fall 1.002 82, Newton's ratio 1.005 63.
- CENTRAL_FORCES (runs): four bodies about one centre under the inverse square, a pull as the distance and the power
  2 4/243 (Props. 1, 10, 11, 45); equal areas for all; the apsides turn 3.002 degrees a turn near a circle.
- SHELL_ATTRACTS_AS_POINT_42, _162 (runs, written by `part1_gravity_shell.py`): a shell of point masses; the outside
  body follows a point twin to 3.7 parts in 10⁴, the inside body moves 0.52 mm where a central point would draw it
  1.33 m.
- PROP1_IMPULSES (needed): Newton's polygon as a world of impulses toward a centre at equal times, its triangles
  equal, and the polygon tending to the orbit of the continuous pull as the impulses grow more frequent.
- HOOKE_NEWTON_FALL_1679 (runs, 2026-12-27): a body let fall from a tower on the equator through a uniform Earth
  that offers no resistance, and through one that resists; within 3.5 m of Prop. 10's ellipse about the centre
  through the first turn, nearest 374 km from the centre, back after 5060.8 s; the resisted body's far points on
  R e^{−kt/2m} to 0.03 per cent, Newton's spiral.
- NEWTONS_MOUNTAIN (written, not yet in the text): the Earth and eight shots of 1 kg from a mountain 5 km high, from
  100.8 m/s to 1.01 times the speed of escape, every pull a term −GMm/r; the emitted step runs it in about 80 s.
  The figure of *De motu corporum liber secundus* (the System of the World) belongs with Prop. 1 or the Moon test.
- JUPITER_MOONS_THIRD_LAW (runs, 2026-12-27): Book III, Phenomenon I, Jupiter and the four moons under their mutual
  gravitation from circles at their mean distances: periods 1.76929, 3.55170, 7.15544 and 16.68482 days against
  Newton's 1 d 18 h 27 m 34 s, 3 d 13 h 13 m 42 s, 7 d 3 h 42 m 36 s and 16 d 16 h 32 m 9 s, within the model error of
  a point Jupiter (J2) and the moons' pulls on one another; T²/a³ of Io over Callisto's equal to 1e-3.
- EARTH_FIGURE_230_229 (needed): a turning, self-gravitating uniform fluid Earth relaxed to its figure, beside
  Newton's 230 to 229 (Book III, Props. 19–20) and the flattening of 1/298.26; needs a continuum on the general path.
- SHELL_SMOOTH (needed): the shell as a surface density on a grid instead of points, the inside pull falling with the
  grid's spacing.

Primitives the chapter's worlds needed and the language lacks (found 2026-12-26):
- An `anchor` takes no mass, so a fixed source is written as a potential term of each body it pulls; with no sum
  over a list of bodies, a shell of 162 points is 162 terms written out by a script.
- ~~`^` takes only an integer exponent; the power 1 + 4/243 is written with `exp` and `log`.~~ Fixed (c3ad4bffb, rule 5.3): `x^(247/243)` for a pure number.
- The fall from the tangent, the area swept and the angle of the apsides are reduced from the trajectory in Python;
  `ask` was not used on the action worlds (it fails on them, as Chapter 7 found).
- The Runge–Kutta rule is chosen per system from Python, as in Chapter 8.

## Part II. Mechanics becomes analytical

### 11. The calculus

Opens on: the brachistochrone, a challenge of June 1696 that geometric limits answer only case by case. From: Ch 2
(derivative and integral); new.

- 11.1 Fluxions. Newton's method of 1665–71, published late. P: newton1711analysi, newton1736fluxions. M: fluxions.
- 11.2 Leibniz's differentials. Nova methodus (1684), the integral (1686), the notation that lasts. P: leibniz1684,
  leibniz1686geometria. M: dy/dx, ∫; the fundamental theorem.
- 11.3 The Bernoullis and l'Hôpital. The first textbook; the brachistochrone and its five solutions. P: bernoulli1696,
  lhopital1696, newton1697epistola. M: — (the first variational problem).
- 11.4 Series. Taylor 1715; Euler's Introductio. P: taylor1715, euler1748introductio. M: power series; e, exp, sin as
  series; complex exponentials (Euler's formula).
- 11.5 The limit made rigorous. Cauchy's and Weierstrass's ε–δ, shown as the later proof of what the calculus used.
  P: cauchy1821. M: ε–δ limits (collapsed proofs).

Written 2026-12-26 (`src/11-the-calculus.md`, dossier `dossiers/ch11.md`), all five sections in a first draft; the
Latin of Bernoulli (1696, 1697), Leibniz (1684) and Newton's Rule I is given as standard histories print it and is
marked "Not read" in the dossier until read in the scans.

Presets for Chapter 11 (2026-12-26), each a world in `worlds/book/`, written from its laws, the closed form beside the
run:
- BRACHISTOCHRONE (runs): three beads from rest at A on the straight line, Galileo's quarter circle and the cycloid
  to B, 1 m lower and 1 m across, in the Earth's pull from its centre; 0.6382186, 0.5916524 and 0.5825922 s against
  the closed forms 2√(R/g), K(sin 45°)√(R/g) and φ_B √(a/g), each within 7 × 10⁻⁸ s.
- BRACHISTOCHRONE_FAMILY (runs, 2026-12-27 in the text): the cycloid and four wires bent from it by
  e (φ/φ_B)² (1 − φ/φ_B), e = ±0.1, ±0.2 m; excesses +0.0817, +0.3333, +0.0789, +0.3110 ms; even part of order e²,
  odd part of order e³, first-order coefficient −2.4 × 10⁻⁸ s/m, below the run's error.
- GALILEO_CHORDS_TWO_1, _2 and GALILEO_CHORDS_FOUR_1 to _4 (runs, 2026-12-27): Galileo's two and four inscribed chords
  of the quarter arc of a circle of 1 m, each chord a world started from the one before at its corner (rule 6.4.6),
  a free body keeping the time across the hand-overs: 0.598380 s and 0.592785 s against one chord's 0.638218 s and
  the arc's 0.59166 s, each run against its closed form to 1e-6 (written by `tools/book_figures/
  galileo_chords_worlds.py`). The cycloid beside them is BRACHISTOCHRONE.
- BERNOULLI_LAYERS (needed): a ray of light through layered glass whose index follows 1/√(2 g y), traced by the
  optics of a later tier through the general path, beside the bead on the cycloid.

Primitives the chapter's worlds needed and the language lacks (found 2026-12-26):
- A body's place written as a function of a coordinate whose speed vanishes at a point (the cycloid's cusp) gives a
  singular mass there; the bead starts at φ = 0.001 rad. An arc-length coordinate would need the inverse of the arc
  length, which the language cannot yet write.
- ~~The coordinates `s` and `c` are refused as names (they read as the second and the unit c); the world names them
  `along`, `turn` and `roll`.~~ Fixed (aee237186, rule 3.6).
- (Withdrawn 2026-12-27.) The language names an action world's rule by a line `integrator rk4` under
  `theory newtonian`; the runs set it from Python as well, to the same effect.

### 12. The equation of motion

Opens on: Newton's second law has no equation for a body moving in three dimensions. From: Ch 4 (in part); Ch 2
(the step).

- 12.1 Mechanica. Motion analytically, for a point. P: B1. M: ordinary differential equations.
- 12.2 F = ma in components. Euler's "new principle" of 1750. P: euler1752decouverte. M: vectors by components in a
  fixed basis.
- 12.3 Solving it. Integrals of motion; the projectile with drag. P: —. M: separation of variables.
- 12.4 Euler's method. The step, its error, halving dt. P: euler1768institutiones. M: — (the numerical integral).

Presets (written: `docs/book/src/12-the-equation-of-motion.md`; research `docs/book/dossiers/ch12.md`; figures
`tools/book_figures/part2_motion.py`, from runs reduced by `part2_motion_runs.py`). Each a world in `worlds/book/`,
written from its laws, the closed form beside the run:
- PROJECTILE_WITH_DRAG (runs): a lead ball 0.019 05 m across at 100 m/s and 45 degrees, the air's push −k|𝐯|𝐯 as a
  Rayleigh function, a twin in a vacuum and a third ball thrown down from 300 m; range 441.6 m against 1018.3 m; the
  vacuum twin on the parabola to 7 μm; the thrown-down ball between the tanh closed forms at g aloft and at the ground.
- EULER_STEP_HALVING (runs): the same ball by Euler's method at 0.04, 0.02 and 0.01 s against RK4 at 0.001 s; errors
  0.283, 0.143, 0.072 m, observed order 0.980.
- ST_PAULS_AIR_GLOBES (runs, historical apparatus, 2026-12-27): Newton's six glass globes of air from 220 ft (Principia
  II, Prop. 40, Exper. 13), each of its weight and diameter, the mass with its air, the buoyant weight, Newton's
  resistance (C_d = ½); floor times 7.36 to 8.01 s, the falls in Newton's corrected times within 0.25 to 0.56 ft of
  his own theoretical spaces, and 0.15 to 0.34 s short of his corrected times.
- DESAGULIERS_BLADDERS (needed, historical apparatus): Exper. 14, five hogs' bladders from 272 ft beside a leaden
  globe (the dataset holds every time), the bladders' fluttering named as the model's limit.
- NEWTON_WATER_GLOBES (needed): the globes of wax and lead falling in water of Exper. 1 to 12.
- ROBINS_PENDULUM (needed, historical apparatus): Robins's ballistic pendulum of 1742, the ball's speed from the swing,
  with his own numbers, once they are read.
- EULER_1753_TRAJECTORY (needed): the projectile in a square-law medium reduced to quadratures in the path's angle
  (Euler, E217, not yet read), the quadrature beside the run.

Primitives the chapter's worlds needed and the language lacks (found 2026-12-26):
- (Withdrawn 2026-12-27.) An action world names its integrator by a line `integrator forward_euler` (stormer_verlet,
  implicit_midpoint, rk4) under `theory newtonian`, checked by building EULER_STEP_HALVING and KEPLER_STEP_SWEEP; with
  no line, the solver chooses by A10.9 (Störmer–Verlet for a separable H, the midpoint rule where M depends on q, RK4
  with a dissipation).
- A run at several steps (h, h/2, h/4) of one program is not a construct; the reduction rewrites the `step` line.
- ~~A Rayleigh function in |𝐯|³ cannot start at 𝐯 = 0 (E801, division by zero in the nested dual numbers): the ball
  thrown down starts at 1 m/s, and each air globe 0.01 s after its release, at the place and speed its own
  acceleration gives (a start at the full g put every globe 0.4 ms early).~~ Fixed (c3ad4bffb, rule 6.3.9).
- The watches' windows fail (A0.2, an infinite width) on a system stepped by `forward-euler`; the landing is read from
  the trajectory.
- The principles report's Rayleigh balance integrates 2R whatever the degree of R; for R = k|𝐯|³/3 the power is 3R, and
  the line prints 270.8 J against the 406.2 J the energy falls by.

[C] Interlude B. Stepping a law. Truncation and rounding, the order of a method, Richardson's estimate, stability,
and how each enters a declared range. From: Interlude B; Ch 2 (the integrator, in part); Ch 8 (Richardson).

Written: `docs/book/src/interlude-b-stepping-a-law.md` (draft 2026-12-26 by a cloud lane; Euler's Problem 86 and
§§652, 658, 662 added 2026-12-27; research `docs/book/dossiers/intb.md`; figures `tools/book_figures/intb.py` and
`intb_steps.py` from `part2_motion_runs.py`). Sections: truncation and rounding (the forward quotient's best step
near √u), local error and order (Euler's rule of the series in a forms block, his coefficients checked, the four
rules, the order proofs), from a step to a run (the global bound; the Kepler sweep's observed orders), Richardson's
estimate (and its failure where the order does not show), stability (the factor per step of each rule on the
spring), the energy over long runs (symplectic against RK4), how each error enters a declared range.

Presets (each a world in `worlds/book/`):
- KEPLER_STEP_SWEEP (runs): the ellipse of eccentricity 0.5 in 25 to 800 steps an orbit by forward Euler,
  Störmer–Verlet, the implicit midpoint rule and RK4 (Euler to 12 800); misses, observed orders, ten- and
  hundred-orbit energies. Repeated 2026-12-27, the same to the bit.
- SPRING_STABILITY (runs): the oscillator at ω h from 0.5 to 2.9 by each rule; the factor per step against the closed
  forms.
- EULER_TAYLOR_RULE (needed): Euler's rule of the series of §656 kept to the second term, as a stepping rule of the
  solver, on the Kepler world beside Störmer–Verlet; the engine's steppers do not include it.
- STIFF_SPRING (needed): the mass of 0.1 kg on 10⁴ N/m stepped by Störmer–Verlet at 6.2 and 6.4 ms and by the midpoint
  rule, the stability limit 2/ω shown in a run.

### 13. Vis viva and work

Opens on: 's Gravesande's balls dropped into clay: twice the speed, four times the dent. From: Ch 5.

- 13.1 The vis viva dispute. Leibniz against the Cartesians. P: leibniz1686, gravesande1722, chatelet1740. M: —
  ↻ momentum and energy told apart.
- 13.2 D'Alembert's resolution. Two measures for two questions. P: B3. M: —
- 13.3 Work and the work–energy theorem. The line integral of a force. P: —. M: line integrals (parametrized, worked
  on numbers).
- 13.4 When a force has a potential. Path independence; the energy integral. P: lagrange1773potential. M: exact
  differentials.

Written 2026-12-27 (`src/13-vis-viva-and-work.md`, dossier `dossiers/ch13.md`; figures `tools/book_figures/part2_energy.py`
from runs reduced by `part2_energy_runs.py`), all four sections; revised the same day against the model books, with
's Gravesande's apparatus and his table of cavities (Desaguliers's translation of 1747, §§833–856), du Châtelet's
French of 1740 (§584), Leibniz's Latin of 1686 and Lagrange's memoir for 1777 (Œuvres IV, arts. 1–9) read in the
originals. Not read and marked in the dossier: the *Essai* of 1722, the Latin *Physices elementa* of 1742, Coriolis's
book of 1829 beyond the preface and articles 13–18.

Presets for Chapter 13 (2026-12-27), each a world in `worlds/book/`, written from its laws, the closed form beside the
run:
- LEIBNIZ_POUND_AND_FOOT (runs): one pound from 4 ft and four pounds from 1 ft onto a springing floor in the Earth's
  pull; speeds 4.8934 and 2.4467 m/s (ratio 1.99999) against the closed forms; m v as 1 : 2, m v² equal to five
  figures; each body climbs back to its height within 0.1 mm.
- GRAVESANDE_CLAY (runs, historical apparatus): 's Gravesande's machine (Mathematical Elements, §§833–835, 855): balls
  an inch and a half across of weights 1, 2, 3 from 9, 18, 27 and 36 inches into a plastic clay (yield pressure 1 MPa
  over the area of contact, a Rayleigh function); his equal cavities for equal weight times height, and his five
  cavities A to E, recorded as 80, 162, 243, 320, 489 thousandths of the hemisphere, beside the run's volumes; the
  depths against the energy balance m g (h + z) = p V(z).
- EQUAL_MOMENTUM_CLAY (runs): du Châtelet's report of 's Gravesande's test (Institutions, sec. 584), balls of mass 3 and
  1 at speeds 1 and 3 into a fixed clay (hollows 0.300 and 0.900 cm³, the impulses equal, the works 1 : 3) and a pair
  into a free clay ball (all at rest at the end; hollows 0.376 and 0.826 cm³, between the single ones as she reports,
  and unequal where she reports them equal).
- TWO_WIRES_WORK (runs): balls of 2.7 g on a straight wire and a quarter circle from A to B, in a vacuum and in air; the
  weight's work and the air's work as line integrals along the run's paths, adding to the kinetic energy at B.
- GRAVESANDE_CONES (needed, historical apparatus): Experiments 2 and 6 to 9 of the same chapter, the pendulum machine
  driving cones of 55°, 85° and 102° and a hemisphere into clay (mass 1 at velocity 12 against mass 9 at velocity 4;
  eight strokes against one of octuple force), with his recorded diameters.
- POLENI_TALLOW (needed): Poleni's balls into tallow (*De castellis*, 1718), once read.
- MARIOTTE_MACHINE (needed, historical apparatus): the clay ball struck by two pendulum balls, with a clay whose
  resistance grows with the speed of the impact, to see whether du Châtelet's equal hollows follow from a rate-dependent
  clay.
- WHIRL_FIELD (needed): a bead carried round a closed wire in the turning force c(−y, x), gaining 2π c a² a turn; the
  language has no row for a position-dependent force without a potential.

Primitives the chapter's worlds needed and the language lacks (found 2026-12-27):
- A force that depends on the place and has no potential (the turning force c(−y, x), a constant push along a wire)
  has no row: a `potential` must be a gradient, and a `dissipation` of degree one in the velocity gives such a force
  only while it does negative work (the check P ≥ 0, A19.8). The non-conservative example of Section 13.4 is worked by
  hand; no world runs it.
- A Coulomb-like resistance of fixed size, −F 𝐯/|𝐯|, has no derivative at 𝐯 = 0; the clay is written with
  √(𝐯·𝐯 + ε²), which lets a resting ball creep at m g ε/(p A) and adds a deficit of order m ε² ln(v/ε) to the work; a
  `stick` or set-valued friction row would remove both.
- `A` is refused as a body name (E200: it reads as the unit, the ampere); the bodies are `Pound` and `FourPounds`.
- The moment a ball comes to rest in the clay, the depth there, and the impulse and work of a push are read from the
  trajectory in Python; `ask` was not used on these action worlds.

### 14. Rigid bodies

Opens on: a top that does not fall. From: Ch 10.

- 14.1 Principal axes. Segner and Euler. P: segner1755, euler1765theoria. M: quadratic forms; principal axes as
  eigenvectors (linear algebra enters).
- 14.2 Euler's equations. Torque-free motion, the tennis-racket instability. P: euler1765mouvement. M: rotation
  matrices; angular velocity as a vector.
- 14.3 The Moon's locked face. Lagrange's libration. P: lagrange1764libration. M: —
- 14.4 Poinsot's picture. The inertia ellipsoid rolling on the invariable plane. P: poinsot1834. M: —

Written 2026-12-27 (`src/14-rigid-bodies.md`, dossier `dossiers/ch14.md`; figures `tools/book_figures/part2_rigid.py`
from runs reduced by `part2_rigid_runs.py`): first draft by the cloud lane, finished and revised the same day against
the model books. Read in the originals: Euler's *Theoria motus* (preface; chapter 13, §§737, 761, in Bruce's
edition), Lagrange's libration of 1764 (Œuvres VI, pp. 5–7, arts. XX, XXII), Poinsot's *Théorie nouvelle* (1851
printing: introduction, first part §25, second part §§20–22). Not read and marked: Segner's *Specimen* (1755),
Euler's memoir E292, Euler's chapter 5 (quoted in Bruce's translation as the cloud lane read it), Cayley 1868,
Bracewell and Garriott 1958.

Presets for Chapter 14 (2026-12-27), each a world in `worlds/book/` that writes a body as point masses placed by
three angles, no equation of a rigid body anywhere; the general solver forms the Lagrangian from the lumps' speeds:
- SPIN_LEAST_AXIS, SPIN_MIDDLE_AXIS, SPIN_GREATEST_AXIS (runs): four lumps, moments 0.01, 0.02, 0.03 kg m², spun once
  a second about each axis; wobble periods 1.732 137 and 1.000 000 s, flips every 3.111 935 s, against Euler's
  equations solved in Jacobi's functions; 𝐋 fixed in space to 4 × 10⁻¹⁰ of its length, Poinsot's 2K/|𝐋| to 6 × 10⁻⁹.
- LAGRANGE_TOP_STEADY, LAGRANGE_TOP_RELEASED (runs): a top of three lumps on the Earth's ground, each pulled from the
  planet's centre; steady precession 3.030 468 93 rad/s at 30°, the released top's nod 0.103 464 s between 30° and
  32.8587°, against Lagrange's solution.
- MOON_LIBRATION, MOON_LIBRATION_ELLIPSE (runs): the Earth and a Moon of twelve lumps with the measured β and γ, on a
  circle and on an ellipse of eccentricity 0.0549; the free libration's period against 2π/√(3γGM/R³) and the laser
  ranging's 1056.13 days.
- TENNIS_RACKET (needed): a racket's head and handle as lumps, thrown up spinning about the line across its face.
- EXPLORER_1 (needed): a cylinder with four whip antennas that flex and dissipate, spun about its long axis, going over
  to an end-over-end turn as Bracewell and Garriott explained; needs flexible lumps with a Rayleigh function.
- SEGNER_TOP (needed, historical apparatus): Segner's top of 1755, once the *Specimen* is read.
- MOON_TIDAL_LOCK (needed): a Moon of lumps joined by springs with damping, spinning faster than the month, slowing to
  the lock by its tides.

Primitives the chapter's worlds needed and the language lacks (found 2026-12-27):
- The emitter refuses "a mass matrix of more than three coordinates that moves with the state", so a free rigid body
  (three coordinates of its centre and three angles) or two bodies of three angles each run only on the reference
  engine, about 0.7 s a step for the Moon's nine coordinates (two hours for each Moon run). The mass matrix of such a
  body is block-diagonal, a constant block for the centre and a 3 × 3 block that moves; an emitter that inverts the
  blocks apart would take it.
- Attitudes are written by Euler's angles, which fail at θ = 0; each world chooses its chart to stay away from it. A
  row for an attitude by a unit quaternion or a rotation matrix, with its own constraint, would remove the choice.
- A body's lumps are written one by one, each place a `let` of the angles; a row for a rigid set of points (the places
  in the body, the coordinates of the attitude) would shorten every world of the chapter.

### 15. Contact, impact and friction

Opens on: a block on a plane that does not slide until the plane is steep enough. From: Ch 11; Ch 12.

- 15.1 Amontons and Coulomb. Friction proportional to load, independent of area; Coulomb's tables. P: amontons1699,
  coulomb1785machines. M: —
- 15.2 Restitution. Newton's ratios of rebound. P: A7. M: —
- 15.3 Constraints. Forces that do no work; the pendulum on a joint. P: B3. M: —
- 15.4 Where two shapes touch. The separating axis; Hertz's contact of 1882, the rigid body as infinite sound speed.
  P: hertz1882. M: convex sets.

Written 2026-12-27 (`src/15-contact-impact-and-friction.md`, dossier `dossiers/ch15.md`; figures
`tools/book_figures/part2_contact.py`, named in `ch15.py`, from runs reduced by `part2_contact_runs.py` into
`part2_contact_runs.json`), all four sections in a first draft: Amontons through Hutchings's reading; Coulomb's
apparatus redrawn from his first chapter, his ninth article in a forms block with the ratios reduced in σ, the angle
of repose, the sled timed over four feet (his "100 to 42" against √2 − 1); restitution measured by a bouncing ball,
the spring and dashpot's e proved, Poisson and Darboux on the blow with friction, a slanted ball worked; constraints
(d'Alembert, the multiplier along ∇g proved, a joint beside an angle, unilateral constraints, the ladder leaving the
wall at two thirds of its height proved and run, Painlevé's rod derived with its region); convex sets, the separating
hyperplane theorem and the separating axis of polygons proved, Hertz's contact and impact with his steel balls, the
rigid body as the limit of infinite stiffness. Amontons's memoir, Painlevé's note, Poisson's *Traité* and d'Alembert's
principle are marked "Not read" in the dossier. Finished 2026-12-27 in a second session: Coulomb's timed sled and
Darboux's blow with friction set in forms blocks, the ladder's numbers filled from its run, every world run again (the
same numbers to the last bit), Hertz's closed form taken with the exact (2/5) B(2/5, 1/2), two problems' answers
corrected, two revisions against STYLE.md section 3.

Presets for Chapter 15 (2026-12-27), each a world in `worlds/book/`, written from its laws, the closed form or the
historical figure beside the run:
- COULOMB_TILTING_PLANE (runs): oak on oak, μ = 1/2.34 (art. 19), the bed tilting 0.1°/s from 20°; holds at 23.139°,
  slides from 23.140°, against atan(1/2.34) = 23.1395°.
- COULOMB_SLED (runs, historical apparatus): an 874-livre sled on Coulomb's bed pulled by 120 livres, μ_k = 1/9.5
  (art. 44); 2 and 4 pieds at 2.167 292 and 3.065 017 s; the last two pieds take 0.414 213 of the first two's time,
  √2 − 1 = 0.414 214, Coulomb's "100 to 42".
- GLASS_BALL_BOUNCES (runs): a glass ball one inch across on a spring and dashpot set to Newton's 15/16; rises in ratio
  0.878 70 to 0.878 77 against e² = 0.878 91, contacts 1.0298 ms against 1.0291 ms.
- PENDULUM_ON_A_JOINT (runs): a bob held by a joint (a Lagrange multiplier) beside one written by its angle; periods
  2.151 754 1 and 2.151 754 2 s against the closed form 2.151 754 3 s; the rod held to 10⁻¹³ m.
- LADDER_LEAVES_THE_WALL (runs): a ladder on a smooth wall and floor, two unilateral constraints; the wall lets go at
  two thirds of the top's height: the wall's push falls through zero at 0.629 09 s with the top at 1.732 051 m and the
  ladder at 35.264 39°, against 1.732 051 m and 35.264°; the middle's final speed 1.304 189 m/s against 1.304 190 m/s.
- HERTZ_STEEL_BALLS (runs): Hertz's 25 mm steel balls at 0.01, 0.1 and 1 m/s through his elastic energy; contacts
  385.259, 243.082, 153.375 μs, equal to the closed form with (2/5) B(2/5, 1/2) to 1 part in 10⁸; Hertz's own 0.00038 s at 10 mm/s.
- COULOMB_REPOSE_LAW (needed): the oak's starting friction growing with the time of rest (art. 9), a friction with a
  state (the age of the contact) whose law the world writes.
- COULOMB_SLED_STATIC_KINETIC (needed): one sled that starts at μ_s = 0.45 and slides at μ_k = 0.108.
- PAINLEVE_ROD (needed): a uniform rod sliding on one end on a compliant floor with a regularized Coulomb friction,
  μ = 1.5, θ = 60°, showing the short violent episodes that stand for the rigid model's missing or double answers.
- SLANTED_BALL_WITH_SPIN (needed): the example's glass ball striking a rough floor at 45°, as a compliant contact with
  friction, the rebound angle beside 37.3° and 40.7°.
- SCHNEEBELI_CONTACT_TIMES (needed, historical): the measured contact times of steel balls against Hertz's law, once a
  measurement is read in its source.

Primitives the chapter's worlds needed and the language lacks (found 2026-12-27):
- A friction with two coefficients, static above kinetic: a Rayleigh function positively homogeneous of degree one has
  one set dR(0) and one sliding force, so μ_s = μ_k (A19.10).
- A friction whose normal push is the multiplier of a held constraint: a Rayleigh function reads places, coordinates,
  velocities and t, and no multiplier, so the tilting plane writes N as the part of the weight across the bed.
- Coulomb's friction on the slip of one point of a body: A19.10 refuses a Rayleigh function of degree one that is not
  isotropic in all the world's velocities, so a sliding rod's end, a ladder's feet with friction or Painlevé's rod
  cannot use the event-driven stick.
- A coordinate's rate inside a dissipation (E447: a dissipation reads members of particles alone); the tilting plane
  reads the slip as dot(Block.v, along).
- A square root of a length (E405): Hertz's energy is written sqrt(R d) d², where √R d^{5/2} would be its plain form.
- A contact written from a distance of bodies loses its overlap in the emitted step, which expands (r − d)² into terms
  that cancel to 10⁻¹⁴ m² and takes a square root of a negative number; the worlds write each pair by its gap as a
  coordinate.
- A joint written `distance(A, B) = l` to an anchor is always eliminated by an angle; a multiplier is had only by
  writing the condition another way (`distance(A, B) - l = 0 m`).
- Impacts at a unilateral constraint are perfectly inelastic (decision I1); a restitution e at a held constraint is not
  a row, so the bouncing ball writes its floor as a stiff potential and dashpot.

[C] Interlude C. Solving many contacts at once. Sequential impulses as an iterative solver, projection,
convergence, warm starting. From: Interlude C; Ch 12 (in part).

Written: `docs/book/src/interlude-c-solving-many-contacts-at-once.md` (2026-12-27; research `docs/book/dossiers/intc.md`;
worlds by `tools/book_figures/intc_worlds.py`; runs `intc_runs.py` into `intc_runs.json`, repeated 2026-12-27 to the
last bit; figures `intc.py`). Opens on the cradle's three outcomes (balls apart, touching with Hertz's law, touching
with linear springs) and the circle of answers that the two conservation laws leave. Sections: the conditions of
contact (Signorini's, at the level of velocities, restitution, the friction cone; A = J M⁻¹ Jᵀ; the LCP with Cottle and
Dantzig's statement and Theorem 12 in a forms block; the least kinetic energy, existence and uniqueness proved; the box
on two corners; the three touching discs, (−1/3, 2/3, 2/3)), passes over the contacts (projected Gauss–Seidel as the
least of the energy along each axis, Catto's clamping, the convergence proof; the rate cos²(π/(2n)) of a column proved
by Jacobi's cosines and the square law of a tridiagonal matrix; boxes on corners 0.821 and 0.9826; heavy on light
m₂/(m₁ + m₂)), a memory (the stack that sinks at 2.58 mm/s without it; warm starting as one long iteration; residuals
10⁻¹¹ with it), events and steps (the bouncing ball's accumulation; Hertz's contact time 75.71 μs; the outcome of
touching balls independent of the stiffness, proved and run; the gap sweep to binary impacts; Moreau, Jean, Stewart and
Trinkle, Anitescu and Potra; the step's second order), the domino wave (van Leeuwen's speeds 1.678 65 and 1.272 72
against the runs' 1.6785 and 1.2713; the lean arccos(d/(s + d)) = 1.3040 rad against 1.304 02 in the run; Larham's
measured 1 to 1.6). Six problems.

Presets (each a world in `worlds/book/`):
- NEWTONS_CRADLE_HERTZ, NEWTONS_CRADLE_LINEAR (runs): five touching steel balls through the blow, Hertz's law and
  linear springs, on the general path (emitted Störmer–Verlet); the velocities after, the stiffened runs, the step sweep.
- NEWTONS_CRADLE_GAPS (runs): the same balls 0.1 mm apart, and at 2 μm with Hertz's law stiffened 10⁻² to 10⁶ times.
- CRADLE_RIGID_TOUCHING (runs): three discs as rigid contacts with restitution 1 on the reference solver; (−1/3, 2/3,
  2/3) m/s after one step.
- STACK_THREE_FROM_NOTHING, STACK_THREE_REMEMBERED, STACK_TEN_FROM_NOTHING, STACK_TEN_REMEMBERED (runs): boxes on
  corners, ten or thirty passes a step, with and without warm starting; the constraint logs.
- DOMINO_ROW, DOMINO_ROW_STIFF, DOMINO_ROW_FRICTION (runs): thirty dominoes turning about their front feet, contacts as
  damped springs, frictionless and with μ = 0.2 (emitted RK4).
- DOMINO_ROW_RIGID (runs, stops): four dominoes as rigid boxes with friction on the reference solver; stops at 0.1005 s
  when the first domino's ranges outgrow its outline (A7.19).
- CRADLE_HUTZLER_DISSIPATION (needed): Hutzler and coauthors' cradle with the dissipation of their §V, against their
  measured rocking; their parameters not yet read.
- DOMINO_ROW_SLIDING_FEET (needed): the row with Coulomb friction at the feet on the table, lifting van Leeuwen's
  idealization of feet that do not slip.
- STACK_PIVOTED (needed): the stack's step solved by Lemke's pivoting beside the passes; the engine has no pivoting
  solver.

Primitives the interlude's worlds needed and the language lacks (found 2026-12-26 and 2026-12-27):
- A sum over a list of bodies: a row of thirty dominoes or five balls is written out term by term by a script.
- A unit with a half power: Hertz's stiffness in N/m³ᐟ² is written in N/m² with the potential (2/5) K x² √(x · 1 m).
- Rigid contact on the general path: `collisions contact` runs only on the reference engine's solver; the general path
  writes each contact as a potential of the overlap.
- A test of convergence for the passes (`iterations` is a fixed count), and a choice of pivoting solver.
- With the balls' places as coordinates, the emitter expands the square of each overlap into a polynomial whose terms
  cancel, and the force across a gap of 0.1 mm came out of the size of the balls' weight; the worlds use the gaps as
  coordinates instead.

### 16. Fluids

Opens on: water from a hole in a tank, faster the deeper the hole. From: Ch 30.

- 16.1 Hydrodynamica. Bernoulli's principle from vis viva. P: B2. M: —
- 16.2 D'Alembert's paradox. No drag on a body in a perfect fluid. P: alembert1752. M: partial derivatives.
- 16.3 Euler's equations. The fluid as a continuum. P: B4. M: partial differential equations; the material
  derivative.
- 16.4 Viscosity. Navier and Stokes. P: navier1822, stokes1845. M: —
- 16.5 Advection on a grid. The upwind scheme and the Courant condition (sim block). P: courant1928. M: —

### 17. Strings, sound and oscillators

Opens on: a string that sounds a fundamental and its overtones at once. From: Ch 13; Ch 14.

- 17.1 Hooke's spring. Ut tensio, sic vis. P: hooke1678potentia. M: —
- 17.2 The vibrating string. Taylor, d'Alembert's wave equation and solution. P: taylor1713, alembert1747recherches.
  M: the wave equation.
- 17.3 Superposition and the dispute. Euler against Bernoulli on arbitrary shapes. P: euler1750vibration,
  bernoulli1753. M: trigonometric series (the dispute Fourier settles in Ch 22).
- 17.4 The chain of masses. Lagrange's sound: the continuum as the limit of the chain. P: lagrange1759son. M: — the
  discrete-to-continuous limit.
- 17.5 The speed of sound. Newton's value, Laplace's adiabatic correction; the falling slinky. P: A7, laplace1816vitesse.
  M: —
- 17.6 Damping and resonance. The driven oscillator; Tacoma Narrows and the Millennium Bridge. P: —. M: complex
  amplitudes.

### 18. Least action

Opens on: light takes the path of least time; does a body take a path of least anything? From: Ch 15.

- 18.1 Fermat and Maupertuis. Least time; least action. P: fermat1662, maupertuis1744. M: — ↻ action.
- 18.2 Euler's Methodus. Curves that make an integral extreme. P: euler1744methodus. M: calculus of variations.
- 18.3 Lagrange's δ. P: lagrange1762essai. M: the variation δ; Lagrange multipliers.
- 18.4 Méchanique analitique. Virtual work, d'Alembert's principle, generalized coordinates, the Euler–Lagrange
  equations. P: B5, B3. M: — ↻ momentum (p = ∂L/∂q̇).
- 18.5 The double pendulum. P: —. M: —

[C] Interlude D. From an action to running code. How a stated Lagrangian becomes equations by automatic
differentiation, then a step, then native code; the compiler's stages shown end to end. From: new (the language);
Ch 15 (dual numbers).

### 19. Potential and the figure of the Earth

Opens on: the Earth is flattened, and a mountain pulls a plumb line. From: Ch 9; Ch 7 (Cavendish).

- 19.1 The figure of the Earth. Clairaut's theorem. P: clairaut1743. M: —
- 19.2 The potential. Laplace's equation; Legendre's functions. P: laplace1785, legendre1785. M: Laplace's equation;
  Legendre polynomials.
- 19.3 Weighing the Earth. Schiehallion and Cavendish's balance. P: maskelyne1775account, hutton1778account,
  cavendish1798. M: —
- 19.4 Least squares. Legendre and Gauss; the error law. P: legendre1805nouvelles, gauss1809theoria. M: least
  squares; the normal law. ↻ probability.
- 19.5 Gauss's and Green's theorems. The flux of a field; Green's functions. P: green1828, gauss1840potential. M:
  divergence theorem.

### 20. Perturbations and the long run

Opens on: Jupiter and Saturn drift in their orbits; is the solar system stable? From: Ch 8; Ch 7 (in part).

- 20.1 Three bodies. Lagrange's points. P: lagrange1772trois. M: —
- 20.2 Laplace's stability. Secular perturbations; Mécanique céleste. P: B6. M: perturbation series.
- 20.3 Neptune. Le Verrier and Adams, a planet found by its pull. P: leverrier1846, galle1846. M: —
- 20.4 Integrating orbits. Why the explicit step spirals out; the figure-eight. P: chenciner2000. M: —

### 21. Hamilton and Jacobi

Opens on: Hamilton's optics, where rays and wavefronts are two descriptions of one thing. From: Ch 16.

- 21.1 Poisson's brackets. P: poisson1809. M: the bracket. ↻ (dashed to Ch 49: commutators).
- 21.2 The general method in dynamics. The characteristic function, the canonical equations. P: hamilton1828rays, B7.
  M: Legendre transform. ↻ momentum (canonical p), energy (H).
- 21.3 Jacobi. Canonical transformations, the Hamilton–Jacobi equation. P: B8, jacobi1866vorlesungen. M:
  characteristics of a first-order PDE. ↻ (dashed to Ch 48, 50: Hamilton–Jacobi ↔ optics).
- 21.4 Phase space. Liouville's theorem. P: liouville1838note. M: phase-space volume; symplectic form.
- 21.5 Chaos. Bruns, Poincaré's three bodies, sensitivity measured. P: bruns1887, poincare1890. M: —

[C] Interlude E. The geometry of numerical integration. Symplectic maps, backward error analysis, the shadow
Hamiltonian; velocity Verlet and its rivals. From: Interlude D; Ch 8 (symplectic methods); Ch 16 (in part).

## Part III. Heat and energy

### 22. Heat flow

Opens on: a buried thermometer whose yearly swing lags and shrinks with depth. From: Ch 29 (the heat equation and
Fick).

- 22.1 Théorie analytique de la chaleur. The heat equation. P: C1, biot1804. M: separation of variables.
- 22.2 Fourier series. Any shape as a sum of sines; the dispute of Ch 17 settled. P: C1, dirichlet1829. M: Fourier
  series; Dirichlet's convergence.
- 22.3 Diffusion. Fick's law by analogy with Fourier. P: fick1855ueber, graham1850diffusion. M: —
- 22.4 The heat equation on a grid. The explicit step and its limit (sim block). P: richardson1911approximate. M: —

[C] Interlude F. Fields on a grid. Finite differences, stability (Courant–Friedrichs–Lewy, von Neumann), Crank and
Nicolson's implicit step. P: courant1928, crank1947. From: Interlude E (the Courant part); Ch 29 (numerics).

### 23. The motive power of fire

Opens on: a steam engine's duty, in pounds raised one foot per bushel of coal. From: Ch 21 (in part).

- 23.1 Carnot's Réflexions. The reversible cycle, the waterfall of caloric. P: C2. M: —
- 23.2 Clapeyron's diagram. The cycle in the p–V plane. P: C3. M: closed curves; ∮ p dV.
- 23.3 The gas laws. Boyle, Charles, Gay-Lussac. P: boyle1662defence, gaylussac1802. M: —

### 24. The conservation of energy

Opens on: Joule's paddle wheel warms water by 0.5 °F. From: Ch 5 (in part); Ch 21 (in part).

- 24.1 Mayer. Heat and work equivalent, from the gases' specific heats. P: C4. M: —
- 24.2 Joule. The magneto-electric experiments and the paddle wheel. P: C5, C6. M: —
- 24.3 Helmholtz. Die Erhaltung der Kraft. P: helmholtz1847. M: — ↻ energy (vis viva and potential become one
  conserved quantity).
- 24.4 Kelvin's absolute temperature. P: kelvin1848, C8. M: —

### 25. Entropy

Opens on: heat flows from hot to cold of itself; the reverse takes work. From: Ch 21; Ch 22 (thermodynamic part).

- 25.1 Clausius 1850. The two principles. P: C7. M: —
- 25.2 Kelvin 1851–52. The dynamical theory of heat; dissipation. P: C8, kelvin1852dissipation. M: —
- 25.3 Entropy. Clausius 1865. P: C7. M: integrating factors; Pfaffian forms.
- 25.4 Thermodynamic surfaces. Gibbs 1873; Maxwell's relations; Andrews' critical point. P: gibbs1873, andrews1869,
  vanderwaals1873. M: Legendre transform (↻ from Ch 21).

## Part IV. Molecules and probability

### 26. Pressure from motion

Opens on: Boyle's law as a count of impacts on a wall. From: Ch 21 (kinetic part).

- 26.1 Bernoulli's gas. Hydrodynamica, chapter X. P: B2. M: averages.
- 26.2 Herapath and Waterston. Rejected kinetic theories. P: herapath1821, waterston1892. M: —
- 26.3 Krönig and Clausius. The kind of motion we call heat; the mean free path. P: kronig1856, clausius1857,
  clausius1858. M: elementary probability.

### 27. Maxwell's distribution

Opens on: how fast does a molecule of air move, and how many move at each speed? From: Ch 22 (statistical part).

- 27.1 Probability before physics. Bernoulli's law of large numbers, de Moivre, Laplace, Gauss. P: bernoulli1713ars,
  demoivre1733, laplace1812. M: probability; the normal law; the central limit theorem. ↻ probability.
- 27.2 Maxwell 1860. The distribution from isotropy. P: C9. M: —
- 27.3 Maxwell 1867, Boltzmann 1868. The distribution from collisions. P: maxwell1867, boltzmann1868. M: —
- 27.4 Measuring it. Miller and Kusch's beam. P: millerkusch1955. M: —

### 28. Boltzmann and the arrow of time

Opens on: a gas run backwards returns to its corner; why is that never seen? From: Ch 22.

- 28.1 The H-theorem. P: C10. M: —
- 28.2 Loschmidt's objection. Reversibility. P: loschmidt1876. M: —
- 28.3 S = k log W. Counting complexions. P: boltzmann1877. M: combinatorics; Stirling's formula.
- 28.4 Recurrence. Poincaré and Zermelo. P: poincare1890, zermelo1896, boltzmann1896. M: —
- 28.5 The urn. The Ehrenfests' model. P: ehrenfest1907. M: Markov chains (first sight).

### 29. Gibbs's ensembles

Opens on: one formalism for every system in equilibrium. From: Ch 22; Ch 16 (Liouville, in part).

- 29.1 Elementary Principles. Canonical and microcanonical ensembles from Hamiltonian phase space. P: C11, B7 (dashed).
  M: Liouville measure.
- 29.2 Fluctuations and the thermodynamic limit. P: C11. M: Laplace's method.
- 29.3 Equipartition and its failure. The specific heats of gases. P: maxwell1875. M: —

[C] Interlude G. Ensembles in a machine. Pseudo-random numbers, event-driven gases, Metropolis' chain, correlated
errors and blocking. From: Ch 22 (simulation parts); new.

### 30. Brownian motion

Opens on: a pollen grain that never stops moving. From: Ch 29 (walkers to diffusion).

- 30.1 Einstein 1905. Displacement grows as √t; Avogadro's number from a microscope. P: C12, sutherland1905. M:
  random walks; the diffusion equation as their limit.
- 30.2 Smoluchowski and Langevin. P: smoluchowski1906, langevin1908. M: a stochastic differential equation.
- 30.3 Perrin's measurements. P: C13. M: —
- 30.4 The size of molecules. Loschmidt 1865. P: loschmidt1865. M: —

## Part V. Fields, waves and matter

### 31. Charges at rest

Opens on: a torsion balance that measures a force of 10⁻⁷ N. From: Ch 17 (in part); Ch 9 (Gauss's law).

- 31.1 Coulomb's balance. Data and the inverse square. P: D3. M: —
- 31.2 Cavendish's null test. P: cavendish1879. M: —
- 31.3 Poisson and Green. The electrostatic potential. P: poisson1813, green1828. M: Poisson's equation.
- 31.4 Gauss's law. Flux and charge. P: gauss1840potential. M: divergence; the divergence theorem (↻ from Ch 19).

### 32. Light as a wave

Opens on: two slits and the dark bands between them. From: Ch 20.

- 32.1 Huygens and Newton. Wavelets and corpuscles; Newton's rings. P: huygens1690, newton1704opticks. M: —
- 32.2 Young. Interference. P: D1, young1804. M: superposition with complex amplitudes.
- 32.3 Fresnel. Diffraction; the Arago spot; transverse waves. P: D2, arago1819, fresnel1821. M: Fresnel integrals.
- 32.4 The speed of light. Fizeau, Foucault. P: fizeau1849, foucault1862. M: —
- 32.5 Rays as a limit. Geometric optics from short waves. P: —. M: stationary phase.

### 33. Currents and magnetism

Opens on: a compass needle turned by a current, at right angles. From: Ch 17.

- 33.1 Ørsted. P: D4. M: —
- 33.2 Biot–Savart and Ampère. P: biot1820, D5, ampere1826theorie. M: line integrals around closed loops; curl.
- 33.3 Ohm. P: D6. M: —
- 33.4 The Lorentz force and cyclotron motion. P: —. M: cross product.

### 34. Induction and the field

Opens on: a magnet pushed into a coil makes a current only while it moves. From: Ch 18.

- 34.1 Faraday 1831. P: D7. M: —
- 34.2 Lenz and Neumann. P: lenz1834bestimmung, neumann1846. M: —
- 34.3 Lines of force. Faraday's picture made mathematics. P: D8. M: Stokes' theorem. P: stokes1854.
- 34.4 The eddy-current brake. P: —. M: — ↻ field.

### 35. Maxwell's equations and light

Opens on: Weber and Kohlrausch's ratio of units, 3.1 × 10⁸ m/s, the speed of light. From: Ch 19.

- 35.1 Physical lines of force. The vortex model and the displacement current. P: D9, weber1856. M: —
- 35.2 The dynamical theory. P: D10. M: —
- 35.3 The Treatise and vector analysis. Quaternions to Gibbs and Heaviside. P: D11, hamilton1844quaternions,
  gibbs1884vector, heaviside1893. M: quaternions; vector analysis.
- 35.4 Energy flow and retarded fields. Poynting; Lorenz, Liénard, Wiechert. P: poynting1884, lorenz1867,
  lienard1898, wiechert1900. M: retarded potentials. ↻ momentum (mv + qA; the field's momentum).
- 35.5 Hertz. Electric waves. P: D12. M: —

[C] Interlude H. Fields on a grid, II. The Yee scheme, the Courant condition for light, dispersion and what can be
proven. From: Interlude E.

### 36. Atoms and spectra

Opens on: sodium's two yellow lines, dark in the Sun. From: new.

- 36.1 Dalton and Avogadro. P: D13, D14, cannizzaro1858. M: —
- 36.2 Spectral analysis. Kirchhoff and Bunsen; Kirchhoff's law of radiation. P: D15, kirchhoff1860. M: —
- 36.3 Mendeleev. P: D16. M: —
- 36.4 Balmer and Rydberg. P: balmer1885, rydberg1890. M: —
- 36.5 Zeeman and Lorentz's electron. P: zeeman1897, lorentz1892, larmor1897. M: —

### 37. The electron and the nucleus

Opens on: a beam bent by crossed fields to zero deflection. From: new.

- 37.1 X-rays and uranium. P: D17, D18, curie1898. M: —
- 37.2 Thomson's electron. P: D19. M: —
- 37.3 Millikan's drops. P: millikan1913. M: —
- 37.4 Rutherford's nucleus. Geiger and Marsden's counts; the hyperbolic orbit. P: geiger1909, D20, geiger1913. M:
  scattering cross-section; Poisson counting statistics.
- 37.5 Moseley's numbers. P: D21. M: —

## Part VI. Relativity and early quanta

### 38. The ether and the moving Earth

Opens on: the interferometer that saw no ether wind. From: Ch 23 (in part).

- 38.1 Aberration and drag. Bradley, Fresnel's coefficient, Fizeau 1851, Airy's water telescope. P: bradley1729,
  fizeau1851, airy1871. M: —
- 38.2 Michelson and Morley. P: R1, R2. M: —
- 38.3 Contraction. Voigt, FitzGerald, Lorentz. P: voigt1887, fitzgerald1889, lorentz1892contraction. M: —
- 38.4 The transformation. Lorentz 1895–1904, Larmor 1900, Poincaré 1905. P: R3, larmor1900, lorentz1904, R4. M:
  groups of transformations (Klein, Lie). P: klein1872.
- 38.5 Kaufmann's electrons. Mass that depends on speed; Bucherer's reply. P: kaufmann1906, bucherer1908. M: —

### 39. Einstein 1905

Opens on: a magnet and a conductor, and two explanations for one current. From: Ch 23; Ch 24.

- 39.1 The two postulates and simultaneity. P: R5. M: —
- 39.2 Time dilation and contraction. Rossi–Hall and Frisch–Smith's muons. P: R5, rossi1941, frisch1963muons. M: —
- 39.3 Velocities do not add. P: R5. M: —
- 39.4 E = mc². P: einstein1905traegheit, planck1906. M: — ↻ momentum (γmv), energy.
- 39.5 Testing the dynamics. Bertozzi's electrons; Ives–Stilwell. P: bertozzi1964speed, ivesstilwell1938. M: —

### 40. Spacetime

Opens on: a rotating disc that cannot be rigid. From: Ch 24.

- 40.1 Raum und Zeit. P: R6, poincare1906. M: Minkowski geometry; an indefinite metric.
- 40.2 Four-vectors. Sommerfeld's algebra. P: sommerfeld1910. M: tensors (Ricci and Levi-Civita). P:
  riccilevicivita1900.
- 40.3 No rigid bodies. Born's rigidity, Ehrenfest's disc. P: born1909, ehrenfest1909. M: —
- 40.4 The stress-energy tensor. Laue. P: laue1911. M: — ↻ momentum (T⁰ⁱ).

### 41. Gravitation as geometry

Opens on: a man falling from a roof feels no weight. From: Ch 25; Interlude F (curvature) as this chapter's
mathematics.

- 41.1 The equivalence principle. P: einstein1907, eotvos1922. M: —
- 41.2 Light bends, clocks slow. Einstein 1911. P: einstein1911. M: —
- 41.3 Curved surfaces and spaces. Gauss, Riemann, Christoffel, parallel transport. P: gauss1828disquisitiones,
  riemann1868, christoffel1869transformation, levicivita1917. M: Riemannian geometry, curvature (the current
  Interlude F, written here).
- 41.4 The Entwurf and the field equations. P: einsteingrossmann1913, nordstrom1913, R7, hilbert1915, einstein1916grundlage. M: —
- 41.5 Schwarzschild's solution. P: schwarzschild1916. M: —
- 41.6 Noether. Energy and symmetry. P: noether1918. M: — ↻ energy, momentum, symmetry.

### 42. Clocks, orbits and light in curved spacetime

Opens on: a GPS clock gains 38 μs a day. From: Ch 25; Ch 26; Ch 27.

- 42.1 Clocks in gravity. Pound and Rebka; Hafele and Keating. P: pound1960apparent, hafele1972observed. M: —
- 42.2 Mercury's perihelion. Le Verrier's residual; Einstein's 43″. P: leverrier1859theorie, einstein1915perihel,
  clemence1947relativity. M: —
- 42.3 Light past the Sun. Soldner's half value; the 1919 eclipse. P: soldner1804ablenkung, dyson1920determination. M: —
- 42.4 The radar echo. Shapiro's fourth test. P: shapiro1964fourth. M: —

### 43. Gravitational waves

Opens on: a pulsar's orbit that shrinks by 76 μs a year in period. From: Ch 28.

- 43.1 Einstein 1916–18 and the doubts. P: einstein1916naeherung, einstein1918wellen, eddington1922propagation. M: —
- 43.2 Bondi's beads. P: bondi1957plane. M: —
- 43.3 The quadrupole formula and the binary pulsar. P: peters1963radiation, hulse1975discovery. M: —
- 43.4 Detection. GW150914. P: abbott2016observation. M: —

### 44. The black body

Opens on: Kirchhoff's question of 1860, the colour of a cavity at temperature T. From: Ch 31.

- 44.1 Stefan and Boltzmann. P: stefan1879, boltzmann1884. M: —
- 44.2 Wien's laws. Displacement (1893), the distribution (1896). P: wien1893, wien1896. M: —
- 44.3 The measurements. Lummer and Pringsheim; Rubens and Kurlbaum. P: lummer1899, rubens1901. M: —
- 44.4 Rayleigh and Jeans. Counting modes; the catastrophe. P: rayleigh1900, rayleigh1905, jeans1905. M: counting
  standing waves in a box (↻ Fourier).
- 44.5 Planck's October and December. The interpolation, then the quanta. P: planck1900oct, E1, planck1901. M:
  Planck's combinatorics. ↻ energy.
- 44.6 Einstein's light quanta. P: E2, einstein1909. M: —

### 45. Specific heats

Opens on: diamond's heat capacity, a third of Dulong and Petit's value at room temperature. From: new.

- 45.1 Dulong and Petit, and the failures. P: dulongpetit1819, weber1875. M: —
- 45.2 Einstein's solid. P: einstein1907specific. M: —
- 45.3 Nernst's measurements and theorem. P: nernst1906, nernst1911. M: —
- 45.4 Debye and Born–von Kármán. P: debye1912, bornkarman1912. M: normal modes of a lattice; periodic boundary
  conditions; density of states.
- 45.5 Solvay 1911. P: solvay1911. M: —

### 46. Bohr's atom

Opens on: Balmer's formula, which no classical orbit can make. From: new.

- 46.1 Bohr 1913. P: E3. M: —
- 46.2 Franck and Hertz. P: E7. M: —
- 46.3 Sommerfeld's conditions and fine structure. P: wilson1915, E4. M: action-angle variables (↻ from Ch 21).
- 46.4 Adiabatic invariants. P: ehrenfest1916. M: adiabatic invariance.
- 46.5 Stern and Gerlach. P: sterngerlach1922. M: —

### 47. Radiation and the crisis

Opens on: an X-ray scattered by an electron comes back longer. From: new.

- 47.1 A and B. Einstein 1916–17. P: einstein1916strahlung, einstein1917quantentheorie. M: —
- 47.2 Compton. P: E5, debye1923. M: —
- 47.3 Dispersion. Ladenburg, Kramers. P: ladenburg1921, kramers1924. M: —
- 47.4 BKS and its refutation. P: bks1924, bothegeiger1925. M: —
- 47.5 Bose and Einstein. P: bose1924, einstein1925. M: —

## Part VII. Quantum mechanics

### 48. Waves of matter

Opens on: Davisson and Germer's nickel crystal, its strongest beam at 50°. From: Ch 32 (planned).

- 48.1 De Broglie. Phase waves from relativity. P: E6. M: — ↻ (Hamilton–Jacobi ↔ optics, dashed from Ch 21).
- 48.2 Electron diffraction. P: E8, thomson1927. M: —

### 49. Matrix mechanics

Opens on: Heisenberg on Helgoland, keeping only what can be observed. From: new.

- 49.1 Umdeutung. P: Q1. M: —
- 49.2 Born and Jordan. P: Q2. M: matrices (Cayley); the commutator. P: cayley1858.
- 49.3 Dirac's brackets. P: dirac1925. M: — ↻ (Poisson brackets → commutators, dashed from Ch 21).
- 49.4 The three-man paper; Pauli's hydrogen. P: Q3, pauli1926. M: infinite matrices.

### 50. Wave mechanics

Opens on: hydrogen's levels as the eigenvalues of a wave equation. From: Ch 33 (planned).

- 50.1 Quantisierung als Eigenwertproblem. P: Q4. M: eigenvalue problems; Sturm–Liouville theory; special functions.
- 50.2 The equivalence. P: Q5, eckart1926. M: —
- 50.3 Born's probability. P: Q6. M: — ↻ probability.
- 50.4 Uncertainty. P: heisenberg1927, kennard1927. M: the Fourier transform.
- 50.5 The momentum operator. P: —. M: — ↻ momentum (−iħ∇).

[C] Interlude I. Unitary steps and eigenvalues. Crank and Nicolson's unitary step, Numerov's method, shooting for
levels. From: Interlude G (planned).

### 51. Spin, exclusion and statistics

Opens on: the silver beam that splits in two. From: Ch 34 (planned).

- 51.1 Pauli's principle. P: Q7. M: —
- 51.2 Spin. P: uhlenbeck1925, thomas1926, pauli1927. M: SU(2); spinors.
- 51.3 Fermi and Dirac statistics. P: Q8, dirac1926. M: —
- 51.4 Exchange. Helium, the hydrogen molecule. P: heisenberg1926, heitlerlondon1927. M: —
- 51.5 Groups. Weyl and Wigner. P: weyl1928, wigner1931. M: group representations. ↻ symmetry.

### 52. One theory

Opens on: two formalisms, one set of numbers; what is the theory? From: Ch 34 (planned).

- 52.1 Transformation theory. P: dirac1927transformation, jordan1927. M: —
- 52.2 Radiation quantized. P: Q9. M: —
- 52.3 Von Neumann's Hilbert space. P: vonneumann1927, Q11. M: Hilbert space; spectral theorem; unbounded operators.
- 52.4 Measurement and EPR. P: Q11, epr1935, schrodinger1935. M: tensor products. ↻ measurement.

### 53. Atoms, molecules and metals

Opens on: the periodic table from the exclusion principle. From: new.

- 53.1 Many electrons. Thomas–Fermi, Hartree, Fock. P: thomas1927, hartree1928, fock1930. M: variational method.
- 53.2 Electrons in a crystal. Sommerfeld's metal, Bloch's theorem, bands. P: sommerfeld1928, bloch1928, wilson1931.
  M: Bloch's theorem.
- 53.3 Tunnelling and α decay. P: gamow1928. M: WKB.

## Part VIII. Relativistic and quantum fields

### 54. Dirac's electron

Opens on: a 1 MeV electron's packet moves faster than light in Schrödinger's equation. From: Ch 39, 40 (planned).

- 54.1 Klein and Gordon. P: klein1926, gordon1926. M: —
- 54.2 Dirac 1928. P: Q10. M: Clifford algebra; spinors. ↻ momentum (mv + qA).
- 54.3 The fine structure exact. P: darwin1928. M: —
- 54.4 Holes and the positron. P: dirac1931, anderson1933. M: —
- 54.5 Klein's paradox and the trembling. P: klein1929, schrodinger1930. M: —

### 55. Quantizing the field

Opens on: the vacuum between two plates has energy that depends on their distance. From: Ch 41 (planned).

- 55.1 Jordan, Klein, Wigner. P: jordanklein1927, jordanwigner1928. M: Fock space; second quantization. P: fock1932.
- 55.2 Heisenberg and Pauli. P: heisenbergpauli1929. M: — ↻ momentum (field momentum).
- 55.3 Pauli and Weisskopf. P: pauliweisskopf1934. M: —
- 55.4 Casimir. P: casimir1948. M: —

### 56. The nucleus and its forces

Opens on: the neutron, a neutral particle with the proton's mass. From: Ch 35 (planned).

- 56.1 Mass defects. Aston. P: aston1920. M: —
- 56.2 The neutron and isospin. P: M2, heisenberg1932. M: —
- 56.3 The neutrino and β decay. P: pauli1930, M1. M: —
- 56.4 Yukawa's meson. P: M3, lattes1947. M: —
- 56.5 Fission and the stars' energy. P: weizsacker1935, bethe1939, meitnerfrisch1939. M: —

### 57. Quantum electrodynamics

Opens on: the Lamb shift, 1 GHz that Dirac's equation does not give. From: Ch 42 (planned).

- 57.1 The measurements. Lamb–Retherford; Kusch–Foley. P: lamb1947, kuschfoley1948. M: —
- 57.2 Bethe's estimate. P: bethe1947. M: —
- 57.3 Tomonaga, Schwinger, Feynman. P: M4, M5, M6, dirac1933, feynman1948. M: path integral; Feynman diagrams. ↻ action.
- 57.4 Dyson. P: M7. M: renormalization.

### 58. Gauge fields

Opens on: a phase that can be chosen differently at every point. From: new.

- 58.1 Weyl's gauge. P: weyl1929. M: —
- 58.2 Yang and Mills. P: M8. M: Lie algebras; connections. ↻ field, symmetry.
- 58.3 Parity falls. P: leeyang1956, wu1957. M: —
- 58.4 V − A. P: feynmangellmann1958. M: —
- 58.5 Bundles. The geometry of a gauge field. P: wuyang1975. M: fibre bundles; holonomy.

## Part IX. Modern physics

### 59. Quarks and the strong interaction

Opens on: hadrons arranged in octets. From: Ch 43 (planned).

- 59.1 The eightfold way. P: gellmann1961, M9, M10. M: SU(3) representations.
- 59.2 Colour. P: greenberg1964, hannambu1965. M: —
- 59.3 Partons. SLAC–MIT. P: bloom1969, feynman1969. M: —
- 59.4 Asymptotic freedom. P: grosswilczek1973, politzer1973. M: the running coupling.

### 60. Symmetry breaking and the electroweak theory

Opens on: a massless field that should give a massive particle. From: Ch 44 (planned).

- 60.1 Goldstone and Nambu. P: nambu1960, goldstone1961. M: —
- 60.2 Partial symmetries. P: M11. M: —
- 60.3 The mechanism. P: M14, M13, guralnik1964. M: — ↻ symmetry.
- 60.4 A model of leptons. P: M12, salam1968, thooft1971. M: —
- 60.5 The evidence. Neutral currents, W and Z, the Higgs. P: hasert1973, ua1_1983, atlas2012. M: —

### 61. Fields on a lattice

Opens on: quarks that are never seen alone. From: Ch 43 (planned).

- 61.1 Ising and Onsager. P: ising1925, onsager1944. M: transfer matrices.
- 61.2 Wilson's lattice. P: wilson1974. M: — ↻ action.
- 61.3 Monte Carlo. Creutz's string tension. P: metropolis1953equation, creutz1980. M: —

[C] Interlude J. Lattice field theory in a machine. Markov chains on a lattice, the jackknife, critical slowing down,
the field action compiled. From: new.

### 62. Matter in bulk

Opens on: mercury loses all resistance at 4.2 K. From: new.

- 62.1 Superconductivity. Onnes, Meissner, London. P: onnes1911, meissner1933, london1935. M: —
- 62.2 Landau and Ginzburg. P: landau1937, ginzburglandau1950. M: order parameters.
- 62.3 BCS. P: cooper1956, M15. M: — (dashed from C9: statistical methods)
- 62.4 The renormalization group. P: kadanoff1966, wilson1971. M: RG flow; scaling.
- 62.5 Topology in matter. The quantum Hall effect. P: klitzing1980, tknn1982. M: Chern numbers.

### 63. Stars

Opens on: what holds a star up, and what lights it. From: Part XIII of the old outline (planned 36–38).

- 63.1 Polytropes. Lane, Emden. P: lane1870, emden1907. M: Lane–Emden equation.
- 63.2 Eddington's star. P: eddington1926. M: —
- 63.3 The spectra of stars. Saha, Payne. P: saha1920, payne1925. M: —
- 63.4 White dwarfs. Fowler, Chandrasekhar. P: fowler1926, chandrasekhar1931. M: —
- 63.5 Neutrinos from the Sun. P: davis1968, sno2002, superk1998. M: — (three-flavour oscillation)

### 64. Cosmology

Opens on: galaxies receding in proportion to their distance. From: Part XVI of the old outline (planned 45–46).

- 64.1 Distances. Leavitt's Cepheids. P: leavitt1912. M: —
- 64.2 Friedmann and Lemaître. P: friedmann1922, lemaitre1927. M: —
- 64.3 Hubble. P: hubble1929. M: —
- 64.4 The hot beginning. P: alpher1948, penziaswilson1965. M: —
- 64.5 Dark matter and dark energy. P: zwicky1933, rubin1970, riess1998, perlmutter1999. M: —
- 64.6 The precision era. Planck 2018 and the Hubble tension. P: planck2018, riess2022. M: —

### 65. Foundations measured

Opens on: a bound that every local hidden-variable theory obeys and quantum mechanics breaks. From: new.

- 65.1 Bell. P: M16, chsh1969. M: —
- 65.2 The tests. P: freedman1972, M17, hensen2015. M: —
- 65.3 Contextuality and free will. P: kochenspecker1967, conwaykochen2006. M: —

### 66. Open problems

Opens on: a vacuum energy 10¹²⁰ times larger than the one observed. From: new.

- 66.1 The cosmological constant. P: weinberg1989. M: —
- 66.2 Quantum gravity. P: bronstein1936, hawking1975. M: —
- 66.3 Dark matter, neutrino mass, strong CP. P: —. M: —

## Mapping from the current book

| Current | New place |
|---|---|
| Ch 1 Numbers that know their own error | Ch 1–2 (Prologue); the machine's numbers to Interlude A |
| Ch 2 Falling | Ch 5; the integrator to Interlude A and Ch 12 |
| Ch 3 Space | Ch 6 (vectors, projectiles, the ship); Ch 8 (curvature, v²/r, evolutes) |
| Ch 4 Force and mass | Ch 9 |
| Ch 5 Work and energy | Ch 13; energy from time symmetry to Ch 21 and Ch 41 |
| Ch 6 Momentum and collisions | Ch 7; the third law to Ch 9 |
| Ch 7 Universal gravitation | Ch 10; Cavendish to Ch 19 |
| Ch 8 The long run | Ch 20; symplectic methods to Interlude E; Richardson to Interlude B |
| Ch 9 Fields and potentials | Ch 19 (potential); Ch 31 (Gauss's law) |
| Ch 10 Rotation | Ch 14 |
| Ch 11 Contact | Ch 15 |
| Ch 12 Constraint and friction | Ch 15; Interlude C |
| Ch 13 Oscillators | Ch 17; the pendulum's history to Ch 8 |
| Ch 14 Waves and the speed of a push | Ch 17 |
| Ch 15 Lagrange | Ch 18 |
| Ch 16 Hamilton, phase space and chaos | Ch 21; Liouville in ensembles to Ch 29 |
| Ch 17 Charges at rest and in motion | Ch 31, 33 |
| Ch 18 Induction | Ch 34 |
| Ch 19 Maxwell's equations and light | Ch 35 |
| Ch 20 Optics | Ch 32 |
| Ch 21 Temperature and pressure | Ch 23–24 (thermodynamic part); Ch 26 (kinetic part) |
| Ch 22 Entropy and time's arrow | Ch 25 (thermodynamic part); Ch 27–29 (statistical part); Interlude G |
| Ch 23 The same speed for everyone | Ch 38–39 |
| Ch 24 Spacetime dynamics | Ch 39–40 |
| Ch 25 Clocks in gravity | Ch 41–42 |
| Ch 26 Orbits in curved spacetime | Ch 42 |
| Ch 27 Light past the Sun | Ch 42 |
| Ch 28 Gravitational waves | Ch 43 |
| Ch 29 Diffusion | Ch 22 (heat equation, Fick); Ch 30 (walkers); Interlude F |
| Ch 30 Flow | Ch 16 |
| Ch 31 The black body | Ch 44 |
| Interlude A How a computer adds | Interlude A [C] |
| Interlude B Truncation, rounding and the declared error | Interlude B [C] |
| Interlude C Solving many contacts at once | Interlude C [C] |
| Interlude D Geometry of numerical integration | Interlude E [C] |
| Interlude E Fields on a grid | Interlude H [C] (Yee); its Courant part to Interlude F [C] |
| Interlude F Curvature | Ch 41, section 41.3 (mathematics in the chapter that needs it) |
| Appendix A The engine's arithmetic | Interlude A and B [C] |
| Appendix B Numerical methods, a compendium | Appendix B (kept) |
| Appendix C Data and its uncertainty | Ch 2; Appendix C (kept) |
| Planned Ch 32–46 (old Parts XII–XVI) | Ch 48–64 as above |

## The computing thread [C]

| Interlude | After | What the chapter before made needed |
|---|---|---|
| A Numbers in a machine | Ch 5 | Galileo's distances as numbers a machine stores |
| B Stepping a law | Ch 12 | Euler's equation and his method |
| C Many contacts at once | Ch 15 | constraints and friction at many points |
| D From an action to running code | Ch 18 | a Lagrangian from which equations follow |
| E The geometry of numerical integration | Ch 21 | phase space and Liouville |
| F Fields on a grid | Ch 22 | the heat equation |
| G Ensembles in a machine | Ch 29 | Gibbs's ensembles |
| H Fields on a grid, II | Ch 35 | Maxwell's equations |
| I Unitary steps and eigenvalues | Ch 50 | the wave equation's eigenvalues |
| J Lattice field theory in a machine | Ch 61 | Wilson's lattice |

## Notes on the map

- The docx's period-2 diagram labels Maxwell 1865 as "D5"; the register gives D5 to Ampère and D10 to Maxwell 1865.
  `papers.json` uses the register's ids, so Fourier's dashed arrow goes to D10.
- A1 to M17 are the docx's ids; every other id is a lower-case author-year key, the same as `references.json` where
  the paper is already cited there.
