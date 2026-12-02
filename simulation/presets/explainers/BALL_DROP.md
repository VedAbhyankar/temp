### The question

A ball is let go from rest 20 m above the ground. When does it land, and how fast is it going then?

### The calculator's answer

Near the ground the Earth's pull is g = G M / R² = 9.820 m/s², from the Earth's G M = 3.986004418 × 10¹⁴ m³/s² and mean radius R = 6 371 008.8 m. A constant g gives y(t) = h − ½ g t², so the ball lands at t = √(2h / g) = √(40 m / 9.820 m/s²) = 2.018 s, moving down at √(2 g h) = 19.82 m/s.

### In the scene

The 1 kg Ball is let go at y = 20 m with the Earth's real pull on: the scene pulls it with G M / r² toward the Earth's centre, r its distance from the centre. A watch stops the run at the ground. The step is 1 ms.

### Look

At t = 0 s, the ball hangs at 20 m, at rest.

At t = 1 s, it has fallen 4.9 m (y = 15.09 m) and moves down at 9.82 m/s.

At t = 2 s, it is 0.37 m above the ground, moving at 19.64 m/s. It fell 14.7 m in this second, three times the 4.9 m of the first.

At t = 2.019 s, it reaches the ground at 19.83 m/s and the run stops. The watch places the landing between 2.018 s and 2.020 s, around the calculator's 2.018 s.

### What it shows

Uniformly accelerated fall: the speed grows in proportion to the time, the distance in proportion to its square, so the distances in successive seconds go as 1 : 3. The scene's inverse-square pull weakens by 2h/R = 6 parts in a million over the 20 m, too little to move the landing by a microsecond, so the constant g of the calculator holds. The ball's 1 kg plays no part.

### Try

Start the ball at 80 m: it lands at 4.04 s, twice the time for four times the height. Set the planet to the Moon, g = 1.62 m/s²: the 20 m drop takes 4.96 s and ends at 8.06 m/s.

### The measurement

Riccioli and Grimaldi timed balls dropped from the towers of Bologna with a pendulum beating sixths of a second (*Almagestum Novum*, 1651, p. 387). Fitted as h ∝ tᵇ, their heights give b = 1.992 ± 0.059 (one standard uncertainty), against the law's 2: 0.09 standard uncertainties apart, with the air's share of their falls (0.06 in b) added to the uncertainty. They agree.

### Where the model stops

No air, every body falling alike (A0.14), and a still Earth: its turning, left out, would add up to 0.034 m/s² at the equator (A2.10).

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
