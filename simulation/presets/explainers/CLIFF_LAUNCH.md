### The question

A ball is thrown from the top of a 30 m cliff at 15 m/s, 30° above level. How high does it rise, and where does it land on the ground below?

### The calculator's answer

It leaves at (15 cos 30°, 15 sin 30°) = (12.99, 7.5) m/s. It stops rising at 7.5 / 9.820 = 0.764 s, at 30 + 7.5² / (2 × 9.820) = 32.86 m, 9.92 m out. It reaches the ground when 30 + 7.5t − 4.910t² = 0, at t = 3.351 s, 43.53 m out, moving at (12.99, −25.41) m/s. The quadratic's other root, −1.823 s, is where the same parabola run backward crosses the ground.

### In the scene

The Ball starts at (0, 30) m, launched at 15 m/s and 30°, with the Earth's surface pull. Watches mark the top and the ground; the run stops at the ground. The step is 1 ms.

### Look

At t = 0.765 s, the ball is at its top, 32.87 m up and 9.94 m out.

At t = 2 s, it is falling at 12.14 m/s, 26.0 m out and 25.4 m up, below the cliff top.

At t = 3.35 s, it reaches the ground 43.5 m from the cliff, falling at 25.4 m/s, and the run stops.

### What it shows

The same two independent motions as on level ground: steady along, a fall up and down. The extra 30 m of fall lengthens the flight to the larger root of a quadratic, and the horizontal motion carries the ball 12.99 m for every second of it.

### Try

Throw at 45°: the ball lands nearer, 40.07 m out at 3.78 s. At 20°: 42.98 m at 3.05 s. From a height the longest throw is flatter than 45°, here between 20° and 30°.

### Where the model stops

No air (A0.14): at 25 m/s a real ball's drag is a sizeable fraction of its weight (AIR_PREVIEW).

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
