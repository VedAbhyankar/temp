# The book's outline

## Motion, Measured: classical physics from the ground up, with an engine that checks every step

The book follows the engine's tiers, which follow the order in which the ideas became necessary, but its chapters
are cut by the argument and not by the tiers: a tier may give two chapters, two tiers one. Each part is an arc.
`docs/book/STYLE.md` says how it is written.

The owner's ruling of 2026-10-17 (item 118, `docs/project/plans/owner_notes_2026-10-11.md`) governs the form. The book is one
continuous text over the whole arc of physics in the paradigms the project has chosen. The parts, chapters and
headings below are provisional marks in that text, and their numbers serve the build. The cut into chapters, the
problems, the mathematical notes and the appendices are made once the whole text is built. Each stretch is written by
reading the text before it, as it stands or as it is being rewritten, and taking up what it left open; it ends by
leaving the next stretch its question. The last section of this file, "The questions across the arc", maps where each
question arises and where it is answered.

## The six threads

1. What we can know, and how well. A number with its range (Chapter 1) → an integrator's declared error → the
   calculator that checks every step → measured data with its uncertainty and the verdict in σ → statistical
   verdicts over ensembles → the limits relativity and quantum mechanics set (Epilogue).
2. Invariance and conservation. Galileo's ship → inertial frames and the first law → momentum from a pair that
   cannot push itself along → energy from laws unchanged in time → angular momentum from isotropy, broken in
   taxicab space → Noether's theorem stated whole (Part VI) → Lorentz invariance (Part IX).
3. Action at a distance, and its end. Forces that act at once → the rigid body, a push that arrives everywhere
   at once → the speed of sound in a chain (Part V) → fields with their own state → retarded fields at c (Part VII)
   → no rigid bodies, and gravity at c (Part IX, Epilogue).
4. How a computer integrates the laws. Forward Euler and its drift → symplectic Euler and velocity Verlet →
   Richardson's estimate → interval arithmetic → sequential impulses → symplectic structure (Part VI) → grids for
   fields (Part VII) → event-driven gases (Part VIII).
5. The history. Galileo → Kepler and Newton → Euler, Lagrange, Hamilton → Coulomb, Faraday, Maxwell →
   Boltzmann → Michelson, Lorentz, Einstein, each step forced by a measurement the old theory could not meet.
6. From discrete to continuous (the owner's item 86, relayed by the coordinator; `docs/project/plans/discrete_to_continuous.md`).
   The real line and the float → the derivative and the step → the rigid body as a limit of lumps → the string from
   the chain → charge and current, the delta and distributions → the thermodynamic limit and the fluid → the quantum
   levels and the lattice, each passage with its theorem, its criterion and its model error.

Past Part IX the six threads run on. The first reaches the Born rule, where a measurement's outcome is a probability
before any instrument enters, and Bell's bound, where a verdict in σ decides between two pictures of the world; then the
lattice's Monte Carlo, whose numbers are means with a jackknife's error, and the Hubble tension, a disagreement of
4.9σ between two measurements of one number. The second meets the equivalence of inertial and gravitational mass
as geometry (Part X), the unitarity of quantum evolution (Part XII), the conserved current of the Dirac equation and its
failure at the Klein step (Part XIV), and the vacuum's energy, of which only the part that depends on the box can be measured (Part XV). The third
ends in gravity at c, carried by waves whose energy the binary pulsar loses (Part X). The fourth adds implicit
schemes and the projection of a flow (Part XI), Crank and Nicolson's unitary step, Numerov's method and shooting for
levels (Part XII), and the Metropolis chain (Part XV). The fifth runs from Fick and Planck to LEP and Planck's
satellite, with Bose, Saha and Chandrasekhar among its turns. The sixth reaches the field as the limit of walkers
(Part XI), the quantum field as the limit of a chain of oscillators (Part XV), and the star as a continuum of gas held
by its own weight (Part XIII).

## Part I. Describing motion (Tiers 0 and 1)

1. Numbers that know their own error. A physical quantity as a number and a unit; measurement and the least
   count; dimensions and dimensional analysis; ranges carried through arithmetic; the computer as an instrument
   (binary64, rounding, the Patriot's clock); the decision rule, true, false or undecided. Opens on the globes
   dropped from St Paul's in 1710 (`docs/book/maps/ch01.md`). The order is the owner's of 2026-11-22: physics
   begins with measurement, so the chapter does too, and the machine comes in as one more instrument.
2. Falling. Galileo's inclined planes and the odd numbers (his own data, folio 107v; folio 116v is the projection experiment of Chapter 3); uniform acceleration; the
   first integrator and its error, halving dt; the calculator that checks the simulation. Zeno's race as the limit
   the step approaches.
3. Space. Why a position is a vector; independence of the axes; projectiles; Galileo's ship, the first
   statement of relativity; the metric of space, and what changes in taxicab space; motion along a curve: tangent and normal, the radius of curvature, polar components, uniform circular motion, Huygens's v²/r and his evolutes.

### Interlude A. How a computer adds

Floating point, error-free transformations, interval arithmetic, and why the
engine rounds every radius up.

## Part II. Causes (Tiers 2 to 4)

4. Force and mass. The first law as the definition of an inertial frame; the second as the definition of force
   and mass together; weight and the equality of the two masses; the elevator. The frame that is not inertial, and
   the fictitious forces that rescue the first law.
5. Work and energy. The work-energy theorem; potential energy; energy conservation as the consequence of laws
   unchanged in time, and a field switched on and off to break it; Euler's energy drift measured.
6. Momentum and collisions. The third law, a pair that cannot push itself along; momentum from space the same
   everywhere; elastic and sticking collisions; Newton's own collision experiments in the Principia.

## Part III. The heavens (Tier 5)

7. Universal gravitation. Newton's Moon test (the 1/3600); Kepler's laws from Newton's; Cavendish; the real
   pull at the ground and the uniform field as its limit, with the bound.
8. The long run. Integrators for orbits; why explicit Euler spirals out; symplectic methods; Richardson's
   estimate of the World's error; three bodies and no closed form; the figure-eight.
9. Fields and potentials. The field as a function of place; the gradient, the curl and the divergence by dual
   numbers; when a force has a potential; Gauss's law.

### Interlude B. Truncation, rounding and the declared error

Local and global error, the order of a method,
Richardson extrapolation, stability; how each enters a range.

## Part IV. Bodies with extent (Tiers 6 to 8)

10. Rotation. Torque, the moment of inertia, angular momentum; the tumbling asteroid; the Moon's locked face.
11. Contact. Where two shapes touch (the separating axis test), the impulse at a point, restitution; Newton's
    ratios; the rigid body as the infinite speed of sound, named as the model's edge.
12. Constraint and friction. Coulomb's and Amontons's laws with their data; constraints as forces that do no
    work; warm starting and the stack that stands; the pendulum on a joint.

### Interlude C. Solving many contacts at once

Sequential impulses as an iterative solver; projection; convergence.

## Part V. Vibration and waves (Tier 9)

13. Oscillators. Hooke's law; simple harmonic motion; damping and resonance (Tacoma Narrows, the Millennium
    Bridge); the pendulum's exact period by the arithmetic-geometric mean.
14. Waves, and the speed of a push. The chain of masses and its continuum limit; the speed of sound; the falling
    slinky whose bottom waits; the rigid body recovered as a limit with its bound.

## Part VI. The principle of least action (Tier 10)

15. Lagrange. Generalized coordinates; the Euler-Lagrange equations; derivatives by dual numbers; the double
    pendulum.
16. Hamilton, phase space and chaos. The Hamiltonian; Liouville's theorem; why symplectic integrators keep the
    energy; Noether's theorem whole; sensitivity to initial conditions measured.

### Interlude D. Geometry of numerical integration

Symplectic maps, backward error analysis, the shadow Hamiltonian.

## Part VII. Fields (Tier 11)

17. Charges at rest and in motion. Coulomb's torsion balance and its data; the field; the Lorentz force;
    cyclotron motion.
18. Induction. Faraday's experiments; a changing field makes a field; the eddy-current brake.
19. Maxwell's equations and light. The displacement current; Weber and Kohlrausch's number and Maxwell's
    recognition of light; retarded fields; radiation; the field's momentum and the third law's strong form failing
    while momentum holds; every earlier force looked back on at its finite speed.
20. Optics. Light in matter; reflection, refraction, interference and diffraction on the grid; Young, Arago,
    Newton's rings; rays as the short-wavelength limit.

### Interlude E. Fields on a grid

The Yee scheme, the Courant condition, dispersion and what can be proven.

## Part VIII. Many bodies (Tier 12)

21. Temperature and pressure. Pressure as momentum delivered to a wall; Boyle's table read with its real scatter; the ideal
    gas law emerging; Maxwell-Boltzmann against Miller and Kusch.
22. Entropy and time's arrow. Counting microstates; the second law as a tendency; a gas run backwards and the
    horizon of proof; Brownian motion and Perrin's count of atoms.

## Part IX. Relativity (Tier 13b)

23. The same speed for everyone. Michelson and Morley; Einstein's postulates; time dilation and the muons;
    length contraction; simultaneity.
24. Spacetime dynamics. Four-vectors; energy and momentum; Bertozzi's electrons; no rigid bodies; Newtonian
    mechanics as the slow limit with its bound; the GPS clocks, whose rate speed alone cannot set.

## The order past Part IX

The tiers past 13b were built in the order 13a, 14a to 14e, 15a to 15d, 16a and 16b, 17a to 17d, 18a, 19. The text
follows the road-tree's order (`docs/project/plans/history_roadtree.md`: its eras and lanes; its nodes are not yet written)
where that order and the argument agree, and the tiers' order where the argument needs it. Five departures, each with
its reason:

1. Gravitation as geometry (Tier 15) comes straight after special relativity, ahead of the quanta (Tier 14). Einstein
   went from the one to the other in 1907, in the review of special relativity where the equivalence principle first
   appears, and the end of Part IX, the satellite clock that special relativity cannot set, is the question that opens
   Part X.
2. The continuum (Tier 13a) stands after gravitation and before the quanta. The road-tree places Fick's law (1855) and
   the equations of viscous flow before 1905, and the tiers place 13a before 13b; the numbers of Parts I to IX, which
   the written chapters already cite (Chapter 23 from Chapters 17 and 19, Part IX from Chapters 3, 14, 19 and 22), keep
   it after relativity. Its place before the quanta serves the argument: the diffusion equation and Crank and
   Nicolson's step lead straight to Schrödinger's equation on a grid, which is a diffusion equation in imaginary time.
3. In the quanta, the black body (the first half of Tier 14d) comes first, ahead of the waves of matter (14a). Planck's
   law of 1900 opens the quantum era on the road-tree, and the cavity's modes come from Parts VII and VIII with nothing
   new.
4. The degenerate electron gas and the white dwarf (the second half of Tier 14d) move to the stars, beside Tier 19.
   Fowler (1926) and Chandrasekhar (1931) answered a question about stars, and Sirius B's electrons, with a Fermi
   momentum of 1.12 mₑc, are the question that opens the relativistic quanta.
5. The stars (Tier 19) come before the relativistic quanta and the cosmos (18a). Lane, Emden, Saha, Payne and
   Eddington precede Dirac on the road-tree (1870 to 1926 against 1928); and the cosmos reads its distances from stars,
   the Cepheids and the type Ia supernovae, so the text ends on the cosmos and on a question still open.

The relativistic quanta (16a, 16b) and the fields of quanta (17a to 17d) keep the tiers' order: the Lamb shift left
over by Dirac's levels is the measurement quantum electrodynamics explains. Within the fields, the quantized chain
(17a) comes before quantum electrodynamics (17b), though Casimir's paper (1948) follows Lamb and Retherford's (1947):
the vacuum's sum is the first thing a quantized field gives, and quantum electrodynamics presupposes the field.

## Part X. Gravitation as geometry (Tiers 15a to 15d)

25. Clocks in gravity. The question arises at the end of Part IX: a GPS satellite's clock gains about 38 μs a day on
    the ground's (Ashby 2003), and its speed alone would make it lose. The equivalence principle, from the falling
    elevator of Chapter 4 and the equality of the two masses (Eötvös, MICROSCOPE), gives a clock's rate a dependence
    on the potential; Pound and Rebka's tower at Harvard, 22.5 m, measured the shift up and down, (5.13 ± 0.51) × 10⁻¹⁵
    for the difference of the two directions, +1.05 ± 0.10 of the prediction (1960), and Pound and Snider refined it
    (1965). The mathematics enters as the argument needs it: the metric as the rule that turns coordinate intervals
    into proper time, the weak-field metric, proper time as a line integral along a world line, the exact
    Schwarzschild factor beside its first order with the bound between them. The stretch hands on the question of
    what the same metric does to an orbit.
26. Orbits in curved spacetime. Le Verrier's residual in Mercury's perihelion (1859), refined by Newcomb and by
    Clemence (1947) to 42.56 ± 0.94 arcseconds a century, 45σ from Newton's closed ellipse of Chapter 7. Einstein's
    computation of November 1915 is told in its own form; then the geodesic as the path of extremal proper time, by the
    calculus of variations of Part VI, the orbit equation in u = 1/r, the advance 6πGM/(c²a(1 − e²)) derived with its
    first omitted term as the model error, and the run at 42.98″, 0.45σ from the residual. Near a black hole the same
    equation gives the innermost stable orbit at 6GM/c², the photon sphere at 3GM/c² and the plunge, worlds the
    reader runs. The photon sphere leaves the next question: what a ray does when it passes a mass.
27. Light past the Sun. Soldner's Newtonian deflection of 1801, 0.8756″ at the limb; Einstein's half value of 1911
    and full value of 1915, 1.75″; the eclipse plates of 1919, Sobral's 1.98 ± 0.12 and Príncipe's 1.61 ± 0.30,
    their reduction and the debate over them told with the plates' own numbers; VLBI's γ = 0.99984 ± 0.00015
    (Lambert and Le Poncin-Lafitte 2009, Table 1), beside 0.99983 ± 0.00045 for 1979–1999 (Shapiro, Davis, Lebach and
    Gregory 2004). Then the delay a ray gains in passing (Shapiro 1964) and Cassini's
    γ − 1 = (2.1 ± 2.3) × 10⁻⁵ (2003). The null geodesic, the parameter γ that sets space's share of the bending,
    and the lens as a case of it. If a mass bends spacetime, a moving mass should send ripples through it: the next
    stretch's question.
28. Gravitational waves. The binary pulsar PSR B1913+16 (Hulse and Taylor 1975), whose period falls at
    (−2.398 ± 0.004) × 10⁻¹² (Weisberg and Huang 2016), 600σ from the constant period of Kepler's third law; the
    quadrupole formula and Peters and Mathews's decay of a and e, derived from the energy the waves carry; the chirp of
    a circular inspiral to its leading order, set against GW150914 from 35 Hz to the merger. Gravity acts at c, and the
    third thread closes. The waves are a field filling space and obeying a wave equation, and the next part takes up
    fields of matter itself.

### Interlude F. Curvature

The metric as a symmetric bilinear form, the geodesic equation from the variational principle, the Christoffel
symbols, curvature as the failure of parallel transport round a loop, and the weak-field limit as the Newtonian
potential; each proved where Part X used it in passing.

## Part XI. Continua (Tier 13a)

29. Diffusion. The question is left by Part VIII: Chapter 22's walkers give a drop of dye's profile only as a
    histogram, and at 10⁴ walkers its worst bin at 1000 s is 12 % wrong, since a bin's noise falls as 1/√(Np). Fick's
    law of 1855, from Graham's diffusion experiments, as the flux down a gradient; the conservation of the dye; the
    diffusion equation and its Gaussian solution, joined to the walkers by the central limit theorem with its bound
    and to Einstein's D = kT/(6πηa) of 1905 and Perrin's count. On a grid, the explicit scheme and its stability bound,
    the implicit scheme, and Crank and Nicolson's average (1947), second order in time, its order measured at 1.998.
    The field carries no molecule's identity, and the next question is what happens when the water itself moves.
30. Flow. Dye carried by a current: advection, the upwind scheme, and the Courant condition met again as the domain
    of dependence of Interlude E. Then a fluid that moves itself: incompressibility, the pressure as the field that
    keeps the flow free of divergence, Chorin's projection (1968) as the solution of Poisson's equation at each step;
    Taylor and Green's decaying vortex (1937) as the closed form, and the lid-driven cavity at Re = 100 against Ghia,
    Ghia and Shin (1982), with the table's own uncertainty stated. Where a flow at Re = 1000 on a fine grid outruns
    the arithmetic, the text gives the time and memory it would need. The diffusion equation with an imaginary
    coefficient is Schrödinger's, and the next part begins where a field of probability amplitude takes the place of a
    field of dye.

## Part XII. The quanta (Tiers 14d, 14a, 14b, 14c, 14e)

31. The black body. Kirchhoff's question of 1860, the radiation of a cavity at temperature T; the modes of Chapter 19
    counted in a box, 8πν²/c³ per unit volume and frequency; equipartition from Chapter 21 giving the Rayleigh-Jeans
    law, whose energy below a cutoff grows without bound, 280 times Planck's total below 1 THz at 2.725 K. The
    measurements of Lummer and Pringsheim and of Rubens and Kurlbaum (1900) told from their papers; Planck's
    interpolation and his elements of energy, told as the decision it was and what the evidence later showed
    (item 59); Bose's counting of 1924, the derivation that needs no oscillators; Wien's peak and Stefan's T⁴ as
    consequences, and COBE FIRAS's 2.72548 ± 0.00057 K (Fixsen 2009). Light comes in quanta; the next question is
    whether matter is a wave.
32. Waves of matter. De Broglie's wavelength (1924); Davisson and Germer's nickel crystal (1927), its strongest beam
    at 50° for 54 V, the row spacing 2.15 Å, set beside the grating condition of Chapter 20, where classical
    particles reflect off a facet at the same angle at every energy; Schrödinger's equation (1926), with complex
    numbers built from their definition where the amplitude first needs them; Crank and Nicolson's step as a Cayley
    transform, unitary and so keeping the norm, proved; tunnelling through a barrier, the run's 0.1824 against the
    closed form's 0.1822; Tonomura's electrons arriving one at a time and building fringes (1989). A wave confined has
    a lowest energy, and the next question is the atom that Chapter 19's Larmor formula collapses in 1.6 × 10⁻¹¹ s.
33. The hydrogen atom. The classical spiral of Chapter 19 as the failure; Balmer's formula of 1885 from Ångström's
    lines; Bohr's postulates of 1913 in their own form and what survived of them; Schrödinger's radial equation, its
    Frobenius start, Numerov's method with its error proved, and shooting for the levels as the roots of a function;
    the levels at −1/(2n²) hartree and the Balmer lines against NIST's. The atom has a size and a spectrum; a magnet
    splits its lines, and the next question is the moment that splits a silver beam.
34. Spin and entanglement. Stern and Gerlach's silver beam (1922): two spots where a classical moment gives a band.
    The two-component state, the Pauli matrices as operators, the Born rule and outcomes drawn from a recorded seed;
    two spins, the singlet's correlation −cos θ derived; Einstein, Podolsky and Rosen (1935), Bell (1964) and the CHSH
    bound of 2 (1969) against quantum mechanics' 2√2; Aspect's tests (1982) and the loophole-free tests of 2015 as
    verdicts in σ. The linear algebra (inner products, Hermitian matrices, their real eigenvalues, the tensor product)
    is proved where the argument uses it. The quanta have reached the electron; the nucleus is next.
35. The nucleus. A nucleus weighs less than its parts: Aston's mass spectrograph (1919 onward) and the atomic mass
    evaluation of 2020, ⁴He bound by 28.3 MeV, the binding per nucleon peaking at ⁶²Ni, 8.795 MeV, with E = mc² of
    Part IX as the bridge; Weizsäcker's semi-empirical formula (1935) fitted with its residuals; Gamow's tunnelling
    (1928, with Gurney and Condon) through the Coulomb barrier, the Geiger-Nuttall law (1911) as its consequence;
    decay chains as linear equations. The proton-proton chain's energy release meets the Sun's 3.83 × 10²⁶ W and
    leaves the question of what holds the Sun up while it burns.

### Interlude G. Unitary steps and eigenvalues

Complex numbers and the complex inner product in full; the spectral theorem for a Hermitian matrix; the Cayley
transform; Numerov's local error; the convergence of shooting; and what can be proved of each in binary64 with
outward rounding.

## Part XIII. The stars (Tier 19, with the second half of Tier 14d)

36. What holds a star up. Hydrostatic equilibrium, the pressure gradient balancing gravity, from the fluid of Part XI
    and the field of Chapter 9; the uniform sphere's central pressure as a first bound; Lane's question of 1870,
    Emden's equation (1907) and the polytropes, solved with the solver's error stated; Eddington's index 3 (1926), its
    central temperature 1.203 × 10⁷ K for the zero-age composition against the standard solar model's 1.5696 × 10⁷ K
    (Bahcall et al. 2001), the 23 % named as the model error; the virial estimate as a check; Eddington's luminosity
    from the electron's Thomson cross-section of Chapter 19. A star's interior is read from its surface's light, the
    next question.
37. The spectra of stars. Saha's ionisation equation (1920), from the statistics of Part VIII and the levels of
    Chapter 33; Fowler and Milne's use of it; Cecilia Payne's thesis (1925), the stellar temperature sequence read from
    the Balmer lines' strength, and her finding that the stars are mostly hydrogen, told with Russell's resistance and
    his later agreement; the cut of the partition function as a named model error. A star that has burned its hydrogen
    and cooled leaves the last question of this part.
38. The white dwarf. Sirius B, 1.018 ± 0.011 solar masses in 0.008098 of the Sun's radius (Bond et al. 2017); Pauli's
    exclusion (1925) from the spin of Chapter 34; Fermi and Dirac's counting (1926); Fowler's degenerate gas (1926);
    Chandrasekhar's limit (1931) as the n = 3 polytrope's mass for ultra-relativistic electrons, told with Eddington's
    opposition. At Sirius B's density the electrons' Fermi momentum is 1.12 mₑc, where the non-relativistic pressure
    fails, and Schrödinger's E = p²/2m with it: the next part's question.

## Part XIV. Relativistic quanta (Tiers 16a, 16b)

39. A wave equation for a fast electron. Schrödinger's equation gives a 1 MeV electron's packet a group speed of
    1.978c, breaking the bound of Part IX. The Klein-Gordon equation (1926) and its leapfrog grid; Dirac's equation
    (1928) in one dimension with its matrices, its conserved current, zitterbewegung (Schrödinger 1930), and Klein's
    step (1929), where a potential higher than 2mc² transmits, told as the decision it forced: antiparticles, and
    Anderson's positron (1932). Dirac's equation gives hydrogen's levels exactly, and the next question is how well.
40. The fine structure of hydrogen. Michelson and Morley's resolution of the red hydrogen line into a doublet (1887), Sommerfeld's formula
    (1916), Dirac's exact levels, the expansion to order α⁴ with its next term as the model error; the n = 2 splitting
    against NIST's 0.3658881 cm⁻¹; Lamb and Retherford's microwave measurement (1947) of the 2S-2P difference,
    1057.8 MHz, which Dirac's levels put at zero. The residual budget names what is missing, and the next part
    supplies it.

## Part XV. Fields of quanta (Tiers 17a to 17d)

41. The energy of the vacuum. The chain of masses of Chapter 14, quantized mode by mode with the oscillator's levels
    (j + ½)ħω; the field as the chain's limit, thread 6's last step; the zero-point sum, its cutoff, the
    Euler-Maclaurin formula proved, and the part that depends on the box, −πħc/(24L) in 1 + 1 dimensions; Casimir's
    plates (1948), the proximity-force approximation, and Lamoreaux's torsion pendulum (1997), δ = 0.01 ± 0.05. A
    quantized field has a vacuum with structure; the next question is the electron in it.
42. Quantum electrodynamics. The electron's anomaly, g/2 = 1.001 159 652 180 59 (13) (Fan et al. 2023), against
    Dirac's 1, 8.9 × 10⁹ σ apart; Schwinger's α/2π (1948) and the series in α/π, each order with the gap the next
    closes; Compton's scattering (1923), the Klein-Nishina cross-section (1929) and its Thomson limit; Bethe's estimate
    of the Lamb shift (1947); the running of α. The series is calculated term by term; a field theory that cannot be
    expanded, near a critical point, needs another method, the next stretch's.
43. Fields on a lattice. The Ising model (Lenz and Ising, 1925) on Chapter 22's Metropolis chain at its critical
    point; Onsager's exact solution (1944), kT_c/J = 2/ln(1 + √2), and Yang's magnetization (1952); Binder's cumulant
    (1981) crossing between lattice sizes 8, 16 and 32, the exponent β/ν from finite-size scaling, each mean with its
    jackknife error; the lattice as the place where a field theory is computed without a series. The forces of the
    standard model are such fields, and the next stretch reads its numbers.
44. The standard model's numbers. How many kinds of light neutrino: the Z's invisible width at LEP,
    499.0 ± 1.5 MeV, over the tree-level width of one kind, 165.88 MeV, and LEP's 2.984 ± 0.008; the electroweak
    couplings from the charges T₃ and Q; the W mass at tree level from G_F, α and m_Z, with the radiative corrections
    named as the model error. The vacuum's energy of Chapter 41, summed to any cutoff near the Planck scale, is many
    tens of orders of magnitude larger than the cosmological constant the next part measures.

## Part XVI. The cosmos (Tier 18a)

45. The distances to the galaxies. Henrietta Leavitt's Cepheids in the Small Magellanic Cloud (1912) and their
    period-luminosity law; Hubble's line v = H₀d (1929) with his own table; the type Ia supernova as a standard
    candle from the white dwarf of Chapter 38; the distance modulus. Hubble's line holds for near galaxies, and the
    far ones ask what history of expansion gives their distances.
46. The expanding universe. Friedmann's equations (1922) from the metric of Part X, with their Newtonian analogue
    shown to agree within its domain; Lemaître (1927); the comoving and luminosity distances as integrals, computed
    with their errors; the Einstein-de Sitter curve against the supernovae of Riess et al. (1998) and Perlmutter et al.
    (1999), fainter by +0.388 mag at z = 0.5; the Pantheon+ fit, Ω_m = 0.315, the age of the universe; and the Hubble
    tension, Planck's 67.36 against SH0ES's 73.04 km/s/Mpc, 4.9σ, told as an open question with both measurements'
    uncertainties. The text ends where the measurement does.

## Epilogue. What lies beyond

The computations that outrun an arithmetic carried in pure Python (a flow at Re = 1000 on a fine grid, Schrödinger's
equation in three dimensions, a four-dimensional lattice gauge theory, the microwave background's power spectrum,
`docs/project/plans/tier15_onward.md`, "Where Phase A ends"), and the physics past the paradigms built: gravitation and the
quanta in one theory, the dark matter the rotation curves ask for. The measurements the epilogue first held, the atom
that should collapse, the black body and Mercury's 43 arcseconds, now open Parts XII and X.

## Appendices

A. The engine's arithmetic, proved. B. Numerical methods, a compendium. C. Data and its uncertainty (the GUM in
brief, `docs/guides/data.md`). D. The tier reference notes. E. The sandbox and the presets, chapter by chapter.

## The questions across the arc

The text is held together by the questions it carries. Each arises where a measurement or a computation outruns the
account given so far, and is answered where the argument has built what the answer needs; some are answered in
stages, and two are left open where the measurements leave them. The chapter numbers are the provisional marks above.

| Question | Arises | Answered |
| --- | --- | --- |
| How wrong may a computed number be? | 1, the Patriot's clock | 1; carried through every computation after; 43, a chain's mean with its jackknife error |
| What law does a falling body obey, and how close can steps come to it? | 2, Galileo's folio 107v | 2; 8 and Interlude B for the long run |
| In which frames does the first law hold? | 3, Galileo's ship | 4, inertial frames; 23, the same speed of light in all of them; 25, free fall as the inertial motion |
| Why is inertial mass equal to gravitational mass? | 4, Newton's pendulums, Eötvös | 25, the equivalence principle, and Part X's geometry |
| Why is energy conserved, and momentum? | 5 and 6 | 16, Noether's theorem; 24, energy and momentum as one four-vector; 41, the vacuum's energy, measurable only as a difference |
| Does gravity act at once? | 7, Newton's law | 19, every force looked back on at its finite speed; 28, waves at c and the binary pulsar's loss |
| Why does Mercury's perihelion advance 43″ a century more than the planets explain? | 7 | 26 |
| Why does a long orbit run keep its energy under one integrator and lose it under another? | 8 | 16 and Interlude D, the shadow Hamiltonian |
| Is a rigid body possible? | 11, the contact's instant push | 14, the falling slinky; 24, no rigid bodies in relativity |
| How do many contacts settle at once? | 11 | 12 and Interlude C |
| What is light? | 19, Weber and Kohlrausch's number | 20, interference and diffraction; 31, quanta of energy; 42, the photon scattered by the electron |
| Why does the atom not collapse? | 19, Larmor's formula, 1.6 × 10⁻¹¹ s | 32 and 33 |
| Why is the energy of a cavity's radiation finite? | 21 and 22, equipartition | 31 |
| How does a computation give a field from grains it does not follow? | 22, the walkers' noise | 29, the diffusion equation; 41, the quantum field as the chain's limit |
| What holds the Sun up, and what powers it? | 7, the Sun's mass; 35, the proton-proton chain | 36; 38 for the star that has burned out |
| Is nature local? | 34, Einstein, Podolsky and Rosen | 34, Bell's bound against Aspect and the tests of 2015 |
| What is the electron's magnetic moment? | 34, the silver beam; 39, Dirac's g = 2 | 42, Schwinger's α/2π and the series |
| Why are hydrogen's 2S and 2P levels apart? | 40, Lamb and Retherford | 42, Bethe's estimate |
| How many kinds of light neutrino are there? | 44, the Z's width | 44, LEP's 2.984 ± 0.008 |
| How fast is the universe expanding, and since when? | 45, Hubble's line | 46; the Hubble tension left open at 4.9σ |
| What does the vacuum's energy weigh? | 41, the zero-point sum | open: 44 and 46 set the sum beside the measured cosmological constant |


## Building it

Chapters are Markdown in `docs/book/src/`, numbered by chapter, built by `tools/build_book.py` into
`docs/book/*.html` with figures (`tools/book_figures/`), applets (`docs/book/applets/`) and the guide's directives.
Every tier the outline names is built; each stretch can be written once the text before it stands.
