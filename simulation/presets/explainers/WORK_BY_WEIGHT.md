**The question.** Two 2 kg balls leave a height of 20 m at the same moment: one dropped, one thrown level at 10 m/s. The thrown one travels much farther. Does the weight do more work on it?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. No: the weight does the same work, **m g h = 392 J**, on each. The weight is (0, −19.6) N, so its work over a displacement (Δx, Δy) is 0 × Δx − 19.6 N × Δy: only the drop counts. Both balls fall 20 m in 2.020305 s, since the axes are independent, so the weight does 392 J on each. The dropped ball lands with 392 J of kinetic energy, at 19.799 m/s. The thrown one lands with 100 J + 392 J = 492 J, at √(10² + 19.799²) = 22.181 m/s.

**In the scene.** A flat scene with Earth's field. The **Dropped ball**, 2 kg, starts at (0, 20) m and at rest, and the **Thrown ball**, 2 kg, at (0, 20) m, moving at (10, 0) m/s; each is a body with a mass, whose acceleration is the net force over its mass. They are stepped every 1 ms (dt = 1 ms, the length of one step, one advance of the clock). Each has a watch, a question the scene asks as it runs, for y = 0, and the scene stops at the second.

**Look.**

*t = 1.* Both balls are at y = 15.1049 ± 0.0049 m, a range (the interval, value ± radius, that holds every value the number's inputs allow, rounding included), the thrown one 10 m along. The weight has done 95.944 ± 0.096 J of work on each, bit for bit the same, and each has gained 96.04 J of kinetic energy. The dropped ball has 96.04 J, the thrown one 196.04 J.

*t = 2.021.* Both landings are events, noticed together, and the window of each, the stretch of time it surely lies in, runs from 2.020 s to 2.022 s. The window holds 2.020305 s for each, so both events are **validated**: a window holds the calculator's moment for its event. The thrown ball is 20.21 ± 0.0099 m along. Its displacement, (20.21, −20.004) m, is 28.44 m long, against the dropped ball's 20.004 m. Yet the weight's work on each is **392.076 ± 0.194 J**, which holds 392 J, and each has gained 392.270 J of kinetic energy. The calculator's landing velocities give 392 J and 492 J. The scene stops.

**What it shows.** The weight is a conservative force: its work depends on where a body starts and ends, and the path between plays no part. F · d sees only the part of the displacement along the force; the 20.21 m sideways counts for nothing. That is why a potential energy, m g y, can stand for the weight's work.

**Try.** Throw the second ball 45° up instead, at 10 m/s. It lands later, at 2.866823 s. By then the weight has done 392.21 ± 0.28 J of work on it, 392 J again, and the calculator lands it at 22.181 m/s with 492 J, as before.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_gravity(
    Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
)
for name, along in (("Dropped ball", "0"), ("Thrown ball", "10")):
    ball = scene.add_body(
        name,
        x=Vector2(0.0 * METRE, decimal("20", METRE)),
        v=Vector2(decimal(along, METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("2", KILOGRAM),
    )
    landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
scene.stop_when(landing)
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 11, "Work, Energy, and Universal Gravitation" (conservative forces: the work of gravity is independent of the path).
