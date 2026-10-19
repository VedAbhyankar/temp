### The question

Five balls leave the ground together at 20 m/s, at 15°, 30°, 45°, 60° and 75°. Where does each land, and when?

### The calculator's answer

A ball launched at angle θ is in the air for T = 2v sin θ / g and lands R = v² sin 2θ / g away. Since sin 2θ = sin(180° − 2θ), the angles θ and 90° − θ land at one place:

| angle | in the air | lands at |
|---|---|---|
| 15° | 1.05423 s | 20.366 m |
| 30° | 2.03661 s | 35.275 m |
| 45° | 2.88021 s | 40.732 m, the farthest |
| 60° | 3.52752 s | 35.275 m |
| 75° | 3.93444 s | 20.366 m |

### In the scene

A flat scene. Five balls named by their angles, all at (0, 0) m, launched by `polar(20 m/s, θ)`, all with a = (0, −9.820223) m/s², and are stepped every 0.5 ms. Each has a watch for its landing; the scene stops at the last, the 75° ball's.

### Look

At t = 0.5 s, the 15° ball is near the top of its low arc, 1.36189 ± 0.0013 m up, its range (the calculator: 1.36066 m), and already 9.65926 m along; the 75° ball is 8.43296 ± 0.0013 m up but only 2.58819 m along.

At t = 1.057 s, the 15° ball has landed. Its window runs from 1.05399 s to 1.05551 s, 1.05475 ± 0.00076 s. It holds the calculator's 1.05423 s, so the event is validated: its window holds the calculator's moment for it. At 1.057 s the ball is at 20.4197 m along, the calculator's place for it.

The 30°, 45° and 60° balls land at 2.03661 s, 2.88021 s and 3.52752 s, each window holding its calculator's moment: validated. The 45° ball is the farthest, 40.732 m.

At t = 3.935 s, the 75° ball lands, the scene stops, and its window, 3.93475 ± 0.00076 s, holds the calculator's 3.93444 s: validated. Its place is 20.366 m along, where the 15° ball landed 2.88 s earlier.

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
