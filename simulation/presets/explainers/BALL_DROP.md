### The question

A ball is let go from rest 20 m above the ground. When does it land, and how fast is it going when it does?

### The calculator's answer

Near the ground the Earth pulls every body down with the same acceleration, g. Its size comes from Newton's law of gravitation at the Earth's surface: g = G M / R², where G M = 3.986004418 × 10¹⁴ m³/s² is the Earth's gravitational parameter and R = 6 371 008.8 m its mean radius, so g = 9.820 m/s². The 9.81 m/s² of the textbooks is smaller, mostly by the Earth's turning, which this scene leaves out.

Take y up, the ground at y = 0, and the ball at height h = 20 m at t = 0. A constant acceleration −g makes the velocity fall in step with the time, and the height fall with its square:

v(t) = −g t,   y(t) = h − ½ g t².

The ball lands when y = 0, at

t = √(2h / g) = √(40 m / 9.820 m/s²) = 2.018 s,

and it is then moving at v = −g t = −√(2 g h) = −19.82 m/s, downward. The time grows as the square root of the height: four times the height, twice the time.

### In the scene

The Ball, 1 kg, is let go at rest at y = 20 m with the Earth's real pull switched on: the scene pulls it toward the Earth's centre with G M / r², r its distance from the centre. A watch asks when the ball reaches the ground, and the run stops there. The step is 1 ms.

### Look

At t = 0 s, the ball hangs at 20 m, at rest.

At t = 1 s, it has fallen 4.9 m and reads y = 15.09 m, moving down at 9.82 m/s. In one second it has gained 9.82 m/s of speed: that is what an acceleration of 9.82 m/s² means.

At t = 2 s, it is 0.37 m above the ground and moving at 19.64 m/s, twice the speed of a second before. In the second second it fell 14.7 m, three times the 4.9 m of the first: the distances in equal times go as 1 : 3, Galileo's odd numbers.

At t = 2.019 s, the ball reaches the ground and the run stops, at 19.83 m/s. The watch places the landing between 2.018 s and 2.020 s, and the 2.018 s worked out above lies inside. The energy panel reads 196.40 J at the start: the ball's 20 m of height, m g h, turned into ½ m v² = ½ × 1 kg × (19.82 m/s)² = 196.4 J of motion at the ground.

### What it shows

The fall is uniformly accelerated motion: the speed grows in proportion to the time, the distance fallen in proportion to its square. The scene does not assume a constant g. It applies the inverse-square pull, which over the 20 m of the drop weakens by only 2h/R = 6 parts in a million, so the uniform-field answer of the calculator holds to the microsecond. The 1 kg of the ball plays no part: a stone of 10 kg would land at the same moment.

### Try

Edit the ball's starting height to 80 m and run: it lands at 4.04 s, twice the time for four times the height, at 39.6 m/s. Then set the planet to the Moon: g there is 1.62 m/s², a sixth of the Earth's, and the 20 m drop takes √(40 m / 1.624 m/s²) = 4.96 s, landing at 8.06 m/s.

### The measurement

In 1651 Giovanni Battista Riccioli and Francesco Grimaldi timed balls dropped from the towers of Bologna with a pendulum beating sixths of a second, and tabulated the heights against the beats (*Almagestum Novum*, Book IX, p. 387). Fitted as h = c nᵇ, their heights grow as the time to the power b = 1.992 ± 0.059, one standard uncertainty. The law of fall says b = 2. The two lie 0.09 standard uncertainties apart, once the air's share of the fall (Riccioli saw a 10-ounce ball 15 feet behind a 20-ounce one after 280 feet, a shift of 0.06 in b) is added to their uncertainty: the measurement agrees with the law.

### Where the model stops

The ball falls through no air, every body alike (A0.14), and the Earth stands still under it: the Earth's turning, left out here, would add up to 0.034 m/s² at the equator (A2.10).

### Build it yourself

```python
from mathematics.vector import Vector2
from mathematics.units_dynamics import KILOGRAM
from simulation.uniform_field import uniform_field_model_error

scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")  # the planet's real pull, no uniform field (item 72)
ball = scene.add_body(
    "Ball",
    x=Vector2(0.0 * METRE, decimal("20", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1", KILOGRAM),
)
scene.carry_model_error(
    "the uniform field over the drop",
    uniform_field_model_error(decimal("20", METRE), "earth"),
    "first omitted term",
    "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
)
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 1 (units, measurement, dimensional analysis) and Lec. 2 (one-dimensional kinematics); MIT 18.01 Fall 2006 (Jerison), Lec. 1 (velocity as the derivative of position). The Earth's G M and radius: physics/gravitation/units.py, from the sources in docs/notes/tier_notes/tier5.md. G. B. Riccioli, *Almagestum Novum*, tomus I, pars posterior, Bologna (1651), liber IX, sectio IV, caput XXVI, pp. 384-387, the table "Ordo experimentorum".
