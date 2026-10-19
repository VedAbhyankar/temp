### The question

A ball leaves a 44.1 m tower moving level at 10 m/s. What path does it trace, and where does it land?

### The calculator's answer

Along, the ball covers 10 m each second: 10, 20, 30 m at 1, 2, 3 s. Down, it falls from rest: 4.9, 19.6, 44.1 m at 1, 2, 3 s, as the squares of the times, 1 : 4 : 9. So the distance fallen is as the square of the distance along: y = 44.1 − 0.049x², half of a parabola with its vertex at the launch. It lands at t = 3 s, 30 m out, moving at (10, −29.4) m/s.

### In the scene

A flat scene. The Ball starts at (0, 44.1) m, moving at (10, 0) m/s, with a = (0, −9.820223) m/s², and is stepped every 1 ms. A watch asks when y = 0, and the scene stops there. The strobe marks the ball once a second.

### Look

At t = 1 s, x = (10, 39.1948 ± 0.005) m, where ± 0.005 m is its range. The calculator says (10, 39.1899) m: 10 m along, 4.9 m down.

At t = 2 s, x = (20, 24.4694 ± 0.0099) m against the calculator's (20, 24.4596) m: twice as far along, four times as far down.

At t = 2.997 s, the landing is noticed. Its window runs from 2.9959 s to 2.9981 s, 2.997 ± 0.0011 s. It holds the calculator's 2.99691 s, so the event is validated: its window holds the calculator's moment for it. The scene stops at 2.998 s, with the ball at 29.98 m along, the calculator's place.

### What it shows

Galileo's first theorem of projectile motion: a uniform motion along combined with a naturally accelerated motion down traces a semi-parabola. The strobe marks are equally spaced along and spaced as 1, 3, 5 down: Tier 0's odd numbers, now drawn sideways.

### Try

Launch it at 20 m/s: the fall still takes 3 s, and it lands 60 m out, on a parabola twice as wide.

### Build it yourself

```python
from simulation.uniform_field import surface_pull, turning_model_error, uniform_field_model_error
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
pull = -surface_pull("earth")  # the Earth's pull at its surface, one scalar per scene (A5.27, A0.20); the spans below are upper bounds on the flight (its top, its reach), rounded up (A0.14)
scene.carry_model_error(
    "the uniform field over the flight",
    uniform_field_model_error(decimal("44.1", METRE), "earth"),
    "first omitted term",
    "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
)
scene.carry_model_error(
    "the field's turning over the flight",
    turning_model_error(decimal("30.0", METRE), "earth"),
    "first omitted term",
    "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
)
ball = scene.add_object(
    "Ball",
    x=Vector2(0.0 * METRE, decimal("44.1", METRE)),
    v=Vector2(decimal("10", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, pull),
)
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))
```

### Sources

Galileo, *Two New Sciences*, Fourth Day, Theorem I, Proposition I (the path of a projectile is a semi-parabola); MIT 8.01 Fall 1999 (Lewin), Lec. 3–4.
