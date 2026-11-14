### The question

A ball is thrown straight up at 14.7 m/s. How high does it go, when does it turn, and how fast is it moving when it comes back to the hand?

### The calculator's answer

The ball stops rising when v = v₀ + at = 0: t = 14.7 / 9.820223 = 1.4969 s. Its height then is v₀²/(2g) = 216.09 / 19.640446 = 11.0023 m. It is back at x = 0 when 14.7t − 4.910112t² = 0: at t = 0, when it leaves, and at t = 2.9938 s, moving at 14.7 − 9.820223 × 2.9938 = −14.7 m/s. The rise and the fall take the same time, and it comes back as fast as it left.

### In the scene

The Ball at x = 0 m, thrown at 14.7 m/s, with the Earth's pull at its surface, a = −9.820223 m/s² (one object; the uniform field's model error is carried), stepped every 1 ms. Two watches ask when its velocity reaches 0, the top, and when it reaches x = 0, the return; the scene stops at the return. Leaving the hand at t = 0 is no return: an answer to a watch is an event, an event is a crossing, and the ball starts on the mark.

### Look

At t = 1 s, x = 9.7948 m ± 0.005 m, its range (calculator: 9.79 m). v = 4.88 m/s, rising.

At t = 1.5 s, the top is an event: its window runs from 1.4960 s to 1.4970 s and holds the calculator's 1.49691 s, so the event is validated: its window holds the calculator's moment for it. At 1.5 s the ball reads 11.0096 m ± 0.0074 m, its range, and v = −0.03 m/s. The calculator's 11.0022 m is at its very edge: Euler's height runs high by the error it declares, ½ × 9.82 × 1.5 × 0.001 = 0.00737 m.

At t = 2 s, x = 9.7694 m ± 0.0099 m, v = −4.94 m/s, falling: nearly the same height as at 1 s, nearly the same speed the other way.

At t = 2.995 s, the return is noticed. The window, 2.9929 s to 2.9961 s, holds the calculator's 2.99382 s, so the event is validated: its window holds the calculator's moment for it. The velocity at the noticed step, −14.7116 m/s, is the calculator's −14.7 m/s less g times the 0.0012 s by which the step has passed the return. The scene stops.

### What it shows

The motion is symmetric about the top: equal heights at equal times before and after it, equal speeds in opposite directions. At the top the velocity is zero but the acceleration is still −9.82 m/s²: the ball is not at rest there for any length of time. The velocity graph is one straight line through zero, and the position graph one parabola.

### Try

Throw at 29.4 m/s: up for 2.99 s, to 44.0 m, back at 5.99 s. Add a watch for x = 5 m: it fires twice, once going up and once coming down, and the calculator gives both moments.

### Build it yourself

```python
from simulation.uniform_field import surface_pull, uniform_field_model_error

scene.set_step_size(decimal("0.001", SECOND))
fall = -surface_pull("earth")  # the Earth's pull at its surface, one object (A0.20)
ball = scene.add_object(
    "Ball",
    x=0.0 * METRE,
    v=decimal("14.7", METRE_PER_SECOND),
    a=fall,
)
scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND)
scene.carry_model_error(
    "the uniform field over the fall",
    uniform_field_model_error(decimal("11.00", METRE), "earth"),
    "first omitted term",
    "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
)
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 2 (vertical motion under gravity's constant acceleration); MIT 18.01 Fall 2006 (Jerison), Lec. 1.
