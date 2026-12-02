### The question

A ball is thrown from the ground at (5, 14.7) m/s toward a wall 10 m away. How high up the wall does it arrive, and is it still rising then?

### The calculator's answer

The axis along says when: 5t = 10 at t = 2 s. The axis up says where: y = 14.7 × 2 − 4.910 × 2² = 9.76 m, with v_y = 14.7 − 9.820 × 2 = −4.94 m/s, falling. Its top came earlier, at 1.497 s, 11.00 m up and 7.48 m out, 2.5 m short of the wall.

### In the scene

The Ball leaves the origin at (5, 14.7) m/s with the Earth's surface pull. The wall is a watch at x = 10 m, drawn as a dashed upright line, and the run stops there; a second watch marks the top. The wall stops nothing: walls are collisions, Tier 7's. The step is 1 ms.

### Look

At t = 1 s, the ball is at (5, 9.79) m, still rising at 4.88 m/s.

At t = 1.4965 s, it passes its top, 11.01 m up and 7.49 m out.

At t = 1.5 s, it is just over the top, at (7.5, 11.01) m.

At t = 2 s, it reaches the wall 9.77 m up, falling at 4.94 m/s, and the run stops.

### What it shows

Hitting a target at a given distance is two questions, one per axis: along, when does the ball get there; up, where is it then. The independence of the axes is the method.

### Try

Throw at (10, 14.7) m/s: the ball reaches the wall at 1 s, 9.79 m up, still rising at 4.88 m/s, and the top watch never fires before the stop.

### Where the model stops

No air (A0.14), and a wall that stops nothing (A0.13): contact is Tier 7's.

### Build it yourself

```python
from simulation.uniform_field import surface_pull, turning_model_error, uniform_field_model_error
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
pull = -surface_pull("earth")  # the Earth's pull at its surface, one scalar per scene (A5.27, A0.20); the spans below are upper bounds on the flight (its top, its reach), rounded up (A0.14)
scene.carry_model_error(
    "the uniform field over the flight",
    uniform_field_model_error(decimal("11.0", METRE), "earth"),
    "first omitted term",
    "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
)
scene.carry_model_error(
    "the field's turning over the flight",
    turning_model_error(decimal("10.0", METRE), "earth"),
    "first omitted term",
    "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
)
ball = scene.add_object(
    "Ball",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("5", METRE_PER_SECOND), decimal("14.7", METRE_PER_SECOND)),
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, pull),
)
scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
scene.stop_when(scene.watch_position(ball.id, decimal("10", METRE), axis=0))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 4, "The Motion of Projectiles" (the horizontal and vertical motions, each answered on its own).
