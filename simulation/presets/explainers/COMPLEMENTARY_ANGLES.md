### The question

Five balls leave the ground together at 20 m/s, at 15°, 30°, 45°, 60° and 75°. Where does each land, and when?

### The calculator's answer

A ball launched at θ is in the air for T = 2v sin θ / g and lands R = v² sin 2θ / g away. Since sin 2θ = sin(180° − 2θ), the angles θ and 90° − θ land at one place:

| angle | in the air | lands at |
|---|---|---|
| 15° | 1.054 s | 20.37 m |
| 30° | 2.037 s | 35.28 m |
| 45° | 2.880 s | 40.73 m, the farthest |
| 60° | 3.528 s | 35.28 m |
| 75° | 3.934 s | 20.37 m |

### In the scene

Five balls named by their angles leave the origin at 20 m/s with the Earth's surface pull. Each has a watch at the ground; the run stops when the 75° ball lands. The step is 0.5 ms.

### Look

At t = 0.5 s, the 15° ball is 1.36 m up and already 9.66 m along; the 75° ball is 8.43 m up and only 2.59 m along.

At t = 1.057 s, the 15° ball lands 20.4 m out, while the 75° ball is still climbing at 8.94 m/s.

At t = 3.935 s, the 75° ball lands 20.37 m out, where the 15° ball landed 2.88 s earlier, and the run stops. The 30° and 60° balls landed together at 35.28 m, at 2.04 s and 3.53 s; the 45° ball, at 2.88 s, went farthest, 40.73 m.

### What it shows

Galileo's result: the range is largest at 45° and equal for angles as far above 45° as below it. The steep throw stays up longer and moves along more slowly, and the two trade exactly. Nothing stops a ball at the ground in Tier 1, so each lands, is noticed and keeps falling.

### Try

Change 15° and 75° to 20° and 70°: both land 26.24 m away, at 1.396 s and 3.836 s.

### Where the model stops

No air (A0.14): with drag the best angle falls below 45° and the pairs no longer land together (AIR_PREVIEW).

### Build it yourself

```python
from simulation.uniform_field import surface_pull, turning_model_error, uniform_field_model_error
scene.set_axes(2)
scene.set_step_size(decimal("0.0005", SECOND))
pull = -surface_pull("earth")  # the Earth's pull at its surface, one scalar per scene (A5.27, A0.20); the spans below are upper bounds on the flight (its top, its reach), rounded up (A0.14)
scene.carry_model_error(
    "the uniform field over the flight",
    uniform_field_model_error(decimal("19.1", METRE), "earth"),
    "first omitted term",
    "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
)
scene.carry_model_error(
    "the field's turning over the flight",
    turning_model_error(decimal("40.74", METRE), "earth"),
    "first omitted term",
    "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
)
for angle in ("15", "30", "45", "60", "75"):
    ball = scene.add_object(
        f"{angle} degrees",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=polar(decimal("20", METRE_PER_SECOND), degrees(decimal(angle, DIMENSIONLESS))),
        a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, pull),
    )
    landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
scene.stop_when(landing)
```

### Sources

Galileo, *Two New Sciences*, Fourth Day, Proposition VIII (ranges at angles equally above and below 45° are equal); MIT 8.01 Fall 1999 (Lewin), Lec. 3–4.
