### The question

A ball rolls off a table 1.225 m high at 3 m/s; at the same moment another is let go from the table's edge. Which reaches the floor first?

### The calculator's answer

Both leave with no upward speed, so both fall as y = 1.225 − 4.9t², and both reach y = 0 at t = 0.5 s, falling at 4.9 m/s. The rolled ball lands 3 × 0.5 = 1.5 m out; the dropped one directly below the edge.

### In the scene

A flat scene, the floor at y = 0. The Rolled ball and the Dropped ball at (0, 1.225) m, moving at (3, 0) and (0, 0) m/s, both with a = (0, −9.820223) m/s², and are stepped every 0.1 ms. Each has a watch for the floor; the scene stops at the dropped ball's.

### Look

At t = 0.25 s, both are 0.918241 ± 0.00013 m up, its range (the calculator: 0.918118 m). The rolled ball is 0.75 m out.

At t = 0.4995 s, both landings are noticed in the same step. Each landing is an event, and the window of each runs from 0.49939 s to 0.49961 s, 0.4995 ± 0.00011 s. The window holds the calculator's 0.499485 s for each, so both events are validated. The scene stops at 0.4996 s, with the rolled ball at 1.4988 m along; the dropped ball is at x = 0.

### What it shows

The classic demonstration of the independence of the axes: moving along does not keep a ball up. Seen from the side, the two balls are level at every moment, and their heights are the same numbers at every step.

### Try

Roll the ball at 6 m/s: it lands 3 m out, still at 0.5 s.

### Build it yourself

```python
from simulation.uniform_field import surface_pull, turning_model_error, uniform_field_model_error
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
pull = -surface_pull("earth")  # the Earth's pull at its surface, one scalar per scene (A5.27, A0.20); the spans below are upper bounds on the flight (its top, its reach), rounded up (A0.14)
scene.carry_model_error(
    "the uniform field over the flight",
    uniform_field_model_error(decimal("1.225", METRE), "earth"),
    "first omitted term",
    "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
)
scene.carry_model_error(
    "the field's turning over the flight",
    turning_model_error(decimal("1.50", METRE), "earth"),
    "first omitted term",
    "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
)
for name, along in (("Rolled ball", "3"), ("Dropped ball", "0")):
    ball = scene.add_object(
        name,
        x=Vector2(0.0 * METRE, decimal("1.225", METRE)),
        v=Vector2(decimal(along, METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, pull),
    )
    landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
scene.stop_when(landing)
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (the horizontal and vertical motions of a projectile are independent).
