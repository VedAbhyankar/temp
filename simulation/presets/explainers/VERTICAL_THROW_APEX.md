### The question

A ball is thrown straight up at 20 m/s. How high does it go, when does it stop, and what does its direction do at the top, where its velocity is zero?

### The calculator's answer

The ball's horizontal velocity is zero and its vertical velocity starts at v_0 = 20 m/s. Along y the motion is Tier 0's thrown ball: v_y = 20 - g t and y = 20 t - g t^2 / 2, with g = 9.82022 m/s^2 the Earth's pull at its surface (`surface_pull(earth)`). The ball stops rising when v_y = 0, at t = v_0 / g = 2.03661 s, and at the height v_0^2 / (2 g) = 20.3661 m. Its direction is the velocity over its length, T = v / |v| (A1.21), and that quotient exists only where the length lies above zero: at the apex the length is zero, so the direction has no value there.

### In the scene

A plane of two axes, stepped every millisecond. The Ball starts at the origin with v = (0, 20) m/s and a = (0, -surface_pull(earth)). A uniform-field model error of 6.3e-5 m/s^2 is carried, the first omitted term of the Earth's pull over the 20.37 m of the flight (2 g_R dh / R). The scene stops at 2.0366 s; with a step of 1 ms the first step past that moment is at 2.037 s.

### Look

At t = 0 the velocity arrow is 20 m/s straight up, and the components read (0, 20) m/s, with no horizontal part to draw.

At t = 1 s the ball is still rising: v = (0, 10.18) m/s, and the arrow is half its length at the start. The calculator's height is 15.09 m.

At t = 2.037 s the run stops, 0.4 ms after the apex. The velocity reads (0, -0.00379497 ± 1.3e-7) m/s: its length is 0.00379 m/s, and its range lies wholly above zero, so the direction is defined and points down. The calculator's place is y = 20.3661 ± 1.3e-7 m, the top. The simulated place reads 20.376 ± 0.010 m. The difference is the forward Euler step's truncation, which the scene declares in the range (A1.7); the range holds the calculator's value.

### What it shows

The arrow shrinks as the ball rises, reaches a point at the top, and reappears pointing down. The direction turns through zero length at a single moment, and a direction defined from the velocity alone has no value at that moment: the tangent is refused there, and the components keep their values. The height is a parabola in time, and the velocity passes through zero once, at 2.0366 s.

### Try

Set the throw to 45 degrees at 20 m/s (`polar(20 m/s, 45 degrees)`). At its top the velocity is (14.142, 0) m/s, its length is 14.142 m/s, and the direction is (1, 0) at the top: the arrow shrinks to its horizontal part and stays a vector.

Set the throw to 30 m/s straight up: the apex comes at 3.0551 s and the height is 45.83 m.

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
