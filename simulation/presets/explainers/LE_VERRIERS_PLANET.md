### The question

On 31 August 1846 Urbain Le Verrier gave the Academy of Sciences the planet that made Uranus stray, every longitude "comptée à partir de l'équinoxe du 1er janvier 1847", the orbit in the ecliptic (Comptes rendus 23, p. 432):

| Demi-grand axe de l'orbite | 36,154 |
|---|---|
| Durée de la révolution sidérale | 217ans,387 |
| Excentricité | 0,107.61 |
| Longitude du périhélie | 284° 45′ |
| Longitude moyenne au 1er janvier 1847 | 318.47 |
| Masse | 1/9300 |

In today's words: semi-major axis a = 36.154 AU, period 217.387 years, eccentricity e = 0.10761, longitude of perihelion ϖ = 284°45′, mean longitude L = 318°47′ on 1 January 1847, mass 1/9300 of the Sun's. From them he gave the planet's place that day, "Longitude héliocentrique vraie 326°32′, Distance au Soleil 33,06". Johann Galle found the planet at Berlin on 23 September 1846, and Le Verrier reduced its place to heliocentric longitude 326°52′ (p. 659). Run as printed, do his elements give his place, account for the stray of Uranus, and meet Galle's planet?

### The calculator's answer

The place is Kepler's ellipse, worked by hand. The mean anomaly is M = L − ϖ = 318°47′ − 284°45′ = 34.033°. Kepler's equation E − e sin E = M, solved by Newton's method from E = M, gives the eccentric anomaly E = 37.813°. The true anomaly follows from tan(ν/2) = √((1 + e)/(1 − e)) tan(E/2): ν = 41.772°. The true longitude is ν + ϖ = 41.772° + 284.750° = 326.522°, which is 326°31.3′, within a minute of arc of his 326°32′; the distance r = a (1 − e cos E) = 33.080 AU, 0.02 AU beyond his 33.06, a difference his page does not explain. Kepler's third law, T = a^1.5 years for a in AU, gives 36.154^1.5 = 217.387 years: his period, digit for digit.

### In the scene

The Sun, Jupiter, Saturn, Uranus and Neptune in three axes, placed and moving as DE441 gives them at 1846 Nov 20.0 TDB, each mass its G M over G's middle; beside them, Le Verrier's planet on his ellipse at that moment, about DE441's Sun, its mass 1/9300 of the Sun's. A World steps them every five days under velocity Verlet for 730 days.

The 157 years behind the prediction are a long run (`simulation/neptune.py`, A5.29), precomputed by `tools/long_runs.py neptune` with its seed. It starts at 1690 Jan 1.0 TDB, the year of Flamsteed's first sighting, from DE441, the four inner planets folded into the Sun. Le Verrier's planet enters on his ellipse, carried back from 1847 to 1690 by Kepler's equation and set about the centre of mass of the Sun, Jupiter, Saturn and Uranus: a planet set about the Sun alone takes on the Sun's 13 m/s swing about that centre, and its run drifts 1.25° from its ellipse by 1847. Run forward, the planet comes back on 1 January 1847 to 326.556°, 123″ from the ellipse's place. Uranus's start is fitted, with the planet held as printed, to DE441's Uranus every 100 days from 1690 to 1845, a stand-in for the observations Le Verrier reduced: 19 old sightings from 1690 to 1771 and 262 from 1781 to 1845 (p. 429).

### Look

At t = 0, 1846 Nov 20.0. From the positions `tools/run_preset.py LE_VERRIERS_PLANET` prints, Neptune lies at heliocentric longitude 327.307° from the equinox of the date, 30.010 AU out; Le Verrier's planet at 326.294°, 33.072 AU out: 1.01° behind, 3.06 AU farther.

At t = 730 days, 1848 Nov 19.0. Neptune at 331.717°, 29.987 AU; Le Verrier's planet at 330.232°, 33.228 AU. Neptune moved 4.41° in the two years, his planet 3.94°: Kepler's third law at 30 and 33 AU, 2.18° and 1.66° a year on their mean distances, with his planet near perihelion moving faster than its mean. The gap has grown from 1.01° to 1.49°. Momentum and energy are kept within their ranges.

The long run, in three lines, each fitted to the places through 1845:

| Uranus run with | rms left, longitude and latitude | rms in longitude | the worst |
|---|---|---|---|
| Jupiter and Saturn only | 16.88″ | 23.87″ | 73.7″ |
| Le Verrier's planet, as printed | 9.82″ | 13.87″ | 38.8″ |
| Neptune, as DE441 gives it, nothing fitted | 0.104 (0.365 at five days)″ | | |

Halving the step moves each rms by less than 0.003″. Le Verrier's own table of his theory against the observations from 1781 to 1845 (p. 437) leaves 26 residuals of rms 1.76″, the largest 5.4″; the old sightings he matched to 19.9″ (Flamsteed, 1690), 7.4″ (Lemonnier, 1750) and less.

Galle's moment, 1846 Sep 23.46 TDB. On his ellipse, Le Verrier's planet stands at 325.982° from the equinox of the date; Galle's planet, as Le Verrier reduced it, at 326.867°: 0.885° apart. Galle saw a direction from the Earth, and a heliocentric longitude needs a distance too: Le Verrier set the planet on Galle's line at his own 33.06 AU. Done so from DE441's Earth and Neptune, the reduction gives 326.860°, 0.4′ from his figure (`neptune.reduced_place`); his planet stands at 33.06 AU at that moment, so the 0.885° is a separation on the sky, 0.879° by the reduction redone. DE441's Neptune, at its own 30.01 AU on the same line, lies at 326.959°, 0.978° ahead of his planet. On 1 January 1847 the long run puts it at 326.556°, beside Galle's planet carried to that day, 327.400°. No source prints an uncertainty for Galle's place, so the verdict is undecided and the separation is the result.

### What it shows

Le Verrier's elements, run as printed, give his printed place to a minute of arc and meet Galle's planet within a degree. Run back over 157 years they take up two thirds of the stray that Jupiter and Saturn leave (in the sum of squares), and leave 13.87″ rms in longitude against a sky DE441 reckons true: a planet twice Neptune's mass at 36 AU, where Neptune is at 30, mimics Neptune's pull over the decades that matter and departs from it outside them. His table matched the observations of his day to 1.76″ rms; he fitted his planet's elements and Uranus's together to observations with errors of their own, where this run holds the planet fixed and sets it beside a sky without error, and these runs do not say how much of the difference each part makes.

### Try

Change the stop to 3650 days, 315 360 000 s, and run: the gap between Le Verrier's planet and Neptune keeps growing: by 0.24° a year in the two years shown, while his planet is near its perihelion, and by 0.53° a year on the mean motions, 2.18° and 1.66° a year.

### Build it yourself

```python
scene.set_axes(3)
scene.set_step_size(decimal("432000", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
day = "2395620.500000000"
for name in ("Sun", "Jupiter", "Saturn", "Uranus", "Neptune"):
    x, v = horizons.state(f"b{horizons.HORIZONS_ID[name]}_1690_1847.txt", day)
    scene.add_body(name, x=x, v=v, mass=horizons.gm(name) / Quantity(G.value, G.dimension))
sun_x, sun_v = horizons.state("b10_1690_1847.txt", day)
sun = horizons.gm("Sun") / Quantity(G.value, G.dimension)
place, velocity = neptune.predicted_state("Le Verrier", float(day))
x = sun_x + Vector3(*(decimal(repr(c), METRE) for c in place))
v = sun_v + Vector3(*(decimal(repr(c), METRE_PER_SECOND) for c in velocity))
scene.add_body("Le Verrier's planet", x=x, v=v, mass=sun * decimal(repr(1 / 9300), DIMENSIONLESS))
scene.stop_at_time(decimal("63072000", SECOND))
```

### Sources

U. J. Le Verrier, Comptes rendus 23 (1846), pp. 428 to 438 (31 August: the elements on p. 432, the bounds on pp. 434 to 436, the residuals on p. 437) and 657 to 659 (5 October, with Galle's place), read in the Internet Archive's scan (comptesrendusheb23acad) and checked on its page images; JPL Horizons, DE441, retrieved 2026-10-07; R. S. Park et al., AJ 161, 105 (2021), Table 2; N. Capitaine, P. T. Wallace and J. Chapront, A&A 412, 567 (2003), the precession p_A; J. Meeus, *Astronomical Algorithms* (1991), ch. 7 and ch. 30 (Kepler's equation); MIT 8.01 Fall 1999 (Lewin), Lecture 22 (Kepler's laws).
