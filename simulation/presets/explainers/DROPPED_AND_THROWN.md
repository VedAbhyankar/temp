### The question

A ball is let go from 20 m at the moment another is thrown straight up from the ground at 20 m/s. When and where do they meet?

### The calculator's answer

The dropped ball is at 20 − 4.910112t², the thrown one at 20t − 4.910112t², with g = 9.820223 m/s² and ½g = 4.910112 m/s². The −4.910112t² is the same in both and drops out of the difference: 20 − 20t = 0, so t = 1 s. They meet 20 − 4.910112 = 15.09 m up, the dropped ball falling at 9.82 m/s and the thrown one still rising at 20 − 9.82 = 10.18 m/s. The gap closes at a steady 20 m/s, exactly as if neither ball were falling.

### In the scene

The Dropped ball starts at x = 20 m, at rest, and the Thrown ball at x = 0 m, rising at 20 m/s. Both have a = −g_R = −9.820223 m/s², the Earth's pull at its surface, entered as one and the same object. One clock steps both every 0.1 ms, and a watch stops the scene when they meet.

### Look

At t = 0 s, the dropped ball is at 20 m, at rest, and the thrown ball is at 0 m, moving at 20 m/s. The calculator gives the same places.

At t = 0.5 s, the dropped ball is at 18.7727 ± 0.00025 m and the thrown one at 8.7727 ± 0.00025 m, where the calculator gives 18.7725 m and 8.7725 m. The two are 10 m apart: half the gap has gone in half the time. Both lag the calculator by the same 0.00025 m, so the gap between them is exact.

At t = 1 s, both reach 15.0904 ± 0.0005 m at the step ending at 1 s. The calculator says 15.09 m. The meeting is an event, and its window runs from 0.99989 s to 1.00011 s, 1 ± 0.00011 s. The window holds 1 s, so the event is validated: its window holds the calculator's moment for it. The dropped ball's velocity is −9.82022 m/s and the thrown ball's 10.1798 m/s, each to within 6 × 10⁻⁸ m/s. The scene stops at this step.

### What it shows

A shared acceleration cancels from the difference between two motions: relative to each other, freely falling bodies move uniformly. The calculator must know that both balls are given the same acceleration, one object, and it does: one number less itself is exactly zero (A0.20). Were the two accelerations equal only within rounding, the calculator could not say whether the gap moves along a line or a parabola, and it would refuse to guess.

The 2D/3D switch: the two balls are bodies on a line, with the pull set along the line. Set to a plane or to space, both keep y = 0 and z = 0, the sandbox adds those zeros to its readings, and the numbers stay the same.

### Try

Throw the second ball at 10 m/s instead. The prediction is that they meet at t = 2 s, by which time the dropped ball is 0.36 m above the ground. The run's window is 2 ± 0.00021 s, which holds 2 s, and the dropped ball reads 0.3586 ± 0.0010 m at the step that notices the meeting, at 2.0001 s.

Throw it at 5 m/s instead. The prediction is that they meet at t = 4 s, 58.6 m below the ground, so the dropped ball has passed x = 0 by then. The run's window is 4 ± 0.00081 s, and the dropped ball reads −58.5638 ± 0.002 m at 4.0001 s. Tier 0's ground stops nothing.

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

Galileo, *Two New Sciences* (1638), Third Day, "Naturally Accelerated Motion" (every falling body gains speed alike); MIT 8.01 Fall 1999 (Lewin), Lec. 2.
