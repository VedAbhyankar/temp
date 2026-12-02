### The question

A ball is let go from 100 m, where the Earth's pull gives it −9.82 m/s². At 3 s a push of +6 m/s² is added on top of gravity. When does the ball reach the ground, and how fast is it falling then?

### The calculator's answer

The two accelerations add: −9.820 m/s² before 3 s, −9.820 + 6 = −3.820 m/s² after. Position and velocity carry over at 3 s, where the ball is at 55.81 m falling at 29.46 m/s. From there, 55.81 = 29.46 τ + 1.910 τ² gives τ = 1.706 s: the ball lands at 4.706 s at 35.98 m/s. Gravity alone would land it at 4.513 s at 44.3 m/s.

### In the scene

The Ball starts at 100 m, at rest, with the Earth's surface pull, −9.820 m/s². A scheduled change adds +6 m/s² from 3 s on. A watch stops the run at the ground. The step is 1 ms.

### Look

At t = 1 s, the ball has fallen 4.9 m and moves down at 9.82 m/s: gravity alone.

At t = 3 s, it is at 55.8 m, falling at 29.46 m/s; the push switches on, and the acceleration reading changes from −9.82 to −3.82 m/s².

At t = 3.5 s, it is at 40.6 m, falling at 31.37 m/s: the half second added 1.91 m/s, where gravity alone would have added 4.91 m/s.

At t = 4.5 s, it is 7.3 m up at 35.19 m/s.

At t = 4.707 s, it reaches the ground at 35.98 m/s and the run stops, the landing placed between 4.705 s and 4.707 s.

### What it shows

A change adds to what the body already has: the push cancels part of gravity and leaves the rest. The velocity graph bends at 3 s from a slope of −9.82 to −3.82 m/s²; the position graph has no kink there, since the velocity carries over.

### Try

Give the push an end at 4 s ("until t"): gravity alone acts again, and the ball lands at 4.668 s at 39.84 m/s. Make the push +9.820 m/s²: from 3 s the ball falls at a steady 29.46 m/s and lands at 4.89 s.

### Where the model stops

The accelerations are given outright (A0.14): the push comes from nothing, and its force waits for Tier 2's masses.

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
