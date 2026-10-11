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

## General relativity: status and plan

Not built. Tier 13b gives the flat spacetime it needs (4-vectors, proper time, the Minkowski metric). The plan
(`beyond_tier_13.md`, sections 7 to 10) is four tiers:

- 15a, clocks in gravity: a clock's rate depends on its height (Pound and Rebka 1960, GPS's 38 μs a day);
  the metric enters as a function of place.
- 15b, geodesics in the Schwarzschild metric: Mercury's perihelion advancing 42.98″ a century beside
  Le Verrier's and modern figures; orbits near a black hole; the innermost stable orbit.
- 15c, light and time delay: the Sun's deflection of starlight (1919 and the modern VLBI figures), the Shapiro
  delay (Cassini 2003).
- 15d, gravitational waves: the quadrupole formula and the Peters–Mathews inspiral against the Hulse–Taylor
  pulsar's 40-year record and LIGO's first event as a template. A full merger (numerical relativity) is beyond
  a pure-Python engine.

All four fit the engine's means (geodesics take microseconds a step; a century of Mercury runs in seconds).

## Quantum mechanics and after: status and plan

Not built. The plan is four tiers and a sketch:

- 14a, waves of matter: the black body (Planck 1900) and the photoelectric effect as data; the Schrödinger
  equation in one dimension on a grid (Crank–Nicolson), its error declared; the particle in a box, tunnelling, the
  double slit as a demonstration.
- 14b, the atom: hydrogen's levels from the radial equation with proven brackets; spectra against the measured
  lines; the classical atom's collapse (from Tier 11c) as the trigger.
- 14c, spin, measurement and entanglement: Stern–Gerlach, two and three spins exactly, Bell's inequality against
  Aspect's and the loophole-free tests; measurement outcomes drawn from a recorded seed.
- 14d, quantum statistics: Bose and Fermi statistics (S. N. Bose 1924), white dwarfs and Chandrasekhar's limit,
  as data comparisons resting on Tier 12.
- 16, a sketch: the Dirac equation in one dimension (zitterbewegung, the Klein paradox), a scalar field on a 1+1
  lattice as quantized oscillators, the Casimir force; QED's g − 2 shown as a number with a statement of where a
  from-scratch engine stops.

Quantum field theory proper, the standard model and cosmology lie past what the pure-Python engine can compute
(lattice field theory needs a 4D grid). They enter the project through the book and the road-tree, each with the
demonstrations a small engine can give (a toy lattice, the Friedmann equations for an expanding universe, a fit of
ΛCDM's parameters to supernova distances).

## The direction from here (item 63)

1. Finish the open branches of Tiers 1 to 8 in merge order (days).
2. Start the two advanced lines in parallel now: 14a (waves of matter) and 15a (clocks in gravity), each opened by
   its failing trigger, built on Haiku with Opus reviews; then 14b and 15b, 14c and 15c.
3. Tier 13a's three sub-tiers beside them, since fluids feed the later astrophysics and the live simulations.
4. A cosmology tier after 15c: the Friedmann equations, the expansion's history fitted to supernova distances and
   the cosmic microwave background's temperature, ΛCDM's parameters with their uncertainties.
5. The road-tree of physics (`history_roadtree.md`) beside all of it, as the backbone of the book's new form.

Estimates, from the rates observed since 2026-10-08 (a Haiku build task 60 to 90 minutes, a usage limit every five
or so hours of full load): 14a and 15a, about two days each including review; the quantum line to 14c and the
relativity line to 15c, two to three weeks of calendar time with five slots; the cosmology tier a week after.

## The end phase, and the longer vision (item 62)

The restructuring separates the physics engine, the mathematics library and the simulation (`architecture.md`);
the scene language lets a whole scene be programmed (item 57); the engine runs in the browser through Pyodide
(item 43); the platforms follow (`platforms.md`). The owner's long-term aim builds on that separation: an advanced
engine for realistic live simulations. What that needs beyond the present engine (speed, a numerical backend, the
fluids of 13a, ephemerides) is a decision for the restructuring, written up when it begins.
