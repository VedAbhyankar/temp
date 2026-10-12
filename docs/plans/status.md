# Status and plans, tier by tier

Written 2026-10-11 by the coordinating session (session_01VY74ta6zghaePx228pSmQu) for the owner (item 65: at the
level of capabilities, tiers and plans). Kept current at each stop. The open branches and their order are in
`HANDOVER.md` section 8; the history of physics and the book's new form are in `history_roadtree.md`.

## Where the project stands

Every tier of the specification from 0 to 12 and 13b has its engine package, its presets and its lesson on `main`:
about 33 000 lines of engine code in eighteen packages, 405 presets, sixteen lessons. Tier 13a (continuum mechanics)
is the one tier of the specification not begun. Nothing beyond the specification (quantum mechanics, general
relativity) is built; both are planned in `beyond_tier_13.md`, adopted as an amendment (decision 15).

## Tier by tier

| Tier | Subject | Built | Open now | Next |
| --- | --- | --- | --- | --- |
| 0 | Motion on a line; quantities with units and proven ranges | Closed and re-opened for the owner's notes: scheduled changes that add on top of a preset's settings; ranges printed as \|x\| ≤ r and rounded up | none | |
| 1 | Vectors, angles, the metric of space, curvilinear motion | Closed; the norm as a choice, circular and curvilinear motion, tangent and normal | handedness and the right-hand rule (passed review, merging) | |
| 2 | Forces and mass | Closed; Newton's three laws with their alternate universes (negative mass, direction-dependent inertia, Aristotle's world) | none | |
| 3 | Work and energy | Closed; work as a line integral, conservative forces, heat in a bath, quadratic drag | none | the lessons' general-then-particular rework (owner notes 6 and 7, with the book) |
| 4 | Momentum and collisions | Closed; Newton's pendulums, collisions that break momentum | a body that sheds mass (Tsiolkovsky, Goddard 1926) and Descartes's rules of impact: both passed review, merging | |
| 5 | Gravitation, integrators, the environment | The largest tier: Kepler, Newton's predictions (Halley, Neptune, the Moon test, the tides), proven step bounds, capture into orbit, the phase-space picture | J2 and the turning Earth; the step bound on hyperbolas: both passed review, merging | the mission line (`mission.md`): the Sun and Moon from an ephemeris, guidance |
| 6 | Rotation and rigid bodies | Closed; turning frames, three-axis rotation (the tennis racket) | the three-axis and four-axis views (done, merging) | |
| 7 | Collision detection and impulses | Closed | restitution that falls with speed (Saturn's rings): in review | |
| 8 | Constraints, contact, friction | Joints, stacks, rolling bodies with ranges | the pulley (Atwood, Amontons), friction that grows with rest (Coulomb 1785), Galileo's folio 116v off the shelf: in build or review | |
| 9 | Oscillation and waves | Springs, chains, the wave equation on a grid, drag | none | |
| 10 | The principle of least action | Lagrange, Hamilton, Noether, chaos | history batch B7 (saved, unreviewed) | B3b Maupertuis |
| 11a | Charge and electrostatics | Coulomb's law, fields, potentials, Coulomb's and Millikan's data | none | the owner's note 52: charge treated with the rigour gravity has |
| 11b | Induction | Faraday's law, moving magnets | the branch's review (saved); the lesson is missing | review, lesson |
| 11c | Fields that move | Maxwell's equations on a grid, the absorbing boundary, retarded fields | a re-opening and history batch B11 (saved reviews) | |
| 11d | Optics | Rays as a limit of waves, interference, diffraction, the optical bench | none | grid optics, B10 |
| 12 | Many bodies | Gases, Brownian motion, engines, the Ising model, the demon, entropy | none | |
| 13a | Continuum mechanics and fluids | not begun | | 13a.0 diffusion, 13a.1 advection, 13a.2 pressure projection (the specification's sub-tiers) |
| 13b | Special relativity | 4-vectors, the Lorentz transformation, clocks, E = mc² | batch 3 (the Sun's pull arriving late; saved, lesson left) | finish batch 3 |

## From Tier 15 onward

The full plan is `tier15_onward.md` (the owner's items 66 and 67, 2026-10-12). Its three phases:

- Phase A carries the initial design (pure Python, proven ranges) to its limits. Gravitation runs 15a to 15d:
  clocks, Mercury and black-hole orbits, light and its delay, gravitational waves. Quantum runs 14a to 14e: waves of
  matter, the atom, spin and entanglement, quantum statistics, nuclei. Continua are 13a. Then come 16, relativistic
  quantum mechanics; 17, quantum fields (a lattice field, QED and the standard model as calculators against data,
  small lattice Monte Carlo); 18, cosmology (expansion, nucleosynthesis, recombination, growth); and 19, stars.
- Phase R, the restructuring, starts when the remaining scenarios are blocked by speed. It separates the engines,
  adds a numerical backend (numpy and the libraries that pay) beside the reference engine, makes rigour work at
  scale, adopts better-ordered algorithms, and builds the live-simulation runtime.
- Phase B is what only the restructured engine reaches: fluids at scale, many-body quantum mechanics, small lattice
  QCD, the CMB spectrum, structure formation, plasmas, and the realistic live simulations.

State at 18:30 UTC, 2026-10-12. Passed Opus review: 13a.0 (diffusion), 14a (waves of matter, tunnelling), 14b
(hydrogen against NIST), 15a (clocks), 15b (Mercury to seven digits), 15c (deflection and the Shapiro delay against
Cassini), 15d's first slice (the Hulse–Taylor decay at 1.16σ). Built and awaiting review: 13a.1 (advection, the grid
as a Scene system with its view), 14c (Stern–Gerlach, two spins, CHSH at 2√2 against Hensen 2015). In build: 14d (the
black body against FIRAS), 15d's chirp (GW150914). The history road-tree's skeleton has 142 nodes across all fourteen
lanes; its first review is reconciling duplicates.

Estimates: Phase A about five to six weeks with seven agents in sprints, the road-tree and the book alongside;
Phase R two to three weeks; Phase B open, scenario by scenario.
