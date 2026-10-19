# Light past the Sun

::: sim
The numbers of this chapter are read as the book is built by `tools/book_figures/ch27.py`: the deflections from `engine/tier15c_light/deflection.py` at an impact parameter of the Sun's radius, 6.957 × 10⁸ m (the IAU nominal value), with Tier 5's GM of the Sun; the 1919 figures as Dyson, Eddington and Davidson printed them, transcribed into the module with their section and page.

{{session}}
>>> from book_figures import ch27
>>> from book_figures.ch0_marks import number
{{/session}}
:::

On 29 May 1919, during a total eclipse of the Sun, two parties photographed the stars around the darkened disc, one at Sobral in the north of Brazil and one on the island of Príncipe off the west coast of Africa.[@dyson1920determination, §§9, 27] They had three predictions in hand for how far a star seen at the edge of the Sun would appear displaced outward from its place among the other stars: no displacement at all; half a second of arc and some more, "if light is subject to gravitation in precisely the same way as ordinary matter" under Newton's law; and twice that, 1″.75, under Einstein's new law, "the displacement under (3) being just double the displacement under (2)".[@dyson1920determination, §1, 291] {{chronology:eclipse1919-plates}} This chapter follows the history, because each prediction came first and the measurement then chose between them: the Newtonian deflection of a corpuscle, computed in 1801 ({{ref:sec:soldner}}); Einstein's value of 1911 from a wave front that turns ({{ref:sec:wavefront}}), with the passage from waves to rays that it rests on; the doubling of 1915 and what space contributes to it ({{ref:sec:space}}); and the plates of 1919, with their own numbers and their reduction ({{ref:sec:plates}}).

The effect is small for a reason that can be stated at once. The Sun's Schwarzschild radius, 2GM/c², is about 3 km, and its radius about 7 × 10⁵ km, so the ratio 2GM/(c² R) = {{eval:f"{ch27.schwarzschild_over_radius():.3e}"}} measures how far a ray grazing the Sun is from a ray in empty space. Every prediction in this chapter is that number times a factor of order one, turned into seconds of arc: one radian is 206 265″.

## A corpuscle past the Sun {#sec:soldner}

Johann Georg von Soldner{{index:Soldner, Johann Georg von}}, at Berlin in March 1801, asked whether a ray of light passing close to a heavenly body would be bent from its straight course by the body's attraction, treating light as Newton's corpuscles, bodies that move at a finite speed and are attracted like any other.[@soldner1804ablenkung] {{chronology:soldner1801-deflection}} He found that the ray describes a hyperbola, "deren konkave Seite gegen den anziehenden Körper gerichtet ist", whose concave side is turned toward the attracting body. For the Earth, taking its radius as the unit of length, his g = 0.000000575231 and a speed of light of 15.562085 Earth radii in a decimal second (the hundred-thousandth part of a day), he obtained "in Sexagesimalsekunden, ω = 0″,0009798"; for the Sun, its radius as the unit, ω = 0″,84. For a ray that passes the Moon and reaches the Earth, which describes "zwey Arme der Hyperbel", both arms, he took the formula's value twice. His verdict was that the effect could be neglected, "wenigstens bey dem jetzigen Zustande der praktischen Astronomie", at least in the present state of practical astronomy, and he defended publishing it all the same: to know what theory gives and practice cannot see is a result.[@soldner1804ablenkung]

The modern form follows from the orbit of Chapter 7. A body moves past a mass M with speed v∞ far away, on a line that would miss the centre by b, the {{define:impact parameter}}. Its angular momentum per unit mass is h = b v∞, and with u = 1/r the orbit obeys d²u/dφ² + u = GM/h², whose solution is the conic

u = (GM/h²)(1 + e cos φ),  e² = 1 + (b v∞²/(GM))²,  {#eq:hyperbola}

the eccentricity fixed by the energy ½ v∞² at infinity. The body is at infinity where u = 0, at cos φ = −1/e, so the two asymptotes make the angle 2 arccos(−1/e) at the focus, and the direction of motion turns by δ = 2 arccos(−1/e) − π, that is, sin(δ/2) = 1/e. Then tan(δ/2) = 1/√(e² − 1), and

tan(δ/2) = GM/(b v∞²),  so  δ = 2GM/(b v∞²) (1 + O((GM/(b v∞²))²)).  {#eq:newton-deflection}

For a corpuscle at v∞ = c grazing the Sun, GM/(c² R) is near 2 × 10⁻⁶, the correction is of relative order 10⁻¹¹, and the deflection is

δ_N = 2GM/(c² b).  {#eq:soldner}

At b = R_sun it is {{eval:number(ch27.soldner(), 4)}}″.

Each arm of the hyperbola, from infinity to the point of closest approach, contributes half of δ_N. Term by term: Soldner's g and v are the attraction at the surface and the speed of light in units of the body's radius and of the decimal second, and to first order in g/v² his numbers obey ω = 2g/v². With his printed g and v, 2g/v² is {{eval:f"{ch27.soldner_earth_check():.7f}"}}″, his printed ω for the Earth to every digit he gave. What carries over unchanged is the law: a deflection proportional to the attraction and inverse to the square of the speed. What was reinterpreted is the corpuscle, which a later century replaced by a wave. What the modern form adds is the constants: his 0″.84 for the Sun against {{eval:number(ch27.soldner(), 4)}}″ from today's GM, c and solar radius.

::: sim
`deflection.soldner_deflection(gm, b, c)` in `engine/tier15c_light/deflection.py` returns 2GM/(c² b) and refuses a GM, b or c at or below zero. [The Sun bends a ray](preset:SUN_BENDS_LIGHT) sends a test body at c past the Sun at b = R_sun under Newton's law; the preset's evidence panel sets Soldner's {{eval:number(ch27.soldner(), 4)}}″ and the null orbit's value beside the 1919 measurements.
:::

## A wave front that turns {#sec:wavefront}

Albert Einstein{{index:Einstein, Albert}}, at Prague in June 1911, came to the same number from the other picture of light. Chapter 25 showed that clocks lower in a gravitational potential Φ run slower by the factor 1 + Φ/c²; measured in the time and length of a distant observer, light near a mass then moves at c(1 + Φ/c²), slower where the potential is lower. A wave front in a medium whose speed changes across it turns toward the slower side, as a front of sound turns in air that is cooler below. Huygens's construction gives the rate: each point of the front advances at the local speed, so in a short path ds the front's direction turns through dα = −(1/c)(∂c/∂n) ds, with n the direction across the ray. With c(1 + Φ/c²) for the speed,

dα/ds = −(1/c²) ∂Φ/∂n.  {#eq:turning}

Integrated along the straight line that the ray nearly follows, a line at distance b from a mass M with s measured along it, the component of the pull across the ray is GM b/(b² + s²)^{3/2}, and

α = (GM b/c²) ∫ ds/(b² + s²)^{3/2} = (GM b/c²) [s/(b² √(b² + s²))]_{−∞}^{∞} = 2GM/(c² b).  {#eq:einstein-1911}

The integral is checked by differentiating s/(b² √(b² + s²)), which gives 1/(b² + s²)^{3/2}. Einstein wrote the result as α = 2kM/(c² Δ), "wobei k die Gravitationskonstante, M die Masse des Himmelskörpers, Δ den Abstand des Lichtstrahles vom Mittelpunkt des Himmelskörpers bedeutet", and continued: "Ein an der Sonne vorbeigehender Lichtstrahl erlitte demnach eine Ablenkung vom Betrage 4 · 10⁻⁶ = 0,83 Bogensekunden." A ray passing the Sun would suffer a deflection of 4 × 10⁻⁶, which is {{eval:number(ch27.einstein_1911(), 3)}}″, rounded in print to 0.83″. Since the stars near the Sun become visible at a total eclipse, "ist diese Konsequenz der Theorie mit der Erfahrung vergleichbar", and he asked astronomers to take the question up "auch wenn die im vorigen gegebenen Überlegungen ungenügend fundiert oder gar abenteuerlich erscheinen sollten", even if the considerations seemed insufficiently founded or even adventurous.[@einstein1911, §4, 908] {{chronology:einstein1911-deflection}}

The wave front and the corpuscle give the same 2GM/(c² b). The agreement is an accident of the first order: Soldner's corpuscle speeds up as it falls, Einstein's front slows down where the potential is low, and each, worked to first order in GM/(c² b), turns by the same integral of the pull across the path.

The passage from a wave front to a ray is a passage from a continuous field to a single line, and it is licensed by a limit. A ray is the curve that the normal to a wave front follows when the wavelength λ is short against every length over which the speed changes; the error of the ray picture is of relative order λ/L, with L that length. Here L is the impact parameter itself, 7 × 10⁸ m, and blue light has λ near 4 × 10⁻⁷ m, a ratio of order 10⁻¹⁵: no deflection the eclipse could measure is touched by it. The wave is the truer picture all the same, and it shows on the plate. A lens of aperture D images a star as a diffraction disc of angular radius 1.22 λ/D; for the 4-inch lens of Sobral, D = 0.1016 m, and for λ = 4.3 × 10⁻⁷ m, a wavelength taken here as typical of the blue-sensitive plates of the time (an estimate), the radius is {{eval:number(1.22 * 4.3e-7 / 0.1016 * 206264.806, 2)}}″, as large as the deflection being sought. What the measurers found was the centre of each disc, whose displacement the ray predicts; the ray stands for the centre of a wave pattern, and the measurement of a fraction of its width rests on that.

## Space's share {#sec:space}

In November 1915, in the paper that gave the forty-three seconds of Mercury ({{ref:sec:26/einstein-1915}}), Einstein computed the bending again from his completed field equations and found that a ray passing at the distance Δ is bent by 2α/Δ, with α a constant fixed by the Sun's mass, so that a ray grazing the Sun is deflected by 1.7″ in place of the 0.85″ of his earlier calculation.[@einstein1915perihel] {{chronology:einstein1915-deflection}}

The missing part is space. The metric of a weak static field, {{ref:eq:25/weak-metric}}, has a time part 1 + 2Φ/c², which sets the rate of clocks, and a space part, which sets the ruler. Write the space part as 1 − 2γΦ/c², with γ a number that measures how much a unit mass curves space; general relativity gives γ = 1, and γ = 0 is a flat space with only slow clocks. Light moves with ds = 0, so its speed in the coordinates is c √((1 + 2Φ/c²)/(1 − 2γΦ/c²)) = c (1 + (1 + γ)Φ/c²) to first order. The turning {{ref:eq:turning}} takes the factor 1 + γ, and the deflection is

δ = ((1 + γ)/2) · 4GM/(c² b).  {#eq:gamma-deflection}

With γ = 0 the clocks alone give Einstein's 1911 value and Soldner's; with γ = 1 the ruler gives an equal share and the deflection doubles,

δ_E = 4GM/(c² b),  {#eq:einstein-1915}

{{eval:number(ch27.first_order(), 4)}}″ at b = R_sun, the 1″.75 of 1919. Exactly, the ray is a null geodesic of the Schwarzschild metric, and its path obeys {{ref:eq:26/orbit}}, the orbit equation of Chapter 26, with the term GM/L² gone, since a ray's L is unbounded: d²u/dφ² + u = 3GM u²/c². The first-order solution gives {{ref:eq:einstein-1915}}; the next term adds (15π/4)(GM/(c² b))² = {{eval:f"{ch27.second_order():.2e}"}}″, the model error of the first-order value, far below any measurement of the deflection at the limb.

::: sim
`deflection.null_deflection` integrates v″ + v = εv², with v = b u and ε = 3GM/(c² b), by Tier 15b's Runge–Kutta step from v = 0 to the next crossing, placed by a cubic Hermite interpolant (A15b.4). At b = R_sun the run gives {{eval:f"{ch27.run()[0]:.6f}"}}″ with a step-doubling estimate of {{eval:f"{ch27.run()[1]:.1e}"}}″ (an estimate), against the first-order {{eval:f"{ch27.first_order():.6f}"}}″ plus the second-order {{eval:f"{ch27.second_order():.2e}"}}″. [The Sun bends a ray](preset:SUN_BENDS_LIGHT) shows the run beside Soldner's value.
:::

## The plates of 1919 {#sec:plates}

The measurement compares two photographs of the same field of stars: one taken at the eclipse, with the Sun in front of the field, and one taken at night months later, with the Sun elsewhere. Each star near the Sun should appear pushed outward on the eclipse plate by δ R/r, where r is its angular distance from the Sun's centre and R the Sun's angular radius. Since all theories agree that the displacement falls as 1/r, the comparison fits, for each pair of plates, a change of scale, an orientation, a shift and one coefficient of 1/r; the scale need not be known in advance, since it is fitted from the stars themselves.[@dyson1920determination, §§21, 31–33]

At Sobral the party had two instruments: the object glass of the Greenwich astrographic telescope, stopped down to 8 inches and fed by a 16-inch coelostat, and a lens of 4 inches aperture. The eclipse plates were taken on the day of 29 May, the comparison plates on nights between 14 and 18 July.[@dyson1920determination, §§22–23] On the 4-inch plates the coefficient came out at 0″.625 for a star 50′ from the Sun's centre. "At the time of the eclipse the sun's radius was 15′·8; thus the deflection at the limb is 1″·98", that is, 0.625 × 50/15.8 = {{eval:number(ch27.sobral_limb(), 3)}}″. "The probable error of the result judging from the accordance of the separate determinations is about 6 per cent."[@dyson1920determination, §§21–22, 306] Read separately, the declinations gave 1″.94 and the right ascensions 2″.06; the declinations having about twice the weight, the mean is (2 × 1.94 + 2.06)/3 = {{eval:number(ch27.sobral_weighted(), 3)}}″, "with a probable error of about ± 0″·12".[@dyson1920determination, §39, 331]

The paper also prints the radial displacement of each of the seven stars, the mean of all the 4-inch plates, beside the displacement Einstein's law predicts at that star's distance.[@dyson1920determination, §39, 331–332] {{ref:fig:stars}} draws them. A line through the origin fitted to them by least squares, a reduction made here and not in the paper, has the slope Σ cᵢ oᵢ/Σ cᵢ² = {{eval:number(ch27.stars_ratio(), 3)}}, which puts the deflection at the limb at 1.75 × {{eval:number(ch27.stars_ratio(), 3)}} = {{eval:number(ch27.stars_limb(), 3)}}″, near the plates' own 1″.98.

::: figure stars
{{svg:ch27.stars_figure}}
The seven stars of the Sobral 4-inch plates, as Dyson, Eddington and Davidson tabulated them (1920, pp. 331–332): each star's measured outward displacement against the displacement Einstein's law predicts at its distance from the Sun. The points lie about the line of slope 1, Einstein's, and above the dashed line of slope ½, the half deflection of Soldner and of 1911. The thin line is the least-squares slope through the origin, {{eval:number(ch27.stars_ratio(), 3)}}.
:::

The astrographic plates went otherwise. "The images were diffused and apparently out of focus, although on the night of May 27 the focus was good", while the instrument "had returned to focus when the comparison plates were taken in July"; the authors attributed the change to "the effect of the sun's heat on the mirror", and could not say whether it had changed the scale or only blurred the images.[@dyson1920determination, §23] The mean of their measures was 0″.86, "a figure considerably less than that obtained from the 4-inch photographs".[@dyson1920determination, §24] In the summary the astrographic plates "gave the deflection 0″·93 discordant by an amount much beyond the limits of its accidental error. For the reasons already described at length not much weight is attached to this determination."[@dyson1920determination, §39, 331]

At Príncipe the eclipse was seen through cloud; the plates from K to S show no star images, and two plates, W and X, show five stars, which include "all the most essential stars".[@dyson1920determination, §§29, 34, 38] Each was compared with two plates of the same field taken at Oxford, and the four determinations of the deflection at the limb are these, transcribed from the page:[@dyson1920determination, §37, 327]

| Plates compared | Deflection at the limb |
|---|---|
| X − G | 1″.94 |
| X − H | 1″.44 |
| W − D | 1″.55 |
| W − I | 1″.67 |
| Mean | 1″.65 |

The plain mean of the four is {{eval:number(ch27.principe_mean(), 3)}}″. The four use only two eclipse plates and are not independent, and from the residuals of the stars the authors put the probable error of the mean at ± 0″.25, with a further ± 0″.14 from the scale that affects all four alike; with the correction −0″.04 for the orientation, "our result may be written 1″·61 ± 0″·30".[@dyson1920determination, §37, 328] Added in quadrature as independent parts, 0.25 and 0.14 give {{eval:number(ch27.principe_pe(), 3)}}, which the paper rounds to 0.30. They judged the accuracy "sufficient to give a fairly trustworthy confirmation of Einstein's theory, and to render the half-deflection at least very improbable."[@dyson1920determination, §37, 328]

The paper's ± figures are probable errors, the half-width that holds the true value with odds of one to one, 0.6745 σ for a normal distribution. In standard uncertainties, and against the run's {{eval:number(ch27.run()[0], 4)}}″ and Soldner's {{eval:number(ch27.soldner(), 4)}}″, the comparison reads:

| Station | Deflection | σ | From 4GM/(c²b) | From 2GM/(c²b) |
|---|---|---|---|---|
| Sobral, 4-inch | 1″.98 | {{eval:number(ch27.sigma(0.12), 2)}}″ | {{eval:number(ch27.z(1.98, 0.12, ch27.run()[0]), 2)}}σ | {{eval:number(ch27.z(1.98, 0.12, ch27.soldner()), 2)}}σ |
| Príncipe | 1″.61 | {{eval:number(ch27.sigma(0.30), 2)}}″ | {{eval:number(ch27.z(1.61, 0.30, ch27.run()[0]), 2)}}σ | {{eval:number(ch27.z(1.61, 0.30, ch27.soldner()), 2)}}σ |

The comparison is statistical: the σ are the authors' accidental errors converted to standard uncertainties, and they do not hold a systematic error of the kind that set the astrographic plates aside. On the book's convention of three σ for agreement and five for disagreement, Sobral's 4-inch plates agree with the full deflection and disagree with the half at {{eval:number(ch27.z(1.98, 0.12, ch27.soldner()), 1)}}σ; Príncipe agrees with the full deflection and, at {{eval:number(ch27.z(1.61, 0.30, ch27.soldner()), 1)}}σ, does not exclude the half on its own. The authors' conclusion rested on the Sobral 4-inch plates, to which "the greatest weight must be attached", "from the superiority of the images and the larger scale of the photographs", and on the agreement of the declinations with the right ascensions and of the individual stars.[@dyson1920determination, §39, 330–331] The astrographic 0″.93 lies near the half deflection, and the conclusion depends on the reasons given for setting it aside. At its best the eclipse measured the deflection to about a tenth of itself, enough to tell the two predictions apart and far from enough to measure γ, the share of space, to better than a few tenths.

::: sim
`simulation/datasets/light_deflection.py` holds Sobral's 1.98 and Príncipe's 1.61 with their probable errors marked as such and converted by σ = PE/0.6745 (`docs/DATA.md`); [The Sun bends a ray](preset:SUN_BENDS_LIGHT) sets both theories beside them, the run's {{eval:f"{ch27.run()[0]:.6f}"}}″ and Soldner's {{eval:number(ch27.soldner(), 4)}}″, in the same standard uncertainties as the table above.
:::
