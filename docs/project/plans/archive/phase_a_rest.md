# The rest of Phase A, slice by slice

Written 2026-10-17 by merge lane 1 for the coordinating session, once every tier from 0 to 19 was on `main` (owner
item 110). Phase A's tiers (`tier15_onward.md`) each have their first slices. This plan lists what each tier still
lacks: the slices its row in `tier15_onward.md` names and its notes leave out, the mathematics types that must come
first (`mathematics_advanced.md`, section 2), and the presets that are thin. The front's builders take the slices in
the order of section 2. Each slice starts with its failing trigger test in the vocabulary of the tier before it
(CLAUDE.md, rule 4), puts every historical figure in a dataset record with its source and least count (`docs/guides/data.md`),
and is a world first, with a family of presets (item 69). Six kinds make a family: the base case, the historical
apparatus, a sweep, a coupled effect, a breakdown, and an alternate universe. Each passage the slice makes from a
discrete description to a continuous one (a sum to an integral, levels to a continuum, carriers to a density, a chain
to a continuum) is named as an assumption with its criterion computed and its model error carried
(`discrete_to_continuous.md`, section 1; item 86).

The marks used below:

- [M2.n]: the slice needs item n of `mathematics_advanced.md` section 2 built first (2.1 complex numbers with
  proven ranges, 2.2 linear algebra over them, 2.3 the FFT with its error bound, 2.4 groups, 2.5 fields on grids,
  2.6 gauge links).
- [re-opens T]: the slice changes a closed tier T. That is a logged re-opening, made in its own commit (CLAUDE.md,
  rule 5).
- A figure marked "to read" is named here from its source. A builder reads it from the page and records it.
  This plan does not record figures.

## 1. The mathematics first

These three are slices of their own, because many later slices wait on them.

| Id | Slice | Trigger, in the vocabulary of the tier before | Re-opens | Unblocks |
| --- | --- | --- | --- | --- |
| M1 | `Complex` as a disc with circular arithmetic (Gargantini and Henrici 1972), its exponential, with outward rounding | a 14a wave function's norm after 1000 Crank–Nicolson steps has no proven range (audit 14a, D1) | 14a | 14a.3, 14c.2, 16c, 17c.3, 17d.2 |
| M2 | `ComplexVector`, `Operator`, adjoint, commutator, tensor product, Hermitian spectrum with Weyl and Bauer–Fike bounds, exp(−iHt/ħ) with its bound | 14c's Pauli matrices are tuples of tuples; σ_x σ_y − σ_y σ_x = 2iσ_z cannot be stated as a type (audit 14c, D2) | 14a, 14c | 14c.2, 16c, 17d.2, 17d.3 |
| M3 | one radix-2 FFT with its γ_n error bound | 16a's private `dft` and 14a's missing momentum view (audit 14a, decision 4) | 14a, 16a | 14a.3, 17a.2 |

The groups (M2.4: SU(2), the Lorentz group, U(1)) and gauge links (M2.6) are built inside 16c and 17c.3, the slices
that first need them.

## 2. The slices, in order

Where it can, the order makes each slice the next one's need: the l > 0 levels feed the spin–orbit coupling, the
proton–proton chain feeds the solar model and the reaction network of nucleosynthesis, Saha's ionisation and the
black body feed recombination. A tier's own preset family can be filled in at any point (section 3).

| # | Slice | Trigger scenario | Historical data (records to make) | Mathematics | Re-opens |
| --- | --- | --- | --- | --- | --- |
| 1 | M1, complex discs | above | none | builds 2.1 | 14a |
| 2 | 13a.3 Poiseuille flow in a channel and a pipe | the cavity's grid with a driven pressure drop and no lid: 13a.2.2 has no inflow or outflow condition, so it cannot hold a steady channel flow | Hagen (1839) and Poiseuille (1846), flow rate against pressure and radius (to read); the parabola on the MAC grid is exact, so its proven check stands beside the data (audit 13a, G3) | none | 13a (outflow boundary) |
| 3 | 14b.2 hydrogen's levels for l > 0 and the Balmer components that the selection rule allows | 14b solves l = 0 alone and takes each line from two s levels, a transition that Δl = ±1 forbids (audit 14b, D13) | the Lyman series, NIST ASD (Lyman-α 121.567 nm, to read with its σ); the ASD's components of H-α | none (the radial ODE stays real) | 14b |
| 4 | 14e.2 decay chains (Bateman 1910) | a single half-life from 14e cannot describe radium's daughters growing in and decaying away | Rutherford and Soddy's thorium X decay and recovery curves (1902 to 1903, to read); the ²³⁸U chain's half-lives from NUBASE 2020 (the record exists) | none | none |
| 5 | 14e.3 the Sun's proton–proton chain: the Gamow peak, the rate, the luminosity and the neutrino flux | 14e's tunnelling gives a rate for one nucleus; it cannot say whether the Sun's centre burns hydrogen fast enough to shine at 3.83 × 10²⁶ W | the solar luminosity (IAU 2015 nominal); Bahcall's pp flux; Davis's Homestake rate against the standard model (Cleveland et al. 1998, to read); SNO's ⁸B flux (2002, to read) | none | 12 (a reaction rate over Maxwell–Boltzmann) |
| 6 | 19.2 the main sequence's scaling and a simplified standard solar model, the pp chain as its source | 19's polytrope has no source of energy: it cannot say how long the Sun shines or why stars of more mass are far brighter | detached eclipsing binaries' masses and luminosities (Torres, Andersen and Giménez 2010, to read); the helioseismic sound speed (Basu et al. 2009, to read); the Sun's central temperature (the record `SUN`) | none | 19, 14e |
| 7 | 14d.2 Bose–Einstein condensation | 14d's Bose counting is applied to photons alone, whose number is not conserved; for atoms with a fixed number, the chemical potential reaches zero at a finite temperature and the counting gives no answer below it | Anderson et al. 1995 (Science 269, 198): ⁸⁷Rb, T_c near 170 nK (to read); Davis et al. 1995 (Na) | none | 14d |
| 8 | 18b Big Bang nucleosynthesis as a reaction network | 18a's expansion with 14e's binding energies cannot say how much helium the first minutes leave | deuterium D/H = (2.527 ± 0.030) × 10⁻⁵ (Cooke, Pettini and Steidel 2018); Y_p = 0.2449 ± 0.0040 (Aver, Olive and Skillman 2015); Planck's Ω_b h² (the record `cosmology`) | none | 14e (the network's rates), 12 |
| 9 | 18c recombination: Saha, then Peebles's three-level atom; the CMB's black body; the sound horizon | 19's Saha equation in equilibrium gives a recombination far too fast, because Lyman-α photons re-excite the atoms | Planck 2018's z_* and r_* (Table 2, to read from the column of its H₀); FIRAS's T (the record `FIRAS`) | none | 19, 14d |
| 10 | 15c.2 a simple lens: the lens equation, the Einstein radius, the images and their magnifications | 15c bends one ray by one mass; it cannot say where the images of a source behind the mass appear, or how many | Walsh, Carswell and Weymann 1979 (Q0957+561, the double quasar's separation, to read); an Einstein ring with a measured radius (to read) | none | none |
| 11 | 16c the Thomas precession and the spin–orbit coupling | 16b takes the doublet from Dirac's exact levels; joining 13b's boosts with 14c's spins, a classical spin precesses at the wrong rate by the factor ½ that Thomas found | Thomas 1926 (Nature 117, 514); the doublet of 16b (the record `HYDROGEN_LEVELS`) | M2, builds 2.4 (SU(2), the Lorentz group) | 13b, 14c |
| 12 | 14c.2 three spins exactly, GHZ | two spins and CHSH show a violation in statistics; three spins in the GHZ state contradict local realism in a single run of each setting | Pan, Bouwmeester, Daniell, Weinfurter and Zeilinger 2000 (Nature 403, 515, to read); Aspect, Grangier and Roger 1982 (owner's PDF, audit 14c question 5) | M1, M2 | 14c |
| 13 | 17d.2 neutrino oscillations: two flavours, then three with matter | 17d counts three neutrinos but holds them massless; the solar and atmospheric deficits need a mass difference and a mixing | Super-Kamiokande 1998 (atmospheric, to read); SNO 2002; KamLAND (Δm²₂₁, to read); Daya Bay 2012 (sin²2θ₁₃ = 0.092 ± 0.016 ± 0.005) | M1, M2 | 17d |
| 14 | 17b.2 Mott and Bhabha scattering, Bethe's estimate of the Lamb shift, the running of α | 17b's anomaly series cannot say why 2S₁/₂ lies above 2P₁/₂ by 1057.8 MHz, which 16b leaves as the residual | Lamb and Retherford 1947 (to read); Bethe 1947 (1040 MHz); α(m_Z) (the record of 17d) | none for the closed forms | 16b (its residual explained) |
| 15 | 18d the linear growth of structure and the Jeans scale | 18a's smooth expansion has no structure; a small overdensity in matter grows as a power of the scale factor, and the Jeans length bounds which ones grow | Planck 2018's σ₈ (to read); the growth rate fσ₈ from redshift surveys (to read) | none | 18a |
| 16 | 14a.3 the wave function in the Scene, with the |ψ|² and phase views and the momentum view | 14a's runs are functions; the sandbox has no wave function to draw or measure, so no world of 14a can be made (audit 14a, section 5) | Tonomura et al. 1989's geometry read (audit 14a, D10) | M1, M3 | 14a, the Scene |
| 17 | 14b.3 the Zeeman effect | hydrogen's levels in a magnetic field: 14b's Schrödinger levels have no magnetic term | Zeeman 1896 to 1897 and Lorentz's e/m from it (to read) | none | 14b, 11a |
| 18 | 14b.4 helium by a variational estimate | 14b's one-electron atom cannot hold two electrons; Z_eff = 27/16 gives −77.5 eV against the measured −79.0 eV | helium's first and second ionisation energies, NIST ASD (24.587 eV and 54.418 eV, to read with σ) | none | 14b |
| 19 | 17c.2 φ⁴ theory in 1+1 dimensions on the lattice | 17c's Ising spins take two values; a field taking every real value has a critical coupling that the lattice must find by the same Binder crossing | the critical coupling of 1+1 φ⁴ (Schaich and Loinaz 2009, to read) | none | 17c |
| 20 | 17c.3 U(1) gauge theory in two dimensions and the Schwinger model | a lattice field coupled to a gauge field: 17c has no link variables, so gauge invariance cannot be stated | the Schwinger model's exact mass gap e/√π (Schwinger 1962) | M1, builds 2.6 | 17c |
| 21 | 17d.3 the CKM matrix's unitarity, the Gell-Mann–Okubo formula, the running of α_s | 17d's tree level has no quark mixing and no flavour symmetry | the PDG's first-row unitarity sum and α_s(m_Z) = 0.1180 ± 0.0009 (to read); the baryon octet's masses (PDG) | M2 for CKM | 17d |
| 22 | 15a.2 the weak-field clock in the Scene, and a relativistic scene that pulls its bodies | every 15a figure is computed beside the run, and a massive body in a relativistic scene feels no planet's pull (audit 15a, D7 and D9) | Pound and Rebka's page read (audit 15a, D10) | none | 13b, 15a, the Scene |
| 23 | 15d.2 the inspiral's waveform with the 1PN term, and the quadrupole formula's model error | 15d's chirp is the leading order, its model error not carried (gate audit 15d, section 3) | GW150914's strain and frequency track (Abbott et al. 2016, to read) | none | 15d |
| 24 | 17a.2 a massive field, periodic ends, and the sphere–plate sum | 17a's field is massless with Dirichlet ends; Lamoreaux's geometry is a sphere beside a plate | Lamoreaux 1997's force against separation (the record `CASIMIR`, its ± convention read) | M3 | 17a |
| 25 | 13a.4 the drag on a cylinder at low Reynolds number, then a Reynolds-number sweep | the cavity has no obstacle; Stokes's paradox in two dimensions and Lamb's formula for a cylinder | Tritton 1959's cylinder drag (to read) | none | 13a |
| 26 | the passages from discrete to continuous as worlds: a current from electrons, a chain becoming a string, a charged shell from point charges, a rod from lumps, a gas's pressure, steps of time (`discrete_to_continuous.md`, section 3) | each run shows the discrete description approaching the continuous one, with the criterion and the model error beside them | Millikan's and Perrin's counts where a preset uses them (records exist) | none | none |
| 27 | spontaneous symmetry breaking and the abelian Higgs model on the lattice | 17c.3's U(1) links with a charged scalar: the gauge field stays massless, and a scalar whose potential's minimum lies away from zero gives it a mass that 17c.3 cannot state | the photon's mass bound (PDG, to read) as the unbroken case | M1, 2.6 | 17c |
| 28 | 14b.5 orbitals in three dimensions: the spherical harmonics Y_lm as a type with the ladder operators, the full ψ_nlm from 14b.2's radial functions, the probability clouds as a reading the sandbox draws, then the molecular ion H₂⁺ by a linear combination of two 1s orbitals against its exact Born–Oppenheimer curve | 14b gives each level's radial function alone: it cannot say where in space the electron of a 2p state is found, why a p state has two lobes, or why two protons share one electron in a bond | the H₂⁺ bond length and dissociation energy (to read, with their σ) | M1, M2 (the ladder operators) | 14b |

Phase A ends where `tier15_onward.md` says it does: the scenarios that fail on time or memory in pure Python open
Phase R.

## 3. Thin presets

A tier has a full family when its main topic has all six kinds. Each line below names the tier's present presets and
the kinds it lacks. A builder can add these between the slices of section 2, and each is a short sprint.

| Tier | Presets on `main` | Kinds it lacks for its main topic |
| --- | --- | --- |
| 13a | DYE_SPREADS, DYE_IN_A_STREAM, TAYLOR_GREEN_PROJECTED, LID_DRIVEN_CAVITY | historical apparatus (Hagen's tubes, with 13a.3), a sweep (the cavity at N = 16, 24, 32, or Re), a breakdown (the upwind step past C = 1, FTCS past r = 1/2), an alternate universe (negative viscosity) |
| 14a | none in the Scene | every kind; waits on 14a.3 (M1, M3) |
| 14b | none in the Scene | every kind: the Balmer lines, the levels' sweep in n, Bohr's orbit as the breakdown, a universe with an inverse-cube force |
| 14c | STERN_GERLACH_SILVER, BELL_CHSH | a sweep (CHSH against the analyser angle), a coupled effect (three filters), a breakdown (a local model's bound), an alternate universe (a spin of 1, three spots) |
| 14d | BLACK_BODY_FIRAS, SIRIUS_B_DEGENERATE | a sweep (Planck at several T), the apparatus (FIRAS's spectrum, once its 43 points are a record), a breakdown (Rayleigh–Jeans), an alternate universe (fermion photons) |
| 14e | BINDING_ENERGY_CURVE, ALPHA_DECAY_GAMOW | a sweep (Geiger–Nuttall across Z), the apparatus (Geiger and Nuttall's 1911 table), a breakdown (Po-210 off the line), an alternate universe (a stronger Coulomb barrier) |
| 15a | POUND_REBKA_1960, GPS_CLOCKS | a sweep (the redshift against height), a breakdown (the first order near a neutron star), an alternate universe (a clock rate with no equivalence principle) |
| 15b | MERCURY_PERIHELION, BLACK_HOLE_ORBITS | a sweep (the advance against a and e), the photon sphere, a breakdown (an orbit inside the ISCO), an alternate universe (a different post-Newtonian β) |
| 15c | SUN_BENDS_LIGHT, SHAPIRO_DELAY_CASSINI | a sweep (the deflection against b), the lens (15c.2), a breakdown (a ray inside the photon sphere), an alternate universe (γ = 0) |
| 15d | HULSE_TAYLOR_DECAY, GW150914_CHIRP | a sweep (the decay against e), the periastron shift over four decades, a breakdown (the chirp past the ISCO), an alternate universe (dipole radiation) |
| 16a | none in the Scene | every kind |
| 16b | HYDROGEN_FINE_STRUCTURE, HYDROGEN_RESIDUAL_BUDGET, LAMB_SHIFT_RESIDUAL | a sweep (the doublet against n and Z), a breakdown (Z α near 1), an alternate universe (g = 2 exactly) |
| 17a | CASIMIR_LATTICE | five kinds; 17a.2 supplies the apparatus |
| 17b | none in the Scene | every kind |
| 17c | ISING_CRITICAL_COUPLING_BY_MONTE_CARLO, ISING_FINITE_SIZE_DRIFT | the mean field's breakdown, the apparatus, an alternate universe (three dimensions) |
| 17d | COUNTING_NEUTRINOS, Z_WIDTH_BUDGET, W_MASS_AT_TREE_LEVEL | a sweep (Γ_inv against N_ν), the LEP line shape, an alternate universe (four light neutrinos) |
| 18a | seven: the expansion's four universes, the supernovae, the age, the tension | the apparatus (the Hubble diagram's history, Hubble 1929); a coupled effect waits on 18d |
| 19 | SUN_AS_A_POLYTROPE, EDDINGTON_LIMIT, BALMER_PEAK | a sweep (polytropes of index 1 to 4), the H–R diagram, an alternate universe (a different κ) |

## 4. Records already waiting

Some figures that the slices need are already records on `main`: NUBASE 2020 and AME 2020 (`alpha_decay`,
`nuclei`), the Sun (`SUN`), Planck 2018 and Pantheon+ (`cosmology`, `pantheon_plus`), FIRAS (`FIRAS`), NIST's
hydrogen levels (`HYDROGEN_LEVELS`), the electroweak figures (`electroweak`), and Lamoreaux and Casimir (`CASIMIR`). A
slice reads them, and it records only the figures it adds.
