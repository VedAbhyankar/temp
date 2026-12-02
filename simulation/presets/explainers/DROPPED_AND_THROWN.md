### The question

A ball is let go from 20 m at the moment another is thrown straight up from the ground at 20 m/s. When and where do they meet?

### The calculator's answer

With g = 9.820 m/s², the dropped ball is at 20 − ½gt² and the thrown one at 20t − ½gt². The term ½gt² is the same in both and drops out of their difference: 20 − 20t = 0, so they meet at t = 1 s, 20 − 4.91 = 15.09 m up. The gap closes at a steady 20 m/s, as if neither ball were falling.

### In the scene

The Dropped ball starts at 20 m at rest, the Thrown ball at 0 m rising at 20 m/s, both with the Earth's surface pull, −9.820 m/s², entered as one and the same acceleration. A watch stops the run at the meeting. The step is 0.1 ms.

### Look

At t = 0 s, the dropped ball is at 20 m and the thrown ball at 0 m, rising at 20 m/s.

At t = 0.5 s, the dropped ball is at 18.77 m and the thrown one at 8.77 m: exactly 10 m apart, half the gap gone in half the time.

At t = 1 s, both reach 15.09 m and the run stops: the dropped ball falling at 9.82 m/s, the thrown one still rising at 10.18 m/s.

### What it shows

A shared acceleration cancels from the motion of one body relative to another: relative to each other, freely falling bodies move uniformly. The scene can cancel it because both balls are given one and the same acceleration, and a quantity less itself is exactly zero (A0.20).

### Try

Throw the second ball at 10 m/s: they meet at t = 2 s, 0.36 m above the ground. At 5 m/s the meeting is at 4 s, 58.6 m below the ground: Tier 0's ground stops nothing.

### The measurement

The t² term that cancels here is the law of fall, h ∝ t². Riccioli's timed drops from the towers of Bologna (1651) give the power of the time as 1.992 ± 0.059 against the law's 2: 0.09 standard uncertainties apart, with the air's share of the fall added. They agree.

### Where the model stops

No air (A0.14): a real thrown ball slows a little faster than it falls, and the two would meet a little earlier and lower.

### Build it yourself

```python
from simulation.uniform_field import surface_pull, uniform_field_model_error

scene.set_step_size(decimal("0.0001", SECOND))
fall = -surface_pull("earth")  # the Earth's pull at its surface, one object (A0.20)
dropped = scene.add_object(
    "Dropped ball",
    x=decimal("20", METRE),
    v=0.0 * METRE_PER_SECOND,
    a=fall,
)
thrown = scene.add_object(
    "Thrown ball",
    x=0.0 * METRE,
    v=decimal("20", METRE_PER_SECOND),
    a=fall,
)
scene.carry_model_error(
    "the uniform field over the fall",
    uniform_field_model_error(decimal("20.37", METRE), "earth"),
    "first omitted term",
    "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
)
scene.stop_when(scene.watch_meeting(dropped.id, thrown.id))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 2 (free fall, relative motion). G. B. Riccioli, *Almagestum Novum*, Bologna (1651), liber IX, sectio IV, caput XXVI, pp. 384-387.
