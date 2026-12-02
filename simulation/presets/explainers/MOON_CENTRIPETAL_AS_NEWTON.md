### The question

Newton took the Moon's distance and month from the astronomers of his day and the Earth's size from Picard's survey. Taking his Moon's path as a circle, how fast does it move and how large is its acceleration toward the Earth, beside the modern figures?

### The calculator's answer

Newton computes with 60 Earth semidiameters (*Principia*, Book III, Prop. 4), each Picard's radius, 123 249 600 Paris feet over 2π = 6.3720 × 10⁶ m, so a = 3.8232 × 10⁸ m. His month, 27 d 7 h 43 min, is T = 2 360 580 s. Then v = 2πa/T = 1017.62 m/s and v²/a = 4π²a/T² = 2.7086 mm/s² toward the Earth.

### In the scene

A prescribed path, the Moon, on a circle of 60 semidiameters about the Earth at the origin. The run stops at 656 h, just past Newton's month. The step is 1 h.

### Look

At t = 0 s, the Moon is 3.823 × 10⁸ m out, moving at 1017.62 m/s at right angles to the line to the Earth; its acceleration, 2.7086 mm/s², points at the Earth.

At t = 590400 s, one step past the quarter turn, the Moon is at the top of the circle, moving along −x; its acceleration has turned with it to point down at the Earth, the same 2.7086 mm/s².

At t = 2361600 s, 1020 s past one revolution, the Moon is 1.04 × 10⁶ m past its start, the 1020 s at 1017.62 m/s, and the run stops.

### What it shows

Newton's Moon falls 1.354 mm from the straight line each second while moving sideways at 1 km/s, and the fall keeps it on the circle. His figures, without any law of gravitation, give the Moon's acceleration within 1 % of the modern one; the comparison with g/60² that made it a law is Tier 5's Moon test.

### Try

Set the Moon at 60½ semidiameters, Newton's correction of Tycho (`newton_distance(TYCHO_CORRECTED)`): the acceleration rises to 2.7312 mm/s².

### The measurement

Against the modern circle of MOON_CENTRIPETAL, 2.7233 ± 0.0011 mm/s² from the NASA fact sheet's distance and period, Newton's 2.7086 mm/s² is 0.54 % low, and his corrected 60½ semidiameters 0.29 % high. Newton lists five distances, from Tycho's 56½ to 60⅖ semidiameters, and gives none an uncertainty, so the comparison has no σ and its verdict is undecided; the spread of his own list, 7 %, is thirteen times the 0.54 % difference.

### Where the model stops

The circle is prescribed (A1.20); the real orbit's eccentricity, 0.055, swings the acceleration by about ±11 % over a month.

### Build it yourself

```python
from simulation.datasets.moon_test import newton_distance, newton_period
scene.set_axes(2)
scene.set_step_size(decimal("3600", SECOND))
earth = Vector2(0.0 * METRE, 0.0 * METRE)
moon = curvilinear.circle(earth, newton_distance(), Quantity(0.0), 2.0 * PI / newton_period())
scene.add_path("Moon", moon, pole=earth)
scene.stop_at_time(decimal("2361600", SECOND))
```

### Sources

The distance is the one Prop. IV of Newton's *Philosophiæ Naturalis Principia Mathematica* (1687), Book III, assumes, as the record `simulation/datasets/moon_test.py` prints it: "the mean distance of 60 diameters in the syzygies" (Motte's 1729 printing; semi-diameters is meant, as the rest of the proposition shows), beside "the distance will become about 60 1/2 semi-diameters" after Tycho's refractions are corrected. Newton's Earth is Picard's, 123 249 600 Paris feet for the circumference, and the Paris foot is the royal foot of 1799 as the record reads it. The period, 27 d 7 h 43 min, is Newton's printed figure. The figures are Newton's, as he printed them; the record gives each with its source and the ranges its printing allows. The Principia was read as the record cites it (Motte's translation, 1846 edition); it was not checked against the printed paper in this session.
