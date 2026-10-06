**The question.** A plane flies through the air at 40 m/s along z, climbing at 3 m/s. The air itself drifts across its path at 9 m/s, along x. How fast does the plane move over the ground, and where is it when it is 300 m up? What does a balloon drifting with the wind see?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. Over the ground the plane moves at (0, 3, 40) + (9, 0, 0) = **(9, 3, 40) m/s**, a speed of √(81 + 9 + 1600) = √1690 = **41.110 m/s**. It is 2000 m along z at **50 s**, and 300 m up at **100 s**, at **(900, 300, 4000) m**: carried 900 m sideways. The balloon moves with the air, at (9, 0, 0) m/s, so it sees (9, 3, 40) − (9, 0, 0) = **(0, 3, 40) m/s, 40.112 m/s**: the plane's velocity through the air.

**In the scene.** A solid scene of three axes: x along the wind, y up, z along the plane's heading. The **Balloon** starts at the origin, drifting at (9, 0, 0) m/s, and the **Plane** at the origin, moving at (0, 3, 40) + (9, 0, 0) m/s. Neither accelerates. The scene is stepped every 0.1 s (dt = 0.1 s, the length of one step, one advance of the clock). Two watches, questions the scene asks as it runs, ask when the plane reaches z = 2000 m and when it reaches y = 300 m; the scene stops at the second.

**Look.**

*t = 50.* z = 2000 m is noticed in the step ending at 50 s, an event. Its window, the stretch of time it surely lies in, runs from 49.9 s to 50.1 s and holds 50 s, so the event is **validated**: its window holds the calculator's moment for it. The plane is at (450, 150, 2000) m. Over the window it is between 449.1 and 450.9 m along x, between 149.7 and 150.3 m up, and between 1996 and 2004 m along z. The balloon is at (450, 0, 0) m, so seen from it the plane is at (0, 150, 2000) m, 2005.617 m away.

*t = 100.* y = 300 m is noticed in the step ending at 100 s. The window, 99.9 s to 100.1 s, holds 100 s: **validated**. The plane is at (900, 300, 4000) m, moving at 41.110 m/s. Seen from the balloon, still level with it along x, the plane is at (0, 300, 4000) m, 4011.234 m away, moving at (0, 3, 40) m/s, 40.112 m/s. The scene stops.

**What it shows.** Relative velocity in three axes is subtraction component by component, as in two (T1.10). The wind carries the balloon and the plane alike, so from the balloon the drift vanishes. With no acceleration, forward Euler makes no error, and every range here (the interval, value ± radius, that holds every value a number's inputs allow) is rounding alone, at most a few times 10⁻¹¹ m.

**Try.** Double the wind to 18 m/s, for the balloon and the plane both. The plane is still 300 m up at 100 s, now at (1800, 300, 4000) m, and from the balloon it still moves at (0, 3, 40) m/s.

**Build it yourself.**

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

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lec. 3 (vectors in three dimensions, by components) and Lec. 3–4 (relative velocity by vector subtraction).
