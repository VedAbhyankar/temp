### The question

Newton's first step from orbit to force (*Principia*, Book I, Prop. 1): a body moving round a centre and kicked toward it at n equal intervals moves on a polygon. How far is the polygon from the circle, and what happens as n grows?

### The calculator's answer

Between kicks the body moves uniformly along a side; the vertices lie on the circle of radius R at angles 2πk/n, and each kick turns the velocity by 2π/n without changing its size. A side's middle lies R cos(π/n) from the centre, so the gap from the circle is R(1 − cos(π/n)), below R(π/n)²/2. On the Moon's circle, R = 3.844 × 10⁸ m, the gaps are 5.15 × 10⁷, 1.31 × 10⁷, 3.29 × 10⁶ and 8.23 × 10⁵ m for n = 6, 12, 24 and 48: each doubling of n cuts the gap by four. Every side subtends the same angle at the centre, so the triangles swept in equal times have equal areas, ½R² sin(2π/n): Kepler's second law in Newton's form, since a kick toward the centre does not change the triangle's height.

### In the scene

Four bodies on polygons of 6, 12, 24 and 48 kicks per turn of the Moon's circle and sidereal month. The run stops after one month. The step is 1 h.

### Look

At t = 0 s, the four bodies stand on the circle at (3.844 × 10⁸, 0) m. Each first side is a little slower than the circle's 1023.2 m/s: 977.0, 1011.5, 1020.2 and 1022.4 m/s.

At t = 396000 s, just past the 6-kick body's first kick at 60° round, its velocity has turned from 120° to 180°, its speed still 977.0 m/s. It is 1.25 × 10⁶ m inside the circle, on the next chord.

At t = 2361600 s, the run's last step, 1005 s past the month, every body has closed its polygon and started again along its first side: the 6-kick body 4.9 × 10⁵ m inside the circle, the others 2.6 × 10⁵, 1.3 × 10⁵ and 6.6 × 10⁴ m inside it.

### What it shows

Each kick turns the velocity and leaves its size; between kicks the body runs along a chord inside the circle. As n grows the polygon closes on the circle as 1/n², and the turn per kick, divided by the interval, becomes the circle's acceleration toward the centre. Newton's limit from kicks to a continuous force is this sweep carried to n → ∞.

### Try

Set the kicks to 3: each side's middle lies at R cos 60° = R/2, 1.922 × 10⁸ m, and the triangle is far from the circle.

### Where the model stops

The kicks are instantaneous turns of the velocity (A1.32); the continuous central force they approach is Tier 5's gravitation.

### Build it yourself

```python
from physics.kinematics.polygon import polygon_path
from simulation.datasets.moon_test import MOON_MEAN_DISTANCE, MOON_SIDEREAL_PERIOD
scene.set_axes(2)
scene.set_step_size(decimal("3600", SECOND))
earth = Vector2(0.0 * METRE, 0.0 * METRE)
for n in (6, 12, 24, 48):
    scene.add_path(f"{n} kicks a turn", polygon_path(earth, MOON_MEAN_DISTANCE, MOON_SIDEREAL_PERIOD, n), pole=earth)
scene.stop_at_time(MOON_SIDEREAL_PERIOD)
```

### Sources

Isaac Newton, *Philosophiæ Naturalis Principia Mathematica* (1687), Book I, Section II, Proposition 1 (equal areas in equal times) and its corollaries on the polygon. The radius and the period are the Moon's, from the record `simulation/datasets/moon_test.py`. The model error is the first-order term of 1 − cos x ≤ x²/2, derived here; it is not Newton's. The English translation of the Principia in the record was not checked against the printed text in this session.
