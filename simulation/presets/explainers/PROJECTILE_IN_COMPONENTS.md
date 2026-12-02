### The question

A ball leaves the ground at v = (15, 20) m/s under (0, −9.82) m/s². Its path in the plane is a parabola that hides when the ball was where. What do v, a and the displacement Δr do along it, and what does each component do against time?

### The calculator's answer

Along x nothing acts: x = 15t, v_x = 15 m/s. Up, it is a vertical throw: y = 20t − 4.910t², v_y = 20 − 9.820t, topping out at 2.037 s, 20.37 m up and 30.55 m along, and landing at 4.073 s, 61.10 m along. The vector binds the two: v = v_x x̂ + v_y ŷ, at 1 s 15 x̂ + 10.18 ŷ m/s, 18.13 m/s at 34.2° above level. The acceleration, −9.82 ŷ m/s², is one arrow throughout. The displacement Δr = r₂ − r₁ needs no origin: from 1 s to 3 s it is 30 x̂ + 0.72 ŷ m.

### In the scene

The Ball leaves the origin at (15, 20) m/s with the Earth's surface pull. Watches mark the top and the landing. The preset opens with v and a as arrows, the displacement from a start time, each arrow's components along the axes, and x(t) above y(t) beside the path. The step is 1 ms.

### Look

At t = 1 s, the ball is at (15, 15.09) m. The velocity arrow's components are 15 m/s along and 10.18 m/s up; x(t) is a straight line and y(t) a curve still rising.

At t = 2.04 s, the ball is at the top, (30.6, 20.38) m: the velocity arrow lies along x, its up component gone, and the slope of y(t) is zero while x(t) keeps its slope of 15 m/s.

At t = 3 s, the ball is at (45, 15.82) m, moving at 17.7 m/s, 32° below level. With the start at 1 s, Δr runs from the ball's place then to its place now, (30, 0.73) m; r runs from the origin to (45, 15.8) m. The two arrows differ.

### What it shows

The path gives the shape; the two graphs put the clock on an axis. x(t) shows equal distances in equal times, y(t) a rise and fall symmetric about 2.04 s, and read at one moment they give the one point of the path. The velocity arrow turns and changes length, the acceleration arrow stays one arrow, and the speed is least at the top, 15 m/s, where v_y vanishes.

### Try

Set the start of Δr to 2.04 s and watch the arrow shrink to nothing at that moment and grow again. Throw at (30, 20) m/s: y(t) is unchanged, x(t) twice as steep, and the ball lands at 122.2 m at the same 4.073 s.

### Where the model stops

No air (A0.14).

### Build it yourself

```python
from simulation.uniform_field import surface_pull, turning_model_error, uniform_field_model_error
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
pull = -surface_pull("earth")  # the Earth's pull at its surface, one scalar per scene (A5.27, A0.20); the spans below are upper bounds on the flight (its top, its reach), rounded up (A0.14)
scene.carry_model_error(
    "the uniform field over the flight",
    uniform_field_model_error(decimal("20.37", METRE), "earth"),
    "first omitted term",
    "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
)
scene.carry_model_error(
    "the field's turning over the flight",
    turning_model_error(decimal("61.11", METRE), "earth"),
    "first omitted term",
    "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
)
ball = scene.add_object(
    "Ball",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("15", METRE_PER_SECOND), decimal("20", METRE_PER_SECOND)),
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, pull),
)
scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))
```

The views are the sandbox's settings (Show menu or the vector bar), asked for by the preset: `readings.displacement(scene, ball.id, since)` reads Δr and `readings.track(scene, ball.id)` reads the graphs' points.

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (vectors; projectile motion as two independent motions); Galileo, Two New Sciences, Fourth Day (the parabola as the sum of a uniform motion and a falling one).
