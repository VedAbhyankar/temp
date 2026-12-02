### The question

The Moon goes round the Earth once in a sidereal month at about 60 Earth radii. Taken as a circle, how fast does it move, and how large is its acceleration toward the Earth?

### The calculator's answer

With a = 384 400 km and T = 27.3217 d = 2 360 594.9 s: ω = 2π/T = 2.6617 × 10⁻⁶ rad/s, v = ωa = 1023.16 m/s, and the acceleration toward the Earth v²/a = 4π²a/T² = 2.723 mm/s².

### In the scene

A prescribed path, the Moon, on a circle of 384 400 km about the Earth at the origin. The run stops at 656 h, just past one sidereal month. The step is 1 h.

### Look

At t = 0 s, the Moon is 3.844 × 10⁸ m out, moving at 1023 m/s; its acceleration, 2.723 mm/s², points at the Earth, and nothing changes its speed.

At t = 604800 s, a week on, it has turned a quarter and 0.039 rad more; its acceleration has the same size and has turned with it.

At t = 2361600 s, one month and 1005 s, it is 1028 km past its start, the 1005 s at 1023 m/s.

### What it shows

The Moon falls toward the Earth at 2.72 mm/s² while moving sideways at 1 km/s: each second it falls 1.36 mm from the straight line, and that fall keeps it on the circle. Newton set this figure beside the fall of bodies at the surface (*Principia*, Book III, Prop. 4; MOON_CENTRIPETAL_AS_NEWTON).

### Try

Put the Moon at 384 000 km: the acceleration falls in proportion, to 2.720 mm/s².

### The measurement

The distance and period are the NASA Moon Fact Sheet's, 384 400 km and 27.3217 d, each to half a unit of its last place, so v = 1023.16 ± 0.14 m/s and the acceleration 2.7233 ± 0.0011 mm/s².

### Where the model stops

The circle is prescribed (A1.20): the real orbit has an eccentricity of 0.055, so the distance runs from about 363 000 to 406 000 km and the acceleration toward the Earth varies by about ±11 % over a month.

### Build it yourself

```python
from simulation.datasets.moon_test import MOON_MEAN_DISTANCE, MOON_SIDEREAL_PERIOD
scene.set_axes(2)
scene.set_step_size(decimal("3600", SECOND))
earth = Vector2(0.0 * METRE, 0.0 * METRE)
moon = curvilinear.circle(earth, MOON_MEAN_DISTANCE, Quantity(0.0), 2.0 * PI / MOON_SIDEREAL_PERIOD)
scene.add_path("Moon", moon, pole=earth)
scene.stop_at_time(decimal("2361600", SECOND))
```

### Sources

The Moon's mean distance and sidereal period are the NASA fact sheet's: D. R. Williams, "Moon Fact Sheet", NASA
Space Science Data Coordinated Archive (last updated 11 January 2024), retrieved 2026-10-08, which prints the
semimajor axis 0.3844 × 10⁶ km and the revolution period 27.3217 d and no uncertainty. Each carries half its least
count either side, 10⁵ m and 10⁻⁴ d, as `simulation/datasets/moon_test.py` records them, and the day is 86 400 s by
definition. The semimajor axis of a perturbed orbit is a defined mean, and the eccentricity of 0.055, a distance that
runs ±5.5 % about it, is the far larger limit on the circular model. Isaac Newton, *Philosophiæ Naturalis Principia
Mathematica* (1687), Book III, Prop. 4. The fact sheet was read from its web page; the Principia was not checked
against the printed paper in this session.
