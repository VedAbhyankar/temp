### The question

A ball leaves a 44.1 m tower moving level at 10 m/s. What path does it trace, and where does it land?

### The calculator's answer

Along, the ball covers 10 m each second. Down, it falls from rest under g = 9.820 m/s²: 4.91, 19.64 and 44.19 m at 1, 2 and 3 s, as the squares of the times. The distance fallen is therefore as the square of the distance along, y = 44.1 − 0.0491x²: half a parabola with its vertex at the launch. It lands at √(2 × 44.1 / 9.820) = 2.997 s, 29.97 m out.

### In the scene

The Ball leaves (0, 44.1) m at (10, 0) m/s with the Earth's surface pull. A watch stops the run at the ground; the strobe marks the ball once a second. The step is 1 ms.

### Look

At t = 1 s, the ball is 10 m along and 4.9 m down, at 39.19 m.

At t = 2 s, it is 20 m along and 19.6 m down, at 24.47 m: twice as far along, four times as far down.

At t = 2.997 s, it lands 29.97 m out, moving at (10, −29.43) m/s, and the run stops.

### What it shows

Galileo's first theorem of projectile motion (*Two New Sciences*, Fourth Day, Prop. 1): a uniform motion along combined with a naturally accelerated motion down traces a semi-parabola. The strobe marks are equally spaced along and spaced as 1 : 3 : 5 down, Tier 0's odd numbers drawn sideways.

### Try

Launch at 20 m/s: the fall still takes 2.997 s, and the ball lands 59.9 m out on a parabola twice as wide.

### Where the model stops

No air (A0.14).

### Build it yourself

```python
from simulation.uniform_field import surface_pull, turning_model_error, uniform_field_model_error
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
pull = -surface_pull("earth")  # the Earth's pull at its surface, one scalar per scene (A5.27, A0.20); the spans below are upper bounds on the flight (its top, its reach), rounded up (A0.14)
scene.carry_model_error(
    "the uniform field over the flight",
    uniform_field_model_error(decimal("44.1", METRE), "earth"),
    "first omitted term",
    "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
)
scene.carry_model_error(
    "the field's turning over the flight",
    turning_model_error(decimal("30.0", METRE), "earth"),
    "first omitted term",
    "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
)
ball = scene.add_object(
    "Ball",
    x=Vector2(0.0 * METRE, decimal("44.1", METRE)),
    v=Vector2(decimal("10", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, pull),
)
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))
```

### Sources

Galileo, *Two New Sciences*, Fourth Day, Theorem I, Proposition I (the path of a projectile is a semi-parabola); MIT 8.01 Fall 1999 (Lewin), Lec. 3–4.
