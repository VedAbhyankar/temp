# Status and plans, tier by tier

Written 2026-10-11 by the coordinating session (session_01VY74ta6zghaePx228pSmQu) for the owner (item 65: at the
level of capabilities, tiers and plans). Kept current at each stop. The open branches and their order are in
`HANDOVER.md` section 8; the history of physics and the book's new form are in `history_roadtree.md`.

## Where the project stands

Every tier of the specification from 0 to 13b has its engine package on `main`, with presets and a lesson for every
tier but 11b (engine, data and six presets only). Every tier from 0 to 19 is on `main`, 545 presets in all, counted
from `simulation.presets.ALL` at `main`'s head (`20d0d1f4`, 2026-10-24) and grouped by tier; `HANDOVER.md` section 4
gives each tier's count. Beyond the specification, Phase A's slices were built on their own branches and merged into
`main` on 2026-10-16 to 19, one at a time in tier order, each by its own gate (item 110). Phase A is complete: all 28
slices of `archive/phase_a_rest.md` are merged. Tier 13a has its slices 13a.0 to 13a.2.2 and the flows as Scene systems on
`main` (merged 2026-10-16). The agents work at two speeds (item 111, `archive/consolidation.md`): a front that merges and builds, a rear that runs the
rigour sweep from Tier 0; the sweep's coverage of every tier is `rigor_sweep.md` section 7. The table below was written on 2026-10-11:
its "Open now" column is history, and `HANDOVER.md` section 4 holds each tier's present state.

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
| 11b | Induction | Faraday's law, moving magnets; six presets (2026-10-18): a magnet through a ring, Faraday's ring of 1831, Levin's copper pipe and its stacks of magnets, a bar on rails, Lenz's law reversed | the lesson is missing; the rings and pipes are not drawn in the sandbox | the lesson; an overlay for rings and pipes |
| 11c | Fields that move | Maxwell's equations on a grid, the absorbing boundary, retarded fields | a re-opening and history batch B11 (saved reviews) | |
| 11d | Optics | Rays as a limit of waves, interference, diffraction, the optical bench | none | grid optics, B10 |
| 12 | Many bodies | Gases, Brownian motion, engines, the Ising model, the demon, entropy | none | |
| 13a | Continuum mechanics and fluids | 13a.0 diffusion (FTCS, Crank–Nicolson), 13a.1 upwind advection, 13a.2 the pressure projection, 13a.2.2 the lid-driven cavity against Ghia, Ghia and Shin (record `GHIA_1982`, UNVERIFIED); the flows as Scene systems; 12 presets | the audit's sprints (`docs/notes/rigor/archive/tier13a_audit.md`, section 6.1 for the merged branch) | Poiseuille's flow against Hagen and Poiseuille's data (G3) |
| 13b | Special relativity | 4-vectors, the Lorentz transformation, clocks, E = mc² | batch 3 (the Sun's pull arriving late; saved, lesson left) | finish batch 3 |
| 14a | Waves of matter | On `main` (2026-10-16, item 110): de Broglie's wavelength against Davisson and Germer, Crank–Nicolson on a grid with walls, the free packet, the box, tunnelling, the electron double slit (illustrative geometry), the complex discs (M1); 7 presets | the audit's sprints, D1 to D20 (`docs/notes/rigor/archive/tier14a_audit.md`) | Tonomura's geometry read; the wave function in the Scene (slice 16) |
| 14b | The atom | On `main` (2026-10-16, item 110): the radial equation by Numerov, the levels, the Balmer lines against NIST ASD (record `BALMER_AIR`), the Zeeman effect, the orbitals and H₂⁺; 17 presets | the audit's sprints, D1 to D15 (`docs/notes/rigor/archive/tier14b_audit.md`), D2's proven enclosure first | helium by a variational estimate (slice 18) |
| 14c | Spin and entanglement | On `main` (2026-10-16, item 110): Stern and Gerlach's two spots, spinors and Born's probabilities, three filters, the singlet and the CHSH sum against Bell's local model, beside Hensen's S (record `BELL_TESTS`); spin beams and pairs as Scene systems with a panel; 4 presets | the audit's sprints, D1 to D18 (`docs/notes/rigor/archive/tier14c_audit.md`), the complex disc and the operator type first | the 1922 figures and Aspect 1982 in records (D16); SU(2) (owner question 8) |
| 14d | Quantum statistics | On `main` (2026-10-16, item 110): the cavity's modes, Rayleigh–Jeans against Planck, the peak and a T⁴ at FIRAS's T (record `FIRAS`), the Fermi gas, Lane's equation and Chandrasekhar's limit against Sirius B (record `SIRIUS B`); 4 presets | the audit's sprints (`docs/notes/rigor/archive/tier14d_audit.md`, its gate review) | the 43 FIRAS spectral points in a record and a fit |
| 14e | Nuclei | On `main` (2026-10-16, item 110): binding energies from AME 2020 (record `NUCLEI`), the semi-empirical mass formula fitted with its residual as model error, Gamow's alpha decay and Geiger–Nuttall against NUBASE 2020 (record `ALPHA_DECAY`); 9 presets | the audit's sprints (`docs/notes/rigor/archive/tier14e_audit.md`, its gate review) | the Julian year read in NUBASE's text (D10) |
| 15a | Clocks in gravity | On `main` (2026-10-17, item 110): the weak-field metric, a clock's rate with its first-order remainder proven, Pound and Rebka (record `GRAVITY_CLOCKS`), GPS's daily gain beside Ashby; 13b's A13.16 re-opened (item 112); 2 presets | the partial audit's sprints (`docs/notes/rigor/archive/tier15a_audit.md`), D9's weak-field clock in the Scene first | the satellite as an orbit once a relativistic scene pulls bodies (D7) |
| 15b | Geodesics | On `main` (2026-10-17, item 110): the Schwarzschild orbit equation, Mercury's perihelion against Clemence's residual (records `mercury`, `MERCURY_PERIHELION`), the black hole's orbits, the innermost stable orbit and the plunge; 2 presets | the partial audit's sprints (`docs/notes/rigor/archive/tier15b_audit.md`), Sprint 5's enclosure of the advance by the AGM first | |
| 15c | Light | On `main` (2026-10-17, item 110): the null orbit's deflection against Soldner, 1919 and VLBI (record `SUN_BENDS_LIGHT`), the Shapiro delay and the metric's γ against Cassini (record `SHAPIRO_DELAY_CASSINI`); 2 presets | the partial audit's sprints (`docs/notes/rigor/archive/tier15c_audit.md`) | the lens (D13); 1919 and Cassini read in the papers |
| 15d | Gravitational waves | On `main` (2026-10-17, item 110): Peters and Mathews' decay against the Hulse–Taylor pulsar (record `HULSE_TAYLOR`, 1.16σ), GW150914's chirp mass (record `GW150914`); 3 presets | the gate audit's sprints (`docs/notes/rigor/archive/tier15d_audit.md`); an Opus audit | the quadrupole formula's model error |
| 16a | Relativistic waves | On `main` (2026-10-17, item 110): Klein–Gordon by leapfrog, Dirac's zitterbewegung, Klein's step; 5 presets | the gate audit's sprints (`docs/notes/rigor/archive/tier16a_audit.md`); an Opus audit | the Opus audit |
| 16b | Hydrogen's fine structure | On `main` (2026-10-17, item 110): Dirac's levels with the reduced mass against NIST's n = 2 and n = 3 levels (record `HYDROGEN_LEVELS`), the anomaly's part (Tier 0's record, Fan 2023), the Lamb shift as the residual; 3 presets | the audit's sprints (`docs/notes/rigor/archive/tier16b_audit.md`) | the Lamb shift's radiative terms (Tier 17b) |
| 16c | Thomas precession and the spin–orbit coupling | On `main` (slice 11, `build/phase-a-s11`, merged after its review fixes): the Thomas doublet and the Wigner rotation of two boosts; 2 presets | no row in section 7 yet | |
| 17a | A field on a lattice | On `main` (2026-10-17, item 110): the chain quantized, the vacuum energy and the Casimir term in 1+1 dimensions, the 3D plates; Casimir 1948 and Lamoreaux 1997 as records (`CASIMIR`); 1 preset | the audit's sprints (`docs/notes/rigor/archive/tier17a_audit.md`) | the sphere–plate sum; Lamoreaux's ± convention read |
| 17b | QED as calculators | On `main` (2026-10-17, item 110): the anomaly's series order by order with its model errors against Fan 2023 (Tier 0's record), Klein–Nishina; 5 presets | the audit's sprints (`docs/notes/rigor/archive/tier17b_audit.md`) | the Lamb shift's radiative terms for 16b |
| 17c | Lattice Monte Carlo | On `main` (2026-10-17, item 110): Binder's crossing against Onsager's kT_c/J in its jackknife σ, β/ν against Yang, the drift with the size; 7 presets | the audit's sprints (`docs/notes/rigor/archive/tier17c_audit.md`) | the breakdown and alternate-universe presets |
| 17d | The standard model as calculators | On `main` (2026-10-17, item 110): the Z's widths at tree level with their model error, N_ν from LEP's invisible width, the W's mass at tree level and Δr; records in `electroweak`; 6 presets | the audit's sprints (`docs/notes/rigor/archive/tier17d_audit.md`) | the loop values recorded for the W rows |
| 18a | Cosmology: the expansion's history | On `main` (2026-10-17, item 110): Friedmann's H(z), the supernovae against Einstein–de Sitter and ΛCDM (Pantheon+SH0ES), the age against Planck and the globular clusters, the Hubble tension; records in `cosmology` and `pantheon_plus`; 7 presets | the audit's sprints (`docs/notes/rigor/archive/tier18a_audit.md`) | galaxies as bodies past Newton's domain |
| 18b | The first minutes | On `main` (merged 2026-10-19, item 130): Big Bang nucleosynthesis as a reaction network, the age through pair annihilation; 0 presets | no row in section 7 yet | |
| 18c | Recombination | On `main` (merged 2026-10-19, item 130): Saha's equation, the last scattering at Planck's z_*; 2 presets | no row in section 7 yet | |
| 18d | The growth of structure | On `main` (slice 15, `build/phase-a-s15`): the linear growth D(a) and the Jeans scales; 2 presets | no row in section 7 yet | |
| 19 | Stars | On `main` (2026-10-17, item 110): the Sun as a polytrope against the standard solar model, Eddington's limit, Saha's Balmer peak against A0V; records `SUN` and `STELLAR_TYPES`; 3 presets | the audit's sprints (`docs/notes/rigor/archive/tier19_audit.md`) | nuclear burning and the solar neutrinos |

## From Tier 15 onward

The full plan is `tier15_onward.md` (the owner's items 66 and 67, 2026-10-12). Its three phases:

- Phase A carries the initial design (pure Python, proven ranges) to its limits, and is complete as of 2026-10-24 (all 28 slices of `archive/phase_a_rest.md` merged). Gravitation runs 15a to 15d:
  clocks, Mercury and black-hole orbits, light and its delay, gravitational waves. Quantum runs 14a to 14e: waves of
  matter, the atom, spin and entanglement, quantum statistics, nuclei. Continua are 13a. Then come 16, relativistic
  quantum mechanics; 17, quantum fields (a lattice field, QED and the standard model as calculators against data,
  small lattice Monte Carlo); 18, cosmology (expansion, nucleosynthesis, recombination, growth); and 19, stars.
- Phase R, the restructuring, starts when the remaining scenarios are blocked by speed. It separates the engines,
  adds a numerical backend (numpy and the libraries that pay) beside the reference engine, makes rigour work at
  scale, adopts better-ordered algorithms, and builds the live-simulation runtime.
- Phase B is what only the restructured engine reaches: fluids at scale, many-body quantum mechanics, small lattice
  QCD, the CMB spectrum, structure formation, plasmas, and the realistic live simulations.

State at 23:30 UTC, 2026-10-12. Every tier of Phase A has its first slices built: 13a.0 to 13a.2 (diffusion,
advection, projection and the cavity), 14a to 14e, 15a to 15d, 16a and 16b, 17a, 17b and 17d, 18a, 19; all passed Opus
review except 17c and 17d (in build and review). Results set against data: the Hulse–Taylor decay at 1.16σ, the
electron's anomaly closed to −0.4σ, hydrogen's fine structure to −0.53σ once a_e is included, N_ν = 3 from the Z's
width, Pantheon+'s Ω_m, the Hubble tension at 4.9σ. Tiers 7 and 8 are on `main`. The worlds plan (item 69) began
with the Millennium Bridge's walkers. The road-tree has 155 nodes across all fourteen lanes.

Estimates: Phase A about five to six weeks with seven agents in sprints, the road-tree and the book alongside;
Phase R two to three weeks; Phase B open, scenario by scenario.
