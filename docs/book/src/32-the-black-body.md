# The black body

A furnace with a small hole in its wall glows, and the colour of the glow depends on the furnace's temperature and on nothing else: firebrick, iron and platinum, heated alike, give through the hole the same light. The sky does the same at microwave frequencies. Between 2.27 and 21.33 inverse centimetres, 68 to 640 GHz, the radiation that reaches a cold detector from every direction has, to within a few hundred parts per million of its brightest value, the spectrum of a cavity at 2.725 K. The earlier edition's chapter on flow closed on the reason this spectrum is a problem: the light in a closed box is a field with infinitely many modes, the equipartition of {{ref:ch:22}} gives each mode the same mean energy kT, and a box at any temperature then holds an infinite energy. A furnace holds a finite energy and has a colour. This chapter follows the history, because the history carries the argument: the cavity and the universal function its light obeys, the count of its modes, the classical law that count gives and its failure, the constraint the displacement law puts on any answer, Planck's step of 1900 as his paper of 1901 records it, and the measurement of the cosmic background that fixes the temperature to half a millikelvin.

::: sim
Every computed number in this chapter is worked out as the book is built, by the functions of `tools/book_figures/ch31.py` on `physics/quantum/statistics/photons.py`, the constants of the 2019 SI, the record `FIRAS` (`simulation/datasets/firas.py`) and the 43 rows of the FIRAS monopole spectrum (`simulation/datasets/files/firas_monopole_spec_v1_2026-10-18.txt`); the text reads each value from them.

{{session}}
>>> from book_figures import ch31
>>> from book_figures.ch0_marks import number, power_of_ten
>>> ch31.temperature()
{{/session}}
:::

## The cavity and Kirchhoff's law {#sec:cavity}

Take a closed enclosure whose walls are held at a temperature T, and wait. Radiation leaves every element of the wall and is absorbed by others; at equilibrium the space inside holds a steady radiation, with an energy density u(ν, T) dν in each band of frequency from ν to ν + dν. Put a body inside, at the same temperature. Let e_ν be the power it emits per unit area and per unit frequency, and a_ν the fraction of the radiation falling on it at ν that it absorbs. In equilibrium the body emits at each frequency what it absorbs there, so e_ν = a_ν × (the power per unit area falling on it at ν); a balance of the totals alone would keep its temperature steady, and the next paragraph shows why the balance holds band by band. The power falling on it is a property of the cavity's radiation alone. The ratio e_ν/a_ν is therefore the same for every body at the same temperature: a function of ν and T only. A body that absorbs everything, a_ν = 1, emits that function itself, and is called a *black body*. {{index:black body}} {{index:Kirchhoff's law}}

The second law of thermodynamics forbids the ratio from depending on the material, frequency by frequency. Suppose a wall of one material emitted more at some ν, relative to its absorption, than a wall of another. A filter passing only that band, placed between them, would carry a net flow of energy from one wall to the other at a common temperature, and a heat engine run on the difference would turn heat from one reservoir into work, which {{ref:ch:23}} showed cannot happen. The same argument with a filter that passes one polarization or one direction shows that the cavity's radiation is unpolarized and the same in every direction. The radiation inside is then fixed by T alone, and so is its spectrum.

The hole in the furnace's wall is a black body in this sense. Radiation entering it is scattered and absorbed many times inside before any of it could find the hole again, so the hole absorbs nearly all of what reaches it; what comes out of the hole is a sample of the radiation inside. The intensity leaving the hole, per unit area, frequency and solid angle, is

B_ν = (c/4π) u(ν, T),  {#eq:intensity}

where c is the speed of light: the energy density moving at c, spread over 4π steradians. Planck's paper of 1901 names this proposition beside the displacement law of Section {{ref:sec:wien}} as the firmly founded base of the theory of heat radiation, calling it "dem Kirchhoff'schen Satz von der Proportionalität des Emissions- und des Absorptionsvermögens", Kirchhoff's theorem of the proportionality of the emissive and the absorptive power [@planck1901, 558]. The universal function u(ν, T) is what the rest of this chapter seeks.

## The modes of a box {#sec:modes}

The radiation in a cavity of conducting walls is a sum of standing waves, the modes of {{ref:ch:20}}. Take the cavity a cube of side L. Each component of the electric field must vanish on the walls it runs along, which gives fields such as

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

Each mode is a harmonic oscillator: its field amplitude obeys the equation of a mass on a spring, with an energy that is a sum of two squares, one in the electric and one in the magnetic field. The equipartition theorem of {{ref:ch:22}} gives each square a mean of ½ kT in equilibrium at temperature T, and each mode kT. Multiplying the mode density {{ref:eq:mode-density}} by kT,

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

## Light in quanta: Einstein's heuristic of 1905 {#sec:einstein-1905}

Einstein's paper of 1905 opens on the contrast this chapter has followed from the start, between a sum and a continuum. "Während wir uns nämlich den Zustand eines Körpers durch die Lagen und Geschwindigkeiten einer zwar sehr großen, jedoch endlichen Anzahl von Atomen und Elektronen für vollkommen bestimmt ansehen, bedienen wir uns zur Bestimmung des elektromagnetischen Zustandes eines Raumes kontinuierlicher räumlicher Funktionen": while we regard the state of a body as fully fixed by the positions and velocities of a very large but finite number of atoms and electrons, we use continuous functions of space to fix the electromagnetic state of a region [@einstein1905heuristic, 132]. The energy of a body "kann nicht in beliebig viele, beliebig kleine Teile zerfallen", cannot fall into arbitrarily many, arbitrarily small parts, while the energy of a ray from a point source spreads continuously over an ever larger volume [@einstein1905heuristic, 132]. Optical observations, he notes, concern averages over time. His proposal is that the energy of light, in its production and conversion, "besteht ... aus einer endlichen Zahl von in Raumpunkten lokalisierten Energiequanten, welche sich bewegen, ohne sich zu teilen und nur als Ganze absorbiert und erzeugt werden können": consists of a finite number of energy quanta localized at points of space, which move without dividing and can be absorbed and produced only whole [@einstein1905heuristic, 133]. {{index:light quantum}}

The argument for it uses no assumption about matter. It takes the radiation in a band from ν to ν + dν, of energy E, in a volume v, and asks how its entropy depends on v where Wien's law {{ref:eq:wien-exponential}} holds. Write Wien's law as u = αν³ e^{−βν/T}, with Einstein's α and β; in the constants of Section {{ref:sec:planck}}, β = h/k. The energy is E = v u dν, and 1/T = dS/dE. Solving Wien's law for 1/T,

1/T = −(1/(βν)) ln(E/(v α ν³ dν)),  {#eq:wien-temperature}

and integrating in E at fixed v,

S = −(E/(βν)) [ln(E/(v α ν³ dν)) − 1].  {#eq:wien-entropy}

The entropy of the same energy in two volumes then differs by

S − S₀ = (E/(βν)) ln(v/v₀).  {#eq:volume-entropy}

Boltzmann's principle, S − S₀ = k ln W, turns this into a probability. For n points moving independently in a volume v₀, the probability that all of them are found at one moment in a part v of it is W = (v/v₀)ⁿ, and the entropy difference is kn ln(v/v₀). The two expressions agree if n = E/(kβν) = E/(hν). Einstein concludes, "Monochromatische Strahlung von geringer Dichte (innerhalb des Gültigkeitsbereiches der Wienschen Strahlungsformel) verhält sich in wärmetheoretischer Beziehung so, wie wenn sie aus voneinander unabhängigen Energiequanten von der Größe Rβν/N bestünde": monochromatic radiation of low density, within the range where Wien's formula holds, behaves in its thermal properties as if it consisted of independent energy quanta of size Rβν/N [@einstein1905heuristic, 143]. In his symbols R is the gas constant and N the number of molecules in a gram-molecule, so R/N is Boltzmann's k, and Rβν/N = kβν = hν. For radiation of energy E = 10 hν, the probability of finding it all in half its volume is 2⁻¹⁰, about one in a thousand; for a joule of visible light the exponent is a few times 10¹⁸.

The mean energy of a quantum under Wien's law is the total energy over the number of quanta, ∫x³e⁻ˣdx / ∫x²e⁻ˣdx in units of kT, which is 3!/2! = {{eval:number(ch31.wien_mean_quantum(), 2)}} kT; Einstein sets it beside the mean kinetic energy of a molecule's centre of mass at the same temperature [@einstein1905heuristic, 143], which is (3/2)kT. Under Planck's law the same ratio is 6ζ(4)/(2ζ(3)) = {{eval:number(ch31.planck_mean_quantum(), 4)}} kT.

The criterion is in Einstein's own condition, low density. In Planck's law the mean number of quanta in a mode is n̄ = 1/(eˣ − 1), with x = hν/(kT). Where x ≫ 1, n̄ ≈ e⁻ˣ is far below 1, the quanta in a mode are rare and independent, and Wien's law and the particle count hold. Where x ≪ 1, n̄ ≈ 1/x is large: at {{eval:ch31.temperature()[0]}} K and 1 GHz it is {{eval:number(ch31.stimulated_over_spontaneous(1e9), 3)}}, and a mode holds so many quanta that its energy, kT(1 − x/2 + …), is the continuous wave's of Section {{ref:sec:rayleigh-jeans}}. At the peak of the cosmic background, n̄ = {{eval:number(ch31.stimulated_over_spontaneous(ch31.peak_ghz() * 1e9), 3)}}. Light is a continuous field where the quanta per mode are many, and a set of independent quanta where they are few; the passage from one picture to the other is controlled by the one number n̄. {{index:discrete to continuous!quanta in a mode}}

Einstein applied the hypothesis to the electrons that ultraviolet light ejects from a metal. "Die einfachste Vorstellung ist die, daß ein Lichtquant seine ganze Energie an ein einziges Elektron abgibt": the simplest picture is that a light quantum gives its whole energy to a single electron [@einstein1905heuristic, 145]. An electron leaving the surface must do a work P characteristic of the body, so the fastest electrons leave with kinetic energy Rβν/N − P, and the positive potential Π that just stops them satisfies Π times the electron's charge (its "elektrische Masse") = Rβν/N − P [@einstein1905heuristic, 145–146]. In modern symbols, eV_stop = hν − W: the stopping potential rises in a straight line with frequency, with slope h/e, the same for every metal, and the intensity of the light changes the number of electrons and leaves their greatest energy unchanged.

::: sim
`photons.bose_einstein_occupation` gives n̄ = 1/(eˣ − 1) with x from the exact h and k; `ch31.wien_mean_quantum` and `ch31.planck_mean_quantum` are the two ratios of moments, the second with ζ(3) summed to 10⁶ terms and its tail bounded by 1/(2 × 10¹²).
:::

## Emission and absorption: Einstein's coefficients of 1917 {#sec:einstein-1917}

Einstein returned to Planck's law in a paper printed in the Physikalische Zeitschrift in 1917, first printed in the Mitteilungen of the Physical Society of Zürich in 1916 [@einstein1917quantentheorie, 121]. It begins on the resemblance between the black body's spectrum and Maxwell's distribution of molecular speeds, "zu frappant, als daß sie lange hätte verborgen bleiben können", too striking to have stayed hidden long, and states the position the theory had reached: "Heute wissen wir, daß keine Betrachtung, welche auf die klassische Mechanik und Elektrodynamik aufgebaut ist, eine brauchbare Strahlungsformel liefern kann": today we know that no consideration built on classical mechanics and electrodynamics can give a usable radiation formula [@einstein1917quantentheorie, 121]. The derivation that follows uses molecules in place of Planck's resonators, and its hypotheses are about single acts of emission and absorption. {{index:Einstein coefficients}}

A molecule can take only a discrete series of states Z₁, Z₂, …, with energies ε₁, ε₂, …. In a gas at temperature T their relative frequencies follow the canonical distribution,

W_n = p_n e^{−ε_n/(kT)},  {#eq:canonical}

with p_n the statistical weight of the state, Einstein's equation (5), which he calls "der Ausdruck der weitgehendsten Verallgemeinerung des Maxwellschen Verteilungsgesetzes", the most far-reaching generalization of Maxwell's distribution law [@einstein1917quantentheorie, 122]. Take two states with ε_m > ε_n and a transition between them that emits or absorbs radiation of frequency ν. Einstein's hypotheses, carried over from what classical theory says of a Planck resonator, are three [@einstein1917quantentheorie, 122–123]:

- emission without outside cause ("Ausstrahlung"), from Z_m to Z_n, with probability dW = A_m^n dt in a time dt, a statistical law he compares with radioactive decay;
- absorption under radiation of density ρ at frequency ν ("Einstrahlung"), from Z_n to Z_m, with dW = B_n^m ρ dt;
- emission under the same radiation, from Z_m to Z_n, with dW = B_m^n ρ dt.

The third is called today stimulated emission; Einstein groups it with the second as "Zustandsänderungen durch Einstrahlung", changes of state by irradiation, by analogy with a resonator on which an oscillating field does positive or negative work depending on the phases [@einstein1917quantentheorie, 123]. {{index:stimulated emission}}

Equilibrium requires, in his words, "daß pro Zeiteinheit durchschnittlich ebenso viele Elementarprozesse vom Typus (B) stattfinden als von den Typen (A) und (B′) zusammen": as many elementary absorptions per unit time, on average, as emissions of both kinds together [@einstein1917quantentheorie, 124]. With the populations of {{ref:eq:canonical}},

p_n e^{−ε_n/(kT)} B_n^m ρ = p_m e^{−ε_m/(kT)} (B_m^n ρ + A_m^n).  {#eq:detailed-balance}

We can now solve for ρ. If ρ grows without bound as T does, which the Rayleigh–Jeans limit of Section {{ref:sec:rayleigh-jeans}} requires, the exponentials tend to 1 and the A term becomes negligible, so p_n B_n^m = p_m B_m^n. The A and B coefficients are properties of the molecule, independent of T, so this relation holds at every temperature, and {{ref:eq:detailed-balance}} gives

ρ = (A_m^n/B_m^n) · 1/(e^{(ε_m − ε_n)/(kT)} − 1).  {#eq:einstein-rho}

Wien's displacement law {{ref:eq:planck-displacement}} asks that ρ be ν³ times a function of ν/T. The exponent must then be a constant times ν/T, so ε_m − ε_n = hν, and A_m^n/B_m^n = α ν³ with α independent of the molecule. The low-frequency limit fixes α: there ρ ≈ (A/B) kT/(hν), and equating it with the mode count times kT, {{ref:eq:rayleigh-jeans}}, gives

A_m^n/B_m^n = 8π h ν³/c³.  {#eq:a-over-b}

With that, {{ref:eq:einstein-rho}} is Planck's law {{ref:eq:planck-law}}. Three things are new. The derivation needs no model of the emitter beyond its discrete states. The energy of a transition is hν, the frequency condition of Bohr's atom ({{ref:ch:34}}). And the law cannot be had without the third process: drop B_m^n, and {{ref:eq:detailed-balance}} gives ρ proportional to e^{−hν/(kT)}, Wien's law, which fails at low frequency.

The ratio of stimulated to spontaneous emission is B_m^n ρ/A_m^n = 1/(eˣ − 1), the same n̄ as before. At the cosmic background's peak it is {{eval:number(ch31.stimulated_over_spontaneous(ch31.peak_ghz() * 1e9), 3)}}, and at 1 GHz {{eval:number(ch31.stimulated_over_spontaneous(1e9), 3)}}. Where the modes are crowded, stimulated emission dominates, each emitted quantum joins a mode already occupied, and the radiation behaves as a classical wave amplified in phase.

The paper's second question concerns momentum. A body that radiates energy ε all in one direction recoils with momentum ε/c, while a spherical wave carries none away [@einstein1917quantentheorie, 122]. Einstein finds that the theory is consistent only if the elementary processes are fully directed, "wenn wir jene Elementarprozesse als vollständig gerichtete Vorgänge auffassen" [@einstein1917quantentheorie, 122]: a quantum of energy hν carries momentum hν/c in a definite direction, in emission as in absorption.

::: sim
`ch31.stimulated_over_spontaneous` evaluates `photons.bose_einstein_occupation` at {{eval:ch31.temperature()[0]}} K; `ch31.a_over_b` is {{ref:eq:a-over-b}}, {{eval:number(ch31.a_over_b(1e9), 4)}} J s m⁻³ at 1 GHz.
:::

## Counting the quanta {#sec:bose}

The mode count of Section {{ref:sec:modes}} can be read as a count of cells for the quanta themselves. A quantum of frequency ν has momentum p = hν/c. The momenta between p and p + dp in a volume V fill a region of phase space of volume V × 4πp² dp, and if each quantum state takes a cell of volume h³, with two states of polarization, the number of states is

g = 2 × 4π p² dp V/h³ = 8π ν² dν V/c³,  {#eq:cells}

the mode count {{ref:eq:mode-density}} again, now in the language of particles. A derivation of Planck's law from a count of light quanta in cells of this kind is Bose's, of 1924 [@bose1924]; the steps below follow the standard reconstruction, and his paper's own steps are still to read. The occupation follows from counting alone. Distribute n indistinguishable quanta among the g cells of one band: the number of arrangements is the count of {{ref:eq:complexions}}, with n marks and g − 1 walls ({{ref:fig:marks}}),

W = (n + g − 1)!/(n! (g − 1)!).  {#eq:bose-count}

Planck's count of elements among resonators and this count of quanta among cells are one formula; what is counted has changed. With Stirling's form for large n and g, ln W ≈ (n + g) ln(n + g) − n ln n − g ln g. The entropy k Σ ln W over all bands is greatest, at a fixed total energy Σ n hν and with no limit on the number of quanta, where the derivative of ln W with respect to n, ln((n + g)/n), equals hν/(kT) in every band. Then

n/g = 1/(e^{hν/(kT)} − 1),  {#eq:bose-occupation}

the occupation of {{ref:eq:mean-energy}}, and with {{ref:eq:cells}} and hν per quantum, Planck's law. No oscillator and no wall enters. The quanta are indistinguishable: an arrangement is fixed by how many quanta each cell holds, and exchanging two quanta gives no new arrangement. In the dilute limit, n ≪ g, the count tends to gⁿ/n!, the count of distinguishable quanta, gⁿ, divided by the n! exchanges among them; the same maximization then gives n/g = e^{−hν/(kT)}, Wien's law. {{index:indistinguishable particles}}

## The Stefan–Boltzmann constant {#sec:stefan}

The total energy density is the integral of Planck's law over all frequencies. With x = hν/(kT),

u_total = (8π h/c³) (kT/h)⁴ ∫₀^∞ x³/(eˣ − 1) dx.  {#eq:total-integral}

For x > 0, 1/(eˣ − 1) = e⁻ˣ/(1 − e⁻ˣ) = Σ_{m=1}^∞ e^{−mx}, a geometric series of positive terms, so the integral of the sum is the sum of the integrals (the monotone convergence theorem); Planck integrated term by term in this way in 1901 [@planck1901, 562]. Each term is ∫₀^∞ x³ e^{−mx} dx = 3!/m⁴, so

∫₀^∞ x³/(eˣ − 1) dx = 6 ζ(4),  ζ(4) = Σ_{m=1}^∞ 1/m⁴.  {#eq:zeta-integral}

The sum ζ(4) is found exactly from a Fourier series. On −π < x < π, the function x² has the series x² = π²/3 + 4 Σ_{n=1}^∞ (−1)ⁿ cos(nx)/n², its coefficients (1/π)∫x² cos(nx) dx worked by two integrations by parts. Parseval's theorem sets the mean square of a function equal to the sum of the squares of its coefficients: (1/π) ∫_{−π}^{π} x⁴ dx = 2(π²/3)² + Σ_{n=1}^∞ 16/n⁴. The left side is 2π⁴/5, so 16 ζ(4) = 2π⁴/5 − 2π⁴/9 = 8π⁴/45, and

ζ(4) = π⁴/90.  {#eq:zeta4}

Its value is {{eval:number(ch31.zeta4_exact(), 10)}}. A sum can also be enclosed without the theorem. The terms decrease, so the tail past N is less than the integral ∫_N^∞ dx/x⁴ = 1/(3N³), and the partial sum to N = 1000 with that bound puts ζ(4) between {{eval:number(ch31.zeta4_bounds()[0], 13)}} and {{eval:number(ch31.zeta4_bounds()[1], 13)}}, an interval that holds π⁴/90. Planck's 1.0823 is ζ(4) to five figures [@planck1901, 562]. Putting {{ref:eq:zeta-integral}} and {{ref:eq:zeta4}} into {{ref:eq:total-integral}},

u_total = a T⁴,  a = 8π⁵ k⁴/(15 h³ c³).  {#eq:radiation-constant}

The power leaving a hole of unit area is the energy density times c times the average of cos θ over the directions that leave, each weighted by the solid angle. Over the hemisphere, ∫ cos θ dΩ = 2π ∫₀^{π/2} cos θ sin θ dθ = π, and divided by the full 4π this is ¼. The flux is therefore c u_total/4 = σT⁴, with

σ = a c/4 = 2π⁵ k⁴/(15 h³ c²).  {#eq:stefan-constant}

From the exact h, k and c of the SI, σ = {{eval:number(ch31.stefan_constant(), 10)}} W m⁻² K⁻⁴. The 2022 CODATA recommended value is printed as 5.670 374 419... × 10⁻⁸ W m⁻² K⁻⁴, exact, with no standard uncertainty [@codata2022sigma]; the two agree to every printed digit, the computed value differing from the printed one by {{eval:number(ch31.sigma_digits_agree(), 2)}} of a unit in the last printed place, which is the truncation of the print. Kurlbaum's measurement as Planck reduced it, a = 7.061 × 10⁻¹⁵ erg cm⁻³ K⁻⁴ with c = 3 × 10¹⁰ cm/s, gives σ = {{eval:number(ch31.kurlbaum_sigma(), 4)}} W m⁻² K⁻⁴, {{eval:number(100 * (1 - ch31.kurlbaum_sigma() / ch31.stefan_constant()), 2)}} per cent low. At {{eval:ch31.temperature()[0]}} K a black surface radiates σT⁴ = {{eval:number(ch31.flux_at(ch31.temperature()[0]) * 1e6, 4)}} μW/m². {{index:Stefan–Boltzmann constant}}

The integral {{ref:eq:total-integral}} can also be taken as a sum. Simpson's rule on 4000 panels from x = 0 to x = 60, beyond which the integrand holds less than 2 × 10⁻²¹ of the total, gives at {{eval:ch31.temperature()[0]}} K a total {{eval:number(ch31.quadrature()[0], 12)}} J/m³, differing from a T⁴ by {{eval:number(ch31.quadrature()[2], 3)}} J/m³; Richardson's estimate from 2000 panels, the difference of the two sums over 15 since Simpson's error falls as the fourth power of the panel width, is {{eval:number(ch31.quadrature()[1], 3)}} J/m³. The discrete sum of panels and the continuous integral differ by about one part in 10¹⁰, and the estimate of that difference is right to its first two figures.

::: sim
`photons.radiation_constant` is {{ref:eq:radiation-constant}} by the engine's Quantity arithmetic from the exact constants; `photons.planck_energy_density_by_quadrature` is the Simpson sum with Richardson's estimate; `ch31.zeta4_bounds` the enclosure of ζ(4), and `ch31.stefan_constant` a c/4.
:::

## Energy fluctuations and Compton recoil {#sec:fluctuations-compton}

Two arguments turn the blackbody spectrum from a law of wall oscillators into direct evidence for localized momentum-carrying light quanta: Einstein's 1909 fluctuation variance of cavity radiation, and Arthur Compton's 1923 relativistic scattering experiment.

::: proof Einstein's 1909 wave-particle energy fluctuation formula
Consider a small sub-volume V inside an equilibrium cavity held at temperature T, exchanging energy freely with the surrounding radiation field. Within a narrow frequency band from ν to ν + dν, the mean energy in V is Ē = V dν u(ν, T). In the canonical ensemble (with β = 1/(kT)), the mean energy and energy variance are successive derivatives of the partition function Z = Σ_n e^{−β E_n}:

Ē = −∂(ln Z)/∂β,   ⟨(ΔE)²⟩ = ⟨E²⟩ − Ē² = ∂²(ln Z)/∂β² = −∂Ē/∂β = k T² (∂Ē/∂T).

Step 1: Write Planck's mean energy {{ref:eq:mean-energy}} in terms of a convenient mode-count factor C = 8π ν² V dν / c³:

Ē = C hν / (e^{hν/(kT)} − 1).

Step 2: Differentiate Ē explicitly with respect to T at fixed ν and V using the chain rule on x = hν/(kT), where ∂x/∂T = −hν/(k T²) = −x/T:

∂Ē/∂T = C hν · [−eˣ / (eˣ − 1)²] · (−hν/(k T²)) = (C h² ν² / (k T²)) · eˣ / (eˣ − 1)².

Step 3: Multiply by k T² and rewrite eˣ = (eˣ − 1) + 1 to separate the fraction into two terms:

⟨(ΔE)²⟩ = C h² ν² · [(eˣ − 1) + 1] / (eˣ − 1)² = C h² ν² [1/(eˣ − 1) + 1/(eˣ − 1)²].

Step 4: Express both terms back in terms of Ē = C hν / (eˣ − 1), noting that C h² ν² / (eˣ − 1) = hν Ē and C h² ν² / (eˣ − 1)² = Ē² / C:

⟨(ΔE)²⟩ = hν Ē + (c³ / (8π ν² V dν)) Ē².  {#eq:einstein-fluct}

The two terms carry distinct physical origins. In the Wien limit (hν ≫ kT), the first term hν Ē dominates: writing Ē = n̄ hν gives ⟨(Δn)²⟩ = n̄, the exact Poisson shot-noise variance of independent, localized quanta of energy hν. In the Rayleigh–Jeans limit (hν ≪ kT), the second term Ē² / C dominates: it is the exact classical-wave interference variance of superposed random-phase electromagnetic modes occupying the C = 8π ν² V dν / c³ modes of the cavity. Neither a purely continuous wave theory nor a purely independent-particle theory yields both terms together; Planck's law forces light to carry both fluctuation mechanisms simultaneously.
:::

::: figure duality-interference
{{svg:qm07.two_slit_interference}}
Coherent two-slit wave interference intensity |ψ₁ + ψ₂|² compared against the classical incoherent sum |ψ₁|² + |ψ₂|², illustrating the wave-interference contribution alongside discrete single-quantum detection events.
:::

While energy fluctuations remained indirect, Compton's 1923 X-ray scattering experiment off nearly free graphite electrons tested Einstein's 1917 directed momentum p = hν/c directly in a single two-body collision.

::: proof Compton's 1923 relativistic wavelength shift
Take an incoming photon of frequency ν, energy E_γ = hν, and momentum p_γ = hν/c travelling along +x, striking an electron of rest mass m_e initially at rest (E_0 = m_e c², p_0 = 0). After scattering by angle θ, the photon leaves with frequency ν' and momentum p_γ' = hν'/c, while the electron recoils with relativistic momentum p_e and total energy E_e = √(p_e² c² + m_e² c⁴).

Step 1: Energy conservation isolates the recoil electron's energy:

hν + m_e c² = hν' + E_e   ⟹   E_e = h(ν − ν') + m_e c².

Square both sides:

E_e² = p_e² c² + m_e² c⁴ = h²(ν − ν')² + 2 m_e c² h(ν − ν') + m_e² c⁴.

Cancel m_e² c⁴ from both sides:

p_e² c² = h² ν² − 2 h² ν ν' + h² ν'² + 2 m_e c² h(ν − ν').  {#eq:compton-e}

Step 2: Two-dimensional momentum conservation gives p_e = p_γ − p_γ'. Taking the squared magnitude using the law of cosines and multiplying by c² gives

p_e² c² = h² ν² + h² ν'² − 2 h² ν ν' cos θ.  {#eq:compton-p}

Step 3: Subtract {{ref:eq:compton-p}} from {{ref:eq:compton-e}}. Both h² ν² and h² ν'² cancel identically:

0 = −2 h² ν ν' (1 − cos θ) + 2 m_e c² h(ν − ν').

Divide both sides by 2 h m_e c² ν ν' and substitute λ = c/ν, λ' = c/ν':

(ν − ν')/(ν ν') = 1/ν' − 1/ν = (h / (m_e c²)) (1 − cos θ)   ⟹   λ' − λ = (h / (m_e c)) (1 − cos θ).  {#eq:compton-shift}

The coefficient λ_C = h / (m_e c) = 2.426 310 238 67 × 10⁻¹² m (2.426 pm) is the electron Compton wavelength. For Molybdenum K-α X-rays (λ = 70.9 pm) scattered at θ = 90°, the shift is Δλ = λ_C = 2.426 pm (a 3.4% shift), whereas at θ = 180° (backscatter) the maximum shift is 2 λ_C = 4.853 pm. Classical Thomson scattering predicts zero wavelength shift at every angle; the observed angle-dependent shift Δλ ∝ 1 − cos θ settled the existence of directed photon momentum beyond dispute.
:::

::: sim
Standalone general-solver `.scene` runs for cavity radiation and thermal quanta live in `worlds/tier7/` and `worlds/book/` (evaluated alongside the `COBE_FIRAS` microwave background spectrum in `simulation/datasets/blackbody.py` and `tools/book_figures/ch31.py`).
:::

::: example ch32-solar-cmb Solar peak wavelength, Stefan–Boltzmann flux, and CMB photon density
1. *Wien's displacement law for the Sun and the cosmic microwave background:* Differentiating Planck's spectral density u(λ, T) ∝ λ⁻⁵ / (e^{h c / (λ k_B T)} − 1) with respect to x = h c / (λ k_B T) yields the transcendental equation (5 − x) e^x = 5, whose unique positive root is x_* = 4.96511423, giving λ_max T = h c / (x_* k_B) = 2.897772 × 10⁻³ m·K. For the solar photosphere at T = 5772 K, λ_max = 502.0 nm (green–yellow visible light); for the COBE FIRAS cosmic microwave background at T = 2.7255 K, λ_max = 1.063 mm (microwave band, frequency peak at ν_max = 2.82144 k_B T / h = 160.2 GHz).
2. *CMB photon number density:* Integrating n_γ = ∫_0^∞ [8π ν² / (c³ (e^{h ν / (k_B T)} − 1))] dν = (8π (k_B T / (h c))³) ∫_0^∞ [x² / (e^x − 1)] dx and using ∫_0^∞ x² / (e^x − 1) dx = 2 ζ(3) ≈ 2.40411 gives

n_γ = 16π ζ(3) (k_B T / (h c))³ = 2.0287 × 10⁷ (T / K)³ m⁻³.

At T = 2.7255 K, every cubic centimetre of empty intergalactic space holds n_γ ≈ 410.7 relic black-body photons—outnumbering ordinary baryons by more than a billion to one.
:::

## Light that comes in quanta {#sec:quanta-end}

The radiation of a cavity is fixed by its temperature alone. Its modes, counted, number 8πν²/c³ per unit volume and frequency, and the error of that count is a share (15/(16π³))(λ_T/L)² of the energy. Equipartition gives each mode kT and the cavity an infinite energy; the measured spectrum gives each mode hν/(e^{hν/kT} − 1), which Planck obtained by dividing a resonator's energy into elements hν, Einstein by treating light of low density as independent quanta and then by balancing emission and absorption with a stimulated term, and the count of indistinguishable quanta in cells of h³ by counting alone. Einstein's 1909 fluctuation variance splits that cavity noise into a Poisson shot-noise term and a wave-interference term side by side, and Compton's 1923 X-ray scattering measures the directed recoil momentum hν/c directly in a single collision. The sky's microwave background follows this law at 43 frequencies, its residuals with a χ² of {{eval:number(ch31.residual_fit()[3], 4)}} for {{eval:ch31.residual_fit()[4] - 1}} degrees of freedom, at 2.72548 ± 0.00057 K. Light comes in quanta of energy hν and momentum hν/c. The next question is whether matter also behaves as a wave.

## Problems

::: problem kirchhoff-filter conceptual
A cavity at temperature T contains a body whose absorptivity is 0.2 at 500 THz and 0.9 at 50 THz. What does the second law fix about its emission at each of these frequencies, and what would go wrong if its emission at 500 THz were the black body's?
::: shows
That e_ν/a_ν is the black body's (c/4)u(ν, T) at each frequency, so the body emits 0.2 and 0.9 of the black body's power at the two frequencies; and that emission at 500 THz equal to the black body's would, with a filter passing that band, carry a net flow of heat from the body to the wall at one temperature.
:::

::: problem edge-count derivation
Derive {{ref:eq:count-exact}} from G₃ = 1 + 6P₁ + 12P₂ + 8P₃ and {{ref:eq:count}}, and show that a scalar field vanishing on the walls, with one state per positive triple, has the count πR³/6 − 3πR²/8 + O(R). Which of the two counts has a surface term, and why does the electromagnetic one lose it?
::: shows
The elimination of P₃, the cancellation of 12P₂/4 against 3P₂, the face term of the scalar count from the three quarter-discs of area πR²/4 each, half of whose points lie on the excluded planes, and the restoration of that term by the single polarization of the triples with one zero.
:::

::: problem planck-limit derivation
From Planck's entropy {{ref:eq:planck-s}}, show that letting ε → 0 at fixed U gives U = kT, and that for ε = hν and U ≪ hν the entropy gives Wien's law {{ref:eq:wien-exponential}}. What is the first omitted term of U in each limit?
::: shows
S → k ln(U/ε) + k + O(ε/U) and dS/dU = k/U; for U ≪ hν, dS/dU ≈ (k/(hν)) ln(hν/U), so U = hν e^{−hν/(kT)}; the omitted terms −½ε in the first and +hν e^{−2hν/(kT)} in the second.
:::

::: problem einstein-volume derivation
Starting from Wien's law, derive {{ref:eq:wien-entropy}} and {{ref:eq:volume-entropy}}. Then repeat the calculation with the Rayleigh–Jeans law and show that the entropy's dependence on volume is no longer that of independent points.
::: shows
The integration of 1/T = dS/dE at fixed v; for Rayleigh–Jeans, 1/T = 8πν²k v dν/(c³E), S = (8πν²k v dν/c³) ln E + f(v), whose dependence on v at fixed E is not proportional to E ln v.
:::

::: problem stimulated estimate
Estimate the ratio of stimulated to spontaneous emission for a visible transition at 500 THz in a lamp whose radiation is a black body's at 3000 K, and for a transition at 1.4 GHz in the cosmic background at 2.725 K. In which is the radiation better described as a classical wave?
::: shows
x = hν/(kT) ≈ 8.0 and ≈ 0.025, so ratios of about 3 × 10⁻⁴ and about 40; the second, where each mode holds many quanta.
:::

::: problem sigma-computation computational
Using the exact SI values of h, k and c, compute σ = 2π⁵k⁴/(15h³c²) in binary64 and with outward rounding, and compare both with the CODATA value printed as 5.670 374 419... × 10⁻⁸ W m⁻² K⁻⁴. Then compute the integral {{ref:eq:zeta-integral}} by Simpson's rule on 0 < x < 60 with 50, 100 and 200 panels, and show that the error falls as the fourth power of the panel width.
::: shows
σ to ten figures and an interval of a few units in the sixteenth figure that holds the printed digits; the three Simpson sums, their differences from π⁴/15 in ratios near 16, and the treatment of the integrand at x = 0, where x³/(eˣ − 1) tends to 0.
:::

::: problem firas-shift computational
Using the 43 rows of the FIRAS file, fit the residuals by a shift of temperature as in Section {{ref:sec:firas}}, and then also by a shift together with a multiple of the Galaxy model in column 5. How does the temperature shift and its uncertainty change, and what does the second fit's χ² say about the Galaxy's share?
::: shows
The two weighted least-squares fits with their normal equations, δT and its σ in each, the χ² of each with its degrees of freedom, and a statement in standard uncertainties of whether the Galaxy coefficient differs from zero.
:::

## Further reading

Planck's paper of 1901 is short and can be read in an afternoon [@planck1901]; Einstein's two papers carry the argument from the quanta of 1905 to the coefficients of 1917 [@einstein1905heuristic; @einstein1917quantentheorie]. The FIRAS spectrum is published with its table [@fixsen1996firas], and the temperature of the background is reviewed by Fixsen [@fixsen2009temperature].
