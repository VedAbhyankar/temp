### The question

From 1600 Kepler worked on Tycho Brahe's observations of Mars, the planet whose orbit departs furthest from a circle among those he could study. Ptolemy's device for an uneven planet was the equant: the planet rides a circle whose centre sits off the Earth (for Kepler, off the Sun), and moves uniformly in angle about a third point, the equant, as far beyond the centre again. Kepler tried it, fitted it to Tycho's oppositions, and found it wanting by 8 arcminutes. Then he found the ellipse. How do the two shapes differ, where can Tycho's data tell them apart, and what does Newton's gravitation run from Tycho's day give?

### The calculator's answer

Kepler's table closes chapter 15 of the Astronomia nova (1609, p. 90): twelve oppositions of Mars, 1580 to 1604, each the planet's place seen from the Sun at the moment the Earth passed between, dated "Stylo veteri", the Julian calendar, in hours after noon at Uraniborg, and placed in signs and degrees of the zodiac from the equinox of its date. Opposition I: 18 November 1580, 1 h 31 min, 6° 28′ 35″ of Gemini, 66.4764° from the equinox.

The ellipse's place comes from JPL's mean elements of Mars (Table 2a, valid 3000 BC to 3000 AD): the mean anomaly M grows at 19 140.299° a century, Kepler's equation M = E − e sin E gives the eccentric anomaly E, and the true anomaly ν follows from tan(ν/2) = √((1 + e)/(1 − e)) tan(E/2). The place in JPL's frame of J2000 is carried to the equinox of each date by the general precession, 5028.83″ a century; JPL states its longitudes good to 100″ over these centuries, and the precession's second-order term and the ecliptic's motion add under 20″, so each model place carries a range of 2′, an estimate.

Tycho's twelve places scatter about the ellipse by 3.24′ root mean square, from −6.00′ (1593) to +4.75′ (1602). Kepler printed no uncertainty, so 3.24′ is the σ of each place here; it measures Tycho's errors, Kepler's reductions and the mean elements' own together, and it cannot test the ellipse it was found about (A0.40).

The two circles use the ellipse's own e, perihelion and mean motion:

- Ptolemy's equant, the eccentricity bisected. The circle of radius a is centred a e from the Sun toward aphelion, and the equant 2 a e from the Sun. Seen from the equant the planet is at angle M from perihelion; along that line it lies ρ = a (e cos M + √(1 − e² sin² M)) out, and from the Sun at the angle whose tangent is ρ sin M / (ρ cos M − 2 a e).
- The eccentric circle, Hipparchus's, uniform about its own centre with no equant: seen from the Sun at the angle whose tangent is sin M / (cos M − e).

To first order in e both the ellipse and the equant give ν = M + 2e sin M. The equant was a good device: it errs only at second order, e² ≈ 0.0087 rad, 30′, times a factor below one. The eccentric circle errs at first order: e sin M, up to 5.3°.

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

Newton's law run from Tycho's day keeps Kepler's ellipse to 0.2′ over a Martian year. The equant lies off it by 6′ at the octants near aphelion and 9′ at the octants near perihelion, at M = 45° and 315°; the greatest separation over a turn is 8.96′, at M = 44.8°. At the oppositions it lies within 1.5′. The system's energy, −1.86801 × 10³² J, is kept within its range.

### What it shows

At the oppositions the equant cannot be told from the ellipse. Its places lie 0.14 to 2.8 of Tycho's σ from the twelve (0.0 to 2.2 at the nearest edge of their 2′ ranges), and the evidence table reads agrees for each. Kepler found the same with the circle he fitted to the oppositions in chapter 16, the "vicarious hypothesis". The eccentric circle misses them by 12 to 97 σ, disagrees: without an equant no circle will do.

Off the oppositions, at the octants, the equant misses by 8′ and more, and Tycho's observations there, which Kepler reduced through the Earth's own orbit, settled it. Kepler wrote in chapter 19 that Ptolemy claimed no better than 10′, a sixth of a degree, so for him the bisected equant was good enough; "Nam si contemnenda censuissem 8 minuta longitudinis, jam satis correxissem (bisecta scilicet eccentricitate) hypothesin cap. xvi inventam. Nunc quia contemni non potuerunt, sola igitur haec octo minuta viam praeiverunt ad totam Astronomiam reformandam" (pp. 113-114): had he thought 8 minutes negligible, the bisected hypothesis would have served; since they could not be neglected, those 8 minutes alone led the way to reforming all of astronomy.

The 8′ is 2.5 times the 3.24′ scatter of the oppositions about the ellipse, the measure of the whole chain of observation and reduction: a single place could not decide between the shapes, and the octants, where the difference is largest, could. Taken together the twelve lean against the equant. Its residuals give χ² = Σ (r / σ)² = 30.1 for 12 places (the ellipse's is 12, by the way σ was found), a sum a correct model would exceed about three times in a thousand.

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

J. Kepler, Astronomia nova (Heidelberg, 1609), chapter 15, p. 90 (the table, read from the page image of the Internet Archive's scan, leaf n131), chapters 16 and 19, pp. 113-114; E. M. Standish and J. G. Williams, Approximate Positions of the Planets (JPL), Table 2a, and Astrodynamic Parameters (the precession); C. Ptolemy, Almagest, Book IX; MIT 8.01 Fall 1999 (Lewin), Lecture 14; simulation/datasets/tycho.py.
