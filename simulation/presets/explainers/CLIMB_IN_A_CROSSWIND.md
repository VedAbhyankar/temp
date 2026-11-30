### The question

A plane flies through the air at 40 m/s along z, climbing at 3 m/s. The air itself drifts across its path at 9 m/s, along x. How fast does the plane move over the ground, and where is it when it is 300 m up? What does a balloon drifting with the wind see?

### The calculator's answer

Over the ground the plane moves at (0, 3, 40) + (9, 0, 0) = (9, 3, 40) m/s, a speed of √(81 + 9 + 1600) = √1690 = 41.110 m/s. It is 2000 m along z at 50 s, and 300 m up at 100 s, at (900, 300, 4000) m: carried 900 m sideways. The balloon moves with the air, at (9, 0, 0) m/s, so it sees (9, 3, 40) − (9, 0, 0) = (0, 3, 40) m/s, 40.112 m/s: the plane's velocity through the air.

### In the scene

A solid scene of three axes: x along the wind, y up, z along the plane's heading. The Balloon starts at the origin, drifting at (9, 0, 0) m/s, and the Plane at the origin, moving at (0, 3, 40) + (9, 0, 0) m/s. Neither accelerates. The scene is stepped every 0.1 s. Two watches ask when the plane reaches z = 2000 m and when it reaches y = 300 m; the scene stops at the second.

### Look

At t = 50 s, the plane reaches z = 2000 m. The step ending at 50 s notices the crossing, and its window, 49.9 s to 50.1 s, holds the calculator's 50 s, so the event is validated. The screen shows the plane at (450, 150, 2000) m with the balloon at (450, 0, 0) m, on the same x. The run gives the plane's place as (450 ± 1.3e-11, 150 ± 3.9e-12, 2000 ± 7.6e-11) m, and the calculator's as (450, 150, 2000) m to within 7e-13 m. Look at the plane's height above the balloon, 150 m, which is the climb at 3 m/s for 50 s. Seen from the balloon the plane is at (0, 150, 2000) ± (1.8e-11, 3.8e-12, 7.5e-11) m, 2005.617 m away, and its velocity is (0, 3, 40) m/s, 40.112 m/s. The balloon sees no drift: the plane and the balloon share the wind's 9 m/s along x.

At t = 100 s, the plane reaches y = 300 m, and the run ends there. The window of this event, 99.9 s to 100.1 s, holds the calculator's 100 s, so the event is validated; the scene stops at this step. The plane is at (900 ± 6.6e-11, 300 ± 2.1e-11, 4000 ± 3e-10) m, against the calculator's (900, 300, 4000) m. Its velocity over the ground is (9, 3, 40) m/s, a speed of 41.110 m/s (the square root of 1690, from the run's components). Seen from the balloon the plane is at (0, 300, 4000) ± (7.1e-11, 2.1e-11, 3.0e-10) m, 4011.234 m away, and it moves at (0, 3, 40) m/s, 40.112 m/s, as it did at 50 s. The plane is 900 m downwind of its start, the distance the wind carried it in 100 s.

### What it shows

Relative velocity in three axes is subtraction component by component, as in two. The wind carries the balloon and the plane alike, so from the balloon the drift vanishes and only the plane's own motion through the air remains.

The 2D/3D switch: this preset has three axes, because the plane moves along z, the heading of its climb, and the balloon along x. Switching to 2D is refused: the sandbox's message reads "Plane's velocity has z = 40 m/s: in a plane every body lies and moves in z = 0". A two-axis version would need the plane's heading removed, which would make it a different scene.

With no acceleration, forward Euler makes no error, and every range here is rounding alone: at most a few times 10⁻¹¹ m.

### Try

Double the wind to 18 m/s, for the balloon and the plane both. The plane is still 300 m up at 100 s, now at (1800, 300, 4000) m, and seen from the balloon it still moves at (0, 3, 40) m/s. The run of this change gives the plane at (1800 ± 6.9e-13, 300 ± 1.2e-13, 4000 ± 1.4e-12) m at 100 s, with the relative velocity (0, 3, 40) m/s.

### Build it yourself

```python
scene.set_axes(3)
scene.set_step_size(decimal("0.1", SECOND))
wind = Vector3(decimal("9", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
through_the_air = Vector3(
    0.0 * METRE_PER_SECOND, decimal("3", METRE_PER_SECOND), decimal("40", METRE_PER_SECOND)
)
no_acceleration = Vector3(
    0.0 * METRE_PER_SECOND_SQUARED,
    0.0 * METRE_PER_SECOND_SQUARED,
    0.0 * METRE_PER_SECOND_SQUARED,
)
scene.add_object(
    "Balloon",
    x=Vector3(0.0 * METRE, 0.0 * METRE, 0.0 * METRE),
    v=wind,
    a=no_acceleration,
)
plane = scene.add_object(
    "Plane",
    x=Vector3(0.0 * METRE, 0.0 * METRE, 0.0 * METRE),
    v=through_the_air + wind,
    a=no_acceleration,
)
scene.watch_position(plane.id, decimal("2000", METRE), axis=2)
scene.stop_when(scene.watch_position(plane.id, decimal("300", METRE), axis=1))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 3 (vectors in three dimensions, by components) and Lec. 3–4 (relative velocity by vector subtraction).
