### The question

Newton's first step from the orbit to the force: a body moving round a centre, and given a kick toward the centre at each of n equal intervals of its turn, moves on a polygon. The polygon is not the circle. How far is it from the circle, and what happens to the areas it sweeps when n grows?

### The calculator's answer

Kick the body n times per turn, and between kicks it moves uniformly along a side. The vertices lie on the circle of radius R, at the angles 2πk/n, and the angle turned at each kick is ωΔt = 2π/n, where ω is the angular rate of the turn and Δt = T/n the interval. The side's middle is nearest the circle's inside, at the distance R cos(π/n) from the centre, so the gap of the side from the circle is R(1 − cos(π/n)).

That gap lies within its first-order model error, R(ωΔt)²/8 = R(π/n)²/2, because 1 − cos x ≤ x²/2. Taking the Moon's circle, R = 3.844 × 10⁸ m, the gaps and their model errors are:

- n = 6: gap 5.150 × 10⁷ m, model error 5.269 × 10⁷ m;
- n = 12: gap 1.310 × 10⁷ m, model error 1.317 × 10⁷ m;
- n = 24: gap 3.289 × 10⁶ m, model error 3.293 × 10⁶ m;
- n = 48: gap 8.230 × 10⁵ m, model error 8.233 × 10⁵ m.

The gap falls as 1/n²: each doubling of n cuts it by about four.

The triangles from the centre to the sides of one polygon have one area, ½ R² sin(2π/n), since every side subtends the same angle at the centre. This is Kepler's second law in Newton's form (Principia, Book I, Prop. 1): equal areas in equal times, because the kick is toward the centre and does not change the triangle's height over the radius.

### The criterion

The passage holds where the angle turned between kicks is small, ωΔt = 2π/n: there the polygon stands for the circle to within R(ωΔt)²/8. At n = 6 the criterion is 1.05 rad, and the model error is 14 % of R; at n = 48 it is 0.13 rad, and the error is 0.21 % of R.

### In the scene

Four bodies without a mass, each on a polygon round the Earth: 6, 12, 24 and 48 kicks per turn of the Moon's circle (`MOON_MEAN_DISTANCE` and `MOON_SIDEREAL_PERIOD` from the record). The scene is read every hour and stops at one sidereal month, 2 360 593 s.

### Look

Zoom in on one side of the 6-kick polygon, and show the circle beside it: the side's middle lies 5.15 × 10⁷ m inside the circle. Then switch to the 48-kick polygon, where the same circle is hardly distinguishable.

At t = 0 s, every body is at (3.844 × 10⁸, 0) m, on the circle, and moves along its first side at the speed 2R sin(π/n)/Δt: 977.0 m/s for 6 kicks, 1011.5 m/s for 12, 1020.2 m/s for 24 and 1022.4 m/s for 48. The speed on the circle is ωR = 1023.2 m/s, so each polygon's speed is a little less than it.

### What it shows

The force is the kick, and the kick is what turns the velocity toward the centre. Newton's polygon is the passage from a sequence of kicks to a continuous force: as the kicks become more frequent, the polygon becomes the circle, and the kick's size per interval, which is the velocity's turn, becomes the centripetal acceleration v²/ρ of the circle. The model error is the price of stopping at a finite n.

### Try

Set the number of kicks to 3: the criterion is 2.09 rad, the gap is R/2 and the model error 0.55 R, so the triangle is far from the circle and the criterion, not the bound, has failed. The preset keeps 6, 12, 24 and 48.

### Build it yourself

```python
from engine.tier1_vectors.polygon import polygon_path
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
