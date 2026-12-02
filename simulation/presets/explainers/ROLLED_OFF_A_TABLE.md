### The question

A ball rolls off a table 1.225 m high at 3 m/s; at the same moment another is let go from the table's edge. Which reaches the floor first?

### The calculator's answer

Both leave with no upward speed, so both fall as y = 1.225 − 4.910t² and reach the floor together at t = √(2 × 1.225 / 9.820) = 0.4995 s, falling at 4.91 m/s. The rolled ball lands 3 × 0.4995 = 1.50 m out, the dropped one directly below the edge.

### In the scene

The Rolled ball and the Dropped ball start at the table's edge, (0, 1.225) m, at (3, 0) and (0, 0) m/s, with the Earth's surface pull. Watches mark each at the floor. The step is 0.1 ms.

### Look

At t = 0 s, both leave the edge, one moving out at 3 m/s.

At t = 0.25 s, both are at 0.918 m, the same height, falling at 2.46 m/s; the rolled ball is 0.75 m out.

At t = 0.4995 s, both reach the floor together, the rolled ball 1.50 m out, and the run stops.

### What it shows

The horizontal motion has no say in the fall: the two balls share one vertical motion at every moment, and differ only in where along they are.

### Try

Roll the ball at 6 m/s: it lands 3.00 m out, at the same 0.4995 s.

### Where the model stops

The ball slides off with no spin and no air (A0.14); a rolling ball's spin plays no part in its flight until air acts on it.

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
