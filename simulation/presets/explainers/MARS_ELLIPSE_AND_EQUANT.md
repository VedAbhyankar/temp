### The question

From 1600 Kepler worked on Tycho Brahe's observations of Mars, the planet whose orbit departs furthest from a circle among those he could study. Ptolemy's device for an uneven planet was the equant: the planet rides a circle whose centre sits off the Earth (for Kepler, off the Sun), and moves uniformly in angle about a third point, the equant, as far beyond the centre again. Kepler fitted a circle with an equant to Tycho's oppositions, found it wanting by 8 arcminutes, and then found the ellipse. How do the two shapes differ, what did Kepler's own numbers show, and what do Tycho's twelve places say when they are set beside today's orbit of Mars?

### The calculator's answer

**Tycho's places.** Kepler's table closes chapter 15 of the Astronomia nova (1609, p. 90): twelve oppositions of Mars, 1580 to 1604, each the planet's place seen from the Sun at the moment the Earth passed between, dated "Stylo veteri", the Julian calendar, in hours after noon at Uraniborg, and placed in signs and degrees of the zodiac from the equinox of its date. Opposition I: 18 November 1580, 1 h 31 min, 6° 28′ 35″ of Gemini, 66.4764° from the equinox. Kepler found each moment against the apparent Sun of Tycho's solar theory, and carried Tycho's observations of nearby nights to it.

**Kepler's record.** In chapter 16 Kepler fitted a circle with an equant to four of the twelve (1587, 1591, 1593 and 1595), leaving free the ratio in which the circle's centre divides the line from the Sun to the equant. He found the whole eccentricity of the equant 18 564 parts of the radius's 100 000, the centre 7 232 parts from the equant and so 11 332 from the Sun: his "vicarious hypothesis". Chapter 18 computes it at all twelve (1609, pp. 108-109; W. H. Donahue's translation, pp. 277-278). Its places less the table's, the signs worked from the printed places:

| | I | II | III | IV | V | VI | VII | VIII | IX | X | XI | XII |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Vicarious hypothesis less observed | +0′ 9″ | +1′ 34″ | +1′ 36″ | +0′ 16″ | +2′ 12″ | +0′ 51″ | +0′ 42″ | +0′ 14″ | +0′ 3″ | +0′ 18″ | −1′ 47″ | −0′ 27″ |

The root mean square is 1.11′. For opposition V the table of chapter 18 reads "should be" 4° 24′ of Scorpio, where chapter 15 prints 4° 23′; against chapter 15 the difference is 3′ 12″. Kepler wrote that the hypothesis held the other observations "within two minutes", and that the observations themselves are uncertain by at least two minutes, from Mars's own diameter, refraction and parallax (chapter 18).

In latitude the same circle failed. Chapter 19 takes the latitudes at the oppositions of 1585 and 1593 and finds the eccentricity of the circle's centre between 8000 and 9943 parts: about half of 18 564, as Ptolemy's bisection gives. Kepler then bisected it, 9282 and 9282, kept the equant, the aphelion and the mean motion, and computed the oppositions again (1609, p. 113). For 1593 the bisected circle gives 12° 13′ 37″ of Pisces, 2′ 23″ short of the observed 12° 16′. For 1582, "at 17° Cancer", about 45° from aphelion, it gives 17° 4¾′, which "differs from ours by 7⅔′ ... but by about 9′ from the observation", the observed place being 16° 55′ 30″. Chapter 20 adds observations away from opposition, which convict the vicarious hypothesis in longitude near the apsides. The circle with an equant could hold the longitudes at opposition or the latitudes and distances; it could not hold both.

**The three shapes today.** The ellipse's place comes from JPL's mean elements of Mars (Table 2a, valid 3000 BC to 3000 AD): the mean anomaly M grows at 19 140.299° a century, Kepler's equation M = E − e sin E gives the eccentric anomaly E, and the true anomaly ν follows from tan(ν/2) = √((1 + e)/(1 − e)) tan(E/2). The place in JPL's frame of J2000 is carried to the equinox of each date by the general precession, 5028.83″ a century; JPL states its longitudes good to 100″ over these centuries, and the precession's second-order term and the ecliptic's motion add under 20″, so each model place carries a range of 2′, an estimate. No element is fitted to Tycho.

The two circles use the ellipse's own e, perihelion and mean motion:

- Ptolemy's equant, the eccentricity bisected. The circle of radius a is centred a e from the Sun toward aphelion, and the equant 2 a e from the Sun. Seen from the equant the planet is at angle M from perihelion; along that line it lies ρ = a (e cos M + √(1 − e² sin² M)) out, and from the Sun at the angle whose tangent is ρ sin M / (ρ cos M − 2 a e).
- The eccentric circle, Hipparchus's, uniform about its own centre with no equant: seen from the Sun at the angle whose tangent is sin M / (cos M − e).

Expanded in e, the ellipse gives ν = M + 2e sin M + (5/4) e² sin 2M. From the equant the Sun lies 2ae off the planet's line, so ν − M = arctan(2ae sin M / (ρ − 2ae cos M)); with ρ = a (1 + e cos M) to first order, this is 2e sin M + e² sin 2M to second order. The two agree to first order and part at the second:

ν_equant − ν_ellipse = −(e²/4) sin 2M,

with e²/4 = 0.00218 rad, 7.5′, largest at the octants, M = 45°, 135°, 225° and 315°, and zero at the apsides and at M = 90° and 270°. The eccentric circle errs at first order: e sin M, up to 5.3°.

**Where the oppositions fall.** Tycho's twelve sample the orbit at twelve mean anomalies, and the equant lies off the ellipse there by 1.54′ (I, M = 87.6°) to 8.55′ (VI, 1591, M = 307.3°): −1.54′, +6.20′, +1.76′, −5.66′, −2.59′, +8.55′, −3.49′, −6.17′, +4.60′, +4.64′, −3.36′ and −5.54′. Kepler's bisected circle stood off his vicarious one by +7⅔′ at II and by −3′ at VII; today's elements give +6.20′ and −3.49′ at the same two.

**Tycho's places about the ellipse.** Tycho's twelve places less the ellipse's are −2.16′, +1.59′, +2.21′, +2.34′, +0.53′, +1.36′, −6.00′ (VII, 1593), −4.49′, +1.30′, +3.66′, +4.75′ (XI, 1602) and +3.52′: root mean square 3.24′, mean +0.72′. They follow a pattern. A least-squares sine through them, −0.4′ − 1.6′ sin M − 4.0′ cos M (a fit worked beside this page), leaves 1.4′. A pattern of this kind is a systematic error, and it is judged by its pattern (DATA.md, rule 3). Its candidates:

- **The epoch.** A wrong mean longitude or equinox moves every place alike, and a wrong mean motion makes the residuals grow with the year. A straight line in time through the twelve leaves 3.0′: the epoch is ruled out.
- **Refraction.** At the meridian refraction lifts Mars along the vertical, and only its share along the ecliptic moves the longitude: at Uraniborg, latitude 55.9°, that share stays under 0.9′ at every one of the twelve, though opposition VI stood 10.6° above the horizon and was lifted 5′. It is too small.
- **The Sun.** Each moment of opposition was found against Tycho's apparent Sun. If that Sun is off by d, the moment is off, and the place read then is off by d R / r, R the Earth's distance from the Sun and r Mars's: from 0.59 to 0.73 of d over the twelve. Tycho's solar theory was an eccentric circle, the Sun uniform about its centre, its eccentricity 3584 parts of 100 000 (Astronomia nova, chapter 5; in chapter 23 Kepler finds the centre of the Earth's orbit 1837 parts from its equant, near half of 3584, and halves it). Its greatest equation is arcsin 0.03584 = 2° 3.2′. The Earth's ellipse of 1590 (JPL, e = 0.01688) gives 2e = 1° 56.1′, so Tycho's Sun runs up to 7.1′ ahead or behind, as a sine of the Sun's anomaly.

`simulation/datasets/tycho.py` works the third (`solar_error`), with Tycho's eccentricity on today's mean Sun and apsides, an estimate with no parameter fitted: −2.72′, +1.03′, +3.56′, +4.45′, +3.58′, +0.62′, −4.32′, −4.15′, −0.34′, +2.77′, +4.32′ and +4.17′. Taken out of Tycho's places it leaves +0.56′, +0.56′, −1.35′, −2.11′, −3.05′, +0.75′, −1.67′, −0.33′, +1.65′, +0.89′, +0.42′ and −0.65′: root mean square 1.41′, close to Kepler's "at least two minutes". The sine in the residuals is Tycho's solar theory, carried into every place.

**The test.** Kepler printed no uncertainty, so σ comes from the twelve places themselves. A σ found as their scatter about the ellipse cannot test the ellipse, and a χ² of the equant against it treats σ as known when twelve numbers estimated it. Two tests allow for that (`shape_test` in tycho.py):

- **The ratio of the two sums of squares**, F = Σ r_equant² / Σ r_ellipse² = (5.13′ / 3.24′)² = 2.51, read against Snedecor's F with 12 and 12 degrees of freedom: a correct ellipse gives a larger ratio with probability 0.062. The two sums share the same twelve observational errors, so they are dependent where the F distribution assumes them independent, and the 0.062 is a rough guide. Alone it cannot reject the equant.
- **The share of the equant.** Writing each residual as r = λ d + noise, d the equant's place less the ellipse's, λ = 0 is the ellipse and λ = 1 the equant. Least squares gives λ = 0.17 ± 0.19, with σ = 3.26′ from the 11 degrees of freedom left. The ellipse lies 0.90 standard errors away (Student's t with 11 degrees of freedom, p = 0.39), the equant 4.32 (p = 0.0012): in tension, by the 3σ and 5σ thresholds of DATA.md. This test uses the shape of the difference across the twelve; the F ratio uses only its size.

With Tycho's solar error taken out, the same tests give F = 9.17 (p = 0.00027) and λ = 0.17 ± 0.07, σ = 1.20′: the ellipse at 2.36 standard errors (p = 0.038), agrees; the equant at 11.9 (p = 1.3 × 10⁻⁷), disagrees.

Each test decides between two shapes given today's elements of Mars, and assumes the twelve errors independent and alike once the solar term is out. Neither can test the elements, nor say whether Tycho's places favour some third shape. Kepler's problem was harder: he had to find the elements from the same observations, and so his argument ran through latitudes, distances and places away from opposition.

### In the scene

The Sun and Mars, gravitation between them, velocity Verlet every 12 hours, from Mars's place at Tycho's opposition I, for one Martian year, 687 days. Mars starts on the ellipse of JPL's elements at that moment, set in the plane of the ecliptic (its tilt of 1.85° is left out; it moves a longitude by under 1′), at 229.006 million km, true anomaly 98.19°, mean anomaly 87.55°.

### Look

The table gives Mars's angle from perihelion in the run, beside the ellipse of Kepler's equation and Ptolemy's equant at the same mean anomaly:

| t | M | Run minus Kepler | Run minus equant | Range of the run's angle |
|---|---|---|---|---|
| 0 | 87.55° | 0 | +1.54′ | 0 |
| 91 days | 135.24° | +0.01′ | −6.25′ | 0.08′ |
| 262.5 days | 225.11° | −0.02′ | +6.24′ | 0.79′ |
| 434.5 days | 315.24° | −0.11′ | −8.98′ | 2.5′ |
| 606 days | 45.11° | −0.17′ | +8.70′ | 3.4′ |
| 687 days | 87.56° | −0.16′ | +1.38′ | 3.1′ |

Newton's law run from Tycho's day keeps Kepler's ellipse to 0.2′ over a Martian year. The equant lies off it by 6′ at the octants near aphelion and 9′ at the octants near perihelion, at M = 45° and 315°; the greatest separation over a turn is 8.96′, at M = 44.8°. Tycho's oppositions sampled that difference at twelve points, 1.54′ to 8.55′ off. The system's energy, −1.86801 × 10³² J, is kept within its range.

### What it shows

Taken one at a time, Tycho's places cannot tell the two shapes apart. With σ = 3.24′, each equant place lies 0.14 to 2.8 σ from Tycho's (0.0 to 2.2 at the nearest edge of the 2′ ranges), and the evidence table reads agrees for each. The eccentric circle misses them by 12 to 97 σ, disagrees: without an equant no circle will do.

Taken together, they can. The equant's departure from the ellipse has a known pattern, −(e²/4) sin 2M, and Tycho's twelve do not follow it: the share of the equant in them is 0.17 ± 0.19, and once Tycho's own Sun is taken out of them, 0.17 ± 0.07, the equant 11.9 standard errors away. Kepler reached the same verdict by another road. His bisected circle missed opposition II by 9′, and he wrote in chapter 19 that Ptolemy claimed no better than 10′, a sixth of a degree, so for Ptolemy the bisected equant was good enough; "Nam si contemnenda censuissem 8 minuta longitudinis, jam satis correxissem (bisecta scilicet eccentricitate) hypothesin cap. xvi inventam. Nunc quia contemni non potuerunt, sola igitur haec octo minuta viam praeiverunt ad totam Astronomiam reformandam" (pp. 113-114): had he thought 8 minutes negligible, the bisected hypothesis would have served; since they could not be neglected, those 8 minutes alone led the way to reforming all of astronomy.

The simulation adds the dynamics. The ellipse in every comparison is the orbit Newton's law gives: the run, started from Mars's place at opposition I, stays on Kepler's ellipse to 0.17′ after 687 days. The equant's error is second order in e, so Mars, with the largest e Kepler could study, is the planet where it reached Tycho's precision.

### Try

Bend A5.3 to 3: Mars no longer closes its orbit, and no conic, circle or equant fits it. Halve the step to 6 hours and watch the run's lag behind Kepler's ellipse, 0.17′ at 606 days, fall by four.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("43200", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
scene.add_body(
    "Sun",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("0.00713707", METRE_PER_SECOND), decimal("-0.00302236", METRE_PER_SECOND)),
    mass=decimal("1.988410e30", KILOGRAM),
    radius=decimal("695700000", METRE),
)
scene.add_body(
    "Mars",
    x=Vector2(decimal("6.9331851e10", METRE), decimal("2.1825878e11", METRE)),
    v=Vector2(decimal("-22115.66", METRE_PER_SECOND), decimal("9365.412", METRE_PER_SECOND)),
    mass=decimal("6.416910e23", KILOGRAM),
)
scene.stop_at_time(decimal("59356800", SECOND))
```

### Sources

J. Kepler, Astronomia nova (Heidelberg, 1609), chapter 15, p. 90 (the table, read from the page image of the Internet Archive's scan, leaf n131), chapter 5 (Tycho's solar eccentricity, 3584), chapter 16 (the vicarious hypothesis), chapter 18, pp. 108-109 (its twelve places), chapter 19, pp. 113-114 (the bisection and the 8 minutes), chapters 20 and 23; J. Kepler, New Astronomy, translated by W. H. Donahue (Cambridge University Press, 1992), pp. 147, 247-248 and 277-286, read from the Internet Archive's scan; E. M. Standish and J. G. Williams, Approximate Positions of the Planets (JPL), Table 2a, and Astrodynamic Parameters (the precession); C. Ptolemy, Almagest, Book IX; MIT 8.01 Fall 1999 (Lewin), Lecture 14; simulation/datasets/tycho.py.
