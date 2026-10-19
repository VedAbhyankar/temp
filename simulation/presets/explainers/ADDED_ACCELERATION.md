### The question

A ball is let go from 100 m, where the Earth's pull gives it −9.82 m/s². At 3 s a push of +6 m/s² is added on top of gravity. When does the ball reach the ground, and how fast is it falling then?

### The calculator's answer

From 0 to 3 s the acceleration is −9.820223 m/s² alone: at 3 s the ball is at 100 − 4.910112 × 3² = 55.81 m, falling at 9.820223 × 3 = 29.46 m/s.

From 3 s the acceleration is the sum, −9.820223 + 6 = −3.820223 m/s². Measured from 3 s, the ball falls 29.46 τ + 1.91011 τ² metres in a time τ, so it reaches the ground when 1.91011 τ² + 29.46 τ = 55.81, τ = 1.7057 s. It lands at t = 4.7057 s, falling at 29.46 + 3.820 × 1.7057 = 35.98 m/s.

Without the push the ball lands at √(2 × 100 / 9.820223) = 4.5129 s, at 44.3 m/s.

### In the scene

The Ball at x = 100 m, at rest, with the Earth's pull at its surface, a = −9.820223 m/s² from t = 0 (one object; the uniform field's model error is carried), stepped every 1 ms. A change adds +6 m/s² from t = 3 s and has no end, so the ball's acceleration is the given −9.820223 m/s² plus the change. A watch asks when the ball reaches x = 0 m, and the scene stops there.

### Look

At t = 1 s, x = 95.0948 m ± 0.005 m (calculator: 95.09 m), v = −9.82 m/s: gravity alone.

At t = 3 s, x = 55.8237 m ± 0.015 m (calculator: 55.81 m), v = −29.46 m/s. The change takes effect at the first step whose time reaches 3 s, and from that step the acceleration reads −3.82 m/s².

At t = 3.5 s, x = 40.6168 m ± 0.016 m (calculator: 40.60 m), v = −31.37 m/s: half a second at −3.82 m/s² after 29.46 m/s, as the sum says.

At t = 4.5 s, x = 7.3378 m ± 0.018 m (calculator: 7.32 m), v = −35.19 m/s.

At t = 4.707 s, the ground is noticed, an event. Its window runs from 4.7049 s to 4.7071 s and holds 4.70572 s, the calculator's moment, so the event is validated. The velocity at the noticed step is −35.98 m/s. The scene stops.

### What it shows

One body with two stretches of constant acceleration, −9.82 m/s² and then −3.82 m/s², joined where position and velocity carry over and only the acceleration changes. The velocity graph bends at 3 s from the slope −9.82 to the slope −3.82. A change adds to what the body has: the −9.82 m/s² from the start is still in the sum after 3 s.

### Try

Give the push an end: before running, remove the change and add 6 m/s² again from t = 3 s with 4 s in its until t field. The acceleration returns to −9.82 m/s² at 4 s, and the ball lands at 4.668 s, falling at 39.84 m/s, a little sooner than the push that never ends.

### Build it yourself

```python
from simulation.uniform_field import surface_pull, uniform_field_model_error

scene.set_step_size(decimal("0.001", SECOND))
fall = -surface_pull("earth")  # the Earth's pull at its surface, one object (A0.20)
ball = scene.add_object(
    "Ball",
    x=decimal("100", METRE),
    v=0.0 * METRE_PER_SECOND,
    a=fall,
)
scene.schedule_acceleration(
    ball.id, decimal("3", SECOND), decimal("6", METRE_PER_SECOND_SQUARED)
)
scene.carry_model_error(
    "the uniform field over the fall",
    uniform_field_model_error(decimal("100", METRE), "earth"),
    "first omitted term",
    "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
)
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 2 (motion in stages of constant acceleration).
