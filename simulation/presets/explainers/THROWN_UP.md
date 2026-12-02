### The question

A ball is thrown straight up at 14.7 m/s. How high does it go, when does it turn, and how fast is it moving when it comes back to the hand?

### The calculator's answer

It stops rising when v₀ − gt = 0: t = 14.7 / 9.820 = 1.497 s, at a height v₀² / 2g = 11.00 m. It is back at the hand when 14.7t − 4.910t² = 0, at t = 2.994 s, twice the time of the rise, moving down at 14.7 m/s, the speed it left with.

### In the scene

The Ball leaves the hand at 0 m at 14.7 m/s with the Earth's surface pull, −9.820 m/s². Watches mark the top (v = 0) and the return to the hand; the run stops at the return. The step is 1 ms.

### Look

At t = 1 s, the ball is at 9.79 m, still rising at 4.88 m/s.

At t = 1.5 s, it has just passed the top, 11.01 m, its velocity turned to −0.03 m/s.

At t = 2 s, it is at 9.77 m, falling at 4.94 m/s: nearly the height and the speed of 1 s, in the other direction.

At t = 2.995 s, it is back at the hand, falling at 14.71 m/s, and the run stops.

### What it shows

The flight is symmetric about the top: equal heights at equal times before and after it, equal speeds in opposite directions. At the top the velocity is zero and the acceleration is still −9.82 m/s², so the ball is at rest for no length of time. The velocity graph is one straight line through zero; the position graph one parabola.

### Try

Throw at 29.4 m/s, twice as fast: up for 2.99 s to 44.0 m, four times as high, back at 5.99 s. Add a watch at 5 m: it fires twice, once going up and once coming down.

### The measurement

The t² term of the throw is the law of fall. Riccioli's timed drops from the towers of Bologna (1651) give the power of the time as 1.992 ± 0.059 against the law's 2: 0.09 standard uncertainties apart, with the air's share added. They agree.

### Where the model stops

No air (A0.14): a real ball rises a little lower, and its fall takes longer than its rise.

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

MIT 8.01 Fall 1999 (Lewin), Lec. 2 (vertical throws). G. B. Riccioli, *Almagestum Novum*, Bologna (1651), liber IX, sectio IV, caput XXVI, pp. 384-387.
