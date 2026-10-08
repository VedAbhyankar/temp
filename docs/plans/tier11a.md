# Plan: Tier 11a, charge, static fields and the Lorentz force

Part of `docs/plans/tier11.md`, the index of Tier 11's four sub-tiers. Package `engine/tier11a_charge/`. Written on
2026-10-06 from the 11a section of the draft (`docs/plans/tier11.md` on `wip/plans-tiers-8-13`), in the form of the
finished Tier 8 plan, against Tier 5's environment (`engine/tier5_gravitation/fields.py`, `calculus.py`), Tier 10's
plan (its trigger, `docs/plans/tier10.md`) and the measured-data convention of `docs/DATA.md` (A0.40, on branch
`wip/tier7-contacts`). Assumption ids A11.1 to A11.18 (the index fixes the ranges); data ids D11a.n.

## In one paragraph

Tier 10 has no charge. Two pith balls given 50 nC each hang straight down on their threads, where Coulomb's law
spreads them to 7.5499° and 0.131389 m apart; and two particles leaving one place with opposite velocities curve to
the same side under every Lagrangian L = T − U(q) of Tier 10, where a magnetic field curves them to opposite sides.
11a adds charge as a property of a body and the ampere as a base dimension; Coulomb's law, written as a near-duplicate
of Tier 5's gravitation on purpose; the electric field and its potential; the magnetic field of wires, loops and
magnets by the Biot–Savart law, and as the curl of a vector potential by Tier 5's dual numbers; the force and torque
on a magnet; the Lorentz force, the first force whose direction depends on the velocity; and the Boris step, whose
discrete orbit in a uniform magnetic field is known in closed form, so its error in phase and in radius is proven.
Every field is that of the sources where they are now (A5.1 carried to electromagnetism, relaxed at 11c), and the
lesson sets each law beside the measurement that first fixed it: Coulomb's torsion balance, Cavendish's hollow
sphere, Ørsted's needle, Thomson's cathode rays, Millikan's drops, Geiger and Marsden's counts.

## The trigger, against what was measured

### What Tier 10 does

`tests/test_tier10_charged_pith_balls.py`, Tier 10's last commit (its plan, *The trigger to leave*), in two tests:

- `test_two_charged_pith_balls_on_threads_hang_apart`. Two 1 g balls hang from one point on 0.5 m threads (Tier 8's
  distance joints) in the Earth's pull, g = 9.82022 m/s² (`scene.set_planet("earth")`). Each is given 50 nC. At
  equilibrium each thread makes an angle θ with the vertical where the thread's pull balances the weight and the
  push: tan θ = F/(m g), F = k q²/d², d = 2 L sin θ. So θ is the root of tan θ sin² θ = k q²/(4 L² m g) =
  2.28802 × 10⁻³. The left side rises strictly on (0, π/2), so the root is unique, and bisection with ranges brackets
  it: θ = 7.54988°, d = 0.131389 m, F = 1.30155 mN. Tier 10 has no charge: `scene.set_charge(ball, …)` raises
  `AttributeError`, and the balls hang straight down.
- `test_two_particles_leaving_one_place_in_opposite_directions_curve_to_opposite_sides`. Any L = T − U(q) gives both
  particles the force −∇U at their shared starting place, so their paths bend the same way. In a magnetic field they
  bend opposite ways. A force that depends on the velocity and does no work has no potential U(q).

The second test is the sharper one, and 11a answers it in Tier 10's own terms: the Lorentz force does have a
potential, one that depends on the velocity, U = q φ − q v · A, and Tier 10's Euler–Lagrange machinery, given
L = ½ m v² − q φ + q v · A, returns m a = q(E + v × B) (commit 15). The trigger's failure was the absence of A.

The pull's variation across the 0.131 m between the balls is 2.0 × 10⁻⁸ of g (A5.28's bound, g d/R), far below the
ranges the test asks.

### What nature does: the register of measured data

Every figure below is named with its source. "Verified" says what was checked while this plan was written, on
2026-10-06, with web search alone: every fetch of a primary or secondary page (Gallica, archive.org, Wikipedia,
tekstnet.dk, MIT, DESY, Project Gutenberg, chemteam.info) was blocked by the environment, and the session's search
budget ran out before the last items were reached. A figure marked unverified stays out of `simulation/datasets/`
until it is read in the printed source (DATA.md: a number that cannot be traced to a source is left out).

| Id | Figure, as the source gives it | Source | Uncertainty stated | Verified | Used by |
|---|---|---|---|---|---|
| D11a.1 | Three trials with like charges on the torsion balance: at a separation of 36° the torsion 36°; turning the micrometer 126° brings the balls to 18°, a torsion of 144°; turning it 567° brings them to 8½°, a torsion of 576° | C.-A. Coulomb, "Premier mémoire sur l'électricité et le magnétisme", *Histoire de l'Académie Royale des Sciences, année 1785* (printed 1788), pp. 569–577; the inverse square stated on p. 574 | none | the three trials, the micrometer's 126° and 567°, and p. 574 (the printed total 576°), read from the scan (Internet Archive histoiredelacad85hist, leaf n767) on 2026-10-08; the volume's printing year and page range from the scan | COULOMBS_TORSION_BALANCE |
| D11a.2 | The exponent of the electric force differs from 2 by less than 1/50 | H. Cavendish, 1772–73, unpublished; printed in J. C. Maxwell (ed.), *The Electrical Researches of the Honourable Henry Cavendish* (Cambridge, 1879) | the bound itself | from I. Falconer, "No actual measurement … was required: Maxwell and Cavendish's null method for the inverse square law of electrostatics", arXiv 1608.01520 | CAVENDISHS_SHELL |
| D11a.3 | The same, less than 1/21600 | J. C. Maxwell with D. MacAlister, in the same volume (1879) | the bound | the same | CAVENDISHS_SHELL |
| D11a.4 | \|δ\| < 2 × 10⁻⁹ in 1/r^(2+δ), two concentric shells, the outer driven at 3 kV and 2 Hz | S. J. Plimpton and W. E. Lawton, *Phys. Rev.* 50, 1066 (1936) | the bound | the bound, the shells and the drive, from search summaries | CAVENDISHS_SHELL |
| D11a.5 | δ = (2.7 ± 3.1) × 10⁻¹⁶ | E. R. Williams, J. E. Faller and H. A. Hill, *Phys. Rev. Lett.* 26, 721 (1971) | ± 3.1 × 10⁻¹⁶ | the figure, from a search summary | CAVENDISHS_SHELL; the lesson |
| D11a.6 | Photon mass m_γ < 1 × 10⁻¹⁸ eV (a reduced Compton wavelength of about 1.3 AU), from the magnetohydrodynamics of the solar wind to Pluto's orbit | Particle Data Group listing, citing D. D. Ryutov, *Plasma Phys. Control. Fusion* 49, B429 (2007) | the bound | the limit and its origin, from the PDG listings' summaries; the journal reference from memory | the lesson: what δ = 0 means |
| D11a.7 | With the wire within three-quarters of an inch of the needle, the needle's declination is about 45°; farther away the angle diminishes | H. C. Ørsted, *Experimenta circa effectum conflictus electrici in acum magneticam* (Copenhagen, 21 July 1820), in its English translation | none | the passage, from a search summary of the translation; the battery's description unread | OERSTEDS_NEEDLE |
| D11a.8 | The force of a long straight current on a magnetic pole falls as the reciprocal of the distance, at right angles to the wire and to the perpendicular from it | J.-B. Biot and F. Savart, read to the Académie on 30 October 1820, *Annales de chimie et de physique* 15, 222 (1820) | none | the finding, from search summaries; the date and the printing from memory; no figures traced | WIRE_FIELD_FALLS_AS_ONE_OVER_R; the lesson |
| D11a.9 | Parallel currents attract, opposed currents repel; equilibrium (null) experiments fix the force between current elements | A.-M. Ampère, *Mémoire sur la théorie mathématique des phénomènes électrodynamiques, uniquement déduite de l'expérience* (1826, printed 1827) | (null experiments: no figure) | **unverified** (from memory) | PARALLEL_CURRENTS_ATTRACT; the lesson |
| D11a.10 | m/e of cathode rays the same whatever the gas and the cathode's metal, about a thousandth of the hydrogen ion's; two methods (a thermal method and electric and magnetic deflection) | J. J. Thomson, "Cathode Rays", *Phil. Mag.* (5) 44, 293–316 (1897) | to read | the citation and the finding; the tables' values **unread** | THOMSONS_TUBE |
| D11a.11 | e = (4.774 ± 0.009) × 10⁻¹⁰ esu | R. A. Millikan, "On the elementary electrical charge and the Avogadro constant", *Phys. Rev.* 2, 109–143 (1913) | ± 0.009 × 10⁻¹⁰ esu | the figure, its uncertainty and the citation, from search summaries (APS News, the paper's reprint) | MILLIKANS_OIL_DROPS |
| D11a.12 | Scintillations N against the angle φ, gold and silver foils, 5° to 150°: gold at 150°, N = 33.1, N sin⁴(φ/2) = 28.8; at 37.5°, N = 3300; at 15°, N sin⁴(φ/2) = 38.4 | H. Geiger and E. Marsden, "The laws of deflexion of α particles through large angles", *Phil. Mag.* (6) 25, 604–623 (1913), Table II | none printed | the three entries, from search summaries; the rest of the table **unread**, and the gold count at 15° given as 105 400 by one summary, which is silver's (105 400 × sin⁴ 7.5° = 30.6) | RUTHERFORD_GOLD_FOIL |
| D11a.13 | μ₀ = 1.25663706212(19) × 10⁻⁶ N A⁻²; m_e = 9.1093837015(28) × 10⁻³¹ kg; m_p = 1.67262192369(51) × 10⁻²⁷ kg; m_α = 6.6446573357(20) × 10⁻²⁷ kg; e/m_e = 1.75882001076(53) × 10¹¹ C/kg | CODATA 2018: E. Tiesinga, P. J. Mohr, D. B. Newell and B. N. Taylor, *Rev. Mod. Phys.* 93, 025010 (2021) | as given | **unverified** here (from memory); checked against NIST's table when `simulation/datasets/codata.py` is written. CODATA 2022 gives μ₀ = 1.25663706127(20) × 10⁻⁶ N A⁻², also from memory (question Q3) | every scene |
| D11a.14 | The geomagnetic field at Copenhagen in 1820, horizontal intensity and declination | the historical field model gufm1: A. Jackson, A. R. T. Jonkers and M. R. Walker, *Phil. Trans. R. Soc. A* 358, 957 (2000) | the model's | **unverified** (from memory); no figure read | OERSTEDS_NEEDLE |
| D11a.15 | The viscosity of air at the temperature of Millikan's chamber | to be sourced: Millikan's own value in the 1913 paper, and a modern reference | — | **unsourced** | MILLIKANS_OIL_DROPS |

### What each model predicts beside the data

**Coulomb's three trials.** Two readings of the balance give two predictions. Coulomb read the separation angle as
the distance; the geometry of the balance gives the chord between the balls, 2 ℓ sin(θ/2), and a torque arm of
ℓ cos(θ/2), so the torsion grows as cos(θ/2)/sin²(θ/2) under the inverse square. Trial 1 fixes the scale in both.

| Trial | Separation | Torsion measured | Inverse square, angles as distances | Inverse square, chord and arm | Exponent from trial 1 and this one (chord and arm) |
|---|---|---|---|---|---|
| 1 | 36° | 36° | 36° (the scale) | 36° (the scale) | |
| 2 | 18° | 144° | 144.00° | 145.89° | 1.981 |
| 3 | 8½° | 576° | 645.76° | 656.34° | 1.909 |

Trial 2 agrees with the inverse square to 1.3%. Trial 3 falls 12.2% short of the chord-and-arm prediction. Coulomb
printed 576 for the third trial, four times the second trial's 144. The torsion the law gives at 9°, half of 18°, is also 576 (p. 574, read from the scan). The plan's reading sets the shortfall down to the charge
leaking away during the trial (p. 575 gives the leak's rate; the memoir's words on its cause are not checked here). The source states no
uncertainty. DATA.md's `quoted()`, half a unit of the last printed digit (±0.5° on a torsion of 576°), would put
trial 3 more than a hundred σ from the law, a verdict on the printed digits and on nothing Coulomb measured. The plan
uses `quoted()` alone for no historical figure. It estimates an uncertainty from the trials' own scatter about the
model, labelled "estimated from the scatter about the inverse square": with the scale fitted to all three trials (two
degrees of freedom left), the logarithmic residuals scatter by 7.2%, and trial 3 lies 1.15 such σ below the fitted
law. The estimate is circular by construction (it measures how well three trials agree with one scale, and cannot test
the law beyond that), and the lesson says so. The preset runs Coulomb's leakage as a "what if": each ball keeping
93.68% of its charge, √(576/656.34), brings trial 3 into line.

**The exponent of the inverse square.** The law 1/r^(2+δ), δ = 0 by Coulomb's law (and by a massless photon); a
photon of mass m_γ makes the potential e^(−r/λ)/r, λ = ħ/(m_γ c).

| Experiment | Bound on \|δ\| or the figure | What δ = 1/50 would give inside a charged shell of radius R at R/2 (closed form, below) |
|---|---|---|
| Cavendish, 1773 (D11a.2) | < 1/50 = 0.02 | a field of 3.956 × 10⁻³ k Q/R², pointing inward; the potential at the centre below the shell's by 6.235 × 10⁻³ k Q/R |
| Maxwell and MacAlister, 1877 (D11a.3) | < 1/21600 = 4.63 × 10⁻⁵ | 9.13 × 10⁻⁶ k Q/R² at the bound |
| Plimpton and Lawton, 1936 (D11a.4) | < 2 × 10⁻⁹ | 5.0 × 10⁻¹⁰ k Q/R² at the bound |
| Williams, Faller and Hill, 1971 (D11a.5) | (2.7 ± 3.1) × 10⁻¹⁶ | agrees with δ = 0: 0.87σ |
| Solar wind, 2007 (D11a.6) | m_γ < 10⁻¹⁸ eV: λ > 1.97 × 10¹¹ m = 1.32 AU | a scene of any size the engine holds sees no departure |

Coulomb's law predicts δ = 0 exactly and no field inside the shell; the engine shows the field inside at each bound
(CAVENDISHS_SHELL).

**The charge of the electron.** The SI fixes e = 1.602176634 × 10⁻¹⁹ C exactly since 2019, a definition resting on
later measurements. Millikan's figure, converted at 1 C = 2 997 924 580 esu, is (1.59243 ± 0.00300) × 10⁻¹⁹ C: 0.61%
low, 3.24σ from the definition, "in tension" by DATA.md's verdict. The lesson tells why: the oil-drop method rests on
Stokes's law and the viscosity of air, and the viscosity Millikan used was too low (the later story, the X-ray
measurements of the 1930s that raised e, is to be traced before the lesson tells it).

**The charge-to-mass ratio.** In Thomson's units (grams and electromagnetic units of charge) the ratio today is
m/e = 5.6856 × 10⁻⁸ g/emu, e/m_e = 1.75882 × 10¹¹ C/kg; Thomson's tabulated figures are to be read (D11a.10) and set
beside it with the method each came from.

**Alpha particles on gold.** Rutherford's single scattering from a point nucleus (Phil. Mag. 21, 669 (1911)) predicts
N ∝ 1/sin⁴(φ/2) on a fixed area at a fixed distance: N sin⁴(φ/2) constant. Thomson's atom, its charge spread through
the atom's volume, deflects an α particle by small amounts many times over, and the counts fall as a Gaussian in φ
whose width is of the order of a degree for a thin gold foil: beyond 90° essentially none. The measured gold column's
N sin⁴(φ/2) holds between 28.8 (at 150°) and 38.4 (at 15°) while N itself changes by a factor near 4000 and
1/sin⁴(φ/2) by 2999 (from 1.1487 to 3445.2). The source prints no uncertainty. Two estimates stand beside each other,
each labelled: a count's Poisson spread, √N (33.1 counts: ±17%; 3300: ±1.7%), and the scatter of N sin⁴(φ/2) about
its mean, 14% from the three entries read (to be recomputed from the whole column). The gap between them is itself a
finding: at the small angles the scatter exceeds counting, a sign of the foil's thickness and multiple scattering,
which the lesson discusses. Question Q4 asks the owner to accept both.

| Angle φ | 1/sin⁴(φ/2) | Gold N (D11a.12) | N sin⁴(φ/2) measured | Rutherford: N sin⁴ constant | Thomson's atom |
|---|---|---|---|---|---|
| 150° | 1.1487 | 33.1 | 28.8 | constant | none |
| 37.5° | 93.671 | 3300 | 35.2 | constant | none |
| 15° | 3445.2 | (to read) | 38.4 | constant | none |

**Ørsted's needle.** The needle turns until the wire's field and the Earth's horizontal field B_h balance along it:
tan δ = B_wire/B_h, with B_wire = μ₀ I/(2π d) for a long wire. Ørsted's 45° at three-quarters of an inch (0.01905 m)
says B_wire = B_h there. He measured no current (the ampere is 61 years younger), so the preset solves for the current
that gives 45° with the 1820 field at Copenhagen (D11a.14, once read): with a horizontal field of 1.7 × 10⁻⁵ T,
chosen for illustration, 1.62 A. The model's prediction is then the angle's fall with distance, tan δ = (0.01905 m)/d:
26.6° at twice the distance, 14.0° at four times. "Diminishes" is all the source says.

### How the figures enter

Datasets in `simulation/datasets/`, each figure as `measured(label, value, uncertainty, dimension, source)` with its
`Source` (citation, page or table, URL):

- `electrostatics.py`: `COULOMB_1785` (D11a.1, three trials with no uncertainty: historical statements, set beside
  predictions with no verdict), `INVERSE_SQUARE` (D11a.2 to D11a.6).
- `electron.py`: `MILLIKAN_1913` (D11a.11), `THOMSON_1897` (D11a.10, once read).
- `scattering.py`: `GEIGER_MARSDEN_1913` (D11a.12, once the table is read).
- `codata.py`: the constants (D11a.13), each `measured` with CODATA's standard uncertainty, e and c as `decimal()`
  definitions.

A historical figure printed without an uncertainty never enters through `quoted()` alone: half a unit of its last
digit understates the measurement's scatter, and Tier 12's plan found Boyle's own table "disagreeing" with his law at
7 to 8 σ that way. Where the source gives several readings (Coulomb's trials, Geiger and Marsden's column), the dataset
holds an uncertainty estimated from their scatter about the model, `scatter_estimated(label, values, model, source)`,
labelled so in every verdict; where it gives one figure, the source's own repeated readings are sought, and failing
them the figure is a historical statement shown with no verdict.

Four of these figures are bounds (D11a.2 to D11a.4, D11a.6). DATA.md has no form for a one-sided limit; the plan adds
`upper_limit(label, value, confidence, dimension, source)` and a verdict "allowed" or "excluded" for a prediction
set against it (re-opening of Tier 0's data convention, commit 2; question Q5).

## The physics, and why each law must be so

**Charge.** Rubbed amber and rubbed glass attract each other, and two pieces of either repel: two kinds of charge,
called positive and negative. In every process known, the total is kept: a charge lost here appears there (A11.1).
Millikan's drops carried whole multiples of one charge; the engine lets a body's charge be any number of coulombs and
leaves quantization to the presets, where it is measured (MILLIKANS_OIL_DROPS).

**Why the inverse square.** Draw the field of a charge as lines leaving it, their number fixed by the charge. Through
a sphere of radius r they spread over 4π r², so their density, the field's strength, falls as 1/r². In symbols the
flux of E through any closed surface is the charge inside over ε₀ (Gauss's law), and at each place, div E = ρ/ε₀.
The law's sharpest test is a null one: inside a uniformly charged shell the field is exactly zero when, and only when,
the force falls as 1/r². For a force 1/r^(2+δ), a point charge's potential is r^(−(1+δ))/(1 + δ) times k q, and a
shell of radius R and charge Q has, at a distance r < R from its centre,

    φ(r) = k Q [(R + r)^(1−δ) − (R − r)^(1−δ)] / (2 R r (1 + δ)(1 − δ)),

which is k Q/R at every r when δ = 0, and rises toward the shell when δ > 0. Cavendish connected an inner sphere to
an outer shell, charged the shell, separated them, and found no charge on the inner sphere: the potential inside is
flat, so δ is small (D11a.2 to D11a.5). The engine computes φ(r) in closed form, its field by dual numbers, and shows
the field inside for any δ (CAVENDISHS_SHELL).

**Gravitation's twin.** k q₁ q₂/r² and G m₁ m₂/r² have one geometry: both are the field of a conserved source spread
over the area of a sphere. They differ in three ways: charge has two signs, so like charges repel; the electric force
between two protons is 1.2356 × 10³⁶ times their gravitational pull; and a charge in motion also makes a magnetic
field, where a moving mass's counterpart waits for general relativity. `coulomb_force` is a near-duplicate of
`gravitational_force`, by the spec's rule against a generic inverse-square abstraction before a third such force
exists, and its docstring says so.

**Superposition.** The field of two charges is the sum of their fields (A11.4). Maxwell's equations in vacuum are
linear, so sums of solutions are solutions. The domain ends far beyond any scene the engine holds: quantum
electrodynamics makes the vacuum itself respond near m_e² c³/(e ħ) = 1.32 × 10¹⁸ V/m.

**The field as a thing, and its potential.** E at a place is the force a small test charge at rest there would feel,
per coulomb. A static E has no curl (its circulation round any loop is the work round the loop, which a static
charge distribution cannot supply), so it is the negative gradient of a potential, E = −∇φ, φ in volts. Tier 5's
dual numbers give the gradient exactly within its range, and its curl, computed, agrees with zero (A5.19 carried).

**No stable trap (Earnshaw, 1842).** In empty space φ obeys Laplace's equation, ∇²φ = div(−E) = 0. A function whose
Laplacian is zero equals the average of its values on any sphere around a point, so it has no minimum and no maximum
in empty space: a charge placed among fixed charges sits at a saddle at best. The engine shows it by computing the
Laplacian at the centre of a square of four like charges, zero within its range, with the potential curving up along
the sides and down along the diagonals (EARNSHAWS_SADDLE).

**Currents make a magnetic field.** Ørsted's needle turned beside a current, across the wire's line and the line to
the needle (D11a.7). Biot and Savart found the push on a pole falling as 1/d from a long wire (D11a.8); Ampère found
currents pushing currents (D11a.9). Their summary is the field of a current element I dl,
dB = (μ₀/4π) I dl × r̂/r², a field at right angles to the element and to the line to the place, falling as the
inverse square. Summed along a long wire it gives μ₀ I/(2π d) round the wire: the 1/d of Biot and Savart, from an
inverse square law through the geometry of the line.

**No magnetic charges.** Every source of B is a current: the field lines of a current element are circles round its
line, and they close. So the flux of B through any closed surface is zero, div B = 0 (A11.9). Then B is the curl of
a vector potential, B = curl A, and div B = div curl A = 0 wherever A is twice continuously differentiable: the
equality of mixed partial derivatives that Tier 5 used for curl grad φ = 0, computed here by nested dual numbers.

**The Lorentz force, and why the magnetic part does no work.** A charge feels F = q(E + v × B) (A11.6). The magnetic
part is at right angles to v, so its power, F · v = q (v × B) · v, is zero: a magnetic field turns a charge and keeps
its speed. Why a force should depend on the velocity at all is relativity's answer: what one observer calls a
magnetic force another, moving, calls an electric one (13b's MAGNETISM_FROM_A_MOVING_FRAME). Within 11a the answer is
Lagrange's: the force has a potential that depends on the velocity, U = q φ − q v · A, and the Euler–Lagrange
equation of L = ½ m v² − q φ + q v · A is m a = q(−∇φ − ∂A/∂t + v × curl A). The momentum conjugate to the place is
p = m v + q A, which is the quantity a symmetry keeps: in a uniform B along z written as A = ½ B × r, a turn about the
z axis leaves L unchanged, and Noether's theorem keeps the canonical angular momentum m (x v_y − y v_x) + ½ q B r²,
which the Laws table reads for a charge gyrating off centre.

**Motion in fields: four closed forms, each a why.**

- *The cyclotron frequency is blind to the speed.* In a uniform B a charge moves on a circle of radius
  r = m v⊥/(|q| B), in a time 2π m/(|q| B): a faster charge runs a larger circle in the same time. That is why
  Lawrence's cyclotron can push a charge across one gap at a steady frequency.
- *The drift in crossed fields is blind to the charge and the mass.* In E across B, a charge drifts at E × B/B². A
  frame moving at that velocity sees the electric field E + u × B = 0 (Galileo's change of frame, valid while u ≪ c)
  and a pure B, in which every charge circles: so every charge drifts with the frame.
- *The magnetic mirror.* Where B changes slowly along a field line, the flux through a charge's gyration circle is
  kept, π r² B ∝ m v⊥²/B: μ = m v⊥²/(2B) is an adiabatic invariant. Speed is kept too (no work), so as B grows v⊥
  takes the whole speed, and the charge turns back where B = B₀/sin² α₀, α₀ its pitch angle where B = B₀. A charge
  whose sin² α₀ is below B_min/B_max escapes: the loss cone, 30° for a mirror ratio of 4.
- *Rutherford's sin⁻⁴.* A charge passing a fixed point charge moves on a hyperbola, deflected by φ with
  tan(φ/2) = k q Q/(m v² b), b the impact parameter. The fraction of a uniform beam deflected beyond φ is the area
  π b(φ)², so the number per unit solid angle at φ goes as 1/sin⁴(φ/2).

**The third law fails between moving charges.** A charge moving at v makes, at slow speeds, the field
B = (μ₀/4π) q v × r̂/r² at a place r̂ r away. Take two charges with q₂ at the origin moving along y and q₁ at (−d, 0)
moving along x, toward q₂. q₁'s field at q₂ is zero (v₁ × x̂ = 0), so q₂ feels no magnetic force; q₂'s field at q₁ is
along z, and q₁ feels a magnetic force k q₁ q₂ β₁ β₂/d² along −y. The magnetic forces are neither equal, nor opposite,
nor along the line between the charges, and the two charges' momentum changes with no outside force (Feynman,
*Lectures* Vol. II, ch. 26). 11a states it (A11.13); 11c finds the missing momentum in the field.

**What breaks without each law.** Coulomb's exponent at 2.1: the shell has a field inside, and Cavendish would have
found charge on his inner sphere. A magnetic force with a part along v: a charge in a uniform B speeds up for ever,
energy from nothing, and the Laws table reads energy BROKEN (MAGNETIC_FORCE_DOES_NO_WORK's "what if"). No magnetic
force: no aurora, no cyclotron, no motor. No conservation of charge: div J would not have to equal −∂ρ/∂t, and 11c's
displacement current would have nothing to force it.

## The mathematics

**The ampere.** `Dimension` gains `current` (a re-opening of Tier 0, commit 4). Derived: C = A s; V = kg m² s⁻³ A⁻¹;
T = kg s⁻² A⁻¹; Wb = T m²; H = Wb/A; F = C/V; Ω = V/A. The sandbox prints them by name (P7).

**Constants written once.** e and c are exact (SI 2019). μ₀ is measured (D11a.13) and carries its range. The engine
derives ε₀ = 1/(μ₀ c²) and writes Coulomb's constant as k = (μ₀/4π) c², so that ε₀ μ₀ c² = 1 holds exactly within
the ranges, the care Tier 5 took writing G M once. With CODATA 2018, ε₀ = 8.8541878128 × 10⁻¹² F/m and
k = 8.9875517923 × 10⁹ N m²/C², each with μ₀'s relative range of 1.5 × 10⁻¹⁰.

**The cross product in space** (re-opening of Tier 1, commit 6): a × b = (a_y b_z − a_z b_y, a_z b_x − a_x b_z,
a_x b_y − a_y b_x), each product's rounding counted. In a flat scene a velocity in the plane and B across it give
v × (B ẑ) = B (v_y, −v_x), so the flat product keeps the scalar B of the spec's two-dimensional scenarios.

**Fields of sources.**

- A point charge: φ = k q/r; E = −∇φ by duals, or the law k q r̂/r² (Tier 5's two formulations).
- A straight segment from P₁ to P₂ carrying I, at a place a distance ρ from its line: B has size
  (μ₀ I/(4π ρ))(sin α₂ − sin α₁), α the angles of the ends seen from the foot of the perpendicular, and points round
  the line; its vector potential, along the segment, is (μ₀ I/4π) ln((r₂ + ℓ₂)/(r₁ + ℓ₁)), r the distances to the ends
  and ℓ their projections on the segment. A place within the wire's radius is refused (A11.9).
- A circular loop of radius a: on its axis B = μ₀ I a²/(2 (a² + z²)^(3/2)). Off the axis, with α² = a² + r² − 2 a ρ,
  β² = a² + r² + 2 a ρ, r² = ρ² + z², k² = 1 − α²/β²:
  B_ρ = μ₀ I z [(a² + r²) E(k) − α² K(k)]/(2π α² β ρ) and B_z = μ₀ I [(a² − r²) E(k) + α² K(k)]/(2π α² β)
  (J. Simpson, J. Lane, C. Immer and R. Youngquist, NASA/TM-2013-217919, from memory, and Jackson §5.5; to verify
  before commit 11).
- K and E by Gauss's arithmetic-geometric mean: a₀ = 1, b₀ = √(1 − k²), c₀ = k; a_(n+1) = (a_n + b_n)/2,
  b_(n+1) = √(a_n b_n), c_(n+1) = (a_n − b_n)/2. Then K = π/(2M) (Tier 8's `elliptic.py`) and
  E = K (1 − Σ 2^(n−1) c_n²) (Abramowitz and Stegun 17.6). Since c_(n+1) = c_n²/(4 a_(n+1)), the tail of the sum
  after step N is at most 2^N c_(N+1)² (1 + ε) with ε below the next term's ratio: a proven remainder, added to E's
  range. At k = 0.5: K = 1.6857504, E = 1.4674622.
- A point magnetic dipole m: B = (μ₀/4π)(3 (m · r̂) r̂ − m)/r³, A = (μ₀/4π) m × r̂/r²; the force on another dipole
  m′, F = ∇(m′ · B) by duals; the torque m′ × B.
- A moving point charge at slow speed: B = (μ₀/4π) q v × r̂/r² (11c gives the exact field and its bound).

**The pith balls' calculator.** tan θ sin² θ = k q²/(4 L² m g), solved by bisection on [0, π/2) with ranges: the left
side rises strictly, so each halving keeps the root in its bracket, and the bracket is the proven range. The
small-angle formula d³ = 2 k q² L/(m g) gives 0.131771 m; the exact relation is d³ = (small-angle d)³ cos θ, so the
small-angle d is long by the fraction cos^(−1/3) θ − 1, which lies between (1 − cos θ)/3 and
(1 − cos θ)/(3 cos^(4/3) θ) (the function is convex, and its slope is largest at the smallest cos θ): between
2.890 × 10⁻³ and 2.924 × 10⁻³ here, and it is 2.907 × 10⁻³. A proven bound.

**The Boris step** (J. P. Boris, 1970). With the charge's E and B at x_n and the velocity at half steps:
v⁻ = v_(n−½) + (q E/m)(dt/2); v⁺ = v⁻ rotated about B by the angle θ_B = 2 atan(Ω dt/2), Ω = q|B|/m; then
v_(n+½) = v⁺ + (q E/m)(dt/2) and x_(n+1) = x_n + v_(n+½) dt. The rotation is computed as
t = (q B/m)(dt/2), s = 2 t/(1 + t²), v′ = v⁻ + v⁻ × t, v⁺ = v⁻ + v′ × s, which keeps |v⁺| = |v⁻| exactly in exact
arithmetic: the speed in a pure B changes by rounding alone (A11.12).

**Boris in a uniform B, in closed form.** With E = 0 the velocity turns by θ_B every step at a fixed speed, so the
places are the corners of a regular polygon of side v dt and exterior angle θ_B, on a circle of radius
R_B = v dt/(2 sin(θ_B/2)) = (v/Ω) √(1 + (Ω dt/2)²). Against the true circle (radius v/Ω, turning Ω dt per step):

| Ω dt | Phase error a step, 2 atan(Ω dt/2) − Ω dt | Phase error a turn | Radius too large by √(1 + (Ω dt/2)²) − 1 |
|---|---|---|---|
| 0.1 | −8.3209 × 10⁻⁵ rad | −5.228 × 10⁻³ rad | 1.2492 × 10⁻³ |
| 0.01 | −8.3332 × 10⁻⁸ rad | −5.2359 × 10⁻⁵ rad | 1.2500 × 10⁻⁵ |

Both are proven: the engine computes the Boris orbit's own closed form with ranges and declares its distance from the
calculator's circle at every step (`lorentz.boris_orbit`). The plan sets Ω dt = 0.01 by default (628 steps a turn),
the owner's rule that the integrator's error stay below what a preset shows, and the CYCLOTRON preset reads both
errors. The Boris map also preserves phase-space volume (H. Qin et al., *Phys. Plasmas* 20, 084503 (2013), to verify),
which is why its energy error stays bounded over long runs in nonuniform fields.

**The other closed forms.** A helix: a charge with velocity v at α to a uniform B runs a circle of radius
m v sin α/(|q| B) while advancing 2π m v cos α/(|q| B) a turn along B (a proton at 10⁶ m/s, 30°, 1 T: radius
5.2198 mm, pitch 56.806 mm). Crossed fields from rest: a cycloid of rolling radius m E/(|q| B²), drifting at E/B. The
mirror's turning point and loss cone. Rutherford's angle and its distance of closest approach,
d = (k q Q/(½ m v²)) (1 + 1/sin(φ/2))/2, which is k q Q/E_k head-on: 45.503 fm for a 5 MeV α particle on gold.

## Numerical methods and their declared error

| What | Method | Error declared, in this engine's terms |
|---|---|---|
| A charge in uniform E and B | Boris | proven: the discrete orbit's closed form (phase and radius, table above), with ranges, beside the calculator's circle or cycloid |
| A charge in a nonuniform field (a bottle, a dipole, a wire) | Boris, the fields at x_n | estimated from a run at half the step (A5.6); the mirror's μ read each step and its drift reported |
| Many charges, electrostatics | Tier 5's World with the Coulomb interaction, velocity Verlet | estimated as gravitation's (A5.6) |
| Charges with magnetic forces between them | Boris with each charge's field from the others' present places and velocities | estimated (A5.6); the strong third law's failure read (A11.13) |
| Fields of loops and coils | K and E by the AGM | proven by the bracket and the remainder |
| Fields of segments and dipoles | closed forms with ranges | proven |
| The pith balls' angle | bisection with ranges | proven bracket |
| A charge's speed against c | the Newtonian bounds of the overview's section 7.1 | proven: at 10⁶ m/s, β = 3.336 × 10⁻³, the cyclotron period is short by 1 − 1/γ = 5.56 × 10⁻⁶, a phase of 3.50 × 10⁻⁵ rad a turn, declared beside Boris's 5.24 × 10⁻⁵ (A11.14) |
| Field lines | traced from the samples by fixed steps along E or B | drawing: the step stated, no physics claimed (A11.16) |

Honest limits: a charge in a nonuniform B carries estimated ranges; the mirror's invariant is adiabatic, and no bound
on its drift is claimed.

## Engine additions

`engine/tier11a_charge/`, the `math` module alone, nothing from a later tier. Names avoid the words the architecture
test reserves for 11b to 11d (`induct…`, `flux`, `emf`, `lenz`, `retarded`, `yee`, `poynting`, `radiat…`, `refract…`,
`permittivity`, `fresnel`, `snell`, `optic…`).

| Module | Holds | Forced by (the failing test that opens it) |
|---|---|---|
| `units.py` | `AMPERE`, `COULOMB`, `VOLT`, `TESLA`, `WEBER`, `HENRY`, `FARAD`, `OHM`; `E_CHARGE`, `C`, `MU0`, `EPSILON0`, `COULOMB_CONSTANT`, each written once | the pith balls (commit 5) |
| `coulomb.py` | `coulomb_force`, `coulomb_potential_energy` (gravitation's twins, said in their docstrings); `ElectricInteraction(Field)`, charged members in either formulation; `UniformElectricField(Field)`; `Shell(centre, radius, charge, exponent=2)`, its closed-form potential inside and out | the pith balls; LIKE_AND_UNLIKE; CAVENDISHS_SHELL (commit 5) |
| `lorentz.py` | `lorentz_force`; `boris_step`; `boris_orbit` (the closed form in a uniform B); `boris_phase_error`, `boris_radius_factor`; `ChargedWorld(World)`, Tier 5's World stepping charges by Boris | the trigger's second test; CYCLOTRON_ORBIT (commit 7) |
| `magnetic.py` | `UniformMagneticField`, `WireSegment`, `Loop`, `PointDipole`, `SlowCharge` (a moving charge's low-speed field), each with `field_at` and `vector_potential_at` | WIRE_FIELD_FALLS_AS_ONE_OVER_R; MAGNETIC_BOTTLE's coils (commits 10, 11) |
| `elliptic.py` | `complete_elliptic_e`, beside Tier 8's `complete_elliptic_k`, the remainder proven | a loop's field off its axis (commit 11) |
| `dipole.py` | `force_on_dipole` (∇(m · B) by duals), `torque_on_dipole` (m × B) | OERSTEDS_NEEDLE (commit 12) |
| `closed_form.py` | `cyclotron`, `helix`, `crossed_fields`, `rutherford_angle`, `closest_approach`, `mirror_turning_point`, `loss_cone`, `pith_ball_angle` | each preset's calculator (commit 13) |
| `lagrangian.py` | `charged_lagrangian(mass, charge, potential, vector_potential)`: L(x, v) for Tier 10's Euler–Lagrange machinery | Tier 10's equations give the Lorentz force (commit 15) |
| `assumptions.py` | A11.1 to A11.14 | commit 16 |

**Excluded, though tempting:** induction and any field changing in time (11b); retardation and radiation (11c);
conductors and dielectrics as boundary-value problems, magnetic materials, a needle's magnetization by a field (11a's
magnets are given dipoles); relativistic momentum (13b); magnetic monopoles; the Hall effect and conduction
electrons; collective plasma effects (Debye screening belongs to Tier 12's gas); a generic inverse-square force class
(the spec forbids it until a third inverse-square force exists).

## Re-openings this tier forces

Each is its own commit, prefixed with the earlier tier's number and logged in that tier's notes under *Re-openings*.

| Earlier tier | File, class or assumption | Change | Why | Commit title |
|---|---|---|---|---|
| tests | `tests/test_architecture.py` | a tier read as `tier(\d+)([a-z]?)_`, ordered (11, "a") < (11, "b") < …; LATER_TIER_WORDS gain the rows of 11b, 11c and 11d | four packages for one tier | `tier11a: the architecture test orders sub-tiers` |
| 0 (simulation) | DATA.md, `simulation/data.py`; A0.40 | an upper limit at a stated confidence, beside a measured value, a prediction "allowed" or "excluded" by it; and an uncertainty estimated from a table's scatter about a model, labelled so (if Tier 12's plan, its question Q2, has not added it first) | the inverse-square bounds, the photon mass; Coulomb's trials and Geiger and Marsden's column, printed without uncertainties | `tier0: a measured upper limit beside a measured value`; `tier0: an uncertainty estimated from scatter, labelled` |
| 0 | `Dimension`; A0.5, A0.6 | a base dimension of current, in amperes; a new assumption, the next free Tier 0 id (A0.41 if DATA.md's A0.40 is merged first; `tools/assumptions_table.py` names it) | charge in coulombs, A s | `tier0: the ampere, a fourth base dimension` |
| 1 | `Vector.cross`; A1.6 | the cross product of two vectors in space, a vector | a helix, a bottle, a needle | `tier1: the cross product in space, for the Lorentz force` |
| 2 | new A2.18 | "Forces between bodies come in equal and opposite pairs along the line between them", stated, with the presets that keep it | the magnetic forces between moving charges break it | `tier2: the third law in its strong form, stated` |
| 5 | `Environment.forces`, `Field.forces` | each field is handed its members' velocities and charges (where Tier 9's drag has not already passed velocities) | the Lorentz force | `tier5: the environment hands each field its members' velocities and charges` |
| 5 | `Environment.laws`; A5.13 | a force at right angles to the velocity does no work and keeps energy | the magnetic force | `tier5: a force at right angles to the velocity keeps energy` |
| 0 (simulation) | `viz/formatting.py` (P7) | units printed by name: N, J, W, C, V, T, Wb, H, F, Ω | a volt otherwise reads kg m^2/(s^3 A) | `tier0: units printed by name` |

## Older models kept as limits

- **The instantaneous field** (A11.8) is the formulation through 11b; its error against the retarded field is
  bounded at 11c: for a source in uniform motion the relative error is at most β²/(1 − β²), proven from Heaviside's
  field; for an accelerated source the leading extra term, of relative size a r/c², is estimated (11c's plan).
- **A uniform magnetic field** stands for a coil's field near its centre. The loop's field by K and E, worked on a
  place whose ranges span the region a charge visits, bounds its variation there, as A5.28 bounds a planet's pull,
  and the cyclotron's calculator is widened by it.
- **A point dipole** is a loop seen from far away. On the axis B_loop/B_dipole = (1 + a²/z²)^(−3/2), so the dipole is
  too strong by at most (3/2)(a/z)² (Bernoulli's inequality): 1.48% at z = 10 a, against the bound 1.5%. Off the axis
  the loop's exact field is computed and the dipole's departure read.
- **A fixed nucleus** is the limit m/M → 0 of the two-body scattering. For α particles on gold, m_α/M_Au = 0.0203;
  the preset solves the two-body problem in the centre-of-mass frame and shows the fixed-nucleus angle beside it.
- **The pith balls' small-angle formula**, with its proven bound (above).
- **Newtonian mechanics for charges**, β → 0, with the bounds of the overview's section 7.1 declared (A11.14); 13b
  replaces it.

## Assumptions to register

Engine (`engine/tier11a_charge/assumptions.py`):

| Id | Statement, one line | Enforced at | Relaxes or re-opens |
|---|---|---|---|
| A11.1 | Charge is a property of a body, in coulombs, any real value; the scene's total is kept, and only a change by hand alters it | `coulomb.ElectricInteraction`; `Scene.set_charge` | |
| A11.2 | The ampere is a base dimension; e and c are exact; μ₀ is CODATA's with its range; ε₀ = 1/(μ₀ c²) and k = (μ₀/4π) c², written once | `units` | A0.5, A0.6 |
| A11.3 | Coulomb's law: k q₁ q₂/r² along the line between two charges, equal and opposite; in a flat scene, the inverse square of space | `coulomb.coulomb_force` | A5.20 carried |
| A11.4 | Electric and magnetic fields superpose | `Environment.forces` | |
| A11.5 | A static E is −∇φ and has no curl, computed and checked | `coulomb.ElectricInteraction.field_at` | A5.19 carried |
| A11.6 | The Lorentz force is q(E + v × B); its magnetic part is at right angles to v and does no work | `lorentz.lorentz_force` | A2.9 (a force on places alone) |
| A11.7 | In a flat scene E lies in the plane and B across it; a source whose field would push a charge in the plane out of it (a wire across the plane, a dipole in the plane) is refused | `magnetic.WireSegment`, `magnetic.PointDipole` | |
| A11.8 | Fields are those of the sources' present places and velocities: A5.1 carried to electromagnetism | `ElectricInteraction`, `magnetic.*` | relaxed at 11c (A11.34) |
| A11.9 | B from currents by Biot–Savart; div B = 0; B = curl A by dual numbers; a place within a wire's radius is refused | `magnetic.*.field_at` | |
| A11.10 | K and E by the arithmetic-geometric mean, their ranges proven by the bracket and the remainder | `elliptic.complete_elliptic_e` | |
| A11.11 | A magnet is a point dipole: its field, the force ∇(m · B) on it and the torque m × B | `dipole.force_on_dipole`, `dipole.torque_on_dipole` | |
| A11.12 | A charge in a magnetic field is stepped by Boris; in a uniform B its orbit's phase and radius errors are proven in closed form | `lorentz.boris_step`, `lorentz.boris_orbit` | |
| A11.13 | Magnetic forces between moving charges are no equal and opposite pair along the line; mechanical momentum is promised only where no charge moves in another's field | `lorentz.lorentz_force`, `Scene.laws` | A2.18 |
| A11.14 | Charges are slow: each charge's β is read, the Newtonian bounds declared, and a charge past the scene's tolerance flagged | `lorentz.ChargedWorld.step` | 13b |

Simulation:

| Id | Statement, one line | Enforced at | Relaxes or re-opens |
|---|---|---|---|
| A11.15 | Charges, wires, loops and magnets are named and changed at any moment; each change starts a new stretch for the laws | `Scene.set_charge`, `Scene.add_wire`, `Scene.add_loop`, `Scene.add_magnet` | A5.16 |
| A11.16 | The field layers are readings: the engine samples E, B, φ and A with ranges on a coarse grid and nominal on a fine one, labelled so (D12); field lines are drawing | `readings.field_layers` | |
| A11.17 | Energy is promised where the fields are static and every magnetic force is at right angles to its charge's velocity; momentum where every force is an equal and opposite pair along a line | `Scene.laws` | A5.16, A2.18 |
| A11.18 | A "what if" (Coulomb's exponent 2 + δ, a magnetic force with a part along v, a leaking charge) is flagged in every reading | `Scene.set_coulomb_exponent`, `Scene.set_lorentz_what_if` | |

## The Scene, the sandbox's controls and views

| Scene call | Sandbox control | Assumption |
|---|---|---|
| `set_charge(object_id, charge)`; `charge_of(object_id)` | Inspector, Charge (C, with nC and μC typed) | A11.1 |
| `set_electrostatics(on, formulation="potential")` | Environment panel: the electric field's group, its members ticked (Tier 5's idiom) | A11.3, A11.5 |
| `add_uniform_electric_field(name, E)`, `add_uniform_magnetic_field(name, B)` | Environment panel: "Add a field" | A11.4 |
| `add_wire(name, start, end, current, radius)`, `add_loop(name, centre, radius, current, axis=None)`, `add_magnet(name, at, moment, carried_by=None)`, `add_shell(name, centre, radius, charge)` | Charges and currents panel; the Wire tool (drag a segment), the Loop tool, the Magnet tool | A11.7, A11.9, A11.11 |
| `set_integrator("boris")`, `set_boris_angle(Ω dt)` | Run menu: the integrator; the step from the angle a step | A11.12 |
| `set_coulomb_exponent(2 + δ)`, `set_lorentz_what_if("along v", fraction)`, `set_leak(object_id, rate)` | What if group, each flagged | A11.18 |
| `watch_turning_point(object_id)`, `watch_angle(object_id, angle)` | Watches menu | |

**Readings.** `readings.field_layers(scene, region, cells)`: E, B, φ and A sampled on a grid, with ranges where
coarse. `readings.charges(scene)`: each charge's q, its force split into electric and magnetic parts, the power of
each (the magnetic part's agreeing with zero), its β and the Newtonian bound. `readings.laws(scene)` gains the
canonical momentum in a magnetic field and the strong third law's row. `readings.evidence(scene, preset)` sets each
dataset's figure beside the run's.

**Views.** The layers, each toggled in the View menu: E as arrows coloured by |E| (Tier 5's style); φ as
equipotentials; B in a flat scene as a diverging wash, red out of the page and blue into it (the sense of "out of the
page" fixed by the scene's axes, A1.10, before any colour is drawn); A as arrows; field lines traced from the samples.
A split view shows E and B side by side on one clock. **Disturbing a field:** drag a charge, a wire's end or a magnet,
and the layers follow at once, labelled "instantaneous (A11.8)": the contrast 11c's views answer. A charge's force
arrows split into the electric part (blue) and the magnetic part (red), and the magnetic arrow stays at right angles
to the velocity's arrow. Dark text on white, as every view.

## Presets

Each preset is built by the Scene's public calls alone; every number is computed from this plan's formulas, in the
Earth's pull where gravity enters, and each explainer quotes the run's own.

**The regime of each scene.** A scene shows what it claims only in the regime its numbers put it in. Where charges
move among one another, the ratio of their Coulomb energy to their kinetic energy decides the regime, and each
preset states it: LIKE_AND_UNLIKE reads the force at rest, where the ratio is unbounded by design, and then lets
the two 1 kg bodies part, each reaching 9.48 cm/s as their 8.98755 mJ of Coulomb energy turns kinetic; RUTHERFORD's
α particles start 0.1 nm from the nucleus, where the Coulomb energy is 4.55 × 10⁻⁴ of the kinetic, so each hyperbola's
asymptote is reached within the declared error; DRIFT_IN_CROSSED_FIELDS places its electron and proton 0.5 m apart,
their mutual energy 2.5 × 10⁻⁸ of the electron's largest kinetic energy; OPPOSITE_CURVES runs its two protons as
members of the magnetic field alone, since two protons at one place would hold an unbounded Coulomb energy;
THIRD_LAW_FAILS drives its charges at given velocities (Tier 8's driven bodies), so the Coulomb push cannot change
the motion the scene is about; the trigger to Tier 12 holds a ratio of 0.528 (below). A preset whose ratio the user
pushes past its claim is flagged in the readings with the ratio shown.

### The spec's acceptance scenarios, and the trigger

| Key | Scene | What it shows, with the numbers to check |
|---|---|---|
| LIKE_AND_UNLIKE | two 1 kg bodies of 1 μC, 1 m apart and at rest, then one charge flipped | repel with k q²/r² = 8.98755 mN at the first step; attract with the same force, the two runs' forces equal and opposite to rounding; released, the like pair parts to 9.48 cm/s each, the Coulomb energy 8.98755 mJ turned kinetic |
| CYCLOTRON_ORBIT | a proton at 10⁶ m/s across 1 T, Ω dt = 0.01 | a circle of r = m v/(q B) = 1.04397 cm at 15.2452 MHz; Boris's radius 1.25 × 10⁻⁵ too large and its phase 5.24 × 10⁻⁵ rad a turn behind, both declared, beside the Newtonian bound's 3.50 × 10⁻⁵ rad |
| DIPOLE_FIELD_LINES | + and − 1 nC charges 0.2 m apart | lines leave + and end on −; on the axis between them E points from + to −; div E agrees with zero at every sample away from the charges |
| PITH_BALLS | the trigger made to pass: two 1 g balls on 0.5 m threads, 50 nC each, in the Earth's pull | released at the calculator's 7.54988° they stay within the declared error for 1 s; released hanging straight down, with Tier 9's air drag, they settle to 0.131389 m apart |
| OPPOSITE_CURVES | the trigger's second test: two protons leaving one place at ±10⁶ m/s across 1 T, each a member of the magnetic field and not of the other's electric interaction | they curve to opposite sides, each on a circle of 1.04397 cm; Tier 10's Euler–Lagrange equations of ½ m v² + q v · A give the same paths |

### Inventive scenarios

| Key | One line, with its numbers |
|---|---|
| MAGNETIC_BOTTLE | Two coaxial loops of radius a, their centres 2 × 1.7154 a apart, make a mirror ratio of 4 on the axis. A proton launched at 45° to the axis at the centre spirals back and forth, trapped, its μ read; one launched at 25°, inside the 30° loss cone, leaks out through a neck. A 3D scene: it forces the cross product in space. |
| CYCLOTRON_ACCELERATES | Lawrence's machine: two dees in 1 T with 10 kV across the gap, alternating at 15.2452 MHz. A proton gains 20 keV a turn and reaches 1 MeV after 50 turns at a radius of 14.450 cm; β = 0.0462 there, and the Newtonian bound, 1 − 1/γ = 1.07 × 10⁻³, warns that the proton falls out of step with a fixed frequency (13b's subject). |
| COULOMBS_TORSION_BALANCE | Coulomb's balance rebuilt with Tier 9's torsion fibre: the three trials of 1785 (D11a.1) under the inverse square, the run's torsions beside Coulomb's 36°, 144° and 576°; the leakage "what if" closes the third trial's 12% gap at 93.7% of the charge kept. |
| CAVENDISHS_SHELL | A charged shell of radius R in space, a test charge at R/2. Under 1/r² the field inside agrees with zero; under Cavendish's δ = 1/50 it reads 3.956 × 10⁻³ k Q/R², under Maxwell's bound 9.13 × 10⁻⁶; Plimpton and Lawton's and the 1971 bounds beside them (D11a.2 to D11a.5). |
| MILLIKANS_OIL_DROPS | Oil drops falling through air at Stokes's terminal speed (Tier 9's drag), then held or lifted by E: each drop's charge read from its two speeds comes out in whole multiples; their spacing beside Millikan's (4.774 ± 0.009) × 10⁻¹⁰ esu and the SI's exact e, 3.24σ apart (D11a.11; the air's viscosity D11a.15 to source). |
| THOMSONS_TUBE | Electrons through crossed E and B: the field B that cancels a given E's deflection gives the speed E/B, the deflection by E alone gives m/e, read from the run beside Thomson's tables (D11a.10, once read) and CODATA's 1.75882 × 10¹¹ C/kg. |
| RUTHERFORD_GOLD_FOIL | A beam of 5 MeV α particles, one at a time, launched 0.1 nm from a gold nucleus (Coulomb energy 4.55 × 10⁻⁴ of the kinetic) over many impact parameters: the counts in rings of angle reproduce N sin⁴(φ/2) constant; Geiger and Marsden's gold column beside them (D11a.12); a "Thomson's atom" twin (charge spread through a 10⁻¹⁰ m sphere) deflects none past a few degrees. The closest approach for a head-on 5 MeV α: 45.5 fm. |
| OERSTEDS_NEEDLE | A compass needle (a dipole on a pivot, Tier 8's revolute joint) under a long wire in a 3D scene with the Earth's horizontal field: 45° at three-quarters of an inch for the current that gives it, 26.6° at twice the distance and 14.0° at four times (D11a.7, D11a.14). |
| PARALLEL_CURRENTS_ATTRACT | Ampère: two parallel 1 m segments 1 m apart, 1 A each, pull with (μ₀/2π)(√2 − 1) N = 82.84 nN; long wires give μ₀/(2π) per metre, 2.00000000109 × 10⁻⁷ N/m with CODATA 2018's μ₀, the pre-2019 definition of the ampere turned into a measurement. Reverse one current and they repel. |
| AURORA | A proton released above a magnetized sphere (a point dipole) spirals along the field lines, bounces between the poles and drifts round in longitude: the radiation belt's three motions in one run. Chosen numbers, scaled down; the Earth's dipole moment to source. |
| DRIFT_IN_CROSSED_FIELDS | In E = 1000 V/m across B = 0.01 T, an electron and a proton released from rest 0.5 m apart (their mutual energy 2.5 × 10⁻⁸ of the electron's largest kinetic energy) run cycloids 0.1137 mm and 0.2088 m high and drift together at E/B = 10⁵ m/s the same way, whatever their charge and mass. |
| EARNSHAWS_SADDLE | A charge at the centre of four fixed like charges: pushed along a side it returns, along a diagonal it leaves; the Laplacian at the centre, by nested duals, agrees with zero. |
| MASS_SPECTROMETER | Neon ions at 10⁵ m/s across 0.1 T land on circles of 20.73 cm (²⁰Ne) and 22.80 cm (²²Ne), in proportion to their masses (Thomson's discovery of neon's isotopes, 1913, to source). |
| THIRD_LAW_FAILS | Two charges driven at right angles at 10⁶ m/s (Tier 8's driven bodies, so the Coulomb push leaves their motion alone), q₂ at the origin moving along y and q₁ approaching along x: q₁ feels a sideways magnetic force and q₂ none; the momentum row reads "not promised" with A11.13 named; 11c's twin finds the momentum in the field. |
| MAGNETIC_FORCE_DOES_NO_WORK | A charge in a strong, twisted B: turned every which way, its speed unchanged to rounding; the "what if" with a magnetic force 1% along v speeds it up for ever, and the Laws table reads energy BROKEN. |
| WIRE_FIELD_FALLS_AS_ONE_OVER_R | Biot and Savart's experiment in the sandbox: a probe walked away from a long wire reads B d constant within the ranges, and from a 1 m segment departs from it as the segment's ends come into view (D11a.8). |

## The lesson: a chapter of the book

The notes are written as a chapter of a rigorous, illustrated, interactive book (STYLE.md): each section opens on a
scene, earns its law, runs its "what if", works its numbers, and sets them beside the measurement. Every figure is
drawn by a script from a preset's run into `docs/guide/assets/tier11a/`, and every preset link opens the sandbox.

**Chapter: Charges and the fields they make.**

1. *Two pith balls that hang straight down.* The trigger, posed: what pushes the balls apart, and how does the push
   know where the other ball is? Figure: the two runs side by side, Tier 10's and 11a's.
2. *Coulomb's balance.* The torsion fibre, the three trials, the two readings of the geometry, the leaking charge.
   Figure: torsion against separation on log axes, the trials as points, the lines of exponent 2 and 1.9.
   Interactive: COULOMBS_TORSION_BALANCE, the leak slider.
3. *Why the inverse square: lines through a sphere.* Gauss's law, the shell, Cavendish's null method; the bounds of
   1773, 1877, 1936 and 1971 on one axis, 0.02 down to 3 × 10⁻¹⁶. Interactive: CAVENDISHS_SHELL, δ on a slider.
4. *Gravitation's twin.* The same geometry, two signs, 10³⁶. A table: the two laws, symbol by symbol.
5. *The field and its potential.* E as a test charge's force per coulomb; φ; equipotentials. Figure: the dipole's
   lines and equipotentials, drawn from the run.
6. *No trap for a charge.* Earnshaw, the mean-value property, the saddle. Interactive: EARNSHAWS_SADDLE.
7. *A current turns a needle.* Ørsted's 45°, Biot and Savart's 1/d, Ampère's parallel wires. Figure: tan δ against
   1/d from the run, a straight line through Ørsted's point.
8. *Lines that close.* div B = 0, B = curl A, worked for a wire by dual numbers.
9. *A force that does no work.* The Lorentz force; the power v · (v × B) = 0; the "what if" that breaks it; the
   velocity-dependent potential and the canonical momentum, Tier 10's machinery answering its own trigger.
10. *Four motions in fields.* The cyclotron's speed-blind period, the speed-blind and mass-blind drift, the mirror and
    its loss cone, Rutherford's hyperbola; each a preset with its calculator.
11. *Weighing the electron.* Thomson's crossed fields; Millikan's drops; the 3.24σ and the viscosity of air.
12. *The nucleus.* Geiger and Marsden's counts beside Rutherford's 1/sin⁴ and Thomson's atom.
13. *Two moving charges and Newton's third law.* The failure stated, the question left for 11c.
14. *The step that turns a velocity.* Boris's rotation, its closed-form orbit, the two proven errors.
15. *What the model leaves out.* Fields that change (11b), fields that take time to arrive (11c), matter (11d),
    speeds near c (13b).

Reference material closes the chapter: the assumptions table, the measured results, the data register with its
verdicts, what was left out, departures from the spec, the triggers to leave, the concept-to-code table, the
literature.

**Guide pages** (`docs/guide/pages/`):

- `tier11a_fields.html`, "Lines that end and lines that close": div and curl of E and B computed by dual numbers at
  chosen places of the dipole and the wire; B = curl A worked for a segment, every number shown; the shell's
  potential for δ = 0 and δ = 1/50, as a table.
- `tier11a_boris.html`, "Turning a velocity without changing its size": the Boris rotation drawn step by step at
  Ω dt = 0.5, its polygon on the circle of radius (v/Ω)√(1 + (Ω dt/2)²), the phase lag accumulating, against the
  true circle; the table of errors at 0.1 and 0.01.

**Notes and walkthrough.** `docs/tier_notes/tier11a.md` as the chapter above, in STYLE.md's structure;
`docs/walkthrough/tier11a.md`, preset by preset, every number worked by hand beside the sandbox's.

**Literature.** † marks what was confirmed while this plan was written (lecture titles from the course's listing on an
OpenCourseWare mirror); the rest is confirmed when the notes are written.

- MIT 8.02 Spring 2002 (W. Lewin): Lecture 1, "What holds our world together?" (electric charges, Coulomb's law) †;
  Lecture 2, field lines, superposition, induction, dipoles; Lecture 3, electric flux and Gauss's law †; Lecture 4,
  electrostatic potential, electric energy, equipotential surfaces †; Lecture 5, electrostatic shielding †; Lecture 11,
  the magnetic field and the Lorentz force; Lecture 13, moving charges in B fields (cyclotrons, mass spectrometers) †;
  Lecture 14, the Biot–Savart law †; Lecture 15, Ampère's law †; Lecture 19, among its demonstrations the aurora
  borealis †.
- R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, Vol. II: ch. 1 (electromagnetism),
  4 (electrostatics), 5 (Gauss's law; §5-2, no stable equilibrium), 13 (magnetostatics), 14 (the magnetic field in
  various situations), 15 (the vector potential), 26 (the third law between moving charges, the section to locate),
  29 (the motion of charges in electric and magnetic fields). Chapter numbers from memory, to confirm.
- E. M. Purcell and D. J. Morin, *Electricity and Magnetism*, 3rd ed. (2013), ch. 1 to 6.
- D. J. Griffiths, *Introduction to Electrodynamics*, 4th ed. (2017), ch. 2, 3 (Earnshaw's theorem), 5.
- J. D. Jackson, *Classical Electrodynamics*, 3rd ed. (1999), ch. 1, 5 (§5.5, the loop's field by elliptic
  integrals), 12 (the Lagrangian of a charge; motion in uniform and slowly varying fields, the adiabatic invariant).
- L. Susskind and A. Friedman, *Special Relativity and Classical Field Theory* (2017), Lecture 6, the Lorentz force law
  and the vector potential in the Lagrangian.
- J. P. Boris, Proc. 4th Conf. Numerical Simulation of Plasmas (Naval Research Laboratory, 1970), pp. 3–67; C. K.
  Birdsall and A. B. Langdon, *Plasma Physics via Computer Simulation* (1991), ch. 4; H. Qin et al., *Phys. Plasmas* 20,
  084503 (2013); S. Zenitani and T. Umeda, *Phys. Plasmas* 25, 112110 (2018) (the Boris orbit's radius and phase).
- M. Abramowitz and I. A. Stegun, *Handbook of Mathematical Functions* (1964), §17.6 (K and E by the AGM); J. M.
  Borwein and P. B. Borwein, *Pi and the AGM* (1987), ch. 1.
- The history: Coulomb (1785); Cavendish and Maxwell (1879); I. Falconer (arXiv 1608.01520); Ørsted (1820); Biot and
  Savart (1820); Ampère (1826); S. Earnshaw, *Trans. Camb. Phil. Soc.* 7, 97 (1842); Thomson (1897); E. Rutherford,
  *Phil. Mag.* 21, 669 (1911); Geiger and Marsden (1913); Millikan (1913); P. Heering, "On Coulomb's inverse square
  law", *Am. J. Phys.* 60, 988 (1992), a replication of the balance (to verify). The register D11a.1 to D11a.15.

## Commits, in order

Each commit starts from a failing test, written before the code, and carries CLAUDE.md's message. Roles as in the
overview: engine (E), simulation (S), sandbox (V), presets (P), notes, walkthrough and guide (D), data (R).

| # | Role | Commit title | The failing test or the check that opens it |
|---|---|---|---|
| 1 | E | `tier11a: the architecture test orders sub-tiers` | an 11a module importing an 11b module fails the test |
| 2 | R | `tier0: a measured upper limit beside a measured value`; `tier0: an uncertainty estimated from scatter, labelled` (unless Tier 12 has added it) | a prediction δ = 0.02 is "excluded" by Maxwell's bound; Coulomb's trials carry a 7.2% scatter-estimated σ, labelled |
| 3 | R | `tier11a: the electrostatics, electron, scattering and CODATA datasets` | every figure has a `Source` with its page or table; D11a.9, D11a.10, D11a.12, D11a.13 to D11a.15 traced first; what cannot be traced stays out, said in the notes |
| 4 | E | `tier0: the ampere, a fourth base dimension` | `Quantity(1.0, COULOMB) / SECOND` has the dimension of current |
| 5 | E | `tier11a: charge and Coulomb's law, gravitation's twin` | `test_two_charged_pith_balls_on_threads_hang_apart` passes (marker removed); the shell's field inside agrees with zero |
| 6 | E | `tier1: the cross product in space, for the Lorentz force` | a proton at 30° to 1 T in 3D runs a helix of pitch 56.806 mm |
| 7 | E | `tier11a: the Lorentz force and the Boris step, its orbit in closed form` | `test_two_particles_…_curve_to_opposite_sides` passes; the cyclotron's radius and phase within Boris's proven errors |
| 8 | E | `tier5: the environment hands each field its members' velocities and charges` | a field reading a member's velocity |
| 9 | E | `tier5: a force at right angles to the velocity keeps energy` | the Laws table promises energy for a charge in a pure B |
| 10 | E | `tier11a: wires and magnets by Biot–Savart; B as the curl of A` | a long wire's B d is constant; div B and curl A − B agree with zero |
| 11 | E | `tier11a: a loop's field by elliptic integrals` | the off-axis loop field against the dipole far away and the axis formula on it |
| 12 | E | `tier11a: the force and torque on a magnet` | a needle under a wire turns to 45° where B_wire = B_h |
| 13 | E | `tier11a: helices, drifts, mirrors and Rutherford's hyperbola in closed form` | the crossed-field drift at E/B for an electron and a proton |
| 14 | E | `tier2: the third law in its strong form, stated` | A2.18 registered; THIRD_LAW_FAILS's run breaks it |
| 15 | E | `tier11a: the Lorentz force from a Lagrangian` | Tier 10's Euler–Lagrange equations of the charged Lagrangian give Boris's accelerations within ranges |
| 16 | E | `tier11a: the engine's assumptions A11.1 to A11.14` | `tests/test_tier11a_assumptions.py`, each enforcer citing its id |
| 17 | S | `tier11a: charges, fields, wires, loops and magnets in the Scene` | each call of the Scene table, A11.15 to A11.18, the readings |
| 18 | S | `tier0: units printed by name` | a volt reads V |
| 19 | V | `tier11a: the Charges and currents panel, the Wire, Loop and Magnet tools, the field layers` | `tools/screenshot.py sandbox` on each acceptance preset |
| 20 | P | `tier11a: the spec's presets` | the five, each explainer's numbers read from runs |
| 21 | P | `tier11a: …`, two or three inventive presets a commit | each with its explainer and its evidence rows |
| 22 | D | `tier11a: the notes`, `tier11a: the walkthrough`, `tier11a: a guide to lines that end and lines that close`, `tier11a: a guide to the Boris rotation` | `tools/style.py scan` |
| 23 | E | `tier11a: a magnet pushed into a ring drives no current` (11b's trigger) and `tier11a: a charged gas has no temperature` (Tier 12's trigger) | both strict expected failures |

## Risks

1. **Flat scenes.** A11.7 refuses wires across the plane and dipoles in it, whose fields would lift a charge out of
   the plane. Ørsted's needle and the bottle are 3D scenes; the plan asks whether flat scenes may keep a refused
   source as a drawing-only object (question Q2).
2. **Run time.** A loop's field costs an AGM of five or six steps, some hundred Quantity operations, about 0.1 ms; a
   40 × 40 layer of a two-coil bottle, about 0.3 s a frame with ranges. The fine layer is computed in floats and
   labelled nominal (D12).
3. **Unverified data.** Fetches were blocked and the search budget ran out; D11a.9, D11a.10, D11a.12's full table,
   D11a.13 to D11a.15 wait for a reader with access to the journals' archives.
4. **Coulomb's geometry.** Two readings of one balance give predictions 1.6% apart at the third trial; the lesson shows
   both, and the balance's dimensions (arm, fibre) are to be read from the memoir before the preset fixes them.
5. **Millikan's drops** need Tier 9's linear drag and the air's viscosity (D11a.15); without it the preset shows the
   method with a chosen viscosity, labelled.
6. **The sense of B across the plane.** The engine's flat axes (A1.10) fix whether ẑ points out of the page or into
   it; the wash's colours and the cross product's sign follow from it, and a test checks the right-hand rule on a
   drawn current loop.
7. **Relativistic slip in the accelerating cyclotron.** The Newtonian bound grows past the scene's tolerance near
   the last turns; the preset stops there and says why.

## Decisions for the owner

| Id | Question | Recommendation |
|---|---|---|
| Q1 | Where charge lives: the spec adds `charge` to Tier 2's `Particle` and Tier 6's `RigidBody`; Tier 5's idiom keeps a property in the field's membership | the field's membership, as gravitation's masses enter Tier 5: no re-opening of Tier 2 or 6, and the spec's text amended (a departure said, rule 8) |
| Q2 | Flat scenes and sources whose field leaves the plane | refuse them (A11.7); 3D scenes for needles, bottles and wires across the plane |
| Q3 | CODATA 2018 (Tier 5's G) or CODATA 2022 for μ₀ and the particle masses | CODATA 2018 throughout, for one edition across the engine; a later re-opening moves every constant at once |
| Q4 | Historical figures printed without uncertainty (Coulomb's trials, Geiger and Marsden's counts) | never `quoted()` alone: an uncertainty estimated from the table's scatter about the model, labelled; for counts, √N beside it; a single figure with no repeated readings shown as history with no verdict |
| Q5 | Upper limits in DATA.md | add `upper_limit` and the verdicts "allowed" and "excluded" (commit 2) |
| Q6 | Coulomb's balance read two ways | show both; the preset uses the chord and the arm, the balance's real geometry |
| Q7 | The Boris step's default | Ω dt = 0.01, 628 steps a turn: the proven errors stay below 10⁻⁴ of a turn |
| Q8 | Field lines | traced in `simulation.readings` from the engine's samples, labelled as drawing (A11.16) |
| Q9 | The Earth's field for Ørsted's needle | the historical model gufm1 at Copenhagen in 1820, once read (D11a.14); a chosen value, labelled, until then |

## The triggers to leave

- **To 11b.** `tests/test_tier11a_magnet_into_a_ring.py::test_a_magnet_pushed_into_a_copper_ring_drives_a_current`.
  A magnet of moment 1 A m² moves at 1 m/s along the axis of a ring of radius 5 cm bent from copper wire 1 mm in
  radius. At 10 cm the flux through the ring, μ₀ m a²/(2 (a² + z²)^(3/2)) = 1.12397 × 10⁻⁶ Wb, changes at
  26.9753 μV. The wire's resistance, ρ ℓ/(π b²) with the annealed-copper standard's 1/58 Ω mm²/m (D11b.6), is
  1.72414 mΩ, so a current of 15.646 mA should flow; its self-inductance μ₀ a (ln(8a/b) − 7/4) = 0.26650 μH for a
  current spread uniformly through the wire (the skin depth at the magnet's 10 Hz is 2.1 cm, twenty times the
  wire's radius), giving L/R = 0.15457 ms, short beside the magnet's 0.1 s. In 11a a loop's current is what the user
  sets: it reads 0 A, and the test fails.
- **To Tier 12.** `tests/test_tier11a_charged_gas_pressure.py::test_a_charged_gas_in_a_box_has_a_temperature_and_a_pressure`
  (the spec's own trigger, in 11a's vocabulary): 200 discs of 10⁻²⁶ kg in a box 10 μm square, released at 1 km/s in
  directions drawn from the seed 12, stepped by the World under Coulomb's law between Tier 7's static walls.
  `readings.temperature(scene)` and `readings.pressure(scene, "right wall")` raise `AttributeError`. The charge is the
  one Tier 12's plan asks for (its question Q6), 10⁻¹⁹ C, chosen and labelled, below the elementary charge: the
  kinetic energy is 1.00 × 10⁻¹⁸ J and the Coulomb energy about ½ N(N − 1) k q² × 2.95/L = 5.28 × 10⁻¹⁹ J, a ratio of
  0.528, so the gas is a gas whose pressure shows both terms of Tier 12's virial theorem. With the draft's 10⁻¹⁸ C the
  ratio was 53 and the scene a crowd of charges pressing on the walls; with the elementary charge it would be 1.35.
