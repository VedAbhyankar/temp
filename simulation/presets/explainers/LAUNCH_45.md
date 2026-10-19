### The question

A ball leaves the ground at 20 m/s, 45° above level. How high does it go, how far does it fly, and how long is it in the air?

### The calculator's answer

The ball leaves at v₀ = (20 cos 45°, 20 sin 45°) = (14.1421, 14.1421) m/s. Along, nothing accelerates it: x = 14.1421t. Up, it is Tier 0's thrown ball: y = 14.1421t − 4.9t². It stops rising when v_y = 14.1421 − 9.8t = 0, at t = 1.443075 s, at height v_y²/(2g) = 200/19.6 = 10.204 m, 20.408 m along. It is back at y = 0 at twice that, t = 2.886150 s, at R = v² sin 2θ / g = 400/9.8 = 40.816 m, moving at (14.1421, −14.1421) m/s: as fast as it left, 45° below level.

### In the scene

A flat scene of two axes, x along and y up. The Ball starts at (0, 0) m, launched by `polar(20 m/s, 45°)`, with a = (0, −9.820223) m/s², and is stepped every 1 ms. Two watches ask when v_y reaches 0, the top, and when y reaches 0, the landing; the scene stops at the landing.

### Look

At t = 0.5 s, x = (7.07107, 5.84599 ± 0.0025) m, where ± 0.0025 m is its range. Along, the simulation is the calculator's 7.07107 m to within 10⁻¹³ m: with no acceleration along x, Euler makes no error there. Up, the calculator says 5.84354 m: Euler runs high by ½ × 9.820223 × 0.5 × 0.001 = 0.00245 m, the error it declares. v = (14.1421, 9.23202) m/s; the speed, the length of v, is 16.889 m/s.

At t = 1 s, x = (14.1421, 9.23693 ± 0.005) m against the calculator's (14.1421, 9.23202) m, and v = (14.1421, 4.32191) m/s. v_x is 14.1421 m/s throughout: at the top the ball is still moving, sideways.

At t = 1.4401 s, v_y crosses zero. The top is an event, and its window runs from 1.43999 s to 1.44101 s, 1.4405 ± 0.00051 s. It holds the calculator's 1.4401 s, so the event is validated: its window holds the calculator's moment for it.

At t = 2 s, x = (28.2843, 8.65364 ± 0.0099) m against the calculator's (28.2843, 8.64382) m; v = (14.1421, −5.49831) m/s, falling now.

At t = 2.882 s, the landing is noticed and the scene stops. The window, 2.8815 ± 0.0016 s, runs from 2.8799 s to 2.8831 s and holds the calculator's 2.88021 s: validated. The ball is at x = 40.7576 m, and its height is at most 0.026 m from the ground.

### What it shows

Two motions at once, each on its own axis: along, constant velocity; up, the thrown ball of Tier 0, rising for 1.4401 s and falling for 1.4401 s. Neither reads the other. Their sum is a parabola, y = x − 0.0245x² here. Forward Euler's path is a parabola too, with the same curvature and a slope raised by g·dt/(2v_x): the tests fit one through its points to within 10⁻⁹ m.

### Try

Launch at 40 m/s: twice the speed, four times the range, 162.93 m, and twice the time, 5.7603 s. Step every 10 ms in place of every 1 ms: the landing is noticed at 2.9 s, its window widens to 2.880 s to 2.910 s, and it still holds 2.886150 s.

### Build it yourself

```python
from simulation.uniform_field import surface_pull, turning_model_error, uniform_field_model_error
scene.set_axes(2)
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
ball = scene.add_object(
    "Ball",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=polar(decimal("20", METRE_PER_SECOND), degrees(decimal("45", DIMENSIONLESS))),
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, pull),
)
scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (vectors; projectile motion as two independent motions); Galileo, *Two New Sciences*, Fourth Day (the range is largest at 45°).
