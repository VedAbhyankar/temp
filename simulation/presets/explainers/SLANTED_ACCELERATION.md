### The question

A ball leaves the origin at (10, 14.7) m/s with a given acceleration of (−5, −9.820) m/s², slanting back as well as down. When does it stop rising, when does it stop moving forward, and where does it come back to y = 0?

### The calculator's answer

Each axis is a motion of its own. Along: x = 10t − 2.5t², v_x = 10 − 5t. Up: y = 14.7t − 4.910t², v_y = 14.7 − 9.820t. It stops rising at 1.497 s, at (9.37, 11.00) m, still moving forward at 2.5 m/s. It stops moving forward at 2 s, at (10, 9.76) m, its farthest along. It is back at y = 0 at 2.994 s, at x = 7.53 m, 2.47 m short of its farthest point.

### In the scene

The Ball leaves the origin at (10, 14.7) m/s with a = (−5, −9.820) m/s². Watches mark v_y = 0, v_x = 0 and y = 0; the run stops at the third. The step is 1 ms.

### Look

At t = 1 s, the ball is at (7.50, 9.79) m, moving at (5, 4.88) m/s.

At t = 2 s, it has stopped moving forward at 10.0 m along, 9.77 m up, falling at 4.94 m/s; it passed its top half a second earlier.

At t = 2.5 s, it is at (9.38, 6.07) m, moving back at 2.5 m/s.

At t = 2.995 s, it lands 7.53 m out, moving at (−4.98, −14.71) m/s, and the run stops.

### What it shows

The velocity need not lie along the acceleration. Each axis still moves on its own and the path is still a parabola, but its axis is tilted back along a, so the top and the farthest point come at different moments and the ball lands short of its farthest point.

### Try

Give it a = (−10, −9.82) m/s²: the top still comes at 1.497 s, forward motion stops at 1 s, 5 m along, and the ball lands at x = −15 m, behind where it started.

### Where the model stops

The slanted acceleration is given outright (A0.14); a steady headwind's drag would give a backward push, but one that falls as the ball slows.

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
    turning_model_error(decimal("7.54", METRE), "earth"),
    "first omitted term",
    "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
)
ball = scene.add_object(
    "Ball",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("10", METRE_PER_SECOND), decimal("14.7", METRE_PER_SECOND)),
    a=Vector2(
        decimal("-5", METRE_PER_SECOND_SQUARED), pull
    ),
)
scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=0)
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (motion in two dimensions with constant acceleration, axis by axis).
