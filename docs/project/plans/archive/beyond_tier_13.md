# Plan beyond Tier 13: quantum mechanics, general relativity, and the edge

Draft, 2026-10-06. A proposal for the owner. The spec forbids specifying general relativity, quantum mechanics and
field theory ahead of their triggers; adopting this plan amends the spec, and every tier below still opens only when
its trigger fails in the engine as it then stands. It builds on `docs/project/plans/tiers_8_to_13.md` (branch
`wip/plans-tiers-8-13`), in particular Tier 11's split (11c, Maxwell's equations on a grid; 11d, optics), Tier 12
(statistical mechanics) and Tier 13b (special relativity).

## Data

Every trigger is set against what nature was measured to do (`docs/guides/data.md`). A figure marked *verify* is
recalled from the literature and must be checked against its source before it enters `simulation/datasets/`; a
figure is never entered unchecked.

## 1. The sequence

From 2026-10-12 the sequence and the phases after Tier 15 are in `tier15_onward.md`: Tiers 14e, 16, 17, 18 and 19 are
added, sections 12 and 13's "where to stop" are replaced by Phase A's limits, and 14a's trigger moved to Davisson and
Germer (the classical atom is 14b's).


```
Tier 11c Maxwell on a grid ─┐
Tier 12 statistical mech. ──┼─> 14a waves of matter ─> 14b the atom ─> 14c spin, measurement, entanglement
Tier 13b relativity ────────┤                              └─> 14d quantum statistics (needs 12)
                            └─> 15a curved time ─> 15b geodesics ─> 15c light and orbits ─> 15d gravitational waves
14c + 13b ─> 16 (a sketch): relativistic quantum mechanics, lattice fields
```

Two lines run in parallel once Tier 13b is closed: the quantum line (14a to 14d, one agent each after 14a) and the
gravitation line (15a to 15d). The guide pages and the sandbox's new views (a wave function, a curved-space view)
are separate workstreams.

## 2. Foundational assumptions these tiers relax

| Spec id | Assumption | Relaxed at | How |
|---|---|---|---|
| A6 | Space and time continuous | 14a, 14b | Space stays continuous; quantization comes from boundary conditions on a continuous wave (a standing wave has whole numbers of half wavelengths). The grid is numerical, its error declared. |
| A8 | Dynamics deterministic | 14c | The wave function evolves deterministically; a measurement's outcome is drawn by the Born rule from `random.Random(seed)`, the seed recorded, so a run stays reproducible. |
| A3 | Flat metric | 15a | Minkowski (13b) becomes a curved metric g_μν; the vector type gains a metric argument at each point. |
| A4 | One clock | 15a | Already per body at 13b; at 15a a clock's rate depends on where it sits (gravitational time dilation). |
| A9 | Mass separate from energy | (13b) | Already relaxed; 15 makes energy the source of gravity through the stress-energy, in the weak field only. |

## 3. Tier 14a: waves of matter

### Trigger, with data

Revised 2026-10-12 by the coordinator's ruling (CLAUDE.md rule 8). The classical atom's collapse moves to 14b, since hydrogen's stationary states are a 14b result that 14a cannot supply. Tier 14a opens on Davisson and Germer's 1927 peak at 50 degrees for 54 eV electrons on nickel (Phys. Rev. 30, 705): a classical particle beam (Tiers 1, 2 and 7) has no wavelength, and a particle leaves a rigid facet along the mirror image of its velocity, in one direction at every speed, so no classical beam moves with the voltage as theirs did (85 to 60 degrees between 32.0 V and 42.5 V, their Table II), while de Broglie's λ = h / p and Tier 11d's grating condition give its first order at 50.9 degrees. The atom's text below belongs to 14b.

Tier 11c gives a charge an orbit and Larmor's radiated power, P = e² a² / (6π ε₀ c³). A
classical electron starting on the Bohr radius a₀ = 5.29 × 10⁻¹¹ m spirals into the proton in
t = a₀³ / (4 r_e² c) ≈ 1.6 × 10⁻¹¹ s, with r_e = 2.818 × 10⁻¹⁵ m the classical electron radius (Jackson,
*Classical Electrodynamics*, problem 14.2; verify the coefficient). Hydrogen is observed to last indefinitely, and
its ionization energy is 13.598 eV (NIST ASD, verify the last digit). The test, in Tier 11c's vocabulary:
`tests/test_tier11c_classical_atom.py::test_an_electron_orbiting_a_proton_keeps_its_orbit` fails: the radius
shrinks below 10⁻¹³ m within 2 × 10⁻¹¹ s. A second trigger from Tier 12: equipartition gives each mode of a cavity
k T, and the number of modes grows as ν², so the energy density diverges (Rayleigh and Jeans, 1900 and 1905) against
the measured black-body spectrum.

### Data

- COBE FIRAS cosmic microwave background spectrum: 43 frequencies, 2.27 to 21.33 cm⁻¹, residuals from a black body
  under 50 parts per million of the peak (Mather et al. 1994, ApJ 420, 439; Fixsen et al. 1996, ApJ 473, 576; file
  `firas_monopole_spec_v1.txt` from NASA's LAMBDA archive, saved under `simulation/datasets/files/`). T = 2.72548 ±
  0.00057 K (Fixsen 2009, ApJ 707, 916).
- Lummer and Pringsheim's cavity spectra (1899, 1900) and Rubens and Kurlbaum's long-wavelength residual-ray
  measurements (1900, 1901), which showed Planck that Wien's law fails where hν ≪ k T (verify table numbers from
  the papers or Kangro's *Early History of Planck's Radiation Law*, 1976).
- Millikan's photoelectric stopping potentials for sodium (Phys. Rev. 7, 355, 1916), giving h = 6.57 × 10⁻²⁷ erg s
  within about 0.5 % (verify the table).
- Davisson and Germer (Phys. Rev. 30, 705, 1927): 54 eV electrons on nickel, an intensity peak at 50°; de Broglie's
  λ = h / p = 0.167 nm against the Bragg spacing's 0.165 nm (verify).

### Each theory's prediction beside the data

Rayleigh-Jeans, Wien and Planck against FIRAS and Rubens-Kurlbaum;
the classical continuous photoelectric emission against Millikan's straight line V = (h/e) ν − W/e; the classical
atom's collapse against hydrogen's stability.

### Physics, and why

De Broglie's λ = h / p; the double slit (one electron at a time, a pattern built dot by dot);
the Schrödinger equation i ħ ∂ψ/∂t = −(ħ²/2m) ∇²ψ + V ψ, forced by asking for a wave whose frequency is its energy
over h and whose wavelength is h over its momentum, with E = p²/2m + V. Why ħ is small: a 1 g ball at 1 m/s has a
wavelength of 6.6 × 10⁻³¹ m. The uncertainty principle from the Fourier transform of a packet. Probability conserved
because the evolution is unitary.

### Mathematics

A complex number as a Quantity pair (`engine/tier14_quantum/complex.py`, `Complex` with
rectangular ranges: real and imaginary parts each a Quantity, products and quotients bounded component by
component). A wave function on a 1D grid; the Hamiltonian as a tridiagonal matrix; Crank-Nicolson,
(1 + i H dt / 2ħ) ψⁿ⁺¹ = (1 − i H dt / 2ħ) ψⁿ, solved by the Thomas algorithm.

### Numerical method and its declared error

- Proven: Crank-Nicolson is unitary in exact arithmetic, so the norm drifts only by rounding; the drift per step is
  bounded by the floating-point error of the Thomas solve, counted in the run's own arithmetic, and checked against
  the declared bound each step (as Tier 0 checks every step).
- Estimated: the truncation error, O(dt² + dx²), from runs at half the step and half the spacing (Richardson,
  as the World does at A5.6), registered as an estimate.
- Speed: a run is made in plain floats (the nominal run), its error declared at checkpoints, as the World does;
  a Quantity on every grid point every step would be about 100 times slower.

### Engine additions

`engine/tier14_quantum/` with `complex.py`, `grid.py` (a 1D grid and its boundary
conditions), `schrodinger.py` (`WaveFunction`, `crank_nicolson_step`, `thomas_solve`), `observables.py` (norm,
⟨x⟩, ⟨p⟩, energy, uncertainties). Excluded: two and three dimensions until a scenario needs them; spin (14c).

### Assumptions (proposed)

A14.1 a particle is a wave function on a grid, its norm one; A14.2 the evolution is
Schrödinger's, by Crank-Nicolson, its norm's drift proven, its truncation estimated; A14.3 the boundary is a wall
(ψ = 0) or absorbing, stated per scene; A14.4 ħ is the exact SI value (the 2019 SI fixes h).

### Older model kept as a limit

Ehrenfest's theorem, d⟨x⟩/dt = ⟨p⟩/m and d⟨p⟩/dt = −⟨∇V⟩: a packet narrow
compared with the scale over which the force changes follows Newton's path. Bound: the gap between ⟨F(x)⟩ and
F(⟨x⟩) is at most ½ max|F''| σ_x², declared, so a Tier 2 calculator follows the packet within that bound until the
packet spreads; the preset shows where the bound fails.

### Scene and sandbox

`scene.add_wave_packet(name, x0, p0, width, mass)`; a potential drawn as a curve; the view
shows |ψ|² as a filled curve and the phase as colour; a "measure position" button (14c). Readings: norm, ⟨x⟩, ⟨p⟩,
σ_x σ_p against ħ/2.

### Presets

A packet in a box (the bouncing beat of its revivals); tunnelling through a wall the packet cannot
climb, transmission against the analytic T(E); a double slit, the pattern built dot by dot; a packet in a harmonic
well that breathes; the Ehrenfest limit, a heavy packet following Newton's parabola and a light one spreading; a
quantum ball bouncing on a floor in the Earth's pull, against the measured neutron levels (Nesvizhevsky et al.,
Nature 415, 297, 2002, verify); Millikan's photoelectric line rebuilt from his table.

### Lesson

Story: the atom that should collapse in a hundred-billionth of a second. Why: de Broglie's guess and
Davisson's peak. What if: ħ ten times larger, a ball that diffracts through a doorway. Numbers: FIRAS against three
radiation laws.

### Guide page

`tier14_crank_nicolson.html`: why the scheme keeps the norm, worked on a 20-point grid.

### Literature

MIT 8.04 Spring 2013 (Allan Adams), Lectures 1-6 (the double slit, de Broglie, the wave function,
the Schrödinger equation); Feynman Lectures vol. III, ch. 1-3; Susskind, *Quantum Mechanics: The Theoretical
Minimum*, Lectures 1-4; Griffiths, *Introduction to Quantum Mechanics*, ch. 1-2.

### Commits

(1) the trigger test in Tier 11c's vocabulary; (2) `Complex` with proven ranges and its tests;
(3) the grid and the Thomas solve; (4) Crank-Nicolson with the norm's proven drift; (5) observables and Ehrenfest's
bound; (6) the Scene and the readings; (7) the views; (8) presets with data; (9) notes, walkthrough, guide page.

### Risks and decisions

The grid's dispersion error has no practical proven bound: accept a registered estimate.
Decide whether 14a opens on the atom (Tier 11c's trigger) or on the black body (Tier 12's): recommend the atom,
with the black body as 14a's first data preset.

## 4. Tier 14b: the atom

### Trigger, with data

14a's grid gives standing waves in a box with energies n² h² / (8 m L²); the hydrogen lines
fit no box. Ångström's 1868 measurements of the visible hydrogen lines, 6562.10, 4860.74, 4340.10 and 4101.20 Å
(verify), which Balmer fitted in 1885 by λ = B n² / (n² − 4); modern air wavelengths 656.28, 486.13, 434.05 and
410.17 nm (NIST ASD, verify). The test in 14a's vocabulary asks a box's levels for the Balmer ratios and fails.

### Physics, and why

The Coulomb potential in three dimensions; separation into radial and angular parts; the
energies −13.6 eV / n² from the radial equation; the reduced mass m_e m_p / (m_e + m_p), which shifts every line by
5.4 parts in 10⁴ (the deuterium lines, Urey 1932, verify). Why angular momentum is quantized: the wave must
fit around the circle.

### Mathematics and method

The radial equation on a grid by Numerov's method (error O(h⁶) per step), the
eigenvalues by shooting with interval bisection: an energy whose wave function's sign at the far boundary differs
at the two ends of an interval holds an eigenvalue, proven by the signs (Sturm), the bisection's width declared.

### Older model kept as a limit

Bohr's 1913 orbits give the same energies; the correspondence principle: for large
n the frequency of the n → n − 1 line approaches the classical orbit's frequency, the bound computed.

### Presets

The Balmer series against Ångström; the Lyman series against Lyman's 1906 lines (verify); hydrogen
against deuterium; a Rydberg atom at n = 100 whose electron orbits like a planet; the periodic table's start (the
helium ground state by a variational estimate, against the measured 24.587 eV ionization, verify).

### Assumptions

A14.5 central potentials separate; A14.6 eigenvalues are bracketed by sign changes, proven, the
bracket's width the declared error.

### Literature

MIT 8.04 Spring 2013 (Adams), the hydrogen lectures; MIT 8.05 Fall 2013 (Barton Zwiebach),
angular momentum; Feynman vol. III ch. 19.

## 5. Tier 14c: spin, measurement and entanglement

### Trigger, with data

Stern and Gerlach (Zeitschrift für Physik 9, 349, 1922): a beam of silver atoms through an
inhomogeneous field splits into two, where a classical magnetic moment of random orientation smears into one band.
14b's orbital angular momentum gives an odd number of spots (2l + 1). The test asks for two spots and fails.

### Data

The two-spot separation from the plate (verify the 0.2 mm figure from the paper); the Bell inequality's
violation: Aspect, Grangier and Roger (PRL 49, 91, 1982), S = 2.697 ± 0.015 against the local bound 2 and the
quantum 2√2 for their angles (verify); the loophole-free tests of 2015 (Hensen et al., Nature 526, 682; verify).

### Physics, and why

Spin ½ as two complex amplitudes; Pauli matrices; the Born rule; the collapse as a modelling
rule, stated as an assumption (A14.8) with its domain; entanglement; CHSH's S = 2√2 from the singlet state.

### Mathematics

`Spinor` (two `Complex`), 2 × 2 complex matrices, tensor products for two particles (4 amplitudes).
Exact in the engine's arithmetic, so S is computed with a proven range.

### Determinism (A8) relaxed

Each measurement draws from `random.Random(seed)`; the seed is a scene setting,
recorded, so a run is reproducible. Statistics of many runs against the Born rule: a chi-squared check, its
verdict statistical (A0.40).

### Presets

Stern-Gerlach with silver; three Stern-Gerlach magnets in a row (z, x, z: the z answer forgotten);
a Bell test with the detector angles on sliders, S against 2 and 2√2; a which-way detector on the double slit,
toggled; quantum key distribution (BB84) with an eavesdropper; a Schrödinger's-cat chain of measurements.

### Literature

MIT 8.05 Fall 2013 (Zwiebach), spin one-half and two-state systems; Susskind, *Quantum Mechanics:
The Theoretical Minimum*, Lectures 1-7; Feynman vol. III ch. 5-6.

## 6. Tier 14d: quantum statistics

### Trigger, with data

Tier 12's equipartition gives a solid 3R = 24.94 J/(mol K) per mole (Dulong and Petit,
1819). Diamond at room temperature measures about 6.1 J/(mol K) (Weber 1875, verify), and every solid's heat
capacity falls toward zero as T → 0. The test asks Tier 12's ensemble for diamond's heat capacity and fails.

### Data

Diamond's heat capacity against temperature (Weber 1875 as Einstein used it in 1907, verify); copper's low
temperature heat capacity, its electronic term γ T (verify a handbook value); the 1995 Bose-Einstein condensate of
rubidium-87 at about 170 nK (Anderson et al., Science 269, 198, verify).

### Physics, and why

Indistinguishable particles; Bose-Einstein and Fermi-Dirac occupation; Planck's spectrum
again as a photon gas; the Einstein and Debye solids; Fermi energy and why a metal's electrons barely contribute
to its heat capacity. Maxwell-Boltzmann recovered when the occupation is small, the bound on the difference stated.

### Method

Sums over modes with proven ranges (finite sums bounded by integrals for the tail, the Euler-Maclaurin
remainder declared).

### Presets

Diamond and copper against Einstein, Debye and Dulong-Petit; a photon gas reproducing FIRAS; bosons
piling into the ground state as T falls; white dwarf pressure from Fermi degeneracy (Chandrasekhar's limit as a
number, 1.4 solar masses, against Sirius B's measured mass, verify).

### Literature

MIT 8.044 notes; Susskind, *Statistical Mechanics: The Theoretical Minimum*; Feynman vol. III
ch. 4.

## 7. Tier 15a: clocks in gravity

### Trigger, with data

Tier 13b's clocks tick at a rate set by speed alone. Pound and Rebka (PRL 4, 337, 1960):
gamma rays climbing 22.5 m in Harvard's Jefferson tower shift by g h / c² = 2.46 × 10⁻¹⁵, measured at 1.05 ± 0.10
of that (Pound and Snider 1965: 0.9990 ± 0.0076, verify). GPS: a satellite clock gains 45.9 µs per day from its
height and loses 7.2 µs per day from its speed, a net 38.6 µs per day, corrected in the hardware (Ashby, Living
Reviews in Relativity 6, 1, 2003, verify). Hafele and Keating (Science 177, 166 and 168, 1972): flying clocks
eastward and westward, measured −59 ± 10 ns and +273 ± 7 ns against predicted −40 ± 23 and +275 ± 21 (verify). The
test asks Tier 13b's clock at the top of a tower for its rate against one at the bottom and fails: 13b gives none.

### Physics, and why

Einstein's elevator: Tier 2's A2.7, the equality of inertial and gravitational mass, promoted
to the equivalence principle; a clock deeper in a potential runs slower by dτ/dt = √(1 + 2φ/c²).

### Older model kept as a limit

Newtonian gravity as the weak-field, slow-motion limit: g_00 ≈ −(1 + 2φ/c²); the
error of the Newtonian orbit bounded by φ/c² ≈ 10⁻⁸ at Mercury, stated for each preset.

### Presets

Two clocks, a mountain and the sea; GPS's daily drift with relativity switched off (a position error of
about 11 km a day); Pound-Rebka's tower; the twin paradox with a turnaround in a gravitational field.

## 8. Tier 15b: geodesics in the Schwarzschild metric

### Trigger, with data

Mercury's perihelion advances by 574 arcseconds per century against the equinox-corrected
frame. Le Verrier (1859) found 38" per century unexplained; Newcomb (1882, 1895) 43"; Clemence (Rev. Mod. Phys. 19,
361, 1947) tabulated the observed 5599.74 ± 0.41" per century, the general precession 5025.64 ± 0.50", and each
planet's share (Venus 277.86", Jupiter 153.58", Earth 90.04", Saturn 7.30", Mars 2.54", others), leaving 42.56 ±
0.94" (verify every figure from the paper). General relativity gives 42.98" per century. The test, in Tier 5's
vocabulary: the eight planets on the Sun by Newton's law, Mercury's perihelion advance over a century, set against
Clemence's figure: Newton's prediction disagrees by about 43 standard uncertainties.

### Orbit data

JPL Horizons osculating elements for Mercury over a century, fetched once and saved as a file with
its query and date (`simulation/datasets/files/mercury_horizons.csv`); the JPL table of Keplerian elements and
rates for 1800-2050 (Standish, verify) as a second source.

### Physics, and why

Geodesics as the paths of free fall; the Schwarzschild metric; the effective potential with its
1/r³ term; why orbits precess: the 1/r³ term makes the radial and angular periods differ.

### Mathematics and method

Christoffel symbols of the Schwarzschild metric written out (no tensor algebra
package); the geodesic equations as first-order ODEs in proper time; velocity Verlet with the half-step estimate
(A5.6's pattern); the conserved energy and angular momentum per unit mass checked every step, proven ranges, as
Tier 5's laws are.

### Presets

Mercury's century against Clemence, Newton and Einstein side by side; an orbit near a black hole
precessing into a rosette; the innermost stable circular orbit at 6 G M / c²; a plunge; photon sphere orbits.

## 9. Tier 15c: light and time delay

### Trigger, with data

Soldner (1801) computed a Newtonian deflection of 0.87" at the Sun's limb; general relativity
gives 1.75". Dyson, Eddington and Davidson (Phil. Trans. A 220, 291, 1920): Sobral 1.98 ± 0.12", Príncipe 1.61 ±
0.30" (verify both). VLBI: γ = 0.99983 ± 0.00045 (Shapiro et al., PRL 92, 121101, 2004, verify). Cassini's Shapiro
delay: γ − 1 = (2.1 ± 2.3) × 10⁻⁵ (Bertotti, Iess and Tortora, Nature 425, 374, 2003, verify).

### Presets

Starlight grazing the Sun, Newton's and Einstein's paths drawn together against 1919's plates; an
Einstein ring; the radar echo from Venus delayed (Shapiro 1964 proposal, 1968 measurement, verify).

## 10. Tier 15d: gravitational waves

### Trigger, with data

The Hulse-Taylor pulsar PSR B1913+16: its orbital period shrinks as the quadrupole formula
predicts, the observed over predicted ratio 0.9983 ± 0.0016 (Weisberg and Huang, ApJ 829, 55, 2016, verify), the
cumulative periastron time shift against the parabola of the prediction. GW150914 (Abbott et al., PRL 116, 061102,
2016): the strain time series from GWOSC, saved as a file, peak strain about 10⁻²¹, 36 and 29 solar masses merging
(verify). The test asks Tier 15b's two-body orbit to shrink and fails: a geodesic orbit keeps its energy.

### Gravity's speed, the thread through every tier

Newton's gravity acts at once (the spec's A5). Laplace (1805)
argued that a pull arriving with a delay would point at where the Sun was, an aberration that would make orbits grow,
and from the stability of the Moon's orbit bounded the speed of gravity above 7 × 10⁶ c (verify). General
relativity resolves it: the pull travels at c, and velocity-dependent terms cancel the aberration to first order, so
orbits stay stable (Carlip, Phys. Lett. A 267, 81, 2000, verify). GW170817 and the gamma-ray burst GRB 170817A
arrived 1.7 s apart after travelling 40 megaparsecs, bounding the speed of gravity to c within −3 × 10⁻¹⁵ and
+7 × 10⁻¹⁶ (Abbott et al., ApJ 848, L13, 2017, verify). A preset: two planets, one pulled by Newton's instant
gravity and one by a pull delayed by the light time without the cancelling terms, the second spiralling outward as
Laplace feared.

### Method

The weak-field quadrupole formula and Peters-Mathews' da/dt and de/dt, integrated with declared error;
a template chirp compared with GWOSC's whitened strain. A full numerical relativity solve is out of reach (section
12).

### Presets

Hulse-Taylor's 30 years of periastron shift, prediction against data; a chirp from two 30 solar mass
holes, its frequency rising, beside GW150914; the same binary heard as sound.

## 11. Tier 16, a sketch: relativistic quantum mechanics and fields

- The Dirac equation in one dimension on a grid: zitterbewegung; the Klein paradox; fine structure of hydrogen
  against the measured Hα doublet (verify).
- A scalar field on a 1 + 1 dimensional lattice as coupled oscillators (Tier 9's chain, quantized): particles as
  excitations; the Casimir force's dependence on plate separation against Lamoreaux's 1997 measurement (verify).
- Quantum electrodynamics' g − 2 as a number to show (the electron's anomalous moment measured to parts per
  trillion) and a statement of why a from-scratch engine stops before computing it.

## 12. Scope: what pure Python and the standard library can reach

| Simulation | Size | Time per step (estimate) | Status |
|---|---|---|---|
| 1D Schrödinger, Crank-Nicolson, floats | 2 000 points | about 10 ms | reachable, with declared error at checkpoints |
| 1D Schrödinger, every point a Quantity | 2 000 points | about 1 s | checkpoints only |
| 2D Schrödinger (double slit), ADI, floats | 200 × 200 | about 1 s | a demonstration, minutes per run |
| Hydrogen radial equation, Numerov with bisection | 10 000 points | under 1 s per eigenvalue | reachable, proven brackets |
| Two and three spins | 4 to 8 amplitudes | microseconds | exact, proven |
| Schwarzschild geodesics | 1 body | microseconds | reachable, a century of Mercury in seconds |
| Eight planets plus GR correction | 9 bodies | about 1 ms | reachable |
| Peters-Mathews inspiral | 2 numbers | microseconds | reachable |
| Numerical relativity (a merger) | 3D grid | far beyond | out of reach: template comparison only |
| Lattice QFT, beyond free fields | 4D grid | far beyond | out of reach |

### Recommendation

Build 14a to 14c and 15a to 15c fully; 14d as data comparisons; 15d through the quadrupole
formula and templates; Tier 16 as a sketch with one or two demonstrations. Stop there.

## 13. Decisions for the owner

1. Adopt this as an amendment to the spec, every tier opened only by its failing trigger. Recommended.
2. The quantum line's opening trigger: the classical atom's collapse (from Tier 11c) or the black body (from
   Tier 12). Recommended: the atom; the black body as 14a's first data preset.
3. Runs in floats with error declared at checkpoints (as the World does) for grids; Quantities throughout for small
   systems (spins, geodesics). Recommended.
4. Measurement outcomes drawn from a recorded seed (A8 relaxed, reproducible). Recommended.
5. Where to stop: after 15c and 14c in full, with 14d, 15d and 16 as data comparisons and sketches. Recommended.

## From the plan of 2026-10-07

### 1. The gate: when Tier 13b counts as done

Post-13 work starts when all of these hold on `main`, checked by one QA pass:

1. Tiers 8 to 13b each have their engine, Scene module, readings, sandbox panels, presets with explainers read from
   runs, lesson, walkthrough, guide page, and the trigger to the next tier as a strict expected failure.
2. Every row of `HANDOVER.md` section 8 is closed or moved here by name.
3. The full suite is green in CI, every preset runs under `tools/run_preset.py` in under two minutes, the guide and
   the book build.
4. Tier 11c's trigger to Tier 14a (the classical atom that collapses) and Tier 12's black-body trigger fail as
   expected, with their data traced.

Two things may start before the gate because they block nothing: tracing the data for Tiers 14 and 15 (decision
5), and the book's chapters for tiers already on `main`.

### 2. The order

```
gate ─┬─ Phase A: the quantum line   14a ─> 14b ─> 14c          (14d as data, after 14a and Tier 12)
      ├─ Phase B: the gravity line   15a ─> 15b ─> 15c          (15d as data, after 15b)
      ├─ Phase C: the book's new parts, each chapter after its tier
      └─ (A done) Phase D: 14e operators ─> 16a relativistic QM ─> 16b quantized fields ─> 16c QED
                          ─> 16d gauge ─> 16e non-abelian, strong force ─> 16f symmetry breaking, electroweak
                          ─> 16g renormalization group and effective theories ─> sketches (curved-space QFT, cosmology)
all of A to D on main ─> Phase E: the end phase
      E1 plans ─> E2 restructuring into three engines ─> E3 scene language, compiler, parameter search ─> E4 platforms
```

Phases A, B and C run side by side; Phase D follows the quantum line and runs beside B and C. Phase E starts once, on the finished project.

### 5. Phase C: the book's new parts

The outline ends today with Part IX (relativity) and an epilogue pointing past it. After Tier 13b the book gains:

- Part X, "Quanta" (Tier 14): Chapter 25, the light that came in lumps (the black body, the photoelectric effect);
  Chapter 26, waves of matter; Chapter 27, the atom; Chapter 28, spin and the measurement that decides. Interlude F,
  the complex numbers and the unitary step.
- Part XI, "Curved time" (Tier 15): Chapter 29, clocks that run slow below; Chapter 30, Mercury and the geodesic;
  Chapter 31, bending light and the waves of spacetime.
- Part XII, "Fields and their quanta" (Tiers 14e and 16): Chapter 32, operators and symmetry; Chapter 33, Dirac's
  electron; Chapter 34, the field as oscillators; Chapter 35, light meets matter (QED); Chapter 36, the gauge
  principle; Chapter 37, colour and confinement; Chapter 38, broken symmetry and the weak force; Chapter 39, the
  renormalization group, and each theory as the limit of the next. Interlude G, Monte Carlo on a lattice and what
  its error bars mean.
- The epilogue rewritten as what remains open: quantum gravity, dark matter, the neutrino masses, and the limits of
  a classical computer.

Each chapter is written after its tier is on `main`, by the book's style sheet, with its dossier, figures, applets and
problems. `docs/book/OUTLINE.md` is amended when Phase C starts.

### 6. Phase D: relativistic quantum mechanics and the field theories (Tier 16)

The owner's decision of 2026-10-07 replaces decision 15's sketch: after the quantum and gravity lines, the line
continues through relativistic quantum mechanics, quantized fields and their operators, gauge theories, symmetry
breaking and the renormalization group, each opened by a measurement the tier before cannot meet. What a classical
computer in pure Python cannot reach (lattice QCD's hadron masses, loops beyond the first, numerical relativity) is
set beside the data as published results, labelled as published; the engine claims only what it computes.

| Tier | Trigger (data) | What is built | Rigour and reach |
| --- | --- | --- | --- |
| 14e, operators and symmetry | 14b's hydrogen has no fine structure and no rule for which lines appear; Hα is a doublet 0.33 cm^-1 apart (Michelson; verify) and many lines never show | Hilbert space and Dirac notation; operators, commutators, eigenbases; ladder operators for the oscillator and for angular momentum; addition of angular momenta; symmetry as an operator commuting with H, and its conserved quantity (Noether, from Tier 10, in quantum form); selection rules; time-independent perturbation theory (the Stark and Zeeman effects against data); Fermi's golden rule | exact on small matrices with proven ranges; perturbation series with bounded remainders where provable |
| 16a, relativistic quantum mechanics | 14e's fine structure comes out of an added spin-orbit term put in by hand, and the Klein-Gordon equation gives negative probabilities; measured: hydrogen's fine structure (Lamb and Retherford 1947), the electron's g close to 2 | the Klein-Gordon equation and its failure as a one-particle theory; the Dirac equation; spin and g = 2 derived; hydrogen's fine structure by Dirac's formula against data; the Klein paradox and Zitterbewegung on a 1+1D grid; antiparticles and Anderson's 1932 positron | Dirac's hydrogen levels exact with proven ranges; 1+1D grids in floats with declared error |
| 16b, quantized fields | Dirac's hydrogen puts 2S and 2P at one energy, and no one-particle theory gives an atom's spontaneous emission; measured: hydrogen's 2P lifetime of 1.6 ns; the Lamb shift of 1057.8 MHz | Fock space; creation and annihilation operators; the electromagnetic field as oscillators, photons as their quanta; spontaneous emission by the golden rule against the 2P lifetime; the vacuum's zero-point energy and the Casimir force against Lamoreaux 1997; the free scalar and Dirac fields | truncated Fock spaces exact; mode sums with proven tails |
| 16c, quantum electrodynamics | the free fields give no scattering and no shift: the Lamb shift and the electron's anomalous moment a_e = 0.00115965218 stand unexplained | interactions and Feynman rules at tree level; Compton scattering by Klein-Nishina against its measurements; e+ e- -> mu+ mu- against PETRA; the anomalous moment's first term alpha / 2 pi (Schwinger) against the measured a_e, with the published higher orders set beside it; Bethe's Lamb-shift estimate; renormalization introduced; the running of alpha against its value at the Z mass | tree level and the one-loop Schwinger term computed; higher orders as published data, labelled |
| 16d, the gauge principle | 16c's QED looks arbitrary: why this coupling, why a massless photon; measured: the Aharonov-Bohm phase (Tonomura 1986), where a potential acts with no field present | local U(1) symmetry as the origin of the electromagnetic interaction; potentials as gauge fields (Tier 11c looked back on); Aharonov-Bohm on a grid; the lattice: links, plaquettes, Wilson's action, Wilson loops; U(1) in two dimensions solved exactly as a proven check; Z2 gauge theory and its phase transition; the Schwinger model | lattice Monte Carlo with recorded seeds and statistical errors (A0.40 labels); exact 2D results as proofs |
| 16e, non-abelian gauge theories and the strong force | a U(1) theory cannot hold quarks together; measured: no free quark ever seen; the strong coupling falling with energy (alpha_s at the Z mass, PDG) | SU(2) and SU(3) gauge fields; Yang-Mills; the lattice in SU(2) on small volumes: the Wilson loop's area law and a string tension; asymptotic freedom from the one-loop beta function against measured alpha_s; the quark model's quantum numbers; hadron masses and the proton's mass set beside published lattice QCD, labelled as published | small SU(2) lattices, seeded, statistical; SU(3) at sizes a demonstration reaches; full lattice QCD out of reach |
| 16f, symmetry breaking and the electroweak theory | gauge symmetry forbids mass, yet the weak force is short-ranged; measured: the W and Z masses (UA1, UA2 1983), the Z's width and the three light neutrinos (LEP: 2.984 +- 0.008), the Higgs boson at 125 GeV (2012) | spontaneous symmetry breaking and Goldstone's theorem; the Higgs mechanism in the abelian Higgs model on a lattice; the electroweak relations (the W and Z masses from the weak mixing angle) against data; the Z line shape and the neutrino count; the Higgs boson's mass and couplings as data | the abelian Higgs lattice computed; the Standard Model's fits as data comparisons |
| 16g, the renormalization group and effective theories | every tier so far worked inside a range of scales it never named; measured: the critical exponents of real fluids and magnets agree across materials (universality); couplings run | Kadanoff's blocks and Wilson's renormalization group on Tier 12's Ising model; fixed points, critical exponents against Onsager's exact 2D values and measured fluids; the running of the three gauge couplings against data; effective field theory as the frame of the whole engine: each lower tier read back as the effective theory of the next one up, its corrections bounded by a ratio of scales | real-space RG computed with proven checks in 2D; running couplings at one loop |

After 16g, sketches only, each a lesson with demonstrations and data: quantum fields in curved spacetime (the Unruh
effect and Hawking's temperature as formulas set beside analog-gravity data); cosmology (Friedmann's equations
against the measured Hubble diagram and the CMB from Tier 14a); and where physics stands open (quantum gravity,
dark matter, the neutrino masses), as the book's last pages.

Each tier carries its alternate universes (a heavier electron and the chemistry that follows; a massive photon
against the bounds on one; a fourth light neutrino against LEP; no Higgs field), its sandbox views (Feynman diagrams
drawn from the rules, lattice configurations and Wilson loops, a running coupling plotted against energy), presets,
lesson, walkthrough and guide page. A Monte Carlo result is a statistical estimate with its seed and its standard
error, labelled so under A0.40; a proven range is claimed only where one is proven.

### 7. Phase E: the end phase

Started once, on the finished project, in this order:

1. E1, the plans: `docs/project/plans/architecture.md`, `language.md`, `platforms.md`, written from the code as it then
   stands.
2. E2, the restructuring into a mathematics engine, a physics engine and a simulation and UI engine, as one phase of
   commits each leaving `main` running, with the tiers kept as layers a scene can be restricted to, and the
   architecture test rewritten to enforce the new layering.
3. E3, the scene language: a declarative format with units and uncertainties, compiled (lexer, parser, dimension
   checking, defaults with their assumption ids) to Scene calls; the parameter search that uses the World's
   sensitivities to find which unstated inputs move the answer, asks only for those, and solves goals on intervals
   with a proof. Every preset rewritten as a program.
4. E4, the platforms, in the order recommended in `next_session.md`: the website that runs offline (the engine under
   Pyodide), the worlds as small games, the server in a container, the desktop app.

### 8. Agents, rungs and effort

Estimates in agent-hours, from the rate measured on 2026-10-06, with the starting rungs of the delegation skill.
Reviews add about one Opus hour per eight agent-hours.

| Work | Starting rungs | Agent-hours |
| --- | --- | --- |
| Data tracing for Tiers 14 and 15 (before the gate) | worker-high | 6 |
| 14a, 14b, 14c: engine and proofs | builder-high | 15 |
| 14a, 14b, 14c: presets, panels, explainers | worker, worker-high | 9 |
| 14a, 14b, 14c: lessons, walkthroughs, guide pages | builder | 8 |
| 14d as data comparisons | builder | 4 |
| 15a, 15b, 15c: engine, presets, lessons | builder-high, worker, builder | 24 |
| 15d as data comparisons | builder | 4 |
| 14e, operators and symmetry | builder-high, worker, builder | 10 |
| 16a to 16c: relativistic QM, quantized fields, QED | builder-high, worker, builder | 36 |
| 16d to 16g: gauge, non-abelian, electroweak, renormalization group | builder-high, worker-high, builder | 48 |
| Sketches after 16g | builder | 6 |
| The book's Parts X to XII (15 chapters, two interludes, the epilogue) | builder | 50 |
| Sandbox views for waves, spins and curved space | worker-high | 6 |
| QA passes at each milestone | worker-high | 4 |
| E1 to E4, the end phase | builder-high, builder, worker | 50 to 70 |
| Total | | about 300 to 320 |

At eight to ten agents at once, Phases A to D take about four to six days of running time once the gate is passed,
the Tier 16 chain being sequential; the end phase about three to four more. Usage limits add their waits.

### 9. Decisions for the owner

1. The gate in section 1 as the condition for starting post-13 work. Recommended.
2. Scope: 14a to 14c, 14e, 15a to 15c and 16a to 16g in full; 14d and 15d as data comparisons; curved-space QFT and
   cosmology as sketches. This replaces decision 15's stop after 14c and 15c, at the owner's request (2026-10-07).
3. The book's Parts X to XII as in section 5, the outline amended when Phase C starts. Recommended.
5. Where a computation is out of reach of pure Python (lattice QCD masses, loops beyond the first, a black-hole
   merger), the published result is set beside the data, labelled as published, and the lesson says why it is out of
   reach. Recommended.
4. Tracing the data for Tiers 14 and 15 now, before the gate, by a worker-high agent. Recommended: it shortens the
   critical path and blocks nothing.
