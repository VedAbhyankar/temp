**The question.** A 1 kg block rests on a frictionless floor. A steady 5 N push along the floor acts on it for 2 s. How much work does the push do, how much kinetic energy does the block gain, and how fast is the push working at the end?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. Here a = F/m = 5 m/s². After 2 s the block moves at v = 10 m/s and has gone d = ½ a t² = 10 m. The work is F · d = (5, 0) N · (10, 0) m = **50 J**. The kinetic energy gained is ½ × 1 × 10² = **50 J**: the work–energy theorem. The power, F · v, grows with the speed: 25 W at 1 s and **50 W** at 2 s.

**In the scene.** A flat scene with no field: the floor holds the block up, and nothing but the push acts along it. The **Block**, 1 kg, is a body with a mass, whose acceleration is the net force over its mass. It starts at (0, 0) m and at rest, with one named force, push = (5, 0) N. It is stepped every 10 ms (dt = 10 ms, the length of one step, one advance of the clock). A watch, a question the scene asks as it runs, asks when v_x reaches 5 m/s, and the scene stops at t = 2 s.

**Look.**

*t = 1.01.* v_x = 5 m/s is noticed, an event. Its window, the stretch of time it surely lies in, runs from 0.99 s to 1.01 s and holds the calculator's 1 s, so the event is **validated**: its window holds the calculator's moment for it. There the calculator has the block 2.5 m along at 5 m/s, with 12.5 J of kinetic energy; the push has done 5 N × 2.5 m = 12.5 J. A quarter of the work in half the time, since the distance grows as t². One step earlier, at 1 s, the readings give 12.5 J of kinetic energy and 12.375 ± 0.125 J of work (the ± is a range: the interval, value ± radius, that holds every value the number's inputs allow, rounding included), F · d over Euler's 2.475 ± 0.025 m. The power, F · v, is 25 W.

*t = 2.* The scene stops. The block is at 9.95 ± 0.05 m, moving at 10 m/s. The push has done **49.75 ± 0.25 J** of work and the kinetic energy has grown by **50 J**: the work's range holds the 50 J at its upper end. Euler's displacement is short of the true 10 m by exactly the 0.05 m it declares, so F · d is short by 5 N × 0.05 m. The power is 5 N × 10 m/s = **50 W**.

**What it shows.** Work as force dot displacement, and the work–energy theorem. The one force on the block does work F · d, and the block's kinetic energy grows by exactly that. The reading `work_done` counts the work from the scene's own run and the kinetic energy from the block's velocity, and checks that they agree. Power is the rate: F · v, growing as the block speeds up. The 50 J is its average, 25 W, times 2 s.

**Try.** Push with 10 N instead: at 2 s the block moves at 20 m/s and its power is 200 W. The push has done 199 ± 1 J, which holds the 200 J of kinetic energy. Twice the force gives four times the work in the same time, because the block also goes twice as far. The v_x watch is then answered at 0.5 s.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
block = scene.add_body(
    "Block",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1", KILOGRAM),
)
scene.set_force(block.id, "push", Vector2(decimal("5", NEWTON), 0.0 * NEWTON))
scene.watch_velocity(block.id, decimal("5", METRE_PER_SECOND), axis=0)
scene.stop_at_time(decimal("2", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 11, "Work, Energy, and Universal Gravitation" (work by a constant force, the work–energy theorem); Lecture 14, "Orbits and Escape Velocity" (power, the rate at which a force does work).
