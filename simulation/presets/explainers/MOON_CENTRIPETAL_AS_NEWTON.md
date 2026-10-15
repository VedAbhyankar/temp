### The question

Newton took the Moon's distance and its month from the astronomers of his day and the Earth's size from Picard's survey, in his own units. Taking his Moon's path as a circle, how fast does Newton's Moon move, and how large is its acceleration toward the Earth, beside the modern figures?

### The calculator's answer

Newton's distance is 60 1/2 Earth semidiameters, Prop. IV's conclusion once Tycho's refractions are corrected, each semidiameter Picard's radius: 123 249 600 Paris feet over 2π, which is 6.3720 × 10⁶ m, so a = 3.8550 × 10⁸ m. His revolution, 27 d 7 h 43 min, is T = 2 360 580 s, so the rate is ω = 2π/T = 2.66171 × 10⁻⁶ rad/s, the speed v = ωa = 1026.10 m/s, and the normal acceleration v²/a = ω²a = 4π²a/T² = 2.73119 mm/s², toward the Earth. The modern figure, MOON_CENTRIPETAL's 2.72333 mm/s², is 0.29 % below it. Newton's own figures agree with the modern ones within 1 % without any law of gravitation, which Tier 1 does not have; the comparison with g / 60² is Tier 5's Moon test.

Newton's other astronomers' figure gives a different answer. Vendelin and Huygens had 60 semidiameters, and at that distance the same circle gives 2.7086 mm/s², 0.54 % below the modern figure. The Principia's conclusion is 60 1/2, and the scene uses it.

The circle is an idealization. The Moon's orbit has an eccentricity of about 0.055, so its distance runs about its mean by ±5.5 %, and its acceleration toward the Earth varies by about ±11 % over a month. Both circles here are the mean circles.

### In the scene

A flat scene with one prescribed path, the Moon, on a circle of 60 1/2 semidiameters about the Earth at the origin, read every hour. The pole is the Earth. The scene stops at 656 h, just past one month of 27 d 7 h 43 min.

### Look

Put this scene beside MOON_CENTRIPETAL: the two circles differ by 0.3 % in radius and 0.3 % in acceleration. Show N and the normal part.

At t = 0 s, the Moon is at (3.8550 × 10⁸, 0) m moving at (0, 1026.10) m/s. v²/ρ = 0.00273119 m/s², dv/dt = 0. About the Earth, a_r = −rθ̇² = −0.00273119 m/s² and a_θ = 0.

At t = 604800 s, one week on, the Moon is a quarter of a turn and a little more round, its acceleration the same size and turned with it.

### What it shows

Newton's Moon falls toward the Earth by 2.73 mm/s² while moving sideways at a little over 1 km/s: in one second it falls ½ × 2.73 mm = 1.37 mm from the straight line, and that fall keeps it on the circle. The circle is the same kind of circle as the modern one; only the figures Newton had were different, and they give the same fall to 0.3 %.

### Try

Set the Moon at 60 semidiameters, as Vendelin and Huygens had it: the normal acceleration falls to 2.7086 mm/s², 0.54 % below the modern figure.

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

The distance is Prop. IV's conclusion of Newton's *Philosophiæ Naturalis Principia Mathematica* (1687), Book III, as the record `simulation/datasets/moon_test.py` prints it: "the distance will become about 60 1/2 semi-diameters" after Tycho's refractions are corrected. Newton's Earth is Picard's, 123 249 600 Paris feet for the circumference, and the Paris foot is the royal foot of 1799 as the record reads it. The period, 27 d 7 h 43 min, is Newton's printed figure. The figures are Newton's, as he printed them; the record gives each with its source and the ranges its printing allows. The Principia was read as the record cites it (Motte's translation, 1846 edition); it was not checked against the printed paper in this session.
