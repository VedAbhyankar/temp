### The question

William Herschel found Uranus in 1781. By 1821 Alexis Bouvard's tables fitted its places, and by the 1840s it had strayed from them by minutes of arc. Urbain Le Verrier asked the inverse question: what unseen planet, pulling by Newton's law, would make Uranus stray just so? On 31 August 1846 he gave its place for 1 January 1847, true heliocentric longitude 326°32', at 33.06 AU from the Sun, on an orbit of semi-major axis 36.154 AU and eccentricity 0.10761 (Comptes rendus 23, pp. 432 to 433). Johann Galle saw the planet at Berlin on 23 September 1846, the day Le Verrier's letter arrived; Le Verrier reduced the place to 326°52' heliocentric, carried it to 1 January 1847 as 327°24', and wrote the difference: 0°52' (Comptes rendus 23, p. 659). Can Newton's law, run from 1781, find the planet again?

### The calculator's answer

None: Uranus under the Sun alone would run Kepler's ellipse, but under Jupiter, Saturn and a ninth body it has no closed form, and the inverse problem has none either. The answer is a fit. What can be said by hand is the size of the effect: in 1821, when Uranus overtook Neptune, the two were 10.9 AU apart, and Neptune's pull on Uranus, G M_N / d², was 1.6 × 10⁻⁴ of the Sun's, G M_S / r² at r = 19.3 AU. Over decades a pull that small moves a planet by arcminutes.

### In the scene

The Sun, Jupiter, Saturn, Uranus and Neptune in three axes, placed and moving as JPL's Horizons gives them (DE441) at 1820 Dec 23.0 TDB, each mass its G M from Park et al. (2021), Table 2, over G's middle. A World steps them every five days under velocity Verlet for 730 days, across the conjunction of Uranus and Neptune.

The 66 years behind the prediction are the long runs (`simulation/predictions.py`, A5.29), precomputed by `tools/long_runs.py uranus` with their seed and re-run by a slow test. Each starts at 1781 Jan 1.0 TDB from DE441, with the four inner planets folded into the Sun as one mass at their centre of mass, and steps at five and at two and a half days. The sky they are set beside is DE441's Uranus every 100 days, its heliocentric direction: a stand-in for the observations Le Verrier reduced, good to a small fraction of an arcsecond, where his were good to a few arcseconds. Run with Neptune and nothing fitted, Uranus keeps to that sky to 0.05 arcseconds rms at the finer step (0.18 at the coarser): the model closes.

### Look

At t = 0, 1820 Dec 23. Uranus is at heliocentric longitude 271.53° (ecliptic of J2000), 19.33 AU out; Neptune at 273.10°, 30.24 AU out, 1.57° ahead; they are 10.95 AU apart.

At t = 730 days, 1822 Dec 23. Uranus at 279.90°, Neptune at 277.41°: Uranus has passed it and leads by 2.49°, the two 10.84 AU apart. The momentum and energy are kept within their ranges. Before the conjunction Neptune drew Uranus forward along its orbit, after it back: the sign of Uranus's stray turned here.

The long runs, in four steps.

Bouvard's way. Uranus's start fitted to its places through 1820, under the known planets, misses them by 0.36 arcseconds rms over the years fitted. Run on, it strays: −9.3 arcseconds in longitude by 1824 Oct, −69 by 1835 Oct, −158 by 1845 Jan 26, −175 by 1846 Sep 18, nearly three minutes of arc.

Le Verrier's test of the known planets. Fitted to every place through 1845, Uranus's start leaves 5.0 arcseconds rms and up to 19.8, in a wave: no orbit under the Sun, Jupiter and Saturn alone fits a sky Neptune pulls.

The inverse problem. An unseen planet is added on a circle in the ecliptic about the Sun, prograde, of a radius chosen beforehand, the trial Adams made first in 1843 (Monthly Notices 7, p. 149); its G M and its starting longitude are fitted with Uranus's start to the places through 1845, from four first guesses (0°, 90°, 180° and 270°), the best fit kept. The eccentric fit, from a grid of 24 first guesses and from 1690, is [The inverse problem: where, and how far](preset:NEPTUNE_INVERSE_PROBLEM). Its place on 1 January 1847, counted from the mean equinox of that day (the J2000 longitude plus the general precession, −2.1365°):

| Circle | rms left | Its G M (m³/s²) | Its longitude, 1847 Jan 1 | Beside Galle's 327.40° |
|---|---|---|---|---|
| 30 AU | 0.496″ | 6.38 × 10¹⁵ | 328.63° | 1.23° ahead |
| 33 AU | 0.51″ | 1.06 × 10¹⁶ | 321.18° | 6.22° behind |
| 36.154 AU | 0.52″ | 1.64 × 10¹⁶ | 314.92° | 12.48° behind |
| 38.4 AU | 0.97″ | 6.22 × 10¹⁶ | 146.89° | the far side of the sky |

Halving the step moves no longitude by a thousandth of a degree. Neptune's own G M is 6.84 × 10¹⁵ m³/s²: the 30 AU circle weighs it within 7 %. Le Verrier's elements, eccentric, put it at 326.53°, 0.87° behind Galle's carried place.

The check of the reduction. DE441's Neptune at Galle's moment, 11 h 06 m UT on 23 September, is at 326.959° from the equinox of the date, 5.6 arcminutes from the 326°52' Le Verrier reduced from Galle's observation. The gap is the distance: Galle saw a direction from the Earth, and Le Verrier set the planet on it at his own 33.06 AU; set there from DE441's Earth and Neptune, the direction gives 326.860°, 0.4 arcminutes from his figure (`neptune.reduced_place`). DE441's Neptune is on 1 January 1847 at 327.561°, 9.6 arcminutes from the 327°24' he carried it to with his own planet's motion. No source prints an uncertainty for these places, so each verdict is undecided and the separations above are the result.

### What it shows

A planet's stray of three minutes of arc, a tenth of the Moon's width, was enough to weigh and place a planet no one had seen. Newton's law run from 1781 shows each step of it: the orbit fitted to the early places fails by 158 arcseconds by 1845; no orbit under the known planets fits them all; a ninth planet does, to half an arcsecond.

It also shows what the inverse problem could and could not decide. The residuals fix where the unseen planet pulled hardest, the conjunction of 1821, far better than they fix its distance: circles of 30, 33 and 36.154 AU fit almost equally well, and each puts the planet somewhere else in 1846. A circle at Le Verrier's distance misses by 12.5°, and Kepler's third law gives the miss. Every circle that fits puts the planet within 0.5° to 0.7° of Neptune at the conjunction of 1821 Sep 28 (DE441: Neptune at 274.75° in the ecliptic of J2000; the 30, 33 and 36.154 AU fits at 275.43°, 275.35° and 275.22°, each run back from its 1847 place at its own mean motion). From there each moves at n = 360°/a^1.5 a year, a in AU: 1.656° a year at 36.154 AU, against Neptune's 2.175° a year over the 25.26 years to 1847, 2.183° on its mean distance of 30.07 AU. The difference, 0.519° a year for 25.26 years, is 13.12°; less the 0.48° lead at the conjunction it is 12.64° on 1 January 1847, the run's 12.48° behind Galle's carried place plus the 0.16° by which DE441's Neptune lies ahead of it (`neptune.drift_deg`). His eccentric orbit, fitted with its perihelion, placed it within 0.9°, and the true distance, near 30 AU, places it within 1.2° even on a circle. Le Verrier asked the search to run from 321° to 335° of heliocentric longitude (the same memoir), wide for this reason.

### Try

Set the step to twenty days, 1 728 000 s, and run again. The stop at 730 days falls inside a step, so the run ends at 740 days, with Uranus at 280.015° and Neptune at 277.468°, Uranus leading by 2.546°. In those ten extra days Uranus gains on Neptune at 0.0117° − 0.0060° a day, 0.057°, which takes the five-day run's 2.49° to 2.55°: the twentyfold coarser step agrees to a few thousandths of a degree. A conjunction takes years to pass, which is why the long runs can step five days at a time.

### Build it yourself

```python
scene.set_axes(3)
scene.set_step_size(decimal("432000", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
for name in ("Sun", "Jupiter", "Saturn", "Uranus", "Neptune"):
    x, v = horizons.state(f"b{horizons.HORIZONS_ID[name]}_1781_1847.txt", "2386157.500000000")
    scene.add_body(name, x=x, v=v, mass=horizons.gm(name) / Quantity(G.value, G.dimension))
scene.stop_at_time(decimal("63072000", SECOND))
```

### Sources

U. J. Le Verrier, Comptes rendus 23 (1846), pp. 430 to 436 (31 August) and 657 to 659 (5 October, with Galle's place), read in the Internet Archive's scan; JPL Horizons, DE441, retrieved 2026-10-07; R. S. Park et al., AJ 161, 105 (2021), Table 2; N. Capitaine, P. T. Wallace and J. Chapront, A&A 412, 567 (2003), the precession p_A as coded in ERFA; MIT 8.01 Fall 1999 (Lewin), Lecture 22 (Kepler's laws).
