### The question

Two balls are kicked at 20 m/s and 45° up, one straight ahead and one turned 30° to the side. Where does each land?

### The calculator's answer

`spherical(speed, elevation, azimuth)` gives the velocity (v cos e cos φ, v sin e, v cos e sin φ): y up, the azimuth φ turning from x toward z. Straight, φ = 0: (14.1421, 14.1421, 0) m/s. Turned, φ = 30°: (12.2474, 14.1421, 7.0711) m/s. Both have the same upward speed, so both land at t = 2.886150 s. The straight kick lands at (40.816, 0, 0) m. The turned one lands at (40.816 cos 30°, 0, 40.816 sin 30°) = (35.348, 0, 20.408) m, as far from the kicker: turning the kick changes its direction along the ground and leaves its speed along the ground at √(12.2474² + 7.0711²) = 14.1421 m/s.

### In the scene

A solid scene of three axes: x along, y up, z across, the ground the x–z plane. The Straight kick and the Kick turned 30 degrees start at the origin, both with a = (0, −9.8, 0) m/s², and are stepped every 1 ms. Each has a watch for its landing; the scene stops at the turned kick's.

### Look

At t = 1 s, both are 9.2470 ± 0.005 m up, its range. The straight kick is 14.1421 m along and 0 across; the turned one 12.2474 m along and 7.0711 m across.

At t = 2.888 s, both landings are events, noticed in the same step, and the window of each runs from 2.886 s to 2.889 s. The window holds 2.886150 s for each, so both events are validated. Over it the turned kick is between 35.3461 and 35.3829 m along and between 20.4071 and 20.4283 m across, which holds (35.348, 20.408) m. The scene stops.

### What it shows

A third axis is one more independent motion. The vertical motion is the same in both kicks, the horizontal motion is turned, and the lengths of the two landing positions agree: |(35.348, 0, 20.408)| = 40.816 m. Whether a scene is flat or solid is the scene's choice of axes (A1.2); the engine is the same.

### Try

Turn the kick 90°: it lands at (0, 0, 40.816) m. Along, its window is within 2 × 10⁻¹⁴ m of zero and holds zero: cos 90° is computed with a range around it, and the engine takes that range as it comes.

### Build it yourself

```python
from simulation.uniform_field import surface_pull, turning_model_error, uniform_field_model_error
scene.set_axes(3)
scene.set_step_size(decimal("0.001", SECOND))
pull = -surface_pull("earth")  # the Earth's pull at its surface, one scalar per scene (A5.27, A0.20); the spans below are upper bounds on the flight (its top, its reach), rounded up (A0.14)
scene.carry_model_error(
    "the uniform field over the flight",
    uniform_field_model_error(decimal("10.19", METRE), "earth"),
    "first omitted term",
    "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
)
scene.carry_model_error(
    "the field's turning over the flight",
    turning_model_error(decimal("40.74", METRE), "earth"),
    "first omitted term",
    "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
)
for name, turn in (("Straight kick", "0"), ("Kick turned 30 degrees", "30")):
    ball = scene.add_object(
        name,
        x=Vector3(0.0 * METRE, 0.0 * METRE, 0.0 * METRE),
        v=spherical(
            decimal("20", METRE_PER_SECOND),
            degrees(decimal("45", DIMENSIONLESS)),
            degrees(decimal(turn, DIMENSIONLESS)),
        ),
        a=Vector3(
            0.0 * METRE_PER_SECOND_SQUARED,
            pull,
            0.0 * METRE_PER_SECOND_SQUARED,
        ),
    )
    landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
scene.stop_when(landing)
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 3 (vectors in three dimensions, by components); Shiffman, *The Nature of Code*, ch. 1 (vectors).
