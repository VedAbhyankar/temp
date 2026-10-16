### The question

From a ledge 9.8 m up, a ball is thrown upward at 4.9 m/s. When does it reach the ground below, and what does the quadratic's other root mean?

### The calculator's answer

Take the Earth's pull at its surface, g₀ = G M / R² = 9.8202234 m/s², as a uniform field, a = −g₀ (its model error is 3.4 × 10⁻⁵ m/s² over the 11 m rise, carried by the scene). Solve 0 = 9.8 + 4.9t − ½g₀t². The roots are t = 1.99725 s and t = −0.99931 s. The ball lands at 1.99725 s, moving at 4.9 − g₀ × 1.99725 = −14.7135 m/s. The root at −0.99931 s is when a ball on the very same arc would have left the ground. The top comes at t = 4.9 / g₀ = 0.49897 s, 1.2225 m above the ledge, 11.0225 m above the ground.

### In the scene

The Ball at x = 9.8 m, thrown at 4.9 m/s, stepped every 0.1 ms, on the Earth's real pull, which the scene holds from the planet record. Two watches ask when v = 0 and when the height is 0, and the scene stops at the second.

### Look

At t = 0.49895 s, the top is noticed, an event. Its window runs from 0.49890 s to 0.49901 s and holds the calculator's 0.49897 s, so the event is validated: its window holds the calculator's moment for it. It is the same top as the ball thrown up at 14.7 m/s from the ground: the same arc.

At t = 1 s, x = 9.7904 m ± 0.0005 m, against the calculator's 9.7899 m. The velocity, −4.92019 m/s, is back at the ledge's speed, falling. The ball is at the ledge's height again, as fast as it was thrown, falling.

At t = 1.9974 s, the landing is noticed. Its window, 1.9973 s to 1.9974 s, holds the calculator's 1.99725 s, and the velocity at that moment, −14.7135 m/s, is the calculator's: validated.

### What it shows

A quadratic's two roots belong to one parabola. The motion that x(t) describes runs before t = 0 as well as after, and the negative root is a real moment of that motion, outside the part this scene runs. The calculator returns both roots and the scene watches forward in time, so only the landing at 1.99725 s is an event here.

### Try

Add a second ball at x = 0 thrown up at 14.7 m/s: it passes the ledge's 9.8 m going up at 4.87 m/s about one second after the ledge ball's throw, and lands at 2.99 s. Or throw the ledge ball down at 4.9 m/s instead: it lands at 0.99931 s.

### Build it yourself

```python
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from simulation.uniform_field import uniform_field_model_error

scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
scene.set_planet("earth")  # the planet's real pull (item 72; P5a)
ball = scene.add_body(
    "Ball",
    x=Vector2(0.0 * METRE, decimal("9.8", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, decimal("4.9", METRE_PER_SECOND)),
    mass=decimal("1", KILOGRAM),
)
scene.carry_model_error(
    "the uniform field over the throw",
    uniform_field_model_error(decimal("11.02", METRE), "earth"),
    "first omitted term",
    "2 g_R dh / R over the height span 0 to the apex, 11.02 m (simulation/uniform_field.py)",
)
scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 2; MIT 18.01 Fall 2006 (Jerison), Lec. 1.
