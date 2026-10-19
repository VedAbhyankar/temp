### The question

From a ledge 9.8 m up, a ball is thrown upward at 4.9 m/s. When does it reach the ground below, and what does the quadratic's other root mean?

### The calculator's answer

Solve 0 = 9.8 + 4.9t − 4.910112t², with g = 9.820223 m/s² so that ½g = 4.910112. Its roots are t = 1.99725 s and t = −0.99931 s. The ball lands at 1.99725 s, moving at 4.9 − 9.820223 × 1.99725 = −14.71 m/s. The root at −0.999 s is when a ball on the very same arc would have left the ground: thrown up from x = 0 at 14.71 m/s, it passes the ledge going up at 4.9 m/s exactly when this one is thrown. The top comes at t = 0.49897 s, 11.0225 m up.

### In the scene

The Ball at x = 9.8 m, thrown at 4.9 m/s, with the Earth's pull at its surface, a = −9.820223 m/s² (one object; the uniform field's model error is carried), stepped every 0.1 ms. Two watches ask when v = 0 and when x = 0, and the scene stops at the second.

### Look

At t = 0.5 s, the top is noticed, an event. Its window runs from 0.49890 s to 0.49900 s and holds the calculator's 0.49897 s, and the height at the noticed step, 11.0227 m ± 0.00025 m, holds the calculator's 11.0225 m, so the event is validated: its window holds the calculator's moment for it. The same top as a ball thrown up from the ground at 14.71 m/s: the same arc.

At t = 1 s, x = 9.79038 m ± 0.0005 m, its range (calculator: 9.79 m). v = −4.92 m/s: back near the ledge, nearly as fast as it was thrown, falling.

At t = 1.9974 s, the landing is noticed. Its window, 1.99719 s to 1.99741 s, holds the calculator's 1.99725 s, so the event is validated: its window holds the calculator's moment for it. The velocity at the noticed step is −14.7149 m/s, the calculator's −14.7135 m/s less the lag of that step.

### What it shows

A quadratic's two roots belong to one parabola. The motion that x(t) describes runs before t = 0 as well as after, and the negative root is a real moment of that motion, outside the part this scene runs. The calculator returns both roots and the scene watches forward in time, so only the landing at 2 s is an event here.

### Try

Add a second ball at x = 0 thrown up at 14.71 m/s: it is the same arc one second ahead, and it lands at 2.997 s, 0.999 s after the ledge ball. Or throw the ledge ball down at 4.9 m/s instead: it lands at 0.999 s.

### Build it yourself

```python
from simulation.uniform_field import surface_pull, uniform_field_model_error

scene.set_step_size(decimal("0.0001", SECOND))
fall = -surface_pull("earth")  # the Earth's pull at its surface, one object (A0.20)
ball = scene.add_object(
    "Ball",
    x=decimal("9.8", METRE),
    v=decimal("4.9", METRE_PER_SECOND),
    a=fall,
)
scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND)
scene.carry_model_error(
    "the uniform field over the fall",
    uniform_field_model_error(decimal("11.02", METRE), "earth"),
    "first omitted term",
    "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
)
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 2; MIT 18.01 Fall 2006 (Jerison), Lec. 1.
