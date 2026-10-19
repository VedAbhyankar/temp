### The question

A ball is thrown from the top of a 30 m cliff at 15 m/s, 30° above level. How high does it rise, and where does it land on the ground below?

### The calculator's answer

The ball leaves at (15 cos 30°, 15 sin 30°) = (12.9904, 7.5) m/s. It stops rising at 7.5 / 9.8 = 0.765306 s, at 30 + 7.5²/19.6 = 32.870 m, 9.9416 m out. It reaches y = 0 when 30 + 7.5t − 4.9t² = 0: t = (7.5 + √644.25) / 9.8 = 3.355314 s, at 12.9904 × 3.355314 = 43.587 m, moving at (12.9904, −25.3821) m/s. The quadratic's other root, −1.8247 s, is when the same parabola, run backward, would have crossed y = 0 on its way up.

### In the scene

A flat scene, the ground at y = 0. The Ball starts at (0, 30) m, launched by `polar(15 m/s, 30°)`, with a = (0, −9.8) m/s², and is stepped every 1 ms. Two watches ask when v_y reaches 0, the top, and when y reaches 0; the scene stops at the second.

### Look

At t = 0.766 s, the top is noticed, an event. Its window runs from 0.765 s to 0.766 s and holds 0.765306 s, so the event is validated: its window holds the calculator's moment for it. Over it the ball is between 9.9376 and 9.9506 m along and between 32.8699 and 32.8774 m up, which holds the calculator's (9.9416, 32.8699) m.

At t = 2 s, x = (25.9808, 25.4098 ± 0.0098) m, where ± 0.0098 m is its range, against the calculator's (25.9808, 25.4) m: below the clifftop now, falling at 12.1 m/s.

At t = 3.356 s, the landing is noticed. The window, 3.355 s to 3.357 s, holds 3.355314 s: validated. Over it the ball is between 43.5827 and 43.6087 m along, which holds 43.587 m. The scene stops.

### What it shows

The same two independent motions as on level ground, but the ball lands 30 m below where it was launched, and the flight time is the larger root of a quadratic, as for Tier 0's ball thrown up from a ledge.

### Try

Throw at 45°: it lands nearer, 40.125 m out at 3.7830 s. At 20° it lands 43.028 m out at 3.0526 s. From a height the farthest throw is lower than 45°, here between 20° and 30°: the extra fall gives a flatter throw more time in the air.

### Build it yourself

```python
from simulation.uniform_field import surface_pull, turning_model_error, uniform_field_model_error
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
pull = -surface_pull("earth")  # the Earth's pull at its surface, one scalar per scene (A5.27, A0.20); the spans below are upper bounds on the flight (its top, its reach), rounded up (A0.14)
scene.carry_model_error(
    "the uniform field over the flight",
    uniform_field_model_error(decimal("32.9", METRE), "earth"),
    "first omitted term",
    "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
)
scene.carry_model_error(
    "the field's turning over the flight",
    turning_model_error(decimal("43.6", METRE), "earth"),
    "first omitted term",
    "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
)
ball = scene.add_object(
    "Ball",
    x=Vector2(0.0 * METRE, decimal("30", METRE)),
    v=polar(decimal("15", METRE_PER_SECOND), degrees(decimal("30", DIMENSIONLESS))),
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, pull),
)
scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (projectile motion); MIT 8.01 Fall 1999 (Lewin), Lec. 2 (the quadratic's two roots).
