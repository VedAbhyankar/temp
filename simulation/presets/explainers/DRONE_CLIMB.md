**The question.** A 1 kg drone lifts off with a thrust of (3, 14.8, 4) N, along no axis, for 2 s, then cuts out. How much work does the thrust do, and along which axes?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. The net force, thrust plus the weight (0, −9.8, 0) N, is (3, 5, 4) N. From rest the drone moves in a straight line along it: at 2 s it is at (6, 10, 8) m, moving at (6, 10, 8) m/s, 14.142 m/s, with 100 J of kinetic energy. The thrust's work is F · d = 3 × 6 + 14.8 × 10 + 4 × 8 = 18 + 148 + 32 = **198 J**, along all three axes. The weight's is −9.8 × 10 = **−98 J**, along y alone. Then the drone coasts. It tops out at **3.020408 s**, 15.102 m up, and lands at **4.775985 s**. There the weight's work is back to zero, and the kinetic energy is all the thrust's **198 J**: √396 = 19.900 m/s.

**In the scene.** A solid scene of three axes with Earth's field. The **Drone**, 1 kg, is a body with a mass, whose acceleration is the net force over its mass. It starts at the origin and at rest, with one named force, thrust = (3, 14.8, 4) N. A scheduled change ends the thrust at 2 s. It is stepped every 10 ms (dt = 10 ms, the length of one step, one advance of the clock). Two watches, questions the scene asks as it runs, ask when v_y reaches 0, the top, and when y reaches 0; the scene stops at the second.

**Look.**

*t = 1.* x = (1.485, 2.475, 1.98) ± 0.025 m, where ± 0.025 m is a range (the interval, value ± radius, that holds every value the number's inputs allow, rounding included), against the calculator's (1.5, 2.5, 2) m, and v = (3, 5, 4) m/s, with 25 J of kinetic energy. The thrust has done 49.005 ± 0.495 J of work and the weight −24.255 ± 0.245 J. The thrust works at 99 W, 3 × 3 + 14.8 × 5 + 4 × 4, while the weight takes energy at 49 W.

*t = 2.* The thrust cuts out at (5.97, 9.95, 7.96) ± 0.05 m, the drone moving at (6, 10, 8) m/s with 100 J. The thrust has done **197.01 ± 0.99 J**, which holds 198 J, and the weight −97.51 ± 1.47 J.

*t = 3.03.* v_y = 0 is noticed, an event. Its window, the stretch of time it surely lies in, runs from 3.02 s to 3.03 s and holds 3.020408 s, so the event is **validated**: its window holds the calculator's moment for it. At the top the calculator's drone moves at (6, 0, 8) m/s: 50 J is still kinetic, and 148 J is potential, at 15.102 m. The readings give 50.004 J and 148.000 ± 0.985 J.

*t = 4.79.* The landing is noticed. The window, 4.77 s to 4.80 s, holds 4.775985 s: **validated**. The calculator has the drone arriving at (6, −17.2047, 8) m/s, 19.900 m/s: **198 J**, the thrust's work. The scene stops.

**What it shows.** The dot product sums a force's work axis by axis: in three axes, F · d = F_x d_x + F_y d_y + F_z d_z. The sideways parts of the thrust, 3 N and 4 N, did 50 J between them. The drone keeps that 50 J as its horizontal motion: at the top, ½ × (6² + 8²) = 50 J.

**Try.** Thrust straight up instead, (0, 14.8, 0) N. The thrust does 148 J (it reads 147.26 ± 0.74 J). The drone tops out at the same 15.102 m at the same 3.020408 s, and lands at 4.775985 s straight down, at 17.205 m/s with 148 J: the 50 J the sideways thrust gave is gone.

**Build it yourself.**

```python
scene.set_axes(3)
scene.set_step_size(decimal("0.01", SECOND))
scene.set_gravity(
    Vector3(
        0.0 * METRE_PER_SECOND_SQUARED,
        decimal("-9.8", METRE_PER_SECOND_SQUARED),
        0.0 * METRE_PER_SECOND_SQUARED,
    )
)
drone = scene.add_body(
    "Drone",
    x=Vector3(0.0 * METRE, 0.0 * METRE, 0.0 * METRE),
    v=Vector3(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1", KILOGRAM),
)
scene.set_force(
    drone.id,
    "thrust",
    Vector3(decimal("3", NEWTON), decimal("14.8", NEWTON), decimal("4", NEWTON)),
)
scene.schedule_force(drone.id, decimal("2", SECOND), "thrust", None)
scene.watch_velocity(drone.id, 0.0 * METRE_PER_SECOND, axis=1)
scene.stop_when(scene.watch_position(drone.id, 0.0 * METRE, axis=1))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 11, "Work, Energy, and Universal Gravitation" (work as force dot displacement, the work–energy theorem); Lecture 3, "Vectors" (the dot product, in three dimensions); Daniel Shiffman, *The Nature of Code* (2024), Chapter 5, "Autonomous Agents", section "The Dot Product".
