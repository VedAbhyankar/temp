### The question

A ball is thrown from the ground at (5, 14.7) m/s toward a wall 10 m away. How high up the wall does it arrive, and is it still rising then?

### The calculator's answer

The axis along answers when: 5t = 10 at t = 2 s. The axis up answers where: y = 14.7 × 2 − 4.9 × 2² = 9.8 m, with v_y = 14.7 − 9.8 × 2 = −4.9 m/s. It is already falling, at v = (5, −4.9) m/s. Its top came earlier, at 1.5 s, at (7.5, 11.025) m, 2.5 m short of the wall.

### In the scene

A flat scene. The Ball starts at (0, 0) m, moving at (5, 14.7) m/s, with a = (0, −9.8) m/s², and is stepped every 1 ms. The wall is a watch for when x = 10 m; it is drawn as an upright dashed line, and the scene stops there. A second watch asks when v_y reaches 0. The wall stops no ball: the watch notices the ball there and does nothing more, since walls, like every collision, belong to Tier 7.

### Look

At t = 1 s, (5, 9.8049 ± 0.005) m, where ± 0.005 m is its range. The calculator's is (5, 9.8) m; v = (5, 4.9) m/s. Along, with no acceleration, it is the calculator's to rounding.

At t = 1.5 s, the top is noticed in the step ending at 1.5 s, an event. Its window runs from 1.499 s to 1.501 s and holds 1.5 s, so the event is validated: its window holds the calculator's moment for it. Over it the ball is between 7.495 and 7.505 m along and between 11.0250 and 11.0397 m up, which holds (7.5, 11.025) m.

At t = 2 s, the wall is reached in the step ending at 2 s. The window, 1.999 s to 2.001 s, holds the calculator's 2 s: validated. Over it the ball is between 9.7951 and 9.8245 m up, which holds 9.8 m. v_y lies between −4.9098 and −4.8902 m/s: surely falling. The scene stops.

### What it shows

Hitting a target at a given distance is two questions, one per axis. Along: when does it get there? Up: where is it then? The independence of the axes is used here as a method.

### Try

Throw it twice as fast along, at (10, 14.7) m/s. It reaches the wall at 1 s, at the same 9.8 m up, but still rising, at 4.9 m/s. Its top would come at 1.5 s, after the scene has stopped, so the v_y watch never answers.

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
