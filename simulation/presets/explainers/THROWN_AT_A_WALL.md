### The question

A ball is thrown from the ground at (5, 14.7) m/s toward a wall 10 m away. How high up the wall does it arrive, and is it still rising then?

### The calculator's answer

The axis along answers when: 5t = 10 at t = 2 s. The axis up answers where: y = 14.7 × 2 − 4.910112 × 2² = 9.7596 m, with v_y = 14.7 − 9.820223 × 2 = −4.9404 m/s. It is already falling, at v = (5, −4.9404) m/s. Its top came earlier, at t = 14.7 / 9.820223 = 1.4969 s, at (7.4846, 11.0023) m, 2.5154 m short of the wall.

### In the scene

A flat scene. The Ball starts at (0, 0) m, moving at (5, 14.7) m/s, with a = (0, −9.820223) m/s², and is stepped every 1 ms. The wall is a watch for when x = 10 m; it is drawn as an upright dashed line, and the scene stops there. A second watch asks when v_y reaches 0. The wall stops no ball: the watch notices the ball there and does nothing more, since walls, like every collision, belong to Tier 7.

### Look

At t = 1 s, the ball is at (5, 9.7948 ± 0.005) m, where ± 0.005 m is its range. The calculator's is (5, 9.78989) m; v = (5, 4.87978) m/s. Along, with no acceleration, it is exactly at 5 m.

At t = 1.5 s, the ball is at (7.5 ± 8.5 × 10⁻¹³, 11.0096 ± 0.0074) m, with v = (5, −0.030335) m/s. It is just past its top.

At t = 1.4965 s, the top is noticed: the v_y watch's event has the window 1.4965 ± 0.00051 s, from 1.49599 s to 1.49701 s, which holds the calculator's 1.49691 s, so it is validated. The ball's height there is 11.0023 m.

At t = 2 s, the wall is reached in the step ending at 2 s. The window, 2 ± 0.0011 s, from 1.9989 s to 2.0011 s, holds the calculator's 2 s: validated. Over it the ball is at (10 ± 9.4 × 10⁻¹³ m, 9.76937 ± 0.0099) m, against the calculator's (10, 9.75955) m; v = (5, −4.94045) m/s, falling. The ball is 9.77 m up at the wall, and the scene stops there.

### What it shows

Hitting a target at a given distance is two questions, one per axis. Along: when does it get there? Up: where is it then? The independence of the axes is used here as a method.

The 2D/3D switch: the scene is a plane, and a line refuses it, because the ball's velocity has a part off the x axis. Set to space, the ball keeps z = 0, the sandbox adds that zero to its readings, and the numbers stay the same.

### Try

Throw it twice as fast along, at (10, 14.7) m/s. The prediction is that it reaches the wall at 1 s, 9.79 m up, still rising at 4.88 m/s. The run's window is 1 ± 0.0011 s, validated, and the scene stops at 1.001 s with the ball at (10.01 ± 8.1 × 10⁻¹³, 9.79968 ± 0.005) m, moving at (10, 4.86996) m/s. Its top would come at 1.4969 s, after the scene has stopped, so the v_y watch never answers.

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
