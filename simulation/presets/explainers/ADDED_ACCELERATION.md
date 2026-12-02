### The question

A ball is let go from 100 m, where the Earth's pull gives it −9.82 m/s². At 3 s a push of +6 m/s² is added on top of gravity, as a rocket strapped to the ball might give. When does the ball reach the ground, and how fast is it falling then?

### The calculator's answer

Accelerations acting on one body add. Before 3 s the ball has gravity alone, a₁ = −9.820 m/s²; after it, a₂ = −9.820 + 6 = −3.820 m/s². Each stretch is uniformly accelerated, and the second begins where the first ends: the position and the velocity carry over, and only the acceleration jumps.

The first stretch, from rest at 100 m: at t = 3 s,

x = 100 m − ½ × 9.820 m/s² × (3 s)² = 55.81 m,  v = −9.820 m/s² × 3 s = −29.46 m/s.

The second stretch, timed by τ = t − 3 s, starts from those values: x = 55.81 − 29.46 τ − ½ × 3.820 τ². The ball reaches the ground when 1.910 τ² + 29.46 τ = 55.81, whose positive root is τ = 1.706 s. It lands at t = 4.706 s, falling at 29.46 + 3.820 × 1.706 = 35.98 m/s. Without the push it would have landed at √(2 × 100 / 9.820) = 4.513 s, at 44.3 m/s.

### In the scene

The Ball hangs at x = 100 m, at rest, with the Earth's pull at its surface, −9.820 m/s², from the start. A scheduled change adds +6 m/s² from t = 3 s on, with no end. A watch asks when the ball reaches the ground, and the run stops there. The step is 1 ms.

### Look

At t = 1 s, the ball has fallen 4.9 m and moves down at 9.82 m/s: gravity alone.

At t = 3 s, it is at 55.8 m, falling at 29.46 m/s. The push switches on at this step, and the acceleration reading changes from −9.82 to −3.82 m/s².

At t = 3.5 s, it is at 40.6 m, falling at 31.37 m/s: the half second at −3.82 m/s² added only 1.91 m/s, where gravity alone would have added 4.91 m/s.

At t = 4.5 s, it is 7.3 m up, falling at 35.19 m/s.

At t = 4.707 s, it reaches the ground at 35.98 m/s and the run stops. The watch places the landing between 4.705 s and 4.707 s, around the 4.706 s worked out above.

### What it shows

On the velocity graph, the line bends at 3 s from the slope −9.82 m/s² to the slope −3.82 m/s²; on the position graph, the parabola continues with no kink, since the velocity carries over. A change adds to what the body already has: the −9.82 m/s² of gravity is still in the sum after 3 s, and the push only cancels part of it.

### Try

Give the push an end: remove the change and add 6 m/s² again from t = 3 s with "until t" set to 4 s. Gravity alone acts again after 4 s, and the ball lands sooner and faster, at 4.668 s and 39.84 m/s. Then make the push +9.820 m/s²: from 3 s the two cancel, and the ball keeps falling at a steady 29.46 m/s, landing at 3 s + 55.81 m / 29.46 m/s = 4.89 s.

### Where the model stops

The ball's acceleration is given outright (A0.14), so the push needs no rocket and no fuel; with a mass, Tier 2 asks what force gives it.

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
