# Light past the Sun

::: sim
The numbers of this chapter are read as the book is built by `tools/book_figures/ch27.py`: the deflections from `physics/relativity/general/deflection.py` at an impact parameter of the Sun's radius, 6.957 × 10⁸ m (the IAU nominal value), with Tier 5's GM of the Sun; the 1919 figures as Dyson, Eddington and Davidson printed them, transcribed into the module with their section and page.

{{session}}
>>> from book_figures import ch27
>>> from book_figures.ch0_marks import number
{{/session}}
:::

On 29 May 1919, during a total eclipse of the Sun, two parties photographed the stars around the darkened disc, one at Sobral in the north of Brazil and one on the island of Príncipe off the west coast of Africa.[@dyson1920determination, §§9, 27] They had three predictions in hand for how far a star seen at the edge of the Sun would appear displaced outward from its place among the other stars: no displacement at all; 0″.87 if "the energy or mass of light is subject to gravitation in the same way as ordinary matter" and the law of gravitation is Newton's; and twice that, 1″.75, under Einstein's new law, "the displacement under (3) being just double the displacement under (2)".[@dyson1920determination, §1, 291] {{chronology:eclipse1919-plates}} This chapter follows the history, because each prediction came first and the measurement then chose between them: the Newtonian deflection of a corpuscle, computed in 1801 ({{ref:sec:soldner}}); Einstein's value of 1911 from a wave front that turns ({{ref:sec:wavefront}}), with the passage from waves to rays that it rests on; the doubling of 1915 and what space contributes to it ({{ref:sec:space}}); and the plates of 1919, with their own numbers and their reduction ({{ref:sec:plates}}).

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

Each arm of the hyperbola, from infinity to the point of closest approach, contributes half of δ_N.

Soldner's quantities map onto these term by term, and two of them carry conventions that the modern reader must undo. His g he calls "die Beschleunigung der Schwere auf der Oberfläche", the acceleration of gravity at the surface, and he writes the attraction at distance r as 2g r⁻².[@soldner1804ablenkung, 163] His figure for the Earth is Laplace's 3.66394 m, the distance a body falls from rest in the first decimal second, the hundred-thousandth part of a day, 0.864 s; divided by his Earth radius of 6 369 514 m it gives {{eval:f"{ch27.soldner_g_from_fall():.12f}"}} radii, his printed 0.000000575231.[@soldner1804ablenkung, 169] The attraction 2g is therefore the acceleration, and g is half of it: in modern terms GM = 2gR², the convention of the eighteenth century, which measured gravity by the fall in the first unit of time. His own conditions confirm the reading. He finds a parabola when 4g = v² and a circle when 2g = v²,[@soldner1804ablenkung, 168] and with GM = 2g (R = 1) these are the escape speed, v² = 2GM/R, and the speed of a circular orbit, v² = GM/R. In SI units his acceleration is 2 × 3.66394 m/(0.864 s)² = {{eval:f"{ch27.soldner_acceleration():.3f}"}} m/s².

His v is the speed at the vertex A, the point of closest approach, in radii per decimal second, and his ω is the angle ADB between the asymptote, the direction from which the ray came, and the tangent at the vertex:[@soldner1804ablenkung, 168] one arm of the hyperbola, δ/2. His exact formula is the modern one for the half-angle. Energy conservation gives the speed at infinity, v∞² = v² − 2GM/R = v² − 4g; angular momentum gives b v∞ = R v, so that b = v/v∞ in radii; and

tang ω = 2g/(v√(v² − 4g)) = GM/(b v∞²) = tan(δ/2).  {#eq:soldner-tang}

His rule for the Moon, the formula's value taken twice for a ray that passes the Moon and reaches the Earth, is the passage from one arm to two.

His numbers do not reduce to today's by the constants alone. For the Earth, {{ref:eq:soldner-tang}} with his printed g and v gives {{eval:f"{ch27.soldner_tang_earth():.8f}"}}″, his 0″,0009798 to the digits he printed. Today's one-arm angle GM/(Rc²) at his Earth radius is {{eval:f"{ch27.earth_one_arm():.7f}"}}″, {{eval:f"{ch27.SOLDNER_EARTH / ch27.earth_one_arm():.2f}"}} times smaller, and the difference lies in v: 15.562085 Earth radii in a decimal second is {{eval:f"{ch27.soldner_speed() / 1e8:.4f}"}} × 10⁸ m/s, the speed of light divided by {{eval:f"{ch27.soldner_c_ratio():.3f}"}}, whose square is the factor. He took v from the time light needs to come from the Sun, which the scan of the Jahrbuch prints as 564″,8 decimal seconds;[@soldner1804ablenkung, 169] the light time is near today's ({{eval:f"{ch27.light_time_ratio():.4f}"}} of AU/c), so the error is the distance. Light time and speed together put the Sun at {{eval:f"{ch27.soldner_sun_distance():.0f}"}} Earth radii, where today's astronomical unit is {{eval:f"{ch27.modern_sun_distance():.0f}"}} of his radii; seen from the Sun, the Earth's radius would subtend {{eval:f"{ch27.parallax(ch27.soldner_sun_distance()):.1f}"}}″ on his figures against {{eval:f"{ch27.parallax(ch27.modern_sun_distance()):.2f}"}}″. The paper does not say which distance of the Sun he used.

For the Sun he gives the result alone: with "die Beschleunigung der Schwere auf der Oberfläche der Sonne" in the formula and the Sun's radius as the unit, ω = 0″,84.[@soldner1804ablenkung, 170] A reduction made for this book shows how the figure follows. In 1801 the Sun's mass and radius could be found only from the Earth's orbit and the Sun's apparent size, each scaled by the Sun's distance A: GM = 4π²A³/T², with T the year, and R = Aθ, with θ the Sun's angular radius; the speed of light in the same units is A/τ, with τ the light time. The one-arm angle GM/(Rv²) is then 4π²τ²/(T²θ), and A cancels. With his light time and today's year and angular radius it is {{eval:f"{ch27.sun_one_arm_his_light_time():.4f}"}}″; twice that is {{eval:f"{2 * ch27.sun_one_arm_his_light_time():.4f}"}}″, his 0″,84 to its two digits. With today's light time the one arm is {{eval:f"{ch27.soldner() / 2:.4f}"}}″ and both arms {{eval:number(ch27.soldner(), 4)}}″, the whole deflection δ_N of {{ref:eq:soldner}}. His solar figure is therefore the deflection of both arms, or one arm with the full surface acceleration put in the place of his g; the two readings give the same number, and the paper does not say which he made. Taken with the v of his Earth figure, the Sun's one-arm angle would have been {{eval:f"{ch27.sun_one_arm_his_v():.2f}"}}″.

What carries over unchanged is the law: a deflection proportional to the attraction and inverse to the square of the speed, with the hyperbola as the path. What was reinterpreted is the corpuscle, which a later century replaced by a wave. What the modern form changes is bookkeeping that hid the agreement: g as the fall in the first second, ω as one arm, and the Sun's distance behind the Earth's figure.

::: sim
`deflection.soldner_deflection(gm, b, c)` in `physics/relativity/general/deflection.py` returns 2GM/(c² b) and refuses a GM, b or c at or below zero. [The Sun bends a ray](preset:SUN_BENDS_LIGHT) sends a test body at c past the Sun at b = R_sun under Newton's law; the preset's evidence panel sets Soldner's {{eval:number(ch27.soldner(), 4)}}″ and the null orbit's value beside the 1919 measurements.
:::

## A wave front that turns {#sec:wavefront}

Albert Einstein{{index:Einstein, Albert}}, at Prague in June 1911, came to the same number from the other picture of light. Chapter 26 showed that clocks lower in a gravitational potential Φ run slower by the factor 1 + Φ/c²; measured in the time and length of a distant observer, light near a mass then moves at c(1 + Φ/c²), slower where the potential is lower. A wave front in a medium whose speed changes across it turns toward the slower side, as a front of sound turns in air that is cooler below. Huygens's construction gives the rate: each point of the front advances at the local speed, so in a short path ds the front's direction turns through dα = −(1/c)(∂c/∂n) ds, with n the direction across the ray. With c(1 + Φ/c²) for the speed,

dα/ds = −(1/c²) ∂Φ/∂n.  {#eq:turning}

Integrated along the straight line that the ray nearly follows, a line at distance b from a mass M with s measured along it, the component of the pull across the ray is GM b/(b² + s²)^{3/2}, and

α = (GM b/c²) ∫ ds/(b² + s²)^{3/2} = (GM b/c²) [s/(b² √(b² + s²))]_{−∞}^{∞} = 2GM/(c² b).  {#eq:einstein-1911}

The integral is checked by differentiating s/(b² √(b² + s²)), which gives 1/(b² + s²)^{3/2}. Einstein wrote the result as α = 2kM/(c² Δ), "wobei k die Gravitationskonstante, M die Masse des Himmelskörpers, Δ den Abstand des Lichtstrahles vom Mittelpunkt des Himmelskörpers bedeutet", and continued: "Ein an der Sonne vorbeigehender Lichtstrahl erlitte demnach eine Ablenkung vom Betrage 4 · 10⁻⁶ = 0,83 Bogensekunden." A ray passing the Sun would suffer a deflection of 4 × 10⁻⁶, which is {{eval:number(ch27.einstein_1911(), 3)}}″, rounded in print to 0.83″. Since the stars near the Sun become visible at a total eclipse, "ist diese Konsequenz der Theorie mit der Erfahrung vergleichbar", and he asked astronomers to take the question up "auch wenn die im vorigen gegebenen Überlegungen ungenügend fundiert oder gar abenteuerlich erscheinen sollten", even if the considerations seemed insufficiently founded or even adventurous.[@einstein1911, §4, 908] {{chronology:einstein1911-deflection}}

The wave front and the corpuscle give the same 2GM/(c² b). The agreement is an accident of the first order: Soldner's corpuscle speeds up as it falls, Einstein's front slows down where the potential is low, and each, worked to first order in GM/(c² b), turns by the same integral of the pull across the path.

The passage from a wave front to a ray is a passage from a continuous field to a single line, and it is licensed by a limit. A ray is the curve that the normal to a wave front follows when the wavelength λ is short against every length over which the speed changes; the error of the ray picture is of relative order λ/L, with L that length. Here L is the impact parameter itself, 7 × 10⁸ m, and blue light has λ near 4 × 10⁻⁷ m, a ratio of order 10⁻¹⁵: no deflection the eclipse could measure is touched by it. The wave is the truer picture all the same, and it shows on the plate. A lens of aperture D images a star as a diffraction disc of angular radius 1.22 λ/D; for the 4-inch lens of Sobral, D = 0.1016 m, and for λ = 4.3 × 10⁻⁷ m, a wavelength taken here as typical of the blue-sensitive plates of the time (an estimate), the radius is {{eval:number(1.22 * 4.3e-7 / 0.1016 * 206264.806, 2)}}″, as large as the deflection being sought. What the measurers found was the centre of each disc, whose displacement the ray predicts; the ray stands for the centre of a wave pattern, and the measurement of a fraction of its width rests on that.

## Space's share {#sec:space}

In November 1915, in the paper that gave the forty-three seconds of Mercury ({{ref:sec:27/einstein-1915}}), Einstein computed the bending again from his completed field equations and found that a ray passing at the distance Δ is bent by 2α/Δ, with α a constant fixed by the Sun's mass, so that a ray grazing the Sun is deflected by 1.7″ in place of the 0.85″ of his earlier calculation.[@einstein1915perihel] {{chronology:einstein1915-deflection}}

The missing part is space. The metric of a weak static field, {{ref:eq:26/weak-metric}}, has a time part 1 + 2Φ/c², which sets the rate of clocks, and a space part, which sets the ruler. Write the space part as 1 − 2γΦ/c², with γ a number that measures how much a unit mass curves space; general relativity gives γ = 1, and γ = 0 is a flat space with only slow clocks. Light moves with ds = 0, so its speed in the coordinates is c √((1 + 2Φ/c²)/(1 − 2γΦ/c²)) = c (1 + (1 + γ)Φ/c²) to first order. The turning {{ref:eq:turning}} takes the factor 1 + γ, and the deflection is

δ = ((1 + γ)/2) · 4GM/(c² b).  {#eq:gamma-deflection}

With γ = 0 the clocks alone give Einstein's 1911 value and Soldner's; with γ = 1 the ruler gives an equal share and the deflection doubles,

δ_E = 4GM/(c² b),  {#eq:einstein-1915}

{{eval:number(ch27.first_order(), 4)}}″ at b = R_sun, the 1″.75 of 1919. Exactly, the ray is a null geodesic of the Schwarzschild metric, and its path obeys {{ref:eq:27/orbit}}, the orbit equation of Chapter 27, with the term GM/L² gone, since a ray's L is unbounded: d²u/dφ² + u = 3GM u²/c². The first-order solution gives {{ref:eq:einstein-1915}}; the next term adds (15π/4)(GM/(c² b))² = {{eval:f"{ch27.second_order():.2e}"}}″, the model error of the first-order value, far below any measurement of the deflection at the limb.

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

The plain mean of the four is {{eval:number(ch27.principe_mean(), 3)}}″. The four use only two eclipse plates and are not independent, and from the residuals of the stars the authors put the probable error of the mean at ± 0″.25, with a further ± 0″.14 from the scale that affects all four alike; with the correction −0″.04 for the orientation, "our result may be written 1″·61 ± 0″·30".[@dyson1920determination, §37, 328] Added in quadrature as independent parts, 0.25 and 0.14 give {{eval:number(ch27.principe_pe(), 3)}}; the paper does not say how it combined them, and writes 0.30 here and "about ± 0″·305" in its summary.[@dyson1920determination, §39, 331] They judged the accuracy "sufficient to give a fairly trustworthy confirmation of Einstein's theory, and to render the half-deflection at least very improbable."[@dyson1920determination, §37, 328]

The paper's ± figures are probable errors, the half-width that holds the true value with odds of one to one, 0.6745 σ for a normal distribution. In standard uncertainties, and against the run's {{eval:number(ch27.run()[0], 4)}}″ and Soldner's {{eval:number(ch27.soldner(), 4)}}″, the comparison reads:

| Station | Deflection | σ | From 4GM/(c²b) | From 2GM/(c²b) |
|---|---|---|---|---|
| Sobral, 4-inch | 1″.98 | {{eval:number(ch27.sigma(0.12), 2)}}″ | {{eval:number(ch27.z(1.98, 0.12, ch27.run()[0]), 2)}}σ | {{eval:number(ch27.z(1.98, 0.12, ch27.soldner()), 2)}}σ |
| Príncipe | 1″.61 | {{eval:number(ch27.sigma(0.30), 2)}}″ | {{eval:number(ch27.z(1.61, 0.30, ch27.run()[0]), 2)}}σ | {{eval:number(ch27.z(1.61, 0.30, ch27.soldner()), 2)}}σ |

The comparison is statistical: the σ are the authors' accidental errors converted to standard uncertainties, and they do not hold a systematic error of the kind that set the astrographic plates aside. On the book's convention of three σ for agreement and five for disagreement, Sobral's 4-inch plates agree with the full deflection and disagree with the half at {{eval:number(ch27.z(1.98, 0.12, ch27.soldner()), 1)}}σ; Príncipe agrees with the full deflection and, at {{eval:number(ch27.z(1.61, 0.30, ch27.soldner()), 1)}}σ, does not exclude the half on its own. The authors' conclusion rested on the Sobral 4-inch plates, to which "the greatest weight must be attached", "from the superiority of the images and the larger scale of the photographs", and on the agreement of the declinations with the right ascensions and of the individual stars.[@dyson1920determination, §39, 330–331] The astrographic 0″.93 lies near the half deflection, and the conclusion depends on the reasons given for setting it aside. At its best the eclipse measured the deflection to about a tenth of itself, enough to tell the two predictions apart and far from enough to measure γ, the share of space, to better than a few tenths.

::: sim
`simulation/datasets/light_deflection.py` holds Sobral's 1.98 and Príncipe's 1.61 with their probable errors marked as such and converted by σ = PE/0.6745 (`docs/guides/data.md`); [The Sun bends a ray](preset:SUN_BENDS_LIGHT) sets both theories beside them, the run's {{eval:f"{ch27.run()[0]:.6f}"}}″ and Soldner's {{eval:number(ch27.soldner(), 4)}}″, in the same standard uncertainties as the table above.
:::

## Radio sources and γ {#sec:vlbi}

An eclipse lasts minutes, and its stars are faint against a sky the corona lights. Radio waves need no eclipse. Quasars are bright at radio wavelengths and so far away that they show no motion of their own; and a network of radio telescopes spread over the Earth, correlating the signal each records against an atomic clock, times the arrival of one wave front at two dishes thousands of kilometres apart. The difference of the two times, the delay, fixes the source's direction to a fraction of a thousandth of a second of arc. The method is very long baseline interferometry, VLBI, and its geodetic networks have observed hundreds of quasars on routine 24-hour sessions since 1979, some of them at small angles from the Sun each year.

In the PPN form the deflection of a ray seen at the angle φ from the Sun, at the impact parameter b, is (1 + γ)(GM/(c² b))(1 + cos φ); at the limb, φ near zero, this is {{ref:eq:gamma-deflection}}.[@lambert2009determining, §1, eq. 1] The factor 1 + cos φ keeps the effect alive far from the Sun: at 90° it is half the limb's law at the same b, and the delays of a dish pair are measured to about 10 ps, so even sources at large elongations carry information on γ. γ enters the reduction as one more parameter of the global fit, beside the dishes' positions, the Earth's rotation and the sources' coordinates.

Sébastien Lambert and Christophe Le Poncin-Lafitte fitted γ to the routine sessions of 3 August 1979 to 28 August 2008, 3 937 sessions and 4 386 112 delays at 8 GHz, the delays corrected for the corona's plasma; they then refitted subsets of the years, to see how far the estimate moved. Their Table 1, transcribed:[@lambert2009determining, §§2–3, Table 1]

| Time span | Sessions | Delays | γ |
|---|---|---|---|
| 1979–2008 | 3 937 | 4 386 112 | 0.99984 ± 0.00015 |
| 1984–2008 | 3 852 | 4 348 913 | 0.99986 ± 0.00015 |
| 1984–2002 | 3 040 | 2 857 624 | 0.99993 ± 0.00017 |
| 1979–1999 | 2 598 | 2 115 509 | 0.99983 ± 0.00020 |
| 1996–2002 | 753 | 1 024 322 | 0.99940 ± 0.00022 |
| 1994–1997 | 650 | 849 084 | 0.99968 ± 0.00024 |
| 1998–2002a | 650 | 953 882 | 1.00017 ± 0.00032 |
| 1998–2002b | 595 | 873 827 | 1.00031 ± 0.00035 |

The ± figures are the fit's standard errors. The full span sets γ = 0.99984 ± 0.00015 beside general relativity's 1 at {{eval:number((1 - 0.99984) / 0.00015, 2)}}σ, and beside the γ = 0 of a flat space with slow clocks at more than six thousand σ; the deflection it implies at the limb is {{eval:number(ch27.deflection_from_gamma(0.99984), 5)}}″. The subsets tell how far to trust the errors. Their estimates run from {{eval:number(ch27.lambert_extremes()[0], 5)}} to {{eval:number(ch27.lambert_extremes()[1], 5)}}, {{eval:number(ch27.lambert_extremes()[2], 2)}} combined σ apart. The subsets share sessions, so this is no test of significance, but the authors drew the conclusion it points to: the errors in the table are formal, propagated through the fit from the delays' own noise, and the error that limits γ is in the sources' coordinates, the radio structure of a quasar that changes with the time and with the network. Their result is that "γ is unity within 2 × 10⁻⁴".[@lambert2009determining, §4] Read as a standard uncertainty of 2 × 10⁻⁴, the full span's γ lies {{eval:number((1 - 0.99984) / 0.0002, 2)}}σ from 1. Five years earlier, S. S. Shapiro, J. L. Davis, D. E. Lebach and J. S. Gregory had fitted γ to the geodetic sessions of 1979 to 1999 and obtained γ = 0.99983 ± 0.00045, an "estimated standard error", finding "no systematic biases from our analysis of subgroups of data".[@shapiro2004measurement, abstract] Lambert and Le Poncin-Lafitte's subset of the same years gives the same central value with a formal error of 0.00020, less than half of it, and they quote the earlier figure with ± 0.00026 as its statistical error.[@lambert2009determining, §1, Table 1] Beside general relativity's 1 the earlier estimate stands {{eval:number((1 - 0.99983) / 0.00045, 2)}}σ away. From 1919 to 2008 the deflection's measure passed from a tenth of itself to two parts in ten thousand.

::: sim
`simulation/datasets/light_deflection.py` holds a VLBI row, γ = 0.99983 ± 0.00045, the abstract's estimate of Shapiro, Davis, Lebach and Gregory for 1979 to 1999,[@shapiro2004measurement, abstract] which Lambert and Le Poncin-Lafitte quote with ± 0.00026 as a statistical standard error.[@lambert2009determining, §1] The engine's metric gives γ = 1 exactly in the limit of a weak field, and `ch27.deflection_from_gamma` turns any γ into the limb's deflection by {{ref:eq:gamma-deflection}}.
:::

## The delay {#sec:shapiro}

The coordinate speed of light near the Sun, c (1 + (1 + γ)Φ/c²) to first order ({{ref:sec:space}}), is below c wherever Φ is negative. A ray then takes longer to cross the Sun's neighbourhood than the same path would take in empty space. Irwin Shapiro, of the Lincoln Laboratory of MIT, proposed the delay in December 1964 as a "fourth test of general relativity", after the perihelion, the deflection and the redshift.[@shapiro1964fourth]

The delay is a sum of small lags along the path, one for each element of it, and the sum becomes an integral. Each element dl is crossed in the time dl/c' with c' the local speed. The passage from the sum to the integral needs the potential to change little across the element, and the elements are as small as one likes, so the only condition is the one that already licenses the ray, a wavelength short against the distance over which Φ changes ({{ref:sec:wavefront}}). Along a straight line at the impact parameter b, with x measured along it from the point nearest the Sun and r = √(x² + b²),

dt = dx/c' = (dx/c)(1 − (1 + γ)Φ/c²) = (dx/c)(1 + (1 + γ)GM/(c² r)),

and the excess over dx/c, from the Earth at −x_E to the planet or probe at x_P, is

(1 + γ)(GM/c³) ∫ dx/√(x² + b²) = (1 + γ)(GM/c³) ln[(x_P + r_P)(x_E + r_E)/b²].

For a ray that passes close to the Sun, b is small against both distances, x_E and x_P are close to r_E and r_P, and the logarithm is ln(4 r_E r_P/b²) with an error of order b²/r². The echo makes the trip twice:

Δt = (1 + γ)(2GM/c³) ln(4 r_E r_P/b²).  {#eq:shapiro-delay}

The unit 2GM/c³ is {{eval:number(ch27.four_gm_over_c3() / 2 * 1e6, 4)}} μs for the Sun, and the logarithm is about {{eval:number(ch27.cassini()["closed_form_first_order_seconds"] / ch27.four_gm_over_c3(), 3)}} for the geometry of the run below; the delay is a few hundred microseconds out of a round trip of more than an hour. The bending of the path adds to it only in the second order.

Shapiro's measured delay is not the whole of the right side. The excess depends on the straight line that is taken as the light time without the Sun, and that line is a choice of coordinates: the engine's two baselines, the chord in isotropic coordinates and the two straight legs in Schwarzschild's areal radius, differ by 2rₛ/c = {{eval:number(ch27.cassini()["constant_seconds"] * 1e6, 4)}} μs. What does not depend on the choice is how the delay changes as b changes, and that is what a radar or radio experiment uses: the echo's time traced through a conjunction, as the ray sweeps in towards the Sun and out again, against an orbit fitted to the echoes far from it.

The Sun's corona is the obstacle. Its free electrons slow a radio wave by an amount that goes as the inverse square of the frequency and changes from day to day, while the delay of {{ref:eq:shapiro-delay}} is the same at every frequency; links at more than one frequency separate the two. Bruno Bertotti, Luciano Iess and Paolo Tortora tracked the Cassini spacecraft, on its way to Saturn, through its solar conjunction of 2002, and measured not the delay but "the frequency shift of radio photons to and from the Cassini spacecraft as they passed near the Sun", the time derivative of {{ref:eq:shapiro-delay}}:

Δν/ν = −dΔt/dt = (1 + γ)(4GM/c³)(1/b)(db/dt).  {#eq:cassini-shift}

The constant that depends on the coordinates drops out of the derivative, and so do r_E and r_P, which change slowly. With b = {{eval:number(ch27.cassini_geometry()[1], 2)}} R_sun and db/dt of the order of the Earth's orbital speed, 3 × 10⁴ m/s (an estimate of the order, not Cassini's geometry), the shift is about {{eval:f"{ch27.doppler_estimate():.1e}"}}. Their result was γ = 1 + (2.1 ± 2.3) × 10⁻⁵.[@bertotti2003test] The 1 of general relativity lies {{eval:number(abs(ch27.cassini()["sigma_vs_cassini"]), 2)}}σ from it, and the measurement is six to nine times more precise than VLBI's, whose σ runs from the 1.5 × 10⁻⁴ of the table to the authors' 2 × 10⁻⁴.

::: sim
[Radar past the Sun](preset:SHAPIRO_DELAY_CASSINI) traces the null geodesic of the Schwarzschild metric at b = {{eval:number(ch27.cassini_geometry()[1], 2)}} R_sun from r_E = {{eval:number(ch27.cassini_geometry()[2], 2)}} AU to r_P = {{eval:number(ch27.cassini_geometry()[3], 2)}} AU, the record's geometry, which the paper's abstract does not give and which stands here as an illustration. `shapiro.integrated_round_trip` integrates c dt/dr along each leg by Simpson's rule after r = r₀ + X²t², which removes the root at the turning point, and gives {{eval:number(ch27.cassini()["delay_seconds"] * 1e6, 7)}} μs against the isotropic chord; {{ref:eq:shapiro-delay}} gives {{eval:number(ch27.cassini()["closed_form_first_order_seconds"] * 1e6, 7)}} μs, and the second-order term 2 · 8(GM/c²)² r_E r_P/(b²(r_E + r_P))/c is {{eval:number(ch27.cassini()["second_order_seconds"] * 1e6, 3)}} μs, the run's difference from the first order. Against the areal legs the run gives {{eval:number(ch27.cassini()["areal_delay_seconds"] * 1e6, 5)}} μs, more by the constant 2rₛ/c. The preset sets the metric's γ − 1 = 0 beside Cassini's (2.1 ± 2.3) × 10⁻⁵ at {{eval:number(abs(ch27.cassini()["sigma_vs_cassini"]), 2)}}σ.
:::

## The Sun as a lens {#sec:lens}

A mass that bends rays from a source behind it gathers them as a lens does, and with no focus: a ray passing farther out is bent less, by {{ref:eq:einstein-1915}}, where a glass lens bends the farther ray more. Place a point mass M at the distance D_l, a source at D_s behind it and D_ls behind the mass, and let θ be the angle at which the observer sees a ray pass the mass and β the source's true angle from the line of sight to the mass. The ray is bent by α = 4GM/(c² D_l θ) at the impact parameter D_l θ.

The deflection is spread along the ray, but nearly all of it happens within a few impact parameters of the mass: the pull across the ray falls as b/(x² + b²)^{3/2}, and half the bending is done within |x| < b/√3. For a star at 1 kpc whose rays pass at a few astronomical units, the ratio of that length to the distances is of order 10⁻⁸, so the bending can be taken as a kink in one plane through the mass, the thin lens. The error is of the order of that ratio. With small angles, the source's place in its own plane is D_s β = D_s θ − D_ls α, so

β = θ − θ_E²/θ,  θ_E² = (4GM/c²) D_ls/(D_l D_s).  {#eq:lens}

A source exactly behind the mass, β = 0, is seen as a ring of angular radius θ_E, the Einstein radius. For any other β the lens equation is a quadratic, θ² − βθ − θ_E² = 0, whose discriminant β² + 4θ_E² is positive. With u = β/θ_E, every source has two images,

θ_± = θ_E (u ± √(u² + 4))/2,  {#eq:lens-images}

one outside the ring on the source's side and one inside it on the far side of the mass. The images are the source's area stretched or squeezed, and the brightness per unit solid angle is kept, so each image's flux is in the ratio of its solid angle to the source's: with A = (u² + 2)/(2u√(u² + 4)), the outer image has the magnification A + ½, the inner one ½ − A, negative because it is inverted, and the total 2A. As u grows the outer image becomes the source and the inner fades; as u falls to zero the total grows as 1/u, without bound for a point source on the ring, a bound that a source of finite size sets.

::: sim
`lens.einstein_radius_range` takes a star of the Sun's mass at D_l = 1 kpc with a source at D_s = 2 kpc, and gives θ_E = {{eval:number(ch27.lens_example()["theta_e"], 5)}} mas, as a Quantity whose range, {{eval:f"{ch27.lens_example()['theta_e_radius']:.1e}"}} mas, comes from the inputs' corners and the labelled rounding; the rays pass the star at D_l θ_E = {{eval:number(ch27.lens_impact_parameter(), 4)}} AU, far outside it. For a source at u = 0.5, `lens.image_angles` gives the images at {{eval:number(ch27.lens_example()["plus"], 4)}} mas and {{eval:number(ch27.lens_example()["minus"], 4)}} mas from the star, {{eval:number(ch27.lens_example()["plus"] - ch27.lens_example()["minus"], 3)}} mas apart, and `lens.magnifications` the magnifications {{eval:number(ch27.lens_example()["mu_plus"], 4)}}, {{eval:number(ch27.lens_example()["mu_minus"], 4)}} and in all {{eval:number(ch27.lens_example()["total"], 4)}}. Images four milliarcseconds apart lie far inside the diffraction disc of a single telescope, 1.22 λ/D = {{eval:number(1.22 * 5.5e-7 / 8.0 * 206264.806e3, 3)}} mas for λ = 550 nm and an aperture of 8 m; what such a lens shows to one telescope is the total, a star that brightens and fades again as the lensing star crosses the line of sight.
:::

::: proof Exact null-geodesic Binet equation and the 4 G M / (b c²) deflection
Along an equatorial null geodesic (ds² = 0) in the Schwarzschild metric with affine parameter λ, conserved energy E = f c² dt/dλ and angular momentum L = r² dφ/dλ satisfy

(dr/dλ)² + (1 − r_s/r) L²/r² = E²/c².

Changing variable to u = 1/r with dr/dλ = −L du/dφ and setting impact parameter b = c L / E gives

(du/dφ)² + u² = 1/b² + r_s u³.

Differentiating with respect to φ and cancelling 2 du/dφ yields the exact null Binet equation (identical to {{ref:eq:27/schwarzschild-binet}} with the Newtonian term G M/h² → 0):

d²u/dφ² + u = (3/2) r_s u² = (3 G M / c²) u².  {#eq:null-binet}

For weak deflection (r_s / b ≪ 1), the zeroth-order straight ray is u₀(φ) = (sin φ) / b, running from φ = 0 to φ = π. Substituting u₀ into the right-hand side gives

d²u₁/dφ² + u₁ = (3 r_s / (2 b²)) sin² φ = (3 r_s / (2 b²)) (1 − cos² φ).

Verify directly by differentiation that the exact particular solution is u₁(φ) = (r_s / (2 b²)) (1 + cos² φ) (since d²(cos² φ)/dφ² = −2 cos(2φ) = 2 − 4 cos² φ, so (d²/dφ² + 1)(1 + cos² φ) = 3 − 3 cos² φ = 3 sin² φ). Thus, to first order in r_s / b,

u(φ) = (sin φ) / b + (r_s / (2 b²)) (1 + cos² φ).

The ray escapes to r → ∞ (u = 0) at small exterior angles φ = −δ₁ near 0 and φ = π + δ₂ near π. Setting u(−δ₁) = 0 with sin(−δ₁) ≈ −δ₁ and cos(−δ₁) ≈ 1 gives −δ₁/b + r_s/b² = 0, so δ₁ = r_s/b; by symmetry δ₂ = r_s/b. The total deflection angle is therefore

Δθ = δ₁ + δ₂ = 2 r_s / b = 4 G M / (b c²),

exactly twice the Newtonian or pure-time-dilation value 2 G M / (b c²).
:::

::: example ch28-eddington-cassini Eddington's solar limb deflection and Cassini's Shapiro echo
1. *Solar limb grazing ray (1919 eclipse):* Take G M_⊙ = 1.3271244 × 10²⁰ m³/s² (r_s = 2 G M_⊙ / c² = 2953.25 m) and solar radius b = R_⊙ = 6.9570 × 10⁸ m. Then
Δθ = 2 r_s / R_⊙ = (2 × 2953.25) / (6.9570 × 10⁸) rad = 8.4900 × 10⁻⁶ rad = 1.7512 arcseconds,
twice the Newtonian 0.8756″.
2. *Round-trip Shapiro delay at solar conjunction:* With Earth at r_E = 1.00 AU = 1.496 × 10¹¹ m, Cassini at r_P = 8.43 AU = 1.261 × 10¹² m, and impact parameter b = 1.6 R_⊙ = 1.113 × 10⁹ m, we have 4 r_E r_P / b² = 6.09 × 10⁵ and ln(6.09 × 10⁵) = 13.32. With γ = 1 and 2 G M_⊙ / c³ = 9.851 μs, {{num:eq:shapiro-delay}} yields
Δt = 2 × (9.851 μs) × 13.32 = 262.4 μs,
a quarter-millisecond lag that alters the spacecraft's apparent round-trip range by nearly 40 km as the radio beam grazes the Sun.
:::

## The field that does not change {#sec:next-waves}

Every effect of this chapter, the deflection, the delay, the lens, belongs to a field that holds still: the Sun's mass sits at the centre of a static metric, and the ray samples it as it passes. The three measure the same γ in different ways, and they agree on it, from a tenth of the effect in 1919 to two parts in a hundred thousand in 2002. None of them asks how the field learns that its source has moved. A body that orbits another moves its share of the metric, and if the field is a geometry with a speed of light in it, the change should travel outward at that speed, where Newton's force is felt everywhere at once. A pair of stars orbiting each other would send out ripples of the metric and lose energy to them, and the next chapter measures that loss.

## Problems

::: problem shapiro-delay derivation
Derive {{num:eq:shapiro-delay}} from the coordinate speed c(1 + (1 + γ)Φ/c²): integrate the excess time along a straight line at the impact parameter b from −x_E to x_P, and show that the logarithm tends to ln(4 r_E r_P/b²) when b is small against r_E and r_P. What is the order of the error?
::: shows
∫ dx/√(x² + b²) = asinh(x/b), so the excess is (1 + γ)(GM/c³)[asinh(x_P/b) + asinh(x_E/b)]; asinh y = ln(2y) + O(y⁻²), and x ≈ r for b ≪ r, so the one-way excess is (1 + γ)(GM/c³) ln(4 r_E r_P/b²) with an error of order b²/r², and the round trip doubles it.
:::

::: problem cassini-shift estimate
Differentiate {{num:eq:shapiro-delay}} to obtain {{num:eq:cassini-shift}}, and estimate the fractional frequency shift at b = 1.6 R_sun when b changes at 30 km/s. Why does the constant that depends on the choice of coordinates not enter?
::: shows
dΔt/dt = −(1 + γ)(2GM/c³)(2/b) db/dt with r_E and r_P held; with γ = 1 the shift is 8GM ḃ/(c³ b) = {{eval:f"{ch27.doppler_estimate():.1e}"}}. A constant has no time derivative.
:::

::: problem einstein-radius computational
Compute the Einstein radius of a star of one solar mass at 1 kpc lensing a source at 2 kpc, and show that D_l θ_E in astronomical units is numerically θ_E in milliarcseconds times D_l in kiloparsecs.
::: shows
θ_E = √(4GM D_ls/(c² D_l D_s)) = {{eval:number(ch27.lens_example()["theta_e"], 4)}} mas. One astronomical unit at one parsec subtends one second of arc, by the parsec's definition, so 1 AU at 1 kpc subtends 1 mas.
:::

::: problem lens-magnification derivation
From {{num:eq:lens-images}}, show that the magnification of an image, θ dθ/(β dβ), is A ± ½ with A = (u² + 2)/(2u√(u² + 4)), and that the total magnification tends to 1 as u grows and to 1/u as u falls to zero.
::: shows
θ_± = θ_E(u ± √(u² + 4))/2 gives θ dθ/(β dβ) = ½ ± (u² + 2)/(2u√(u² + 4)) after simplification; the sum of the magnitudes is 2A, which is 1 + 2/u⁴ + … for large u and 1/u + … for small u.
:::

::: problem vlbi-subsets conceptual
Lambert and Le Poncin-Lafitte's subsets give γ from 0.99940 ± 0.00022 to 1.00031 ± 0.00035. Why is their difference no test of the formal errors, and what would be?
::: shows
The subsets share sessions and sources, so their estimates are correlated and the difference of two is not the difference of independent measures; a test needs disjoint data (separate years and sources) or a model of the correlation. The authors' check is of the other kind: they ask what error a source's position, known to 0.27 mas from the fit's 25 ps, puts on γ, and find about 1.5 × 10⁻⁴, the size of the formal errors.
:::

## Further reading

- S. B. Lambert and C. Le Poncin-Lafitte, "Determining the relativistic parameter γ using very long baseline interferometry", *Astronomy & Astrophysics* 499 (2009), 331–335: thirty years of geodetic VLBI and the limit set by the sources' structure.
- B. Bertotti, L. Iess and P. Tortora, "A test of general relativity using radio links with the Cassini spacecraft", *Nature* 425 (2003), 374–376: the conjunction of 2002 and γ − 1 to 2 × 10⁻⁵.
- I. I. Shapiro, "Fourth Test of General Relativity", *Physical Review Letters* 13 (1964), 789–791: the proposal of the delay.
- F. W. Dyson, A. S. Eddington and C. Davidson, "A Determination of the Deflection of Light by the Sun's Gravitational Field" (1920): the plates of 1919, with their reductions in full.
