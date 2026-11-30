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

Four bodies without a mass, each on a polygon round the Earth: 6, 12, 24 and 48 kicks per turn of the Moon's circle (`MOON_MEAN_DISTANCE` and `MOON_SIDEREAL_PERIOD` from the record). The scene is read every hour and stops at one sidereal month, 2 360 594.88 s (27.3217 days); the step that notices the stop ends at 2 361 600 s, 1005 s past the period.

### Look

At t = 0 s, the four bodies stand at (3.844 × 10⁸, 0) m, on the circle, and each moves along its first side. The 6-kick body moves at (−488.521, 846.143) m/s, a speed of 977.042 m/s and a direction of 120°. The 12-kick body is at 1011.51 m/s, the 24-kick at 1020.24 m/s and the 48-kick at 1022.43 m/s, all as the calculator gives. The circle's own speed is ωR = 1023.2 m/s, and each polygon's first side is a little slower. The acceleration is zero on every side, and the velocity has no part along the normal.

At t = 393 432.48 s, the 6-kick body reaches its first kick, the vertex 60 degrees round, and the kick turns its velocity from 120° to 180°, by 60°. The step after the kick, at 396 000 s, shows the body at (1.89691 × 10⁸, 3.329 × 10⁸) m, moving at (−977.042 ± 0.13, |y| ≤ 0.23) m/s. Its speed is unchanged, since a kick turns the velocity and does not change its size. Its distance from the Earth is 3.83152 × 10⁸ ± 5.2e4 m, 1.25 × 10⁶ m inside the circle, because it is 2 567 s past the vertex and on the chord.

At t = 786 864.96 s, the second kick, the velocity turns from 180° to 240°. The step after it, at 788 400 s, reads (−488.521 ± 0.2, −846.143 ± 0.12) m/s. The third kick, at 1 180 297.44 s, is read at 1 180 800 s as (488.521 ± 0.2, −846.143 ± 0.12) m/s, a direction of 300°. The fourth kick, at 1 573 729.92 s, is read at 1 576 800 s as (977.042 ± 0.13, |y| ≤ 0.23) m/s, a direction of 0°. The fifth kick, at 1 967 162.4 s, is read at 1 969 200 s as (488.521 ± 0.2, 846.143 ± 0.12) m/s, a direction of 60°. Each reading turns the velocity by 60° from the one before, and the speed stays at 977.042 m/s.

At t = 2 358 000 s, 2 595 s before the period ends at 2 360 594.88 s, the 6-kick body is at (3.83132 × 10⁸ ± 1.1e5, −2.19564 × 10⁶ ± 9e4) m. Its distance from the Earth is 3.83139 × 10⁸ ± 1.1e5 m, 1.26 × 10⁶ m inside the circle, where the side it is on has its mid-point at 3.329 × 10⁸ m.

At t = 2 361 600 s, the run's last step, 1005 s past the period, the 6-kick body reads (3.83909 × 10⁸ ± 5.3 × 10⁴, 850 475 ± 3.8 × 10³) m, moving at (−488.521, 846.143) m/s. The polygon closes at the period, so the turn repeats: 1005 s past it is 1005 s into the first side, and the body stands where the first side puts it. Its distance from the centre is 4.9 × 10⁵ m inside the circle, not outside it; the other three bodies read 2.6 × 10⁵, 1.3 × 10⁵ and 6.6 × 10⁴ m inside it (`[hand]` from the readings above). Before the fix, `polygon_path` extended the last side past the period and the reading lay 4.9 × 10⁵ m outside the circle (3.84891 × 10⁸ m, 850 475 m, moving at (+488.521, 846.143) m/s): the old reading is the wrong one, and the run's readings after the period are now the polygon's first turn again.

### What it shows

The polygon has one kick per interval, and each kick turns the velocity without changing its size. The sides are straight, so between kicks the body moves on a chord, and every chord lies inside the circle. The chords' middles are nearest the Earth and their distance is R cos(π/n): 3.329 × 10⁸ m for the 6-kick polygon, against 3.844 × 10⁸ m on the circle.
The 2D/3D switch: this preset is in two axes, x and y, the plane of the circle. Switching to 3D keeps every body in the plane z = 0 and places a new body there.

A kick is a change of velocity and so a force in the limit of many kicks. Newton's polygon is the step from kicks to the continuous force: as n grows the polygon approaches the circle, and the kick's turn per interval becomes the centripetal acceleration of the circle.

### Try

Set the number of kicks to 3. The chord's middle is then at R cos 60° = R/2, which is 1.922 × 10⁸ m, and the model error is 0.55 R. The run of this path, read at the middle of its first side at T/6 = 393 432.48 s, gives |r| = 1.922 × 10⁸ m, half the circle's radius, so the triangle is far from the circle.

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
