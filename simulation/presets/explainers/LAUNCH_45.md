### The question

A ball leaves the ground at 20 m/s, 45° above level. How high does it go, how far does it fly, and how long is it in the air?

### The calculator's answer

The ball leaves at v₀ = (20 cos 45°, 20 sin 45°) = (14.1421, 14.1421) m/s. Along, nothing accelerates it: x = 14.1421t. Up, it is Tier 0's thrown ball: y = 14.1421t − 4.9t². It stops rising when v_y = 14.1421 − 9.8t = 0, at t = 1.443075 s, at height v_y²/(2g) = 200/19.6 = 10.204 m, 20.408 m along. It is back at y = 0 at twice that, t = 2.886150 s, at R = v² sin 2θ / g = 400/9.8 = 40.816 m, moving at (14.1421, −14.1421) m/s: as fast as it left, 45° below level.

### In the scene

A flat scene of two axes, x along and y up. The Ball starts at (0, 0) m, launched by `polar(20 m/s, 45°)`, with a = (0, −9.8) m/s², and is stepped every 1 ms. Two watches ask when v_y reaches 0, the top, and when y reaches 0, the landing; the scene stops at the landing.

### Look

At t = 0.5 s, x = (7.0711, 5.8485 ± 0.0025) m, where ± 0.0025 m is its range. Along, the simulation is the calculator's 7.0711 m to within 10⁻¹³ m: with no acceleration along x, Euler makes no error there, and the range is rounding alone. Up, the calculator says 5.8461 m: Euler runs high by ½ × 9.8 × 0.5 × 0.001 = 0.00245 m, exactly the error it declares. v = (14.1421, 9.2421) m/s; the speed, the length of v, is 16.894 m/s.

At t = 1.444 s, v_y crosses zero in the step ending at 1.444 s. The top is an event, and its window runs from 1.443 s to 1.444 s. It holds the calculator's 1.443075 s, so the event is validated: its window holds the calculator's moment for it. Over the window the ball is between 20.4071 and 20.4212 m along and between 10.2041 and 10.2182 m up, a box that holds the calculator's (20.408, 10.204) m. v_x is 14.1421 m/s throughout: at the top the ball is still moving, sideways, and its speed is at its smallest.

At t = 2 s, x = (28.2843, 8.6941 ± 0.0099) m against the calculator's (28.2843, 8.6843) m; v = (14.1421, −5.4579) m/s, falling now.

At t = 2.888 s, the landing is noticed. The window, 2.886 s to 2.889 s, holds 2.886150 s: validated. Over it the ball is between 40.8142 and 40.8566 m along, which holds 40.816 m, and v_y lies between −14.1701 and −14.1407 m/s, which holds −14.1421 m/s. The scene stops.

### What it shows

Two motions at once, each on its own axis: along, constant velocity; up, the thrown ball of Tier 0, rising for 1.443 s and falling for 1.443 s. Neither reads the other. Their sum is a parabola, y = x − 0.0245x² here. Forward Euler's path is a parabola too, with the same curvature and a slope raised by g·dt/(2v_x): the tests fit one through its points to within 10⁻⁹ m.

### Try

Launch at 40 m/s: twice the speed, four times the range, 163.265 m, and twice the time, 5.7723 s. Step every 10 ms in place of every 1 ms: the landing is noticed at 2.9 s, its window widens to 2.880 s to 2.910 s, and it still holds 2.886150 s.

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
