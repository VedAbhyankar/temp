### The question

Five balls leave the ground together at 20 m/s, at 15°, 30°, 45°, 60° and 75°. Where does each land, and when?

### The calculator's answer

A ball launched at angle θ is in the air for T = 2v sin θ / g and lands R = v² sin 2θ / g away. Since sin 2θ = sin(180° − 2θ), the angles θ and 90° − θ land at one place:

| angle | in the air | lands at |
|---|---|---|
| 15° | 1.0564 s | 20.408 m |
| 30° | 2.0408 s | 35.348 m |
| 45° | 2.8862 s | 40.816 m, the farthest |
| 60° | 3.5348 s | 35.348 m |
| 75° | 3.9426 s | 20.408 m |

### In the scene

A flat scene. Five balls named by their angles, all at (0, 0) m, launched by `polar(20 m/s, θ)`, all with a = (0, −9.8) m/s², and are stepped every 0.5 ms. Each has a watch for its landing; the scene stops at the last, the 75° ball's.

### Look

At t = 0.5 s, the 15° ball is near the top of its low arc, 1.3644 ± 0.0013 m up, its range (the calculator: 1.3632 m), and already 9.6593 m along; the 75° ball is 8.4355 m up but only 2.5882 m along.

At t = 1.057 s, the 15° ball lands. The landing is an event, and its window runs from 1.056 s to 1.0575 s. It holds 1.056404 s, so the event is validated: its window holds the calculator's moment for it. Over it the ball is between 20.4004 and 20.4293 m along, which holds 20.408 m.

At t = 2.0415, 2.887, 3.5355 s, the 30°, 45° and 60° balls land, each window holding the calculator's moment: validated. The 30° ball is between 35.3425 and 35.3685 m along, the 60° ball between 35.345 and 35.36 m: one place, 1.494 s apart. The 45° ball, between 40.8142 and 40.8354 m, is the farthest.

At t = 3.9435 s, the 75° ball lands. The window, 3.9425 s to 3.944 s, holds 3.942554 s: validated. It is between 20.4079 and 20.4156 m along: where the 15° ball landed, 2.886 s later. The scene stops.

### What it shows

Galileo's result: the range is largest at 45° and equal for angles as far above 45° as below it. The steep throw spends longer in the air but moves along more slowly, and the two trade exactly. There is no ground at Tier 1: nothing stops a ball at y = 0 (collisions come at Tier 7), so each lands, is noticed, and goes on falling. When the scene stops the 15° ball is 55.78 m below its launch.

### Try

Change 15° and 75° to 20° and 70°: both land 26.236 m away, at 1.3960 s and 3.8355 s.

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
