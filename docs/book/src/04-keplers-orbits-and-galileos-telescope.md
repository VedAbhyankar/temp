# Kepler's orbits and Galileo's telescope

Johannes Kepler came to Prague in February 1600 to work for Tycho, and was given Mars. Tycho died in October 1601, and Kepler, appointed Imperial Mathematician in his place, kept the observations. He wagered that he would have its orbit in eight days. It took him five years. He published it in 1609 as *Astronomia nova*, the "new astronomy", and it is unlike any astronomy book before it: Kepler tells the reader every hypothesis he tried, how he computed it, and how it failed, before he reaches the one that did not.[@kepler1609astronomia]

## Astronomia nova {#sec:nova}

### The vicarious hypothesis

Kepler began within the old frame. He took a circle with an equant, as Ptolemy had, but with two changes: he referred the motion to the true Sun instead of the mean Sun, and he did not assume Ptolemy's bisection. The centre of the circle could lie anywhere on the line from the Sun to the equant. That leaves four numbers to find:

- the direction of the aphelion, the point of the orbit farthest from the Sun;
- the distance from the Sun to the equant;
- where the circle's centre divides that distance;
- the planet's mean longitude at one moment.

Four of Tycho's oppositions give four conditions. The equations they lead to cannot be solved directly, so Kepler guessed the numbers, computed the four longitudes, compared, adjusted, and computed again. "If you are wearied by this tedious procedure," he wrote, "take pity on me, who carried it out at least seventy times."[@donahue1992newastronomy, chap. 16] The result, in parts of which the circle's radius has 100 000, put the equant 18 564 parts from the Sun and the circle's centre 11 332 parts from the Sun, 7 232 from the equant. Kepler called it the *vicarious hypothesis*, the stand-in, because he already suspected it was not the truth.

He then computed all twelve oppositions with it.[@kepler1609astronomia, chap. 18, 108–109] {{ref:fig:vicarious}} shows each computed longitude less Tycho's. The root-mean-square difference is 1.11′, and every one but the fifth lies within 2′. The fifth misses by 2′ 12″. Kepler judged that the observations themselves were uncertain by about 2′, from refraction, from Mars's own disc and from its parallax: the hypothesis held the longitudes at opposition as well as Tycho had measured them.

::: figure vicarious
{{svg:ch04.vicarious_residuals}}
Kepler's vicarious hypothesis less Tycho's twelve oppositions of Mars, in minutes of arc, from Kepler's chapter 18. The band is ±2′, the uncertainty Kepler allowed the observations. The root-mean-square difference is 1.11′.
:::

### Eight minutes

The circle's centre set 11 332 parts from the Sun fixes the planet's distance from the Sun at every point of the orbit, and the distances can be tested separately. Mars's orbit is tilted by about 1.85° to the ecliptic, so the planet's latitude, its angle north or south of the ecliptic seen from the Earth, depends on how far it is from the Earth. Kepler used the latitudes at the oppositions of 1585 and 1593, when Mars was near its greatest distance north and south of the ecliptic, and found the eccentricity of the circle's centre between 8000 and 9943 parts: about half of 18 564, not 11 332.[@kepler1609astronomia, chap. 19] The latitudes demanded Ptolemy's bisection.

So Kepler bisected the eccentricity, 9282 parts to the centre and 9282 more to the equant, kept the aphelion and the mean motion, and computed the oppositions again.[@kepler1609astronomia, chap. 19, 113] For 1593 the bisected circle gives 12° 13′ 37″ of Pisces, 2′ 23″ short of the observed 12° 16′. For 1582, near 17° of Cancer, about 45° from the aphelion, it gives 17° 4¾′, where Tycho's place is 16° 55′ 30″: a difference of 9′. The bisected circle held the distances and lost the longitudes by up to 8′ or 9′ at the points halfway between the apsides.

Kepler drew the conclusion:

> Nam si contemnenda censuissem 8 minuta longitudinis, jam satis correxissem (bisecta scilicet eccentricitate) hypothesin cap. xvi inventam. Nunc quia contemni non potuerunt, sola igitur haec octo minuta viam praeiverunt ad totam Astronomiam reformandam.[@kepler1609astronomia, chap. 19, 113–114]

If he had thought that 8 minutes of longitude could be neglected, the bisected hypothesis would have served; since they could not be neglected, those 8 minutes alone led the way to the reform of all astronomy. Ptolemy had claimed no better than 10′, and for him the bisected equant was good enough. Against Tycho's 1′ to 2′ it failed four times over and more.

The size of the failure can be computed exactly today, with the ellipse that Kepler found at the end of the search. Take the equant model with the eccentricity bisected and the ellipse with the same eccentricity, aphelion and period, and compare the directions in which the Sun sees the planet ({{ref:fig:equant-gap}}). Expanded in powers of the eccentricity $e$, the two directions agree in the first power and differ in the second: the equant's direction less the ellipse's is $−(e²/4) sin 2M$, $M$ being the mean anomaly, the angle the planet would have turned through from perihelion if it moved uniformly. For Mars, $e = 0.0934$, so $e²/4$ = 0.00218 radian, 7.5′. The higher powers raise the largest difference to 8.95′, at $M = 45°$.

::: figure equant-gap
{{svg:ch04.equant_minus_ellipse}}
The direction of Mars from the Sun in Ptolemy's equant model, the eccentricity bisected, less its direction on the ellipse, over one turn, with today's eccentricity 0.0934. The difference vanishes at the apsides and at 90° and 270°, and reaches 8.95′ halfway between. The dots are Tycho's twelve oppositions; at II, of December 1582, the difference is 6.2′. The band is ±2′.
:::

The difference is second order in the eccentricity. For Jupiter ($e$ = 0.048) the same comparison gives at most 2.4′, for Saturn (0.054) 3.0′, for the Earth (0.017) 0.3′: within Tycho's precision for all of them. Mars, with the largest eccentricity of the planets Tycho could observe well, was the one planet in which the equant's failure showed. Kepler was given it by chance.

Taken one at a time, Tycho's twelve oppositions cannot tell the equant from the ellipse: the gap at each is at most 8.6′, and the scatter of the places is 3.2′. Taken together, they can, because the gap has a known pattern across the orbit and the scatter does not follow it. With Tycho's solar error taken out of each place, the residuals about the ellipse scatter by 1.4′, and the share of the equant's pattern in them is 0.17 ± 0.07, where 0 is the ellipse and 1 the equant. The ellipse lies 2.4 standard errors from that share and agrees; the equant lies 11.9 standard errors away and disagrees.

::: sim
In [Kepler's Mars: the ellipse against the equant](preset:MARS_ELLIPSE_AND_EQUANT) the ellipse is not drawn from a formula. The world holds the Sun and Mars and Newton's law of gravitation, started from Mars's place at Tycho's opposition I, and the orbit is what the run computes. After one Martian year, 687 days, the run's Mars lies 0.17′ from the place Kepler's equation gives; the equant model lies off the run by 6.2′ and 8.7′ at the octants, as {{ref:fig:equant-gap}} shows. The test of the share of the equant is `shape_test` in `simulation/datasets/tycho.py`; the solar error is `solar_error`.
:::

### The Earth's orbit and the distance law

Before he could find the shape of Mars's orbit, Kepler had to know the Earth's, for every observation of Mars was made from the moving Earth. He found it by turning the problem round. Mars returns to the same point of its orbit every 687 days, its sidereal period. On dates 687 days apart, Mars stands at one point and the Earth at different points of its own orbit. The triangle of the Sun, the Earth and Mars on each date has two angles known from observation: the angle at the Earth between the Sun and Mars, and the angle at the Sun between the Earth's direction (from the solar theory) and Mars's (from the oppositions). The triangle is fixed up to scale, and the Earth's distance from the Sun comes out in units of the Sun–Mars distance. Several such triangles traced the Earth's orbit, and showed that it too has an equant with the eccentricity bisected, as Ptolemy had denied the Sun: its centre lies about 1800 parts from the Sun, its equant about 3600.[@donahue1992newastronomy, chaps. 22–24]

The equant with a bisected eccentricity has a property that Kepler made into a law. Put the Sun at S, the circle's centre at distance $e$ from it toward the aphelion and the equant at $2e$, the circle's radius being 1. The planet's angle about the equant grows uniformly, at the rate ω. At the aphelion, the planet is $1 + e$ from the Sun and $1 + e − 2e = 1 − e$ from the equant, so its speed along the orbit is $ω(1 − e)$. At the perihelion it is $1 − e$ from the Sun and $1 + e$ from the equant, and its speed is $ω(1 + e)$. The product of the speed and the distance from the Sun is the same at both:

ω(1 − e)(1 + e) = ω(1 + e)(1 − e).

At the apsides the speed is inversely proportional to the distance from the Sun. Kepler supposed that this held everywhere: a planet moves the more slowly the farther it is from the Sun, because a power going out from the Sun, which moves it, weakens with distance. The physics was wrong: a planet needs no push along its path to keep moving. The rule it suggested was a rule about the time, and it outlived the physics. If the speed is as $1/r$, the time to cross a small arc is as $r$, and the time to cross a large arc is as the sum of the distances from the Sun to all the points of the arc. Adding up infinitely many distances was beyond him, so in chapter 40 he replaced the sum of the distances by the area they sweep out: the time to cross an arc is as the area between the arc and the two lines drawn from its ends to the Sun.[@donahue1992newastronomy, chap. 40]

He knew the replacement was not exact on a circle, and said so. It turned out to be exact on the orbit he had not yet found. In modern form, the line from the Sun to the planet sweeps out equal areas in equal times,

dA/dt = constant.  {#eq:area}

### The ellipse

With the area law, Kepler went back to the distances. He computed Mars's distance from the Sun at many points, and found that the orbit falls inside the circle on its long axis: at the two ends it touches the circle, and halfway between them it lies inside by a narrow crescent, the *lunula*. For a while he tried an oval, which made the crescent twice as broad as the observations allowed: the orbit lay midway between his oval and the circle, and its breadth at the mean distances was about 429 parts of 100 000.

The number that gave the answer was an angle he had computed many times. At the mean distances, a quarter of the way round from the aphelion, the circle's centre C, the Sun S and the planet P form a right triangle ({{ref:fig:lunula}}). Its angle at P, the greatest *optical equation*, the largest angle between the directions of the planet from the centre and from the Sun, was 5° 18′. Kepler tells in chapter 56 how, while he was turning the problem over, he came perhaps by chance on the secant of 5° 18′, saw that it was 100 429, and woke as if from sleep to a new light.[@donahue1992newastronomy, chap. 56]

The secant of an angle, in the tables of his day, is the hypotenuse of a right triangle whose side next to the angle is 100 000. So in the triangle CSP, if CP is 100 000, then SP is 100 429; and the crescent's breadth was 429. The planet's distance from the centre at the mean distances is shorter than its distance from the Sun by exactly the factor sec 5° 18′ = 1.00429.

::: figure lunula
{{svg:ch04.lunula}}
The circle on the long axis of Mars's orbit (dashed) and the orbit inside it (solid), a quarter of the way round from the perihelion, drawn with Kepler's greatest optical equation, 5° 18′. CS is the eccentricity, $ae$; the angle at P is the one whose sine is $e$. At the right the gap between the circle and the orbit above C is magnified a hundred times: it is 0.00429 of CP, and sec 5° 18′ = 1.00429.
:::

The rest of the search took him through chapter 59. He found that the distances obey, all round the orbit, the rule $r = a(1 − e cos E)$, where $E$ is the angle at the centre C to the point Q of the circle above the planet. The curve on which every point has this distance from the Sun is the ellipse with the Sun at a focus. Apollonius of Perga had treated the ellipse at length eighteen centuries before, as a section of a cone, and Archimedes had shown that its ordinates are those of the circle on its long axis, shortened in one ratio. Kepler's proof rests on that property.

::: proof On the ellipse with the Sun at a focus, the distance from the Sun is a(1 − e cos E)
Let the circle have centre C and radius $a$, and take the ellipse whose ordinates are those of the circle shortened in the ratio $b : a$, with $b² = a²(1 − e²)$. Put S on the long axis at distance $ae$ from C, toward the perihelion A. A point Q of the circle at the angle $E$ from CA has its foot H on the axis at the distance $a cos E$ from C, and its height is $HQ = a sin E$. The point P of the ellipse above H has $HP = b sin E$.

1. $SH = a cos E − ae = a(cos E − e)$.
2. By Pythagoras, $SP² = SH² + HP² = a²(cos E − e)² + a²(1 − e²) sin²E$.
3. Expand, and replace $sin²E$ by $1 − cos²E$: the terms in $cos²E$ and $e²$ cancel in pairs, and $SP² = a²(1 − 2e cos E + e² cos²E) = a²(1 − e cos E)²$.
4. So $SP = a(1 − e cos E)$, since $e < 1$.

At $E = 90°$ the distance is $a$, and SP is the hypotenuse of the triangle with legs $CS = ae$ and $CP = b$: its angle at P has sine $e$, and $a/b$ is its secant.
:::

The area law and the ellipse together give the time at which the planet reaches each point. Archimedes' ratio carries areas too: every area of the ellipse is $b/a$ of the area of the circle above it ({{ref:fig:area-sector}}). The area of the circle swept from the Sun between the perihelion A and Q is the sector CAQ less the triangle CSQ, $½a²E − ½(ae)(a sin E)$. The area of the ellipse swept from the Sun to P is $b/a$ of that, $½ab(E − e sin E)$. The whole ellipse, of area $πab$, is swept in one period $T$, so by the area law the time $t$ from perihelion satisfies

2π t / T = E − e sin E.  {#eq:kepler}

The left side is the mean anomaly $M$, the angle a uniformly moving planet would have turned through. Kepler wrote the rule from the aphelion, with a plus sign, and called $e$ sin $E$, expressed in degrees, the physical part of the equation: for Mars its greatest value is 0.0926 radian, 5° 18′. Given $E$, equation {{num:eq:kepler}} gives the time at once. Given the time, finding $E$ is another matter, and Kepler said he could not do it except by trial: "Whoever shows me my error, will be for me the great Apollonius."[@donahue1992newastronomy, chap. 60] {{ref:fig:equal-areas}} shows the orbit of Mars cut into twelve sectors of equal time by this rule.

::: proof Orbital speed from Kepler's first two laws alone
Because the ellipse coordinates x = a(cos E − e), y = b sin E (with b² = a²(1 − e²)) and the distance r = a(1 − e cos E) are parameterized by the eccentric anomaly E, differentiating Kepler's equation 2π t / T = E − e sin E with respect to t yields

(1 − e cos E) dE/dt = 2π / T   ⇒   dE/dt = (2π a / T) / r.

Now differentiate x and y with respect to t and sum their squares to obtain the squared orbital speed v² = (dx/dt)² + (dy/dt)²:

v² = [a² sin²E + a²(1 − e²) cos²E] (dE/dt)² = a² (1 − e² cos²E) (2π / T)² / (1 − e cos E)².

Factor the numerator 1 − e² cos²E = (1 − e cos E)(1 + e cos E) and cancel one factor of (1 − e cos E) with the denominator:

v² = (2π a / T)² (1 + e cos E) / (1 − e cos E).

Finally, note from r/a = 1 − e cos E that 1 + e cos E = 2 − r/a, so

v² = (2π a / T)² (2a/r − 1).

Purely from Kepler's kinematic laws—before any law of gravitation or dynamics is assumed—the planet's speed depends solely on its distance r from the Sun. Evaluating at perihelion r_p = a(1 − e) and aphelion r_a = a(1 + e) gives v_p = (2π a / T) √((1 + e)/(1 − e)) and v_a = (2π a / T) √((1 − e)/(1 + e)), confirming r_p v_p = r_a v_a = 2π a b / T = 2 dA/dt identically.
:::

::: figure area-sector
{{svg:ch04.area_construction}}
Kepler's sector, drawn for $e$ = 0.5 so that the parts can be told apart (Mars's $e$ is 0.093). The ordinate HP of the ellipse is $b/a$ of the ordinate HQ of the circle at every point, so the pink area SAP is $b/a$ of the blue area SAQ, and SAQ is the sector CAQ less the triangle CSQ.
:::

::: figure equal-areas
{{svg:ch04.equal_areas}}
Mars's orbit drawn to scale, $e$ = 0.0934, the Sun at a focus, divided into twelve sectors that the planet crosses in equal times (each 57.2 days), by equation {{num:eq:kepler}}. The dashed circle on the long axis shows how little the orbit departs from a circle; the Sun's distance from the centre, $ae$, shows how much the motion departs from uniform.
:::

Kepler published two laws in 1609: each planet moves on an ellipse with the Sun at one focus, and the line from the Sun to the planet sweeps out equal areas in equal times. He had established them for Mars and the Earth, and asserted them for the rest.

::: sim
[Mercury's ellipse](preset:MERCURY_ELLIPSE) computes an orbit with Kepler's second law in it and no ellipse put in by hand: the Sun and Mercury with Newton's gravitation, Mercury started at 46.0 million km from the Sun at 58.98 km/s, the perihelion distance and speed of NASA's fact sheet, stepped every 2 hours. The run reaches 69.782 million km at 38.880 km/s, so the product of the distance and the speed at the two ends is 2.713 × 10¹⁵ m²/s at both, as equal areas in equal times requires at the apsides. Its period, 87.914 days, is the one the third law gives with the run's semi-major axis.
:::

## Harmonices mundi {#sec:harmonices}

Kepler had looked for a rule connecting the planets' distances to one another since his first book, the *Mysterium cosmographicum* of 1596, where he fitted the five regular solids between their spheres. In the fifth book of *Harmonices mundi*, printed in 1619, he found one. It came to him, he says, on 8 March 1618; he rejected it after a mistake in the computation, and it returned on 15 May and held. He states it in the language of proportion:

> … proportio quae est inter binorum quorumcunque Planetarum tempora periodica, sit praecise sesquialtera proportionis mediarum distantiarum …[@kepler1619harmonices, V.3]

The ratio between the periodic times of any two planets is precisely the sesquialter of the ratio of their mean distances. The term needs unpacking. In Euclid's theory of proportion, the *duplicate* of the ratio $a : b$ is the ratio $a² : b²$, and the *triplicate* is $a³ : b³$ (*Elements* V, definitions 9 and 10). The *sesquialter* of a ratio is the ratio taken one and a half times: the ratio whose duplicate is the triplicate of the given one. Kepler's law says that the duplicate ratio of the periods equals the triplicate ratio of the distances,

T₁² : T₂² = a₁³ : a₂³.

In modern form, taking the Earth's year and mean distance as units, $T = a^{3/2}$, or $T² ∝ a³$.

Kepler printed his figures in the next chapter: the periods in days and sixtieths of a day, and each planet's greatest and least distances from the Sun, found "from the most accurate observations of Tycho Brahe", in parts of which the Earth's mean distance has 1000.[@kepler1619harmonices, V.4, 193–195] The mean distance is half the sum of the greatest and least:

| Planet | Period, as printed | Greatest, least distance | Mean distance $a$ | $T$ in years | $a^{3/2}$ |
|---|---|---|---|---|---|
| Mercury | 87 d 58 | 470, 307 | 0.3885 | 0.2408 | 0.2422 |
| Venus | 224 d 42 | 729, 719 | 0.724 | 0.6152 | 0.6160 |
| the Earth | 365 d 15 | 1018, 982 | 1 | 1 | 1 |
| Mars | 686 d 59 | 1665, 1382 | 1.5235 | 1.8809 | 1.8805 |
| Jupiter | 4332 d 37 | 5451, 4949 | 5.200 | 11.862 | 11.858 |
| Saturn | 10759 d 12 | 10052, 8968 | 9.510 | 29.457 | 29.327 |

The last two columns agree to within 0.54% for every planet, for Saturn's period over 30 times Mercury's ({{ref:fig:third-law}}). The scatter of the six about the law, 0.32% in the period, is what Kepler's distances carry from Tycho's observations and his reductions; a different power of the distance, 1.4 or 1.6 in place of 1.5, misses Saturn by 25% one way or the other.

::: proof Existence, uniqueness, and half-angle map of Kepler's equation
For an ellipse of semi-major axis a, eccentricity 0 ≤ e < 1, and semi-minor axis b = a √(1 − e²), parameterize position from the centre by (a cos E, b sin E), where E is the eccentric anomaly. Measuring from the occupied focus at (a e, 0) gives radial coordinates

r cos ν = a(cos E − e),   r sin ν = a √(1 − e²) sin E,

whence squaring and adding gives the exact focal distance r = a(1 − e cos E).

1. *Area law to Kepler's equation.* The area swept from perihelion E = 0 to E is the circular sector ½ a² E minus the triangle ½ a² e sin E, scaled vertically by the ellipse affinity ratio b/a: A(E) = ½ a b (E − e sin E). Because the full orbital area is π a b and equal areas are swept in equal times, the mean anomaly M = 2π t/T = 2π A(E)/(π a b) satisfies Kepler's equation

   M = E − e sin E.

2. *Banach contraction uniqueness.* For fixed M ∈ ℝ, define F(E) = M + e sin E. For any E₁, E₂ ∈ ℝ, the mean-value theorem gives |F(E₁) − F(E₂)| = e |cos ξ| |E₁ − E₂| ≤ e |E₁ − E₂| with e < 1. Hence F is a strict contraction on the complete metric space ℝ, possessing a unique fixed point E*(M) to which fixed-point iteration E_{n+1} = M + e sin E_n converges geometrically for every starting guess, with certified bound |E_n − E*| ≤ (e^n/(1 − e)) |E₁ − E₀|.
3. *Half-angle true anomaly identity.* Using 1 − cos ν = 2 sin²(ν/2) and 1 + cos ν = 2 cos²(ν/2) with r cos ν = a(cos E − e) and r = a(1 − e cos E):

   r(1 − cos ν) = a(1 + e)(1 − cos E),   r(1 + cos ν) = a(1 − e)(1 + cos E).

   Dividing the two equations and taking the positive square root (both ν/2 and E/2 lie in the same quadrant) yields tan(ν/2) = √((1 + e)/(1 − e)) tan(E/2).
:::

::: example kepler-eight-minutes
*Reproducing Kepler's famous 8′ discrepancy for Mars.* Take Mars at octant mean anomaly M = 45° = 0.785 398 rad with eccentricity e = 0.0934. Solving E = M + e sin E iteratively:
- E₀ = 0.785 398 rad (45.000°),
- E₁ = 0.785 398 + 0.0934 sin(45°) = 0.851 442 rad (48.784°),
- E₂ = 0.855 717 rad (49.029°),
- E₃ = 0.855 969 rad (49.043°),
- E₄ = 0.855 984 rad (49.044°, converged to < 0.2″).

The half-angle formula then yields true anomaly ν = 2 arctan(√(1.0934/0.9066) tan(24.522°)) = 53.226°. By contrast, a non-bisected vicarious circular orbit or an unadjusted circle with radius a and bisected equant places Mars at a longitude differing by ~8′ at the octants when forced to match the apsides and quadratures—precisely the 8-arcminute residual that drove Kepler to abandon circular orbits and write that "these eight minutes alone have pointed the way to a complete reformation of astronomy."
:::

::: figure third-law
{{svg:ch04.third_law_figure}}
Kepler's periods of the six planets against their mean distances, from his table of 1619, on logarithmic scales; the line is $T = a^{3/2}$, the Earth's year and distance being the units. On these scales a power law is a straight line, and the slope 3/2 runs through all six within half a per cent.
:::

The same table holds the shape of the orbits. Mars's greatest and least distances, 1665 and 1382, give its eccentricity as their half-difference over their mean: 141.5 / 1523.5 = 0.0929. Today's value is 0.0934.

::: sim
[Kepler's third law](preset:KEPLER_THIRD_LAW) runs the Sun and the six planets with their masses and gravitation between every pair, each started at its perihelion, and sets the periods the run gives beside Kepler's table and beside today's. Kepler's figures keep $T ∝ a^{3/2}$ to 0.32%. Today's keep it to a few parts in a hundred thousand once each planet's own mass is added to the Sun's: Jupiter's period is 1.94 days shorter than the massless law gives, 22.8 standard uncertainties, a difference far below what Kepler's figures could show.
:::

## Sidereus nuncius {#sec:nuncius}

In the summer of 1609, the year *Astronomia nova* appeared, Galileo Galilei in Padua heard of a Dutch device of two lenses in a tube that made distant things look near. He worked out how to make one, and in a few months made one that magnified objects, in his words, "nearly a thousand times" in area and brought them "more than thirty times nearer".[@galileo1880sidereal, the account of the telescope] He turned it on the sky, and in March 1610 published what he saw in a short book, the *Sidereus nuncius*, the "starry messenger".[@galileo1610sidereus]

### The Moon's mountains

The boundary between the Moon's lit and dark parts is jagged, and in the dark part near it bright points appear, which grow and join the lit part as the Sun rises on them: peaks lit before the plain below them. Galileo measured how far beyond the boundary such a point can lie, and found it sometimes more than a twentieth of the Moon's diameter. His computation of the height follows ({{ref:fig:mountain}}).[@galileo1880sidereal, the height of the lunar mountains]

Let the Moon's centre be E and the boundary of light pass through C. The Sun's ray that grazes the Moon at C goes on along the tangent CD, and a summit lit at D must reach up to that line. Take the Moon's diameter as 2000 Italian miles, from the ratio of 2 to 7 that he takes between the Moon's diameter and the Earth's of 7000 miles. Then

- the radius EC is 1000 miles;
- the distance CD of the lit point beyond the boundary is a twentieth of the diameter, 100 miles;
- the triangle ECD has a right angle at C, so ED² = 1000² + 100² = 1 010 000;
- the square root of 1 010 000 is more than 1004, so ED is more than 1004 miles;
- the summit's height AD, the excess of ED over the radius EA, is more than 4 miles.

The square root is 1004.99, so the height is 4.99 miles; Galileo, working by bounds, states it as more than 4. No mountain on the Earth, he adds, rises even a mile above its plain. The Moon is a body like the Earth, rough and mountainous, and its mountains are the taller.

::: figure mountain
{{svg:ch04.moon_mountain}}
Galileo's construction for the height of a lunar mountain. Left, the Moon with the boundary of light along the dashed line; right, the small box near C magnified 36 times. A summit at D, 100 miles beyond C along the Sun's grazing ray, must rise to that ray; its height above the surface, AD, is ED less the radius.
:::

### The moons of Jupiter

On 7 January 1610, in the first hour after sunset, Galileo saw three small stars in a straight line with Jupiter, two to the east and one to the west. On the next night all three were to the west. On the 10th he saw two, both east. By the 13th he had seen four, and he concluded that they move about Jupiter "as Venus and Mercury round the Sun".[@galileo1880sidereal, the record of Jupiter's satellites] From the 12th he measured their distances from the planet in minutes of arc. He fitted over the objective lens thin metal plates pierced with holes of different sizes, each letting through a field of a known number of minutes, and so measured "within an error of one or two minutes".

{{ref:fig:galileo-moons}} sets his distances, night by night from 12 January to 2 February, beside the places today's orbits give the four moons at the same hours. Each moon moves on a circle about Jupiter, seen edge on, so its distance east or west of the planet goes back and forth as a sine of the time. The outermost, Callisto, swings out to about 10′ on either side every 16¾ days, the innermost, Io, to 2.3′ every 1¾ days. Galileo's dots fall on the four curves within his minute or two, and the largest of his errors, near 11′ where Callisto turns, are where a small distance grid read by eye would be least sure.

::: figure galileo-moons
{{svg:ch04.galileo_moons}}
Galileo's distances of the moons from Jupiter in January and February 1610 (black dots), from the *Sidereus nuncius*, against the date and hour of each observation, with east to the left as in his drawings. The curves are the four moons' distances computed for the same hours from their orbits about Jupiter, seen from the moving Earth, which was 4.27 au from Jupiter on 7 January and 4.58 au on 2 February.
:::

Two years later, in his *Discourse on Floating Bodies*, Galileo gave the four periods as 1 d 18½ h, 3 d 13⅓ h, 7 d 4 h and 16 d 18 h.[@galileo1880sidereal, note 17, quoting the *Discorso intorno alle cose che stanno in su l'acqua*] He had timed returns of the moons to the same configuration as seen from the Earth, so these are periods relative to the line from the Earth to Jupiter, the analogue for a moon of a planet's synodic period. Today's values of those periods are 1 d 18.48 h, 3 d 13.30 h, 7 d 3.99 h and 16 d 18.09 h. His four agree with them to within a twentieth of an hour for the first three and a tenth of an hour for the last.

Jupiter and its moons are a second system of bodies going round a centre, and Kepler's third law can be tried on it. Callisto's distance from Jupiter is 4.464 times Io's, and its period relative to the stars is 9.433 times Io's. The 3/2 power of 4.464 is 9.430. The law that ties the planets' periods to their distances from the Sun ties the moons' periods to their distances from Jupiter, with a different constant.

::: example jovian-kepler-constant
*Comparing the Kepler constant across two central bodies.* For the four Galilean satellites (modern sidereal periods and semi-major axes):
- Io: a = 4.218 × 10⁸ m, T = 1.7691 d = 1.5285 × 10⁵ s ⇒ a³/T² = 3.212 × 10¹⁵ m³/s².
- Europa: a = 6.711 × 10⁸ m, T = 3.5512 d = 3.0682 × 10⁵ s ⇒ a³/T² = 3.211 × 10¹⁵ m³/s².
- Ganymede: a = 1.0704 × 10⁹ m, T = 7.1546 d = 6.1815 × 10⁵ s ⇒ a³/T² = 3.210 × 10¹⁵ m³/s².
- Callisto: a = 1.8827 × 10⁹ m, T = 16.689 d = 1.4419 × 10⁶ s ⇒ a³/T² = 3.209 × 10¹⁵ m³/s².

All four share a single invariant a³/T² = 3.211 × 10¹⁵ m³/s² to within 0.1 %. For the Sun's planets, 1 au = 1.4960 × 10¹¹ m and 1 yr = 3.1558 × 10⁷ s give a³/T² = 3.362 × 10¹⁸ m³/s²—larger by a factor of 1047. As Chapter 10 will prove from universal gravitation, the ratio of Kepler constants equals the mass ratio of the central bodies: M_⊙ / M_J = 1047.35.
:::

::: sim
[Galileo's moons of Jupiter, January 1610](preset:GALILEOS_MOONS_1610) holds Jupiter, with its mass, and the four moons, started at their places for 16 h 48 min UT on 7 January 1610 from JPL's ephemeris, and lets gravitation carry them; it does not move them on prescribed circles. On the 8th the run puts Io, Europa and Ganymede all west of Jupiter, at 1.9′, 3.1′ and 4.8′, nearly equal steps, as Galileo drew them. Its distances on the nights to 16 January sit within 1.5 of Galileo's standard uncertainty, 1.15′, of every distance he printed. Galileo's periods of 1612, taken as periods relative to the line of sight, agree with the run's within 0.31 of their uncertainties; taken as periods relative to the stars, Callisto's lies 2.7 away.
:::

### The phases of Venus

In the autumn of 1610 Galileo watched Venus through the telescope and found that it shows phases like the Moon's, and that its size changes with them. In a letter of 11 December he sent the discovery to Kepler as an anagram, to fix his priority before he was sure of it, and on 1 January 1611 gave the solution: *Cynthiae figuras aemulatur mater amorum*, "the mother of the Loves imitates the shapes of Cynthia", Venus the phases of the Moon.[@galileo1880sidereal, Kepler's preface to the *Dioptrice*, the phases of Venus]

The phases decide between the arrangements. Ptolemy's Venus rides an epicycle whose centre stays on the line from the Earth to the Sun, and in his order of the spheres Venus lies wholly below the Sun. Sunlight then always falls on the side of Venus turned away from the Earth, or obliquely across it: Venus can show a crescent, or be dark, but it can never show more than half its face lit. If Venus goes round the Sun, it passes behind the Sun at superior conjunction and shows its full face, small, from 1.72 au away; at inferior conjunction it is between the Earth and the Sun and turns its dark side to us, large, from 0.28 au. {{ref:fig:venus}} computes both.

::: figure venus
{{svg:ch04.venus_phases}}
Top: Venus through one synodic period with the Sun at the centre, Venus and the Earth on circles, each disc drawn to one scale of apparent size, with its lit fraction and its apparent diameter. The face goes from 95% lit at 10″ across to 0% at 60″ and back. Bottom: Venus on Ptolemy's epicycle (its ratio 43;10 to 60, the epicycle's centre 622 Earth radii out and the Sun at 1210), drawn to the same largest size; it is never so much as half lit.
:::

Galileo saw Venus nearly full and small, and as a large crescent. Ptolemy's arrangement cannot give the first. The phases do not by themselves prove that the Earth moves: Tycho had proposed in 1588 an arrangement in which the planets go round the Sun and the Sun goes round a fixed Earth, and it gives Venus the same phases. They prove that Venus goes round the Sun.

## The Rudolphine Tables {#sec:rudolphine}

A theory of the planets earns its keep by its tables: from them anyone computes where a planet will be on a given date. Kepler spent much of the 1620s computing tables of the planets from Tycho's observations and his own laws, and published them in 1627 as the *Tabulae Rudolphinae*, named for the emperor who had employed Tycho and him.[@kepler1627rudolphine]

The computing was eased by a new device. In 1614 John Napier published the *Mirifici logarithmorum canonis descriptio*, a table of numbers he called logarithms, "ratio-numbers".[@napier1614] Napier defined them by two motions. A point moves along a line of length 10⁷ starting from one end, with a speed always equal to the distance it has left to go; a second point moves along an endless line at a constant speed equal to the first point's starting speed. When the first point has $x$ left to go, the distance the second point has covered is the logarithm of $x$. In modern terms, with the natural logarithm ln,

NL x = 10⁷ ln(10⁷ / x).

Its use is that it turns ratios into differences: equal ratios of the numbers correspond to equal differences of their logarithms, so a product, a quotient or a root becomes a sum, a difference or a division, done by addition and a look-up in the table. In the common logarithms that Henry Briggs tabulated from 1617, with log 10 = 1, Kepler's third law for Saturn is a single line:

- log $a$ = log 9.510 = 0.978 18;
- log $T$ = 3/2 × 0.978 18 = 1.467 27;
- $T = 10^{1.46727}$ = 29.33 years.

Kepler took up logarithms as soon as he read Napier, published a table of his own in 1624, and used them throughout the tables.

The test came on 7 November 1631. The Rudolphine Tables predicted that Mercury would pass across the face of the Sun that day, an event nobody had ever seen. Kepler had died the year before. In Paris Pierre Gassendi watched the Sun's image on a screen and saw a small black spot cross it; he took it at first for a sunspot, because it was far smaller than anyone expected Mercury to look. He reported that the Rudolphine Tables had put Mercury within 14′ of its observed place, where the tables built on Copernicus's circles erred by 5°, and the tables of Longomontanus, Tycho's student, by more than 7°.[@gassendi1632mercurius]

Fourteen minutes against five degrees is the measure of what the ellipse and the area law had done. They predict where the planets will be, from Tycho's observations, twenty times better than the circles had. Why the planets keep these laws, and why the period goes as the 3/2 power of the distance in every system of bodies that go round a centre, the planets and the moons of Jupiter alike, the laws themselves do not say.

## Problems

::: problem equant-apsides derivation
In the equant model with the eccentricity bisected, show that at the two apsides the planet's speed along the circle is inversely proportional to its distance from the Sun. Is the same true at the mean distances, a quarter of the way round? Compute the ratio of speed × distance at $E$ = 90° to its value at the apsides for $e = 0.0934$.
::: shows
At the apsides ω(1 ∓ e)(1 ± e) as in the text. At a quarter turn the speed is ω times the distance from the equant, and the product differs from ω(1 − e²) at second order in e.
:::

::: problem kepler-equation computational
Solve Kepler's equation, $M = E − e sin E$, for Mars ($e = 0.0934$) at $M = 45°$ by repeated substitution, $E ← M + e sin E$, starting from $E = M$. How many steps give $E$ to 1″? Then find the true anomaly, the angle at the Sun, from $tan(ν/2) = √((1 + e)/(1 − e)) tan(E/2)$.
::: shows
The error shrinks by about a factor e cos E each step, so five steps give 1″: E = 49.04°, and ν = 53.22°.
:::

::: problem lunula-width derivation
Show that the gap between the circle on the long axis and the ellipse, measured along the ordinate at the angle $E$, is $a(1 − √(1 − e²)) sin E$, and that its greatest value is very nearly $ae²/2$. Compare $e²/2$ with the excess of sec 5° 18′ over 1.
::: shows
HQ − HP = (a − b) sin E; 1 − √(1 − e²) ≈ e²/2 = 0.00427 for e = sin 5° 18′, and sec 5° 18′ − 1 = 0.00429 = e²/2 + 3e⁴/8.
:::

::: problem sesquialter conceptual
Kepler's statement uses the *sesquialter* ratio. Write the duplicate, triplicate and sesquialter of the ratio of the mean distances of Saturn and Jupiter from Kepler's table, and check that the sesquialter matches the ratio of their periods.
::: shows
9.510 : 5.200 = 1.8288; duplicate 3.345, triplicate 6.117, sesquialter 2.473; periods 29.457 : 11.862 = 2.483, within 0.4%.
:::

::: problem jupiter-moons estimate
Galileo found Callisto at most about 10′ from Jupiter when Jupiter was 4.27 au away. Find Callisto's distance from Jupiter in kilometres (1 au = 1.496 × 10⁸ km) and compare it with today's 1.883 × 10⁶ km. Then use the third law with Io's period of 1.769 days and Callisto's of 16.69 days to find Io's distance.
::: shows
Callisto's distance is 4.27 × 1.496 × 10⁸ km times 10′ in radians, which gives 1.86 × 10⁶ km. Io then lies at $(1.769/16.69)^{2/3}$ = 0.224 of Callisto's distance, about 4.2 × 10⁵ km.
:::

::: problem venus-sizes estimate
Venus is 0.723 au from the Sun. Find its distances from the Earth at inferior and superior conjunction, and the ratio of its apparent diameters there. Galileo's telescope magnified about 30 times. How large would the two discs look through it, if Venus's diameter at 1 au is 17″?
::: shows
0.277 au and 1.723 au, a ratio of 6.2; 61″ and 9.9″ magnified to about 31′ and 5′.
:::

## Further reading

- Johannes Kepler, *New Astronomy*, translated by William H. Donahue (1992), chapters 16–20 (the vicarious hypothesis and the eight minutes), 40 (the area law) and 56–60 (the ellipse).
- Curtis Wilson, "Kepler's Derivation of the Elliptical Path", *Isis* 59 (1968), for how the ellipse was found.
- Galileo Galilei, *Sidereus Nuncius, or The Sidereal Messenger*, translated by Albert Van Helden (1989), with his commentary on the telescope and the observations.
- Owen Gingerich, *The Eye of Heaven: Ptolemy, Copernicus, Kepler* (1993), for the accuracy of the tables from Ptolemy to the Rudolphine.
