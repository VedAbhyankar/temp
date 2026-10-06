**The question.** Two 1 kg blocks rest on a frictionless floor. One is pushed with 5 N for 2 s, the other with 20 N for 0.5 s. Which push does more work, and which is more powerful?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. The slow push moves its block ½ × 5 × 2² = 10 m, doing 5 N × 10 m = **50 J**. The fast push moves its block ½ × 20 × 0.5² = 2.5 m, doing 20 N × 2.5 m = **50 J**. The work is the same, and each block ends moving at 10 m/s with 50 J. But the fast push did it in a quarter of the time. On average it delivered 100 W against the slow push's 25 W. At its end it delivers 20 N × 10 m/s = **200 W**, against 5 N × 10 m/s = **50 W**.

**In the scene.** A flat scene with no field. Two blocks of 1 kg at rest, side by side, each a body with a mass (its acceleration is the net force over its mass): the **Slow push** at (0, 0) m, pushed by (5, 0) N until 2 s, and the **Fast push** at (0, 1) m, pushed by (20, 0) N until 0.5 s. Each has a watch, a question the scene asks as it runs, for x = 5 m. The scene stops at t = 2 s. It is stepped every 10 ms (dt = 10 ms, the length of one step, one advance of the clock).

**Look.**

*t = 0.5.* The fast push ends. Its block moves at 10 m/s with 50 J, its push having done 49 ± 1 J of work (the ± is a range: the interval, value ± radius, that holds every value the number's inputs allow, rounding included). The slow push's block moves at 2.5 m/s with 3.125 J, and is pushed at 12.5 W.

*t = 0.76.* The fast block reaches x = 5 m, an event. Its window, the stretch of time it surely lies in, runs from 0.74 s to 0.77 s and holds 0.75 s, so the event is **validated**: its window holds the calculator's moment for it.

*t = 1.42.* The slow block reaches x = 5 m. The window, 1.41 s to 1.43 s, holds √2 = 1.414214 s: **validated**.

*t = 2.* The slow push ends. Its block moves at 10 m/s with **50 J**, its push having done 49.75 ± 0.25 J. The fast block, gliding since 0.5 s, is 17.45 ± 0.05 m along with its **50 J**. The scene stops.

**What it shows.** Work and power answer different questions: how much energy a force hands over, and how fast. Here it is the same 50 J, delivered in a quarter of the time at four times the power.

**Try.** Make the fast push 40 N for 0.25 s. It still does 50 J (it reads 48 ± 2 J), and its block reaches 10 m/s at 0.25 s, when its power is 40 N × 10 m/s = 400 W. The block reaches x = 5 m at 0.625 s.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
for name, lane, push, ends in (
    ("Slow push", "0", "5", "2"),
    ("Fast push", "1", "20", "0.5"),
):
    block = scene.add_body(
        name,
        x=Vector2(0.0 * METRE, decimal(lane, METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    scene.set_force(block.id, "push", Vector2(decimal(push, NEWTON), 0.0 * NEWTON))
    scene.schedule_force(block.id, decimal(ends, SECOND), "push", None)
    scene.watch_position(block.id, decimal("5", METRE), axis=0)
scene.stop_at_time(decimal("2", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 14, "Orbits and Escape Velocity" (power as the rate of doing work); Lecture 11, "Work, Energy, and Universal Gravitation" (work by a constant force).
