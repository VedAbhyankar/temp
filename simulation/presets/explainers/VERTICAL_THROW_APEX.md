### The question

A ball is thrown straight up at 20 m/s. How high does it go, when does it stop, and what does its direction do at the top, where its velocity is zero?

### The calculator's answer

Along y it is a vertical throw: v_y = 20 − 9.820t, y = 20t − 4.910t². It stops rising at 20 / 9.820 = 2.037 s, v₀²/2g = 400 / 19.64 = 20.37 m up. Its direction is the unit tangent T = v / |v| (A1.21), which exists only where |v| is above zero: at the apex it has no value.

### In the scene

The Ball leaves the origin at (0, 20) m/s with the Earth's surface pull. The run stops at the first step past the apex, 2.037 s. The step is 1 ms.

### Look

At t = 0 s, the velocity arrow is 20 m/s straight up.

At t = 1 s, the ball is at 15.09 m, still rising at 10.18 m/s: the arrow is half its starting length.

At t = 2.037 s, 0.4 ms past the apex, the ball is at the top, 20.37 m up, and its velocity reads −0.0038 m/s. Its range lies wholly below zero, so the direction is defined and points down; at the apex itself, 2.0366 s, which no step lands on, it would have no value.

### What it shows

The arrow shrinks as the ball rises, becomes a point at the top and reappears pointing down. The direction is defined from the velocity alone, so for that one moment it has no value, while the components pass smoothly through zero.

### Try

Throw at 45°, `polar(20 m/s, 45°)`: at the top the velocity is (14.14, 0) m/s and the direction is (1, 0); the arrow shrinks to its horizontal part and keeps a length of 14.14 m/s. Throw straight up at 30 m/s: the apex comes at 3.055 s, 45.83 m up.

### Where the model stops

No air (A0.14).

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.carry_model_error(
    "the uniform field over the flight",
    uniform_field_model_error(decimal("20.37", METRE), "earth"),
    "first omitted term",
    "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
)
scene.add_object(
    "Ball",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, decimal("20", METRE_PER_SECOND)),
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, -surface_pull("earth")),
)
scene.stop_at_time(decimal("2.0366", SECOND))
```

### Sources

The uniform field's model error is the first omitted term of the Earth's pull expanded about its surface (`simulation/uniform_field.py`). The apex is the closed form of Tier 0: v = 20 m/s, g = 9.82022 m/s^2 (`surface_pull(earth)`, A5.27). The direction's definition and its refusal at a stop are A1.21 (`docs/notes/tier_notes/tier1.md`).
