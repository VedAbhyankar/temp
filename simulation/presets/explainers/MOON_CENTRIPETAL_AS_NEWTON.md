### The question

Newton took the Moon's distance and its month from the astronomers of his day and the Earth's size from Picard's survey, in his own units. Taking his Moon's path as a circle, how fast does Newton's Moon move, and how large is its acceleration toward the Earth, beside the modern figures?

### The calculator's answer

Newton's distance is 60 Earth semidiameters, the figure Prop. IV assumes and computes with ("Let us assume the mean distance of 60 semi-diameters in the syzygies"), each semidiameter Picard's radius: 123 249 600 Paris feet over 2π, which is 6.3720 × 10⁶ m, so a = 3.8232 × 10⁸ m. His revolution, 27 d 7 h 43 min, is T = 2 360 580 s, so the rate is ω = 2π/T = 2.66171 × 10⁻⁶ rad/s, the speed v = ωa = 1017.62 m/s, and the normal acceleration v²/a = ω²a = 4π²a/T² = 2.70862 mm/s², toward the Earth, 0.54 % below the modern figure, MOON_CENTRIPETAL's 2.72333 mm/s². Newton's own figures agree with the modern ones within 1 % without any law of gravitation, which Tier 1 does not have; the comparison with g / 60² is Tier 5's Moon test.

Newton's 60 is Vendelin's and Huygens's figure among the five he lists (59 to 60 2/5, and Tycho's 56 1/2). Correcting Tycho's refractions, he writes, "the distance will become about 60 1/2 semi-diameters"; at 60 1/2 the same circle gives 2.73119 mm/s², 0.29 % above the modern figure. He computes with the round 60.

The circle is an idealization. The Moon's orbit has an eccentricity of about 0.055, so its distance runs about its mean by ±5.5 %, and its acceleration toward the Earth varies by about ±11 % over a month. Both circles here are the mean circles.

### In the scene

A flat scene with one prescribed path, the Moon, on a circle of 60 semidiameters about the Earth at the origin, read every hour. The pole is the Earth. The scene stops at 656 h, just past one month of 27 d 7 h 43 min.

### Look

At t = 0 s, the Moon is at (3.82319 × 10⁸ ± 3e-7, 0) m, 60 semidiameters out along x, and moves at (0, 1017.62 ± 2.6e-12) m/s, straight up. Its acceleration is (−0.00270862 ± 4.4e-18, 0) m/s², toward the Earth at the origin. The run gives the normal part v²/ρ as 0.00270862 ± 1.5e-17 m/s² and the tangential part as zero to within 1.6e-18 m/s². The radius of curvature is ρ = 3.82319 × 10⁸ m, equal to the distance from the Earth, as it must be on a circle about the pole. Look at the arrow: it points at the Earth, and the Moon's velocity is at right angles to it.

At t = 590400 s, the step after the quarter turn, the Moon is at (−259494 ± 3.7e-7, 3.82319 × 10⁸ ± 7.2e-7) m. The quarter turn itself falls at 590145 s, which the 3600 s steps do not land on, so the run's reading is 255 s past it. The Moon has moved a quarter of a turn, to the top of the circle, and its velocity is now (−1017.62, −0.690698) m/s, horizontal to within 0.00068 rad. The acceleration is still (1.84 × 10⁻⁶, −0.00270862 ± 7.9e-18) m/s², pointing down at the Earth. The run gives a_r = −0.00270862 ± 1.9e-17 m/s², the fall toward the centre, the same size as at 0 s, and a_θ at zero. Look at the arrow: it has turned with the Moon, from pointing along x at the start to pointing along y at the quarter turn, and its length has not changed.

At t = 2 361 600 s, the run stops by its own stop, at 656 h. The Moon's period is 2 360 580 s, so this is 1020 s past one revolution. The Moon is at (3.82317 × 10⁸ ± 1.8e-6, 1.03797 × 10⁶ ± 1.4e-6) m, its velocity is (−2.76279, 1017.62) m/s, and its fall toward the centre is still 0.00270862 ± 4.2e-17 m/s². It is 1.04 × 10⁶ m above the starting line through the Earth, the distance its 1020 s of motion covers at 1017.62 m/s. The curvature stays at 2.61562 × 10⁻⁹ 1/m, so the path is still the circle.

### What it shows

Newton's Moon falls toward the Earth by 2.70862 mm/s² at every moment of its month, while moving sideways at 1017.62 m/s. In one second it falls ½ × 2.70862 mm/s² × (1 s)² = 1.354 mm from the straight line by hand, and that fall keeps it on the circle. The acceleration keeps its size and turns with the Moon, so the normal part is the whole of the acceleration at every moment, and the tangential part is zero.

The 2D/3D switch: this preset is in two axes, x and y, the plane of the Moon's orbit about the Earth at the origin. Switching to 3D keeps every body in the plane z = 0 and places a new body there.

The circle is the same kind of circle as the modern one. The figures Newton had were different, and they give the same fall to 0.54 %.

### Try

Set the Moon at 60 1/2 semidiameters, Newton's corrected Tycho (`newton_distance(TYCHO_CORRECTED)`): the normal acceleration rises to 2.73119 mm/s², 0.29 % above the modern figure. The run of this change, read at 3600 s, gives the normal part as 0.00273119 ± 2e-17 m/s², 2.73119 mm/s².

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
