# Optics

On Monday 15 March 1819 François Arago read to the Académie des sciences the report of the commission that had judged the prize on the diffraction of light. One of the commissioners, Siméon-Denis Poisson, had taken the integrals of the winning memoir and drawn from them a consequence that looked absurd: behind an opaque circular screen, at the centre of its shadow, the light should be as bright as if the screen were not there. "Cette conséquence a [été soumise] à l'épreuve d'une expérience directe, et l'observation a parfaitement confirmé le calcul."[@arago1819, 236][^arago-french] {{experiment:arago-spot-1819}}{{chronology:fresnel1819-prize}}{{index:Poisson, Siméon-Denis}}{{index:Arago, François}} The memoir was Augustin Fresnel's. In a note printed with it he gave the shortest proof of Poisson's theorem and the size of the screen Arago had used: a disc 2 millimetres across, stuck by its centre with a little soft wax to a plate of glass with parallel faces.[@fresnel1866, 368–369]{{index:Fresnel, Augustin}}

[^arago-french]: "L'un de vos commissaires, M. Poisson, avait déduit des intégrales rapportées par l'auteur le résultat singulier que le centre de l'ombre d'un écran circulaire […] devait, lorsque les rayons y pénétraient sous des incidences peu obliques, être aussi éclairé que si l'écran n'existait pas" [@arago1819, 236]: one of your commissioners, M. Poisson, had deduced from the integrals the author reports the singular result that the centre of the shadow of a circular screen must, when the rays fall on it at small obliquities, be as bright as if the screen were absent. "This consequence was put to the test of a direct experiment, and the observation confirmed the calculation perfectly." The translations are the book's; the word elided is illegible in the scan read, and the two words in brackets are the sense of a damaged line.

A bright point in a shadow is a fact no ray of light can explain. A ray runs straight past the disc's rim; by rays the centre of the shadow is dark at any distance. By waves it is bright at every distance and in every colour, since the light from the ring of wavefront just outside the rim arrives at the centre in step with itself. The spot decided between two pictures of light, and it left the older picture standing as a limit: rays describe light well wherever the wavelength is small beside the things it passes, and the question this chapter ends on is how small, with a bound.

The chapter treats light in matter. {{ref:ch:19}} found that Maxwell's equations in empty space make waves that run at c; here those waves enter glass and water, slow down, turn at a surface, split into colours, add and cancel. The order is logical: why light is slower in matter, and how much (Sections 20.1 and 20.2); the laws of reflection and refraction derived three ways, from the ray, the wavefront and the field (Sections 20.3 to 20.5); interference, with Young's experiments and Newton's rings read in Newton's own measurements (Sections 20.6 and 20.7); diffraction and Poisson's spot (Section 20.8); rays as the limit of waves, with its bound (Section 20.9); and light from a charge that outruns it (Section 20.10). The history runs inside each section, each statement shown in its own form and mapped to the modern law. Two threads of the book carry the chapter: thread 4, rays earned as the short-wavelength limit of waves computed on a grid, and thread 5, the history from Fermat's letters of 1657 and 1662 to Cherenkov's light of 1934.

## Light in matter {#sec:matter}

A light wave is a field, and three pictures describe one beam of it. The *field* is the electric vector at each place and moment; for a plane wave of one colour travelling along a unit vector k̂ through a uniform medium,

E(x, t) = E₀ cos(k k̂ · x − ω t),  {#eq:plane-wave}

with ω the angular frequency and k the wavenumber. A *wavefront* is a surface on which the phase k k̂ · x − ω t has one value at one moment: here a plane at right angles to k̂, moving along it at the phase speed ω/k. A *ray* is a line along which the wavefronts advance, here a straight line along k̂. The field carries amplitude and phase at every point; the wavefront keeps only where one phase stands; the ray keeps only the direction of travel. Yellow light of vacuum wavelength 589.3 nm in N-BK7 glass shows the three at their sizes: the field rises and falls 5.087 × 10¹⁴ times a second, the wavefronts of equal phase stand 388.5 nm apart, and the ray is a line with no length scale at all.

In empty space the wave equation, {{ref:eq:19/wave-equation}}, sets the phase speed at c = 1/√(μ₀ ε₀). In a medium whose charges answer the field in proportion to it, the electric constant ε₀ is replaced by ε₀ ε_r, with ε_r the medium's relative permittivity, and the same two curls give a wave at

v = c/n,  n = √(ε_r μ_r),  {#eq:index}

with μ_r = 1 for glass and water in light's fields. The number n is the {{define:refractive index}}. The frequency of the wave is the source's and stays the same on entering the medium; the wavelength becomes λ/n.

The index is set by the electrons. Model one as a charge q of mass m bound by a spring of natural angular frequency ω₀, driven by the field E₀ cos ωt. Its steady displacement is x = (q E₀/m) cos ωt/(ω₀² − ω²), and N such electrons per volume give the medium a polarization N q x per volume. Below the resonance the displacement follows the field in step, and in a dilute medium the relative permittivity becomes

n² = 1 + N q²/(ε₀ m (ω₀² − ω²)).  {#eq:oscillator-index}

Each sheet of electrons radiates a wave a quarter cycle behind the wave that drives it, and the sum of the driving wave and the sheets' waves is a wave delayed by (n − 1) Δz/c for each thickness Δz: the slowing is the electrons' own light added to the light that passes.[@feynman1963v1, chap. 31] In a dense medium each electron feels its neighbours' fields too, and Lorentz's correction makes the law (n² − 1)/(n² + 2) = N α/(3 ε₀), with α the polarizability of one molecule; the IAPWS formula for water used below has this form.

Writing the frequencies as vacuum wavelengths, ω = 2π c/λ and ω₀ = 2π c/λ₀, turns the sum over kinds of bound electron into Sellmeier's formula,

n² − 1 = Σ_j B_j λ²/(λ² − C_j),  B_j = N_j q² λ_j²/(4π² ε₀ m c²),  C_j = λ_j².  {#eq:sellmeier}

Each term is an oscillator whose resonance lies at λ_j = √C_j. SCHOTT's datasheet for N-BK7, the commonest optical glass, gives three: B = 1.039612120, 0.231792344 and 1.010469450, and C = 0.006000699, 0.0200179144 and 103.56065300 μm², with resonances at 77.46 nm and 141.5 nm in the ultraviolet and 10.18 μm in the infrared.[@schott2014nbk7] Visible light lies between them, and on that stretch every term's denominator grows with λ, so n falls as λ rises. At the helium line d, 587.6 nm, the formula gives 1.51680, the catalogue's n_d; at 400 nm it gives 1.53085 and at 699 nm 1.51309, each with a range below 1.2 × 10⁻¹⁵ from the arithmetic ({{ref:fig:dispersion}}).

The datasheet does not say whether its indices are measured against air or against vacuum. The book reads them as against vacuum. Read against air at 20 °C and 101 325 Pa, whose index at 589.3 nm is 1.000272 by the modified Edlén equation, every N-BK7 index against vacuum would be larger by n (n_air − 1) = 4.1 × 10⁻⁴; the critical angle into air computed below would fall by 0.014°, a shift larger than any range quoted for it here, which are ranges on the reading against vacuum.

::: figure dispersion
{{svg:ch20.dispersion}}
N-BK7's index falls from 1.531 at 400 nm to 1.513 at 700 nm, and Sellmeier's formula passes through every index the datasheet prints. The blue line is equation {{num:eq:sellmeier}} with SCHOTT's constants, read against vacuum; the hollow pink dots are the datasheet's printed indices from 312.6 to 852.1 nm, which the formula reproduces within 1.5 × 10⁻⁵ (the datasheet states no tolerance for a melt, so the dots carry no bar). The dotted lines mark the hydrogen lines F (486.1 nm) and C (656.3 nm) and the helium line d (587.6 nm).
:::

A crest runs at c/n. A pulse is a sum of nearby colours, and its envelope runs where their phases agree, at dω/dk. With k = n ω/c, dk/dω = (n + ω dn/dω)/c, and since dλ/dω = −λ/ω the envelope's index is

n_g = n − λ dn/dλ.  {#eq:group-index}

For N-BK7 at 589.3 nm the group index is 1.54116 ± 3.7 × 10⁻⁶ against the phase index 1.51673: a pulse runs 1.6 per cent slower than a crest. The two speeds differ because the index depends on the colour, and that dependence, the *dispersion*, is the subject of Section 20.5.

::: sim
`indices.sellmeier` and `simulation.datasets.optics.n_bk7` hold equation {{num:eq:sellmeier}} with SCHOTT's constants and refuse a wavelength outside 312.6 to 2325.4 nm (A11.62); `water()` is the IAPWS R9-97 formula, its range 1.5 × 10⁻⁵ the release's stated accuracy, and `air()` the modified Edlén equation with 1.9 × 10⁻⁷. `indices.group_index` takes dn/dλ by a central difference whose error is estimated from the same difference at half the step: 1.54116 ± 3.7 × 10⁻⁶. The figure is `tools/book_figures/ch20.py` `dispersion`.
:::

## How fast: the sign and the size {#sec:speed}

The slowing of equation {{num:eq:index}} decided between two theories before anyone could compute an index. Newton's corpuscles are pulled into a denser medium at its surface: their speed along the surface is kept and their speed across it grows, so that v₁ sin θ₁ = v₂ sin θ₂, and the sine law sin θ₁/sin θ₂ = n then requires v₂ = n v₁, light faster in water. The wave theory requires v₂ = v₁/n. For water at 589.3 nm, n = 1.33335 against vacuum, the two predictions are 2.248 × 10⁸ m/s and 3.997 × 10⁸ m/s.

In 1849 Hippolyte Fizeau measured light's speed in air over 8633 m with a wheel of 720 teeth, the first measurement made on the ground.[@fizeau1849, 91–92] On 6 May 1850 Léon Foucault gave the Académie, in his own later words, "le résultat d'une expérience différentielle sur la vitesse de la lumière dans deux milieux d'inégales densités", made with a turning mirror.[@foucault1862, 501] {{chronology:foucault1850-water}} The light that had crossed water had taken the longer time: the sign of the wave theory.[^foucault1850]

[^foucault1850]: "The result of a differential experiment on the speed of light in two media of unequal densities" [@foucault1862, 501]; the translation is the book's. The note of 1850 itself, *Comptes rendus* 30, 551, has not been read for this book, and the dossier lists it as untraced; the sign of its result is the one every later account gives, and its size the note prints in words with no figure.

Twelve years later Foucault turned the same mirror on the speed itself, "la vitesse absolue de la lumière dans l'espace".[@foucault1862, 501] {{experiment:foucault-1862-speed}}{{chronology:foucault1862-speed}}{{index:Foucault, Léon}} His line of experiment, folded by repeated reflections, had grown from 4 to 20 metres, and a toothed screen driven by clockwork timed the mirror's turning. He wrote: "Suivant les données reçues, cette vitesse serait de 308 millions de mètres par seconde, et l'expérience nouvelle du miroir tournant donne, en nombre rond, 298 millions." Of its accuracy he wrote that "les corrections qu'il pourra subir ne devront pas s'élever au delà de 500 000 mètres".[@foucault1862, 502][^foucault-translation]

[^foucault-translation]: "According to the received data, this speed would be 308 million metres a second, and the new experiment of the turning mirror gives, in round numbers, 298 million"; "the corrections it may undergo should not rise beyond 500 000 metres" [@foucault1862, 502]. The translations are the book's.

::: example foucault-verdict Foucault's speed against the defined c
The question is how far Foucault's 298 million metres a second lies from the speed of light, in standard uncertainties.

The strategy is to read his stated bound as the limit of a rectangular distribution, the convention of `docs/DATA.md` for a stated maximum: σ = a/√3 = 500 000/√3 = 288 675 m/s. The prediction beside it is the speed of light in vacuum, exact since the metre was defined by it in 1983: 299 792 458 m/s. His figure is a speed in space, as his title says, so no correction for air's index enters.

The difference is 1 792 458 m/s, 0.598 per cent of c, and in standard uncertainties 1 792 458/288 675 = 6.21σ. The verdict is that the figure disagrees: every value the prediction allows lies beyond 5σ.

The result signifies that Foucault's bound was too small, and by a factor of about 3.6: his figure moved the received 308 million toward c by 4.6 times the distance he left, and his own estimate of what remained was 500 000 m/s where 1.8 million remained. A stated bound is a judgement about systematic errors, and the verdict tests that judgement.
:::

::: sim
[Foucault's turning mirror](preset:FOUCAULT_SPEED_OF_LIGHT_1862) runs a ray of 589.3 nm out over 20 m of air to a mirror and back: its front stands at 11.988 m at 40 ns, has turned by 80 ns, and the round trip takes 40 m × 1.000272/c = 133.46 ns. Its evidence row sets the dataset LIGHT_SPEED's figure, 2.98 × 10⁸ ± 2.89 × 10⁵ m/s (`kind="maximum"`), beside c by `simulation.data.compare`: 6.21σ, disagrees. [Foucault's water](preset:LIGHT_SLOWER_IN_WATER) sends two rays 3 m, one through water and one through air: the water's front arrives (1.333349 − 1.000272) × 3 m/c = 3.333 ns later, where the corpuscles would put it about 2.50 ns ahead (A11.77).
:::

## Reflection and refraction from least time {#sec:fermat}

The law of reflection, that a ray leaves a mirror at the angle at which it arrived, was known in antiquity, and the Greek tradition derived it from the rule that light takes the shortest path from the eye to the object by way of the mirror.[^hero] Refraction defeated that rule: the bent path through a surface is longer than the straight one. In 1637 René Descartes printed the law of refraction in *La Dioptrique* in its geometric form. Rays passing obliquely from one transparent body into another that receives them more or less easily turn "en telle sorte, qu'ils se trouuent tousiours moins inclinés sur la superficie de ces cors, du costé où est celuy qui les reçoit le plus aysement", in proportion to the ease; and "cete inclination se doit mesurer par la quantité des lignes droites, comme CB ou AH, & EB ou IG, & semblables, comparées les vnes aux autres; non par celle des angles".[@descartes1637dioptrique, 100–101][^descartes-translation]{{chronology:descartes1637-dioptrique}}{{index:Descartes, René}} The lines AH and IG are the half-chords a circle about the point of incidence cuts off from the incident and the refracted ray: in the modern term, the sines of the angles to the normal. The ratio of the angles "varie a toutes les diuerses inclinations des rayons; au lieu que celle qui est entre les lignes AH & IG ou semblables, demeure la mesme en toutes les refractions qui sont causées par les mesmes cors".[@descartes1637dioptrique, 101]

[^descartes-translation]: "in such a way that they are always less inclined to the surface of these bodies on the side of the one that receives them more easily"; "this inclination must be measured by the size of the straight lines, such as CB or AH, and EB or IG, and the like, compared with one another; not by that of the angles"; the ratio of the angles "varies with all the different inclinations of the rays, whereas that between the lines AH and IG or the like stays the same in all the refractions caused by the same bodies" [@descartes1637dioptrique, 100–101]. The spelling is the edition's; the translations are the book's.

[^hero]: The attribution of the shortest-path proof of the law of reflection to Hero of Alexandria's *Catoptrica* is the standard one; the book has not read Hero's text, and the dossier lists it as untraced.

Pierre de Fermat could not accept Descartes's proof, which supposed light to pass more easily through hard bodies than through rare ones. In August 1657 he wrote to Marin Cureau de la Chambre, who had derived the equality of the angles of reflection from the principle "que la nature agit toujours par les voies les plus courtes", and proposed to find the law of refraction from the same principle if the media resist the light unequally.[@fermat1657, 354–357]{{chronology:fermat1657-letter}}{{index:Fermat, Pierre de}} He stated the problem in his own geometry: given two points C and A in two media separated by the line DB, of which the medium of C resists twice as much as the medium of A, find the point B on DB such that "la somme de CB et de la moitié de BA contienne la moindre de toutes les sommes pareillement prises".[@fermat1657, 358] Five years later, on 1 January 1662, after carrying out "toutes les équations, multiplications, antithèses et autres opérations de ma méthode", he reported to La Chambre that "mon principe donnoit justement et précisément la même proportion des réfractions que M. Descartes a établie", and added: "J'ai été si surpris d'un événement si peu attendu, que j'ai peine à revenir de mon étonnement."[@fermat1662, 461–462][^fermat-translation]{{chronology:fermat1662-least-time}}

[^fermat-translation]: "that nature always acts by the shortest ways" [@fermat1657, 354]; "the sum of CB and of half of BA is the least of all the sums taken likewise" [@fermat1657, 358]; "all the equations, multiplications, antitheses and other operations of my method"; "my principle gave exactly and precisely the same proportion of refractions that M. Descartes established"; "I was so surprised by an outcome so little expected that I can hardly recover from my astonishment" [@fermat1662, 461–462]. The translations are the book's.

::: margin
Fermat's "résistance" of a medium is its slowness, 1/v, which is n/c.
:::

The modern statement replaces Fermat's resistance by the index. Along a path from A to B through media whose index n may vary from place to place, the *optical path length* {{define:optical path length}} is

L = ∫ n ds,  {#eq:optical-length}

the integral along the path of n times the element of arc length ds. Since n ds = c ds/v = c dt, L/c is the time light takes along the path. *Fermat's principle* {{define:Fermat's principle}} states that light between two points follows a path along which L is stationary: every small change of the path, vanishing at the ends, changes L by an amount of second order in the change,

δ ∫ n ds = 0.  {#eq:fermat}

The word stationary is exact where Fermat's "least" is not: a concave mirror can send light along a path of greatest length among its neighbours, an objection Fermat answered in the same letter.[@fermat1657, 355] At a flat boundary between two uniform media the stationary path is also the least.

We can now derive the law of refraction from equation {{num:eq:fermat}}. A ray runs from A, a height a above a flat boundary, to B, a depth b below it and a horizontal distance d further on, and crosses the boundary at a distance x along it. Its optical length is a function of x alone:

L(x) = n₁ √(a² + x²) + n₂ √(b² + (d − x)²).  {#eq:fermat-length}

Its derivative is

dL/dx = n₁ x/√(a² + x²) − n₂ (d − x)/√(b² + (d − x)²) = n₁ sin θ₁ − n₂ sin θ₂,  {#eq:fermat-slope}

where θ₁ and θ₂ are the angles the two pieces of the path make with the normal. The path is stationary where dL/dx = 0:

n₁ sin θ₁ = n₂ sin θ₂.  {#eq:snell}

This is Snell's law. The second derivative, n₁ a²/(a² + x²)^{3/2} + n₂ b²/(b² + (d − x)²)^{3/2}, is positive for every x, so dL/dx rises strictly from negative at x = 0 to positive at x = d, crosses zero once, and the stationary path is the least. The law of reflection follows from the same steps with both pieces in one medium and B mirrored in the surface.

The mapping is term by term. Fermat's case of the medium of C resisting twice as much as the medium of A is n_C = 2 n_A; his sum of CB and half of BA is (n_C CB + n_A BA)/n_C, equation {{num:eq:fermat-length}} divided by n_C; his least sum is the stationary L. What carries over unchanged is the minimum and the geometry. What is reinterpreted is the resistance: Fermat's was a postulate, and in the wave theory n = c/v is the ratio of speeds of equation {{num:eq:index}}. What the modern form adds is the integral, which holds for a medium whose index varies continuously (Section 20.9), and the word stationary. Descartes's ratio of lines AH/IG is sin θ₁/sin θ₂ = n₂/n₁, the same law; his reading of it, the ratio of the "ease" with which the two bodies receive light, is v₂/v₁, which is the wave theory's ratio inverted. Both read the same sine law, and they disagree on which medium is the faster, the question Foucault's water settled in 1850.

A plane wave at 30° into N-BK7 (n_d = 1.51680) turns to asin(sin 30°/1.51680) = 19.247°, with a range of 1.4 × 10⁻¹³ degrees. From the glass into vacuum, sin θ₂ = 1.51680 sin θ₁ reaches 1 at the *critical angle* asin(1/1.51680) = 41.2452°; beyond it no refracted ray exists and all the light reflects.

::: example lifeguard The lifeguard's quickest path
The question is where a lifeguard 20 m up the beach should enter the water to reach a swimmer 10 m out and 30 m along the shore, running at 7 m/s and swimming at 2 m/s, and how much time the straight line loses.

The strategy is equation {{num:eq:fermat-length}} with the slownesses 1/v in place of the indices, since the time is ∫ ds/v. The crossing is where dT/dx = sin θ₁/7 − sin θ₂/2 changes sign; it is found by bisection on the proven sign of that derivative, which uses no form of Snell's law.

The bisection puts the crossing at 27.6212 m along the waterline and the least time at 10.0112 s; by hand, √(20² + 27.6212²)/7 + √(10² + 2.3788²)/2 = 4.8717 + 5.1395 = 10.0112 s. The straight line crosses at 20 m along and takes 11.1117 s, 1.1005 s longer. On the sand sin θ₁ = 0.809964 and in the water sin θ₂ = 0.231418, and their ratio is 3.5 ± 9 × 10⁻¹⁵, the ratio of the speeds ({{ref:fig:least-time}}).

The result signifies that the sine law is a property of quickest paths in general, with the speeds in the place of light's. The quickest path runs further on the fast sand to shorten the slow swim.
:::

::: figure least-time
{{svg:ch20.least_time}}
The quickest path from the lifeguard to the swimmer bends at the waterline, where the sines stand as the speeds. Left: the beach in metres, the path of least time (blue) through the crossing the bisection finds, and the straight line (dashed). Right: the time of the path through each crossing x, worked in the engine's arithmetic; it is least, 10.0112 s, at 27.6212 m (pink), and the straight line's crossing at 20 m costs 11.1117 s (grey).
:::

::: sim
`rays.fermat_crossing` in `engine/tier11d_optics/rays.py` bisects on the proven sign of n₁ sin θ₁ − n₂ sin θ₂ and returns the crossing and the stationary length with their ranges (A11.59). [The lifeguard's quickest path](preset:LIFEGUARD_FERMAT) reads crossing 27.6212 m, 10.0112 s ± 5 × 10⁻¹⁵, the straight line 11.11168 s, and sin θ₁/sin θ₂ = 3.5 ± 9 × 10⁻¹⁵. `fresnel.snell` gives 19.247° ± 1.4 × 10⁻¹³ for 30° into N-BK7 and `fresnel.critical_angle` 41.2452°, and refuses the refracted ray past it (A11.57).
:::

## Huygens's construction {#sec:huygens}

Christiaan Huygens derived the same law from the wavefront. In the *Traité de la lumière*, written in 1678 and printed in 1690, light is a motion propagated through an ethereal matter, and each particle the motion reaches becomes the centre of its own spherical wave. His construction for refraction reads, in Thompson's translation: let the piece C of the wave AC reach the surface at B while the piece A has already entered at A; "let us suppose that it transmits this movement less quickly, by one-third, for instance. Movement will then be spread from the point A, in the matter of the transparent body through a distance equal to two-thirds of CB, making its own particular spherical wave". The partial waves from every point K between A and B, each of radius two-thirds of the distance its piece of the front still had to run in the air, "have for a common tangent the straight line BN", and "it is BN … which terminates the movement that the wave AC has communicated within the transparent body".[@huygens1690, chap. III]{{chronology:huygens1690-traite}}{{index:Huygens, Christiaan}} From the figure he read the law: the sine of the angle of incidence has always the same ratio to the sine of the angle of refraction, "and that this ratio is the same as that of the velocity of the waves in the transparent substance which is towards AE to their velocity in the transparent substance towards AF".[@huygens1690, chap. III]

::: figure huygens
{{svg:ch20.huygens}}
Huygens's construction: while C runs on to B in the air, the wavelets from every point between A and B grow in the glass to two-thirds of the distance left, and their common tangent BN is the refracted front. The incident front AC (black) meets the surface at 45°; the wavelets (blue) are drawn from A and from points a quarter of AB apart; the tangent BN (pink) stands at the angle Snell's law gives for a speed ratio of 3 to 2, 28.1255° from the normal at the ray AN, from `fresnel.snell`.
:::

The mapping is again term by term. In the time t that C takes to reach B, CB = v₁ t, and the wavelet from A has the radius AN = v₂ t; Huygens's "two-thirds" is v₂/v₁. In the right triangles ABC and ABN with the common hypotenuse AB, CB = AB sin θ₁ and AN = AB sin θ₂, so

sin θ₁/sin θ₂ = CB/AN = v₁/v₂ = n₂/n₁,  {#eq:huygens}

equation {{num:eq:snell}} again. What carries over is the envelope: the refracted front is the tangent to the secondary waves. What was reinterpreted is the secondary wave itself. Huygens's partial waves are pulses with no period, since "the percussions at the centres of these waves possess no regular succession",[@huygens1690, chap. I] and he needed the argument that they are felt only where they touch the envelope, "where this movement occurs in much greater amount than anywhere else"; Fresnel gave each wavelet a phase, so that away from the envelope they cancel by interference, and the cancellation is the subject of Sections 20.8 and 20.9. What the modern form adds is the amplitude: the construction says where the front goes and not how much light goes there. The {{define:Huygens's principle}}, in Fresnel's form, sums the wavelets with their phases.

The field gives the law a third time and adds the amplitudes. At a flat boundary the tangential components of E and of H are continuous, by Faraday's and Ampère's laws applied to a thin loop straddling it. The incident, reflected and transmitted waves vary along the surface as e^{i k_x x}, and if their k_x differed the fields could match at one point and fail at the next, so

k₁ sin θ₁ = k₁ sin θ_r = k₂ sin θ₂,  k = 2π n/λ,  {#eq:phase-matching}

with λ the vacuum wavelength: the first equality is the law of reflection and the second is Snell's law. Three representations, three derivations, one law. Fermat's derivation uses the ray and its length, Huygens's the wavefront and its speed, and the field's the continuity of tangential E and H; each is complete in its own terms, and only the last says how much light each way.

### How much light reflects

Write the continuity conditions for light whose E lies across the plane of incidence (s-light), with amplitudes E_i, E_r and E_t and the cosines c₁ = cos θ₁, c₂ = cos θ₂. Tangential E gives E_i + E_r = E_t; tangential H, which in a medium of index n is n/Z₀ times E along the direction n̂ × k̂, gives n₁ c₁ (E_i − E_r) = n₂ c₂ E_t. Eliminating E_t,

r_s = (n₁ c₁ − n₂ c₂)/(n₁ c₁ + n₂ c₂),  r_p = (n₂ c₁ − n₁ c₂)/(n₂ c₁ + n₁ c₂),  {#eq:fresnel}

the second from the same steps for E in the plane of incidence. These are Fresnel's coefficients for the reflected amplitude. At normal incidence both give the reflected power

R = ((n₁ − n₂)/(n₁ + n₂))²,  {#eq:normal-reflection}

0.04 for n = 1.5 and 4.21646 per cent for N-BK7 at n_d, with a range of 4 × 10⁻¹⁷. The near-normal formula holds within 4 × 10⁻⁴ of itself out to 10°: the mean of R_s and R_p departs from equation {{num:eq:normal-reflection}} as θ⁴, by 9.4 × 10⁻⁷ at 5° and 1.58 × 10⁻⁵ at 10°. From a lower index to a higher, r is negative at normal incidence: the reflected wave is turned over, a phase of half a wave. That turn makes the centre of Newton's rings dark (Section 20.7).

The coefficient r_p vanishes where n₂ c₁ = n₁ c₂. With Snell's law n₁ sin θ₁ = n₂ sin θ₂, the product of the two conditions is sin 2θ₁ = sin 2θ₂, so θ₁ + θ₂ = 90°, and then tan θ_B = n₂/n₁: Brewster's angle, 56.6038° for N-BK7. The second reading is the electrons': the reflected light is radiated by the electrons the transmitted wave shakes, a dipole radiates nothing along its own axis, and at θ₁ + θ₂ = 90° the reflected direction lies along the p-light's oscillation in the glass.

::: sim
`fresnel.Coefficients`, `reflectance`, `brewster_angle` and `critical_angle` hold equations {{num:eq:fresnel}} and {{num:eq:normal-reflection}} and check R + T = 1 within 10⁻¹⁴ (A11.57). [Brewster's angle at water](preset:BREWSTERS_ANGLE) sends unpolarized light into a pool at 53.12°: the refracted ray runs at 36.8754°, the sum 89.995°, and 3.913 per cent of the power reflects, half of R_s. Three passages of this chapter belong on a grid of cells, the scheme of {{ref:ch:IE}}, with a permittivity painted into the cells: a slab of ε_r = 2.25 reflecting 4 per cent of a plane wave, Snell's law at 30° read from the fronts' angle, and Brewster's angle as the angle where the scattered p-wave vanishes. Those three grid presets, with the double slit, rays against waves and the Faraday cage, wait for materials in the grid and are not yet in the sandbox; the dossier lists them to link when they land.
:::

## One index for each colour {#sec:dispersion}

The index depends on the wavelength, equation {{num:eq:sellmeier}}, and so does every angle Snell's law gives. In the third experiment of the *Opticks* Isaac Newton let sunlight through a round hole in a window shutter into a very dark chamber and through a prism whose refracting angle was 64°, turned until the image stood still, "For in that Posture the Refractions of the Light at the two Sides of the refracting Angle, that is, at the Entrance of the Rays into the Prism, and at their going out of it, were equal to one another." The image on paper 18½ feet away was "about two Inches and the eighth Part of an Inch" broad, which, less the hole's quarter inch, subtended about half a degree, the Sun's own diameter; its length was "about ten Inches and a quarter, and the Length of the Rectilinear Sides about eight Inches". He repeated it "four or five Times" with a second prism.[@newton1730opticks, bk. I, pt. I, prop. II, exp. 3]{{index:Newton, Isaac}} A round Sun had become a strip.

The turning of a ray by a prism of apex angle A is D = i₁ + i₂ − A, with i₁ and i₂ the angles of the ray to the normals of the two faces outside the glass. The turning has one least value, reached on the symmetric path Newton chose. If it were least on an unsymmetric path the reversed path, equally possible, would be a second least; so at the least r₁ = r₂ = A/2 inside the glass, i₁ = i₂ = (A + D_min)/2, and

n = sin((A + D_min)/2)/sin(A/2).  {#eq:prism}

Equation {{num:eq:prism}} is how indices are measured: set a prism at least deviation, read D_min, and n follows with no other measurement. Near least deviation dD/dn = 2 sin(A/2)/cos((A + D)/2), 1.80 at A = 64° and D = 44°. Newton's strip, its length less its breadth, spreads the colours over 8.125 inches at 222 inches, 2.10°, so his glass spread its index by about 2.10° × (π/180)/1.80 = 0.020 between the ends of the spectrum he could see. N-BK7 spreads by 0.0178 from 700 to 400 nm. Newton's glass is unknown and his figures are "about", so no verdict is drawn; the comparison shows a glass of the same kind. A 64° prism of N-BK7 turns violet light of 400 nm by 44.388° and red light of 700 nm by 42.563° at least deviation, the two 1.82° apart.

::: sim
`deviation.prism_least_deviation` and `index_from_prism` hold equation {{num:eq:prism}} (A11.73). [Newton's prism](preset:NEWTONS_PRISM) sends seven colours through a 64° N-BK7 prism aimed so that 589.3 nm crosses symmetrically: it is turned 42.9360°, the closed form's 42.93596° for the index against air 1.516315; violet at 400 nm is turned 44.3979° and red at 700 nm 42.5640° in the run, each at or above its own least deviation by at most 0.010°.
:::

## Interference: the sum of two waves {#sec:interference}

Where two waves of one colour from one source meet, the field is the sum of their fields. Thomas Young stated the rule in the Bakerian Lecture of 1801, printed in 1802, as his Proposition VIII: "When two Undulations, from different Origins, coincide either perfectly or very nearly in Direction, their joint effect is a Combination of the Motions belonging to each." The joint motion is "the sum or difference of the separate motions, accordingly as similar or dissimilar parts of the undulations are coincident", and, of equal strengths, "totally destroyed" when the greatest direct motion of one meets the greatest retrograde motion of the other.[@young1802, prop. VIII]{{chronology:young1802-bakerian}}{{index:Young, Thomas}}

In modern form a steady wave of one colour at a point is the real part of a e^{−iωt}, and the complex number a, its *phasor*, carries the amplitude and the phase. Two waves of equal amplitude arriving after paths r₁ and r₂ give the phasor e^{ikr₁} + e^{ikr₂}, whose squared size is

|e^{ikr₁} + e^{ikr₂}|² = 2 + 2 cos(k Δ) = 4 cos²(k Δ/2),  Δ = r₂ − r₁.  {#eq:two-waves}

Where Δ is a whole number of wavelengths the intensity is four times one wave's; where it is an odd number of half wavelengths it is zero. Young's "interval of retardation" is Δ, and his "totally destroyed" is cos(kΔ/2) = 0. The sum holds for *coherent* light, whose two parts keep a fixed phase to each other; light from two separate lamps, or from parts of a source whose colours spread by Δλ over path differences much longer than λ²/Δλ, adds intensities, each field's square on its own, and the fringes wash out.

For two slits a distance d apart lit by one plane wave, seen at an angle θ far away, Δ = d sin θ, and

I/I₀ = cos²(π d sin θ/λ),  bright where d sin θ = m λ.  {#eq:double-slit}

The far form holds within a bound we can find in two lines. For slits at (0, ±d/2) and a point at a distance ρ from their midpoint and a height y, r₂² − r₁² = 2 y d, so Δ = 2 y d/(r₁ + r₂). The sum r₁ + r₂ lies between 2ρ and √(4ρ² + d²), the second because the squares of the two sides of a triangle sum to twice the square of its median plus half the square of its base. With sin θ = y/ρ, the far form d sin θ exceeds the exact Δ by at most d²/(8ρ²) of itself: 5 × 10⁻⁹ for slits 0.2 mm apart seen from 1 m.

In 1803 Young showed the rule with a slip of card. He let sunlight through a pinhole in a window shutter and "brought into the sunbeam a slip of card, about one-thirtieth of an inch in breadth": besides the fringes on each side of its shadow, "the shadow itself was divided by similar parallel fringes", and when a little screen stopped the light passing one edge of the card, "all the fringes which had before been observed in the shadow on the wall immediately disappeared".[@young1804, 2]{{experiment:young-1803-card}}{{chronology:young1804-bakerian}} The fringes inside the shadow needed light from both sides of the card: two sources, one wave. In the same lecture he measured the fringes beside a wire 0.083 inch across, 32 inches from the hole, on a wall 250 inches away, and reduced each pair of dark lines to his "interval of disappearance", the path difference at which the brightest light first vanishes, half a wavelength in the modern reading. The three experiments least affected by an unknown deviation at the edges gave 0.0000127 inch; Newton's thin plates gave 0.0000112, "about one-eighth less", "a coincidence fully sufficient to authorise us to attribute these two classes of phenomena to the same cause".[@young1804, 5–7] As wavelengths these are 645 nm and 569 nm.

| Young's wire, Exper. 4 | Three readings, inch | Mean | Interval of disappearance |
|---|---|---|---|
| first pair of dark lines | 1.165, 1.170, 1.160 | 1.165 | 0.0000194 |
| second pair | 1.402, 1.395, 1.400 | 1.399 | 0.0000137 |
| third pair | 1.594, 1.580, 1.585 | 1.586 | 0.0000128 |

The table copies Young's printed figures.[@young1804, 5] The three readings of each pair scatter by 0.4 to 0.9 per cent, a measure of his compasses; the intervals themselves fall by a third from the first pair to the third, the systematic trend Young attributed to "some circumstance" near the edges and left unexplained.

Young's earlier lecture had already turned Newton's measurements of thin plates into the first table of wavelengths, "the absolute length … of each vibration", from 0.0000266 inch for extreme red to 0.0000167 for extreme violet, with yellow at 0.0000227 inch, 576.6 nm.[@young1802, prop. VIII] Turned around, his yellow predicts the fringes of two slits 0.2 mm apart seen on a screen 1 m away: a spacing λL/d = 2.8829 mm.

::: figure two-slits
{{svg:ch20.two_slits}}
Two slits 0.2 mm apart and 10 μm wide, lit by Young's yellow, 576.58 nm, make fringes 2.8829 mm apart on a screen 1 m away, under the envelope of one slit's pattern. The blue line is the engine's equation {{num:eq:grating}} for N = 2, the intensity over its central value; the pink dashed line is one slit's sinc² envelope. A ray model puts two strips of light 10 μm wide at ±0.1 mm and darkness elsewhere.
:::

Slits of width a multiply the pattern by one slit's own, and N slits a distance d apart give the sum of N phasors in a geometric series:

I/I₀ = (sin(N ψ)/(N sin ψ))² sinc²(π a sin θ/λ),  ψ = π d sin θ/λ.  {#eq:grating}

The bright orders stay at d sin θ = m λ and sharpen as N grows, with N − 1 zeros between them. The envelope also shifts the peaks: in [Young's two slits](preset:YOUNGS_DOUBLE_SLIT) the fourth bright fringe stands at 11.5225 mm, and the wavelength read back from it by d sin θ/4 is 576.09 nm, 0.49 nm short, because the sinc² falling across the fringe pulls its peak toward the centre.

::: figure slits-applet
{{applet:ch20.slits}}
Interactive. Two slits become a grating. Move the number of slits from 2 to 10 and watch the bright orders stay where d sin θ = mλ and narrow, with N − 1 zeros between neighbours; move the width a and watch the envelope's first zero, at λL/a, sweep across the orders and cut them off; move the wavelength and watch every order move in proportion. The curve is equation {{num:eq:grating}} evaluated in the page's own double-precision arithmetic, with no ranges; the readouts give the fringe spacing λL/d, the envelope's first zero and one slit's Fresnel number (a/2)²/(λL), which stays far below 1: no ray model holds for any setting here.
:::

::: sim
`interference.double_slit` and `grating` hold equation {{num:eq:grating}}; `interference.field_at` sums phasors over sources at any distance, and agrees with the far form within 10⁻⁵ at five angles for sources 10⁶ wavelengths away (A11.69, A11.70). [Young's two slits](preset:YOUNGS_DOUBLE_SLIT) reads the spacing 2.8829 mm ± 7 × 10⁻¹⁶, the bright fringes at 2.88051, 5.76106, 8.64171 and 11.5225 mm, and the wavelength read back 576.0868 nm ± 3 × 10⁻⁵; its evidence row sets the yellow read back against Young's 0.0000227 inch, undecided, Young having printed no uncertainty. The figure is `tools/book_figures/ch20.py` `two_slits`.
:::

## Newton's rings {#sec:rings}

A convex lens laid on a flat glass leaves a film of air between them, thin at the contact and thickening outward, and in reflected light the film shows rings about a black centre. Newton measured them with care in the second book of the *Opticks*. His Observation 6 gives the chain from compasses to thickness. He laid on a flat glass a lens whose two faces were ground to one sphere, its focus 83⅖ inches away, and computed from the focus the sphere's diameter, 182 inches. The black spot appeared "without any other Pressure than that of the weight of the Glass". He measured the diameter of the fifth dark ring on the upper surface of the lens with the points of a pair of compasses, "the fifth part of an Inch precisely", and corrected it for the glass's thickness of ⅙ inch and his eye's distance of eight or nine inches "in the Proportion of 80 to 79", to 16/79 inch between the glasses. Then: "as the Diameter of the Sphere (182 Inches) is to the Semi-diameter of this fifth dark Ring (8/79 parts of an Inch) so is this Semi-diameter to the thickness of the Air at this fifth dark Ring; which is therefore 32/567931 … Parts of an Inch; and the fifth Part thereof, viz. the 1/88739 Part of an Inch, is the Thickness of the Air at the first of these dark Rings."[@newton1730opticks, bk. II, pt. I, obs. 6]{{experiment:newton-rings}}{{chronology:newton1704-opticks}}

Newton's proportion D : r = r : t is t = r²/D. The exact gap under a sphere of radius R = D/2 at a distance r from the contact is

t = R − √(R² − r²) = r²/(2R) + r⁴/(8R³) + …,  {#eq:gap}

and the first term is Newton's; the next is t/(2R) of it, 3.1 × 10⁻⁷ for his fifth ring. The engine's exact gap for R = 91 inches and r = 8/79 inch is 1.43116 × 10⁻⁶ m, 5.63449 × 10⁻⁵ inch, Newton's 32/567931 to the six figures printed.

Newton repeated the measure with a second lens of focus 168½ inches, a sphere of 184 inches, its fifth dark ring 121/600 inch across on the upper glass and 1222/6000 between the glasses, and printed the gap as 5/88850 inch. His own proportion with those figures gives (611/6000)²/184 = 5.63589 × 10⁻⁵ inch, 5/88717: the printed figure is 0.15 per cent smaller, an arithmetical slip or a figure the text does not give. His eye looked at the rings at about four degrees from the perpendicular, and he reduced both gaps "in the Proportion of the Radius to the Secant of four Degrees, that is, of 10000 to 10024", to 1/88952 and 1/89063, "or (to use the nearest round Number) the 1/89000th Part of an Inch". Then: "half this Thickness multiplied by the Progression, 1, 3, 5, 7, 9, 11, &c. gives the Thicknesses of the Air at the most luminous Parts of all the brightest Rings, viz. 1/178000, 3/178000, 5/178000, 7/178000, &c."[@newton1730opticks, bk. II, pt. I, obs. 6]

In the wave picture the two reflected waves, from the lower face of the lens (glass to air, no turn) and the upper face of the flat (air to glass, a turn of half a wave), meet with a path difference 2t and the half wave added:

dark where 2t = m λ,  bright where 2t = (m − ½) λ,  m = 1, 2, 3, … ,  {#eq:rings}

and dark at the contact, where t = 0. The bright rings lie where the air is 1, 3, 5, … quarter-waves thick, the odd progression Newton found, and their radii are r_m = √((m − ½) λ R).

::: example newton-wavelength The wavelength in Newton's measurement
The question is what wavelength Newton's rings give, read with equation {{num:eq:rings}}, and how his own reductions move it.

The strategy is to take his fifth dark ring, 2t₅ = 5λ, with the exact gap of equation {{num:eq:gap}} for his first lens, and then apply his reduction to perpendicular rays.

The exact gap is 1.43116 × 10⁻⁶ m, so λ = 2t₅/5 = 572.464 nm at his four degrees, with a range of 4 × 10⁻¹⁶ m from the arithmetic. Reduced by 10000/10024 it is 571.093 nm; his rounded 1/89000 inch for the first dark ring gives 2/89000 inch = 570.787 nm, and four times his 1/178000 inch the same 570.787 nm. The oblique correction is the cosine of the angle in the film: a path difference 2t cos θ, so the thickness for a given ring grows as 1/cos θ, Newton's secant.

The result signifies a yellow near the brightest part of white light's rings. Newton printed no uncertainty, and the light of his rings was white sunlight, so no verdict against a modern wavelength is drawn: the figure is a measurement of where the brightest yellow of the first ring stands, and Young took his yellow, 576.6 nm, from the same Observations.
:::

::: figure rings
{{svg:ch20.rings}}
Under Newton's lens the reflected light is dark at the contact and at radii √(mλR), and his fifth dark ring falls where he measured it. The share of the light reflected by the film of air, by Airy's sum of the two reflections with the gap of equation {{num:eq:gap}} for a sphere of 182 inches diameter, in Newton's perpendicular wavelength of 571.093 nm; the glass is taken as N-BK7 at n_d, a chosen index, since Newton's is unknown. The pink line marks 8/79 inch, 2.572 mm, the semi-diameter he found for the fifth dark ring between the glasses.
:::

Newton read the same progression another way. In the third part of Book II he defined: "The returns of the disposition of any Ray to be reflected I will call its Fits of easy Reflexion, and those of its disposition to be transmitted its Fits of easy Transmission, and the space it passes between every return and the next return, the Interval of its Fits." For the rays "in the Confine of yellow and orange" passing perpendicularly into air, "the Intervals of their Fits of easy Reflexion are the 1/89000th part of an Inch".[@newton1730opticks, bk. II, pt. III, def. and prop. XVIII] The interval of fits is the change of thickness from one dark ring to the next, λ/2 in equation {{num:eq:rings}}. What carries over is the period and its size, 1/89000 inch; what is reinterpreted is its seat, in Newton a property each corpuscle carries along its path and in the wave theory the wavelength of the light, a property of the field; what the wave form adds is the dark centre, which a fit of the corpuscle explains only with a further supposition and the half-wave turn at the denser surface explains at once.

::: sim
`interference.gap_under_a_lens` computes equation {{num:eq:gap}} exactly and `newtons_ring` the radii (A11.69). [Newton's rings](preset:NEWTONS_RINGS) lays a lens of 1 m radius on N-BK7 in light of 570.95 nm: the reflection at the contact reads 2 × 10⁻³¹ ± 2 × 10⁻³¹, dark; the bright rings stand at 0.534226, 0.925306, 1.194565, 1.413428, 1.602677 and 1.771826 mm, where the gap is 1.00001, 3.00004, 5.00007, 7.0001, 9.00012 and 11.0002 of Newton's 1/178000 inch; each evidence row reads undecided. Its what-if, the half-wave turn removed, makes the centre bright. The figure is `tools/book_figures/ch20.py` `rings`, and the example's numbers are its `newton_wavelength`.
:::

## Diffraction, and the spot in the shadow {#sec:diffraction}

Fresnel's Note I computes the light on the axis behind a round hole or a round screen by dividing the incident wavefront into rings. "Subdivisons l'ouverture par une suite de circonférences concentriques … Si nous supposons que leurs rayons soient proportionnels aux racines carrées des nombres naturels 1, 2, 3, etc., les superficies des cercles suivront la progression 1, 2, 3, … et celles des anneaux … seront toutes égales entre elles." Equal rings send equal light to the axis; grouped into principal rings whose distances to the point on the axis differ by half an undulation, each principal ring's light is destroyed by half of each of its two neighbours, except the one beside the screen, which keeps half its effect.[@fresnel1866, 365, 368][^fresnel-zones] Behind a screen, the first ring outside its edge has the area of the small central circle of an open hole, and so the centre of the shadow "doit être autant éclairé que s'il recevait la lumière par une ouverture circulaire indéfinie, c'est-à-dire que s'il n'y avait pas d'écran"; the theorem is independent of the screen's diameter, of the distance and of the wavelength, so that in white light the point "doit être toujours blanc".[@fresnel1866, 368–369]

[^fresnel-zones]: "Let us divide the opening by a series of concentric circles … If we suppose their radii proportional to the square roots of the natural numbers 1, 2, 3, etc., the areas of the circles will follow the progression 1, 2, 3, … and those of the rings … will all be equal to one another" [@fresnel1866, 365]; the centre "must be as bright as if it received the light through an unlimited circular opening, that is, as if there were no screen"; "must always be white" [@fresnel1866, 368–369]. The translations are the book's.

In modern form Fresnel's rings are the *Fresnel zones*: about a point a distance z behind a plane wavefront, the circle of radius r on the wavefront is a path √(z² + r²) ≈ z + r²/(2z) from the point, so the radii at which the path grows by successive half-wavelengths are r_m = √(m λ z), Fresnel's square roots of the natural numbers, and each zone has the area π λ z. The number of zones an aperture of radius a holds, as seen from z, is the *Fresnel number* {{define:Fresnel number}}

N_F = a²/(λ z).  {#eq:fresnel-number}

Arago's disc, a = 1 mm, seen from 1 m in light of 589.3 nm has N_F = 1.6969.

The exact field on the axis needs no zones. The Rayleigh–Sommerfeld integral sums the wavelets from the open part of the plane, outside the disc:

U = −(U₀/2π) ∫ ∂/∂z (e^{ikR}/R) dA,  R = √(z² + ρ²).  {#eq:rayleigh-sommerfeld}

We can integrate it in closed form. Take the plane in rings, dA = 2π ρ dρ; since ρ dρ = R dR and ∂R/∂z = z/R, the integrand is a total derivative in R, and the integral from the rim, R_a = √(z² + a²), outward is U = U₀ z e^{ikR_a}/R_a, the term at infinity removed by the usual convergence factor. Against the open wave U₀ e^{ikz},

I/I₀ = z²/(z² + a²),  {#eq:poisson-spot}

bright at every distance and the same for every wavelength, Fresnel's theorem with its correction for obliquity: behind Arago's disc at 1 m it is 0.999999, and at 5 mm, where the rim is seen at 11°, it is 0.9615.

::: figure disc
{{svg:ch20.disc}}
The centre of the shadow of Arago's disc, 2 mm across, is as bright as the open wave, where the ray model puts darkness. The intensity across the screen 1 m behind the disc in light of 589.3 nm, by Fresnel's integral summed with the Bessel function J₀ over Gauss–Legendre panels (blue), against the ray model's sharp shadow (dashed): 1.000 on the axis with an estimated error of 2.6 × 10⁻⁵, 0.298 at the geometric edge of the shadow, and rings between.
:::

Far from an aperture, where its Fresnel number is small, the wavelets' phases differ across the aperture only by the tilt of the direction θ, and the field is the *Fraunhofer* integral

U(θ) ∝ ∫ t(x) e^{−i k x sin θ} dx,  {#eq:fraunhofer}

with t(x) the aperture's transmission at the place x across it: the far field is the Fourier transform of the aperture, at the spatial frequency k sin θ. A slit of width a, t = 1 for |x| < a/2, gives a sinc(π a sin θ/λ); two such slits are one slit convolved with two points, and the transform of a convolution is the product of the transforms, cos(π d sin θ/λ) times the sinc: equation {{num:eq:grating}} for N = 2 is a theorem of Fourier analysis. A round lens of diameter D gives Airy's pattern (2J₁(x)/x)², x = (π D/λ) sin θ, whose first dark ring stands where J₁ has its first zero, 3.8317:

sin θ₁ = 1.2197 λ/D.  {#eq:airy}

A lens 0.1 m across at 550 nm cannot separate two points closer than 6.71 × 10⁻⁶ rad, 1.38 seconds of arc: Rayleigh's limit.

::: sim
`diffraction.disc_on_axis` is equation {{num:eq:poisson-spot}}, exact; `round_obstacle` sums Fresnel's integral with J₀ over Gauss–Legendre panels, its error estimated from a run with twice the panels and the gap of Fresnel's approximation to the exact integral bounded (A11.70). [Poisson's refutation](preset:POISSONS_SPOT) sets Arago's disc in light of 589.3 nm, the screen 1 m behind: Fresnel's integral on the axis reads 1 ± 3 × 10⁻⁵, the closed form 0.999999, the ray model 0, and the shadow's edge 0.2983594 ± 10⁻⁴; the Fresnel number is 1.696929. `diffraction.first_dark_ring` finds J₁'s zero by bisection on the series's proven signs. The figure is `tools/book_figures/ch20.py` `disc`.
:::

## Rays as the limit of short waves {#sec:rays}

The chapter can now answer the question it opened with: when do rays describe light, and how wrong are they when they do. Fresnel's sum over wavelets is a sum over paths. The field at a point is the integral of e^{ikL} over the paths from the source by way of each point x of a wavefront, with L(x) the optical length of the path through x. Near a path where L is stationary, L(x) = L₀ + ½ L″ (x − x₀)² + …, and the contribution of the neighbourhood is a Fresnel integral,

∫ e^{ik L″ s²/2} ds = √(2π/(k L″)) e^{iπ/4},  {#eq:stationary-phase}

dominated by the band |s| ≲ √(λ/L″) where the phase changes by less than about π. Outside that band the phase turns ever faster with s, and neighbouring paths cancel in pairs. As λ → 0 the band shrinks to the stationary path, and the light follows it: Fermat's principle, equation {{num:eq:fermat}}, is the limit of the wave's sum as the wavelength goes to zero. For light from a plane wave reaching a point a distance z behind an aperture, L(x) = √(z² + x²) ≈ z + x²/(2z), L″ = 1/z, and the band's half-width √(λ z) is Fresnel's first zone. Rays describe the light when the aperture holds many zones, N_F = a²/(λ z) ≫ 1.

The same limit in the field's own terms is the *eikonal* equation. Write a field of one colour in a medium of slowly varying index as E = A e^{ik₀ S}, with k₀ = 2π/λ, and put it into the wave equation ∇²E + k₀² n² E = 0. The terms sort by powers of k₀:

k₀² (n² − |∇S|²) A + i k₀ (2 ∇A · ∇S + A ∇²S) + ∇²A = 0.  {#eq:eikonal-expansion}

As k₀ grows the first bracket must vanish on its own: |∇S|² = n², the eikonal equation, whose surfaces S = const are the wavefronts and whose gradient lines are the rays. Along a ray, with s its arc length, dr/ds = ∇S/n, and differentiating once more gives the ray equation d/ds(n dr/ds) = ∇n, the Euler–Lagrange equation of equation {{num:eq:fermat}}. The term left out, ∇²A, is smaller than the first by a factor of order 1/(k₀ ℓ)², with ℓ the length over which A or n changes: the eikonal is the first term of an expansion in λ/ℓ, and its error is of the order of the next.

The straight edge makes the limit visible with a bound. Beside an edge a distance z away the intensity is ((C(v) + ½)² + (S(v) + ½)²)/2, with C and S Fresnel's integrals and v = x √(2/(λ z)) the distance from the geometric shadow in units of √(λ z/2). The fringes have the width √(λ z/2): 0.50 mm at 500 nm and 1 m, 0.16 mm at 50 nm, 0.050 mm at 5 nm ({{ref:fig:edge}}). Deep in the shadow, for v ≫ 1, the intensity falls as 1/(2π² v²) = λ z/(4π² x²), so at a fixed distance x into the shadow the light that rays leave out vanishes in proportion to λ. At x = 0.5 mm behind the edge, 1 m away, it is 0.051 of the open intensity at 500 nm, and a ten-times shorter wave leaves a tenth of that.

::: figure edge
{{svg:ch20.edge_limit}}
An edge's shadow sharpens toward the ray model's step as the wavelength falls. The intensity beside a straight edge 1 m away, over the open wave's, by Fresnel's integrals, for 500 nm, 50 nm and 5 nm; x is measured from the geometric shadow, positive into the light. At x = 0, on the shadow's line, every wavelength gives a quarter of the open intensity; the fringes on the lit side and the tail in the shadow both shrink as √λ, and the dashed step is the rays'.
:::

The share of a slit's light that lands in its geometric image measures the same limit. Behind a slit 100 wavelengths away, with Fresnel numbers (a/2)²/(λ z) of 9, 1 and 0.0225, the share is 0.94 ± 0.01, 0.87 ± 0.05 and 0.090 ± 0.0003; widened by the blur λ z/a that a ray carries as its range, the image holds 0.95, 0.94 and 0.90. A ray traced with that blur is a statement about light whose error is estimated; where the Fresnel number is small, the estimate grows to the size of the image, and only the wave can be trusted.

::: sim
`diffraction.edge` and `slit` evaluate Fresnel's integrals by their power series up to |u| = 3 and by DLMF 7.12's auxiliary functions beyond, each remainder bounded by the first term left out (A11.70). `rays.blur` gives the lateral spread λ L/a each ray carries (A11.60): an estimate, its bound unproven. [A slit narrowed to a few wavelengths](preset:SLIT_NARROWED) reads the shares 0.9390296 ± 0.01, 0.8717789 ± 0.05 and 0.08963623 ± 0.0003 at Fresnel numbers 9, 1 and 0.0225, and 0.9508662, 0.9447175 and 0.9026213 with the blur. The grid's preset of rays against waves, a beam through a lens computed cell by cell beside the traced rays, waits for the grid's materials (the dossier lists it). The figure is `tools/book_figures/ch20.py` `edge_limit`.
:::

## Light from a charge that outruns it {#sec:cherenkov}

In a medium of index n light runs at c/n, and a charged particle can move faster than that. Huygens's construction then has a new solution. A charge moving at v = β c along a line excites a wavelet at each point of its path, which spreads at c/n from the moment the charge passed. After the charge has run a distance v t from a point, the wavelet from that point has the radius c t/n. Every such wavelet touches one cone whose apex is the charge, and the light leaves along the cone's normals at the angle θ to the path with

cos θ = (c t/n)/(v t) = 1/(n β).  {#eq:cherenkov}

Below n β = 1 the wavelets lie inside one another, touch no common surface, and add to nothing at a distance. In water at 589.3 nm, n = 1.33335, so the threshold is β = 0.749991 ± 8.4 × 10⁻⁶.

In 1934 Pavel Cherenkov and Sergei Vavilov, at the Physical Institute of the Academy of Sciences of the USSR, published two reports that the gamma rays of radium, "besides causing luminescence of solutions, also calls forth a visible, faint light from solvents"; its intensity no quencher of luminescence could reduce, and by further experiments it was traced to fast Compton electrons the gamma rays knock loose.[@cherenkov1958, 426, 428–429]{{experiment:cherenkov-1934}}{{chronology:cherenkov1934}}{{index:Cherenkov, Pavel}} In 1937 Igor Tamm and Ilya Frank gave the theory, of which equation {{num:eq:cherenkov}} is, in Cherenkov's words, "one of the most visible results".[@cherenkov1958, 431]{{chronology:tamm-frank1937}} Photographing the light's angular distribution in four liquids, Cherenkov found the angle "increase with the rise in the refractive index n, exactly as it should do in accordance with the theory", and used equation {{num:eq:cherenkov}} backward to find the effective speeds of the Compton electrons from the gamma rays of thorium C″ and of radium: β = 0.869 and 0.847.[@cherenkov1958, 432–434] In water those speeds would send the light out at 30.339° ± 0.0022° and 27.691° ± 0.0025°, the ranges carrying IAPWS's 1.5 × 10⁻⁵ in the index; the lecture does not say which liquid gave which reading, and gives no uncertainty, so these are illustrations of the law and no comparison is drawn.

::: figure cherenkov
{{svg:ch20.cherenkov}}
A charge at 0.8 c in a medium where light runs at c/2 leaves its wavelets behind, and their common tangent is a cone. The wavelets (blue) were started at five equally spaced places on the path, each grown at c/2 since the charge passed; their envelope (pink) leaves the charge with the light at acos(1/(2 × 0.8)) = 51.31781° to the path, the cone's half-angle at the apex 38.68219°.
:::

The cone is Huygens's envelope run backward: in refraction a front sweeping along a surface leaves wavelets whose tangent is the refracted front; here a charge sweeping along a line leaves wavelets whose tangent is the cone. The acoustic analogue is the shock wave of a projectile faster than sound, an analogy Cherenkov drew in his lecture.[@cherenkov1958, 431]

::: sim
`interference.cherenkov_angle` holds equation {{num:eq:cherenkov}} and refuses n β ≤ 1 (A11.69). [The optical sonic boom](preset:CHERENKOV_CONE) runs a charge at 0.8 c in n = 2: the light leaves at 51.31781° ± 3 × 10⁻¹³ to the path, and every wavelet's radius matches its distance to the cone within 4 × 10⁻¹⁵ m; at 0.4 c, n β = 0.8 and no cone forms.
:::

## What optics establishes {#sec:conclusion}

Light in matter is Maxwell's wave slowed by the light its own field shakes out of the electrons, to c/n with n² from the oscillators' sum, Sellmeier's formula, which reproduces every index SCHOTT prints for N-BK7 within 1.5 × 10⁻⁵. Foucault's water decided that light is slower in the denser medium, and his speed in space of 1862, 298 000 km/s, lies 6.21σ from c on his own bound, which was too small. Snell's law follows three ways: from Fermat's stationary optical length, from Huygens's envelope of wavelets, and from the continuity of the field, the last also giving the amplitudes, 4.2165 per cent from N-BK7 at normal incidence and nothing in p-light at 56.6038°. Interference is the sum of phasors: Young's fringes, his interval of disappearance and Newton's rings, whose author's own figures, read with the exact gap, give 571.093 nm for perpendicular rays and whose dark centre is the half-wave turn. Diffraction is the same sum over an aperture, with Poisson's bright spot exact on the axis at z²/(z² + a²) and the far field a Fourier transform. Rays are the stationary-phase limit of that sum and the leading term of the eikonal expansion; they hold where the Fresnel number is large, and the light they omit in a shadow falls in proportion to the wavelength.

The chapter leaves one experiment it cannot explain. In 1887 Michelson and Morley turned an interferometer whose arms held 2 × 10⁷ wavelengths of yellow light, expecting the motion of the Earth through a still ether to shift the fringes by 0.4; they saw less than a twentieth of that. The waves of this chapter have a speed fixed by the medium they move in, and the Earth's orbit should have shown it. {{ref:ch:23}} takes up what light's speed is measured against.

## Problems

::: problem three-pictures conceptual
For yellow light of 589.3 nm in water, give the field's frequency, the spacing of its wavefronts and the direction of its rays for a plane wave travelling along x, and say which of the three a ray tracer keeps and which it discards.
::: shows
f = c/λ = 5.087 × 10¹⁴ Hz, the same in water; fronts λ/n = 589.3/1.33335 = 442.0 nm apart; rays along x. A ray tracer keeps the direction and the optical length Σ n L, and discards amplitude and phase, so it cannot show interference.
:::

::: problem fermat-maximum conceptual
Fermat's principle says stationary, and Fermat's letter says least. Construct a concave mirror and two points for which the path of light by way of the mirror is longer than its neighbours, and explain why the light still follows it.
::: shows
Inside an ellipse whose foci are the two points every reflection path has the same length; a mirror curved more tightly than that ellipse at the point of reflection makes the actual path a local maximum; the wave sum needs only a stationary phase, of either sign of curvature.
:::

::: problem snell-derive derivation
Derive the law of reflection from equation {{num:eq:fermat}} with both pieces of the path in one medium, and the law of refraction from Huygens's construction for a speed ratio of 3 to 4 (water), checking the refracted angle for 45° against Snell's law.
::: shows
L(x) = n(√(a² + x²) + √(b² + (d − x)²)) stationary where sin θ₁ = sin θ_r; CB = AB sin θ₁, AN = (3/4) CB, sin θ₂ = (3/4) sin 45° = 0.5303, θ₂ = 32.03°, Snell's asin(sin 45°/(4/3)).
:::

::: problem bound-derive derivation
Show that the far-field path difference d sin θ of two slits exceeds the exact Δ = r₂ − r₁ by at most d²/(8ρ²) of itself, and evaluate it for Young's card, two edges 1/30 inch apart seen from 250 inches.
::: shows
Δ = 2yd/(r₁ + r₂); 2ρ ≤ r₁ + r₂ ≤ √(4ρ² + d²) by the median; (1 + d²/4ρ²)^{−1/2} ≥ 1 − d²/(8ρ²); d/ρ = 1.33 × 10⁻⁴ gives 2.2 × 10⁻⁹.
:::

::: problem eikonal-derive derivation
Put E = A e^{ik₀S} into ∇²E + k₀² n² E = 0 and derive equation {{num:eq:eikonal-expansion}}. From |∇S| = n derive the ray equation d/ds(n dr/ds) = ∇n, and show that for n depending on the height y alone n cos θ is constant along a ray.
::: shows
∇E = (∇A + i k₀ A ∇S) e^{ik₀S}, ∇²E expanded and grouped by k₀; d/ds(n dr/ds) = d/ds ∇S = (dr/ds · ∇)∇S = (1/n)(∇S · ∇)∇S = (1/2n)∇|∇S|² = ∇n; the x-component vanishes when ∂n/∂x = 0, and n dx/ds = n cos θ.
:::

::: problem disc-derive derivation
Carry out the integral of equation {{num:eq:rayleigh-sommerfeld}} over the plane outside a disc of radius a to obtain equation {{num:eq:poisson-spot}}, and show that inside a round hole of the same radius the field on the axis is U/U₀ = 1 − (z/R_a) e^{ik(R_a − z)}. How many Fresnel zones does a hole of 1 mm radius hold seen from 1 m at 500 nm, and what does its centre show?
::: shows
ρ dρ = R dR turns the integrand into −z d/dR(e^{ikR}/R); the hole's integral runs from z to R_a; N_F = a²/(λ z) = 2, so k(R_a − z) ≈ 2π, U/U₀ ≈ 1 − z/R_a, and the centre is dark, 2.7 × 10⁻¹² of the open wave.
:::

::: problem newton-estimate estimate
From Newton's second lens, a sphere of 184 inches, its fifth dark ring 1222/6000 inch across between the glasses, compute the gap at that ring and the wavelength at four degrees and for perpendicular rays. How large a change in his compass reading of 121/600 inch would account for the gap between your figure and his printed 5/88850?
::: shows
t₅ = (611/6000)²/184 = 5.63589 × 10⁻⁵ inch, λ = 2t₅/5 = 572.6 nm, 571.2 nm reduced; Newton's 5/88850 is 0.15 per cent smaller, which a diameter 0.075 per cent smaller, about 1.5 × 10⁻⁴ inch on the compass, would give.
:::

::: problem foucault-estimate estimate
Foucault's line of experiment was folded to 20 m. Estimate the round-trip time of the light and the angle his mirror turned in that time at 400 turns a second, and say what share of that angle his bound of 500 000 m/s represents.
::: shows
t = 40 m/c = 133.4 ns; the mirror turns 2π × 400 × t = 3.35 × 10⁻⁴ rad and the returned image twice that; the bound is 500 000/298 × 10⁶ = 0.17 per cent of the speed, so of the angle; the actual error was 0.60 per cent.
:::

::: problem cherenkov-estimate estimate
Find the least kinetic energy at which an electron radiates Cherenkov light in water at 589.3 nm, and the angle of the light from an electron of 2 MeV.
::: shows
β = 1/n = 0.75, γ = 1/√(1 − 0.5625) = 1.512, kinetic energy (γ − 1) × 0.511 MeV = 0.262 MeV; at 2 MeV γ = 4.91, β = 0.979, θ = acos(1/(1.33335 × 0.979)) = 40.0°.
:::

::: problem slit-run computational
With diffraction.slit, compute the share of a slit's light inside its geometric image for widths of 10, 30, 100 and 300 wavelengths at 100 wavelengths' distance, and plot it against the Fresnel number. At what Fresnel number does the share pass 0.9, and how does the blur λz/a change that?
::: shows
The shares rise toward 1 as N_F grows, passing 0.9 between N_F = 1 and 9; widened by λz/a the image holds above 0.9 at every width, the blur growing as the slit narrows; the error estimates come from halving the panel width.
:::

::: problem rings-run computational
Run NEWTONS_RINGS with Newton's own sphere, 182 inches in diameter, and his perpendicular wavelength of 571.093 nm, and read the radius of the fifth dark ring. Compare it with his 8/79 inch and say what the comparison tests.
::: shows
r₅ = √(5 λ R) = 2.5695 mm against 8/79 inch = 2.5722 mm: the same figure, since λ was computed from that ring; the comparison tests the arithmetic and the half-wave turn's placement of the dark rings, and no independent wavelength.
:::

::: problem grating-run computational
With the applet of {{ref:fig:slits-applet}} or with interference.grating, find the angular width of the first order (from its peak to its first zero) for N = 2, 5 and 10 slits 0.2 mm apart at 576.6 nm, and from it the smallest difference of wavelengths the ten slits separate in the first order.
::: shows
The first zero beside an order lies at ψ = mπ + π/N, so the width is λ/(N d) in sin θ: 1.44, 0.58 and 0.29 mrad; Rayleigh's criterion gives Δλ = λ/(m N) = 57.7 nm for ten slits in the first order.
:::

## Further reading

- P. de Fermat, letters to M. Cureau de la Chambre of August 1657 and 1 January 1662, in *Œuvres de Fermat*, ed. P. Tannery and C. Henry, vol. 2 (Paris: Gauthier-Villars, 1894), letters LXXXVI and CXII; the analysis itself, *Analysis ad refractiones*, in vol. 1.
- R. Descartes, *La Dioptrique* (1637), Discourse II, in *Œuvres de Descartes*, ed. C. Adam and P. Tannery, vol. 6 (Paris, 1902).
- C. Huygens, *Treatise on Light*, trans. S. P. Thompson (London: Macmillan, 1912), chapters I to III: the wavelets, reflection and refraction.
- I. Newton, *Opticks*, 4th ed. (London, 1730), Book II, Parts I to III: the rings, their measurement and the fits.
- T. Young, "The Bakerian Lecture: On the Theory of Light and Colours", *Philosophical Transactions* 92 (1802), and "Experiments and Calculations Relative to Physical Optics", *Philosophical Transactions* 94 (1804).
- A. Fresnel, "Mémoire sur la diffraction de la lumière", with Note I and Arago's report, in *Œuvres complètes d'Augustin Fresnel*, vol. 1 (Paris, 1866), Nos. XIII and XIV.
- R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, vol. 1, chapters 26 (least time), 29 and 30 (interference and diffraction) and 31 (the origin of the index); R. P. Feynman, *QED: The Strange Theory of Light and Matter* (Princeton, 1985), chapter 2.
- M. Born and E. Wolf, *Principles of Optics*, 7th ed. (Cambridge, 1999), chapters 3 (the eikonal), 7 and 8 (interference and diffraction).
- MIT 8.03 *Vibrations and Waves*, Fall 2004, Walter Lewin, Lectures 18 to 22; MIT 8.02, Spring 2002, Lectures 29 to 34.
- P. A. Cherenkov, "Radiation of Particles Moving at a Velocity Exceeding That of Light", Nobel Lecture, 11 December 1958, in *Nobel Lectures, Physics 1942–1962* (Amsterdam: Elsevier, 1964).
