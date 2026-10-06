**The question.** A 2 kg model rocket's motor pushes it up with 50 N for 2 s, then burns out. The rocket coasts up, stops and falls back. How much work does the thrust do, how much does the weight take, and what does the rocket land with?

**The calculator's answer.** During the burn the net force is 50 − 19.6 = 30.4 N up, so a = 15.2 m/s². At 2 s the rocket is 30.4 m up, moving at 30.4 m/s. The thrust has done 50 N × 30.4 m = **1520 J** and the weight −19.6 N × 30.4 m = **−595.84 J**. Together that is 924.16 J, the kinetic energy ½ × 2 × 30.4². Coasting, the weight takes the rest: the rocket stops at 5.102041 s, **77.551 m** up, where its potential energy, 2 × 9.8 × 77.551, is **1520 J**, all the thrust's work. Falling, the weight gives it all back. The rocket reaches the ground at **9.080324 s** at √1520 = 38.987 m/s, with **1520 J** of kinetic energy.

**In the scene.** A flat scene with Earth's field. The **Rocket** has a mass of 2 kg. It starts at (0, 0) m and at rest, with one named force, thrust = (0, 50) N. A scheduled change ends the thrust at 2 s. It is stepped every 1 ms. Two watches ask when v_y reaches 0, the top, and when y reaches 0; the scene stops at the second.

**Look.**

*t = 1.* y = 7.5924 ± 0.0076 m, rising at 15.2 m/s. The thrust has done 379.62 ± 0.38 J of work and the weight −148.811 ± 0.15 J; the kinetic energy is 231.04 J. The thrust works at 760 W while the weight takes energy at 297.92 W.

*t = 2.* The motor burns out. y = 30.3848 ± 0.015 m, rising at 30.4 m/s, with 924.16 J of kinetic energy. The thrust has done **1519.24 ± 0.76 J**, which holds 1520 J at its upper end, and the weight −595.542 ± 0.89 J, which holds −595.84 J. The mechanical energy has grown by the thrust's work, to 1519.702 ± 0.3 J; only a force other than the weight can change it.

*t = 5.103.* v_y = 0 is noticed, an event. Its window runs from 5.102 s to 5.103 s and holds 5.102041 s, so the event is **validated**: its window holds the calculator's moment for it. Over it the rocket is between 77.521 and 77.581 m up, which holds 77.551 m. Its potential energy is 1520.000 ± 0.6 J and its kinetic energy 8.8 × 10⁻⁵ J: the thrust's work, stored.

*t = 9.081.* The landing is noticed. The window, 9.079 s to 9.083 s, holds 9.080324 s: **validated**. The calculator has the rocket arriving at 38.987 m/s, ½ × 2 × 38.987² = **1520 J**. The weight's work over the whole flight, from the ground back to the ground, reads 0.13 ± 1.6 J: zero. The scene stops.

**What it shows.** The work–energy theorem with two forces. Each named force and the weight do their own work, F · d over the stretches in which they act (A3.10), and together they make the kinetic energy's change. Mechanical energy is not kept while the thrust works: it grows by exactly the thrust's work. Then, with the weight acting alone, it is kept.

**Try.** Let the motor burn for 3 s. The thrust does 50 N × 68.4 m = 3420 J; it reads 3418.86 ± 1.1 J. The rocket tops out 174.490 m up at 7.653061 s, and lands at 13.620486 s at 58.481 m/s, with 3420 J.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_gravity(
    Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
)
rocket = scene.add_body(
    "Rocket",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("2", KILOGRAM),
)
scene.set_force(rocket.id, "thrust", Vector2(0.0 * NEWTON, decimal("50", NEWTON)))
scene.schedule_force(rocket.id, decimal("2", SECOND), "thrust", None)
scene.watch_velocity(rocket.id, 0.0 * METRE_PER_SECOND, axis=1)
scene.stop_when(scene.watch_position(rocket.id, 0.0 * METRE, axis=1))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 11, "Work, Energy, and Universal Gravitation" (the work–energy theorem with several forces; mechanical energy is conserved only when conservative forces alone do work).
