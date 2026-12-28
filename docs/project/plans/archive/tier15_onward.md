# The plan from Tier 15 onward

Written 2026-10-12 by the coordinating session from the owner's decisions of that day (`owner_notes_2026-10-11.md`,
items 66 and 67). It replaces the "where to stop" of `archive/beyond_tier_13.md` (sections 12 and 13) and the timing of
`architecture.md` (section 8). Tiers 14a to 15d keep their detailed plans in `archive/beyond_tier_13.md`.

## Three phases

1. Phase A: the initial design carried to its limits. Pure Python with the standard library. Each number is a proven
   range or an estimate with a label. A failing trigger opens each tier. It runs until the project builds each scenario
   that the design can model.
2. Phase R: the restructuring. It starts when speed or size blocks the last scenarios of Phase A, or when the owner
   calls it. The three engines separate. The mathematics engine gets a numerical backend (numpy, and other libraries
   where they pay). Algorithms of a better order replace the old ones.
3. Phase B is what only the restructured engine reaches. Examples are live simulations, fluids at scale, many-body
   quantum mechanics, small lattice gauge theory and the full spectra of cosmology.

Tasks in every phase are sprints of 5 to 10 minutes, at most seven agents at once
(`.claude/skills/delegation/SKILL.md`). Merges go in tier order: 13a, 14a to 14e, 15a to 15d, 16, 17, 18, 19.

## Phase A

### The gravitation line (Tier 15)

| Tier | Subject | Data the runs are set against |
| --- | --- | --- |
| 15a | clocks in gravity: the weak-field metric, proper time, the redshift | Pound and Rebka 1960, Pound and Snider 1965, GPS (Ashby 2003). Built; passed review |
| 15b | geodesics of the Schwarzschild metric: Mercury's perihelion, orbits near a black hole (the innermost stable orbit, the photon sphere, the plunge) | Mercury's residual 42.56 ± 0.94″ a century; the orbit integrator agrees with the closed form to seven digits. In build |
| 15c | light: deflection by the Sun, the Shapiro delay, a simple lens | Eddington 1919 and the VLBI measurements; Cassini 2003 (γ − 1 = (2.1 ± 2.3) × 10⁻⁵) |
| 15d | gravitational waves: the quadrupole formula, the Peters–Mathews inspiral, a chirp | the Hulse–Taylor pulsar's period decay over four decades; GW150914's chirp mass as a template |

### The quantum line (Tier 14)

| Tier | Subject | Data |
| --- | --- | --- |
| 14a | waves of matter: Schrödinger's equation in one dimension (Crank–Nicolson), diffraction, then tunnelling and the double slit | Davisson and Germer 1927 (built, passed review); the electron double slit (Tonomura 1989) |
| 14b | the atom: hydrogen's levels with proven brackets, its spectrum, the Zeeman effect; helium by a variational estimate | the Balmer lines (NIST), the Lyman series, helium's ionisation energy |
| 14c | spin, measurement and entanglement: Stern–Gerlach, two and three spins exactly, Bell and CHSH, outcomes from a recorded seed | Stern and Gerlach 1922, Aspect 1982, the loophole-free tests of 2015 |
| 14d | quantum statistics: Bose (S. N. Bose 1924) and Fermi, the black body, white dwarfs and Chandrasekhar's limit, condensation | COBE FIRAS's spectrum, Sirius B, Anderson et al. 1995 |
| 14e | nuclei: the semi-empirical mass formula, alpha decay by tunnelling (Gamow), decay chains, the Sun's proton–proton chain | the atomic mass evaluation (AME 2020), the Geiger–Nuttall law, the solar luminosity and neutrino flux |

### The continuum line (Tier 13a, from the specification)

13a.0 diffusion, 13a.1 advection, 13a.2 pressure projection: two-dimensional incompressible flow at low Reynolds
number on small grids. Data: Stokes drag on a sphere, the lid-driven cavity at Re = 100 against Ghia, Ghia and Shin
(1982), Poiseuille flow.

### Tier 16: relativistic quantum mechanics

16a: the Klein–Gordon and Dirac equations in one dimension on a grid (zitterbewegung, the Klein paradox). Tier 16b: the
fine structure of hydrogen from the exact Dirac levels, against the measured lines. The Lamb shift is the residual that
17b explains. Tier 16c: the Thomas precession and the spin–orbit coupling, which join 13b and 14c.

### Tier 17: quantum fields

| Tier | Subject | Data |
| --- | --- | --- |
| 17a | a free scalar field on a 1+1 lattice, quantized exactly by its normal modes; the vacuum's energy; the Casimir force | Lamoreaux 1997 |
| 17b | quantum electrodynamics as calculators: Klein–Nishina, Mott and Bhabha scattering; Schwinger's α/2π; Bethe's estimate of the Lamb shift; the running of α | Compton scattering data, the electron's g − 2, Lamb and Retherford 1947 (1057.8 MHz), α at the Z mass |
| 17c | lattice Monte Carlo at small sizes: φ⁴ in 1+1, U(1) gauge theory in two dimensions and the Schwinger model, the two-dimensional Ising model's critical exponents | Onsager's exact solution, the model's known spectrum |
| 17d | the standard model as calculators: the electroweak tree level (the W mass from the Fermi constant, α and the Z mass), the Z's width and the number of light neutrinos, neutrino oscillations, the CKM matrix's unitarity, the Gell-Mann–Okubo formula, the running of α_s | LEP's 2.984 ± 0.008 neutrinos, Super-Kamiokande, SNO, KamLAND, Daya Bay, the PDG's world averages |

### Tier 18: cosmology

18a: the Friedmann equations and the history of the expansion, fitted to the supernova distances, with the Hubble
tension. Tier 18b: Big Bang nucleosynthesis as a reaction network, with deuterium and helium against the observed
abundances. Tier 18c: recombination (Saha's equation, then Peebles's three-level atom), the black body of the CMB and
the sound horizon. Tier 18d: the linear growth of structure and the Jeans scale. Data: Pantheon+, Planck 2018, FIRAS,
the BBN compilations.

### Tier 19: stars

Polytropes and the Lane–Emden equation, Eddington's luminosity, Saha's ionisation in stellar atmospheres (Saha 1920,
Payne 1925), the main sequence's scaling, a simplified standard solar model. Data: the Sun's radius, luminosity and
helioseismic sound speed, stellar spectra and the H–R diagram.

### Where Phase A ends

Each of these is a scenario that fails on time or memory in pure Python. They are the triggers of the
restructuring, the way a failing scenario opens a tier:

- a two-dimensional flow at Reynolds number 1000 on a 256 × 256 grid, and any three-dimensional flow;
- Schrödinger's equation in two or three dimensions at useful resolution;
- a lattice gauge theory in four dimensions (SU(2) or SU(3) on 8⁴ and up);
- N-body systems of more than about a thousand bodies over long times;
- the CMB's angular power spectrum (the Boltzmann hierarchy);
- relativity's numerical evolution beyond spherical symmetry;
- a three-dimensional scene running live at sixty frames a second.
- the drag of a cylinder in the channel at a blockage of 1/32 or less, on sixteen places per diameter (phase A slice 25,
  tier 13a.5). A run takes about an hour in pure Python. It is the one case that tests Lamb's formula. At the blockages
  that run in minutes the walls dominate (the ratio to Lamb's value is 7 at 1/4).

## Phase R: the restructuring

1. The three engines (`architecture.md`, stages 0 to 3): `mathematics/`, `physics/` and `simulation/`. `viz/` and
   `tools/` are the interfaces, and the tier is a module constant.
2. Backends for the mathematics engine. `reference` is today's code: pure Python, proven ranges. `numeric` is numpy, and
   the sparse solvers and FFT of scipy where they pay. For the hottest loops, weigh numba or a compiled extension. Both
   keep one interface, and a scene chooses its backend. A test compares each numerical result with the reference on
   small cases.
3. Rigour at scale. The numerical backend states its error by rounding analysis (the γ_n bound for n operations). It
   also uses verified enclosures for linear systems (Rump's methods), residual bounds, or an estimate with a label. It
   never returns a silent float.
4. The mathematical optimisations: algorithms of better order. FFT and spectral methods. Multigrid and conjugate
   gradients for Poisson's equation and the pressure. Barnes–Hut and the fast multipole method for gravity. Adaptive
   steps with error control; high-order symplectic splitting; sparse matrices.

   Krylov methods for the Schrödinger propagator. Cluster updates (Wolff) for Monte Carlo.
5. Speed as a measured quantity: a benchmark per tier in CI, profiles kept, PyPy for the reference backend.
6. The platforms: Pyodide (numpy runs under it). The scene language (item 57). A live-simulation runtime with a
   real-time budget per frame and rendering decoupled from the physics step.
7. CLAUDE.md rule 1 amended at the start of Phase R: the reference engine stays in the standard library. The numerical
   backend can use numpy and the other libraries of this section. Viz does not change.

8. The port to a compiled language (the owner's item 85, 2026-10-14). After the restructuring, the engines move to a
   fast compiled language such as C++, with hard optimisation. The code stays easy to read. It keeps the names, the
   structure and the vector notation of the theory, in the code and in the docstrings. Dimensions move into the type
   system, checked at compile time at no cost when the program runs.

   Ranges use the hardware's directed rounding in place of the error-free transformations Python needs. Remove a
   run-time check only where a proof or the type system makes it redundant. Cite the proof where the check stood, and
   keep each other check (item 74).

   The Python reference engine stays the oracle. A test compares each compiled result with it on small cases. Plan the
   order and the scope when stages 1 to 7 of Phase R stand.

Estimate: two to three weeks of agent time in sprints for stages 1 to 7, with a merge freeze per stage. Plan stage 8
when they stand.

## Phase B

- Fluids in full: two and three dimensions, turbulence's statistics against Kolmogorov's −5/3, atmospheres; the
  realistic live simulations of the owner's item 62.
- Many-body quantum mechanics: Hartree–Fock and density functional theory for atoms and small molecules, band
  structure, BCS superconductivity, quantum circuits.
- Lattice QCD at small sizes: quenched SU(3) on 8⁴ to 12⁴, the static quark potential and the string tension.
- Numerical relativity: spherical collapse (Oppenheimer–Snyder), a head-on collision in reduced dimensions.
- Cosmology in full: the CMB's temperature spectrum from a simplified Boltzmann code against Planck; an N-body
  particle-mesh run of structure formation against σ₈.
- Plasmas: particle-in-cell, Landau damping against its theory.

### Advanced simulations (item 133)

Each a world, judged against a measurement, built once the numerical backend and the live runtime stand:

- Wind and weather: the flow of the atmosphere on a turning sphere (shallow water, then a layered model). The Coriolis
  force, Rossby waves, the trade winds and the jet stream, against reanalysis. Wind over a hill and in a city's streets.
  A hurricane's spiral and its pressure profile against measured storms. Sea and land breezes.
- Air on bodies: lift and stall of a wing against wind-tunnel polars. The vortex street behind a cylinder against
  Strouhal's number; a sail. A wind turbine against Betz's limit. A thrown ball's curve (Magnus) against measured
  pitches.
- Water: ocean waves and their dispersion, a tsunami crossing an ocean against a tide-gauge record, a breaking wave,
  rivers carrying sediment.
- Fire and smoke: a flame's buoyant plume, combustion's front, smoke rising in a room.
- The solid Earth: seismic waves through a layered Earth against travel-time tables, an earthquake's rupture, plate
  motion.
- Soft and granular matter: cloth, a jelly, an avalanche of grains, a silo's flow (Beverloo's law), fracture.
- Plasmas and magnetism: the solar wind, a dynamo, magnetohydrodynamic waves, an aurora's particles.
- The sky at scale: two galaxies colliding, an accretion disc, a planet forming in a protoplanetary disc, star
  formation in a collapsing cloud.
- Climate: the Earth's energy balance, the greenhouse effect from absorption lines, ice-albedo feedback.
- Life's physics: blood in an artery (Womersley), a bird's flight, a swimmer's wake, a flock (alignment rules
  against measured starling data).

## Worlds

`worlds.md` (item 69) gives the goal at the end of the project, and the rules for presets and lessons from Phase A on.
The goal is worlds in a total world language, played by a local player, and measured by the benchmark worlds W1 to W8.

## Schedule

| Block | Calendar, seven agents in sprints |
| --- | --- |
| 15b to 15d | about a week |
| 14a to 14e | about two weeks, beside the gravitation line |
| 13a | about a week, beside them |
| 16 | about a week after 14c |
| 17 | about two weeks after 16 |
| 18 and 19 | one to two weeks, beside 17 |
| Phase A in all | about five to six weeks, with the road-tree and the book alongside |
| Phase R | two to three weeks |
| Phase B | open, scenario by scenario |
