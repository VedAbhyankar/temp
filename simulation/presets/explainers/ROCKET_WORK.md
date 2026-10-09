**The question.** A 2 kg model rocket's motor pushes it up with 50 N for 2 s, then burns out. The rocket coasts up, stops and falls back. How much work does the thrust do, how much does the weight take, and what does the rocket land with?

**The calculator's answer.** The rocket weighs 2 × 9.82022 = 19.6404 N in the Earth's real pull at the ground. During the burn the net force is 50 − 19.6404 = 30.3596 N up, so a = 15.1798 m/s². At 2 s the rocket is 30.3596 m up, moving at 30.3596 m/s. The thrust has done 50 N × 30.3596 m = **1517.98 J** and the weight −19.6404 N × 30.3596 m = **−596.27 J**. Together that is 921.71 J, the kinetic energy ½ × 2 × 30.3596². Coasting, the weight takes the rest: the rocket stops at 5.09156 s, **77.289 m** up, where its potential energy is **1517.98 J**, all the thrust's work. Falling, the weight gives it all back. The rocket reaches the ground at **9.05904 s** at 38.9612 m/s, with **1517.98 J** of kinetic energy.

**In the scene.** A flat scene standing on the Earth (`set_planet("earth")`). The **Rocket** has a mass of 2 kg. It starts at (0, 0) m and at rest, with one named force, thrust = (0, 50) N. A scheduled change ends the thrust at 2 s. It is stepped every 1 ms. Two watches ask when v_y reaches 0, the top, and when y reaches 0; the scene stops at the second. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| = 0.0396 m/s² to a body's acceleration, 0.40% of its pull, at 39 m/s, the fastest a body moves; the ranges are the model's and leave it out.

**Look.**

*t = 1.* y = 7.5823 ± 0.0076 m, rising at 15.1798 m/s. The thrust has done 379.115 ± 0.38 J of work and the weight −148.92 ± 0.3 J; the kinetic energy is 230.426 J. The thrust works at 758.99 W while the weight takes energy at 298.14 W.

*t = 2.* The motor burns out. y = 30.3444 ± 0.015 m, rising at 30.3596 m/s, with 921.706 J of kinetic energy. The thrust has done **1517.22 ± 0.76 J**, which holds 1517.98 J at its upper end, and the weight −595.97 ± 1.8 J, which holds −596.27 J. The mechanical energy has grown by the thrust's work, to 1517.68 ± 0.6 J; only a force other than the weight can change it.

*t = 5.092.* v_y = 0 is noticed, an event. Its window runs from 5.091 s to 5.092 s and holds 5.09156 s, so the event is **validated**: its window holds the calculator's moment for it. Over it the rocket is between 77.259 and 77.320 m up, which holds 77.289 m. Its potential energy is 1517.98 ± 1.2 J and its kinetic energy 1.5 × 10⁻⁵ J: the thrust's work, stored.

*t = 9.06.* The landing is noticed. The window, 9.058 s to 9.061 s, holds 9.05904 s: **validated**. The calculator has the rocket arriving at 38.9612 m/s, ½ × 2 × 38.9612² = **1517.97 J**. The weight's work over the whole flight, from the ground back to the ground, reads 0.29 ± 3.2 J: zero. The scene stops.

**What it shows.** The work–energy theorem with two forces. Each named force and the weight do their own work, F · d over the stretches in which they act (A3.10), and together they make the kinetic energy's change. Mechanical energy is not kept while the thrust works: it grows by exactly the thrust's work. Then, with the weight acting alone, it is kept.

**Try.** Let the motor burn for 3 s. The thrust does 50 N × 68.309 m = 3415.4 J; it reads 3414.32 ± 1.1 J. The rocket tops out 173.901 m up at 7.63740 s, and lands at 13.58868 s at 58.4416 m/s, with 3415.4 J.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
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
