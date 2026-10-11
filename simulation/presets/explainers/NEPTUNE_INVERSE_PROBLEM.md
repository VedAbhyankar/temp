### The question

Le Verrier bounded the planet's semi-major axis between 35.04 and 37.90 AU and placed it at 326°32′ on 1 January 1847 (Comptes rendus 23, pp. 432 and 434); Adams assumed 38.4 AU, then 37.26. The planet Galle found lies at 30 AU, a seventh to a fifth nearer than any of them, and yet each placed it within three degrees. What did Uranus's stray fix about the planet, and what did it leave open?

### The calculator's answer

Kepler's third law gives the spread a wrong distance makes. A planet at a AU moves n = 360°/a^1.5 a year: 2.191° at 30 AU, 1.899° at 33, 1.656° at 36.154, 1.513° at 38.4. Two planets that stand together at the conjunction of Uranus and Neptune, 1821 Sep 28 (DE441), are apart 25 years later, at Galle's moment, by

  Δλ = 360° (a₁^−1.5 − a₂^−1.5) × 24.99 years,

13.36° for circles of 30 and 36.154 AU and 16.94° for 30 and 38.4 AU (`neptune.drift_deg`). An eccentric orbit moves faster than its mean near perihelion and slower near aphelion, so an eccentricity fitted with the distance can take up part of that spread.

### In the scene

The Sun, Jupiter, Saturn, Uranus and Neptune as DE441 gives them at 1846 Nov 20.0 TDB, stepped by a World every five days for 730 days: the planets the inverse problem was set beside.

The inverse problem is a long run (`neptune.family_member`, A5.29), precomputed by `tools/long_runs.py neptune` with its seed. From 1690 Jan 1.0 Uranus runs under the Sun, Jupiter and Saturn and an unseen planet on an ellipse in the ecliptic of fixed semi-major axis. Ten numbers are fitted together to DE441's Uranus every 100 days from 1690 to 1845, by Gauss-Newton with the step halved while it raises the sum of squares: Uranus's start (six), the planet's G M, its mean longitude on 1 January 1847, and e sin ϖ and e cos ϖ, which carry the eccentricity and the perihelion and stay smooth through e = 0. At a = 36.154 AU, Le Verrier's axis, the fit starts from a grid of 24 first guesses: mean longitudes 0°, 30°, ..., 330°, each with e = 0 and with e = 0.1, perihelion opposite. At 30, 33 and 38.4 AU it starts from the best of those 24. A further 12 first guesses at each of those axes (mean longitudes every 30°, e = 0; `neptune.axis_check`, run on demand and kept out of the precomputed run) find no lower least: 0.420″ at 30 AU from two of them, 0.453″ at 33 AU from two, 0.533″ at 38.4 AU from one, the rest in valleys of 0.461″ to 151″. Every rms is read at a step of five days; a step of two and a half moves the closing run with Neptune from 0.365″ to 0.104″, the share of the step in a run with nothing fitted. The fits take that share up in Uranus's start: the four in the table below, refitted at 2.5 days from their own parameters, move by less than 0.002″ rms and 0.032° in place; the error of the places at five days is then about 4/3 of that, 0.042°, the range the evidence gives them (A5.29, an estimate).

### Look

At t = 0, 1846 Nov 20.0, `tools/run_preset.py NEPTUNE_INVERSE_PROBLEM` puts Neptune at heliocentric longitude 327.307° from the equinox of the date, 30.010 AU out, and Uranus at 12.726°, 20.016 AU; at t = 730 days Neptune at 331.717°, Uranus at 20.650°.

The grid at 36.154 AU. All 24 fits finish. Four (first guesses 270° and 300°, each with both eccentricities) reach the same least: 0.500″ rms, G M = 7.82 × 10¹⁵ m³/s², e = 0.209, perihelion at 204.8°. One more reaches 0.960″, the rest stop between 2.4″ and 55″ in other valleys of the sum of squares, with the planet anywhere on the sky.

The family across distances, each the least the fit found:

| Axis | rms left | G M (10¹⁵ m³/s²) | e | Place, 1822 Jan 1 | Place at Galle's moment | Beside Galle's 326.867° |
|---|---|---|---|---|---|---|
| 30 AU | 0.420″ | 6.82 | 0.012 | 272.79° | 327.10° | 0.24° ahead |
| 33 AU | 0.453″ | 7.25 | 0.115 | 274.53° | 321.96° | 4.91° behind |
| 36.154 AU | 0.500″ | 7.82 | 0.209 | 275.72° | 318.78° | 8.09° behind |
| 38.4 AU | 0.533″ | 8.20 | 0.263 | 276.37° | 317.25° | 9.62° behind |

Every place is from the mean equinox of the date. Neptune's own G M is 6.84 × 10¹⁵ m³/s², and DE441 puts it on 1822 Jan 1 at 272.82°, at Galle's moment at 326.96°. Galle's 326.867° is his sighting set at Le Verrier's 33.06 AU (`LE_VERRIERS_PLANET`); set at 30, 36.154 and 38.4 AU it lies at 326.960°, 326.777° and 326.725° (`neptune.reduced_place`), so the last column moves by less than 0.15° when each fit is set beside the sighting at its own distance.

### What it shows

Uranus's stray fixes where the unseen planet pulled hardest. Every fit in the family, from 30 to 38.4 AU, puts it within 3.6° of Neptune at the start of 1822, three months after the conjunction, and leaves Uranus within 0.42″ to 0.53″ rms: the residuals barely distinguish 30 AU from 38.4. The distance stays open, and each distance carries its own mean motion forward. From 1822 to Galle's moment the 30 AU fit moves 54.31°, the 38.4 AU fit 40.88°: Kepler's 16.8° on circles over those 24.73 years, less the 3.3° the two fits' eccentricities take up (0.26 and 0.012), a spread of 9.9° by 1846 from 3.6° in 1822.

The fit at Le Verrier's axis, against a sky without error, misses Galle's place by 8.1°, where Le Verrier's own elements at that axis missed by 0.9° (`LE_VERRIERS_PLANET`). His fit differed in three ways: observations with errors of a few arcseconds, and old sightings with errors up to 20″ (his p. 437); nineteen sightings before 1781 where this sky has a place every 100 days; and his own weights. These runs do not separate the three. At 30 AU the fit finds Neptune itself: e = 0.012 (Neptune's is 0.009), its G M 0.30 % below Neptune's, its place 0.24° from Galle's reduced place and 0.15° from DE441's Neptune.

### Try

Load `UNSEEN_PLANET_FOUND` beside this preset: its circles, fitted from 1781 alone with four first guesses, show the same pattern, the place fixed at the conjunction and spread by 1846 in proportion to the error in distance.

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
scene.stop_at_time(decimal("63072000", SECOND))
```

### Sources

U. J. Le Verrier, Comptes rendus 23 (1846), pp. 428 to 438; J. C. Adams, *An explanation of the observed irregularities in the motion of Uranus* (London, 1846); G. B. Airy, Memoirs of the RAS 16 (1847), p. 395; JPL Horizons, DE441, retrieved 2026-10-07; R. S. Park et al., AJ 161, 105 (2021), Table 2; MIT 8.01 Fall 1999 (Lewin), Lecture 22 (Kepler's laws).
