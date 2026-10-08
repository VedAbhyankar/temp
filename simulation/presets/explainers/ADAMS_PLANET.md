### The question

On one of the last days of October 1845 John Couch Adams left a paper at the Royal Observatory, Greenwich, for the Astronomer Royal, George Airy. It gave an exterior planet that would account for the motion of Uranus (Airy's account, Memoirs of the RAS 16, 1847, p. 395):

| Mean Distance (assumed nearly in accordance with Bode's law) | 38·4 |
|---|---|
| Mean Sidereal Motion in 365·25 days | 1° 30′·9 |
| Mean Longitude, 1st October, 1845 | 323° 34′ |
| Longitude of Perihelion | 315° 55′ |
| Eccentricity | 0·1610 |
| Mass (that of the sun being unity) | 0·0001656 |

In September 1846 he sent Airy a second solution, at a mean distance a thirtieth less, a/a′ = 0.515 with Uranus's a = 19.191, so a′ = 37.264 AU: mean longitude 323°2′ on 6 October 1846, perihelion 299°11′, eccentricity 0.120615, mass 0.00015003 (Adams, *An explanation of the observed irregularities in the motion of Uranus*, 1846, arts. 48 and 57). Neither was published before Galle's discovery. Run as printed, where do they put the planet on 23 September 1846?

### The calculator's answer

Kepler's third law ties the two figures of 1845 together: a mean motion of 360°/a^1.5 a year, a in AU, at a = 38.4 is 1.51288° a year, 1°30′.77, beside the printed 1°30′.9; the printed motion belongs to a = 38.38, twice Adams's 19.191. The paper prints no equinox; his memoir counts longitudes from the equinox of the date (art. 30, "Precession = 30′"), and the elements are read so here. On its ellipse, worked as for Le Verrier's (`neptune.ellipse_state`), the planet of 1845 stands on 1 October 1845 at true longitude 326.625°, 32.296 AU out.

### In the scene

The Sun, Jupiter, Saturn, Uranus and Neptune as DE441 gives them at 1846 Nov 20.0 TDB, and Adams's two planets on their printed ellipses at that moment about DE441's Sun, each with its printed mass. A World steps them every five days for 730 days. The long runs behind them are those of Le Verrier's planet (`LE_VERRIERS_PLANET`), from 1690, each planet held as printed and Uranus's start fitted.

### Look

At t = 0, 1846 Nov 20.0. From the positions `tools/run_preset.py ADAMS_PLANET` prints: Neptune at 327.307° from the equinox of the date, 30.010 AU; Adams's planet of 1845 at 329.037°, 32.334 AU, 1.73° ahead; his planet of 1846 at 329.740°, 33.267 AU, 2.43° ahead.

At t = 730 days, 1848 Nov 19.0. Neptune at 331.719°, 29.989 AU; Adams's planet of 1845 at 333.265°, 32.432 AU, now 1.55° ahead; his planet of 1846 at 333.681°, 33.389 AU, 1.96° ahead. Neptune moved 4.41° in the two years, the planets 4.23° and 3.94°: each lies near its perihelion (315°55′ and 299°11′), where it moves faster than its mean motion, and Neptune overtakes them. Momentum and energy are kept within their ranges.

The long runs, each fitted to the places through 1845:

| Uranus run with | rms left | rms in longitude |
|---|---|---|
| Jupiter and Saturn only | 16.88″ | 23.87″ |
| Adams's planet of October 1845 | 14.81″ | 20.93″ |
| Adams's planet of September 1846 | 12.17″ | 17.20″ |
| Le Verrier's planet | 9.82″ | 13.87″ |

Galle's moment, 1846 Sep 23.46 TDB, every longitude from the equinox of the date:

| Planet | On its ellipse | Beside Galle's 326.867° |
|---|---|---|
| Adams, October 1845 | 328.703° | 1.836° ahead |
| Adams, September 1846 | 329.427° | 2.560° ahead |
| Le Verrier, August 1846 | 325.982° | 0.885° behind |

Galle's 326.867° is his sighting set at Le Verrier's distance, 33.06 AU (`LE_VERRIERS_PLANET`). Seen from the Earth, each planet is set beside the sighting reduced at its own distance (`neptune.reduced_place`): the planet of 1845, at 32.33 AU, lies 1.821° ahead of 326.882°, the planet of 1846, at 33.26 AU, 2.572° ahead of 326.854°. Beside DE441's Neptune, 326.959°, they lie 1.744° and 2.468° ahead.

On 4 August 1846 James Challis, searching at Cambridge on Airy's plan, wrote the planet down among his stars without knowing it; from his places Adams later worked its heliocentric longitude that day, 326°39′ (Monthly Notices 7, 1846, p. 148). Adams's elements of 1845 put it then at 328.410°, 1.76° from it. No source prints an uncertainty for these places: each verdict is undecided, and the separations are the result.

### What it shows

Adams's planet of 1845 met Galle's within two degrees, his second within three; each, carried back over the old sightings, takes up part of Uranus's stray and leaves more of it than Le Verrier's. His second solution, at a smaller distance, fitted the observations of 1843 to 1845 better and placed the planet farther from Galle's place: the place on the sky and the distance were bound together, and a better fit at the wrong distance moved the place (`NEPTUNE_INVERSE_PROBLEM`).

### Try

Change the stop to 3650 days and run: Adams's planets fall behind Neptune, the planet at 38 AU slowest, by Kepler's third law.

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
place, velocity = neptune.predicted_state("Adams, October 1845", float(day))
x = sun_x + Vector3(*(decimal(repr(c), METRE) for c in place))
v = sun_v + Vector3(*(decimal(repr(c), METRE_PER_SECOND) for c in velocity))
scene.add_body("Adams's planet (1845)", x=x, v=v, mass=sun * decimal(repr(0.0001656), DIMENSIONLESS))
place, velocity = neptune.predicted_state("Adams, Hypothesis II (September 1846)", float(day))
x = sun_x + Vector3(*(decimal(repr(c), METRE) for c in place))
v = sun_v + Vector3(*(decimal(repr(c), METRE_PER_SECOND) for c in velocity))
scene.add_body("Adams's planet (1846)", x=x, v=v, mass=sun * decimal(repr(0.00015003), DIMENSIONLESS))
scene.stop_at_time(decimal("63072000", SECOND))
```

### Sources

G. B. Airy, Memoirs of the RAS 16, 385 to 414 (1847), letter No. 11 on p. 395, read in the Internet Archive's scan (memoirsroyalast01socigoog); J. C. Adams, *An explanation of the observed irregularities in the motion of Uranus* (London, 1846; Appendix to the Nautical Almanac for 1851), arts. 31, 48 and 57, read in the Internet Archive's scan (explanationobse00Adam) and its page images; J. Challis, Monthly Notices of the RAS 7, 145 to 149 (1846); U. J. Le Verrier, Comptes rendus 23, 659 (1846), Galle's place; JPL Horizons, DE441; R. S. Park et al., AJ 161, 105 (2021), Table 2.
