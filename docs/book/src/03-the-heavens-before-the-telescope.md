# The heavens before the telescope

Watch Mars for a few months in the autumn of 1580. In August it rises near midnight and moves east among the fixed stars by about half a degree a night, as the Sun and the Moon move east. Through September it slows. On 11 October (in the Julian calendar the astronomers of northern Europe still kept) it stands still against the stars, and for the next ten weeks it goes backward, west, brightening until on 18 November it rises as the Sun sets and outshines every star in the sky. On 24 December it stops again, and then resumes its eastward march, fading as it goes. Between the two stations it has gone back 17.4° in 74 days ({{ref:fig:loop}}). Two years and seven weeks later it does the same thing a sign and a half further east, and so on round the zodiac.

::: figure loop
{{svg:ch03.retrograde_loop}}
Mars against the stars from 1 August 1580 to 28 February 1581, a dot every ten days, computed from today's orbits of Mars and the Earth and referred to the equinox of 1580. East is to the left, as on the sky facing south. Mars stops on 11 October, runs back 17.4° until 24 December, and stops again; at the opposition of 18 November, midway, it is 0.545 au from the Earth, nearer than at any other time of the year.
:::

Every planet does this. Saturn goes back about 7° once a year, Jupiter about 10°, Mars 10° to 20° every 780 days; Venus and Mercury never stray far from the Sun and swing back past it. A theory of the planets must give, for any date, the place of each among the stars: its longitude along the zodiac and its latitude north or south of the Sun's path, the ecliptic. For fourteen centuries such theories were built from three things: circles traversed uniformly, the observations, and the geometry that turns the one into the other. They held the planets to within a degree or so, until a Danish nobleman measured the sky ten times better than anyone before him and left a record that no arrangement of circles could fit. The difference that decided the matter, for Mars, came to 8 minutes of arc, about a quarter of the Moon's apparent width.

## Ptolemy's models {#sec:ptolemy}

Claudius Ptolemy worked in Alexandria in the middle of the second century. His *Mathematical Syntaxis*, known since its Arabic translation as the *Almagest*, takes the motions of the Sun, the Moon and the five planets one by one, and for each builds a mechanism of circles from a few observations, fixes its numbers, and tabulates the result so that anyone could compute a place for any date.[@toomer1984almagest, I.1–2] Ptolemy states the principle at the start of the books on the planets: their apparent irregularities are all to be produced "by means of uniform circular motions", because such motions befit the nature of divine things.[@toomer1984almagest, IX.2, 420] Whatever one thinks of the reason, the constraint is mathematically sharp. Each part of the mechanism turns at a constant rate, and the planet's place at any time is a matter of adding up angles and lengths.

### Chords

Turning a mechanism of circles into a longitude means solving triangles: given two sides and the angle between them, find the angle at the observer. Ptolemy had no sine and no cosine. He had the *chord*: the straight line AB that cuts off an arc of a circle ({{ref:fig:chord}}). His circle has a radius of 60 parts, so its diameter is 120, and he writes crd α for the chord of the arc α. In modern terms, the chord is twice the half-chord MB, and MB is the radius times the sine of half the arc:

crd α = 120 sin(α/2).  {#eq:chord}

::: figure chord
{{svg:ch03.chord_figure}}
The chord AB of an arc of 80° in Ptolemy's circle of radius 60, and its half MB (in green), which faces the half angle MOB of 40°. Ptolemy tabulates AB, here 77;8,4 parts; the Indian astronomers from Āryabhaṭa on tabulate MB in a circle whose radius is 3438 minutes of arc, here 2210′. Each is computed from the other by equation {{num:eq:chord}}.
:::

The numbers are written in base sixty, the place-value notation of the Babylonian tables, with whole parts before the semicolon and sixtieths, three-thousand-six-hundredths and so on after it. Thus 77;8,4 means 77 + 8/60 + 4/3600 = 77.1344.

Ptolemy's table gives the chord of every arc from ½° to 180° in steps of ½°, to three sexagesimal places, a precision of 1/3600 of a part in a circle of radius 60, or one part in 216 000 of the radius.[@toomer1984almagest, I.11, 57–60] Hipparchus had made a chord table three centuries earlier; it is lost. Ptolemy builds his from four facts of Euclid's geometry:

1. The sides of the regular hexagon, decagon, pentagon and square inscribed in a circle give crd 60°, crd 36°, crd 72° and crd 90° exactly in terms of the radius (*Elements* XIII).
2. A chord gives the chord of the supplementary arc: crd²α + crd²(180° − α) = 120², because the angle in a semicircle is right.
3. Two chords give the chord of their difference, by the theorem that bears Ptolemy's name: in a quadrilateral inscribed in a circle, the product of the diagonals is the sum of the products of the opposite sides.
4. A chord gives the chord of half its arc.

From crd 72° and crd 60° the third rule gives crd 12°, and halving four times gives crd 6°, crd 3°, crd 1½° and crd ¾°. Ptolemy finds crd 1½° = 1;34,15 and crd ¾° = 0;47,8.

The chord of 1° is another matter. Reaching it from crd 3° means trisecting an arc, which nobody could do with straightedge and compass (Pierre Wantzel proved in 1837 that it cannot be done). Ptolemy encloses it instead, as Archimedes enclosed π. He uses the inequality that Aristarchus used to bound the Sun's distance ({{ref:ch:P2}}): when one arc is larger than another, the ratio of their chords is less than the ratio of the arcs. Ptolemy proves it (below). The arc 1° is ⁴⁄₃ of the arc ¾°, so its chord is less than ⁴⁄₃ of crd ¾°; the arc 1½° is ³⁄₂ of 1°, so crd 1° is more than ⅔ of crd 1½°:

| | in sixtieths | as a decimal |
|---|---|---|
| ⁴⁄₃ × crd ¾° = ⁴⁄₃ × 0;47,8 | 1;2,50,40 | 1.047 41 |
| ⅔ × crd 1½° = ⅔ × 1;34,15 | 1;2,50 | 1.047 22 |

The two bounds agree to two sexagesimal places, so crd 1° = 1;2,50, and halving gives crd ½° = 0;31,25.[@toomer1984almagest, I.10, 54–56] Equation {{num:eq:chord}} gives 120 sin 0.5° = 1.047 18, that is 1;2,49,51: Ptolemy's value is correct to the last place he keeps. (His crd ¾° is 0;47,7,24 today, rounded up to 0;47,8 by his successive halvings, and the upper bound inherits that rounding; it does not touch the second place.)

::: proof The lemma: if arc BG is greater than arc AB, then crd BG : crd AB < arc BG : arc AB
Ptolemy's proof (*Almagest* I.10), in the language of Euclid's proportions. Let A, B, G lie on the circle with arc BG greater than arc AB.

1. Bisect the angle ABG by BD, D on the circle, meeting AG at E. The inscribed angles ABD and DBG are equal, so arc AD = arc DG and chord AD = chord DG.
2. A bisector divides the opposite side in the ratio of the adjacent sides, so GE : EA = GB : BA. Since GB > BA, GE > EA.
3. Drop DZ perpendicular to AG; Z is the midpoint of AG, so Z lies between E and G. Then DA > DE > DZ.
4. The circle about D with radius DE cuts DA at a point H between D and A, and meets DZ produced at a point Θ beyond Z. The triangle DEA contains the sector DEH, and the triangle DEZ lies inside the sector DEΘ. So triangle DEZ : triangle DEA < sector DEΘ : sector DEH.
5. Triangles with a common height are as their bases, and sectors of one circle as their angles: EZ : EA < angle EDZ : angle EDA.
6. Componendo (add the second term to the first on each side), ZA : EA < angle ZDA : angle EDA; doubling the first terms, GA : EA < angle GDA : angle EDA; separando (take the second from the first), GE : EA < angle GDE : angle EDA.
7. By step 2, GE : EA = GB : BA. The angles GDB and BDA are inscribed angles on the arcs GB and BA, so they are as those arcs. Hence crd GB : crd BA < arc GB : arc BA.

In modern form the lemma says that sin x / x decreases for 0 < x < π/2.
:::

The same geometry travelled east. Āryabhaṭa, writing at Kusumapura in 499, gives in one verse of his *Āryabhaṭīya* the differences of a table of half-chords, *jyā*, for every 3¾° of arc: 225, 224, 222, 219, 215, 210, …, down to 22 and 7.[@clark1930aryabhatiya, Gītikāpāda 12] They sum to 3438. That number is the radius, chosen so that the radius and the arc are measured in one unit, the minute: a circle has 21 600 minutes of circumference, and 21 600 / 2π = 3437.7. The first difference shows the choice at work. A small arc and its half-chord nearly coincide, and the half-chord of 3¾° = 225′ is 3438 sin 3.75° = 224.8: the table begins with 225, the arc itself. The word *jyā* passed into Arabic as *jība*, was read as *jayb*, a fold or pocket, and translated into Latin as *sinus*. Our sine is Āryabhaṭa's half-chord in a circle of radius 1.

### The deferent, the epicycle and the equant

The simplest planet to model would move uniformly on a circle centred on the Earth, and it would never go backward. Ptolemy, following Apollonius and Hipparchus, carries the planet on a small circle, the *epicycle*, whose centre moves on a large circle, the *deferent*. When the planet is on the inner side of the epicycle, its motion on the epicycle runs against the motion of the epicycle's centre, and if it is fast enough it wins: the planet goes backward.

For the three outer planets (Mars, Jupiter and Saturn), the observations fix how the two motions are related.

- The retrograde arc is always centred on the opposition, when the planet stands opposite the Sun.
- So the planet must be at the inner point of its epicycle when it is opposite the Sun. Ptolemy's models satisfy this by keeping the line from the epicycle's centre to the planet parallel to the line from the Earth to the mean Sun, the Sun moved uniformly.
- The planet's mean motion in longitude (the epicycle's centre going round the deferent) plus its mean motion in anomaly (the planet going round the epicycle) adds up to the Sun's mean motion, one turn a year.

Two complications remain. The retrograde loops are not all alike: Mars went back 10.6° at its opposition of 1593, in Pisces, and 19.5° at those of 1585 and 1600, in Leo, and the time between oppositions varies from 764 to 809 days. Ptolemy accounts for this with two devices ({{ref:fig:ptolemy}}).

- The deferent's centre is set off the Earth, by a distance *e* toward a fixed direction, the *apogee*. The epicycle is then nearer the Earth on one side of the zodiac than on the other, and the angle its loops subtend changes round the zodiac.
- The epicycle's centre moves uniformly in angle not about the Earth, nor about the deferent's centre, but about a third point, the *equant*, as far again beyond the centre. Seen from the equant, the epicycle's centre sweeps equal angles in equal times; seen from the Earth it runs fastest near the perigee and slowest near the apogee.

The equant broke the rule that each motion be uniform about its own centre. Ptolemy gives no physical reason for it. He found that the observations required it, and that halving the distance between the Earth and the equant, the "bisection of the eccentricity", put the deferent's centre where the sizes of the loops demanded.

::: figure ptolemy
{{svg:ch03.ptolemy_model}}
{{svg:ch03.ptolemy_path}}
Ptolemy's model of Mars drawn to his numbers, the deferent's radius 60 parts, its centre 6 parts from the Earth toward the apogee, the equant 6 parts further, and the epicycle's radius 39;30. The green line from the equant turns uniformly; the blue radius of the epicycle stays parallel to the dotted line from the Earth to the mean Sun; the pink line from the Earth is the direction in which Mars is seen. The second drawing is the path that Mars traces round the Earth in fifteen years with these numbers and the mean motions of the *Almagest*, seven loops, one at each opposition.
:::

Ptolemy's Mars has a deferent of radius 60, an eccentricity of 6 parts, and an epicycle of radius 39;30 parts.[@toomer1984almagest, X.7, 484] Its motions come from period relations that Hipparchus had extracted from Babylonian records: Mars returns to the same configuration with the Sun 37 times in 79 years (and a few days, which Ptolemy states).[@toomer1984almagest, IX.3, 423–424] With these numbers the mechanism turns the angles of {{ref:fig:ptolemy}} into a longitude by two triangles, each solved with the chord table: the triangle of the Earth, the equant and the epicycle's centre gives the direction and distance of the epicycle's centre from the Earth, and the triangle of the Earth, the epicycle's centre and the planet gives the planet.

### How well it fits

The question can be put precisely today. Take Mars's true place seen from the Earth every 5 days from 1580 to 1600, computed from today's orbits, and find the deferent, equant and epicycle that come nearest to those places in the least-squares sense, letting the eccentricity, the epicycle's radius, the apogee, the mean longitude at the start and the mean motion all vary. No circle model of this family can do better than the best one. The best one has an eccentricity of 0.0990 and an epicycle of 0.6579 radii of the deferent, which are 5;57 and 39;28 in Ptolemy's parts: within a few sixtieths of the numbers he fixed fourteen centuries earlier from a handful of observations.

::: figure ptolemy-error
{{svg:ch03.ptolemy_error}}
The best circle with an equant and an epicycle, fitted to Mars's place as seen from the Earth every 5 days from 1580 to 1600, less that place, in degrees. The root-mean-square difference is 0.30°; the largest, 1.26°, falls at the opposition of 1593, when Mars came within 0.38 au. The blue marks above are the oppositions Tycho observed.
:::

The difference ({{ref:fig:ptolemy-error}}) has a root-mean-square value of 0.30°, 18 minutes of arc. It swings fastest round each opposition, when Mars is nearest and every error of the mechanism is seen from closest up, and it reaches 1.26° at the near opposition of 1593. Ptolemy himself claimed no more than an agreement to about 10′, as Kepler later noted.[@donahue1992newastronomy, chap. 19] For an observer with a sighting instrument read to 10′, the theory was as good as the sky.

## Copernicus' rearrangement {#sec:copernicus}

In every outer planet the motion on the epicycle is tied to the Sun's annual motion, and the epicycle's radius stays parallel to the line from the Earth to the Sun. For Venus and Mercury the tie runs the other way: the epicycle's centre moves with the mean Sun, once a year, and the planet runs round the epicycle at its own rate. Five planets, and in each of them a circle traversed once a year in step with the Sun. Ptolemy recorded the coincidence and did not ask what it meant.

Nicolaus Copernicus asked. In a short manuscript that circulated from about 1510, the *Commentariolus*, and at length in *De revolutionibus orbium coelestium* of 1543, he put the Sun at the centre, the Earth among the planets going round it once a year, and the Earth turning daily on its axis.[@copernicus1543, I.10] Aristarchus of Samos had proposed the same arrangement in the third century BCE; we know it only because Archimedes reports it in the *Sand-Reckoner*, in order to work out how large the universe would then have to be.[@archimedes-sand, 221–222] The Earth's daily turning had been argued by Āryabhaṭa, who compared the stars' westward motion to the way the trees on a river bank seem to move backward to a man in a boat going forward.[@clark1930aryabhatiya, Golapāda 9]

The yearly circle common to all five planets is then the Earth's own motion, seen in each of them from the moving Earth. Three consequences follow from the geometry alone.

### The retrograde loop

When the Earth, on its inner and faster circle, passes Mars, the line from the Earth to Mars turns backward against the stars for a while, as a slower car seems to go backward when you overtake it ({{ref:fig:copernican}}). Opposition is the moment of overtaking, so the backward motion is centred on it, as observed. The Sun's position and the loop are tied because the loop is the Earth's motion. Nothing needs to be adjusted.

::: figure copernican
{{svg:ch03.copernicus_loop}}
The Earth (blue) and Mars (pink) on circles about the Sun, at seven moments 20 days apart, from 60 days before opposition (1) to 60 days after (7). Each dashed line runs from the Earth through Mars; the scale above gives its direction among the stars, east to the left. From 1 to 2 the direction moves east; from 2 to 6, while the Earth overtakes, it moves back 15.8° west; from 6 to 7 it moves east again.
:::

The directions plotted at the top of {{ref:fig:copernican}} are, from moment 1 to moment 7, +4.6°, +7.9°, +6.2°, 0°, −6.2°, −7.9° and −4.6°, measured from the direction at opposition. The backward run between the extremes, about 16°, is close to the 17.4° of 1580 in {{ref:fig:loop}}; the difference is Mars's eccentric orbit, which these circles leave out.

### The order of the planets

Ptolemy's arrangement has no way to decide the order of the planets out from the Earth. He put the Moon nearest, then Mercury, Venus, the Sun, Mars, Jupiter and Saturn, by their periods and by tradition, and other astronomers put Venus and Mercury above the Sun. In the Sun-centred arrangement each planet has one period, the time to go once round the Sun against the fixed stars, its *sidereal period*. The period relations that Ptolemy took from Hipparchus give it at once.

Mars returns 37 times to opposition in 79 years. In those 79 years the Earth goes round the Sun 79 times, and each return to opposition is one lap by which the Earth gains on Mars. So Mars goes round 79 − 37 = 42 times in 79 years, and its period is 79/42 = 1.881 years. For an inner planet the planet gains on the Earth: Venus returns 5 times to the same configuration in 8 years, so it goes round 8 + 5 = 13 times in 8 years, once in 8/13 of a year. The table works the five:

| Planet | Returns to the Sun, in years (*Almagest* IX.3) | Turns about the Sun | Sidereal period | Today |
|---|---|---|---|---|
| Mercury | 145 in 46 | 46 + 145 = 191 | 46/191 y = 87.96 d | 87.97 d |
| Venus | 5 in 8 | 8 + 5 = 13 | 8/13 y = 224.8 d | 224.7 d |
| Mars | 37 in 79 | 79 − 37 = 42 | 79/42 y = 1.881 y | 1.881 y |
| Jupiter | 65 in 71 | 71 − 65 = 6 | 71/6 y = 11.83 y | 11.86 y |
| Saturn | 57 in 59 | 59 − 57 = 2 | 59/2 y = 29.5 y | 29.46 y |

The periods increase in one order, and Copernicus ranks the planets by it: Saturn in 30 years, Jupiter in 12, Mars in 2, the Earth with the Moon in 1, Venus in 9 months, Mercury in 80 days.[@copernicus1543, I.10]

### The distances

Each planet's distance from the Sun follows, in units of the Earth's distance. In Ptolemy's model of an outer planet, the epicycle's radius stays parallel to the line from the Earth to the Sun and turns once a year: it is the Earth's orbit, seen from the planet and carried round with it. The ratio of the epicycle to the deferent is therefore the ratio of the Earth's distance from the Sun to the planet's. For an inner planet the roles are exchanged: the deferent is the Earth's orbit and the epicycle the planet's. Ptolemy had fixed these ratios from the sizes of the loops, without any idea that they meant distances:

| Planet | Ptolemy's epicycle, the deferent being 60 | Distance from the Sun, the Earth's = 1 | Today |
|---|---|---|---|
| Mercury | 22;30 | 22.5/60 = 0.375 | 0.387 |
| Venus | 43;10 | 43.17/60 = 0.719 | 0.723 |
| Mars | 39;30 | 60/39.5 = 1.519 | 1.524 |
| Jupiter | 11;30 | 60/11.5 = 5.22 | 5.20 |
| Saturn | 6;30 | 60/6.5 = 9.23 | 9.54 |

For an inner planet there is a direct check. Venus is seen at most about 46° from the Sun, and the greatest angle at which the Earth sees a planet on a circle of radius *r* about the Sun, the Earth being at distance 1, is the angle whose sine is *r*. The sine of 46° is 0.719. The distances increase with the periods, in the same order. In Ptolemy's arrangement each planet had a scale of its own, and the ratio of its epicycle to its deferent was all that the observations fixed. In Copernicus's the five ratios became one map of the system, drawn to one scale.

### What did not change

Copernicus kept uniform circular motion, and he went further than Ptolemy: he rejected the equant, as a motion not uniform about its own centre. In its place he put a small second epicycle on the deferent. For Mars the deferent's centre lies 1½ *e* from the Sun's mean place and the small epicycle has a radius of ½ *e*, turning twice for each turn of the deferent; at the apsides the distances are 1 + *e* and 1 − *e*, as in Ptolemy's model, and in between the direction from the Sun differs from that of an equant by at most 3.4′ for *e* = 0.1. The device was not his. Naṣīr al-Dīn al-Ṭūsī, at the observatory of Marāgha in north-western Iran, had shown in his *Tadhkira* of 1261 how two uniform circular motions, a circle rolling inside a circle twice its size, produce motion back and forth along a straight line, and used it to remove equant-like motions from the models.[@ragep1993tusi] Ibn al-Shāṭir in Damascus, about a century later, built models of the planets without an equant; his models of the Moon and of Mercury are the same as Copernicus's, part for part.[@swerdlow1984copernicus, chap. 1] How they reached Copernicus is not known.

Because it kept circles, the new arrangement predicted the planets no better than the old: the tables computed from *De revolutionibus* erred by degrees, as the tables before them had. The Earth's own orbit is eccentric too (by 0.0167), and Copernicus, like Ptolemy, referred the planets' motions to the mean Sun rather than to the true one. What it gained is what the last three sections worked out. To decide between it and the old arrangement by the planets' places needed observations far better than a degree.

::: proof Eccentric–epicycle equivalence and the bisected-equant longitude law
Two geometric results explain both why Ptolemy's circles matched naked-eye observations to 10′ and why the equant worked so well up to second order in eccentricity e.

1. *Apollonius's equivalence.* Place the observer at O and let a planet P move uniformly with angular rate ω on a circle of radius R centred at C, where the eccentricity vector OC has length e R. Write the position vector as OP = OC + CP = e R 𝐮₀ + R 𝐮(t), where 𝐮₀ is fixed toward apogee and 𝐮(t) rotates counterclockwise at rate ω. Reversing the vector sum gives OP = R 𝐮(t) + e R 𝐮₀: a deferent circle of radius R centred on O carrying a point Q at rate +ω, together with an epicycle of radius e R whose radius vector QP stays parallel to 𝐮₀ (turning at rate −ω relative to OQ). The two mechanisms trace identical points at identical times.
2. *Bisected-equant longitude expansion.* In Ptolemy's Mars model, the deferent centre C sits halfway between the Earth O and the equant E, so OC = CE = e R and the equant angle α = M = ω t advances uniformly. In triangle ECP with EC = e R and CP = R, the law of sines gives sin(M − β) = e sin M where β is the angle at C, so β = M − e sin M − (e³/6) sin³ M + O(e⁴). The coordinates of P relative to O are x = R(cos β + e), y = R sin β. Expanding the true longitude θ = arctan(y/x) in powers of e gives

   θ(M) = M − 2 e sin M + (5/4) e² sin 2M + O(e³).

Comparing with the Keplerian equation of centre (derived in the next chapter) shows that bisecting the eccentricity makes Ptolemy's equant agree with Kepler's area law in longitude identically through O(e²), leaving a discrepancy of order O(e³) in longitude—but an error of order O(e²) in distance, which only Tycho's multi-position triangulations could expose.
:::

::: example copernican-radii
*Inferring planetary distances in astronomical units.* For an inferior planet on a circular orbit of radius r (in units of the Earth's orbit, 1 au), maximum elongation α_max occurs when the line of sight from Earth is tangent to the planet's orbit, forming a right triangle with hypotenuse 1 au and opposite side r, so r = sin α_max. Venus reaches α_max ≈ 46.3°, giving r_V = sin 46.3° = 0.723 au (Ptolemy's 43;10 / 60 = 0.719 au). For a superior planet of orbital radius r > 1, Copernicus measures the interval Δt from opposition (Sun–Earth–planet collinear) to quadrature (angle Sun–Earth–planet = 90°). Over Δt, the Earth advances by angle θ_E = 2π Δt/T_E and the planet by θ_P = 2π Δt/T_P, so the angle at the Sun is φ = θ_E − θ_P and the right triangle gives r = 1/cos φ. For Mars (T_P = 687.0 d, T_E = 365.25 d), mean opposition-to-quadrature takes Δt ≈ 106 d, giving φ = 360° × 106 × (1/365.25 − 1/687.0) = 49.0° and r_M = 1/cos 49.0° = 1.524 au.
:::

## Tycho's record {#sec:tycho}

Tycho Brahe was a Danish nobleman of 25 when, on the evening of 11 November 1572, he saw a star in Cassiopeia where none had been, brighter than Venus. By the doctrine of the time the heavens beyond the Moon were changeless, and a new light had to be a thing of the air, below the Moon. Tycho settled the question by measurement.

An object at the Moon's distance, 60 Earth radii, is seen from the Earth's surface displaced against the far stars by up to 57′, the Moon's *horizontal parallax*, the angle whose sine is 1/60. The new star was circumpolar at Tycho's latitude, 56° north: it never set, and he could observe it both at its highest, crossing the meridian above the pole, and at its lowest, crossing below it. At the highest it stood about 82° above the horizon, at the lowest about 29°, and the parallax shifts an object toward the horizon by the horizontal parallax times the cosine of its altitude:

| | Altitude | Shift toward the horizon, at the Moon's distance |
|---|---|---|
| highest passage, between the pole and the zenith | 82° | 57′ × cos 82° = 8′ |
| lowest passage, below the pole | 29° | 57′ × cos 29° = 50′ |

At the highest passage the horizon below it is on the side of the pole; at the lowest it is on the side away from the pole. So between the two passages a star at the Moon's distance would have moved by 8′ + 50′, nearly a degree, against the stars of Cassiopeia. Tycho measured its distances from those stars with a sextant of his own making, night after night, and found them unchanged within the minute or two to which he could read.[@brahe1573nova] A parallax smaller than 2′ means a distance larger than 1/sin 2′ = 1700 Earth radii, nearly thirty times the Moon's. The star was among the fixed stars. Five years later the great comet of 1577 also showed no parallax he could measure, and its path ran across the regions where the solid spheres that carried the planets were supposed to be.

::: example tycho-parallax-bound
*Diurnal parallax bound on the 1572 supernova.* An observer at Earth radius R_E viewing a celestial object at geocentric distance d and zenith distance z = 90° − h sees a downward shift toward the horizon given by sin p = (R_E/d) sin z = (R_E/d) cos h. For small angles p ≈ (R_E/d) cos h. Because Tycho's star crossed the meridian both above the pole (altitude h₁ = 82°, shifted southward away from the pole, decreasing apparent declination) and below the pole (altitude h₂ = 29°, shifted northward toward the northern horizon, increasing apparent polar distance), the two displacements add directly across a 12-hour baseline:

Δp = (R_E/d)(cos 82° + cos 29°) = (R_E/d)(0.1392 + 0.8746) = 1.0138 R_E/d.

Tycho's null result Δp < 2′ = 5.82 × 10⁻⁴ rad therefore enforces the rigorous lower bound d > 1.0138 R_E / (5.82 × 10⁻⁴) = 1742 R_E ≈ 29 lunar distances—placing the new star decisively beyond the sublunary sphere.
:::

### The instruments

The King of Denmark gave Tycho the island of Hven in the Sound, and from 1576 to 1597 he observed there, at the observatory of Uraniborg, with instruments of a size and stability nobody had built before. The largest, the mural quadrant, was a brass arc of a quarter circle about 194 cm in radius, fixed to a wall that ran exactly north and south, so that it measured the altitude of a star at the moment it crossed the meridian, while a clock gave the moment.

At a radius of 194 cm, one minute of arc spans

194 cm × π/10800 = 0.564 mm  {#eq:minute}

along the arc. Lines engraved every minute would be 0.56 mm apart, too close to number and read. Tycho divided the arc instead by *transversals* ({{ref:fig:transversals}}): between an inner and an outer arc, the divisions every 10′ are joined by diagonals, and each diagonal carries ten dots, one for each minute. The edge of the sighting arm crosses one diagonal at one dot, and the dot gives the minutes. Reading where the edge falls between two dots gives a fraction of a minute.

::: figure transversals
{{svg:ch03.transversals}}
Thirty minutes of arc of a quadrant's limb at the radius of Tycho's mural quadrant, 194 cm, magnified on the page; over so short a stretch the two arcs are drawn straight. The divisions every 10′ are 5.64 mm apart along the arc. Each diagonal from the inner arc at one division to the outer arc at the next carries ten dots. An edge set at 13′ crosses the second diagonal at its third dot.
:::

A dot does not make an observation good to a minute. The sights must point where the eye thinks they point, the instrument must not bend, its zero must be known, the clock must keep time, and the light of a star near the horizon is bent upward by the air, by about half a degree at the horizon itself. Tycho measured his instruments' errors against one another, made tables of the refraction for the Sun and the stars, and observed each object many times. Modern reductions of his star catalogue put the positions of his reference stars within about a minute of arc.[@wesley1978tycho] The least count of his quadrant was a fraction of a minute; the uncertainty of an observation, all causes counted, was about 1′ to 2′, ten times smaller than Ptolemy's.

### Mars at opposition

Tycho observed every planet on every clear night he could for twenty years. Mars got special attention, and the observations that mattered most were those at opposition. At the moment the Earth passes between the Sun and Mars, the Earth stands on the line from the Sun to Mars, and the direction in which Mars is seen from the Earth is the same as the direction in which it would be seen from the Sun. The Earth's own motion drops out. An opposition gives the planet's *heliocentric longitude*, the longitude seen from the Sun, directly.

An opposition rarely falls on a night of observation. Tycho observed Mars on the nights round it and found the moment by interpolation, against the Sun's place given by his own solar theory. Johannes Kepler, his assistant from 1600, reduced twelve of these oppositions and printed them in a table in 1609, the dates in the Julian calendar, the times in hours after noon at Uraniborg, the longitudes in signs, degrees, minutes and seconds of the zodiac:[@kepler1609astronomia, chap. 15, 90]

| | Date (Julian) | Time after noon | Longitude, as printed | Longitude from the equinox |
|---|---|---|---|---|
| I | 18 Nov 1580 | 1 h 31 min | 6° 28′ 35″ Gemini | 66.476° |
| II | 28 Dec 1582 | 3 h 58 min | 16° 55′ 30″ Cancer | 106.925° |
| III | 30 Jan 1585 | 19 h 14 min | 21° 36′ 10″ Leo | 141.603° |
| IV | 6 Mar 1587 | 7 h 23 min | 25° 43′ 0″ Virgo | 175.717° |
| V | 14 Apr 1589 | 6 h 23 min | 4° 23′ 0″ Scorpio | 214.383° |
| VI | 8 Jun 1591 | 7 h 43 min | 26° 43′ 0″ Sagittarius | 266.717° |
| VII | 25 Aug 1593 | 17 h 27 min | 12° 16′ 0″ Pisces | 342.267° |
| VIII | 31 Oct 1595 | 0 h 39 min | 17° 31′ 40″ Taurus | 47.528° |
| IX | 13 Dec 1597 | 15 h 54 min | 2° 28′ 0″ Cancer | 92.467° |
| X | 18 Jan 1600 | 14 h 2 min | 8° 38′ 0″ Leo | 128.633° |
| XI | 20 Feb 1602 | 14 h 13 min | 12° 27′ 0″ Virgo | 162.450° |
| XII | 28 Mar 1604 | 16 h 23 min | 18° 37′ 10″ Libra | 198.619° |

A sign is 30° and the signs run from Aries at 0°, so 6° 28′ 35″ of Gemini, the third sign, is 60° + 6° + 28/60° + 35/3600° = 66.476°. The twelve places lie all round the orbit ({{ref:fig:oppositions}}), because each opposition comes 2 years and about 50 days after the last, when the Earth has gone round once and caught Mars a sign and a half further on.

::: figure oppositions
{{svg:ch03.oppositions_orbit}}
Tycho's twelve oppositions of Mars, 1580 to 1604, at the heliocentric longitudes Kepler printed, set on today's orbit of Mars with the Sun at the focus; the blue dots mark the Earth at each opposition, between the Sun and Mars. Opposition VII, of August 1593, fell near the perihelion, when Mars came nearest.
:::

How good are the twelve? Set beside the places today's orbit of Mars gives at the same moments, they scatter by 3.2′ root-mean-square. Most of the scatter is regular: Tycho's solar theory had the Sun running up to 7′ ahead of or behind its true place, as a sine of the season, and every moment of opposition was found against that Sun. With the error of the solar theory taken out, 1.4′ remains: the precision of the record.

::: sim
[Kepler's Mars: the ellipse against the equant](preset:MARS_ELLIPSE_AND_EQUANT) holds Kepler's table as printed (`simulation/datasets/tycho.py`, read from the 1609 printing, p. 90), with each date converted from the Julian calendar and each time from Uraniborg to Greenwich. The world is the Sun and Mars with their masses and Newton's gravitation between them, started from Mars's place and velocity at opposition I and stepped every 12 hours for one Martian year, 687 days; the orbit is the one gravitation gives, not a formula for an ellipse. The run's places, set beside the twelve printed ones, scatter by 3.24′ root-mean-square, and by 1.41′ once Tycho's solar theory (its eccentricity, 3584 parts in 100 000, from Kepler's chapter 5) is taken out of each place. The run keeps Mars on the ellipse of Kepler's equation to 0.17′ over the year, so the comparison tests Tycho's record, not the integration.
:::

A record good to a minute or two, at twelve places round the orbit, is a severe test. A theory of Mars must now put the planet, seen from the Sun, at each of these twelve longitudes within about 2′, and it must do so with the distances that the planet's places seen from the moving Earth require on all the other nights. Ptolemy's equant, and Copernicus's circles, had been fixed at the level of 10′. The question left is whether any arrangement of circles can be fitted to the new level.

## Problems

::: problem chord-36 derivation
The side of the regular decagon inscribed in a circle of radius R is R(√5 − 1)/2 (*Elements* XIII.9). Find crd 36° in Ptolemy's parts to three sexagesimal places, and check it against equation {{num:eq:chord}}.
::: shows
R = 60 gives 30(√5 − 1) = 37.082 03 = 37;4,55; 120 sin 18° = 37.082 03.
:::

::: problem jya-first conceptual
The first entry of Āryabhaṭa's table is 225, the arc 3¾° in minutes, though the half-chord is 224.8′. Show that for a small arc x (in radians) the half-chord R sin x differs from the arc Rx by about Rx³/6, and find the arc at which the difference first reaches half a minute when R = 3438.
::: shows
R x³/6 = 0.5 with R = 3438 gives x = 0.0955 rad = 5.5°; at 3¾° the difference is 0.16′, which rounds away.
:::

::: problem jupiter-distance estimate
From Ptolemy's epicycle of Jupiter, 11;30 parts on a deferent of 60, find Jupiter's distance from the Sun in units of the Earth's and compare it with today's 5.203. How large an error in the epicycle, in sixtieths of a part, would account for the difference?
::: shows
60/11.5 = 5.217; 60/5.203 = 11.53 parts, so 11;30 is 0;2 too small, an error of 2/60 of a part in 11;32.
:::

::: problem nova-bound estimate
Tycho read his instruments to about 1′. Suppose the new star of 1572 had shown a parallax of exactly 1′. How far away would it be, in Earth radii and in units of the Moon's distance? What does the absence of any measurable parallax allow you to say about its distance?
::: shows
1/sin 1′ = 3438 Earth radii, 57 lunar distances; no measurable parallax gives only a lower bound.
:::

::: problem synodic computational
The synodic period S of an outer planet (the time between oppositions) and its sidereal period T satisfy $1/S = 1/T_E − 1/T$, $T_E$ being the Earth's year. Derive this from the counting argument of this chapter, find S for Mars from T = 1.8809 years, and compare it with the interval between Tycho's oppositions I and II.
::: shows
The Earth gains one lap in each synodic period, $S/T_E − S/T = 1$, so S = 2.135 y = 779.9 d. From 18 November 1580 to 28 December 1582 is 770 days; the intervals between oppositions vary by tens of days about the mean because Mars's orbit is eccentric.
:::

## Further reading

- Claudius Ptolemy, *Almagest*, translated by G. J. Toomer (1984), Book I chapters 10–11 (the chord table) and Books IX–X (the planets and Mars).
- Otto Neugebauer, *A History of Ancient Mathematical Astronomy* (1975), for the Babylonian period relations and Ptolemy's methods.
- N. M. Swerdlow and O. Neugebauer, *Mathematical Astronomy in Copernicus's De Revolutionibus* (1984), for Copernicus's models and their antecedents at Marāgha and Damascus.
- Victor E. Thoren, *The Lord of Uraniborg* (1990), for Tycho's instruments and observing programme.
