# Plan: Tier 12, thermodynamics and statistical mechanics

Part of `docs/plans/tiers_8_to_13.md`. Package `engine/tier12_thermodynamics/`. It can open when 11a closes, beside
11b to 11d (decision D2). Written on 2026-10-06 from the draft of the same day, in the form of the finished Tier 8 plan
(`docs/plans/tier8.md` on `wip/plan-tier8`), against the engine as it stands on `main` (Tiers 0 to 7), the plans of
Tiers 8 to 11 and 13b on `wip/plans-tiers-8-13`, the measured-data convention of `docs/DATA.md` (A0.40, on
`wip/tier7-contacts`) and `docs/plans/beyond_tier_13.md`, which takes two of Tier 12's failures as the quantum line's
triggers. The sections follow the overview's order; a register of measured data, a section on finite propagation and
a section on the order of events within a run are added.

## In one paragraph

Tier 11a's box of charged discs has trajectories and nothing else. Its walls receive impulses, step by step, and no
call turns them into a pressure; no call says what the discs' temperature is, and the engine has no kelvin. Boyle
halved the air in his tube in 1662 and read twice the push; Tier 11a cannot say whether its walls are pushed twice as
hard. Tier 12 reads the many-body motion statistically, as the spec asks. Temperature is the mean kinetic energy per
degree of freedom; pressure is the momentum the walls receive per unit time, a hail of kicks whose mean is a law; the
Maxwell–Boltzmann distribution is what collisions make of any start; the ideal gas law is the dilute limit of hard
discs; entropy is the logarithm of a count of arrangements. Sound is a push carried from molecule to molecule, so a
force applied to one end of a gas reaches the other end at a finite speed set by the molecules' own motion, √(2kT/m)
in two dimensions. A gas of hard discs is stepped from collision to collision at the exact moments, each collision
Tier 4's elastic closed form, each moment proven. The proof runs out: the engine's own ranges grow by a factor near
28 at every collision, and after about ten collisions a disc's place is no longer proven. From there the engine proves
the energy and states everything else as a statistic with an error bar, and it says which is which. Run backwards,
the gas returns to its corner only while its ranges still decide every collision. Every law is set beside the
measurements that first showed it: Boyle's table, Gay-Lussac's expansion, Joule's paddle wheel, the speed of sound
from Newton to the Paris cannon of 1822, the monatomic γ of mercury vapour and argon, Perrin's grains, Dulong and
Petit's thirteen elements, and the diamond whose heat capacity equipartition gets wrong by a factor of eight.

## The trigger, against what was measured

### What Tier 11a does, measured in its own vocabulary

**The test.** `tests/test_tier11a_charged_gas_pressure.py::test_a_charged_gas_in_a_box_has_a_temperature_and_a_pressure`
is 11a's last commit, a strict expected failure written in 11a's vocabulary (the pattern Tier 7's stacking test set,
decision Q10 of Tier 8). The draft fixes 200 discs of charge 10⁻¹⁸ C and mass 10⁻²⁶ kg in a box, stepped by the World
under Coulomb's law with Tier 7's static walls. The test asks `readings.temperature(scene)` and
`readings.pressure(scene, "right wall")`; today both raise `AttributeError`, and the kelvin does not exist
(`Dimension` has length, time and mass, and 11a adds the ampere).

**What 11a can measure.** Tier 7's resolution returns each wall impulse of each step. Summed over a window and divided
by the window and the wall's length, they give a number, and the number changes from window to window. 11a has no
rule for the window's length, no statement of the sum's uncertainty, no temperature to set it beside and no unit to
express one in. Its docstring logs one such reading per window over ten windows, to show the scatter.

**What 11a's ranges say.** The World's error estimate (A5.6, a run at half the step) follows each charge. In a gas the
estimate grows by the chaos factor at every close encounter: a deflection's error δθ becomes a place error λ δθ after
a free path λ and a new deflection error of order λ δθ/r at the next encounter of range r. For hard discs at a packing
fraction of 0.02 the factor 2λ/σ is 27.8 (λ = 13.9 σ, the mathematics below), and the estimate passes the discs'
diameter after about ten encounters each. Following 200 trajectories to answer a question about their average is the
wrong tool, as the spec's Tier 11 trigger says, and the engine's own ranges measure how wrong: the trajectories are
proven for ten collisions and the question is about millions.

**A flag for 11a's numbers.** Like charges in a box press outward far beyond N k T. For two points uniform in a square
of side L, ⟨1/r⟩ is about 2.95/L (this plan's sampling, 2 × 10⁵ seeded pairs). With the draft's charges in a box of
10 μm moving at 1 km/s, the Coulomb energy is about ½ N² k_e q² × 2.95/L = 5.28 × 10⁻¹⁷ J, 53 times the kinetic
energy, 1.00 × 10⁻¹⁸ J (a kinetic temperature of 362 K). The gas heats as it spreads onto the walls, and its pressure
is dominated by the Coulomb term. Tier 12 predicts that term exactly by the virial theorem (the physics below), so the
trigger stays usable; question Q6 asks the owner and the 11a agent to fix the box, the speeds, the charges and the
seed.

### What nature does: the register of measured data

Every figure is named with its exact source. "Verified" says what was checked while this plan was written, on
2026-10-06, by web search alone: the environment's fetches of Wikipedia, Le Moyne College's Classic Chemistry pages,
the American Physiological Society, the University of Virginia and others were blocked, and the session's shared
budget of web searches ran out before the register was complete. A figure marked unverified stays out of
`simulation/datasets/` until it is checked against the printed source (DATA.md: a number that cannot be traced to a
source is left out). Theoretical figures of the past (Newton's 979 ft/s, Einstein's 0.8 μm) are listed as predictions,
each with its source, and are set beside the data in the next table.

| Id | Figure, as the source gives it | Source | Uncertainty stated | Verified | Used by |
|---|---|---|---|---|---|
| D12.1 | The Table of the Condensation of the Air, columns A (equal spaces of the shorter leg holding the air), B (the mercury added in the longer leg, inches), C (the atmosphere's column, 29 2/16 inches), D (B + C, the pressure the air bears), E (the pressure "according to the hypothesis that supposes the pressures and expansions to be in reciprocal proportions"). Rows read: A = 48, D = 29 2/16; A = 24, D = 58 13/16; A = 12, B = 88 7/16, D = 117 9/16, E = 116 4/8 | R. Boyle, *A Defence of the Doctrine Touching the Spring and Weight of the Air* (London, 1662), the condensation table; transcribed by C. Giunta, Le Moyne College, *Classic Chemistry*, "Boyle's Law: Formulation"; discussed by J. B. West, "The original presentation of Boyle's law", *J. Appl. Physiol.* 87, 1543 (1999) | none printed | the title, the year, the columns' headings and the three rows, from search summaries of the transcription; the other twenty-two rows are **unread** | the trigger; BOYLES_J_TUBE |
| D12.2 | The Table of the Rarefaction of the Air | Boyle (1662), the second table; an image held by the Wellcome Collection, "Boyle's Law: table showing the rarefaction of the air" | none | the table's existence; its rows **unread** | BOYLES_J_TUBE, once read |
| D12.3 | Air at the melting point of ice, 100 volumes; heated to the boiling point of water, 137.50; the same expansion for oxygen, nitrogen and hydrogen | J. L. Gay-Lussac, "Recherches sur la dilatation des gaz et des vapeurs", *Annales de chimie* 43, 137–175 (1802) | none | the figure, the gases, the title, volume and pages, from search summaries of Giunta's transcription and a citing course note | GAY_LUSSACS_FLASK |
| D12.4 | Air's coefficient of expansion 0.003665 per degree, the mean of 50 measurements by four procedures; no two gases expand alike | H. V. Regnault, *Annales de chimie et de physique* (1841 and 1842), preceded by a note to the Académie, December 1841 | to read | the figure, the count and the conclusion, from a search summary of a history of Regnault's work ("Regnault, the patient physicist", *Science in the net*); the volumes, pages and the coefficients of other gases **unverified** | GAY_LUSSACS_FLASK |
| D12.5 | Water agitated by a paddle wheel: raising a pound of water one degree Fahrenheit takes the vis viva of 890 pounds fallen one foot | J. P. Joule, letter "On the existence of an equivalent relation between heat and the ordinary forms of mechanical power", *Phil. Mag.* (3) 27, 205 (1845); read to the British Association, Cambridge, June 1845 | none | the figure, the method, the venue and the citation, from search summaries | JOULES_PADDLE_WHEEL |
| D12.6 | 772.692 foot-pounds for the friction of water (40 experiments); 50 experiments on mercury and 20 on cast iron (776.045 with the heavy driving weights, 774.93 with the small); the summary, 772.69 lb falling one foot raises one pound of water, weighed in vacuo, one degree Fahrenheit between 50° and 60° | J. P. Joule, "On the mechanical equivalent of heat", *Phil. Trans. R. Soc. Lond.* 140, 61–82 (1850), received 6 June 1849 | to read | the figures, the counts of experiments and the citation, from search summaries (the paper's PMC commentary; Wikipedia's "Work (thermodynamics)", which converts 772.692 ft lbf/Btu to 4.159 J/cal) | JOULES_PADDLE_WHEEL |
| D12.7 | 772.55 foot-pounds at sea level in the latitude of Greenwich, water weighed in vacuo, from 60° to 61° F | Joule's repetition of 1878 (citation, *Phil. Trans.* 169, 365 (1878), from memory) | to read | the figure from a search summary; the citation **unverified** | the lesson |
| D12.8 | Air let from a copper vessel at pressure into a second, evacuated one, both in water: no change of temperature detected | J. P. Joule, "On the changes of temperature produced by the rarefaction and condensation of air", *Phil. Mag.* (3) 26, 369 (1845) (citation from memory) | the thermometer's reading, to read | the experiment and its null result, from search summaries; the citation **unverified** | JOULES_FREE_EXPANSION |
| D12.9 | Sound covers 1142 English feet in a second (Flamsteed's and Halley's figure, 9¼ half-seconds to a mile, which Derham's timings support); guns at Blackheath timed from Upminster church tower, 12.5 miles off, delays of 55 to 63 s | W. Derham, "Experimenta & observationes de soni motu", *Phil. Trans.* 26 (1708), read 18 February 1707/8 | the spread of the delays | the figure, the method, the distance and the delays, from search summaries (G. Finn's history, 1964; *Acoustics Today*, January 2009); the pages **unverified** | NEWTON_AGAINST_LAPLACE |
| D12.10 | Sound covers 340.8 m in a second at 15.9 °C, by cannon fired in turn from Villejuif and Montlhéry so that the wind cancels, on the nights of 21 and 22 June 1822 | the Bureau des Longitudes' commission: F. Arago, G. de Prony and C. Mathieu at Villejuif; J. L. Gay-Lussac, A. von Humboldt and A. Bouvard at Montlhéry; printed in F. Arago, *Œuvres complètes* 11 (a copy on archive.org) | to read | the observers, stations, nights, temperature and speed, from search summaries; the printed page **unverified** | NEWTON_AGAINST_LAPLACE |
| D12.11 | The ratio of the specific heats of mercury vapour, 1.666, from the spacing of dust figures in a tube of mercury vapour beside a tube of air | A. Kundt and E. Warburg, "Über die specifische Wärme des Quecksilbergases", *Ann. Phys. Chem.* 157, 353 (1876) (volume and page from memory) | to read | the figure and the method, from search summaries; the citation's volume **unverified** | MONATOMIC_GAMMA |
| D12.12 | Argon's ratio of specific heats about 1.66, from the speed of sound: the gas is monatomic | Lord Rayleigh and W. Ramsay, "Argon, a new constituent of the atmosphere", *Phil. Trans. A* 186, 187 (1895) (citation from memory), presented to the Royal Society in January 1895 | to read | the figure and the conclusion, from search summaries; the citation **unverified** | MONATOMIC_GAMMA |
| D12.13 | The universal gas constant R = 8.314471 ± 0.000014 J mol⁻¹ K⁻¹ (1.7 parts in 10⁶, a standard uncertainty), from the speed of sound in argon at 273.16 K measured against pressure in a spherical resonator whose volume was found by weighing the mercury that filled it | M. R. Moldover, J. P. M. Trusler, T. J. Edwards, J. B. Mehl and R. S. Davis, "Measurement of the universal gas constant R using a spherical acoustic resonator", *J. Res. Natl. Bur. Stand.* 93, 85–144 (1988) | 0.000014 J mol⁻¹ K⁻¹ | the figure, its uncertainty, the method and the citation, from NIST's pages | MONATOMIC_GAMMA |
| D12.14 | Velocity distributions of potassium and thallium atomic beams through a helical-slot velocity selector: "the agreement between the observed distribution and that deduced, on the basis of the assumptions that the distribution in the oven is Maxwellian and that the aperture is ideal, is very good"; a small excess of atoms above the maximum | R. C. Miller and P. Kusch, "Velocity distributions in potassium and thallium atomic beams", *Phys. Rev.* 99, 1314–1321 (1955) | digitised (2026-10-07): 51 points of runs 97 and 99, from a scan of the figure in arXiv:1312.0166, Figure 6, each sigma the scatter about a smooth curve with a reading error of 0.010 in V and 0.10 in intensity added (`simulation/datasets/miller_kusch.py`) | the paper itself unread; the oven temperatures (870 K and 944 K for thallium in secondary sources), the slit and rotor dimensions and the paper's error bars **unverified** and out (`docs/sources/TO_READ.md`) | MILLER_KUSCH_BEAM; MILLER_KUSCH_1955 |
| D12.15 | The velocity distribution of a caesium beam measured by its fall in the Earth's gravity | I. Estermann, O. C. Simpson and O. Stern, "The free fall of atoms and the measurement of the velocity distribution in a molecular beam of cesium atoms", *Phys. Rev.* 71, 238 (1947) | to read | the title and citation; the findings **unverified** | ATOMS_FALL_BY_THEIR_SPEED |
| D12.16 | Gamboge grains of radius 2.12 × 10⁻⁷ m and density 1.206 × 10³ kg m⁻³ in water at 15 °C: mean counts 4.00, 1.88, 0.90 and 0.48 per unit volume at heights 5, 35, 65 and 95 μm (100 : 47 : 22.5 : 12) | J. Perrin, "Mouvement brownien et réalité moléculaire", *Annales de chimie et de physique* (8) 18, 1–114 (1909), as set in the 41st International Chemistry Olympiad (Cambridge, 2009), theory problems | none in the problem; Perrin's counts give a Poisson error | the figures from the olympiad's problem, by search summary; Perrin's own page **unread**, and the series and volume number **unverified** | PERRINS_ATMOSPHERE |
| D12.17 | Avogadro's number 7.15 × 10²³ from the displacements of about 200 grains | Perrin (1909), as D12.16, via a secondary summary | to read | the figure from a search summary; Perrin's page **unread** | EINSTEINS_RELATION |
| D12.18 | A particle 0.001 mm across in water moves, along one axis, 0.8 μm in 1 s on average, and about 6 μm in a minute (a prediction) | A. Einstein, "Über die von der molekularkinetischen Theorie der Wärme geforderte Bewegung von in ruhenden Flüssigkeiten suspendierten Teilchen", *Ann. Phys.* 17, 549–560 (1905); the editors of the Collected Papers note that the viscosity used belongs to water at 9.5 °C | (a prediction) | the figures and the editors' note, from search summaries | EINSTEINS_RELATION |
| D12.19 | Specific heats (water = 1) and atomic weights (oxygen = 1) of thirteen elements, the products nearly constant: Bi 0.0288 and 13.30; Pb 0.0293 and 12.95; Au 0.0298 and 12.43; Pt 0.0314 and 11.16; Sn 0.0514 and 7.35; Ag 0.0557 and 6.75; Zn 0.0927 and 4.03; Te 0.0912 and 4.03; Cu 0.0949 and 3.957; Ni 0.1035 and 3.69; Fe 0.1100 and 3.392; Co 0.1498 and 2.46; S 0.1880 and 2.011 | A.-T. Petit and P.-L. Dulong, "Recherches sur quelques points importans de la théorie de la chaleur", *Annales de chimie et de physique* 10, 395–413 (1819) | none | every figure, from search summaries of Giunta's transcription | DULONG_AND_PETIT |
| D12.20 | Diamond's heat capacity per gram-atom, from H. F. Weber's measurements as Einstein tabulated them from Landolt and Börnstein: 0.762 cal at 222.4 K, 1.838 at 331.3 K, 2.118 at 358.5 K, 5.507 at 1258.0 K; Einstein fitted his one frequency to the point at 331.3 K (λ = 11.0 μm) | H. F. Weber, "Die specifischen Wärmen der Elemente Kohlenstoff, Bor und Silicium", *Ann. Phys. Chem.* 154, 367–423 and 553–582 (1875); A. Einstein, "Die Plancksche Theorie der Strahlung und die Theorie der spezifischen Wärme", *Ann. Phys.* 22, 180–190 (1907) | none | the four rows, the fitted point and the citations, from search summaries (the Einstein Papers Project; Weber's paper); Einstein's other rows **unread** | DULONG_AND_PETIT; Tier 14d's trigger |
| D12.21 | A chain of 32 particles with fixed ends and a quadratic term in the force, started in its lowest mode: after 157 periods of that mode all but 3% of the energy was back in it (a computation on MANIAC I) | E. Fermi, J. Pasta and S. Ulam, with M. Tsingou, "Studies of nonlinear problems. I", Los Alamos report LA-1940 (7 November 1955) | (a computation) | the chain, the date and the recurrence, from search summaries of reviews; the coefficient α = 1/4 is **unverified** | FERMI_PASTA_ULAM_TSINGOU |
| D12.22 | One colloidal particle in a modulated double-well trap: the mean heat dissipated in erasing one bit saturates at the Landauer bound, k T ln 2, for long erasure cycles | A. Bérut, A. Arakelyan, A. Petrosyan, S. Ciliberto, R. Dillenschneider and E. Lutz, "Experimental verification of Landauer's principle linking information and thermodynamics", *Nature* 483, 187–189 (2012) | to read from the paper's figure | the finding and the citation, from search summaries (PubMed) | SZILARD_ENGINE; MAXWELLS_DEMON_BY_FIAT |
| D12.23 | Indian rubber stretched quickly warms, felt on the lips; stretched rubber contracts when heated | J. Gough, "A description of a property of caoutchouc, or Indian rubber", *Memoirs of the Literary and Philosophical Society of Manchester* (2nd series) 1 (1805) (series and volume from memory) | (qualitative) | the finding and the venue, from search summaries | RUBBER_BAND_WARMS |
| D12.24 | Heat developed and absorbed when india-rubber and metals are stretched and compressed | J. P. Joule, "On some thermo-dynamic properties of solids", *Phil. Trans.* 149, 91–131 (1859) | to read | the citation and subject; the figures **unread** | RUBBER_BAND_WARMS |
| D12.25 | Electrons of 0.5 to 15 MeV: speeds by their time of flight over 8.4 m at MIT's linear accelerator, kinetic energies by calorimetry; every speed stays below c, approaching it as the energy grows | W. Bertozzi, "Speed and kinetic energy of relativistic electrons", *Am. J. Phys.* 32, 551–555 (1964) | to read | the method, the range and the conclusion, from search summaries; the speeds per energy **unread** | HOT_ELECTRON_GAS (the trigger to leave) |
| D12.26 | A mirror on a quartz fibre in air of controlled pressure: its Brownian twisting gives Boltzmann's constant | E. Kappler, *Ann. Phys.* (1931) | to read | the experiment, from search summaries; the figure (6.059 × 10²³ for Avogadro's number) and the citation **unverified** | KAPPLERS_MIRROR |
| D12.27 | The reversibility objection (1876), and Boltzmann's reply, "Bemerkungen über einige Probleme der mechanischen Wärmetheorie" (1877) | J. Loschmidt, *Sitzungsber. Akad. Wiss. Wien* 73, 128 (1876); L. Boltzmann, *Sitzungsber. Akad. Wiss. Wien* 75, 62 (1877) (volumes and pages from memory) | (no figure) | the titles and the years, from search summaries (arXiv 0809.1304; *EPJ H* 2021) | the lesson; GAS_RUN_BACKWARDS |
| D12.28 | k = 1.380649 × 10⁻²³ J K⁻¹ and N_A = 6.02214076 × 10²³ mol⁻¹, exact; R = N_A k = 8.31446261815324 J mol⁻¹ K⁻¹ | the SI, 2019 (BIPM, *The International System of Units*, 9th ed.) | definitions | (definitions, as A0.6 holds c) | every scene |
| D12.29 | Air's ratio of specific heats 1.400 and molar mass 28.9647 g mol⁻¹; water's specific heat near 15 °C, 4.1855 J g⁻¹ K⁻¹ (the 15-degree calorie); diamond's and copper's molar heat capacities at 298.15 K (the CODATA key values) | to be sourced: O. Cramer, *J. Acoust. Soc. Am.* 93, 2510 (1993) for air; IAPWS-95 for water; J. D. Cox, D. D. Wagman and V. A. Medvedev, *CODATA Key Values for Thermodynamics* (1989) for the solids | to read | **unverified**: recalled values, used in this plan's arithmetic only and marked so | the lesson's comparisons |

No experiment with a stated uncertainty was found for Boyle's, Gay-Lussac's or Dulong and Petit's tables. Question Q2
asks the owner how to treat them.

### What each model predicts beside the data

Tier 11a's mechanics predicts trajectories and no reading of them, so it has no column: each row is a question it
cannot answer. The older theories are the caloric theory (heat a conserved fluid) and Newton's isothermal air (Boyle's law as the air's
spring). Tier 12's column is kinetic theory, computed from the formulas of this plan with the constants of D12.28.

| What is observed | Caloric, or Newton | Tier 12, kinetic theory | Measured | Separation |
|---|---|---|---|---|
| Boyle's air halved, 48 to 24 spaces: D/C | (Boyle's hypothesis is the same law) | 2, at fixed temperature, for a dilute gas | 58 13/16 / 29 2/16 = 2.01931 (D12.1) | +0.97% |
| Boyle's air quartered, 48 to 12 spaces: D/C | | 4 | 117 9/16 / 29 2/16 = 4.03648 (D12.1) | +0.91% |
| Air heated from melting ice to boiling water at fixed pressure: volume ratio | | 373.15/273.15 = 1.36610 | 1.3750 (Gay-Lussac, D12.3); 1.3665 (Regnault, D12.4) | +0.65%; +0.03% |
| The zero of temperature, extrapolated | | −273.15 °C | −266.67 °C (Gay-Lussac's 1/0.375); −272.85 °C (Regnault's 1/0.003665) | |
| Water stirred by a falling weight | no warming: stirring creates no caloric | warms by the work done, W/(m c) | 890 ft lb per lb °F (1845, D12.5) is 4.788 J g⁻¹ K⁻¹; 772.692 (1850, D12.6) is 4.1573 J g⁻¹ K⁻¹ in foot-pounds of standard gravity | beside 4.1855 (D12.29, unverified): +14.4%; −0.67% |
| The speed of sound in air | Newton: √(P/ρ), 979 ft/s = 298.4 m/s (his figure, D12.9's companion); for dry air at 15.9 °C, √(R T/M) = 288.05 m/s | Laplace: √(γ P/ρ), with γ = 1.400 for a molecule of five quadratic terms, 340.83 m/s at 15.9 °C | 1142 ft/s = 348.1 m/s (Derham, D12.9, temperature unrecorded); 340.8 m/s at 15.9 °C (Paris, D12.10) | Paris against Newton +18.3%; against Laplace −0.008% |
| γ of a monatomic gas | Newton: 1 | 5/3 for three quadratic terms | 1.666 (mercury vapour, D12.11); about 1.66 (argon, D12.12); 5/3 × R_Moldover/R = 1.6666683 ± 0.0000028 (D12.13 read with today's exact R) | Moldover: 0.6σ |
| Molar heat capacity of a solid | | 3R = 24.943 J mol⁻¹ K⁻¹ | Dulong and Petit's thirteen: 23.46 (Pt) to 25.64 (Bi), mean 25.00, with their own atomic weights and water's specific heat as 4.184 J g⁻¹ K⁻¹ (D12.19) | within 6% each |
| Diamond's molar heat capacity | | 3R at every temperature | 3.19 J mol⁻¹ K⁻¹ at 222.4 K; 7.69 at 331.3 K; 23.04 at 1258.0 K (D12.20) | 12.8%, 30.8% and 92.4% of 3R: the model fails |
| Speeds in a thallium beam at 870 K (temperature unverified) | | flux through a pinhole ∝ v³ e^(−mv²/2kT): peak 325.9 m/s; through a helical selector ∝ v⁴ e^(−mv²/2kT): peak 376.3 m/s | "very good" agreement, a small excess above the peak (D12.14) | to read |
| Perrin's grains: the fall of their number per 30 μm of height | | e^(−m* g Δh/kT) = 0.5429, a scale height of 49.11 μm, with the olympiad's radius and density | counts 100 : 47 : 22.5 : 12, a fitted scale height of 42.27 μm (D12.16) | the counts imply N_A = 7.00 × 10²³ against 6.02214076 × 10²³ |
| A 1 μm grain's displacement in 1 s | | √(2 D t), D = kT/(6π η a): 0.79 μm with Einstein's viscosity, 1.35 mPa s at 290.15 K | Einstein's 0.8 μm (D12.18, a prediction); Perrin's N = 7.15 × 10²³ (D12.17) | |
| Erasing one bit | | at least k T ln 2 = 2.871 × 10⁻²¹ J at 300 K | saturates at k T ln 2 (D12.22) | to read |
| Electrons at 10⁹ K | | 5.16% faster than c in two dimensions, 11.5% in three (the trigger to leave) | none faster than c at 15 MeV (D12.25), where ½ m v² = K would give 7.66 c | the model fails |

The two Boyle rows run about 1% above his own hypothesis from the first compression on. A constant offset of the
first space does not explain both rows (it would have to be −0.45 space for one and −0.14 for the other); the lesson
reads Boyle's text for the cause (the warmth of the hands, the tube's bore, the first reading) and claims none. Gay-
Lussac's 1.3750 is 0.65% high, and his zero of temperature 6.5 K warm; Regnault's fifty measurements close the gap to
0.03%, where real air's own attraction begins to matter (the second virial coefficient, D12.29, unverified). Joule's
1845 figure is 14% high and his 1850 figure 0.67% low; the caloric theory predicts no warming at all. Newton's sound
is 18% slow, and the Paris figure agrees with Laplace's within the last digit printed. Dulong and Petit's products
agree with 3R within 6%; with today's atomic masses tellurium and cobalt give 48.69 and 36.94 J mol⁻¹ K⁻¹, because the
atomic weights printed for those two (4.03 and 2.46 on oxygen = 1) are a half and two thirds of today's, which the
lesson notes as the authors' fit to their own law. Diamond fails by a factor of 7.8 at 222.4 K: equipartition's limit,
and the quantum line's trigger.

### How the figures enter

A dataset `simulation/datasets/thermal.py`, `THERMAL`, holds each verified figure as `measured(label, value,
uncertainty, dimension, source)` with its `Source` (citation, table or page, URL), copied as the source prints it.
Boyle's fractions enter as printed text ("117 9/16") and are converted in code; the comparison uses the ratio D/C,
which is dimensionless, so the inch of mercury, the mercury's density and the local gravity cancel. Dulong and
Petit's specific heats are ratios to water's and their atomic weights ratios to oxygen's; the conversion to J mol⁻¹
K⁻¹ is code with each factor named (water's specific heat, oxygen = 16). Joule's foot-pounds convert at standard
gravity unless the paper names another; the conversion's gravity is stated beside the result. A figure whose source
prints no uncertainty enters through `quoted()`, half a unit of its last digit (DATA.md): ±1/32 inch for Boyle's
columns, ±0.005 for Gay-Lussac's 137.50, ±0.00005 for Dulong and Petit's specific heats. By that rule, carried through D = B + C
and E = 48 C/A, Boyle's two compressed rows "disagree" with his own hypothesis at 7.4σ and 8.0σ, and Gay-Lussac's
137.50 with the ideal gas's 136.61 at 178σ: the rule claims a precision the experiments did not have, and question Q2 asks the owner whether to keep
it. Historical predictions (Newton's 979 ft/s, Einstein's 0.8 μm) enter as `Source`d theoretical figures, set beside
the data with no σ of their own.

## The physics, and why each law must be so

**Pressure is momentum delivered.** A disc of mass m whose velocity's component toward a wall is v_x > 0 bounces off
it elastically: v ↦ v − 2(v·n̂) n̂, so the wall receives 2 m v_x, at the instant of contact and at no other time. In a
box of sides L_x and L_y the disc returns to the same wall every 2 L_x/v_x, so its mean push is m v_x²/L_x, and the
push per unit length of wall is m v_x²/(L_x L_y). Summed over N discs in the area A = L_x L_y, P = (N/A) m ⟨v_x²⟩. In
two dimensions P is a force per length (N m⁻¹); in three it is a force per area. The derivation assumes the discs
take no room and do not meet; collisions between discs exchange momentum along the line of centres and leave the sum
of m v_x² over a long time unchanged, so it holds for any dilute gas. The wall feels the gas as a stream of impulses,
893 a nanosecond on one 42.6 nm wall of the 400-disc box below, and the pressure is their mean
(PRESSURE_IS_A_HAIL_OF_KICKS).

**Temperature is the energy each degree of freedom shares.** Two kinds of disc, masses m₁ and m₂, meet along a
random line of centres n̂. Tier 4's elastic formula gives v₁′ = v₁ − (2 m₂/(m₁ + m₂)) ((v₁ − v₂)·n̂) n̂. Averaging the
change of ½ m₁ v₁² over directions n̂ uniform in d dimensions (⟨n̂ n̂ᵀ⟩ = 𝟙/d) and over independent, isotropic
velocities gives

  ⟨ΔE₁⟩ = (4 m₁ m₂/((m₁ + m₂)² d)) (⟨E₂⟩ − ⟨E₁⟩),

which is zero only when the two mean kinetic energies are equal, whatever the masses. This is Maxwell's argument of
1860 in its plainest form; the collision rate's weighting by the closing speed changes the rate of approach and leaves
the fixed point where it is (the Boltzmann equation's equilibrium, below). The shared number, per quadratic term of
the energy, is defined as ½ k T: a disc in a plane has two, so ⟨½ m v²⟩ = k T (EQUIPARTITION_HEAVY_AND_LIGHT: masses
ten times apart end with speeds √10 = 3.162 times apart). With P = (N/A) m ⟨v_x²⟩ and m ⟨v_x²⟩ = k T, the ideal gas law
P A = N k T follows from mechanics and the definition of T. The kelvin is the unit that makes k a fixed number
(1.380649 × 10⁻²³ J K⁻¹ exactly, D12.28).

**Why the pressure of a real gas departs from N k T (the virial theorem).** For a bounded motion the time average of
the kinetic energy K obeys 2⟨K⟩ = −⟨Σ_i x_i · F_i⟩ (Clausius, 1870). Split the forces into the walls' and the
discs' own. A wall at pressure P pushes inward on a stretch dl with −P n̂ dl, and ∮ x · n̂ dl = d A by the divergence
theorem, so the walls contribute d P A. The pairs contribute Σ_(i<j) r_ij · F_ij. With 2⟨K⟩ = d N k T:

  P A = N k T + (1/d) ⟨Σ_(i<j) r_ij · F_ij⟩.

For hard discs the pair forces are impulses J_ij along r_ij at contact, |r_ij| = σ, so the sum is σ Σ |J_ij| per unit
time: a gas of discs that take room presses harder than N k T. For 11a's charges, r · F = k_e q²/r = U_ij, so
P A = N k T + ½ ⟨U⟩ in two dimensions: the trigger's gas has a predicted pressure, read from its own mean Coulomb
energy. For a rectangle the identity needs no assumption that the pressure is the same on every wall: x · n̂ is constant
along each wall, and the walls' term is A (P_x + P_y), the mean of the two pairs of walls (the mathematics below).

**Why Maxwell–Boltzmann (two routes).**

- *Maxwell's symmetry* (1860): in equilibrium the distribution of v_x does not depend on v_y (independence), and the
  distribution of velocities does not depend on direction (isotropy). Then f(v_x) f(v_y) = φ(v_x² + v_y²), and the
  one solution that is a probability density is a Gaussian in each component: the speed's density in two dimensions
  is f(v) = (m v/kT) e^(−mv²/2kT), in three (4π v²)(m/2πkT)^(3/2) e^(−mv²/2kT).
- *The shell of fixed energy.* A gas of N hard discs in a box keeps its total kinetic energy E exactly and nothing
  else (the walls take momentum). If every state of that energy is equally likely (the assumption of equal a-priori
  probability, A12.9), the 2N velocity components lie uniformly on a sphere of radius √(2E/m), and one disc's
  velocity has the density ∝ (1 − m v²/2E)^(N−2), exactly. With E = N k T, (1 − x/N)^(N−2) → e^(−x) as N → ∞,
  x = m v²/2kT: Maxwell–Boltzmann is the large-N limit of a law the engine can test exactly. At N = 400 the two differ
  by +0.13% at x = 1, −0.25% at x = 4 and −1.8% at x = 6, which a long run resolves (THE_SHELL_BEATS_MAXWELL).
- *Boltzmann's route*: of all distributions with a given energy, the Maxwellian has the most arrangements; it
  maximizes ln W (Susskind, Lecture 3).

**Why entropy is a logarithm.** Two independent systems have W₁ W₂ arrangements together. A measure of disorder that
adds for independent systems must turn products into sums, and the logarithm is the continuous function that does:
S = k ln W (Boltzmann's 1877 counting, written so by Planck). W depends on what the observer can tell apart, a grid of
cells for positions: a coarse-grained entropy. The fine-grained count in phase space does not change at all, since
Hamiltonian flow keeps phase-space volume (Liouville, Tier 10's LIOUVILLE_BLOB; Susskind, Lecture 1, "conservation of
information"). The second law is a statement about the coarse count.

**The second law is counting.** Of all arrangements of 100 discs in a box, a fraction 2⁻¹⁰⁰ = 7.89 × 10⁻³¹ has every
disc in the left half, and 16⁻¹⁰⁰ = 10^(−120.4) has every disc in one cell of a 4 × 4 grid. Started in one cell,
ln W = 0; spread as evenly as whole numbers allow it is ln(100!/((6!)¹² (7!)⁴)) = 250.69, against ln 16¹⁰⁰ =
277.26 for all the arrangements together. A gas started in a corner spreads because almost every arrangement is spread, and it stays spread because the
fraction that returns is too small to wait for (POINCARE_RECURRENCE).

**Reversible laws, an irreversible gas (Loschmidt 1876, Boltzmann 1877).** Reverse every velocity, and the laws run
the motion back: each elastic collision, run with reversed velocities, undoes itself. Loschmidt concluded that no
mechanical argument can give a one-way law. Boltzmann's answer: the reversed state exists, and it is one of a
vanishing fraction of states; the arrow lies in the special starting state. The engine adds a measurable fact. Any
error δ in a disc's direction becomes λ δ in its place after a free path λ, and a deflection error of about λ δ/(σ/2)
after the next collision: a factor 2λ/σ per collision, 27.8 at the packing fraction 0.02 (Krylov's estimate, 1944;
Sinai's proof that hard-disc billiards are chaotic, 1970). Rounding at 10⁻¹⁶ of the box's size reaches a disc's
diameter after ln(σ/δ₀)/ln(2λ/σ) = 9.6 collisions per disc. The run out and the run back both add rounding, so a
reversal after n collisions per disc returns while the ranges decide every event of both runs, about 2n below 9.6:
reversed after 3, the computed gas comes back to its corner, and the engine's ranges prove it; reversed after 30, it
does not, and the ranges say so before the reversal runs (GAS_RUN_BACKWARDS). With exact arithmetic the reversal returns whenever it is made (EXACT_REVERSAL).

**Heat is energy (Joule).** Stirring water with a paddle driven by a falling weight warms it, by the weight's loss of
potential energy, at a fixed rate: the caloric theory, in which heat is a conserved fluid, predicts no warming at
all. In the engine a paddle on a path (Tier 8's driven body) does work on each disc it hits, J · u, the impulse times
the paddle's velocity at the point of contact, and the gas's energy rises by the sum of those works, exactly, since
each collision keeps energy in the paddle's frame. The temperature rises by W/(N k) in two dimensions, since each disc
holds k T. The mechanical equivalent of heat is a conversion between the calorie and the joule, and the engine, in SI,
has no calorie: the physical content is that work done on a gas becomes its molecules' kinetic energy, and Joule's
1850 figure is a measurement of water's specific heat in mechanical units (JOULES_PADDLE_WHEEL).

**Adiabatic compression, from a moving wall.** A wall moving inward at u reflects a disc with v_x ↦ −v_x − 2u (the
reflection in the wall's frame). The disc gains 2 m u (v_x + u); summed over the hits in a time dt and to first order in
u, the gas gains −P dA, the work the wall does. With E = (d/2) N k T, (d/2) N k dT = −(N k T/A) dA, so T A^(2/d) is
constant: T A constant in two dimensions, T V^(2/3) in three. Then P A^γ is constant with γ = 1 + 2/d: 2 for discs,
5/3 for points in space. Each quadratic term of the energy adds to the heat capacity: a molecule with f terms has
C_V = (f/2) k and γ = 1 + 2/f. A rigid diatomic molecule in space has three translations and two rotations, f = 5,
γ = 7/5 = 1.400, Laplace's air. Its vibration would add two more terms (f = 7, γ = 9/7), and air's measured 1.40
says the vibration takes no share at room temperature: equipartition fails, the first sign of the quantum (Maxwell
named it the greatest difficulty of the kinetic theory; the lesson quotes him once the text is traced).

**Equipartition in a solid (Dulong and Petit).** An atom bound in a crystal near its minimum feels a force
proportional to its displacement (Tier 9's Hooke's law as the first term of any smooth potential): three quadratic
kinetic terms and three quadratic potential terms in space, each with ½ k T, so the energy per atom is 3 k T and the
molar heat capacity 3R = 24.943 J mol⁻¹ K⁻¹. For a harmonic crystal the result is exact classically, whatever the
coupling: by the virial theorem each normal mode holds as much potential energy as kinetic, so E = 2⟨K⟩ = d N k T and
C = d N k. In a plane, 2R per mole. Dulong and Petit's elements agree within 6% (D12.19); diamond at 222.4 K holds
12.8% of it (D12.20). The classical law holds where k T is large beside the vibration's quantum h ν (Einstein's
fitted θ = 1317 K for diamond, from Weber's point at 331.3 K): Tier 14d's subject (`docs/plans/beyond_tier_13.md`).

**Boltzmann's factor in a field (Perrin's atmosphere).** In the Earth's pull a column of gas in equilibrium has a
pressure gradient dP/dh = −n m g that holds each layer up, and with P = n k T at one temperature, n(h) = n(0)
e^(−m g h/kT): the density falls by e every k T/(m g). For molecules of 250 000 u at 300 K in the ground's pull,
9.82022 m s⁻², that is 1.0160 m (ATMOSPHERE_IN_A_BOX). For Perrin's grains in water the weight is reduced by
buoyancy, m* = (4/3)π a³ (ρ − ρ_water): with the olympiad's radius and density, m* = 8.258 × 10⁻¹⁸ kg and the
scale height 49.11 μm at 15 °C. Perrin's counts fall faster, 42.27 μm, which is how he found N_A = 7.0 × 10²³ with the
gas constant then known (PERRINS_ATMOSPHERE). The engine's planet pull varies by 2h/R over a height h, 1.26 × 10⁻⁶
over 4 m, declared as at A5.28.

**Brownian motion: the fluctuation and the drag are one (Einstein 1905).** A grain among molecules is pushed at
random, and dragged when it moves. In equilibrium the drag coefficient ζ (force per speed) and the diffusion constant
D (⟨Δx²⟩ = 2 D t along each axis) are tied by D ζ = k T, whatever the mechanism: in a field the drift −ζ⁻¹ ∇U and the
diffusion must balance to give Boltzmann's factor e^(−U/kT), and that balance is the relation. With Stokes's drag
6π η a for a sphere in a liquid, D = k T/(6π η a), the formula Perrin used to count molecules. The engine tests the
relation itself, measuring D from a heavy disc's wandering and ζ from the mean force on the same disc driven at a
steady slow speed, two independent runs (EINSTEINS_RELATION). A rigour note: in two dimensions a tracer's velocity
correlation decays as 1/t (Alder and Wainwright, 1970), so ⟨Δx²⟩ grows as t ln t at long times and D is defined only
over a stated window; in three dimensions the decay is t^(−3/2) and D exists. The preset states its window.

**Maxwell's demon, tried and failing.** A being that opens a door for fast discs going right and slow ones going left
heats one side and cools the other with no work: the second law broken. A door that opens itself (Smoluchowski's
trapdoor, 1912, citation to verify) is a body in the gas, and it holds k T in each of its own degrees of freedom: it
jiggles open and shut at random and lets discs through both ways, so no difference grows (SMOLUCHOWSKIS_TRAPDOOR). A
demon that measures pays at the end: Szilard (1929) made one disc in a box an engine that gives k T ln 2 per cycle
from one bit of knowledge, and Landauer (1961) showed that erasing the bit costs at least k T ln 2, measured by Bérut
and colleagues in 2012 (D12.22; SZILARD_ENGINE).

**A chain that does not forget.** Equipartition needs motion that mixes. Fermi, Pasta, Ulam and Tsingou put a chain's
energy in its lowest mode and expected it to spread over all modes; with a weak nonlinearity it spread to a few and
came back, all but 3% of it after 157 periods (D12.21; FERMI_PASTA_ULAM_TSINGOU). Molecular chaos is an assumption,
and this chain is where it fails.

**Rubber is an entropic spring.** A chain of N free links pulled to an end-to-end length x has fewer arrangements than
a slack one: for a Gaussian chain W ∝ e^(−d x²/(2 N ⟨ℓ²⟩)), so the free energy −k T ln W gives a tension f = d k T
x/(N ⟨ℓ²⟩), proportional to the temperature. Stretched quickly, the work goes into the beads' motion and the chain
warms (Gough 1805, Joule 1859); held under a load and heated, it contracts (RUBBER_BAND_WARMS).

**What breaks without each law.** No collisions between discs: each keeps its speed forever, the histogram never
becomes Maxwell's (a gas of points that pass through each other, a "what if"). No energy equipartition: the heavy
discs of EQUIPARTITION_HEAVY_AND_LIGHT keep whatever they started with. A demon by fiat: the second law falls
(MAXWELLS_DEMON_BY_FIAT, flagged in every reading). Exact arithmetic: the arrow of a reversed run disappears
(EXACT_REVERSAL). A rigid rod in place of a gas column: a push arrives at once (ROD_AGAINST_GAS_COLUMN).

## Finite propagation: pressure and sound from molecules

The owner's thread: every idealization is named with its limit, and a rigid body is the idealization of an infinite
speed of sound. Tier 12 is where the engine first carries a mechanical force through matter at a finite speed, made
by the molecules themselves, with nothing added to the laws.

**A force that arrives with each collision.** The wall feels nothing between hits. A gauge, a stretch ℓ of wall, is
hit at the rate R = n ℓ √(kT/(2πm)) in two dimensions (the flux of a Maxwellian across a line), and each hit delivers
J = 2 m v_n, with v_n drawn from the flux-weighted density ∝ v_n e^(−m v_n²/2kT): ⟨v_n⟩ = √(πkT/2m) and
⟨v_n²⟩ = 2kT/m, so ⟨J²⟩/⟨J⟩² = 4/π. For a stream of independent hits the pressure read over a window τ has a
relative standard deviation √(4/(π R τ)). In the 400-disc box of argon-like discs at 273.15 K (packing fraction 0.02,
side 42.6 nm, P = n k T = 8.307 × 10⁻⁴ N m⁻¹ for the ideal gas, 8.650 × 10⁻⁴ N m⁻¹ with the hard discs' Z = 1.0413),
one wall is hit 893 times a nanosecond: the pressure over 10 ps scatters by 38%, over 100 ps by 12%, over 1 ns by
3.8%. In a closed box the same discs return, the hits are correlated, and the engine measures the scatter by block
averages; the formula is its check (PRESSURE_IS_A_HAIL_OF_KICKS).

**A push travels with the molecules.** A piston moved inward at u for a moment sends the discs it hits back with 2u
more speed. They carry the extra momentum into the gas and share it at their collisions; the far wall's pressure does
not change until the disturbance reaches it. Collisions keep the gas near local equilibrium, so its density, velocity
and temperature obey the continuum laws of mass, momentum and energy, and their small disturbances obey the wave
equation with c² = (∂P/∂ρ) at constant entropy. For the ideal gas of discs, P ρ^(−γ) is constant along an adiabat with
γ = 2, so c² = γ P/ρ = 2 k T/m: sound travels at the discs' root-mean-square speed, √(2kT/m) = 337.20 m s⁻¹ for argon-
like discs at 273.15 K. In space, c = √(5kT/3m) = 0.745 v_rms = 0.81 ⟨v⟩, 307.82 m s⁻¹ for argon at 273.15 K, the gas of
Moldover's resonator (D12.13). Sound moves at about the speed of the molecules because the molecules are what carries
it. The fastest molecules of the Maxwellian tail run ahead of the main front, a precursor exponentially small in the
tail's weight, visible in an ensemble's space-time view.

**Hard discs at a finite density.** The entropy of a hard-disc gas is S/N = k ln T − k ln n − f(η) + constant, the
packing term f a function of η alone and the heat capacity k per disc, since the discs hold no potential energy. Along
an adiabat dT/T = Z dn/n with Z = P/(n k T), so

  c² = (kT/m) [d(ηZ)/dη + Z²],

which is 2kT/m for Z = 1. With Henderson's Z at η = 0.02 the bracket is 1.08389 + 1.08427 and c = 351.09 m s⁻¹, 4.1%
above the ideal 337.20; at η = 0.3, c = 680.2 m s⁻¹. The sound preset uses the hard-disc value as its prediction, the
ideal one as its limit.

**Newton against Laplace, inside the engine.** Newton took Boyle's law as the air's spring: at fixed temperature the
stiffness is P, and c = √(P/ρ). A compression slow beside the time heat needs to cross the gas to the walls is
isothermal: Boyle's tube, minutes per reading. A sound wave alternates compression and rarefaction in a time Λ/c for
a wavelength Λ, while heat crosses half a wavelength by diffusion in a time of order Λ²/χ, with the diffusivity χ of
order the mean free path times c. The ratio is of order Λ/λ, huge for any audible sound, so sound is adiabatic and the
stiffness is γ P. Newton's speed is slow by √γ: by √2 in the engine's discs (238.43 m s⁻¹ against 337.20 for the ideal
gas; 248.23 against 351.09 with the hard discs' Z), by √1.4 = 1.18 in air (D12.9, D12.10). The engine settles the
question with its own molecules: a pulse crosses a 400 nm channel in 1.139 ns, where Newton's speed would need
1.611 ns (NEWTON_AGAINST_LAPLACE).

**The gas is Tier 9's chain with molecules for springs.** Tier 9's chain of masses m at spacing a joined by springs k
carries waves at v = a √(k/m): the stiffness times the spacing over the mass per length, square-rooted. A gas has an
adiabatic stiffness γ P (a bulk modulus, in N m⁻¹ in a plane) and a mass per area ρ = n m, and c = √(γ P/ρ) is the
same formula. A row of pistons of mass M separated by cells of gas of length a and width L_y is a chain whose springs
are the cells, k = γ P L_y/a; for long waves each cell's own mass adds to its piston's, so v² = a γ P L_y/(M + N_cell m).
With cells 40 nm by 20 nm at the packing fraction 0.02 (176 discs each), v = 130.5 m s⁻¹ for M = 1000 m_Ar,
269.3 m s⁻¹ for M = 100 m_Ar, and 337.2 m s⁻¹ as M → 0, the gas's own speed of sound (GAS_SPRINGS_IN_A_CHAIN).

**A rigid body is the limit c → ∞.** Tier 6's rigid rod, pushed at one end, moves its far end at the same instant: the
rigid body is a solid with an infinite speed of sound. The gas column beside it carries the same push in 1.139 ns
over 400 nm (ROD_AGAINST_GAS_COLUMN). The spec's A5, forces acting at once, is relaxed here for the forces a gas
transmits, by the molecules and no new law; the rigid bodies, joints and contacts of Tiers 6 to 8 keep it, and the
Laws table's row of idealizations names it whenever a scene holds one.

## The mathematics

**The kelvin** (a re-opening of Tier 0). `Dimension` gains a fifth exponent, temperature, beside length, time, mass
and 11a's current: the kelvin, K. Boltzmann's constant k = 1.380649 × 10⁻²³ J K⁻¹ is exact (SI 2019), so k T is an
energy with no range of its own beyond T's. Heat capacity and entropy are in J K⁻¹, and a temperature in kelvins has a
range like every other quantity (decision D14).

**When two discs meet.** Discs of radii r₁ and r₂, σ = r₁ + r₂, at separation Δx = x₂ − x₁ with relative velocity
Δv = v₂ − v₁, touch when |Δx + Δv t| = σ. With b = Δx · Δv and the discriminant D = b² − |Δv|² (|Δx|² − σ²), they meet
when b < 0 and D > 0, at

  t = (|Δx|² − σ²)/(−b + √D),

the earlier root of the quadratic written in the form that adds two positive numbers in its denominator: the textbook
form (−b − √D)/|Δv|² subtracts nearly equal numbers when the discs are close to touching (|Δx| near σ, so √D near
−b), the case that follows every collision with a third disc, and loses digits there. With ranges, the meeting
is decided when b's range lies below zero and D's above it, decided missed when b's range lies at or above zero or D's
at or below it, and undecided otherwise (A12.4). The time's range is the arithmetic of the ranges.

**Walls, pistons and tethers.**

- A static wall at distance s along its normal: t = (s − r)/(v · n̂) for v · n̂ > 0, linear.
- A wall on a path at velocity u (Tier 8's `Steady`): t = (s − r)/((v − u) · n̂), linear; the reflection v′ = v − 2((v
  − u) · n̂) n̂, whose energy change, 2 m (u · n̂)((v − u) · n̂), is the wall's work on the disc.
- A free piston of mass M under its weight M g and the gas's kicks: the relative motion is a quadratic in t; the
  outcome is Tier 4's elastic exchange along the piston's axis.
- In a uniform field every disc falls alike, so two discs' relative motion is linear and their meeting time is the
  quadratic above; a disc and the floor meet at a quadratic's root.
- Two beads on a tether of length ℓ reach its end when |Δx + Δv t| = ℓ, at the later root
  t = (−b + √(b² − |Δv|² (|Δx|² − ℓ²)))/|Δv|², real whenever |Δx| < ℓ; the outcome is an elastic exchange along the
  tether, inward.

**An event no formula inverts.** A disc meets a segment turning at ω about a hinge h (a paddle, a flap) when the
distance from its centre to the segment's line, (x₀ + v t − h) · n̂(θ₀ + ω t) with n̂(θ) = (−sin θ, cos θ), equals its
radius plus the segment's half-width, or when it meets the segment's tip, which moves on a circle. A disc tethered by
Tier 9's spring moves on x(t) = x_c + A cos ω t + B sin ω t between hits. Neither equation has a closed-form root. The
engine finds the earliest root on [0, t_max] by interval bisection with ranges: f evaluated on an interval with Tier
1's proven sines and cosines gives a range; an interval whose range excludes zero holds no root and is dropped; the
earliest surviving interval is narrowed until f changes sign at its ends and the range of f′ excludes zero, which
proves exactly one root inside (the interval Newton test). The root's range is that interval: proven (A12.13).

**The outcome of each event.**

- Two discs: Tier 4's `collisions.elastic`, v₁′ = v₁ − (2 m₂/(m₁ + m₂)) ((v₁ − v₂) · n̂) n̂ with n̂ = (1/σ)(x₂ − x₁) at
  contact, unchanged. Energy and momentum are kept within the rounding of the formula, proven per collision.
- A thermal wall at temperature T_w re-emits the disc with a normal speed drawn from the flux-weighted density,
  v_n = √(−(2 k T_w/m) ln(1 − U₁)) (the exact inverse of its cumulative distribution 1 − e^(−m v_n²/2kT_w)), and each
  tangential component from Box and Muller's exact transform, √(k T_w/m) √(−2 ln U₂) cos(2π U₃), with U₁, U₂, U₃
  uniform numbers from the simulation's seeded stream (A12.17, A12.18). The energy it brings or takes is heat.

**Neighbours and the queue.** A grid of square cells at least as wide as the largest σ: a disc meets only discs in
its own cell and the eight around it (twenty-six in space), and its crossing of a cell's edge is an event, a linear
root. The events wait in a binary heap written in the engine, since the engine imports `math` alone (overview, P11).
Each event carries the collision counts its discs had when it was predicted; an event whose discs have collided since
is stale and is dropped when it surfaces (B. J. Alder and T. E. Wainwright's bookkeeping, 1959). Each disc stores
(x, v, t₀) and is moved to a time t only when needed, x + (t − t₀) v: exact flight, its range carried.

**Temperature, pressure and their errors.**

- A hard-disc gas holds all its energy as kinetic energy E, so T = 2E/(d N k), with E's range the starting energy's
  widened by each collision's rounding bound: proven.
- A gas with potential energy (11a's charges, a crystal): T is the time average of 2K/(d N k), a statistic.
- A wall's pressure over a run of length τ: P̂ = Σ |J|/(τ ℓ). Its standard error comes from block averages: the run is
  cut into n_b blocks, the block means' standard deviation is divided by √n_b, and the block length is doubled until
  the estimate stops growing, the plateau marking blocks longer than the correlation time (H. Flyvbjerg and H. G.
  Petersen, *J. Chem. Phys.* 91, 461 (1989)).
- The virial pressure of hard discs: P̂_vir A = N k T + (1/(d τ)) Σ σ |J| over the discs' collisions in the run. For 11a's
  charges, P̂_vir A = N k T + ½ ⟨U⟩ in a plane. For a rectangle centred on the origin, x · n̂ is constant along each wall
  (half the box's width or height), so the walls' term is exactly A (P_x + P_y): the virial gives the mean of the two
  pairs of walls with no assumption that the pressure is the same on every wall.

**Distributions and the χ² test.** The speeds of every disc at snapshots spaced by more than the correlation time are
binned; the expected count of a bin is the sample size times the reference's integral over it, each in closed form:

- Maxwell–Boltzmann in a plane: P(v_a < v < v_b) = e^(−x_a) − e^(−x_b), x = m v²/2kT;
- the shell of fixed energy in a plane: (1 − x_a/N)^(N−1) − (1 − x_b/N)^(N−1);
- Maxwell–Boltzmann in space: erf(√x) − 2√(x/π) e^(−x), with erf from its alternating series, whose remainder past
  the point where the terms start to fall is below the first term omitted: proven;
- the flux through a pinhole (effusion): ∝ v² e^(−x) in a plane, v³ e^(−x) in space, and v⁴ e^(−x) behind a helical
  selector, whose window widens in proportion to v; peaks at √(2kT/m), √(3kT/m) and 2√(kT/m).

χ² = Σ (O_i − E_i)²/E_i over bins holding at least five expected counts. The temperature is the gas's conserved energy
and is fitted to nothing, so the degrees of freedom are the bins less one; the plan takes an odd number of bins
(21, for 20 degrees of freedom), because for an even number 2m the tail has the closed form
Q(χ²) = e^(−χ²/2) Σ_(j<m) (χ²/2)^j/j!, a finite sum with ranges: proven. The verdict uses A0.40's thresholds as tail
probabilities: at least 2.70 × 10⁻³ (3σ, two-sided) agrees, below 5.73 × 10⁻⁷ (5σ) disagrees, in tension between
(A12.7). At 20 degrees of freedom, χ² ≤ 42.08 agrees and χ² ≥ 66.93 disagrees, found by bisection on the closed form.
The test counts the discs of one snapshot as independent draws; the fixed total energy ties them by a correlation of
order 1/N, declared.

**Boltzmann's H.** H = Σ_i f_i ln(f_i/g_i) Δv over the histogram's bins, f the measured density and g the shell's: a
relative entropy, at least zero, and zero only for f = g. Boltzmann's theorem says H falls; in a run it falls with
fluctuations of order the histogram's noise, and in the exact reversal it climbs back to its start (EXACT_REVERSAL).

**Counting.** For N discs in cells with counts n_i, ln W = ln N! − Σ ln n_i!, each ln n! summed as Σ ln j with ranges
(a few thousand operations for N ≤ 10⁴), or for larger n bracketed by Robbins's bounds,
√(2π) n^(n+½) e^(−n) e^(1/(12n+1)) < n! < √(2π) n^(n+½) e^(−n) e^(1/(12n)) (H. Robbins, *Amer. Math. Monthly* 62, 26
(1955); to verify). Two species of N discs each, mixed from equal halves, gain ΔS = 2 N k ln 2; two halves of one
species gain nothing, since swapping identical discs makes no new arrangement (Gibbs).

**Kinetic formulas, each an estimate with its domain.**

- The mean free path, λ = 1/(√2 n s), with the cross-section s = 2σ in a plane and π σ² in space; the collision rate
  ν = ⟨v⟩/λ. At η = 0.02 in a plane, λ = πσ/(8√2 η) = 13.9 σ.
- The drag on a heavy disc of contact radius a moving slowly through a dilute gas whose discs reflect specularly: a
  wall moving into the gas at u feels the pressure P + 4 n √(m k T/2π) u to first order, and integrating over the
  disc's rim gives ζ = 2 a n √(2π m k T) in a plane; in space, Epstein's ζ = (4π/3) a² n m √(8kT/πm) (P. S. Epstein,
  *Phys. Rev.* 23, 710 (1924); to verify).
- The equation of state of hard discs, Z = 1 + 2η + O(η²), and Henderson's (1 + η²/8)/(1 − η)² (D. Henderson, *Mol.
  Phys.* 30, 971 (1975)); of hard spheres, Z = 1 + 4η + O(η²), and Carnahan and Starling's (1 + η + η² − η³)/(1 − η)³
  (*J. Chem. Phys.* 51, 635 (1969); to verify).
- The growth of an error per collision, 2λ/σ; the predictability horizon, ln(σ/δ₀)/ln(2λ/σ) collisions per disc.

**The rubber band.** For a chain of N tethers, each letting its two beads take any separation up to ℓ, the free
separation is uniform over a disc of radius ℓ, so ⟨ℓ²⟩ = ℓ²/2 in a plane, and the chain's tension is f = d k T x/(N
⟨ℓ²⟩) = 4 k T x/(N ℓ²) for small x. Twenty tethers of 1 nm at 273.15 K give a stiffness of 7.54 × 10⁻⁴ N m⁻¹, and at
373.15 K 1.030 × 10⁻³ N m⁻¹, in the ratio of the temperatures.

**Szilard's engine.** One disc in a box of area A with thermal walls at T has P A = k T as a time average. A partition
dropped in the middle and moved as a piston from A/2 to A extracts W = ∫ (k T/A) dA = k T ln 2, 2.871 × 10⁻²¹ J at
300 K, the price Landauer puts on erasing the bit that said which side the disc was on.

## The order of events within a run

1. **Start.** Each disc gets (x, v, t₀ = 0) and a collision count of zero, and its cell. For each disc, the earliest
   event with each neighbour, each wall and each of its cell's edges is pushed on the heap.
2. **Pop** the earliest event. If a participant's count has changed since the event was predicted, drop it.
3. **Order.** If the next event that shares a participant has a time range overlapping this one's, the order is
   undecided: flag it (A12.4), take the two in the fixed order (nominal time, then the lower index), and declare the
   participants' places unproven from here (A12.5). Events that share no disc commute: either order gives the same
   state, bit for bit, so they need no decision.
4. **Advance** the participants to the event's time.
5. **Apply** the outcome: an elastic exchange (counts up by one; σ |J| added to the virial sum); a reflection from a
   static wall (J added to the wall's gauges); from a wall on a path (J · u added to the work account); a thermal
   re-emission (the energy change added to the heat account); a cell crossing (the disc changes cell); a scheduled
   event (a partition lifted, a snapshot, the Scene's frame).
6. **Predict** again every event of the participants, and push them.
7. **At the Scene's frame time**, move every disc to t; read the temperature, the gauges, the counts and the
   predictability.

One event equals Tier 4's `collisions.elastic`, since it calls it, and agrees with Tier 7's solve at e = 1 without
friction within the ranges (a test). A run stepped by Tier 7's contacts finds each contact up to one step late, so its
places differ from the event-driven run's by at most |Δv| dt per collision: the stepped gas is the limit dt → 0 of the
event-driven one, a bound proven and tested at three steps.

## Numerical methods and their declared error

| What | Method | Error declared |
|---|---|---|
| A disc's flight between events | x + (t − t₀) v | exact; the ranges carried: proven |
| The moment two discs meet | the stable root above, with ranges | proven where decided; an undecided meeting or order flagged (A12.4) |
| Walls, moving walls, pistons, tethers, the floor in a field | linear and quadratic roots with ranges | proven |
| A turning paddle or flap, a disc on a spring | the earliest root by interval bisection, with the interval Newton test | proven: the root's range is the final interval |
| Each collision | Tier 4's closed form | energy and momentum kept within the formula's rounding, proven per collision; the gas's energy range is their sum |
| Each disc's place | carried with its range through every collision | proven until the disc's first undecided event; from there nominal, and the disc counts as lost in the predictability reading (A12.5) |
| Temperature of a hard-disc gas | 2E/(d N k) from the conserved energy | proven |
| Temperature of a gas with potential energy, of a crystal | the time average of the kinetic energy | statistical: a mean with a block-average standard error (A12.6) |
| Pressure, at a wall and by the virial | time averages | statistical (A12.6) |
| Distributions | χ² against the shell's marginal and against Maxwell–Boltzmann | statistical, A0.40's thresholds as tail probabilities (A12.7, A12.8) |
| Entropy on a grid | an exact count of a snapshot, logarithms summed with ranges | proven while places are proven; a disc whose range straddles a cell edge counted both ways; statistical once places are lost |
| An ensemble | runs from recorded seeds, their mean and its standard error across runs | statistical (A12.25) |
| The lattice gas | integer leapfrog | exact by construction (A12.12) |
| Crystals and FPUT's chain | Tier 9's velocity Verlet | Tier 9's declared error: proven for linear springs (the energy-norm bound), estimated from a run at half the step for the nonlinear term |
| 11a's charged gas | the World under Coulomb's law | A5.6's estimate, which the chaos factor makes grow by encounters; T and P statistical |
| Kinetic formulas (λ, ζ, Henderson's and Carnahan and Starling's Z, the horizon) | closed forms | estimates: each formula's own model error, named in the readings as "kinetic theory's estimate" |
| The planet's pull across a tall box | the pull at the box's floor, uniform | declared: 2h/R relative, 1.26 × 10⁻⁶ over 4 m (A5.28) |
| The stepped gas against the event-driven one | Tier 7's contacts at e = 1 | proven bound \|Δv\| dt per collision |

**Where the meaning of a run's error changes.** Up to about ten collisions per disc the engine proves where each disc
is. After that it proves the energy, and with it the hard-disc gas's temperature, and states everything else as a
statistic with an error bar. The readings say which is which, and the calculator's role changes with them: for a gas
the calculator's answer is kinetic theory's prediction (Maxwell–Boltzmann, P A = N k T Z(η), the speed of sound, the
scale height), each with its own model error, and a reading agrees with it when the statistical verdict does.

**Speed past the horizon (question Q4).** Once a disc's place is lost, carrying its range costs Quantity arithmetic
(1.13 µs an addition, 2.03 µs a multiplication; overview, P10) for no proof. The plan proposes that a gas past its
horizon continue in binary64 with each collision's rounding bounded for the energy alone, a factor of about twenty
in speed; the readings name the mode.

## Engine additions

`engine/tier12_thermodynamics/`, the `math` module alone, nothing from a later tier. Tier 12 adds no force: discs meet
by Tier 4's collision, walls reflect, a tether is a wall at full length, and 11a's charges keep Coulomb's law; the new
code reads, counts and orders events, as the spec's "diagnostics over the existing World" asks. Names avoid the words the
architecture test reserves for Tier 13 (`relativi…`, `minkowski`, `navier`, `stokes`, `fluid`): the drag of a liquid
on a grain is `drag_coefficient` in code, and Stokes's name appears in the notes alone. The words Tier 12 owns
(`temperature`, `pressure`, `entropy`, `thermo…`, `ensemble`) enter with this package. The engine draws nothing at
random: every random number reaches it as a stream of uniform numbers from the simulation's seeded generator (A12.18,
the spec's A8).

| Module | Holds | Forced by (the failing test that opens it) |
|---|---|---|
| `units.py` | `KELVIN`, `JOULE_PER_KELVIN`, `BOLTZMANN` (exact), `AVOGADRO` (exact) | the trigger: a temperature needs its unit (commit 3) |
| `diagnostics.py` | `temperature(bodies, axes)`, an instant's kinetic temperature with its range; `WallTally`, each wall impulse with its time, wall and place along the wall; `pressure(tally, wall, start, end)`; `virial_pressure(tally, area, axes, temperature)`; the telemetry entries `temperature` and `pressure` registered for a gas (the spec's telemetry layer) | the trigger: 11a's charged gas has a temperature and a pressure (commit 3) |
| `statistics.py` | `mean`, `standard_error`, `block_average` (Flyvbjerg and Petersen's doubling), `verdict(tail)` at A0.40's thresholds, `chi_squared`, `chi_squared_tail` (even degrees of freedom, closed form), `critical_value` by bisection | the trigger's pressure, stated with its error (commit 4) |
| `meeting.py` | `discs_meet(first, second)`, returning "meets" with the time's range, "misses" or "undecided"; `wall_time`, `moving_wall_time`, `piston_time`, `tether_time`; `earliest_positive_root(a, b, c)` for quadratics with ranges | two discs head-on meet at the moment the calculator gives; a grazing pair is decided on its ranges (commit 5) |
| `heap.py` | `EventHeap`: push, pop, peek, with each event's collision counts | a run of 10⁴ events in time order (commit 6) |
| `gas.py` | `Disc` (radius, mass, place, velocity, its own time, collision count, whether its place is proven); `HardDiscGas(discs, boundaries, axes)`: `advance_to(t)`, `next_event()`, `reverse()`, `energy()`, `tally`, `predictability()` | two discs in a box: every collision equals Tier 4's `elastic`; the energy proven over 10⁴ events (commit 7) |
| `cells.py` | `CellGrid(width)`, each disc's cell and the edges' crossing times | 400 discs give the same events, bit for bit, with cells and without (commit 8) |
| `boundaries.py` | `Wall`, `MovingWall(path)` (Tier 8's `Steady` and `Turning` paths), `FreePiston(mass, axis, field)`, `ThermalWall(temperature, uniforms)`, `Partition(wall, lifted_at)`, `Gauge(wall, start, end)`, `Door(rule)` | a slow piston halving the area doubles the temperature (commit 9); a thermal wall brings a gas to its temperature (commit 10) |
| `distributions.py` | `maxwell_boltzmann(axes, mass, temperature)`, `shell_marginal(count, energy, mass)`, `effusion(axes, mass, temperature, selector)`, `bin_probabilities`, `tail_fraction`, `error_function` with its proven remainder | 400 discs at one speed pass the χ² test against the shell (commit 11) |
| `equations_of_state.py` | `ideal_pressure`, `hard_disc_z` (Henderson), `hard_sphere_z` (Carnahan and Starling), `sound_speed(z, dz, heat_capacity)` | P A/(N k T) at η = 0.02 agrees with 1.0413 and disagrees with 1 (commit 12) |
| `entropy.py` | `coarse_counts(places, grid)`, `log_multiplicity(counts)`, `entropy(counts)`, `mixing_entropy(fractions)`, `h_function(histogram, reference)` | 100 discs from one cell reach within 3 k of ln W's mean at equilibrium (commit 14) |
| `reversible.py` | `LatticeGas(places, velocities, quantum, step)` on integers, soft discs, leapfrog; `reverse()` | 10⁴ steps out and 10⁴ back return every disc, bit for bit (commit 15) |
| `roots.py` | `earliest_root(f, f_prime, start, end, tolerance)`: interval bisection with ranges and the interval Newton test | a disc meets a flap turning at 10⁹ rad s⁻¹ at the moment the bisection proves (commit 16) |
| `kinetic.py` | `mean_free_path`, `collision_rate`, `drag_coefficient`, `diffusion_constant(temperature, drag)`, `error_growth`, `horizon` | the predictability reading against 9.6 collisions per disc (commit 13); Einstein's relation (commit 18) |
| `heat_capacity.py` | `quadratic_terms`, `heat_capacity(terms, count)`, `adiabatic_exponent(terms)`, `crystal_heat_capacity(axes, count)` | a crystal of 256 atoms on Tier 9's springs holds 2 k per atom in a plane (commit 19) |
| `ensembles.py` | `Ensemble(runs)`: the mean of a reading across runs and its standard error, the seeds recorded beside them | the sound pulse averaged over 20 seeds (commit 20) |
| `tethers.py` | `Tether(first, second, length)`: an inner wall at full length | a chain of 20 tethers pulls with a tension proportional to T (commit 21) |
| `assumptions.py` | A12.1 to A12.22 | commit 24 |

**Excluded, though tempting:**

- quantum statistics, Bose–Einstein and Fermi–Dirac (forbidden by the spec), and Einstein's and Debye's solids, which
  answer diamond (Tier 14d);
- attraction between molecules (square wells, van der Waals), phase transitions, and the melting of hard discs at high
  density (E. P. Bernard and W. Krauth, *Phys. Rev. Lett.* 107, 155704 (2011); to verify): no scenario of the spec
  needs them, and Regnault's and Andrews's departures from the ideal law are the lesson's edge of the model;
- rough discs and rigid dumbbells, whose turning would give air's γ = 7/5 from mechanics: air's γ stays a counting
  formula until a scenario needs molecules that turn in space (Tier 6 holds no three-dimensional rotation);
- thermostats (Langevin, Nosé–Hoover, velocity rescaling) and Monte Carlo sampling (Metropolis and colleagues, 1953):
  a temperature is reached by thermal walls and collisions alone;
- a solver of Boltzmann's equation (Bird's direct simulation Monte Carlo);
- periodic boundaries: every scene's gas is in a box whose walls measure its pressure;
- transport coefficients beyond the Brownian drag and Fourier's heat flow (Maxwell's 1866 viscosity, independent of
  the density, stays in the lesson's story);
- the Ising model and magnetism (Susskind's Lecture 8 subject);
- three-dimensional views beyond projections onto a plane.

## Departures from the spec

Each is said explicitly, with the code-level reason (CLAUDE.md, rule 8; the spec's Operating Instructions, item 7).

1. **A new way to step bodies.** The spec calls Tier 12 "deliberately not a new simulation primitive", diagnostics
   over the existing World. The event-driven gas is a new stepper. Tier 7's stepped contacts test 79 800 pairs a step
   at 400 discs, each with declared ranges, and a disc moving farther than its diameter in a step passes through
   another: at 1500 m s⁻¹, the far tail at 273.15 K, a disc of 0.34 nm crosses its diameter in 0.23 ps, so a nanosecond
   needs over 4000 steps of 79 800 pair tests (overview, decision D15). The diagnostics stay diagnostics: `temperature`
   and `pressure` read any bodies and any tally, the World's charged gas included, and the event-driven gas is a test
   bed whose single collisions equal Tiers 4 and 7's.
2. **Pressure from the gas's own walls.** The spec measures pressure "from the existing Tier 7 wall-collision
   impulses". The trigger's gas does so. The event-driven gas tallies its own walls' impulses, the same quantity
   (2 m v_n per hit), since Tier 7's solver does not run in it.
3. **Discs with radius.** The spec repurposes "Tier 5's gravitation-free, elastic-collision-only point masses". Points
   never meet; the gas uses Tier 4's discs with radius and Tier 4's elastic formula.
4. **Entropy counted exactly.** The spec asks for entropy "qualitatively, via the number of accessible microstates".
   The plan counts ln W exactly with ranges on a stated grid: within the spec's micro-state counter, and more precise
   than it asks.
5. **Space made discrete, once.** The spec's A6 is "not relaxed". The lattice gas puts places and velocities on
   integers so that a reversal is exact: A6 broken knowingly in one "what if" preset, flagged by A12.12.
6. **Two more triggers to leave.** Beside the spec's (no speed limit), equipartition's failures open the quantum line
   of `docs/plans/beyond_tier_13.md`: diamond's heat capacity (14d) and the cavity's modes (14a, with 11c). They are
   written as strict expected failures only if the owner adopts that plan (question Q11).

## Re-openings this tier forces

Each is its own commit, prefixed with the earlier tier's number and logged in that tier's notes under *Re-openings*
(CLAUDE.md, rule 5). The spec forbids changing Tiers 5 and 7 to add thermodynamics, and the plan changes neither.

| Earlier tier | File, class or assumption | Change | Why | Commit title |
|---|---|---|---|---|
| 0 | `quantity.Dimension`, `_dimension`, `units`; new Tier 0 assumption (the next free id, A0.42 if A0.40 is the data convention and 11a's ampere takes A0.41) | a fifth exponent, temperature, with the kelvin; `tests/test_architecture.py` records the word in `REOPENED` | temperature has a unit, and k is exact | `tier0: the kelvin, a fifth base dimension` |
| 3 (simulation) | the energy ledger (`readings.energy_ledger`), A3.5 | two lines: "work by walls on paths" and "heat through thermal walls" | Joule's paddle; the thermal walls | `tier3: the energy account books work by moving walls and heat through walls` |
| 5 (simulation) | the laws registry (prerequisite P6), A5.16 | a statistical row: "second law: the coarse entropy does not fall by more than three of its standard errors"; energy withdrawn where a thermal wall or a demon acts | the arrow of time read as a law, broken by the fiat demon | `tier5: the laws gain the second law, read statistically` |
| 8 | `driven.py` paths | a path made of stretches (`Stretches([(duration, Steady(v)), …])`), if Tier 8 closes without one | a piston that moves and stops (BOYLES_J_TUBE, NEWTON_AGAINST_LAPLACE) | `tier8: a path made of stretches, for a piston that moves and stops` |
| 9 | `spring.Spring` (A9.2) | a quadratic term beside the cubic one, ⅓ α (ℓ − ℓ₀)³ in the energy (question Q8) | FPUT's first runs used the quadratic force | `tier9: a spring with a quadratic term, for FPUT's α chain` |
| 11a | `tests/test_tier11a_charged_gas_pressure.py` | the strict expected-failure marker removed when the test passes, as Tier 8 removed Tier 7's | the trigger passes | in Tier 12's commit 3 |
| 4, 7 | none in code | a test proves that one event calls Tier 4's `elastic` and agrees with Tier 7's solve at e = 1 within ranges, and that Tier 7's stepped gas tends to the event-driven one as dt → 0 | the stepped gas as a limit | in commit 7 |

## Older models kept as limits

- **The ideal gas law** is the dilute limit of hard discs: Z − 1 = 2η + O(η²), and Henderson's formula as the
  estimate beyond. At η = 0.02, 0.005 and 0.001, Z = 1.0413, 1.0101 and 1.0020: the ideal law's error shrinks with the
  density, and IDEAL_GAS_LAW shows it. DENSE_GAS at η = 0.3 has Z = 2.064 (1.6 at first order): the ideal law
  disagrees, Henderson's agrees.
- **Maxwell–Boltzmann** is the N → ∞ limit of the shell's marginal, with ln(f_shell/f_MB) = (2x − x²/2 − 1)/N +
  O(1/N²), x = m v²/2kT: +0.13% at x = 1, −1.8% at x = 6 for N = 400. A long run resolves the difference, and the
  verdict against Maxwell–Boltzmann turns to "in tension" before the verdict against the shell moves.
- **Maxwell–Boltzmann** is in turn the k T ≪ m c² limit of Maxwell–Jüttner (13b): HOT_ELECTRON_GAS, the trigger to
  leave.
- **Boyle's law** is the isothermal limit of a compression slow beside the walls' exchange of heat; **the adiabatic
  law** T A = constant is the limit of a compression fast beside it and slow beside the molecules; a piston slammed at
  speeds near the molecules' makes more heat than either (PISTON_SLOW_AND_SLAMMED).
- **Newton's speed of sound** would be the limit of waves so short that heat crosses them during a period, a
  wavelength of the order of the mean free path, where the continuum laws themselves fail. In a gas Newton's formula
  has no domain, and the plan says so.
- **Tier 7's stepped contacts** at e = 1 are the dt → 0 limit of the event-driven gas, the difference bounded by
  |Δv| dt per collision; **Tier 4's two-body collision** is one event.
- **The rigid body** is the c → ∞ limit of a body that carries sound (ROD_AGAINST_GAS_COLUMN).
- **Dulong and Petit's law** is the classical limit k T ≫ h ν of the quantum solid, which Tier 14d builds; Tier 12
  shows the classical law and the data where it fails.
- **The coarse entropy** of a grid tends to the fine-grained count as the cells shrink, and the fine-grained count is
  constant by Liouville's theorem (Tier 10): the second law lives in the coarse view.
- **Einstein's relation** D ζ = k T is exact in the linear limit (small forces); the kinetic formula for ζ is an
  estimate for a dilute gas and specular walls.

## Assumptions to register

Ids continue Tier 8's registry pattern: engine and simulation share the tier's numbers (HANDOVER, section 7).

| Id | Statement, one line | Enforced at | Relaxes or re-opens |
|---|---|---|---|
| A12.1 | Temperature is the mean kinetic energy per axis, ⟨½ m v_a²⟩ = ½ k T; for a gas whose energy is all kinetic, T = 2E/(d N k) from the conserved energy | `diagnostics.temperature` | |
| A12.2 | Pressure on a wall is the momentum it receives per unit time per unit length (area in space), over a stated window, reported as a mean with a standard error | `diagnostics.pressure` | |
| A12.3 | Discs and spheres are smooth and hard: they meet when their centres are the sum of their radii apart and exchange momentum along the line of centres, elastically | `meeting.discs_meet`, `gas.HardDiscGas` | A4.5, A4.6 carried |
| A12.4 | Events are taken in time order; a meeting the ranges leave undecided, or two events sharing a disc whose times the ranges cannot order, is flagged and taken in a fixed order | `gas.HardDiscGas.next_event` | |
| A12.5 | A disc's place is proven until its first undecided event; from there it is nominal and counted as lost | `gas.Disc`, `gas.HardDiscGas.predictability` | |
| A12.6 | An average over a run is a statistic: a mean with a standard error from block averages whose length passes the correlation time | `statistics.block_average` | |
| A12.7 | A statistical comparison agrees when its tail probability is at least 2.70 × 10⁻³, disagrees below 5.73 × 10⁻⁷, and is in tension between: A0.40's 3σ and 5σ | `statistics.verdict` | A0.40 carried |
| A12.8 | The χ² test counts the discs of snapshots spaced past the correlation time as independent; its degrees of freedom are the bins less one, an even number, and its tail is the closed form | `statistics.chi_squared_tail` | |
| A12.9 | Every state of a given energy is equally likely (equal a-priori probability) and colliding discs are uncorrelated before they meet (molecular chaos): the premises of the shell's marginal and of Maxwell–Boltzmann | `distributions.shell_marginal`, `distributions.maxwell_boltzmann` | flagged failing in FERMI_PASTA_ULAM_TSINGOU |
| A12.10 | Entropy is k ln W over a stated grid; a disc whose range straddles a cell edge is counted both ways and the entropy's range covers both | `entropy.coarse_counts`, `entropy.log_multiplicity` | |
| A12.11 | Temperature is a base dimension, in kelvins; k = 1.380649 × 10⁻²³ J K⁻¹ exactly | `units.BOLTZMANN`, Tier 0's `Dimension` | Tier 0's new assumption |
| A12.12 | The lattice gas puts places and velocities on integers and rounds each force the same way forward and back, so a reversal is exact: the spec's A6 broken knowingly | `reversible.LatticeGas` | spec A6, in one preset |
| A12.13 | An event time no formula gives is the earliest root isolated by interval bisection with the interval Newton test: proven | `roots.earliest_root` | |
| A12.14 | Neighbours are sought in a grid of cells at least as wide as the largest pair's σ; a crossing of a cell's edge is an event | `cells.CellGrid` | |
| A12.15 | A wall on a path follows its path; no impulse changes it; its work on the gas is the sum of J · u over its hits | `boundaries.MovingWall` | A8.9 carried |
| A12.16 | A free piston moves along one axis under its weight and the gas's impulses | `boundaries.FreePiston` | |
| A12.17 | A thermal wall re-emits each disc with a velocity drawn at its temperature from the flux-weighted distribution; the energy exchanged is heat, and the gas is open | `boundaries.ThermalWall` | the spec's A7, stressed |
| A12.18 | The engine draws nothing at random: each uniform number comes from the simulation's seeded stream | `boundaries.ThermalWall`, `tests/test_architecture.py` (no `random` in `engine/`) | the spec's A8, kept |
| A12.19 | Equations of state past the second virial term (Henderson's, Carnahan and Starling's) and the kinetic formulas are estimates with their own model error | `equations_of_state`, `kinetic` | |
| A12.20 | Every disc in a gas feels the same uniform field, the pull at the box's floor; the planet's variation over the box is declared | `gas.HardDiscGas` | A5.28 carried |
| A12.21 | Each quadratic term of the energy holds ½ k T on average (classical equipartition); C_V = (f/2) N k and γ = 1 + 2/f | `heat_capacity.heat_capacity` | fails for diamond: the quantum line's trigger |
| A12.22 | A tether lets its beads move freely up to its length and turns them back elastically at it | `tethers.Tether` | |

Simulation:

| Id | Statement, one line | Enforced at | Relaxes or re-opens |
|---|---|---|---|
| A12.23 | A gas's starting state is drawn from a seeded generator, placed without overlap by random sequential addition; the seed is part of the scene | `Scene.add_gas`, `simulation.gas.place` | |
| A12.24 | A demon by fiat is a rule with no mechanism; every reading flags it and the Laws table withdraws the second law | `Scene.add_demon` | |
| A12.25 | An ensemble is a list of runs from recorded seeds; its means' standard errors are across runs | `simulation.ensembles.run` | |
| A12.26 | The gas advances exactly to each frame of the Scene; an edit by hand re-predicts every event and starts a new stretch for the laws | `Scene.step`, `simulation.gas` | A5.16 |
| A12.27 | Past the predictability horizon a gas may run in binary64, each collision's rounding bounded for the energy alone; the readings name the mode (question Q4) | `Scene.set_gas_arithmetic` | |
| A12.28 | Each reading is labelled "proven" or "statistical", and each statistical reading carries its verdict against its prediction | `readings.thermal` | |
| A12.29 | The open system's flows (work by walls on paths, heat through thermal walls) are booked; energy is promised for a gas with neither | `Scene.laws`, `readings.energy_ledger` | A3.5, A5.16 |
| A12.30 | A three-dimensional gas is shown as its projection on a chosen plane; its readings are its own | `viz` gas view | spec A2 (the axes a configuration choice) |

## The Scene, the sandbox's controls and views

Every choice is a Scene call and a sandbox control (the owner's directive). Calls a scene must make before a run say
so; the rest work at any moment, and each change starts a new stretch for the laws (A12.26).

| Scene call | Sandbox control | Assumption |
|---|---|---|
| `add_gas(name, count, region, temperature, mass, diameter, seed, start)`, `start` one of "maxwellian", "one speed", "at rest"; `mass` a quantity (chosen) or a species from `simulation.datasets.thermal` (argon, helium, thallium, each "measured" with its source) | Objects panel: "Add a gas": the count, the region dragged on the canvas, temperature, species or mass, diameter, the seed, the start | A12.23 |
| `add_species(gas, name, count, mass, diameter, colour)` | Gas panel: the species list, each with its colour | A12.23 |
| `add_disc(gas, name, x, v, mass, diameter)`; any disc may be dragged or edited in the Inspector | click in the gas to add; drag; Inspector: place, velocity, mass, diameter, collisions, "place proven" | A12.26 |
| `set_axes(2 or 3)` (Tier 1's call) for a gas in space | Gas group: Plane or Space; for Space, the plane of projection | A12.30 |
| `add_wall(name, start, end)`; `set_wall_temperature(wall, temperature)`; `set_wall_adiabatic(wall)` | Wall tool; Inspector: Thermal, its temperature | A12.17 |
| `set_wall_path(wall, path)`, Tier 8's paths (and `Stretches`, if re-opened) | Inspector: Path, its kind and numbers | A12.15 |
| `add_piston(name, wall, mass, field=True)` | Piston tool: a wall made free along its normal | A12.16 |
| `add_paddle(name, hinge, length, vanes, angular_velocity)` | Paddle tool | A12.13, A12.15 |
| `add_flap(name, hinge, length, mass, stop)` | Flap tool | A12.13 |
| `add_partition(name, start, end)`, `lift_partition(name, at=None)` | Partition tool; a Lift button | |
| `add_gauge(name, wall, start, end)` | Gauge tool: drag along a wall | A12.2 |
| `add_tether(name, first, second, length)`, `add_bead_chain(name, count, length, bead_mass, anchors)` | Chain tool | A12.22 |
| `add_crystal(name, lattice, count, spacing, stiffness, temperature, seed)`, `lattice` "triangular" (a plane) or "face-centred cubic" (space), built of Tier 9's springs and stepped by the World | Objects panel: "Add a crystal" | A12.21 |
| `add_demon(name, door, rule)`, a rule such as "faster than v₀ goes right, slower goes left" | What if group: the demon, flagged red | A12.24 |
| `reverse_velocities(at=None)` | Run menu: Reverse every velocity, now or at a time | |
| `set_gas_arithmetic(kind)`: "ranges", "binary64 past the horizon" (question Q4) or "integer lattice" | Gas group: Arithmetic | A12.12, A12.27 |
| `set_coarse_grid(columns, rows)` | Entropy view: the grid's size | A12.10 |
| `set_histogram(bins, top_speed, references)`, `references` from "shell" and "maxwell-boltzmann"; `set_snapshot_interval(seconds)` | Histogram view: bins, top speed, the curves shown, the spacing of snapshots | A12.8 |
| `run_ensemble(build, seeds, readings)` | Run menu: Ensemble…, the seeds listed and editable | A12.25 |
| `watch_temperature(gas, value)`, `watch_pressure(gauge, value)`, `watch_arrival(gauge, rise)` (the moment an ensemble's mean pressure has risen by `rise`), `watch_return(gas, cell)` (every disc back in a cell) | Watches menu | |

**Readings.** `readings.temperature(scene, gas)`: the value, its range or standard error, and its label, "proven" or
"statistical". `readings.pressure(scene, gauge)`: the mean, its standard error, the window, the prediction
(N k T Z(η)/A or the virial) and the verdict; `readings.virial_pressure(scene, gas)`. `readings.speed_histogram(scene,
gas)`: the counts, the expected counts under each reference, χ², the tail probability and each verdict.
`readings.entropy(scene, gas)`: ln W with its range, ln W_max, S in J K⁻¹. `readings.h_function(scene, gas)`.
`readings.predictability(scene, gas)`: the fraction of discs whose place is proven, the collisions per disc, and the
horizon kinetic theory estimates. `readings.sound(scene, gauge)`: the arrival time with its ensemble's standard error,
beside the adiabatic and the isothermal predictions. `readings.energy_ledger(scene)` gains "work by walls on paths"
and "heat through thermal walls". `readings.evidence(scene, preset)`: DATA.md's rows, each with its verdict.

**Views.** Dark text on white, as every view.

- Discs coloured by speed on a sequential scale with its key in m s⁻¹; a heavy or tagged disc outlined.
- The speed histogram, the shell's curve and Maxwell–Boltzmann's over it, χ² and the two verdicts beside it,
  filling as snapshots arrive.
- The pressure gauge: each kick a tick on a time line, its height 2 m v_n; the running mean with its standard-error
  band, and the prediction's line.
- The entropy meter: ln W on the coarse grid against time, its most probable value and its equilibrium band; the grid
  drawn over the box, each cell shaded by its count.
- The temperature readout, labelled; thermal walls coloured by their temperature.
- The predictability meter, and each disc's range drawn as a faint circle while it is proven, then dashed, growing at
  kinetic theory's estimated rate, until it fills the box (question Q10).
- Boltzmann's H against time.
- The space–time view for a channel: position along the channel across, time upward, the ensemble's density as shade,
  the lines x = c t for Laplace's speed and for Newton's.
- The energy ledger: the gas's energy, the work by walls on paths, the heat through thermal walls.
- A gas in space: its projection on the chosen plane, depth as shade; the readings are the gas's own.

## Presets

Each preset is built by the Scene's public calls alone; every number below is computed from the formulas in this plan
with the constants of D12.28, and each explainer quotes the run's own. The argon-like discs of most scenes have the
mass of argon, 39.948 u (6.6335 × 10⁻²⁶ kg), and a diameter of 0.34 nm, chosen and labelled so: the plane holds no
real gas, and the diameter sets only the collision rate. At η = 0.02 and 273.15 K their mean free path is 13.9 σ =
4.72 nm and the mean time between collisions 15.8 ps.

### The spec's acceptance scenarios, and the trigger made to pass

| Key | Scene | What it shows, with the numbers to check |
|---|---|---|
| CHARGED_GAS_HAS_A_TEMPERATURE | 11a's trigger scene: 200 discs of 10⁻¹⁸ C and 10⁻²⁶ kg, stepped by the World under Coulomb's law between Tier 7's walls (the box, the speeds and the seed as 11a fixes them, question Q6) | `readings.temperature` gives the time-averaged kinetic temperature with its standard error, labelled statistical, since the Coulomb energy trades with the kinetic; each wall's pressure from Tier 7's impulses; the virial prediction P A = N k T + ½ ⟨U⟩ agrees with the walls' mean, and N k T alone disagrees by the Coulomb term, about fifty times the kinetic energy at the draft's numbers |
| MAXWELL_BOLTZMANN_FROM_ONE_SPEED | 400 argon-like discs at η = 0.02 in a box 42.6 nm square, every one at 337.198 m s⁻¹ (so that T = 273.15 K exactly), directions from seed 1 | after about five collisions per disc (79 ps) the histogram passes χ² against the shell (χ² ≤ 42.08 at 20 degrees of freedom); H falls to the histogram's noise; the temperature, proven from the energy, stays 273.15 K within the collisions' rounding |
| IDEAL_GAS_LAW | runs at N = 100, 200 and 400 and T = 150, 273.15 and 450 K, at η = 0.02, and again at 0.005 and 0.001 | P A against N k T lies on a line of slope Z: 1.0413 at η = 0.02, agreeing with Henderson's value and disagreeing with the ideal 1 once the standard error is below 0.8%; 1.0101 at 0.005; 1.0020 at 0.001: the ideal law as the limit; the walls' pressure and the virial pressure agree run by run |
| ENTROPY_AND_THE_ARROW | 100 argon-like discs started in one cell of a 4 × 4 grid over a box at η = 0.02 | ln W rises from 0 and levels at a mean near 243 (the most probable value 250.69 less half of 16 − 1, the multinomial's fluctuation); every velocity reversed at 30 collisions per disc (474 ps): the gas does not return to its cell, and the predictability reading had reached zero near 9.6 collisions per disc, before the reversal |

### Scenes against the historical data

| Key | Scene | What it shows, with the numbers to check |
|---|---|---|
| BOYLES_J_TUBE | 400 argon-like discs at 288.15 K (chosen: Boyle's room was not recorded) in a box whose top is a piston moved in stages to Boyle's spaces, 48 to 12, every wall thermal; η = 0.001 at the start, near air's at one atmosphere | P A constant at each stage within its standard error, the hard discs adding 0.2% at half the area and 0.6% at a quarter (predicted ratios 2.0040 and 4.0241); Boyle's 2.01931 and 4.03648 and his hypothesis's 2 and 4 beside them (D12.1), with the verdict question Q2 decides |
| GAY_LUSSACS_FLASK | 400 discs at η = 0.001 under a free piston carrying a weight in the Earth's pull; the walls thermal, raised from 273.15 K to 373.15 K | the area grows by 1.36537 (the ideal 1.36610, less 0.05% for the hard discs at this density), measured with its standard error, the piston's own jiggle (½ k T in its one degree of freedom) averaged; Gay-Lussac's 1.3750 and Regnault's 1.3665 beside it (D12.3, D12.4); the zero of temperature extrapolated, −273.15 °C, beside −266.67 °C and −272.85 °C |
| JOULES_PADDLE_WHEEL | 400 argon-like discs at 273.15 K, adiabatic walls, a four-vaned paddle on Tier 8's `Turning` path for 1 ns, then stopped | the paddle's work Σ J · u equals the gas's gain of energy within the collisions' rounding (proven); the stirred swirl decays into random motion; the temperature rises by W/(N k), 1 K for each 5.52 × 10⁻²¹ J; the caloric theory's "no warming" beside it; the explainer converts Joule's 890 and 772.692 to 4.788 and 4.1573 J g⁻¹ K⁻¹ (D12.5, D12.6) |
| JOULES_FREE_EXPANSION | 400 discs in the left half of a box behind a partition, the right half empty; the partition lifted at 100 ps | the temperature unchanged, proven (hard discs hold no potential energy); ln W on a 4 × 4 grid rises by 259.76 between the two halves' most probable counts, against N ln 2 = 277.26 for an infinitely fine grid; Joule's null result beside it (D12.8); a real gas cools a little, by its attraction, outside the model |
| NEWTON_AGAINST_LAPLACE | a channel 400 nm by 20 nm, 1762 argon-like discs at 273.15 K and η = 0.02; the left wall a piston moved in by 0.5 nm at 30 m s⁻¹ (chosen), then stopped; a gauge on the right wall; an ensemble of 20 seeds | the pressure's rise, about 17% (γ u/c) and doubled on reflection, reaches the gauge at 1.139 ns, the hard discs' adiabatic speed of 351.09 m s⁻¹; Newton's isothermal speed would bring it at 1.611 ns, the ideal gas's adiabatic at 1.186 ns; the space–time view shows the front on x = c t; the explainer sets the Paris figure of 1822 (340.8 m s⁻¹ at 15.9 °C) beside Laplace's 340.83 and Newton's 288.05, and Derham's 1142 ft s⁻¹ beside Newton's 979 (D12.9, D12.10) |
| MONATOMIC_GAMMA | 400 argon spheres in space at 273.16 K, compressed slowly to half the volume behind adiabatic walls; then a sound pulse | T V^(2/3) constant, the temperature rising by 2^(2/3) = 1.5874 (with Carnahan and Starling's correction, computed in the explainer); the pulse at √(5kT/3m) = 307.82 m s⁻¹ in the dilute limit; beside Kundt and Warburg's 1.666, Rayleigh and Ramsay's 1.66 and Moldover's 1.6666683 ± 0.0000028 (D12.11 to D12.13) |
| MILLER_KUSCH_BEAM | thallium spheres (204.38 u) in space at 870 K (the oven's temperature to verify) with a pinhole narrower than the mean free path; the atoms that leave are counted by speed, and again behind a selector whose window grows as v | inside, the speeds follow Maxwell's v² e^(−mv²/2kT) (mean 300.2 m s⁻¹); through the pinhole, v³ e^(…) (peak 325.9 m s⁻¹); behind the selector, v⁴ e^(…) (peak 376.3 m s⁻¹), each with its χ² verdict; Miller and Kusch's points beside them once read (D12.14) |
| PERRINS_ATMOSPHERE | 400 discs of Perrin's buoyant mass, 8.258 × 10⁻¹⁸ kg, and radius 0.212 μm in a box 100 μm wide and 400 μm tall in the Earth's pull, thermal walls at 288.15 K | the count per layer falls by e every 49.11 μm, a factor of 0.5429 per 30 μm (statistical verdicts layer by layer); Perrin's counts, 100 : 47 : 22.5 : 12, a scale height of 42.27 μm, beside it (D12.16); the explainer turns the difference into Perrin's N_A = 7.00 × 10²³. The grains fly between thermal walls where Perrin's swam in water: the same equilibrium, reached another way, said in the explainer |
| ATMOSPHERE_IN_A_BOX | molecules of 250 000 u at 300 K in the Earth's pull, in a box 4 m tall | the density falls by e every 1.0160 m; the pull's variation over the box, 1.26 × 10⁻⁶, declared (A12.20) |
| EINSTEINS_RELATION | a heavy disc, 50 m_Ar and 1.7 nm in radius, among 1600 argon-like discs at 273.15 K and η = 0.02 (a box 85.2 nm square); per seed, a free run and a run with the heavy disc driven at a steady 5 m s⁻¹ (chosen) | D from ⟨Δr²⟩ = 4 D t over 0.1 to 0.5 ns (6.8 to 15.2 nm), ζ from the mean drag on the driven disc; D ζ agrees with k T = 3.7712 × 10⁻²¹ J; the kinetic estimate ζ = 3.27 × 10⁻¹⁴ kg s⁻¹ (a drag of 1.63 × 10⁻¹³ N at 5 m s⁻¹) beside the measured; the two-dimensional window stated; Einstein's 0.79 μm in 1 s and Perrin's 7.15 × 10²³ in the explainer (D12.17, D12.18) |
| DULONG_AND_PETIT | a triangular crystal of 256 argon-mass atoms on Tier 9's springs in a plane, and a face-centred cubic crystal of 256 in space, each started from seeded Maxwellian velocities at 100, 200 and 300 K | the heat capacity, from the energy against the time-averaged kinetic temperature, is 2 k per atom in the plane and 3 k in space, 3R = 24.943 J mol⁻¹ K⁻¹ a mole, proven for the harmonic crystal by the virial theorem and measured within its standard error; Dulong and Petit's thirteen elements (23.46 to 25.64) beside it; Weber's diamond, 3.19 J mol⁻¹ K⁻¹ at 222.4 K, where the model fails (D12.19, D12.20) |
| HOT_ELECTRON_GAS | 10⁴ electrons as a gas in a plane at 10⁹ K, from a seeded Maxwellian start, stepped as hard discs | 5.16% move faster than c, each flagged; in space 11.5%; Bertozzi's electrons beside them, none faster than c at 15 MeV, where ½ m v² would give 7.66 c (D12.25): the trigger to leave, a strict expected failure |

### Inventive scenarios

| Key | One line, with its numbers |
|---|---|
| EQUIPARTITION_HEAVY_AND_LIGHT | 200 argon-like discs and 200 ten times heavier start at one speed, the heavy ones holding ten times the energy; the mean kinetic energies meet, and the root-mean-square speeds end √10 = 3.162 apart. |
| PRESSURE_IS_A_HAIL_OF_KICKS | One wall of the 400-disc box as a gauge: 893 kicks a nanosecond, each drawn; the pressure read over 10 ps, 100 ps and 1 ns scatters by 38%, 12% and 3.8% about 8.650 × 10⁻⁴ N m⁻¹, the block averages beside √(4/(π R τ)). |
| ROD_AGAINST_GAS_COLUMN | A 400 nm rigid rod and a 400 nm gas column pushed at the same instant: the rod's far end moves at once, the gas's far gauge after 1.139 ns. The rigid body as the infinite speed of sound, named in the Laws table. |
| GAS_SPRINGS_IN_A_CHAIN | Ten pistons of 1000 m_Ar between cells of gas 40 nm by 20 nm (176 discs each): a push runs down the row at 130.5 m s⁻¹, Tier 9's chain with γ P L_y/a for its springs; at 100 m_Ar, 269.3 m s⁻¹; as the pistons vanish, the gas's own 337.2 m s⁻¹. |
| GAS_RUN_BACKWARDS | ENTROPY_AND_THE_ARROW's gas reversed at 3 and at 30 collisions per disc: at 3 it returns to its cell, proven by its ranges through the run out and the run back; at 30 it stays spread, as the predictability reading said it would. Loschmidt's objection and Boltzmann's answer side by side. |
| EXACT_REVERSAL | The same 100 discs as soft discs on an integer lattice: 10⁴ steps out, every velocity reversed, 10⁴ back, and every disc in its cell, bit for bit; H and ln W retrace their curves. A6 broken knowingly, flagged. |
| THE_SHELL_BEATS_MAXWELL | MAXWELL_BOLTZMANN_FROM_ONE_SPEED run long (binary64 past the horizon, Q4): the expected χ² excess against Maxwell–Boltzmann grows as n/N², putting it in tension near 3.5 × 10⁶ sampled speeds and in disagreement near 7.5 × 10⁶, while the shell's verdict stays "agrees". A finite gas has its own law, and Maxwell's is its limit. |
| MAXWELLS_DEMON_BY_FIAT | Two boxes and a door the demon opens for discs faster than the median going right and slower ones going left: the right heats, the left cools, ln W falls; every reading flags "a rule with no mechanism", the Laws table withdraws the second law, and the explainer prices each bit at k T ln 2 (D12.22). |
| SMOLUCHOWSKIS_TRAPDOOR | The same door as a free flap of 20 m_Ar on a hinge with a stop: it jiggles with ⟨½ I ω²⟩ = ½ k T, lets discs through both ways, and no difference of temperature or pressure grows beyond the statistical verdict. The demon made of matter fails. |
| SZILARD_ENGINE | One disc in a box with thermal walls at 300 K; a partition dropped, the side read, the partition moved slowly as a piston: the work per cycle averages k T ln 2 = 2.871 × 10⁻²¹ J over 1000 seeded cycles, matched by the heat the walls give; erasing the bit pays it back (Bérut, D12.22). |
| PISTON_SLOW_AND_SLAMMED | The 400-disc box halved by a piston at 1 m s⁻¹ (21 ns) and at 300 m s⁻¹: slow, T A is constant and the gas ends at 546.30 K; slammed, it ends hotter, the excess read from the run, with ln W's rise as the entropy made. |
| TWO_GASES_MIXING | 200 red and 200 blue discs in two halves; the partition lifted: the mixing entropy rises by 2 × 200 k ln 2 = 277.26 k; with one colour, nothing changes (Gibbs). |
| RUBBER_BAND_WARMS | A chain of 20 tethers of 1 nm with beads of 10 m_Ar in a gas at 273.15 K, stretched quickly to 80% of its full length: the gas and chain warm by the work done; at a fixed small extension the stiffness rises from 7.54 × 10⁻⁴ to 1.030 × 10⁻³ N m⁻¹ when the gas is heated to 373.15 K, and under a fixed load the heated chain contracts (Gough and Joule, D12.23, D12.24). |
| HEAT_FLOWS_DOWNHILL | A channel between a thermal wall at 400 K and one at 200 K: a steady profile, nearly linear (Fourier's law); the heat current read from the ledger, the conductivity beside kinetic theory's estimate; the Laws table names the open system. |
| POINCARE_RECURRENCE | Three discs in a box five diameters wide come back within 0.1 σ of their start during the run (`watch_return`); the explainer scales the wait to 100 discs, 16¹⁰⁰ times longer for one cell of a 4 × 4 grid. |
| FERMI_PASTA_ULAM_TSINGOU | 32 masses with fixed ends on Tier 9's springs with a quadratic term (α = 1/4, to verify; question Q8), all the energy in mode 1: it spreads to a few modes and comes back, all but about 3% after 157 periods of mode 1 (10 366 time units with k = m = 1, the period 66.02): no equipartition without mixing (D12.21). |
| DENSE_GAS | 400 discs at η = 0.3: Z = 2.064 by Henderson's formula against 1.6 at first order and 1 for the ideal gas; sound at 680.2 m s⁻¹ against 337.2. |
| KAPPLERS_MIRROR | Stretch: a heavy disc on a Tier 9 spring among argon-like discs holds ⟨½ k_s x²⟩ = ½ k T along each axis, whatever the spring's stiffness (Kappler's mirror, D12.26, unverified). |
| ATOMS_FALL_BY_THEIR_SPEED | Stretch: MILLER_KUSCH_BEAM's atoms fly 2 m (chosen) in the Earth's pull and fall g L²/(2v²), 0.185 mm at the beam's peak speed: gravity sorts the speeds (Estermann, Simpson and Stern, D12.15). |

## The lesson

Tier 12's notes are a chapter of the book the owner asked for: rigorous, illustrated from runs, with applets where they
help, undergraduate to graduate, in the structure of STYLE.md (the story, then each law's why, what if and numbers,
then the reference material). Every figure is drawn from the engine's numbers, and every preset the chapter names is
linked.

**The story.** Two hundred charged discs, each with a perfect trajectory. What is their temperature, and how hard do
they push on the walls? Tier 11a can follow them, kick by kick, and cannot answer. Boyle answered for air in 1662 with
a bent tube and some mercury; the engine's own ranges say that the trajectories it can prove last ten collisions each.
The chapter earns a new way to read the same motion.

**The sections, each a why, a what if and its numbers.**

1. *Two hundred perfect trajectories.* 11a's gas, Boyle's question, the predictability horizon. Figure: ten windows
   of 11a's wall impulses, scattered. ([The charged gas](preset:CHARGED_GAS_HAS_A_TEMPERATURE))
2. *Pressure is momentum delivered.* The derivation, the hail of kicks, a force that arrives with each collision.
   Applet: the window's length on a slider, the scatter falling as √(4/(π R τ)). (PRESSURE_IS_A_HAIL_OF_KICKS)
3. *Temperature is shared energy.* Maxwell's collision argument, worked; the kelvin; equipartition. Figure: two
   species' mean energies meeting. (EQUIPARTITION_HEAVY_AND_LIGHT)
4. *Maxwell's law, and the finite gas's own.* The symmetry argument; the shell of fixed energy; χ²; Miller and
   Kusch's beam; Boltzmann's H. Applet: the histogram filling, each reference toggled, the verdicts moving.
   (MAXWELL_BOLTZMANN_FROM_ONE_SPEED, THE_SHELL_BEATS_MAXWELL, MILLER_KUSCH_BEAM)
5. *The gas laws as limits.* Boyle, Gay-Lussac, Regnault; the virial theorem; hard discs; the zero of temperature.
   Figures: P A against N k T at three densities; Boyle's table against his hypothesis and against the engine.
   (IDEAL_GAS_LAW, BOYLES_J_TUBE, GAY_LUSSACS_FLASK, DENSE_GAS)
6. *Heat is energy.* Joule's paddle and his null result for free expansion; the caloric theory's prediction beside
   his; the ledger. (JOULES_PADDLE_WHEEL, JOULES_FREE_EXPANSION)
7. *Sound, from molecules.* Adiabatic compression from a moving wall; Newton against Laplace, in the engine and in
   the air of 1708 and 1822; Tier 9's chain with molecules for springs; the rigid body as the infinite speed of sound;
   γ for one, three and five quadratic terms, and the vibration that takes no share. Applet: the space–time view with
   Newton's and Laplace's lines. (NEWTON_AGAINST_LAPLACE, MONATOMIC_GAMMA, GAS_SPRINGS_IN_A_CHAIN,
   ROD_AGAINST_GAS_COLUMN, PISTON_SLOW_AND_SLAMMED)
8. *The random walk that counted molecules.* Einstein's relation; Perrin's atmosphere and his displacements; the
   two-dimensional tail. Figures: ⟨Δr²⟩ against t; Perrin's counts against the predicted fall.
   (EINSTEINS_RELATION, PERRINS_ATMOSPHERE, ATMOSPHERE_IN_A_BOX)
9. *Entropy is a count.* S = k ln W; the grid; free expansion; mixing and Gibbs's identical gases; Liouville and the
   fine-grained count. Applet: arrangements of four discs in two cells counted by hand, then 100 in 16.
   (TWO_GASES_MIXING, RUBBER_BAND_WARMS)
10. *The arrow of time.* Loschmidt's objection; Boltzmann's answer; the predictability horizon; reversal at 3 and at
    30 collisions per disc; the exact lattice; recurrence. Applet: the moment of reversal on a slider, the
    predictability meter beside it. (ENTROPY_AND_THE_ARROW, GAS_RUN_BACKWARDS, EXACT_REVERSAL, POINCARE_RECURRENCE)
11. *Demons.* Maxwell's by fiat; Smoluchowski's of matter; Szilard's engine; Landauer's price and Bérut's
    measurement. (MAXWELLS_DEMON_BY_FIAT, SMOLUCHOWSKIS_TRAPDOOR, SZILARD_ENGINE)
12. *Where equipartition ends.* FPUT's chain; Dulong and Petit against diamond; air's γ and its frozen vibration;
    electrons faster than light. Each failure is the next tier's reason to exist: 13b, and the quantum line.
    (FERMI_PASTA_ULAM_TSINGOU, DULONG_AND_PETIT, HOT_ELECTRON_GAS)

**What if.** Discs that pass through each other: no Maxwell. A demon by fiat: the second law falls, flagged. Exact
arithmetic: the arrow of a reversed run disappears. A rigid rod for a gas: the push arrives at once. A chain that
does not mix: no equipartition.

**The numbers.** 893 kicks a nanosecond; 337.20 and 351.09 m s⁻¹; 1.139 ns against 1.611; 9.6 collisions; 2⁻¹⁰⁰ =
7.89 × 10⁻³¹; 250.69; N ln 2 = 277.26; √10 = 3.162; 1.0160 m and 49.11 μm; k T ln 2 = 2.871 × 10⁻²¹ J; 3R = 24.943
J mol⁻¹ K⁻¹; 5.16%.

**The data.** Boyle's table running 1% above his hypothesis; Gay-Lussac's 137.50 and Regnault's fifty measurements;
Joule's 890 and 772.692; Derham's 1142 ft s⁻¹ and the Paris cannon's 340.8 m s⁻¹; mercury vapour and argon at 5/3,
and argon's sound measuring R to 1.7 parts in 10⁶; Miller and Kusch's thallium; Perrin's grains; Dulong and Petit's
thirteen elements and Weber's diamond; Bérut's bit; Bertozzi's electrons. Each beside the model's prediction, and
each place the model ends named.

**Guide page.** `docs/guide/pages/tier12_molecules.html`, "How molecules make a pressure, a temperature and an arrow",
built by `tools/build_guide.py` as a local file: the meeting time of two discs worked by hand with ranges, the
cancellation of the textbook root and the stable form; a gauge's kicks and their scatter; a sound front from a run,
with Newton's and Laplace's lines; arrangements counted by hand, four discs in two cells, then 100 in sixteen; an
error's growth collision by collision from λ/σ = 13.9 to the diameter at 9.6; the χ² tail's closed form at 20 degrees
of freedom and the two thresholds.

**Notes and walkthrough.** `docs/tier_notes/tier12.md`, the chapter above with its reference material (the
assumptions table, the measured results, what was left out, the departures from the spec, the triggers to leave, the
concept-to-code table, the literature); `docs/walkthrough/tier12.md`, preset by preset, every number worked by hand
beside the sandbox's.

**Literature.** † marks what the overview checked when it was written; the rest is checked when the notes are
written, and a page or lecture number marked "to verify" is read before it is cited.

- L. Susskind, *Statistical Mechanics: The Theoretical Minimum*, Stanford Continuing Studies (2013), full video:
  Lecture 1 † (entropy and conservation of information), 2 † (temperature), 3 † (maximizing entropy), 4 † (the
  Boltzmann distribution), 5 † (the pressure of an ideal gas), 7 † (entropy against reversibility), 8 † (entropy,
  reversibility and magnetism); Lectures 6, 9 and 10, titles to verify.
- MIT 8.333, *Statistical Mechanics I: Statistical Mechanics of Particles* (M. Kardar), Fall 2013, video: the
  lectures on kinetic theory (Liouville's theorem, the BBGKY hierarchy, Boltzmann's equation, the H-theorem) and on
  classical statistical mechanics (the microcanonical ideal gas, Gibbs's paradox, the canonical ensemble), as the
  rigorous cross-check; lecture numbers to verify against the course's listing. M. Kardar, *Statistical Physics of
  Particles* (Cambridge, 2007), the chapters on the kinetic theory of gases and classical statistical mechanics.
- MIT 8.044, *Statistical Physics I*, lecture notes (notes only, per the spec): probability, the microcanonical
  ensemble, the ideal gas, the heat capacity of solids; the term's edition chosen when the notes are written.
- MIT 8.01 Fall 1999 (W. Lewin), Lecture 33 † (kinetic gas theory, the ideal gas law, the isothermal atmosphere).
- R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, Vol. I, ch. 39 to 46 † (the kinetic
  theory of gases, the principles of statistical mechanics, the Brownian movement, applications of kinetic theory,
  diffusion, the laws of thermodynamics, illustrations of thermodynamics, ratchet and pawl).
- The history, the register D12.1 to D12.27, and, from memory and to verify: R. Clausius, *Ann. Phys.* 100, 353 (1857)
  (the kinetic theory's first speeds) and 1870 (the virial theorem); J. C. Maxwell, *Phil. Mag.* 19, 19 and 20, 21
  (1860), *Phil. Trans.* 156, 249 (1866) (viscosity) and 157, 49 (1867); L. Boltzmann, *Wiener Berichte* 66, 275
  (1872) (the H-theorem) and 76, 373 (1877) (the counting); E. Zermelo, *Ann. Phys.* 57, 485 (1896); M. von
  Smoluchowski, *Phys. Z.* 13, 1069 (1912); L. Szilard, *Z. Phys.* 53, 840 (1929); R. Landauer, *IBM J. Res. Dev.* 5,
  183 (1961); C. H. Bennett, *Int. J. Theor. Phys.* 21, 905 (1982).
- Methods: B. J. Alder and T. E. Wainwright, *J. Chem. Phys.* 31, 459 (1959), and *Phys. Rev. A* 1, 18 (1970) (the
  long-time tails); Ya. G. Sinai, *Russ. Math. Surveys* 25, 137 (1970); N. S. Krylov, *Works on the Foundations of
  Statistical Physics* (Princeton, 1979); D. Levesque and L. Verlet, *J. Stat. Phys.* 72, 519 (1993) (the reversible
  lattice gas); D. C. Rapaport, *The Art of Molecular Dynamics Simulation*, 2nd ed. (Cambridge, 2004), the chapter on
  step potentials and events; H. Flyvbjerg and H. G. Petersen (1989); D. Henderson (1975); N. F. Carnahan and K. E.
  Starling (1969); H. Robbins (1955); P. S. Epstein (1924).
- Secondary: S. G. Brush, *The Kind of Motion We Call Heat* (North-Holland, 1976); H. S. Leff and A. F. Rex, *Maxwell's
  Demon 2* (IOP, 2003); J. L. Lebowitz, "Boltzmann's entropy and time's arrow", *Physics Today* 46(9), 32 (1993);
  G. Gallavotti (ed.), *The Fermi–Pasta–Ulam Problem: A Status Report* (Springer, 2008).

## Commits, in order

Each commit starts from a failing test, written before the code, and carries CLAUDE.md's message. Roles as in the
overview: the engine (E), the simulation (S), the sandbox (V), the presets (P), the notes, walkthrough and guide (D),
and a data role (R). A re-opening of an earlier tier is its own commit, before the commit that needs it.

| # | Role | Commit title | The failing test or the check that opens it |
|---|---|---|---|
| 1 | R | `tier12: the thermal dataset, each figure traced to its source` | `simulation/datasets/thermal.py`; a test that every figure has a `Source` with its table or page. Boyle's other rows, Joule's series, Regnault's coefficients, Miller and Kusch's temperatures and points, and Perrin's pages are traced first (question Q13); what cannot be traced stays out and is said in the notes |
| 2 | E | `tier0: the kelvin, a fifth base dimension` | k times a temperature is an energy; the architecture test's `REOPENED` entry |
| 3 | E | `tier12: temperature and pressure read from a run` | 11a's trigger passes (its marker removed); the walls' pressure agrees with the virial prediction |
| 4 | E | `tier12: block averages, standard errors and the verdict at 3σ and 5σ` | a correlated series of known variance gives back its error; the trigger's pressure carries one |
| 5 | E | `tier12: the earliest meeting of two discs, proven` | head-on discs meet at the calculator's moment; a grazing pair is decided on its ranges; a close pair keeps its digits |
| 6 | E | `tier12: a heap of events written in the engine` | 10⁴ events pushed in a seeded order come out in time order |
| 7 | E | `tier12: a gas of hard discs stepped from collision to collision` | two discs in a box: every collision equals Tier 4's `elastic`; the energy proven over 10⁴ events; Tier 7's stepped gas within \|Δv\| dt a collision |
| 8 | E | `tier12: cells, for a gas of hundreds` | 400 discs give the same events with cells and without |
| 9 | E | `tier12: walls on paths and free pistons` | a box halved by a piston at 1 m s⁻¹ ends at 546.30 K within its declared error |
| 10 | E | `tier12: thermal walls drawing from the simulation's stream` | a gas at 200 K between walls at 300 K reaches 300 K; `engine/` imports no `random` |
| 11 | E | `tier12: the speed distribution, the shell of fixed energy and the χ² test` | MAXWELL_BOLTZMANN_FROM_ONE_SPEED's χ² ≤ 42.08 against the shell |
| 12 | E | `tier12: equations of state for hard discs and spheres` | the slope 1.0413 at η = 0.02 agrees with Henderson's Z and disagrees with 1 |
| 13 | E | `tier12: each disc's range through its collisions, and the horizon` | the predictability reaches zero between 7 and 13 collisions per disc at η = 0.02, beside the estimate 9.6 |
| 14 | E | `tier12: entropy by counting on a coarse grid` | the spec's third scenario: ln W rises and levels; the reversal at 30 collisions per disc does not return |
| 15 | E | `tier12: the lattice gas, reversible exactly` | 10⁴ steps out and 10⁴ back return every disc, bit for bit |
| 16 | E | `tier12: earliest roots by interval bisection, for flaps, paddles and springs` | a disc meets a turning flap, and a disc on a spring, at the proven moment |
| 17 | E | `tier12: kinetic estimates: free path, collision rate, drag and the horizon` | the measured collision rate agrees with ν at η = 0.02 within Henderson's contact factor |
| 18 | E | `tier12: Einstein's relation, the drag and the diffusion measured apart` | D ζ agrees with k T |
| 19 | E | `tier12: equipartition counts and the heat capacity of a crystal` | a triangular crystal of 256 atoms holds 2 k per atom |
| 20 | E | `tier12: ensembles from recorded seeds` | the sound pulse's arrival with its standard error across 20 seeds |
| 21 | E | `tier12: tethers, for a chain of beads` | a chain's tension at a fixed extension rises in the ratio of the temperatures |
| 22 | E | `tier9: a spring with a quadratic term, for FPUT's α chain` (question Q8) | FPUT's chain returns to its first mode |
| 23 | E | `tier8: a path made of stretches, for a piston that moves and stops` (if Tier 8 lacks one) | a piston stops at the end of its stretch |
| 24 | E | `tier12: the engine's assumptions A12.1 to A12.22` | `tests/test_tier12_assumptions.py`, in the form of `tests/test_tier5_assumptions.py`, finds each enforcer citing its id |
| 25 | S | `tier3: the energy account books work by moving walls and heat through walls` | the paddle's work equals the gas's gain in the ledger |
| 26 | S | `tier5: the laws gain the second law, read statistically` | the fiat demon breaks it; the free expansion keeps it |
| 27 | S | `tier12: gases, walls, gauges, crystals and demons in the Scene` | each call of the Scene table, with A12.23 to A12.30, the readings and the telemetry entries |
| 28 | S | `tier12: ensembles in the simulation, each seed recorded` | `run_ensemble` reproduces a reading from its seeds |
| 29 | V | `tier12: the speed histogram, the gauge, the entropy and predictability meters and the space-time view` | `tools/screenshot.py sandbox` on each acceptance preset |
| 30 | P | `tier12: the spec's presets and the trigger's` | the four, each explainer's numbers read from runs (`tools/run_preset.py`) |
| 31 | P | `tier12: Boyle, Gay-Lussac and Joule against their own tables` | the explainers' evidence rows |
| 32 | P | `tier12: sound from molecules: Newton against Laplace, the monatomic γ, the rod and the chain of gas springs` | the arrival at 1.139 ns |
| 33 | P | `tier12: beams, atmospheres, Einstein's relation and Dulong and Petit` | the explainers' evidence rows |
| 34 | P | `tier12: …`, two or three inventive presets a commit | each with its explainer |
| 35 | D | `tier12: the notes`, `tier12: the walkthrough`, `tier12: a guide to how molecules make a pressure and an arrow`, the README's status and the window's title | `tests/test_tier12_notes.py`; `tools/style.py scan` |
| 36 | E | `tier12: a hot electron gas has electrons faster than light` | Tier 13b's trigger, a strict expected failure |
| 37 | E | `tier12: diamond holds an eighth of 3R at 222 K` (question Q11) | Tier 14d's trigger, a strict expected failure |

## Risks

1. **Run time.** An event costs some ten to twenty predictions of about twenty Quantity operations each, 0.4 to
   0.8 ms. MAXWELL_BOLTZMANN_FROM_ONE_SPEED (about 2 × 10⁴ events) runs in some ten seconds; NEWTON_AGAINST_LAPLACE's
   ensemble (1762 discs, 75 collisions each, 20 seeds, about 2.6 × 10⁶ events) in half an hour with ranges, two
   minutes in binary64 past the horizon; THE_SHELL_BEATS_MAXWELL needs about 2 × 10⁷ events, some seven minutes in
   binary64. Mitigation: question Q4; precomputed runs saved with their seeds for the long presets (question Q16).
2. **The horizon is short.** At η = 0.02 a disc's place is proven for about ten collisions, 0.15 ns. Most of what the
   sandbox shows is statistical, and the readings must say so plainly.
3. **Correlated samples.** χ² and the standard errors assume independent draws. Snapshots spaced past the correlation
   time and block averages handle it; an ensemble across seeds checks it. A test that passes on one seed is run on
   five, each seed recorded.
4. **Two dimensions' long tails.** A tracer's diffusion and a gas's heat conduction both carry the 1/t tail in a
   plane, so D and the conductivity grow slowly with the run and the box (Alder and Wainwright, 1970).
   EINSTEINS_RELATION and HEAT_FLOWS_DOWNHILL state their windows and box sizes, and the three-dimensional runs are the
   check.
5. **Reproducibility across machines.** `math.log` and `math.cos` come from the platform's library and need not round
   alike everywhere, so a thermal wall's seeded run is reproduced bit for bit on one machine and statistically on
   another. Bit-for-bit claims (EXACT_REVERSAL, the cells test) avoid those functions.
6. **Grazing events.** A disc that grazes a turning flap gives a near-double root, where the interval Newton test
   fails: the bisection narrows to its tolerance and the event is declared undecided (A12.4).
7. **Unverified data.** Fetches were blocked and the session's search budget ran out while the register was being
   checked; about half its figures are partly verified. Until they are traced, presets that use them carry "to read".
8. **Verdicts on historical tables.** With `quoted()` uncertainties, Boyle's and Gay-Lussac's rows "disagree" with
   laws they confirmed (question Q2).
9. **The trigger's numbers.** Like charges in 11a's box hold about fifty times their kinetic energy as Coulomb energy
   at the draft's numbers (question Q6).
10. **Space views.** The sandbox draws planes; a gas in space is a projection, and its presets live by their readings.
11. **Slow equilibria.** PERRINS_ATMOSPHERE's grains need about a second of simulated time and some 10⁶ events to
    settle; ATMOSPHERE_IN_A_BOX likewise.

## Decisions for the owner

| Id | Question | Recommendation |
|---|---|---|
| Q1 | The threshold of a statistical verdict: the draft's significance of 0.01, or A0.40's 3σ and 5σ as tail probabilities | A0.40's: agrees at p ≥ 2.70 × 10⁻³, disagrees below 5.73 × 10⁻⁷, so every verdict in the project reads alike |
| Q2 | A historical table with no printed uncertainty: `quoted()` puts Boyle's compressed rows 7.4σ and 8.0σ from his own hypothesis | keep `quoted()` in the dataset, as DATA.md says; beside it show an uncertainty estimated from the table's own scatter about its author's hypothesis, labelled so; the lesson explains the gap |
| Q3 | Gases in space (three axes) for the comparisons with real gases: γ = 5/3, the beam, Dulong and Petit in space | yes: the axes are a configuration choice (the spec's A2), and real gases are three-dimensional |
| Q4 | Past the predictability horizon, continue in binary64 with each collision's rounding bounded for the energy alone | yes, the readings naming the mode |
| Q5 | The event-driven stepper, a departure from the spec's "diagnostics over the existing World" (overview, D15) | accept, with the equality tests against Tiers 4 and 7 |
| Q6 | The trigger's charged gas: its box, speeds, charges and seed | ask 11a for a box of 10 μm, 1 km s⁻¹, seed 12 and a charge of 10⁻¹⁹ C, which makes the Coulomb energy about half the kinetic (0.53 at these numbers), so both terms of the virial pressure show |
| Q7 | Interval bisection for turning flaps, paddles and springs (`roots.py`), or paddles that only translate | bisection: it brings Smoluchowski's flap, Joule's turning paddle and Kappler's spring with one proven method |
| Q8 | FPUT with a quadratic force (re-opening Tier 9) or with Tier 9's cubic term as it stands | the quadratic, FPUT's first runs, once α = 1/4 is verified in LA-1940 |
| Q9 | The demon by fiat | keep it, flagged in every reading, beside Smoluchowski's trapdoor and Szilard's engine |
| Q10 | The lost ranges drawn (faint circles, then dashed at the estimated growth) or hidden | drawn: they show where proof ends |
| Q11 | Write the quantum line's triggers at Tier 12's close (diamond; the cavity's modes with 11c) | diamond yes, if `docs/plans/beyond_tier_13.md` is adopted; the black body with 11c's agent |
| Q12 | The argon-like discs' diameter: 0.34 nm chosen, or argon's hard-sphere diameter from its viscosity, once sourced | chosen and labelled for the plane; a sourced diameter for the gases in space |
| Q13 | Who traces the unverified data | an agent with access to Gallica, archive.org and the publishers, first Boyle's rows, Joule's 1850 series, Miller and Kusch, Perrin's pages and Regnault's coefficients |
| Q14 | Temperature in kelvins as a fifth base dimension (overview, D14) | accept |
| Q15 | Real gases' attraction (Regnault's departures, Andrews's critical point, van der Waals) | leave to a later tier opened by that data; Tier 12's lesson names it as the model's edge |
| Q16 | The run-time budget per preset (the overview's 2 minutes) | keep it; the sound ensemble and THE_SHELL_BEATS_MAXWELL ship as precomputed runs with their seeds |

## The triggers to leave

**The spec's, to Tier 13b.**
`tests/test_tier12_hot_electron_gas.py::test_no_electron_in_a_hot_gas_moves_faster_than_light`. An electron gas at
10⁹ K, where k T/(m c²) = 0.1686: by Tier 12's Maxwell–Boltzmann in a plane, a fraction
e^(−m c²/2kT) = e^(−5.9299 × 10⁹ K/(2 × 10⁹ K)) = 5.16% of the electrons move faster than light, 11.5% in space. The
test draws 10⁴ electrons from seed 1 and asserts that none moves faster than c; it fails with about 516. Nothing in
the model knows that c is a limit, and Bertozzi measured that it is (D12.25). Tier 13b's plan opens on this test.

**The quantum line's, if the owner adopts `docs/plans/beyond_tier_13.md`.**
`tests/test_tier12_diamond_heat_capacity.py::test_diamond_at_222_k_holds_an_eighth_of_three_r`. Tier 12's crystal
holds 3R = 24.943 J mol⁻¹ K⁻¹ at every temperature; Weber's diamond holds 3.19 J mol⁻¹ K⁻¹ at 222.4 K, 12.8% of it
(D12.20). The test asks the classical crystal for diamond's heat capacity at 222.4 K and fails: Tier 14d's trigger.
The second, the cavity whose modes each hold k T so that the energy grows without bound (Rayleigh and Jeans), is
written with 11c's grid as Tier 14a's second trigger.
