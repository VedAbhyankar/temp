### The question

From a ledge 9.8 m up, a ball is thrown upward at 4.9 m/s. When does it reach the ground below, and what does the quadratic's other root mean?

### The calculator's answer

With g = 9.820 m/s², the height is x = 9.8 + 4.9t − 4.910t², zero at t = 1.997 s and at t = −0.999 s. The ball lands at 1.997 s, moving down at 4.9 − 9.820 × 1.997 = 14.71 m/s. The negative root is a moment of the same parabola run backward: a ball thrown up from the ground at 14.71 m/s at t = −0.999 s would pass the ledge rising at 4.9 m/s at t = 0, and follow this ball's path from then on. The top is at 0.499 s, 11.02 m up.

### In the scene

The Ball starts at 9.8 m, thrown up at 4.9 m/s, with the Earth's surface pull, −9.820 m/s². Two watches mark the top (v = 0) and the ground; the run stops at the ground. The step is 0.1 ms.

### Look

At t = 0.5 s, the ball is at the top, 11.02 m, its velocity passing through zero.

At t = 1 s, it is back near the ledge at 9.79 m, falling at 4.92 m/s, nearly the speed it was thrown at.

At t = 1.9974 s, it reaches the ground at 14.71 m/s, and the run stops.

### What it shows

A quadratic's two roots belong to one parabola, and the motion it describes extends to times before t = 0. The negative root is the launch of the same arc from the ground; the scene runs forward from t = 0, so only the landing is an event.

### Try

Add a second ball at the ground thrown up at 14.71 m/s: it follows the same arc one second behind, landing at 2.997 s. Throw the ledge ball down at 4.9 m/s: it lands at 0.999 s, the negative root's time with its sign changed.

### The measurement

The t² term of this arc is the law of fall. Riccioli's timed drops from the towers of Bologna (1651) give the power of the time as 1.992 ± 0.059 against the law's 2: 0.09 standard uncertainties apart, with the air's share added. They agree.

### Where the model stops

No air (A0.14): a real ball thrown up rises a little lower and lands a little later and slower.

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

MIT 8.01 Fall 1999 (Lewin), Lec. 2 (vertical throws, the two roots). G. B. Riccioli, *Almagestum Novum*, Bologna (1651), liber IX, sectio IV, caput XXVI, pp. 384-387.
