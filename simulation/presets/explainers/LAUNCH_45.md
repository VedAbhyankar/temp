### The question

A ball leaves the ground at 20 m/s, 45° above level. How high does it go, how far does it fly, and how long is it in the air?

### The calculator's answer

It leaves at (20 cos 45°, 20 sin 45°) = (14.14, 14.14) m/s. Along, nothing acts: x = 14.14t. Up, it is a vertical throw under g = 9.820 m/s²: it stops rising at 14.14 / 9.820 = 1.440 s, at 14.14² / (2 × 9.820) = 10.18 m, and is back on the ground at twice that time, 2.880 s, at R = v² sin 2θ / g = 400 / 9.820 = 40.73 m, moving at (14.14, −14.14) m/s.

### In the scene

The Ball leaves the origin at 20 m/s and 45° with the Earth's surface pull. Watches mark the top and the landing; the run stops at the landing. The step is 1 ms.

### Look

At t = 0.5 s, the ball is 7.07 m along and 5.85 m up, moving at 16.9 m/s.

At t = 1 s, it is 14.14 m along and 9.24 m up, still rising at 4.32 m/s; it has moved along at 14.14 m/s throughout.

At t = 1.4401 s, it is at the top, 10.19 m up and 20.4 m along, moving sideways only.

At t = 2 s, it is 28.28 m along and 8.65 m up, falling at 5.50 m/s.

At t = 2.882 s, it lands 40.76 m along, falling at 14.16 m/s, and the run stops.

### What it shows

Two motions at once, each on its own axis: steady along, the thrown ball of Tier 0 up and down, neither reading the other. Their sum is a parabola, here y = x − 0.0245x², symmetric about the top, which comes at half the flight time and half the range.

### Try

Launch at 40 m/s: four times the range, 162.9 m, and twice the time, 5.76 s.

### Where the model stops

No air (A0.14): AIR_PREVIEW shows drag cutting this range to about 35 m.

### Build it yourself

```python
from simulation.uniform_field import surface_pull, turning_model_error, uniform_field_model_error
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
pull = -surface_pull("earth")  # the Earth's pull at its surface, one scalar per scene (A5.27, A0.20); the spans below are upper bounds on the flight (its top, its reach), rounded up (A0.14)
scene.carry_model_error(
    "the uniform field over the flight",
    uniform_field_model_error(decimal("10.19", METRE), "earth"),
    "first omitted term",
    "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
)
scene.carry_model_error(
    "the field's turning over the flight",
    turning_model_error(decimal("40.74", METRE), "earth"),
    "first omitted term",
    "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
)
ball = scene.add_object(
    "Ball",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=polar(decimal("20", METRE_PER_SECOND), degrees(decimal("45", DIMENSIONLESS))),
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, pull),
)
scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (vectors; projectile motion as two independent motions); Galileo, *Two New Sciences*, Fourth Day (the range is largest at 45°).
