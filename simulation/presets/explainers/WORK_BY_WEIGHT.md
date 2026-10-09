**The question.** Two 2 kg balls leave a height of 20 m at the same moment: one dropped, one thrown level at 10 m/s. The thrown one travels much farther. Does the weight do more work on it?

**The calculator's answer.** No: the weight does the same work on each, the potential energy lost, **392.8077 J**, m g₀ h with the Earth's real pull, 9.82022 m/s² at the ground. The weight is (0, −19.6403) N at the start, so its work over a displacement (Δx, Δy) is 0 × Δx − 19.6403 N × Δy: only the drop counts. Both balls fall 20 m in 2.01823 s, since the axes are independent, so the weight does 392.8077 J on each. The dropped ball lands at 19.8193 m/s, with 392.806 J of kinetic energy by the calculator. The thrown one lands with 100 J + 392.806 J = 492.806 J, at √(10² + 19.8193²) = 22.1992 m/s.

**In the scene.** A flat scene standing on the Earth (`set_planet("earth")`). The **Dropped ball**, 2 kg, starts at (0, 20) m and at rest, and the **Thrown ball**, 2 kg, at (0, 20) m, moving at (10, 0) m/s. They are stepped every 1 ms. Each has a watch for y = 0, and the scene stops at the second. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| = 0.0371 m/s² to a body's acceleration, 0.38% of its pull, at 22.2 m/s, the fastest a body moves; the ranges are the model's and leave it out.

**Look.**

*t = 1.* Both balls are at y = 15.0948 ± 0.0049 m, the thrown one 10 m along. The weight has done 96.339 ± 0.19 J of work on each, the two the same to 0.2 mJ, and each has gained 96.436 J of kinetic energy. The dropped ball has 96.436 J, the thrown one 196.436 J.

*t = 2.019.* Both landings are events, noticed together, and the window of each runs from 2.018 s to 2.020 s. The window holds 2.01823 s for each, so both events are **validated**. The thrown ball is 20.19 ± 0.01 m along. Its displacement, (20.19, −20.005) m, is 28.42 m long, against the dropped ball's 20.005 m. Yet the weight's work on each is **392.913 ± 0.39 J**, which holds 392.8077 J, and each has gained 393.11 J of kinetic energy. The two works differ by 0.6 mJ: 20 m along, the sphere of the Earth's ground curves down away from the level y = 0 by x²/2R = 32 µm, and the thrown ball lands that much higher in the Earth's potential. The calculator's landing velocities give 392.806 J and 492.806 J. The scene stops.

**What it shows.** The weight is a conservative force: its work depends on where a body starts and ends, and the path between plays no part. F · d sees only the part of the displacement along the force; the 20.19 m sideways counts for nothing. That is why a potential energy can stand for the weight's work.

**Try.** Throw the second ball 45° up instead, at 10 m/s. It lands later, at 2.86289 s. By then the weight has done 392.99 ± 0.55 J of work on it, which holds 392.8077 J again, and the calculator lands it at 22.1992 m/s with 492.806 J, as before.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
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
