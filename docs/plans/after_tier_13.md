# The plan after Tier 13b

Written 2026-10-07 by the coordinating session at the owner's request. It joins three documents into one order of
work: `beyond_tier_13.md` (the physics of Tiers 14 to 16, its triggers and data), `decisions.md` (decision 15: build
14a to 14c and 15a to 15c in full, 14d and 15d as data comparisons, Tier 16 as a sketch), and `next_session.md` (the
end phase: the restructuring, the scene language, the platforms). Every step runs under the delegation ladder
(`.claude/skills/delegation/SKILL.md`): each task starts at the rung its kind of work needs, and nothing reaches
`main` before an Opus reviewer passes it.

## 1. The gate: when Tier 13b counts as done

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

## 2. The order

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

## 3. Phase A: the quantum line (Tier 14)

| Tier | Trigger (data) | What is built | Scope |
| --- | --- | --- | --- |
| 14a, waves of matter | the classical atom collapses in about 1.6e-11 s by Larmor's power, while hydrogen lasts (13.598 eV ionization, NIST); the black body diverges against COBE FIRAS | complex amplitudes; the Schrodinger equation on a 1D grid by Crank-Nicolson with declared error at checkpoints; de Broglie; the double slit dot by dot; tunnelling; the uncertainty relation measured; Planck's spectrum against FIRAS; Millikan's photoelectric data; Davisson and Germer | full |
| 14b, the atom | 14a's box gives n^2 levels; hydrogen's lines go as 1/n^2 (Balmer, Angstrom, Lyman) | the radial equation by Numerov with proven brackets on each eigenvalue; the angular part; orbitals in 3D; Balmer and Lyman series against their measurements; the Zeeman splitting as the opening to spin | full |
| 14c, spin, measurement, entanglement | Stern and Gerlach's silver beam splits in two | spin one half as two amplitudes; Pauli matrices; the Born rule with outcomes drawn from a recorded seed (A8 relaxed, runs reproducible); sequential Stern-Gerlach magnets; two spins entangled; Bell's inequality against Aspect's 1982 data | full |
| 14d, quantum statistics | Dulong and Petit's 3R fails at low temperature (diamond, Einstein 1907) | Bose-Einstein and Fermi-Dirac occupation; Einstein and Debye solids against measured heat capacities; the photon gas against FIRAS; electrons in a metal | data comparisons |

Each tier also carries its alternate universes (Planck's constant 100 times larger in everyday life; spin without
the exclusion principle; a deterministic collapse), its sandbox view (a wave function's amplitude and phase on the
grid, a probability cloud in 3D, a spin on the Bloch sphere), presets, lesson, walkthrough and guide page. The
foundational assumptions relaxed: A6 (continuity: kept, quantization from boundary conditions), A8 (determinism:
outcomes from a recorded seed).

## 4. Phase B: the gravity line (Tier 15)

| Tier | Trigger (data) | What is built | Scope |
| --- | --- | --- | --- |
| 15a, clocks in gravity | Pound and Rebka's 1960 tower shift; GPS clocks gain about 45 microseconds a day aloft | gravitational time dilation from the equivalence principle (Tier 2's A2.7 promoted); a clock's rate set by where it sits; GPS's daily drift with each effect switched off | full |
| 15b, geodesics | Mercury's perihelion advances 43 arcseconds per century beyond the planets' pulls (Clemence) | the Schwarzschild metric; geodesics as free fall; the effective potential; Mercury's century with Newton and Einstein side by side; orbits near a black hole, the innermost stable circle | full |
| 15c, light and time delay | Soldner's Newtonian 0.87 arcseconds against 1.75 measured (Dyson, Eddington and Davidson 1919; modern VLBI) | null geodesics; light bending; Shapiro's radar delay against the Viking measurements | full |
| 15d, gravitational waves | the Hulse-Taylor pulsar's period shrinks | the quadrupole formula and Peters-Mathews inspiral against 30 years of the pulsar's data; a chirp template beside LIGO's GW150914 | data comparisons |

Alternate universes: gravity with a different speed; a universe where the equivalence principle fails (composition-
dependent free fall, against Eot-Wash's bounds). Sandbox views: an embedding diagram, light cones tipping near a mass,
orbits in the Schwarzschild metric. Assumptions relaxed: A3 (flat metric), A4 (one clock rate everywhere).

## 5. Phase C: the book's new parts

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

## 6. Phase D: relativistic quantum mechanics and the field theories (Tier 16)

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

## 7. Phase E: the end phase

Started once, on the finished project, in this order:

1. E1, the plans: `docs/plans/architecture.md`, `language.md`, `platforms.md`, written from the code as it then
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

## 8. Agents, rungs and effort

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

## 9. Decisions for the owner

1. The gate in section 1 as the condition for starting post-13 work. Recommended.
2. Scope: 14a to 14c, 14e, 15a to 15c and 16a to 16g in full; 14d and 15d as data comparisons; curved-space QFT and
   cosmology as sketches. This replaces decision 15's stop after 14c and 15c, at the owner's request (2026-10-07).
3. The book's Parts X to XII as in section 5, the outline amended when Phase C starts. Recommended.
5. Where a computation is out of reach of pure Python (lattice QCD masses, loops beyond the first, a black-hole
   merger), the published result is set beside the data, labelled as published, and the lesson says why it is out of
   reach. Recommended.
4. Tracing the data for Tiers 14 and 15 now, before the gate, by a worker-high agent. Recommended: it shortens the
   critical path and blocks nothing.
