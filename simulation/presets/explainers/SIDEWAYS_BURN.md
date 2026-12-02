### The question

A probe glides along at 10 m/s. From t = 2 s to t = 7 s it is given 2 m/s² sideways, then nothing again. When is it moving sideways at 5 m/s, and where is it at 12 s?

### The calculator's answer

Three stretches of constant acceleration. Until 2 s: straight along, to (20, 0) m. During the burn: v_y = 2(t − 2), y = (t − 2)², x = 10t still, so v_y = 5 m/s at 4.5 s, at (45, 6.25) m; at 7 s the probe is at (70, 25) m moving at (10, 10) m/s. After the burn it goes straight on, to (120, 75) m at 12 s.

### In the scene

The Probe leaves the origin at (10, 0) m/s. A scheduled change adds (0, 2) m/s² from 2 s until 7 s. A watch marks v_y = 5 m/s; the run stops at 12 s. The step is 1 ms.

### Look

At t = 2 s, the probe is at (20, 0) m; the burn begins.

At t = 3 s, it is at (30, 1) m, moving at (10, 2) m/s.

At t = 4.501 s, it is moving sideways at 5 m/s, at (45, 6.25) m.

At t = 7 s, it is at (70, 25) m, moving at (10, 10) m/s, 14.14 m/s at 45°; the burn ends.

At t = 12 s, it is at (120, 75) m, still at (10, 10) m/s, and the run stops.

### What it shows

A straight line, a parabola and a straight line, joined without a corner: the velocity changes only while there is an acceleration, and the burn turns its direction from along to 45° without touching the 10 m/s along.

### Try

End the burn at 12 s: the probe finishes at (120, 100) m, moving at (10, 20) m/s.

### Where the model stops

The burn switches on and off instantly and needs no fuel (A0.14); a rocket's acceleration grows as its fuel burns away.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
probe = scene.add_object(
    "Probe",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("10", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED),
)
scene.schedule_acceleration(
    probe.id,
    decimal("2", SECOND),
    Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("2", METRE_PER_SECOND_SQUARED)),
    until=decimal("7", SECOND),
)
scene.watch_velocity(probe.id, decimal("5", METRE_PER_SECOND), axis=1)
scene.stop_at_time(decimal("12", SECOND))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (motion in two dimensions with constant acceleration); MIT 18.01 Fall 2006 (Jerison), Lec. 1 (rates of change).
