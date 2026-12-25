# Status

> The goal (2026-12-25, the owner's word): a general physics world simulator and solver from first principles,
> evolved to include numerical methods; not replicating known experiments or implementing just enough for known
> phenomena. It binds this file and every plan: `docs/project/GOAL.md`. The engine is mapped onto it in
> `docs/project/plans/general_solver_rework.md`. Where this file differs, the goal wins.

This file is the one status document of the project. It gives the state of each tier, the work in hand, the open
work and the scoreboard. `docs/project/plans/roadmap.md` gives the plan and the order of the work. The owner's notes
(`owner_notes_2026-10-11.md`) give each decision with its date.

## The tiers

Each tier from 0 to 19 is on `main`. Each tier has its engine package, its presets and its lesson
(`docs/notes/tier_notes/tierN.md`). Tier 11b has no lesson. Phase A is complete. Phase R stage 1 (the three
engines) is on `main`. The rest of Phase R and Phase B have not started (`tier15_onward.md`).

The rigour audit of each tier is a record in `docs/notes/rigor/archive/`. The open findings are in
`rigor_sweep.md`, sections 7 and 8.

| Tier | Subject | What the tier does |
| --- | --- | --- |
| 0 | Motion on a line; quantities with units and proven ranges | Closed and re-opened for the owner's notes: scheduled changes that add on top of a preset's settings; ranges printed as \|x\| ≤ r and rounded up |
| 1 | Vectors, angles, the metric of space, curvilinear motion | Closed; the norm as a choice, circular and curvilinear motion, tangent and normal |
| 2 | Forces and mass | Closed; Newton's three laws with their alternate universes (negative mass, direction-dependent inertia, Aristotle's world) |
| 3 | Work and energy | Closed; work as a line integral, conservative forces, heat in a bath, quadratic drag |
| 4 | Momentum and collisions | Closed; Newton's pendulums, collisions that break momentum |
| 5 | Gravitation, integrators, the environment | The largest tier: Kepler, Newton's predictions (Halley, Neptune, the Moon test, the tides), proven step bounds, capture into orbit, the phase-space picture |
| 6 | Rotation and rigid bodies | Closed; turning frames, three-axis rotation (the tennis racket) |
| 7 | Collision detection and impulses | Closed |
| 8 | Constraints, contact, friction | Joints, stacks, rolling bodies with ranges |
| 9 | Oscillation and waves | Springs, chains, the wave equation on a grid, drag |
| 10 | The principle of least action | Lagrange, Hamilton, Noether, chaos |
| 11a | Charge and electrostatics | Coulomb's law, fields, potentials, Coulomb's and Millikan's data |
| 11b | Induction | Faraday's law, moving magnets: a magnet through a ring, Faraday's ring of 1831, Levin's copper pipe and its stacks of magnets, a bar on rails, Lenz's law reversed |
| 11c | Fields that move | Maxwell's equations on a grid, the absorbing boundary, retarded fields |
| 11d | Optics | Rays as a limit of waves, interference, diffraction, the optical bench |
| 12 | Many bodies | Gases, Brownian motion, engines, the Ising model, the demon, entropy |
| 13a | Continuum mechanics and fluids | 13a.0 diffusion (FTCS, Crank–Nicolson), 13a.1 upwind advection, 13a.2 the pressure projection, 13a.2.2 the lid-driven cavity against Ghia, Ghia and Shin (record `GHIA_1982`, UNVERIFIED); the flows as Scene systems |
| 13b | Special relativity | 4-vectors, the Lorentz transformation, clocks, E = mc² |
| 14a | Waves of matter | de Broglie's wavelength against Davisson and Germer, Crank–Nicolson on a grid with walls, the free packet, the box, tunnelling, the electron double slit (illustrative geometry), the complex discs (M1) |
| 14b | The atom | the radial equation by Numerov, the levels, the Balmer lines against NIST ASD (record `BALMER_AIR`), the Zeeman effect, the orbitals and H₂⁺ |
| 14c | Spin and entanglement | Stern and Gerlach's two spots, spinors and Born's probabilities, three filters, the singlet and the CHSH sum against Bell's local model, beside Hensen's S (record `BELL_TESTS`); spin beams and pairs as Scene systems with a panel |
| 14d | Quantum statistics | the cavity's modes, Rayleigh–Jeans against Planck, the peak and a T⁴ at FIRAS's T (record `FIRAS`), the Fermi gas, Lane's equation and Chandrasekhar's limit against Sirius B (record `SIRIUS B`) |
| 14e | Nuclei | binding energies from AME 2020 (record `NUCLEI`), the semi-empirical mass formula fitted with its residual as model error, Gamow's alpha decay and Geiger–Nuttall against NUBASE 2020 (record `ALPHA_DECAY`) |
| 15a | Clocks in gravity | the weak-field metric, a clock's rate with its first-order remainder proven, Pound and Rebka (record `GRAVITY_CLOCKS`), GPS's daily gain beside Ashby; 13b's A13.16 re-opened (item 112) |
| 15b | Geodesics | the Schwarzschild orbit equation, Mercury's perihelion against Clemence's residual (records `mercury`, `MERCURY_PERIHELION`), the black hole's orbits, the innermost stable orbit and the plunge |
| 15c | Light | the null orbit's deflection against Soldner, 1919 and VLBI (record `SUN_BENDS_LIGHT`), the Shapiro delay and the metric's γ against Cassini (record `SHAPIRO_DELAY_CASSINI`) |
| 15d | Gravitational waves | Peters and Mathews' decay against the Hulse–Taylor pulsar (record `HULSE_TAYLOR`, 1.16σ), GW150914's chirp mass (record `GW150914`) |
| 16a | Relativistic waves | Klein–Gordon by leapfrog, Dirac's zitterbewegung, Klein's step |
| 16b | Hydrogen's fine structure | Dirac's levels with the reduced mass against NIST's n = 2 and n = 3 levels (record `HYDROGEN_LEVELS`), the anomaly's part (Tier 0's record, Fan 2023), the Lamb shift as the residual |
| 16c | Thomas precession and the spin–orbit coupling | the Thomas doublet and the Wigner rotation of two boosts |
| 17a | A field on a lattice | the chain quantized, the vacuum energy and the Casimir term in 1+1 dimensions, the 3D plates; Casimir 1948 and Lamoreaux 1997 as records (`CASIMIR`) |
| 17b | QED as calculators | the anomaly's series order by order with its model errors against Fan 2023 (Tier 0's record), Klein–Nishina |
| 17c | Lattice Monte Carlo | Binder's crossing against Onsager's kT_c/J in its jackknife σ, β/ν against Yang, the drift with the size |
| 17d | The standard model as calculators | the Z's widths at tree level with their model error, N_ν from LEP's invisible width, the W's mass at tree level and Δr; records in `electroweak` |
| 18a | Cosmology: the expansion's history | Friedmann's H(z), the supernovae against Einstein–de Sitter and ΛCDM (Pantheon+SH0ES), the age against Planck and the globular clusters, the Hubble tension; records in `cosmology` and `pantheon_plus` |
| 18b | The first minutes | Big Bang nucleosynthesis as a reaction network, the age through pair annihilation |
| 18c | Recombination | Saha's equation, the last scattering at Planck's z_* |
| 18d | The growth of structure | the linear growth D(a) and the Jeans scales |
| 19 | Stars | the Sun as a polytrope against the standard solar model, Eddington's limit, Saha's Balmer peak against A0V; records `SUN` and `STELLAR_TYPES` |

## The work in hand

The march visits the tiers in the order of the book (`roadmap.md`, owner note 146). Each stop follows
`docs/project/stop.md` to the criteria of `docs/project/depth.md`.

- Stop 1 (Tiers 0 and 1, Chapters 1 to 3 and Interlude A) is in its review. The findings are in
  `docs/project/stops/stop01_review_notes.md`. The owner signs off on Stop 1 as the bar for the next stops.
- The scene language: the programs are the source of the presets of Tiers 0 and 1 (owner note 162). The language
  of the action (`action_language.md`, owner notes 170 and 171) takes Tiers 0 to 4 through the action.
- The lab: the explainers of Tiers 0 and 1 are rewritten with their mathematics and figures (owner note 172).
- The sandbox: the sprints of `sandbox_look.md` are on `main`. The sweep of Tiers 0 and 1 is in `docs/lab/sandbox_sweep.md`.
- The documents: each Markdown file outside the book goes to ASD-STE100 (owner note 173).

## The open work

Take the work in this order. When an item is on `main`, remove it.

1. The sunset (owner note 126). Tag the tip of `main` as `archive/main-full-history`. Squash `main` into one root
   commit only after the owner gives the word. Then build `history/tiered` from the tag, tier by tier.
2. Phase R stage 2 (`architecture.md`, section 6). Stage 4, the numerical backend with numpy, waits for the
   owner's word (item 142).
3. The rigour backlog (`rigor_sweep.md`, section 8), on short branches, in tier order.
4. The book (`docs/book/QUEUE.md`): the chapters are rewritten in reading order (owner note 141).
5. The lab (`docs/lab/FEEDBACK.md`, owner note 132): the presets and their texts, tier by tier.
6. The advanced simulations of Phase B (owner note 133, `tier15_onward.md`). They wait for the restructured engine.
7. The guides (owner note 134). Write a memory guard for the long runs. The project cites some sources from an
   abstract only: read each in full, or mark it "not read".

The owner's rule of 2026-12-02 (note 167): run the tests of the files that you change. Do not run the full suite.
When a test shows a defect, fix the defect in the code (note 165).

## The scoreboard

The scoreboard, each figure read from the repository or a run. `tools/scoreboard.py` writes the rows it owns:

| Measure | Value | Date | Read from |
| --- | --- | --- | --- |
| Tiers through the tier pass (families, gate, clarity) | 0 of 38; Tier 13a's families merged (65394c44), its gate and clarity next | 2026-11-15 | `roadmap.md` section 2, lane A |
| Presets | 558 | 2026-11-29 | `simulation.presets.ALL` |
| Sandbox frame time (target 16.7 ms) | median 58.8 ms; 159 of 540 presets within 16.7 ms; worst ISING_CRITICAL_SLOWING_DOWN 163 s a frame (a shared machine: upper bounds, good to about 2x) | 2026-11-15 | `docs/lab/performance.md` |
| Presets the scene language says whole | 186 of 558 (288 partly, 4 does not compile, 21 writer fails) | 2026-11-29 | `docs/lab/language_coverage.md`, by `tools/language_coverage.py` |
| Failing tests known | 9 files not passing, of 441 run | 2026-10-25 | the list below |
| The suite | 441 files, 13.2 CPU hours | 2026-10-25 | `logs/night_20261025_135246/` |
| Docstrings past six lines | 507 | 2026-11-29 | `tools/worklist.py --json` |
| The book | 2 chapter maps on main, rewritten in the owner's order, of 46 chapters and 7 interludes | 2026-11-29 | `git ls-files docs/book/maps` (the chapter maps) |
| Films | 5 made, of 12 flagships and one or more a tier | 2026-10-19 | `docs/project/plans/films.md` |
| Lab ledger | 10 met, 32 partly, 12 unmet of 54 notes | 2026-11-14 | `docs/lab/FEEDBACK.md` |
| Bare `math` calls | 658 plain floats, 51 inside a proven bound | 2026-11-29 | `tools/worklist.py --json` |
| Explainers missing a template section | 74 | 2026-11-29 | `tools/worklist.py --json` |
| Presets with no moment line | 108 | 2026-11-29 | `tools/worklist.py --json` |
| Presets with a literal 9.8 or 9.81 | 8 | 2026-11-29 | `tools/worklist.py --json` |
| Presets not linked from their lesson | 11 | 2026-11-29 | `tools/worklist.py --json` |
| Lesson passages with no figure (heuristic) | 823 | 2026-11-29 | `tools/worklist.py --json` |
| Rigour backlog items naming a tier | 16 | 2026-11-29 | `tools/worklist.py --json` |
