# The black body

A furnace with a small hole in its wall glows, and the colour of the glow depends on the furnace's temperature and on nothing else: firebrick, iron and platinum, heated alike, give through the hole the same light. The sky does the same at microwave frequencies. Between 2.27 and 21.33 inverse centimetres, 68 to 640 GHz, the radiation that reaches a cold detector from every direction has, to within a few hundred parts per million of its brightest value, the spectrum of a cavity at 2.725 K. {{ref:ch:30}} closed on the reason this spectrum is a problem: the light in a closed box is a field with infinitely many modes, the equipartition of {{ref:ch:21}} gives each mode the same mean energy kT, and a box at any temperature then holds an infinite energy. A furnace holds a finite energy and has a colour. This chapter follows the history, because the history carries the argument: the cavity and the universal function its light obeys, the count of its modes, the classical law that count gives and its failure, the constraint the displacement law puts on any answer, Planck's step of 1900 as his paper of 1901 records it, and the measurement of the cosmic background that fixes the temperature to half a millikelvin.

::: sim
Every computed number in this chapter is worked out as the book is built, by the functions of `tools/book_figures/ch31.py` on `engine/tier14d_statistics/photons.py`, the constants of the 2019 SI, the record `FIRAS` (`simulation/datasets/firas.py`) and the 43 rows of the FIRAS monopole spectrum (`simulation/datasets/files/firas_monopole_spec_v1_2026-10-18.txt`); the text reads each value from them.

{{session}}
>>> from book_figures import ch31
>>> from book_figures.ch0_marks import number, power_of_ten
>>> ch31.temperature()
{{/session}}
:::

## The cavity and Kirchhoff's law {#sec:cavity}

Take a closed enclosure whose walls are held at a temperature T, and wait. Radiation leaves every element of the wall and is absorbed by others; at equilibrium the space inside holds a steady radiation, with an energy density u(ν, T) dν in each band of frequency from ν to ν + dν. Put a body inside, at the same temperature. Let e_ν be the power it emits per unit area and per unit frequency, and a_ν the fraction of the radiation falling on it at ν that it absorbs. In equilibrium the body emits at each frequency what it absorbs there, so e_ν = a_ν × (the power per unit area falling on it at ν); a balance of the totals alone would keep its temperature steady, and the next paragraph shows why the balance holds band by band. The power falling on it is a property of the cavity's radiation alone. The ratio e_ν/a_ν is therefore the same for every body at the same temperature: a function of ν and T only. A body that absorbs everything, a_ν = 1, emits that function itself, and is called a *black body*. {{index:black body}} {{index:Kirchhoff's law}}

The second law of thermodynamics forbids the ratio from depending on the material, frequency by frequency. Suppose a wall of one material emitted more at some ν, relative to its absorption, than a wall of another. A filter passing only that band, placed between them, would carry a net flow of energy from one wall to the other at a common temperature, and a heat engine run on the difference would turn heat from one reservoir into work, which {{ref:ch:22}} showed cannot happen. The same argument with a filter that passes one polarization or one direction shows that the cavity's radiation is unpolarized and the same in every direction. The radiation inside is then fixed by T alone, and so is its spectrum.

The hole in the furnace's wall is a black body in this sense. Radiation entering it is scattered and absorbed many times inside before any of it could find the hole again, so the hole absorbs nearly all of what reaches it; what comes out of the hole is a sample of the radiation inside. The intensity leaving the hole, per unit area, frequency and solid angle, is

B_ν = (c/4π) u(ν, T),  {#eq:intensity}

where c is the speed of light: the energy density moving at c, spread over 4π steradians. Planck's paper of 1901 names this proposition beside the displacement law of Section {{ref:sec:wien}} as the firmly founded base of the theory of heat radiation, calling it "dem Kirchhoff'schen Satz von der Proportionalität des Emissions- und des Absorptionsvermögens", Kirchhoff's theorem of the proportionality of the emissive and the absorptive power [@planck1901, 558]. The universal function u(ν, T) is what the rest of this chapter seeks.

## The modes of a box {#sec:modes}

The radiation in a cavity of conducting walls is a sum of standing waves, the modes of {{ref:ch:19}}. Take the cavity a cube of side L. Each component of the electric field must vanish on the walls it runs along, which gives fields such as

E_x = E₁ cos(n_x π x/L) sin(n_y π y/L) sin(n_z π z/L),  {#eq:mode}

with E_y and E_z obtained by moving the cosine to their own coordinate, for integers n_x, n_y, n_z ≥ 0. The wave vector of the mode is k = (π/L) n, with n = (n_x, n_y, n_z), and its frequency is ν = c|k|/(2π) = c|n|/(2L). The field must also have no divergence, k · E = 0, which leaves the field vector two independent directions when all three integers are positive. When one integer is zero, say n_z = 0, the factors sin(n_z π z/L) in E_x and E_y vanish everywhere, and only E_z remains: one polarization. When two are zero, every component vanishes, and there is no mode. The number of modes with |n| below R is therefore

N(R) = 2 P₃(R) + 3 P₂(R),  {#eq:count}

where P₃ counts the triples of positive integers inside the sphere of radius R and P₂ the pairs of positive integers inside the circle of radius R, one such set for each of the three coordinate planes. {{index:mode!count of}}

A sum over the integer points is a sum over a lattice, and the next step replaces it by an integral. The positive octant of the ball of radius R has volume πR³/6, and if each point is given the unit cube it stands at the corner of, the count of points is close to that volume. With two polarizations,

N(R) ≈ π R³/3 = 8π L³ ν³/(3c³),  {#eq:count-continuum}

and the number of modes per unit volume of the cavity and per unit frequency is the derivative divided by L³,

(1/L³) dN/dν = 8π ν²/c³.  {#eq:mode-density}

The replacement assumes that the modes are dense on the scale over which the energy of a mode changes. Two neighbouring modes along an axis differ in frequency by c/(2L). The energy per mode, in thermal equilibrium, changes on the scale of kT/h in frequency (Section {{ref:sec:planck}} derives the dependence; Boltzmann's constant k and Planck's constant h are the 2019 SI's exact values). The criterion is then c/(2L) ≪ kT/h, a cavity side large against half the thermal wavelength λ_T = hc/(kT). At FIRAS's {{eval:ch31.temperature()[0]}} K, λ_T = {{eval:number(ch31.thermal_wavelength_mm(), 4)}} mm.

The error of the replacement can be computed. Every integer point in the full ball of radius R, G₃(R) of them, is either the origin, on one of the six half-axes (6 P₁ points, with P₁ the positive integers below R), in one of the twelve open quarter-planes (12 P₂), or in one of the eight open octants (8 P₃). Solving G₃ = 1 + 6P₁ + 12P₂ + 8P₃ for P₃ and putting it into {{ref:eq:count}},

N(R) = (G₃(R) − 1)/4 − (3/2) P₁(R).  {#eq:count-exact}

The pairs P₂ have dropped out. Each octant alone falls short of its volume by the points it loses on its three faces, about 3πR²/8, and a count of the positive triples per polarization falls short by the factor 1 − 9/(4R) ({{ref:fig:lattice}}); the triples with one zero, counted once, restore that face term for the two polarizations at order R². With G₃(R) = 4πR³/3 plus the lattice-point remainder and P₁ = R − ½ on average, the count is

N(R) = π R³/3 − 3R/2 + (the lattice-point remainder)/4 + O(1).  {#eq:weyl}

The first omitted term of {{ref:eq:count-continuum}} is −3R/2, carried by the twelve edges of the cube; its share of the count is 9/(2πR²) = 9c²/(8πL²ν²). In a box one metre on a side at 160 GHz, R = 2Lν/c ≈ 1067 and the share is about 1.3 × 10⁻⁶.

::: figure lattice
{{svg:ch31.mode_lattice}}
Left: the modes of a square box are the integer points of a quarter plane; those inside a quarter circle of radius 8 are filled. Right: the positive triples inside an octant of radius R, counted, over the octant's volume πR³/6, rising from {{eval:number(ch31.count_ratio(5), 3)}} at R = 5 to {{eval:number(ch31.count_ratio(160), 5)}} at R = 160 along 1 − 9/(4R), the face term. The electromagnetic count {{ref:eq:count}} adds the triples with one zero and cancels that term.
:::

At a single radius the remainder of the lattice-point problem is of the order of R itself, and it hides the edge term: at the integer radii 10, 20, 40 and 80, the shortfall (πR³/3 − N)/R, with the modes on the sphere counted at half weight, is {{eval:", ".join(number(r[3], 3) for r in ch31.em_count_table())}}, where {{ref:eq:weyl}} predicts 1.5. The count is constant while R² runs from one integer q to the next, so a fair comparison takes each such interval at its middle, q + ½, and averages over the intervals from R² to (R + 1)². The averaged shortfalls are {{eval:", ".join(number(ch31.em_shortfall_averaged(r), 3) for r in ch31.EDGE_RADII)}}. The physical sums are averaged in this way by the energy of each mode, which varies smoothly with |n|.

The energy of the cavity's radiation is such a sum. With the mean energy of a mode written as kT w(x), x = hν/(kT) = |n| λ_T/(2L), and the w of {{ref:eq:mean-energy}} below, {{ref:eq:count-exact}} turns the sum over modes into (1/4) Σ w over the whole lattice without its origin, less (3/2) Σ w over the positive integers. The first sum is close to its integral, the second differs from its integral by ½ w(0) = ½ by the Euler–Maclaurin formula, and the origin removes ¼ w(0). Together,

E/(kT) = (8π⁵/15)(L/λ_T)³ − (π²/2)(L/λ_T) + ½ + … .  {#eq:energy-expansion}

The first term is the integral, the total a T⁴ L³ of Section {{ref:sec:planck}}; the second, the edges, has a share −(15/(16π³))(λ_T/L)² of it; the third, a constant, comes from the axes and the origin of the lattice. The sum taken mode by mode for cubes of one, two and three thermal wavelengths on a side shows all three:

| L/λ_T | sum over integral, less 1 | edge term's share | what remains, in kT |
|---|---|---|---|
| 1 | {{eval:number(ch31.energy_table()[0][1], 4)}} | {{eval:number(ch31.energy_table()[0][2], 4)}} | {{eval:number(ch31.corner_energy(1), 3)}} |
| 2 | {{eval:number(ch31.energy_table()[1][1], 4)}} | {{eval:number(ch31.energy_table()[1][2], 4)}} | {{eval:number(ch31.corner_energy(2), 3)}} |
| 3 | {{eval:number(ch31.energy_table()[2][1], 4)}} | {{eval:number(ch31.energy_table()[2][2], 4)}} | {{eval:number(ch31.corner_energy(3), 3)}} |

The remainder approaches the ½ kT of {{ref:eq:energy-expansion}}. For a cavity of side L the continuum {{ref:eq:mode-density}} is therefore in error by the share (15/(16π³))(λ_T/L)² of the energy, about 0.030 (λ_T/L)². At FIRAS's temperature that share falls to 10⁻⁶ at L = {{eval:number(ch31.criterion_box_m(), 3)}} m. The discrete count is the true one: a cavity a few millimetres across has its energy in a few modes, and the integral misplaces it by per cent. For the cavities of the laboratory and for the universe, whose radiation fills a region of no measurable boundary, the continuum is exact to well within any measurement made of it. {{index:discrete to continuous!modes of a cavity}}

::: sim
`ch31.discrete_energy` sums x/(eˣ − 1) over the modes with n_x ≤ n_y ≤ n_z, each taken with its multiplicity and its polarizations, to x = 36, beyond which the integrand holds less than 10⁻¹⁰ of the integral; `ch31.em_counts_upto` counts the modes shell by shell for the averaged shortfall. The engine's photon gas uses the continuum density {{ref:eq:mode-density}} throughout (`photons.planck_density`), which is the cavity without walls.
:::

## Equipartition and the Rayleigh–Jeans law {#sec:rayleigh-jeans}

Each mode is a harmonic oscillator: its field amplitude obeys the equation of {{ref:ch:13}}, with an energy that is a sum of two squares, one in the electric and one in the magnetic field. The equipartition theorem of {{ref:ch:21}} gives each square a mean of ½ kT in equilibrium at temperature T, and each mode kT. Multiplying the mode density {{ref:eq:mode-density}} by kT,

u_RJ(ν, T) = 8π ν² k T/c³.  {#eq:rayleigh-jeans}

This is the law that carries the names of Rayleigh and Jeans. Planck reached the factor 8πν²/c³ by another road, the balance between a resonator of frequency ν and the field around it, and printed it in his paper of 1901 as

𝔲 = 8πν² U/c³,  {#eq:planck-resonator}

with 𝔲 his energy density per unit frequency and U the mean energy of a resonator [@planck1901, 560, eq. 8]. Read term by term, his U is the mean energy of one mode, and his relation is {{ref:eq:mode-density}} times it: the count of modes and the balance of a resonator with its field give one factor. With U = kT, his relation is the Rayleigh–Jeans law.

The law rises as ν² without a peak. The energy in the band below a cutoff ν_c is its integral, 8πkTν_c³/(3c³), and grows without bound as the cutoff is raised: a cavity in equilibrium would hold an infinite energy, nearly all of it at the highest frequencies. This is the failure later named the ultraviolet catastrophe. At {{eval:ch31.temperature()[0]}} K the Rayleigh–Jeans energy below 1 THz alone is {{eval:number(ch31.rj_below_thz_over_total(), 3)}} times the total energy density that Planck's law of Section {{ref:sec:planck}} gives at that temperature, and at the peak of Planck's spectrum the law exceeds Planck's density at that frequency by a factor {{eval:number(ch31.rj_over_planck(ch31.peak_ghz() * 1e9), 3)}}. At the lowest frequencies the law agrees with measurement ({{ref:fig:spectra}}), and Section {{ref:sec:planck}} shows the condition, hν ≪ kT, under which it holds. {{index:ultraviolet catastrophe}} {{index:Rayleigh–Jeans law}}

::: figure spectra
{{svg:ch31.spectra}}
The spectrum of a black body at {{eval:ch31.temperature()[0]}} K on logarithmic axes. Blue: Planck's law {{ref:eq:planck-law}}, with its peak at {{eval:number(ch31.peak_ghz(), 4)}} GHz. Pink, dashed: the Rayleigh–Jeans law {{ref:eq:rayleigh-jeans}}, a mode holding kT, which approaches Planck's at low frequency, {{eval:number(ch31.rj_over_planck(1e10), 3)}} times it at 10 GHz, and rises as ν² past the peak. Amber, dotted: Wien's exponential {{ref:eq:wien-exponential}}, which agrees above the peak and falls short below it.
:::

::: sim
`photons.rayleigh_jeans_density` is {{ref:eq:rayleigh-jeans}} and `photons.rayleigh_jeans_energy_below` its integral to a cutoff. `ch31.rj_below_thz_over_total` divides the second, at ν_c = 1 THz, by the engine's a T⁴ (`photons.radiation_constant`), and gives {{eval:number(ch31.rj_below_thz_over_total(), 5)}}.
:::

## Wien's displacement law {#sec:wien}

Thermodynamics and electrodynamics together fix part of u(ν, T) without any model of its modes' energy. The derivation compresses a cavity's radiation slowly with a moving mirror: the radiation stays black, its frequencies are shifted by the Doppler effect, and its temperature rises. Planck attributes the result to Wien, citing Wien's paper in the Berlin Academy's proceedings of 9 February 1893 [@planck1901, 558, footnote], and quotes the result "in der ihm von M. Thiesen gegebenen Fassung", in the form M. Thiesen gave it:

E · dλ = ϑ⁵ ψ(λϑ) · dλ,  {#eq:thiesen}

"wo λ die Wellenlänge, Edλ die räumliche Dichte der dem Spectralbezirk λ bis λ+dλ angehörenden ‚schwarzen' Strahlung, ϑ die Temperatur, und ψ(x) eine gewisse Function des einzigen Arguments x bezeichnet": where λ is the wavelength, E dλ the density in space of the black radiation in the band λ to λ + dλ, ϑ the temperature, and ψ(x) some function of the single argument x [@planck1901, 559]. Planck then rewrites it per unit frequency, putting 𝔲 dν for E dλ and c/ν for λ, and with Kirchhoff and Clausius's dependence on the medium arrives at

𝔲 = (ν³/c³) f(ϑ/ν),  {#eq:planck-displacement}

f a function of one argument [@planck1901, 560, eq. 7]. In modern symbols, T for ϑ and u for 𝔲, the law says u(ν, T) = ν³ F(ν/T) for some function F of the ratio alone: the spectrum at one temperature fixes it at every other by a stretch of the frequency axis and of the density. {{index:Wien's displacement law}}

Two consequences follow at once, before F is known. If the spectrum at T has its maximum at ν_m, the spectrum at another temperature T′ is the same curve with ν stretched by T′/T, so ν_m/T is a constant: the peak moves in proportion to the temperature. And the total energy density is ∫₀^∞ ν³ F(ν/T) dν; substituting ν = T y,

∫₀^∞ u(ν, T) dν = T⁴ ∫₀^∞ y³ F(y) dy,  {#eq:t-fourth}

a constant times T⁴, the Stefan–Boltzmann law. Planck says as much: the displacement law "das Stefan-Boltzmann'sche Gesetz der Abhängigkeit der Gesamtstrahlung von der Temperatur als specielle Anwendung mit umfasst", includes the Stefan–Boltzmann law of the total radiation's dependence on temperature as a special application [@planck1901, 558–559]. The Rayleigh–Jeans law has the displacement form, with F(y) = 8πk/(c³y), and its integral {{ref:eq:t-fourth}} diverges at the upper limit: the form constrains F and leaves its value open.

Wien proposed an F of his own, an exponential, u = (8πhν³/c³) e^{−hν/(kT)} in the constants Planck introduced later, which Planck describes as the law "zuerst von W. Wien aus molecularkinetischen Betrachtungen ... abgeleitete", first derived by Wien from considerations of molecular kinetics [@planck1901, 553]. In modern symbols,

u_W(ν, T) = (8π h ν³/c³) e^{−hν/(kT)}.  {#eq:wien-exponential}

It has a peak and a finite total, and it agrees with the measured spectra at high frequency. Planck opens his paper of 1901 on its failure: the recent measurements of Lummer and Pringsheim, and "noch auffälliger", still more strikingly, those of Rubens and Kurlbaum, "haben gezeigt, dass das ... Gesetz der Energieverteilung im Normalspectrum keine allgemeine Gültigkeit besitzt", have shown that the law of the distribution of energy in the normal spectrum has no general validity [@planck1901, 553]. The two laws fail at opposite ends of the spectrum, Rayleigh and Jeans's at high frequency and Wien's at low ({{ref:fig:spectra}}).

## Planck's step {#sec:planck}

Planck's paper of 1901 presents in one argument the law he had communicated to the German Physical Society on 19 October and 14 December 1900 [@planck1901, 553]. It reduces the problem to one function. Since 𝔲 and the mean energy U of a resonator are tied by {{ref:eq:planck-resonator}}, the spectrum is known once U is known as a function of temperature, and that follows from the entropy S of a resonator as a function of U through "dS/dU = 1/ϑ" [@planck1901, 554]. "Somit reducirt sich das ganze Problem auf die eine Aufgabe, S als Function von U zu bestimmen": the whole problem thus reduces to the one task of finding S as a function of U [@planck1901, 554].

He takes N resonators of frequency ν with total energy U_N = NU and entropy S_N = NS, and sets the entropy proportional to the logarithm of a probability W,

S_N = k log W + const.  {#eq:planck-entropy}

This setting, he writes, "kommt nach meiner Meinung im Grunde auf eine Definition der genannten Wahrscheinlichkeit W hinaus", amounts in my opinion to a definition of the probability W [@planck1901, 556]. To count, he makes the energy discrete. "Hierzu ist es notwendig, U_N nicht als eine stetige, unbeschränkt teilbare, sondern als eine discrete, aus einer ganzen Zahl von endlichen gleichen Teilen zusammengesetzte Grösse aufzufassen": to this end U_N must be taken as a discrete quantity made of a whole number of finite equal parts, where a continuous one could be divided without limit [@planck1901, 556]. With ε the energy element, U_N = Pε, P a whole number. A way of sharing the P elements among the N resonators he calls, after Boltzmann, a complexion, and he writes one down for N = 10 and P = 100: the resonators 1 to 10 hold 7, 38, 11, 0, 9, 2, 20, 4, 4 and 5 elements [@planck1901, 557]. The number of complexions is

ℜ = (N + P − 1)!/((N − 1)! P!),  {#eq:complexions}

which is the number of ways to set P marks and N − 1 walls in a row ({{ref:fig:marks}}) [@planck1901, 557]. His hypothesis is that "irgend eine bestimmte Complexion ist ebenso wahrscheinlich, wie irgend eine andere bestimmte Complexion", any particular complexion is as probable as any other, so that W is proportional to ℜ [@planck1901, 557–558]. {{index:complexion}}

::: figure marks
{{svg:ch31.stars_and_bars}}
Planck's count {{ref:eq:complexions}} for P = 4 elements among N = 3 resonators: each sharing is a row of four marks and two walls, the walls cutting the row into the three resonators' shares. Choosing which 2 of the 6 places are walls gives C(6, 2) = 15 sharings, (N + P − 1)!/((N − 1)! P!) = 6!/(2! 4!); three are drawn.
:::

For the logarithm of ℜ he uses Stirling's theorem "in erster Annäherung", to a first approximation, in the form N! = N^N, which gives ℜ = (N + P)^{N+P}/(N^N P^P) [@planck1901, 557]. Here the factorial, defined on whole numbers, is replaced by a smooth function, and the error is in the lower terms. The fuller form ln N! = N ln N − N + ½ ln(2πN) + O(1/N) shows that the −N terms cancel in the logarithm of {{ref:eq:complexions}}, since (N + P) − N − P = 0, and that what is dropped grows as the logarithms of N and P. On Planck's own example the exact ln ℜ is {{eval:number(ch31.complexions(10, 100)[0], 4)}} and the approximation {{eval:number(ch31.complexions(10, 100)[1], 4)}}; the entropy per resonator is ln ℜ divided by N, and the dropped terms, divided by N, vanish as N grows without limit. With U/ε = P/N,

S = k {(1 + U/ε) log(1 + U/ε) − (U/ε) log(U/ε)}  {#eq:planck-s}

for one resonator [@planck1901, 558, eq. 6].

Planck's next step fixes ε. The displacement law in the form {{ref:eq:planck-displacement}}, with dS/dU = 1/ϑ, makes S a function of U/ν alone, "die einfachste mir bekannte Fassung des Wien'schen Verschiebungsgesetzes", the simplest form of Wien's displacement law known to me [@planck1901, 561]. {{ref:eq:planck-s}} depends on U/ε, so ε must be proportional to ν:

ε = h ν,  {#eq:element}

"Hierbei sind h und k universelle Constante" [@planck1901, 561]. We can now differentiate. With z = U/(hν), dS/dz = k ln((1 + z)/z), and dS/dU = (k/(hν)) ln(1 + hν/U) = 1/T, which solved for U is

U = hν/(e^{hν/(kT)} − 1),  {#eq:mean-energy}

and with {{ref:eq:planck-resonator}},

u(ν, T) = (8π h ν³/c³) · 1/(e^{hν/(kT)} − 1),  {#eq:planck-law}

Planck's equations (11) and (12) in modern symbols [@planck1901, 561]. In his notation the left side is 𝔲, the temperature ϑ, and the logarithm "log" the natural one; the law reads the same. What the modern form reinterprets is the element: in 1901 it belongs to the resonators, the material oscillators in the walls, and the field is left continuous; the second half of this chapter takes up the reading in which the field's own modes hold their energy in elements. In the notation of {{ref:sec:modes}}, the mean energy of a mode is kT w(x) with w(x) = x/(eˣ − 1) and x = hν/(kT). {{index:Planck's law}} {{index:Planck constant}}

The two failed laws are the limits of this one. For hν ≫ kT the exponential dominates the denominator and {{ref:eq:planck-law}} becomes Wien's {{ref:eq:wien-exponential}}, with a relative error e^{−x}. For hν ≪ kT, the expansion 1/(eˣ − 1) = 1/x − ½ + x/12 − … gives U = kT (1 − x/2 + …), the Rayleigh–Jeans value with a first omitted term −½ hν. The step from the discrete to the continuous can be taken in Planck's own formula: as ε → 0 at fixed U, U/ε grows without bound, {{ref:eq:planck-s}} becomes S = k ln(U/ε) + k + O(ε/U), dS/dU = k/U, and U = kT. A continuous energy returns equipartition and the catastrophe. The elements make the difference only where hν is comparable with kT or larger, which at room temperature, kT/h ≈ 6 THz, is the infrared and everything above it.

The derivation has a second reading in the curvature of the entropy. For {{ref:eq:planck-s}} with ε = hν, d²S/dU² = −k/(U(U + hν)), and the quantity R = −1/(d²S/dU²) is (hν U + U²)/k: the sum of a term linear in U, which alone gives Wien's exponential, and a term quadratic in U, which alone gives Rayleigh and Jeans's law ({{ref:fig:curvature}}). Planck's law is the simplest one with both limits.

::: figure curvature
{{svg:ch31.planck_R}}
R = −1/(d²S/dU²) for one resonator, against its mean energy U, both in units built from hν and k. Amber, dotted: R = U, Wien's exponential. Pink, dashed: R = U², Rayleigh and Jeans's law. Blue: R = U + U², Planck's {{ref:eq:planck-s}}, which follows the first where U ≪ hν (high frequency) and the second where U ≫ hν (low frequency).
:::

Planck then gives the two constants from measurements [@planck1901, 562–563]. Kurlbaum had found that a square centimetre of a black body at 100 °C radiates into air 0.0731 W more than one at 0 °C, 7.31 × 10⁵ erg/s. Planck turns this flux into the total energy density at a temperature of one degree, 4 × 7.31 × 10⁵/(3 × 10¹⁰ × (373⁴ − 273⁴)) = 7.061 × 10⁻¹⁵ erg cm⁻³ grad⁻⁴; the reduction repeated gives {{eval:number(ch31.kurlbaum_reduction(), 5)}}. Integrating {{ref:eq:planck-law}} term by term after expanding 1/(eˣ − 1) as a geometric series, he obtains 48πk⁴/(c³h³) times 1 + 1/2⁴ + 1/3⁴ + … = 1.0823, the sum ζ(4) = π⁴/90 = {{eval:number(ch31.zeta4_exact(), 6)}}, and so k⁴/h³ = 1.1682 × 10¹⁵. Lummer and Pringsheim had measured the product of the temperature and the wavelength of the maximum of E, λ_m ϑ = 2940 μ·grad, 0.294 cm·grad. Differentiating the wavelength form of the law gives (1 − ch/(5kλ_m ϑ)) e^{ch/(kλ_m ϑ)} = 1, whose root he gives as 4.9651, so that λ_m ϑ = ch/(4.9651 k); Newton's method on x = 5(1 − e^{−x}) gives {{eval:number(ch31.wavelength_peak_root(), 7)}}. From the two relations,

h = 6.55 × 10⁻²⁷ erg·s,  k = 1.346 × 10⁻¹⁶ erg/grad,  {#eq:planck-constants}

his equations (15) and (16) [@planck1901, 563].

| Quantity | Planck 1901 | today | Planck's below (−) or above (+) |
|---|---|---|---|
| a, erg cm⁻³ K⁻⁴ (from Kurlbaum) | 7.061 × 10⁻¹⁵ | {{eval:number(ch31.a_cgs(), 5)}} | −{{eval:number(ch31.kurlbaum_short(), 3)}} % |
| λ_m T, cm K (Lummer and Pringsheim) | 0.294 | {{eval:number(ch31.wien_b_cm(), 5)}} | +{{eval:number(ch31.lummer_pringsheim_high(), 3)}} % |
| h, erg s | 6.55 × 10⁻²⁷ | 6.62607015 × 10⁻²⁷ (exact) | −{{eval:number(ch31.planck_h_short(), 3)}} % |
| k, erg/K | 1.346 × 10⁻¹⁶ | 1.380649 × 10⁻¹⁶ (exact) | −{{eval:number(ch31.planck_k_short(), 3)}} % |

Planck quotes no uncertainty for either measurement, and the least count of each printed figure is one unit in its last digit. His h falls 1.1 per cent short and his k 2.5 per cent short, consistent with the two inputs: Kurlbaum's a is 6.7 per cent low, and k⁴/h³ inherits that error, while Lummer and Pringsheim's λ_m T is 1.5 per cent high, and h/k inherits that. The values of today are exact by the definition of the SI in 2019; the column "today" for a and λ_m T is computed from them.

::: sim
`photons.bose_einstein_occupation` is the 1/(eˣ − 1) of {{ref:eq:mean-energy}}, `photons.planck_density` the law {{ref:eq:planck-law}}, and `photons.peak_root` the root of 3(1 − e^{−x}) = x by Newton's method, {{eval:number(ch31.peak_root(), 7)}}, with its range bounded by the slope (`_NEWTON_SLOPE_BOUND`). `ch31.complexions` evaluates {{ref:eq:complexions}} by the logarithm of the gamma function, and `ch31.wavelength_peak_root` the wavelength form's root.
:::

## The cosmic background at 2.725 K {#sec:firas}

The FIRAS instrument on the satellite COBE measured the spectrum of the sky's microwave background. Its monopole spectrum, the part the same in every direction, is published as 43 frequencies from 2.27 to 21.33 cm⁻¹, each with the measured intensity in MJy/sr (1 MJy/sr = 10⁻²⁰ W m⁻² Hz⁻¹ sr⁻¹), the residual from a black body of 2.725 K and its one-standard-deviation uncertainty in kJy/sr, and a model of the Galaxy's emission [@fixsen1996firas, Table 4]. The file gives one standard uncertainty per frequency and no covariance between frequencies. A frequency in cm⁻¹ is the inverse wavelength; 1 cm⁻¹ is c × 100 m⁻¹ = 29.98 GHz. {{index:cosmic microwave background}}

::: figure firas
{{svg:ch31.firas_spectrum}}
The sky's monopole spectrum at its 43 frequencies (black dots) with Planck's law {{ref:eq:intensity}} and {{ref:eq:planck-law}} at {{eval:ch31.temperature()[0]}} K (blue). The error bars are smaller than the dots: the least of them is {{eval:number(ch31.least_sigma_over_peak(), 3)}} parts per million of the peak's {{eval:number(ch31.peak_intensity(), 6)}} MJy/sr. Pink, dashed: the Rayleigh–Jeans law at the same temperature, above the data at every frequency, by a factor {{eval:number(ch31.rj_over_planck(2.27 * 100 * ch31.C), 3)}} at the lowest, 2.27 cm⁻¹.
:::

The residuals are the test of the law's shape. If the black body's temperature were off by δT, every residual would carry the shape (∂B_ν/∂T) δT, positive at all frequencies and largest above the peak. Fitting that shape to the 43 residuals, each weighted by 1/σ², gives δT = {{eval:number(ch31.residual_fit()[0] * 1e6, 2)}} ± {{eval:number(ch31.residual_fit()[1] * 1e6, 2)}} μK: no shift is present. The χ² of the residuals about zero is {{eval:number(ch31.residual_fit()[2], 4)}} for {{eval:ch31.residual_fit()[4]}} points, and after the fit {{eval:number(ch31.residual_fit()[3], 4)}} for {{eval:ch31.residual_fit()[4] - 1}} degrees of freedom; a χ² per degree of freedom near 1 means the residuals scatter as their stated uncertainties allow. Their root mean square is {{eval:number(ch31.rms_over_peak(), 3)}} parts per million of the peak brightness ({{ref:fig:residuals}}). The comparison is statistical and assumes the uncertainties independent, which the file's lack of a covariance leaves untested.

::: figure residuals
{{svg:ch31.firas_residuals}}
The residuals of the spectrum from a black body of 2.725 K, each with its standard uncertainty (blue), beside the shape a shift of temperature would add (pink, dashed), drawn at the fitted shift of {{eval:number(ch31.residual_fit()[0] * 1e6, 2)}} μK, which is indistinguishable from zero. The axis is cut at ±150 kJy/sr; the last point, −432 ± 282 kJy/sr at 21.33 cm⁻¹, lies below it.
:::

The shape fixes the temperature relative to the black body the residuals are taken from; the temperature itself rests on the absolute calibration. Fixsen's review of 2009 gives two values. The FIRAS data "independently recalibrated using the WMAP data" give 2.7260 ± 0.0013 K, and the determination from the measurements in the literature gives "2.72548 +/- 0.00057 K" [@fixsen2009temperature, abstract]. The ± is one standard deviation. The 2.725 K on which the file's column 2 is built lies {{eval:number((ch31.temperature()[0] - ch31.BASE_T) / ch31.temperature()[1], 2)}} σ below the combined value and {{eval:number((2.7260 - ch31.BASE_T) / 0.0013, 2)}} σ below the recalibrated FIRAS value: all three agree. {{index:FIRAS}}

At T = {{eval:ch31.temperature()[0]}} K, {{ref:eq:planck-law}} puts the peak of u per unit frequency at x = {{eval:number(ch31.peak_root(), 7)}}, ν = x kT/h = {{eval:number(ch31.peak_quantity()[0], 6)}} GHz. The temperature's σ of 0.00057 K moves it by ±{{eval:number(ch31.temperature_from_density_sigma(), 2)}} GHz; the arithmetic contributes a range of {{eval:number(ch31.peak_quantity()[1], 2)}} GHz, far inside that. The total energy density a T⁴ is {{eval:number(ch31.density_quantity()[0], 5)}} J/m³, and the temperature's σ, entering as its fourth power, moves it by ±{{eval:number(4 * ch31.density_quantity()[0] * ch31.temperature()[1] / ch31.temperature()[0], 2)}} J/m³.

::: sim
[The black body at FIRAS's temperature](preset:BLACK_BODY_FIRAS) sets the cavity's wall at {{eval:ch31.temperature()[0]}} K, the record `FIRAS` (Fixsen 2009). `ch31.peak_quantity` and `ch31.density_quantity` run `photons.peak_frequency` and `photons.photon_energy_density` at the record's value, and give the peak at {{eval:number(ch31.peak_quantity()[0], 6)}} GHz with a range of {{eval:number(ch31.peak_quantity()[1], 2)}} GHz and a T⁴ = {{eval:number(ch31.density_quantity()[0], 5)}} J/m³ with a range of {{eval:number(ch31.density_quantity()[1], 2)}} J/m³: the ranges of the arithmetic on the exact constants alone. The temperature's σ is carried apart, by ν_m ∝ T and u ∝ T⁴ (`ch31.temperature_from_density_sigma`). `ch31.residual_fit` reads the 43 rows and fits (∂B_ν/∂T) δT by weighted least squares, with ∂B_ν/∂T by a central difference of `photons.planck_density`.
:::

The spectrum Planck fitted to two numbers in 1900 describes, to within the uncertainty of each of 43 points published in 1996, light that has filled the universe since long before any furnace. Planck's elements belonged to the walls. Whether the light in the cavity itself comes in elements of hν is the question Einstein put in 1905, and it is where this chapter goes next.
