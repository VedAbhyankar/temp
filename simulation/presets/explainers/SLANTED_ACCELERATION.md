### The question

A ball leaves (0, 0) m at (10, 14.7) m/s. Its acceleration is given: (−5, −9.820223) m/s², slanting back as well as down. When does it stop rising, when does it stop moving forward, and where does it come back to y = 0?

### The calculator's answer

Each axis is a Tier 0 motion of its own. Along, x = 10t − 2.5t² and v_x = 10 − 5t. Up, y = 14.7t − 4.9t² and v_y = 14.7 − 9.8t. It stops rising at t = 1.5 s, at (9.375, 11.025) m, still moving forward at 2.5 m/s. It stops moving forward at t = 2 s, at (10, 9.8) m, its farthest along, falling at 4.9 m/s. It is back at y = 0 at t = 3 s, at x = 30 − 22.5 = 7.5 m, moving at (−5, −14.7) m/s. That is 2.5 m short of its farthest point: it has come back.

### In the scene

A flat scene. The Ball starts at (0, 0) m, moving at (10, 14.7) m/s, with a = (−5, −9.820223) m/s², and is stepped every 1 ms. Three watches ask when v_y reaches 0, when v_x reaches 0 and when y reaches 0; the scene stops at the third.

### Look

At t = 1 s, (7.5025 ± 0.0026, 9.7948 ± 0.005) m, where each ± is its range. The calculator's is (7.5, 9.78989) m; v = (5, 4.87978) m/s. Euler declares its lag in each coordinate.

At t = 2 s, v_x reaches zero in the step ending at 2 s. The window, 1.9989 s to 2.0011 s, holds 2 s: validated. Over it the ball is at (10.005 ± 0.0051, 9.76937 ± 0.0099) m, against the calculator's (10, 9.75955) m.

At t = 2.5 s, (9.38125 ± 0.0063, 6.07408 ± 0.013) m, against the calculator's (9.375, 6.0618) m; v = (−2.5, −9.85056) m/s. It is coming back.

At t = 2.995 s, the landing is noticed and the scene stops. The window, 2.9945 ± 0.0016 s, runs from 2.9929 s to 2.9961 s and holds the calculator's 2.99382 s: validated. The ball is at (7.53242 ± 0.0075, ≤ 0.018) m, its horizontal place 7.5 m out and its height at the ground.

### What it shows

Here the acceleration is not along an axis, and the velocity is not along the acceleration. Each axis still moves on its own, and the path is still a parabola, but its axis lies along a, tilted back from the upright. So the top (v_y = 0) and the farthest point along (v_x = 0) come at different moments, and the ball lands nearer than its farthest point.

The independence of the axes is not special to x and y: it holds along any two perpendicular directions. Taken along a and across it, this is a launch like the 45° one: steady across, and Tier 0's thrown ball along a. But reading the motion in those tilted axes takes a projection, the dot product, which is Tier 3's (A1.6). The scene reads it in x and y, where both axes accelerate.

### Try

Give it a = (−10, −9.8) m/s². The top still comes at 1.5 s, since nothing up has changed, now at (3.75, 11.025) m. It stops moving forward at 1 s, 5 m along. It is back at y = 0 at 3 s, at x = −15 m: behind where it started.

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
