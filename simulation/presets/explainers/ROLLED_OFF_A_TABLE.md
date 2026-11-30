### The question

A ball rolls off a table 1.225 m high at 3 m/s; at the same moment another is let go from the table's edge. Which reaches the floor first?

### The calculator's answer

Both leave with no upward speed, so both fall as y = 1.225 − 4.910112t², with g = 9.820223 m/s². Both reach y = 0 at t = √(2 × 1.225 / 9.820223) = 0.49948 s, falling at 4.906 m/s. The rolled ball lands 3 × 0.49948 = 1.4985 m out; the dropped one directly below the edge.

### In the scene

A flat scene, the floor at y = 0. The Rolled ball and the Dropped ball at (0, 1.225) m, moving at (3, 0) and (0, 0) m/s, both with a = (0, −9.820223) m/s², and are stepped every 0.1 ms. Each has a watch for the floor; the scene stops at the dropped ball's.

### Look

At t = 0 s, both balls are at (0, 1.225) m. The rolled ball moves at (3, 0) m/s and the dropped one at (0, 0) m/s.

At t = 0.25 s, both are 0.918241 ± 0.00013 m up, its range, where the calculator gives 0.918118 m. The rolled ball is 0.75 m out, and the dropped one is still under the edge.

At t = 0.4995 s, both landings are noticed in the same step. Each landing is an event, and the window of each runs from 0.49939 s to 0.49961 s, 0.4995 ± 0.00011 s. The window holds the calculator's 0.49948 s for each, so both events are validated. The scene stops at 0.4996 s, with the rolled ball at 1.4988 ± 5.7 × 10⁻¹³ m along, where the calculator gives 1.4988 m. The dropped ball is at x = 0, and both heights read −0.000319 ± 0.00025 m, the Euler lag at the floor.

### What it shows

The classic demonstration of the independence of the axes: moving along does not keep a ball up. Seen from the side, the two balls are level at every moment, and their heights are the same numbers at every step.

The 2D/3D switch: the scene is a plane, so a line refuses it, because the rolled ball's position has a part off the x axis. Set to space, both balls keep z = 0, the sandbox adds that zero to its readings, and the numbers do not change.

### Try

Roll the ball at 6 m/s. The prediction is that it lands 3 m out, at 6 × 0.49948 = 2.9969 m, still at 0.49948 s. The run's landing window is 0.4995 ± 0.00011 s, validated, and at the stop, 0.4996 s, the rolled ball is at 2.9976 ± 1.2 × 10⁻¹² m.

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
