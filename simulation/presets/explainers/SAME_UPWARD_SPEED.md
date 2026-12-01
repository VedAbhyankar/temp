### The question

Two balls are thrown from the same spot with the same upward speed, 14.7 m/s, one moving along at 5 m/s and the other at 25 m/s. Which lands first?

### The calculator's answer

Neither ball lands first. Up, both are the same thrown ball: y = 14.7t − 4.910112t², with g = 9.820223 m/s². At the top it is 11.0023 m up, at t = 14.7 / 9.820223 = 1.4969 s, and it is back at y = 0 at t = 2 × 14.7 / 9.820223 = 2.99382 s. What happens along decides where they land and has no say in when: the slow ball at 5 × 2.99382 = 14.969 m, the fast one at 25 × 2.99382 = 74.846 m.

### In the scene

A flat scene. The Slow ball and the Fast ball start at (0, 0) m, launched at (5, 14.7) and (25, 14.7) m/s, both with a = (0, −9.820223) m/s², and are stepped every 1 ms. Each has a watch for its landing; the scene stops at the fast ball's.

### Look

At t = 0 s, both balls are at (0, 0) m. The slow ball moves at (5, 14.7) m/s and the fast ball at (25, 14.7) m/s, so their heights start together.

At t = 1.5 s, both balls are 11.0096 ± 0.0074 m up, its range, where the calculator gives 11.0022 m. Both are just past the top, with v_y = −0.030335 m/s for each. The slow ball is 7.5 m along, the fast one 37.5 m.

At t = 2.9945 s, both landings are noticed in the same step. Each landing is an event, and the window of each runs from 2.9929 s to 2.9961 s, 2.9945 ± 0.0016 s. The window holds the calculator's 2.99382 s for each, so both events are validated. At the stop, 2.995 s, the slow ball is at 14.975 ± 2.5 × 10⁻¹² m along and the fast one at 74.875 ± 1.2 × 10⁻¹¹ m, where the calculator gives 14.975 m and 74.875 m. Both heights read within 0.018 m of the ground.

### What it shows

The independence of the axes (spec, Tier 1). The two balls' heights are the same numbers at every step, bit for bit, because each axis is stepped by itself and the y axis never reads the x axis (A1.5). A ball's motion along does not hurry or delay its fall.

The 2D/3D switch: the scene is a plane, so a line refuses it. The slow ball's velocity has a part off the x axis, and a line holds motion along x alone. Set to space, the balls keep z = 0, the sandbox adds that zero to its readings, and the numbers do not change.

### Try

Give the slow ball no speed along, so it goes straight up and down, as Tier 0's thrown ball does. The run's landing window, 2.9945 ± 0.0016 s, holds the calculator's 2.99382 s, and the slow ball stays at x = 0 (within 0.018 m, the Euler lag in y).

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
