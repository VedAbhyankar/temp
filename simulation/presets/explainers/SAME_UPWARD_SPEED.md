### The question

Two balls are thrown from one spot with the same upward speed, 14.7 m/s, one moving along at 5 m/s and the other at 25 m/s. Which lands first?

### The calculator's answer

Neither. Up, both are one thrown ball: y = 14.7t − 4.910t², topping out 11.00 m up at 1.497 s and back down at 2.994 s. The motion along sets where each lands and has no say in when: the slow ball at 5 × 2.994 = 14.97 m, the fast one at 25 × 2.994 = 74.85 m.

### In the scene

The Slow ball and the Fast ball leave the origin at (5, 14.7) and (25, 14.7) m/s with the Earth's surface pull. Watches mark each landing. The step is 1 ms.

### Look

At t = 0 s, both leave the origin rising at 14.7 m/s.

At t = 1.5 s, both are at the top, 11.01 m up, the slow ball 7.5 m along, the fast one 37.5 m.

At t = 2.9945 s, both land together, at 14.98 m and 74.88 m, and the run stops.

### What it shows

The time of flight belongs to the vertical motion alone. Five times the speed along gives five times the range and the same time aloft.

### Try

Give the slow ball no speed along: it goes straight up and down, Tier 0's thrown ball, and lands at the same 2.994 s.

### Where the model stops

No air (A0.14): drag grows with the total speed, so the fast ball would come down sooner and nearer.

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
