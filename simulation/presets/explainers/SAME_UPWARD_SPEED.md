### The question

Two balls are thrown from the same spot with the same upward speed, 14.7 m/s, one moving along at 5 m/s and the other at 25 m/s. Which lands first?

### The calculator's answer

Neither ball lands first. Up, both are the same thrown ball: y = 14.7t − 4.9t², at the top 11.025 m up at 1.5 s, back at y = 0 at t = 3 s. What happens along decides where they land and has no say in when: the slow ball at 5 × 3 = 15 m, the fast one at 25 × 3 = 75 m.

### In the scene

A flat scene. The Slow ball and the Fast ball start at (0, 0) m, launched at (5, 14.7) and (25, 14.7) m/s, both with a = (0, −9.8) m/s², and are stepped every 1 ms. Each has a watch for its landing; the scene stops at the fast ball's.

### Look

At t = 1.5 s, both are 11.03235 ± 0.0074 m up, its range (the calculator: 11.025 m). Both v_y ranges hold 0: both at the top together. The slow ball is 7.5 m along, the fast one 37.5 m.

At t = 3.001 s, both landings are noticed in the same step. Each landing is an event, and the window of each runs from 2.999 s to 3.003 s. The window holds the calculator's 3 s for each, so both events are validated. Over it the slow ball is between 14.995 and 15.015 m along and the fast one between 74.975 and 75.075 m: each holds its calculator's place. The scene stops.

### What it shows

The independence of the axes (spec, Tier 1). The two balls' heights are the same numbers at every step, bit for bit, because each axis is stepped by itself and the y axis never reads the x axis (A1.5). A ball's motion along does not hurry or delay its fall.

### Try

Give the slow ball no speed along: it goes straight up and down, Tier 0's thrown ball, and still lands at 3 s, now at x = 0.

### Build it yourself

```python
from simulation.uniform_field import surface_pull, turning_model_error, uniform_field_model_error
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
pull = -surface_pull("earth")  # the Earth's pull at its surface, one scalar per scene (A5.27, A0.20); the spans below are upper bounds on the flight (its top, its reach), rounded up (A0.14)
scene.carry_model_error(
    "the uniform field over the flight",
    uniform_field_model_error(decimal("11.01", METRE), "earth"),
    "first omitted term",
    "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
)
scene.carry_model_error(
    "the field's turning over the flight",
    turning_model_error(decimal("74.9", METRE), "earth"),
    "first omitted term",
    "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
)
for name, along in (("Slow ball", "5"), ("Fast ball", "25")):
    ball = scene.add_object(
        name,
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(decimal(along, METRE_PER_SECOND), decimal("14.7", METRE_PER_SECOND)),
        a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, pull),
    )
    landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
scene.stop_when(landing)
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (the horizontal and vertical motions of a projectile are independent); Galileo, *Two New Sciences*, Fourth Day.
